"""Mở màn logo, tên thương hiệu. Nền trong suốt (.mov cho CapCut), hoặc đặt trên màu/ ảnh/ clip rồi ra MP4.

    python logokit.py list
    python logokit.py spin  "BULAO" --tag SHI --sheet xem.jpg --draft
    python logokit.py flip  "NHÀ|MÌNH" --logo logo.png --out lat.mov             # dấu | chia chữ hai bên logo
    python logokit.py swoop "VISUAL VIBE" --accent "#FF8A1E" --out vet.mp4         # chữ cuối mang màu nhấn
    python logokit.py badge "AN" --sub "AN PHÁT" --stripes "#009246,#FFFFFF,#CE2B37" --out khien.mp4
    python logokit.py comet "PHỐ NHỎ" --out chom.mp4                              # chấm sáng dội chữ thành tên
    python logokit.py capsule "PHỐ NHỎ" --logo logo.png --out vien.mp4             # nền trắng
    python logokit.py bounce "PHỐ NHỎ" --out bong.mp4
    python logokit.py hourglass "ROMANTIC" --sub "OPEN TODAY" --clips a.mp4,b.mp4 --size 1920x1080 --out mo.mp4
"""
import argparse
import math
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
from layerkit import (FONT, IMG, Clip, Layer, blank, blur_time, clamp, common, deliver, die, e_back, e_in, e_io, e_out,  # noqa: E402
                      from_pil, glow, load, media_dur, mix, over, rgb, seg, show_from)

SANS = "C:/Windows/Fonts/seguibl.ttf"   # Segoe UI Black: đủ dấu tiếng Việt
SERIF = "C:/Windows/Fonts/cambriab.ttf"
ACCENT = {"swoop": "#FF8A1E", "flip": "#FFD36B", "badge": "#F6C700", "comet": "#C73CF5", "capsule": "#F028DC", "bounce": "#2BF57E"}
HIGH = "C:/Windows/Fonts/bahnschrift.ttf"  # bounce: chữ hẹp, đậm


# ------------------------------------------------------------------ dụng cụ
def keys(t, ks):
    """Nội suy mượt giữa các mốc (t, (giá trị...))."""
    if t <= ks[0][0]: return ks[0][1]
    for (t0, v0), (t1, v1) in zip(ks, ks[1:]):
        if t <= t1:
            p = e_io((t - t0) / (t1 - t0))
            return tuple(mix(x, y, p) for x, y in zip(v0, v1))
    return ks[-1][1]


