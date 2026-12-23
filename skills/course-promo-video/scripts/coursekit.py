"""Video quảng bá khoá học, hội thảo, sự kiện 30 giây: nền xám đá vệt neon, mảng màu loang, sét trắng, từng buổi học, màn đăng ký, kết đen trắng nhiễu hình.

    python coursekit.py --title "KHOÁ HỌC DỰNG PHIM" --photos thay.png --sheet xem.jpg --draft
    python coursekit.py --title "KHOÁ HỌC DỰNG PHIM" --teacher "Giảng viên: Minh Anh" --time "Khai giảng: 20/3/2027" \\
        --photos a.png,b.png,c.png --sessions "BUỔI 1 > Làm chủ quy trình dựng / Rút ngắn nửa thời gian|BUỔI 2 > Chữ động và nhạc nền" \\
        --cta "ĐĂNG KÝ > Bình luận KHOÁ HỌC để nhận link" --end "HỌC MIỄN PHÍ" --music nhac.mp3 --out khoa-hoc.mp4
    python coursekit.py --title "..." --photos thay.png --capcut du-an/ --name "Quang ba khoa hoc"

Ảnh người: PNG tách nền hoặc ảnh thường (tự tách bằng rembg). Mốc từng cảnh: references/moc-thoi-gian.md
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
from PIL import Image, ImageDraw, ImageFont, ImageOps  # noqa: E402
from layerkit import cv2  # noqa: E402  (báo cách cài nếu thiếu)
from layerkit import Layer, clamp, common, deliver, die, e_in, e_io, e_out, fade, from_pil, load, mix, over, rgb, seg, show_from  # noqa: E402

WF = "C:/Windows/Fonts/"
FAT, NARROW = WF + "seguibl.ttf", WF + "bahnschrift.ttf"
S0, STEP, N0 = 10.29, 2.57, 4    # giờ gốc buổi đầu, độ dài một buổi, số buổi của clip gốc


def split(s, c="|"): return [x.strip() for x in unicodedata.normalize("NFC", s).split(c) if x.strip()]


def keys(t, ks):
    """Nội suy êm qua các mốc (giây, giá trị)."""
    if t <= ks[0][0]: return ks[0][1]
    for (a, x), (b, y) in zip(ks, ks[1:]):
        if t <= b:
            u = (t - a) / (b - a)
            return x + (y - x) * u * u * (3 - 2 * u)
    return ks[-1][1]


def put(out, im, cx, cy, s=1.0, k=1.0, rot=0.0):
    """Đặt ảnh theo tâm, phóng s lần, mờ k; chỉ tính trong khung bao."""
    if k <= 0.003 or s <= 0.002: return out
    H, W = out.shape[:2]
    h, w = im.shape[:2]
    c, n = math.cos(math.radians(rot)) * s, math.sin(math.radians(rot)) * s
    ex, ey = (abs(c) * w + abs(n) * h) / 2 + 2, (abs(n) * w + abs(c) * h) / 2 + 2
    x0, y0, x1, y1 = max(0, math.floor(cx - ex)), max(0, math.floor(cy - ey)), min(W, math.ceil(cx + ex)), min(H, math.ceil(cy + ey))
    if x0 >= x1 or y0 >= y1: return out
    A = np.array([[c, -n], [n, c]])
    t = np.array([cx - x0, cy - y0]) - 0.5 - A @ np.array([(w - 1) / 2, (h - 1) / 2])
    lay = cv2.warpAffine(im, np.hstack([A, t[:, None]]).astype(np.float32), (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    out[y0:y1, x0:x1] = over(out[y0:y1, x0:x1], fade(lay, k) if k < 1 else lay)
    return out


def noise(W, H, cell, seed, octs=((0.55, 1), (0.3, 0.45), (0.15, 0.2)), sx=1.0):
    r = np.random.default_rng(seed)
    out = np.zeros((H, W), np.float32)
    for k, q in octs:
        cy = max(1, cell * q)
        cx = cy * sx
        out += k * cv2.resize(r.random((math.ceil(H / cy) + 3, math.ceil(W / cx) + 3)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    a, b = out.min(), out.max()
    return (out - a) / (b - a + 1e-6)


def paint(out, m, color, k=1.0):
    """Tô một màu theo mặt nạ 0..1."""
    m = (np.clip(m * k, 0, 1))[..., None]
    out[..., :3] = (out[..., :3] * (1 - m) + np.float32(rgb(color) if isinstance(color, str) else color) * m).astype(np.uint8)


def shine(out, m, color, k=1.0):
    """Cộng sáng theo mặt nạ."""
    g = np.clip(m * k, 0, 4)[..., None] * np.float32(rgb(color))
    out[..., :3] = np.clip(out[..., :3] + g, 0, 255).astype(np.uint8)


def lum(im): return cv2.cvtColor(im[..., :3], cv2.COLOR_RGB2GRAY)


def gray3(g): return np.dstack([g, g, g, np.full_like(g, 255)])


def blurx(im, r):
    """Nhoè ngang, làm ở cỡ nhỏ cho nhanh."""
    if r < 1: return im
    q = 4 if r > 12 else 1
    s = cv2.resize(im, (im.shape[1] // q, im.shape[0] // q), interpolation=cv2.INTER_AREA) if q > 1 else im
    n = max(1, round(r / q)) * 2 + 1
    s = cv2.blur(cv2.blur(s, (n, 1)), (n, 1))
    return cv2.resize(s, (im.shape[1], im.shape[0])) if q > 1 else s


def slide(a, d):
    """Dời một kênh theo chiều ngang, mép lặp lại."""
    return cv2.warpAffine(a, np.float32([[1, 0, d], [0, 1, 0]]), (a.shape[1], a.shape[0]), borderMode=cv2.BORDER_REPLICATE)


def ghost(out, m, d):
    """Chữ trắng đặt lệch từng kênh màu d điểm: mép vàng một bên, xanh lơ một bên."""
    for i, k in enumerate((-d, 0, d)):
        a = np.clip(slide(m, k) if k else m, 0, 1)
        out[..., i] = (out[..., i] * (1 - a) + 255 * a).astype(np.uint8)


def halftone(g, cell, ang=0.0, soft=2.2):
    """Ảnh xám thành chấm in báo, trả về 0..1."""
    h, w = g.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    c, s = math.cos(math.radians(ang)) * math.pi / cell, math.sin(math.radians(ang)) * math.pi / cell
    scr = 0.5 + 0.25 * (np.cos((xx * c + yy * s) * 2) + np.cos((-xx * s + yy * c) * 2))
    return np.clip((g.astype(np.float32) / 255 - scr * 0.86 - 0.07) * soft * cell / 2 + 0.5, 0, 1)


def cutout(p):
    """Người tách nền, cắt sát, RGBA đã nhân alpha."""
    raw = ImageOps.exif_transpose(Image.open(p))
    if not (("A" in raw.getbands() or "transparency" in raw.info) and np.array(raw.convert("RGBA"))[..., 3].min() < 40):
        try:
            from rembg import new_session, remove
        except ImportError:
            die(f"{Path(p).name} chưa tách nền. Đưa PNG tách nền, hoặc cài: python -m pip install rembg onnxruntime")
        raw = raw.convert("RGB")
        raw.thumbnail((2000, 2000))
        raw = remove(raw, session=new_session("u2net"))
    im = from_pil(raw)
    a = im[..., 3]
    n, lab, st, _ = cv2.connectedComponentsWithStats((a > 60).astype(np.uint8))
    if n < 2: die(f"{Path(p).name}: không thấy người nào sau khi tách nền")
    j = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    x, y, w, h = (int(v) for v in st[j, :4])
    keep = cv2.dilate((lab == j).astype(np.uint8), np.ones((5, 5), np.uint8))[..., None]
    return (im * keep)[y:y + h, x:x + w]


def grade(im, sat=1.0, con=1.0, gain=1.0, tint=None):
    """Chỉnh màu ảnh đã nhân alpha."""
    f = im[..., :3].astype(np.float32)
    a = im[..., 3:].astype(np.float32) / 255
    g = (f @ np.float32([0.299, 0.587, 0.114]))[..., None]
    f = g + (f - g) * sat
    f = (f - 105 * a) * con + 105 * a
    if tint is not None: f = f * np.float32(tint)
    return np.dstack([np.clip(f * gain, 0, 255 * a), im[..., 3]]).astype(np.uint8)


class Course:
    def __init__(self, a, W, H):
        self.a, self.W, self.H, self.c = a, W, H, {}
        self.tall = H > W
        self.U = min(H, W * 0.62) if not self.tall else W * 0.62      # đơn vị cỡ chữ và nét
        self.acc, self.acc2 = a.accent, a.accent2
        self.sess = [self.parse(s) for s in split(a.sessions)]
        self.cta = self.parse(a.cta) if a.cta.strip() else None
        self.n = len(self.sess)
        print(f"  tách nền {len(a.files)} ảnh người")
        self.men = [cutout(f) for f in a.files]
        self.boss = cutout(a.cta_photo) if a.cta_photo else self.men[-1 if len(self.men) > 1 else 0]
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        self.xx, self.yy = xx, yy
        self.flow = [noise(W // 2, H // 2, self.U * 0.29, 21 + i, ((0.8, 1), (0.2, 0.3)), 2.5) for i in range(2)]
        self.warp = [noise(W // 2, H // 2, self.U * 0.2, 31 + i, ((0.8, 1), (0.2, 0.4))) - 0.5 for i in range(2)]
        self.scan = noise(W, H, max(1.5, self.U * 0.004), 41, ((0.6, 1), (0.4, 4)), 60)
        self.patch = [noise(W, H, self.U * 0.17, 51 + i, ((0.7, 1), (0.3, 0.4)), 1.5) for i in range(4)]
        self.poster, self.poster2 = self.wall(self.acc, 0), self.wall(self.acc2, 1)

    def parse(self, s):
        p = split(s, ">")
        return p[0], split(p[1], "/")[:2] if len(p) > 1 else []

    def memo(self, key, fn):
        if key not in self.c: self.c[key] = fn()
        return self.c[key]

    def new(self, color=(0, 0, 0)):
        o = np.empty((self.H, self.W, 4), np.uint8)
        o[:] = (*color, 255)
        return o

    # ---- nền đá, giấy rách, vệt neon ----
    def wall(self, acc, warm):
        W, H, U = self.W, self.H, self.U
        if self.a.bg:
            im = cv2.resize(self.crop(load(self.a.bg)), (W, H), interpolation=cv2.INTER_AREA)
            return grade(im, 0.4, 1.1, 1, (1.3, 0.85, 0.45)) if warm else im
        r = np.random.default_rng(5)
        xx, yy = self.xx, self.yy
        a, b = noise(W, H, U * 0.45, 1), noise(W, H, U * 0.12, 2)
        rock = np.abs(a - 0.5) * 2 * 0.5 + b * 0.5
        fine = noise(W, H, U * 0.02, 3)
        crag = 1 - np.abs(noise(W, H, U * 0.16, 9, ((0.6, 1), (0.25, 0.3), (0.15, 0.12))) - 0.5) * 2
        g = 15 + 46 * np.clip(rock * 1.3 - 0.3, 0, 1) + 34 * (fine - 0.5) + 17 * np.clip(crag - 0.8, 0, 1) * 5 * b
        dark = np.hypot((xx / W - 0.5) / 0.32, (yy / H - 0.45) / 0.75)
        g *= 0.55 + 0.45 * np.clip(dark, 0, 1)
        d = U * 0.022                                                # lưới kim loại góc phải dưới
        mesh = np.clip(np.cos((xx + yy) * math.pi / d) * np.cos((xx - yy) * math.pi / d) * 2 - 0.9, 0, 1)
        lay = np.clip((xx / W - 0.72) * 6, 0, 1) * np.clip((yy / H - 0.58) * 6, 0, 1)
        g = g * (1 - 0.5 * lay) + mesh * lay * 48
        out = self.new()
        out[..., :3] = np.clip(g[..., None] * np.float32([1.5, 0.95, 0.55] if warm else [0.94, 0.97, 1.08]), 0, 255)
        # mảng giấy rách, khói bột trắng
        rag = noise(W, H, U * 0.1, 4, ((0.4, 1), (0.25, 0.4), (0.2, 0.15), (0.15, 0.05)))
        for x, y, rx, ry, ro in ((0.12, 0.6, 0.17, 0.1, -8), (0.25, 0.5, 0.1, 0.07, -15), (0.66, 0.36, 0.05, 0.13, 20), (0.72, 0.6, 0.12, 0.04, -14), (0.9, 0.53, 0.14, 0.085, -10), (0.4, 0.58, 0.07, 0.04, 0)):
            c, s = math.cos(math.radians(ro)), math.sin(math.radians(ro))
            u, v = xx / W - x, (yy / H - y)
            q = np.hypot((u * c + v * s * 0.6) / rx, (-u * s + v * c) / ry)
            m = np.clip((1.12 - q + (rag - 0.5) * 2.4) * 7, 0, 1)
            tone = np.float32([238, 224, 205] if warm else [226, 230, 242])[None, None] * (0.3 + 0.7 * np.clip((rag - 0.32) * 2.2 + (fine - 0.5) * 0.5, 0, 1))[..., None]
            out[..., :3] = (out[..., :3] * (1 - m[..., None]) + tone * m[..., None]).astype(np.uint8)
        P = lambda pts: np.round(np.float32(pts) * (W * 16, H * 16)).astype(np.int32)

        def poly(shapes):
            m = np.zeros((H, W), np.uint8)
            for q in shapes: cv2.fillPoly(m, [P(q)], 255, cv2.LINE_AA, 4)
            return m.astype(np.float32) / 255
        # khối đá đen viền phát sáng
        stones = ((0.028, 0.23, 0.05, 0.19, 8), (0.7, 0.48, 0.088, 0.15, -30), (0.325, 0.76, 0.062, 0.088, 20), (0.225, 0.47, 0.04, 0.085, 25), (0.945, 0.63, 0.034, 0.055, -20), (0.855, 0.88, 0.028, 0.038, 30))
        big = np.zeros((H, W), np.float32)
        for i, (x, y, rx, ry, ro) in enumerate(stones):
            c, s = math.cos(math.radians(ro)), math.sin(math.radians(ro))
            u, v = xx / W - x, (yy / H - y) * H / W * (0.62 if self.tall else 1)
            ry *= 0.5625
            q = 1 - ((np.abs(u * c + v * s) / rx) ** 2.6 + (np.abs(-u * s + v * c) / ry) ** 2.6) ** (1 / 2.6) + (b - 0.5) * 0.35 + (fine - 0.5) * 0.12
            big = np.maximum(big, np.clip(q * 40, 0, 1))
        edge = np.clip(cv2.GaussianBlur(big, (0, 0), U * 0.004) - cv2.erode(big, np.ones((max(3, round(U * 0.008)),) * 2)), 0, 1)
        halo = cv2.GaussianBlur(edge, (0, 0), U * 0.016)
        beams = poly([[(0.0, 0.0), (0.09, 0.0), (0.158, 0.6), (0.138, 0.79), (0.0, 0.36)], [(0.135, 0.78), (0.15, 0.62), (0.372, 0.15), (0.352, 0.44), (0.335, 0.27), (0.19, 0.6)],
                      [(0.775, 0.47), (1, 0.2), (1, 0.31), (0.79, 0.5)], [(0.78, 0.52), (1, 0.37), (1, 0.42)],
                      [(0.625, 0.78), (0.708, 0.64), (0.728, 0.89), (0.7, 0.8), (0.63, 0.8)]])
        sh = cv2.GaussianBlur(beams, (0, 0), U * 0.03)
        out[..., :3] = (out[..., :3] * (1 - 0.45 * sh[..., None])).astype(np.uint8)
        paint(out, beams, tuple(np.float32(rgb(acc)) * 0.93))
        shine(out, beams * np.clip(fine - 0.55, 0, 1), "#FFFFFF", 0.7)
        body = (np.float32([26, 20, 12]) if warm else np.float32([17, 20, 20])) * (0.6 + 0.8 * b[..., None])
        rib = np.clip(np.cos((xx * 0.8 - yy * 0.6) * math.pi / (U * 0.011)) * 0.5 + 0.3, 0, 1) * np.clip((xx / W - 0.6) * 20, 0, 1) * np.clip((0.68 - yy / H) * 20, 0, 1)
        out[..., :3] = (out[..., :3] * (1 - big[..., None]) + np.clip(body + rib[..., None] * 34, 0, 255) * big[..., None]).astype(np.uint8)
        shine(out, edge, acc, 0.9)
        shine(out, halo, acc, 1.0)
        # vết nứt sáng
        cr = np.zeros((H, W), np.uint8)
        for x, y, vx, vy in ((0.135, 0.78, 0.012, 0.016), (0.135, 0.78, -0.02, 0.004), (0.3, 0.86, 0.01, 0.014), (0.55, 0.68, -0.016, 0.016), (0.55, 0.66, 0.012, -0.012)):
            q = [(x, y)]
            for _ in range(14): q.append((q[-1][0] + vx * r.uniform(0.2, 1.6), q[-1][1] + vy * r.uniform(-0.5, 2.4)))
            cv2.polylines(cr, [P(q)], False, 255, max(1, round(U * 0.003)), cv2.LINE_AA, 4)
        for _ in range(130):                                         # bụi neon
            x, y = r.normal(0.52, 0.05), r.normal(0.7, 0.07)
            cv2.circle(cr, (round(x * W), round(y * H)), max(1, round(U * r.uniform(0.001, 0.005))), int(r.integers(120, 255)), -1, cv2.LINE_AA)
        cr = cr.astype(np.float32) / 255
        shine(out, cr, acc, 0.85)
        shine(out, cv2.GaussianBlur(cr, (0, 0), U * 0.007), acc, 1.2)
        vig = 1 - 0.38 * np.clip(np.hypot(xx / W - 0.5, yy / H - 0.5) * 1.5 - 0.35, 0, 1)
        out[..., :3] = (out[..., :3] * vig[..., None]).astype(np.uint8)
        return out

    def crop(self, im):
        h, w = im.shape[:2]
        k = min(w / self.W, h / self.H)
        cw, ch = round(self.W * k), round(self.H * k)
        im = im[(h - ch) // 2:(h - ch) // 2 + ch, (w - cw) // 2:(w - cw) // 2 + cw].copy()
        im[..., 3] = 255
        return im

    def view(self, im, z=1.0, cx=0.5, cy=0.5):
        """Phóng ảnh khung quanh một điểm."""
        if z <= 1.0005: return im.copy()
        W, H = self.W, self.H
        x = clamp(cx - 0.5 / z, 0, 1 - 1 / z) * W
        y = clamp(cy - 0.5 / z, 0, 1 - 1 / z) * H
        return cv2.warpAffine(im, np.float32([[z, 0, -x * z], [0, z, -y * z]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

    # ---- người ----
    def man(self, i, h, kind="mau"):
        """Người thứ i cao h phần khung. kind: mau, xam, cham (chấm in báo)."""
        def mk():
            src = self.boss if i == "cta" else self.men[i % len(self.men)]
            z = min(h * self.H / src.shape[0], (0.98 if self.tall else 0.6) * self.W / src.shape[1])
            im = cv2.resize(src, None, fx=z, fy=z, interpolation=cv2.INTER_AREA if z < 1 else cv2.INTER_CUBIC)
            if kind == "mau": return grade(im, 0.75, 1.12, 0.82)
            if kind == "xam": return grade(im, 0.0, 1.2, 0.84, (0.96, 0.99, 1.06))
            g = cv2.createCLAHE(2.5, (4, 4)).apply(lum(im))
            a = im[..., 3].astype(np.float32) / 255
            lo, hi = np.percentile(g[im[..., 3] > 200], (25, 93))
            g = np.clip((g.astype(np.float32) - lo) / max(30, hi - lo) * 255, 0, 255)
            m = halftone(g, max(3, 0.0095 * self.U), 45)
            v = m * 214 + (1 - m) * 10
            v = v * (1.05 - 0.6 * np.linspace(0, 1, len(v)) ** 1.2)[:, None]
            if self.tall: a = a * np.clip((1 - np.linspace(0, 1, len(v))) * 5, 0, 1)[:, None]
            return np.dstack([v * a, v * a, v * a * 1.02, 255 * a * np.clip(0.35 + m, 0, 1)]).clip(0, 255).astype(np.uint8)
        return self.memo(("man", i, round(h, 3), kind), mk)

    def rim(self, im):
        n = round(0.03 * self.U)
        return cv2.copyMakeBorder(im, n, n, n, n, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))

    def stand(self, out, i, x, h, kind="mau", bottom=1.0, k=1.0):
        im = self.man(i, h, kind)
        return put(out, im, x * self.W, bottom * self.H - im.shape[0] / 2 + 2, 1, k)

    # ---- mảng màu: gai nhọn quét vào, loang lỏng tan ra ----
    def spikes(self, p, flip=False, ang=-24, seed=0):
        """Mặt nạ mảng gai nhọn quét từ trái sang, p 0..1."""
        W, H = self.W, self.H
        if p <= 0: return np.zeros((H, W), np.float32)
        if p >= 1: return np.ones((H, W), np.float32)
        def mk():
            r = np.random.default_rng(60 + seed)
            c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            L = math.hypot(W, H)
            v = (-(self.xx - W / 2) * s + (self.yy - H / 2) * c) / L + 0.5
            u = ((self.xx - W / 2) * c + (self.yy - H / 2) * s) / L + 0.5
            xs, ys, x = [], [], 0.0
            while x < 1.02:                                          # đỉnh nhọn lệch, đáy gần
                w = r.uniform(0.05, 0.12) if len(xs) % 6 else r.uniform(0.16, 0.24)
                xs += [x, x + w * r.uniform(0.35, 0.65)]
                ys += [r.uniform(0, 0.1), r.uniform(0.14, 0.4) if len(xs) % 6 != 2 else r.uniform(0.55, 0.8)]
                x += w
            return u, np.interp(v, xs, ys).astype(np.float32), L
        u, tip, L = self.memo(("sp", ang, seed), mk)
        m = np.clip((tip + mix(-0.42, 1.05, p) - u) * L * 0.5 + 0.5, 0, 1)
        return m[:, ::-1] if flip else m

    def liquid(self, p, seed=0):
        """Mặt nạ mảng màu lỏng: p 0 kín khung, 1 tan hết, cuối cùng còn mảnh văng ra."""
        W, H = self.W, self.H
        if p <= 0: return np.ones((H, W), np.float32)
        if p >= 1: return np.zeros((H, W), np.float32)
        w, h = W // 2, H // 2
        z = 1 + 0.9 * p                                              # mảnh bay ra ngoài
        xx, yy = self.memo("half", lambda: tuple(np.mgrid[0:h, 0:w][::-1].astype(np.float32)))
        g = self.U / 2
        mx = (xx - w / 2) / z + w / 2 + self.warp[0] * g * (0.6 + 1.5 * p) + g * 0.35 * seed
        my = (yy - h / 2) / z + h / 2 + self.warp[1] * g * (0.35 + 0.5 * p) - g * 0.1 * p
        f = cv2.remap(self.flow[seed % 2], mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        f = f + 0.16 * np.clip(np.hypot((xx / w - 0.5), (yy / h - 0.5)) - 0.25, 0, 1) + 0.05 * (xx / w - 0.5)
        lo, hi = self.memo(("lq", seed), lambda: (float(np.percentile(self.flow[seed % 2], 3)), float(self.flow[seed % 2].max())))
        th = mix(lo, hi + 0.1, 1 - (1 - p) ** 1.7)
        f = cv2.resize(f, (W, H), interpolation=cv2.INTER_CUBIC)
        gx = max(0.0008, 1.6 / self.U)
        return np.clip((f - th) / gx + 0.5, 0, 1)

    def flood(self, out, m, acc, k=0.9):
        """Phủ mảng màu theo mặt nạ, chỗ sáng của hình dưới còn lộ nhẹ."""
        g = lum(out).astype(np.float32)[..., None] / 255
        c = np.float32(rgb(acc))
        lit = c + (np.float32([205, 255, 228]) - c) * np.clip(g * 1.25 - 0.3, 0, 1) * min(1, (1 - k) * 13)
        m = m[..., None]
        out[..., :3] = np.clip(out[..., :3] * (1 - m) + lit * m, 0, 255).astype(np.uint8)

    # ---- sét trắng ----
    def draw(self, out, lines, w, glow=0.8, color="#FFFFFF"):
        m = np.zeros((self.H, self.W), np.uint8)
        for q, k in lines:
            if len(q) > 1: cv2.polylines(m, [np.round(np.float32(q) * 16).astype(np.int32)], False, 255, max(1, round(w * k * self.U)), cv2.LINE_AA, 4)
        q = cv2.resize(m, (self.W // 4, self.H // 4), interpolation=cv2.INTER_AREA)
        q = cv2.resize(cv2.GaussianBlur(q, (0, 0), 0.0045 * self.U), (self.W, self.H))
        shine(out, q.astype(np.float32) / 255, color, glow)
        paint(out, m.astype(np.float32) / 255, "#FFFFFF")

    def scribble(self, out, cx, cy, rx, ry, t, p):
        """Nét điện ngoằn ngoèo khép vòng, đổi hình mỗi hai khung."""
        if not 0 < p < 1: return
        r = np.random.default_rng(int(t * 15) + 300)
        lines = []
        for j in range(4):
            x0, w = cx + (j - 1.5) * rx * 0.5, rx * r.uniform(0.16, 0.34)
            th = np.linspace(0, 2 * math.pi, 70) + r.uniform(0, 6)
            wob = 1 + sum(r.uniform(0.1, 0.42) / f ** 0.35 * np.sin(th * f + r.uniform(0, 6)) for f in (2, 3, 4, 7))
            q = np.stack([(x0 + w * wob * np.cos(th)) * self.W, (cy + ry * wob * np.sin(th) * r.uniform(0.6, 1)) * self.H], 1)
            n = round(70 * clamp(1.5 - abs(p - 0.42) * 2.1))
            a = int(r.integers(0, 20))
            lines += [(q[a:a + n // 2], 1.0), (q[a + n // 2 + 4:a + n], 0.55)]
        self.draw(out, lines, 0.0085, 0.6)

    def star(self, out, cx, cy, size, seed, k=1.0, arms=4, w=0.12):
        """Tia chớp nổ bốn cánh gấp khúc."""
        r = np.random.default_rng(seed)
        m = np.zeros((self.H, self.W), np.uint8)
        o = np.float32([cx * self.W, cy * self.H])
        a0 = r.uniform(0, 1.5)
        for j in range(arms):
            a = a0 + j * 2 * math.pi / arms + r.uniform(-0.3, 0.3)
            L = size * self.U * r.uniform(0.7, 1.25)
            d, n = np.float32([math.cos(a), math.sin(a)]), np.float32([-math.sin(a), math.cos(a)])
            b = L * w * k
            mid, off = o + d * L * 0.5, n * L * r.uniform(-0.13, 0.13)
            q = [o + n * b, mid + off + n * b * 0.75, mid + off * 1.6 + d * L * 0.05 + n * b * 0.3, o + d * L, mid + off - n * b * 0.6, o - n * b]
            cv2.fillPoly(m, [np.round(np.float32(q) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
        q = cv2.resize(cv2.GaussianBlur(cv2.resize(m, (self.W // 4, self.H // 4)), (0, 0), 0.004 * self.U), (self.W, self.H))
        shine(out, q.astype(np.float32) / 255, "#FFFFFF", 0.7)
        paint(out, m.astype(np.float32) / 255, "#FFFFFF")

    def worm(self, out, x0, x1, y, p, seed, w=0.016):
        """Vệt trắng trườn ngang rồi rút đi."""
        if not 0 < p < 1: return
        r = np.random.default_rng(seed)
        x = np.linspace(x0, x1, 60)
        q = np.stack([x * self.W, (y + sum(r.uniform(0.006, 0.02) * np.sin(np.linspace(0, 6.3, 60) * f + r.uniform(0, 6)) for f in (1, 2, 4, 7))) * self.H], 1)
        a, b = int(60 * clamp(p * 2 - 1)), int(60 * clamp(p * 2.2))
        self.draw(out, [(q[a:b], 1 - 0.5 * p)], w)

    # ---- chữ ----
    def ink(self, s, font, px, lean=0.0, width=None, stroke=0, squeeze=1.0):
        """Mặt nạ một dòng chữ, có thể nghiêng; width: thu cho vừa."""
        def face(z):
            f = ImageFont.truetype(font, max(7, int(z)))
            if font == NARROW: f.set_variation_by_name("Bold Condensed")
            return f
        f = face(round(px))
        w = (f.getlength(s) + px * abs(lean)) * squeeze
        if width and w > width: f = face(px * width / w)
        z = f.size
        pad = round(z * 0.3) + 2 * stroke
        im = Image.new("L", (math.ceil(f.getlength(s)) + 2 * pad, round(z * 1.75)), 0)
        ImageDraw.Draw(im).text((pad, z * 1.3), s, font=f, fill=255, anchor="ls", stroke_width=stroke)
        m = np.array(im)
        if lean:
            h, w = m.shape
            m = cv2.warpAffine(m, np.float32([[1, -lean, lean * h * 0.72], [0, 1, 0]]), (w + round(abs(lean) * h * 0.4), h), flags=cv2.INTER_LINEAR)
        x = np.where(m.any(0))[0]
        m = m[:, max(0, x[0] - 2):x[-1] + 3]
        return m if squeeze == 1 else cv2.resize(m, (max(4, round(m.shape[1] * squeeze)), m.shape[0]), interpolation=cv2.INTER_AREA)

    def tint(self, m, color): return np.dstack([(m.astype(np.float32) * v / 255) for v in (*rgb(color), 255)]).astype(np.uint8)

    def slash(self, m, seed):
        """Khứa chéo và xước như chữ cọ."""
        h, w = m.shape
        r = np.random.default_rng(seed)
        k = np.full((h, w), 255, np.uint8)
        for _ in range(max(3, w // max(1, h) * 2)):
            x, y, L = r.uniform(0, w), r.uniform(h * 0.3, h * 0.78), r.uniform(0.25, 0.8) * h
            t = r.uniform(0.008, 0.022) * h
            q = [(x, y), (x + L, y - L * 0.42), (x + L * 0.5, y - L * 0.21 + t)]
            cv2.fillPoly(k, [np.round(np.float32(q) * 16).astype(np.int32)], 0, cv2.LINE_AA, 4)
        return cv2.min(m, k)

    def half(self, m, line):
        """Nửa trên đặc nửa dưới rỗng, ranh giới chéo như gốc."""
        h, w = m.shape
        n = max(2, round(line))
        er = cv2.erode(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * n + 1, 2 * n + 1)))
        hole = m.astype(np.float32) - er
        x = np.arange(w)[None, :] / w
        y = np.arange(h)[:, None] / h
        solid = np.clip((0.8 - 0.62 * x ** 0.6 - y + 0.1) * h * 0.5, 0, 1)
        return np.clip(hole + er * solid, 0, 255).astype(np.uint8)

    def block(self):
        """Khối ba dòng: tên khoá, giảng viên, thời gian."""
        def mk():
            W, U = (self.W * 0.9 if self.tall else self.W * 0.68), self.U
            t = self.slash(self.ink(self.a.title, FAT, 0.2 * U, 0.3, W, squeeze=0.72), 3)
            rows = [(self.tint(t, "#FFFFFF"), 0.0)]
            y = 0.15 * U
            for s in (self.a.teacher, self.a.time):
                if not s: continue
                m = self.half(self.ink(s, FAT, 0.068 * U, 0.2, W * 1.08), 0.0026 * U)
                rows.append((self.tint(m, "#FFFFFF"), y))
                y += 0.106 * U
            w = max(r.shape[1] for r, _ in rows) + 20
            h = round(2 * (y + 0.16 * U))
            o = np.zeros((h, w, 4), np.uint8)
            for r, dy in rows: put(o, r, w / 2, h / 2 + dy, 1)
            return o
        return self.memo("block", mk)

    def icons(self, out, t):
        """Hàng biểu tượng bật lên từ tia chớp nhỏ."""
        L = self.a.tiles
        if not L or t < 2.88: return
        z = 0.135 * self.U
        y = (0.86 if self.tall else 0.885) * self.H
        for i, s in enumerate(L):
            p = t - 2.9 - 0.07 * i
            if p < 0: continue
            x = self.W / 2 + (i - (len(L) - 1) / 2) * z * 1.42
            def mk(s=s, i=i):
                n = round(z)
                im = Image.new("RGBA", (n * 3, n * 3), (0, 0, 0, 0))
                d = ImageDraw.Draw(im)
                if Path(s).suffix:
                    g = Image.open(s).convert("RGBA")
                    g.thumbnail((n * 3, n * 3), Image.LANCZOS)
                    im.alpha_composite(g, ((n * 3 - g.width) // 2, (n * 3 - g.height) // 2))
                else:
                    lite = i % 2 == 1
                    d.rounded_rectangle([3, 3, n * 3 - 4, n * 3 - 4], n * 0.6, fill="#F4F7F2" if lite else "#12161C", outline=None if lite else self.acc, width=max(2, n // 12))
                    f = ImageFont.truetype(FAT, round(n * 1.25))
                    f = ImageFont.truetype(FAT, round(n * 1.25 * min(1, n * 2.35 / max(1, f.getlength(s)))))
                    d.text((n * 1.5, n * 1.5), s, font=f, fill="#12161C" if lite else self.acc, anchor="mm")
                return from_pil(im.resize((n, n), Image.LANCZOS))
            ic = self.memo(("ic", i), mk)
            if p < 0.16: self.star(out, x / self.W, y / self.H, 0.05, 70 + i + int(t * 30), 1, 4, 0.16)
            put(out, ic, x, y, keys(p, [(0.08, 0.6), (0.22, 1.08), (0.34, 1.0)]), seg(p, 0.08, 0.2))

    def headline(self, s, acc):
        """Tên buổi: chữ hẹp cao, xước mòn."""
        def mk():
            W = self.W * (0.88 if self.tall else 0.545)
            m = self.ink(s, NARROW, 0.33 * self.U, 0.0, W * 1.1, stroke=round(0.0025 * self.U))
            f = min((0.98 if self.tall else 1.2) * W / m.shape[1], 1.5)
            m = cv2.resize(m, (round(m.shape[1] * f), m.shape[0]), interpolation=cv2.INTER_CUBIC)
            h, w = m.shape
            n = noise(w, h, 0.05 * self.U, 7, ((0.45, 1), (0.3, 0.3), (0.25, 0.1)))
            wear = np.clip((n - 0.245) * 24, 0, 1) * np.clip((np.random.default_rng(8).random((h, w)) - 0.004) * 400, 0, 1)
            return self.tint((m * wear).astype(np.uint8), "#FFFFFF")
        return self.memo(("head", s), mk)

    def banner(self, lines):
        """Hai dòng ghi chú chữ đen trên băng neon có quầng."""
        def mk():
            U = self.U
            W = self.W * (0.86 if self.tall else 0.56)
            ms = [self.ink(x.upper() if self.a.caps else x, FAT, 0.052 * U, 0.17, W) for x in lines]
            bh = 0.066 * U
            w, h = round(max(m.shape[1] for m in ms) + 0.12 * U), round(bh * len(ms) + 0.12 * U)
            b = np.zeros((h, w), np.uint8)
            for i, m in enumerate(ms):
                x, y = (w - m.shape[1]) / 2 - 0.02 * U, 0.06 * U + bh * i
                q = [(x, y + 0.004 * U), (x + m.shape[1] + 0.045 * U, y), (x + m.shape[1] + 0.03 * U, y + bh), (x - 0.012 * U, y + bh)]
                cv2.fillPoly(b, [np.round(np.float32(q) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
            o = self.tint(cv2.GaussianBlur(b, (0, 0), 0.016 * U), self.acc)
            o = over(fade(o, 0.8), self.tint(b, self.acc))
            for i, m in enumerate(ms): put(o, self.tint(m, "#0B1206"), w / 2, 0.06 * U + bh * (i + 0.5) - 0.0 * U + 0.005 * U, 1)
            return o
        return self.memo(("ban", tuple(lines)), mk)

    def footer(self, out, k):
        if not self.a.footer or k <= 0: return
        im = self.memo("foot", lambda: self.tint(self.ink(self.a.footer, FAT, 0.034 * self.U * (1.15 if self.tall else 1), 0.17, self.W * 0.9), "#FFFFFF"))
        put(out, im, self.W / 2, (0.945 if self.tall else 0.925) * self.H, 1, k)

    # ---- hạt ----
    def embers(self, out, t, k=1.0):
        """Tàn lửa cam bay lên."""
        f = self.memo("emb", lambda: np.random.default_rng(12).random((70, 6)))
        m = np.zeros((self.H, self.W, 4), np.uint8)
        for a, b, c, d, e, g in f:
            y = (b - t * (0.1 + 0.25 * c)) % 1.1
            x = (a + 0.02 * math.sin(t * 3 + e * 9) + t * 0.03 * (d - 0.5)) % 1
            on = 0.5 + 0.5 * math.sin(t * (4 + 5 * g) + e * 20)
            if on < 0.45 or 0.33 < x < 0.67 and 0.1 < y < 0.85: continue
            L, th = self.U * (0.003 + 0.012 * c), d * 3
            p = (x * self.W, y * self.H)
            cv2.line(m, tuple(round(v) for v in p), (round(p[0] + L * math.cos(th)), round(p[1] + L * math.sin(th))), (255, round(90 + 90 * g), 30, 0), max(1, round(self.U * (0.002 + 0.005 * c * c))), cv2.LINE_AA)
        q = cv2.resize(cv2.GaussianBlur(cv2.resize(m, (self.W // 4, self.H // 4), interpolation=cv2.INTER_AREA), (0, 0), 0.005 * self.U), (self.W, self.H))
        out[:] = cv2.add(cv2.add(out, cv2.convertScaleAbs(m, alpha=k)), cv2.convertScaleAbs(q, alpha=2.6 * k))

    def shards(self):
        """Nền xanh lục tối đầy mảnh kính bay cho đoạn mở."""
        def mk():
            W, H, U = self.W, self.H, self.U
            r = np.random.default_rng(14)
            g = self.new((3, 20, 6))
            m = np.zeros((H, W), np.uint8)
            for i in range(150):
                a, d = r.uniform(0, 6.3), r.uniform(0.18, 0.75) ** 0.8
                x, y = W / 2 + math.cos(a) * d * W * 0.75, H / 2 + math.sin(a) * d * H * 0.85
                L, w = U * r.uniform(0.01, 0.12), U * r.uniform(0.001, 0.018)
                b = a + r.normal(0, 0.5)
                c, s = math.cos(b), math.sin(b)
                q = [(x, y), (x + c * L * 0.5 - s * w, y + s * L * 0.5 + c * w), (x + c * L, y + s * L), (x + c * L * 0.4 + s * w, y + s * L * 0.4 - c * w)]
                cv2.fillPoly(m, [np.round(np.float32(q) * 16).astype(np.int32)], int(r.integers(35, 190)), cv2.LINE_AA, 4)
                if i % 25 == 0: m = cv2.GaussianBlur(m, (0, 0), 0.0025 * U)
            shine(g, m.astype(np.float32) / 255, "#CFFFDD", 0.75)
            shine(g, np.clip(noise(W, H, U * 0.3, 15) - 0.45, 0, 1), "#0F5A22", 0.8)
            return g
        return self.memo("shards", mk)

    def circuit(self, out, t, cx, cy, rx, ry, k=1.0):
        """Khối mạch điện xanh dương nhấp nháy với vệt hồng."""
        r = np.random.default_rng(int(t * 30) + 90)
        U = self.U
        for col, core, n, dx in (("#FF1E8C", "#FF7AC0", 16, -0.12), ("#1478FF", "#6FE3FF", 30, 0)):
            m = np.zeros((self.H, self.W), np.uint8)
            for _ in range(n):
                x, y = (cx + dx + r.normal(0, rx)) * self.W, (cy + r.normal(0, ry)) * self.H
                L, th = U * r.uniform(0.03, 0.2), max(1, round(U * r.uniform(0.002, 0.012) if r.random() < 0.6 else U * r.uniform(0.014, 0.03)))
                if r.random() < 0.72: cv2.rectangle(m, (round(x), round(y)), (round(x + L), round(y) + th), 255, -1)
                else: cv2.rectangle(m, (round(x), round(y)), (round(x) + th * 2, round(y + L * 0.6)), 255, -1)
            f = m.astype(np.float32) / 255
            q = cv2.resize(cv2.GaussianBlur(cv2.resize(f, (self.W // 4, self.H // 4), interpolation=cv2.INTER_AREA), (0, 0), 0.012 * U), (self.W, self.H))
            shine(out, q, col, (3.2 if col == "#1478FF" else 0.5) * k)
            paint(out, f, core, (0.95 if col == "#1478FF" else 0.55) * k)

    def bars(self, out, half, ang=-17):
        """Hai mảng đen chéo mép xước, chừa dải giữa."""
        c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        def mk():
            v = (-(self.xx - self.W / 2) * s + (self.yy - self.H / 2) * c) / self.U
            u = ((self.xx - self.W / 2) * c + (self.yy - self.H / 2) * s) / self.U
            q = noise(4096, 8, 0.7, 77, ((0.6, 1), (0.4, 0.5)), 320)
            line = cv2.remap(noise(512, 1400, 3, 78, ((0.6, 1), (0.4, 3)), 40), np.clip((u + 1.5) * 170, 0, 511), np.clip((v + 1.2) * 580, 0, 1399), cv2.INTER_LINEAR)
            return np.abs(v), line + 0 * q[0, 0]
        v, line = self.memo("bars", mk)
        m = np.clip((v - half + (line - 0.5) * 0.22) * self.U * 0.12, 0, 1)
        out[..., :3] = (out[..., :3] * (1 - m[..., None])).astype(np.uint8)

    def streaks(self, out, t, k):
        """Vạch sáng trắng lao chéo."""
        r = np.random.default_rng(int(t * 30) + 500)
        m = np.zeros((self.H, self.W), np.uint8)
        for _ in range(4):
            x, y, L = r.uniform(-0.1, 0.8) * self.W, r.uniform(0.1, 1.05) * self.H, r.uniform(0.3, 0.9) * self.W
            cv2.line(m, (round(x), round(y)), (round(x + L), round(y - L * 0.3)), int(r.integers(110, 255)), max(1, round(self.U * r.uniform(0.003, 0.014))), cv2.LINE_AA)
        f = cv2.GaussianBlur(m, (0, 0), 0.003 * self.U).astype(np.float32) / 255
        shine(out, f, "#FFFFFF", 1.3 * k)

    # ---- cảnh 1: mở màn ----
    def opening(self, t):
        W, H = self.W, self.H
        if t < 0.2: return self.finish(30.05, still=True)
        if t < 0.62:
            out = self.new()
            m = self.spikes(seg(t, 0.28, 0.5), seed=1)
            g = e_out(seg(t, 0.3, 0.5))
            if g: self.flame(out, 0.55, 1.05, 0.8 * g, t, "#35F02C")
            paint(out, m, self.acc)
            if t > 0.42: self.flame(out, 1.0 - 0.1 * seg(t, 0.42, 0.62), 0.45, 0.45, t, "#E8F53A", 0.55)
            return out
        if t < 1.0:
            out = self.view(self.shards(), 1.0 + 0.5 * (t - 0.62))
            p = seg(t, 0.74, 0.97) ** 1.7
            if p > 0:                                                # vụ nổ lục giữa khung
                self.flame(out, 0.5, 0.48, 0.14 + 0.98 * p, t, "#4CFF22", 1.0, True)
                self.star(out, 0.5, 0.46, 0.14 + 0.62 * p, 5, 1, 4, 0.16)
            m = self.liquid(mix(0.12, 0.96, seg(t, 0.6, 0.93)), 0)
            paint(out, m, self.acc)
            return out
        # dải chéo với nền đá, sét, mạch điện, tên khoá lớn
        z = 1.45 - 0.12 * seg(t, 1.0, 2.6)
        out = self.view(self.memo("lit", lambda: grade(self.poster, 1.0, 1.0, 1.3)), z, 0.5, 0.42)
        self.stand(out, 0, 0.5, 1.15, "xam", 1.25, 0.2 + 0.5 * seg(t, 2.0, 2.4))
        if t < 1.24:
            g = self.liquid(mix(0.35, 0.9, seg(t, 1.0, 1.24)), 1)
            paint(out, np.maximum(g, 1 - 0.9 * seg(t, 1.0, 1.2)), "#042C0A", 0.88)
            paint(out, self.liquid(mix(0.5, 0.97, seg(t, 1.0, 1.2)), 0), "#3EF01F")
        beam = np.exp(-((self.xx / W - 0.52) / 0.035) ** 2) * np.clip(1 - self.yy / H * 2.1, 0, 1)
        shine(out, beam, "#FFFFFF", 0.9 * seg(t, 1.1, 1.25) * (1 - seg(t, 1.9, 2.4)))
        if 1.06 < t < 1.3:                                           # mảnh sét gấp khúc trắng
            q = np.float32([(0.2, 1.05), (0.19, 0.74), (0.33, 0.54), (0.55, 0.27), (0.44, 0.52), (0.56, 0.55), (0.37, 0.72), (0.34, 1.05)])
            q[:, 0] -= 0.75 * (t - 1.1)
            m = np.zeros((H, W), np.uint8)
            cv2.fillPoly(m, [np.round(q * (W * 16, H * 16)).astype(np.int32)], 255, cv2.LINE_AA, 4)
            m = m.astype(np.float32) / 255 * np.clip((self.scan + 1.05 - 5.5 * (t - 1.06)) * 4 - 2, 0, 1)
            shine(out, cv2.GaussianBlur(m, (0, 0), 0.012 * self.U), "#FFFFFF", 0.7)
            paint(out, m, "#FFFFFF")
        shine(out, self.memo("dust", lambda: np.clip(noise(W, H, self.U * 0.008, 19) - 0.8, 0, 1) * 5), "#FFFFFF", 0.22)
        if 1.2 < t < 2.44: self.streaks(out, t, 0.75 if t < 1.7 else 0.4)
        bar = keys(t, [(1.0, 0.33), (1.3, 0.4), (2.3, 0.43), (2.42, 0.4), (2.58, 0.44), (2.66, 1.0)]) * (1.75 if self.tall else 1)
        if t < 2.41:
            self.bars(out, bar)
            b = self.block()
            zz = (1.02 * W if not self.tall else W * 0.98) / (b.shape[1] - 20) * 1.0 if self.tall else 1.47
            y = 0.46 * H
            if t > 1.36:
                g = seg(t, 1.42, 1.85)
                lay = np.zeros_like(out)
                put(lay, b, W / 2, y, zz)
                if g < 1:                                            # quét từ trái: rỗng trước, đặc sau
                    a = lay[..., 3]
                    er = cv2.erode(a, np.ones((max(3, round(self.U * 0.007)),) * 2, np.uint8))
                    rim = cv2.subtract(a, er)
                    edge = np.clip((mix(-0.15, 1.5, g) - self.xx / W + (self.patch[0] - 0.5) * 0.5) * 7, 0, 1)
                    show = np.clip((mix(0.3, 2.0, seg(t, 1.36, 1.6)) - np.abs(self.xx / W - 0.5) * 2 - 0.35 + (self.patch[1] - 0.5)) * 6, 0, 1)
                    al = (rim * 0.85 * show + er * edge * mix(0.55, 1, g)).clip(0, 255)
                    lay = np.dstack([al] * 4).astype(np.uint8)
                f = 1.86 <= t < 1.99
                if f:                                                # khựng sáng, tách màu
                    q = cv2.GaussianBlur(lay[..., 3], (0, 0), 0.02 * self.U).astype(np.float32) / 255
                    shine(out, blurx(np.dstack([q] * 4), 0.03 * self.U)[..., 0], "#D06CFF", 1.7)
                    lay = blurx(lay, 0.007 * self.U)
                elif 1.8 < t < 2.1:
                    q = cv2.GaussianBlur(lay[..., 3], (0, 0), 0.006 * self.U).astype(np.float32) / 255
                    shine(out, q, "#E050C8", 0.9 * (1 - seg(t, 1.95, 2.1)))
                ghost(out, lay[..., 3].astype(np.float32) / 255 * (1.4 if f else 1), 0.012 * self.U if f else 0)
            if 1.2 < t < 1.66: self.circuit(out, t, keys(t, [(1.2, 0.02), (1.33, 0.42), (1.43, 0.85), (1.66, 0.9)]), keys(t, [(1.2, 0.55), (1.33, 0.5), (1.45, 0.7), (1.66, 0.85)]), 0.075, 0.1, 1 - 0.5 * seg(t, 1.45, 1.66))
        if t > 2.33:
            self.flood(out, self.spikes(seg(t, 2.3, 2.5), seed=2, ang=-20), self.acc, 0.92)
            if t > 2.4:
                self.bars(out, bar)
                self.streaks(out, t, 0.7)
                put(out, self.block(), W / 2, self.ty(), 1 + 0.04 * (1 - seg(t, 2.41, 2.6)))
        return out

    def flame(self, out, cx, cy, size, t, color, k=1.0, ring=False):
        """Ngọn lửa nét phẳng kiểu hoạt hình, nhiều tua cong."""
        r = np.random.default_rng(int(t * 30) // 2 + 40)
        n = 11 if ring else 5
        m = np.zeros((self.H, self.W), np.uint8)
        o = np.float32([cx * self.W, cy * self.H])
        pts = []
        for j in range(n * 2):
            a = j * math.pi / n + r.uniform(-0.12, 0.12)
            L = size * self.U * (r.uniform(0.75, 1.15) if j % 2 else r.uniform(0.34, 0.5))
            a += 0.35 if j % 2 else 0
            pts.append(o + L * np.float32([math.cos(a) * 1.35, math.sin(a)]))
        q = np.float32(pts + pts[:3])                                # làm cong qua các đỉnh
        cur = []
        for a, b, c in zip(q, q[1:], q[2:]):
            for u in np.linspace(0, 1, 9)[:-1]: cur.append(((a + b) / 2) * (1 - u) ** 2 + 2 * u * (1 - u) * b + ((b + c) / 2) * u * u)
        cv2.fillPoly(m, [np.round(np.float32(cur) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
        f = m.astype(np.float32) / 255
        g = cv2.resize(cv2.GaussianBlur(cv2.resize(f, (self.W // 4, self.H // 4)), (0, 0), 0.012 * self.U), (self.W, self.H))
        shine(out, g, color, 0.45 * k)
        paint(out, f, color, k)
        if ring and size < 0.5:
            sm = cv2.warpAffine(f, np.float32([[0.62, 0, o[0] * 0.38], [0, 0.62, o[1] * 0.38]]), (self.W, self.H))
            paint(out, sm, "#9BFF7A", 0.35)

    # ---- cảnh 2: tên khoá trên áp phích ----
    def ty(self): return (0.7 if self.tall else 0.5) * self.H

    def hero_still(self, person=True):
        def mk():
            out = self.poster.copy()
            if person:
                self.stand(out, 0, 0.5, 0.7 if self.tall else 0.96, "xam")
                d = np.clip((self.yy / self.H - 0.62) / 0.5, 0, 1) * np.exp(-((self.xx / self.W - 0.5) / 0.3) ** 2)
                out[..., :3] = (out[..., :3] * (1 - 0.55 * d[..., None])).astype(np.uint8)
            return out
        return self.memo(("hero", person), mk)

    def hero(self, t):
        W, H, U = self.W, self.H, self.U
        if t < 5.86:
            out = self.view(self.hero_still(), 1.0 + 0.008 * (t - 2.6))
            g = np.dstack([slide(out[..., 0], 0.0035 * U), out[..., 1], slide(out[..., 2], -0.0035 * U), out[..., 3]])
            out = g
            self.embers(out, t)
            self.icons(out, t)
            put(out, self.block(), W / 2, self.ty())
            if t < 3.2:
                m = self.liquid(mix(0.1, 0.97, seg(t, 2.66, 3.15)), 1)
                if m.any(): self.flood(out, m, self.acc, 0.95)
                if t < 2.9: put(out, self.block(), W / 2, self.ty())
            w = seg(t, 5.3, 5.75) ** 1.6
            if w > 0: out = cv2.addWeighted(cv2.convertScaleAbs(out, alpha=1 + 0.8 * w), 1 - w, self.new((255, 255, 255)), w, 0)
            return out
        if t < 6.38:                                                 # trắng, chữ ma tách màu, dải cầu vồng
            base = self.shot(1.18, 0.5, 0.45)
            p = seg(t, 5.92, 6.36)
            out = cv2.addWeighted(base, e_in(p) * 0.4 + 0.6 * p, self.new((255, 255, 255)), 1 - (e_in(p) * 0.4 + 0.6 * p), 0)
            if t < 5.99:
                e = np.zeros_like(out)
                put(e, self.block(), W / 2, self.ty(), 1.5)
                for d, c in ((-1, (255, 170, 60)), (1, (70, 225, 235))):
                    paint(out, np.roll(e[..., 3], round(d * 0.009 * U), 1).astype(np.float32) / 255, c, 0.55)
                paint(out, e[..., 3].astype(np.float32) / 255, "#FFFFFF")
            k = seg(t, 5.96, 6.03) * (1 - seg(t, 6.12, 6.38))
            if k:
                y = self.yy[:, :1] / H
                s = 0.12 * (t - 6)
                c = np.zeros((H, 1, 3), np.float32)
                for y0, w, col in ((0.12, 0.06, (120, 40, 230)), (0.2, 0.05, (0, 190, 255)), (0.4, 0.05, (255, 240, 120)), (0.5, 0.035, (255, 90, 20)), (0.66, 0.02, (255, 200, 0)), (0.76, 0.05, (255, 110, 30)), (0.84, 0.05, (0, 220, 220)), (0.95, 0.05, (140, 60, 255))):
                    c += np.exp(-((y - y0 - s) / (w * 1.5)) ** 2)[..., None] * np.float32(col) * 0.8
                m = np.clip(c.max(2, keepdims=True) / 255, 0, 1) * (0.55 + 0.45 * cv2.resize(self.patch[2], (W, H))[..., None]) * k
                out[..., :3] = np.clip(out[..., :3] * (1 - m) + np.clip(c + 40, 0, 255) * m + 60 * k * (1 - m), 0, 255).astype(np.uint8)
            return out
        plan = [(6.38, 1.2, 0.5, 0.45, "xam"), (6.57, 1.2, 0.5, 0.45, "am"), (6.69, 1.95, 0.5, 0.62, "xam"), (6.81, 1.9, 0.5, 0.62, "do"), (6.93, 1.8, 0.5, 0.45, "xam"), (7.05, 1.65, 0.5, 0.42, "do"),
                (7.17, 1.7, 0.5, 0.32, "sang"), (7.29, 1.9, 0.5, 0.36, "xam"), (7.41, 1.7, 0.5, 0.42, "xam"), (7.53, 1.7, 0.5, 0.42, "do"), (7.65, 1.0, 0.5, 0.5, "xam"), (8.01, 1.0, 0.5, 0.5, "gat"), (8.13, 1.0, 0.5, 0.5, "chay"), (8.25, 0, 0, 0, "")]
        if t < 8.25:
            t0, z, cx, cy, m = [q for q in plan if q[0] <= t][-1]
            out = self.shot(z * (1 + 0.12 * (t - t0)), cx, cy)
            g = out[..., 0].astype(np.float32)
            if m == "am": return gray3(255 - out[..., 0])
            if m == "do": return np.dstack([np.clip(g * 0.72, 0, 255), g * 0.09, g * 0.11, np.full_like(g, 255)]).astype(np.uint8)
            if m == "sang": return gray3(np.clip(g * 1.9, 0, 255).astype(np.uint8))
            if m == "gat": return gray3(np.clip((g - 70) * 2.6 + 60, 0, 255).astype(np.uint8))
            if m == "chay": return gray3(np.clip((g - 10) * 6.5, 0, 255).astype(np.uint8))
            if t > 7.65: self.icons(out, t); out = gray3(lum(out))
            return out
        if t < 8.84:
            out = self.hero_still().copy()
            self.embers(out, t)
            w = 0.2 + 0.8 * seg(t, 8.38, 8.74) ** 1.6
            c = 120 + 135 * seg(t, 8.38, 8.7)
            return cv2.addWeighted(cv2.convertScaleAbs(out, alpha=1 + 0.6 * seg(t, 8.4, 8.7)), 1 - w, self.new((c, c, c)), w, 0)
        if t < 9.8: return self.view(self.hero_still(), 1.03 - 0.03 * seg(t, 8.84, 9.8))
        out = self.hero_still(False).copy()                          # người nhoè đi, chỉ còn nền
        p = seg(t, 9.8, 10.06)
        if p < 1:
            im = self.man(0, 0.7 if self.tall else 0.96, "xam")
            z = 1 - 0.75 * e_in(p)
            s = cv2.GaussianBlur(cv2.resize(im, None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA), (0, 0), 0.1 + 0.02 * U * p * 0.5)
            put(out, s, W / 2, H - im.shape[0] / 2 * (1 + 0.1 * p), 4 * z, 1 - p ** 2)
        self.footer(out, seg(t, 10.2, 10.35))
        return out

    def shot(self, z, cx, cy):
        g = self.memo("bw", lambda: gray3(np.clip((cv2.GaussianBlur(lum(self.hero_still()), (0, 0), 0.6).astype(np.float32) - 8) * 1.55, 0, 255).astype(np.uint8)))
        return self.view(g, z, cx, cy)

    # ---- cảnh 3: từng buổi ----
    def place_of(self, flip):
        if self.tall: return dict(man=(0.62, 0.56), ghost=(0.34, 0.44, 0.5), head=(0.5, 0.235), ban=(0.5, 0.37))
        return dict(man=(0.745, 0.95), ghost=(0.295, 0.98, 1.0), head=(0.325, 0.38), ban=(0.355, 0.61))

    def session(self, s, i, who, head, lines, acc, wall, last):
        """Một buổi: s giờ trong cảnh. Buổi chẵn lật trái phải."""
        W, H, U = self.W, self.H, self.U
        flip = i % 2 == 1
        P = self.place_of(flip)
        X = (lambda x: 1 - x) if flip else (lambda x: x)
        def mk():
            o = wall.copy()
            x, h, b = P["ghost"]
            self.stand(o, who, X(x), h, "cham", b)
            x, h = P["man"]
            f = np.exp(-((self.xx / W - X(x)) / 0.16) ** 2)[..., None]
            o[..., :3] = (o[..., :3] * (1 - 0.35 * f)).astype(np.uint8)
            return self.stand(o, who, X(x), h, "mau"), None
        full = self.memo(("ses", i), mk)[0]
        sgn = 1 if flip else -1
        if s < 0.2:                                                  # người mới lao vào, còn nền cảnh trước
            out = (self.session(STEP - 0.02 + s * 0.1, i - 1, *self.prev[i]) if i else self.hero_still(False)).copy()
            if i and s > 0.03: out = wall.copy()
            im = self.man(who, P["man"][1], "mau")
            q = self.memo(("fly", who, i), lambda: cv2.GaussianBlur(self.rim(cv2.resize(im, None, fx=0.125, fy=0.125, interpolation=cv2.INTER_AREA)), (0, 0), 0.003 * U))
            z = keys(s, [(0.02, 2.5), (0.2, 1.05)])
            if s > 0.03: put(out, q, X(P["man"][0]) * W, H * (1.0 + 0.5 * (z - 1)) - im.shape[0] / 2, 8 * z)
        else: out = self.view(full, 1 + 0.004 * s)
        lime = self.spikes(seg(s, 0.0, 0.25), flip and False, seed=3)
        if s >= 0.42: lime = self.liquid(mix(0.08, 0.97, seg(s, 0.44, 1.02)), i % 2)
        if lime.any(): self.flood(out, lime, acc, 0.93)
        if 0.08 < s < 2.47:                                          # tên buổi và băng ghi chú
            hd = self.headline(head, acc)
            z = keys(s, [(0.1, 0.8), (0.2, 0.9), (0.33, 1.16), (0.46, 1.17), (0.62, 1.03), (0.8, 1.0)])
            d = 0.03 * (1 - seg(s, 0.16, 0.6)) + 0.0
            rot = (-9 if not flip else 9) * keys(s, [(0.1, 0.75), (0.5, 1.0)])
            if self.tall: rot *= 0.6
            x = X(P["head"][0]) + keys(s, [(0.1, 0.06 * -sgn), (0.35, -0.045 * -sgn), (0.7, 0)]) * (0.3 if self.tall else 1)
            k = seg(s, 0.08, 0.16)
            if s > 2.41: k = 1.0 if int(s * 30) % 2 else 0.35
            lay = put(np.zeros_like(out), blurx(hd, 0.035 * U * (1 - seg(s, 0.1, 0.24))), x * W, P["head"][1] * H, z, 1, rot)[..., 3]
            q = cv2.resize(cv2.GaussianBlur(cv2.resize(lay, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 0.009 * U), (W, H)).astype(np.float32) / 255
            hot = 1 - seg(s, 0.13, 0.27)
            if hot > 0:                                              # vệt cầu vồng nóng lúc chữ lao vào
                u = np.clip((self.xx[0] / W - x) / 0.5 + 0.5, 0, 1)
                w = np.stack([np.interp(u, (0, 0.2, 0.45, 0.7, 1), c) for c in ((60, 255, 255, 255, 150), (160, 235, 150, 70, 20), (255, 90, 20, 10, 10))], 1)
                m = np.clip(blurx(np.dstack([q] * 4), 0.05 * U)[..., 0] * 1.5 * hot * (0.55 + 0.45 * self.scan), 0, 1)[..., None]
                out[..., :3] = np.clip(out[..., :3] * (1 - 0.7 * m) + w[None] * m, 0, 255).astype(np.uint8)
            paint(out, q, "#000000", 0.8 * k * seg(s, 0.5, 0.9))        # bóng tối sau chữ cho dễ đọc
            ghost(out, lay.astype(np.float32) / 255 * k, d * U)
            if lines:
                bn = self.banner(lines)
                z2 = keys(s, [(0.12, 0.5), (0.3, 0.72), (0.5, 0.95), (0.7, 1.0)])
                put(out, bn, (X(P["ban"][0]) + (x - X(P["head"][0])) * 0.5) * W, P["ban"][1] * H, z2, seg(s, 0.12, 0.2) * (k if s > 2.41 else 1), rot * 0.94)
        self.footer(out, 1.0)
        bx, by = X(P["ban"][0]), P["ban"][1]
        if s < 0.4: self.scribble(out, X(0.3), 0.7 if not self.tall else 0.33, 0.27 if not self.tall else 0.36, 0.2 if not self.tall else 0.1, s + i, seg(s, 0.0, 0.4))
        if 0.5 < s < 0.74: self.scribble(out, bx, by + 0.12 * (0.5 if self.tall else 1), 0.12, 0.08, s + i, 0.82)
        if 0.74 <= s < 0.94: self.star(out, X(0.42) if not self.tall else X(0.45), by, 0.14 * keys(s, [(0.74, 0.6), (0.82, 1.2), (0.94, 0.7)]), 80 + int(s * 30) // 2, 1, 4, 0.09)
        self.worm(out, X(0.12), X(0.55), by + 0.05, seg(s, 0.95, 1.25), 90 + i)
        return out

    def talks(self, t):
        """t: giờ tính từ đầu buổi một."""
        L = self.plan
        i = min(int(t / STEP), len(L) - 1)
        return self.session(t - i * STEP, i, *L[i])

    # ---- cảnh 4: đội hình ----
    def spots(self):
        x = (0.5, 0.305, 0.665, 0.845, 0.13) if not self.tall else (0.5, 0.27, 0.73, 0.94, 0.06)
        h = (0.95, 0.86, 0.87, 0.83, 0.8) if not self.tall else (0.6, 0.53, 0.54, 0.47, 0.47)
        return list(zip((0, 1, 2, 3, 4), x, h, (25.36, 25.56, 25.92, 26.3, 26.62)))

    def crew(self, t, start=0.0):
        """Đội hình đứng thành hàng; ai chưa tới giờ thì chưa có mặt."""
        W, H, U = self.W, self.H, self.U
        sp = self.spots()
        came = tuple(j for j in (4, 3, 1, 2, 0) if t > sp[j][3] + 0.24)
        def mk():
            o = self.poster.copy()
            for j in came: self.stand(o, *sp[j][:3], "xam")
            return o
        out = self.memo(("crew", came), mk).copy()
        for j, x, h, t0 in sp:
            p = seg(t, t0, t0 + 0.24)
            if not 0 < p < 1: continue
            im = self.man(j, h, "xam")
            q = self.memo(("cf", j), lambda: self.rim(cv2.resize(im, None, fx=0.125, fy=0.125, interpolation=cv2.INTER_AREA)))
            z = 1 + 1.25 * (1 - e_out(p))
            side = 0.18 * (1 - e_out(p)) * (1 if x >= 0.5 else -1)
            put(out, blurx(cv2.GaussianBlur(q, (0, 0), 0.1 + 0.0035 * U * (1 - p)), 0.008 * U * (1 - p)), (x + side) * W, H + (z - 1) * 0.42 * im.shape[0] - im.shape[0] / 2, 8 * z)
        return out

    def group(self, t):
        W, H, U = self.W, self.H, self.U
        if t < 25.34:
            who = [(0, 0.6)] if t < 24.06 else [(1, 0.42)] if t < 24.55 else [(0, 0.44), (1, 0.7)] if t < 25.12 else [(2, 0.7)]
            hh = 0.62 if self.tall else 0.98
            o = self.memo(("gh", tuple(who)), lambda: [self.stand(b, *q, hh, "cham") for b in [self.poster.copy()] for q in who][-1])
            k = keys(t, [(23.3, 1), (23.6, 0.95), (23.95, 0.42), (24.03, 0.5), (24.1, 1.9), (24.2, 1.0), (24.45, 0.55), (24.54, 2.6), (24.7, 1.7), (24.95, 0.5), (25.06, 0.4), (25.12, 1.1), (25.3, 0.55)])
            if t < 23.42: o = self.poster
            out = cv2.convertScaleAbs(o, alpha=k)
            out[..., 3] = 255
            b = max(1 - abs(t - 24.08) / 0.09, 1 - abs(t - 24.55) / 0.11, 1 - abs(t - 25.12) / 0.1, 0)
            if b: out = blurx(out, 0.2 * U * b)
            if 24.45 < t < 24.95: out = cv2.addWeighted(out, 0.35, gray3(lum(out)), 0.65, 0)
            if t > 25.16: out[..., :3] = (out[..., :3] * np.float32([1.15, 0.9, 0.75])).clip(0, 255).astype(np.uint8)
            c = self.acc2 if 23.43 < t < 23.7 else self.acc
            m = self.spikes(seg(t, 23.28, 23.58), seed=3) if t < 23.72 else self.liquid(mix(0.12, 0.97, seg(t, 23.7, 24.1)), 1)
            if m.any(): self.flood(out, m, c, 0.9)
            return out
        out = self.crew(t)
        if 25.54 < t < 25.67: out[..., :3] = (out[..., :3] * np.float32([1.0, 0.72, 1.45])).clip(0, 255).astype(np.uint8)
        elif 25.67 <= t < 25.79: out[..., :3] = (out[..., :3] * np.float32([0.55, 1.0, 1.05])).clip(0, 255).astype(np.uint8)
        elif 25.79 <= t < 25.92:
            out = np.dstack([slide(out[..., 0], 0.01 * U), out[..., 1], slide(out[..., 2], -0.01 * U), out[..., 3]])
        elif 26.74 < t < 26.86: out = cv2.convertScaleAbs(blurx(out, 0.03 * U), alpha=1.35); out[..., 3] = 255
        return out

    # ---- cảnh 5: kết nhiễu hình ----
    def last_text(self):
        def mk():
            W = self.W * (0.9 if self.tall else 0.66)
            m = self.slash(self.ink(self.a.end, FAT, 0.215 * self.U, 0.42, W, squeeze=0.78), 6)
            sub = self.ink(self.a.end_sub, FAT, 0.042 * self.U * (1.2 if self.tall else 1), 0.1, self.W * 0.88) if self.a.end_sub else None
            return m, sub
        return self.memo("last", mk)

    def finish(self, t, still=False):
        W, H, U = self.W, self.H, self.U
        crew = self.memo("all", lambda: self.crew(99))
        def ink():
            g = cv2.createCLAHE(2.0, (6, 6)).apply(lum(crew)).astype(np.float32)
            return halftone(np.clip((g - 52) * 1.6, 0, 255), max(2.4, 0.0062 * U), 0, 1.6) * 255, np.clip((g - 48) * 1.5, 0, 255)
        dots, flat = self.memo("ink", ink)
        f = int(t * 30 + 0.01)
        q = f // 3
        r = np.random.default_rng(q + 900)
        white, black = 27.24, 27.56
        if still or 29.95 < t < 30.2: out = crew.copy()
        else:
            v = (dots * 0.62 + flat * 0.38) * np.clip(1.25 - 0.95 * self.yy / H, 0, 1)
            if t < 27.24: v = v * (0.45 + 0.55 * self.scan) + self.scan * 38
            # mảng trắng xé ngang, lúc dày lúc thưa
            k = 0.2 if t < 27.9 else (0.9, 0.3, 0.0, 0.75, 1.0, 0.0, 0.85, 0.55, 0.1, 0.95)[q % 10]
            if t > 30.3: k = 0.9
            if k > 0.02:
                a, s = self.memo("wide", lambda: (noise(W * 2, H * 2, U * 0.2, 55, ((0.55, 1), (0.25, 0.3), (0.2, 0.06)), 2.0), noise(W * 2, H * 2, max(1.5, U * 0.004), 42, ((0.4, 1), (0.3, 3), (0.3, 12)), 45)))
                x, y = int(r.integers(0, W)), int(r.integers(0, H))
                a, s = a[y:y + H, x:x + W], s[H - y:2 * H - y, W - x:2 * W - x]
                m = np.clip((a - (0.92 - 0.42 * k)) * 7, 0, 1) * np.clip((s - 0.3) * 6, 0, 1)
                m = np.maximum(m, np.clip((s - (1.02 - 0.42 * k)) * 7, 0, 1) * np.clip((a - 0.3) * 3, 0, 1))
                if q % 3 == 0: m = np.maximum(m, 0.6 * np.clip(self.memo("dotg", lambda: halftone(np.full((H, W), 110, np.uint8), max(3, 0.011 * U), 0)) * (a - 0.35) * 5, 0, 1))
                v = np.maximum(v, m * 255)
            out = gray3(np.clip(v, 0, 255).astype(np.uint8))
            c = self.memo("neon", lambda: np.clip(crew[..., :3].max(2).astype(np.float32) - crew[..., :3].min(2) - 60, 0, 120) / 120)
            side = np.ones((H, W), np.float32) if t < 27.24 else (self.xx < W * 0.3).astype(np.float32) * (q % 4 != 1) + (self.xx > W * 0.7) * (q % 3 != 0)
            m = (c * side * (0.5 if t < 27.24 else 1))[..., None]
            out[..., :3] = (out[..., :3] * (1 - m) + crew[..., :3] * m).astype(np.uint8)
        if still: pass
        elif t < 27.6:
            pale = [int(v + (255 - v) * seg(t, 27.1, 27.26)) for v in rgb(self.acc)]
            paint(out, self.spikes(seg(t, 27.08, 27.36), seed=3), tuple(pale))
        else: paint(out, self.liquid(mix(0.12, 0.97, seg(t, 27.55, 28.1)), 0), "#FFFFFF")
        ty = (0.7 if self.tall else 0.575) * H
        if still or t > 27.26:
            m, sub = self.last_text()
            if sub is not None:
                p = 1 if still else seg(t, 27.26, 27.5)
                if p > 0:
                    w = sub.shape[1]
                    e = round(w * (1 - p) / 2)
                    g = sub.copy()
                    if e: g[:, :e] = 0; g[:, w - e:] = 0
                    put(out, self.tint(g, self.acc), W / 2, ty + 0.14 * U)
            k = 1 if still else seg(t, 27.38, 27.62)
            if k > 0:
                if k < 1:                                            # hiện theo từng mảng
                    n = cv2.resize(self.patch[1], (m.shape[1], m.shape[0]))
                    m = (m * np.clip((k * 1.3 - n) * 8, 0, 1)).astype(np.uint8)
                late = still or t > 27.7
                sh = np.zeros((H, W, 4), np.uint8)
                put(sh, self.tint(m, "#FFFFFF"), W / 2, ty)
                a = sh[..., 3].astype(np.float32) / 255
                if late:
                    dim = cv2.resize(cv2.GaussianBlur(cv2.resize(sh[..., 3], (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 0.008 * U), (W, H))
                    paint(out, dim.astype(np.float32) / 255, "#000000", 0.95)   # bóng tối cho chữ khỏi chìm trong nhiễu
                if late and not still and (q % 7 in (2, 4) or t > 30.3):
                    paint(out, np.roll(a, -round(0.016 * U), 1), "#B0101E")
                    paint(out, np.roll(a, -round(0.008 * U), 1), "#14C83C")
                shade = np.clip(1.0 - 0.3 * (self.yy - ty) / (0.09 * U), 0.62, 1.12)[..., None] if late else 1.0
                col = np.float32(rgb(self.acc)) * 0.88 * shade if late else np.float32([70, 215, 165])
                am = a[..., None] * (1 if late else 0.75)
                out[..., :3] = np.clip(out[..., :3] * (1 - am) + col * am, 0, 255).astype(np.uint8)
        if not still:
            if t < 27.3: self.scribble(out, 0.33, 0.72, 0.28, 0.17, t, seg(t, 27.1, 27.36))
            if 27.6 < t < 27.85: self.scribble(out, 0.35, 0.45, 0.16, 0.09, t, 0.75)
            if 27.85 < t < 28.18: self.star(out, 0.6, 0.72, 0.3, 120 + f // 2, 1, 5, 0.085)
            self.worm(out, 0.12, 0.6, 0.56, seg(t, 28.12, 28.4), 131, 0.03)
            self.worm(out, 0.42, 0.86, 0.85, seg(t, 28.14, 28.44), 132, 0.036)
        return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    common(p, "1920x1080")
    p.add_argument("--title", default="", help="tên khoá học, sự kiện (bắt buộc)")
    p.add_argument("--photos", default="", help="1-5 ảnh người, cách nhau dấu phẩy: PNG tách nền hoặc ảnh thường (bắt buộc)")
    p.add_argument("--teacher", default="", help='dòng hai, ví dụ "Giảng viên: Minh Anh"')
    p.add_argument("--time", default="", help='dòng ba, ví dụ "Khai giảng: 20/3/2027"')
    p.add_argument("--icons", default="", help="hàng biểu tượng: ảnh PNG hoặc 1-3 chữ, cách nhau dấu |")
    p.add_argument("--sessions", default="", help='1-8 buổi: "BUỔI 1 > dòng một / dòng hai|BUỔI 2 > ..."')
    p.add_argument("--cta", default="", help='màn đăng ký: "ĐĂNG KÝ > cách đăng ký"')
    p.add_argument("--cta-photo", help="ảnh người riêng cho màn đăng ký")
    p.add_argument("--footer", default="", help="dòng nhỏ chân trang suốt các buổi")
    p.add_argument("--end", default="", help="chữ lớn màn kết (mặc định lấy tên khoá)")
    p.add_argument("--end-sub", default="", help="dòng nhỏ màn kết")
    p.add_argument("--bg", help="ảnh nền riêng thay nền đá vẽ sẵn")
    p.add_argument("--accent", default="#BFF71A", help="màu neon chính")
    p.add_argument("--accent2", default="#FFF01E", help="màu màn đăng ký")
    p.add_argument("--no-caps", dest="caps", action="store_false", help="giữ nguyên chữ thường ở băng ghi chú")
    p.add_argument("--music", help="nhạc nền")
    p.add_argument("--speed", type=float, default=1.0)
    a = p.parse_args()
    for k in ("title", "teacher", "time", "footer", "end", "end_sub"): setattr(a, k, " ".join(unicodedata.normalize("NFC", getattr(a, k)).split()))
    if not a.title: die("cần --title tên khoá học")
    a.files = split(a.photos, ",")
    if not 1 <= len(a.files) <= 5: die(f"--photos cần 1-5 ảnh người, đang có {len(a.files)}")
    if not 1 <= len(split(a.sessions)) <= 8: die('--sessions cần 1-8 buổi, ví dụ "BUỔI 1 > Làm quen|BUỔI 2 > Thực hành"')
    a.tiles = split(a.icons)
    if len(a.tiles) > 6: die("--icons tối đa 6")
    if not 0.4 <= a.speed <= 2: die("--speed từ 0.4 đến 2")
    a.end = a.end or a.title
    for f in a.files + [x for x in a.tiles if Path(x).suffix] + [a.cta_photo, a.bg, a.music]:
        if f and not Path(f).is_file(): die(f"không thấy tệp {f}")
    for f in (FAT, NARROW):
        if not Path(f).is_file(): die(f"thiếu font {f}")
    for c in (a.accent, a.accent2): rgb(c)
    sh = show_from(a, "quang ba khoa hoc")
    c = Course(a, sh.W, sh.H)
    c.plan = [(i, h, ls, c.acc, c.poster, False) for i, (h, ls) in enumerate(c.sess)]
    if c.cta: c.plan.append(("cta", *c.cta, c.acc2, c.poster2, True))
    c.prev = {i: c.plan[i - 1] for i in range(1, len(c.plan))}
    e1 = S0 + STEP * len(c.plan)
    off = e1 - (S0 + STEP * (N0 + 1)) - 0.14                         # giờ gốc sau các buổi = giờ xuất - off
    rows = [("mo-man", 0, 2.66, c.opening, 0), ("ten-khoa", 2.66, 5.86, c.hero, 0), ("den-trang", 5.86, 8.84, c.hero, 0), ("ap-phich", 8.84, S0, c.hero, 0)]
    for i in range(len(c.plan)):
        nm = "dang-ky" if c.plan[i][0] == "cta" else f"buoi-{i + 1}"
        rows.append((nm, S0 + STEP * i, S0 + STEP * (i + 1), lambda t, i=i: c.session(t - S0 - STEP * i, i, *c.plan[i]), 0))
    rows += [("doi-hinh", e1, 27.1 + off, c.group, off), ("ket", 27.1 + off, 30.7 + off, c.finish, off)]
    for nm, x, y, fn, d in rows:
        s, e = sh.snap(x / a.speed), sh.snap(y / a.speed)
        sh.scenes.append(Layer(nm, 0, e - s, lambda t, fn=fn, s=s, d=d, x=x: fn(max(x, (t + s) * a.speed) - d + 1e-4)))
    if a.music: sh.audio.append({"src": a.music, "start": 0, "duration": sh.dur, "volume": 0.9, "fade_out": 0.6})
    deliver(sh, a)


if __name__ == "__main__":
    main()
