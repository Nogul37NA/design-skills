"""Chữ và ánh sáng đi cùng người trong clip: tự tách người từng khung rồi đặt lớp ra sau lưng, vòng quanh người.

    python subjectkit.py list
    python subjectkit.py mask   clip.mp4 --sheet tach.jpg                                  # xem tách nền có sạch không
    python subjectkit.py behind clip.mp4 --text "ĐÀ LẠT" --out sau-lung.mp4
    python subjectkit.py orbit  clip.mp4 --text "Mùa hè rực rỡ nhé" --capcut thu-muc --name "Tên"
    python subjectkit.py lines  clip.mp4 --out net-ve.mp4
    python subjectkit.py glass  clip.mp4 --text "Minh Anh | Đầu bếp" --logo logo.png --stats "103 bài viết|47K theo dõi" --out the.mp4

Tách nền dùng rembg (python -m pip install rembg onnxruntime), khoảng nửa giây mỗi khung, có nhớ lại cho lần chạy sau.
Clip phông xanh: --key "#00FF00", nhanh hơn nhiều và không cần rembg.
"""
import argparse
import hashlib
import json
import math
import sys
import tempfile
import unicodedata
from pathlib import Path

KIT = Path(__file__).resolve().parents[2] / "capcut-draft" / "scripts"
if not (KIT / "layerkit.py").is_file():
    sys.exit(f"LỖI: cần skill capcut-draft cạnh skill này ({KIT / 'layerkit.py'})")
sys.path.insert(0, str(KIT))
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
from layerkit import cv2  # noqa: E402  (báo cách cài nếu thiếu)
from layerkit import (FONT, IMG, Clip, Layer, blank, clamp, common, deliver, die, e_expo, e_io, e_out, fade, from_pil, load,  # noqa: E402
                      media_dur, mix, over, place, rgb, run, seg, show_from)

NET = 320  # cạnh ảnh đưa vào mạng tách nền


def guided(I, p, r, eps=4e-4):
    """Kéo mép mặt nạ thô bám theo mép thật trong ảnh (guided filter). I, p: 0..1."""
    def box(x): return cv2.blur(x, (2 * r + 1, 2 * r + 1))
    mi, mp = box(I), box(p)
    a = (box(I * p) - mi * mp) / (box(I * I) - mi * mi + eps)
    return box(a) * I + box(mp - a * mi)


