"""Giới thiệu nhân vật, thành viên: mỗi người một màn, có tên và vai trò.

    python introkit.py freeze "an.png@an.jpg|Minh Anh|Trưởng nhóm|Người giữ nhịp cho cả đội" "binh.png@binh.jpg|Quốc Bình|Quay phim" --team "Phố Nhỏ" --sheet xem.jpg --draft
    python introkit.py moon an.png binh.png chi.png dung.png --music nhac.mp3 --size 1920x1080 --out doi-hinh.mp4
    python introkit.py stage "an.png|Minh Anh|Trưởng nhóm" "binh.png|Quốc Bình|Quay phim" --team "Phố Nhỏ" --capcut du-an/

Mỗi người: "tach-nen.png|Tên|Vai trò|Câu giới thiệu". Riêng freeze ghép thêm ảnh gốc sau dấu @ (cùng cỡ với PNG).
"""
import argparse
import math
import re
import sys
import unicodedata
from pathlib import Path

KIT = Path(__file__).resolve().parents[2] / "capcut-draft" / "scripts"
if not (KIT / "layerkit.py").is_file():
    sys.exit(f"LỖI: cần skill capcut-draft cạnh skill này ({KIT / 'layerkit.py'})")
sys.path.insert(0, str(KIT))
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
from layerkit import cv2  # noqa: E402  (báo cách cài nếu thiếu)
from layerkit import (FONT, Layer, blank, blur_time, clamp, common, cover, deliver, detect_beats, die, e_in, e_io, e_out, fade,  # noqa: E402
                      from_pil, load, media_dur, mix, over, place, rgb, seg, show_from)

WF = "C:/Windows/Fonts/"
HEAVY, SLANT, SERIF, ROMAN = WF + "seguibl.ttf", WF + "seguibli.ttf", WF + "cambriab.ttf", WF + "times.ttf"   # đều đủ dấu tiếng Việt
COLORS = "#E6000A,#F07E00,#7A1FC4,#0B7BE0,#0E9F6E,#D6266E"


# ------------------------------------------------------------------ người, chữ, chất liệu
class Person:
    def __init__(self, spec):
        head, *rest = [s.strip() for s in unicodedata.normalize("NFC", spec).split("|")]
        self.name, self.role, self.line = (rest + ["", "", ""])[:3]
        cut, _, photo = head.partition("@")
        self.file, self.photo = Path(cut), photo or None
        self.im = load(cut, keep=True)
        al = self.im[..., 3]
        if al.min() > 250: die(f"{self.file.name} chưa tách nền: cần PNG có nền trong suốt")
        ys, xs = np.nonzero(al > 24)
        if not len(ys): die(f"{self.file.name} trống")
        self.box = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
        x0, y0, x1, y1 = self.box
        self.cut = self.im[y0:y1, x0:x1]
        h = y1 - y0
        self.half = (al[y1 - 1, x0:x1] > 128).mean() > 0.35 and (x1 - x0) > 0.3 * h     # cắt ngang thân, không có chân

        low = al[y1 - max(2, round(h * .06)):y1, x0:x1] > 128
        self.mid = 0.5 if self.half or not low.any() else float(np.nonzero(low)[1].mean() / (x1 - x0))     # trục người theo hai bàn chân, 0..1 bề rộng

    def sized(self, h):
        """Người cao h điểm ảnh."""
        k = h / self.cut.shape[0]
        return cv2.resize(self.cut, (max(1, round(self.cut.shape[1] * k)), max(1, round(h))), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)


def font(path, size):
    try: return ImageFont.truetype(path if Path(path).is_file() else FONT, max(8, round(size)))
    except OSError: die(f"không mở được font {path}")


def text(s, path, size, maxw=1e9, fill=(255, 255, 255), shadow=0, sc=(10, 10, 14), track=0.0, squeeze=1.0):
    """Một dòng chữ cắt sát, tự thu nhỏ cho vừa maxw (bóp ngang tới squeeze trước). shadow: bóng cứng lệch xuống phải."""
    f = font(path, size)
    wide = lambda f: f.getlength(s) + track * f.size * max(0, len(s) - 1)
    thin = min(1.0, maxw / wide(f))
    if thin < squeeze: f = font(path, size * thin / squeeze)
    thin = max(thin, squeeze) if thin < 1 else 1.0
    pad = round(f.size * 0.35) + shadow
    im = Image.new("RGBA", (round(wide(f)) + 2 * pad, round(f.size * 1.5) + 2 * pad))
    d = ImageDraw.Draw(im)

    def put(dx, dy, c):
        if not track: return d.text((pad + dx, pad + dy), s, c, f)
        x = pad + dx
        for ch in s:
            d.text((x, pad + dy), ch, c, f)
            x += f.getlength(ch) + track * f.size
    for k in range(shadow, 0, -1): put(k, k * 0.8, (*sc, 255))
    put(0, 0, (*fill, 255))
    b = im.getbbox()
    if not b: return blank(2, 2)
    im = im.crop(b)
    return from_pil(im.resize((max(1, round(im.width * thin)), im.height), Image.LANCZOS) if thin < 1 else im)


def mid(a, s, path):
    """Từ mép trên ảnh chữ a tới giữa thân chữ hoa: căn theo đây thì dấu mũ hay đuôi g, y không đẩy lệch dòng."""
    f = font(path, 200)
    t, b = f.getbbox(s, anchor="ls")[1::2]
    return a.shape[0] * (-t + f.getbbox("H", anchor="ls")[1] / 2) / max(1, b - t)


def paste(bg, a, x, y):
    """Đặt ảnh nhỏ a lên bg, góc trên trái (x, y); phần ra ngoài khung bị cắt."""
    x, y = round(x), round(y)
    H, W = bg.shape[:2]
    h, w = a.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x0 < x1 and y0 < y1: bg[y0:y1, x0:x1] = over(bg[y0:y1, x0:x1].copy(), a[y0 - y:y1 - y, x0 - x:x1 - x].copy())
    return bg


def noise(W, H, cells, rng, octaves=4):
    """Nhiễu mây 0..1."""
    out, k, tot = np.zeros((H, W), np.float32), 1.0, 0.0
    for o in range(octaves):
        n = cells * 2 ** o
        g = rng.random((max(2, round(n * H / W)) + 2, n + 2)).astype(np.float32)
        out += k * cv2.resize(g, (W, H), interpolation=cv2.INTER_CUBIC)
        tot, k = tot + k, k / 2
    out /= tot
    lo, hi = np.percentile(out, (1, 99))
    return np.clip((out - lo) / (hi - lo), 0, 1)


def solid(rgb3, alpha):
    """Màu (H,W,3) hoặc một màu + mặt nạ 0..1 -> RGBA nhân sẵn alpha."""
    al = np.clip(alpha, 0, 1)[..., None]
    return np.concatenate([np.clip(np.asarray(rgb3, np.float32) * al, 0, 255), al * 255], 2).astype(np.uint8)


def streaks(W, H, n, rng, size, long=1.0):
    """Mặt nạ vết xước và chấm vụn, 0..1."""
    m = Image.new("L", (W, H))
    d = ImageDraw.Draw(m)
    for _ in range(n):
        x, y, a = rng.uniform(0, W), rng.uniform(0, H), rng.normal(-0.12, 0.35)
        ln = rng.uniform(0.02, 0.14) * W * long
        pts = [(x + ln * i / 6 * math.cos(a), y + ln * i / 6 * math.sin(a) + rng.normal(0, size * 0.8)) for i in range(7)]
        for p, q in zip(pts, pts[1:]):
            if rng.random() < 0.72: d.line([p, q], fill=int(rng.uniform(90, 255)), width=max(1, round(rng.uniform(0.4, 1.2) * size)))
    return np.asarray(m, np.float32) / 255