def put(img, W, H, cx, cy, sx=1.0, sy=None, rot=0.0):
    """Đặt ảnh (đã nhân alpha) cho tâm ảnh rơi vào (cx, cy); co giãn sx, sy; xoay rot độ theo kim đồng hồ."""
    sy = sx if sy is None else sy
    if min(abs(sx), abs(sy)) < 2e-3: return blank(W, H)
    h, w = img.shape[:2]
    while min(abs(sx), abs(sy)) < 0.5 and min(h, w) > 8:
        img = cv2.resize(img, (max(1, w // 2), max(1, h // 2)), interpolation=cv2.INTER_AREA)
        sx, sy, (h, w) = sx * w / max(1, w // 2), sy * h / max(1, h // 2), img.shape[:2]
    r = math.radians(rot)
    A = np.array([[math.cos(r) * sx, -math.sin(r) * sy], [math.sin(r) * sx, math.cos(r) * sy]])
    M = np.zeros((2, 3))
    M[:, :2] = A
    M[:, 2] = np.array([cx, cy]) - A @ np.array([(w - 1) / 2, (h - 1) / 2])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))


def sketch(w, h, S=3):
    im = Image.new("RGBA", (max(1, round(w * S)), max(1, round(h * S))), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def ink(im, S=3):
    return from_pil(im.resize((max(1, round(im.width / S)), max(1, round(im.height / S))), Image.LANCZOS))


def tint(a, color, k=1.0):
    """Tô lại màu cho lớp đã nhân alpha, giữ độ trong."""
    al = a[..., 3:4].astype(np.float32) * k
    return np.concatenate([al * np.array(rgb(color), np.float32) / 255, al], 2).astype(np.uint8)


def alpha_of(a): return a[..., 3].astype(np.float32) / 255


def solid(al, color):
    """Mảng alpha 0-1 thành lớp một màu đã nhân alpha."""
    al = np.clip(al, 0, 1)[..., None]
    return np.concatenate([al * np.array(rgb(color), np.float32), al * 255], 2).astype(np.uint8)


class Word:
    """Một dòng chữ, mỗi chữ cái một ảnh để bay, xoay, co giãn riêng."""

    def __init__(self, text, font, width, size, track=0.0, narrow=False):
        self.text = list(unicodedata.normalize("NFC", text))
        if not self.text: die("chưa có chữ")
        size = max(10.0, size)
        while True:
            f = ImageFont.truetype(font, round(size))
            if narrow:
                try: f.set_variation_by_axes([700, 75])
                except (OSError, ValueError): pass
            if size <= 10 or self._w(f, track) <= width: break
            size *= 0.96
        self.f, self.track, self.narrow = f, track, narrow   
        self.asc, self.desc = f.getmetrics()
        self.cap = -f.getbbox("H", anchor="ls")[1]
        self.adv = [f.getlength(c) for c in self.text]
        self.cache = {}

    def _w(self, f, track): return sum(f.getlength(c) for c in self.text) + f.size * track * (len(self.text) - 1)

    def width(self, track=None): return self._w(self.f, self.track if track is None else track)

    def xs(self, cx, track=None, left=None):
        """Tâm x của từng chữ cái; left: canh trái từ toạ độ này thay vì canh giữa quanh cx."""
        tr = self.f.size * (self.track if track is None else track)
        x = left if left is not None else cx - self.width(track) / 2
        out = []
        for a in self.adv:
            out.append(x + a / 2)
            x += a + tr
        return out

    def cy(self, base): return base + (self.desc - self.asc) / 2   # tâm ảnh chữ so với chân chữ

    def glyph(self, i, color="#FFFFFF"):
        k = (self.text[i], color)
        if k not in self.cache:
            pad = round(self.f.size * 0.3)
            im = Image.new("RGBA", (round(self.adv[i]) + 2 * pad, self.asc + self.desc + 2 * pad), (0, 0, 0, 0))
            ImageDraw.Draw(im).text((pad, pad + self.asc), self.text[i], font=self.f, fill=color, anchor="ls")
            if self.narrow:   # chữ hẹp: làm đậm riêng thân chữ, dấu giữ nguyên nét để không dính
                body = unicodedata.normalize("NFD", self.text[i])[0].replace("i", "ı")
                ImageDraw.Draw(im).text((pad, pad + self.asc), body, font=self.f, fill=color, anchor="ls", stroke_width=max(1, round(self.f.size * 0.02)), stroke_fill=color)
            self.cache[k] = from_pil(im)
        return self.cache[k]


def logo_img(a, height, color):
    """Logo người dùng (PNG tách nền), hoặc dấu sao bốn cánh khi không có."""
    if a.logo:
        im = load(a.logo, keep=True)
        k = height / im.shape[0]
        return cv2.resize(im, (max(1, round(im.shape[1] * k)), max(1, round(height))), interpolation=cv2.INTER_AREA)
    im, d = sketch(height, height)
    c, r = height * 1.5, height * 1.5
    pts = []
    for i in range(8):
        ang, rr = math.pi / 4 * i - math.pi / 2, r if i % 2 == 0 else r * 0.3
        pts.append((c + rr * math.cos(ang), c + rr * math.sin(ang)))
    d.polygon(pts, fill=color)
    return ink(im)


# ------------------------------------------------------------------ spin
def spin(a, W, H):
    """Chớp sáng thành vòng tròn, cánh quạt xoay, gập thành nhãn nhỏ, chữ bật từng chữ, rắc hạt rồi tan từ phải sang trái"""
    U = min(W, H) * a.scale
    cx, cy, R = W / 2, H / 2, 0.145 * U
    wd = Word(a.text, a.font, min(0.86 * W, 0.47 * U * max(1, len(a.text) / 5)), 0.125 * U)
    base = cy + wd.cap / 2
    X = wd.xs(cx)
    n, col = a.blades, a.color
    t_word = 2.04 + 0.085 * len(X) + 0.16
    x0, x1 = X[0] - wd.adv[0] / 2, X[-1] + wd.adv[-1] / 2
    mid = len(X) // 2
    tag_end = ((X[mid] + X[min(mid + 1, len(X) - 1)]) / 2 - cx, base - wd.cap * 1.62 - cy, 0.058 * U, -25)
    TAG = [(2.10, (0.0, 0.02 * U, 0.20 * U, 0)), (2.20, (0.10 * U, -0.10 * U, 0.17 * U, -22)), (2.32, (0.14 * U, -0.05 * U, 0.11 * U, -30)),
           (2.45, (0.21 * U, -0.07 * U, 0.05 * U, -35)), (2.62, tag_end), (3.72, tag_end),
           (4.10, (x1 - cx + 0.1 * U, -0.13 * U, 0.1 * U, 70))]
    rng = np.random.default_rng(a.seed)
    pad = round(0.1 * U)
    bx0, bx1, by0, by1 = max(0, round(x0) - pad), min(W, round(x1) + pad), max(0, round(base - wd.cap) - pad), min(H, round(base) + pad)
    crumbs = cv2.resize(rng.random((max(2, (by1 - by0) // 6), max(2, (bx1 - bx0) // 6))).astype(np.float32), (bx1 - bx0, by1 - by0),
                        interpolation=cv2.INTER_NEAREST)
    cache = {}

    def petal(d, c0, ri, ang, g, fill):
        L, Rr = [], []
        for k in range(17):
            s = k / 16
            r = ri * (0.14 + 0.72 * s * g)
            q = math.radians(ang) + 0.75 * s * s * g
            w = ri * 0.3 * g * s ** 0.9 * math.sqrt(max(0.0, 1 - s ** 3))
            px, py = c0 + r * math.cos(q), c0 + r * math.sin(q)
            L.append((px - w * math.sin(q), py + w * math.cos(q)))
            Rr.append((px + w * math.sin(q), py - w * math.cos(q)))
        d.polygon(L + Rr[::-1], fill=fill)

    def turbine(t):
        S = 3
        im, d = sketch(2.8 * R, 2.8 * R, S)
        c0 = 1.4 * R * S
        rr = R * (0.8 + 0.2 * e_back(seg(t, 0.18, 0.46))) * S
        lw = R * mix(0.30, 0.075, e_out(seg(t, 0.2, 0.62))) * S
        d.ellipse([c0 - rr, c0 - rr, c0 + rr, c0 + rr], outline=col, width=max(1, round(lw)))
        r0 = rgb(col)
        for i in range(n):
            g = e_out(seg(t, 0.32 + i * 0.045, 0.66 + i * 0.045))
            if g <= 0: continue
            k = mix(0.45, 1.0, seg(t, 0.5 + i * 0.05, 1.05 + i * 0.05))
            petal(d, c0, rr - lw * 0.9, -t * 260 + i * 360 / n, g, tuple(round(v * k) for v in r0) + (255,))
        return ink(im, S)

    def tag(t):
        p = seg(t, 2.1, 2.2)
        tx, ty, rx, rot = keys(t, TAG)
        S = 3
        im, d = sketch(2.2 * rx, 1.4 * rx, S)
        c, top, r = 1.1 * rx * S, 0.25 * rx * S, rx * S
        if p < 1:  # nửa vòng rỗng: cạnh phẳng trên, cung dưới
            d.arc([c - r, top - r, c + r, top + r], 0, 180, fill=col, width=max(2, round(0.06 * r)))
            d.line([c - r, top, c + r, top], fill=col, width=max(2, round(0.06 * r)))
        if p > 0:
            d.chord([c - r, top - r, c + r, top + r], 0, 180, fill=rgb(col) + (round(255 * p),))
            if a.tag:
                f = ImageFont.truetype(a.font, max(8, round(r * 0.42)))
                d.text((c, top + r * 0.42), a.tag, font=f, fill=rgb(a.tagcolor) + (round(255 * p),), anchor="mm")
        fa = 1 - seg(t, 3.95, 4.12)
        return put(ink(im, S), W, H, cx + tx, cy + ty + 0.45 * rx, 1, 1, rot), fa

    def bowl(t):
        p = e_out(seg(t, 1.86, 2.1))
        S = 3
        rx, ry = R * mix(1.1, 1.45, p), R * mix(0.22, 0.75, p)
        im, d = sketch(3.2 * R, 2 * R, S)
        c, top = 1.6 * R * S, 0.4 * R * S
        lw = max(2, round(0.05 * R * S))
        d.arc([c - rx * S, top - ry * S, c + rx * S, top + ry * S], 0, 180, fill=col, width=lw)
        if p > 0.4: d.line([c - rx * S, top, c + rx * S, top], fill=col, width=lw)
        return put(ink(im, S), W, H, cx, cy + 0.3 * R, 1)

    def word(t):
        if t >= t_word and "w" in cache: return cache["w"]
        out = blank(W, H)
        for i, x in enumerate(X):
            p = seg(t, 2.04 + 0.085 * i, 2.2 + 0.085 * i)
            if p <= 0 or wd.text[i] == " ": continue
            g = wd.glyph(i, col)
            s = mix(1.55, 1.0, e_out(p))
            out = over(out, put(g if p > 0.34 else (g * (p / 0.34)).astype(np.uint8), W, H, x, wd.cy(base) + mix(0.045 * U, 0, e_back(p)), s))
        if t >= t_word: cache["w"] = out
        return out

    def crumble(w, t):
        g, q = seg(t, 3.4, 3.9), seg(t, 4.05, 4.85)
        if g <= 0: return w
        rr = np.random.default_rng(a.seed + round(t * 60))
        al = alpha_of(w[by0:by1, bx0:bx1])
        halo = cv2.GaussianBlur(al, (0, 0), 0.025 * U)
        noise = rr.random(al.shape, dtype=np.float32)
        dust = (noise < halo * 0.5 * g).astype(np.float32) * 0.9
        edge = np.clip(al - cv2.erode(al, np.ones((3, 3), np.uint8)), 0, 1)
        al = al * (1 - edge * (noise > 0.5) * g * 0.8)
        if q > 0:
            xx = np.arange(bx0, bx1, dtype=np.float32)[None, :] + crumbs * 0.09 * U
            front = mix(x1 + 0.03 * U, x0 - 0.12 * U, e_io(q))
            al = al * (xx < front)
            near = (xx > front - 0.05 * U) & (xx < front)
            if near.any():  # mép tan: vụn nhảy ngang
                rows = (rr.random(al.shape[0]) < 0.35)[:, None]
                al = np.where(near & rows, np.roll(al, round(0.015 * U * (rr.random() - 0.3)), 1), al)
            dust = dust * (xx < front + 0.07 * U)
        out = w.copy()
        out[by0:by1, bx0:bx1] = solid(np.maximum(al, dust), col)
        return out

    def fn(t):
        out = blank(W, H)
        if t < 0.26:  # hai vệt loé sáng nhập lại
            k = seg(t, 0, 0.05) * (1 - seg(t, 0.13, 0.25))
            if k > 0:
                im, d = sketch(0.2 * U, 0.04 * U)
                d.ellipse([0.015 * U * 3, 0.01 * U * 3, 0.185 * U * 3, 0.03 * U * 3], fill=col)
                pill = glow(ink(im), a.flare, 0.006 * U, 1.2)
                conv = e_in(seg(t, 0.04, 0.22))
                for oy, ox in ((-0.035, 0.0), (0.045, 0.01)):
                    out = over(out, put((pill * k).astype(np.uint8), W, H, cx + ox * U * (1 - conv), cy + oy * U * (1 - conv), mix(1, 0.4, conv), mix(1, 0.6, conv)))
        if 0.18 <= t < 1.86:
            sq = e_in(seg(t, 1.62, 1.86))
            out = over(out, put(turbine(t), W, H, cx, cy, mix(1, 1.12, sq), mix(1, 0.2, sq)))
        if 1.86 <= t < 2.2:
            out = over(out, bowl(t) if t < 2.1 else blank(W, H))
        wl = crumble(word(t), t)
        gb = seg(t, 3.4, 3.8) * (1 - seg(t, 4.3, 4.9))
        out = over(out, glow(wl, col, 0.012 * U, 0.9 * gb) if gb > 0 else wl)
        if t >= 2.1 and (a.tag or t < 2.45):
            tg, fa = tag(t)
            if not a.tag: fa *= 1 - seg(t, 2.2, 2.45)
            if fa > 0: out = over(out, (tg * fa).astype(np.uint8))
        return out
    return 5.0, fn


# ------------------------------------------------------------------ flip
def flip(a, W, H):
    """Logo nhỏ lắc rồi lật cạnh, kéo vệt ngang, chữ dãn ra hai bên có lệch màu, mờ dần, tan thành hạt, còn đốm loé"""
    U = min(W, H) * a.scale
    cx, cy, col = W / 2, H / 2, a.color
    parts = [s.strip() for s in unicodedata.normalize("NFC", a.text).split("|")]
    if len(parts) == 1:
        s = parts[0]
        parts = [s[:math.ceil(len(s) / 2)].strip(), s[math.ceil(len(s) / 2):].strip()]
    left, right = parts[0], " ".join(parts[1:])
    lg = logo_img(a, 0.1 * U, col)
    lw = lg.shape[1]
    track = 0.62
    room = (min(0.98 * W, 1.1 * U) - lw) / 2
    size = 0.12 * U
    while True:
        wl = Word(left or " ", a.font, 1e9, size, track)
        wr = Word(right or " ", a.font, 1e9, size, track)
        if size < 10 or max(wl.width(), wr.width()) + size * 0.5 <= room: break
        size *= 0.95
    gap = wl.f.size * 0.45
    base = cy + wl.cap / 2
    XL = wl.xs(0, left=cx - lw / 2 - gap - wl.width())
    XR = wr.xs(0, left=cx + lw / 2 + gap)
    rng = np.random.default_rng(a.seed)
    flare = rgb(a.accent)

    def letters(t, chroma, dim):
        out = blank(W, H)
        for side, (wd, X) in enumerate(((wl, XL), (wr, XR))):
            for i, x in enumerate(X):
                if wd.text[i] == " ": continue
                p = e_out(seg(t, 2.3 + 0.03 * i, 2.52 + 0.03 * i))
                if p <= 0: continue
                g = wd.glyph(i, col)
                k = 1.0
                if side == 1: k = 1 - 0.62 * seg(t, 2.9 + 0.06 * i, 3.1 + 0.06 * i) * dim
                xx = mix(cx, x, p)
                lay = put(g, W, H, xx, wd.cy(base), 1)
                if chroma > 0.5:  # lệch màu: đỏ trái, lam phải
                    d = round(chroma)
                    lay = np.stack([np.roll(lay[..., 0], -d, 1), lay[..., 1], np.roll(lay[..., 2], d, 1),
                                    np.maximum.reduce([np.roll(lay[..., 3], -d, 1), lay[..., 3], np.roll(lay[..., 3], d, 1)])], 2)
                out = over(out, (lay * min(1.0, p * 2) * k).astype(np.uint8))
        return out

    def dashes(t, alpha, push):
        out = blank(W, H)
        if alpha <= 0: return out
        th = max(1, round(0.0045 * U))
        for sgn in (-1, 1):
            x = 0.06 * U + push
            while x < 0.34 * U + push:
                x2 = x + 0.022 * U
                cv2.line(out, (round(cx + sgn * x), round(cy)), (round(cx + sgn * x2), round(cy)), (*rgb(col), 255), th, cv2.LINE_AA)
                x = x2 + 0.013 * U
        return (out * alpha).astype(np.uint8)

    def fn(t):
        out = blank(W, H)
        if t < 3.3:
            if t < 2.05:
                s = e_back(seg(t, 0, 0.15))
                fl = seg(t, 0.6, 1.0)
                sx = s * (math.cos(2 * math.pi * fl) if 0 < fl < 1 else 1)
                sx = math.copysign(max(abs(sx), 0.05 * s), sx)
                rot = 12 * math.sin(2 * math.pi * max(0, t - 0.15) / 0.75) * seg(t, 0.1, 0.3)
                out = put(lg, W, H, cx, cy, sx, s, rot)
            elif t < 2.2:
                p = e_in(seg(t, 2.05, 2.2))
                out = over(put(lg, W, H, cx, cy, mix(1, 2.2, p), mix(1, 0.06, p)), dashes(t, p, 0))
            else:
                p = e_out(seg(t, 2.2, 2.32))
                out = over(dashes(t, 1 - seg(t, 2.2, 2.45), p * 0.1 * U), put(lg, W, H, cx, cy, mix(2.2, 1, p), mix(0.06, 1, p)))
                out = over(out, letters(t, 0.022 * U * (1 - seg(t, 2.3, 2.6)), 1))
                gl = seg(t, 2.95, 3.25)
                if gl > 0: out = glow(over(out, tint(out, a.accent, 0.45 * gl)), a.accent, 0.03 * U, 1.8 * gl)
        if 3.2 <= t < 3.6:  # tan: kéo dọc rồi vỡ hạt
            q = seg(t, 3.2, 3.55)
            src = fn_cache.get("last")
            if src is None:
                src = over(put(lg, W, H, cx, cy, 1), letters(3.25, 0, 1))
                src = glow(over(src, tint(src, a.accent, 0.45)), a.accent, 0.03 * U, 1.8)
                fn_cache["last"] = src
            k = max(1, round(0.07 * U * q))
            sm = cv2.blur(src, (1, 2 * k + 1))
            noise = np.random.default_rng(a.seed + round(t * 60)).random(sm.shape[:2], dtype=np.float32)
            out = (sm * ((noise > q * 0.9)[..., None] * (1 - q * 0.6))).astype(np.uint8)
        if t >= 3.35:  # đốm loé ngang
            k = seg(t, 3.35, 3.5) * (1 - seg(t, 3.6, 4.0))
            if k > 0:
                yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
                line = np.exp(-((yy - cy) / (0.0025 * U)) ** 2) * np.exp(-((xx - cx) / (0.42 * W)) ** 2) * 0.6
                core = np.exp(-(((xx - cx) / (0.022 * U)) ** 2 + ((yy - cy) / (0.008 * U)) ** 2))
                al = np.clip((line + core) * k, 0, 1)[..., None]
                fl = np.concatenate([al * np.array(flare, np.float32), al * 255], 2).astype(np.uint8)
                fl[..., :3] = np.maximum(fl[..., :3], (core[..., None] * k * 255).astype(np.uint8))
                out = over(out, fl)
        return out
    fn_cache = {}
    _ = rng
    return 4.0, fn


# ------------------------------------------------------------------ swoop
def swoop(a, W, H):
    """Vệt cong màu nhấn quét qua, chữ đầu rơi to rồi thu nhỏ, chấm kéo thành gạch, chữ còn lại lộn vòng bay vào, chữ nhấn chớp"""
    U = min(W, H) * a.scale
    cx, cy, col, acc = W / 2, H / 2, a.color, a.accent
    words = unicodedata.normalize("NFC", a.text).split()
    text = " ".join(words)
    n_acc = len(words[-1]) if len(words) > 1 else 0
    wd = Word(text, a.font, min(0.62 * U * max(1, len(text) / 10), 0.9 * W), 0.09 * U, 0.1)
    if n_acc: wd.adv[len(wd.text) - n_acc - 1] *= 0.15  # chỗ đổi màu: gần như liền như clip gốc
    wide = 0.9
    while wide > 0.12 and wd.width(wide) > 0.94 * W: wide -= 0.05
    base = cy + wd.cap / 2
    N = len(wd.text)
    colors = [acc if i >= N - n_acc else col for i in range(N)]
    rng = np.random.default_rng(a.seed)
    fly = [(rng.uniform(-0.07, 0.07) * U, rng.uniform(-0.08, 0.08) * U, rng.uniform(-75, 75), rng.uniform(0.45, 1.8)) for _ in range(N)]
    comets = []
    for k in range(7):
        t0 = [0.0, 0.12, 0.3, 0.45, 0.62, 0.9, 2.25][k]
        comets.append((t0, cx + rng.uniform(-0.3, 0.3) * U, cy + rng.uniform(-0.25, 0.25) * U, rng.uniform(0.12, 0.3) * U,
                       rng.uniform(0, 2 * math.pi), rng.choice([-1, 1]) * rng.uniform(5, 8), 0.22 if k == 6 else 0.4))
    th = 0.0075 * U

    def arcs(t):
        live = [c for c in comets if c[0] <= t < c[0] + c[6]]
        if not live: return None
        S = 2
        im = np.zeros((H * S, W * S, 4), np.uint8)
        for t0, x, y, r, a0, w, du in live:
            p = (t - t0) / du
            k = math.sin(math.pi * p)
            head = a0 + w * (t - t0)
            for j in range(12):
                q0, q1 = head - w * 0.018 * j, head - w * 0.018 * (j + 1)
                al = k * (1 - j / 12)
                c = tuple(round(v * al) for v in rgb(acc)) + (round(255 * al),)
                cv2.line(im, (round((x + r * math.cos(q0)) * S), round((y + r * math.sin(q0)) * S)),
                         (round((x + r * math.cos(q1)) * S), round((y + r * math.sin(q1)) * S)), c,
                         max(1, round(th * S * (1 - j / 13))), cv2.LINE_AA)
        return cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA)

    def fn(t):
        out = blank(W, H)
        ar = arcs(t)
        if ar is not None: out = over(out, ar)
        tr = mix(wide, 0.1, e_io(seg(t, 2.8, 3.15)))
        X = wd.xs(cx, tr)
        yc = wd.cy(base)
        if t >= 0.8:  # chữ đầu
            g = wd.glyph(0, colors[0])
            p1, p2 = e_out(seg(t, 0.8, 1.02)), e_io(seg(t, 1.05, 1.45))
            s = mix(mix(3.2, 1.8, p1), 1.0, p2)
            x = mix(mix(cx - 0.02 * U, cx - 0.05 * U, p1), X[0], p2)
            y = mix(mix(cy - 0.05 * U, yc, p1), yc, p2)
            out = over(out, (put(g, W, H, x, y, s) * min(1, p1 * 3)).astype(np.uint8))
        if 1.15 <= t < 2.3:  # chấm thành gạch trượt
            x0 = X[0] + wd.adv[0] * 0.75
            p = e_io(seg(t, 1.6, 2.0))
            back = e_io(seg(t, 2.0, 2.25))
            head = mix(x0, x0 + 0.42 * W * 0.5, p)
            tail = mix(x0, head - 0.06 * U, p)
            tail = mix(tail, head, back)
            r = max(1.5, wd.cap * 0.1)
            k = seg(t, 1.15, 1.25) * (1 - seg(t, 2.2, 2.3))
            S = 3
            im, d = sketch(W, 4 * r, S)
            yc2, fc = 1.5 * r * S, rgb(acc) + (255,)
            for x in (tail, head): d.ellipse([x * S - r * S, yc2 - r * S, x * S + r * S, yc2 + r * S], fill=fc)
            if head - tail > 0.5: d.rectangle([tail * S, yc2 - r * S, head * S, yc2 + r * S], fill=fc)
            dot = ink(im, S)
            lay = blank(W, H)
            y0 = round(yc + wd.cap * 0.3 - 1.5 * r)
            lay[max(0, y0):max(0, y0) + dot.shape[0]] = dot[:H - max(0, y0)]
            out = over(out, (lay * k).astype(np.uint8))
        for i in range(1, N):
            if wd.text[i] == " ": continue
            p = e_out(seg(t, 2.35 + 0.035 * (i - 1), 2.67 + 0.035 * (i - 1)))
            if p <= 0: continue
            dx, dy, rot, s0 = fly[i]
            g = wd.glyph(i, colors[i])
            fl = 0
            if t >= 3.2 and colors[i] == acc and n_acc:
                k = int((t - 3.2) / 0.1) % n_acc
                fl = float(i - (N - n_acc) == k) * (0.6 + 0.4 * math.sin(t * 90))
            lay = put(g, W, H, X[i] + dx * (1 - p), yc + dy * (1 - p), mix(s0, 1 + 0.05 * fl, p), None, rot * (1 - p))
            if fl > 0: lay = glow(lay, acc, wd.cap * 0.12, 0.8 * fl)
            out = over(out, (lay * min(1, p * 2.5)).astype(np.uint8))
        if 2.95 <= t < 3.2 and n_acc:  # mũ nhỏ trên chữ nhấn
            p = seg(t, 2.95, 3.2)
            xa = X[N - n_acc + min(1, n_acc - 1)]
            ya = yc - wd.cap * mix(0.9, 1.3, p)
            S = 3
            im, d = sketch(wd.cap, wd.cap * 0.6, S)
            d.line([(0.1 * wd.cap * S, 0.5 * wd.cap * S), (0.5 * wd.cap * S, 0.1 * wd.cap * S), (0.9 * wd.cap * S, 0.5 * wd.cap * S)],
                   fill=rgb(acc) + (255,), width=max(2, round(th * S * 0.7)), joint="curve")
            out = over(out, (put(ink(im, S), W, H, xa, ya, 1) * math.sin(math.pi * p)).astype(np.uint8))
        return out
    return 4.2, fn


# ------------------------------------------------------------------ chấm dội chữ: comet, capsule, bounce
def stage(a, W, H):
    """Khung 16:9 ảo của clip gốc: đơn vị dọc u, đơn vị ngang ux (khung dọc phóng to 1,6 lần nhưng không tràn mép)."""
    u = (min(W, H * 16 / 9) if W >= H else 1.6 * W) * a.scale
    return u, min(u, W)


def curve(t, T, V):
    """Đường cong trơn đi qua các mốc: T giây, V (n, d)."""
    T, V = np.asarray(T, float), np.asarray(V, float)
    V = V.reshape(len(T), -1)
    if t <= T[0]: return V[0]
    if t >= T[-1]: return V[-1]
    m = np.gradient(V, T, axis=0)
    i = int(np.searchsorted(T, t, "right")) - 1
    h = T[i + 1] - T[i]
    s = (t - T[i]) / h
    return ((2 * s ** 3 - 3 * s ** 2 + 1) * V[i] + (s ** 3 - 2 * s ** 2 + s) * h * m[i]
            + (3 * s ** 2 - 2 * s ** 3) * V[i + 1] + (s ** 3 - s ** 2) * h * m[i + 1])


def disc(W, H, x, y, r, color):
    yy, xx = np.ogrid[:H, :W]
    return solid(np.clip(r + 0.5 - np.sqrt((xx - x) ** 2 + (yy - y) ** 2), 0, 1).astype(np.float32), color)


# Số đo trên clip gốc: khung thứ i (30 khung/giây), điểm ảnh trên khung 480 x 270.
# sao chổi lượn vòng: (i, x, y so với tâm tên, góc đuôi: 90 xuống, 180 trái, 270 lên, 360 phải)
ORBIT = [(67, -244, -115, 95), (68, -233, -112, 98), (69, -224, -111, 102), (70, -207, -108, 106), (72, -158, -105, 113), (74, -93, -98, 122),
         (76, -20, -91, 130), (78, 46, -82, 139), (80, 93, -72, 143), (82, 125, -60, 149), (84, 140, -46, 154), (87, 143, -28, 156), (90, 139, 4, 176), (91, 134, 21, 190), (92, 127, 33, 205), (93, 118, 42, 218), (94, 110, 49, 228),
         (96, 95, 55, 241), (98, 88, 56, 249), (99, 87, 57, 252), (100, 70, 56, 257), (102, 36, 57, 272), (104, 6, 56, 288), (106, -22, 55, 302),
         (108, -48, 53, 317), (110, -71, 48, 328), (112, -92, 43, 338), (114, -108, 34, 346), (116, -120, 25, 350), (118, -127, 11, 355),
         (119, -129, 4, 356), (120, -127, -9, 356), (122, -119, -31, 359), (124, -105, -49, 363), (126, -87, -64, 368), (128, -65, -76, 380),
         (130, -41, -83, 396), (131, -28, -85, 411), (132, -14, -87, 433), (133, 1, -87, 451), (135, 1, -85, 451), (136, 1, -78, 451),
         (137, 1, -63, 452), (138, 1, -42, 451), (139, 2, -1, 450)]
TOSS = [15, -3, -19, -34, -47, -59, -69, -78, -86, -91, -94, -96, -97, -96, -93, -88, -81, -72, -62, -50, -38, -25, -10, 6]   # chấm tung lên, mỗi khung một số
# từng chữ theo thứ tự bật ra: (chỗ đứng x, [(i, x, y so với chân chữ, góc xoay)])
FLY = [
    (222, [(24, 233, 5, -66), (26, 237, -26, -60), (28, 238, -43, -52), (31, 237, -57, -42), (34, 230, -63, -33), (37, 223, -61, -24), (39, 223, -55, -18),
           (42, 222, -36, -9), (43, 222, -25, -5), (44, 222, -11, -3), (45, 222, 9, 0), (47, 222, 3, 0), (48, 222, -3, 0), (50, 222, 2, 0), (52, 222, 7, 0), (54, 222, -2, 0), (56, 222, 0, 0)]),
    (252, [(25, 242, -5, 110), (27, 244, -40, 80), (29, 244, -60, 58), (32, 246, -70, 38), (35, 248, -72, 28), (38, 251, -68, 20), (41, 252, -58, 15),
           (43, 252, -43, 11), (44, 252, -28, 6), (45, 252, -11, 3), (46, 252, 9, 0), (47, 252, 6, 0), (49, 252, -8, 0), (52, 252, 3, 0), (54, 252, -4, 0), (56, 252, 0, 0)]),
    (195, [(30, 242, 1, 72), (31, 241, -25, 62), (33, 233, -58, 34), (35, 225, -70, 8), (37, 210, -78, -14), (39, 190, -80, -34), (40, 182, -78, -45), (41, 176, -75, -60),
           (42, 171, -69, -68), (43, 168, -60, -81), (44, 166, -45, -91), (46, 168, -35, -94), (47, 171, -41, -82), (49, 178, -45, -59), (51, 184, -44, -36), (52, 188, -37, -22),
           (53, 191, -20, -10), (54, 195, 8, 0), (55, 195, 6, 0), (57, 195, -5, 0), (60, 195, 3, 0), (62, 195, -3, 0), (64, 195, 0, 0)]),
    (312, [(34, 246, 3, 54), (35, 246, -19, 53), (36, 247, -37, 50), (38, 252, -63, 44), (40, 258, -80, 40), (42, 264, -85, 36), (45, 279, -87, 28), (47, 290, -86, 23), (49, 299, -82, 18),
           (51, 306, -71, 13), (52, 308, -62, 11), (53, 310, -50, 8), (54, 311, -36, 5), (55, 312, -17, 2), (56, 312, 4, 0), (59, 312, -3, 0), (62, 312, 5, 0), (64, 312, -2, 0), (66, 312, 0, 0)]),
    (284, [(38, 236, 4, -77), (39, 236, -19, -76), (41, 238, -58, -62), (43, 239, -76, -50), (45, 242, -87, -41), (48, 247, -92, -30), (50, 251, -92, -13), (52, 255, -91, -1), (54, 258, -85, 4),
           (55, 259, -79, 11), (56, 260, -71, 20), (57, 261, -60, 31), (58, 261, -46, 34), (59, 261, -34, 37), (60, 262, -35, 35), (62, 265, -41, 28), (64, 271, -42, 24), (65, 275, -41, 16),
           (67, 281, -32, 12), (68, 283, -22, 9), (69, 284, -10, 6), (70, 284, 8, 0), (71, 284, 6, 0), (73, 284, -7, 0), (76, 284, 3, 0), (78, 284, -3, 0), (80, 284, 0, 0)]),
]


def comet(a, W, H):
    """Chấm sáng tung lên rơi xuống làm bật các chữ, bay một vòng quanh kéo đuôi sao chổi rồi rơi vào giữa nhuộm màu cả tên"""
    u, ux = stage(a, W, H)
    cx, cy = W / 2, H / 2
    acc = rgb(a.accent)
    deep = "#%02X%02X%02X" % tuple(round(clamp((c - 0.75 * min(acc)) / (max(acc) - 0.75 * min(acc) + 1e-6)) * max(acc) * 0.92) for c in acc)   # đậm màu hơn chấm
    tail = "#%02X%02X%02X" % tuple(round(clamp((c - 0.93 * min(acc)) / (max(acc) - 0.93 * min(acc) + 1e-6)) ** 0.6 * 255) for c in acc)   # đuôi rực và sẫm hơn chấm
    wd = Word(a.text, a.font, min(0.84 * W, 0.8 * u), 0.086 * u, 0.02)
    N, base = len(wd.text), cy + wd.cap / 2
    X, yc, r = wd.xs(cx), wd.cy(base), 0.0212 * u
    mark = logo_img(a, 0.1 * u, "#FFFFFF")
    order = sorted((i for i in range(1, N) if wd.text[i] != " "), key=lambda i: (abs(i - (N - 1) / 2), i))
    if len(order) > 2:
        late = sorted(order)[-2]   # chữ áp chót rơi sau cùng như clip gốc
        order.remove(late)
        order.append(late)
    rng = np.random.default_rng(a.seed)
    fly, used = {}, {}
    for k, i in enumerate(order):   # tên dài hơn 6 chữ: nhiều chữ chung một đường bay, lệch nhau một nhịp
        q = round(k / max(1, len(order) - 1) * 4) if len(order) > 1 else 0
        used[q] = used.get(q, -1) + 1
        slot, P = FLY[q]
        T = np.array([p[0] for p in P], float)
        back = np.array([1 - e_io(clamp((c - T[0]) / 14)) for c in T])   # từ tâm tên về chỗ đứng
        dx = np.array([p[1] for p in P]) - slot - (238 - slot) * back
        fly[i] = (T / 30 + 0.05 * used[q], np.stack([back, dx / 480, np.array([p[2] for p in P]) / 480, np.array([p[3] for p in P])], 1))
    OT = [k[0] / 30 for k in ORBIT]
    OV = [(k[1] / 480, k[2] / 480, k[3]) for k in ORBIT]

    def beam(x, y, ang, L, k, spread):
        """Đuôi: từng khúc loe dần, sáng ở đầu, tối dần ra xa; ang là hướng đuôi (độ)."""
        n, S = 56, 0.5
        s = np.linspace(0, L, n + 1)[:, None]
        c, d = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        P, wide = np.array([[x, y]]) + s * u * np.array([[c, d]]), r * (1 + spread * s)
        A, B = P + wide * np.array([[-d, c]]), P - wide * np.array([[-d, c]])
        im = np.zeros((round(H * S), round(W * S)), np.float32)
        for j in range(n - 1, -1, -1):
            s = L * j / n
            v = k * (math.exp(-max(0.0, s - 0.03) / 0.062) + 0.19 * (1 - j / n))
            cv2.fillConvexPoly(im, np.round(np.array([A[j], B[j], B[j + 1], A[j + 1]]) * S).astype(np.int32), v)
        im = cv2.GaussianBlur(im, (0, 0), max(0.6, r * 0.22 * S))
        im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LINEAR)
        im += (rng.random(im.shape, np.float32) - 0.5) / 255 * (im > 0.004)   # khử sọc ở vùng tối
        return solid(im, tail)

    def fn(t):
        out = blank(W, H)
        if t < 0.8:  # logo mờ hiện khi chấm bay qua
            k = 0.3 * seg(t, 0.1, 0.28) * (1 - seg(t, 0.6, 0.76))
            if k > 0: out = over(out, (put(mark, W, H, cx, cy, 1) * k).astype(np.uint8))
        dye = lambda i: seg(t, 4.5 + 0.09 * abs(i - (N - 1) / 2) / N, 4.63 + 0.09 * abs(i - (N - 1) / 2) / N)  # noqa: E731
        for i in range(N):
            if wd.text[i] == " ": continue
            c = "#%02X%02X%02X" % tuple(round(mix(p, q, round(dye(i) * 8) / 8)) for p, q in zip(rgb(a.color), rgb(deep)))
            g = wd.glyph(i, c)
            if i == 0:  # chữ đầu lăn vào từ bên trái
                p = seg(t, 0.8, 1.367)
                if p <= 0: continue
                hop = curve(t * 30, [46, 48, 51, 54, 57, 59, 61], [0, 5, -3, 4, -2, 3, 0])[0] / 480   # rung theo chữ bên cạnh
                out = over(out, (put(g, W, H, X[0] - 0.106 * u * (1 - p), yc + hop * u, 1, None, -175 * (1 - p)) * min(1, 0.05 + 1.2 * p)).astype(np.uint8))
                continue
            T, P = fly[i]
            if t < T[0]: continue
            back, dx, dy, rot = curve(t, T, P)
            out = over(out, put(g, W, H, X[i] + (cx - X[i]) * back + dx * u, yc + dy * u, 1, None, rot))
        if t < 0.78:
            y = cy + float(np.interp(t * 30, range(len(TOSS)), TOSS)) / 480 * u
            k = min(1, 0.35 + t * 4) * (1 - 0.7 * seg(t, 0.5, 0.76))
            out = over(out, beam(cx, y, 90, 0.08 + 0.52 * seg(t, 0.02, 0.24), k, 7.2))
            out = over(out, disc(W, H, cx, y, r * (1 - 0.5 * seg(t, 0.74, 0.78)), a.accent))
        elif 2.23 <= t < 4.64:
            x, y, ang = curve(t, OT, OV)
            k = seg(t, 2.22, 2.6) * 0.6 + 0.4
            k *= 1 - 0.6 * seg(t, 4.58, 4.64)
            out = over(out, beam(cx + x * ux, cy + y * u, ang, 0.2 + 0.6 * seg(t, 2.25, 2.6), k, mix(3.8, 7.2, seg(t, 4.3, 4.45)) + 9 * seg(t, 4.47, 4.6)))
            out = over(out, disc(W, H, cx + x * ux, cy + y * u, r, a.accent))
        return out
    return 6.0, fn


# viên thuốc: vị trí từng khung hình tới lúc hoá thành chữ
PILLS = [
    [(398, 80), (389, 59), (370, 39), (343, 24), (316, 16), (303, 16), (295, 20), (289, 33), (285, 63), (286, 92), (288, 111), (290, 130), (292, 158), (286, 192), (270, 208), (251, 213), (239, 214),
     (222, 212), (196, 200), (173, 173), (160, 128)],
    [(-10, 22), (10, 28), (22, 34), (42, 41), (67, 48), (94, 53), (119, 55), (155, 52), (197, 42), (240, 32), (286, 25), (333, 20), (365, 19), (394, 26), (421, 43), (440, 66), (452, 95), (453, 136),
     (438, 180), (390, 227), (340, 241), (300, 242), (258, 232), (222, 208), (193, 128)],
    [(226, 272), (214, 261), (201, 255), (184, 248), (172, 241), (159, 233), (148, 225), (137, 218), (128, 210), (118, 201), (110, 192), (100, 178), (88, 156), (86, 131), (102, 98), (139, 76), (175, 65),
     (206, 58), (228, 53), (262, 49), (310, 48), (380, 60), (402, 110), (366, 188), (317, 224), (267, 224), (244, 203), (234, 176), (230, 152), (228, 128)],
    [(490, 30), (470, 26), (451, 24), (422, 22), (393, 20), (357, 19), (322, 18), (283, 21), (244, 25), (200, 37), (152, 64), (136, 86), (122, 118), (124, 152), (132, 176), (150, 202), (209, 232), (270, 237),
     (315, 233), (373, 220), (408, 199), (374, 183), (316, 170), (274, 154), (260, 128)],
    [(134, 272), (139, 260), (143, 250), (149, 236), (154, 222), (161, 202), (163, 184), (153, 162), (137, 139), (125, 114), (126, 86), (144, 58), (169, 42), (207, 29), (253, 22), (291, 19), (332, 20), (380, 28),
     (410, 46), (430, 76), (438, 112), (428, 155), (400, 185), (371, 199), (336, 211), (292, 221), (242, 221), (212, 200), (250, 178), (293, 164), (298, 148), (294, 128)],
    [(478, 172), (473, 154), (468, 133), (459, 111), (441, 85), (418, 62), (395, 50), (370, 45), (359, 50), (360, 66), (371, 80), (386, 95), (399, 110), (412, 125), (424, 146), (428, 170), (412, 192), (367, 213),
     (313, 224), (259, 230), (199, 235), (143, 236), (90, 230), (52, 210), (72, 184), (118, 172), (166, 168), (213, 169), (257, 171), (299, 166), (322, 150), (326, 128)],
]
RISE = [1, -16, -31, -44, -56, -66, -74, -80, -85, -88, -90, -91, -92, -93, -93, -93, -92, -91, -89, -85, -81, -76, -69, -60, -50, -38, -23, -7, 12, 8, -2, -14, -7, -1, 5, 0, -4, -2, 0]   # chữ bật lên, treo, rơi, nhún
SPIN = [-293, -236, -185, -139, -107, -76, -56, -37, -26, -13, -7, -4, -1, 0]


def capsule(a, W, H):
    """Các viên thuốc phát sáng lượn vòng, mỗi viên hoá thành một chữ xoay bật lên rồi rơi vào chỗ, logo hiện dần bên trái"""
    u, ux = stage(a, W, H)
    cy = H / 2
    wd = Word(a.text, a.font, 0.8 * min(W, u), 0.086 * u, 0.14)
    im = logo_img(a, 0.114 * u, a.color) if a.logo else None
    gap = 0.018 * u
    full = wd.width() + (im.shape[1] + gap if im is not None else 0)
    if full > 0.9 * W:
        wd = Word(a.text, a.font, 0.9 * W - (full - wd.width()), wd.f.size, 0.14)
        full = wd.width() + (im.shape[1] + gap if im is not None else 0)
    left = W / 2 - full / 2
    X = wd.xs(0, left=W / 2 + full / 2 - wd.width())
    N, yc = len(wd.text), wd.cy(cy + wd.cap / 2)
    idx = [i for i in range(N) if wd.text[i] != " "]
    M = len(idx)
    step = min(0.56, 2.8 / max(1, M - 1))
    born = {i: 0.633 + step * k for k, i in enumerate(idx)}
    if M == 6: born = dict(zip(idx, (.633, 1.033, 1.65, 2.09, 2.8, 3.433)))   # nhịp lệch của clip gốc
    end = max(born.values())
    paths = []
    for k, i in enumerate(idx):
        P = np.array(PILLS[0 if k == 0 else 5 if k == M - 1 and M > 2 else 1 + (k - 1) % 4], float)
        P = np.stack([W / 2 + (P[:, 0] - 240) / 480 * ux, cy + (P[:, 1] - 128) / 480 * u], 1)
        P[:, 0] += (X[i] - P[-1, 0]) * np.linspace(0, 1, len(P)) ** 2
        T = born[i] - np.arange(len(P))[::-1] / 30
        TT = np.arange(T[0], T[-1] + 1e-6, 1 / 240)
        Q = np.array([curve(s, T, P) for s in TT])
        L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(Q, axis=0).T))])
        paths.append((T[0], T[-1], TT, Q, L, a.accent2 if k == 0 else a.accent))
    size, th = 0.098 * u, 0.0125 * u

    def pill(t, t0, t1, TT, Q, L, color):
        """Khúc cong thon hai đầu bám theo quỹ đạo, có quầng sáng cùng màu."""
        s1 = float(np.interp(t, TT, L))
        k = seg(t, t0, t0 + 0.06)
        wid = size * mix(1, 0.6, seg(t, t1 - 0.08, t1))
        ss = np.linspace(s1 - wid / 2, s1 + wid / 2, 25)
        px, py = np.interp(ss, L, Q[:, 0]), np.interp(ss, L, Q[:, 1])
        # chỗ quay gấp: duỗi khúc cong về gần thẳng cho khỏi gập thành móc
        ga, gb = np.interp([s1 - wid * 0.22, s1 + wid * 0.22], L, Q[:, 0]), np.interp([s1 - wid * 0.22, s1 + wid * 0.22], L, Q[:, 1])
        g = math.atan2(gb[1] - gb[0], ga[1] - ga[0])
        bend = 0.9 * clamp((math.hypot(px[-1] - px[0], py[-1] - py[0]) / wid - 0.72) / 0.2)
        x0, y0 = float(np.interp(s1, L, Q[:, 0])), float(np.interp(s1, L, Q[:, 1]))
        px, py = mix(x0 + (ss - s1) * math.cos(g), px, bend), mix(y0 + (ss - s1) * math.sin(g), py, bend)
        im1 = np.zeros((H, W), np.float32)
        S = 8
        for j in range(24):
            q = (j + 0.5) / 24
            c = max(1, round(th * math.sin(math.pi * q) ** 0.75))
            cv2.line(im1, (round(px[j] * S), round(py[j] * S)), (round(px[j + 1] * S), round(py[j + 1] * S)), 1.0, c, cv2.LINE_8, 3)
        core = cv2.GaussianBlur(im1, (0, 0), max(0.5, th * 0.26))
        x, y, w = int(px.mean()), int(py.mean()), int(size * 1.6)
        x0, x1, y0, y1 = max(0, x - w), min(W, x + w), max(0, y - w), min(H, y + w)
        halo = np.zeros_like(im1)
        if x1 > x0 and y1 > y0:
            part = im1[y0:y1, x0:x1]
            halo[y0:y1, x0:x1] = cv2.GaussianBlur(part, (0, 0), size * 0.09) * 0.75 + cv2.GaussianBlur(part, (0, 0), size * 0.3) * 2.3
        return solid(np.clip(np.maximum(core * 0.92, np.minimum(halo, 0.5)), 0, 1) * k, color)

    def fn(t):
        out = blank(W, H)
        for P in paths:
            if P[0] <= t < P[1]: out = over(out, pill(t, *P))
        if im is not None:
            k = seg(t, end + 0.17, end + 0.8)
            if k > 0: out = over(out, (put(im, W, H, left + im.shape[1] / 2, cy, 1) * k).astype(np.uint8))
        for i in idx:
            q = t - born[i]
            if q < 0: continue
            y = float(np.interp(q * 30, range(len(RISE)), RISE)) / 480
            rot = float(np.interp(q * 30, range(len(SPIN)), SPIN))
            g = wd.glyph(i, a.color)
            out = over(out, (put(g, W, H, X[i], yc + y * u, 1, None, rot) * min(1, 0.75 + q * 10)).astype(np.uint8))
        return out
    return end + 1.95, fn


