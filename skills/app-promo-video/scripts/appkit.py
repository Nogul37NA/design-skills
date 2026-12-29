"""Video giới thiệu ứng dụng, website, cửa hàng 14 giây: hạt tụ thành logo, trang chọn món giá nhảy số, chữ từng cụm, ưu đãi, màn kết.

    python appkit.py --brand "PHỐ NHỎ" --logo logo.png --sheet xem.jpg --draft
    python appkit.py --brand "PHỐ NHỎ" --cats "Cà phê|Trà|Bánh|Nước ép" --items cf.png,tra.png,banh.png,ep.png \\
        --prices "29.000|35.000|22.000|39.000" --offers "GIẢM 20%|TẶNG TOPPING|GIAO NHANH" --music nhac.mp3 --out app.mp4
    python appkit.py --brand "PHỐ NHỎ" --capcut du-an/ --name "Gioi thieu app"

--items nhận ảnh (PNG tách nền đẹp nhất), hình vẽ sẵn (tai-nghe, sach, so-tay, micro) hoặc biểu tượng cảm xúc. Mốc từng cảnh: references/moc-thoi-gian.md
"""
import argparse
import math
import re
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
from layerkit import Layer, blank, clamp, common, deliver, die, e_in, e_io, e_out, fade, from_pil, load, mix, over, rgb, seg, show_from  # noqa: E402

WF = "C:/Windows/Fonts/"
BOLD, BLACK, SEMI, EMOJI = WF + "segoeuib.ttf", WF + "seguibl.ttf", WF + "seguisb.ttf", WF + "seguiemj.ttf"
STEP = 0.83                     # mỗi món một nhịp
FIRST = 2.94                    # món đầu vào khung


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


ICONS = ("tai-nghe", "sach", "so-tay", "micro")


def icon(name, z):
    """Hình món vẽ sẵn kiểu kim loại, dùng khi chưa có ảnh thật."""
    n = 800
    out = blank(n, n)
    STEEL = [(0, "#5A5F66"), (0.18, "#D9DDE1"), (0.38, "#8D939A"), (0.6, "#F4F6F7"), (0.8, "#9BA0A6"), (1, "#4E5359")]

    def fill(fn, stops, ang=0, blur=0, k=1.0):
        """Tô hình (fn vẽ mặt nạ) bằng dải màu dọc theo góc ang trong khung bao của hình."""
        m = Image.new("L", (n, n), 0)
        fn(ImageDraw.Draw(m))
        b = m.getbbox()
        m = np.array(m)
        if blur: m = cv2.GaussianBlur(m, (0, 0), blur)
        yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
        u = ((xx - b[0]) / max(1, b[2] - b[0])) * math.cos(math.radians(ang)) + ((yy - b[1]) / max(1, b[3] - b[1])) * math.sin(math.radians(ang))
        cols = np.array([rgb(c) for _, c in stops], np.float32)
        c = np.dstack([np.interp(u, [q for q, _ in stops], cols[:, i]) for i in range(3)])
        a = m.astype(np.float32)[..., None] / 255 * k
        return over(out, np.dstack([c * a, a * 255]).astype(np.uint8))

    DARK, PAPER = [(0, "#3A3D42"), (0.5, "#17181B"), (1, "#050506")], [(0, "#CFC9BB"), (0.12, "#F7F4EA"), (0.8, "#EDE8DA"), (1, "#C6BFAE")]
    if name == "tai-nghe":
        out = fill(lambda d: d.arc([175, 70, 625, 640], 180, 360, fill=255, width=62), STEEL)
        out = fill(lambda d: d.arc([214, 112, 586, 640], 184, 356, fill=255, width=20), DARK)
        for x, f in ((150, 1), (508, -1)):
            out = fill(lambda d, x=x: d.rounded_rectangle([x, 350, x + 142, 640], 66, fill=255), STEEL if f > 0 else [(1 - q, c) for q, c in reversed(STEEL)])
            y = x + 92 if f > 0 else x - 14
            out = fill(lambda d, y=y: d.rounded_rectangle([y, 372, y + 64, 618], 30, fill=255), DARK)
        for i in range(3):
            r = 60 + 46 * i
            for c, a in ((118, 122), (682, -58)):
                out = fill(lambda d, c=c, a=a, r=r: d.arc([c - r, 495 - r * 1.5, c + r, 495 + r * 1.5], a, a + 116, fill=255, width=19), [(0, "#7CD3FA"), (1, "#1C8FD6")], 90, 0, 1 - 0.2 * i)
    elif name == "sach":
        out = fill(lambda d: d.rounded_rectangle([60, 250, 740, 700], 26, fill=255), DARK, 90)
        for a, b in ((84, 398), (402, 716)):
            out = fill(lambda d, a=a, b=b: d.polygon([(a, 235), ((a + b) / 2, 205), (b, 235), (b, 628), ((a + b) / 2, 600), (a, 628)], fill=255), PAPER)
            for y in range(280, 580, 36): out = fill(lambda d, a=a, b=b, y=y: d.line([(a + 34, y), (b - 34, y)], fill=255, width=7), [(0, "#A79F8C"), (1, "#A79F8C")], 0, 0, 0.75)
        out = fill(lambda d: d.line([(555, 470), (742, 662)], fill=255, width=62), STEEL, 45)
        out = fill(lambda d: d.ellipse([190, 90, 620, 520], fill=255), [(0, "#FFFFFF"), (1, "#CFE6F2")], 60, 0, 0.72)
        out = fill(lambda d: d.ellipse([172, 72, 638, 538], outline=255, width=46), STEEL, 45)
        out = fill(lambda d: d.arc([245, 145, 565, 465], 195, 265, fill=255, width=20), [(0, "#FFFFFF"), (1, "#FFFFFF")], 0, 5, 0.9)
    elif name == "so-tay":
        out = fill(lambda d: d.rounded_rectangle([140, 300, 670, 745], 28, fill=255), STEEL, 35)
        for a, b in ((165, 402), (408, 645)):
            out = fill(lambda d, a=a, b=b: d.polygon([(a, 90), ((a + b) / 2, 62), (b, 90), (b, 470), ((a + b) / 2, 445), (a, 470)], fill=255), PAPER)
        for i in range(5): out = fill(lambda d, i=i: d.line([(200, 160 + 52 * i), (368, 160 + 52 * i)], fill=255, width=9), [(0, "#8F8A7E"), (1, "#8F8A7E")])
        for i in range(4): out = fill(lambda d, i=i: d.line([(440, 175 + 58 * i), (610 - 34 * (i % 2), 175 + 58 * i)], fill=255, width=9), [(0, "#8F8A7E"), (1, "#8F8A7E")])
        out = fill(lambda d: d.polygon([(70, 330), (112, 290), (470, 575), (434, 622)], fill=255), [(0, "#6E4312"), (0.4, "#F4C987"), (0.7, "#C98A3C"), (1, "#5E3A10")], 90)
        out = fill(lambda d: d.polygon([(470, 575), (434, 622), (530, 662)], fill=255), DARK)
    else:
        out = fill(lambda d: d.rounded_rectangle([352, 560, 448, 720], 10, fill=255), STEEL)
        out = fill(lambda d: d.ellipse([225, 672, 575, 768], fill=255), STEEL)
        out = fill(lambda d: d.arc([188, 180, 612, 610], 0, 180, fill=255, width=44), STEEL)
        out = fill(lambda d: d.rounded_rectangle([244, 30, 556, 552], 154, fill=255), STEEL)
        for y in range(150, 440, 62):
            for a, b in ((274, 386), (414, 526)): out = fill(lambda d, a=a, b=b, y=y: d.rounded_rectangle([a, y, b, y + 32], 16, fill=255), DARK)
    x, y, w, h = cv2.boundingRect(out[..., 3])
    k = z / h
    return cv2.resize(out[y:y + h, x:x + w], (round(w * k), round(z)), interpolation=cv2.INTER_AREA)


