"""Video quảng cáo sản phẩm kiểu đồ hoạ chuyển động, 16,5 giây, từ một ảnh PNG tách nền và vài câu chữ.

    python adkit.py --product ly.png --brand "PHỐ NHỎ" --hook "BUỒN|NGỦ?" --need "NGHỈ|MỘT|CHÚT" --ask "CÀ PHÊ?" \\
                    --title "LÀM MỘT NGỤM" --sub "TỈNH CẢ NGÀY!" --cta "CÒN CHỜ GÌ NỮA?|GHÉ PHỐ NHỎ|NGAY HÔM NAY" --size 1920x1080 --sheet xem.jpg --draft
    python adkit.py ... --accent "#FFB000" --dark "#5A2D16" --prop hat.png --music nhac.mp3 --out quang-cao.mp4
    python adkit.py ... --capcut du-an/ --name "Quang cao ca phe"

Dấu | ngắt dòng. Mốc thời gian: xem references/moc-thoi-gian.md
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
from PIL import Image, ImageDraw, ImageFilter, ImageFont  # noqa: E402
from layerkit import cv2  # noqa: E402  (báo cách cài nếu thiếu)
from layerkit import (FONT, Layer, blank, clamp, common, cover, deliver, die, e_io, e_out, fade, from_pil, load, mix, over,  # noqa: E402
                      place, rgb, seg, show_from)

NARROW = "C:/Windows/Fonts/bahnschrift.ttf"   # bản Bold Condensed: đậm, hẹp, đủ dấu tiếng Việt (Impact của Windows thiếu Ộ, Ủ, Ỉ...)
WHIP, WALL, END = 10.77, 12.35, 16.5


def q_out(p): return 1 - (1 - p) ** 2


def keys(t, ks):
    """Nội suy mượt qua các mốc (giây, giá trị...); ngoài khoảng thì giữ giá trị đầu/ cuối."""
    T = [k[0] for k in ks]
    if t <= T[0]: return ks[0][1:]
    if t >= T[-1]: return ks[-1][1:]
    i = next(i for i in range(len(T) - 1) if t < T[i + 1])
    p = (t - T[i]) / (T[i + 1] - T[i])
    out = []
    for c in range(1, len(ks[0])):
        v = [k[c] for k in ks]
        def slope(j):
            if j in (0, len(v) - 1): return 0.0
            a, b = (v[j] - v[j - 1]) / (T[j] - T[j - 1]), (v[j + 1] - v[j]) / (T[j + 1] - T[j])
            return 0.0 if a * b <= 0 else 2 * a * b / (a + b)   # không vọt lố
        d = T[i + 1] - T[i]
        out.append((2 * p ** 3 - 3 * p ** 2 + 1) * v[i] + (p ** 3 - 2 * p ** 2 + p) * d * slope(i)
                   + (3 * p ** 2 - 2 * p ** 3) * v[i + 1] + (p ** 3 - p ** 2) * d * slope(i + 1))
    return out


# ------------------------------------------------------------------ chữ
def face(path, size):
    f = ImageFont.truetype(path, size)
    if Path(path).name.lower() == "bahnschrift.ttf": f.set_variation_by_name("Bold Condensed")
    return f


def missing(path, text):
    """Các chữ font không có (sẽ hiện ô vuông)."""
    f = face(path, 60)
    nd = bytes(f.getmask("\uffff"))
    return sorted({c for c in text if not c.isspace() and bytes(f.getmask(c)) == nd})


def lines(s): return [x.strip() for x in unicodedata.normalize("NFC", s).split("|") if x.strip()]


def fit(font, rows, size, width):
    """Cỡ chữ lớn nhất không quá size mà dòng dài nhất vẫn lọt width."""
    w = max(face(font, 200).getlength(r) for r in rows) / 200
    return max(8, round(min(size, width / max(w, 0.01))))


class Row:
    """Một dòng chữ đã vẽ. put(): đặt mép trái và chân chữ đúng toạ độ."""

    def __init__(self, text, font, size, color):
        f = face(font, size)
        self.pad, (self.asc, self.desc) = round(size * 0.35), f.getmetrics()
        self.w, self.cap = f.getlength(text), -f.getbbox("H", anchor="ls")[1]
        im = Image.new("RGBA", (round(self.w) + 2 * self.pad, self.asc + self.desc + 2 * self.pad), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((self.pad, self.pad + self.asc), text, font=f, fill=color, anchor="ls", stroke_width=int(size * 0.022 + 0.3), stroke_fill=color)
        self.im = from_pil(im)

    def put(self, out, x, base, k=1.0):
        return paste(out, self.im, x - self.pad, base - self.asc - self.pad, k)


def paste(out, im, x, y, k=1.0):
    """Dán ảnh đã nhân alpha vào khung ở góc (x, y), lệch dưới một điểm ảnh vẫn mượt."""
    H, W = out.shape[:2]
    x0, y0 = math.floor(x), math.floor(y)
    fx, fy = x - x0, y - y0
    if fx > 0.02 or fy > 0.02:
        im = cv2.warpAffine(im, np.float32([[1, 0, fx], [0, 1, fy]]), (im.shape[1] + 1, im.shape[0] + 1))
    h, w = im.shape[:2]
    a, b, c, d = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if a >= c or b >= d or k <= 0: return out
    out[b:d, a:c] = over(out[b:d, a:c], fade(im[b - y0:d - y0, a - x0:c - x0], k))
    return out


def ring_text(d, cx, cy, r, text, font, size, color, top):
    """Chữ uốn theo vòng tròn, top: nửa trên."""
    f = face(font, size)
    adv = [f.getlength(c) * 1.06 for c in text]
    ang = -sum(adv) / 2 / r
    for ch, w in zip(text, adv):
        m = ang + w / 2 / r
        ang += w / r
        g = Image.new("RGBA", (size * 3, size * 3), (0, 0, 0, 0))
        ImageDraw.Draw(g).text((size * 1.5, size * 1.5), ch, font=f, fill=color, anchor="mm", stroke_width=int(size * 0.022 + 0.3), stroke_fill=color)
        g = g.rotate(-math.degrees(m) if top else math.degrees(m), resample=Image.BICUBIC)
        x, y = cx + r * math.sin(m), cy + (-r if top else r) * math.cos(m)
        d.paste(g, (round(x - size * 1.5), round(y - size * 1.5)), g)


# ------------------------------------------------------------------ vật vẽ sẵn
def bean(color, n=420):
    """Hạt cà phê: thân bầu dục có sáng tối, rãnh cong ở giữa."""
    y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n * 2 - 1
    r = np.sqrt((x / 0.66) ** 2 + (y / 0.95) ** 2)
    al = np.clip((1 - r) * n / 3, 0, 1)
    z = np.sqrt(np.clip(1 - r ** 2, 0, 1))
    li = 0.45 + 0.75 * np.clip(-0.45 * x / 0.66 - 0.45 * y / 0.95 + 0.77 * z, 0, 1) ** 1.5
    c = 0.09 * np.sin(y * 3.4)
    groove = np.exp(-((x - c) / 0.055) ** 2) * np.clip((0.93 - np.abs(y)) * 8, 0, 1)
    lip = np.exp(-((x - c - 0.12) / 0.05) ** 2) * np.clip((0.85 - np.abs(y)) * 5, 0, 1)
    rng = np.random.default_rng(4)
    grain = cv2.GaussianBlur(rng.normal(0, 1, (n, n)).astype(np.float32), (0, 0), 3, sigmaY=9) * 0.35
    li = (li + grain * 0.35) * (1 - 0.8 * groove) + 0.22 * lip
    col = np.clip(np.array(rgb(color), np.float32) * 1.15 * li[..., None], 0, 255)
    return np.dstack([col * al[..., None], al * 255]).astype(np.uint8)


def ball(color, n=420):
    """Viên tròn bóng, dùng khi sản phẩm không liên quan tới hạt."""
    y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n * 2 - 1
    r = np.sqrt(x ** 2 + y ** 2) / 0.9
    al, z = np.clip((1 - r) * n / 3, 0, 1), np.sqrt(np.clip(1 - r ** 2, 0, 1))
    li = 0.4 + 0.8 * np.clip(-0.4 * x - 0.5 * y + 0.75 * z, 0, 1)
    hi = np.exp(-(((x + 0.32) / 0.16) ** 2 + ((y + 0.4) / 0.12) ** 2))
    col = np.clip(np.array(rgb(color), np.float32) * li[..., None] + 190 * hi[..., None], 0, 255)
    return np.dstack([col * al[..., None], al * 255]).astype(np.uint8)


def splash(w, color, seed):
    """Cú té: thân chất lỏng ở góc phải dưới, toả các lưỡi cong nhọn đầu và giọt văng, có bóng khối."""
    w = round(w)
    M, rng = Image.new("L", (w, w), 0), np.random.default_rng(seed)
    d = ImageDraw.Draw(M)
    ox, oy = w * 0.62, w * 1.12
    d.ellipse([w * 0.12, w * 0.8, w * 1.25, w * 1.5], fill=255)
    for ang, ln, wd, bend in ((-176, 0.60, 0.075, 0.25), (-160, 0.62, 0.07, 0.35), (-143, 0.70, 0.085, 0.3), (-124, 0.66, 0.07, 0.35), (-108, 0.86, 0.09, 0.3),
                              (-92, 0.70, 0.075, 0.3), (-76, 0.98, 0.10, 0.25), (-62, 0.84, 0.085, 0.2), (-50, 1.12, 0.12, 0.12)):
        for i in range(90):
            s = i / 89
            a1 = math.radians(ang) - bend * (s ** 2) + 0.05 * math.sin(s * 9 + ang)
            r = w * (wd * 1.5 * (1 - s) ** 1.15 + 0.006 + 0.016 * math.exp(-((s - 0.985) / 0.03) ** 2))
            x, y = ox + ln * w * s * math.cos(a1), oy + ln * w * s * math.sin(a1)
            d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    for _ in range(12):
        a0, r1, r = math.radians(rng.uniform(-165, -50)), w * rng.uniform(0.75, 1.02), w * rng.uniform(0.004, 0.015)
        x, y = ox + r1 * math.cos(a0), oy + r1 * math.sin(a0)
        d.ellipse([x - r, y - r * 1.2, x + r, y + r * 1.2], fill=255)
    m = np.asarray(M.filter(ImageFilter.GaussianBlur(w * 0.006)), np.float32) / 255
    al = np.clip((m - 0.5) * w * 0.015 + 0.5, 0, 1)
    y, x = np.mgrid[0:w, 0:w].astype(np.float32) / w
    th, rr = np.arctan2(y - oy / w, x - ox / w), np.hypot(y - oy / w, x - ox / w)
    folds = np.sin(th * 21 + 5 * rr + 1.5 * np.sin(rr * 14)) * 0.5 + np.sin(th * 9 - 7 * rr) * 0.5   # nếp chảy từ gốc ra ngọn
    dt = cv2.distanceTransform((al > 0.5).astype(np.uint8), cv2.DIST_L2, 5) / w
    dome = np.sqrt(np.clip(dt / 0.05, 0, 1))
    hgt = cv2.GaussianBlur((dome * 0.05 + folds * 0.011 * dome).astype(np.float32), (0, 0), w * 0.008)
    gx, gy = np.gradient(hgt, axis=1) * w, np.gradient(hgt, axis=0) * w
    nz = 1 / np.sqrt(gx ** 2 + gy ** 2 + 0.6)
    li = 0.42 + 0.55 * np.clip((-0.5 * -gx - 0.6 * -gy + 0.75) * nz, 0, 1.2)
    hi = np.clip((-0.45 * -gx - 0.65 * -gy + 0.8) * nz - 0.93, 0, 1) * 2.2
    k = np.clip((x * 1.5 - 0.35 + 0.12 * folds), 0, 1)[..., None]
    col = np.clip((np.array([248, 246, 243]) * (1 - k) + np.array(rgb(color)) * k) * np.clip(li, 0.55, 1.08)[..., None] + 90 * hi[..., None], 0, 255)
    return np.dstack([col * al[..., None], al * 255]).astype(np.uint8)


def shrink(im, w=None, h=None):
    k = min(w / im.shape[1] if w else 9e9, h / im.shape[0] if h else 9e9)
    return cv2.resize(im, (max(1, round(im.shape[1] * k)), max(1, round(im.shape[0] * k))), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)


def crop(im):
    """Bỏ viền trong suốt quanh vật."""
    ys, xs = np.where(im[..., 3] > 8)
    return im[ys.min():ys.max() + 1, xs.min():xs.max() + 1] if len(ys) else die("ảnh PNG trống")


def silhouette(im, color):
    al = im[..., 3:4].astype(np.float32)
    return np.concatenate([al * np.array(rgb(color), np.float32) / 255, al], 2).astype(np.uint8)


def vignette(W, H, color, lo=0.58, hi=1.5):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((x / W - 0.5) * 2) ** 2 + ((y / H - 0.5) * 2) ** 2)
    s = np.clip((r - lo) / (hi - lo), 0, 1)
    c = np.array(rgb(color), np.float32) * (1 - s * s * (3 - 2 * s))[..., None]
    return np.dstack([c, np.full((H, W), 255, np.float32)]).astype(np.uint8)


# ------------------------------------------------------------------ bài quảng cáo
class Ad:
    def __init__(self, a, W, H):
        self.a, self.W, self.H, self.wide = a, W, H, W >= H
        U = self.U = W if self.wide else H * 0.62   # đơn vị cỡ chữ, cỡ vật
        f, D, K = a.font, a.dark, a.ink
        self.white = blank(W, H, "#FFFFFF")
        self.brown = blank(W, H, D)
        self.bg = vignette(W, H, a.accent)
        self.prod = crop(load(a.product, keep=True))
        if a.prop in ("bean", "ball"): self.prop = (bean if a.prop == "bean" else ball)(D)
        else: self.prop = crop(load(a.prop, keep=True))
        self.prop = shrink(self.prop, h=0.19 * U, w=0.19 * U)
        self.icon = crop(load(a.icon, keep=True)) if a.icon else silhouette(self.prod, K)
        self.icon = shrink(self.icon, w=0.36 * U, h=0.36 * U)
        half = (0.44 if self.wide else 0.84) * W
        def page(s, last):
            r = lines(s)
            z = fit(f, r, (0.088 if self.wide else 0.13) * U, half * 0.86)
            return [Row(x, f, z, K if i == len(r) - 1 else D) for i, x in enumerate(r)] if last else [Row(x, f, z, "#FFFFFF") for x in r]
        self.p1, self.p2, self.p3, self.p3w = page(a.hook, 1), page(a.need, 1), page(a.ask, 1), page(a.ask, 0)
        # tiêu đề: từng chữ cái
        t = " ".join(lines(a.title))
        z = fit(f, [t], (0.128 if self.wide else 0.17) * U, (0.55 if self.wide else 0.88) * W)
        self.g, x = [], 0.0
        ff = face(f, z)
        for ch in t:
            if ch != " ": self.g.append((x, Row(ch, f, z, D), Row(ch, f, z, K)))
            x += ff.getlength(ch)
        self.tx = (0.47 if self.wide else 0.5) * W
        self.tw, self.cap = x, -ff.getbbox("H", anchor="ls")[1]
        self.sub = Row(" ".join(lines(a.sub)), f, fit(f, [" ".join(lines(a.sub))], 0.056 * U, self.tw * 0.92), D) if a.sub.strip() else None
        self.mark = self.brand(D)
        self.liquid = splash(0.52 * U, a.splash, 5) if a.splash != "none" else None
        self.cta = [Row(x, f, fit(f, lines(a.cta), (0.047 if self.wide else 0.078) * U, (0.42 if self.wide else 0.8) * W), D) for x in lines(a.cta)]
        # vị trí theo khung
        self.pc = (0.735 * W, 0.58 * H) if self.wide else (0.5 * W, 0.56 * H)
        self.hero = shrink(self.prod, h=(0.31 if self.wide else 0.46) * U, w=(0.30 if self.wide else 0.42) * U)
        self.cards = self.make_cards()
        s = np.interp(np.arange(0, 2.2, 0.01), [0, 0.04, 0.7, 1.05, 1.23, WALL - WHIP, 2.2], [0, 0.3, 3.68, 3.97, 4.25, 5, 5]).astype(np.float32)
        s = np.convolve(np.pad(s, 8, "edge"), np.hanning(19)[1:-1] / np.hanning(19)[1:-1].sum(), "valid")
        self.roll = s

    # ---- mảnh ghép
    def brand(self, color):
        a, U = self.a, self.U
        name = Row(a.brand, a.font, fit(a.font, [a.brand], 0.026 * U, 0.17 * U), color)
        if a.logo: top = shrink(crop(load(a.logo, keep=True)), w=0.13 * U, h=0.09 * U)
        else:  # không có logo: vòng bầu dục và chữ đầu
            w, h, S = 0.125 * U, 0.082 * U, 3
            im = Image.new("RGBA", (round(w * S), round(h * S)), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            for k, lw in ((0, 0.0032), (0.007 * U * S, 0.0014)):
                d.ellipse([k + 2, k + 2, w * S - k - 3, h * S - k - 3], outline=color, width=max(1, round(lw * U * S)))
            ini = "".join(x[0] for x in a.brand.split())[:3]
            d.text((w * S / 2, h * S / 2), ini, font=face(a.font, round(h * S * 0.5)), fill=color, anchor="mm")
            top = from_pil(im.resize((round(w), round(h)), Image.LANCZOS))
        gap = round(0.022 * U)
        w = round(max(top.shape[1], name.w) + 4)
        out = np.zeros((top.shape[0] + gap + name.cap + round(0.012 * U), w, 4), np.uint8)
        paste(out, top, (w - top.shape[1]) / 2, 0)
        name.put(out, (w - name.w) / 2, top.shape[0] + gap + name.cap - 1)
        return out

    def make_cards(self):
        """Năm thẻ quảng cáo nhỏ cho đoạn vuốt nhanh và bức tường cuối; ảnh của người dùng thay lần lượt."""
        a, f = self.a, self.a.font
        w, h = (round(self.W), round(self.W * 9 / 16))
        own = [cover(load(p.strip()), w, h, 0.5) for p in a.cards.split(",") if p.strip()] if a.cards else []
        for c in own: c[..., 3] = 255
        t, light = " ".join(lines(a.title)), "#FFFFFF"
        soft = "#%02X%02X%02X" % tuple(round(mix(c, 255, 0.38)) for c in rgb(a.accent))
        pale = "#%02X%02X%02X" % tuple(round(mix(c, 255, 0.72)) for c in rgb(a.dark))

        def stack(c, rows, cols, cx, cy, size, width):
            z = fit(f, rows, size, width)
            R = [Row(x, f, z, k) for x, k in zip(rows, cols)]
            y = cy - (len(R) - 1) * z * 0.56 + R[0].cap / 2
            for r in R:
                r.put(c, cx - r.w / 2, y)
                y += z * 1.12
            return c

        def ask():
            r = lines(a.hook)
            return stack(vignette(w, h, a.accent, 0.95, 1.9), r, [light] * (len(r) - 1) + [a.dark], w / 2, h / 2, h * 0.36, w * 0.8)

        def need():
            c = blank(w, h, pale)
            for x, y, s, r in ((0.05, 0.1, 1.7, 40), (0.95, 0.75, 2.2, -30), (0.12, 0.9, 0.7, 80), (0.8, 0.12, 0.6, 10), (0.55, 0.92, 0.45, 60)):
                c = over(c, place(self.prop, w, h, x * w, y * h, s * 0.26 * h / self.prop.shape[0] * 1.6, r))
            r = lines(a.need)
            return stack(c, r, [light] * len(r), w / 2, h / 2, h * 0.25, w * 0.7)

        def ring():
            c = Image.new("RGBA", (w, h), (*rgb(soft), 255))
            z = round(h * 0.17)
            r = h * 0.36
            arc = face(f, 100).getlength(t) * 1.06 / 100
            zt = round(min(z, 2.5 * r / max(arc, 0.1)))
            ring_text(c, w / 2, h / 2, r, t, f, zt, a.ink, True)
            ring_text(c, w / 2, h / 2, r, a.brand, f, round(min(z * 0.7, 2.0 * r / max(face(f, 100).getlength(a.brand) * 1.06 / 100, 0.1))), a.ink, False)
            d = ImageDraw.Draw(c)
            q = h * 0.21
            for i in range(3): d.arc([w / 2 - q - i, h / 2 - q + i, w / 2 + q - i, h / 2 + q + i], 20 + 50 * i, 330 + 20 * i, fill=(*rgb(a.dark), 255), width=max(2, round(h * 0.008)))
            p = shrink(self.prod, h=h * 0.27, w=h * 0.27)
            return paste(from_pil(c), p, w / 2 - p.shape[1] / 2, h / 2 - p.shape[0] / 2)

        def shot():
            c = vignette(w, h, a.accent, 1.0, 2.6)
            p = shrink(self.prod, h=h * 0.78, w=w * 0.34)
            c = paste(c, p, w * 0.24 - p.shape[1] / 2, h * 0.5 - p.shape[0] / 2)
            r = lines(a.title) if "|" in a.title else [" ".join(x) for x in np.array_split(t.split(), min(3, len(t.split())))]
            return stack(c, r, [a.ink] * len(r), w * 0.66, h / 2, h * 0.24, w * 0.52)

        def wave():
            c = np.asarray(blank(w, h, "#FBF6EC")).copy()
            x = np.arange(w)
            yy = h * (0.55 + 0.16 * np.sin(x / w * 5.2 + 0.6))
            c[np.mgrid[0:h, 0:w][0] > yy[None, :]] = (*rgb(a.dark), 255)
            stack(c, [a.brand], [a.ink], w * 0.42, h * 0.24, h * 0.26, w * 0.7)
            return stack(c, [t], [light], w * 0.55, h * 0.84, h * 0.14, w * 0.8)
        made = [ask, need, shot, wave]
        out = [own[i] if i < len(own) else m() for i, m in enumerate(made)]
        return out + [ring()] + own[len(made):]

    # ---- thời gian
    def off(self, t):
        """Tấm màu lệch bao nhiêu phần khung: -0,5 phủ nửa đầu, 0 kín, 0,5 phủ nửa sau."""
        if t < 2.45: return -0.5 * q_out(seg(t, 0.12, 0.84))
        if t < 5.8: return -0.5 + seg(t, 2.45, 3.27) ** 2
        return 0.5 * (1 - q_out(seg(t, 5.8, 6.95)))

    def back(self, t):
        W, H = self.W, self.H
        base = self.brown if 4.03 <= t < 4.45 else self.white
        o = round(self.off(t) * (W if self.wide else H))
        if o == 0: return self.bg
        out = base.copy()
        if self.wide:
            if o < 0: out[:, :W + o] = self.bg[:, -o:]
            else: out[:, o:] = self.bg[:, :W - o]
        elif o < 0: out[:H + o] = self.bg[-o:]
        else: out[o:] = self.bg[:H - o]
        return out

    def clip(self, out, t):
        """Chữ trên nền trắng bị tấm màu che."""
        o = round(self.off(t) * (self.W if self.wide else self.H))
        n = (self.W if self.wide else self.H) + o if o <= 0 else o
        s = slice(0, max(0, n)) if o <= 0 else slice(max(0, n), None)
        if self.wide: out[:, s] = 0
        else: out[s] = 0
        return out

    def block(self, rows, second, t, t0, i0, i1):
        """Khối chữ trong nửa trắng: chui ra từ mép tấm màu, các dòng so le rồi thẳng hàng."""
        W, H, U = self.W, self.H, self.U
        out = blank(W, H)
        w, z = max(r.w for r in rows), rows[0].cap
        if self.wide: cx, cy = (0.25 if second else 0.75) * W, 0.5 * H
        else: cx, cy = 0.5 * W, (0.25 if second else 0.75) * H
        pitch = z * (1.33 if all(ord(c) < 128 for r in lines(self.a.hook + "|" + self.a.need) for c in r) else 1.62)   # chữ có dấu cần dòng thưa hơn
        p, q = e_out(seg(t, t0, t0 + 0.65)), 1 - e_io(seg(t, i0, i1))
        x = cx - w / 2 + (-1 if not second else 1) * 0.17 * U * (1 - p)
        y = cy - (len(rows) - 1) * pitch / 2 + z / 2
        for i, r in enumerate(rows):
            r.put(out, x + 0.045 * U * i * q + (0.03 * U * q if second else 0), y + i * pitch)
        return out

    def words(self, t):
        if t < 3.02: return self.clip(self.block(self.p1, False, t, 0.3, 0.95, 2.1), t)
        if t < 4.03: return self.clip(self.block(self.p2, True, t, 3.0, 3.3, 3.75), t)
        return self.clip(self.block(self.p3w if t < 4.45 else self.p3, True, 99, 0, 0, 1), t)

    PROPS = [  # (từ giây, đến giây, [(giây, dọc trục, ngang trục, cỡ, xoay)])
        (0.1, 6.5, [(0.1, -0.06, 0.24, 1, 82), (0.42, 0.21, 0.27, 1, 112), (0.75, 0.42, 0.24, 1, 145), (1.0, 0.465, 0.23, 1, 162), (2.4, 0.485, 0.25, 1, 178),
                    (3.0, 0.81, 0.25, 1, 200), (3.27, 0.955, 0.23, 1, 218), (5.75, 0.965, 0.25, 1, 226), (6.4, 1.2, 0.27, 1, 250)]),
        (0.1, 6.5, [(0.1, -0.04, 0.8, 0.44, 70), (0.42, 0.2, 0.8, 0.44, 92), (0.95, 0.35, 0.78, 0.44, 125), (2.45, 0.385, 0.8, 0.44, 145), (3.0, 0.81, 0.78, 0.44, 95),
                    (3.27, 0.985, 0.79, 0.44, 140), (5.75, 0.99, 0.8, 0.44, 150), (6.4, 1.2, 0.8, 0.44, 170)]),
        (0.8, 2.75, [(0.8, 0.46, 0.71, 0.22, 90), (0.95, 0.52, 0.71, 0.22, 105), (2.45, 0.57, 0.72, 0.22, 120), (2.75, 0.53, 0.73, 0.22, 130)]),
        (0.45, 4.03, [(0.45, -0.07, 0.55, 0.85, 200), (1.0, -0.005, 0.56, 0.85, 195), (2.3, 0.0, 0.57, 0.85, 190), (2.5, 0.09, 0.57, 0.85, 235), (2.8, 0.27, 0.58, 0.85, 270),
                      (3.07, 0.43, 0.6, 0.85, 300), (3.27, 0.52, 0.6, 0.85, 322), (4.03, 0.53, 0.61, 0.85, 326)]),
        (3.1, 6.0, [(3.1, 0.46, 0.8, 0.24, 20), (3.27, 0.41, 0.83, 0.24, 40), (5.6, 0.41, 0.84, 0.24, 50), (6.0, 0.44, 1.1, 0.24, 70)]),
    ]

    def props(self, t):
        W, H = self.W, self.H
        out = blank(W, H)
        for a0, a1, ks in self.PROPS:
            if not a0 <= t < a1: continue
            u, v, s, r = keys(t, ks)
            x, y = (u, v) if self.wide else (v, u)
            out = over(out, place(self.prop, W, H, x * W, y * H, s, r))
        return out

    def sign(self, t):
        """Hình ở giữa tấm màu: đứng nhỏ, lắc rồi phóng to, thu lại."""
        W, H = self.W, self.H
        s, r = keys(t, [(4.03, 0.56, 0), (4.78, 0.56, 0), (4.87, 0.72, 30), (4.93, 0.85, 33), (5.0, 1.0, 0), (5.27, 1.02, 0), (5.4, 0.56, 0), (9, 0.56, 0)])
        o = self.off(t) - 0.5
        x, y = (0.73 + o * -0.55, 0.5) if self.wide else (0.5, 0.74 - o * 0.55)
        return place(self.icon, W, H, x * W, y * H, s, r)

    def headline(self, t):
        W, H = self.W, self.H
        out = blank(W, H)
        x0 = self.tx - self.tw / 2
        y = keys(t, [(6.0, 0.33 if self.wide else 0.2), (8.35, 0.31 if self.wide else 0.19), (9.0, 0.2 if self.wide else 0.15)])[0] * H + self.cap / 2
        st = min(0.065, 0.55 / max(1, len(self.g)))
        for i, (x, br, bk) in enumerate(self.g):
            p = seg(t, 5.74 + st * i, 6.16 + st * i)
            if p <= 0: continue
            yy = y + (1 - p) ** 3 * (H - y + self.cap * 1.6)
            k = seg(t, 6.72 + st * i, 6.8 + st * i)
            xx = x0 + x + 0.02 * W * (1 - e_out(p))
            if k < 1: br.put(out, xx, yy)
            if k > 0: bk.put(out, xx, yy, k)
        return out

    def subline(self, t):
        W, H = self.W, self.H
        y = keys(t, [(8.3, 1.05, 0), (8.5, 0.46, 0), (8.7, 0.43, 0), (9.0, 0.37, 0)] if self.wide else [(8.3, 0.6, 0), (8.5, 0.29, 0), (8.7, 0.27, 0), (9.0, 0.23, 0)])[0]
        s = self.sub
        return s.put(blank(W, H), self.tx - s.w / 2, y * H + s.cap / 2, seg(t, 8.3, 8.4))

    def logo(self, t):
        W, H, m = self.W, self.H, self.mark
        cx, cy = (0.18, 0.77) if self.wide else (0.21, 0.8)
        return paste(blank(W, H), m, cx * W - m.shape[1] / 2, cy * H - m.shape[0] / 2, seg(t, 6.65, 7.45))

    BITS = [(0.0, 0.42, 0.55, 30), (0.38, 0.48, 0.32, 20), (0.52, 0.79, 0.4, 145), (0.94, 0.31, 0.34, 130), (0.86, 0.84, 0.32, 95), (0.4, 0.965, 0.38, 70)]

    def liquid_at(self, t):
        W, H, U = self.W, self.H, self.U
        out, up = blank(W, H), e_out(seg(t, 6.8, 7.75))
        if self.liquid is not None:
            n = self.liquid.shape[0]
            x, y = (0.84 * W, H - 0.40 * n) if self.wide else (0.62 * W, 0.80 * H)
            if not self.wide: x, y = 0.72 * W, H - 0.42 * n
            out = place(self.liquid, W, H, x, y + (1 - up) * 0.95 * n, 1 + 0.012 * math.sin(t * 1.5), 1.5 * math.sin(t * 1.1))
        return out

    def product(self, t):
        """Hai bản sản phẩm quay quanh nhau rồi dừng: bản trước nghiêng trái, bản sau nghiêng phải."""
        W, H, U = self.W, self.H, self.U
        out = blank(W, H)
        p = e_out(seg(t, 6.88, 7.8))
        cx, cy = self.pc
        cx, cy = mix(cx + 0.17 * U, cx, e_out(seg(t, 6.9, 8.6))), mix(H + 0.28 * U, cy, p)
        ph = 3 * math.pi * (1 - q_out(seg(t, 6.95, 9.9)))
        rx, ry = 0.058 * U, 0.042 * U
        L = []
        for f in (ph, ph + math.pi):
            c, s = math.cos(f), math.sin(f)
            L.append((c, cx - rx * c + 0.035 * U * s, cy + ry * c + 0.03 * U * s * c, 0.92 + 0.08 * c, mix(20, -26, (c + 1) / 2) + 10 * s))
        for c, x, y, s, r in sorted(L):
            out = over(out, place(self.hero, W, H, x, y + 0.004 * U * math.sin(t * 2 + c), s, r))
        return out

    def bits(self, t):
        W, H = self.W, self.H
        out = blank(W, H)
        x, y = keys(t, [(5.85, 0.15, -0.12), (6.1, 0.14, 0.0), (10.7, 0.15, 0.05)])
        out = over(out, place(self.prop, W, H, x * W, y * H * (1 if self.wide else 0.8), 0.95, 118 + 5 * (t - 6)))
        px, py = self.pc
        for i, (bx, by, s, r) in enumerate(self.BITS):
            if not self.wide: bx, by = ((0.02, 0.4), (0.13, 0.55), (0.36, 0.7), (0.93, 0.42), (0.9, 0.72), (0.42, 0.95))[i]
            q = e_out(seg(t, 6.98 + 0.05 * i, 7.9 + 0.12 * i))
            if q <= 0: continue
            dr = 0.035 * (1 - seg(t, 7.8, 10.7))
            out = over(out, place(self.prop, W, H, mix(px + 0.15 * W, (bx + dr) * W, q), mix(H * 1.05, by * H, q), s, r + 120 * (1 - q) - 8 * (t - 8)))
        return out

    def whip(self, t):
        """Vuốt dọc thật nhanh qua các thẻ kín khung, nhoè và cong, đậu ở thẻ vòng chữ rồi trôi xuống bức tường."""
        W, H = self.W, self.H
        u = t - WHIP
        at = lambda x: float(np.interp(x * 100, np.arange(len(self.roll)), self.roll))  # noqa: E731
        s, v = at(u), abs(at(u + 1 / 60) - at(u - 1 / 60))
        pages = [None] + self.cards[:3] + [self.cards[4], None]
        out = np.empty((H, W, 4), np.uint8)
        i = min(int(s), 5)
        cut = round((s - i) * H)
        for k, y0 in ((i, -cut), (i + 1, H - cut)):
            if y0 >= H or k > 5: continue
            if k == 0: pg = self.last
            elif k == 5: pg = self.wall(0)
            else: pg = self.full(k)
            a, b = max(0, y0), min(H, y0 + H)
            out[a:b] = pg[a - y0:b - y0]
        n = round(v * H * 1.25)
        if n > 2:
            out = cv2.blur(cv2.blur(out, (1, n)), (max(1, n // 40), max(1, n // 2)))
            b = min(0.16, v * 0.42)
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
            cur = np.cos((yy / H - 0.5) * math.pi)
            out = cv2.remap(out, (xx - W / 2) * (1 - b * (1 - cur)) + W / 2, yy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        out[..., 3] = 255
        return out

    def full(self, k):
        if not hasattr(self, "_full"): self._full = {}
        if k not in self._full:
            src = self.cards[[0, 0, 1, 3, 4][k]]
            if self.wide: im = cover(src, self.W, self.H, 0.5)
            else:  # khung dọc: thẻ ngang nằm giữa, màu thẻ tràn ra
                im = np.empty((self.H, self.W, 4), np.uint8)
                im[:] = np.median(src[:4].reshape(-1, 4), 0)
                y = (self.H - src.shape[0]) // 2
                im[y:y + src.shape[0]] = src
            self._full[k] = im
        return self._full[k]

    def wall(self, u):
        """Tường thẻ: hai cột trôi ngược chiều, nền trắng tràn từ trái, chữ kêu gọi ở nửa trống."""
        W, H, U = self.W, self.H, self.U
        out = self.bg.copy()
        n = round(clamp(u / 1.1) * (W if self.wide else H))
        if self.wide: out[:, :n] = 255
        else: out[:n] = 255
        if not hasattr(self, "_mini"):
            cw = round((0.315 if self.wide else 0.455) * W)
            self._mini = [cv2.resize(c, (cw, round(cw * 9 / 16)), interpolation=cv2.INTER_AREA) for c in self.cards]
        ch, cw = self._mini[0].shape[:2]
        pitch, m = ch * 1.16 if self.wide else ch * 1.1, len(self._mini)
        go = 0.5 * (1 - math.exp(-u / 1.9)) * (H if self.wide else 0.62 * H)
        top = 0 if self.wide else round(0.5 * H)
        area = out[top:]
        ah = area.shape[0]
        cols = ((0.665, 1, 4, 0.30), (0.998, -1, 0, 0.42)) if self.wide else ((0.255, 1, 4, 0.30), (0.745, -1, 0, 0.42))
        for x, sg, first, y0 in cols:
            for j in range(-m, m + 1):
                y = y0 * ah + sg * go + j * pitch - ch / 2
                if -ch < y < ah: area = paste(area, self._mini[(first + j * (1 if sg > 0 else 2)) % m], x * W - cw / 2, y)
        out[top:] = area
        lay = blank(W, H)
        z, x = self.cta[0].cap, 0.07 * W
        y = (0.09 if self.wide else 0.08) * H + z
        for i, r in enumerate(self.cta): r.put(lay, x, y + i * z * 1.75)
        yb = y + (len(self.cta) - 1) * z * 1.75 + 0.035 * U
        lay = paste(lay, self.mark, x if self.wide else 0.07 * W, yb)
        if self.wide: lay[:, n:] = 0
        else: lay[n:] = 0
        out = over(out, lay)
        if not hasattr(self, "_stand"): self._stand = shrink(self.prod, h=0.27 * U if self.wide else 0.36 * U, w=0.34 * U)
        p, (px, py) = self._stand, ((0.37 * W, H * 1.0 - 0.115 * U) if self.wide else (0.76 * W, 0.34 * H))
        return over(out, place(p, W, H, px, py + 0.003 * U * math.sin(u * 2.2), 1, -6 + 2 * math.sin(u * 1.6)))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    common(p)
    p.add_argument("--product", help="ảnh sản phẩm PNG đã tách nền")
    p.add_argument("--brand", default="", help="tên thương hiệu")
    p.add_argument("--logo", help="logo PNG tách nền; bỏ trống thì vẽ vòng chữ đầu")
    p.add_argument("--hook", default="", help="câu 1, dấu | ngắt dòng")
    p.add_argument("--need", default="", help="câu 2")
    p.add_argument("--ask", default="", help="câu 3, ngắn: tên món/ tên loại hàng")
    p.add_argument("--title", default="", help="tiêu đề lớn")
    p.add_argument("--sub", default="", help="dòng dưới tiêu đề")
    p.add_argument("--cta", default="", help="câu kêu gọi cuối, 1-3 dòng")
    p.add_argument("--icon", help="hình nét PNG tách nền ở câu 3; bỏ trống thì dùng bóng đen của sản phẩm")
    p.add_argument("--prop", default="bean", help="vật bay quanh: bean (hạt cà phê), ball (viên tròn) hoặc PNG tách nền")
    p.add_argument("--cards", help="ảnh thay các thẻ tự vẽ ở cuối, cách nhau bằng dấu phẩy")
    p.add_argument("--accent", default="#FFB000", help="màu nền chính")
    p.add_argument("--dark", default="#5A2D16", help="màu đậm của thương hiệu")
    p.add_argument("--ink", default="#0D0B0A", help="màu chữ mạnh")
    p.add_argument("--splash", default="#E9B48E", help="màu cú té sau sản phẩm, hoặc none")
    p.add_argument("--font", default=NARROW, help="nên là font đậm, hẹp, đủ dấu")
    p.add_argument("--music", help="nhạc nền")
    p.add_argument("--speed", type=float, default=1.0, help="0.7 chậm hơn, 1.2 nhanh hơn")
    a = p.parse_args()
    if not a.product: die("cần --product ảnh sản phẩm PNG đã tách nền")
    for k in ("brand", "hook", "need", "ask", "title", "cta"):
        if not lines(getattr(a, k)): die(f"cần --{k}")
    a.brand = " ".join(lines(a.brand))
    if not 0.5 <= a.speed <= 2: die("--speed từ 0.5 đến 2")
    if Path(a.font).is_file():
        no = missing(a.font, unicodedata.normalize("NFC", a.brand + a.hook + a.need + a.ask + a.title + a.sub + a.cta).replace("|", ""))
        if no: die(f"font {Path(a.font).name} không có chữ: {' '.join(no)}. Chọn --font khác")
    if a.splash != "none": rgb(a.splash)
    if a.music and not Path(a.music).is_file(): die(f"không thấy nhạc {a.music}")
    if not Path(a.font).is_file(): a.font = FONT
    sh = show_from(a, "quang cao san pham")
    ad = Ad(a, sh.W, sh.H)
    v = a.speed

    def cut(t): return sh.snap(t / v)

    def add(name, t0, t1, fn):
        s = cut(t0)
        sh.overlays.append(Layer(name, s, cut(t1) - s, lambda t: fn((t + s) * v + 1e-4)))
    w0, w1, end = cut(WHIP), cut(WALL), cut(END)
    sh.scenes.append(Layer("tam-mau", 0, w0, lambda t: ad.back(t * v + 1e-4)))
    add("cau-ngan", 0.3, 6.7, ad.words)
    add("hinh", 4.03, 6.6, ad.sign)
    add("vat-bay", 0.1, 6.5, ad.props)
    add("thuong-hieu", 6.65, WHIP, ad.logo)
    add("tieu-de", 5.74, WHIP, ad.headline)
    if a.sub.strip(): add("dong-phu", 8.3, WHIP, ad.subline)
    if ad.liquid is not None: add("cu-te", 6.8, WHIP, ad.liquid_at)
    add("san-pham", 6.88, WHIP, ad.product)
    add("hat-bay", 5.85, WHIP, ad.bits)
    last = ad.back(WHIP - 0.01)
    for o in sh.overlays:
        if o.start + o.dur >= w0 - 1e-6: last = over(last, o.fn(w0 - o.start - 1 / sh.fps))
    ad.last = last
    sh.scenes.append(Layer("vuot", 0, w1 - w0, lambda t: ad.whip(WHIP + t * v)))
    sh.scenes.append(Layer("tuong-the", 0, end - w1, lambda t: ad.wall(t * v)))
    if a.music: sh.audio.append({"src": a.music, "start": 0, "duration": end, "volume": 0.9, "fade_out": 0.8})
    deliver(sh, a)


if __name__ == "__main__":
    main()