# bóng nảy: mỗi khung một số, điểm ảnh trên khung 480 x 270, tính từ vạch chân lên
BLOCK = [2, 25, 43, 64, 63, 66, 67, 68, 68, 67, 66, 64, 61, 57, 50, 41, 29, 15, 19, 22, 25, 27, 30, 33, 35, 36, 38, 39] + [40] * 27 + [32, 24, 16, 8, 0]
HOP = [12, 35, 51, 66, 79, 90, 98, 106, 113, 118, 121, 124, 127, 128, 129, 130, 130, 130, 130, 129, 129, 128, 127, 125, 121, 117, 112, 105, 96, 86, 73, 59, 43, 48, 52, 55, 58, 60, 62, 63,
       64, 65, 65, 66, 66, 66, 66, 65, 65, 64, 63, 61, 58, 55, 50, 44, 37, 29, 19, 7]
ROLL = [277.5, 277, 276.5, 276, 274, 273, 271, 268.5, 266, 262, 259, 255, 250.5, 246, 240, 235.5, 229, 223, 217, 211, 206, 200, 195, 191, 187, 183, 180, 177, 175, 173, 171, 170, 169, 168.5, 168, 168, 168]
LEAP = [(168, 9), (168, 9), (168, 10), (168, 10), (168, 11), (168, 11), (168, 12), (168, 13), (168, 16), (168, 20), (168, 25), (168, 28.5), (168, 33), (169, 38), (170, 48), (172, 58), (175, 66), (179, 74), (183.5, 80),
        (188, 86), (193, 92), (199, 96), (206, 100), (212, 102), (219, 104), (227, 106), (235, 107), (243, 107), (250, 105), (258, 103), (267, 101), (275, 95), (284.5, 85), (294, 73), (304, 56), (315, 34), (326, 7)]