class App:
    def __init__(self, a, W, H):
        self.a, self.W, self.H, self.c = a, W, H, {}
        self.SW = min(W, H * 4 / 3)                    # bề ngang sân khấu 4:3 như clip gốc
        self.SH = self.SW * 0.75
        tall = H > W
        self.v = clamp(H / self.SH * 0.7, 1, 1.75) if tall else 1.0   # khung dọc: giãn các hàng theo chiều đứng
        self.b = 1.35 if tall else 1.0                 # và phóng các khối hẹp
        r, g, u = rgb(a.main)
        self.blue = u > 1.25 * max(r, g)
        self.navy, self.main, self.sky, self.deep = a.navy, a.main, a.sky, hexof([v * k for v, k in zip(rgb(a.main), (0.3, 0.54, 0.6) if self.blue else (0.53,) * 3)])
        self.cats = split(a.cats)
        self.n = len(self.cats)
        self.dx = STEP * (self.n - 4)                  # trang món dài ngắn theo số món
        self.words = split(a.words)
        self.dw = 0.25 * (len(self.words) - 4)
        self.offers = split(a.offers)
        self.logo = self.emblem(round(0.36 * self.SW * self.b))
        self.items = [self.item(i) for i in range(self.n)]
        self.dots()

    # ---- toạ độ theo khung 4:3 của gốc
    def X(self, x): return self.W / 2 + (x - 0.5) * self.SW
    def Y(self, y): return self.H / 2 + (y - 0.5) * self.SH * self.v
    def Yb(self, y): return self.H / 2 + (y - 0.5) * self.SH * self.b   # khối phóng to, không giãn thêm

    def memo(self, key, fn):
        if key not in self.c: self.c[key] = fn()
        return self.c[key]

    def t(self, s, font, z, color, width=None, track=0.0):
        """Chữ cao z phần sân khấu (đã nhân cỡ khung dọc)."""
        return self.memo(("t", s, font, z, color, width, track), lambda: text(s, font, z * self.SW * self.b, color, width and width * self.SW, track))

    # ---- logo và món
    def emblem(self, D):
        """Đĩa trắng viền đậm chứa logo; không có logo thì dùng chữ cái đầu trên nền đậm."""
        S = 2
        a = self.a
        if a.logo and a.bare:
            im = grab(a.logo)
            k = D / max(im.shape[:2])
            im = cv2.resize(im, (round(im.shape[1] * k), round(im.shape[0] * k)), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
            y, x = (D - im.shape[0]) // 2, (D - im.shape[1]) // 2
            return cv2.copyMakeBorder(im, y, D - im.shape[0] - y, x, D - im.shape[1] - x, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
        n = D * S
        im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.ellipse([0, 0, n - 1, n - 1], fill=self.navy)
        r = n * 0.018
        d.ellipse([r, r, n - r, n - r], fill="#FFFFFF")
        if not a.logo:
            r = n * 0.062
            d.ellipse([r, r, n - r, n - r], fill=self.navy)
            w = "".join(x[0] for x in a.brand.split()[:2]).upper()
            f = ImageFont.truetype(BLACK, round(n * (0.62 if len(w) == 1 else 0.44)))
            b = d.textbbox((0, 0), w, font=f)
            d.text(((n - b[0] - b[2]) / 2, (n - b[1] - b[3]) / 2), w, font=f, fill="#FFFFFF")
        out = from_pil(im.resize((D, D), Image.LANCZOS))
        if a.logo:
            g = grab(a.logo)
            ys, xs = np.where(g[..., 3] > 20)
            if not len(ys): die("logo trong suốt hoàn toàn")
            g = g[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
            full = (g[..., 3] > 200).mean() > 0.97      # logo vuông kín: cắt tròn; logo tách nền: thu vào trong đĩa
            k = 0.93 * D / min(g.shape[:2]) if full else 0.93 * D * 0.86 / math.hypot(*g.shape[:2]) * 1.12
            g = cv2.resize(g, (max(1, round(g.shape[1] * k)), max(1, round(g.shape[0] * k))), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
            lay = put(blank(D, D), g, D / 2, D / 2)
            if full:
                m = Image.new("L", (n, n), 0)
                ImageDraw.Draw(m).ellipse([n * 0.04, n * 0.04, n * 0.96, n * 0.96], fill=255)
                m = np.array(m.resize((D, D), Image.LANCZOS))
                lay = cv2.multiply(lay, cv2.merge([m] * 4), scale=1 / 255)
            out = over(out, lay)
        return out

    def item(self, i):
        """Ảnh món, cao tối đa 0,29 sân khấu; ảnh kín nền thành thẻ bo góc."""
        z = round(0.215 * self.SW * self.b * 1.12)
        s = self.names_of_items()[i]
        if Path(s).suffix:
            g = grab(s)
            if (g[..., 3] > 200).mean() > 0.97:
                h, w = g.shape[:2]
                q = min(h, w)
                g = cv2.resize(g[(h - q) // 2:(h - q) // 2 + q, (w - q) // 2:(w - q) // 2 + q], (z, z), interpolation=cv2.INTER_AREA)
                m = rbox(z, z, z * 0.14, "#FFFFFF")[..., 3]
                g = cv2.multiply(g, cv2.merge([m] * 4), scale=1 / 255)
            else:
                ys, xs = np.where(g[..., 3] > 20)
                g = g[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
                k = min(z / g.shape[0], z * 1.35 / g.shape[1])
                g = cv2.resize(g, (max(1, round(g.shape[1] * k)), max(1, round(g.shape[0] * k))), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
        elif s in ICONS: g = icon(s, z)
        else:
            im = Image.new("RGBA", (z * 2, z * 2), (0, 0, 0, 0))
            ImageDraw.Draw(im).text((z, z), s, font=ImageFont.truetype(EMOJI, round(z * 0.86)), embedded_color=True, anchor="mm")
            if not im.getbbox(): die(f"không vẽ được biểu tượng '{s}': dùng ảnh PNG")
            g = from_pil(im.crop(im.getbbox()))
        return shadow(g, z * 0.03, 0, z * 0.03, 0.22)

    def names_of_items(self):
        f = [x.strip() for x in re.split(r"[,|]", self.a.items) if x.strip()]
        return f

    # ---- cảnh 1: hạt tụ thành logo
    def dots(self):
        rng = np.random.default_rng(4)
        N = 6800
        D = 200
        g = cv2.resize(self.logo, (D, D), interpolation=cv2.INTER_AREA).astype(np.float32)
        al = g[..., 3] / 255
        lum = (g[..., :3] @ np.array([0.3, 0.59, 0.11], np.float32)) / 255
        w = (al * np.clip(1.02 - lum, 0, 1) ** 1.2 + 1e-9).ravel()      # hạt rơi vào nét đậm của logo
        idx = rng.choice(D * D, N, p=w / w.sum())
        self.tu = ((idx % D) + rng.random(N)) / D * 2 - 1
        self.tv = ((idx // D) + rng.random(N)) / D * 2 - 1
        c = g.reshape(-1, 4)[idx]
        c = c[:, :3] / np.maximum(c[:, 3:] / 255, 0.05)
        navy = np.array(rgb(self.navy))
        self.col = np.where(rng.random(N)[:, None] < 0.35, np.clip(navy * 0.6 + 30, 0, 255), np.clip(c * 0.75 + navy * 0.25 + np.array(rgb(self.main)) * 0.18, 0, 235))
        self.cl = rng.normal(0, 1, (N, 3)) * np.array([0.62, 0.52, 1.0])
        self.sz = np.minimum(rng.pareto(2.3, N) + 0.55, 16)
        self.born = rng.random(N) ** 0.9
        self.spin = rng.uniform(-1, 1, N)

    def where(self, t):
        """Vị trí hạt: mây 3 chiều, rồi dải ruy băng xoắn, rồi mặt logo."""
        R = 0.133 * self.SH
        tw = keys(t, [(0.55, 3.05), (0.77, 2.9), (0.94, 2.78), (1.02, 2.5), (1.10, 1.72), (1.19, 1.5), (1.27, 1.15), (1.35, 0.7), (1.43, 0)])
        L = keys(t, [(0.55, 8.0), (0.77, 7.2), (0.94, 6.2), (1.02, 5.3), (1.10, 3.9), (1.19, 2.8), (1.27, 1.95), (1.35, 1.42), (1.43, 1)])
        Q = keys(t, [(0.55, 7.0), (0.77, 5.8), (0.94, 4.3), (1.02, 3.4), (1.10, 2.3), (1.19, 1.9), (1.27, 1.5), (1.35, 1.25), (1.43, 1)])
        rot = math.radians(keys(t, [(0.55, -6), (0.77, -8), (0.94, -11), (1.10, -13), (1.19, -9), (1.27, -4), (1.35, 0)]))
        ph = tw * (1 - self.tu) / 2                                  # góc xoắn: mép phải 0, tăng dần về trái
        x, y = self.tu * L, self.tv * Q * np.cos(ph)
        x, y = x * math.cos(rot) - y * math.sin(rot), x * math.sin(rot) + y * math.cos(rot)
        g = keys(t, [(0.2, 1.0), (0.48, 1.0), (0.6, 0.34), (0.69, 0.14), (0.77, 0.06), (0.85, 0.032), (0.94, 0.018), (1.02, 0.01), (1.1, 0.008), (1.27, 0.0)])
        g = np.clip(g * (0.35 + 0.65 * np.minimum(self.sz, 3)), 0, 1)                      # hạt to về chậm hơn
        z0 = 1.9 + self.cl[:, 2] * 0.62 - 0.5 * seg(t, 0.2, 0.7)
        p = 1 / np.maximum(0.28, z0)
        f = 5.2 + 3.4 * seg(t, 0.2, 0.7)
        X = x * (1 - g) + self.cl[:, 0] * p * f * 1.7 * g
        Y = y * (1 - g) + self.cl[:, 1] * p * f * 1.5 * g
        gg = np.minimum(1, g * 1.6)
        side = np.clip(1.05 - 1.15 * self.tv, 0.32, 2.3)             # một mép dải gần máy (hạt to), mép kia xa
        near = p * gg * 1.25 + (1 - gg) * (1 + (side - 1) * seg(-t, -1.2, -0.9))
        return self.W / 2 + X * R, self.H / 2 + Y * R, near, g

    def intro(self, t):
        W, H = self.W, self.H
        out = blank(W, H, "#FFFFFF")
        if 0.19 < t < 1.46:
            x, y, near, g = self.where(t)
            x0, y0, *_ = self.where(t - 0.012)
            u = self.SH / 1080
            r = self.sz * near * u * mix(3.2, 1.3, seg(t, 0.6, 0.95)) * mix(0.75, 1.0, seg(t, 0.2, 0.5))
            r = np.maximum(r, 1.25 * u)
            r = np.minimum(r, mix(95, 13, seg(t, 0.72, 0.95)) * u) if t < 1.02 else np.minimum(r, mix(9, 3.4, seg(t, 1.02, 1.2)) * u)
            dx, dy = x0 - x, y0 - y                                   # vệt nhoè dài tối đa gấp rưỡi hạt
            m = np.minimum(1, 1.6 * r / np.maximum(np.hypot(dx, dy), 1e-3))
            x0, y0 = x + dx * m, y + dy * m
            show = np.where(self.born < 0.12 + 0.93 * seg(t, 0.17, 0.62))[0] if t > 0.2 else np.zeros(0, int)
            k = np.clip(1.15 - r / (120 * u), 0.35, 1) * mix(0.16, 1.0, seg(t, 0.21, 0.56))
            c = 255 + (self.col - 255) * k[:, None]
            S, F = 4, 2 ** 3
            p = np.stack([x, y, x0, y0], 1)
            ok = show[(x[show] > -100) & (x[show] < W + 100) & (y[show] > -100) & (y[show] < H + 100)]
            ok = ok[np.argsort(r[ok])]
            can = out[..., :3].copy()
            big = ok[r[ok] > 17 * u]
            if len(big):                                              # hạt sát máy: mờ nét
                soft = np.full((H // 4 + 1, W // 4 + 1, 3), 255, np.uint8)
                for i in big: cv2.circle(soft, (int(x[i] * 2), int(y[i] * 2)), max(1, int(r[i] * 2)), tuple(float(v) for v in c[i]), -1, cv2.LINE_AA, 3)
                soft = cv2.GaussianBlur(soft, (0, 0), max(0.6, 2.2 * u))
                can = cv2.resize(soft, (W, H), interpolation=cv2.INTER_LINEAR)
                ok = ok[r[ok] <= 17 * u]
            q = np.clip(p * F, -30000 * F, 30000 * F).astype(int)
            for a, b, gx, gy, gr, gk in ((0.47, 0.57, 0.86, 0.2, 0.17, 0.72), (0.38, 0.5, 0.52, 0.74, 0.05, 0.6), (0.56, 0.66, 0.71, 0.14, 0.048, 0.95), (0.55, 0.66, 0.55, 0.77, 0.055, 0.9),
                                         (0.64, 0.74, 0.62, 0.93, 0.08, 0.68), (0.65, 0.74, 0.92, 0.9, 0.085, 0.62), (0.8, 0.89, 0.7, 0.82, 0.03, 0.4)):   # vài hạt vụt sát ống kính
                if a < t < b:
                    q0 = (t - (a + b) / 2) / (b - a)
                    ov = can.copy()
                    cv2.circle(ov, (round(W * (gx + (gx - 0.5) * 0.25 * q0)), round(H * (gy + (gy - 0.5) * 0.25 * q0))), round(gr * self.SH * (1 + 0.5 * q0)), tuple(float(v) for v in rgb(self.navy)), -1, cv2.LINE_AA)
                    n = max(3, round(9 * u)) | 1
                    can = cv2.addWeighted(cv2.GaussianBlur(ov, (n, n), 0), gk, can, 1 - gk, 0)
            for i in ok:
                col = tuple(float(v) for v in c[i])
                rr = r[i]
                if abs(p[i, 0] - p[i, 2]) + abs(p[i, 1] - p[i, 3]) > rr * 0.8:
                    cv2.line(can, (int(q[i, 2]), int(q[i, 3])), (int(q[i, 0]), int(q[i, 1])), col, max(1, round(rr * 1.7)), cv2.LINE_AA, 3)
                else: cv2.circle(can, (int(q[i, 0]), int(q[i, 1])), max(1, round(rr * F)), col, -1, cv2.LINE_AA, 3)
            out[..., :3] = can
        # bốn tấm màu dâng lên liên tiếp
        for color, ks in ((blend("#A9BCFF", self.tint[0], seg(t, 1.27, 1.43)), [(1.2, 1.0), (1.27, 0.83), (1.35, 0.7), (1.43, 0.0)]),
                          (self.tint[1], [(1.47, 1.0), (1.52, 0.655), (1.6, 0.27), (1.69, 0.13), (1.77, 0.0)]),
                          (self.tint[2], [(1.55, 1.0), (1.6, 0.46), (1.69, 0.36), (1.77, 0.0)]),
                          (self.tint[3], [(1.55, 1.0), (1.6, 0.6), (1.69, 0.41), (1.77, 0.21), (1.85, 0.15), (1.94, 0.07), (2.1, 0.0)])):
            y = round(clamp(keys(t, ks)) * H)
            if t > ks[0][0] and y < H: out[y:] = (*[round(v) for v in rgb(color)], 255)
        s = keys(t, [(2.18, 1.0), (2.27, 0.9), (2.35, 0.78), (2.44, 0.62), (2.52, 0.5), (2.6, 0.3), (2.68, 0.0)])
        if t >= 1.36: put(out, self.logo, W / 2, H / 2, s * self.r(0.1), seg(t, 1.36, 1.46) * (1 - seg(t, 2.5, 2.68) * 0.7))
        if 1.47 < t < 2.6:
            im = self.memo("nm", lambda: shadow(self.t(self.a.brand, BLACK, 0.05, "#FFFFFF", 0.62, 0.02), 0.004 * self.SW, 0, 0.003 * self.SW, 0.35))
            p = e_io(seg(t, 1.45, 1.6))
            n = max(1, round(im.shape[0] * p))
            y = self.Yb(0.5 + 0.235 * s) + im.shape[0] / 2
            put(out, im[:n], W / 2, y - (im.shape[0] - n / 2) * s + im.shape[0] * (1 - p) * s, s, 1 - seg(t, 2.3, 2.5))
        return out

    @property
    def tint(self):
        """Bốn tấm màu dâng lên; màu xanh dương ngả tím nhẹ như gốc, màu khác chỉ pha trắng."""
        m = self.main
        if self.blue: return [blend(m, "#7C8CFF", 0.55), blend(m, self.navy, 0.2), blend(m, "#B9C4DC", 0.55), blend(m, "#D2D6EE", 0.82)]
        return [blend(m, "#FFFFFF", 0.18), blend(m, self.navy, 0.2), blend(m, "#FFFFFF", 0.42), blend(m, "#FFFFFF", 0.74)]

    def r(self, x): return 2 * x * self.SW * self.b / self.logo.shape[0]    # hệ số phóng để logo có bán kính x sân khấu

    # ---- cảnh 2: trang chọn món
    def wave(self, pts, dy):
        W, H = self.W, self.H
        S = 2
        xs, ys = np.array([p[0] for p in pts]), np.array([p[1] for p in pts])
        x = np.linspace(0, 1, 90)
        y = np.array([keys(v, list(zip(xs, ys))) for v in x])
        return [(a * W * S, (b * H + dy * H) * S) for a, b in zip(x, y)]

    def ground(self, t):
        """Nền trắng, mảng xanh trên và hai lớp sóng dưới."""
        W, H = self.W, self.H
        X = 6.1 + self.dx
        a = keys(t, [(2.3, -0.36), (2.35, -0.29), (2.52, -0.25), (2.69, -0.12), (2.94, -0.05), (3.3, 0.0)]) - 0.36 * e_in(seg(t, X, X + 0.43))
        b = keys(t, [(2.3, 0.44), (2.35, 0.36), (2.52, 0.3), (2.69, 0.22), (2.94, 0.12), (3.19, 0.05), (3.5, 0.0)]) + 0.46 * e_in(seg(t, X, X + 0.43))
        im = Image.new("RGBA", (W * 2, H * 2), blend(self.tint[3], "#FFFFFF", 0.8 * seg(t, 2.6, 2.96) + 0.2 * seg(t, 2.96, 3.6)))
        d = ImageDraw.Draw(im)
        top = self.wave([(0, 0.27), (0.07, 0.292), (0.16, 0.285), (0.3, 0.245), (0.94, 0.065), (0.98, 0.05), (1, 0.03)], a)
        d.polygon([(0, -4)] + top + [(W * 2, -4)], fill=self.main)
        lo = self.wave([(0, 0.825), (0.03, 0.8), (0.08, 0.78), (0.86, 0.59), (0.93, 0.582), (1, 0.6)], b)
        d.polygon([(0, H * 2)] + lo + [(W * 2, H * 2)], fill=self.main)
        lo = self.wave([(0, 0.9), (0.03, 0.87), (0.08, 0.855), (0.86, 0.675), (0.93, 0.665), (1, 0.685)], b * 1.12)
        d.polygon([(0, H * 2)] + lo + [(W * 2, H * 2)], fill=self.sky)
        out = from_pil(im.resize((W, H), Image.BOX))
        k = 0.9 * seg(t, X + 0.03, X + 0.42)
        return cv2.addWeighted(out, 1 - k, blank(W, H, "#FFFFFF"), k, 0) if k else out

    def pill(self, s, w, h, bg, fg, font=BOLD, z=0.6, line=None):
        def mk():
            b = rbox(w * self.SW, h * self.SW, h * self.SW * 0.42, bg, line, 0.0022 * self.SW if line else 0)
            return center(b, text(s, font, h * self.SW * z, fg, w * self.SW * 0.86), 0, h * self.SW * z * 0.02)
        return self.memo(("pill", s, w, h, bg, fg, font, z), mk)

    def store(self, t):
        W, H, SW = self.W, self.H, self.SW
        X = 6.1 + self.dx
        q = seg(t, X, X + 0.43)
        out = self.ground(t)
        if t < 2.72: out = self.edge(self.intro(t), t)
        up, hide = -0.3 * e_in(q) * self.SH, 1 - seg(t, X + 0.08, X + 0.37)
        # tiêu đề trượt từ trái
        hx = -0.3 * SW * (1 - e_out(seg(t, 3.3, 3.85)))
        x0, ty = max(self.X(0.045), 0.045 * W), 0.065 if self.b == 1 else 0.0
        a = self.t(self.a.title, BLACK, 0.05, self.deep, 0.42 if self.b == 1 else 0.6)
        put(out, a, x0 + hx + a.shape[1] / 2, self.Y(ty) + up, 1, hide)
        ar = self.memo("ar", self.arrow)
        put(out, ar, x0 + hx + a.shape[1] + ar.shape[1] * 0.75, self.Y(ty) + up, 1, hide)
        c = self.t(self.a.sub, SEMI, 0.027, "#DCE8FF", 0.5)
        put(out, c, x0 + hx + c.shape[1] / 2, self.Y(ty) + 0.05 * SW * self.b + up, 1, hide)
        # ô tìm kiếm trượt từ trái
        end = keys(t, [(2.8, -0.02), (2.85, 0.02), (2.94, 0.09), (3.02, 0.14), (3.1, 0.22), (3.19, 0.29), (3.27, 0.38), (3.35, 0.45), (3.44, 0.55), (3.52, 0.61), (3.6, 0.68),
                       (3.69, 0.73), (3.77, 0.77), (3.85, 0.8), (3.94, 0.825), (4.1, 0.85), (4.3, 0.86)])
        bar = self.memo("bar", self.search)
        put(out, bar, self.X(end - 0.3625), self.Y(0.238) + up * 0.8, 1, hide)
        self.tabs(out, t, 1 - seg(t, X + 0.12, X + 0.45))
        # món
        down = 0.42 * e_in(q) * self.SH * self.v
        for i in range(self.n):
            e = FIRST + STEP * i
            k = 1.0
            x = keys(t - e, [(-0.1, 1.12), (0, 0.97), (0.08, 0.87), (0.17, 0.75), (0.25, 0.67), (0.33, 0.61), (0.42, 0.56), (0.5, 0.535), (0.66, 0.515), (0.83, 0.5)])
            if i < self.n - 1:
                o = t - e - STEP
                if o > 0: x, k = keys(o, [(0, 0.5), (0.08, 0.41), (0.17, 0.2), (0.25, 0.0), (0.34, -0.25)]), 1 - 0.8 * seg(o, 0.08, 0.22)
            if t < e - 0.1 or not -0.24 < x < 1.13: continue
            x = 0.5 + (x - 0.5) * (W / SW if W > SW else 1)
            put(out, self.items[i], self.X(x), self.Y(0.585) + down, 1, k * (1 - seg(t, X + 0.14, X + 0.42)))
        self.price(out, t, down * 0.5, hide)
        p = e_out(seg(t, 2.8, 3.5))
        put(out, self.logo, self.X(mix(0.72, 0.845, p)), self.Y(mix(1.16, 0.85, p)) + down * 0.6, self.r(0.074) * mix(0.75, 1, p), hide)
        return out

    def edge(self, base, t):
        """Sóng xanh ló ra khi logo còn đang thu nhỏ."""
        g = self.ground(t)
        m = np.abs(g[..., :3].astype(np.int16) - np.array(rgb(self.tint[3]), np.int16)).max(2) > 14
        base[m] = g[m]
        return base

    def arrow(self):
        n = round(0.03 * self.SW * self.b)
        im = Image.new("RGBA", (n * 4, n * 4), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.ellipse([0, 0, n * 4 - 1, n * 4 - 1], fill="#FFFFFF")
        d.line([(n * 1.6, n * 1.2), (n * 2.5, n * 2), (n * 1.6, n * 2.8)], fill=self.deep, width=max(2, round(n * 0.42)), joint="curve")
        return from_pil(im.resize((n, n), Image.LANCZOS))

    def search(self):
        SW = self.SW
        w, h = 0.725 * SW, 0.049 * SW * (1.25 if self.b > 1 else 1)
        b = rbox(w, h, h * 0.45, self.deep)
        s = text(self.a.search, BOLD, h * 0.62, "#FFFFFF", w * 0.7)
        put(b, s, h * 0.45 + s.shape[1] / 2, h / 2)
        n = round(h * 0.62)
        im = Image.new("RGBA", (n * 4, n * 4), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.line([(n * 2.3, n * 2.3), (n * 3.7, n * 3.5)], fill="#FFFFFF", width=round(n * 0.55))
        d.ellipse([n * 0.4, n * 0.4, n * 2.8, n * 2.8], outline="#FFFFFF", width=round(n * 0.32))
        return put(b, from_pil(im.resize((n, n), Image.LANCZOS)), w - h * 0.9, h / 2)

    def tabs(self, out, t, k):
        """Hàng nhãn dâng lên nghiêng rồi thẳng lại; mảng xám trượt từ nhãn này sang nhãn kia, chỉ thấy trong lòng nhãn."""
        W, SW, n = self.W, self.SW, self.n
        if t < 2.6 or k <= 0: return
        gap = 0.215 if n == 4 else min(0.3, 0.86 / n)
        w, h = min(0.18, gap * 0.86), 0.05 * (1.2 if self.b > 1 else 1)
        y0 = keys(t, [(2.6, 0.66), (2.69, 0.63), (2.94, 0.53), (3.1, 0.45), (3.27, 0.39), (3.35, 0.375), (3.6, 0.365)])
        tilt = keys(t, [(2.6, 0.17), (2.94, 0.15), (3.1, 0.11), (3.27, 0.07), (3.35, 0.055), (3.52, 0.03), (3.7, 0)])
        pos = -1.1 * (1 - e_io(seg(t, 2.84, 3.3)))                  # mảng xám trượt vào từ trái
        for i in range(1, n): pos += keys(t - FIRST - STEP * i, [(-0.06, 0), (0.0, 0.18), (0.08, 0.52), (0.17, 0.75), (0.25, 0.92), (0.36, 1)])
        xs = [0.5 + (i - (n - 1) / 2) * gap for i in range(n)]
        hx = self.X(xs[0] + pos * gap)
        for i, s in enumerate(self.cats):
            a = seg(t, 2.6 + 0.05 * i, 2.72 + 0.05 * i) * mix(0.65, 1, seg(t, 3.0, 3.6)) * k
            if a <= 0: continue
            im = self.pill(s, w, h, self.navy, "#FFFFFF")
            cx, cy = self.X(xs[i]), self.Y(y0 + tilt * i / max(1, n - 1))
            x0 = cx - im.shape[1] / 2
            lo, hi = clamp((hx - w * SW / 2 - x0) / im.shape[1]), clamp((hx + w * SW / 2 - x0) / im.shape[1])
            if hi > lo:
                gr = self.pill(s, w, h, "#A6ABB8", blend(self.main, "#1030FF", 0.3) if self.blue else self.deep)
                m = np.zeros(im.shape[:2], np.float32)                 # mảng xám bo tròn, cắt trong lòng nhãn
                sh = round(hx - cx)
                a0, a1 = max(0, sh), min(im.shape[1], im.shape[1] + sh)
                m[:, a0:a1] = gr[:, a0 - sh:a1 - sh, 3] / 255
                im = (im * (1 - m[..., None]) + gr * m[..., None]).astype(np.uint8)
            put(out, im, cx, cy, 1, a)

    def price(self, out, t, down, hide):
        SW, b = self.SW, self.b
        s0 = keys(t, [(2.76, 0.0), (2.8, 0.05), (3.0, 0.07), (3.1, 0.12), (3.27, 0.28), (3.36, 0.5), (3.44, 0.72), (3.6, 1.0)])
        if s0 <= 0: return
        i = max(0, min(self.n - 1, int((t - FIRST) / STEP)))
        o = t - FIRST - STEP * i                                   # đã qua lúc món i vào bao lâu
        names, prices = split(self.a.item_names) or self.cats, split(self.a.prices)
        # tên món: nhãn sáng quét ngang khi đổi
        w, h = 0.19 * b, 0.026 * b
        chip = self.pill(names[i % len(names)], w, h, blend(self.sky, "#FFFFFF", 0.55), self.deep, BOLD, 0.68)
        p = 1.0 if i == 0 else e_out(seg(o, 0.04, 0.3))
        n = max(1, round(chip.shape[1] * p))
        y1 = self.Y(0.83)
        put(out, chip[:, :n], self.X(0.5) - (chip.shape[1] - n) / 2, y1 + down, s0, hide)
        # khung giá
        y2 = max(self.Y(0.93), y1 + 0.052 * SW * b)
        w, h = 0.295 * b, 0.056 * b
        box = rbox(w * SW, h * SW, h * SW * 0.12, blend(self.main, "#A9A6C8" if self.blue else "#C4C4C4", 0.72))
        bt = self.pill(self.a.cta, 0.103 * b, 0.036 * b, blend(self.main, "#D8E0FF", 0.75), self.deep, BOLD, 0.52, self.deep)
        put(box, bt, 0.057 * b * SW, h * SW / 2)
        sg = text(self.a.unit, BLACK, h * SW * 0.74, "#FFC93A") if self.a.unit else None
        x = 0.118 * b * SW
        if sg is not None and not self.a.unit_after:
            put(box, sg, x + sg.shape[1] / 2, h * SW / 2)
            x += sg.shape[1]
        room = w * SW - x - 0.012 * b * SW - (sg.shape[1] if sg is not None and self.a.unit_after else 0)
        win = blank(round(room), box.shape[0])
        for j, dy in ((i - 1, -1), (i, 0)):                        # số cũ trôi lên, số mới từ dưới lên
            if j < 0: continue
            q = e_io(seg(o, 0.0, 0.2)) if i else 1
            nm = self.memo(("num", j), lambda j=j: text(prices[j % len(prices)], BOLD, h * SW * 0.74, "#10131E", room - 12))
            if 0.02 < q < 0.98: nm = cv2.blur(nm, (1, max(1, round(h * SW * 0.16))))
            put(win, nm, nm.shape[1] / 2, h * SW / 2 + (dy + 1 - q) * h * SW)
        put(box, win, x + room / 2, h * SW / 2)
        if sg is not None and self.a.unit_after:
            nw = text(prices[i % len(prices)], BOLD, h * SW * 0.74, "#10131E", room - 12).shape[1]
            put(box, sg, x + nw + sg.shape[1] / 2, h * SW / 2)
        put(out, box, self.X(0.507), y2 + down, s0, hide)

    # ---- cảnh 3: chữ từng cụm
    def say(self, t):
        W, H = self.W, self.H
        out = blank(W, H, "#FFFFFF")
        if t < 6.58: out = self.store(t + self.dx)
        ink = blend(self.deep, "#102A50", 0.4)
        cx, cy = W / 2, H / 2
        if t < 7.47 and t > 6.55:
            s = self.words[0]
            im = self.memo("w0", lambda: self.t(s, BLACK, 0.062, ink, 0.72 if self.b == 1 else 0.86))
            z = keys(t, [(6.55, 0.6), (6.75, 0.61), (6.82, 0.78), (6.88, 0.88), (6.95, 0.94), (7.1, 1.0), (7.45, 1.0)])
            if t < 6.66:  # vài khung đầu chữ giãn thưa, nhoè
                th = self.memo("w0s", lambda: self.t(s, BLACK, 0.026, ink, 0.6, 0.45))
                put(out, th, cx, cy, 1, seg(t, 6.55, 6.6))
            else: put(out, im, cx, cy, z, 1 - 0.75 * seg(t, 7.18, 7.45))
        for i, s in enumerate(self.words[1:]):
            a = 7.5 + 0.25 * i
            if a <= t < (a + 0.25 if i < len(self.words) - 2 else a + 0.33):
                im = self.t(s, BLACK, 0.07, ink, 0.6)
                put(out, im, cx, cy, mix(1.18, 0.9, e_out(seg(t, a, a + 0.2))), mix(0.3, 1, seg(t, a, a + 0.17)))
        return out

    # ---- cảnh 4: vòng tròn mở, logo có quỹ đạo sao
    def sky_bg(self):
        def mk():
            y = np.linspace(0, 1, self.H)
            top, bot = np.array(rgb(blend("#D3D3D8", self.main, 0.04))), np.array(rgb(blend(self.main, "#4455FF", 0.45) if self.blue else self.main))
            c = np.stack([np.interp(y, [0, 1], [top[i], bot[i]]) for i in range(3)], 1)
            g = np.repeat(c[:, None], self.W, 1)
            return np.dstack([g, np.full((self.H, self.W), 255.0)]).astype(np.uint8)
        return self.memo("sky", mk).copy()

    def star(self, r):
        n = round(r * 2) + 4
        y, x = np.mgrid[0:n, 0:n] - (n - 1) / 2
        x, y = np.abs(x) / r, np.abs(y) / r
        a = np.clip(1 - (np.sqrt(x) + np.sqrt(y)), 0, 1) * 5 + 0.35 * np.exp(-(x * x + y * y) * 9)
        a = (np.clip(a, 0, 1) * 255).astype(np.uint8)
        return np.dstack([a] * 4)

    def hello(self, t):
        W, H, SW, b = self.W, self.H, self.SW, self.b
        out = self.sky_bg()
        end = seg(t, 9.58, 9.73)
        R = keys(t, [(8.18, 0.0), (8.22, 0.055), (8.28, 0.145), (8.35, 0.24), (8.42, 0.46), (8.48, 0.68), (8.55, 1.1)]) * SW * max(1, math.hypot(W, H) / SW / 1.7)
        cx, cy = W / 2, self.Yb(0.475)
        if 8.36 < t < 8.62:  # quầng trắng toả ra
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
            r = np.hypot(xx - cx, yy - cy) / (SW * b)
            g = np.exp(-((r - mix(0.12, 0.62, seg(t, 8.36, 8.62))) / 0.07) ** 2) * 0.5 * (1 - seg(t, 8.45, 8.62))
            out[..., :3] = (out[..., :3] + (255 - out[..., :3]) * g[..., None]).astype(np.uint8)
        if t < 8.55:
            m = Image.new("L", (W * 2, H * 2), 0)
            ImageDraw.Draw(m).ellipse([(cx - R) * 2, (H / 2 - R) * 2, (cx + R) * 2, (H / 2 + R) * 2], fill=255)
            m = np.array(m.resize((W, H), Image.BOX))
            lay = cv2.multiply(out, cv2.merge([m] * 4), scale=1 / 255)
            lay[..., 3] = m
            out = over(blank(W, H, "#FFFFFF"), lay)
        if t < 8.31:
            im = self.t(self.words[-1], BLACK, 0.07, blend(self.deep, "#102A50", 0.4), 0.6) if len(self.words) > 1 else None
            return out if im is None else put(out, im, cx, H / 2, 0.9)
        rl = keys(t, [(8.31, 0.12), (8.35, 0.175), (8.42, 0.115), (8.55, 0.108), (8.7, 0.1), (8.9, 0.086), (9.1, 0.077), (9.3, 0.074)])
        q = seg(t, 8.34, 8.42) * (1 - seg(t, 8.95, 9.15))
        if q > 0:  # ba quỹ đạo và ba ngôi sao
            S = 2
            lay = np.zeros((H, W, 4), np.uint8)
            st = self.memo("st", lambda: self.star(0.046 * SW * b))
            A, B = rl * 1.55 * SW * b, rl * 1.02 * SW * b
            for j in range(3):
                an = 60 * j + (t - 8.4) * 95
                cv2.ellipse(lay, (round(cx * 8), round(cy * 8)), (round(A * 8), round(B * 8)), an, 0, 360, (190, 190, 190, 190), max(1, round(0.0016 * SW * b)), cv2.LINE_AA, 3)
            for j in range(3):
                an = math.radians(120 * j + 100 + (t - 8.4) * 150)
                put(lay, st, cx + A * math.cos(an), cy + A * 0.96 * math.sin(an), 1)
            out = over(out, fade(lay, q))
        put(out, self.logo, cx, cy, self.r(rl), 1 - end)
        nm = self.t(self.a.brand, BLACK, 0.044, self.deep, 0.66)
        p = e_out(seg(t, 8.59, 8.75))
        if p > 0:
            n = max(1, round(nm.shape[0] * p))
            y = self.Yb(keys(t, [(8.56, 0.69), (8.7, 0.665), (9.0, 0.64), (9.2, 0.628)]))
            put(out, nm[:n], cx, y - (nm.shape[0] - n) / 2, 1, 1 - end)
        for i, s in enumerate(split(self.a.desc)[:3]):
            a = 8.95 + 0.2 * i
            if t >= a:
                im = self.t(s, SEMI, 0.0215, "#FFFFFF", 0.8 if b == 1 else 0.88)
                put(out, im, cx, self.Yb(0.692 + 0.038 * i), 1, seg(t, a, a + 0.14) * (1 - end))
        return out

    # ---- cảnh 5: ưu đãi
    def deals(self, t):
        SW, b = self.SW, self.b
        out = self.sky_bg()
        n = len(self.offers)
        gap = 0.0885 if n < 4 else 0.08
        path = [[(9.72, 1.0), (9.75, 0.88), (9.82, 0.77), (9.89, 0.68), (9.95, 0.625), (10.02, 0.59), (10.15, 0.57), (10.35, 0.55), (10.6, 0.53), (10.95, 0.522)],
                [(9.84, 1.1), (9.89, 0.965), (9.95, 0.83), (10.02, 0.8), (10.15, 0.745), (10.35, 0.715), (10.6, 0.665), (10.8, 0.64), (11.1, 0.522 + gap)],
                [(10.15, 1.1), (10.22, 0.955), (10.29, 0.885), (10.42, 0.85), (10.6, 0.8), (10.8, 0.755), (11.1, 0.522 + 2 * gap)],
                [(10.35, 1.15), (10.45, 1.0), (10.6, 0.92), (10.8, 0.85), (11.1, 0.522 + 3 * gap)]]
        z = keys(t, [(9.72, 1.95), (9.82, 1.75), (9.89, 1.58), (10.02, 1.38), (10.2, 1.2), (10.6, 1.06), (11.0, 1.0)])
        k = self.b
        for i, s in enumerate(self.offers[:4]):
            if t < path[i][0][0]: continue
            im = self.memo(("of", i), lambda s=s: shadow(rbox_text(s, 0.275 * SW * k * 1.95, 0.041 * SW * k * 1.95, self.deep), 0.004 * SW, 0, 0.002 * SW, 0.35))
            q = z * (1 if i < 2 else 1 + (z - 1) * 0.4) / 1.95
            put(out, im, self.X(0.5), self.Yb(keys(t, path[i])), q)
        ti = self.t(self.a.offer_title, BLACK, 0.034, "#FFFFFF", 0.36)
        x = keys(t, [(9.85, 0.5), (10.3, 0.53), (10.6, 0.565), (10.95, 0.6)])
        y = keys(t, [(9.85, 0.255), (10.15, 0.3), (10.4, 0.345), (10.65, 0.385), (10.95, 0.4)])
        half = ti.shape[1] / 2
        lx = keys(t, [(9.95, 0.27), (10.15, 0.29), (10.35, 0.265), (10.6, 0.31), (10.95, 0.36)])
        x = mix(self.X(x), self.X(lx) + 0.092 * SW * b + half, e_io(seg(t, 10.2, 10.75)))   # về nằm sát logo
        put(out, ti, x, self.Yb(y), 1, seg(t, 9.86, 10.06))
        y = keys(t, [(9.72, -0.13), (9.95, -0.04), (10.09, 0.0), (10.15, 0.045), (10.22, 0.085), (10.29, 0.14), (10.35, 0.2), (10.42, 0.25), (10.55, 0.31), (10.7, 0.355), (10.95, 0.372)])
        put(out, self.logo, self.X(lx), self.Yb(y), self.r(keys(t, [(9.9, 0.1), (10.5, 0.09), (11, 0.083)])), 1)
        if t < 9.74: out = cv2.addWeighted(out, seg(t, 9.7, 9.74), self.hello(9.72), 1 - seg(t, 9.7, 9.74), 0)
        return out

    # ---- cảnh 6: màn kết
    def last(self, t):
        def mk():
            W, H, SW, b = self.W, self.H, self.SW, self.b
            out = self.sky_bg()
            c = blend("#C9CBE4" if self.blue else "#E2E2E2", self.main, 0.3)
            for x, y, z, rot, k, dx in ((0.0, 0.17, 0.34, -27, 0.95, 0.022), (0.2, 1.02, 0.52, 32, 0.32, -0.012), (1.02, 0.52, 0.34, 18, 0.35, -0.014)):   # các tấm giấy nghiêng
                q = z * max(SW, W * 0.9)
                im = shadow(rbox(q, q, q * 0.03, c), 0.018 * SW, dx * SW, 0.02 * SW, 0.55)
                put(out, im, x * W, y * H, 1, k, rot)
            put(out, self.logo, W / 2, self.Yb(0.3), self.r(0.1))
            sh = lambda im: shadow(im, 0.004 * SW, 0.001 * SW, 0.003 * SW, 0.5)  # noqa: E731
            put(out, sh(self.t(self.a.brand, BLACK, 0.042, "#FFFFFF", 0.62)), W / 2, self.Yb(0.478))
            put(out, sh(self.t(self.a.web_title, BOLD, 0.026, "#FFFFFF", 0.6)), W / 2, self.Yb(0.572))
            for i, s in enumerate(split(self.a.badges)[:3]):
                put(out, self.badge(s, i), W / 2, self.Yb(0.672 + 0.106 * i))
            if self.a.terms: put(out, sh(self.t(self.a.terms, SEMI, 0.019, "#FFFFFF", 0.9)), W / 2, self.H - 0.024 * SW * b if self.v == 1 else self.Yb(1.12))
            return out
        return self.memo("last", mk)

    def badge(self, s, i):
        """Nhãn đen: biểu tượng, dòng nhỏ, dòng địa chỉ (chia bằng dấu >)."""
        q = self.SW * self.b
        w, h = 0.272 * q, 0.064 * q
        out = rbox(w, h, h * 0.18, "#07080C")
        a, _, c = (x.strip() for x in s.partition(">"))
        n = round(h * 0.8)
        im = Image.new("RGBA", (n * 4, n * 4), (0, 0, 0, 0))
        d, m = ImageDraw.Draw(im), n * 4 - 1
        lw = max(2, round(n * 0.2))
        if i % 2 == 0:  # điện thoại
            d.rounded_rectangle([m * 0.24, m * 0.04, m * 0.76, m * 0.96], m * 0.1, fill=self.sky, outline="#FFFFFF", width=lw)
            d.line([(m * 0.42, m * 0.85), (m * 0.58, m * 0.85)], fill="#FFFFFF", width=lw)
        else:  # quả địa cầu
            d.ellipse([m * 0.05, m * 0.05, m * 0.95, m * 0.95], fill=self.main, outline="#FFFFFF", width=lw)
            d.ellipse([m * 0.31, m * 0.05, m * 0.69, m * 0.95], outline="#FFFFFF", width=lw)
            for y in (0.32, 0.5, 0.68): d.line([(m * 0.1, m * y), (m * 0.9, m * y)], fill="#FFFFFF", width=round(lw * 0.8))
        put(out, from_pil(im.resize((n, n), Image.LANCZOS)), h * 0.55, h / 2)
        room = w - h * 1.2
        for z, y, x, f in ((0.24, 0.27, a, SEMI), (0.34, 0.66, c, BOLD)) if c else ((0.36, 0.5, a, BOLD),):
            g = text(x, f, h * z, "#FFFFFF", room)
            put(out, g, h * 1.08 + g.shape[1] / 2, h * y)
        return out

    def bye(self, t):
        def mk():
            out = self.sky_bg()
            return put(out, self.t(self.a.slogan, BLACK, 0.052, "#FFFFFF", 0.86, 0.03), self.W / 2, self.H * 0.495)
        return self.memo("bye", mk)


def rbox_text(s, w, h, bg):
    b = rbox(w, h, h * 0.42, bg)
    return center(b, text(s, SEMI, h * 0.62, "#FFFFFF", w * 0.9), 0, h * 0.01)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    common(p)
    p.add_argument("--brand", default="", help="tên ứng dụng, cửa hàng (bắt buộc)")
    p.add_argument("--logo", help="logo PNG tách nền hoặc ảnh vuông; bỏ trống thì dùng chữ cái đầu")
    p.add_argument("--bare", action="store_true", help="dùng logo nguyên dạng, không đặt lên đĩa trắng")
    p.add_argument("--title", default="CHỌN MÓN", help="tiêu đề góc trang")
    p.add_argument("--sub", default="bạn thích nhất", help="dòng nhỏ dưới tiêu đề")
    p.add_argument("--search", default="Tìm kiếm", help="chữ trong ô tìm kiếm")
    p.add_argument("--cats", default="Âm nhạc|Đọc sách|Viết lách|Trò chuyện", help="2-5 nhóm, cách nhau dấu |")
    p.add_argument("--items", default="|".join(ICONS), help="mỗi nhóm một ảnh PNG, một hình vẽ sẵn (" + ", ".join(ICONS) + ") hoặc một biểu tượng cảm xúc")
    p.add_argument("--item-names", default="", help="tên món dưới ảnh (mặc định lấy tên nhóm)")
    p.add_argument("--prices", default="0|99|149|249", help="giá từng món")
    p.add_argument("--unit", default="K", help="đơn vị tiền; '' để bỏ")
    p.add_argument("--unit-before", action="store_true", help="đặt đơn vị trước số ($ 9.99)")
    p.add_argument("--cta", default="Thêm vào giỏ", help="nút cạnh giá")
    p.add_argument("--words", default="học trọn vẹn|mỗi ngày|cùng|bạn", help="cụm đầu rồi 1-5 từ nối nhau")
    p.add_argument("--desc", default="Mọi thứ bạn cần nằm trong một ứng dụng|Dễ dùng, gọn nhẹ, mở ra là học được ngay", help="mô tả 1-3 dòng")
    p.add_argument("--offer-title", default="Có gì hay?", help="tiêu đề cảnh ưu đãi")
    p.add_argument("--offers", default="ƯU ĐÃI RIÊNG|MÃ GIẢM GIÁ|QUÀ MỖI TUẦN", help="2-4 ưu đãi")
    p.add_argument("--web-title", default="tìm chúng tôi tại", help="dòng nhỏ màn kết")
    p.add_argument("--badges", default="Tải ứng dụng > tenban.vn/app|Mở trên trình duyệt > www.tenban.vn", help="1-3 nhãn đen: dòng nhỏ > địa chỉ")
    p.add_argument("--terms", default="", help="dòng điều kiện cuối trang")
    p.add_argument("--slogan", default="Mở là mê", help="câu cuối")
    p.add_argument("--main", default="#2F74EA", help="màu chính")
    p.add_argument("--navy", default="#070A66", help="màu đậm: logo, hạt, nhãn")
    p.add_argument("--sky", default="#25A8FF", help="màu sáng: sóng dưới")
    p.add_argument("--music", help="nhạc nền")
    p.add_argument("--speed", type=float, default=1.0)
    a = p.parse_args()
    a.brand = " ".join(split(a.brand))
    if not a.brand: die("cần --brand tên ứng dụng hoặc cửa hàng")
    n = len(split(a.cats))
    if not 2 <= n <= 5: die(f"--cats cần 2-5 nhóm, đang có {n}")
    items = [x for x in re.split(r"[,|]", a.items) if x.strip()]
    if len(items) != n:
        if a.items == p.get_default("items"): a.items = "|".join((items * 2)[:n])
        else: die(f"--items có {len(items)} món nhưng --cats có {n} nhóm")
    if len(split(a.prices)) != n:
        if a.prices == p.get_default("prices"): a.prices = "|".join((split(a.prices) + ["99"])[:n])
        else: die(f"--prices có {len(split(a.prices))} giá nhưng --cats có {n} nhóm")
    if a.item_names and len(split(a.item_names)) != n: die(f"--item-names cần {n} tên")
    if not 1 <= len(split(a.words)) <= 6: die("--words cần 1-6 cụm")
    if not 1 <= len(split(a.offers)) <= 4: die("--offers cần 1-4 ưu đãi")
    if not 0.4 <= a.speed <= 2: die("--speed từ 0.4 đến 2")
    for f in [a.logo, a.music] + [x.strip() for x in items if Path(x.strip()).suffix]:
        if f and not Path(f).is_file(): die(f"không thấy tệp {f}")
    for f in (BOLD, BLACK, SEMI):
        if not Path(f).is_file(): die(f"thiếu font {f}")
    for c in (a.main, a.navy, a.sky): rgb(c)
    a.unit_after = not a.unit_before
    sh = show_from(a, "gioi thieu ung dung")
    app = App(a, sh.W, sh.H)
    d1, d2 = app.dx, app.dx + app.dw
    say_end = 8.18 + app.dw
    # (tên, đầu, cuối theo giờ xuất ở tốc độ 1, độ lệch về giờ gốc)
    plan = [("hat-logo", 0, 2.35, 0, app.intro), ("trang-mon", 2.35, 6.58 + d1, 0, app.store), ("chu", 6.58 + d1, say_end + d1, d1, app.say),
            ("logo", say_end + d1, 9.7 + d2, d2, app.hello), ("uu-dai", 9.7 + d2, 11.4 + d2, d2, app.deals), ("man-ket", 11.4 + d2, 13.0 + d2, d2, app.last), ("cau-cuoi", 13.0 + d2, 14.0 + d2, d2, app.bye)]
    for nm, x, y, off, fn in plan:
        s, e = sh.snap(x / a.speed), sh.snap(y / a.speed)
        sh.scenes.append(Layer(nm, 0, e - s, lambda t, fn=fn, s=s, off=off: fn((t + s) * a.speed - off + 1e-4)))
    if a.music: sh.audio.append({"src": a.music, "start": 0, "duration": sh.dur, "volume": 0.9, "fade_out": 0.6})
    deliver(sh, a)


if __name__ == "__main__":
    main()
