"""Phần vẽ của thiệp sinh nhật: chữ chạy, nền, đồ trang trí, chuyển cảnh. Không chạy trực tiếp, dùng qua bdaykit.py.

Ảnh là mảng RGBA uint8, màu đã nhân alpha. Vị trí tính theo phần của khung: x theo bề ngang, y theo chiều cao.
"""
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
from layerkit import FONT, blank, clamp, damped, e_back, e_expo, e_io, e_out, fade, from_pil, mix, over, rgb, seg  # noqa: E402

WIN = "C:/Windows/Fonts/"
RED, GREEN, ORANGE, BLUE, PINK = "#EC1C24", "#0A7A0A", "#FF8A00", "#0A90F5", "#F542A8"


def nfc(s): return unicodedata.normalize("NFC", s)
def lerp(t, ks):
    """Nội suy êm qua các mốc [(giây, v1, v2...)]."""
    T = [q[0] for q in ks]
    if t <= T[0]: return ks[0][1:]
    if t >= T[-1]: return ks[-1][1:]
    i = max(j for j, q in enumerate(T) if q <= t)
    n = len(T)
    h, u = T[i + 1] - T[i], (t - T[i]) / (T[i + 1] - T[i])

    def slope(j, c):
        if j == 0 or j == n - 1: return 0.0
        return (ks[j + 1][c] - ks[j - 1][c]) / (T[j + 1] - T[j - 1])
    return tuple((2 * u ** 3 - 3 * u ** 2 + 1) * ks[i][c] + (u ** 3 - 2 * u ** 2 + u) * h * slope(i, c)
                 + (3 * u ** 2 - 2 * u ** 3) * ks[i + 1][c] + (u ** 3 - u ** 2) * h * slope(i + 1, c) for c in range(1, len(ks[0])))


