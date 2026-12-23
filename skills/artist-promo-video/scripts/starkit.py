"""Video giới thiệu ca sĩ, nghệ sĩ, nhân vật 46 giây: logo trên mặt nước, tên phát sáng, vòng đĩa xoay, thẻ số liệu, lịch diễn, dự án, lời kết.

    python starkit.py --artist "Minh Anh" --photos a.jpg,b.jpg,c.jpg --sheet xem.jpg --draft --size 1920x1080
    python starkit.py --artist "Minh Anh" --photos a.jpg,b.jpg,c.jpg --covers 1.jpg,2.jpg,3.jpg --music nhac.mp3 --short --out ca-si.mp4
    python starkit.py --artist "Minh Anh" --photos a.jpg --capcut du-an/ --name "Gioi thieu ca si"

Trong một cờ, các phần cách nhau bằng dấu >, các thẻ cách nhau bằng dấu |. Mốc từng cảnh: references/moc-thoi-gian.md
"""
import argparse
import math
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KIT = ROOT / "capcut-draft" / "scripts"
if not (KIT / "layerkit.py").is_file():
    sys.exit(f"LỖI: cần skill capcut-draft cạnh skill này ({KIT / 'layerkit.py'})")
sys.path.insert(0, str(KIT))
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
from layerkit import cv2  # noqa: E402  (báo cách cài nếu thiếu)
from layerkit import Layer, blank, clamp, common, cover, deliver, die, e_in, e_io, e_out, fade, from_pil, load, mix, over, rgb, seg, show_from  # noqa: E402

WF = "C:/Windows/Fonts/"
BOLD, BLACK, SEMI, SERIF, SERIFI = WF + "segoeuib.ttf", WF + "seguibl.ttf", WF + "seguisb.ttf", WF + "cambriab.ttf", WF + "cambriaz.ttf"
SCRIPTS = [WF + f for f in ("VLADIMIR.TTF", "SCRIPTBL.TTF", "BRUSHSCI.TTF", "segoescb.ttf")]
FLOW, GAP, CARD = 0.285, 0.325, 0.297      # thẻ số liệu: tốc độ trôi, bước, bề ngang (theo bề ngang khung)


def parts(s, n):
    p = [x.strip() for x in unicodedata.normalize("NFC", s).split(">")]
    return (p + [""] * n)[:n]


def has(font, s):
    """Font có đủ chữ trong câu không (so với ô trống)."""
    if not Path(font).is_file(): return False
    f = ImageFont.truetype(font, 40)
    no = bytes(f.getmask("\uffff"))
    return all(bytes(f.getmask(c)) != no for c in s if not c.isspace())


def add(out, im, cx, cy, s=1.0, k=1.0, rot=0.0):
    """Cộng sáng ảnh vào khung quanh tâm."""
    if k <= 0.004: return
    if s != 1.0 or rot: im = turn(im, s, rot)
    H, W = out.shape[:2]
    h, w = im.shape[:2]
    x, y = round(cx - w / 2), round(cy - h / 2)
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x0 >= x1 or y0 >= y1: return
    b = im[y0 - y:y1 - y, x0 - x:x1 - x]
    out[y0:y1, x0:x1] = cv2.add(out[y0:y1, x0:x1], cv2.convertScaleAbs(b, alpha=k) if k < 0.999 else b)


def turn(im, s, rot):
    q = (abs(math.cos(math.radians(rot))) + abs(math.sin(math.radians(rot)))) * s
    n, m = math.ceil(im.shape[1] * q) + 2, math.ceil(im.shape[0] * q) + 2
    return put(blank(n, m), im, n / 2, m / 2, s, 1, rot)


def lit(im, color, r, k=1.0, wide=0.0):
    """Quầng sáng sau chữ: một lớp sát, một lớp rộng."""
    n = math.ceil(r * (3 + 5 * wide))
    im = pad(im, n)
    a = im[..., 3].astype(np.float32) / 255
    g = cv2.GaussianBlur(a, (0, 0), r) * k
    if wide: g += cv2.GaussianBlur(a, (0, 0), r * 3.2) * k * wide
    g = np.clip(g, 0, 1)[..., None]
    return over((np.dstack([np.ones_like(g) * v for v in (*rgb(color), 255)]) * g).astype(np.uint8), im)


def wipe(im, p, soft=0.18):
    """Hiện dần từ trái sang phải, mép mềm."""
    if p >= 1: return im
    if p <= 0: return im * 0
    x = np.linspace(0, 1, im.shape[1], dtype=np.float32)
    k = np.clip((p * (1 + soft) - x) / soft, 0, 1)[None, :, None]
    return (im * k).astype(np.uint8)


def smear(im, dx, dy):
    """Nhoè theo hướng chuyển động."""
    n = math.hypot(dx, dy)
    if n < 2: return im
    im = pad(im, round(n / 2) + 1)
    m = max(3, min(21, round(n / 3)))
    acc = np.zeros(im.shape, np.float32)
    for i in range(m):
        q = i / (m - 1) - 0.5
        acc += cv2.warpAffine(im, np.float32([[1, 0, dx * q], [0, 1, dy * q]]), (im.shape[1], im.shape[0]))
    return (acc / m).astype(np.uint8)


def ring_mask(d, r0, r1, S=3):
    m = Image.new("L", (d * S, d * S), 0)
    c = d * S / 2
    q = ImageDraw.Draw(m)
    q.ellipse([c - r1 * S, c - r1 * S, c + r1 * S, c + r1 * S], fill=255)
    if r0: q.ellipse([c - r0 * S, c - r0 * S, c + r0 * S, c + r0 * S], fill=0)
    return np.array(m.resize((d, d), Image.LANCZOS))