class Matte:
    """Mặt nạ người theo thời gian. at(t) trả về mảng 0..255 cỡ khung; tính khi cần và nhớ lại trên đĩa."""

    def __init__(self, a, clip, W, H, dur):
        self.a, self.clip, self.W, self.H, self.dur, self.net, self.mem = a, clip, W, H, dur, None, {}
        st = Path(a.clip).stat()
        key = f"{Path(a.clip).resolve()}|{st.st_size}|{st.st_mtime_ns}|{a.start}|{a.fps}|{a.focus}|{W / H:.3f}|{a.model}|{a.key}|{a.key_range}"
        self.dir = Path(tempfile.gettempdir()) / "subjectkit" / hashlib.md5(key.encode()).hexdigest()[:16]
        self.dir.mkdir(parents=True, exist_ok=True)
        self.n = max(1, round(dur * a.fps))
        self.done = 0

    def raw(self, i):
        """Mặt nạ thô NET x NET của khung i."""
        i = 0 if self.clip.photo else int(clamp(i, 0, self.n - 1))
        if i in self.mem: return self.mem[i]
        f = self.dir / f"{i:05d}.png"
        if f.is_file():
            m = np.array(Image.open(f))
        else:
            im = cv2.resize(self.clip.at(i / self.a.fps)[..., :3], (NET, NET), interpolation=cv2.INTER_AREA)
            m = self.chroma(im) if self.a.key else self.predict(im)
            Image.fromarray(m).save(f)
            self.done += 1
            if self.done % 50 == 0: print(f"  đã tách {self.done} khung")
        self.mem[i] = m
        if len(self.mem) > 400: self.mem.pop(next(iter(self.mem)))
        return m

    def predict(self, im):
        if self.net is None:
            try:
                from rembg import new_session
            except ImportError:
                die("cần rembg để tách người. Cài: python -m pip install rembg onnxruntime. Hoặc quay phông xanh rồi dùng --key")
            print(f"  tách người bằng mô hình {self.a.model} (lần đầu có thể phải tải mô hình về)")
            self.net = new_session(self.a.model)
        return np.array(self.net.predict(Image.fromarray(im))[0].convert("L").resize((NET, NET)))

    def chroma(self, im):
        lab = cv2.cvtColor(im, cv2.COLOR_RGB2LAB).astype(np.float32)
        k = cv2.cvtColor(np.array([[rgb(self.a.key)]], np.uint8), cv2.COLOR_RGB2LAB).astype(np.float32)[0, 0]
        d = np.hypot(lab[..., 1] - k[1], lab[..., 2] - k[2])
        lo = self.a.key_range
        return (np.clip((d - lo) / (lo * 0.6), 0, 1) * 255).astype(np.uint8)

    def small(self, i):
        """Trung vị ba khung liền nhau cho mép đỡ nháy, bỏ các mảng rời nhỏ."""
        if self.clip.photo or self.n < 3: m = self.raw(i)
        else:
            a, b, c = (self.raw(j) for j in (i - 1, i, i + 1))
            m = np.maximum(np.minimum(a, b), np.minimum(np.maximum(a, b), c))
        n, lab, st, _ = cv2.connectedComponentsWithStats((m > 90).astype(np.uint8))
        if n > 2:
            big = st[1:, cv2.CC_STAT_AREA].max()
            drop = np.isin(lab, [j for j in range(1, n) if st[j, cv2.CC_STAT_AREA] < big * 0.12])
            if drop.any(): m = np.where(cv2.dilate(drop.astype(np.uint8), np.ones((7, 7))) > 0, 0, m).astype(np.uint8)
        return m

    def at(self, t):
        i = 0 if self.clip.photo else int(clamp(round(t * self.a.fps), 0, self.n - 1))
        if getattr(self, "hit", (None,))[0] == i: return self.hit[1]
        m = cv2.resize(self.small(i), (self.W, self.H), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
        g = cv2.cvtColor(self.clip.at(t)[..., :3], cv2.COLOR_RGB2GRAY).astype(np.float32) / 255
        m = guided(g, m, max(2, round(min(self.W, self.H) * 0.008)))
        m = np.clip((m - 0.18) / 0.64, 0, 1)
        self.hit = (i, (m * 255).astype(np.uint8))
        return self.hit[1]


class Track:
    """Vị trí người đã làm mượt: cho vòng chữ và thẻ bám theo mà không giật."""

    def __init__(self, a, mt, W, H, dur):
        self.W, self.H = W, H
        step = 0.2
        self.ts = np.arange(0, dur + step, step) if not mt.clip.photo else np.array([0.0])
        rows = []
        self.cover = np.zeros((NET, NET), np.float32)
        for t in self.ts:
            m = mt.raw(round(t * a.fps)).astype(np.float32) / 255
            self.cover += m / len(self.ts)
            b = m > 0.5
            if b.mean() < 0.01: rows.append([np.nan] * 5); continue
            ys, xs = np.nonzero(b)
            top, bot = np.percentile(ys, 1) / NET, np.percentile(ys, 99) / NET
            y = a.cy if a.cy is not None else top + (bot - top) * 0.62
            q = xs[np.abs(ys / NET - y) < 0.05]
            if len(q) < 5: q = xs
            l, r = np.percentile(q, 2) / NET, np.percentile(q, 98) / NET
            rows.append([(l + r) / 2, y, r - l, top, bot])
        R = np.array(rows, np.float64)
        ok = ~np.isnan(R[:, 0])
        if not ok.any(): die("không tìm thấy người hay vật nổi bật trong clip. Xem bằng lệnh mask, thử --model u2net_human_seg hoặc isnet-general-use")
        if ok.mean() < 0.8: print(f"  cảnh báo: {100 - ok.mean() * 100:.0f}% thời gian không thấy người, lớp sẽ đứng ở chỗ cuối cùng thấy được")
        for c in range(5): R[:, c] = np.interp(self.ts, self.ts[ok], R[ok, c])
        self.R = R

    def at(self, t, sig=0.45):
        w = np.exp(-0.5 * ((self.ts - t) / sig) ** 2) + 1e-9
        cx, cy, wd, top, bot = (self.R * w[:, None]).sum(0) / w.sum()
        return cx * self.W, cy * self.H, wd * self.W, top * self.H, bot * self.H


def behind_mask(im, m):
    """Xoá phần nằm sau người."""
    inv = 255 - m
    return cv2.multiply(im, cv2.merge([inv] * 4), scale=1 / 255)


def fit(font, lines, maxw, maxh, lead=1.12):
    size = round(maxh)
    while size > 8:
        f = ImageFont.truetype(font, size)
        if max(f.getlength(s) for s in lines) <= maxw and size * lead * len(lines) <= maxh * 1.02: return f
        size = min(size - 1, int(size * 0.97))
    die("chữ quá dài so với khung")


def split(text): return [s.strip() for s in unicodedata.normalize("NFC", text).split("|") if s.strip()]


def soft_shadow(im, r, k):
    al = cv2.GaussianBlur(im[..., 3], (0, 0), r)
    s = np.zeros_like(im)
    s[..., 3] = cv2.convertScaleAbs(al, alpha=k)
    return over(s, im)


# Mỗi kiểu: hàm(a, W, H, dur, clip, mt) -> fn(t) trả về lớp trong suốt cỡ khung.
def behind(a, W, H, dur, clip, mt):
    """Chữ lớn đứng sau lưng người; --outline thêm nét viền chữ chạy trước người."""
    lines = split(a.text)
    tr = Track(a, mt, W, H, dur)
    f = fit(a.font, lines, W * a.width, H * a.big * len(lines))
    cap, lh = -f.getbbox("H", anchor="ls")[1], f.size * 1.12
    _, _, _, top, bot = tr.at(dur / 2, 9)
    if a.cy is None:  # chừa phần trên của chữ nhô khỏi đầu, không ra ngoài khung
        half = (lh * (len(lines) - 1) + cap) / 2
        cy = clamp(top + (bot - top) * 0.06, H * 0.08 + half + cap * 0.35, H * 0.8)
    else: cy = a.cy * H
    if not (0 < cy < H): die("--cy từ 0 đến 1")

    def draw(stroke):
        im = Image.new("L", (W, H), 0)
        hole = Image.new("L", (W, H), 0)
        for i, s in enumerate(lines):
            xy = (W / 2, cy + cap / 2 + (i - (len(lines) - 1) / 2) * lh)
            ImageDraw.Draw(im).text(xy, s, font=f, fill=255, anchor="ms", stroke_width=stroke)
            if stroke: ImageDraw.Draw(hole).text(xy, s, font=f, fill=255, anchor="ms")
        m = cv2.subtract(np.array(im), np.array(hole))
        return from_pil(Image.merge("RGBA", (*(Image.new("L", (W, H), c) for c in rgb(a.color)), Image.fromarray(m))))
    solid = draw(0)
    if a.shadow: solid = soft_shadow(solid, W * 0.02, a.shadow)
    line = draw(max(2, round(f.size * 0.014))) if a.outline else None

    for i, s in enumerate(lines):  # chữ nào bị che gần hết thì báo
        x, base = W / 2 - f.getlength(s) / 2, cy + cap / 2 + (i - (len(lines) - 1) / 2) * lh
        hid = []
        for j, c in enumerate(s):
            if c == " ": continue
            x0, x1 = x + f.getlength(s[:j]), x + f.getlength(s[:j + 1])
            r = tr.cover[int(clamp((base - cap) / H) * NET):int(clamp(base / H) * NET) + 1, int(clamp(x0 / W) * NET):int(clamp(x1 / W) * NET) + 1]
            if r.size and r.mean() > 0.72: hid.append(c)
        if hid and not a.outline: print(f"  cảnh báo: chữ {', '.join(hid)} trong '{s}' bị che gần hết. Đổi --cy, tách dòng bằng |, hoặc thêm --outline")

    def fn(t):
        p, q = e_expo(clamp(t / 0.7)), e_io(seg(t, dur - 0.35, dur)) if a.exit else 0.0
        z = 1 + 0.05 * t / max(dur, 1)
        dy = (1 - p) * f.size * 0.7
        k = clamp(t / 0.2) * (1 - q)
        move = lambda im: fade(place(im, W, H, W / 2, H / 2 + (cy - H / 2) * (1 - z) + dy, z), k)  # noqa: E731  phóng quanh tâm chữ
        out = behind_mask(move(solid), mt.at(t))
        return over(out, move(line)) if line is not None else out
    return fn


def orbit(a, W, H, dur, clip, mt):
    """Vòng chữ 3D xoay quanh người: nửa sau khuất sau lưng, nửa trước đi qua trước người."""
    text = " ".join(split(a.text))
    tr = Track(a, mt, W, H, dur)
    wide = float(np.median(tr.R[:, 2])) * W
    R = a.radius * W if a.radius else clamp(wide * 0.61, W * 0.08, W * 0.47)
    if not a.radius and wide * 0.61 > W * 0.47: print("  người chiếm gần hết bề ngang: vòng chữ được giữ trong khung, hai bên sẽ sát người")
    ss = 2
    if a.big: th = H * a.big  # cao dải
    else:  # câu dài phủ gần kín một vòng, câu ngắn thì lặp lại
        em = ImageFont.truetype(a.font, 100).getlength(text) / 100
        th = min(R * 0.75, 2 * math.pi * R * 0.9 / em / 0.72 if em > 5 else R * 0.6)
    hues = [rgb(c) for c in a.colors.split(",")] if a.colors else None
    f = ImageFont.truetype(a.font, max(8, round(th * 0.72 * ss)))
    circ = 2 * math.pi * R * ss
    unit = text + ("   •   " if a.band else "  ")
    n = max(1, round(circ / f.getlength(unit)))
    if n == 1 and circ / f.getlength(unit) / 2 > 0.6: n = 2  # chữ nhỏ lại một chút nhưng lúc nào cũng có câu ở phía trước
    if f.getlength(unit) > circ:  # câu dài hơn cả vòng: thu nhỏ cho vừa một vòng
        f = ImageFont.truetype(a.font, max(8, int(f.size * circ / f.getlength(unit))))
        th = min(th, f.size / ss / 0.72)
        if f.size / ss < min(W, H) * 0.03: print("  cảnh báo: chữ trên vòng rất nhỏ, rút ngắn câu hoặc tăng --radius")
        n = 1
    tw, hh = round(circ), round(th * ss)
    strip = Image.new("RGBA", (tw, hh), (*rgb(a.band), 255) if a.band else (0, 0, 0, 0))
    d = ImageDraw.Draw(strip)
    cap = -f.getbbox("H", anchor="ls")[1]
    slot = tw / n
    sq = min(1.0, slot / f.getlength(unit))
    if sq < 0.999: f = ImageFont.truetype(a.font, max(8, int(f.size * sq))); cap = -f.getbbox("H", anchor="ls")[1]
    dot = f.size * 0.09
    for i in range(n):
        gap = (slot - f.getlength(text)) / 2
        for j, c in enumerate(text):  # chữ đổi màu dần dọc câu như clip gốc
            col = a.color
            if hues and a.color == "#FFFFFF" and not a.band:
                v = j / max(1, len(text) - 1) * (len(hues) - 1)
                k = min(int(v), len(hues) - 2) if len(hues) > 1 else 0
                col = tuple(round(mix(p, q, v - k)) for p, q in zip(hues[k], hues[min(k + 1, len(hues) - 1)]))
            d.text((slot * i + gap + f.getlength(text[:j + 1]) - f.getlength(c), hh / 2 + cap / 2), c, font=f, fill=col, anchor="ls",
                   stroke_width=0 if a.band else round(f.size * 0.022), stroke_fill=col)  # nét tròn, mập hơn một chút
        if not a.band: continue
        x = slot * (i + 1)
        for xx in (x, x - tw): d.ellipse((xx - dot, hh / 2 - dot, xx + dot, hh / 2 + dot), fill=a.color)
    if a.band is None:  # chữ trơn cần bóng mờ để đọc được trên nền sáng
        pad = np.array(strip)
        g = cv2.GaussianBlur(np.concatenate([pad[:, -60:], pad, pad[:, :60]], 1)[..., 3], (0, 0), hh * 0.05)[:, 60:-60]
        sh = np.zeros_like(pad); sh[..., 3] = cv2.convertScaleAbs(g, alpha=0.3)
        tex = over(sh, from_pil(strip))
    else: tex = from_pil(strip)
    tex = np.concatenate([tex, tex[:, :8]], 1)  # nối vòng cho nội suy
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32) + 0.5
    roll, tilt = math.radians(a.roll), math.sin(math.radians(a.tilt))
    persp = 0.16

    def half(cx, cy, spin, back):
        x0, x1 = xx - cx, yy - cy
        u, v = x0 * math.cos(roll) + x1 * math.sin(roll), -x0 * math.sin(roll) + x1 * math.cos(roll)
        s = np.clip(u / R, -1, 1)
        c = np.sqrt(1 - s * s) * (-1 if back else 1)
        size = 1 + persp * c  # gần thì to hơn
        w = (v - tilt * R * c) / size
        ang = np.arctan2(s, c)
        mx = ((ang / (2 * math.pi) + 0.5 - spin) % 1.0) * tw
        my = w * ss + hh / 2
        im = cv2.remap(tex, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
        edge = np.clip((R - np.abs(u)) * 0.5, 0, 1).astype(np.float32)  # mép dải mềm, hai đầu không răng cưa
        light = ((0.82 if back else 1.0) * (0.88 + 0.12 * np.abs(c))).astype(np.float32)
        im = im.astype(np.float32) * edge[..., None]
        im[..., :3] *= light[..., None]
        return im.astype(np.uint8)

    def fn(t):
        cx, cy, *_ = tr.at(t)
        if clip.photo: cx, cy = tr.at(0)[:2]
        p = e_out(clamp(t / 0.8))
        spin = (a.turns * t + (1 - p) * -0.35) % 1.0
        k = clamp(t / 0.3) * (1 - (e_io(seg(t, dur - 0.35, dur)) if a.exit else 0))
        cy += (1 - p) * H * 0.05
        out = over(behind_mask(half(cx, cy, spin, True), mt.at(t)), half(cx, cy, spin, False))
        return fade(out, k)
    return fn


def trace(a, W, H, dur, clip, mt):
    """Viền sáng vẽ dần quanh người rồi có đốm sáng chạy vòng; --dim làm tối nền phía sau."""
    tr = Track(a, mt, W, H, dur)
    s = 2
    w, h = W // s, H // s
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    col, white = np.array(rgb(a.accent), np.float32), np.array([255, 255, 255], np.float32)
    k1 = max(2, round(min(w, h) * 0.006))
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * k1 + 1, 2 * k1 + 1))
    draw = min(1.2, dur * 0.4)

    def fn(t):
        m = mt.at(t)
        q = cv2.GaussianBlur(cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA), (0, 0), k1 * 0.8)
        b = ((q > 127) * 255).astype(np.uint8)
        e = cv2.GaussianBlur(cv2.subtract(cv2.dilate(b, ker), b), (0, 0), 0.8).astype(np.float32) / 255
        cx, cy, _, top, bot = tr.at(t)
        cx, cy = cx / s, (top + bot) / 2 / s
        order = (np.arctan2(xx - cx, -(yy - cy)) / (2 * math.pi)) % 1.0  # 0 ở đỉnh đầu, thuận kim đồng hồ
        sym = np.abs(order - 0.5) * 2  # vẽ từ chân lên hai bên, gặp nhau ở đỉnh đầu
        p = e_io(clamp(t / draw)) * 1.06
        on = np.clip((p - sym) / 0.05, 0, 1)
        end = 1 - (e_io(seg(t, dur - 0.35, dur)) if a.exit else 0)
        e = e * on
        run_ = np.zeros_like(e)
        for j in range(2):
            d = (order - (t * a.turns * 1.6 + j / 2)) % 1.0
            run_ += np.exp(-((1 - d) / 0.045) ** 1.5) + np.exp(-(d / 0.012) ** 2)
        hot = e * np.clip(run_, 0, 1) * clamp((t - draw * 0.8) / 0.3)
        tip = e * np.exp(-((p - 0.03 - sym) / 0.03) ** 2) * (p < 1.05)
        hot = np.maximum(hot, tip)
        pulse = 0.85 + 0.15 * math.sin(t * 5)
        def bl(x, r): return cv2.GaussianBlur(x, (0, 0), r)
        big, near = bl(e * 0.8 + hot * 2.2, min(w, h) * 0.035) * 3.2 * pulse, bl(e + hot * 1.5, min(w, h) * 0.009) * 1.5
        ha = np.clip(1 - (1 - np.clip(big, 0, 0.75)) * (1 - np.clip(near, 0, 0.9)), 0, 1) * a.strength
        core = np.clip(e + bl(hot, 1.5), 0, 1)
        al = ha + core * (1 - ha)
        c = col * (ha * (1 - core))[..., None] + (col * 0.35 + white * 0.65) * core[..., None]
        im = np.concatenate([c, al[..., None] * 255], 2) * end
        im = behind_mask(cv2.resize(np.clip(im, 0, 255), (W, H), interpolation=cv2.INTER_LINEAR).astype(np.uint8), m)
        if a.dim > 0:
            dk = blank(W, H)
            dk[..., 3] = cv2.convertScaleAbs(255 - m, alpha=a.dim * clamp(t / 0.4) * end)
            im = over(dk, im)
        return im
    return fn


