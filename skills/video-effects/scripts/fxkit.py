#!/usr/bin/env python3
"""fxkit.py - bộ hiệu ứng dựng video: mỗi hiệu ứng một lệnh, nhận ảnh/ clip, trả về MP4.

    python fxkit.py list                                   # các hiệu ứng, khi nào dùng, tiếng đi kèm
    python fxkit.py tear a.jpg b.jpg --out xe.mp4          # chạy một hiệu ứng
    python fxkit.py tear a.jpg b.jpg --sheet xem.jpg       # chỉ xem 8 khung hình, không dựng video
    python fxkit.py batch viec.json                        # chạy nhiều hiệu ứng, có thể nối thành một video

Cần: Python 3.9+, Pillow, numpy, ffmpeg.
"""
import argparse, bisect, json, math, os, re, shutil, subprocess, sys, tempfile, unicodedata
from pathlib import Path
try:
    import numpy as np
    from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps
except ImportError:
    sys.exit("Thiếu thư viện: pip install pillow numpy")

IMG = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
TMP = None
BL, BC = Image.BILINEAR, Image.BICUBIC


def die(m): sys.exit("LỖI: " + m)
def clamp(v, a=0.0, b=1.0): return max(a, min(b, v))
def seg(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= a)
def mix(a, b, p): return a + (b - a) * p
def e_out(p): return 1 - (1 - p) ** 3
def e_in(p): return p ** 3
def e_io(p): return 4 * p ** 3 if p < 0.5 else 1 - (2 - 2 * p) ** 3 / 2
def e_back(p): return 1 + 2.70158 * (p - 1) ** 3 + 1.70158 * (p - 1) ** 2


# ------------------------------------------------------------------ tư liệu
def run(cmd):
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode: die("ffmpeg: " + r.stderr.decode("utf8", "replace")[-400:])
    return r.stdout


class Src:
    """Ảnh hoặc clip, luôn lấp đầy khung w x h. get(t) trả về ảnh RGB; clip ngắn hơn thì giữ khung cuối."""
    cache = {}

    def __init__(self, path, w, h, a, rate=1):
        p = Path(path)
        if not p.exists(): die(f"không thấy tệp {path}")
        self.w, self.h, self.video, self.fps = w, h, p.suffix.lower() not in IMG, a.fps * rate
        if not self.video:
            im = ImageOps.exif_transpose(Image.open(p))
            if im.mode in ("RGBA", "LA", "P"):
                im = im.convert("RGBA"); bg = Image.new("RGBA", im.size, a.bg.split(",")[0].strip()); bg.alpha_composite(im); im = bg
            im = im.convert("RGB")
            s = max(w / im.width, h / im.height)
            if s > 1.6: print(f"  cảnh báo: {p.name} nhỏ ({im.width}x{im.height}), phóng {s:.1f} lần sẽ mờ")
            cw, ch = w / s, h / s
            x0, y0 = max(0.0, (im.width - cw) / 2), max(0.0, (im.height - ch) * a.focus)
            k = min(1.3, max(1.0, 1 / s))  # giữ dư độ phân giải để phóng vào vẫn nét
            self.im = im.resize((round(w * k), round(h * k)), Image.LANCZOS, box=(x0, y0, min(im.width, x0 + cw), min(im.height, y0 + ch)))
            self.dur = None
        else:
            d = Path(tempfile.mkdtemp(dir=TMP))
            lim = ["-t", str(a.max_src)]
            vf = f"fps={a.fps}," if rate == 1 else f"fps={a.fps},minterpolate=fps={a.fps * rate}:mi_mode=mci:mc_mode=aobmc:vsbmc=1,"
            vf += f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}:(iw-{w})/2:(ih-{h})*{a.focus}"
            run(["ffmpeg", "-v", "error", "-ss", str(a.src_in), "-i", str(p), *lim, "-an", "-vf", vf, "-q:v", "2", str(d / "%06d.jpg")])
            self.files = sorted(d.iterdir())
            if not self.files: die(f"{p.name}: không đọc được khung hình (xem lại --src-in)")
            self.dur = len(self.files) / self.fps

    def _f(self, i):
        i = max(0, min(len(self.files) - 1, i)); k = self.files[i]
        if k not in Src.cache:
            if len(Src.cache) > 40: Src.cache.pop(next(iter(Src.cache)))
            Src.cache[k] = Image.open(k).convert("RGB")
        return Src.cache[k]

    def get(self, t=0, zoom=1.0, blend=False):
        if self.video:
            x = t * self.fps
            im = self._f(int(x + 1e-6))
            if blend and x % 1 > 0.05: im = Image.blend(im, self._f(int(x) + 1), x % 1)
        else:
            im = self.im
        if zoom <= 1.0001 and im.size == (self.w, self.h): return im.copy()
        z = max(zoom, 1.0); cw, ch = im.width / z, im.height / z
        x0, y0 = (im.width - cw) / 2, (im.height - ch) / 2
        return im.resize((self.w, self.h), BL, box=(x0, y0, x0 + cw, y0 + ch))


# ------------------------------------------------------------------ vẽ
def cam(im, w, h, scale=1.0, rot=0.0, dx=0.0, dy=0.0):
    """Máy quay ảo: phóng, xoay (độ), dời (tỉ lệ khung) quanh tâm."""
    r = math.radians(rot); c, s = math.cos(r) / scale, math.sin(r) / scale
    cx, cy = w / 2 + dx * w, h / 2 + dy * h
    return im.transform((w, h), Image.AFFINE, (c, s, w / 2 - c * cx - s * cy, -s, c, h / 2 + s * cx - c * cy), BL)


def cover_scale(w, h, rot):
    r = abs(math.radians(rot)); c, s = math.cos(r), math.sin(r)
    return max((w * c + h * s) / w, (w * s + h * c) / h)


def persp(quad, w, h):
    """Hệ số PERSPECTIVE đưa ảnh w x h vào 4 điểm quad (trên-trái, trên-phải, dưới-phải, dưới-trái)."""
    A, B = [], []
    for (x, y), (u, v) in zip(quad, ((0, 0), (w, 0), (w, h), (0, h))):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; B += [u, v]
    return np.linalg.solve(np.array(A, float), np.array(B, float))


def put_quad(bg, im, quad, shade=1.0):
    xs, ys = [p[0] for p in quad], [p[1] for p in quad]
    x0, y0 = max(0, math.floor(min(xs)) - 2), max(0, math.floor(min(ys)) - 2)
    x1, y1 = min(bg.width, math.ceil(max(xs)) + 2), min(bg.height, math.ceil(max(ys)) + 2)
    if x1 <= x0 or y1 <= y0: return
    im = im.convert("RGBA")
    tall = max(math.dist(quad[0], quad[3]), math.dist(quad[1], quad[2])); wide = max(math.dist(quad[0], quad[1]), math.dist(quad[3], quad[2]))
    k = max(tall / im.height, wide / im.width)
    if k < 0.7: im = im.resize((max(2, round(im.width * k * 1.2)), max(2, round(im.height * k * 1.2))), BL)
    if shade < 1:
        a = im.getchannel("A"); im = ImageEnhance.Brightness(im.convert("RGB")).enhance(shade); im.putalpha(a)
    pad = Image.new("RGBA", (im.width + 4, im.height + 4), (0, 0, 0, 0)); pad.paste(im, (2, 2))  # viền trong suốt để mép mịn
    q = [(x - x0, y - y0) for x, y in quad]
    try: co = persp(q, im.width, im.height)
    except np.linalg.LinAlgError: return
    co = [co[0] + 2 * co[6], co[1] + 2 * co[7], co[2] + 2, co[3] + 2 * co[6], co[4] + 2 * co[7], co[5] + 2, co[6], co[7]]
    out = pad.transform((x1 - x0, y1 - y0), Image.PERSPECTIVE, co, BL)
    bg.paste(out, (x0, y0), out)


def put(bg, im, cx, cy):
    bg.paste(im, (round(cx - im.width / 2), round(cy - im.height / 2)), im if im.mode == "RGBA" else None)


def glow(bg, mask, color):
    """Cộng ánh sáng màu theo mặt nạ xám (mask có thể nhỏ hơn khung)."""
    if mask.size != bg.size: mask = mask.resize(bg.size, BL)
    return ImageChops.screen(bg, Image.composite(Image.new("RGB", bg.size, color), Image.new("RGB", bg.size), mask))