def noise(W, H, cell, seed):
    r = np.random.default_rng(seed)
    out = np.zeros((H, W), np.float32)
    for k, q in ((0.6, 1), (0.4, 0.4)):
        c = max(1, cell * q)
        out += k * cv2.resize(r.random((math.ceil(H / c) + 2, math.ceil(W / c) + 2)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    a, b = out.min(), out.max()
    return (out - a) / (b - a)


def split(s): return [x.strip() for x in unicodedata.normalize("NFC", s).split("|") if x.strip()]


def hexof(c): return "#%02X%02X%02X" % tuple(int(clamp(round(v), 0, 255)) for v in c)


def blend(a, b, k): return hexof([x + (y - x) * k for x, y in zip(rgb(a), rgb(b))])


def keys(t, ks):
    """Nội suy đơn điệu qua các mốc (giây, giá trị): không vọt quá mốc."""
    if t <= ks[0][0]: return ks[0][1]
    if t >= ks[-1][0]: return ks[-1][1]
    x, y = [k[0] for k in ks], [k[1] for k in ks]
    d = [(y[i + 1] - y[i]) / (x[i + 1] - x[i]) for i in range(len(x) - 1)]
    m = [d[0]] + [0 if a * b <= 0 else 2 * a * b / (a + b) for a, b in zip(d, d[1:])] + [d[-1]]
    i = next(i for i in range(len(d)) if t <= x[i + 1])
    h = x[i + 1] - x[i]
    u = (t - x[i]) / h
    return ((2 * u ** 3 - 3 * u * u + 1) * y[i] + (u ** 3 - 2 * u * u + u) * h * m[i]
            + (3 * u * u - 2 * u ** 3) * y[i + 1] + (u ** 3 - u * u) * h * m[i + 1])


def put(out, im, cx, cy, s=1.0, k=1.0, rot=0.0, sy=None):
    """Đặt ảnh theo tâm, phóng s lần, mờ k, chính xác dưới điểm ảnh; chỉ tính trong khung bao."""
    if k <= 0.003 or s <= 0.002: return out
    H, W = out.shape[:2]
    h, w = im.shape[:2]
    sy = s if sy is None else sy
    c, n = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    A = np.array([[c * s, -n * sy], [n * s, c * sy]])
    ex = (abs(A[0, 0]) * w + abs(A[0, 1]) * h) / 2 + 2
    ey = (abs(A[1, 0]) * w + abs(A[1, 1]) * h) / 2 + 2
    x0, y0, x1, y1 = max(0, math.floor(cx - ex)), max(0, math.floor(cy - ey)), min(W, math.ceil(cx + ex)), min(H, math.ceil(cy + ey))
    if x0 >= x1 or y0 >= y1: return out
    if s < 0.6:  # thu nhỏ nhiều: giảm cỡ trước cho khỏi răng cưa
        q = max(s, 0.02)
        im = cv2.resize(im, (max(1, round(w * q)), max(1, round(h * q))), interpolation=cv2.INTER_AREA)
        A = A @ np.diag([w / im.shape[1], h / im.shape[0]])
        h, w = im.shape[:2]
    t = np.array([cx - x0, cy - y0]) - 0.5 - A @ np.array([(w - 1) / 2, (h - 1) / 2])
    M = np.hstack([A, t[:, None]]).astype(np.float32)
    lay = cv2.warpAffine(im, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    out[y0:y1, x0:x1] = over(out[y0:y1, x0:x1], fade(lay, k) if k < 1 else lay)
    return out


def grab(p):
    """Đọc ảnh, giữ nền trong suốt nếu có; ảnh kín nền vẫn nhận."""
    im = Image.open(p)
    if "A" in im.getbands() or "transparency" in im.info: return load(p, keep=True)
    g = load(p)
    g[..., 3] = 255
    return g


def pad(im, n): return cv2.copyMakeBorder(im, n, n, n, n, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))


def text(s, font, px, color, width=None, track=0.0):
    """Một dòng chữ cắt sát ngang, giữ nguyên chiều cao dòng (để các dòng thẳng nhau). width: thu cho vừa."""
    px = max(8, px)
    f = ImageFont.truetype(font, round(px))
    if width and f.getlength(s) * (1 + track) > width:
        f = ImageFont.truetype(font, max(7, int(px * width / (f.getlength(s) * (1 + track)))))
    z = f.size
    adv = [f.getlength(c) + track * z for c in s] if track else None
    w = sum(adv) if track else f.getlength(s)
    im = Image.new("RGBA", (math.ceil(w) + 8, math.ceil(z * 1.5)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if track:
        x = 4
        for c, a in zip(s, adv): d.text((x, z * 1.08), c, font=f, fill=color, anchor="ls"); x += a
    else: d.text((4, z * 1.08), s, font=f, fill=color, anchor="ls")
    return from_pil(im)


def rbox(w, h, r, color, line=None, lw=0):
    S = 3
    im = Image.new("RGBA", (round(w) * S, round(h) * S), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle([0, 0, round(w) * S - 1, round(h) * S - 1], r * S, fill=color, outline=line, width=round(lw * S))
    return from_pil(im.resize((round(w), round(h)), Image.LANCZOS))


def shadow(im, blur, dx, dy, k):
    """Thêm bóng mềm phía sau."""
    n = round(blur * 2.5 + max(abs(dx), abs(dy)))
    im = pad(im, n)
    a = cv2.GaussianBlur(np.roll(im[..., 3], (round(dy), round(dx)), (0, 1)), (0, 0), max(0.4, blur))
    sh = np.zeros_like(im)
    sh[..., 3] = (a * k).astype(np.uint8)
    return over(sh, im)


def center(base, im, dx=0.0, dy=0.0, k=1.0): return put(base, im, base.shape[1] / 2 + dx, base.shape[0] / 2 + dy, 1, k)


class Star:
    def __init__(self, a, W, H):
        self.a, self.W, self.H, self.c = a, W, H, {}
        self.tall = W / H < 1.3
        self.U = W * 0.98 if self.tall else min(H, W / 1.7778)      # bề cao sân khấu 16:9; khung dọc phóng to, cụm giữa giữ, cụm lề xếp lại
        self.L = W * 0.05 if self.tall else self.X(0.045)
        self.R = W - self.L
        self.gold, self.cy = a.gold, a.cyan
        ph = [load(p.strip()) for p in a.photos.split(",") if p.strip()]
        self.photos = [self.grade(ph[i % len(ph)]) for i in range(3)]
        self.raw = ph
        self.discs = self.make_discs()
        self.stats = [parts(x, 6) for x in split(a.stats)]
        self.d = GAP / FLOW * (len(self.stats) - 6)                 # số thẻ khác 6 thì đoạn thẻ dài ngắn theo
        self.cuts = [(8.0, 12.6), (33.6, 37.4), (42.4, 45.0)] if a.short else []
        if self.d < 0: self.cuts.append((24.89 + self.d, 24.89))
        self.cuts.sort()
        r = np.random.default_rng(5)
        n = 900
        self.fl = dict(th=r.uniform(0, 2 * math.pi, n), b=1.25 + 0.7 * r.random(n), v=r.uniform(0.04, 1.35, n), z=r.random(n) ** 3, k=r.integers(0, 4, n), rot=r.uniform(-120, 120, n), kk=r.uniform(0.35, 1, n), x=r.random(n), y=r.random(n))
        self.logo_parts()
        self.noise = noise(W, H, self.U * 0.05, 8)
        self.haze = noise(W, H, self.U * 0.3, 9)
        g = np.random.default_rng(3).random((H, W)).astype(np.float32)
        lum = cv2.resize(self.photos[0][..., :3].max(2), (W, H)).astype(np.float32) / 255
        self.thr = np.clip(lum * 0.78 + noise(W, H, self.U * 0.09, 4) * 0.2 + cv2.GaussianBlur(g, (0, 0), 0.8) * 0.12, 0, 1)

    # ---- toạ độ và chữ ----
    def X(self, x): return self.W / 2 + (x - 0.5) * 1.7778 * self.U
    def Y(self, y, a=None):
        """y theo khung gốc; a là hàng neo: khung dọc kéo giãn các neo, giữ khoảng trong cụm."""
        a = y if a is None else a
        return self.H * (0.5 + (a - 0.5) * 0.9) + (y - a) * self.U if self.tall else self.H / 2 + (y - 0.5) * self.U

    def memo(self, key, fn):
        if key not in self.c: self.c[key] = fn()
        return self.c[key]

    def t(self, s, font, z, color, width=None, track=0.0):
        return self.memo(("t", s, font, z, color, width, track), lambda: text(s, font, z * self.U, color, width, track))

    def g(self, s, font, z, width=None, k=1.15, wide=0.45):
        """Chữ vàng có quầng."""
        return self.memo(("g", s, font, z, width, k), lambda: lit(text(s, font, z * self.U, self.gold, width), self.gold, 0.011 * self.U, k * 0.62, wide))

    def sh(self, s, font, z, color="#FFFFFF", width=None, track=0.0):
        return self.memo(("sh", s, font, z, color, width, track), lambda: shadow(text(s, font, z * self.U, color, width, track), 0.006 * self.U, 0, 0.003 * self.U, 0.8))

    def left(self, out, im, x, cy, k=1.0, edge=0): return put(out, im, x + im.shape[1] / 2 - edge, cy, 1, k)

    # ---- tư liệu ----
    def grade(self, p):
        """Ảnh nền: lấp khung, tối và ngả ấm, dưới chân đậm hơn cho chữ nổi."""
        W, H = round(self.W * 1.08), round(self.H * 1.08)
        im = cover(p, W, H, self.a.focus).astype(np.float32)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        q = (yy / H)
        k = (1 - 0.62 * np.clip((q - 0.5) / 0.45, 0, 1)) * (1 - 0.28 * np.clip(np.hypot(xx / W - 0.5, q - 0.45) / 0.65, 0, 1) ** 2)
        c = 255 * (im[..., :3] / 255) ** 1.5
        c *= clamp(56 / max(8.0, float(c.mean())), 0.42, 1.15)      # ảnh sáng cũng về cùng độ tối
        im[..., :3] = np.clip(c * k[..., None], 0, 255)
        im[..., 3] = 255
        return im.astype(np.uint8)

    def make_discs(self):
        """Bảy đĩa: ảnh bìa cắt tròn, rãnh mảnh, lỗ giữa ánh bạc."""
        a, D = self.a, round(0.131 * 1.7778 * self.U)
        self.D = D
        cov = [load(p.strip()) for p in a.covers.split(",") if p.strip()] if a.covers else []
        songs = split(a.songs) if a.songs else []
        pal = [("#D92C4A", "#3A0D1E"), ("#1657C9", "#071230"), ("#F2F2F4", "#1B2330"), ("#C2255C", "#2A1B6E"), ("#2F6B3A", "#0B1A10"), ("#F2B21B", "#8A4B05"), ("#2C7BD1", "#0A1838")]
        out = []
        yy, xx = np.mgrid[0:D, 0:D].astype(np.float32)
        r = np.hypot(xx - D / 2 + 0.5, yy - D / 2 + 0.5) / (D / 2)
        ang = np.arctan2(yy - D / 2, xx - D / 2)
        for i in range(7):
            j = (i - 3) % 7
            if cov: im = cover(cov[j % len(cov)], D, D).astype(np.float32)
            else:
                c0, c1 = pal[i]
                q = np.clip((xx * 0.4 + yy) / D / 1.4 + 0.16 * np.sin(ang * 3 + r * 5 + i), 0, 1)[..., None]
                im = np.dstack([np.float32(rgb(c0)) * (1 - q) + np.float32(rgb(c1)) * q, np.full((D, D), 255, np.float32)])
                if songs:
                    s = songs[j % len(songs)].upper()
                    im = put(im.astype(np.uint8), shadow(text(s, BLACK, D * 0.17, "#FFFFFF" if i != 2 else "#111111", D * 0.76), D * 0.02, 0, 2, 0.5), D / 2, D * 0.77).astype(np.float32)
            im[..., :3] *= (0.93 + 0.07 * np.sin(r * 95))[..., None]
            sheen = np.clip(np.cos(ang * 2 - 0.9), 0, 1) ** 8 * 26
            im[..., :3] = np.clip(im[..., :3] + sheen[..., None], 0, 255)
            hub = np.clip((0.2 - r) * D / 3, 0, 1)[..., None]
            tone = (150 + 95 * np.cos(ang * 2 + 0.6))[..., None] * np.ones(3)
            im[..., :3] = im[..., :3] * (1 - hub * 0.86) + tone * hub * 0.86
            hole = np.clip((0.055 - r) * D / 3, 0, 1)[..., None]
            im[..., :3] = im[..., :3] * (1 - hole) + 16 * hole
            rim = np.clip(1 - np.abs(r - 0.975) * D / 4, 0, 1)[..., None]
            im[..., :3] = im[..., :3] * (1 - rim * 0.55) + 215 * rim * 0.55
            m = np.clip((1 - r) * D / 2, 0, 1)
            im[..., 3] = 255
            out.append((im * m[..., None]).astype(np.uint8))
        return out

    # ---- logo ----
    def logo_parts(self):
        """Từng mảnh logo trên lớp vuông cạnh U: đĩa hồng, chữ tắt xanh, dải chữ, quả cầu, nốt nhạc, cung rãnh."""
        a, U, S = self.a, self.U, 2
        n = round(U * 1.04)

        def lay(fn):
            im = Image.new("RGBA", (n * S, n * S), (0, 0, 0, 0))
            fn(ImageDraw.Draw(im), im, lambda v: n * S / 2 + v * U * S)
            return from_pil(im.resize((n, n), Image.LANCZOS))

        def record(d, im, P):
            d.ellipse([P(-0.215), P(-0.215), P(0.215), P(0.215)], fill="#E8907C")
            for r in (0.195, 0.17, 0.145, 0.12): d.ellipse([P(-r), P(-r), P(r), P(r)], outline="#CE7464", width=round(0.0022 * U * S))
            d.ellipse([P(-0.082), P(-0.082), P(0.082), P(0.082)], fill="#FFFFFF")
            d.ellipse([P(-0.016), P(-0.016), P(0.016), P(0.016)], fill="#1E8FA8")

        w1, w2, w3 = (split(a.badge) + ["", "", ""])[:3]

        def big(d, im, P):
            z = 0.42
            f = ImageFont.truetype(BLACK, round(z * U * S))
            while f.getlength(w1) > 0.58 * U * S: f = ImageFont.truetype(BLACK, round(f.size * 0.94))
            d.text((P(0), P(-0.135)), w1, font=f, fill=self.cy, anchor="mm")
            for r, x0, x1 in ((0.315, 146, 206), (0.29, 140, 190), (0.315, -26, 34), (0.29, -10, 40)):      # hai vai cong ôm quanh
                d.arc([P(-r), P(-r), P(r), P(r)], x0, x1, fill=self.cy, width=round(0.017 * U * S))

        def band(d, im, P):
            if w2:
                f = ImageFont.truetype(BLACK, round(0.1 * U * S))
                while f.getlength(w2) > 0.5 * U * S: f = ImageFont.truetype(BLACK, round(f.size * 0.94))
                hw = max(0.24, f.getlength(w2) / U / S / 2 + 0.05)
                d.polygon([(P(-hw), P(0.075)), (P(0), P(0.06)), (P(hw), P(0.075)), (P(hw + 0.03), P(0.13)), (P(hw), P(0.2)), (P(0), P(0.185)), (P(-hw), P(0.2)), (P(-hw - 0.03), P(0.13))], fill=self.cy)
                d.text((P(0), P(0.128)), w2, font=f, fill="#F4FBFC", anchor="mm")
            if w3:
                f = ImageFont.truetype(BLACK, round(0.092 * U * S))
                while f.getlength(w3) > 0.36 * U * S: f = ImageFont.truetype(BLACK, round(f.size * 0.94))
                d.text((P(0), P(0.262)), w3, font=f, fill=self.cy, anchor="mm")

        def grooves(d, im, P):
            for i in range(6):
                r = 0.33 + 0.021 * i
                d.arc([P(-r), P(-r), P(r), P(r)], 240, 300, fill="#C9CFDA", width=round(0.0024 * U * S))
                d.arc([P(-r), P(-r), P(r), P(r)], 160, 198, fill="#9AA2B0", width=round(0.0018 * U * S))

        if a.logo:
            q = grab(a.logo)
            k = 0.62 * U / max(q.shape[:2])
            q = cv2.resize(q, (max(1, round(q.shape[1] * k)), max(1, round(q.shape[0] * k))), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
            self.core, self.big, self.band = put(blank(n, n), q, n / 2, n / 2), blank(n, n), blank(n, n)
        else: self.core, self.big, self.band = lay(record), lay(big), lay(band)
        self.groove = lay(grooves)
        z = round(0.115 * U) * 2
        im = Image.new("RGBA", (z, z), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.ellipse([2, 2, z - 3, z - 3], fill="#EFE63A")
        for q in (-48, 0, 48):                                       # ba cánh lá chụm gốc
            o = [(z * (0.5 + 0.46 * u * math.cos(math.radians(q - 45)) - f * 0.13 * math.sin(math.pi * u) * math.sin(math.radians(q - 45))), z * (0.5 + 0.46 * u * math.sin(math.radians(q - 45)) + f * 0.13 * math.sin(math.pi * u) * math.cos(math.radians(q - 45))))
                 for f, us in ((1, np.linspace(-0.75, 1, 24)), (-1, np.linspace(1, -0.75, 24))) for u in us]
            d.line(o, fill="#17170A", width=max(2, z // 30), joint="curve")
        self.ball = from_pil(im.resize((z // 2, z // 2), Image.LANCZOS))
        im = Image.new("RGBA", (z, round(z * 1.7)), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.ellipse([z * 0.42, z * 1.05, z * 0.9, z * 1.6], fill="#D9B3E0")
        d.line([(z * 0.5, z * 1.3), (z * 0.2, z * 0.42), (z * 0.72, z * 0.18)], fill="#D9A6A6", width=max(2, z // 26))
        self.note = from_pil(im.resize((z // 2, round(z * 0.85)), Image.LANCZOS))
        flat = put(blank(n, n), self.big, n / 2, n / 2)
        for q in (self.core, self.band): flat = over(flat, q)
        if not a.logo: flat = over(over(over(self.big, self.core), self.veil()), self.band)
        self.flat = flat
        # hoa tuyết trắng để nhuộm màu
        self.flakes = []
        for kind in range(4):
            z = 96
            im = Image.new("L", (z, z), 0)
            d = ImageDraw.Draw(im)
            if kind == 0: d.ellipse([38, 38, 58, 58], fill=255)
            else:
                for i in range(6):
                    q = math.radians(60 * i)
                    p = lambda r, o=0.0: (z / 2 + r * math.cos(q + o), z / 2 + r * math.sin(q + o))
                    d.line([p(0), p(36)], fill=255, width=11 if kind == 1 else 6)
                    for r in ((26,) if kind == 1 else (18, 28)):
                        d.line([p(r), p(r + 11, 0.32)], fill=255, width=6)
                        d.line([p(r), p(r + 11, -0.32)], fill=255, width=6)
            m = np.array(im).astype(np.float32)
            self.flakes.append(np.clip(m + cv2.GaussianBlur(m, (0, 0), 8) * 1.2, 0, 255))

    def veil(self):
        """Phần chữ tắt nằm trên đĩa hồng, chừa nhãn trắng giữa."""
        n = self.core.shape[0]
        yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
        q = np.hypot(xx - n / 2, yy - n / 2) / self.U
        m = self.big[..., 3].astype(np.float32) / 255 * np.clip((0.215 - q) * self.U, 0, 1) * np.clip((q - 0.082) * self.U, 0, 1) * 0.72
        return np.dstack([m * v for v in (*rgb(blend(self.cy, "#FFC4DC", 0.85)), 255)]).astype(np.uint8)

    def flake(self, kind, z, color):
        z = max(3, round(z / 2) * 2)
        def mk():
            m = cv2.resize(self.flakes[kind], (z, z), interpolation=cv2.INTER_AREA) / 255
            c = np.float32(rgb(color))
            return np.dstack([np.clip(m[..., None] * c + (m[..., None] ** 4) * 60, 0, 255), m * 0]).astype(np.uint8)
        return self.memo(("fl", kind, z, color), mk)

    # ---- cảnh 1: logo trên mặt nước ----
    def intro(self, t):
        W, H, U = self.W, self.H, self.U
        out = blank(W, H, "#020303")
        cx, cy = W / 2, H / 2
        P = lambda x, y: (cx + (x - 0.5) * 1.7778 * U, cy + (y - 0.5) * U)
        heat = blend(blend("#F4D93A", "#36E6B4", seg(t, 1.62, 1.82)), "#32B0F5", seg(t, 1.82, 2.05))
        q = seg(t, 2.55, 3.0)                                       # nền đĩa than xanh thẫm
        if q:
            d = round(0.94 * U)
            put(out, self.memo("dia", lambda: self.under(d)), cx, cy, 1, q * 0.9)
        s = keys(t, [(0.62, 0.35), (0.8, 0.52), (0.95, 0.72), (1.1, 0.93), (1.25, 1.0)])
        k = seg(t, 0.66, 1.0) ** 1.5
        spin = keys(t, [(0.66, -200), (1.0, -120), (1.15, -84), (1.25, -44), (1.35, -12), (1.42, 0)])
        put(out, self.groove, cx, cy, mix(0.8, 1, s), k, spin)
        lk = seg(t, 1.3, 1.5)
        if lk:                                                       # chữ tắt lộ ra trong vòng lửa rồi nguội dần
            m = self.memo("bm", lambda: self.big[..., 3:4].astype(np.float32) / 255)
            c = np.dstack([m * v for v in (*rgb(blend(heat, self.cy, seg(t, 1.9, 2.2))), 255)]).astype(np.uint8)
            put(out, c, cx, cy, 1, lk * mix(0.62, 1, seg(t, 1.7, 2.0)))
        put(out, self.core, cx, cy, s, k)
        if 1.12 < t < 2.0: self.fire(out, t, cx, cy, heat)
        if lk and not self.a.logo:                                   # chữ tắt trong veo đè lên đĩa hồng
            put(out, self.memo("veil", lambda: self.veil()), cx, cy, 1, lk)
            if t < 2.0: put(out, np.dstack([m * v for v in (*rgb(heat), 255)]).astype(np.uint8), cx, cy, 1, 0.5 * lk * (1 - seg(t, 1.8, 2.0)))
        put(out, self.band, cx, cy, mix(0.92, 1, e_out(seg(t, 1.72, 2.0))), seg(t, 1.72, 1.98))
        if 1.28 < t < 2.8: self.snow(out, t, cx, cy, heat)
        self.balls(out, t, P, U)
        lev = keys(t, [(0.3, 0.38), (0.8, 0.45), (0.95, 0.47), (1.1, 0.5), (1.25, 0.525), (1.4, 0.55), (1.55, 0.57), (1.8, 0.65), (2.1, 0.7), (2.45, 0.735), (2.8, 0.8), (3.3, 0.885), (3.6, 0.95), (3.85, 1.03)])
        self.water(out, t, round(cy + (lev - 0.5) * mix(U, max(U, H), seg(t, 2.6, 3.85))))
        return out

    def under(self, d):
        yy, xx = np.mgrid[0:d, 0:d].astype(np.float32)
        r = np.hypot(xx - d / 2, yy - d / 2) / (d / 2)
        k = np.clip((1 - r) * d / 3, 0, 1) * (0.75 + 0.25 * np.sin(r * 160) * (r > 0.5))
        c = np.float32([5, 16, 30])
        return np.dstack([k[..., None] * c, np.clip((1 - r) * d / 3, 0, 1) * 255]).astype(np.uint8)

    def balls(self, out, t, P, U):
        def drop(pts, k=1.0):
            """Quả cầu vàng bay theo các mốc (giây, x, y), nhoè theo vận tốc."""
            if not pts[0][0] - 0.02 <= t: return
            x, y = keys(t, [(p[0], p[1]) for p in pts]), keys(t, [(p[0], p[2]) for p in pts])
            x1, y1 = keys(t + 0.02, [(p[0], p[1]) for p in pts]), keys(t + 0.02, [(p[0], p[2]) for p in pts])
            (a, b), (c, d) = P(x, y), P(x1, y1)
            put(out, smear(self.ball, (c - a) * (1.6 if t < 1.0 else 0.5), (d - b) * (1.6 if t < 1.0 else 0.5)), a, b, 1, k)
        for f in (1, -1):
            m = lambda x: 0.5 + f * (x - 0.5)
            drop([(0.2, m(0.215), -0.12), (0.4, m(0.235), 0.0), (0.66, m(0.36), 0.03), (0.8, m(0.41), 0.125), (0.95, m(0.455), 0.235), (1.1, m(0.488), 0.35), (1.25, 0.5, 0.42), (1.42, 0.5, 0.47)], 1 - seg(t, 1.2, 1.44))
            drop([(0.62, m(0.2), -0.1), (0.8, m(0.255), 0.0), (0.95, m(0.38), 0.09), (1.1, m(0.47), 0.26), (1.25, 0.5, 0.38), (1.42, 0.5, 0.45)], 1 - seg(t, 1.2, 1.44))
        drop([(1.14, 0.33, 0.68), (1.2, 0.305, 0.6), (1.25, 0.298, 0.515), (1.3, 0.293, 0.42), (1.35, 0.298, 0.36), (1.4, 0.308, 0.31), (1.5, 0.315, 0.285)], seg(t, 1.15, 1.22))
        drop([(0.94, 0.45, 0.2), (1.05, 0.52, 0.17), (1.15, 0.615, 0.225), (1.2, 0.69, 0.37), (1.25, 0.706, 0.45), (1.3, 0.704, 0.54), (1.5, 0.695, 0.64), (2.0, 0.685, 0.71)], seg(t, 0.95, 1.08))
        sw = 3 * math.sin(self.r * 2.2)
        def note(pts, rot, k):
            a, b = P(keys(t, [(q[0], q[1]) for q in pts]), keys(t, [(q[0], q[2]) for q in pts]))
            put(out, self.note, a, b, 1, k, rot + sw)
        note([(1.0, 0.44, 0.2), (1.15, 0.488, 0.185), (1.2, 0.565, 0.21), (1.25, 0.605, 0.25), (1.3, 0.645, 0.32), (1.35, 0.658, 0.37), (1.42, 0.668, 0.43)], keys(t, [(1.0, -80), (1.2, -50), (1.4, 0)]), seg(t, 0.98, 1.12))
        note([(1.0, 0.55, 0.78), (1.2, 0.4, 0.75), (1.42, 0.3, 0.6)], -24, seg(t, 1.1, 1.3))

    def fire(self, out, t, cx, cy, heat):
        """Vòng lửa: đốm sáng bật ở mép phải, chạy vòng quanh logo; lõi vàng mảnh, quầng cam rộng, bụi sao bám mép trong."""
        U, S = self.U, 0.5
        z = round(1.3 * U * S)
        core, halo = np.zeros((z, z), np.float32), np.zeros((z, z), np.float32)
        up, dn = 200 * e_io(seg(t, 1.16, 1.37)), 160 * e_io(seg(t, 1.18, 1.4))
        k = seg(t, 1.15, 1.22) * (1 - seg(t, 1.62, 1.98))
        R0 = 0.256 * U * S
        th = np.radians(np.linspace(-up - 2, dn + 2, 140))
        for j in range(4):
            w = 1 + 0.012 * j + 0.02 * np.sin(th * (3 + j) + t * (7 + 2 * j) + j * 1.7) * (0.35 + 0.65 * seg(t, 1.35, 1.7)) + 0.006 * np.sin(th * 23 - t * 31 + j)
            q = np.round(np.stack([z / 2 + R0 * w * np.cos(th), z / 2 + R0 * w * np.sin(th)], 1) * 8).astype(np.int32)
            cv2.polylines(core, [q], False, 1.0 - 0.18 * j, max(1, round((0.005 - 0.001 * j) * U * S)), cv2.LINE_AA, 3)
        for a in (th[0], th[-1]):                                    # hai đầu chạy cháy sáng hơn
            if up < 185: cv2.circle(halo, (round(z / 2 + R0 * math.cos(a)), round(z / 2 + R0 * math.sin(a))), max(2, round(0.028 * U * S)), 1.0, -1, cv2.LINE_AA)
        f = self.fl
        m = f["th"] - math.pi
        on = np.where((m > -math.radians(up)) & (m < math.radians(dn)))[0]
        for i in on[(on % 5 == 0) | ((np.cos(m[on]) > 0.2) & (np.sin(m[on]) < 0.1) & (on % 2 == 0))]:
            r = R0 * (0.86 + 0.17 * f["x"][i])
            cv2.circle(core, (round(z / 2 + r * math.cos(m[i])), round(z / 2 + r * math.sin(m[i]))), max(1, round((0.0016 + 0.005 * f["z"][i]) * U * S)), 0.45 + 0.55 * abs(math.sin(t * 13 + i)), -1, cv2.LINE_AA)
        a = cv2.GaussianBlur(core, (0, 0), max(0.6, 0.0035 * U * S)) * 1.1
        b = cv2.GaussianBlur(core + halo * 0.7, (0, 0), 0.014 * U * S) * 0.8
        c = cv2.GaussianBlur(core + halo, (0, 0), 0.055 * U * S) * 3.2
        up_ = lambda v: cv2.resize(v, (round(z / S), round(z / S)), interpolation=cv2.INTER_LINEAR)[..., None]
        warm = np.float32(rgb(blend("#FF8A10", heat, seg(t, 1.62, 1.8))))
        hot = np.float32(rgb(blend("#FFE63C", heat, seg(t, 1.62, 1.8))))
        g = (up_(np.clip(core * 0.55 + a, 0, 1.2)) * hot + up_(np.clip(b, 0, 0.6)) * (hot * 0.45 + warm * 0.55) + up_(np.clip(c, 0, 0.62)) * warm) * k
        add(out, np.dstack([np.clip(g, 0, 255), g[..., :1] * 0]).astype(np.uint8), cx, cy)

    def snow(self, out, t, cx, cy, heat):
        f, U, W, H = self.fl, self.U, self.W, self.H
        age = t - f["b"]
        early = 1 - seg(t, 1.6, 1.85)
        for i in np.where(age > 0)[0]:
            p = 1 - math.exp(-age[i] * 2.4)
            r = 0.25 + f["v"][i] * p * 1.05
            th = f["th"][i] + 0.35 * age[i]
            if early > 0 and (math.cos(th) < -0.35 or math.sin(th) > 0.35) and f["y"][i] < early: continue    # lúc đầu hạt bắn lên và sang phải
            x, y = cx + r * 1.15 * U * math.cos(th), cy + r * U * math.sin(th) - 0.05 * U * age[i]
            if not (-20 < x < W + 20 and -20 < y < H + 20): continue
            z = (0.013 + 0.085 * f["z"][i]) * U
            k = f["kk"][i] * seg(age[i], 0, 0.1) * (1 - seg(t, 2.4 + 0.25 * f["x"][i], 2.6 + 0.2 * f["x"][i]))
            add(out, self.flake(int(f["k"][i]) if z > 0.022 * U and (t > 1.7 or i % 3 == 0) else 0, z, heat), x, y, 1, min(1, k * 1.25) * (0.75 + 0.25 * math.sin(self.r * 9 + i)))

    def water(self, out, t, lev):
        """Dưới mực nước là bóng lộn ngược, gợn ngang, đứt khúc gần mặt nước."""
        W, H = self.W, self.H
        if lev >= H - 2: return
        y = np.arange(lev, H, dtype=np.float32)
        d = (y - lev) / self.U
        n0 = self.memo("wav", lambda: self.waves())
        q = n0.shape[0]
        rows = np.arange(len(y))
        a, b = n0[(rows + round(t * 0.32 * self.U)) % q], n0[(rows * 2 // 3 + q // 2 - round(t * 0.2 * self.U)) % q][:, ::-1]
        n1 = (a + b) * (0.35 + 0.65 * np.clip(d * 9, 0, 1))[:, None]
        amp = self.U * (0.006 + 0.022 * np.clip(d * 1.6, 0, 1))[:, None]
        mx = np.arange(W, dtype=np.float32)[None, :] + n1 * amp * 0.7
        my = np.clip((2 * lev - y)[:, None] + n1 * amp * 1.1, 0, lev - 1)
        my[(2 * lev - y) < 0] = -9
        ref = cv2.remap(out, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 255))
        k = np.clip((1.02 - 0.42 * d)[:, None] * (0.93 + 0.13 * n1), 0, 1.1)[..., None]
        ref[..., :3] = np.clip(ref[..., :3] * k + np.float32([0, 1.5, 2.5]), 0, 255).astype(np.uint8)
        out[lev:H] = ref

    def waves(self):
        """Nhiễu gợn dẹt ngang: vệt dài, mỏng, xếp hai cỡ. Giá trị quanh 0."""
        W, U = self.W, self.U
        q = max(self.H, round(U))
        r = np.random.default_rng(11)
        o = np.zeros((q, W), np.float32)
        for k, cx, cy in ((0.5, 0.3, 0.012), (0.5, 0.11, 0.005)):
            n = r.normal(size=(math.ceil(q / (cy * U)) + 2, math.ceil(W / (cx * U)) + 2)).astype(np.float32)
            o += k * cv2.resize(n, (W, q), interpolation=cv2.INTER_CUBIC)
        return o * 0.7

    # ---- cảnh 2: tên phát sáng ----
    def title_im(self):
        def mk():
            a, U = self.a, self.U
            W, H = round(min(self.W, 1.7778 * U)), round(0.56 * U)
            o = blank(W, H)
            cx, wmax = W / 2, W * 0.9
            z = round(0.066 * U)
            ic = Image.new("RGBA", (z * 4, z * 4), (0, 0, 0, 0))
            d = ImageDraw.Draw(ic)
            d.rounded_rectangle([4, 4, z * 4 - 5, z * 4 - 5], z * 0.75, fill="#FFFFFF")
            d.rectangle([4, z * 1.15, z * 4, z * 1.4], fill=(0, 0, 0, 0))
            for x in (1.0, 2.2): d.line([(z * x, 0), (z * (x + 0.75), z * 1.25)], fill=(0, 0, 0, 0), width=round(z * 0.25))
            d.polygon([(z * 1.55, z * 1.95), (z * 1.55, z * 3.25), (z * 2.7, z * 2.6)], fill=(0, 0, 0, 0))
            ic = lit(from_pil(ic.resize((z, z), Image.LANCZOS)), "#FFFFFF", 0.018 * U, 0.55, 0.5)
            put(o, ic, cx, 0.09 * U)
            put(o, self.g(a.label, SEMI, 0.05, wmax, 1.25), cx, 0.18 * U)
            put(o, lit(text(a.lead, SERIF, 0.108 * U, "#FFFFFF", wmax), "#FFFFFF", 0.01 * U, 0.35), cx, 0.27 * U)
            f = a.script_font or next((q for q in SCRIPTS if has(q, a.artist)), SERIFI)
            nm = text(a.artist, f, 0.2 * U, self.gold, W * 0.8)
            y, x, h, w = (lambda b: (b[1], b[0], b[3], b[2]))(cv2.boundingRect(nm[..., 3]))
            nm = nm[y:y + h, x:x + w]
            fl = np.zeros((round(0.12 * U), round(W * 0.8)), np.float32)      # vệt sáng ngang sau tên
            yy, xx = np.mgrid[0:fl.shape[0], 0:fl.shape[1]].astype(np.float32)
            g = np.exp(-((yy / fl.shape[0] - 0.5) / 0.1) ** 2) * np.exp(-((xx / fl.shape[1] - 0.5) / 0.26) ** 2)
            put(o, np.dstack([g * v for v in (*[c * 0.42 for c in rgb(self.gold)], 90)]).astype(np.uint8), cx, 0.43 * U, 1, 1, -5)
            return put(o, lit(nm, self.gold, 0.012 * U, 0.75, 0.45), cx, 0.43 * U)
        return self.memo("title", mk)

    def lines(self, s, z, width, font=SERIF):
        """Đoạn văn căn giữa, tự xuống dòng."""
        def mk():
            f = ImageFont.truetype(font, max(9, round(z * self.U)))
            rows, cur = [], ""
            for w in unicodedata.normalize("NFC", s).split():
                if cur and f.getlength(cur + " " + w) > width: rows.append(cur); cur = w
                else: cur = (cur + " " + w).strip()
            rows.append(cur)
            lh = f.size * 1.42
            o = blank(round(width) + 20, round(lh * len(rows) + f.size))
            for i, r in enumerate(rows): put(o, text(r, font, f.size, "#FFFFFF"), o.shape[1] / 2, lh * (i + 0.6) + f.size * 0.1)
            return shadow(o, 0.005 * self.U, 0, 0.002 * self.U, 0.95)
        return self.memo(("ln", s, z, width, font), mk)

    def title(self, out, t):
        U = self.U
        up = 0.55 * e_io(seg(t, 14.3, 15.05)) * (self.H / U if self.tall else 1)
        up += keys(t, [(5.1, 0), (5.3, 0.13), (5.45, 0.18), (5.9, 0.215), (6.3, 0.22)])      # nhường chỗ cho vòng đĩa
        put(out, self.title_im(), self.W / 2, self.Y(0.45, 0.4) - up * U, mix(0.96, 1, e_out(seg(t, 3.9, 4.5))))
        k = seg(t, 5.4, 5.75) * (1 - seg(t, 13.9, 14.3))
        if k and self.a.about:
            im = self.lines(self.a.about, 0.026 if not self.tall else 0.036, 0.9 * U)
            put(out, im, self.W / 2, self.Y(0.925), 1, k)

    def iris(self, t):
        """Lỗ tròn mở từ tâm đĩa ra cảnh tên, viền sáng xanh có hoa tuyết."""
        W, H, U = self.W, self.H, self.U
        far = math.hypot(W, H) / 2 / U
        r = keys(t, [(3.84, 0), (3.95, 0.088), (4.05, 0.205), (4.15, 0.45), (4.3, 0.86 if not self.tall else far * 0.82), (4.45, far * 1.05), (4.6, far * 1.3)]) * U
        inn = blank(W, H, "#000000")
        self.dust(inn, t, 1.6 * (1 - seg(t, 4.5, 5.2)))
        self.title(inn, t)
        yy, xx = self.memo("grid", lambda: np.mgrid[0:H, 0:W].astype(np.float32))
        q = self.memo("rad", lambda: np.hypot(xx - W / 2, yy - H / 2))
        if r < far * U * 1.25:
            w = seg(t, 4.02, 4.3) * 0.2 * U + 0.012 * U
            g = np.exp(-np.clip(r - q, 0, None) / w) * (q < r) * (0.62 + 0.9 * (self.haze - 0.4)) * 1.3 * seg(t, 4.02, 4.2) * (1 - seg(t, 4.38, 4.7))
            inn[..., :3] = np.clip(inn[..., :3] + g[..., None] * np.float32([104, 140, 170]), 0, 255).astype(np.uint8)
            f = self.fl
            for i in range(0, 420, 2):
                th = f["th"][i]
                rr = r * (1 - 0.34 * f["y"][i] ** 1.4) - 0.03 * U
                x, y = W / 2 + rr * math.cos(th), H / 2 + rr * math.sin(th)
                if -30 < x < W + 30 and -30 < y < H + 30: add(inn, self.flake(int(f["k"][i]), (0.01 + 0.11 * f["z"][i]) * U * (0.5 + r / U), "#8FB4E6"), x, y, 1, 0.5 * f["kk"][i] * (1 - seg(t, 4.35, 4.75)) * seg(t, 4.06, 4.2))
        if t > 4.45: return inn
        base = self.intro(t)
        m = np.clip((r - q) / (0.055 * U * seg(t, 3.9, 4.1) + 1), 0, 1)[..., None]
        return (base * (1 - m) + inn * m).astype(np.uint8)

    def dust(self, out, t, k=1.0):
        """Bụi sáng mờ trôi chậm."""
        f, W, H, U = self.fl, self.W, self.H, self.U
        for i in range(0, 60 if k <= 1 else 150):
            x = (f["x"][i] + 0.012 * self.r * (f["kk"][i] - 0.6)) % 1 * W
            y = (f["y"][i] - 0.014 * self.r * f["kk"][i]) % 1 * H
            big = i % 6 == 0 and k <= 1
            add(out, self.flake(0, (0.06 if big else 0.011 + 0.012 * f["z"][i]) * U, "#5A5E6A" if big else "#C8D0E0"), x, y, 1, min(1, k) * f["kk"][i] * (0.28 if big else 0.55) * (0.6 + 0.4 * math.sin(self.r * 1.3 + i)))

    # ---- nền ảnh, đĩa, thanh nghe ----
    def back(self, t):
        W, H = self.W, self.H
        def shot(i, q):
            p = self.photos[i]
            z = q if i % 2 == 0 else 1 - q
            w, h = p.shape[1] * mix(1, 0.93, z), p.shape[0] * mix(1, 0.93, z)
            x, y = (p.shape[1] - w) / 2, (p.shape[0] - h) / 2
            M = np.float32([[W / w, 0, -x * W / w], [0, H / h, -y * H / h]])
            return cv2.warpAffine(p, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        a, b = e_io(seg(t, 14.4, 17.2)), e_io(seg(t, 27.7, 29.5))
        if b >= 1: return shot(2, seg(t, 27.7, 46.2))
        if b > 0: return cv2.addWeighted(shot(1, seg(t, 14.4, 29.5)), 1 - b, shot(2, seg(t, 27.7, 46.2)), b, 0)
        if a >= 1: return shot(1, seg(t, 14.4, 29.5))
        im = shot(0, seg(t, 5, 17.2))
        if a > 0: return cv2.addWeighted(im, 1 - a, shot(1, seg(t, 14.4, 29.5)), a, 0)
        if t < 6.75:                                                 # chỗ sáng hiện trước, rắc hạt ở mép
            c = keys(t, [(5.08, 1.02), (5.2, 0.6), (5.42, 0.5), (5.7, 0.37), (6.2, 0.2), (6.7, -0.05)])
            m = np.clip((self.thr - c) / 0.05, 0, 1)[..., None]
            im = (im * m).astype(np.uint8)
            im[..., 3] = 255
        return im

    def ring(self, out, t):
        """Bảy đĩa trên một cung, xoay chậm quanh tâm từng đĩa."""
        U, W = self.U, self.W
        if t < 5.22: return
        q = e_out(seg(t, 5.24, 5.42))
        yb = self.Y(0.66)
        pts = lambda x: (W / 2 + x * 1.7778 * U, yb + 0.918 * x * x * U)
        xs = np.linspace(-0.62, 0.62, 140)
        xs = xs[np.abs(xs) <= 0.62 * q + 0.01]
        p = np.array([pts(x) for x in xs])
        cv2.polylines(out, [np.round(p * 8).astype(np.int32)], False, (225, 225, 225, 255), max(1, round(0.0024 * U)), cv2.LINE_AA, 3)
        e = keys(t, [(5.33, 0.0), (5.42, 0.06), (5.55, 0.32), (5.7, 0.66), (5.9, 0.88), (6.2, 0.97), (6.6, 1.0)])
        e1 = keys(t - 0.05, [(5.33, 0.0), (5.42, 0.06), (5.55, 0.32), (5.7, 0.66), (5.9, 0.88), (6.2, 0.97), (6.6, 1.0)])
        if t < 5.34: return
        dy = keys(t, [(5.33, 0.42), (5.42, 0.3), (5.55, 0.16), (5.7, 0.05), (5.9, 0.0)])
        for i in (0, 6, 1, 5, 2, 4, 3):
            x0 = (0, 0.165, 0.328, 0.473)[abs(i - 3)] * (1 if i > 3 else -1)
            x, y = pts(x0 * e)
            if x < -self.D or x > W + self.D: continue
            im = turn(self.discs[i], 1, (self.r * 22 + i * 47) % 360)
            v = (x0 * (e - e1)) * 1.7778 * U
            if t < 6.3: im = smear(im, v * 1.2, (0.12 * U if t < 5.6 else 0))
            put(out, im, x, y + dy * U)

    def player(self, out, t):
        p = e_out(seg(t, 14.3, 15.05))
        if p <= 0: return
        U = self.U
        a, b, c = parts(self.a.player, 3)
        def mk():
            w, h = round(min(0.528 * 1.7778 * U, self.W * 0.9)), round(0.09 * U if not self.tall else 0.12 * U)
            x = np.linspace(0, 1, w, dtype=np.float32)
            cols = np.float32([rgb("#D2C400"), rgb("#B98A08"), rgb("#D07A06"), rgb("#FFA216")])
            g = np.stack([np.interp(x, [0, 0.42, 0.72, 1], cols[:, i]) for i in range(3)], 1)
            m = rbox(w, h, 0.012 * U, "#FFFFFF")[..., 3:4].astype(np.float32) / 255
            o = np.dstack([np.repeat(g[None], h, 0) * m, m * 255]).astype(np.uint8)
            k = h / (0.09 * U)
            self.left(o, self.t(a, BLACK, 0.036 * k, "#0A0A0A", w * 0.55), 0.03 * U, h * (0.36 if b else 0.47))
            if b: self.left(o, self.t(b, BOLD, 0.0165 * k * 1.1, "#FFFFFF", w * 0.55), 0.03 * U, h * 0.7)
            bw = 0.232 * U * k
            put(o, rbox(bw, h * 0.72, 0.01 * U, "#0A0705"), w - bw / 2 - 0.018 * U, h / 2)
            z = round(0.026 * U * k) * 4
            tr = Image.new("RGBA", (z, z), (0, 0, 0, 0))
            ImageDraw.Draw(tr).polygon([(z * 0.12, 0), (z * 0.12, z), (z * 0.92, z / 2)], fill="#FF9F1C")
            put(o, from_pil(tr.resize((z // 4, z // 4), Image.LANCZOS)), w - bw - 0.018 * U + 0.036 * U, h / 2)
            self.left(o, self.t(c, BOLD, 0.0235 * k, "#FFFFFF", bw - 0.075 * U), w - bw + 0.045 * U, h / 2)
            return shadow(o, 0.012 * U, 0, 0.006 * U, 0.5)
        put(out, self.memo("bar", mk), self.W / 2, self.Y(0.912) + (1 - p) * 0.2 * U)

    def head(self, small, big, zb=0.066):
        """Cụm tiêu đề góc trái: dòng nhỏ trắng, dòng lớn vàng."""
        def mk():
            U = self.U
            w = self.W * (0.5 if self.tall else 0.31)
            g = self.g(big, BLACK, zb, w)
            s = self.sh(small, BOLD, 0.027, "#FFFFFF", w)
            n = round(0.011 * U * (3 + 5 * 0.45)) + 4
            o = blank(max(g.shape[1], s.shape[1] + n), g.shape[0] + round(0.05 * U))
            put(o, g, g.shape[1] / 2, o.shape[0] - g.shape[0] / 2)
            m = (s.shape[1] - text(small, BOLD, 0.027 * U, "#FFFFFF", w).shape[1]) / 2
            put(o, s, n + s.shape[1] / 2 - m, o.shape[0] - g.shape[0] / 2 - (zb * 0.62 + 0.026) * U)
            return o, n
        return self.memo(("hd", small, big, zb), mk)

    # ---- cảnh 3: con số ----
    def numbers(self, out, t, tc):
        U = self.U
        if not 14.4 < t < 26.2: return
        p, q = e_out(seg(t, 14.45, 15.1)), e_io(seg(t, 25.3, 26.15))
        s, b = parts(self.a.stats_title, 2)
        im, n = self.head(s, b)
        self.left(out, im, self.L - (1 - p) * 0.55 * U, self.Y(0.115) - (1 - p) * 0.12 * U - q * 0.3 * U, 1, n)
        v, w = parts(self.a.total, 2)
        room = self.W * (0.36 if self.tall else 0.4)
        for tx, y in ((self.g(v, BLACK, 0.056, room), 0.09), (self.sh(w, BOLD, 0.027, "#FFFFFF", room), 0.155)):
            m = 0.058 * U if y < 0.1 else 0.015 * U
            put(out, tx, self.R + m - tx.shape[1] / 2 + (1 - p) * 0.35 * U, self.Y(y, 0.115) - (1 - p) * 0.1 * U - q * 0.3 * U)
        x0 = 0.155 - (tc - 17.6) * FLOW
        base = out.copy() if tc > 14.7 else out
        for i, c in enumerate(self.stats):
            x = self.X(x0 + i * GAP + CARD / 2)
            w = CARD * 1.7778 * U
            if tc < 14.7 or x + w / 2 < 0 or x - w / 2 > self.W: continue
            self.glass(out, base, x - w / 2, self.Y(0.355) - 0.135 * U, w, 0.27 * U)
            put(out, self.card(i, c, round(w), round(0.27 * U)), x, self.Y(0.355))

    def glass(self, out, base, x, y, w, h, k=1.0):
        """Tấm kính: nền nhoè, phủ xám, viền trắng mảnh."""
        x, y, w, h = round(x), round(y), round(w), round(h)
        if h < 6 or w < 6 or k <= 0: return
        def mk():
            r = min(0.022 * self.U, h / 2)
            m = rbox(w, h, r, "#FFFFFF")[..., 3].astype(np.float32) / 255
            ln = rbox(w, h, r, (0, 0, 0, 0), "#FFFFFF", max(1, 0.0018 * self.U))[..., 3].astype(np.float32) / 255
            return m[..., None], ln[..., None]
        m, ln = self.memo(("gl", w, h), mk) if h > 0.19 * self.U else mk()
        X0, Y0, X1, Y1 = max(0, x), max(0, y), min(self.W, x + w), min(self.H, y + h)
        if X0 >= X1 or Y0 >= Y1: return
        a = base[Y0:Y1, X0:X1]
        sm = cv2.resize(a, (max(1, a.shape[1] // 6), max(1, a.shape[0] // 6)), interpolation=cv2.INTER_AREA)
        bl = cv2.resize(cv2.GaussianBlur(sm, (0, 0), 1.6), (a.shape[1], a.shape[0]), interpolation=cv2.INTER_LINEAR).astype(np.float32)
        m, ln = m[Y0 - y:Y1 - y, X0 - x:X1 - x] * k, ln[Y0 - y:Y1 - y, X0 - x:X1 - x] * k
        c = bl * 0.8 + np.float32([44, 45, 50, 60])
        o = out[Y0:Y1, X0:X1].astype(np.float32)
        o = o * (1 - m) + c * m
        o = o * (1 - ln * 0.5) + 205 * ln * 0.5
        o[..., 3] = 255
        out[Y0:Y1, X0:X1] = np.clip(o, 0, 255).astype(np.uint8)

    def card(self, i, c, w, h):
        def mk():
            U = self.U
            name, num, lab, note, act, col = c
            col = col if col.startswith("#") else ("#E3262E", "#1DB954", "#8B3FE0", "#E0B400", "#13B8A6", "#1877F2")[i % 6]
            o = blank(w, h)
            z = round(0.066 * U)
            put(o, rbox(z, z, z / 2, col), 0.055 * U, 0.05 * U)
            ini = text(name[:1].upper(), BLACK, 0.042 * U, "#FFFFFF")
            put(o, ini, 0.055 * U, 0.053 * U)
            r = w - 0.13 * U
            self.left(o, self.t(name.upper(), BLACK, 0.035, "#FFFFFF", r), 0.11 * U, 0.047 * U)
            self.left(o, self.t(num, BLACK, 0.052, "#FFFFFF", w - 0.07 * U), 0.034 * U, 0.145 * U)
            self.left(o, self.t(lab.upper(), SEMI, 0.0175, "#E3E6EC", w - 0.07 * U, 0.14), 0.034 * U, 0.187 * U)
            self.left(o, self.t(note.upper(), SEMI, 0.0165, "#E3E6EC", w * 0.6, 0.14), 0.034 * U, 0.232 * U)
            q = self.t(act, BOLD, 0.0215, blend(col, "#FFFFFF", 0.4), w * 0.3)
            put(o, q, w - 0.03 * U - q.shape[1] / 2, 0.23 * U)
            return shadow(o, 0.004 * U, 0, 0.002 * U, 0.6)
        im = self.memo(("cd", i), mk)
        return im

    # ---- cảnh 4: lịch trình ----
    def button(self, s, w, h, z=0.034):
        def mk():
            g = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
            c = np.float32(rgb(blend(self.gold, "#C9BC1A", 0.7))) * (1 - g) + np.float32(rgb(blend(self.gold, "#8F8410", 0.85))) * g
            m = rbox(w, h, 0.012 * self.U, "#FFFFFF")[..., 3:4].astype(np.float32) / 255
            return np.dstack([np.repeat(c, w, 1) * m, m * 255]).astype(np.uint8), text(s, BLACK, z * self.U, "#141204", w * 0.88)
        return self.memo(("bt", s, w, h, z), mk)

    def frame_bar(self, t, a, b):
        """Khung kính nở từ một vạch mảnh ra đủ cao. Trả (x, y giữa, rộng, cao đủ, tỉ lệ nở)."""
        full = (0.36 if self.tall else 0.205) * self.U
        p = keys(t, [(a, 0.12), (a + 0.28, 0.5), (b, 1.0)])
        return self.L, self.Y(0.367), self.R - self.L, full, p

    def events(self, out, t):
        if not 25.3 < t < 31.65: return
        U, a = self.U, self.a
        s, b = parts(a.event_title, 2)
        x, cy, w, full, p = self.frame_bar(t, 25.98, 26.85)
        kb = seg(t, 25.95, 26.2)
        gone = seg(t, 31.2, 31.6)
        lay = blank(self.W, self.H)
        if kb:
            snap = out.copy()
            self.glass(out, snap, x, cy - full * p / 2, w, full * p, kb)
            q = lambda i: seg(t, 26.3 + 0.05 * i, 26.7 + 0.05 * i)
            day, mon, name, place, hour, act = parts(a.event, 6)
            y0 = cy - full / 2 if self.tall else cy - 0.1025 * U
            y1 = 0.065 * U if not self.tall else 0.08 * U
            r = w * 0.4 if self.tall else 0.36 * U
            dm = self.sh(day, BLACK, 0.076, "#FFFFFF", 0.27 * U)
            put(lay, wipe(dm, q(0)), x + 0.17 * U, y0 + y1 + 0.02 * U)
            mm = self.sh(mon, BOLD, 0.027, self.gold, 0.24 * U)
            put(lay, wipe(mm, q(1)), x + 0.16 * U, y0 + y1 + 0.083 * U)
            nx = x + 0.325 * U
            wb, hb = round(0.31 * U), round(0.105 * U)
            room = w - 0.35 * U - (0 if self.tall else 0.36 * U)
            self.left(lay, wipe(self.sh(name, BOLD, 0.044, "#FFFFFF", room), q(1)), nx, y0 + y1 + 0.012 * U, 1, 0.015 * U)
            z = round(0.034 * U)
            pin = Image.new("RGBA", (z * 4, z * 4), (0, 0, 0, 0))
            d = ImageDraw.Draw(pin)
            d.ellipse([z * 0.8, 0, z * 3.2, z * 2.4], fill="#FF4A6E")
            d.polygon([(z * 0.98, z * 1.8), (z * 3.02, z * 1.8), (z * 2, z * 3.95)], fill="#FF4A6E")
            d.ellipse([z * 1.5, z * 0.7, z * 2.5, z * 1.7], fill="#FFFFFF")
            put(lay, from_pil(pin.resize((z, z), Image.LANCZOS)), nx + z / 2, y0 + y1 + 0.079 * U, 1, q(1))
            pl = self.sh(place, BOLD, 0.0285, self.gold, room * 0.62)
            self.left(lay, wipe(pl, q(2)), nx + z * 1.25, y0 + y1 + 0.079 * U, 1, 0.012 * U)
            if hour:
                hx = nx + z * 1.25 + pl.shape[1] + 0.03 * U
                ck = Image.new("RGBA", (z * 4, z * 4), (0, 0, 0, 0))
                d = ImageDraw.Draw(ck)
                d.ellipse([z * 0.4, z * 0.4, z * 3.6, z * 3.6], outline="#FFFFFF", width=round(z * 0.42))
                d.line([(z * 2, z * 1.1), (z * 2, z * 2.05), (z * 2.75, z * 2.5)], fill="#FFFFFF", width=round(z * 0.36))
                put(lay, from_pil(ck.resize((z, z), Image.LANCZOS)), hx, y0 + y1 + 0.079 * U, 0.9, q(2))
                self.left(lay, wipe(self.sh(hour, BOLD, 0.0285, self.gold, room * 0.3), q(3)), hx + z * 0.7, y0 + y1 + 0.079 * U, 1, 0.012 * U)
            if act:
                if self.tall: wb = round(w - 0.1 * U)
                bg, tx = self.button(act, wb, hb)
                bx, by = (x + w / 2, cy + full / 2 - 0.09 * U) if self.tall else (x + w - 0.035 * U - wb / 2, cy)
                put(lay, bg, bx, by, 1, 0.92 * seg(t, 26.05, 26.35), 0, max(0.05, min(1, p * 1.25)))
                put(lay, wipe(tx, q(2)), bx, by)
        if gone:                                                     # khung bong ra từng mảng
            m = np.clip((self.noise - gone * 1.15) / 0.12 + (1 - gone) * 0.4, 0, 1)[..., None]
            lay = (lay * m).astype(np.uint8)
            snap2 = (snap * (1 - m) + out * m).astype(np.uint8)
            snap2[..., 3] = 255
            out[:] = snap2
        out[:] = over(out, lay)
        im, n = self.head(s, b, 0.082)
        tx = keys(t, [(25.35, -0.62), (25.55, -0.2), (25.75, -0.045), (26.0, 0.0)])
        ty = keys(t, [(25.35, 0.43), (25.85, 0.43), (26.25, 0.3), (26.65, 0.175), (27.2, 0.135)])
        sc = keys(t, [(25.35, 1.35), (25.75, 1.05), (26.1, 1.0)])
        put_x, put_y = self.L - n + im.shape[1] / 2 + tx * 1.4 * U, self.Y(ty, 0.135)
        if t < 30.72: put(out, im, put_x, put_y, sc)
        else: self.pour(out, im, put_x, put_y, t, 30.72, 1)

    def pour(self, out, im, cx, cy, t, t0, seed):
        """Chữ tan thành bụi vàng, chảy theo một dòng xoáy rồi hút vào đĩa giữa."""
        U = self.U
        p = t - t0
        if p < 0: return put(out, im, cx, cy)
        if p > 0.3: return out
        h, w = im.shape[:2]
        def mk():
            fld = noise(w, h, 0.075 * U, seed) * 0.8 + 0.2 * np.linspace(1, 0, w, dtype=np.float32)[None, :]
            fld = (fld - fld.min()) / (fld.max() - fld.min()) * 0.1               # giây chờ của từng điểm chữ
            ys, xs = np.where(im[..., 3] > 235)
            r = np.random.default_rng(seed)
            i = r.permutation(len(ys))[:2400]
            return fld, xs[i], ys[i], r.normal(size=(len(i), 4)), r.random(len(i))
        fld, xs, ys, jit, u0 = self.memo(("pour", seed, w, h), mk)
        keep = np.clip((fld - p) / 0.012, 0, 1)[..., None]
        put(out, (im * keep).astype(np.uint8), cx, cy)
        ex, ey = self.W / 2, self.Y(0.66) - 0.06 * U
        a = np.stack([cx - w / 2 + xs, cy - h / 2 + ys], 1).astype(np.float32)
        far = np.clip((ex - a[:, :1]) / U, -0.25, 0.6)               # càng xa bên trái, móc càng rộng
        lane = jit[:, :2] * np.float32([0.01, 0.008]) * U
        c1 = np.stack([a[:, 0] * 0.55 + (ex - 0.3 * U) * 0.45 + jit[:, 2] * 0.01 * U, a[:, 1] + 0.2 * U], 1)
        c2 = np.concatenate([ex - (0.34 + 0.1 * far) * U, np.full_like(far, ey + 0.075 * U)], 1) + lane
        e = np.float32([ex, ey]) + jit[:, 2:] * np.float32([0.012, 0.01]) * U
        m = np.zeros((self.H, self.W), np.float32)
        wait = fld[ys, xs]
        big = max(1, round(U / 700))
        for j in range(6):                                           # vệt nhoè theo đường bay
            q = (p - 0.003 * j - wait) / (0.125 + 0.05 * u0)
            on = (q > 0) & (q < 1)
            if not on.any(): continue
            v = (q[on] ** 1.35)[:, None]
            b = (1 - v) ** 3 * a[on] + 3 * (1 - v) ** 2 * v * c1[on] + 3 * (1 - v) * v * v * c2[on] + v ** 3 * e[on]
            X, Y = np.round(b[:, 0]).astype(int), np.round(b[:, 1]).astype(int)
            for dx in range(big):
                for dy in range(big):
                    ok = (X + dx >= 0) & (X + dx < self.W) & (Y + dy >= 0) & (Y + dy < self.H)
                    np.maximum.at(m, (Y[ok] + dy, X[ok] + dx), 0.9 - 0.14 * j)
        g = np.clip(cv2.GaussianBlur(m, (0, 0), 0.6) * 1.25 + cv2.GaussianBlur(m, (0, 0), 0.006 * U) * 0.22, 0, 1)[..., None]
        out[:] = over(out, np.dstack([g * v for v in (*rgb(blend(self.gold, "#FFC800", 0.35)), 255)]).astype(np.uint8))
        return out

    # ---- cảnh 5: dự án ----
    def hang(self, i):
        """Thẻ ảnh treo dây."""
        def mk():
            U = self.U
            w, h = round(0.33 * U), round(0.21 * U)
            src = self.cards[i]
            o = cover(src, w, h)
            m = rbox(w, h, 0.02 * U, "#FFFFFF")[..., 3:4].astype(np.float32) / 255
            o = np.dstack([o[..., :3] * m, m * 255]).astype(np.uint8)
            return over(o, rbox(w, h, 0.02 * U, (0, 0, 0, 0), "#F3EBCB", 0.006 * U))
        return self.memo(("hg", i), mk)

    def project(self, out, t):
        if not 31.0 < t < 40.05: return
        U, a = self.U, self.a
        x0 = min(0.4 * 1.7778 * U, self.W * 0.33)
        for i, f in enumerate((-1, 1)):
            down = keys(t, [(31.2 + 0.03 * i, -0.75), (31.35, -0.4), (31.5, -0.17), (31.7, 0.045), (31.95, -0.02), (32.3, 0.0)])
            goe = seg(t, 38.85, 39.95) ** 1.5
            sw = 26 * math.exp(-max(0, t - 31.4) * 1.3) * math.cos((t - 31.4) * 6.5) + 2.6 * math.sin(self.r * 1.5 + i)
            rot = f * 13 + sw * 0.55
            cx = self.W / 2 + f * (x0 + goe * 0.5 * U + 0.012 * U * math.sin(self.r * 1.5 + i))
            cy = self.Y(0.45, 0.45) + (0.13 * U if self.tall else 0) + down * (self.H if self.tall else U) + goe * 0.12 * U
            vy = keys(t + 0.03, [(31.2, -0.75), (31.35, -0.4), (31.5, -0.17), (31.7, 0.045), (31.95, -0.02), (32.3, 0.0)]) - keys(t, [(31.2, -0.75), (31.35, -0.4), (31.5, -0.17), (31.7, 0.045), (31.95, -0.02), (32.3, 0.0)])
            im = turn(self.hang(i), 1, rot)
            c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
            for e in (-1, 1):
                dx, dy = e * 0.13 * U, -0.1 * U
                p = (round(cx + dx * c - dy * s), round(cy + dx * s + dy * c))
                cv2.line(out, (round(p[0] - goe * f * 0.1 * U), 0), p, (196, 190, 184, 255), max(1, round(0.0024 * U)), cv2.LINE_AA)
            bl = min(0.1, goe * 0.6) * U if t > 38.9 else 0.05 * U * math.exp(-max(0, t - 31.5) * 5)
            put(out, smear(im, f * bl, abs(vy) * U * 0.8), cx, cy)
        k = seg(t, 31.7, 32.3)
        z = seg(t, 39.05, 39.6)
        if a.project_text and k and z < 1:
            im = self.lines(a.project_text, 0.034 if not self.tall else 0.04, min(1.0 * U, self.W * 0.86))
            if z:
                x = np.abs(np.linspace(-1, 1, im.shape[1], dtype=np.float32))
                im = (im * np.clip((1.25 - z * 1.45 - x) / 0.25, 0, 1)[None, :, None]).astype(np.uint8)
            put(out, wipe(im, k, 0.6), self.W / 2, self.Y(0.345), 1, 1)
        g = self.g(a.project_title, BLACK, 0.125, self.W * 0.86)
        if t < 31.08:                                                # giọt vàng rơi trước, chữ lao xuống theo
            d = self.memo("drop", lambda: self.flake(0, 0.05 * U, self.gold))
            z = max(3, round(0.012 * U))
            cv2.circle(out, (round(self.W / 2 - 0.12 * U), round(mix(-0.02, 0.035, seg(t, 31.0, 31.08)) * U)), z, (*rgb(self.gold), 255), -1, cv2.LINE_AA)
            add(out, d, self.W / 2 - 0.12 * U, mix(-0.02, 0.035, seg(t, 31.0, 31.08)) * U, 1, 0.5)
        elif t < 39.1:
            y = keys(t, [(31.07, -0.06), (31.1, 0.04), (31.15, 0.13), (31.2, 0.18), (31.35, 0.19), (31.7, 0.12)])
            z = keys(t, [(31.07, 1.45), (31.1, 1.36), (31.15, 1.17), (31.25, 1.0)])
            top = self.Y(y, 0.14) if t > 31.2 else mix(-0.05 * U, self.Y(0.18, 0.14), clamp((y + 0.06) / 0.24))
            put(out, g, self.W / 2, top, min(z, self.W * 0.98 / g.shape[1] if self.tall else 9))
        else: self.pour(out, g, self.W / 2, self.Y(0.12, 0.14), t, 39.1, 4)

    # ---- cảnh 6: lời kết ----
    def love(self, out, t):
        if t < 39.45: return
        U, a = self.U, self.a
        x, cy, w, full, p = self.frame_bar(t, 39.6, 40.45)
        snap = out.copy()
        self.glass(out, snap, x, cy - full * p / 2, w, full * p, seg(t, 39.58, 39.9))
        kq = seg(t, 39.55, 40.3)
        q = lambda i: seg(t, 40.55 + 0.05 * i, 41.05 + 0.05 * i)
        lw = 0.235 * U
        lx = x + (0.215 if not self.tall else 0.19) * U
        ly = cy - (0.068 if not self.tall else 0.04) * U
        e = e_out(seg(t, 39.48, 39.7))
        f = self.memo("smalllogo", lambda: self.crop_logo(lw))
        put(out, f, lx, ly - (0 if self.tall else 0.012 * U), mix(0.7, 1, e), e)
        ch = self.sh(a.channel, BOLD, 0.034, self.gold, 0.36 * U)
        put(out, wipe(ch, q(0)), lx, cy + (0.062 if not self.tall else 0.13) * U)
        mx = x + (0.46 if not self.tall else 0.4) * U
        room = w - (0.46 + 0.36) * U if not self.tall else w - 0.44 * U
        z = round(0.076 * U)
        y1, y2 = (cy - 0.052 * U, cy + 0.052 * U) if not self.tall else (cy - 0.115 * U, cy - 0.005 * U)
        put(out, self.memo("globe", lambda: self.globe(z)), mx + z / 2, y1, 1, q(0))
        self.left(out, wipe(self.sh(a.url, BOLD, 0.04, "#5CBCFF", room - z * 1.3), q(1)), mx + z * 1.25, y1, 1, 0.015 * U)
        qw = round(min(room, 0.68 * U) if not self.tall else room)
        for s, bw, bh, bx, by, zt, j in ((a.quote, qw, round(0.064 * U), mx + 0.03 * U + qw / 2 if not self.tall else mx + room / 2, y2, 0.027, 1),
                                         (a.join, round(0.31 * U) if not self.tall else qw, round(0.105 * U if not self.tall else 0.1 * U), x + w - 0.035 * U - 0.155 * U if not self.tall else mx + room / 2, cy if not self.tall else cy + 0.11 * U, 0.032, 2)):
            if not s: continue
            bg, tx = self.button(s, bw, bh, zt)
            put(out, bg, bx, by, 1, 0.92 * kq)
            put(out, wipe(tx, q(j)), bx, by)
        g = self.g(a.love_title, BLACK, 0.088, self.W * 0.9)
        y = keys(t, [(39.5, 0.1), (39.6, 0.15), (39.8, 0.215), (40.1, 0.15), (40.4, 0.115)])
        put(out, g, self.W / 2, self.Y(y, 0.14), keys(t, [(39.48, 1.35), (39.62, 1.22), (39.8, 1.0)]), seg(t, 39.5, 39.58))
        m = self.sh(a.motto, BOLD, 0.026 if not self.tall else 0.034, "#FFFFFF", self.W * 0.86)
        put(out, wipe(m, q(1)), self.W / 2, self.Y(0.197, 0.14))

    def crop_logo(self, w):
        x, y, a, b = cv2.boundingRect(self.flat[..., 3])
        k = w / max(a, b * 1.05)
        return shadow(cv2.resize(self.flat[y:y + b, x:x + a], (round(a * k), round(b * k)), interpolation=cv2.INTER_AREA), 0.006 * self.U, 0, 0, 0.5)

    def globe(self, z):
        n = z * 4
        im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
        d, w = ImageDraw.Draw(im), max(3, n // 17)
        q = w
        d.ellipse([q, q, n - q, n - q], outline="#1E9BFF", width=w)
        d.ellipse([n * 0.3, q, n * 0.7, n - q], outline="#1E9BFF", width=w)
        for y in (0.3, 0.5, 0.7): d.line([(n * (0.12 if y != 0.5 else 0.06), n * y), (n * (0.88 if y != 0.5 else 0.94), n * y)], fill="#1E9BFF", width=w)
        return from_pil(im.resize((z, z), Image.LANCZOS))

    # ---- ráp ----
    def clock(self, T):
        """Giờ xuất -> (giờ gốc, giờ của dải thẻ)."""
        for a, b in self.cuts:
            if T >= a: T += b - a
        if self.d > 0 and T > 24.89: return (24.89, T) if T < 24.89 + self.d else (T - self.d, T)
        return T, T

    def total(self): return 46.2 + self.d - sum(b - a for a, b in self.cuts) + (-self.d if self.d < 0 else 0)

    def frame(self, T):
        self.r = T
        t, tc = self.clock(T)
        if t < 3.85: return self.intro(t)
        if t < 5.05: return self.iris(t)
        out = self.back(t)
        self.dust(out, t)
        if t < 15.3: self.title(out, t)
        self.numbers(out, t, tc)
        self.project(out, t)
        self.ring(out, t)
        self.player(out, t)
        self.events(out, t)
        self.love(out, t)
        out[..., 3] = 255
        return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    common(p)
    p.add_argument("--artist", default="", help="tên nghệ sĩ (bắt buộc)")
    p.add_argument("--photos", default="", help="1-3 ảnh nghệ sĩ, cách nhau dấu phẩy (bắt buộc)")
    p.add_argument("--focus", type=float, default=0.3, help="giữ phần trên (0) hay dưới (1) của ảnh khi cắt")
    p.add_argument("--covers", default="", help="1-7 ảnh bìa đĩa; bỏ trống thì vẽ màu kèm tên bài")
    p.add_argument("--songs", default="", help="tên bài in lên đĩa khi không có ảnh bìa, cách nhau dấu |")
    p.add_argument("--logo", help="logo PNG tách nền; bỏ trống thì vẽ logo đĩa than từ --badge")
    p.add_argument("--badge", default="", help='chữ trong logo vẽ sẵn: "tắt|dải giữa|dòng dưới"')
    p.add_argument("--label", default="VIDEO CA NHẠC", help="dòng vàng nhỏ trên tên")
    p.add_argument("--lead", default="Chuyện kể của", help="dòng trắng trên tên")
    p.add_argument("--about", default="Mỗi video là một chương truyện riêng, một hành trình âm nhạc được kể bằng tâm huyết và sự đầu tư chỉn chu.", help="đoạn giới thiệu ngắn")
    p.add_argument("--stats-title", default="Bảng thành tích > CON SỐ BIẾT NÓI")
    p.add_argument("--total", default="00 > TỔNG LƯỢT XEM", help="số tổng > chú thích")
    p.add_argument("--stats", default="YouTube > 00 > lượt xem > Kênh chính thức > Xem|Spotify > 00 > lượt nghe > Nghệ sĩ > Nghe|Zing MP3 > 00 > lượt nghe > Bảng xếp hạng > Nghe|NCT > 00 > lượt nghe > Nghệ sĩ > Nghe|TikTok > 00 > người theo dõi > Đã xác minh > Theo dõi|Facebook > 00 > người theo dõi > Trang chính thức > Theo dõi",
                   help="2-10 thẻ: tên > số > đơn vị > ghi chú > nút > #màu (màu tuỳ chọn)")
    p.add_argument("--player", default="NGHE NGAY > Cùng nhau tạo nên kỷ lục > Bắt đầu nghe", help="thanh dưới: tên > dòng nhỏ > nút")
    p.add_argument("--event-title", default="Sự kiện & biểu diễn > LỊCH TRÌNH")
    p.add_argument("--event", default="00.00 > THÁNG 0 > Tên sự kiện > Địa điểm > 00:00 > SẮP DIỄN RA", help="ngày > tháng năm > tên > nơi > giờ > nhãn")
    p.add_argument("--project-title", default="DỰ ÁN")
    p.add_argument("--project-text", default="Không chỉ dừng lại ở âm nhạc, chúng tôi cùng khán giả viết tiếp những hành trình tử tế, thắp sáng niềm hy vọng đến mọi miền đất nước.")
    p.add_argument("--projects", default="", help="2 ảnh thẻ treo; bỏ trống thì cắt từ ảnh nghệ sĩ")
    p.add_argument("--love-title", default="LỜI YÊU THƯƠNG")
    p.add_argument("--motto", default="“Toả sáng yêu thương, gắn kết cộng đồng.”")
    p.add_argument("--channel", default="", help="tên kênh dưới logo cuối")
    p.add_argument("--url", default="tenban.vn", help="địa chỉ web")
    p.add_argument("--quote", default="Kết nối. Cập nhật. Đồng hành.")
    p.add_argument("--join", default="THAM GIA NGAY")
    p.add_argument("--gold", default="#FFDE1F", help="màu chữ nhấn")
    p.add_argument("--cyan", default="#33B9D6", help="màu logo vẽ sẵn")
    p.add_argument("--script-font", help="font viết tay cho tên (.ttf)")
    p.add_argument("--short", action="store_true", help="cắt đoạn đứng yên, còn khoảng 35 giây")
    p.add_argument("--music", help="nhạc nền")
    p.add_argument("--speed", type=float, default=1.0)
    a = p.parse_args()
    a.artist = " ".join(split(a.artist))
    if not a.artist: die("cần --artist tên nghệ sĩ")
    ph = [x.strip() for x in a.photos.split(",") if x.strip()]
    if not ph: die("cần --photos 1-3 ảnh nghệ sĩ")
    if len(ph) > 3: die(f"--photos nhận 1-3 ảnh, đang có {len(ph)}")
    cv = [x.strip() for x in a.covers.split(",") if x.strip()]
    pj = [x.strip() for x in a.projects.split(",") if x.strip()]
    if len(pj) not in (0, 2): die(f"--projects cần đúng 2 ảnh, đang có {len(pj)}")
    if len(cv) > 7: die("--covers nhận tối đa 7 ảnh")
    if not 2 <= len(split(a.stats)) <= 10: die("--stats cần 2-10 thẻ")
    if not 0.4 <= a.speed <= 2: die("--speed từ 0.4 đến 2")
    for f in ph + cv + pj + [a.logo, a.music, a.script_font]:
        if f and not Path(f).is_file(): die(f"không thấy tệp {f}")
    for f in (BOLD, BLACK, SEMI, SERIF, SERIFI):
        if not Path(f).is_file(): die(f"thiếu font {f}")
    if a.script_font and not has(a.script_font, a.artist): die(f"font {Path(a.script_font).name} thiếu chữ trong '{a.artist}'")
    if not a.badge: a.badge = "".join(w[0] for w in a.artist.split())[:3].upper() + "|MUSIC|ZONE"
    if not a.channel: a.channel = a.artist
    raw = [k for k in ("total", "stats", "event", "url") if getattr(a, k) == p.get_default(k)]
    if raw: print("LƯU Ý: chưa có số liệu thật cho " + ", ".join("--" + k for k in raw) + "; video đang để chỗ trống mẫu", file=sys.stderr)
    for c in (a.gold, a.cyan): rgb(c)
    sh = show_from(a, "gioi thieu ca si")
    st = Star(a, sh.W, sh.H)
    st.cards = [load(x) for x in pj] or [st.raw[-1], st.raw[0]]
    # cảnh cắt theo giờ gốc; đổi sang giờ xuất để giao từng clip cho CapCut
    def at(x):
        lo, hi = 0.0, st.total()
        for _ in range(40):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if st.clock(m)[0] < x else (lo, m)
        return hi
    marks = [0, 3.85, 14.3, 25.3, 31.0, 39.45]
    ends = [at(x) if x else 0 for x in marks] + [st.total()]
    for nm, x, y in zip(("logo", "ten", "con-so", "lich-trinh", "du-an", "loi-ket"), ends, ends[1:]):
        s, e = sh.snap(x / a.speed), sh.snap(y / a.speed)
        sh.scenes.append(Layer(nm, 0, e - s, lambda t, s=s: st.frame((t + s) * a.speed + 1e-4)))
    if a.music: sh.audio.append({"src": a.music, "start": 0, "duration": sh.dur, "volume": 0.9, "fade_out": 0.8})
    deliver(sh, a)


if __name__ == "__main__":
    main()