# ------------------------------------------------------------------ dán, tô
def put(out, im, cx, cy, sx=1.0, sy=None, rot=0.0, k=1.0):
    """Dán ảnh có tâm ở (cx, cy) px, co giãn hai chiều, xoay thuận kim đồng hồ. Chỉ tính trong vùng ảnh chiếm."""
    sy = sx if sy is None else sy
    if sx <= 0.01 or sy <= 0.01 or k <= 0: return out
    while max(sx, sy) < 0.5 and min(im.shape[:2]) > 8:
        im = cv2.resize(im, (max(1, im.shape[1] // 2), max(1, im.shape[0] // 2)), interpolation=cv2.INTER_AREA)
        sx, sy = sx * 2, sy * 2
    H, W = out.shape[:2]
    h, w = im.shape[:2]
    r = math.radians(rot)
    c, s = math.cos(r), math.sin(r)
    hw, hh = (abs(c) * w * sx + abs(s) * h * sy) / 2 + 2, (abs(s) * w * sx + abs(c) * h * sy) / 2 + 2
    x0, y0, x1, y1 = max(0, math.floor(cx - hw)), max(0, math.floor(cy - hh)), min(W, math.ceil(cx + hw)), min(H, math.ceil(cy + hh))
    if x0 >= x1 or y0 >= y1: return out
    M = np.float32([[c * sx, -s * sy, 0], [s * sx, c * sy, 0]])
    M[0, 2] = cx - x0 - M[0, 0] * (w - 1) / 2 - M[0, 1] * (h - 1) / 2
    M[1, 2] = cy - y0 - M[1, 0] * (w - 1) / 2 - M[1, 1] * (h - 1) / 2
    g = cv2.warpAffine(im, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    out[y0:y1, x0:x1] = over(out[y0:y1, x0:x1], fade(g, k))
    return out


def crop(im):
    a = im[..., 3] > 8
    if not a.any(): return im
    ys, xs = np.where(a.any(1))[0], np.where(a.any(0))[0]
    return im[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1].copy()


def resize(im, w=None, h=None):
    k = w / im.shape[1] if w else h / im.shape[0]
    return cv2.resize(im, (max(1, round(im.shape[1] * k)), max(1, round(im.shape[0] * k))), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)


def pad(im, n): return cv2.copyMakeBorder(im, n, n, n, n, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))


def tint(m, color, k=1.0):
    """Mặt nạ (0-255, hoặc ảnh RGBA) thành ảnh một màu."""
    a = (m[..., 3] if m.ndim == 3 else m).astype(np.float32) * k / 255
    return np.dstack([a * c for c in rgb(color)] + [a * 255]).round().clip(0, 255).astype(np.uint8)


def masked(im, m): return cv2.multiply(im, cv2.merge([m] * 4), scale=1 / 255)
def disk(r): return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def sticker(im, line, color="#FFFFFF", soft=0.0, k=0.3):
    """Viền trắng quanh hình dán và bóng mềm phía dưới."""
    r = max(0, round(line))
    im = pad(im, r + round(soft * 3) + 2)
    out = np.zeros_like(im)
    a = cv2.dilate(im[..., 3], disk(r)) if r else im[..., 3]
    if soft: out = np.roll(tint(cv2.GaussianBlur(a, (0, 0), soft), "#5A2A3C", k), round(soft), 0)
    if r: out = over(out, tint(cv2.GaussianBlur(a, (0, 0), 0.8), color))
    return over(out, im)


def sketch(w, h, S=2):
    im = Image.new("RGBA", (round(w * S), round(h * S)), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def done(im, S=2): return from_pil(im.resize((max(1, im.width // S), max(1, im.height // S)), Image.LANCZOS))


def heart_pts(cx, cy, r, n=90, rot=0.0):
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    x, y = 16 * np.sin(a) ** 3, -(13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a))
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    x, y = x / 16 * r, (y - 2) / 16 * r
    return np.stack([cx + x * c - y * s, cy + x * s + y * c], 1)


def heart(r, color, blur=0.0, rot=0.0):
    n = round(r * 2.4 + blur * 6)
    im = Image.new("L", (n * 2, n * 2))
    ImageDraw.Draw(im).polygon([tuple(p) for p in heart_pts(n, n, r * 2, rot=rot)], fill=255)
    m = np.array(im.resize((n, n), Image.LANCZOS))
    return tint(cv2.GaussianBlur(m, (0, 0), blur) if blur else m, color)


def rounded(w, h, r, color):
    im, d = sketch(w, h)
    d.rounded_rectangle([0, 0, im.width - 1, im.height - 1], r * 2, fill=color)
    return done(im)


def noise(rng, W, H, n, octaves=4):
    """Nhiễu mịn 0-1, n ô theo bề ngang."""
    acc, k = np.zeros((H, W), np.float32), 1.0
    for o in range(octaves):
        nx = max(2, round(n * 2 ** o))
        g = rng.random((max(2, round(nx * H / W)) + 1, nx + 1)).astype(np.float32)
        acc += cv2.resize(g, (W, H), interpolation=cv2.INTER_CUBIC) * k
        k *= 0.5
    return (acc - acc.min()) / (acc.max() - acc.min() + 1e-6)


def grad(W, H, stops):
    """Nền chuyển màu dọc: [(vị trí 0-1, màu)]."""
    y = np.linspace(0, 1, H)
    c = np.stack([np.interp(y, [s[0] for s in stops], [rgb(s[1])[i] for s in stops]) for i in range(3)], 1)
    out = np.full((H, W, 4), 255, np.uint8)
    out[..., :3] = c[:, None].round().astype(np.uint8)
    return out


def blend(m, a, b):
    """Trộn hai màu theo bản đồ m 0-1, ra nền kín."""
    out = np.full((*m.shape, 4), 255, np.uint8)
    A, B = np.array(rgb(a), np.float32), np.array(rgb(b), np.float32)
    out[..., :3] = (A + (B - A) * np.clip(m, 0, 1)[..., None]).round().astype(np.uint8)
    return out


# ------------------------------------------------------------------ chữ
def face(path, size): return ImageFont.truetype(path if path and Path(path).is_file() else FONT, max(6, round(size)))


def missing(path, text):
    f = face(path, 60)
    nd = bytes(f.getmask("\uffff"))
    return sorted({c for c in text if not c.isspace() and bytes(f.getmask(c)) == nd})


class Line:
    """Một dòng chữ, mỗi chữ cái một hình riêng để chạy từng chữ."""

    def __init__(self, text, font, size, color, maxw=1e9, stroke=0.0, sc="#FFFFFF", hard=None, soft=0.0, track=0.0, shear=0.0, stroke2=0.0, sc2="#FFFFFF"):
        """stroke, stroke2: hai lớp viền (phần của cỡ chữ). hard: (dx, dy, màu) bóng cứng. soft: bóng mềm. track: giãn chữ."""
        self.text = text = nfc(text)
        f = face(font, size)
        w = f.getlength(text) + track * size * max(0, len(text) - 1)
        if w > maxw:
            size *= maxw / w
            f = face(font, size)
        self.size = size
        asc, desc = f.getmetrics()
        n = round(size * (0.25 + stroke + stroke2 + abs(shear) * 0.6))
        self.back, self.front, self.x = [], [], []
        xs = [f.getlength(text[:i]) + track * size * i for i in range(len(text) + 1)]
        self.w = xs[-1] - (track * size if len(text) else 0)
        cap = f.getbbox("H", anchor="ls")
        self.cap, my = -cap[1], n + asc + cap[1] / 2   # tâm dọc của chữ in hoa
        for i, c in enumerate(text):
            adv = f.getlength(c)
            self.x.append(xs[i] + adv / 2 - self.w / 2)
            if c.isspace():
                self.back.append(None)
                self.front.append(None)
                continue
            W, H = math.ceil(adv) + 2 * n, asc + desc + 2 * n

            def draw(sw, fill):
                im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                ImageDraw.Draw(im).text((n, n + asc), c, font=f, fill=fill, anchor="ls", stroke_width=round(sw), stroke_fill=fill)
                a = from_pil(im)
                if shear:
                    a = cv2.warpAffine(a, np.float32([[1, -shear, shear * (n + asc - self.cap / 2)], [0, 1, 0]]), (W, H), flags=cv2.INTER_LINEAR)
                return self._center(a, my)
            fr, bk = draw(0, color), None
            if stroke: bk = draw(stroke * size, sc)
            if stroke2: bk = over(draw((stroke + stroke2) * size, sc2), bk if bk is not None else fr)
            if hard:
                s = np.roll(tint(bk if bk is not None else fr, hard[2]), (round(hard[1] * size), round(hard[0] * size)), (0, 1))
                bk = s if bk is None else over(s, bk)
            if soft:
                s = tint(cv2.GaussianBlur((bk if bk is not None else fr)[..., 3], (0, 0), soft * size), "#20303A", 0.4)
                s = np.roll(s, round(soft * size * 0.8), 0)
                bk = s if bk is None else over(s, bk)
            self.back.append(bk)
            self.front.append(fr)
        self._whole = None
        self.rng = np.random.default_rng(len(text) * 7 + 3)
        self.rnd = self.rng.random((len(text) + 1, 4))

    @staticmethod
    def _center(a, my):
        """Đệm trên hoặc dưới để tâm chữ in hoa nằm giữa ảnh."""
        h = a.shape[0]
        d = round(2 * my - h)
        return cv2.copyMakeBorder(a, max(0, -d), max(0, d), 0, 0, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))

    def whole(self):
        if self._whole is None:
            h = max([a.shape[0] for a in self.front if a is not None] or [4])
            w = math.ceil(self.w + self.size * 1.6)
            out = blank(w, h)
            for L in (self.back, self.front):
                for a, x in zip(L, self.x):
                    if a is not None: put(out, a, w / 2 + x, h / 2)
            self._whole = out
        return self._whole

    def draw(self, out, x, y, rot=0.0, state=None, scale=1.0, k=1.0):
        """state(i, n) trả (dx, dy, phóng, xoay, độ rõ) của chữ thứ i, hoặc None nếu chưa hiện."""
        if state is None: return put(out, self.whole(), x, y, scale, None, rot, k)
        c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        n, st = len(self.text), []
        for i in range(n):
            if self.front[i] is None: continue
            v = state(i, n)
            if v and v[4] > 0.01: st.append((i, v))
        for L in (self.back, self.front):
            for i, (dx, dy, z, r, a) in st:
                if L[i] is None: continue
                px = (self.x[i] + dx) * scale
                put(out, L[i], x + px * c - dy * s, y + px * s + dy * c, z * scale, None, rot + r, min(1, a) * k)
        return out


def show(out, ln, x, y, t, kind="quet", rot=0.0, scale=1.0, k=1.0):
    """Vẽ dòng chữ ln ở (x, y) px, t giây sau khi bắt đầu, theo kiểu hiện chữ. Trước 0 thì chưa hiện."""
    if t < 0: return out
    W, sz, R = out.shape[1], ln.size, ln.rnd
    if t >= END.get(kind, 0.6) + (len(ln.text) * 0.055 if kind == "go" else 0): return ln.draw(out, x, y, rot, None, scale, k)
    st = None
    if kind == "go":        # gõ từng chữ
        def st(i, n): return (0, 0, 1, 0, 1) if t >= i * 0.055 else None
    elif kind == "quet":    # mờ dần từ trái sang phải
        def st(i, n):
            p = seg(t, i / n * 0.34, i / n * 0.34 + 0.2)
            return -(1 - e_out(p)) * sz * 0.5, 0, 1, 0, p
    elif kind == "mo":      # các chữ hiện lộn xộn
        def st(i, n):
            p = seg(t, R[i][0] * 0.3, R[i][0] * 0.3 + 0.2)
            return 0, 0, mix(1.15, 1, p), 0, p
    elif kind in ("bung", "khep"):  # chữ bay tứ tung, tụ lại giãn rộng, rồi khép vào
        t2 = t if kind == "bung" else t + 0.24
        wide = 1.36 - 0.36 * e_io(seg(t2, 0.55, 0.85))
        fly = e_expo(seg(t2, 0.08, 0.26))

        def st(i, n):
            fx, fy = (R[i][0] - 0.5) * W * 1.3, (R[i][1] - 0.4) * W * 1.2
            return mix(fx, ln.x[i] * (wide - 1), fly), mix(fy, 0, fly), 1, (R[i][2] - 0.5) * 220 * (1 - fly), 1
    elif kind == "roi":     # chữ rơi từ trên xuống, chạm rồi nhún
        def st(i, n):
            q = t - R[i][0] * 0.16
            p = seg(q, 0, 0.18)
            return (R[i][1] - 0.5) * sz * (1 - p), -(1 - p * p) * W * 0.17 - abs(damped(q - 0.18, 3, 9)) * sz * 0.16 * (q > 0.18), 1, (R[i][2] - 0.5) * 60 * (1 - p), p * 1.6
    elif kind == "bay":     # chữ to bay từ hai bên về chỗ
        def st(i, n):
            p = e_out(seg(t, i / n * 0.3, i / n * 0.3 + 0.28))
            return (1 - p) * (R[i][0] - 0.5) * W * 0.9, 0, mix(2.1, 1, p), 0, 0.15 + 0.85 * p if p > 0 else 0
    elif kind == "cuon":    # chữ to rồi co lại theo đợt sóng
        def st(i, n):
            p = seg(t, i / n * 0.4, i / n * 0.4 + 0.2)
            return 0, 0, 1 + 0.45 * math.sin(math.pi * p) * (1 - p * 0.5), 0, p * 1.5
    elif kind == "dan":     # chữ nhỏ giãn rộng rồi về cỡ
        p = e_out(seg(t, 0, 0.3))

        def st(i, n): return ln.x[i] * 0.55 * (1 - p), 0, mix(0.55, 1, p), 0, p * 2
    if st: return ln.draw(out, x, y, rot, st, scale, k)
    im = ln.whole()
    h, w = im.shape[:2]
    if kind == "truot":     # trượt vào từ mép trái
        return put(out, im, mix(-w * 0.6, x, e_expo(seg(t, 0, 0.45))), y, scale, None, rot, k)
    if kind == "bat":       # bật to
        return put(out, im, x, y, scale * max(0.02, e_back(seg(t, 0, 0.3))), None, rot, k)
    if kind == "ma":        # rơi vào chỗ rồi toả một bóng khổng lồ
        if t > 0.18:
            q = seg(t, 0.18, 0.62)
            put(out, im, x, y, scale * mix(1.0, 3.1, e_expo(min(1, q * 2.2))), None, rot, 0.42 * (1 - q) * k)
        p = e_out(seg(t, 0, 0.2))
        return put(out, im, x, y + (1 - p) * h * 0.6, scale * mix(0.7, 1, p), None, rot, p * k)
    if kind == "soc":       # kéo thành sọc dọc rồi thu về
        p = e_io(seg(t, 0, 0.55))
        amp = (1 - p) * h * 0.5
        y0 = np.arange(h + 2 * round(h * 2.2), dtype=np.float32)[:, None] - round(h * 2.2)
        j = (R[:1, 0] + np.sin(np.arange(w, dtype=np.float32) * 1.7) * 0.5 + 0.5)[None] * amp
        Y = np.where(y0 < h / 2, np.minimum(y0 + j, h / 2), np.maximum(y0 - j, h / 2)).astype(np.float32)
        g = cv2.remap(im, np.broadcast_to(np.arange(w, dtype=np.float32)[None], Y.shape).copy(), Y, cv2.INTER_LINEAR)
        return put(out, g, x, y, scale, None, rot, (0.35 + 0.65 * p) * k)
    if kind == "dat":       # nhô lên từ một vạch
        p = e_out(seg(t, 0, 0.3))
        g = im.copy()
        g[:round(h * (1 - p) * 0.62)] = 0
        return put(out, g, x, y, scale, None, rot, k)
    if kind == "tia":       # hiện trong bụi vàng
        p = seg(t, 0, 0.4)
        m = np.clip((np.linspace(0, 1, w)[None] * -0.6 + p * 1.6) / 0.35, 0, 1)
        put(out, masked(im, (np.repeat(m, h, 0) * 255).astype(np.uint8)), x, y, scale, None, rot, k)
        rng = np.random.default_rng(11)
        for a, b, c in rng.random((26, 3)):
            q = seg(t, a * 0.3, a * 0.3 + 0.3)
            if 0 < q < 1: star(out, x + (a - 0.5) * w, y + (b - 0.5) * h * 0.9 - q * 10, W * (0.006 + c * 0.012), "#FFF3B0", math.sin(math.pi * q))
        return out
    return ln.draw(out, x, y, rot, None, scale, k)


END = {"go": 0.05, "quet": 0.56, "mo": 0.52, "bung": 0.86, "khep": 0.62, "roi": 0.7, "bay": 0.6, "cuon": 0.62, "dan": 0.3, "truot": 0.45, "bat": 0.3, "ma": 0.62, "soc": 0.55, "dat": 0.3, "tia": 0.62}


def arc(out, ln, cx, cy, r, mid=-90.0, t=None, spread=1.0):
    """Chữ chạy theo cung tròn bán kính r, mid là góc giữa (độ, -90 là đỉnh). t: hiện dần từng chữ."""
    a0 = [mid + math.degrees(x / r) * spread for x in ln.x]
    for L in (ln.back, ln.front):
        for i, im in enumerate(L):
            if im is None or (t is not None and t < i * 0.04): continue
            g = math.radians(a0[i])
            put(out, im, cx + r * math.cos(g), cy + r * math.sin(g), 1, None, a0[i] + 90, 1 if t is None else seg(t, i * 0.04, i * 0.04 + 0.12))
    return out


def arc_word(ln, r):
    """Chữ cong thành một hình dán (kiểu nhãn dán CẢM ƠN)."""
    n = math.ceil(ln.w / 2 + ln.size * 2)
    out = blank(2 * n, 2 * n)
    return crop(arc(out, ln, n, n + r * 0.6, r))


def balloon(text, font, size, color, maxw):
    """Chữ bong bóng căng phồng: bo tròn, bóng sáng phía trên, mép dưới đậm."""
    S = 2
    f = face(font, size * S)
    w = f.getlength(text)
    if w > maxw * S: f = face(font, size * S * maxw * S / w)
    px = f.size
    asc, desc = f.getmetrics()
    n = round(px * 0.3)
    im = Image.new("L", (math.ceil(f.getlength(text)) + 2 * n, asc + desc + 2 * n))
    ImageDraw.Draw(im).text((n, n + asc), text, font=f, fill=255, anchor="ls", stroke_width=round(px * 0.028))
    m = cv2.GaussianBlur(np.array(im), (0, 0), px * 0.02)
    m = np.clip((m.astype(np.float32) - 118) * 12, 0, 255).astype(np.uint8)   # bo tròn góc
    R = px * 0.085
    d = np.minimum(cv2.distanceTransform((m > 127).astype(np.uint8), cv2.DIST_L2, 5) / R, 1)
    z = cv2.GaussianBlur(np.sqrt(np.clip(1 - (1 - d) ** 2, 0, 1)) * R, (0, 0), px * 0.014)
    gx, gy = cv2.Sobel(z, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(z, cv2.CV_32F, 0, 1, ksize=3) / 8
    ln = np.sqrt(gx ** 2 + gy ** 2 + 1)
    nx, ny, nz = -gx / ln, -gy / ln, 1 / ln
    lit = np.clip(nx * -0.42 + ny * -0.62 + nz * 0.66, 0, 1)
    spec = np.clip(nx * -0.33 + ny * -0.55 + nz * 0.77, 0, 1) ** 38
    rim = np.clip(ny * 0.8 + nx * 0.35 - 0.35, 0, 1)
    c = np.array(rgb(color), np.float32)
    dark = c * np.array([0.86, 0.52, 0.72], np.float32)
    v = dark + (c - dark) * np.clip(lit * 1.25, 0, 1)[..., None]
    v += (255 - v) * np.clip(spec * 1.15 + rim * 0.35 + np.clip(lit - 0.86, 0, 1) * 1.6, 0, 1)[..., None]
    a = m.astype(np.float32)[..., None] / 255
    out = np.dstack([v * a, a * 255]).clip(0, 255).astype(np.uint8)
    out = cv2.resize(out, (out.shape[1] // S, out.shape[0] // S), interpolation=cv2.INTER_AREA)
    return sticker(crop(out), 0, soft=size * 0.05, k=0.35)


# ------------------------------------------------------------------ đồ trang trí
def star(out, x, y, r, color="#FFFFFF", k=1.0, rot=0.0):
    """Ngôi sao lấp lánh bốn cánh."""
    if k <= 0.02 or r < 1: return out
    n = 48
    if color not in _STAR:
        yy, xx = np.mgrid[-1:1:n * 2j, -1:1:n * 2j]
        d = np.abs(xx) * np.abs(yy) * 60 + (xx ** 2 + yy ** 2) * 3.2
        _STAR[color] = tint((np.clip(1.25 * np.exp(-d * 2.2) - 0.06, 0, 1) * 255).astype(np.uint8), color)
    return put(out, _STAR[color], x, y, r / n, None, rot, k)


_STAR = {}


def twinkle(out, t, box, n, seed, r, color="#FFFFFF"):
    """n ngôi sao nhấp nháy trong vùng box = (x0, y0, x1, y1) px."""
    for a, b, c, d in np.random.default_rng(seed).random((n, 4)):
        star(out, mix(box[0], box[2], a), mix(box[1], box[3], b), r * (0.5 + c), color, max(0, math.sin((t * (0.7 + d) + c * 3) * math.pi * 1.4)))
    return out


def sun(W, H, x, y, k=1.0):
    """Quầng nắng và tia sáng toả từ góc."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx, dy = (xx - x * W) / W, (yy - y * H) / W
    d, a = np.hypot(dx, dy), np.arctan2(dy, dx)
    ray = sum(np.clip(np.cos(a * f + p), 0, 1) ** q for f, p, q in ((9, 0.4, 14), (14, 2.0, 24), (5, 4.4, 10), (23, 1.1, 30)))
    m = np.exp(-d * 7) * 1.3 + ray * np.exp(-d * 3.0) * 0.26 + np.exp(-d * 2.4) * 0.22
    return tint((np.clip(m * k, 0, 1) * 255).astype(np.uint8), "#FFFFFF")


def clouds(W, H, y0, y1, seed=2, k=1.0):
    """Dải mây bông trắng giữa y0 và y1 (phần của chiều cao)."""
    rng = np.random.default_rng(seed)
    w, h = W // 2, H // 2
    S, A = np.zeros((h, w), np.float32), np.zeros((h, w), np.float32)
    for _ in range(9):
        cx, base, size = rng.uniform(-0.05, 1.05) * w, mix(y0, y1, rng.uniform(0.45, 1.0)) * h, rng.uniform(0.1, 0.24) * w
        for _ in range(150):
            u = rng.normal(0, 0.55)
            top = math.exp(-u * u * 1.6) * size * rng.uniform(0.55, 1.0)
            r = size * rng.uniform(0.09, 0.24)
            v = rng.uniform(0, 1) ** 0.8
            x, y = cx + u * size * 1.6, base - top * v
            cv2.circle(A, (round(x), round(y)), round(r), 1.0, -1)
            cv2.circle(S, (round(x - r * 0.2), round(y - r * 0.25)), round(r * 0.85), float(0.62 + 0.38 * v), -1)
    n1, n2 = noise(rng, w, h, 14, 4) - 0.5, noise(rng, w, h, 14, 4) - 0.5
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    A = cv2.GaussianBlur(A, (0, 0), w * 0.006)
    S = cv2.GaussianBlur(S, (0, 0), w * 0.010)
    mx, my = xx + n1 * w * 0.09, yy + n2 * w * 0.09
    A, S = cv2.remap(A, mx, my, cv2.INTER_LINEAR), cv2.remap(S, mx, my, cv2.INTER_LINEAR)
    A *= np.clip(0.55 + 0.9 * noise(rng, w, h, 9, 5), 0, 1) * k
    c = np.array([196, 222, 246], np.float32) + (np.array([255, 255, 255], np.float32) - np.array([196, 222, 246], np.float32)) * np.clip(S * 1.15 - 0.1, 0, 1)[..., None]
    out = np.dstack([c * A[..., None], A * 255]).clip(0, 255).astype(np.uint8)
    return cv2.resize(out, (W, H), interpolation=cv2.INTER_CUBIC)


def smoke(W, H, top, seed=5, k=1.0, color="#FFFFFF"):
    """Khói trắng bốc từ đáy lên tới top (phần của chiều cao)."""
    rng = np.random.default_rng(seed)
    m = noise(rng, W, H, 5, 5)
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    a = np.clip((y - top) / (1 - top) * 1.9 - (1 - m) * 0.95, 0, 1)
    return tint((cv2.GaussianBlur(a, (0, 0), W * 0.008) * 255 * k).astype(np.uint8), color)


def grass(W, H, top, seed=1, haze=0.7, flowers=True):
    """Bãi cỏ có hoa nhỏ, sương trắng ở đáy."""
    rng = np.random.default_rng(seed)
    out = blank(W, H)
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    hill = top + 0.012 * np.sin(np.linspace(0, 7, W))[None] + 0.02 * np.linspace(1, 0, W)[None] ** 2
    m = np.clip((y - hill) * H / 3, 0, 1)
    c = blend(np.clip((y - top) / (1 - top), 0, 1) * np.ones((1, W), np.float32), "#A6D65A", "#5FA82E")
    out = masked(c, (m * 255).astype(np.uint8))
    im, d = sketch(W, H * (1 - top) + W * 0.12, 1)
    y0 = H * top - W * 0.12
    cols = ["#6DB535", "#86C843", "#A9DA62", "#4E9A28", "#C3E67E", "#3F8A22"]
    for i in range(round(1500)):
        yb = rng.uniform(0, 1) ** 0.8
        by = W * 0.12 + yb * H * (1 - top)
        x, h, b = rng.uniform(0, W), W * rng.uniform(0.02, 0.055) * (0.6 + yb), rng.normal(0, 0.25)
        w = max(1.0, W * 0.0028)
        d.polygon([(x - w, by), (x + b * h * 0.5, by - h * 0.6), (x + b * h, by - h), (x + b * h * 0.5 + w, by - h * 0.55), (x + w, by)], fill=cols[rng.integers(6)])
    if flowers:
        for _ in range(46):
            x, fy, r = rng.uniform(0, W), W * 0.12 + rng.uniform(0.1, 0.95) * H * (1 - top), W * rng.uniform(0.004, 0.009)
            col = ["#FFFFFF", "#FFB4D0", "#FFF3A0"][rng.integers(3)]
            for q in range(5): d.ellipse([x + r * math.cos(q * 1.257) - r * .7, fy + r * math.sin(q * 1.257) - r * .7, x + r * math.cos(q * 1.257) + r * .7, fy + r * math.sin(q * 1.257) + r * .7], fill=col)
            d.ellipse([x - r * .5, fy - r * .5, x + r * .5, fy + r * .5], fill="#F6B820")
    g = from_pil(im)
    h0 = round(y0)
    out[h0:h0 + g.shape[0]] = over(out[h0:h0 + g.shape[0]], g[:H - h0])
    if haze: out = over(out, tint((np.clip((y - top) / (1 - top), 0, 1) ** 1.2 * 255 * haze * np.ones((1, W))).astype(np.uint8), "#FFFFFF"))
    return out


def daisy(r):
    im, d = sketch(r * 2.2, r * 2.2, 4)
    c = im.width / 2
    for q in range(14):
        p, _ = sketch(r * 2.2, r * 2.2, 4)
        ImageDraw.Draw(p).ellipse([c - r * 0.62, c - r * 4 * 1.0, c + r * 0.62, c - r * 0.9], fill="#FFFFFF", outline="#E3E6DA", width=2)
        im.alpha_composite(p.rotate(q * 360 / 14, Image.BICUBIC))
    d.ellipse([c - r * 1.15, c - r * 1.15, c + r * 1.15, c + r * 1.15], fill="#E9C412")
    return done(im, 4)


def bow(w, color="#69A7DB", dark="#3F7CB8"):
    """Nơ ruy băng vẽ phẳng."""
    S = 3
    im, d = sketch(w, w * 0.95, S)
    W = w * S

    def bez(*p):
        t = np.linspace(0, 1, 24)[:, None]
        p = [np.array(q, float) * W for q in p]
        return [tuple(v) for v in (1 - t) ** 3 * p[0] + 3 * (1 - t) ** 2 * t * p[1] + 3 * (1 - t) * t ** 2 * p[2] + t ** 3 * p[3]]
    for s in (1, -1):
        m = lambda x: 0.5 + s * x  # noqa: E731
        d.polygon(bez((m(0.02), 0.36), (m(0.10), 0.52), (m(0.20), 0.62), (m(0.20), 0.86)) + bez((m(0.20), 0.86), (m(0.24), 0.80), (m(0.28), 0.80), (m(0.34), 0.82))
                  + bez((m(0.34), 0.82), (m(0.30), 0.62), (m(0.16), 0.48), (m(0.03), 0.30)), fill=color)
        d.polygon(bez((m(0.0), 0.33), (m(0.14), 0.05), (m(0.44), -0.04), (m(0.48), 0.12)) + bez((m(0.48), 0.12), (m(0.50), 0.34), (m(0.20), 0.46), (m(0.0), 0.33)), fill=color)
        d.polygon(bez((m(0.07), 0.29), (m(0.18), 0.14), (m(0.34), 0.08), (m(0.40), 0.16)) + bez((m(0.40), 0.16), (m(0.40), 0.28), (m(0.22), 0.36), (m(0.07), 0.29)), fill=(0, 0, 0, 0))
        d.line(bez((m(0.03), 0.31), (m(0.12), 0.24), (m(0.18), 0.22), (m(0.24), 0.22)), fill=dark, width=round(W * 0.007))
        d.line(bez((m(0.03), 0.36), (m(0.12), 0.38), (m(0.18), 0.37), (m(0.26), 0.36)), fill=dark, width=round(W * 0.007))
    d.rounded_rectangle([W * 0.44, W * 0.25, W * 0.56, W * 0.40], W * 0.045, fill=color, outline=dark, width=round(W * 0.007))
    return done(im, S)


def bubble(r):
    """Bong bóng xà phòng ánh cầu vồng."""
    n = round(r)
    yy, xx = np.mgrid[-1.02:1.02:2 * n * 1j, -1.02:1.02:2 * n * 1j].astype(np.float32)
    d = np.hypot(xx, yy)
    a = np.arctan2(yy, xx)
    m = np.clip((1 - d) * n, 0, 1)
    rim = np.clip((d - 0.55) / 0.45, 0, 1) ** 2.2
    hue = (a * 1.4 + d * 5 + np.sin(xx * 4 + yy * 3))
    c = np.dstack([0.78 + 0.22 * np.cos(hue + p) for p in (0, 2.1, 4.2)]) * 255
    hi = np.exp(-(((xx + 0.42) / 0.20) ** 2 + ((yy + 0.52) / 0.12) ** 2) * 1.6) + 0.6 * np.exp(-(((xx - 0.48) / 0.12) ** 2 + ((yy - 0.55) / 0.08) ** 2) * 1.6)
    k = np.clip(0.10 + rim * 0.75, 0, 1)
    k2 = np.clip(k + hi, 0, 1)
    c = c + (255 - c) * np.clip(hi, 0, 1)[..., None]
    k2 = (k2 * m)[..., None]
    return np.dstack([c * k2, k2 * 255]).clip(0, 255).astype(np.uint8)


def rainbow(w):
    h = round(w * 0.42)
    yy, xx = np.mgrid[0:h, 0:round(w)].astype(np.float32)
    d = np.hypot((xx - w / 2) / (w / 2), (yy - h * 1.25) / (h * 1.2))
    q = np.clip((d - 0.70) / 0.28, 0, 1)
    cs = np.array([rgb(c) for c in ("#B98BF0", "#7FA6FF", "#7FE0D8", "#A6EC8A", "#FFF08A", "#FFC07A", "#FF8C8C")], np.float32)
    c = np.dstack([np.interp(q, np.linspace(0, 1, 7), cs[:, i]) for i in range(3)])
    a = np.clip(np.minimum(q, 1 - q) * 9, 0, 1) * np.clip((1 - np.abs(xx / w - 0.5) * 2) * 5, 0, 1) * 0.72
    return cv2.GaussianBlur(np.dstack([c * a[..., None], a * 255]).astype(np.uint8), (0, 0), max(0.6, w * 0.004))


def plane(w):
    im, d = sketch(w, w * 0.5, 3)
    q = lambda *p: [(x * w * 3, y * w * 3) for x, y in p]  # noqa: E731
    d.polygon(q((0.30, 0.27), (1, 0.02), (0.22, 0.48)), fill="#D9A9C0")
    d.polygon(q((0, 0.10), (1, 0.02), (0.30, 0.27)), fill="#EEF5FF")
    d.polygon(q((0.40, 0.29), (1, 0.02), (0.72, 0.42)), fill="#DCEAFB")
    d.polygon(q((0.30, 0.27), (1, 0.02), (0.40, 0.29), (0.22, 0.48)), fill="#C79BB6")
    return done(im, 3)


def brush_heart(r, p, color="#FFFFFF", w=0.09, seed=0):
    """Trái tim vẽ bằng cọ, p 0-1 là phần đã vẽ xong."""
    n = round(r * 2.6)
    im = np.zeros((n, n), np.uint8)
    pts = np.roll(heart_pts(n / 2, n / 2, r, 120), -60, 0)
    rng = np.random.default_rng(seed)
    for j in range(5):
        o = (j - 2) * r * w * 0.42
        q = pts + o + rng.normal(0, r * 0.006, pts.shape)
        a, b = int(rng.integers(0, 8)), int(len(q) * clamp(p * 1.05 - rng.random() * 0.04))
        if b - a > 1: cv2.polylines(im, [np.round(q[a:b] * 8).astype(np.int32)], False, 235, max(1, round(r * w * rng.uniform(0.3, 0.55))), cv2.LINE_AA, 3)
    return tint(im, color)


def flourish(w, color="#FFFFFF"):
    """Hoạ tiết xoắn có trái tim nhỏ ở giữa."""
    im, d = sketch(w, w * 0.42, 3)
    W, lw = w * 3, max(2, round(w * 0.045))
    d.line([tuple(p) for p in heart_pts(W * 0.5, W * 0.15, W * 0.11)] + [tuple(heart_pts(W * 0.5, W * 0.15, W * 0.11)[0])], fill=color, width=lw, joint="curve")
    for s in (1, -1):
        t = np.linspace(0, 1, 60)
        x = 0.5 + s * (0.02 + t * 0.36)
        y = 0.33 - 0.10 * np.sin(t * math.pi * 1.1) * t + 0.02
        d.line([(a * W, b * W) for a, b in zip(x, y)], fill=color, width=lw, joint="curve")
        g = np.linspace(0, 1.6 * math.pi, 40)
        q = 0.045 * (1 - g / 9)
        d.line([((0.5 + s * (0.38 + a)) * W, b * W) for a, b in zip(q * np.sin(g), 0.38 - 0.05 + q * -np.cos(g) + 0.02)], fill=color, width=lw, joint="curve")
    return done(im, 3)


def corner(w, color="#FFFFFF"):
    """Hoa văn góc khung (góc trái trên)."""
    im, d = sketch(w, w, 3)
    W, lw = w * 3, max(2, round(w * 0.022))

    def swirl(x, y, r, a0, turn, sgn, w0=lw):
        g = np.linspace(0, turn * 2 * math.pi, 90)
        q = r * (1 - g / g[-1] * 0.86)
        d.line([((x + b * math.cos(a0 + sgn * c)) * W, (y + b * math.sin(a0 + sgn * c)) * W) for b, c in zip(q, g)], fill=color, width=w0, joint="curve")
    for m in (0, 1):
        f = (lambda x, y: (x, y)) if not m else (lambda x, y: (y, x))
        s = 1 if not m else -1
        d.line([(f(a, 0.05)[0] * W, f(a, 0.05)[1] * W) for a in (0.12, 0.98)], fill=color, width=max(2, lw // 2))
        for cx, cy, r, tn in ((0.34, 0.13, 0.085, 1.3), (0.56, 0.115, 0.062, 1.2), (0.74, 0.10, 0.045, 1.1)):
            swirl(*f(cx, cy), r, 0 if not m else math.pi / 2, tn, s)
            swirl(*f(cx - 0.13, cy - 0.02), r * 0.7, math.pi if not m else -math.pi / 2, tn, -s)
    swirl(0.13, 0.13, 0.10, math.pi / 4, 1.4, 1)
    d.ellipse([W * 0.02, W * 0.02, W * 0.07, W * 0.07], fill=color)
    return done(im, 3)


def bunting(W, words, font, color="#F3B49B", ink="#D9694F"):
    """Dây cờ chữ, mỗi từ một dây."""
    h = round(W * 0.52)
    out = blank(W, h)
    for j, w in enumerate(words[:2]):
        n, x0, x1 = len(w), (0.05, -0.02)[j] * W, (0.95, 1.02)[j] * W
        y0, sag = (0.02, 0.10)[j] * W, (0.17, 0.30)[j] * W
        f = lambda u: (mix(x0, x1, u), y0 + sag * 4 * u * (1 - u))  # noqa: E731
        im, d = sketch(W, h, 2)
        d.line([(f(u)[0] * 2, f(u)[1] * 2) for u in np.linspace(0, 1, 60)], fill="#E9A38C", width=round(W * 0.004))
        out = over(out, done(im))
        s = min(0.62 / n, 0.13) * W
        for i, c in enumerate(w):
            u = 0.5 + (i - (n - 1) / 2) * s / (x1 - x0) * 1.04
            (x, y), (xa, ya) = f(u), f(u + 0.01)
            im, d = sketch(s, s * 1.25, 3)
            a, b = im.width, im.height
            d.polygon([(0, 0), (a, 0), (a, b * 0.98), (a / 2, b * 0.76), (0, b * 0.98)], fill=color)
            d.rectangle([0, 0, a, b * 0.07], fill="#F9CDB8")
            d.text((a / 2, b * 0.40), c, font=face(font, a * 0.62), fill=ink, anchor="mm")
            g = math.degrees(math.atan2(ya - y, xa - x))
            put(out, done(im, 3), x - math.sin(math.radians(g)) * s * 0.6, y + s * 0.6, 1, None, g)
    return out


def garland(W, n=9):
    """Dây sao vàng buông từ mép trên, trả từng dây để đung đưa riêng: [(x, ảnh)]."""
    rng, res = np.random.default_rng(8), []
    for i in range(n):
        h = W * rng.uniform(0.10, 0.34)
        im, d = sketch(W * 0.09, h + W * 0.05, 3)
        c = im.width / 2
        d.line([(c, 0), (c, h * 3)], fill="#9A8A5A", width=max(2, round(W * 0.004)))
        for q in np.linspace(0.3, 1, 3 if h > W * 0.2 else 2):
            r = W * 0.018 * 3
            p = [(c + (r if j % 2 == 0 else r * 0.45) * math.sin(j * math.pi / 5), h * 3 * q - (r if j % 2 == 0 else r * 0.45) * math.cos(j * math.pi / 5)) for j in range(10)]
            d.polygon(p, fill="#FFD978", outline="#C79A3A", width=3)
        res.append(((i + 0.5) / n * W, done(im, 3)))
    return res


def calendar(w, number, font, dy=0):
    """Tờ lịch treo và đồng hồ nhỏ. Trả (tờ lịch, đồng hồ)."""
    S = 2
    im, d = sketch(w, w * 0.98, S)
    a, b = im.width, im.height
    d.rounded_rectangle([0, a * 0.09, a, b], a * 0.05, fill="#CDA75C")
    d.rounded_rectangle([a * 0.02, a * 0.09, a * 0.98, b * 0.965], a * 0.05, fill="#E9CC86")
    d.rounded_rectangle([0, a * 0.06, a, a * 0.24], a * 0.03, fill="#B93A32")
    d.rounded_rectangle([0, a * 0.05, a, a * 0.20], a * 0.03, fill="#E0524A")
    for i in range(1, 9): d.line([(a * i / 9, a * 0.055), (a * i / 9, a * 0.235)], fill="#C9443D", width=max(2, round(a * 0.005)))
    for x in (0.24, 0.76):
        d.rounded_rectangle([a * (x - 0.03), 0, a * (x + 0.03), a * 0.16], a * 0.03, fill="#8C9399")
        d.rounded_rectangle([a * (x - 0.018), a * 0.008, a * (x + 0.004), a * 0.145], a * 0.02, fill="#D8DDE0")
    im2, d2 = sketch(w * 0.46, w * 0.46, S)
    n = im2.width
    d2.ellipse([0, 0, n - 1, n - 1], fill="#6E6E6E")
    d2.ellipse([n * .04, n * .03, n * .95, n * .93], fill="#858585")
    d2.line([(n * .5, n * .27), (n * .5, n * .56), (n * .72, n * .56)], fill="#FFFFFF", width=round(n * 0.10), joint="curve")
    return done(im), done(im2)


def envelope(w):
    im, d = sketch(w, w * 0.62, 3)
    a, b = im.width, im.height
    d.rounded_rectangle([0, 0, a, b], a * 0.03, fill="#F4EFE8")
    d.polygon([(0, b), (a * 0.42, b * 0.45), (a * 0.58, b * 0.45), (a, b)], fill="#FFFFFF")
    d.polygon([(0, 0), (a, 0), (a * 0.5, b * 0.62)], fill="#FBF8F3")
    d.line([(0, 0), (a * 0.5, b * 0.62), (a, 0)], fill="#DAD2C6", width=max(2, round(a * 0.008)))
    out = done(im, 3)
    put(out, heart(w * 0.13, "#E0453E"), out.shape[1] / 2, out.shape[0] * 0.5)
    return sticker(out, 0, soft=w * 0.03)


def book(w, h, font, rng):
    """Hai trang sổ mở liền nhau, có gáy và lò xo bên trái. Trả ảnh rộng 2w."""
    W = round(w)
    x = np.linspace(0, 1, W, dtype=np.float32)[None]
    H = round(h)
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    L = np.clip(0.80 + 0.20 * np.sqrt(np.maximum(0, np.sin(np.clip(x * 1.05, 0, 1) * math.pi))) - 0.22 * np.exp(-(1 - x) * 16), 0, 1) * np.ones_like(y)
    R = np.clip(0.97 - 0.28 * np.exp(-x * 9) + 0.02 * x, 0, 1) * np.ones_like(y)
    res = blank(2 * W, H, "#FFFFFF")
    for j, m in enumerate((L, R)):
        g = 1 - (y > 0.52 + 0.22 * np.sin(x * 3.0 + j)) * 0.09    # mảng bóng nghiêng trên giấy
        v = cv2.GaussianBlur((m * g).astype(np.float32), (0, 0), W * 0.004)
        c = np.array([255, 250, 247], np.float32)[None, None] * v[..., None]
        res[:, j * W:(j + 1) * W, :3] = c.clip(0, 255).astype(np.uint8)
    for q in np.arange(0.02, 0.99, 0.022):
        cv2.line(res, (0, round(q * H)), (round(W * 0.05), round(q * H - W * 0.01)), (60, 60, 66, 255), max(2, round(W * 0.008)), cv2.LINE_AA)
    return res


def ribbon(w, h, color="#FF8AD6"):
    """Dải băng bóng mờ."""
    y = np.linspace(-1, 1, round(h), dtype=np.float32)[:, None]
    a = np.clip((1 - np.abs(y)) * 14, 0, 1) * (0.55 + 0.25 * y ** 2)
    return tint((np.repeat(a, round(w), 1) * 255).astype(np.uint8), color)


def fireworks(out, t, cx, cy, r, seed=3, n=70):
    """Pháo que: tia sáng trắng toả ra quanh (cx, cy), lặp liên tục."""
    W = out.shape[1]
    lay = np.zeros(out.shape[:2], np.uint8)
    for a, b, c, d in np.random.default_rng(seed).random((n, 4)):
        q = (t * (1.1 + c) + d) % 1
        g, r0, r1 = a * 2 * math.pi, r * (0.12 + 0.88 * q) * (0.4 + 0.6 * b), r * (0.12 + 0.88 * min(1, q + 0.13)) * (0.4 + 0.6 * b)
        k = math.sin(math.pi * q)
        p = [(round((cx + s * math.cos(g)) * 8), round((cy + s * math.sin(g) + q * q * r * 0.15) * 8)) for s in (r0, r1)]
        cv2.line(lay, p[0], p[1], int(200 * k), max(1, round(W * 0.0025)), cv2.LINE_AA, 3)
        cv2.circle(lay, p[1], round(W * 0.0035 * 8), int(255 * k), -1, cv2.LINE_AA, 3)
    g = cv2.addWeighted(lay, 1.0, cv2.GaussianBlur(lay, (0, 0), W * 0.006), 1.3, 0)
    return over(out, tint(g, "#FFFFFF"))


def rays(W, H, cx, cy, seed=4, n=46, r0=0.42, k=0.75):
    """Vạch trắng truyện tranh chĩa vào tâm."""
    rng = np.random.default_rng(seed)
    im, d = sketch(W, H, 2)
    for i in range(n):
        g, w = (i + rng.random() * 0.8) / n * 2 * math.pi, rng.uniform(0.002, 0.011)
        a = rng.uniform(r0, r0 + 0.35) * math.hypot(W * (abs(math.cos(g)) + 0.15), H * (abs(math.sin(g)) + 0.1)) * 0.62
        far = 2.4 * H
        p = lambda r, o: ((cx + r * math.cos(g + o)) * 2, (cy + r * math.sin(g + o)) * 2)  # noqa: E731
        d.polygon([p(a, 0), p(far, w), p(far, -w)], fill=(255, 255, 255, round(255 * k)))
    return done(im)


# ------------------------------------------------------------------ nền
def silk(W, H, a="#FF9CC4", b="#FFE4EE", seed=6):
    """Nền hồng loang như lụa."""
    rng = np.random.default_rng(seed)
    n1, n2 = noise(rng, W, H, 3, 3), noise(rng, W, H, 3, 3)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    m = cv2.remap(noise(rng, W, H, 4, 5), np.clip(xx + (n1 - 0.5) * W * 0.8, 0, W - 1), np.clip(yy + (n2 - 0.5) * W * 0.8, 0, H - 1), cv2.INTER_LINEAR)
    return blend(np.clip((m - 0.2) * 1.5, 0, 1), a, b)


def gingham(W, H, dark="#A3AA6A", mid="#DFE2B6", light="#FFFFFF"):
    c = W * 0.222
    y, x = np.mgrid[0:H, 0:W]
    v, h = ((x + c * 0.55) // c % 2 == 0), ((y + c * 0.60) // c % 2 == 0)
    out = np.full((H, W, 4), 255, np.uint8)
    for m, col in ((~v & ~h, light), (v ^ h, mid), (v & h, dark)): out[m, :3] = rgb(col)
    d = daisy(c * 0.34)
    im, g = sketch(c, c * 0.5, 3)
    for s in (1, -1):
        g.polygon([(c * 1.5, c * 1.4)] + [((0.5 + s * (0.02 + 0.36 * u + 0.05 * math.sin(u * 3.1))) * c * 3, (0.46 - 0.40 * u - 0.10 * math.sin(u * 3.1)) * c * 3) for u in np.linspace(0, 1, 16)]
                  + [((0.5 + s * (0.02 + 0.36 * u - 0.03 * math.sin(u * 3.1))) * c * 3, (0.46 - 0.40 * u + 0.17 * math.sin(u * 3.1)) * c * 3) for u in np.linspace(1, 0, 16)], fill="#9BA262")
    leaf = done(im, 3)
    for r in range(-1, 10):
        for q in range(-1, 5):
            put(out, d, (q * 2 + 0.95) * c, (r * 2 + 0.9) * c - c * 0.6 + c * 0.1)
            put(out, leaf, (q * 2 + 1.95) * c, (r * 2 + 1.9) * c - c * 0.5)
    return out


def plaid(W, H, color="#BFEBFA", bows="#69A7DB"):
    """Kẻ ô trắng xanh, nơ rải đều."""
    out = blank(W, H, "#FFFFFF")
    for axis, n in ((W, 6), (H, 11)):
        for i in range(n):
            a, b = round((i + 0.28) / n * axis), round((i + 0.62) / n * axis)
            s = blank(b - a, H, color) if axis is W else blank(W, b - a, color)
            s = fade(s, 0.42)
            if axis is W: out[:, a:b] = over(out[:, a:b], s)
            else: out[a:b] = over(out[a:b], s)
    b = bow(W * 0.36, bows)
    for x, y in ((0.43, 0.035), (0.08, 0.29), (0.93, 0.29), (0.45, 0.53), (0.09, 0.79), (0.92, 0.77)): put(out, b, x * W, y * H, 1, None, -4)
    return out


def facets(W, H, a="#8FC451", b="#C9E59C"):
    """Nền xanh lá ghép tam giác, nhạt dần xuống dưới."""
    rng = np.random.default_rng(12)
    s, out = W / 5, np.zeros((H, W), np.float32)
    for r in range(math.ceil(H / s) + 1):
        for c in range(6):
            x, y = c * s, r * s
            q = [(x, y), (x + s, y), (x + s, y + s), (x, y + s)]
            m = (x + s / 2, y + s / 2)
            for j in range(4):
                cv2.fillPoly(out, [np.array([q[j], q[(j + 1) % 4], m]).round().astype(np.int32)], float([0.62, 0.40, 0.22, 0.48][j] + rng.uniform(-0.12, 0.12)))
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    m = cv2.GaussianBlur(out, (0, 0), 0.8) * 0.55 + y * 0.65
    return blend(m, a, b)


def tint_layer(im, color, k): return over(im, tint(np.full(im.shape[:2], 255, np.uint8), color, k))


def outline_of(im, color="#E2405C", w=2):
    """Nét vẽ từ hình dán: chỉ giữ đường viền."""
    g = cv2.GaussianBlur(cv2.cvtColor(im[..., :3], cv2.COLOR_RGB2GRAY), (0, 0), 1.6)
    e = cv2.max(cv2.Canny(g, 25, 70), cv2.Canny(cv2.GaussianBlur(im[..., 3], (0, 0), 1), 60, 160))
    return tint(cv2.GaussianBlur(cv2.dilate(e, disk(max(1, w))), (0, 0), 0.8), color)


# ------------------------------------------------------------------ hiệu ứng trên cả khung hình
def zoom_blur(im, k, cx=0.5, cy=0.5, steps=5):
    """Nhoè toả từ tâm. k: độ kéo (0,3 = 30%)."""
    H, W = im.shape[:2]
    if k < 0.004: return im
    s = cv2.resize(im, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    for i in range(steps):
        z = 1 + k / 2 ** (i + 1)
        M = np.float32([[z, 0, cx * W / 2 * (1 - z)], [0, z, cy * H / 2 * (1 - z)]])
        s = cv2.addWeighted(s, 0.5, cv2.warpAffine(s, M, (W // 2, H // 2), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT), 0.5, 0)
    s = cv2.resize(s, (W, H), interpolation=cv2.INTER_LINEAR)
    return cv2.addWeighted(im, 1 - min(1, k * 12), s, min(1, k * 12), 0) if k < 1 / 12 else s


def camera(im, z=1.0, rot=0.0, dx=0.0, dy=0.0, bg=2):   # 2 = BORDER_REFLECT
    H, W = im.shape[:2]
    M = cv2.getRotationMatrix2D((W / 2, H / 2), -rot, z)
    M[0, 2] += dx * W
    M[1, 2] += dy * H
    return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=bg)


def slide_blur(im, k, vertical=False):
    """Nhoè theo một hướng, k tính theo bề ngang."""
    n = round(k * im.shape[1]) | 1
    if n < 3: return im
    return cv2.blur(im, (1, n) if vertical else (n, 1), borderType=cv2.BORDER_REFLECT)


def whiten(im, k, color="#FFFFFF"):
    if k <= 0: return im
    return cv2.addWeighted(im, 1 - min(1, k), np.full_like(im, (*rgb(color), 255)), min(1, k), 0)


class Warp:
    """Trường nhiễu dùng chung cho các kiểu chảy, xoắn."""

    def __init__(self, W, H):
        rng = np.random.default_rng(21)
        self.W, self.H = W, H
        self.y, self.x = np.mgrid[0:H, 0:W].astype(np.float32)
        self.a, self.b = noise(rng, W, H, 4, 3) - 0.5, noise(rng, W, H, 4, 3) - 0.5
        self.d = np.hypot(self.x / W - 0.5, (self.y / H - 0.5) * H / W)
        self.g = np.arctan2(self.y / H - 0.5, (self.x / W - 0.5) * W / H)

    def liquid(self, im, k, sy=1.0):
        """Chảy như chất lỏng."""
        return cv2.remap(im, self.x + self.a * self.W * k, self.y + self.b * self.W * k * sy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

    def twirl(self, im, k):
        """Xoắn quanh tâm, k radian."""
        g = k * np.exp(-self.d * 2.4)
        c, s = np.cos(g), np.sin(g)
        X, Y = self.x - self.W / 2, self.y - self.H / 2
        return cv2.remap(im, X * c - Y * s + self.W / 2, X * s + Y * c + self.H / 2, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

    def dust(self, im, k, dx=0.10, dy=-0.05, rough=0.02):
        """Tan thành hạt rồi trôi đi, k 0-1. im là lớp trong suốt cỡ khung."""
        if k <= 0: return im
        if not hasattr(self, "n"): self.n = np.random.default_rng(5).random((self.H, self.W)).astype(np.float32)
        j = (self.n - 0.5) * self.W * rough * 2 * k
        g = cv2.remap(im, self.x - (dx * k * (1 + self.a * 6)) * self.W + j, self.y - (dy * k * (1 + self.b * 6)) * self.W + j, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
        return masked(g, ((self.n > k * 0.95) * 255).astype(np.uint8))

    def wisp(self, im, k, cx=0.36, cy=0.30, turn=-1.25):
        """Tan thành sợi mảnh như lông vũ: mỗi điểm kéo thành một sợi cong quanh tâm (cx, cy) rồi nhạt đi, k 0-1.
        Vẽ ở khổ rộng 540 để đủ bước cho sợi liền nét."""
        if k <= 0: return im
        w, h = 540, round(self.H * 540 / self.W)
        if not hasattr(self, "f"):
            n = np.random.default_rng(8).random((h, w)).astype(np.float32)
            self.f = cv2.GaussianBlur(n, (0, 0), 0.6)
            self.f = (self.f - self.f.mean()) / self.f.std()
            y, x = np.mgrid[0:h, 0:w].astype(np.float32)
            self.u, self.v = x - cx * w, y - cy * h
            self.r = np.hypot(self.u, self.v) / w
        src = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA)
        rgb, al = np.zeros((h, w, 3), np.float32), np.zeros((h, w), np.float32)
        head, long = k ** 1.3, 0.22 + 0.55 * k           # đầu sợi đã đi bao xa, sợi dài bao nhiêu
        n = 40
        for i in range(n):
            q = max(0.0, head - long * k * (1 - i / (n - 1)))
            g = turn * q * (1.25 - 0.9 * np.clip(self.r, 0, 1))
            z = 1 - 0.55 * q * (1 - 0.6 * np.clip(self.r, 0, 1))
            c, d = np.cos(g) * z, np.sin(g) * z
            X, Y = (self.u * c - self.v * d + cx * w).astype(np.float32), (self.u * d + self.v * c + cy * h).astype(np.float32)
            p = cv2.remap(src, X, Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0)).astype(np.float32)
            m = np.clip((cv2.remap(self.f, X, Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT) + 2.6 - 4.6 * k ** 0.6) / 0.5, 0, 1)
            a = p[..., 3] * m * (0.45 + 0.55 * i / (n - 1))
            hit = a > al
            al[hit], rgb[hit] = a[hit], p[..., :3][hit]
        res = np.dstack([rgb, al * min(1, 3.2 * (1 - k))]).clip(0, 255).astype(np.uint8)
        return cv2.resize(res, (self.W, self.H), interpolation=cv2.INTER_LINEAR)

    def swirl_mask(self, p, soft=0.03):
        """Vệt cọ trắng cuộn từ ngoài vào: 255 là phần đã phủ. p 0-1."""
        g = (self.g / (2 * math.pi) + 0.5 + p * 0.9) % 1.0
        edge = 0.98 * (1 - p) - 0.30 * g * math.sin(math.pi * min(1, p * 1.1)) + 0.02
        return (np.clip((self.d - edge) / soft, 0, 1) * 255).astype(np.uint8)


# mỗi kiểu chuyển: (giây ở cuối cảnh trước, giây ở đầu cảnh sau)
CUTS = {"cat": (0, 0), "chop": (0, .42), "cuon": (.34, .30), "hut": (0, .5), "lac": (.24, .30), "vut": (.08, .22), "phong": (.24, .26), "chay": (.12, .26),
        "xoan": (.12, .30), "gon": (.28, .30), "toa": (.12, .26), "xoay-trang": (.18, .30), "tia": (0, .30)}


def tail(wp, im, kind, p):
    """Cuối cảnh trước, p từ 0 tới 1."""
    if kind == "cuon":
        q = seg(p, 0, 0.72)
        if p > 0.80:
            out = blank(wp.W, wp.H, "#050508")
            return over(out, rays(wp.W, wp.H, wp.W / 2, wp.H / 2, 9, 60, 0.62, 0.8))
        return whiten(slide_blur(camera(im, 1 + 0.05 * q, -2 * q), 0.28 * q * q), 0.30 * q, "#FFE9D6")
    if kind == "lac": return whiten(zoom_blur(camera(im, 1 + 0.5 * p * p, -10 * p), 0.30 * p), 0.65 * p ** 3)
    if kind == "vut": return zoom_blur(camera(im, 1.02, 3 * p), 0.05 * p)
    if kind == "phong": return camera(im, 1 + 0.75 * e_io(p), 0, 0, 0.05 * p)
    if kind == "chay": return slide_blur(wp.liquid(im, 2.6 * p * p, 0.4), 0.10 * p)
    if kind == "xoan": return whiten(zoom_blur(wp.twirl(im, 1.5 * p * p), 0.25 * p), 0.7 * p * p)
    if kind == "gon": return cv2.GaussianBlur(wp.liquid(im, 0.85 * p * p, 1.4), (0, 0), 0.5 + wp.W * 0.004 * p)
    if kind == "toa": return whiten(zoom_blur(im, 0.55 * p), 0.4 * p)
    if kind == "xoay-trang": return over(im, tint(wp.swirl_mask(e_io(p)), "#FFFFFF"))
    return im


def head(wp, im, kind, p, prev=None):
    """Đầu cảnh sau, p từ 0 tới 1. prev(): khung cuối của cảnh trước."""
    q = 1 - p
    if kind == "chop": return whiten(zoom_blur(camera(im, 1 + 0.9 * q ** 3), 0.55 * q * q), clamp(1.15 * q ** 2.2))
    if kind == "hut":
        g = zoom_blur(camera(im, 1 + 0.12 * q ** 2), 0.42 * q ** 1.4)
        m = np.clip((q ** 1.6 * 1.25 - wp.d) / 0.28, 0, 1)
        return over(g, tint((m * 255).astype(np.uint8), "#FFFFFF"))
    if kind == "cuon":
        u = wp.x / wp.W
        edge = mix(-0.05, 1.35, e_out(p))
        c = np.clip((edge - u) / 0.34, 0, 1)
        g = cv2.remap(im, np.clip(wp.x + (1 - c) ** 2 * wp.W * 0.18, 0, wp.W - 1), wp.y, cv2.INTER_LINEAR)
        return over(blank(wp.W, wp.H, "#0A0A12"), masked(g, (np.clip(c * 1.6, 0, 1) * 255).astype(np.uint8)))
    if kind == "lac": return whiten(zoom_blur(camera(im, 1 + 0.35 * q * q, 0, 0, 0.12 * q ** 3), 0.35 * q), clamp(1.2 * q ** 1.6))
    if kind == "vut": return whiten(slide_blur(camera(im, 1 + 0.10 * q, 0, 0.05 * q), 0.16 * q * q), 0.45 * q ** 2, "#FFC4D6")
    if kind == "phong":
        g = camera(prev(), 1.75 + 0.3 * p, 0, 0, 0.05)
        return cv2.addWeighted(im, e_io(p), g, 1 - e_io(p), 0)
    if kind == "chay": return slide_blur(wp.liquid(im, 2.4 * q * q, 0.5), 0.07 * q, True)
    if kind == "xoan": return whiten(zoom_blur(camera(im, 1 - 0.55 * q * q), 0.30 * q), 0.8 * q * q)
    if kind == "gon": return cv2.GaussianBlur(wp.liquid(im, 1.1 * q * q, 1.6), (0, 0), 0.5 + wp.W * 0.02 * q * q)
    if kind == "toa": return whiten(zoom_blur(im, 0.45 * q * q), 0.35 * q * q, "#FFD9E8")
    if kind == "xoay-trang": return over(im, tint(255 - wp.swirl_mask(e_io(p)), "#FFFFFF"))
    if kind == "tia":
        g = cv2.addWeighted(im, e_io(p), prev(), 1 - e_io(p), 0)
        u = (wp.x / wp.W * 0.55 + (1 - wp.y / wp.H) * 0.9)
        m = sum(np.exp(-((u - o - (p - 0.5) * 0.5) / w) ** 2) for o, w in ((0.62, 0.014), (0.84, 0.028)))
        return over(g, tint((np.clip(m * math.sin(math.pi * p), 0, 1) * 235).astype(np.uint8), "#F4FFC8"))
    return im