AWAY = [0, 0, 1, 2, 4, 6, 9, 12, 16, 21, 25, 30, 34, 38, 42, 46, 50]
COLUMN = [0, 10, 12, 18, 24, 28, 31, 33, 34, 34, 34, 34, 33, 32, 30, 26, 20, 12, 0]


def at(L, q):
    """Đọc bảng số theo khung thứ q, nội suy giữa hai khung."""
    return float(np.interp(q, range(len(L)), L))


def bounce(a, W, H):
    """Quả bóng nảy trên khối vuông, khối bẹp xuống, bóng lăn sang trái dựng từng cột màu rồi cột hạ xuống lộ chữ, bóng vọt qua tên và lăn mất"""
    u, ux = stage(a, W, H)
    wd = Word(a.text, a.font, 0.8 * min(W, u), 0.08 * u, 0.26, Path(a.font).name.lower() == "bahnschrift.ttf")
    N, cx, px = len(wd.text), W / 2, u / 480
    pitch = max(max(wd.adv) * 1.06, wd.cap * 0.94)   # mỗi chữ một ô bằng nhau để cột thẳng hàng
    pitch = min(pitch, 0.84 * min(W, u) / N)
    X = [cx + (i - (N - 1) / 2) * pitch for i in range(N)]
    base = H / 2 + wd.cap / 2
    yc, r, col, acc = wd.cy(base), 7.2 * px, rgb(a.color), rgb(a.accent)
    top = wd.cap * 1.2
    if any(unicodedata.normalize("NFD", c) != c for c in wd.text): top = max(top, wd.cap * 1.42)   # che cả dấu
    x1 = mix(X[0], X[-1], 0.81) if N > 1 else cx
    x2 = X[-1] + max(wd.adv[-1] / 2 + r * 1.3, pitch * 0.81)
    wall = x2 + 38 / 480 * ux
    ts = [2 + k / 30 for k in (0, 7, 13, 16, 22)] if N == 6 else [2 + 0.183 * min(1.0, 5 / max(1, N - 1)) * k for k in range(N - 1)]   # cột thứ k tính từ phải
    up = (ts[-1] if ts else 2.0) + 0.433   # bóng đã tới chữ đầu
    S = 2

    def ball(t):
        """Toạ độ tâm bóng."""
        if t < 59 / 30: return x1, base - max(at(HOP, t * 30) * px, r)
        if t < up:
            f = (at(ROLL, (t - 59 / 30) / (up - 59 / 30) * 36) - 168) / 109.5
            return X[0] + (x1 - X[0]) * f, base - r
        q = (t - up) * 30
        if q < 36:
            k = max(1.0, (wd.cap / px) / 29)   # chữ cao hơn clip gốc thì bóng cũng lên cao hơn
            f = (at([p[0] for p in LEAP], q) - 168) / 158
            return mix(X[0], x2, f), base - r - max(0.0, at([p[1] for p in LEAP], q) - 7) * px * k
        return x2 + at(AWAY, q - 36) / 480 * ux, base - r

    def column(q):
        return top / 34 * at(COLUMN, q * 30)

    def rect(d, x, w, h, c):
        if h * S >= 1: d.rectangle([(x - w / 2) * S, (base - h) * S, (x + w / 2) * S - 1, base * S - 1], fill=c)

    letters = [put(wd.glyph(i, a.color), W, H, X[i], yc, 1) if wd.text[i] != " " else blank(W, H) for i in range(N)]

    def fn(t):
        out = blank(W, H)
        bx, by = ball(t)
        for i in range(1, N):
            q = t - ts[N - 1 - i]
            if q < 11 / 30: continue
            y = round(base - column(q)) if q < 0.6 else H
            out[:y] = np.maximum(out[:y], letters[i][:y])
        if t >= up:  # chữ đầu lộ ra dưới bóng khi bóng đi lên
            y = max(0, round(by + r)) if (t - up) * 30 < 16 else 0
            out[y:] = np.maximum(out[y:], letters[0][y:])
        im = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        for i in range(1, N):
            k = N - 1 - i
            q = t - ts[k]
            if wd.text[i] != " " and 0 < q < 0.6: rect(d, X[i], pitch * 0.88, column(q), (col if k % 2 == 0 else acc) + (255,))
        if t < 59 / 30:
            h, w = at(BLOCK, t * 30) * px, 50 * px
            dent = max(0.0, by + r - (base - h)) if 0.95 < t < 1.2 else 0   # bóng lún xuống mặt khối
            if dent > 0:
                P = [((x1 + (j / 12 - 1) * w / 2) * S, (base - h + dent * math.cos((j / 12 - 1) * math.pi / 2) ** 2) * S) for j in range(25)]
                d.polygon(P + [((x1 + w / 2) * S, base * S), ((x1 - w / 2) * S, base * S)], fill=col + (255,))
            else: rect(d, x1, w, h, col + (255,))
        if t >= 0.03: d.ellipse([(bx - r) * S, (by - r) * S, (bx + r) * S, (by + r) * S], fill=acc + (255,))
        if wall < W and bx > wall - r: d.rectangle([wall * S, 0, W * S, H * S], fill=(0, 0, 0, 0))   # lăn khuất sau một mép vô hình
        return over(out, from_pil(im.resize((W, H), Image.LANCZOS)))
    return up + 1.2 + 0.5 + 0.9, fn