def line_glow(size, pts, width, blur, gain=2.2):
    w, h = size; m = Image.new("L", (w // 3, h // 3))
    ImageDraw.Draw(m).line([(x / 3, y / 3) for x, y in pts], fill=255, width=max(1, round(width / 3)), joint="curve")
    b = m.filter(ImageFilter.GaussianBlur(blur / 3)).point(lambda v: min(255, int(v * gain)))
    return ImageChops.lighter(b, m)


def flash(im, p, color="#ffffff"):
    return im if p <= 0.004 else Image.blend(im, Image.new("RGB", im.size, color), clamp(p))


def rounded(size, r):
    m = Image.new("L", (size[0] * 2, size[1] * 2)); ImageDraw.Draw(m).rounded_rectangle((0, 0, size[0] * 2 - 1, size[1] * 2 - 1), r * 2, fill=255)
    return m.resize(size, Image.LANCZOS)


def nen(a, W, H):
    """Nền theo --bg: một màu, hoặc "màu trên,màu dưới" thành dải chuyển."""
    c = [Image.new("RGB", (1, 1), v.strip()).getpixel((0, 0)) for v in a.bg.split(",")]; g = Image.new("RGB", (1, H))
    g.putdata([tuple(round(p + (q - p) * y / max(1, H - 1)) for p, q in zip(c[0], c[-1])) for y in range(H)]); return g.resize((W, H))


def blurred(im, r, dark=1.0):
    s = im.resize((max(2, im.width // 6), max(2, im.height // 6)), BL).filter(ImageFilter.GaussianBlur(r / 6))
    s = s.resize(im.size, BC)
    return ImageEnhance.Brightness(s).enhance(dark) if dark != 1 else s


def font(a, size, path=None):
    for p in (path or a.font, "C:/Windows/Fonts/segoeuib.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        if p and os.path.exists(p): return ImageFont.truetype(p, max(6, round(size)))
        if p and p == (path or a.font): die(f"không thấy font {p}")
    die("không thấy font, thêm --font duong-dan.ttf")


def fit_font(a, text, maxw, maxh, lead=1.12):
    ls = text.split("\n"); f = font(a, 200)
    w = max(f.getlength(l) for l in ls) or 1
    return font(a, min(200 * maxw / w, maxh / len(ls) / lead))


def label(bg, a, text, cx, cy, size, color="#ffffff", alpha=1.0, maxw=0.9):
    if not text or alpha <= 0: return
    f = font(a, size)
    if f.getlength(text) > bg.width * maxw: f = font(a, size * bg.width * maxw / f.getlength(text))
    L = Image.new("RGBA", bg.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.text((cx, cy + size * .05), text, font=f, fill=(0, 0, 0, 150), anchor="mm"); L = L.filter(ImageFilter.GaussianBlur(size * .06))
    ImageDraw.Draw(L).text((cx, cy), text, font=f, fill=color, anchor="mm")
    if alpha < 1: L.putalpha(L.getchannel("A").point(lambda v: int(v * alpha)))
    bg.paste(L, (0, 0), L)


# ------------------------------------------------------------------ âm thanh
SR = 22050


def pcm(path, start=0, dur=None):
    if not Path(path).exists(): die(f"không thấy nhạc {path}")
    cmd = ["ffmpeg", "-v", "error", "-ss", str(start), *(["-t", str(dur)] if dur else []), "-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"]
    return np.frombuffer(run(cmd), "<i2").astype(np.float32) / 32768


def spectro(x, hop, n=2048):
    x = np.pad(x, (n // 2, n)); win = np.hanning(n); k = max(1, (len(x) - n) // hop)
    return np.stack([np.abs(np.fft.rfft(x[i * hop:i * hop + n] * win)) for i in range(k)])


def detect_beats(x):
    """Phách từ độ tăng phổ: tự tương quan tìm nhịp, quy hoạch động đặt phách."""
    hop = 256; S = np.log1p(spectro(x, hop, 1024) * 10); D = np.maximum(0, np.diff(S, axis=0, prepend=S[:1])); on = D.sum(1); low = D[:, 1:9].sum(1)  # trống trầm: quyết định phách hay nửa phách
    on = np.maximum(0, on - np.convolve(on, np.ones(43) / 43, "same")); on /= on.std() + 1e-9
    r = SR / hop; best, per = -1, 0
    for lag in np.arange(r * 60 / 185, r * 60 / 65, 0.25):
        sc = sum(np.interp(np.arange(len(on)) + m * lag, np.arange(len(on)), on, right=0) @ on / m for m in (1, 2, 4))
        sc *= math.exp(-0.5 * (math.log2(60 * r / lag / 120) / 0.9) ** 2)
        if sc > best: best, per = sc, lag
    score, back = on.copy(), np.full(len(on), -1)
    for i in range(int(per * 0.6), len(on)):
        j = np.arange(max(0, i - int(per * 1.6)), max(1, i - int(per * 0.6)))
        if len(j) == 0: continue
        v = score[j] - 60 * np.log((i - j) / per) ** 2; k = int(v.argmax())
        if v[k] > 0: score[i] += v[k]; back[i] = j[k]
    i = int(score[-int(per) - 1:].argmax()) + len(on) - int(per) - 1; b = []
    while i >= 0: b.append(i / r); i = back[i]
    b = b[::-1]; at = lambda sh: sum(low[max(0, int(x * r + sh) - 2):int(x * r + sh) + 3].max(initial=0) for x in b)
    if at(per / 2) > at(0) * 1.15: b = [max(0.0, x - per / 2 / r) for x in b]
    return 60 * r / per, b


def get_beats(a, dur=None):
    """Danh sách giây của phách: --beats (JSON), --bpm, hoặc dò từ --music."""
    if a.beats:
        d = json.loads(Path(a.beats).read_text("utf-8")); b = d if isinstance(d, list) else d.get("beats", [])
        b = [x["t"] if isinstance(x, dict) else float(x) for x in b]
        if len(b) < 2: die(f"{a.beats}: không có danh sách beats")
        return b
    if a.bpm: return [i * 60 / a.bpm for i in range(2000)]
    if a.music:
        bpm, b = detect_beats(pcm(a.music, a.music_in, 180)); print(f"  nhạc {bpm:.1f} BPM, phách đầu ở {b[0]:.2f}s (sai nhịp thì thêm --bpm)")
        step = 60 / bpm
        while b[0] - step > -0.06: b.insert(0, max(0.0, b[0] - step))
        while b[-1] < 600: b.append(b[-1] + step)
        return b
    print("  không có --music/ --bpm: dùng 120 BPM"); return [i * 0.5 for i in range(2000)]


def bands(a, dur, n):
    """n dải tần x số khung hình, 0-1, lên nhanh xuống chậm."""
    x = pcm(a.music, a.music_in, dur + 0.5); S = spectro(x, SR // a.fps if SR % a.fps == 0 else round(SR / a.fps))
    e = np.geomspace(45, 9000, n + 1) / (SR / 2048); out = []
    for lo, hi in zip(e, e[1:]): out.append(S[:, int(lo):max(int(lo) + 1, int(hi))].mean(1))
    B = np.log1p(np.array(out).T * 4); B /= np.percentile(B, 98, axis=0) + 1e-6; B = np.clip(B, 0, 1) ** 1.6
    for i in range(1, len(B)): B[i] = np.maximum(B[i], B[i - 1] * 0.82)
    return B


# ------------------------------------------------------------------ hiệu ứng
FX = {}


def fx(name, n, desc, use, sound, dur, extra=None):
    def deco(f): FX[name] = dict(fn=f, n=n, desc=desc, use=use, sound=sound, dur=dur, extra=extra or []); return f
    return deco


def need(a, lo, hi=None):
    if len(a.src) < lo or (hi and len(a.src) > hi): die(f"{a.fx}: cần {lo if hi == lo else f'{lo}-{hi}' if hi else f'ít nhất {lo}'} ảnh/ clip, đang có {len(a.src)}")


def mask_zoom(a, masks, when, src, t_zoom, dur):
    """Cảnh nhìn qua khuôn chữ rồi máy quay lao xuyên qua một nét chữ. masks: hàm i -> ảnh L gấp đôi cỡ khung."""
    W, H = a.w, a.h; last = masks(None); sm = last.resize((W // 2, H // 2), BL); n = 0
    while True:  # bào mòn dần để tìm chỗ nét chữ dày nhất
        nx = sm.filter(ImageFilter.MinFilter(3))
        if nx.getbbox() is None or nx.getextrema()[1] < 128: break
        sm, n = nx, n + 1
    ys, xs = np.nonzero(np.array(sm) >= 128); k = ((xs - W / 4) ** 2 + (ys - H / 4) ** 2).argmin()
    fx0, fy0 = xs[k] * 2.0, ys[k] * 2.0; S = math.hypot(W, H) / max(2, n * 2) * 0.75
    bgc = Image.new("RGB", (W, H), a.bg)

    def f(t):
        p = seg(t, t_zoom, dur - 0.12); m = last if p > 0 else masks(when(t))
        s = math.exp(math.log(S) * e_in(p) * 0.45 + math.log(S) * p * 0.55) if p else 1 + 0.04 * t / max(t_zoom, .1)
        if p: s *= 1.04
        q = clamp(math.log(s) / math.log(S) * 1.6) if p else 0
        cx, cy = mix(W / 2, fx0, q), mix(H / 2, fy0, q)  # điểm nhìn trượt dần vào nét chữ
        ox, oy = W / 2, H / 2
        mm = m.transform((W, H), Image.AFFINE, (2 / s, 0, 2 * (cx - ox / s), 0, 2 / s, 2 * (cy - oy / s)), BL)
        if s > 2: mm = mm.point(lambda v: int(clamp((v - 128) * min(s / 2, 12) + 128, 0, 255)))
        fr = src.get(t, 1.25 - 0.25 * e_io(clamp(t / dur)))
        return fr if p >= 1 else Image.composite(fr, bgc, mm)
    return f


@fx("textfill", 1, "Cảnh nằm trong chữ, chữ hiện từng ký tự rồi máy quay lao xuyên vào cảnh", "mở đầu vlog, giới thiệu địa điểm", "gõ phím khi hiện chữ, whoosh + impact khi lao vào", 3.5,
    [("--text", dict(required=True, help="chữ, \\n để xuống dòng"))])
def fx_textfill(a):
    need(a, 1, 1); W, H = a.w, a.h; txt = a.text.replace("\\n", "\n"); ls = txt.split("\n")
    f = fit_font(a, txt, W * 1.72, H * 1.1); asc, desc = f.getmetrics(); lh = (asc + desc) * 0.98; n = len(txt.replace("\n", "")); memo = {}

    def mk(i):
        i = n if i is None else i
        if i not in memo:
            m = Image.new("L", (W * 2, H * 2)); d = ImageDraw.Draw(m); left = i
            for k, l in enumerate(ls):
                d.text((W - f.getlength(l) / 2, H + (k - len(ls) / 2) * lh), l[:max(0, left)], font=f, fill=255); left -= len(l)
            memo[i] = m
        return memo[i]
    D = a.dur; tz = D * 0.55; step = min(0.12, D * 0.35 / n)
    return D, mask_zoom(a, mk, lambda t: min(n, 1 + int(t / step)), Src(a.src[0], W, H, a), tz, D), lambda t: t > tz + (D - tz) * .4


@fx("counter", 1, "Số (năm, tiền, số khách) chạy từ A đến B, cảnh nằm trong số, cuối lao vào cảnh", "nhìn lại năm cũ, cột mốc thương hiệu", "tích tắc theo số, impact ở số cuối", 4.0,
    [("--from", dict(dest="lo", type=int, required=True)), ("--to", dict(dest="hi", type=int, required=True)), ("--suffix", dict(default="", help="ví dụ %%, +, K"))])
def fx_counter(a):
    need(a, 1, 1); W, H = a.w, a.h; big = max((f"{v}{a.suffix}" for v in (a.lo, a.hi)), key=len); f = fit_font(a, big, W * 1.6, H * 1.0); memo = {}

    def mk(v):
        v = a.hi if v is None else v
        if v not in memo:
            m = Image.new("L", (W * 2, H * 2)); s = f"{v}{a.suffix}"; d = ImageDraw.Draw(m)
            cw = max(f.getlength(c) for c in "0123456789"); ws = [cw if c.isdigit() else f.getlength(c) for c in s]; x = W - sum(ws) / 2
            for c, w in zip(s, ws): d.text((x + w / 2, H), c, font=f, fill=255, anchor="mm"); x += w  # chữ số rộng bằng nhau, không rung
            if len(memo) > 60: memo.clear()
            memo[v] = m
        return memo[v]
    D = a.dur; tc, tz = D * 0.55, D * 0.66
    return D, mask_zoom(a, mk, lambda t: round(mix(a.lo, a.hi, 1 - (1 - clamp(t / tc)) ** 2.2)), Src(a.src[0], W, H, a), tz, D), lambda t: t > tz + (D - tz) * .4


@fx("curved", 3, "Dải ảnh uốn cong như màn hình vòm, trượt ngang liên tục", "album kỷ niệm, giới thiệu nhiều sản phẩm, vlog", "nhạc nền; whoosh nhẹ lúc vào", 5.0,
    [("--title", dict(default="")), ("--sub", dict(default="")), ("--speed", dict(type=float, default=0.45, help="số bề ngang khung mỗi giây")), ("--band", dict(type=float, default=None, help="chiều cao dải, tỉ lệ khung"))])
def fx_curved(a):
    need(a, 2); W, H = a.w, a.h; hb = round(H * (a.band or (0.42 if H > W else 0.62))); iw = round(hb * (0.8 if H > W else 1.25)); gap = round(W * 0.02)
    ss = [Src(s, iw, hb, a) for s in a.src]; tot = len(ss) * (iw + gap); reps = math.ceil(W * 1.2 / tot) + 1
    bend = 0.42; pad = round(H / 2 - hb / 2) + 10; strip = Image.new("RGB", (tot * reps, hb + 2 * pad), a.bg)

    def fill(t):
        for i, s in enumerate(ss):
            if t == 0 or s.video:
                im = s.get(t)
                for r in range(reps): strip.paste(im, (r * tot + i * (iw + gap), pad))
    fill(0)

    def f(t):
        if t: fill(t)
        intro = e_out(seg(t, 0, 0.7)); off = (t * a.speed * W + (1 - intro) * -W * 1.2) % tot; mesh = []; step = 12
        u = lambda x: (x - W / 2) * (1 - 0.10 * (2 * x / W - 1) ** 2) + W / 2 + W * .06  # nén ngang nhẹ về hai mép
        s = lambda x: 1 + bend * (2 * x / W - 1) ** 2
        for x in range(0, W, step):
            x1 = min(W, x + step); c = strip.height / 2; l, r = H / 2 / s(x), H / 2 / s(x1)
            mesh.append(((x, 0, x1, H), (u(x) + off, c - l, u(x) + off, c + l, u(x1) + off, c + r, u(x1) + off, c - r)))
        im = strip.transform((W, H), Image.MESH, mesh, BL)
        label(im, a, a.title, W / 2, H * (.16 if H > W else .075), W * .075 if H > W else H * .075, alpha=e_out(seg(t, .3, .8)))
        label(im, a, a.sub, W / 2, H * .215 if H > W else H * .145, W * .036 if H > W else H * .035, "#d8d8d8", e_out(seg(t, .5, 1)))
        return im
    return a.dur, f, lambda t: t < .5


def parse_lyrics(p):
    s = Path(p).read_text("utf-8-sig"); L = []
    if "-->" in s:
        for b in re.split(r"\n\s*\n", s.replace("\r", "")):
            m = re.search(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->", b)
            if m: L.append((int(m[1]) * 3600 + int(m[2]) * 60 + int(m[3]) + int(m[4]) / 1000, " ".join(b[b.index("-->"):].split("\n")[1:]).strip()))
    else:
        for l in s.splitlines():
            for m in re.finditer(r"\[(\d+):(\d+(?:\.\d+)?)\]", l): L.append((int(m[1]) * 60 + float(m[2]), re.sub(r"\[.*?\]", "", l).strip()))
    if not L: die(f"{p}: không đọc được lời (cần .lrc hoặc .srt)")
    return sorted(L)


@fx("player", 1, "Trình phát nhạc: đĩa than xoay mang ảnh bìa, tên bài, lời chạy theo nhạc, thanh tiến trình", "video nhạc, lời bài hát, lời nhắn trên nền nhạc", "chính bài nhạc (--music)", 8.0,
    [("--title", dict(default="")), ("--artist", dict(default="")), ("--lyrics", dict(default=None, help="tệp .lrc hoặc .srt")), ("--accent", dict(default="#FFD54A"))])
def fx_player(a):
    need(a, 1, 1); W, H = a.w, a.h; P = H > W; R = round((W * .37) if P else H * .33); cx, cy = (W / 2, H * .31) if P else (W * .27, H * .5)
    bg_s = Src(a.src[0], W, H, a); cov = Src(a.src[0], R, R, a); L = parse_lyrics(a.lyrics) if a.lyrics else []
    N = R * 2; yy, xx = np.mgrid[0:N, 0:N] - R + .5; d = np.hypot(xx, yy); th = np.arctan2(yy, xx)
    g = 20 + 7 * np.sin(d * 1.1) + 46 * np.clip(np.cos(2 * th + .6), 0, 1) ** 9; disc = Image.fromarray(np.clip(g, 0, 255).astype("uint8")).convert("RGB")
    ma = Image.fromarray((np.clip(R - 1 - d, 0, 1) * 255).astype("uint8"))
    cm = Image.new("L", (R * 2, R * 2)); ImageDraw.Draw(cm).ellipse((0, 0, R * 2 - 1, R * 2 - 1), fill=255); cm = cm.resize((R, R), Image.LANCZOS)
    tx = cx if P else W * .72; u = W if P else H * .9
    total = a.dur
    if a.music:
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.music], capture_output=True, text=True); total = float(r.stdout or a.dur)
    still = None if bg_s.video else blurred(bg_s.get(), W * .05, .42)

    def f(t):
        im = (still or blurred(bg_s.get(t), W * .05, .42)).copy(); k = e_back(seg(t, 0, .6)) * .999 + .001
        sh = Image.new("L", im.size); ImageDraw.Draw(sh).ellipse((cx - R, cy - R + R * .08, cx + R, cy + R * 1.08), fill=150); sh = blurred(sh, R * .12)
        im.paste("#000000", (0, 0), sh)
        c = cov.get(t).rotate(-t * 60, BL); dk = disc.copy(); dk.paste(c, (R // 2, R // 2), cm)
        dr = ImageDraw.Draw(dk); dr.ellipse((R - R * .05, R - R * .05, R + R * .05, R + R * .05), fill="#101010", outline="#cccccc", width=2)
        dk.putalpha(ma)
        if k < .995: dk = dk.resize((max(2, round(N * k)),) * 2, BL)
        put(im, dk, cx, cy)
        y = .535 if P else .27
        label(im, a, a.title, tx, H * y, u * .062, alpha=seg(t, .3, .7), maxw=.86 if P else .48); label(im, a, a.artist, tx, H * (y + (.035 if P else .075)), u * .036, "#cfcfcf", seg(t, .4, .8), maxw=.8 if P else .48)
        if L:
            i = bisect.bisect_right([x[0] for x in L], t + a.music_in) - 1; q = e_io(seg(t + a.music_in - (L[i][0] if i >= 0 else 0), 0, .3)) if i >= 0 else 1
            gp = H * (.043 if P else .095); y0 = H * (.655 if P else .56)
            for j in range(i - 2, i + 3):
                if not 0 <= j < len(L): continue
                o = j - i + (1 - q); near = clamp(1 - abs(o)); al = clamp(1.9 - abs(o)) * (.45 + .55 * near)
                col = Image.blend(Image.new("RGB", (1, 1), "#e8e8e8"), Image.new("RGB", (1, 1), a.accent), near).getpixel((0, 0))
                label(im, a, L[j][1], tx, y0 + o * gp, u * mix(.038, .052, near), "#%02x%02x%02x" % col, al, .88 if P else .48)
        d2 = ImageDraw.Draw(im); bw = W * (.36 if P else .21); by = H * (.765 if P else .80); p = clamp((t + a.music_in) / total); h = max(2, u * .004)
        d2.rounded_rectangle((tx - bw, by - h, tx + bw, by + h), h, fill="#8a8a8a"); d2.rounded_rectangle((tx - bw, by - h, tx - bw + 2 * bw * p, by + h), h, fill="#ffffff")
        r = u * .011; x = tx - bw + 2 * bw * p; d2.ellipse((x - r, by - r, x + r, by + r), fill="#ffffff")
        ff = font(a, u * .026); mm = lambda s: f"{int(s // 60)}:{int(s % 60):02d}"
        d2.text((tx - bw, by + u * .02), mm(t + a.music_in), font=ff, fill="#dddddd"); d2.text((tx + bw, by + u * .02), mm(total), font=ff, fill="#dddddd", anchor="ra")
        return im
    return a.dur, f, None


@fx("wave", 1, "Sóng nhạc: vòng tần số quanh ảnh tròn + cột nhảy dưới đáy, nền giật theo tiếng trầm", "video nhạc, podcast, ra mắt bài hát", "chính bài nhạc (--music, bắt buộc)", 8.0,
    [("--title", dict(default="")), ("--artist", dict(default="")), ("--accent", dict(default="#FF5CA8")), ("--accent2", dict(default="#6FE3FF"))])
def fx_wave(a):
    need(a, 1, 1); W, H = a.w, a.h
    if not a.music: die("wave: cần --music")
    N = 64; B = bands(a, a.dur, N); bg_s = Src(a.src[0], W, H, a); u = min(W, H); R = u * .23; cx, cy = W / 2, H * (.42 if H > W else .44); cov = Src(a.src[0], round(R * 2), round(R * 2), a)
    cm = rounded(cov.get().size, R); c1, c2 = (np.array(Image.new("RGB", (1, 1), c).getpixel((0, 0)), float) for c in (a.accent, a.accent2)); still = None if bg_s.video else blurred(bg_s.get(), W * .02, .5)
    col = lambda p: tuple(int(v) for v in mix(c1, c2, p))

    def f(t):
        v = B[min(len(B) - 1, int(t * a.fps + .5))]; bass = float(v[:8].mean())
        im = cam(still or blurred(bg_s.get(t), W * .02, .5), W, H, 1.04 + .05 * bass); L = Image.new("RGB", (W, H)); d = ImageDraw.Draw(L); lw = max(2, round(u * .0075)); r0 = R * (1.04 + .06 * bass)
        for i in range(N * 2):  # đối xứng hai bên
            k = i if i < N else 2 * N - 1 - i; th = math.pi / 2 + math.pi * (i + .5) / N; l = u * (.008 + .13 * float(v[k])); c, s = math.cos(th), math.sin(th)
            d.line((cx + c * (r0 + u * .018), cy + s * (r0 + u * .018), cx + c * (r0 + u * .018 + l), cy + s * (r0 + u * .018 + l)), fill=col(k / N), width=lw)
        base, bw = H * (.80 if H > W else .95), W * .86 / N
        for i in range(N):
            x = W * .07 + i * bw; h = H * (.004 + .065 * float(v[i])); d.rounded_rectangle((x, base - h, x + bw * .62, base), min(bw * .25, h * .3), fill=col(i / N))
        d.ellipse((cx - r0, cy - r0, cx + r0, cy + r0), outline="#ffffff", width=lw)
        im = ImageChops.screen(ImageChops.screen(im, blurred(L, u * .022)), L); c = cov.get(t)
        z = round(R * 2 * (1 + .05 * bass)); c = c.resize((z, z), BL); c.putalpha(cm.resize((z, z), BL)); put(im, c, cx, cy)
        label(im, a, a.title, cx, H * (.64 if H > W else .80), u * .065); label(im, a, a.artist, cx, H * (.678 if H > W else .865), u * .036, "#d5d5d5")
        return im
    return a.dur, f, None


@fx("colorpop", 1, "Đen trắng bừng màu: vòng sáng lan từ một điểm, đi tới đâu màu hiện tới đó", "giới thiệu từng sản phẩm, trước/ sau, cảnh cảm xúc", "riser ngắn rồi ding/ impact lúc bừng", 2.0,
    [("--at", dict(type=float, default=None, help="giây bừng màu trong mỗi cảnh")), ("--cx", dict(type=float, default=.5)), ("--cy", dict(type=float, default=.5)), ("--accent", dict(default="#FFD98A"))])
def fx_colorpop(a):
    need(a, 1); W, H = a.w, a.h; ss = [Src(s, W, H, a) for s in a.src]; D = a.dur; at = D * .3 if a.at is None else a.at
    yy, xx = np.mgrid[0:H // 4, 0:W // 4]; d = np.hypot(xx - a.cx * W / 4, yy - a.cy * H / 4).astype(np.float32); far = float(d.max()); w = W / 4

    def f(t):
        i = min(len(ss) - 1, int(t / D + 1e-6)); u = t - i * D; s = ss[i]; p = seg(u, at, min(D, at + .75)); im = s.get(u, 1.0 + .06 * u / D + .05 * (1 - e_out(seg(u, 0, .25))))
        if p >= 1: return im
        g = ImageEnhance.Brightness(ImageOps.autocontrast(im.convert("L"), .5)).enhance(.82).convert("RGB")
        r0 = seg(u, 0, at) * w * .03
        if p <= 0 and r0 < .5: return g
        r = r0 + e_io(p) * (far + w * .2); m = Image.fromarray((np.clip((r - d) / (w * .05), 0, 1) * 255).astype("uint8")).resize((W, H), BL)
        ring = np.exp(-((d - r) / (w * (.02 + .05 * p))) ** 2) * (1 - p * .6) + .5 * np.exp(-((d - r) / (w * .12)) ** 2) * (1 - p)
        return glow(Image.composite(im, g, m), Image.fromarray((np.clip(ring, 0, 1) * 255).astype("uint8")), a.accent)
    return D * len(ss), f, None


def halves(W, H, pts):
    out = []
    for up in (True, False):
        m = Image.new("L", (W, H)); ImageDraw.Draw(m).polygon(pts + ([(W * 2, -H), (-W, -H)] if up else [(W * 2, H * 2), (-W, H * 2)]), fill=255); out.append(m)
    return out


@fx("slice", 2, "Nhát chém: vệt sáng quét chéo, khung hình bị cắt đôi trượt ra lộ cảnh sau", "chuyển cảnh mạnh, video võ thuật, thời trang, đồ ăn", "tiếng kiếm/ whoosh nhanh, rồi impact", 1.6,
    [("--angle", dict(type=float, default=-24)), ("--accent", dict(default="#BFE8FF"))])
def fx_slice(a):
    need(a, 2, 2); W, H = a.w, a.h; A, B = (Src(s, W, H, a) for s in a.src); D = a.dur; r = math.radians(a.angle); L = math.hypot(W, H); ux, uy = math.cos(r), math.sin(r); c = (W / 2, H / 2)
    P = lambda k: (c[0] + ux * L * k, c[1] + uy * L * k); up, dn = halves(W, H, [P(-1.5), P(1.5)]); t1 = D * .3; t2 = t1 + .12

    def f(t):
        b = B.get(max(0, t - t1), 1.12 - .12 * e_out(seg(t, t2, D)))
        if t < t2:
            im = A.get(t)
            if t > t1:
                p = e_io(seg(t, t1, t2)); im = glow(im, line_glow((W, H), [P(-.6), P(-.6 + 1.2 * p)], W * .008, W * .03), a.accent); ImageDraw.Draw(im).line([P(-.6), P(-.6 + 1.2 * p)], fill="#ffffff", width=max(2, W // 180))
            return im
        p = seg(t, t2, min(D, t2 + .62)); im = b
        if p < 1:
            k = e_in(p) * .75 + .02 * e_out(clamp(p * 5)); fa = A.get(t)
            for m, s in ((up, -1), (dn, 1)):
                ox, oy = (ux * s * .55 - uy * s * .9) * k * L, (uy * s * .55 + ux * s * .9) * k * L
                im.paste(fa, (round(ox), round(oy)), m)
            im = flash(im, .45 * (1 - seg(t, t2, t2 + .12)), a.accent)
        return im
    return D, f, lambda t: t1 < t < t2 + .6


@fx("tear", 2, "Xé giấy: cảnh đầu nứt sáng rồi rách toạc, mép giấy trắng, lộ cảnh sau", "mở hộp, công bố, trước/ sau", "lách tách khi nứt, tiếng xé giấy + impact", 2.2,
    [("--angle", dict(type=float, default=-22)), ("--accent", dict(default="#FFC94A")), ("--no-crack", dict(action="store_true", help="bỏ vết nứt sáng"))])
def fx_tear(a):
    need(a, 2, 2); W, H = a.w, a.h; A, B = (Src(s, W, H, a) for s in a.src); rng = np.random.default_rng(a.seed); r = math.radians(a.angle); n = 70; amp = W * .032
    x = np.linspace(-.06 * W, 1.06 * W, n); y = H / 2 + (x - W / 2) * math.tan(r); x = x + rng.uniform(-.5, .5, n) * amp; y = y + rng.uniform(-1, 1, n) * amp; pts = list(zip(x, y))
    up, dn = halves(W, H, pts); e = rng.uniform(.012, .028, n) * W; parts = [(up, halves(W, H, list(zip(x, y - e)))[0]), (dn, halves(W, H, list(zip(x, y + e)))[1])]
    D = a.dur; t1 = D * .42; tc = D * .18; big = cover_scale(W, H, 1.2) + .03
    lines = [line_glow((W, H), pts[:max(2, int(n * k))], W * .008, W * .03) for k in (.3, .5, .75, 1)]

    def f(t):
        if t < t1:
            j = seg(t, tc, t1); sh = math.sin(t * 95) * .006 * (1 if j else 0) * (1 - j * .4); im = cam(A.get(t, 1.0), W, H, big, sh * 90, sh)
            return glow(im, lines[min(3, int(j * 4))], a.accent) if j and not a.no_crack else im
        p = seg(t, t1, min(D, t1 + .75)); im = B.get(t - t1, 1.12 - .12 * e_out(seg(t, t1, D)))
        if p < 1:
            fa = cam(A.get(t), W, H, big); k = .03 * e_out(clamp(p * 6)) + e_in(p) * 1.05
            for (edge, core), s in zip(parts, (-1, 1)):
                pc = Image.new("RGB", (W, H), "#FFF6EA"); pc.paste(fa, (0, 0), core); rot = -14 * e_in(p)
                if abs(rot) > .05: pc, m = pc.rotate(rot, BL), edge.rotate(rot, BL)
                else: m = edge
                o = (round(s * W * .42 * k), round(s * H * .8 * k)); sh = Image.new("L", (W, H)); sh.paste(m.point(lambda v: v * 110 // 255), (o[0], o[1] + round(W * .012 * s * -1)))
                im.paste("#000000", (0, 0), blurred(sh, W * .02)); im.paste(pc, o, m)
        return im
    return D, f, lambda t: t1 + .1 < t < t1 + .75


@fx("cube", 1, "Khối lập phương 3D xoay, mỗi mặt một ảnh/ clip, cạnh phát sáng, nền mờ", "giới thiệu 3-4 sản phẩm, trang cá nhân", "whoosh mỗi lần đổi mặt", 6.0, [("--accent", dict(default="#8FD3FF"))])
def fx_cube(a):
    need(a, 1); W, H = a.w, a.h; S = round(min(W, H) * .62); ss = [Src(s, S, S, a) for s in a.src]; bgs = [blurred(Src(s, W, H, a).get(), W * .04, .45) if a.bg == "#000000" else nen(a, W, H) for s in a.src]; n = max(4, len(ss)); n = n if n % 1 == 0 else 4; D = a.dur; sd = D / n; F = min(W, H) * 2.1

    def f(t):
        i = min(n - 1, int(t / sd)); ang = i + e_io(seg(t - i * sd, sd * .45, sd)) * (1 if i < n - 1 else 0); k = e_io(seg(t - i * sd, sd * .45, sd)) if i < n - 1 else 0
        im = Image.blend(bgs[i % len(ss)], bgs[(i + 1) % len(ss)], k); z0 = mix(.35, 1, e_back(seg(t, 0, .6))) * (1 - .10 * math.sin(math.pi * k)); ry = -ang * math.pi / 2 + .42 * math.cos(t * 1.1) * .6 + (1 - e_out(seg(t, 0, .7))) * 2.5; rx = .30 + .05 * math.sin(t * 1.4); h = S / 2

        def pr(x, y, z):
            x, z = x * math.cos(ry) + z * math.sin(ry), -x * math.sin(ry) + z * math.cos(ry); y, z = y * math.cos(rx) - z * math.sin(rx) * -1, -y * math.sin(rx) + z * math.cos(rx)
            q = F / (F - z * z0) * z0; return (W / 2 + x * q, H * .47 + y * q), z
        faces = []; V = lambda q: [pr(*p) for p in q]
        for s4 in range(4):
            th = s4 * math.pi / 2; c, s = math.cos(th), math.sin(th); R = lambda x, y, z: (x * c + z * s, y, -x * s + z * c)
            j = i + ((s4 - i) % 4); j = j - 4 if j > i + 2 else j  # mặt sắp hiện mang ảnh kế tiếp
            faces.append((V([R(-h, -h, h), R(h, -h, h), R(h, h, h), R(-h, h, h)]), ss[j % len(ss)].get(t)))
        dark = ImageEnhance.Brightness(ss[i % len(ss)].get(t)).enhance(.4)
        faces += [(V([(-h, -h, -h), (h, -h, -h), (h, -h, h), (-h, -h, h)]), dark), (V([(-h, h, h), (h, h, h), (h, h, -h), (-h, h, -h)]), dark)]
        edge = Image.new("L", (W, H)); de = ImageDraw.Draw(edge)
        for v, tex in sorted(faces, key=lambda q: sum(p[1] for p in q[0])):
            q = [p[0] for p in v]; area = (q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[1][1] - q[0][1]) * (q[2][0] - q[0][0])
            if area <= 0: continue
            put_quad(im, tex, q, clamp(.45 + .6 * abs(area) / (S * S * z0 * z0))); de.line(q + q[:1], fill=235, width=max(2, W // 300), joint="curve")
        return ImageChops.screen(glow(im, blurred(edge, W * .02).point(lambda v: min(255, v * 2)), a.accent), Image.merge("RGB", (edge,) * 3))
    return D, f, lambda t: t < .6 or (t % sd) > sd * .55


@fx("cards", 2, "Thẻ bài: các lá úp bay vào, lật lần lượt lộ ảnh, lá cuối phóng đầy khung", "chọn mẫu, tiết lộ sản phẩm, thực đơn, thành viên", "tiếng lật thẻ mỗi lá, impact khi phóng", 5.0,
    [("--accent", dict(default="#D9A441")), ("--back", dict(default="#1B1420", help="màu lưng thẻ")), ("--mark", dict(default="?", help="chữ trên lưng thẻ"))])
def fx_cards(a):
    need(a, 2, 9); W, H = a.w, a.h; n = len(a.src); cols = ({2: 2, 4: 2}.get(n, 3) if H > W else min(n, 5)); rows = math.ceil(n / cols); g = .03 * W
    cw = min((W * .92 - g * (cols - 1)) / cols, (H * .68 - g * (rows - 1)) / rows / 1.45); ch = cw * 1.45; w2, h2 = round(cw * 1.6), round(ch * 1.6); rad = round(w2 * .07); mk = rounded((w2, h2), rad)

    def frame(im):
        im = im.resize((w2, h2)); ImageDraw.Draw(im).rounded_rectangle((3, 3, w2 - 4, h2 - 4), rad, outline=a.accent, width=max(3, w2 // 45)); im.putalpha(mk); return im
    ss = [Src(s, w2, h2, a) for s in a.src]; bk = Image.new("RGB", (w2, h2), a.back); d = ImageDraw.Draw(bk)
    for k in range(-h2, w2 + h2, round(w2 * .12)): d.line((k, 0, k + h2, h2), fill=ImageChops.blend(Image.new("RGB", (1, 1), a.back), Image.new("RGB", (1, 1), a.accent), .28).getpixel((0, 0)), width=3); d.line((k, h2, k + h2, 0), fill=ImageChops.blend(Image.new("RGB", (1, 1), a.back), Image.new("RGB", (1, 1), a.accent), .28).getpixel((0, 0)), width=3)
    r = w2 * .24; d.ellipse((w2 / 2 - r, h2 / 2 - r, w2 / 2 + r, h2 / 2 + r), fill=a.back, outline=a.accent, width=max(3, w2 // 60)); d.text((w2 / 2, h2 / 2), a.mark, font=font(a, r * 1.1), fill=a.accent, anchor="mm"); bk = frame(bk)
    full = Src(a.src[-1], W, H, a); bg = blurred(full.get(), W * .06, .28) if a.bg == "#000000" else nen(a, W, H); D = a.dur; tf = .75; per = max(.16, (D - tf - 1.5) / n); tz = D - .95; pos = []
    for i in range(n):
        rw, cl = divmod(i, cols); cnt = min(cols, n - rw * cols); pos.append((W / 2 + (cl - (cnt - 1) / 2) * (cw + g), H * .48 + (rw - (rows - 1) / 2) * (ch + g)))

    def f(t):
        im = bg.copy(); z = e_io(seg(t, tz, tz + .5))
        for i in sorted(range(n), key=lambda i: i == n - 1):
            p = e_back(seg(t, i * .07, i * .07 + .45)); x, y = pos[i]; y = mix(H * 1.3, y, p); rot = math.radians(mix(40 * (-1) ** i, 0, p)); fl = e_io(seg(t, tf + i * per, tf + i * per + .38)); th = math.pi * (1 - fl); s = 1 + .16 * math.sin(math.pi * fl); w, h = cw * s, ch * s
            if i == n - 1 and z: x, y, w, h = mix(x, W / 2, z), mix(y, H / 2, z), mix(w, max(W, H / 1.45) * 1.02, z), mix(h, max(H, W * 1.45) * 1.02, z)
            face = math.cos(th) > 0; q = []; F = W * 1.6
            for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                X, Y, Z = sx * w / 2 * abs(math.cos(th)), sy * h / 2, sx * w / 2 * math.sin(th) * (1 if face else -1); k = F / (F - Z); X, Y = X * k, Y * k; q.append((x + X * math.cos(rot) - Y * math.sin(rot), y + X * math.sin(rot) + Y * math.cos(rot)))
            if abs(math.cos(th)) > .03: put_quad(im, frame(ss[i].get(t)) if face else bk, q, .55 + .45 * abs(math.cos(th)))
        if z > .6: im = Image.blend(im, full.get(t), seg(z, .6, 1))
        return im
    return D, f, lambda t: t < .6 or t > tz


@fx("speedramp", 1, "Nhanh chậm theo phách: lao nhanh đúng phách rồi chậm lại; tua tới - lui; hoặc đảo ngược slow", "cảnh quay thật: đi đường, thể thao, rót nước, xoay sản phẩm", "nhạc có trống rõ (--music)", 6.0,
    [("--mode", dict(choices=["ramp", "boomerang", "reverse"], default="ramp")), ("--every", dict(type=int, default=2, help="số phách mỗi nhịp nhanh - chậm")), ("--speed", dict(type=float, default=1.0, help="tốc độ trung bình so với gốc")),
     ("--power", dict(type=float, default=2.6, help="độ gắt 1-4")), ("--smooth", dict(action="store_true", help="nội suy khung hình cho đoạn chậm (dựng lâu hơn nhiều)"))])
def fx_speedramp(a):
    need(a, 1, 1); s = Src(a.src[0], a.w, a.h, a, 3 if a.smooth else 1)
    if not s.video: die("speedramp: cần clip, không phải ảnh")
    b = [x for x in get_beats(a)[::a.every]]
    if b[0] > .02: b.insert(0, 0.0)
    if a.mode in ("ramp", "reverse") and s.dur < a.dur * a.speed - .1: print(f"  cảnh báo: clip {s.dur:.1f}s, cần {a.dur * a.speed:.1f}s; đoạn cuối sẽ đứng hình - giảm --speed hoặc --dur")

    def src_t(t):
        i = max(0, bisect.bisect_right(b, t + 1e-6) - 1); L = b[i + 1] - b[i]; p = clamp((t - b[i]) / L)
        if a.mode == "ramp": return (b[i] + L * (1 - (1 - p) ** a.power)) * a.speed
        if a.mode == "reverse": return max(0.0, s.dur - (b[i] + L * (1 - (1 - p) ** a.power)) * a.speed)
        k = i // 2 * (b[1] - b[0]) * a.speed * .5; k %= max(.1, s.dur - L * a.speed); q = e_io(p); return k + L * a.speed * (q if i % 2 == 0 else 1 - q)

    def f(t):
        i = max(0, bisect.bisect_right(b, t + 1e-6) - 1); u = t - b[i]; im = s.get(src_t(t), 1 + .05 * math.exp(-u * 7), blend=True)
        return flash(im, .16 * math.exp(-u * 16)) if i else im
    return a.dur, f, None


@fx("beatcut", 2, "Cắt ảnh/ clip đúng phách với chuyển cảnh giật, xoay, đẩy, zoom, chớp", "album kỷ niệm, recap, giới thiệu nhanh nhiều ảnh", "nhạc có trống rõ (--music)", 0,
    [("--style", dict(choices=["mix", "zoom", "spin", "push", "shake", "flash"], default="mix")), ("--every", dict(type=int, default=2, help="số phách mỗi ảnh"))])
def fx_beatcut(a):
    need(a, 2); W, H = a.w, a.h; ss = [Src(s, W, H, a) for s in a.src]; b = get_beats(a)[::a.every]
    if b[0] > .02: b.insert(0, 0.0)
    D = a.dur or b[len(ss)]; ST = ["zoom", "spin", "push", "shake"]; st = lambda i: ST[i % 4] if a.style == "mix" else a.style; T = min(.18, (b[1] - b[0]) * .3); SP = 34

    def f(t):
        i = max(0, bisect.bisect_right(b, t + 1e-6) - 1); u, left = t - b[i], b[i + 1] - t; s = ss[i % len(ss)]; z = 1 + .05 * u / (b[i + 1] - b[i]); im = s.get(u, 1); inn = 1 - e_out(clamp(u / (T * 1.8))) if i else 0; out = e_in(clamp(1 - left / T)) if t + left < D - .01 else 0
        k_in, k_out = st(i - 1), st(i); sc, rot, dx, dy, fl = z, 0.0, 0.0, 0.0, 0.0
        if out:
            if k_out == "zoom": sc *= 1 + .9 * out
            if k_out == "spin": rot = SP * out
        if inn:
            if k_in == "zoom": sc *= 1 + .55 * inn
            if k_in == "spin": rot = -SP * inn
            if k_in == "shake": q = inn * .05; dx, dy, rot = q * math.sin(u * 80), q * math.cos(u * 67), 60 * q * math.sin(u * 55); sc *= 1 + 2.4 * q + .02
            if k_in == "flash": fl = inn * .8; sc *= 1 + .06 * inn
        im = cam(im, W, H, sc * (cover_scale(W, H, rot) if rot else 1), rot, dx, dy)
        if inn and k_in == "push":  # ảnh cũ bị đẩy ra cùng lúc
            c = Image.new("RGB", (W, H)); o = round(inn * W); d = 1 if i % 2 else -1; c.paste(im, (o * d, 0)); c.paste(cam(ss[(i - 1) % len(ss)].get(u + b[i] - b[i - 1]), W, H, 1.05), ((o - W) * d, 0)); im = c
        return flash(im, fl)
    cuts = b[1:]
    return D, f, lambda t: any(-T < t - c < T * 1.6 for c in cuts[max(0, bisect.bisect(cuts, t) - 1):bisect.bisect(cuts, t) + 1])


@fx("orbit", 1, "Dải chữ chạy vòng quanh chủ thể, khuất sau lưng", "nhấn tên sản phẩm, câu chúc, thông điệp ngắn", "shimmer/ whoosh nhẹ lúc chữ bung ra", 3.0,
    [("--subject", dict(required=True, help="PNG tách nền, cùng khung với ảnh nền")), ("--text", dict(required=True)), ("--cx", dict(type=float, default=.5)), ("--cy", dict(type=float, default=.55)), ("--radius", dict(type=float, default=.4, help="bán kính, tỉ lệ bề ngang")),
     ("--tilt", dict(type=float, default=.2, help="độ dẹt 0.05-0.5")), ("--repeat", dict(type=int, default=0, help="số lần lặp câu, 0 = tự tính")), ("--size-text", dict(type=float, default=.09)), ("--turn", dict(type=float, default=.33, help="vòng mỗi giây")), ("--accent", dict(default="#FFD54A")), ("--stroke", dict(default="#1A0F2E"))])
def fx_orbit(a):
    need(a, 1, 1); W, H = a.w, a.h; bg = Src(a.src[0], W, H, a); sub = subject(a, W, H); fs = W * a.size_text; fo = font(a, fs); R0 = W * a.radius; one = a.text.strip() + "  •  "; rep = a.repeat or max(1, round(2 * math.pi * R0 / fo.getlength(one))); txt = one * rep; adv = [fo.getlength(c) for c in txt]; tot = sum(adv); fit = 2 * math.pi * R0 / tot; gl = []; G = round(fs * 2)
    if not .6 < fit < 1.5: print(f"  cảnh báo: chữ bị co giãn {fit:.2f} lần để kín vòng - đổi --repeat, --radius hoặc --size-text")
    for c in txt:
        g = Image.new("RGBA", (G, G), (0, 0, 0, 0)); ImageDraw.Draw(g).text((G / 2, G / 2), c, a.accent, fo, "mm", stroke_width=max(2, round(fs * .08)), stroke_fill=a.stroke); gl.append(g)

    def ring(im, t, k, front):
        acc = 0; items = []
        for w, g in zip(adv, gl):
            th = math.pi / 2 + (1.2 + (t - .2) * a.turn - (acc + w / 2) / tot) * 2 * math.pi; acc += w
            if (math.sin(th) > 0) == front: items.append((math.sin(th), th, g))
        for sn, th, g in sorted(items, key=lambda q: q[0]):
            z = k * (1 + .2 * sn) * fit; ux, uy = sn * z, -a.tilt * math.cos(th) * z; n = round(G * 1.3)
            if abs(ux) < .05: continue
            ia, ic, d = 1 / ux, -uy / (ux * z), 1 / z; o = g.transform((n, n), Image.AFFINE, (ia, 0, G / 2 - ia * n / 2, ic, d, G / 2 - (ic + d) * n / 2), BC)
            if not front: al = o.getchannel("A"); o = ImageEnhance.Brightness(o.convert("RGB")).enhance(.5); o.putalpha(al)
            put(im, o, a.cx * W + R0 * k * math.cos(th), a.cy * H + R0 * a.tilt * k * sn)

    def f(t):
        im = bg.get(t); k = e_back(seg(t, .2, .6))
        if k > .05: ring(im, t, k, False)
        im.paste(sub, (0, 0), sub)
        if k > .05: ring(im, t, k, True)
        return im
    return a.dur, f, None


def subject(a, W, H):
    if not Path(a.subject).exists(): die(f"không thấy {a.subject}")
    s = Image.open(a.subject)
    if s.mode not in ("RGBA", "LA", "P") or s.convert("RGBA").getchannel("A").getextrema()[0] > 250: die(f"{a.subject}: không có nền trong suốt")
    s = s.convert("RGBA"); k = max(W / s.width, H / s.height); cw, ch = W / k, H / k; x, y = (s.width - cw) / 2, (s.height - ch) * a.focus
    return s.resize((W, H), Image.LANCZOS, box=(x, y, x + cw, y + ch))


@fx("popout", 1, "Nhảy khỏi khung: cảnh thu lại thành khung ảnh nhưng chủ thể to ra, vượt khỏi khung", "nhấn sản phẩm/ nhân vật, ảnh bìa động", "pop lúc khung thu lại, impact khi chủ thể bật ra", 2.5,
    [("--subject", dict(required=True, help="PNG tách nền, cùng khung với ảnh nền")), ("--box", dict(default="0.1,0.34,0.9,0.8", help="khung ảnh cuối: trái,trên,phải,dưới")), ("--grow", dict(type=float, default=1.12)), ("--border", dict(default="#ffffff"))])
def fx_popout(a):
    need(a, 1, 1); W, H = a.w, a.h; bg = Src(a.src[0], W, H, a); sub = subject(a, W, H); bx = [float(v) * s for v, s in zip(a.box.split(","), (W, H, W, H))]; back = nen(a, W, H); gr = blurred(bg.get(), W * .08, .35) if a.bg == "#000000" else back; D = a.dur; t1 = D * .22

    def f(t):
        p = e_back(seg(t, t1, t1 + .5)) if t < t1 + .5 else 1; g = e_back(seg(t, t1 + .1, t1 + .65)) if t > t1 else 0; q = clamp(p)
        x0, y0, x1, y1 = (mix(u, v, p) for u, v in zip((-W * .03, -H * .03, W * 1.03, H * 1.03), bx)); bw = W * .014 * q; im = gr.copy(); d = ImageDraw.Draw(im); sc = mix(1, a.grow, g) + .01 * t
        if q > 0:
            sh = Image.new("L", (W, H)); ImageDraw.Draw(sh).rectangle((x0, y0 + W * .02, x1, y1 + W * .03), fill=140); im.paste("#000000", (0, 0), blurred(sh, W * .04)); d = ImageDraw.Draw(im); d.rectangle((x0 - bw, y0 - bw, x1 + bw, y1 + bw), fill=a.border)
        box = tuple(round(v) for v in (max(0, x0), max(0, y0), min(W, x1), min(H, y1))); im.paste(bg.get(t, 1 + .08 * q).crop(box), box[:2])
        s = cam(sub, W, H, sc, 0, 0, (bx[3] / H - .5) * (1 - sc) + .0); m = s.getchannel("A")
        if q: m.paste(0, (0, box[3], W, H))  # chân vẫn nằm trong khung
        im.paste(s, (0, 0), m); return im
    return D, f, lambda t: t1 < t < t1 + .4


@fx("ripple", 2, "Gợn sóng nước lan từ một điểm, cảnh sau hiện ra trong vòng sóng", "chuyển cảnh êm, đồ uống, spa, thiên nhiên", "giọt nước, whoosh mềm", 2.0, [("--cx", dict(type=float, default=.5)), ("--cy", dict(type=float, default=.5))])
def fx_ripple(a):
    need(a, 2, 2); W, H = a.w, a.h; A, B = (Src(s, W, H, a) for s in a.src); D = a.dur; t1 = D * .25; st = max(16, W // 45); gx = np.append(np.arange(0, W, st), W); gy = np.append(np.arange(0, H, st), H); X, Y = np.meshgrid(gx, gy); dx, dy = X - a.cx * W, Y - a.cy * H; R = np.hypot(dx, dy) + 1e-3; far = max(math.hypot(x - a.cx * W, y - a.cy * H) for x in (0, W) for y in (0, H)); yy, xx = np.mgrid[0:H // 4, 0:W // 4]; dm = np.hypot(xx * 4 - a.cx * W, yy * 4 - a.cy * H); T = D - t1

    def f(t):
        if t <= t1: return A.get(t)
        p = (t - t1) / T; front = far * 1.45 * p ** .85; am = W * .035 * (1 - p) ** 1.2; lam = W * .16
        o = am * np.sin((front - R) / lam * 2 * math.pi) * np.clip((front - R) / (lam * .5), 0, 1) * np.exp(-np.maximum(0, front - R) / (W * .9)); sx, sy = np.clip(X + dx / R * o, 0, W - 1), np.clip(Y + dy / R * o, 0, H - 1)
        m = Image.fromarray((np.clip((front - W * .12 - dm) / (W * .10), 0, 1) * 255).astype("uint8")).resize((W, H), BL); im = Image.composite(B.get(t - t1), A.get(t), m)
        mesh = [((int(gx[i]), int(gy[j]), int(gx[i + 1]), int(gy[j + 1])), (sx[j, i], sy[j, i], sx[j + 1, i], sy[j + 1, i], sx[j + 1, i + 1], sy[j + 1, i + 1], sx[j, i + 1], sy[j, i + 1])) for j in range(len(gy) - 1) for i in range(len(gx) - 1)]
        im = im.transform((W, H), Image.MESH, mesh, BL); hl = np.exp(-((dm - front) / (W * .02)) ** 2) * .35 * (1 - p); return glow(im, Image.fromarray((hl * 255).astype("uint8")), "#ffffff")
    return D, f, None


@fx("reflect", 1, "Phản chiếu mặt nước: cảnh ở trên, bóng lật gợn sóng ở dưới", "phong cảnh, thành phố đêm, logo, sản phẩm sang trọng", "nước chảy nhẹ, pad ấm", 4.0, [("--horizon", dict(type=float, default=.56)), ("--tint", dict(default="#12304A")), ("--title", dict(default=""))])
def fx_reflect(a):
    need(a, 1, 1); W, H = a.w, a.h; h = round(H * a.horizon); s = Src(a.src[0], W, h, a); n = H - h; y = np.arange(n); k = y / n; tint = np.array(Image.new("RGB", (1, 1), a.tint).getpixel((0, 0)), float)
    fade = (.72 - .42 * k)[:, None, None]

    def f(t):
        top = s.get(t, 1.0 + .06 * t / a.dur); label(top, a, a.title, W / 2, h * .5, W * .10); r = np.array(top)[::-1]
        ys = np.clip(y * min(1, h / n) + (2 + 9 * k) * np.sin(y / (7 + 22 * k) - t * 4.2) * W / 1080, 0, h - 1).astype(int); r = r[ys]; dx = ((1 + 12 * k) * np.sin(y / (5 + 15 * k) - t * 5) + 5 * k * np.sin(y / 41 + t * 2.3)) * W / 1080
        ix = np.clip(np.arange(W)[None, :] + dx[:, None].astype(int), 0, W - 1); r = np.take_along_axis(r, ix[:, :, None].repeat(3, 2), 1); r = r * fade + tint * (1 - fade) * .8
        hl = (np.sin(y / (3 + 9 * k) - t * 6) > .93) * 16 * (1 - k); r = np.clip(r + hl[:, None, None], 0, 255).astype("uint8"); im = Image.new("RGB", (W, H)); im.paste(top, (0, 0)); im.paste(Image.fromarray(r), (0, h)); return im
    return a.dur, f, None


@fx("glass", 1, "Kính mờ: thẻ kính trong suốt trượt lên trên cảnh, làm mờ phần phía sau, vệt sáng quét qua, chữ hiện từng dòng", "thông số sản phẩm, giá, giới thiệu người/ cửa hàng", "whoosh nhẹ khi thẻ vào, tích ở mỗi dòng", 4.0,
    [("--title", dict(default="")), ("--lines", dict(default="", help="các dòng, ngăn bằng |")), ("--icon", dict(default=None, help="PNG logo/ ảnh nhỏ ở đầu thẻ")), ("--card", dict(default="0.07,0.54,0.93,0.8", help="khung thẻ: trái,trên,phải,dưới")), ("--color", dict(default=None, help="màu chữ; bỏ trống thì tự chọn trắng/ đậm theo nền")), ("--tint", dict(type=float, default=.16, help="độ trắng của kính 0-0.6")), ("--no-out", dict(action="store_true", help="thẻ đứng yên tới hết"))])
def fx_glass(a):
    need(a, 1, 1); W, H = a.w, a.h; s = Src(a.src[0], W, H, a); bx = [float(v) * k for v, k in zip(a.card.split(","), (W, H, W, H))]; cw, ch = round(bx[2] - bx[0]), round(bx[3] - bx[1]); ls = [x.strip() for x in a.lines.split("|") if x.strip()]; D = a.dur
    if not (a.title or ls): die("glass: cần --title hoặc --lines")
    lum = np.asarray(s.get(0).crop([round(v) for v in bx]).convert("L"), float).mean() * (1 - a.tint) + 255 * a.tint; ink = a.color or ("#14213D" if lum > 150 else "#ffffff"); sd = 0 if lum > 150 else 130
    rad = min(cw, ch) * .11; mask = rounded((cw, ch), rad); pad = cw * .065; ic = None; tx = pad
    if a.icon:
        if not Path(a.icon).exists(): die(f"không thấy {a.icon}")
        z = round(min(ch * .34, cw * .2)); ic = ImageOps.contain(Image.open(a.icon).convert("RGBA"), (z, z), Image.LANCZOS); tx = pad + z + pad * .6
    rows = [(a.title, 1.0)] * bool(a.title) + [(x, .7) for x in ls]; u = (ch - pad * 2) / sum(k * 1.35 for _, k in rows); fo = []
    for x, k in rows:
        z = min(u * k, cw * .11 * k); f0 = font(a, z); fo.append(font(a, z * min(1, (cw - tx - pad) / max(1, f0.getlength(x)))))
    if min(f.size for f in fo) < W * .024: print("  cảnh báo: chữ trên thẻ nhỏ, bớt dòng hoặc nới --card")
    hs = [f.size * 1.35 for f in fo]; y0 = (ch - sum(hs)) / 2; gy, gx = np.mgrid[0:ch, 0:cw]; sheen = np.clip(1 - (gx / cw + gy / ch) * .75, 0, 1) * 46
    rim = Image.new("L", (cw * 2, ch * 2)); ImageDraw.Draw(rim).rounded_rectangle((2, 2, cw * 2 - 3, ch * 2 - 3), rad * 2, outline=255, width=max(3, round(W * .005))); rim = np.array(rim.resize((cw, ch), Image.LANCZOS), float) / 255 * (.35 + .65 * np.abs(1 - (gx / cw + gy / ch)))
    sh = Image.new("L", (W, H)); ImageDraw.Draw(sh).rounded_rectangle((bx[0], bx[1] + W * .012, bx[2], bx[3] + W * .012), rad, fill=120); sh = blurred(sh, W * .05)

    def f(t):
        im = s.get(t, 1.0 + .05 * t / D); i = e_out(seg(t, .25, .85)); o = 0 if a.no_out else e_in(seg(t, D - .45, D)); k = i * (1 - o)
        if k <= .01: return im
        dy = round((1 - i) * H * .09 + o * H * .05); x0, y1 = round(bx[0]), round(bx[1]) + dy
        pane = blurred(im, W * .07).crop((x0, y1, x0 + cw, y1 + ch)); p = np.asarray(pane, float); q = ((gx + gy * .5) / cw - (seg(t, .7, 1.6) * 2.2 - .5)) / .10; p = p * (1 - a.tint) + 255 * a.tint + (sheen + np.exp(-q * q) * 70)[..., None] + rim[..., None] * 150
        c = Image.fromarray(np.clip(p, 0, 255).astype("uint8")); L = Image.new("RGBA", (cw, ch), (0, 0, 0, 0)); d = ImageDraw.Draw(L); S = Image.new("L", (cw, ch)); ds = ImageDraw.Draw(S); y = y0
        for n, ((x, _), g, h) in enumerate(zip(rows, fo, hs)):
            v = e_out(seg(t, .6 + n * .16, 1.0 + n * .16)); yy = y + h / 2 + (1 - v) * h * .5
            if v > 0: d.text((tx, yy), x, ink, g, "lm"); ds.text((tx, yy + g.size * .04), x, sd, g, "lm")
            if v < 1: L.paste((0, 0, 0, 0), (0, round(y + h), cw, ch)); S.paste(0, (0, round(y + h), cw, ch))
            if 0 < v < 1:
                r = (0, round(y), cw, round(y + h)); b = L.crop(r); b.putalpha(b.getchannel("A").point(lambda z: int(z * v))); L.paste(b, r[:2]); S.paste(S.crop(r).point(lambda z: int(z * v)), r[:2])
            y += h
        c.paste("#000000", (0, 0), S.filter(ImageFilter.GaussianBlur(W * .006))); c.paste(L, (0, 0), L)
        if ic: v = clamp(e_back(seg(t, .5, .9)), 0, 1.2); z = ic.resize((max(1, round(ic.width * v)), max(1, round(ic.height * v))), BL); put(c, z, pad + ic.width / 2, ch / 2)
        im.paste("#000000", (0, dy), sh.point(lambda v: int(v * k))); im.paste(c, (x0, y1), mask.point(lambda v: int(v * k))); return im
    return D, f, None


def thin(m):
    """Rút nét về đường giữa dày 1 điểm (Zhang-Suen)."""
    m = np.pad(m.astype(np.uint8), 1)
    while True:
        ch = False
        for st in (0, 1):
            P = [np.roll(m, s, (0, 1)) for s in ((1, 0), (1, -1), (0, -1), (-1, -1), (-1, 0), (-1, 1), (0, 1), (1, 1))]; B = sum(P); A = sum((P[i] == 0) & (P[(i + 1) % 8] == 1) for i in range(8))
            c = (P[0] * P[2] * P[4] == 0) & (P[2] * P[4] * P[6] == 0) if st == 0 else (P[0] * P[2] * P[6] == 0) & (P[0] * P[4] * P[6] == 0); k = (m == 1) & (B >= 2) & (B <= 6) & (A == 1) & c
            if k.any(): m[k] = 0; ch = True
        if not ch: return m[1:-1, 1:-1]


def strokes(sk):
    """Đi bút trên đường giữa: danh sách nét, mỗi nét là dãy (x, y); ưu tiên đi thẳng ở chỗ giao nhau."""
    left = {(int(x), int(y)) for y, x in zip(*np.nonzero(sk))}; N = [(i, j) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j]; out = []; nb = lambda p: [(p[0] + i, p[1] + j) for i, j in N if (p[0] + i, p[1] + j) in left]
    while left:
        ends = [p for p in left if len(nb(p)) <= 1] or left; p = min(ends, key=lambda q: q[0] + q[1] * .35); path = [p]; left.discard(p)
        while True:
            c = nb(p)
            if not c: break
            b = path[max(0, len(path) - 7)]; dx, dy = p[0] - b[0], p[1] - b[1]; n = math.hypot(dx, dy) or 1
            p = max(c, key=lambda q: ((q[0] - p[0]) * dx + (q[1] - p[1]) * dy) / n / math.hypot(q[0] - p[0], q[1] - p[1])); path.append(p); left.discard(p)
        out.append(path)
    return out


TONE = {"\u0300": [(-.15, -.10), (.10, .07)], "\u0301": [(-.10, .07), (.15, -.10)], "\u0309": [(-.08, -.09), (.03, -.14), (.10, -.07), (.03, .0), (.0, .07)], "\u0303": [(-.20, .04), (-.10, -.06), (.02, .0), (.11, .04), (.21, -.06)], "\u0323": [(0, 0), (.01, .01)]}


def hand_line(d, x, y, txt, f):
    """Viết một dòng từ mép trái x, đường chân chữ y. Font viết tay thường thiếu ơ, ư và dấu thanh: ghép chữ gốc rồi tự vẽ dấu bằng nét bút."""
    z = f.size; nil = bytes(f.getmask("\uffff")); has = lambda c: c.isspace() or (bytes(f.getmask(c)) != nil and f.getmask(c).getbbox() is not None); w = max(2, round(z * .062))

    def pen(pts):
        n = 12; P = [pts[0], *pts, pts[-1]]; o = []
        for i in range(1, len(P) - 2):  # Catmull-Rom cho nét cong mềm
            for k in range(n + 1): t = k / n; o.append(tuple(.5 * (2 * P[i][j] + (P[i + 1][j] - P[i - 1][j]) * t + (2 * P[i - 1][j] - 5 * P[i][j] + 4 * P[i + 1][j] - P[i + 2][j]) * t * t + (3 * P[i][j] - P[i - 1][j] - 3 * P[i + 1][j] + P[i + 2][j]) * t ** 3) for j in (0, 1)))
        for u, v in o: d.ellipse((u - w / 2, v - w / 2, u + w / 2, v + w / 2), fill=255)
    start = x
    for c in unicodedata.normalize("NFC", txt):
        if has(c): d.text((x, y), c, 255, f, "ls"); x += f.getlength(c); continue
        q = unicodedata.normalize("NFD", c); tone = [m for m in q[1:] if m in TONE]; horn = "\u031b" in q; b = unicodedata.normalize("NFC", "".join(m for m in q if m not in TONE and m != "\u031b"))
        if c in "đĐ" and not has(c): b = "d" if c == "đ" else "D"
        if not has(b): die(f"write: font không có chữ '{c}', đổi --font")
        d.text((x, y), b, 255, f, "ls"); x0, y0, x1, y1 = d.textbbox((x, y), b, f, "ls"); cx = (x0 + x1) / 2; core = d.textbbox((x, y), q[0] if q[0] != "i" else "ı", f, "ls") if has(q[0]) else (x0, y0, x1, y1)
        if c in "đĐ": yy = y0 + (y1 - y0) * (.22 if c == "đ" else .5); pen([(x1 - z * .26, yy), (x1 + z * .08, yy - z * .02)] if c == "đ" else [(x0 - z * .05, yy), (x0 + z * .24, yy)])
        if horn: hx, hy = core[2] - z * .05, core[1] + z * .05; pen([(hx, hy + z * .03), (hx + z * .10, hy - z * .01), (hx + z * .10, hy - z * .11)])
        for m in tone:
            low = m == "\u0323"; side = len(b) and b != q[0] and not low  # có mũ: dấu thanh đứng cạnh phải mũ
            ox, oy = (cx, max(core[3], y) + z * .15) if low else ((x1 - z * .02, y0 - z * .02) if side else (cx + z * .04, y0 - z * .13))
            if side and b in "âêôÂÊÔ": ox = cx + z * .24
            elif side: ox, oy = cx + z * .04, y0 - z * .11
            if low: d.ellipse((ox - w * .75, oy - w * .75, ox + w * .75, oy + w * .75), fill=255)
            else: pen([(ox + u * z, oy + v * z) for u, v in TONE[m]])
        x += f.getlength(b) + (z * .05 if horn else 0)
    return x - start


@fx("write", 0, "Viết tay: ngòi bút sáng chạy theo nét, đi tới đâu chữ hiện tới đó", "tên thương hiệu, chữ ký, lời chúc, mở đầu", "bút sột soạt hoặc shimmer, ding khi viết xong", 4.0,
    [("--text", dict(required=True, help="câu ngắn, \\n để xuống dòng")), ("--accent", dict(default="#3A6BFF", help="màu ánh sáng ngòi bút")), ("--color", dict(default="#ffffff")), ("--cy", dict(type=float, default=.5)), ("--width", dict(type=float, default=.84, help="bề ngang chữ")), ("--dark", dict(type=float, default=.55, help="độ sáng của ảnh nền"))])
def fx_write(a):
    need(a, 0, 1); W, H = a.w, a.h; bg = Src(a.src[0], W, H, a) if a.src else None; D = a.dur; txt = a.text.replace("\\n", "\n")
    if not a.font: a.font = next((p for p in ("C:/Windows/Fonts/segoescb.ttf", "C:/Windows/Fonts/segoesc.ttf") if os.path.exists(p)), None)
    fo = fit_font(a, txt, W * a.width, H * .5, 1.5); w, h = W, min(H, round(fo.size * 1.5 * (txt.count("\n") + 1) + fo.size)); M = Image.new("L", (w, h)); dm = ImageDraw.Draw(M); rows = txt.split("\n"); tmp = ImageDraw.Draw(Image.new("L", (8, 8)))
    for i, l in enumerate(rows): hand_line(dm, (w - hand_line(tmp, 0, 0, l, fo)) / 2, h / 2 + (i - (len(rows) - 1) / 2) * fo.size * 1.5 + fo.size * .28, l, fo)
    K = max(1, round(fo.size / 110)); sm = np.array(M.resize((w // K, h // K), Image.BOX)) > 110; ss = [s for s in strokes(thin(sm)) if len(s) > 2]
    if not ss: die("write: không vẽ được chữ, đổi --font")
    base = []  # gộp nhánh theo chữ: nét dài đi trước, dấu đi sau thân chữ gần nhất
    for s in ss: x = min(p[0] for p in s); ym = sum(p[1] for p in s) / len(s); base.append((round((ym * K - h / 2) / (fo.size * 1.5) + (len(rows) - 1) / 2), x + (fo.size / K * .35 if len(s) < fo.size / K * .35 else 0), s))
    ss = [s for *_, s in sorted(base, key=lambda q: q[:2])]; pts, at, c = [], [], 0.0
    for s in ss:
        if pts: c += min(14, math.dist(pts[-1], s[0]) * .35)
        for i, p in enumerate(s): c += math.dist(s[i - 1], p) if i else 0; pts.append(p); at.append(c)
    P = np.array(pts, np.float32); at = np.array(at, np.float32) / max(c, 1); ys, xs = np.nonzero(np.array(M.resize((w // K, h // K), Image.BOX)) > 0); T = np.full((h // K, w // K), 2.0, np.float32)
    for i in range(0, len(xs), 4000):
        q = slice(i, i + 4000); T[ys[q], xs[q]] = at[((xs[q, None] - P[:, 0]) ** 2 + (ys[q, None] - P[:, 1]) ** 2).argmin(1)]
    for _ in range(3): N = np.minimum.reduce([np.roll(T, s, (0, 1)) for s in ((1, 0), (-1, 0), (0, 1), (0, -1))]); T = np.where(T > 1.5, N, T)  # lấp mép để chữ không bị răng cưa
    T = np.array(Image.fromarray(T).resize((w, h), Image.NEAREST)); Mf = np.array(M, np.float32); y0 = round(a.cy * H - h / 2); t0, t1 = D * .06, D * .72; sol = Image.new("RGB", (W, h), a.color); lw = fo.size * .05

    def f(t):
        im = blurred(bg.get(t, 1.04), W * .012, a.dark) if bg else Image.new("RGB", (W, H), a.bg); k = seg(t, t0, t1); k = k * k * (3 - 2 * k) * .35 + k * .65
        m = Image.fromarray((Mf * np.clip((k - T) / .006 + (k >= 1), 0, 1)).astype("uint8")); halo = Image.new("L", (W, H)); halo.paste(m, (0, y0)); g = .30 + .5 * math.sin(math.pi * seg(t, t1, t1 + .6)); im = glow(im, blurred(halo, W * .05).point(lambda v: int(v * g)), a.accent); im.paste(sol, (0, y0), m)
        if 0 < k < 1:
            j = int(np.searchsorted(at, k)); i = int(np.searchsorted(at, k - .05)); tail = P[i:j + 1] * K + K / 2; L = Image.new("L", (W // 2, H // 2)); d = ImageDraw.Draw(L)
            for n, (x, y) in enumerate(tail[::2]): r = lw * (.35 + .65 * n * 2 / len(tail)); d.ellipse([(v + s) / 2 for v, s in ((x, -r), (y + y0, -r), (x, r), (y + y0, r))], fill=255)
            im = glow(im, L.filter(ImageFilter.GaussianBlur(W * .018)).point(lambda v: min(255, v * 3)), a.accent); im = glow(im, L.filter(ImageFilter.GaussianBlur(W * .003)), "#ffffff")
        return im
    return D, f, None


@fx("outline", 1, "Nét vẽ phát sáng: đường viền hiện dần trên nền tối rồi cảnh thật bừng lên; có --subject thì viền sáng chạy quanh người/ vật", "giới thiệu nhân vật, sản phẩm, xe, ảnh cũ - ảnh mới", "điện rè nhẹ khi vẽ, impact lúc bừng sáng", 3.2,
    [("--subject", dict(default=None, help="PNG tách nền cùng khung: viền chạy quanh chủ thể, cảnh vẫn hiện")), ("--accent", dict(default="#7FD4FF")), ("--detail", dict(type=float, default=.5, help="0 ít nét - 1 nhiều nét"))])
def fx_outline(a):
    need(a, 1, 1); W, H = a.w, a.h; s = Src(a.src[0], W, H, a); D = a.dur; w, h = W // 2, H // 2; yy, xx = np.mgrid[0:h, 0:w]; sub = subject(a, W, H) if a.subject else None
    if sub:
        m = sub.getchannel("A").resize((w, h), BL).filter(ImageFilter.GaussianBlur(1.5)).point(lambda v: 255 * (v > 127)); e = np.array(ImageChops.subtract(m.filter(ImageFilter.MaxFilter(5)), m), np.float32) / 255
        y, x = np.nonzero(np.array(m) > 127); cx, cy = x.mean(), y.mean(); order = ((np.arctan2(yy - cy, xx - cx) / 2 / math.pi + .25) % 1)
    else:
        g = np.array(s.get(0).convert("L").resize((w, h), BL).filter(ImageFilter.GaussianBlur(w / 360)), np.float32); gx = np.zeros_like(g); gy = np.zeros_like(g); gx[:, 1:-1] = g[:, 2:] - g[:, :-2]; gy[1:-1] = g[2:] - g[:-2]; n = np.hypot(gx, gy)
        ax = np.abs(gx) >= np.abs(gy); peak = np.where(ax, (n >= np.roll(n, 1, 1)) & (n >= np.roll(n, -1, 1)), (n >= np.roll(n, 1, 0)) & (n >= np.roll(n, -1, 0)))  # chỉ giữ đỉnh cho nét mảnh
        th = max(6.0, np.percentile(n, 97 - 12 * a.detail)); e = np.clip(n / th - .6, 0, 1) * peak; e = np.array(Image.fromarray((e * 255).astype("uint8")).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(.6)), np.float32) / 255 * 1.5
        rng = np.random.default_rng(a.seed); no = np.array(Image.fromarray(rng.random((9, 6)).astype(np.float32)).resize((w, h), BC)); order = (1 - yy / h) * .45 + no * .55; order = (order - order.min()) / np.ptp(order)
    e = np.clip(e, 0, 1); e[:3] = e[-3:] = 0; e[:, :3] = e[:, -3:] = 0; ref = np.sort(order[e > .3]) if (e > .3).any() else die("outline: ảnh không có nét rõ, tăng --detail"); order = np.searchsorted(ref, order) / len(ref); t1 = D * (.75 if sub else .55)

    def f(t):
        k = seg(t, D * .03, t1); k = (k * .6 + k * k * (3 - 2 * k) * .4) * 1.08; m = e * np.clip((k - order) / .05, 0, 1); tip = e * np.exp(-((k - .04 - order) / .035) ** 2) * (k < 1.06); v = 1.0 if sub else 1 - e_out(seg(t, t1 + .08, t1 + .7)); L = Image.fromarray((m * 255 * v).astype("uint8")); tp = Image.fromarray((tip * 255).astype("uint8")); b = seg(t, t1, t1 + .12) * (1 - seg(t, t1 + .12, t1 + .7))
        if sub: im = s.get(t); im = ImageEnhance.Brightness(im).enhance(1 - .5 * seg(t, 0, D * .12)); im = im.copy()
        else:
            q = seg(t, t1, t1 + .45); im = Image.new("RGB", (W, H), a.bg) if q <= 0 else Image.blend(Image.new("RGB", (W, H), a.bg), s.get(t - t1, 1.10 - .10 * e_out(seg(t, t1, D))), e_out(q))
        pu = 1 + .25 * math.sin(t * 9) if sub else 1; im = glow(im, L.filter(ImageFilter.GaussianBlur(w * .02)).point(lambda z: min(255, int(z * (1.5 if not sub else 2.6) * pu))), a.accent); im = glow(im, L.filter(ImageFilter.GaussianBlur(w * .004)).point(lambda z: min(255, int(z * 1.2))), a.accent); im = glow(im, ImageChops.lighter(L, tp.filter(ImageFilter.GaussianBlur(w * .008)).point(lambda z: min(255, z * 3))), "#ffffff")
        if sub: im.paste(sub, (0, 0), sub)
        return flash(im, b * (.25 if sub else .55), a.accent) if b > 0 else im
    return D, f, None


@fx("band", 1, "Dải chéo: khe nghiêng mở trên nền màu, cảnh cắt nhanh chạy bên trong, dải xoay ngang rồi nở đầy khung", "mở đầu kiểu phim, giới thiệu bộ sưu tập, recap", "riser trong lúc mở, trống mỗi lần cắt, impact khi đầy khung", 5.0,
    [("--accent", dict(default="#E50914", help="màu nền quanh dải")), ("--backdrop", dict(default=None, help="ảnh nền quanh dải thay cho màu trơn")), ("--title", dict(default="")), ("--angle", dict(type=float, default=-32)), ("--cut", dict(type=float, default=.28, help="giây mỗi lần đổi cảnh trong dải; có --music/--bpm thì cắt nửa phách"))])
def fx_band(a):
    need(a, 1); W, H = a.w, a.h; S = [Src(p, W, H, a) for p in a.src]; D = a.dur; t0, t1, t2 = D * .06, D * .72, D * .84; bd = Src(a.backdrop, W, H, a).get() if a.backdrop else None
    if bd is None:
        y, x = np.mgrid[0:H, 0:W]; v = np.clip(1.12 - .75 * np.hypot(x / W - .5, (y / H - .5) * 1.1), .25, 1.1)[..., None]; bd = Image.fromarray(np.clip(np.array(Image.new("RGB", (1, 1), a.accent).getpixel((0, 0))) * v, 0, 255).astype("uint8"))
    label(bd, a, a.title, W / 2, H * .86, W * .12)
    if a.music or a.bpm or a.beats: b = get_beats(a); cuts = sorted([x for x in b] + [(p + q) / 2 for p, q in zip(b, b[1:])]); cuts = [x for x in cuts if x < t1 - .12]
    else: cuts = [a.cut * i for i in range(1, int((t1 - .12) / a.cut) + 1)]
    cuts = [x for x in cuts if x > t0 + .1] or [t1]; n = len(S); far = math.hypot(W, H)

    def f(t):
        i = bisect.bisect_right(cuts, t); last = t >= t1 - .12 or i >= len(cuts); st = cuts[-1] if last else (cuts[i - 1] if i else 0); src = S[-1] if last else S[i % max(1, n - 1)]; dt = t - st
        im = src.get(dt if src.video and n > 1 else t, 1.16 - .10 * e_out(clamp(dt / .5)) + (0 if not last else -.06 * seg(t, t1, D)))
        if t >= t2: return im
        p = seg(t, t0, t1); q = e_io(seg(t, t1, t2)); hh = mix(W * .012 + (H * .15 - W * .012) * e_out(p), far, q * q); an = math.radians(mix(a.angle, 0, e_io(p)) * (1 - q)); ux, uy = math.cos(an), math.sin(an); cx, cy = W / 2, H * .47; R = far * (e_out(seg(t, t0 * .3, t0 + .35)) if t < t0 + .35 else 1.2)
        if R < 2: return bd.copy()
        Q = [((cx + x * ux - y * uy) * 2, (cy + x * uy + y * ux) * 2) for x, y in ((-R, -hh), (R, -hh), (R, hh), (-R, hh))]; m = Image.new("L", (W * 2, H * 2)); ImageDraw.Draw(m).polygon(Q, fill=255); m = m.resize((W, H), BL); o = bd.copy(); sh = blurred(m, W * .05).point(lambda v: int(v * .75)); o.paste("#000000", (0, round(W * .01)), sh); o.paste(im, (0, 0), m); return o
    return D, f, lambda t: t1 < t < t2


@fx("flip", 2, "Lật trang: trang giấy cuộn cong lật sang trái, lộ trang sau, có bóng và mặt sau giấy", "album ảnh, catalogue, thực đơn, kể chuyện, trước/ sau", "lật giấy ở mỗi trang", None,
    [("--hold", dict(type=float, default=1.1, help="giây đứng yên mỗi trang")), ("--turn", dict(type=float, default=.8, help="giây lật")), ("--tilt", dict(type=float, default=14, help="độ nghiêng nếp cuộn")), ("--paper", dict(default="#F3EEE4", help="màu mặt sau giấy")), ("--right", dict(action="store_true", help="lật ngược sang phải"))])
def fx_flip(a):
    need(a, 2); W, H = a.w, a.h; S = [Src(p, W, H, a) for p in a.src]; n = len(S); hold, turn = a.hold, a.turn
    if a.dur: k = a.dur / (n * hold + (n - 1) * turn); hold *= k; turn *= k
    D = n * hold + (n - 1) * turn; th = math.radians(a.tilt); dx, dy = math.cos(th), math.sin(th); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); pr = xx * dx + yy * dy; hi = W * dx + H * dy; r = W * .13; paper = np.array(Image.new("RGB", (1, 1), a.paper).getpixel((0, 0)), np.float32)

    def take(A, d):  # điểm nguồn dời d theo hướng lật; trả về màu và mặt nạ còn nằm trong trang
        x, y = xx + dx * d, yy + dy * d; ok = (x >= 0) & (x <= W - 1) & (y >= 0) & (y <= H - 1); return A[np.clip(y, 0, H - 1).astype(np.int32), np.clip(x, 0, W - 1).astype(np.int32)], ok

    def f(t):
        u = hold + turn; i = min(n - 1, int(t / u)); x = t - i * u; p = seg(x, hold, u) if i < n - 1 else 0; z = lambda j, v: 1 + .03 * clamp(v / (hold + 2 * turn)); cur = S[i].get(x + (turn if i else 0), z(i, x + (turn if i else 0)))
        if p <= 0: return cur
        A, B = np.asarray(cur, np.float32), np.asarray(S[i + 1].get(x - hold, z(i + 1, x - hold)), np.float32)
        if a.right: A, B = A[:, ::-1], B[:, ::-1]
        c = mix(hi, -math.pi * r - W * .05, p * p * (3 - 2 * p)); s = pr - c; q = np.clip(s / r, -1, 1); an = np.arcsin(np.clip(q, 0, 1))
        out = B * (1 - .55 * np.exp(-np.clip(s - r * .9, 0, None) / (W * .06)))[..., None]  # bóng cuộn giấy đổ lên trang sau
        fr, ok = take(A, np.where(s > 0, r * an - s, 0)); ok &= s <= r; sh = np.where(s > 0, .62 + .38 * np.cos(an), 1.0); out = np.where(ok[..., None], fr * sh[..., None], out)
        arc = np.where(s > 0, r * (math.pi - an), math.pi * r - s); bk, ok = take(A, arc - s); ok &= s <= r; edge = np.where(s > 0, .60 + .45 * np.sin(np.clip(1 - q, 0, 1) * math.pi / 2), 1.05 - .12 * np.clip(-s / (W * .5), 0, 1))
        dr = np.array(Image.fromarray((ok * 255).astype("uint8")).resize((W // 6, H // 6), BL).filter(ImageFilter.GaussianBlur(W * .03 / 6)).resize((W, H), BL), np.float32) / 255
        out = np.where(ok[..., None], (paper * .90 + bk * .10) * edge[..., None], out * (1 - .38 * dr * (s <= 0))[..., None]); im = np.clip(out, 0, 255).astype("uint8"); return Image.fromarray(im[:, ::-1].copy() if a.right else im)
    return D, f, None


@fx("invert", 1, "Âm bản: đảo màu kịch tính theo nhịp giật, vòng tròn lan rộng hoặc quét ngang", "nhấn cao trào nhạc, chuyển tâm trạng, clip game/ hành động", "impact/ bass drop lúc đảo màu", 2.5,
    [("--mode", dict(choices=["pulse", "circle", "wipe"], default="circle")), ("--at", dict(type=float, default=.30, help="thời điểm bắt đầu (0-1)")),
     ("--cx", dict(type=float, default=.5)), ("--cy", dict(type=float, default=.5)), ("--accent", dict(default="#00F0FF"))])
def fx_invert(a):
    need(a, 1, 1); W, H = a.w, a.h; s = Src(a.src[0], W, H, a); D = a.dur; t1 = D * a.at; w4, h4 = max(2, W // 4), max(2, H // 4)
    yy, xx = np.mgrid[0:h4, 0:w4]; dm = np.hypot(xx * 4 - a.cx * W, yy * 4 - a.cy * H); far = max(math.hypot(x - a.cx * W, y - a.cy * H) for x in (0, W) for y in (0, H))

    def f(t):
        im = s.get(t, 1 + .05 * clamp(t / D)); inv = ImageOps.invert(im)
        if a.mode == "pulse":
            p = math.exp(-((t - t1) / .18) ** 2) if t >= t1 - .15 else 0
            return flash(Image.blend(im, inv, clamp(p * 1.15)), p * .25)
        p = e_io(seg(t, t1, D * .85))
        if p <= 0: return im
        if a.mode == "circle":
            r = p * far * 1.15; m = np.clip((r - dm) / max(4, W * .04), 0, 1); edge = np.exp(-((dm - r) / max(3, W * .022)) ** 2) * (1 - p * .6)
        else:
            x0 = p * W * 1.1; m = np.clip((x0 - xx * 4) / max(4, W * .04), 0, 1); edge = np.exp(-((xx * 4 - x0) / max(3, W * .02)) ** 2) * (1 - p * .5)
        out = Image.composite(inv, im, Image.fromarray((m * 255).astype("uint8")).resize((W, H), BL))
        return glow(out, Image.fromarray((np.clip(edge, 0, 1) * 255).astype("uint8")), a.accent)
    return D, f, lambda t: abs(t - t1) < .25


@fx("ring", 1, "Vòng tròn sáng / vòng tròn màu sắc phát quang lan toả hoặc quay quanh tâm", "nhấn chủ thể, hiệu ứng năng lượng, intro sản phẩm", "shimmer, whoosh mềm", 3.0,
    [("--cx", dict(type=float, default=.5)), ("--cy", dict(type=float, default=.5)), ("--accent", dict(default="#00F0FF")),
     ("--rainbow", dict(action="store_true", help="vòng cầu vồng xoay thay vì một màu")), ("--count", dict(type=int, default=2, help="số vòng đồng tâm 1-4")),
     ("--speed", dict(type=float, default=1.0)), ("--subject", dict(default=None, help="PNG tách nền để đặt vòng sáng sau lưng chủ thể"))])
def fx_ring(a):
    need(a, 1, 1); W, H = a.w, a.h; s = Src(a.src[0], W, H, a); sub = subject(a, W, H) if a.subject else None; D = a.dur; w4, h4 = max(2, W // 4), max(2, H // 4)
    yy, xx = np.mgrid[0:h4, 0:w4]; dx, dy = xx * 4 - a.cx * W, yy * 4 - a.cy * H; dm = np.hypot(dx, dy); ang = np.arctan2(dy, dx); Rmax = min(W, H) * .46
    n = max(1, min(4, a.count)); col = np.array(Image.new("RGB", (1, 1), a.accent).getpixel((0, 0)), np.float32)

    def f(t):
        im = ImageEnhance.Brightness(s.get(t, 1 + .04 * t / D)).enhance(.78); acc = np.zeros((h4, w4, 3), np.float32)
        for i in range(n):
            p = ((t * a.speed * .65 + i / n) % 1.0); r = Rmax * (.18 + .90 * e_out(p)); fade = math.sin(p * math.pi) ** .7
            band = np.exp(-((dm - r) / (W * .014)) ** 2) * fade + .4 * np.exp(-((dm - r) / (W * .045)) ** 2) * fade
            if a.rainbow:
                h = ang + t * 2.5 + i * 1.4
                rgb = np.stack([.5 + .5 * np.cos(h), .5 + .5 * np.cos(h - 2.094), .5 + .5 * np.cos(h + 2.094)], -1) * 255
            else:
                rgb = col
            acc += band[..., None] * rgb
        ov = Image.fromarray(np.clip(acc, 0, 255).astype("uint8")).resize((W, H), BL)
        out = ImageChops.screen(im, ov)
        if sub: out.paste(sub, (0, 0), sub)
        return out
    return D, f, None


@fx("grid", 1, "Lưới 4 ô / Body 9 ô: chia khung nhiều ô, bật lần lượt hoặc chớp đèn flashy theo phách", "khoe nhiều góc/ ảnh, trend body 9 ô, đèn flashy", "trống rõ (--music), pop nhẹ mỗi ô", 4.0,
    [("--cols", dict(type=int, default=2, help="số cột (2 hoặc 3)")), ("--rows", dict(type=int, default=2, help="số hàng (2 hoặc 3)")),
     ("--style", dict(choices=["flashy", "stagger", "zoom"], default="flashy")), ("--every", dict(type=int, default=1, help="số phách mỗi nhịp chuyển ô")),
     ("--gap", dict(type=float, default=.015)), ("--accent", dict(default="#FFD54A"))])
def fx_grid(a):
    need(a, 1); W, H = a.w, a.h; cols, rows = max(1, min(4, a.cols)), max(1, min(4, a.rows)); N = cols * rows; g = max(2, round(W * a.gap))
    cw, ch = (W - g * (cols + 1)) // cols, (H - g * (rows + 1)) // rows; single = len(a.src) == 1
    full = Src(a.src[0], W, H, a) if single else None
    cells = [Src(a.src[i % len(a.src)], cw, ch, a) for i in range(N)] if not single else None
    b = get_beats(a)[::max(1, a.every)]
    if b[0] > .02: b.insert(0, 0.0)
    if a.style == "flashy" and len(b) > 1 and (b[1] - b[0]) < .35:  # giới hạn <= 3 chớp/giây (an toàn ánh sáng)
        step = max(.35, b[1] - b[0]); b = [i * step for i in range(int(a.dur / step) + 4)]
    bgc = nen(a, W, H); D = a.dur

    def f(t):
        im = bgc.copy(); idx = max(0, bisect.bisect_right(b, t + 1e-6) - 1); active = idx % N; u = t - b[idx]
        base = full.get(t, 1 + .04 * t / D) if single else None
        for k in range(N):
            rw, cl = divmod(k, cols); x0, y0 = g + cl * (cw + g), g + rw * (ch + g)
            if a.style == "stagger":
                p = e_back(seg(t, k * .14, k * .14 + .38))
                if p <= .01: continue
            else:
                p = 1.0
            c = base.crop((x0, y0, x0 + cw, y0 + ch)) if single else cells[k].get(t, 1 + (.08 * math.exp(-u * 6) if k == active and a.style == "zoom" else .03 * t / D))
            if a.style == "flashy":
                c = flash(c, .42 * math.exp(-u * 10)) if k == active else ImageEnhance.Brightness(c).enhance(.45)
            elif a.style == "zoom" and k != active:
                c = ImageEnhance.Brightness(c).enhance(.72)
            if p < .995:
                nw, nh = max(2, round(cw * clamp(p, .05, 1.15))), max(2, round(ch * clamp(p, .05, 1.15)))
                c = c.resize((nw, nh), BL); im.paste(c, (x0 + (cw - nw) // 2, y0 + (ch - nh) // 2))
            else:
                im.paste(c, (x0, y0))
            if a.style in ("flashy", "zoom") and k == active:
                ImageDraw.Draw(im).rectangle((x0, y0, x0 + cw - 1, y0 + ch - 1), outline=a.accent, width=max(2, W // 220))
        return im
    return D, f, lambda t: a.style == "stagger" and t < N * .14 + .4


@fx("lyriclayout", 1, "Layout video nhạc lyrics đa lớp: ảnh lệch phải, dải trắng mờ, thanh xám, đĩa xoay tròn, tách nền và lời", "video nhạc thẩm mỹ, lyrics TikTok/ Reels", "chính bài nhạc (--music)", 8.0,
    [("--title", dict(default="")), ("--artist", dict(default="")), ("--lyrics", dict(default=None, help="tệp .lrc hoặc .srt")),
     ("--subject", dict(default=None, help="PNG tách nền đặt đè lên đĩa xoay (tuỳ chọn)")), ("--accent", dict(default="#FFD54A")), ("--strip", dict(default="#4B5563"))])
def fx_lyriclayout(a):
    need(a, 1, 1); W, H = a.w, a.h; s = Src(a.src[0], W, H, a); sub = subject(a, W, H) if a.subject else None; L = parse_lyrics(a.lyrics) if a.lyrics else []
    R = round(min(W, H) * .20); cov = Src(a.src[0], R * 2, R * 2, a); cm = Image.new("L", (R * 4, R * 4)); ImageDraw.Draw(cm).ellipse((0, 0, R * 4 - 1, R * 4 - 1), fill=255); cm = cm.resize((R * 2, R * 2), Image.LANCZOS)
    gx = np.linspace(0, 1, W, dtype=np.float32); wm = np.clip((.58 - gx) / .44, 0, 1); wm = (wm * wm * (3 - 2 * wm) * 220).astype("uint8")
    wmask = Image.fromarray(np.tile(wm, (H, 1))); white = Image.new("RGB", (W, H), "#ffffff"); sw = round(W * .14); D = a.dur

    def f(t):
        im = cam(s.get(t, 1.06), W, H, 1.0, 0, .06, 0)
        im = Image.composite(white, im, wmask)
        ImageDraw.Draw(im).rectangle((round(W * .06), 0, round(W * .06) + sw, H), fill=a.strip)
        dc = cov.get(t).rotate(-t * 50, BL); dc.putalpha(cm); cx, cy = round(W * .24), round(H * .44)
        sh = Image.new("L", (W, H)); ImageDraw.Draw(sh).ellipse((cx - R, cy - R + R * .08, cx + R, cy + R * 1.08), fill=110); im.paste("#000000", (0, 0), blurred(sh, R * .15))
        put(im, dc, cx, cy)
        dr = ImageDraw.Draw(im); dr.ellipse((cx - R * .14, cy - R * .14, cx + R * .14, cy + R * .14), fill="#18181b", outline="#e5e7eb", width=2)
        if sub: im.paste(sub, (round(W * .06), 0), sub)
        # Soft dark bottom gradient scrim so white title/artist & lyrics always pass >= 7:1 contrast
        gy = np.clip((np.linspace(0, 1, H, dtype=np.float32) - .58) / .38, 0, 1) ** 1.4
        scrim = Image.fromarray(np.tile((gy * 155).astype("uint8")[:, None], (1, W)))
        im.paste("#090C14", (0, 0), scrim)
        label(im, a, a.title, W * .52, H * .70, W * .065, "#ffffff", alpha=e_out(seg(t, .2, .6)), maxw=.82)
        label(im, a, a.artist, W * .52, H * .745, W * .038, "#e5e7eb", alpha=e_out(seg(t, .35, .75)), maxw=.78)
        if L:
            i = bisect.bisect_right([x[0] for x in L], t + a.music_in) - 1
            if i >= 0: label(im, a, L[i][1], W * .52, H * .81, W * .046, a.accent, alpha=e_out(seg(t + a.music_in - L[i][0], 0, .2)), maxw=.84)
        return im
    return D, f, None


@fx("slide", 2, "Trượt dọc / đẩy màn hình / trượt mặt gương mượt giữa các cảnh", "chuyển cảnh nhanh, vlog, giới thiệu sản phẩm", "whoosh mỗi lần trượt", 0,
    [("--dir", dict(choices=["up", "down", "left", "right"], default="up")), ("--mirror", dict(action="store_true", help="lật gương ở mép trượt")),
     ("--hold", dict(type=float, default=1.0, help="giây đứng mỗi cảnh")), ("--move", dict(type=float, default=.42, help="giây trượt chuyển cảnh"))])
def fx_slide(a):
    need(a, 2); W, H = a.w, a.h; S = [Src(s, W, H, a) for s in a.src]; n = len(S); hold, move = a.hold, a.move
    if a.dur: k = a.dur / (n * hold + (n - 1) * move); hold *= k; move *= k
    D = n * hold + (n - 1) * move; vert = a.dir in ("up", "down"); sgn = -1 if a.dir in ("up", "left") else 1

    def f(t):
        u = hold + move; i = min(n - 1, int(t / u)); x = t - i * u; p = e_io(seg(x, hold, u)) if i < n - 1 else 0
        A = S[i].get(x, 1 + .03 * clamp(x / u))
        if p <= 0: return A
        B = S[i + 1].get(x - hold, 1.02)
        if a.mirror:
            B_m = ImageOps.flip(B) if vert else ImageOps.mirror(B)
            B = Image.blend(B_m, B, clamp(p * 1.4))
        out = Image.new("RGB", (W, H))
        if vert:
            dy = round(p * H * sgn); out.paste(A, (0, dy)); out.paste(B, (0, dy - H * sgn))
        else:
            dx = round(p * W * sgn); out.paste(A, (dx, 0)); out.paste(B, (dx - W * sgn, 0))
        return out
    return D, f, lambda t: (t % (hold + move)) > hold


@fx("blink", 2, "Chớp mắt (mí mắt đóng mở) hoặc chuyển cảnh xuyên đồng tử (phóng vào tâm mắt mở cảnh sau)", "chuyển cảnh kể chuyện, chuyển địa điểm, cận mặt", "whoosh mềm lúc mở mắt", 2.4,
    [("--mode", dict(choices=["blink", "pupil"], default="blink")), ("--cx", dict(type=float, default=.5)), ("--cy", dict(type=float, default=.5)), ("--at", dict(type=float, default=.45))])
def fx_blink(a):
    need(a, 2, 2); W, H = a.w, a.h; A, B = (Src(s, W, H, a) for s in a.src); D = a.dur; t1 = D * a.at; w4, h4 = max(2, W // 4), max(2, H // 4)
    yy, xx = np.mgrid[0:h4, 0:w4]; dm = np.hypot(xx * 4 - a.cx * W, yy * 4 - a.cy * H); far = max(math.hypot(x - a.cx * W, y - a.cy * H) for x in (0, W) for y in (0, H))
    xn = (xx / max(1, w4 - 1)) * 2 - 1; yn = yy / max(1, h4 - 1)

    def f(t):
        if a.mode == "blink":
            c = e_in(seg(t, t1 - .32, t1)) if t < t1 else 1 - e_out(seg(t, t1, t1 + .45))
            im = A.get(t, 1 + .05 * seg(t, 0, t1)) if t < t1 else B.get(t - t1, 1.06 - .06 * e_out(seg(t, t1, D)))
            if c <= .005: return im
            gap = (1 - c) * .56 * (1 - .45 * xn * xn); d = np.abs(yn - .5) - gap
            m = np.clip((d + .06) / .10, 0, 1); m = Image.fromarray((m * 255).astype("uint8")).resize((W, H), BL)
            return Image.composite(Image.new("RGB", (W, H), "#000000"), im, m)
        p = e_io(seg(t, t1, D * .92)); z = 1 + 1.8 * p; a_im = cam(A.get(t), W, H, z, 0, (a.cx - .5) * (1 - 1 / z), (a.cy - .5) * (1 - 1 / z))
        if p <= 0: return a_im
        r = (p ** 1.4) * far * 1.15; m = np.clip((r - dm) / max(6, W * .08), 0, 1)
        return Image.composite(B.get(t - t1, 1.12 - .12 * p), a_im, Image.fromarray((m * 255).astype("uint8")).resize((W, H), BL))
    return D, f, lambda t: abs(t - t1) < .35


@fx("parallax", 1, "Chuyển động 2.5D cho ảnh tĩnh: nền và chủ thể tách lớp trôi lệch tốc độ tạo chiều sâu, tuỳ chọn hạt bokeh", "biến ảnh tĩnh thành clip sống động, chân dung, sản phẩm", "nhạc nền nhẹ", 4.0,
    [("--subject", dict(default=None, help="PNG tách nền cùng khung để tạo lớp trước 2.5D")), ("--shift", dict(type=float, default=.05, help="độ dịch ngang nền")),
     ("--zoom", dict(type=float, default=1.10)), ("--bokeh", dict(action="store_true", help="thêm đốm sáng trôi nhẹ")), ("--accent", dict(default="#FFE6A3"))])
def fx_parallax(a):
    need(a, 1, 1); W, H = a.w, a.h; bg = Src(a.src[0], W, H, a); sub = subject(a, W, H) if a.subject else None; D = a.dur; rng = np.random.default_rng(a.seed)
    pts = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(W * .012, W * .045), rng.uniform(-W * .03, W * .03), rng.uniform(-H * .05, -H * .015), rng.uniform(.25, .65)) for _ in range(18)] if a.bokeh else []

    def f(t):
        p = e_io(clamp(t / D)); dx = mix(-a.shift, a.shift, p); z0 = max(1.06, 1.05 + abs(a.shift) * 2.4); z1 = max(z0 + .05, a.zoom + abs(a.shift) * 2.0)
        im = cam(bg.get(t), W, H, mix(z0, z1, p), mix(-.6, .6, p), dx, mix(.015, -.015, p))
        if sub:
            s = cam(sub, W, H, mix(1.0, a.zoom * 1.07, p), mix(.5, -.5, p), -dx * 1.35, mix(-.01, .02, p))
            im.paste(s, (0, 0), s)
        if pts:
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(ov); rgb = Image.new("RGB", (1, 1), a.accent).getpixel((0, 0))
            for x0, y0, r, vx, vy, al in pts:
                x, y = (x0 + vx * t) % W, (y0 + vy * t) % H; dr.ellipse((x - r, y - r, x + r, y + r), fill=(*rgb, int(al * 140)))
            ov = ov.filter(ImageFilter.GaussianBlur(W * .012)); im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
        return im
    return D, f, None


@fx("pendulum", 1, "Lắc đồng hồ quanh điểm neo (1 ảnh) hoặc chuyển cảnh quét kim đồng hồ (2 ảnh)", "thủ thuật xoay quanh điểm neo, chuyển cảnh thời gian", "tích tắc, whoosh theo nhịp lắc", 3.5,
    [("--mode", dict(choices=["swing", "clock"], default="swing")), ("--pivot", dict(choices=["top", "bottom", "center"], default="top")),
     ("--angle", dict(type=float, default=16.0, help="góc lắc tối đa (độ)")), ("--accent", dict(default="#FFD54A"))])
def fx_pendulum(a):
    W, H = a.w, a.h; D = a.dur
    if a.mode == "clock":
        need(a, 2, 2); A, B = (Src(s, W, H, a) for s in a.src); w4, h4 = max(2, W // 4), max(2, H // 4)
        yy, xx = np.mgrid[0:h4, 0:w4]; ang = (np.arctan2(xx * 4 - W / 2, -(yy * 4 - H / 2)) + 2 * math.pi) % (2 * math.pi)

        def f(t):
            p = e_io(seg(t, D * .15, D * .85))
            if p <= 0: return A.get(t)
            if p >= 1: return B.get(t)
            th = p * (2 * math.pi + .10)
            m = np.clip((th - ang) / .08, 0, 1); out = Image.composite(B.get(t), A.get(t), Image.fromarray((m * 255).astype("uint8")).resize((W, H), BL))
            R = math.hypot(W, H) * .6; gx, gy = W / 2 + R * math.sin(th), H / 2 - R * math.cos(th)
            return glow(out, line_glow((W, H), [(W / 2, H / 2), (gx, gy)], W * .012, W * .03), a.accent)
        return D, f, lambda t: D * .15 < t < D * .85
    need(a, 1, 1); s = Src(a.src[0], W, H, a); bgc = nen(a, W, H)
    px, py = W / 2, (0.0 if a.pivot == "top" else H if a.pivot == "bottom" else H / 2)

    def f(t):
        ang = a.angle * math.sin(t * 2.2) * math.exp(-t * .18); im = s.get(t, 1.18)
        r = math.radians(ang); c, sn = math.cos(r), math.sin(r)
        tx, ty = px - c * px - sn * py, py + sn * px - c * py
        rot = im.convert("RGBA").transform((W, H), Image.AFFINE, (c, sn, tx, -sn, c, ty), BL)
        out = bgc.copy(); out.paste(rot, (0, 0), rot); return out
    return D, f, None


@fx("scan", 1, "Quét vật thể / Rada khoanh vùng: chùm radar xoay hoặc tia laser quét kèm nhãn", "khoanh vùng BĐS, bản đồ, soi chi tiết sản phẩm/ công nghệ", "tiếng radar ping, laser scan nhẹ", 4.0,
    [("--mode", dict(choices=["radar", "beam"], default="radar")), ("--cx", dict(type=float, default=.5)), ("--cy", dict(type=float, default=.5)),
     ("--label", dict(default="", help="nhãn khoanh vùng")), ("--accent", dict(default="#00FF9D"))])
def fx_scan(a):
    need(a, 1, 1); W, H = a.w, a.h; s = Src(a.src[0], W, H, a); D = a.dur; w4, h4 = max(2, W // 4), max(2, H // 4)
    yy, xx = np.mgrid[0:h4, 0:w4]; cx, cy = a.cx * W, a.cy * H; dx, dy = xx * 4 - cx, yy * 4 - cy; dm = np.hypot(dx, dy); ang = np.arctan2(dy, dx); R = min(W, H) * .28

    def f(t):
        im = s.get(t, 1 + .05 * t / D)
        if a.mode == "beam":
            y0 = H * (.1 + .8 * (.5 - .5 * math.cos(t * math.pi * 1.5)))
            band = np.exp(-((yy * 4 - y0) / (H * .012)) ** 2) + .4 * np.exp(-((yy * 4 - y0) / (H * .045)) ** 2)
            out = glow(im, Image.fromarray((np.clip(band, 0, 1) * 255).astype("uint8")), a.accent)
        else:
            th = (t * 2.8) % (2 * math.pi) - math.pi; diff = (th - ang + 2 * math.pi) % (2 * math.pi)
            wedge = np.where((dm < R) & (diff < 1.1), (1 - diff / 1.1) ** 2 * .75, 0)
            rings = sum(np.exp(-((dm - R * k) / (W * .006)) ** 2) for k in (.35, .68, 1.0)) * .85
            pulse = np.exp(-((dm - R * ((t * .8) % 1.0)) / (W * .012)) ** 2) * .7
            m = np.clip(wedge + rings + pulse, 0, 1)
            out = glow(im, Image.fromarray((m * 255).astype("uint8")), a.accent)
            dr = ImageDraw.Draw(out); r0 = W * .012; dr.ellipse((cx - r0, cy - r0, cx + r0, cy + r0), fill=a.accent)
        if a.label:
            al = e_out(seg(t, .4, .9)); ly = max(H * .14, cy - R - W * .07) if a.mode == "radar" else H * .16
            lx = cx if a.mode == "radar" else W / 2; fl = font(a, W * .042); tw = fl.getlength(a.label); bw, bh = tw + W * .07, W * .068
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d2 = ImageDraw.Draw(ov)
            d2.rounded_rectangle((lx - bw / 2, ly - bh / 2, lx + bw / 2, ly + bh / 2), radius=round(bh * .3), fill=(10, 14, 24, int(215 * al)), outline=a.accent, width=max(2, W // 360))
            d2.text((lx, ly), a.label, font=fl, fill=(255, 255, 255, int(255 * al)), anchor="mm")
            out = Image.alpha_composite(out.convert("RGBA"), ov).convert("RGB")
        return out
    return D, f, None


@fx("spotlight", 1, "Hiệu ứng sân khấu: làm tối xung quanh, 1-2 chùm đèn quét hội tụ vào chủ thể", "ra mắt nhân vật/ sản phẩm, sân khấu, tạo kịch tính", "tiếng bật đèn sân khấu, pad trầm", 3.5,
    [("--cx", dict(type=float, default=.5)), ("--cy", dict(type=float, default=.55)), ("--beams", dict(type=int, default=2, help="1 hoặc 2 chùm đèn")),
     ("--accent", dict(default="#FFF0C2")), ("--dark", dict(type=float, default=.22, help="độ sáng vùng tối 0.1-0.6"))])
def fx_spotlight(a):
    need(a, 1, 1); W, H = a.w, a.h; s = Src(a.src[0], W, H, a); D = a.dur; w4, h4 = max(2, W // 4), max(2, H // 4)
    yy, xx = np.mgrid[0:h4, 0:w4]; X, Y = xx * 4.0, yy * 4.0; nb = max(1, min(2, a.beams))
    srcs = [(W * .15, -H * .05), (W * .85, -H * .05)][:nb]

    def f(t):
        im = s.get(t, 1 + .05 * t / D); p = e_out(seg(t, 0, D * .55)); lit = np.zeros((h4, w4), np.float32); cone = np.zeros((h4, w4), np.float32)
        for i, (sx, sy) in enumerate(srcs):
            tx = mix(W * (.85 if i == 0 else .15), a.cx * W, p) + math.sin(t * 2 + i) * W * .02 * (1 - p * .6); ty = a.cy * H
            vx, vy = tx - sx, ty - sy; ln = math.hypot(vx, vy) + 1e-6; ux, uy = vx / ln, vy / ln
            dx, dy = X - sx, Y - sy; proj = dx * ux + dy * uy; perp = np.abs(dx * uy - dy * ux)
            rad = np.maximum(W * .04, proj * .22); c = np.where(proj > 0, np.clip(1 - (perp / rad) ** 2, 0, 1), 0)
            spot = np.exp(-((X - tx) ** 2 + (Y - ty) ** 2) / (2 * (W * .22) ** 2))
            lit = np.maximum(lit, np.clip(spot + c * .55, 0, 1)); cone = np.maximum(cone, c * .35)
        shade = Image.fromarray((np.clip(a.dark + (1 - a.dark) * lit, 0, 1) * 255).astype("uint8")).resize((W, H), BL)
        out = ImageChops.multiply(im, Image.merge("RGB", (shade,) * 3))
        return glow(out, Image.fromarray((np.clip(cone, 0, 1) * 255).astype("uint8")), a.accent)
    return D, f, None


@fx("textwave", 1, "Chữ động nâng cao: sóng chữ uốn lượn, treo chữ đung đưa từ trên xuống, hoặc chữ nổi 3D", "intro chữ, tiêu đề nổi bật, clip nhạc/ giải trí", "pop nhẹ lúc chữ hiện", 3.5,
    [("--text", dict(required=True, help="chữ ngắn, \\n xuống dòng")), ("--style", dict(choices=["wave", "hang", "3d"], default="wave")),
     ("--cy", dict(type=float, default=.46)), ("--size-text", dict(type=float, default=.12)), ("--accent", dict(default="#FFD54A")), ("--color", dict(default="#ffffff"))])
def fx_textwave(a):
    need(a, 1, 1); W, H = a.w, a.h; s = Src(a.src[0], W, H, a); txt = a.text.replace("\\n", "\n"); D = a.dur
    fs = W * a.size_text; fo = fit_font(a, txt, W * .82, H * .30) if max(font(a, fs).getlength(l) for l in txt.split("\n")) > W * .84 else font(a, fs)

    def f(t):
        im = s.get(t, 1 + .05 * t / D); inn = e_out(seg(t, 0, .5))
        if a.style == "wave":
            L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
            d.multiline_text((W / 2, H * a.cy), txt, font=fo, fill=a.color, anchor="mm", align="center", stroke_width=max(2, round(W * .005)), stroke_fill="#111111")
            arr = np.asarray(L); xs = np.arange(W); dy = (W * .018 * np.sin(xs / (W * .09) - t * 6.5) * inn).astype(int)
            out_a = np.zeros_like(arr)
            for x in range(W):
                sh = dy[x]
                if sh > 0: out_a[sh:, x] = arr[:-sh, x]
                elif sh < 0: out_a[:sh, x] = arr[-sh:, x]
                else: out_a[:, x] = arr[:, x]
            im.paste(Image.fromarray(out_a), (0, 0), Image.fromarray(out_a[:, :, 3]))
        elif a.style == "hang":
            chars = list(txt.replace("\n", " ")); adv = [fo.getlength(c) for c in chars]; tot = sum(adv) or 1; x = (W - tot) / 2
            dr = ImageDraw.Draw(im)
            for idx, (ch, cw) in enumerate(zip(chars, adv)):
                p = e_back(seg(t, idx * .05, idx * .05 + .55)); cx = x + cw / 2; cy = mix(-H * .1, H * a.cy, p); x += cw
                if ch == " ": continue
                sw = 14 * math.sin(t * 4.2 + idx * .7) * math.exp(-t * .35)
                dr.line((cx, 0, cx, cy - fs * .45), fill=a.accent, width=max(2, W // 360))
                G = max(16, round(cw * 2.2)); g = Image.new("RGBA", (G, G), (0, 0, 0, 0))
                ImageDraw.Draw(g).text((G / 2, G / 2), ch, font=fo, fill=a.color, anchor="mm", stroke_width=max(2, round(W * .004)), stroke_fill="#111111")
                g = g.rotate(sw, BL); put(im, g, cx, cy)
        else:  # 3d extruded text
            L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L); depth = max(6, round(W * .014)); sway = math.sin(t * 2.2) * W * .012
            ac = Image.new("RGB", (1, 1), a.accent).getpixel((0, 0))
            for k in range(depth, 0, -1):
                sh = .35 + .55 * (1 - k / depth); col = (int(ac[0] * sh), int(ac[1] * sh), int(ac[2] * sh), 255)
                d.multiline_text((W / 2 + k * (1.2 + sway / depth), H * a.cy + k * 1.1), txt, font=fo, fill=col, anchor="mm", align="center")
            d.multiline_text((W / 2, H * a.cy), txt, font=fo, fill=a.color, anchor="mm", align="center", stroke_width=max(2, round(W * .004)), stroke_fill="#111111")
            if inn < 1: L = cam(L, W, H, mix(.82, 1.0, inn))
            im.paste(L, (0, 0), L)
        return im
    return D, f, None


@fx("portal", 2, "Xé rách không gian (VFX tu tiên): vết nứt năng lượng phát sáng mở toạc cảnh trước, lộ cảnh sau", "chuyển cảnh kỳ ảo, game 3D, VFX tu tiên, công bố mạnh", "tiếng sấm/ năng lượng xé không gian + impact", 2.6,
    [("--angle", dict(type=float, default=14.0, help="góc nghiêng vết nứt (độ)")), ("--accent", dict(default="#00F0FF")), ("--at", dict(type=float, default=.22))])
def fx_portal(a):
    need(a, 2, 2); W, H = a.w, a.h; A, B = (Src(s, W, H, a) for s in a.src); D = a.dur; t1 = D * a.at; w4, h4 = max(2, W // 4), max(2, H // 4)
    yy, xx = np.mgrid[0:h4, 0:w4]; th = math.radians(a.angle); c, sn = math.cos(th), math.sin(th)
    dx, dy = xx * 4 - W / 2, yy * 4 - H / 2; u = dx * c + dy * sn; v = -dx * sn + dy * c
    jag = W * .018 * np.sin(v / (H * .045)) + W * .009 * np.cos(v / (H * .019))

    def f(t):
        if t < t1: return A.get(t, 1 + .03 * t / max(t1, .1))
        p = e_io(seg(t, t1, D * .92)); half = (p ** 1.7) * max(W, H) * .95; lh = H * (.15 + 1.1 * e_out(seg(t, t1, t1 + .45)))
        shape = np.maximum(0, 1 - (v / max(1, lh)) ** 2); wid = half * (shape ** .65) + W * .008 * e_out(seg(t, t1, t1 + .25)) * shape
        dist = np.abs(u + jag) - wid
        m = np.clip(-dist / max(4, W * .014), 0, 1)
        rim_dark = np.exp(-((dist - W * .018) / max(3, W * .014)) ** 2) * .65 * (1 - p * .6)
        edge = np.exp(-(dist / max(3, W * .026)) ** 2) * (1 - p * .45)
        core = np.exp(-(dist / max(2, W * .007)) ** 2) * (1 - p * .45)
        im = Image.composite(B.get(t - t1, 1.12 - .12 * p), A.get(t, 1 + .06 * p), Image.fromarray((m * 255).astype("uint8")).resize((W, H), BL))
        dk = Image.fromarray((np.clip(1 - rim_dark, .25, 1) * 255).astype("uint8")).resize((W, H), BL)
        im = ImageChops.multiply(im, Image.merge("RGB", (dk,) * 3))
        im = glow(im, Image.fromarray((np.clip(edge * 1.4, 0, 1) * 255).astype("uint8")), a.accent)
        return glow(im, Image.fromarray((np.clip(core * 1.2, 0, 1) * 255).astype("uint8")), "#ffffff")
    return D, f, lambda t: t1 < t < D * .92


@fx("colorthread", 1, "Chỉ màu (giữ 1 tông màu trên nền đen trắng) hoặc mặt nạ quét đổi tông màu HSL", "tạo điểm nhấn màu thời trang, chuyển tâm trạng, chỉ màu nghệ thuật", "whoosh mềm lúc quét màu", 3.0,
    [("--mode", dict(choices=["select", "shift"], default="select")), ("--hue", dict(type=float, default=15.0, help="tâm màu giữ lại 0-360 độ (0 đỏ, 35 vàng, 120 lục, 210 lam)")),
     ("--span", dict(type=float, default=42.0, help="độ rộng dải màu giữ lại (độ)")), ("--shift-deg", dict(type=float, default=140.0, help="độ xoay vòng màu khi --mode shift")),
     ("--at", dict(type=float, default=.22)), ("--accent", dict(default="#FFD54A"))])
def fx_colorthread(a):
    need(a, 1, 1); W, H = a.w, a.h; s = Src(a.src[0], W, H, a); D = a.dur; t1 = D * a.at; w4, h4 = max(2, W // 4), max(2, H // 4)
    xx = np.tile(np.linspace(0, 1, w4, dtype=np.float32), (h4, 1))

    def proc(im):
        hsv = np.asarray(im.convert("HSV"), np.float32)
        if a.mode == "shift":
            hsv[:, :, 0] = (hsv[:, :, 0] + a.shift_deg * 255.0 / 360.0) % 256.0
            hsv[:, :, 1] = np.clip(hsv[:, :, 1] * 1.15, 0, 255)
            return Image.fromarray(hsv.astype("uint8"), "HSV").convert("RGB")
        h0 = a.hue * 255.0 / 360.0; sp = a.span * 255.0 / 360.0
        dh = np.abs((hsv[:, :, 0] - h0 + 128.0) % 256.0 - 128.0)
        keep = np.clip(1.0 - (dh - sp * .5) / max(4.0, sp * .6), 0.0, 1.0)
        hsv[:, :, 1] = np.clip(hsv[:, :, 1] * (keep * 1.35), 0, 255)
        return Image.fromarray(hsv.astype("uint8"), "HSV").convert("RGB")

    def f(t):
        im = s.get(t, 1 + .05 * t / D); p = e_io(seg(t, t1, D * .82))
        if p <= 0: return im
        styled = proc(im)
        if p >= 1: return styled
        m = np.clip((p * 1.12 - xx) / .08, 0, 1); edge = np.exp(-((xx - p * 1.06) / .025) ** 2) * (1 - p * .4)
        out = Image.composite(styled, im, Image.fromarray((m * 255).astype("uint8")).resize((W, H), BL))
        return glow(out, Image.fromarray((np.clip(edge, 0, 1) * 255).astype("uint8")), a.accent)
    return D, f, lambda t: t1 < t < D * .85


@fx("space3d", 2, "Không gian 3D: máy quay bay lướt qua nhiều ảnh treo lơ lửng có phối cảnh và chiều sâu", "album kỷ niệm 3D, giới thiệu bộ sưu tập, recap hành trình", "nhạc nền, whoosh nhẹ mỗi lần lướt qua ảnh", 5.0,
    [("--accent", dict(default="#7DD3FC")), ("--tilt", dict(type=float, default=18.0, help="độ nghiêng phối cảnh (độ)"))])
def fx_space3d(a):
    need(a, 2, 8); W, H = a.w, a.h; n = len(a.src); cw, ch = round(W * .56), round(H * .44)
    ss = [Src(s, cw, ch, a) for s in a.src]; bg = blurred(Src(a.src[0], W, H, a).get(), W * .08, .22) if a.bg == "#000000" else nen(a, W, H)
    D = a.dur; F = W * 1.35; spacing = 1.15; rad = round(cw * .05); mk = rounded((cw, ch), rad)

    def card(im):
        im = im.copy(); ImageDraw.Draw(im).rounded_rectangle((2, 2, cw - 3, ch - 3), rad, outline=a.accent, width=max(2, cw // 120)); im.putalpha(mk); return im

    def f(t):
        im = bg.copy(); cam_z = mix(-.35, (n - 1) * spacing + .15, e_io(clamp(t / D)))
        items = []
        for i in range(n):
            z = i * spacing - cam_z + 1.35
            if z < .28 or z > 4.8: continue
            side = (-1) ** i * W * .22; yoff = math.sin(i * 1.7) * H * .07; yaw = math.radians(a.tilt * (-1) ** (i + 1))
            q = []
            for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                X = side + sx * cw * .5 * math.cos(yaw); Y = yoff + sy * ch * .5; Z = z + sx * (cw * .5 / F) * math.sin(yaw)
                k = 1.0 / max(.22, Z); q.append((W / 2 + X * k, H / 2 + Y * k))
            items.append((z, i, q))
        for z, i, q in sorted(items, reverse=True):
            shade = clamp(1.18 - z * .22, .30, 1.0); put_quad(im, card(ss[i].get(t)), q, shade)
        return im
    return D, f, lambda t: .05 < t / D < .95


@fx("teamintro", 2, "Intro nhiều nhân vật / Team 5 / MVP: chia dải chéo trượt lần lượt vào khung kèm tên", "giới thiệu đội hình, thành viên, nhóm bạn, top sản phẩm", "whoosh mỗi thành viên vào, impact ở tiêu đề", 4.0,
    [("--names", dict(default="", help="tên các thành viên ngăn bằng |")), ("--title", dict(default="")), ("--slant", dict(type=float, default=.09, help="độ nghiêng dải chia")), ("--accent", dict(default="#FFD54A"))])
def fx_teamintro(a):
    need(a, 2, 5); W, H = a.w, a.h; n = len(a.src); ss = [Src(s, W, H, a) for s in a.src]; names = [x.strip() for x in a.names.split("|")] if a.names else []
    bg = nen(a, W, H); D = a.dur; sl = W * a.slant; sw = W / n

    def f(t):
        im = bg.copy(); dr = ImageDraw.Draw(im)
        for i in range(n):
            p = e_back(seg(t, i * .18, i * .18 + .50))
            if p <= .01: continue
            x0, x1 = i * sw, (i + 1) * sw; dy = round((1 - clamp(p, 0, 1.08)) * H * (1 if i % 2 else -1))
            poly = [(x0 + sl, 0), (x1 + sl, 0), (x1 - sl, H), (x0 - sl, H)]
            m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon(poly, fill=255)
            src_im = ss[i].get(t, 1.04 + .03 * t / D)
            dx = round((x0 + x1) / 2 - W / 2)
            shifted = Image.new("RGB", (W, H), "#000000"); shifted.paste(src_im, (dx, dy))
            im = Image.composite(shifted, im, m); dr = ImageDraw.Draw(im)
            if i > 0: dr.line([(x0 + sl, 0), (x0 - sl, H)], fill=a.accent, width=max(3, W // 180))
            if i < len(names) and names[i]:
                # Dark bottom scrim behind names for high contrast over bright clothing
                sc = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sc).rectangle((x0 - sl, H * .72, x1 + sl, H * .85), fill=(8, 12, 20, 155))
                im = Image.alpha_composite(im.convert("RGBA"), Image.composite(sc, Image.new("RGBA", (W, H), (0, 0, 0, 0)), m)).convert("RGB")
                label(im, a, names[i], (x0 + x1) / 2, H * .785, W * .044, "#ffffff", alpha=e_out(seg(t, i * .18 + .35, i * .18 + .7)), maxw=.9 / n + .08)
        if a.title:
            tw = font(a, W * .085).getlength(a.title) + W * .10; bh = W * .12
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(ov).rounded_rectangle((W / 2 - tw / 2, H * .16 - bh / 2, W / 2 + tw / 2, H * .16 + bh / 2), radius=14, fill=(8, 12, 20, 175))
            im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
            label(im, a, a.title, W / 2, H * .16, W * .085, a.accent, alpha=e_out(seg(t, n * .18 + .1, n * .18 + .5)))
        return im
    return D, f, lambda t: t < n * .18 + .5


@fx("bullet", 2, "Bắn đạn xuyên khung hình: tia sáng lao xuyên ngang, vỡ tia lửa + rung khung chuyển cảnh", "chuyển cảnh hành động, game, giới thiệu mạnh", "tiếng súng/ laser + vỡ kính + impact", 2.4,
    [("--angle", dict(type=float, default=-12.0, help="góc đường bay (độ)")), ("--at", dict(type=float, default=.35)), ("--accent", dict(default="#FF9F1C"))])
def fx_bullet(a):
    need(a, 2, 2); W, H = a.w, a.h; A, B = (Src(s, W, H, a) for s in a.src); D = a.dur; t1 = D * a.at; rng = np.random.default_rng(a.seed)
    sparks = [(rng.uniform(0, 2 * math.pi), rng.uniform(W * .25, W * .75), rng.uniform(.04, .12)) for _ in range(28)]
    th = math.radians(a.angle); dx, dy = math.cos(th), math.sin(th)

    def f(t):
        hit = t1 + .14
        if t < hit:
            im = A.get(t, 1 + .04 * t / max(hit, .1))
            p = seg(t, t1, hit)
            if p > 0:
                x0, y0 = W * .5 + (p - .5) * W * 1.4 * dx, H * .5 + (p - .5) * W * 1.4 * dy
                x1, y1 = x0 - W * .28 * dx, y0 - W * .28 * dy
                im = glow(im, line_glow((W, H), [(x1, y1), (x0, y0)], W * .022, W * .045), a.accent)
                im = glow(im, line_glow((W, H), [(x1 * .3 + x0 * .7, y1 * .3 + y0 * .7), (x0, y0)], W * .010, W * .015), "#ffffff")
            return im
        u = t - hit; q = math.exp(-u * 8.5); shx, shy = q * .035 * math.sin(u * 95), q * .035 * math.cos(u * 82)
        im = cam(B.get(u, 1.08 - .08 * e_out(clamp(u / .6))), W, H, 1 + .08 * q, q * 4 * math.sin(u * 70), shx, shy)
        if u < .55:
            ov = Image.new("L", (W // 2, H // 2), 0); oc = Image.new("L", (W // 2, H // 2), 0)
            dr, dc = ImageDraw.Draw(ov), ImageDraw.Draw(oc)
            for ang, spd, ln in sparks:
                r1 = u * spd * 1.35 + W * .04; r0 = max(0, r1 - W * ln * 1.4 * (1 - u / .6))
                p0 = (W / 4 + r0 * math.cos(ang) / 2, H / 4 + r0 * math.sin(ang) / 2)
                p1 = (W / 4 + r1 * math.cos(ang) / 2, H / 4 + r1 * math.sin(ang) / 2)
                val = int(255 * clamp(1 - u / .55))
                dr.line([p0, p1], fill=val, width=max(3, W // 150))
                dc.line([p0, p1], fill=val, width=max(1, W // 360))
            im = glow(im, ov.filter(ImageFilter.GaussianBlur(3.5)), a.accent)
            im = glow(im, oc, "#FFFBEB")
        return flash(im, .55 * math.exp(-u * 14))
    return D, f, lambda t: t1 <= t <= t1 + .45


@fx("redeye", 1, "Trend mắt đỏ / mắt phát sáng: nhuộm đỏ huyết trong đồng tử + tia neon mảnh khoá chặt theo zoom", "trend TikTok, chân dung ngầu, game/ anime edit", "bass drop / impact đúng lúc mắt sáng", 2.6,
    [("--eyes", dict(default="0.44,0.38,0.56,0.38", help="toạ độ 2 đồng tử trên ảnh gốc: x1,y1,x2,y2 (tỉ lệ 0-1)")), ("--at", dict(type=float, default=.22)), ("--accent", dict(default="#CC0012"))])
def fx_redeye(a):
    need(a, 1, 1); W, H = a.w, a.h; s = Src(a.src[0], W, H, a); D = a.dur; t1 = D * a.at
    ex1, ey1, ex2, ey2 = (float(v) for v in a.eyes.split(",")); w2, h2 = max(2, W // 2), max(2, H // 2)
    yy, xx = np.mgrid[0:h2, 0:w2]; X, Y = xx * 2.0, yy * 2.0
    rgb_ac = np.array(Image.new("RGB", (1, 1), a.accent).getpixel((0, 0)), np.float32)

    def f(t):
        p = e_out(seg(t, t1, t1 + .30)); pulse = 1 + .08 * math.sin((t - t1) * 14) if t > t1 else 0
        z = 1 + .06 * e_out(seg(t, t1, D))
        im = s.get(t, 1.0)
        if p <= 0: return im
        im = ImageEnhance.Brightness(im).enhance(mix(1.0, .58, p))
        im = ImageEnhance.Contrast(im).enhance(mix(1.0, 1.24, p))
        iris_m = np.zeros((h2, w2), np.float32); flare_m = np.zeros((h2, w2), np.float32); core_m = np.zeros((h2, w2), np.float32)
        for ex, ey in ((ex1 * W, ey1 * H), (ex2 * W, ey2 * H)):
            dx, dy = X - ex, Y - ey; d = np.hypot(dx, dy)
            # 1. Deep crimson tint directly inside the pupil/iris
            iris_m = np.maximum(iris_m, np.exp(-(d / (W * .014 * pulse)) ** 2) * p)
            # 2. Focused crimson glow + razor-thin anamorphic streak (no salmon wash on nose)
            halo = np.exp(-(d / (W * .034 * pulse)) ** 2) * .68
            streak = np.exp(-(dy / (W * .0042)) ** 2) * np.exp(-(dx / (W * .13 * p)) ** 2) * .92
            flare_m = np.maximum(flare_m, np.clip((halo + streak) * p, 0, 1))
            core_m = np.maximum(core_m, np.exp(-(d / (W * .0055 * pulse)) ** 2) * p)
        # Tint iris directly (crimson replacement, not washed-out pink)
        im_arr = np.asarray(im, np.float32)
        im_m = np.asarray(Image.fromarray((np.clip(iris_m, 0, 1) * 255).astype("uint8")).resize((W, H), BL), np.float32)[..., None] / 255.0
        out = Image.fromarray(np.clip(im_arr * (1 - im_m * .85) + rgb_ac * (im_m * 1.15), 0, 255).astype("uint8"))
        out = glow(out, Image.fromarray((np.clip(flare_m, 0, 1) * 255).astype("uint8")), a.accent)
        out = glow(out, Image.fromarray((np.clip(core_m, 0, 1) * 255).astype("uint8")), "#FFE5E9")
        return cam(out, W, H, z)  # zoom AFTER drawing so glow stays 100% locked to pupils
    return D, f, lambda t: abs(t - t1) < .2


@fx("faceblur", 1, "Làm mờ vùng tròn viền mềm (che mặt/ biển số) hoặc chỉnh nét video HD kèm so sánh trước - sau", "che mặt nhanh, nâng nét clip mờ thành HD", "không cần tiếng", 3.0,
    [("--mode", dict(choices=["blur", "hd"], default="blur")), ("--cx", dict(type=float, default=.5)), ("--cy", dict(type=float, default=.35)),
     ("--r", dict(type=float, default=.16, help="bán kính vùng mờ (tỉ lệ bề ngang)")), ("--strength", dict(type=float, default=1.0, help="độ mạnh 0.5-2.0")),
     ("--compare", dict(action="store_true", help="quét đường chia trước/ sau khi --mode hd"))])
def fx_faceblur(a):
    need(a, 1, 1); W, H = a.w, a.h; s = Src(a.src[0], W, H, a); D = a.dur; w4, h4 = max(2, W // 4), max(2, H // 4)
    yy, xx = np.mgrid[0:h4, 0:w4]; dm = np.hypot(xx * 4 - a.cx * W, (yy * 4 - a.cy * H) * .85); R = W * a.r
    m_blur = Image.fromarray((np.clip((R - dm) / max(4, R * .35), 0, 1) * 255).astype("uint8")).resize((W, H), BL)

    def f(t):
        im = s.get(t, 1 + .03 * t / D)
        if a.mode == "blur":
            bl = blurred(im, W * .045 * a.strength)
            return Image.composite(bl, im, m_blur)
        hd = im.filter(ImageFilter.UnsharpMask(radius=2.6, percent=int(180 * a.strength), threshold=2))
        hd = ImageEnhance.Contrast(hd).enhance(1 + .14 * a.strength)
        if not a.compare: return hd
        soft = im.filter(ImageFilter.GaussianBlur(max(1.2, W * .0035)))
        x0 = round(W * e_io(seg(t, D * .15, D * .85)))
        out = soft.copy(); out.paste(hd.crop((0, 0, x0, H)), (0, 0))
        if 2 < x0 < W - 2:
            ImageDraw.Draw(out).line([(x0, 0), (x0, H)], fill="#ffffff", width=max(2, W // 270))
            fl = font(a, W * .034)
            if x0 > W * .22: label(out, a, "HD", x0 - W * .08, H * .86, W * .036, "#F5C451")
            if x0 < W * .78: label(out, a, "GỐC", x0 + W * .09, H * .86, W * .036, "#E2E8F0")
        return out
    return D, f, None


def auto_cutout(path):
    """Tự động tách nền chủ thể bằng rembg (nạp muộn để không làm hỏng smoke_test khi chưa cài)."""
    try:
        from rembg import remove
    except ImportError:
        return None
    im = ImageOps.exif_transpose(Image.open(path)).convert("RGBA")
    return remove(im).convert("RGBA")


def _grunge_splatter(W, H, seed):
    """Vết mực/ cọ vẩy hữu cơ bất đối xứng (mỗi góc mật độ khác nhau, không lặp kiểu tia gai đều)."""
    rng = np.random.default_rng(seed)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    ink = (14, 14, 18, 248)
    # Asymmetric corner weights: 2 bold corners + 2 lighter accent corners
    specs = [
        (0, 0, 1, 1, 1.05),
        (W, 0, -1, 1, 0.72),
        (0, H, 1, -1, 0.65),
        (W, H, -1, -1, 1.15),
    ]
    for cx0, cy0, sx, sy, wt in specs:
        # Organic ragged brush mass using multi-frequency wobble (no uniform spikes)
        ph1, ph2, ph3 = rng.uniform(0, 6.28, 3)
        pts = [(cx0, cy0)]
        for k in range(36):
            th = (k / 35.0) * (math.pi * .52)
            wob = 1.0 + .28 * math.sin(th * 5 + ph1) + .18 * math.cos(th * 11 + ph2) + .12 * math.sin(th * 19 + ph3)
            r = min(W, H) * .20 * wt * wob
            pts.append((cx0 + sx * r * math.cos(th), cy0 + sy * r * math.sin(th)))
        d.polygon(pts, fill=ink)
        # 2-4 sweeping dry-brush smears + organic scattered ink drops
        for _ in range(int(3 + 3 * wt)):
            th = rng.uniform(.08, math.pi * .45)
            r0 = min(W, H) * rng.uniform(.12, .22) * wt; ln = min(W, H) * rng.uniform(.07, .16) * wt
            w0 = min(W, H) * rng.uniform(.008, .022)
            x0, y0 = cx0 + sx * r0 * math.cos(th), cy0 + sy * r0 * math.sin(th)
            x1, y1 = cx0 + sx * (r0 + ln) * math.cos(th), cy0 + sy * (r0 + ln) * math.sin(th)
            nx, ny = -sy * math.sin(th) * w0, sx * math.cos(th) * w0
            d.polygon([(x0 - nx, y0 - ny), (x0 + nx, y0 + ny), (x1 + nx * .2, y1 + ny * .2), (x1 - nx * .2, y1 - ny * .2)], fill=ink)
        for _ in range(int(14 * wt)):
            th = rng.uniform(.02, math.pi * .49); r = min(W, H) * rng.uniform(.18, .38) * wt
            rx, ry = cx0 + sx * r * math.cos(th), cy0 + sy * r * math.sin(th)
            rx_s, ry_s = min(W, H) * rng.uniform(.003, .013), min(W, H) * rng.uniform(.003, .011)
            d.ellipse((rx - rx_s, ry - ry_s, rx + rx_s, ry + ry_s), fill=ink)
    return ov


def _hollow_chevron(dr, x, y, sz, lw, flip=False):
    """Vẽ mũi tên nét đôi rỗng bên trong (>>> kiểu doodle p69)."""
    s = -1 if flip else 1
    t = sz * .30
    outer = [(x, y - sz), (x + s * sz * .95, y), (x, y + sz),
             (x - s * t, y + sz), (x + s * (sz * .95 - t), y), (x - s * t, y - sz)]
    dr.polygon(outer, outline="#FFFFFF", width=lw)


@fx("charintro", 1, "Intro nhân vật chuẩn p69 (Ezreal/ Sett): nền grunge màu đậm, vết mực vẩy góc, nhân vật tách nền tràn khung + bóng đen lệch, 2 dải chữ hình thoi, doodle rỗng và tiêu đề nghiêng", "intro nhân vật game/ chân dung/ KOL, mở đầu ấn tượng", "nhạc nhịp rõ + whoosh + flash impact lúc nhân vật xuất hiện", 4.0,
    [("--title", dict(default="THE STAR\\nMY SUNSHINE", help="tên nhân vật 2 dòng, \\n xuống dòng")),
     ("--ribbon", dict(default="MY SUNSHINE", help="chữ lặp trên 2 dải băng trắng chạy chéo")),
     ("--subject", dict(default=None, help="PNG tách nền nhân vật; bỏ trống sẽ tự tách nền bằng rembg nếu đã cài")),
     ("--side", dict(choices=["left", "right"], default="left", help="vị trí nhân vật (chữ tự đặt phía đối diện)")),
     ("--accent", dict(default="#DFA406", help="màu nền chủ đạo (#DFA406 vàng Ezreal, #C92026 đỏ Sett)"))])
def fx_charintro(a):
    need(a, 1, 1); W, H = a.w, a.h; D = a.dur; is_left = a.side == "left"
    bg_col = a.accent if a.bg == "#000000" else a.bg
    # 1. Load transparent cutout (explicit --subject or auto rembg)
    raw_sub = Image.open(a.subject).convert("RGBA") if a.subject else auto_cutout(a.src[0])
    if raw_sub is not None:
        bbox = raw_sub.getbbox()
        if bbox: raw_sub = raw_sub.crop(bbox)
        target_h = round(H * (.98 if W > H else .72))
        sc0 = target_h / max(1, raw_sub.height)
        nw0, nh0 = max(4, round(raw_sub.width * sc0)), target_h
        sub_im = raw_sub.resize((nw0, nh0), Image.LANCZOS)
    else:
        cw, ch = round(W * (.38 if W > H else .62)), round(H * (.86 if W > H else .58))
        raw = Src(a.src[0], cw, ch, a).get(0).convert("RGBA")
        raw.putalpha(rounded((cw, ch), round(cw * .03)))
        sub_im = raw
    sh_al = sub_im.getchannel("A")
    shadow_im = Image.new("RGBA", sub_im.size, (14, 14, 18, 255)); shadow_im.putalpha(sh_al)

    # 2. Textured background (subtle grunge vignette & grain, never flat plastic)
    rng = np.random.default_rng(a.seed)
    base_rgb = np.array(Image.new("RGB", (1, 1), bg_col).getpixel((0, 0)), np.float32)
    yy, xx = np.mgrid[0:H // 4, 0:W // 4]
    vig = 1.0 - .22 * (((xx / (W / 4) - .5) * 2) ** 2 + ((yy / (H / 4) - .5) * 2) ** 2) * .5
    grain = rng.normal(0, 7.0, (H // 4, W // 4))
    bg_arr = np.clip(base_rgb[None, None, :] * vig[..., None] + grain[..., None], 0, 255).astype("uint8")
    bg_tex = Image.fromarray(bg_arr).resize((W, H), BL)
    splat = _grunge_splatter(W, H, a.seed)
    bg_tex.paste(splat, (0, 0), splat)

    # 3. Repeating white ticker-tape ribbon with SOLID DIAMOND polygon dividers & high-contrast text color
    rb_h = max(44, round(min(W, H) * .078)); rb_w = round(math.hypot(W, H) * 1.45)
    rb_font = font(a, rb_h * .58); txt_u = a.ribbon.upper()
    tw_u = round(rb_font.getlength(txt_u)); dm_s = round(rb_h * .24); uw = tw_u + dm_s * 5
    # Auto-darken bright ribbon text colors (e.g. yellow -> rich ochre #966800) so contrast on white >= 4.5:1
    lum_bg = 0.299 * base_rgb[0] + 0.587 * base_rgb[1] + 0.114 * base_rgb[2]
    rb_rgb = tuple(int(v * (.66 if lum_bg > 140 else .92)) for v in base_rgb)
    rb_col = "#%02x%02x%02x" % rb_rgb
    strip = Image.new("RGBA", (rb_w + uw * 2, rb_h), (252, 252, 252, 252))
    rd = ImageDraw.Draw(strip)
    for x in range(0, strip.width, uw):
        rd.text((x + dm_s * 2, rb_h / 2), txt_u, font=rb_font, fill=rb_col, anchor="lm")
        dx_d = x + dm_s * 2 + tw_u + dm_s * 1.5; dy_d = rb_h / 2
        rd.polygon([(dx_d, dy_d - dm_s), (dx_d + dm_s, dy_d), (dx_d, dy_d + dm_s), (dx_d - dm_s, dy_d)], fill=rb_col)

    # 4. Two-line comic/poster tilted title: strong hierarchy (line 1 ~58% of huge bold line 2) + hard 3D block shadow!
    t_lines = a.title.replace("\\n", "\n").split("\n")
    l1 = t_lines[0] if len(t_lines) > 1 else ""
    l2 = t_lines[-1]
    f2 = fit_font(a, l2, W * (.49 if W > H else .88), H * (.23 if W > H else .13))
    f1 = font(a, max(16, round(f2.size * .58))) if l1 else None
    title_box = Image.new("RGBA", (round(W * .64), round(H * .48)), (0, 0, 0, 0))
    td = ImageDraw.Draw(title_box); tcx, tcy = title_box.width / 2, title_box.height / 2
    sw_t = max(4, round(min(W, H) * .0085)); sh_steps = max(7, round(min(W, H) * .011)); sh_dx = 1 if is_left else -1
    y1 = tcy - f2.size * .58; y2 = tcy + (f2.size * .34 if l1 else 0)
    # Extruded hard comic 3D block drop shadow
    for k in range(sh_steps, 0, -1):
        ox, oy = k * sh_dx, round(k * 1.15)
        if l1: td.text((tcx + ox, y1 + oy), l1, font=f1, fill=(14, 14, 18, 255), anchor="mm", stroke_width=sw_t, stroke_fill=(14, 14, 18, 255))
        td.text((tcx + ox, y2 + oy), l2, font=f2, fill=(14, 14, 18, 255), anchor="mm", stroke_width=sw_t + 1, stroke_fill=(14, 14, 18, 255))
    if l1: td.text((tcx, y1), l1, font=f1, fill="#FFFFFF", anchor="mm", stroke_width=sw_t, stroke_fill="#101218")
    td.text((tcx, y2), l2, font=f2, fill="#FFFFFF", anchor="mm", stroke_width=sw_t + 1, stroke_fill="#101218")
    title_rot = title_box.rotate(5 if is_left else -5, Image.BICUBIC, expand=True)

    char_cx = W * (.27 if is_left else .73) if W > H else W * .5
    tx_pos = W * (.66 if is_left else .34) if W > H else W * .5
    ty_pos = H * (.46 if W > H else .20)

    def draw_doodles(im, p, t):
        if p <= 0: return
        # Stepped 5-fps comic micro-wiggle & pulse for living poster energy
        step_ph = int(t * 5)
        wig = (1 if step_ph % 2 == 0 else -1) * min(W, H) * .004
        pul = 1.0 + (.06 if step_ph % 3 == 0 else 0.0)
        dr = ImageDraw.Draw(im); lw = max(4, round(min(W, H) * .0055))
        sz = min(W, H) * .044 * clamp(p, 0, 1.1) * pul
        ux = W * (.07 if is_left else .85) + wig; uy = H * .19 - wig * .5
        for k in range(2): _hollow_chevron(dr, ux + k * sz * 1.15, uy, sz, lw, flip=not is_left)
        lx = W * (.82 if is_left else .10) - wig; ly = H * .75 + wig * .5
        for k in range(2): _hollow_chevron(dr, lx + k * sz * .95, ly, sz * .78, lw, flip=not is_left)
        # Bold hand-drawn 4-point sparkle star matching chevron stroke weight + tiny accent rays
        sx, sy = W * (.89 if is_left else .11), H * .25 + wig; sr = min(W, H) * .048 * clamp(p, 0, 1.1) * pul
        pts = [(sx + (sr if i % 2 == 0 else sr * .28) * math.cos(math.radians(i * 45 - 90)),
                sy + (sr if i % 2 == 0 else sr * .28) * math.sin(math.radians(i * 45 - 90))) for i in range(8)]
        dr.polygon(pts, outline="#FFFFFF", width=lw + 1)
        for ang_r in (45, 135, 225, 315):
            r1, r2 = sr * .68, sr * .95; rad = math.radians(ang_r)
            dr.line([(sx + r1 * math.cos(rad), sy + r1 * math.sin(rad)), (sx + r2 * math.cos(rad), sy + r2 * math.sin(rad))], fill="#FFFFFF", width=max(3, lw - 1))

    def f(t):
        im = bg_tex.copy()
        off = int((t * W * .24) % uw)
        # Hold-phase micro-motion: slow zoom 1.00 -> 1.045 + subtle opposing parallax drift
        hold_p = clamp((t - .50) / max(.5, D - .50))
        ang_top = 15 if is_left else -15
        rt = strip.crop((off, 0, off + rb_w, rb_h)).rotate(ang_top, BL, expand=True)
        put(im, rt, W * (.62 if is_left else .38), H * .12)

        p_in = e_back(seg(t, .08, .48)); sc = mix(.88, 1.0, clamp(p_in, 0, 1.05)) * (1.0 + .045 * hold_p)
        drift_c = hold_p * W * .010 * (1 if is_left else -1)
        dx_s = round(min(W, H) * .028 * (1 if is_left else -1)); dy_s = round(min(W, H) * .022)
        nw, nh = max(4, round(sub_im.width * sc)), max(4, round(sub_im.height * sc))
        sh_r = shadow_im.resize((nw, nh), BL); ch_r = sub_im.resize((nw, nh), BL)
        cy_now = H - nh / 2 + H * .02
        put(im, sh_r, char_cx + drift_c + dx_s, cy_now + dy_s)
        put(im, sh_r if t < .22 else ch_r, char_cx + drift_c, cy_now)

        ang_bot = -14 if is_left else 14
        o2 = uw - off
        rb = strip.crop((o2, 0, o2 + rb_w, rb_h)).rotate(ang_bot, BL, expand=True)
        put(im, rb, W * (.45 if is_left else .55), H * .80)

        p_tx = e_out(seg(t, .24, .60))
        if p_tx > 0:
            tr = title_rot.copy()
            if p_tx < 1: tr.putalpha(tr.getchannel("A").point(lambda v: int(v * p_tx)))
            slide_x = (1 - p_tx) * W * (.07 if is_left else -.07) - hold_p * W * .008 * (1 if is_left else -1)
            put(im, tr, tx_pos + slide_x, ty_pos)
        draw_doodles(im, e_back(seg(t, .36, .72)), t)
        return flash(im, .42 * math.exp(-((t - .22) / .08) ** 2)) if .16 < t < .48 else im
    return D, f, lambda t: t < .70


# ------------------------------------------------------------------ xuất
def sampled(f, fast, t, fps, n):
    if n < 2 or not fast or not fast(t): return f(t)
    acc = None
    for k in range(n):  # nhoè chuyển động: trung bình nhiều thời điểm trong nửa khung hình
        x = np.asarray(f(t + k / n * .6 / fps), np.uint16); acc = x.copy() if acc is None else acc + x
    return Image.fromarray((acc // n).astype("uint8"))


def render(a):
    global TMP
    spec = FX[a.fx]; a.w, a.h = (int(v) for v in a.size.lower().split("x")); a.w -= a.w % 2; a.h -= a.h % 2
    if a.draft: a.w, a.h = a.w // 4 * 2, a.h // 4 * 2
    if not a.out and not a.sheet: die("thêm --out tep.mp4 (dựng video) hoặc --sheet xem.jpg (xem nhanh)")
    if a.dur is None: a.dur = spec["dur"]
    if a.out and any(Path(s).resolve() == Path(a.out).resolve() for s in a.src): die("--out trùng tệp nguồn")
    TMP = tempfile.mkdtemp(prefix="fxkit-"); Src.cache.clear()
    try:
        dur, f, fast = spec["fn"](a); n = round(dur * a.fps)
        if n < 2: die("thời lượng quá ngắn")
        if a.sheet:
            k = a.frames; cw = round(1500 / min(k, 8)); chh = round(cw * a.h / a.w); rows = math.ceil(k / 8); S = Image.new("RGB", (cw * min(k, 8), chh * rows), "#777777")
            for i in range(k):
                t = (n - 1) / a.fps * i / max(1, k - 1); S.paste(sampled(f, fast, t, a.fps, a.blur).resize((cw - 4, chh - 4), Image.LANCZOS), (i % 8 * cw + 2, i // 8 * chh + 2))
            Path(a.sheet).parent.mkdir(parents=True, exist_ok=True); S.save(a.sheet, quality=90); print(f"Bảng xem: {a.sheet} ({dur:.2f}s)")
        if a.out:
            Path(a.out).parent.mkdir(parents=True, exist_ok=True); D = n / a.fps
            au = ["-ss", str(a.music_in), "-t", f"{D:.3f}", "-i", a.music] if a.music else []
            am = ["-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "192k", "-af", f"afade=t=out:st={max(0, D - .4):.2f}:d=0.4,apad", "-t", f"{D:.3f}"] if a.music else []
            p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{a.w}x{a.h}", "-r", str(a.fps), "-i", "-", *au, *am, "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-crf", str(a.crf), "-preset", "medium", "-pix_fmt", "yuv420p",
                                  "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", str(a.out)], stdin=subprocess.PIPE, stderr=subprocess.PIPE)
            try:
                for i in range(n): p.stdin.write(sampled(f, fast, i / a.fps, a.fps, a.blur).convert("RGB").tobytes())
                p.stdin.close()
            except (BrokenPipeError, OSError): pass
            err = p.stderr.read().decode("utf8", "replace")
            if p.wait(): die("ffmpeg: " + err[-400:])
            print(f"Đã dựng: {a.out} ({a.w}x{a.h}, {D:.2f}s)")
        return dur
    finally:
        shutil.rmtree(TMP, ignore_errors=True)


def cmd_list():
    for k, v in FX.items(): print(f"{k:10} {v['desc']}\n{'':10} dùng cho: {v['use']}\n{'':10} tiếng: {v['sound']}\n")


def cmd_batch(a, ap):
    f = Path(a.file).resolve(); spec = json.loads(f.read_text("utf-8")); os.chdir(f.parent); com = spec.get("common", {}); outs = []; jobs = spec.get("jobs") or die("batch: thiếu jobs")
    parsed = []
    for i, j in enumerate(jobs):
        j = {**com, **j}; src = j.pop("src", []); name = j.pop("fx"); argv = [name, *([src] if isinstance(src, str) else src)]
        if a.sheet: j["sheet"] = str(Path(j.pop("out")).with_suffix(".jpg"))
        if a.draft: j["draft"] = True
        for k, v in j.items():
            if v is True: argv.append("--" + k)
            elif v not in (False, None): argv.append(f"--{k}={v}")
        parsed.append(ap.parse_args(argv))
    for q in parsed: print(f"[{q.fx}]"); render(q); outs.append(q.out)
    if spec.get("join") and not a.sheet:
        sizes = {(q.w, q.h, q.fps) for q in parsed}
        if len(sizes) > 1: die("join: các đoạn phải cùng size và fps")
        inp, n = [], len(outs)
        for o in outs: inp += ["-i", o]
        m = spec.get("music"); fc = "".join(f"[{i}:v]" for i in range(n)) + f"concat=n={n}:v=1[v]"
        run(["ffmpeg", "-v", "error", "-y", *inp, *(["-i", m] if m else []), "-filter_complex", fc, "-map", "[v]", *(["-map", f"{n}:a", "-c:a", "aac", "-b:a", "192k", "-shortest"] if m else []), "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", spec["join"]]); print("Đã nối:", spec["join"])


def cmd_moc(a):
    """Giây có chuyển động mạnh nhất, để đặt tiếng động đúng hình. Đo lại mỗi khi đổi --dur hoặc số ảnh."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", a.file, "-vf", "fps=30,scale=108:192,format=gray", "-f", "rawvideo", "-"], capture_output=True, stdin=subprocess.DEVNULL)
    f = np.frombuffer(r.stdout, "u1").reshape(-1, 192, 108).astype(float)
    if len(f) < 3: sys.exit(f"Không đọc được hình từ {a.file}: {r.stderr.decode('utf8', 'replace').strip()}")
    d = np.abs(np.diff(f, axis=0)).mean((1, 2)); top = max(d.max(), 1e-9); o = []
    while len(o) < a.n and d.max() >= max(.8, .2 * top): p = int(d.argmax()); o.append(((p + 1) / 30, d[p] / top)); d[max(0, p - 7):p + 8] = 0
    print("  ".join(f"{t:.2f}s ({v:.0%})" for t, v in sorted(o)) or "Không có chuyển động rõ.")


def main():
    for s in (sys.stdout, sys.stderr): s.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Bộ hiệu ứng dựng video: ảnh/ clip vào, MP4 ra"); sub = ap.add_subparsers(dest="fx", required=True)
    sub.add_parser("list", help="liệt kê hiệu ứng"); b = sub.add_parser("batch", help="chạy nhiều hiệu ứng từ JSON"); b.add_argument("file"); b.add_argument("--sheet", action="store_true", help="chỉ xuất bảng xem"); b.add_argument("--draft", action="store_true")
    m = sub.add_parser("moc", help="đo giây chuyển động mạnh của MP4 để đặt tiếng động"); m.add_argument("file"); m.add_argument("-n", type=int, default=12, help="số mốc tối đa")
    for k, v in FX.items():
        p = sub.add_parser(k, help=v["desc"], description=f"{v['desc']}. Dùng cho: {v['use']}. Tiếng: {v['sound']}."); p.add_argument("src", nargs="+" if v["n"] else "*", help="ảnh hoặc clip")
        for n, kw in v["extra"]: p.add_argument(n, **kw)
        p.add_argument("--out", help="tệp MP4"); p.add_argument("--sheet", help="xuất bảng khung hình JPG"); p.add_argument("--frames", type=int, default=8, help="số khung trong --sheet"); p.add_argument("--dur", type=float, default=None, help=f"giây (mặc định {v['dur'] or 'theo số ảnh'})")
        p.add_argument("--size", default="1080x1920"); p.add_argument("--fps", type=int, default=30); p.add_argument("--draft", action="store_true", help="nửa độ phân giải, dựng nhanh"); p.add_argument("--blur", type=int, default=3, help="nhoè chuyển động, 1 = tắt"); p.add_argument("--crf", type=int, default=16)
        p.add_argument("--music", help="nhạc, ghép luôn vào video"); p.add_argument("--music-in", type=float, default=0); p.add_argument("--beats", help="JSON {beats:[giây]}"); p.add_argument("--bpm", type=float)
        p.add_argument("--src-in", type=float, default=0, help="bắt đầu từ giây nào của clip"); p.add_argument("--max-src", type=float, default=30, help="đọc tối đa bao nhiêu giây clip"); p.add_argument("--focus", type=float, default=.5, help="giữ phần nào khi cắt khung: 0 trên, 1 dưới")
        p.add_argument("--font"); p.add_argument("--bg", default="#000000", help="màu nền; cards, cube, popout nhận cả dải \"#F0F6FF,#A0C6FA\""); p.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    if a.fx == "list": cmd_list()
    elif a.fx == "moc": cmd_moc(a)
    elif a.fx == "batch": cmd_batch(a, ap)
    else: render(a)


if __name__ == "__main__": main()