def lines(a, W, H, dur, clip, mt):
    """Nét vẽ phát sáng: khung đen chỉ có nét trắng của chính cảnh đó, màu loang dần vào rồi sáng bừng."""
    s = max(1, round(min(W, H) / 720))
    w, h = W // s, H // s
    D = min(a.draw, dur)
    r0 = np.random.default_rng(4)
    ns = cv2.resize(r0.random((5, 5)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)

    def fn(t):
        im = cv2.resize(clip.at(t)[..., :3], (w, h), interpolation=cv2.INTER_AREA)
        g = cv2.cvtColor(im, cv2.COLOR_RGB2GRAY)
        out = np.zeros((h, w, 4), np.float32)
        if a.bloom:  # vùng sáng toả nhẹ suốt cảnh
            hi = np.clip((im.astype(np.float32) - 120) / 135, 0, 1) * im
            b = cv2.resize(cv2.GaussianBlur(cv2.resize(hi, (w // 4, h // 4), interpolation=cv2.INTER_AREA), (0, 0), min(w, h) * 0.008), (w, h))
            b *= a.bloom * e_io(seg(t, D * 0.6, D))
            out[..., :3], out[..., 3] = b, b.max(2) * 0.6
        p = t / D
        if p < 1:
            q = cv2.GaussianBlur(g, (0, 0), 1.4).astype(np.float32)
            gx, gy = cv2.Sobel(q, cv2.CV_32F, 1, 0) / 4, cv2.Sobel(q, cv2.CV_32F, 0, 1) / 4
            m = np.hypot(gx, gy)
            loc = cv2.GaussianBlur(m, (0, 0), min(w, h) * 0.05)  # vùng rối phải có nét mạnh hơn mới hiện
            thr = mix(16, 7, e_out(clamp(p / 0.45))) + loc * 1.35
            ed = np.clip((m - thr) / 26, 0, 1) ** 0.7
            n = np.maximum(m, 1e-3)  # chỉ giữ sống nét cho mảnh
            yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
            ux, uy = gx / n * 1.2, gy / n * 1.2
            ed *= (m >= cv2.remap(m, xx + ux, yy + uy, cv2.INTER_LINEAR)) & (m >= cv2.remap(m, xx - ux, yy - uy, cv2.INTER_LINEAR))
            ed = np.clip(cv2.GaussianBlur(ed, (0, 0), 0.6) * 1.7, 0, 1)
            ed = np.clip(ed + cv2.GaussianBlur(ed, (0, 0), 3) * 0.35, 0, 1) * clamp(p / 0.1)
            F = cv2.GaussianBlur(q, (0, 0), min(w, h) * 0.02) / 255
            F = np.clip(F * 0.75 + ns * 0.45, 0, 1)
            lv = seg(p, 0.3, 0.9) ** 1.2  # cả khung sáng dần, chỗ sáng hiện trước một chút
            col = np.clip(lv * (1.25 - 0.5 * (1 - F)), 0, 1)
            band = (F * 6 - p * 3.5) % 1.0  # các vòng nét mảnh theo đường đồng mức, trôi dần
            iso = np.exp(-((band - 0.5) / 0.035) ** 2) * 0.14 * np.sin(math.pi * seg(p, 0.35, 0.9))
            ink = np.clip(ed * (1 - seg(p, 0.6, 0.97)) + iso, 0, 1)
            keep = col * (1 - ink)
            haze = 0.22 * np.sin(math.pi * seg(p, 0.45, 1.0)) * F
            ink = np.clip(ink + haze * (1 - ink), 0, 1)
            keep = col * (1 - ink)
            out[..., :3] = out[..., :3] * keep[..., None] + ink[..., None] * np.array([235, 240, 255], np.float32)
            out[..., 3] = 255 * (1 - keep) + out[..., 3] * keep
        out = np.clip(out, 0, 255).astype(np.uint8)
        out[..., 3] = np.maximum(out[..., 3], out[..., :3].max(2))
        return cv2.resize(out, (W, H), interpolation=cv2.INTER_LINEAR) if s > 1 or out.shape[:2] != (H, W) else out
    return fn


def glass(a, W, H, dur, clip, mt):
    """Thẻ kính mờ giữa khung: logo, tên, hàng số liệu; --image đặt bảng số liệu, --rim viền sáng chạy; --behind đặt sau lưng người."""
    names = split(a.text)
    stats = [(x.split(None, 1) + [""])[:2] for x in split(a.stats)]
    tr = Track(a, mt, W, H, dur) if a.behind else None
    u = min(W, H)
    pic = load(a.image) if a.image else None
    logo = load(a.logo, keep=True) if a.logo else None
    cw = round(W * a.width) if a.width < 0.92 else round(W * (0.86 if H > W else 0.6))
    pad, m = u * 0.04, W * 0.05
    side = a.side
    if side == "tu": side = "giua" if not a.behind else "phai" if tr.at(dur / 2, 9)[0] < W / 2 else "trai"
    x0 = round(W - m - cw if side == "phai" else m if side == "trai" else (W - cw) / 2)
    F = lambda k: ImageFont.truetype(a.font, max(8, round(k)))  # noqa: E731

    def layout(room, y=None):
        """Trả (hàng chữ [(cao, [(chữ, font, x giữa hoặc None)])], cỡ logo, cao thẻ, đỉnh thẻ)."""
        ld = min(cw * 0.24, u * 0.24) if logo is not None else 0
        room -= ld * 1.2
        k = 1.0
        while True:
            rows = [(F(u * (0.074 if i == 0 else 0.052) * k), s) for i, s in enumerate(names)]
            wide = max([f.getlength(s) for f, s in rows] or [0])
            fa, fb = F(u * 0.07 * k), F(u * 0.045 * k)
            ws = [max(fa.getlength(n), fb.getlength(l)) for n, l in stats]
            gap = u * 0.035 * k
            if max(wide, sum(ws) + gap * max(0, len(ws) - 1)) <= room or k < 0.3: break
            k *= 0.96
        out = [(f.size * 1.3, [(s, f, None)]) for f, s in rows]
        if stats:
            xs, x = [], 0
            for v in ws: xs.append(x + v / 2); x += v + gap
            out += [(fa.size * 1.18, [(n, fa, c) for (n, _), c in zip(stats, xs)]), (fb.size * 1.3, [(l, fb, c) for (_, l), c in zip(stats, xs)])]
        body = sum(v[0] for v in out)
        if pic is not None: ch = round(cw * a.ratio)
        else: ch = round(max(body, ld) + pad * 2)
        if y is None:
            if a.cy is not None: y = a.cy * H - ch / 2
            elif a.behind:
                *_, top, _ = tr.at(dur / 2, 9)
                y = clamp(top - ch * 0.2, H * 0.09, H * 0.7)
            else: y = (H - ch) / 2
        return out, ld, ch, round(clamp(y, 0, H - ch)), k
    tx = x0 + pad
    rows, ld, ch, y0, k = layout(cw - pad * 2)
    if a.behind and pic is None:  # dồn chữ vào phần thẻ không bị người che
        def free(y0, ch):
            """Khoảng trống rộng nhất theo chiều ngang của thẻ: (mép trái, mép phải) px."""
            col = tr.cover[int(y0 / H * NET):int((y0 + ch) / H * NET) + 1].max(0) > 0.25
            ok, best, i = ~col[int(x0 / W * NET):int((x0 + cw) / W * NET)], (0, 0), 0
            while i < len(ok):
                j = i
                while j < len(ok) and ok[j]: j += 1
                if j - i > best[1] - best[0]: best = (i, j)
                i = j + 1
            return x0 + best[0] / NET * W + pad * 0.8, x0 + best[1] / NET * W - pad * 0.8
        tops = [None] if a.cy is not None else [None, *(H * v / 100 for v in range(9, 60, 6))]  # tự tìm độ cao thoáng nhất
        found = []
        for y in tops:
            lay, l = layout(cw - pad * 2, y), tx
            for _ in range(2):
                l, e = free(lay[3], lay[2])
                if e - l < cw * 0.2: break
                lay = layout(e - l, y)
            else: found.append((min((e - l) / cw, 0.55), l, lay))
        if found: _, tx, (rows, ld, ch, y0, k) = max(found, key=lambda v: v[0])
        g = tr.cover[int(y0 / H * NET):int((y0 + ch) / H * NET) + 1, int(tx / W * NET):int(min(W, tx + cw * 0.5) / W * NET) + 1]
        if g.size and g.mean() > 0.12: print("  cảnh báo: người che một phần chữ trên thẻ. Đổi --side, --cy, giảm --width hoặc bỏ --behind")
    if k < 0.55: print("  cảnh báo: chữ trên thẻ nhỏ, rút ngắn dòng hoặc tăng --width")
    r = u * 0.05
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32) + 0.5
    layer = []

    def build(ink):
        """Các lớp nội dung theo thứ tự hiện: logo, từng hàng chữ, hoặc bảng số liệu."""
        if pic is not None:
            z = min((cw - pad * 1.2) / pic.shape[1], (ch - pad * 1.2) / pic.shape[0])
            return [place(pic, W, H, x0 + cw / 2, y0 + ch / 2, z)]
        out, x = [], tx
        if logo is not None:
            z = min(ld / logo.shape[1], ld / logo.shape[0])
            out.append(place(logo, W, H, tx + ld / 2, y0 + ch / 2, z))
            x += ld * 1.2
        y = y0 + (ch - sum(v[0] for v in rows)) / 2
        for h_, cells in rows:
            one = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            for s_, f, c in cells:
                ImageDraw.Draw(one).text((x + (c or 0), y + h_ / 2), s_, font=f, fill=ink, anchor="lm" if c is None else "mm")
            z = from_pil(one)
            out.append(soft_shadow(z, u * 0.006, 0.35) if ink == a.color else z)
            y += h_
        return out

    def rounded(hh, grow=0.0):
        """Khoảng cách tới mép thẻ, dương ở trong."""
        qx, qy = np.abs(xx - x0 - cw / 2) - cw / 2 - grow, np.abs(yy - y0 - ch / 2) - hh - grow
        rr = min(r + grow, hh + grow)
        return rr - np.hypot(np.maximum(qx + rr, 0), np.maximum(qy + rr, 0)) - np.minimum(np.maximum(qx + rr, qy + rr), 0)

    def fn(t):
        q = e_io(seg(t, dur - 0.4, dur)) if a.exit else 0
        kk = e_out(clamp(t / 0.6)) * (1 - q)  # cao từ 0 tới đủ trong khoảng 20 khung hình
        hh = ch / 2 * kk
        if hh < 1.5: return blank(W, H)
        src = clip.at(t)
        d8 = cv2.resize(src[..., :3], (W // 8, H // 8), interpolation=cv2.INTER_AREA)
        sg = u * 0.022 / 8 * 2
        if a.behind:  # không để màu của người loang vào kính
            keep = 1 - cv2.resize(mt.at(t), (W // 8, H // 8), interpolation=cv2.INTER_AREA).astype(np.float32) / 255 * 0.98
            num = cv2.GaussianBlur(d8.astype(np.float32) * keep[..., None], (0, 0), sg)
            pane = num / np.maximum(cv2.GaussianBlur(keep, (0, 0), sg), 1e-3)[..., None]
        else: pane = cv2.GaussianBlur(d8, (0, 0), sg).astype(np.float32)
        pane = cv2.resize(pane, (W, H), interpolation=cv2.INTER_LINEAR)
        if not layer:  # màu chữ chọn một lần theo độ sáng của nền
            lum = float(pane[y0:y0 + ch, x0:x0 + cw].mean())
            dark = lum * (1 - a.tint) + 255 * a.tint > 190 and a.color == "#FFFFFF"
            layer.extend(build("#14213D" if dark else a.color))
        d = rounded(hh)
        soft = u * 0.007
        inside = np.clip(d / soft + 0.5, 0, 1)  # mép mềm
        edge = np.exp(-((d - soft) / (u * 0.006)) ** 2) * 14  # mép chỉ sáng hơn một chút
        c = pane * (1 - a.tint) + 205 * a.tint + edge[..., None]
        if a.rim:  # viền trắng mảnh, hai vệt sáng chạy ngược nhau ở cạnh trên và cạnh dưới
            ln = np.clip(u * 0.0035 + 0.5 - np.abs(d), 0, 1)
            per = 2 * (cw + ch)
            top = yy < y0 + ch / 2
            pos = np.where(top, x0 + cw - xx, xx - x0) / per  # ngược chiều kim đồng hồ
            hit = ((t * a.turns * 1.5) % 0.5) * 1.1 - 0.03
            run_ = np.exp(-((pos - hit) / 0.03) ** 2) * (np.abs(np.abs(yy - y0 - ch / 2) - hh) < u * 0.02)
            ln = np.clip(ln * 0.8 + run_ * np.clip(u * 0.009 + 0.5 - np.abs(d), 0, 1), 0, 1)
            al = np.maximum(inside, ln)
            c = np.clip(c, 0, 255) * inside[..., None]
            c = c * (1 - ln[..., None]) + 255 * ln[..., None]
        else: al, c = inside, np.clip(c, 0, 255) * inside[..., None]
        im = np.concatenate([np.clip(c, 0, 255), al[..., None] * 255], 2).astype(np.uint8)
        for i, z in enumerate(layer):
            v = e_out(seg(t, 0.35 + i * 0.1, 0.75 + i * 0.1)) * (1 - clamp(q * 2.5))
            if v > 0: im = over(im, fade(z, v))
        return behind_mask(im, mt.at(t)) if a.behind else im
    return fn


MODES = {"behind": behind, "orbit": orbit, "lines": lines, "glass": glass, "trace": trace}


def mask(a, W, H, dur, clip, mt):
    """Xem thử tách nền: người giữ nguyên, nền phủ xanh lá."""
    g = blank(W, H, "#00B140")
    def fn(t):
        return behind_mask(g, mt.at(t))
    return fn


def has_audio(p):
    return bool(run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", p]).strip())


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("mode", choices=[*MODES, "mask", "list"])
    p.add_argument("clip", nargs="?", help="clip (hoặc ảnh) có người hay vật nổi bật")
    common(p)
    p.add_argument("--text", default="", help="chữ; dấu | để xuống dòng")
    p.add_argument("--start", type=float, default=0, help="lấy clip từ giây thứ mấy")
    p.add_argument("--dur", type=float, help="số giây; bỏ trống là hết clip (ảnh: 4 giây)")
    p.add_argument("--from", dest="at_", type=float, default=0, help="lớp chữ hiện từ giây thứ mấy")
    p.add_argument("--hold", type=float, help="lớp chữ kéo dài mấy giây; bỏ trống là tới hết")
    p.add_argument("--no-exit", dest="exit", action="store_false", help="lớp không tan ở cuối")
    p.add_argument("--focus", type=float, default=0.5, help="cắt khung: 0 giữ phần trên, 1 giữ phần dưới")
    p.add_argument("--color", default="#FFFFFF")
    p.add_argument("--accent", default="#FFE14D", help="trace: màu viền")
    p.add_argument("--colors", default="#F3E9A8,#F6A98C,#F277B5", help="orbit: màu chữ đổi dần dọc câu; để trống \"\" là một màu --color")
    p.add_argument("--font", help="tệp TTF/OTF; bỏ trống: orbit chữ tròn tay, glass chữ mảnh, behind chữ đậm")
    p.add_argument("--cy", type=float, help="tâm lớp theo chiều cao, 0-1; bỏ trống thì tự chọn theo người")
    p.add_argument("--big", type=float, help="cỡ chữ theo chiều cao khung (behind 0.2; orbit tự vừa một vòng)")
    p.add_argument("--width", type=float, default=0.94, help="bề ngang tối đa của chữ hoặc thẻ, 0-1")
    p.add_argument("--shadow", type=float, default=0.35, help="behind: độ đậm bóng chữ")
    p.add_argument("--outline", action="store_true", help="behind: thêm nét viền chữ chạy trước người")
    p.add_argument("--band", help="orbit: màu dải băng sau chữ; bỏ trống là chữ trơn")
    p.add_argument("--radius", type=float, help="orbit: bán kính theo bề ngang khung; bỏ trống theo cỡ người")
    p.add_argument("--turns", type=float, default=0.33, help="orbit, trace, glass --rim: số vòng mỗi giây, âm là quay ngược")
    p.add_argument("--tilt", type=float, default=18, help="orbit: nhìn từ trên xuống bao nhiêu độ")
    p.add_argument("--roll", type=float, default=10, help="orbit: nghiêng vòng bao nhiêu độ")
    p.add_argument("--dim", type=float, default=0.0, help="trace: làm tối nền sau người, 0-1")
    p.add_argument("--strength", type=float, default=1.0, help="trace: độ mạnh quầng sáng, 0-1")
    p.add_argument("--side", choices=("tu", "trai", "phai", "giua"), default="tu", help="glass: thẻ nằm bên nào")
    p.add_argument("--behind", action="store_true", help="glass: thẻ nằm sau lưng người (cần tách người)")
    p.add_argument("--logo", help="glass: PNG trong suốt, bên trái thẻ")
    p.add_argument("--stats", default="", help='glass: hàng số liệu, ví dụ "103 bài viết|47K theo dõi|21 đang theo dõi"')
    p.add_argument("--image", help="glass: PNG trong suốt phủ mặt thẻ (bảng số liệu) thay cho chữ")
    p.add_argument("--ratio", type=float, default=0.54, help="glass --image: cao thẻ so với bề ngang")
    p.add_argument("--rim", action="store_true", help="glass: viền trắng có vệt sáng chạy")
    p.add_argument("--draw", type=float, default=1.4, help="lines: số giây từ nét vẽ tới cảnh thật")
    p.add_argument("--bloom", type=float, default=0.3, help="lines: vùng sáng toả nhẹ sau đó, 0 = tắt, 0-1")
    p.add_argument("--tint", type=float, default=0.2, help="glass: độ trắng của kính, 0-1")
    p.add_argument("--model", default="u2net", help="mô hình rembg: u2net, u2net_human_seg, isnet-general-use, birefnet-portrait")
    p.add_argument("--key", help="màu phông để tách, ví dụ #00FF00 (không dùng rembg)")
    p.add_argument("--key-range", type=float, default=28, help="độ rộng màu phông, tăng nếu còn sót nền")
    a = p.parse_args()
    if a.mode == "list":
        for k, f in {**MODES, "mask": mask}.items(): print(f"{k:<8}{f.__doc__.splitlines()[0]}")
        return
    if not a.clip or not Path(a.clip).is_file(): die(f"không thấy clip {a.clip or '(chưa ghi)'}")
    if a.mode in ("behind", "orbit") and not split(a.text): die(f"{a.mode} cần --text")
    if a.mode == "glass" and not (split(a.text) or split(a.stats) or a.image): die("glass cần --text, --stats hoặc --image")
    for k in ("logo", "image"):
        if getattr(a, k) and not Path(getattr(a, k)).is_file(): die(f"không thấy tệp --{k} {getattr(a, k)}")
    if a.font is None:
        a.font = {"orbit": "C:/Windows/Fonts/Candarab.ttf", "glass": "C:/Windows/Fonts/segoeui.ttf"}.get(a.mode, FONT)
        if not Path(a.font).is_file(): a.font = FONT
    if not 0.2 <= a.draw <= 6: die("--draw từ 0.2 đến 6")
    if not Path(a.font).is_file(): die(f"không thấy font {a.font}")
    for k in ("focus", "dim", "strength", "tint", "shadow", "bloom"):
        if not 0 <= getattr(a, k) <= 1: die(f"--{k} từ 0 đến 1")
    if a.cy is not None and not 0 < a.cy < 1: die("--cy từ 0 đến 1")
    if not 0.2 <= a.width <= 1: die("--width từ 0.2 đến 1")
    if a.key_range <= 0 or a.start < 0 or a.at_ < 0: die("--key-range phải lớn hơn 0; --start, --from không âm")
    if a.radius is not None and not 0.05 <= a.radius <= 1: die("--radius từ 0.05 đến 1")
    if a.mode == "mask" and a.capcut: die("mask chỉ để xem, dùng --sheet hoặc --out")
    if a.mode != "orbit": a.big = a.big or 0.2
    if a.big is not None and not 0.02 <= a.big <= 0.6: die("--big từ 0.02 đến 0.6")
    sh = show_from(a, f"{a.mode} {Path(a.clip).stem}")
    W, H = sh.W, sh.H
    photo = Path(a.clip).suffix.lower() in IMG
    left = 4.0 if photo else media_dur(a.clip) - a.start
    if left <= 0.1: die(f"clip chỉ dài {left + a.start:.1f}s, --start vượt quá cuối clip")
    if a.dur and not photo and a.dur > left + 0.05: print(f"  cảnh báo: clip chỉ còn {left:.1f}s, dùng hết phần còn lại")
    total = math.floor((min(a.dur, left) if a.dur and not photo else a.dur or left) * sh.fps + 1e-6) / sh.fps
    if a.at_ >= total: die(f"--from phải nhỏ hơn {total:.1f}s")
    span = sh.snap(min(a.hold or 1e9, total - a.at_))
    cutout = a.mode in ("behind", "orbit", "trace", "mask") or a.behind
    if span < 1: die("lớp chữ cần ít nhất 1 giây")
    if cutout and not photo and not a.key and span > 20: print(f"  {span:.0f}s dài: tách nền mất chừng {span * sh.fps * 0.5 / 60:.0f} phút. Chỉ cần vài giây thì dùng --from, --hold")
    at_ = sh.snap(a.at_)
    whole = Clip(a.clip, W, H, sh.fps, a.start, total, a.focus)

    class Part:  # phần clip nằm dưới lớp chữ, giờ tính từ lúc lớp hiện
        photo = whole.photo
        def at(self, t): return whole.at(t + at_)
    part = Part()
    a.start_all, a.start = a.start, a.start + at_  # khoá bộ nhớ theo giờ thật trong clip
    mt = Matte(a, part, W, H, span)
    a.start = a.start_all
    fn = (MODES.get(a.mode) or mask)(a, W, H, span, part, mt)
    sh.scenes.append(Layer("canh", 0, total, whole.at, src=a.clip, src_in=a.start))
    sh.overlays.append(Layer(a.mode, at_, span, fn))
    if a.mode == "glass": sh.notes.append("chỉnh màu clip thì chạy lại lệnh: thẻ kính chứa sẵn nền mờ của clip gốc")
    sh.notes.append("đừng cắt, đổi tốc độ hay phóng riêng clip: lớp chữ đã khớp từng khung với clip, muốn đổi thì sửa rồi chạy lại")
    cap, a.capcut = a.capcut, None
    sound = not photo and has_audio(a.clip)
    if sound: sh.audio.append({"src": a.clip, "start": 0, "in": a.start, "duration": total})
    deliver(sh, a)
    if cap:  # CapCut: tiếng nằm ngay trong clip gốc, không cần đường tiếng riêng
        sh.audio = []
        sh.capcut(cap)
        f = Path(cap) / "spec.json"
        spec = json.loads(f.read_text("utf-8"))
        if sound: spec["scenes"][0]["volume"] = 1
        f.write_text(json.dumps(spec, ensure_ascii=False, indent=1), "utf-8")


if __name__ == "__main__":
    main()