# ------------------------------------------------------------------ badge
def badge(a, W, H):
    """Nền màu hiện từ tối, sọc màu mọc từ dưới lên đẩy tấm khiên logo trồi lên, giữ rồi vệt sáng trắng quét qua"""
    U = min(W, H) * a.scale
    cx, cy = W / 2, H / 2
    bw, bh = 0.2 * U, 0.27 * U
    yb = cy + bh / 2
    stripes = [s.strip() for s in a.stripes.split(",") if s.strip()]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    rr = ((xx - cx) / (0.75 * W)) ** 2 + ((yy - cy) / (0.75 * H)) ** 2
    bg = np.clip(np.array(rgb(a.bg or "#D10A0A"), np.float32) * (1.08 - 0.55 * rr)[..., None], 0, 255)
    bg = np.concatenate([bg, np.full((H, W, 1), 255, np.float32)], 2).astype(np.uint8)
    body_rgb = rgb(a.accent)
    ink_col = "#111111" if sum(body_rgb) > 380 else "#FFFFFF"
    body_h = bh * (1 - 0.06 * len(stripes))
    lg = logo_img(a, body_h * (0.5 if a.sub else 0.62), ink_col) if a.logo else None
    mark = None
    if lg is None and a.text.strip():
        mark = Word(a.text.strip(), a.font, bw * 0.78, body_h * 0.55)
    sub = Word(a.sub, a.font, bw * 0.84, body_h * 0.16) if a.sub else None

    def card(t):
        """Thẻ khiên trong một khung riêng (cao bh, rộng bw), trả về RGBA đã nhân alpha cùng phần cửa sổ đang mở."""
        S = 3
        im, d = sketch(bw, bh, S)
        hw = bh * keys(t, [(0.2, (0.0,)), (0.27, (0.46,)), (0.8, (0.6,)), (1.12, (1.0,))])[0]
        top = bh - hw
        rise = bh * e_io(seg(t, 0.28, 1.12))
        hs = bh * mix(0.42, 0.06, e_io(seg(t, 0.55, 1.05)))
        y = bh - rise  # đỉnh băng màu trong khung thẻ
        d.rectangle([0, top * S, bw * S, bh * S], fill=(8, 8, 8, 255))
        for c in stripes:
            d.rectangle([0, y * S, bw * S, (y + hs) * S], fill=rgb(c) + (255,))
            y += hs
        d.rectangle([0, y * S, bw * S, (y + 2 * bh) * S], fill=body_rgb + (255,))
        m = Image.new("L", im.size, 0)
        dm = ImageDraw.Draw(m)
        if hw > 0.2 * bw: dm.rounded_rectangle([0, round(top * S), round(bw * S), round(bh * S)], radius=round(0.05 * bw * S), fill=255)
        elif hw > 0: dm.rectangle([0, round(top * S), round(bw * S), round(bh * S)], fill=255)
        im.putalpha(Image.fromarray(np.minimum(np.array(im.getchannel("A")), np.array(m))))
        body_top = y
        mid = body_top + body_h * (0.42 if sub else 0.5)
        if lg is not None:
            li = Image.fromarray(lg)  # nhân alpha sẵn; dán thẳng
            li = li.resize((round(li.width * S), round(li.height * S)), Image.LANCZOS)
            layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
            layer.paste(li, (round(bw * S / 2 - li.width / 2), round(mid * S - li.height / 2)))
            im = Image.alpha_composite(im, layer)
            d = ImageDraw.Draw(im)
        elif mark is not None:
            f = ImageFont.truetype(a.font, round(mark.f.size * S))
            d.text((bw * S / 2, (mid + mark.cap / 2) * S), "".join(mark.text), font=f, fill=ink_col, anchor="ms")
        if sub:
            f = ImageFont.truetype(a.font, round(sub.f.size * S))
            d.text((bw * S / 2, (body_top + body_h * 0.84) * S), "".join(sub.text), font=f, fill=ink_col, anchor="ms")
        im.putalpha(Image.fromarray(np.minimum(np.array(im.getchannel("A")), np.array(m))))
        return ink(im, S)

    def fn(t):
        k = e_out(seg(t, 0.05, 0.35))
        out = (bg * k).astype(np.uint8)
        out[..., 3] = 255
        if t >= 0.22:
            z = mix(1, 1.05, e_io(seg(t, 1.1, 3.0)))
            out = over(out, put(card(min(t, 1.2)), W, H, cx, yb - bh / 2, z))
        sw = seg(t, 2.85, 3.3)
        if 0 < sw < 1 or 3.3 <= t < 3.7:
            band = np.exp(-((xx - mix(-0.3 * W, 1.3 * W, e_in(sw))) / (0.12 * W)) ** 2) * 0.9
            flash = seg(t, 3.2, 3.32) * (1 - seg(t, 3.4, 3.7))
            al = np.clip(band * (sw < 1) + flash, 0, 1)
            out = over(out, solid(al, "#FFFFFF"))
        return out
    return 3.7, fn