def cracks(W, H, n, rng, size):
    """Vết nứt tường: đường gãy khúc, chỗ đậm chỗ đứt, có nhánh."""
    m = Image.new("L", (W, H))
    d = ImageDraw.Draw(m)

    def run(x, y, a, k, w):
        for _ in range(k):
            a += rng.normal(0, 0.34)
            ln = rng.uniform(0.006, 0.018) * W
            q = x + ln * math.cos(a), y + ln * math.sin(a)
            if rng.random() < 0.80: d.line([(x, y), q], fill=int(rng.uniform(70, 235)), width=max(1, round(w * rng.uniform(0.5, 1.7))))
            if w > size * .7 and rng.random() < 0.22: run(x, y, a + rng.choice((-1, 1)) * rng.uniform(.5, 1.1), k // 3, w * .6)
            x, y = q
    for _ in range(n): run(rng.uniform(.08, .92) * W, rng.uniform(.16, .80) * H, rng.uniform(0, 2 * math.pi), int(rng.integers(5, 14)), size)
    return np.asarray(m, np.float32) / 255


def spatter(W, H, n, rng, size, cx, cy, spread):
    """Mực bắn: từng chùm chấm li ti quanh vài giọt lớn, thưa dần ra xa."""
    m = Image.new("L", (W, H))
    d = ImageDraw.Draw(m)
    U = min(W, H)
    for _ in range(15):
        x0, y0 = cx * W + rng.normal(0, spread) * U, cy * H + rng.normal(0, spread) * U
        for j in range(n // 15):
            far = rng.exponential(0.075) * U if j else 0
            an = rng.uniform(0, 2 * math.pi)
            x, y = x0 + far * math.cos(an), y0 + far * math.sin(an)
            r = size * (rng.uniform(1.3, 3.0) if j == 0 else rng.pareto(2.2) * .55 + .28)
            r = min(r, size * 4.2)
            d.ellipse([x - r, y - r * rng.uniform(.75, 1), x + r, y + r], fill=int(rng.uniform(170, 255)))
    return np.asarray(m, np.float32) / 255


def dots(W, H, n, rng, size, cx=0.5, cy=0.5, spread=0.3):
    m = Image.new("L", (W, H))
    d = ImageDraw.Draw(m)
    for _ in range(n):
        x, y = rng.normal(cx, spread) * W, rng.normal(cy, spread * 1.2) * H
        r = size * rng.pareto(2.6) * 0.8 + size * 0.35
        r = min(r, size * 3.6)
        d.ellipse([x - r, y - r * rng.uniform(0.7, 1), x + r, y + r], fill=int(rng.uniform(150, 255)))
    return np.asarray(m, np.float32) / 255


def vblur(a, k):
    return cv2.blur(a, (1, max(1, round(k)))) if k > 1.5 else a


def music(a, sh):
    """(giây một phách, giây nhạc của phách đầu) hoặc (None, 0)."""
    if a.bpm: return 60 / a.bpm, a.music_in
    if not a.music: return None, 0.0
    bpm, beats, *_ = detect_beats(a.music, a.music_in)
    print(f"  nhạc {bpm:.0f} BPM")
    return 60 / bpm, a.music_in + (beats[0] if beats else 0)


def on_beat(sec, beat, least=1):
    return sec if not beat else max(least, round(sec / beat)) * beat


# ------------------------------------------------------------------ freeze: cảnh đứng hình, tách người, poster đổ vào
def hazard(w, h, rng):
    """Dải sọc chéo trắng có bóng."""
    m = Image.new("L", (w * 2, h * 2))
    d = ImageDraw.Draw(m)
    st = h * 0.92
    for i in range(int(2 * w / st) + 2):
        x = i * st
        d.polygon([(x + h * 0.95, 0), (x + h * 1.5, 0), (x + h * 0.55, h * 2), (x, h * 2)], fill=255)
    m = np.asarray(m.resize((w, h), Image.LANCZOS), np.float32) / 255 * (1 - 0.8 * streaks(w, h, 16, rng, h * 0.07))
    sh = np.roll(m, (max(1, h // 10), max(1, h // 10)), (0, 1))
    return over(solid((20, 10, 10), sh * 0.8), solid((250, 250, 250), m))


def freeze(a, sh):
    W, H, U = sh.W, sh.H, min(sh.W, sh.H)
    land = W >= 1.3 * H                                     # khung vuông xếp như khung dọc, kẻo người che tên
    beat, at0 = music(a, sh)
    each = sh.snap(on_beat(a.each or 4.3, beat, 4))
    if each < 2.2: die("freeze cần --each từ 2.2 giây trở lên")
    rng = np.random.default_rng(a.seed)
    grain = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), max(.5, U * .0009))
    wall = (30 + 9 * noise(W, H, 9, rng, 6) + grain / grain.std() * 7.5)[..., None] * np.array([1, 1, 1.03])
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    wall *= (1.05 - 0.42 * (((xx / W - .5) ** 2 + (yy / H - .5) ** 2) * 2))[..., None]
    wall = solid(wall, np.ones((H, W), np.float32))
    TOP, BOT = 0.145, 0.862                                  # mép tấm màu
    colors = [c for c in a.colors.split(",") if c.strip()]
    for i, p in enumerate(a.people):
        right = (i % 2 == 0) != a.flip                       # người đứng bên phải, chữ bên trái
        col = np.array(rgb(colors[i % len(colors)]), np.float32)
        r = np.random.default_rng([a.seed, i])
        # --- ảnh gốc và người tách, cùng một phép phủ khung
        if p.photo:
            ph = load(p.photo)
            if ph.shape[:2] != p.im.shape[:2]:
                if abs(ph.shape[1] / ph.shape[0] - p.im.shape[1] / p.im.shape[0]) > 0.02:
                    die(f"{Path(p.photo).name} và {p.file.name} khác tỉ lệ: cần PNG tách từ chính ảnh đó, chưa cắt cúp")
                ph = cv2.resize(ph, (p.im.shape[1], p.im.shape[0]), interpolation=cv2.INTER_AREA)
            who0 = p.im
        else:
            who0, ph = p.cut, None
        ih, iw = who0.shape[:2]
        if ph is not None:
            box, k = p.box, max(W / iw, H / ih)
            ox = -clamp((box[0] + box[2]) / 2 * k - W / 2, 0, max(0, iw * k - W))      # góc trên trái của ảnh trên khung
            oy = -clamp(box[1] * k - 0.06 * H, 0, max(0, ih * k - H))
        else:                                                # không có ảnh gốc: người đủ chân lấy từ gối lên
            box = (0, 0, iw, ih)
            k = (1.38 if ih > 1.9 * iw else 0.95) * H / ih
            if not land: k = min(k, 1.25 * W / iw)
            ox, oy = (W - iw * k) / 2, max(0.05 * H, H - ih * k)
        big = cv2.resize(who0, (round(iw * k), round(ih * k)), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
        if ph is not None:
            photo = cv2.resize(ph, (round(iw * k), round(ih * k)), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
            photo = paste(blank(W, H), photo, ox, oy)
        else:
            g = (0.35 + 0.65 * noise(W, H, 3, r, 3))[..., None] * mix(col, 160.0, 0.35)
            photo = solid(g, np.ones((H, W), np.float32))
        lum = big[..., :3].astype(np.float32) @ np.array([.30, .59, .11], np.float32)
        aa = big[..., 3].astype(np.float32)
        v = np.clip(lum / np.maximum(aa, 1) * 255 / 230, 0, 1)
        md = float(np.median(v[aa > 128])) if (aa > 128).any() else .5
        g = clamp(math.log(.14) / math.log(clamp(md, .05, .95)), 1.0, 3.4)     # ảnh sáng cỡ nào cũng hạ về người gần đen, chỗ sáng nhất vẫn nổi khối
        rows = np.flatnonzero((aa > 60).any(1))
        u = np.clip((np.arange(len(aa)) - (rows[0] if len(rows) else 0)) / max(1, .95 * H), 0, 1)
        lum = v ** g * 178 * (1 - .45 * u * u * (3 - 2 * u))[:, None] * aa / 255    # càng xuống dưới càng chìm
        d = max(1, round(U * 0.0022 / max(k, .3) * k))          # viền lệch màu: đỏ sang trái, xanh sang phải
        go = lambda v, n: np.roll(np.pad(v, ((0, 0), (d, d))), n, 1)[:, d:-d]
        grey = np.dstack([go(lum, -d), lum, go(lum, d) * 1.05, np.maximum(np.maximum(go(aa, -d), go(aa, d)), aa)]).clip(0, 255).astype(np.uint8)
        # vị trí cuối: sát mép khung, cao gần kín khung
        bx0, by0, bx1, by1 = (v * k for v in box)
        bh = by1 - by0
        if land:                                             # người rộng thì lùi ra mép cho lộ khung thoi và chữ
            s1 = max(1.0, 0.95 * H / bh)
            far = clamp(0.575 + (bx1 - bx0) * s1 / W / 2, 0.815, 0.885)
            cx1 = W * (far if right else 1 - far)
        else: s1, cx1 = max(1.0, 0.70 * H / bh) if bh < 0.70 * H else max(0.62, 0.74 * H / bh), W * (0.56 if right else 0.44)
        head1 = H * (0.045 if land else 0.085)
        dx1, dy1 = cx1 - (ox + (bx0 + bx1) / 2), head1 - (oy + by0)
        # điểm neo phóng: giữa đỉnh đầu
        ax, ay = (bx0 + bx1) / 2, by0
        bottom = head1 + bh * s1

        def pose(t, im, ox=ox, oy=oy, ax=ax, ay=ay, s1=s1, dx1=dx1, dy1=dy1, bottom=bottom):
            q = e_out(seg(t, 0.62, 0.95))
            sc = mix(1.0, s1, q) * (1 + 0.012 * seg(t, 1.0, each))
            X, Y = ox + ax + dx1 * q, oy + ay + dy1 * q + H * 0.10 * math.sin(math.pi * seg(t, 0.60, 0.80)) * (1 - q)
            M = np.float32([[sc, 0, X - ax * sc], [0, sc, Y - ay * sc]])
            return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))

        def who(t, big=big, grey=grey, pose=pose):
            if t < 0.58: return pose(t, big)
            f = pose(t, grey)
            sp = 1 - seg(t, 0.70, 0.89) if t > 0.62 else 0
            if sp > 0: f = cv2.blur(f, (max(1, round(U * 0.02 * sp)), max(1, round(U * 0.09 * sp))))
            dark = 1 - 0.55 * seg(t, 0.80, 0.90) * (1 - seg(t, 1.0, 1.05))
            if dark < 1: f = np.dstack([cv2.convertScaleAbs(f[..., :3], alpha=dark), f[..., 3]])
            if not land and t >= 1.0: f[round(H * BOT):] = 0                 # khung dọc: chân không ló ra dưới tấm màu
            return f
        # --- tấm màu: vết bẩn, xước trắng, chấm
        y0, y1 = round(H * TOP), round(H * BOT)
        n = noise(W, H, 5, r, 6)
        shade = 1.0 + 0.16 * n - 0.70 * np.hypot(xx / W - (.52 if right else .48), (yy / H - .46) * 1.05)
        shade *= 1 - 0.65 * dots(W, H, 26, r, U * 0.004, 0.5, 0.5, 0.4) - 0.62 * cracks(W, H, 7, r, U * 0.0024)
        pan = np.clip(col[None, None] * shade[..., None], 0, 255)
        far = (xx if right else W - xx) / W                      # mép ngoài sờn trắng: vệt dọc mảnh và bụi
        rough = noise(W, H, 90, r, 3)
        grit = cv2.resize(r.random((H // 2, W // 2)).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
        lines = np.repeat(cv2.resize(r.random((1, W // 3)).astype(np.float32), (W, 1)), H, 0) * noise(W, H, 14, r, 5)
        flake = noise(W, H, 26, r, 6)                            # mảng tróc loang lổ xen vệt dọc mảnh
        torn = np.clip((lines * (.62 if right else .30) + rough * .30 + grit * .30 + flake * (.30 if right else .62) - .62 - far * (4.0 if right else 4.6)) * 7, 0, 1) * 0.95
        scr = np.maximum(torn, streaks(W, H, 110, r, U * 0.0021) * np.clip(1.3 - far / 0.32, 0, 1) * 0.9)
        pan = pan * (1 - scr[..., None]) + 248 * scr[..., None]
        panel = wall.copy()
        lip = np.zeros((H, W), np.float32)
        lip[y0:y1] = 1
        ragged = ((rough - .5) * U * 0.0016).astype(np.float32)
        lip = np.clip(np.minimum(yy - y0 + ragged, y1 - yy + ragged) + .5, 0, 1)
        panel = over(panel, solid(pan, lip))
        sx = (0.66 if right else 0.34) if land else 0.5                          # đốm đỏ bắn quanh người, trên nền đỏ thì sẫm lại
        spl = spatter(W, H, 1000 if right else 620, r, U * 0.0036, sx, 0.40, 0.21)
        red = col[0] > 1.6 * max(col[1], col[2]) and col[1] < 70
        panel = over(panel, solid(np.where((lip > .5)[..., None] & red, np.array([112., 0, 5]), np.array([206., 12, 12])), spl * np.where((lip > .5) & red, .55, .95)))
        # --- khối chữ
        tx = W * (0.095 if right else 0.415) if land else W * 0.09
        bw = W * (0.38 if land else 0.82)
        ty = dict(tag=0.215, box=0.508, sub=0.79) if land else dict(tag=0.585, box=0.690, sub=0.822)
        bhx = H * ((0.180 if right else 0.196) if land else 0.095)
        dark = tuple(int(v * 0.90) for v in col)
        who_s, shw = (p.name or p.file.stem).upper(), max(1, round(U * 0.004))
        title, t1 = text(who_s, SLANT, bhx * 0.88, bw * 0.93, dark, max(2, round(U * 0.006)), squeeze=0.82), None
        if title.shape[0] < bhx * 0.40 and " " in who_s:                    # họ tên dài: hai dòng trong hộp cho dễ đọc
            two = min(_splits(who_s.split(), 2), key=lambda v: max(map(len, v)))
            ts = [text(w, SLANT, bhx * 0.50, bw * 0.93, dark, max(1, round(U * 0.004)), squeeze=0.82) for w in two]
            gap, tw = round(bhx * 0.05), max(v.shape[1] for v in ts)
            title, y = blank(tw, sum(v.shape[0] for v in ts) + gap), 0
            for v in ts:
                paste(title, v, (tw - v.shape[1]) / 2, y)
                y += v.shape[0] + gap
            if title.shape[0] > bhx * 0.86: title = cv2.resize(title, None, fx=bhx * 0.86 / title.shape[0], fy=bhx * 0.86 / title.shape[0], interpolation=cv2.INTER_AREA)
            who_s = ""
        if p.role: t1 = text(p.role.upper(), SLANT, H * ((0.158 if right else 0.172) if land else 0.066), bw * 0.99, (252, 252, 252), shw + 1, track=0.11 if right else 0.07, squeeze=0.74)
        box_w = max(title.shape[1] + bhx * 0.32, W * 0.19 if land else W * 0.4)
        if land and right and who_s and t1 is not None and t1.shape[1] > box_w:       # người bên phải: hộp tên rộng bằng chữ vai trò, chữ tên giãn cho đầy
            tr = (t1.shape[1] - bhx * 0.40 - title.shape[1]) / max(1, len(who_s) - 1) / (bhx * 0.88)
            if tr > 0.01: title = text(who_s, SLANT, bhx * 0.88, 1e9, dark, max(2, round(U * 0.006)), track=min(tr, .27))
            box_w = t1.shape[1] + bhx * 0.12
        bx, by = tx + (bw - box_w) / 2 if land else tx, H * ty["box"]
        boxm = np.clip(np.minimum(np.minimum(xx - bx, bx + box_w - xx), np.minimum(yy - by, by + bhx - yy)) + (rough - .4) * U * 0.0022, 0, 1)
        boxed = over(solid((25, 6, 6), np.roll(boxm, (round(U * .008), round(U * .006)), (0, 1)) * 0.35), solid((248, 247, 246), boxm))

        def back(t, photo=photo, panel=panel, boxed=boxed):
            if t < 0.58:                                      # ảnh gốc khép từ trên và dưới vào giữa
                q = clamp((t - 0.085) * 1.73)
                a0, a1 = round(H * 0.505 * q), round(H * (1 - 0.455 * q))
                f = wall.copy()
                f[a0:a1] = photo[a0:a1]
                return f
            if t < 1.0:
                k = 1 - 0.45 * seg(t, 0.80, 0.90)
                return np.dstack([cv2.convertScaleAbs(wall[..., :3], alpha=k), wall[..., 3]])
            f = over(panel, boxed)
            k = 1 - 0.20 * math.sin(math.pi * seg(t, 1.12, 1.42))        # chớp tối nhẹ khi chữ chạy
            return f if k > .995 else np.dstack([cv2.convertScaleAbs(f[..., :3], alpha=k), f[..., 3]])
        # --- chữ quét từ trái sang phải
        items, heads = [], []                                # items: (ảnh, x, y, bắt đầu, kết thúc)
        if p.role:
            cut = Image.new("L", (t1.shape[1], t1.shape[0]), 255)
            dc = ImageDraw.Draw(cut)
            for c in range(int(t1.shape[1] / (t1.shape[0] * .72)) + 1 if right else 0):    # chỉ người bên phải có vài nhát cắt chéo mảnh trên chữ
                x = (c * .72 + r.uniform(-.1, .3)) * t1.shape[0]
                dc.line([(x + t1.shape[0] * .75, 0), (x, t1.shape[0])], fill=0, width=max(1, round(t1.shape[0] * 0.035)))
            t1 = cv2.multiply(t1, np.dstack([np.asarray(cut)] * 4), scale=1 / 255)
            items.append((t1, tx + (bw - t1.shape[1]) / 2 if land else tx, by - t1.shape[0] - U * 0.022, 1.13, 1.40))
        items.append((title, bx + (box_w - title.shape[1]) / 2, by + (bhx - title.shape[0]) / 2, 1.15, 1.42))
        if p.line:
            t2 = text(p.line, WF + "segoeuiz.ttf", H * (0.048 if land else 0.024), bw, (252, 252, 252), shw)
            items.append((t2, tx, H * ty["tag"] - mid(t2, p.line, WF + "segoeuiz.ttf"), 1.08, 1.56))
        hz = hazard(round(W * (0.255 if land else 0.42)), round(U * (0.058 if land else 0.05)), r)
        if land:
            hx = W * (0.565 if right else 0.715)
            if p.line: hx = max(hx, tx + t2.shape[1] + W * 0.02)            # câu dài thì sọc lùi sang phải
            hw = round(W * (0.82 if right else 0.985) - hx)
            if hw > W * 0.04: items.append((hz[:, :hw], hx, H * 0.19, 1.13, 1.55))
            items.append((hz, 0 if right else W * 0.34, H * 0.775, 1.13, 1.5))
        else:
            items.append((hz, W * 0.49, H * ty["sub"] - hz.shape[0] / 2, 1.13, 1.55))
        if a.team:
            t3 = text(a.team, SLANT, H * (0.045 if land else 0.023), bw * 0.7, (252, 252, 252), shw)
            items.append((t3, tx + (W * 0.21 if land and right else (W * 0.185 if land else 0)), H * ty["sub"] - mid(t3, a.team, SLANT) + (H * 0.012 if land else 0), 1.17, 1.6))
            if i % 2: t4 = text(a.team.upper(), WF + "segoeuil.ttf", H * (0.078 if land else 0.036), W * (0.33 if land else 0.7), (225, 225, 225), 0, track=0.42)
            else: t4 = text(a.team, WF + "times.ttf", H * (0.092 if land else 0.042), W * (0.33 if land else 0.7), (240, 240, 240), 0, track=0.03)
            hx, sub = tx + bw * 0.42 if land else W / 2, (0.40 if land else 0.28) if a.sub else 0.5
            m4 = mid(t4, a.team.upper() if i % 2 else a.team, WF + ("segoeuil.ttf" if i % 2 else "times.ttf"))
            heads.append((t4, hx - t4.shape[1] / 2, max(H * 0.006, H * TOP * sub - m4)))
        if a.sub:
            hx = tx + bw * 0.42 if land else W / 2
            t5 = text(a.sub, ROMAN if i % 2 == 0 else WF + "segoeui.ttf", H * ((0.030 if land else 0.016) if i % 2 == 0 else (0.021 if land else 0.012)), W * (0.33 if land else 0.7), (205, 205, 205), 0, track=0.03 if i % 2 == 0 else 0.16)
            heads.append((t5, hx - t5.shape[1] / 2, H * TOP * ((0.83 if land else 0.50) if a.team else 0.5) - t5.shape[0] / 2))
            heads.append((cv2.convertScaleAbs(t5, alpha=.62), tx + W * (0.13 if right else 0) if land else W * 0.09, H * (0.925 if land else 0.915)))

        def words(t, items=items, heads=heads):
            f = blank(W, H)
            if t < 1.0: return f
            for im, x, y in heads: paste(f, fade(im, seg(t, 1.0, 1.3)), x, y)
            for im, x, y, a0, a1 in items:
                w = round(im.shape[1] * seg(t, a0, a1))
                if w > 0: paste(f, im[:, :w], x, y)
            return f
        veil = np.clip((yy / H - 0.44) / 0.16, 0, 1) * lip * 0.96 if not land else None
        front = over(solid(pan * 0.92, veil), boxed) if veil is not None else None
        # --- khung vuông xoay thành hình thoi sau lưng
        dcx, dcy, side = (W * (0.846 if right else 0.154), H * 0.485, H * 0.607) if land else (W * 0.5, H * 0.36, min(W * 0.66, H * 0.372))
        q = round(side + U * 0.06)
        gy, gx = np.mgrid[0:q, 0:q].astype(np.float32)
        e = side / 2 - np.maximum(np.abs(gx - q / 2), np.abs(gy - q / 2)) + (noise(q, q, 40, r, 3) - .5) * U * 0.0022
        fr = np.clip(np.minimum(e, U * 0.030 - e) + .5, 0, 1) * (1 - 0.9 * dots(q, q, 260, r, U * 0.0042, .5, .5, .4))
        fr = over(solid((250, 249, 247), fr), solid((190, 10, 14), dots(q, q, 90, r, U * 0.0034, .5, .5, .4) * fr))     # vài giọt đỏ dính trên khung

        def diamond(t, fr=fr, dcx=dcx, dcy=dcy, right=right):
            q = e_io(seg(t, 1.09, 1.68))
            if q <= 0: return blank(W, H)
            rot = (1 if right else -1) * (45 + (1 - q) * 100 + 1.0 * seg(t, 1.6, each))
            return place(fr, W, H, dcx, dcy + (1 - q) * H * 0.12, mix(0.72, 1, q), rot)
        T = i * each
        sh.scenes.append(Layer(f"nen-{i + 1}", 0, each, back))
        sh.overlays.append(Layer(f"khung-{i + 1}", T + sh.snap(1.0), each - sh.snap(1.0), lambda t, g=diamond: g(t + sh.snap(1.0))))
        if land: sh.overlays.append(Layer(f"chu-{i + 1}", T + sh.snap(1.0), each - sh.snap(1.0), lambda t, g=words: g(t + sh.snap(1.0))))
        sh.overlays.append(Layer(f"nguoi-{i + 1}", T, each, who))
        if not land:
            sh.overlays.append(Layer(f"man-{i + 1}", T + sh.snap(1.0), each - sh.snap(1.0), lambda t, v=front: v, still=True))
            sh.overlays.append(Layer(f"chu-{i + 1}", T + sh.snap(1.0), each - sh.snap(1.0), lambda t, g=words: g(t + sh.snap(1.0))))
    return at0


# ------------------------------------------------------------------ moon: bóng đen trước trăng đỏ, lên màu từng người
def enso(R, mark, rng, color):
    """Vòng mực đỏ nét khô, lòng trắng, bên trong là chữ hoặc nét cọ đen."""
    S = round(R * 2.36)
    y, x = np.mgrid[0:S, 0:S].astype(np.float32) - S / 2
    rr, th = np.hypot(x, y) / R, np.arctan2(y, x) / (2 * math.pi) + 0.5
    # mảng cọ đặc; vết rách trắng dài theo vòng, chỉ dày ở trên bên trái
    n = 1440
    pol = rng.random((13, 30)).astype(np.float32)
    pol = cv2.resize(np.concatenate([pol, pol[:, :3]], 1), (n + 144, 420), interpolation=cv2.INTER_CUBIC)[:, :n]
    fine = cv2.resize(rng.random((70, 260)).astype(np.float32), (n, 420), interpolation=cv2.INTER_CUBIC)
    dry = cv2.remap(pol * .84 + fine * .16, (th * (n - 1)).astype(np.float32), np.clip((rr - 0.70) / 0.36 * 419, 0, 419).astype(np.float32), cv2.INTER_LINEAR)
    wob = (noise(S, S, 7, rng, 5) - .5) * 0.070 + (noise(S, S, 48, rng, 3) - .5) * 0.040
    deg = (np.degrees(np.arctan2(-y, x)) + 360) % 360           # 90 là đỉnh, 180 là bên trái
    up = np.clip(1.15 - np.abs(deg - 138) / 78, 0, 1) ** .6
    band = np.clip((rr + wob * .8 - 0.760) * R * .5, 0, 1) * np.clip((1.0 - rr + wob) * R * .5, 0, 1)
    ink = band * np.clip((1.02 - .50 * up - dry) * 22, 0, 1)
    out = solid((250, 250, 250), np.clip((0.995 - rr + wob) * R * .5, 0, 1))
    m = Image.new("L", (S, S))
    d = ImageDraw.Draw(m)
    if mark:
        rows = mark.split("\\n") if "\\n" in mark else mark.split()
        f = font(HEAVY, S)
        k = min(1.36 * R / max(f.getlength(w) for w in rows), 1.34 * R / (len(rows) * 0.98 * S)) * S
        f = font(HEAVY, k)
        for i, w in enumerate(rows): d.text((S / 2, S / 2 + (i - (len(rows) - 1) / 2) * k * 0.98), w, 255, f, "mm")
    else:                                                    # vài nhát cọ chéo
        # (cao độ, dài, góc, bề dày): bốn nét hất lên phía trên, cụm nét chéo phía dưới
        cuts = [(-.62, 1.30, -.30, .052), (-.42, 1.00, -.34, .034), (-.27, .80, -.30, .026), (-.10, 1.02, -.40, .040), (.04, .62, -.62, .038),
                (.16, 1.08, -.36, .040), (.23, .80, .30, .036), (.36, .74, -.80, .050), (.47, .92, -.66, .056), (.52, .62, .52, .040), (.62, .50, -.86, .044)]
        for oy, ln, an, w0 in cuts:
            cx, cy = rng.uniform(-.10, .10) * R + S / 2, oy * R + S / 2
            an, ln, w0 = an + rng.normal(0, .04), ln * R, w0 * R
            jag = np.convolve(rng.normal(0, 1, 260), np.ones(5) / 5, "same") * .10
            for i, u in enumerate(np.linspace(-.5, .5, 260)):
                w = w0 * (1.10 - max(0, u + .1) * 1.55 - max(0, -u - .40) * 6 + jag[i] * .8) + 1
                px, py = cx + math.cos(an) * u * ln, cy + math.sin(an) * u * ln - math.sin((u + .5) * math.pi) * R * .035
                d.ellipse([px - w, py - w * .85, px + w, py + w * .85], fill=255)
    m = cv2.GaussianBlur(np.asarray(m, np.float32) / 255, (0, 0), max(.6, R * .004))
    m = np.clip((m - .36 + (noise(S, S, 34, rng, 3) - .5) * .30 - .30 * (noise(S, S, 80, rng, 3) > .93)) * 4, 0, 1) * (rr < 0.88)
    out = over(out, solid((12, 10, 12), m))
    out = over(out, solid(np.array(rgb(color)), ink))
    sp = dots(S, S, 110, rng, R * .0055, .5, .5, .30) * (rr > .55)
    return over(out, solid(np.array(rgb(color)) * .9, sp * .8))


def moon(a, sh):
    W, H, U, n = sh.W, sh.H, min(sh.W, sh.H), len(a.people)
    land = W >= H
    if n > 7: die("moon hợp nhất 3-5 người, tối đa 7")
    beat, at0 = music(a, sh)
    step = a.each or 0.48
    if beat: step = min((beat * k for k in (.5, 1, 2)), key=lambda v: abs(v - step))
    first = on_beat(1.87, beat, 2)
    dur = sh.snap(first + step * (n - 1) + a.hold + 0.2)
    rng = np.random.default_rng(a.seed)
    # --- khói mực: hai lớp mây trôi ngược nhau
    q = 4
    w, h = W // q + 1, H // q + 1
    c1, c2 = noise(w * 2, h, 7, rng, 6), noise(w * 2, h, 4, rng, 6)
    gy, gx = np.mgrid[0:h, 0:w * 2].astype(np.float32)        # bẻ cong mây cho ra vệt mực loang
    u1, u2 = noise(w * 2, h, 5, rng, 3) - .5, noise(w * 2, h, 5, rng, 3) - .5
    c1, c2 = (cv2.remap(c, (gx + u1 * min(w, h) * .6).astype(np.float32), (gy + u2 * min(w, h) * .6).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT) for c in (c1, c2))
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    vig = 1.08 - 0.20 * np.clip(np.hypot(xx / W - .5, yy / H - .45) * 1.35, 0, 1) ** 2
    grain = rng.normal(0, 1.6, (H, W)).astype(np.float32)

    x1, y1 = np.arange(w) / w, (np.arange(h) / h)[:, None]
    tilt, hills = (.12 * (x1 - .5)).astype(np.float32), np.zeros((h, w), np.float32)
    for top, dep, k in ((.12, 16, 2.2), (.26, 22, 3.4), (.44, 14, 2.6)):   # ba lớp núi mờ, đậm ở đỉnh, tan dần xuống
        ridge = top + sum((np.interp(x1 * k * 2 ** o + rng.random(), np.arange(64), rng.random(64)) - .5) * .30 / 1.9 ** o for o in range(5))     # sườn gãy khúc không đều
        d = y1 - ridge
        hills += (np.clip(d * h / 6, 0, 1) * np.exp(-np.clip(d, 0, 1) / .16) * dep * np.clip(1.5 * np.abs(x1 * 2 - 1) - .25, 0, 1)).astype(np.float32)

    low = np.interp(y1, [0, .55, .85, 1], [1, 1, .45, .30]).astype(np.float32)      # dưới chân sáng cho rõ dáng đứng

    def smoke(t):
        o1, o2 = 0.030 * t * w, 0.022 * t * w
        g1 = cv2.warpAffine(c1, np.float32([[1, 0, -o1 - w * .1], [0, 1, 0]]), (w, h))
        g2 = cv2.warpAffine(c2, np.float32([[1, 0, o2 - w * .6], [0, 1, 0]]), (w, h))
        ink = np.clip((g2 * .75 + g1 * .45 - .56 + tilt) * 2.5, 0, 1) * low
        g = 156 + 30 * (g1 - .5) - 98 * ink - hills
        g = cv2.resize(g, (W, H), interpolation=cv2.INTER_CUBIC) * vig + grain
        cool = np.clip(160 - g, 0, 90) * .060                   # chỗ mực loang ngả xanh xám
        return np.dstack([g - cool, g, g + cool * .25, np.full((H, W), 255, np.float32)]).clip(0, 255).astype(np.uint8)
    R = H * 0.405 if land else W * 0.44
    ring = enso(R, a.mark, rng, a.moon)
    base = place(ring, W, H, W * (0.515 if land else 0.5), H * (0.392 if land else 0.36))
    sh.scenes.append(Layer("khoi", 0, dur, smoke))
    sh.overlays.append(Layer("trang", 0, dur, lambda t: base, still=True))
    # --- đội hình
    hs = [(H * 0.93 if land else H * 0.56) * (1 - 0.075 * abs(i - (n - 1) / 2) / max(1, (n - 1) / 2)) for i in range(n)]
    foot = H * (0.985 if land else 0.93)
    ims = [p.sized(v) for p, v in zip(a.people, hs)]
    cap = W / n * (1.95 if land else 1.70)                   # áo bay rộng thì cả đội thu lại đều nhau, không ai lùn hẳn
    k = clamp(cap / max(im.shape[1] for im in ims), 0.74, 1)
    if k < 1: ims = [p.sized(v * k) for p, v in zip(a.people, hs)]
    if not land: foot -= H * 0.56 * (1 - k) * 0.35
    lo = mix(0.33, 0.175, clamp((n - 2) / 2)) if n < 5 else 0.135
    xs = [W * (mix(lo, 1 - lo, i / (n - 1)) if n > 1 else 0.5) for i in range(n)]
    order = sorted(range(n), key=lambda i: (abs(i - (n - 1) / 2), i))      # từ giữa ra hai bên
    shown = {i: sh.snap(first + k * step) for k, i in enumerate(order)}
    for i in sorted(range(n), key=lambda i: -abs(i - (n - 1) / 2 + .1)):
        im = ims[i]
        off = (a.people[i].mid - 0.5) * im.shape[1]             # canh theo chân; áo, tóc bay được ló khỏi khung một chút
        out = max(0, off + im.shape[1] / 2 - xs[i] - .27 * im.shape[1]) - max(0, xs[i] - off + im.shape[1] / 2 - W - .27 * im.shape[1])
        slotx, xs[i] = xs[i], xs[i] + out
        black = np.dstack([cv2.convertScaleAbs(im[..., :3], alpha=.016), im[..., 3]])
        x0 = W * (0.49 + (i - (n - 1) / 2) * (0.062 if land else 0.07))
        tag = None
        if a.label and a.people[i].name:
            t1 = text(a.people[i].name, HEAVY, U * 0.036, W / n * 0.86)
            tag = blank(t1.shape[1] + round(U * .03), max(t1.shape[0], round(U * .043)) + round(U * .024), a.moon)    # thẻ cao bằng nhau
            paste(tag, t1, U * .015, tag.shape[0] * .53 - mid(t1, a.people[i].name, HEAVY))

        def fig(t, im=im, black=black, x0=x0, i=i, tag=tag, off=off, slotx=slotx):
            x = mix(x0, xs[i], e_out(seg(t, 0.13, 0.80)))
            on = t >= shown[i] - 1e-6
            f = paste(blank(W, H), im if on else black, x - off - im.shape[1] / 2, foot - im.shape[0])
            if on and t - shown[i] < 0.1: f = cv2.convertScaleAbs(f, alpha=1) if a.no_flash else cv2.min(cv2.add(f, fade(np.dstack([f[..., 3]] * 3 + [f[..., 3] * 0]), 0.45 * (1 - seg(t, shown[i], shown[i] + .1)))), np.dstack([f[..., 3]] * 4))
            if on and tag is not None:
                q = e_out(seg(t, shown[i], shown[i] + 0.22))
                paste(f, fade(tag, q), slotx - tag.shape[1] / 2, (H * 0.90 if land else foot + H * 0.022) - tag.shape[0] / 2 + (1 - q) * U * .03)
            return f
        sh.overlays.append(Layer(f"nguoi-{i + 1}", 0, dur, fig))
    end = blank(W, H, "#000000")
    sh.overlays.append(Layer("toi-dan", dur - sh.snap(0.2), sh.snap(0.2), lambda t: fade(end, seg(t, 0, 0.17))))
    return at0


# ------------------------------------------------------------------ stage: sân khấu màn nhung, người trước lùi ra sau
def stage(a, sh):
    W, H, U, n = sh.W, sh.H, min(sh.W, sh.H), len(a.people)
    land = W >= H
    beat, at0 = music(a, sh)
    each = sh.snap(on_beat(a.each or 1.8, beat, 2))
    if each < 1: die("stage cần --each từ 1 giây trở lên")
    rng = np.random.default_rng(a.seed)
    tint = np.array(rgb(a.curtain), np.float32)
    cx, foot, tall = (0.262 * W, 0.83 * H, 0.665 * H) if land else (0.40 * W, 0.86 * H, 0.50 * H)
    floor = 0.655 * H if land else 0.72 * H
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # --- nếp màn: sóng dọc không đều
    x = np.arange(W) / W * (1 if land else W / H * 1.78)
    f1 = np.interp(x, np.linspace(0, 1, 34), rng.random(34))
    f2 = np.interp(x, np.linspace(0, 1, 90), rng.random(90))
    f3 = np.interp(x, np.linspace(0, 1, 260), rng.random(260))
    fold = np.clip((f1 * .55 + f2 * .33 + f3 * .12 - .22) * 1.55, 0, 1) ** 1.7
    fold = cv2.GaussianBlur(fold.astype(np.float32)[None], (0, 0), max(.6, W * .0011))[0]
    cloth = np.repeat(fold[None], H, 0) * (0.72 + 0.28 * np.exp(-((yy / H - .30) / .34) ** 2))
    f4 = np.interp(x, np.linspace(0, 1, 52), np.random.default_rng([a.seed, 9]).uniform(.05, 1, 52))
    lit = cv2.GaussianBlur((f4 * .80 + f3 * .20).astype(np.float32)[None], (0, 0), max(.6, W * .0012))[0]
    lit = np.repeat(np.clip(lit * 1.12, 0, 1)[None] ** 2.0, H, 0) * np.interp(yy[:, 0] / H, [0, .2, .42, .62, .75, 1], [.50, .85, 1, .62, .5, .3] if land else [.10, .20, .72, .60, .45, .3])[:, None].astype(np.float32)   # khung dọc: chừa chỗ tối cho chữ
    refl = cv2.blur(np.repeat(fold[None], H, 0), (max(1, W // 24), 1)) * 0.42
    cloth = np.where(yy < floor, cloth * (1 - .86 * np.clip((yy - floor + H * .24) / (H * .24), 0, 1)), refl * np.interp((yy - floor) / (H - floor), [0, .25, .75, 1], [.10, .50, 1.75, 1.5])).astype(np.float32)
    cloth = cv2.GaussianBlur(cloth, (0, 0), max(.5, W * .0008))
    green = np.interp(x, np.linspace(0, 1, 9), rng.random(9)).astype(np.float32)[None, :, None]
    dim = tint * np.array([.10, .30, .34]) * (1 - green * .55) + np.array([10, 84, 78]) * green * .62
    low = cloth[..., None] * (dim * 1.02 + np.array([14, 12, 6])) + np.array([3, 9, 18])
    pool = np.clip(1.6 - 1.6 * np.hypot((xx - cx) / (W * (.115 if land else .27)), (yy - foot + H * .018) / (H * (.053 if land else .032))), 0, 1)
    pool = np.clip(pool * 6, 0, 1)

    hot = tint * (1 - .25 * lit[..., None]) + np.array([40, 150, 235]) * .30 * lit[..., None]        # chỗ sáng nhất ngả xanh lơ
    side = np.interp(xx[0] / W, [0, .09, .16, .45, .7, 1], [.25, .35, 1, .85, .92, .72]).astype(np.float32)[None, :, None]
    low = low * np.interp(yy[:, 0], [0, floor - H * .02, floor + H * .10, H], [1, 1, 1.35, 1.2])[:, None, None] * side

    m = np.clip((yy - floor) / (H * .07) + .5, 0, 1)                 # chân tường chuyển mềm sang sàn
    shine = (lit * (1 - m) + (cv2.blur(lit, (max(1, W // 40), 1)) * .9 + .10) * m) * 1.62 + .17

    fall = np.interp(yy[:, 0], [0, H * .15, floor - H * .22, floor, H], [.80, 1, .95, .42, .50])[:, None].astype(np.float32)      # đèn sáng nhất ở nửa trên màn, xuống sàn dịu hẳn

    def curtain(t):
        c = cx + W * 0.012 * math.sin(t * 1.35)
        wide = np.interp(yy[:, 0] / H, [0, .65, .86, 1], [.075 * W, .113 * W, .158 * W, .17 * W])[:, None] if land else (W * .25 + (yy / H) * W * .07)
        d = np.abs(xx - c) / wide
        beam = np.clip((1.10 - d) * 4.5, 0, 1) * fall * np.clip((foot + H * .045 - yy) / (H * .03), 0, 1)
        core = np.exp(-((xx - c - wide * .25 * math.sin(t * .9 + 1)) / (wide * .62)) ** 2)
        f = low + shine[..., None] * hot * (beam * (0.47 + .48 * core))[..., None]
        f = f * (1 - .62 * pool[..., None]) + pool[..., None] * np.array([74, 88, 112])
        return np.dstack([f, np.full((H, W), 255.)]).clip(0, 255).astype(np.uint8)
    sh.scenes.append(Layer("san-khau", 0, each * n, curtain))
    # --- hàng người đã giới thiệu, lùi về bên phải
    small = 0.38
    q0, qd, qf = (0.487, 0.208, 0.815) if land else (0.735, 0.17, 0.745)

    def slot(k):                                              # chỗ thứ k trong hàng: tâm x, chân, cỡ, sáng
        return (cx, foot, 1.0, 1.0) if k <= 0 else (W * (q0 + qd * (k - 1)), H * qf, small if land else .34, 0.36)

    IN = 0.41                                                 # người mới lên hẳn
    ims = []
    for p in a.people:
        im = p.sized(tall)
        lim = W * (0.40 if land else 0.72)
        if im.shape[1] > lim: im = p.sized(tall * lim / im.shape[1])
        if p.half:
            print(f"  {p.file.name}: ảnh không có chân, mờ dần ở dưới. Đẹp nhất là ảnh đủ người")
            g = np.clip((im.shape[0] - np.arange(im.shape[0])) / (im.shape[0] * .16), 0, 1)[:, None, None]
            im = (im * g).astype(np.uint8)
        ims.append(im)
    texts = [plate(a, p, W, H, U, land) for p in a.people]
    for i, p in enumerate(a.people):
        im, T = ims[i], sh.snap(i * each)
        mirror = cv2.flip(im, 0)
        life = each * n - T

        def actor(t, im=im, mirror=mirror, life=life):
            up = 1 - (1 - seg(t, 0.05, IN)) ** 2                    # trồi từ dưới lên
            k = min(int((t + 1e-6) / each), n)
            q = e_io(seg(t - k * each, 0.0, 0.20)) if k else 0
            A, B = slot(k - 1), slot(k)
            X, Y, s, b = (mix(u, v, q) for u, v in zip(A, B)) if k else slot(0)
            Y += (1 - up) * H * 0.52
            if X - im.shape[1] * s / 2 > W: return blank(W, H)
            g = im if s > .995 else cv2.resize(im, (max(1, round(im.shape[1] * s)), max(1, round(im.shape[0] * s))), interpolation=cv2.INTER_AREA)
            if b < .995: g = np.dstack([cv2.convertScaleAbs(g[..., :3], alpha=b), g[..., 3]])
            f = blank(W, H)
            if k and q > .5:                                  # bóng đổ xuống sàn bóng
                m = cv2.resize(mirror, (g.shape[1], g.shape[0]), interpolation=cv2.INTER_AREA)
                ramp = np.clip(1 - np.arange(g.shape[0]) / (g.shape[0] * .5), 0, 1)[:, None, None] * .16 * (q - .5) * 2
                paste(f, (m * ramp).astype(np.uint8), X - g.shape[1] / 2, Y - U * .004)
            paste(f, g, X - g.shape[1] / 2, Y - g.shape[0])
            return fade(f, seg(t, 0.05, 0.16)) if t < .16 else f
        sh.overlays.append(Layer(f"nguoi-{i + 1}", T, life, actor))
    for i, tx in enumerate(texts):
        T = sh.snap(i * each)
        span = each + (0.17 if i < n - 1 else 0)

        def words(t, tx=tx):
            q = seg(t, 0.23, 0.37)
            if q <= 0: return blank(W, H)
            dx, dy = (1 - q) ** 1.5 * W * .50, -seg(t, each, each + .17) ** 1.5 * H * (.66 if land else .5)
            f = cv2.warpAffine(tx, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H), borderValue=(0, 0, 0, 0))
            if q < 1: f = cv2.blur(f, (max(1, round((1 - q) * W * .035)), 1))
            if dy: f = cv2.blur(f, (1, max(1, round(-dy * .12))))
            return f
        sh.overlays.append(Layer(f"ten-{i + 1}", T, sh.snap(span), words))
    return at0


def plate(a, p, W, H, U, land):
    """Tên chương trình màu chuyển, tên người, thẻ giấy bìa có dây treo."""
    f = blank(W, H)
    mx = W * (0.586 if land else 0.38)
    mw = W * (0.27 if land else 0.60)
    y = H * (0.168 if land else 0.105)
    if a.team:
        m = text(a.team, HEAVY, U * (0.105 if land else 0.10), mw)
        h, w = m.shape[:2]
        g = np.linspace(0, 1, w)[None, :, None] * .75 + np.linspace(0, 1, h)[:, None, None] * .25
        col = np.array([18, 170, 235]) * (1 - g) + np.array([28, 236, 150]) * g
        paste(f, solid(col, m[..., 3] / 255), mx - w / 2, y - h / 2)
    who, size, dy = p.name or p.file.stem, U * (0.082 if land else 0.085), 0
    parts = who.split()
    if len(parts) > 2 and font(SERIF, size).getlength(who) > 1.35 * mw:       # tên dài: hai dòng, không thu nhỏ quá
        rows = min(_splits(parts, 2), key=lambda v: max(map(len, v)))
        size *= 0.80
    else: rows = [who]
    for i, r in enumerate(rows):
        name = text(r, SERIF, size, mw)
        dy = i * size * 1.15
        paste(f, name, mx - name.shape[1] / 2, y + H * (0.10 if land else 0.052) + dy)
    sz, room = (U * .072, mw * 1.02) if land else (U * .060, W * .50)
    big = p.line and font(SERIF, sz).getlength(p.line) <= room
    if big:                                                    # câu ngắn: thành dòng tên thứ hai như clip gốc
        t = text(p.line, SERIF, sz, room)
        paste(f, t, mx - t.shape[1] / 2, y + H * (0.20 if land else 0.105) + dy)
    elif p.line:
        words, row, rows = p.line.split(), "", []
        lw = mw if land else W * 0.50                          # bản dọc: chừa chỗ thẻ bìa
        fnt = font(SERIF, U * 0.036)
        for w in words:
            if row and fnt.getlength(row + " " + w) > lw: rows, row = rows + [row], w
            else: row = (row + " " + w).strip()
        rows = rows + [row]
        if len(rows) == 2: rows = min(_splits(words, 2), key=lambda v: max(map(fnt.getlength, v)))   # hai dòng cho cân
        for i, r in enumerate(rows):
            t = text(r, SERIF, U * 0.036, lw * 1.05, (205, 222, 240))
            paste(f, t, mx - t.shape[1] / 2, y + H * (0.215 if land else 0.105) + dy + i * U * .052)
    if not p.role: return f
    # thẻ bìa
    S = 2
    tw, th = round(U * (0.215 if land else 0.23)), round(U * (0.275 if land else 0.29))
    words = p.role.split()
    size, rows = 0, [p.role]
    for k in range(1, len(words) + 1):                        # chọn cách ngắt dòng cho chữ to nhất
        for cut in _splits(words, k):
            fz = font(HEAVY, 100)
            s = min(tw * .87 / max(fz.getlength(r) / 100 for r in cut), th * .78 / (len(cut) * 1.18), U * .070)
            if s > size * 1.02: size, rows = s, cut
    pad = round(U * .12)
    im = Image.new("RGBA", ((tw + 2 * pad) * S, (th + 2 * pad) * S))
    d = ImageDraw.Draw(im)
    v = lambda *q: [t * S for t in q]
    d.rounded_rectangle(v(pad, pad, pad + tw, pad + th), U * .018 * S, fill=(214, 178, 132))
    d.ellipse(v(pad + tw / 2 - U * .017, pad - U * .017, pad + tw / 2 + U * .017, pad + U * .017), fill=(214, 178, 132))
    ux, uy = .115 * U, -.075 * U                               # dây treo: hai sợi chụm rồi mở thành vòng
    gap = lambda u: U * (.004 * math.sin(math.pi * u / .3) if u < .3 else -.017 * math.sin(math.pi * (u - .3) / .7) ** .8)
    base = lambda u: (pad + tw / 2 + ux * u - U * .010 * math.sin(math.pi * u), pad + uy * u + U * .012 * math.sin(math.pi * u))
    line = lambda q: [(base(u)[0] + q * gap(u) * .55, base(u)[1] + q * gap(u) * .84) for u in np.linspace(0, 1, 60)]
    pts, back = line(1), line(-1)
    for ln in (pts, back): d.line([(px * S, py * S) for px, py in ln], fill=(150, 160, 176), width=max(2, round(U * .004 * S)), joint="curve")
    d.ellipse(v(pad + tw / 2 - U * .007, pad - U * .007, pad + tw / 2 + U * .007, pad + U * .007), fill=(60, 50, 44))
    fz, pitch = font(HEAVY, size * S), clamp(th * .82 / len(rows), size * 1.18, size * 1.5)
    for i, r in enumerate(rows):
        d.text(((pad + tw / 2) * S, (pad + th * .52 + (i - (len(rows) - 1) / 2) * pitch) * S), r, (26, 20, 16), fz, "mm")
    arr = np.asarray(im.resize((im.width // S, im.height // S), Image.LANCZOS)).astype(np.float32).copy()
    gr = np.random.default_rng(3).normal(0, 4, arr.shape[:2]) + np.linspace(6, -10, arr.shape[0])[:, None]
    arr[..., :3] += gr[..., None]
    arr[..., :3] *= arr[..., 3:] / 255
    arr = arr.clip(0, 255).astype(np.uint8)
    cx, cy = (W * 0.787, H * 0.288) if land else (W * 0.80, H * 0.155)
    sh = cv2.GaussianBlur(np.dstack([arr[..., :3] * 0, arr[..., 3]]), (0, 0), U * .006)
    f = over(f, place(fade(sh, .6), W, H, cx + U * .008, cy + U * .010, 1, 11))
    return over(f, place(arr, W, H, cx, cy, 1, 11))


def _splits(words, k):
    if k == 1: return [[" ".join(words)]]
    return [[" ".join(words[:i])] + r for i in range(1, len(words) - k + 2) for r in _splits(words[i:], k - 1)]


MODES = {"freeze": freeze, "moon": moon, "stage": stage}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("mode", choices=MODES)
    p.add_argument("people", nargs="+", help='"tach-nen.png|Tên|Vai trò|Câu giới thiệu"')
    common(p)
    p.add_argument("--team", default="", help="tên nhóm, chương trình, thương hiệu")
    p.add_argument("--sub", default="", help="freeze: dòng nhỏ dưới tên nhóm và ở chân khung")
    p.add_argument("--each", type=float, help="giây mỗi người: freeze 4.3, stage 1.8; moon: giây giữa hai lần lên màu 0.48")
    p.add_argument("--hold", type=float, default=2.1, help="moon: giây giữ đội hình sau người cuối")
    p.add_argument("--colors", default=COLORS, help="freeze: màu tấm nền từng người, cách nhau bằng dấu phẩy")
    p.add_argument("--flip", action="store_true", help="freeze: người đầu tiên đứng bên trái")
    p.add_argument("--moon", default="#C80C12", help="moon: màu vòng trăng")
    p.add_argument("--mark", default="", help="moon: chữ đen trong lòng trăng, 1-2 từ ngắn; bỏ trống là nét cọ")
    p.add_argument("--label", action="store_true", help="moon: hiện tên dưới chân khi lên màu")
    p.add_argument("--no-flash", action="store_true", help="moon: bỏ chớp sáng nhẹ lúc lên màu")
    p.add_argument("--curtain", default="#1273F0", help="stage: màu màn nhung")
    p.add_argument("--music")
    p.add_argument("--music-in", type=float, default=0)
    p.add_argument("--bpm", type=float)
    p.add_argument("--seed", type=int, default=5)
    a = p.parse_args()
    if a.each is not None and not 0.2 <= a.each <= 20: die("--each từ 0.2 đến 20 giây")
    if a.bpm is not None and not 40 <= a.bpm <= 240: die("--bpm từ 40 đến 240")
    if not 0.3 <= a.hold <= 30: die("--hold từ 0.3 đến 30 giây")
    for c in a.colors.split(",") + [a.moon, a.curtain]:
        if not re.fullmatch(r"#?[0-9a-fA-F]{6}", c.strip()): die(f"màu phải có dạng #RRGGBB, nhận '{c}'")
    a.people = [Person(s) for s in a.people]
    if a.mode == "moon" and len(a.people) < 2: die("moon cần ít nhất 2 người")
    sh = show_from(a, "gioi-thieu")
    at0 = MODES[a.mode](a, sh)
    if a.music:
        if a.bpm: at0 = a.music_in
        d = min(sh.dur, max(0.1, media_dur(a.music) - at0))
        sh.audio.append({"src": a.music, "in": at0, "start": 0, "duration": d, "fade_out": min(0.8, d / 4), "volume": 1})
    deliver(sh, a)


if __name__ == "__main__":
    main()