# ------------------------------------------------------------------ hourglass
def hourglass(a, W, H):
    """Khung viền trắng gập từ dải ngang thành chữ X, thắt lại như đồng hồ cát để đổi cảnh, rồi mở ra kín khung; tiêu đề hiện từ bóng mờ"""
    land = W >= H
    bw, bh = (W, H) if land else (W, round(W * 9 / 16))
    bx, by = (W - bw) / 2, (H - bh) / 2
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    X, Y = np.abs(xx - W / 2), np.abs(yy - H / 2)
    inbox = ((yy >= by) & (yy < by + bh)).astype(np.float32)
    lw = max(2.0, 0.014 * bh)
    KH = [(0, (0.64, 0)), (0.12, (0.62, 0)), (0.28, (0.56, 0.2)), (0.4, (0.48, 0.45)), (0.56, (0.30, 1.0)), (0.8, (0.14, 2.0)),
          (1.04, (0.06, 3.6)), (1.24, (0.3, 5.0)), (1.4, (1.6, 6.0))]
    KV = [(0, (1.4, 0)), (0.4, (1.2, 0.02)), (0.56, (0.93, 0.12)), (0.8, (0.58, 0.42)), (1.04, (0.46, 0.55)), (1.35, (0.44, 0.42)),
          (2.0, (0.42, 0.12)), (2.5, (0.30, 0.03)), (2.75, (0.27, 0.02))]
    mid, total = 2.75, 6.4
    title = Word(a.text, a.font, bw * 0.62, bh * 0.11, 0.28) if a.text.strip() else None
    sub = Word(a.sub, a.font, bw * 0.5, bh * 0.035, 0.2) if a.sub else None

    def mask(t):
        p = t if t <= mid else max(0.0, 2 * mid - t)
        h0, A = keys(p, KH)
        w0, B = keys(p, KV)
        h0 += mix(0, 0.5, e_in(seg(t, 5.55, 6.2)))
        aH, aV = A * bh / bw, B * bw / bh
        dH = (h0 * bh / 2 + X * aH - Y) / math.sqrt(1 + aH * aH)
        dV = (w0 * bw / 2 + Y * aV - X) / math.sqrt(1 + aV * aV)
        inside = np.clip(dH + 0.5, 0, 1) * np.clip(dV + 0.5, 0, 1) * inbox
        line = (np.clip(lw - dH, 0, 1) * (dH > -0.5) * (dV > 0) + np.clip(lw - dV, 0, 1) * (dV > -0.5) * (dH > 0))
        line = np.clip(line, 0, 1) * inbox * (1 - seg(t, 6.0, 6.3))
        al = np.clip(1 - inside + line, 0, 1)
        wh = (line * 255)[..., None]  # viền trắng, đã nhân alpha
        return np.concatenate([wh, wh, wh, al[..., None] * 255], 2).astype(np.uint8)

    def head(t):
        out = blank(W, H)
        p = e_out(seg(t, 0.0, 0.7))
        for wd, yrel in ((title, 0.17), (sub, 0.86)):
            if wd is None: continue
            X0 = wd.xs(W / 2)
            base = by + bh * yrel + wd.cap / 2
            for i, x in enumerate(X0):
                if wd.text[i] == " ": continue
                g = wd.glyph(i, a.color)
                if p < 1:  # bóng mờ nhiều lớp nhập vào nhau
                    for k in range(4):
                        s = 1 + (k + 1) * 0.09 * (1 - p)
                        out = over(out, (put(g, W, H, W / 2 + (x - W / 2) * s, wd.cy(base), s) * (0.22 * (1 - p))).astype(np.uint8))
                out = over(out, (put(g, W, H, x, wd.cy(base), 1) * p).astype(np.uint8))
        if p < 1: out = cv2.GaussianBlur(out, (0, 0), max(0.1, 0.012 * bh * (1 - p)))
        return out
    return total, mid, mask, head


MODES = {"spin": spin, "flip": flip, "swoop": swoop, "badge": badge, "hourglass": hourglass, "comet": comet, "capsule": capsule, "bounce": bounce}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("mode", choices=[*MODES, "list"])
    p.add_argument("text", nargs="?", default="", help="tên thương hiệu; flip: dấu | chia hai bên logo")
    common(p)
    p.add_argument("--logo", help="PNG đã tách nền (flip, badge, comet, capsule)")
    p.add_argument("--tag", default="", help="spin: chữ trên nhãn nhỏ")
    p.add_argument("--tagcolor", default="#111111", help="spin: màu chữ trên nhãn")
    p.add_argument("--blades", type=int, default=8, help="spin: số cánh quạt, 3-16")
    p.add_argument("--sub", default="", help="badge: chữ dưới logo; hourglass: dòng nhỏ phía dưới")
    p.add_argument("--stripes", default="#009246,#FFFFFF,#CE2B37", help="badge: các sọc trên đầu khiên")
    p.add_argument("--clips", help="hourglass: ảnh/ clip, cách nhau bằng dấu phẩy; cảnh 2 hiện sau chỗ thắt")
    p.add_argument("--photo", help="ảnh hoặc clip làm cảnh phía sau (trừ badge, hourglass)")
    p.add_argument("--start", type=float, default=0, help="clip: lấy từ giây thứ mấy")
    p.add_argument("--focus", type=float, default=0.5)
    p.add_argument("--bg", help="màu nền; badge: màu nền đỏ")
    p.add_argument("--color", help="màu chữ: trắng; capsule: đen")
    p.add_argument("--accent", help="swoop: màu nhấn cam; flip: màu loé; badge: màu thân khiên; comet, capsule, bounce: màu chấm")
    p.add_argument("--accent2", default="#9050FA", help="capsule: màu viên đầu tiên")
    p.add_argument("--flare", default="#9FC8FF", help="spin: quầng của vệt loé đầu")
    p.add_argument("--scale", type=float, default=1.0, help="to nhỏ cả khối, 0.5-1.8")
    p.add_argument("--font")
    p.add_argument("--seed", type=int, default=3)
    p.add_argument("--dur", type=float, help="kéo dài thêm: giữ khung cuối")
    p.add_argument("--speed", type=float, default=1.0)
    p.add_argument("--blur", type=int, default=1, help="số khung con nhoè chuyển động")
    a = p.parse_args()
    if a.mode == "list":
        for k, f in MODES.items(): print(f"{k:<10}{f.__doc__.splitlines()[0]}")
        return
    if a.mode not in ("badge", "hourglass") and not a.text.strip(): die("chưa có chữ")
    if a.mode == "badge" and not (a.text.strip() or a.logo): die("badge cần chữ hoặc --logo")
    if a.mode == "hourglass" and not a.clips: die("hourglass cần --clips")
    a.font = a.font or {"hourglass": SERIF, "bounce": HIGH}.get(a.mode, SANS)
    a.text = " ".join(unicodedata.normalize("NFC", a.text).split()) if a.mode in ("comet", "capsule", "bounce") else a.text
    a.color = a.color or ("#0B0B0B" if a.mode == "capsule" else "#FFFFFF")
    if not Path(a.font).is_file(): a.font = FONT
    if not 3 <= a.blades <= 16: die("--blades từ 3 đến 16")
    if not 0.5 <= a.scale <= 1.8: die("--scale từ 0.5 đến 1.8")
    if a.speed <= 0: die("--speed phải lớn hơn 0")
    a.accent = a.accent or ACCENT.get(a.mode, "#FFFFFF")
    mov = a.out and Path(a.out).suffix.lower() == ".mov"
    if mov and a.mode in ("badge", "hourglass"): die(f"{a.mode} kín khung: xuất .mp4 hoặc --capcut")
    if mov and (a.photo or a.bg): die(".mov là nền trong suốt, bỏ --photo, --bg")
    sh = show_from(a, f"logo {a.mode}")
    W, H = sh.W, sh.H
    if a.mode == "hourglass":
        dur, mid, mask, head = hourglass(a, W, H)
        total = sh.snap(max(a.dur or 0, dur / a.speed))
        cut = sh.snap(mid / a.speed)
        files = [s.strip() for s in a.clips.split(",") if s.strip()]
        for i, (t0, d) in enumerate(((0, cut), (cut, total - cut)) if len(files) > 1 else ((0, total),)):
            if Path(files[i]).suffix.lower() not in IMG and media_dur(files[i]) - a.start < d - 0.05:
                print(f"  cảnh báo: {Path(files[i]).name} còn {media_dur(files[i]) - a.start:.2f}s, cảnh cần {d:.2f}s: MP4 giữ khung cuối, CapCut sẽ báo lỗi")
            c = Clip(files[i], W, H, sh.fps, a.start, d, a.focus)
            sh.scenes.append(Layer(f"canh{i + 1}", t0, d, c.at, src=files[i], src_in=a.start))
        sh.overlays.append(Layer("khung", 0, total, lambda t: mask(clamp(t * a.speed, 0, dur))))
        if a.text.strip() or a.sub:
            sh.overlays.append(Layer("tieu-de", 0, total, lambda t: head(clamp(t * a.speed, 0, dur))))
        deliver(sh, a)
        return
    dur, fn = MODES[a.mode](a, W, H)
    draw = lambda t: blur_time(lambda u: fn(clamp(u * a.speed, 0, dur - 1e-3)), t, 0.6 / sh.fps, a.blur)  # noqa: E731
    total = sh.snap(max(a.dur or 0, dur / a.speed))
    if a.mode == "badge":
        sh.scenes.append(Layer("khien", 0, total, draw))
    else:
        if a.photo:
            c = Clip(a.photo, W, H, sh.fps, a.start, total, a.focus)
            sh.scenes.append(Layer("canh", 0, total, c.at, src=a.photo, src_in=a.start))
        else:
            flat = blank(W, H, a.bg or ("#FFFFFF" if a.mode == "capsule" else "#000000"))
            sh.scenes.append(Layer("nen", 0, total, lambda t: flat, still=True))
        sh.overlays.append(Layer(a.mode, 0, total, draw))
    if mov:
        sh.pipe(a.out, round(total * sh.fps), draw, True)
        print(f"Xong: {a.out} ({total:.2f}s, nền trong suốt). Đưa vào overlays[] của capkit.py")
        a.out = None
    deliver(sh, a)


if __name__ == "__main__":
    main()
