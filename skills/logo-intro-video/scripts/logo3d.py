"""Hai mẫu logokit.py có phối cảnh 3D: blueprint (bản vẽ dựng thành logo) và moon (vòng sáng thành vầng trăng). Không chạy riêng."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

from logolib import HIGH, SANS  # noqa: E402  (nạp trước: thêm đường dẫn tới layerkit)
from layerkit import cv2, blank, clamp, e_io, load, mix, over, rgb, seg  # noqa: E402


def smooth(a, b, v): return (lambda p: p * p * (3 - 2 * p))(np.clip((v - a) / (b - a), 0, 1))


def lin(t, ks):
    """Nội suy thẳng giữa các mốc (t, v)."""
    return float(np.interp(t, [k[0] for k in ks], [k[1] for k in ks]))


def spline(ks):
    """Đường cong mượt đi qua các mốc (t, (giá trị...)), không khựng ở từng mốc như keys()."""
    T, V = np.array([k[0] for k in ks], float), np.array([k[1] for k in ks], float)
    d = np.diff(V, axis=0) / np.diff(T)[:, None]
    m = np.vstack([d[:1], np.where(d[:-1] * d[1:] > 0, 2 * d[:-1] * d[1:] / np.where(np.abs(d[:-1] + d[1:]) < 1e-9, 1e-9, d[:-1] + d[1:]), 0), d[-1:] * 0])

    def fn(t):
        t = min(max(t, T[0]), T[-1])
        i = min(len(T) - 2, int(np.searchsorted(T, t, "right")) - 1)
        h = T[i + 1] - T[i]
        s = (t - T[i]) / h
        return (2 * s ** 3 - 3 * s * s + 1) * V[i] + (s ** 3 - 2 * s * s + s) * h * m[i] + (3 * s * s - 2 * s ** 3) * V[i + 1] + (s ** 3 - s * s) * h * m[i + 1]
    return fn


def coin(a, n):
    """Mặt đồng xu n x n: đĩa màu --accent có logo ở giữa; logo kín nền (ảnh vuông, tròn đặc) thì phủ cả mặt; không có logo thì lấy chữ cái đầu."""
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    al = np.clip(n / 2 - 1 - np.hypot(xx - (n - 1) / 2, yy - (n - 1) / 2) + .5, 0, 1)
    out = np.dstack([np.broadcast_to(np.array(rgb(a.accent), np.float32), (n, n, 3)), np.full((n, n), 255, np.float32)]).astype(np.uint8)
    if a.logo:
        im = load(a.logo, keep=True)
        ys, xs = np.nonzero(im[..., 3] > 12)
        if len(ys): im = im[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        h, w = im.shape[:2]
        full = (im[h // 8:-(h // 8) or None, w // 8:-(w // 8) or None, 3] > 200).mean() > .97 and .8 < w / h < 1.25
        k = n * 1.0 / min(h, w) if full else n * .74 / math.hypot(h, w) * 1.12
        im = cv2.resize(im, (max(1, round(w * k)), max(1, round(h * k))), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
        h, w = im.shape[:2]
        y, x = (n - h) // 2, (n - w) // 2
        im = im[max(0, -y):max(0, -y) + n, max(0, -x):max(0, -x) + n]
        y, x = max(0, y), max(0, x)
        out[y:y + im.shape[0], x:x + im.shape[1]] = over(out[y:y + im.shape[0], x:x + im.shape[1]].copy(), im.copy())
    else:
        s = "".join(q[0] for q in a.text.split()[:2]).upper()
        f = ImageFont.truetype(a.font if Path(a.font).is_file() else SANS, round(n * (.5 if len(s) < 2 else .40)))
        im = Image.fromarray(out[..., :3])
        light = sum(rgb(a.accent)) > 380
        ImageDraw.Draw(im).text((n / 2, n / 2), s, "#101014" if light else "#FFFFFF", f, anchor="mm")
        out[..., :3] = np.asarray(im)
    return (out * al[..., None]).astype(np.uint8)


def rows(text):
    """Tên dài (trên 16 chữ) ngắt thành hai dòng cân nhau."""
    w = text.split()
    if len(text) <= 16 or len(w) < 2: return [text]
    return min(([" ".join(w[:i]), " ".join(w[i:])] for i in range(1, len(w))), key=lambda p: max(map(len, p)))


def banner(a, s, h):
    """Một dòng chữ hoa cao h thành ảnh mặt nạ 0-255; trả thêm ranh giới từng chữ và dòng giữa thân chữ hoa."""
    f = ImageFont.truetype(a.font, round(h))
    if a.font == HIGH:
        try: f.set_variation_by_axes([600, 100])
        except (OSError, ValueError): pass
    gap = h * .10
    w = sum(f.getlength(c) for c in s) + gap * (len(s) - 1)
    im = Image.new("L", (round(w + h), round(h * 1.7)))
    d, x, cuts = ImageDraw.Draw(im), h / 2, []
    for c in s:
        d.text((x, h * 1.22), c, 255, f, anchor="ls")
        cuts.append((x - gap / 2, x + f.getlength(c) + gap / 2, c))
        x += f.getlength(c) + gap
    return np.asarray(im), cuts, h * 1.22 + f.getbbox("H", anchor="ls")[1] / 2      # ảnh, ranh giới chữ, giữa thân chữ hoa


# ------------------------------------------------------------------ blueprint
class Cam:
    """Máy quay nhìn vào gốc toạ độ (chỗ đặt logo): xoay az, chúi pitch (độ), cách d; gốc hiện ở (cx, cy) trong khung, tiêu cự F điểm ảnh."""

    def __init__(self, az, pitch, d, cx, cy, F):
        a, p = math.radians(az), math.radians(min(89.9, pitch))
        self.fwd = np.array([math.sin(a) * math.cos(p), math.cos(a) * math.cos(p), -math.sin(p)])
        self.right = np.array([math.cos(a), -math.sin(a), 0.])
        self.up = np.cross(self.right, self.fwd)
        self.d, self.cx, self.cy, self.F = d, cx, cy, F
        R = np.stack([F * self.right + cx * self.fwd, -F * self.up + cy * self.fwd, self.fwd])
        self.P = np.hstack([R, np.array([[cx * d], [cy * d], [d]])])

    def plane(self, z):
        """Ma trận (x, y, 1) trên mặt phẳng cao z -> ảnh."""
        return np.stack([self.P[:, 0], self.P[:, 1], self.P[:, 3] + z * self.P[:, 2]], 1)

    def at(self, p):
        """Điểm 3D (N, 3) -> toạ độ ảnh (N, 2) và độ sâu."""
        q = np.asarray(p, float) @ self.P[:, :3].T + self.P[:, 3]
        w = q[:, 2]
        return q[:, :2] / np.where(np.abs(w) < 1e-6, 1e-6, w)[:, None], w

    def world(self, sx, sy, depth, U):
        """Ngược lại: điểm ở (sx, sy) tính theo bề ngang khung quanh tâm, cách ống kính depth."""
        eye = -self.fwd * self.d
        return eye + self.fwd * depth + self.right * (sx * U / self.F * depth) - self.up * (sy * U / self.F * depth)


SPAN, PPU, TC = 9.0, 220, 40       # nửa bề rộng bản vẽ, điểm ảnh mỗi đơn vị, số nấc thời gian mỗi giây


def plan(rng):
    """Bản vẽ kỹ thuật tự sinh: (độ đậm 0-255, thời điểm nét chạy tới 0-255). Gốc ở giữa, 1 đơn vị là bán kính logo."""
    n = round(2 * SPAN * PPU)
    strokes = []                                                          # (lúc bắt đầu, điểm, dày, đậm)

    def when(p): return .85 + .11 * math.hypot(*p) + rng.random() * .55

    def add(pts, thick=.014, k=1.0, t=None, dash=0.0, run=.06):
        pts = [np.array(q, float) for q in pts]
        t = when(pts[0]) if t is None else t
        for p, q in zip(pts, pts[1:]):
            L = float(np.hypot(*(q - p)))
            m = max(1, math.ceil(L / (dash or .4)))
            for i in range(m):
                if not dash or i % 2 == 0:
                    strokes.append((t + L * i / m * run, p + (q - p) * i / m, p + (q - p) * (i + 1) / m, thick, k))
            t += L * run

    def rect(x, y, w, h, thick=.014, k=1.0, t=None, **kw): add([(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)], thick, k, t, **kw)

    def arc(x, y, r, a0, a1, thick=.012, k=1.0, t=None, dash=0.0):
        m = max(8, round(abs(a1 - a0) / 6))
        q = [(x + r * math.cos(math.radians(a0 + (a1 - a0) * i / m)), y + r * math.sin(math.radians(a0 + (a1 - a0) * i / m))) for i in range(m + 1)]
        if dash:
            t = when((x, y)) if t is None else t
            for i in range(0, m, 2): add(q[i:i + 2], thick, k, t + i * .01)
        else: add(q, thick, k, t)
    for v in np.arange(-SPAN, SPAN + .1, .5):                             # lưới giấy kẻ ô
        for p, q in (((v, -SPAN), (v, SPAN)), ((-SPAN, v), (SPAN, v))): add([p, q], .007, .16, 1.0 + rng.random())
    for side in (0, 1):                                                   # chùm đường trục song song chạy suốt
        c = -7.6
        while c < 7.8:
            for _ in range(rng.integers(1, 4)):
                a0, a1 = -rng.uniform(3, 9), rng.uniform(3, 9)
                p, q = ((c, a0), (c, a1)) if side else ((a0, c), (a1, c))
                add([p, q], rng.choice([.010, .014, .022]), rng.uniform(.5, 1), .62 + rng.random() ** 1.4 * .8, .16 if rng.random() < .14 else 0, .02)
                for e in (p, q):
                    if rng.random() < .5: arc(*e, .06, 0, 360, .05)
                c += rng.uniform(.10, .30)
            c += rng.uniform(.45, 1.2) if side else rng.uniform(.16, .60)
    for r, a0, a1, th, da in ((1.35, 0, 360, .010, 0), (1.95, 200, 330, .034, 0), (1.95, 20, 150, .012, 1), (2.6, 0, 360, .010, 1), (2.75, 150, 300, .012, 0), (3.9, 0, 360, .010, 0)):
        arc(0, 0, r, a0, a1, th, .9, 1.1 + rng.random() * .5, da)
    def room(x, y, w, h, t):
        """Đồ trong một phòng: cầu thang, bàn ghế, dải gạch chéo, cửa."""
        kind = rng.random()
        if kind < .22:
            for s in np.arange(.1, min(w, 1.3) - .05, .11): add([(x + s, y + h * .3), (x + s, y + h * .7)], .012, .9, t + s * .1)
        elif kind < .52:
            for s in np.arange(.2, w - .35, .46): rect(x + s, y + h * .35, .26, .24, .012, .9, t + .1)
            if min(w, h) > .8: rect(x + w * .3, y + h * .62, w * .36, h * .2, .012, .8, t + .1); add([(x + w * .3, y + h * .62), (x + w * .66, y + h * .82)], .010, .7, t + .1)
        elif kind < .64:
            hh = min(.22, h * .3)
            rect(x, y + h - hh, w, hh, .02, 1, t)
            for s in np.arange(0, w - hh, .06): add([(x + s, y + h - hh), (x + s + hh, y + h)], .018, 1, t + .1)
        elif kind < .82:
            arc(x + .08, y, .42, 0, 90, .010, .9, t + .1); add([(x + .08, y), (x + .08, y + .42)], .018, 1, t + .1)

    def split(x, y, w, h, n):
        """Chia đôi khu nhà thành các phòng chung tường, tường chừa ô cửa."""
        if n == 0 or max(w, h) < 1.1: room(x, y, w, h, when((x, y))); return
        k, th = rng.uniform(.34, .66), rng.choice([.022, .034, .055])
        gap = rng.uniform(.1, .6)
        if w > h:
            add([(x + w * k, y), (x + w * k, y + h * gap)], th); add([(x + w * k, y + h * gap + .3), (x + w * k, y + h)], th)
            split(x, y, w * k, h, n - 1); split(x + w * k, y, w * (1 - k), h, n - 1)
        else:
            add([(x, y + h * k), (x + w * gap, y + h * k)], th); add([(x + w * gap + .3, y + h * k), (x + w, y + h * k)], th)
            split(x, y, w, h * k, n - 1); split(x, y + h * k, w, h * (1 - k), n - 1)
    for x, y, w, h in ((1.9, -5.4, 3.4, 5.0), (-5.6, -4.6, 3.5, 2.5), (-2.0, -6.4, 3.3, 2.7), (-6.6, .3, 4.3, 3.0), (2.3, 1.2, 4.2, 2.7), (-2.4, 3.2, 3.9, 2.6),
                       (5.8, -6.6, 2.6, 6.2), (-8.4, -3.9, 2.2, 3.6), (-6.4, 4.4, 3.2, 3.4), (2.6, 4.7, 4.8, 3.2), (-6.2, -8.4, 3.6, 2.9), (1.9, -8.5, 3.3, 2.5)):
        rect(x, y, w, h, rng.choice([.045, .06]), 1)
        split(x, y, w, h, 3)
        for yy in (y - .24, y - .38):                                     # đường kích thước có vạch chặn
            add([(x, yy), (x + w, yy)], .010, .9)
            for e in np.linspace(x, x + w, rng.integers(2, 6)): add([(e - .05, yy - .05), (e + .05, yy + .05)], .016, 1)
    for _ in range(46):
        x, y = rng.uniform(-8, 8, 2)
        if math.hypot(x, y) < 1.5: continue
        if rng.random() < .55: arc(x, y, .045, 0, 360, .09)
        else: rect(x - .13, y - .13, .26, .26, .045); arc(x, y, .06, 0, 360, .03)
    ink, tm = np.zeros((n, n), np.uint8), np.full((n, n), 255, np.uint8)
    S = lambda p: (round((p[0] + SPAN) * PPU * 16), round((SPAN - p[1]) * PPU * 16))
    for t, p, q, th, k in sorted(strokes, key=lambda s: -s[0]):           # nét sớm đè nét muộn trong bản đồ thời gian
        px = max(1, round(th * PPU))
        cv2.line(tm, S(p), S(q), int(min(250, t * TC)), px + 3, cv2.LINE_8, 4)
    for t, p, q, th, k in sorted(strokes, key=lambda s: s[4]): cv2.line(ink, S(p), S(q), int(255 * k), max(1, round(th * PPU)), cv2.LINE_AA, 4)
    f = ImageFont.truetype(HIGH if Path(HIGH).is_file() else SANS, round(.20 * PPU))
    for i in range(70):                                                   # số đo, ghi chú
        s = rng.choice([f"{rng.integers(9, 96) * 100}", f"{rng.integers(2, 9)}.{rng.integers(10, 99)} m", f"R{rng.integers(12, 90)}", "1:50", "A-A", "±0.00", f"P.{rng.integers(1, 12)}"])
        im = Image.new("L", (round(f.getlength(s)) + 8, round(.26 * PPU)))
        ImageDraw.Draw(im).text((4, im.height / 2), s, 235, f, anchor="lm")
        g = np.asarray(im)
        if rng.random() < .35: g = np.rot90(g)
        x, y = rng.uniform(-8, 8, 2)
        if math.hypot(x, y) < 1.7: continue
        a, b = round((x + SPAN) * PPU), round((SPAN - y) * PPU)
        v = ink[b:b + g.shape[0], a:a + g.shape[1]]
        g = g[:v.shape[0], :v.shape[1]]
        np.maximum(v, g, out=v)
        z = tm[b:b + g.shape[0], a:a + g.shape[1]]
        z[g > 40] = int(when((x, y)) * TC + 8)
    return ink, tm


def scribble(face, rng, n=512, ring=True):
    """Nét phác tay theo đường viền logo và viền tròn: (độ đậm, thời điểm)."""
    g = cv2.resize(face, (n, n), interpolation=cv2.INTER_AREA)
    lum = cv2.GaussianBlur(cv2.cvtColor(g[..., :3], cv2.COLOR_RGB2GRAY), (0, 0), 1.6)
    ink, tm = np.zeros((n, n), np.uint8), np.full((n, n), 255, np.uint8)
    lo, hi = np.percentile(lum[g[..., 3] > 200], (4, 96))
    lines = []
    for th in ((lo + hi) / 2, lo + (hi - lo) * .25):
        cs, _ = cv2.findContours((lum > th).astype(np.uint8), cv2.RETR_LIST, cv2.CHAIN_APPROX_TC89_L1)
        lines += [cv2.approxPolyDP(c, 3.5, True)[:, 0].astype(float) for c in cs if cv2.arcLength(c, True) > n * .10]
    ang = np.linspace(0, 2 * math.pi, 40)
    loop = np.stack([n / 2 + (n / 2 - 5) * np.cos(ang), n / 2 + (n / 2 - 5) * np.sin(ang)], 1)
    lines = sorted(lines, key=lambda c: -cv2.arcLength(c.astype(np.float32), True))[:20] + ([loop] if ring else [])
    for c in lines:
        for k in range(4):                                                # tô đi tô lại vài lần, lệch tay
            q = c + rng.normal(0, 5, (len(c), 2)) + rng.normal(0, 5, 2)
            if len(q) > 3 and k: q = q[rng.integers(0, 2):]
            q = np.vstack([q, q[:1]])
            t0 = rng.uniform(.42, 1.15)
            for i, (p, r) in enumerate(zip(q, q[1:])):
                if rng.random() < .08: continue
                e, p = (r - p) * rng.uniform(1, 1.10) + p, (p - r) * rng.uniform(1, 1.10) + r
                a, b = tuple(int(v * 16) for v in p), tuple(int(v * 16) for v in e)
                cv2.line(tm, a, b, int((t0 + .5 * i / len(q)) * TC), 5, cv2.LINE_8, 4)
                cv2.line(ink, a, b, int(rng.uniform(150, 255)), int(rng.integers(1, 6)), cv2.LINE_AA, 4)
    return ink, tm


def blueprint(a, W, H):
    """Máy quay lướt trên bản vẽ kỹ thuật, nét phác chồng lớp dựng thành khối logo rồi nhìn thẳng từ trên xuống, bản vẽ tan vào nền trắng"""
    DUR = 8.6
    land = W >= H
    U = (W if land else 1.9 * W) * a.scale
    U = min(U, 1.9 * H * a.scale)
    rng = np.random.default_rng(a.seed)
    ink, tm = plan(rng)
    levels = [(ink, tm), None, None]
    for i in (1, 2): levels[i] = tuple(cv2.resize(m, None, fx=.5, fy=.5, interpolation=c) for m, c in zip(levels[i - 1], (cv2.INTER_AREA, cv2.INTER_NEAREST)))
    face = coin(a, 700)
    sk, skt = scribble(face, rng)
    stack = [scribble(face, rng, ring=False)[0] for _ in range(3)]
    path = spline([(0, (135, 9, 4.2, .50, -.10)), (.5, (128, 11, 4.2, .50, .02)), (.86, (121, 15, 4.3, .47, .20)), (1.11, (114, 18, 4.5, .51, .28)), (1.5, (99, 20, 5.4, .53, .38)),
                   (1.86, (90, 21, 6.3, .50, .44)), (2.24, (88, 20, 7.0, .49, .50)), (2.65, (85, 19, 7.4, .49, .53)), (3.1, (70, 18, 7.2, .49, .55)), (3.5, (56, 17.5, 6.9, .515, .565)),
                   (4.0, (42, 18, 6.6, .50, .585)), (4.5, (34, 20, 6.6, .48, .59)), (5.2, (23, 29, 7.2, .488, .59)), (6.1, (7, 52, 7.8, .50, .51)), (6.55, (2, 72, 7.9, .50, .46)),
                   (6.95, (0, 87, 7.9, .50, .44)), (7.4, (0, 90, 8.4, .50, .44)), (8.6, (0, 90, 9.0, .50, .445))])

    def cam(t):
        az, pi, d, cx, cy = path(t)
        return Cam(az, pi, d, cx * W, (cy if land else mix(.5, cy, .55) - .03) * H, .86 * U)
    # --- mặt bằng
    yy, xx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32) * 4 + 1.5
    lump = cv2.resize(rng.random((7, 12) if land else (12, 7)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    done = {}

    def shown(i, t):
        """Phần nét đã chạy tới lúc t, ở bậc thu nhỏ i."""
        if t > 3.6:
            if i not in done: done[i] = levels[i][0]
            return done[i]
        lut = np.clip((t * TC - np.arange(256, dtype=np.float32)) * 85, 0, 255).astype(np.uint8)
        return cv2.multiply(levels[i][0], cv2.LUT(levels[i][1], lut), scale=1 / 255)

    def floor(t):
        c = cam(t)
        k = lin(t, [(.4, .62), (1.6, .70), (2.4, .92), (4.6, .86), (5.6, .64), (6.16, .42), (6.5, .28), (6.9, .15), (7.3, .06), (7.8, 0)])
        lum = None
        if k > 0:
            G = c.plane(0)
            I = np.linalg.inv(G)
            depth = I[2, 0] * xx + I[2, 1] * yy + I[2, 2]
            depth = np.where(depth > 1e-5, 1 / np.maximum(depth, 1e-5), 1e6)            # độ sâu của mặt đất, tính ở cỡ 1/4
            lod = np.clip(np.log2(np.maximum(depth * PPU / U, 1e-3)) + .15, 0, 2)
            fog = (1 - smooth(c.d * 1.15, c.d * 2.6, depth)) * k * .93 / 255              # xa thì chìm vào giấy
            for i in range(3):
                w = np.clip(1 - np.abs(lod - i), 0, 1) * fog
                if w.max() < 1e-6: continue
                s = PPU / 2 ** i
                tex = np.array([[1 / s, 0, -SPAN], [0, -1 / s, SPAN], [0, 0, 1]])
                m = cv2.warpPerspective(shown(i, t), G @ tex, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)
                m = cv2.multiply(m, cv2.resize(w.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR), dtype=cv2.CV_32F)
                lum = m if lum is None else cv2.add(lum, m)
        lum = np.full((H, W), 255, np.uint8) if lum is None else cv2.convertScaleAbs(np.maximum(1 - lum, 0), alpha=255)
        g = lin(t, [(.2, 0), (.7, .6), (1.7, 1), (2.2, .7), (2.7, 0)])
        out = cv2.merge([cv2.multiply(lum, cv2.convertScaleAbs(255 - (lump * 16 + 4) * g * v), scale=1 / 255) if g > 0 else lum for v in (1.15, 1.0, .72)] + [np.full((H, W), 255, np.uint8)])
        return posts(out, t, c)
    # --- cột mũi tên, vệt lướt sát ống kính
    poles = [(-2.7, .5, 1.7, 0), (-1.55, 1.7, 1.5, 0), (-3.3, -1.6, 1.6, 0), (2.9, 1.9, 1.7, 1), (3.2, 1.75, 1.1, 1), (1.3, 3.0, 1.9, 2), (-1.9, -2.2, 1.3, 2), (-4.4, 2.2, 1.6, 0), (4.6, -.4, 1.4, 1), (0, 0, 1.55, 1)]
    near = []
    for t0, t1, dep, p, q, th in ((1.52, 1.72, .8, (-.75, -.62), (.95, -.02), .022), (1.66, 1.80, .9, (-.27, -.02), (-.24, .75), .014), (1.79, 1.93, .8, (-.16, -.7), (-.36, .7), .022),
                                  (2.42, 2.60, 2.2, (.14, -.03), (.9, -.02), .032), (2.55, 2.74, 2.0, (.08, .10), (.75, .13), .030), (2.56, 2.72, 1.9, (.13, -.30), (.62, .24), .040), (2.66, 2.90, 2.2, (-.08, .28), (.01, .10), .034)):
        k = cam(t0)
        near.append((t0, t1, k.world(*p, dep, U), k.world(*q, dep, U), th))
    k = cam(2.7)
    dot, tip = k.world(.09, .10, 5.0, U), [k.world(*q, 4.2, U) for q in ((-.27, .09), (-.12, .115), (-.24, .16))]
    gray = lambda v: (int(v), int(v), int(v), 255)

    def posts(img, t, c):
        up = seg(t, 2.15, 2.85)
        k = lin(t, [(5.4, .92), (6.2, 0)])
        if up > 0 and k > 0:
            lay = img.copy()
            for i, (x, y, h, kind) in enumerate(poles):
                if i == 9 and t < 3.3: continue                           # trục đứng giữa logo hiện sau
                g = e_io(clamp(up * 1.8 - i * .08))
                if g <= 0: continue
                p, w = c.at([(x, y, 0), (x, y, h * g), (x - .09, y, h * g), (x + .09, y, h * g), (x - .06, y, h * g - .22), (x + .06, y, h * g - .22), (x - .06, y, .22), (x + .06, y, .22)])
                if w.min() < .3: continue
                T = max(1, round(.019 * U / w[0]))
                P = [tuple(int(v * 8) for v in q) for q in p]
                if kind == 2:
                    for s in np.arange(0, 1, .08):
                        e = p[0] + (p[1] - p[0]) * s, p[0] + (p[1] - p[0]) * (s + .045)
                        cv2.line(lay, *(tuple(int(v * 8) for v in z) for z in e), gray(40), max(1, T - 1), cv2.LINE_AA, 3)
                    continue
                cv2.line(lay, P[0], P[1], gray(52), T, cv2.LINE_AA, 3)
                if kind == 1:
                    for tri in ((P[1], P[4], P[5]), (P[0], P[6], P[7])): cv2.fillPoly(lay, [np.array(tri, np.int32)], gray(20), cv2.LINE_AA, 3)
                else: cv2.line(lay, P[2], P[3], gray(52), T, cv2.LINE_AA, 3)
            img = lay if k >= .92 else cv2.addWeighted(lay, k / .92, img, 1 - k / .92, 0)
        if 1.55 < t < 3.1:
            fly = np.zeros((H // 2, W // 2), np.uint8)
            for t0, t1, p, q, th in near:
                if not t0 < t < t1: continue
                m = np.array([p + (q - p) * s for s in np.linspace(0, 1, 24)])
                xy, w = c.at(m)
                for (z0, z1), (w0, w1) in zip(zip(xy, xy[1:]), zip(w, w[1:])):
                    if min(w0, w1) < .25: continue
                    if np.abs(z0).max() > 20000 or np.abs(z1).max() > 20000: continue
                    cv2.line(fly, tuple(int(v * 4) for v in z0), tuple(int(v * 4) for v in z1), 215, max(1, round(th * U / (w0 + w1))), cv2.LINE_AA, 3)
            if t > 2.68:
                ang = np.linspace(0, 2 * math.pi, 40)
                xy, w = c.at(np.stack([dot[0] + .30 * np.cos(ang), dot[1] + .30 * np.sin(ang), np.full(40, dot[2])], 1))
                if w.min() > .3: cv2.fillPoly(fly, [(xy * 4).astype(np.int32)], 235, cv2.LINE_AA, 3)
                xy, w = c.at(np.array(tip))
                if w.min() > .3 and t < 2.9: cv2.fillPoly(fly, [(xy * 4).astype(np.int32)], 235, cv2.LINE_AA, 3)
            fade_ = lin(t, [(3.0, 1), (3.1, 0)])
            fly = cv2.GaussianBlur(fly, (0, 0), max(.6, U * lin(t, [(1.6, .0045), (1.95, .0022), (2.3, .0008), (2.55, .0022), (2.8, .0009)]) / 2))
            fly = cv2.resize(fly, (W, H), interpolation=cv2.INTER_LINEAR)
            img[..., :3] = (img[..., :3] * (1 - fly[..., None].astype(np.float32) / 255 * .88 * fade_)).astype(np.uint8)
        return img
    # --- khối logo
    N, n = 36, 420
    top = cv2.resize(face, (n, n), interpolation=cv2.INTER_AREA)
    slab = np.zeros((n, n, 4), np.uint8)
    core = (np.array(rgb(a.accent), np.float32) * .30).astype(np.uint8)
    slab[..., :3], slab[..., 3] = core, 255
    slab = (slab.astype(np.float32) * (top[..., 3:] / 255.)).astype(np.uint8)
    ys, xs = np.mgrid[0:n, 0:n].astype(np.float32) / (n / 2) - 1

    def shards(rng, m):
        """Trường số 0-1 gồm các mảnh chữ nhật chồng nhau: mảnh số nhỏ hiện trước."""
        f = np.zeros((n, n), np.float32)
        for _ in range(m):
            w, h = rng.integers(40, 150), rng.integers(30, 100)
            x, y = rng.integers(-60, n), rng.integers(-60, n)
            f[max(0, y):max(0, y + h), max(0, x):max(0, x + w)] = rng.random()
        return f
    common_ = shards(rng, 160)
    low = [shards(rng, 140) for _ in range(3)]
    fields = [np.clip(.62 * common_ + .38 * low[k * 3 // N] + (.10 if .3 < k / N < .7 else 0), 0, 1.1) for k in range(N)]
    q = np.quantile(np.stack(fields)[:, ::6, ::6], np.linspace(0, 1, 65))
    fields = [np.interp(f, q + np.arange(65) * 1e-7, np.linspace(0, .999, 65)).astype(np.float32) for f in fields]      # số trong mảnh = tỉ lệ khối đã hiện
    lines = [banner(a, x, 150) for x in rows(a.text.upper())]
    letters, long_ = [], max(len(x) for x in rows(a.text))
    unit = min(min(2.15 + .10 * max(0, long_ - 10), 3.6) / max(1.0, *(c[-1][1] - c[0][0] for _, c, _ in lines)), .40 / 150)      # đơn vị mỗi điểm ảnh chữ
    for i, (lay, cuts, mid_) in enumerate(lines):
        for x0, x1, ch in cuts:
            if ch != " ": letters.append((lay[:, max(0, round(x0)):round(x1)], (x0 - (cuts[0][0] + cuts[-1][1]) / 2) * unit, -i * 200 * unit, rng.random()))
    ny = -1.42 - (mid_ + 8) * unit * .55

    def warp(img, c, z, x0, y0, s, tex):
        """Dán ảnh tex phẳng ở độ cao z: góc trên trái (x0, y0), s đơn vị mỗi điểm ảnh; chỉ tính trong khung bao."""
        h, w = tex.shape[:2]
        G = c.plane(z) @ np.array([[s, 0, x0], [0, -s, y0], [0, 0, 1]])
        q = np.array([[0, 0, 1], [w, 0, 1], [w, h, 1], [0, h, 1]], float) @ G.T
        if q[:, 2].min() < .2: return
        q = q[:, :2] / q[:, 2:]
        bx, by = max(0, int(q[:, 0].min()) - 1), max(0, int(q[:, 1].min()) - 1)
        ex, ey = min(W, int(q[:, 0].max()) + 2), min(H, int(q[:, 1].max()) + 2)
        if ex <= bx or ey <= by: return
        g = cv2.warpPerspective(tex, np.array([[1, 0, -bx], [0, 1, -by], [0, 0, 1]], float) @ G, (ex - bx, ey - by), flags=cv2.INTER_AREA if s * U / c.d < .5 else cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
        img[by:ey, bx:ex] = over(img[by:ey, bx:ex].copy(), g)

    def black(m, k=1.0):
        out = np.zeros((*m.shape, 4), np.uint8)
        out[..., 3] = cv2.convertScaleAbs(m, alpha=k)
        return out
    haze = cv2.GaussianBlur(np.pad(top[..., 3], 90), (0, 0), 26)
    shade = np.dstack([cv2.multiply(haze, v, scale=1 / 255 * .5) for v in (105., 130., 175.)] + [cv2.convertScaleAbs(haze, alpha=.5)])
    solid_ = {}

    def block(t):
        img, c = blank(W, H), cam(t)
        thick = lin(t, [(5.4, .80), (6.2, .62), (7.3, .10), (8.6, .07)])
        u = 2 / n
        if t > 4.6:
            k = seg(t, 4.6, 6.4)
            warp(img, c, 0, -(n / 2 + 90) * u + .02, (n / 2 + 90) * u - .10, u, (shade * k).astype(np.uint8))
        s = 2 / sk.shape[0]
        fade_ = lin(t, [(3.3, 1), (4.1, 0)])
        if t > .4 and fade_ > 0:                                          # nét phác, chồng dần thành nhiều lớp
            dark = lin(t, [(.5, .80), (1.6, .75), (2.4, .95)])
            high = lin(t, [(1.4, 1.2), (2.9, 1.2), (3.9, .8)])
            for i in range(9):
                at = 0 if i == 0 else 1.42 + .10 * i
                if t < at: break
                k = clamp((t - at) / .16) * fade_ * dark
                m = stack[i % 3] if i else sk
                if t < 1.8 and not i:
                    lut = np.clip((t * TC - np.arange(256, dtype=np.float32)) * 85, 0, 255).astype(np.uint8)
                    m = cv2.multiply(sk, cv2.LUT(skt, lut), scale=1 / 255)
                warp(img, c, i / 8 * high * clamp((t - at) / .2 + (i == 0)), -(1.3 if i else 1), 1.3 if i else 1, s * (1.3 if i else 1), black(m, k))
        ring = lin(t, [(3.25, 0), (3.8, .85), (5.0, .85), (5.5, 0)])
        if ring > 0:                                                      # khung dây hình trụ
            ang = np.linspace(0, 2 * math.pi, 73)
            wire = np.zeros((H, W), np.uint8)
            for z in np.linspace(0, thick, 15):
                xy, _ = c.at(np.stack([np.cos(ang), np.sin(ang), np.full(73, z)], 1))
                cv2.polylines(wire, [(xy * 8).astype(np.int32)], True, 200, max(1, round(U * .0006)), cv2.LINE_AA, 3)
            img = over(img, black(wire, ring))
        th = lin(t, [(3.6, 0), (4.0, .07), (4.18, .14), (4.54, .33), (4.9, .54), (5.26, .70), (5.62, .79), (6.16, .89), (6.55, .96), (6.8, 1.02)])
        if th > 0:
            for k in range(N):
                full = th >= 1
                key = (k > N * .68, full)
                if full and key in solid_: g = solid_[key]
                else:
                    g = top if key[0] else slab
                    if not full: g = cv2.bitwise_and(g, g, mask=(fields[k] < th).astype(np.uint8))
                    else: solid_[key] = g
                warp(img, c, thick * (k + .5) / N, -1, 1, u, g)
        if t > 4.9:                                                       # tên: từng chữ dựng đứng thành chồng rồi xẹp xuống
            col = np.array(rgb(a.color), np.float32)
            tall = lin(t, [(4.9, .42), (6.2, .36), (7.2, 0)])
            for g, x, y, r in letters:
                k = clamp((t - 4.95 - r * .85) / .22)
                if k <= 0: continue
                al = g.astype(np.float32) / 255 * k
                tex = (np.dstack([al[..., None] * col, al * 255])).astype(np.uint8)
                m = 7 if tall > .01 else 1
                for i in range(m): warp(img, c, tall * i / 6, x, y + ny + mid_ * unit, unit, tex)
        return img
    return DUR, floor, block


# ------------------------------------------------------------------ moon
def moon(a, W, H):
    """Vòng sáng quét quanh chụp tròn trong bóng tối, xoay lại thành vầng trăng rồi hiện logo, quầng sáng thở và tia sáng lướt qua mặt logo"""
    DUR = 7.4
    land = W >= H
    U = min(W if land else 1.75 * W, 1.9 * H) * a.scale
    wide = 1.0 if land else .74                                            # khung dọc: vòng lúc đầu thu lại cho lọt khung
    Q = 2                                                                 # dựng phần sáng ở nửa cỡ
    w, h = W // Q, H // Q
    geo = spline([(0, (.50, .53, .33, .55, -52)), (.24, (.50, .53, .33, .55, -48)), (.8, (.49, .55, .32, .60, -24)), (1.08, (.47, .53, .31, .60, 0)), (1.36, (.47, .52, .315, .57, 18)),
                  (1.64, (.49, .50, .335, .52, 32)), (2.06, (.495, .51, .35, .50, 40)), (2.48, (.495, .51, .335, .51, 43)), (2.76, (.485, .505, .30, .64, 47)), (2.9, (.49, .525, .275, .80, 50)),
                  (3.04, (.49, .52, .235, .95, 53)), (3.18, (.50, .50, .178, 1, 56)), (3.34, (.50, .50, .145, 1, 58))])
    arc = spline([(0, (156, 156)), (.18, (157, 159)), (.38, (152, 170)), (.52, (149, 184)), (.8, (151, 234)), (.94, (152, 256)), (1.08, (156, 282)), (1.36, (188, 338)), (1.64, (205, 376)),
                  (1.92, (212, 388)), (2.2, (222, 412)), (2.48, (228, 422)), (2.76, (240, 450)), (2.9, (250, 492)), (3.04, (264, 502)), (3.2, (268, 520))])
    size = spline([(3.0, (.165,)), (3.34, (.1425,)), (3.66, (.136,)), (4.1, (.131,)), (4.4, (.1215,)), (4.86, (.115,)), (5.6, (.1065,)), (6.4, (.0965,)), (7.4, (.092,))])
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    rng = np.random.default_rng(a.seed)
    grain = rng.normal(0, .8, (h, w)).astype(np.float32)
    face = coin(a, 720)
    fnt = ImageFont.truetype(a.font, max(12, round(.08 * U)))
    names, pitch = rows(a.text.upper()), round(fnt.size * 1.28)
    tw0 = round(max(fnt.getlength(x) for x in names)) + 20
    im = Image.new("L", (tw0, pitch * len(names)))
    for i, x in enumerate(names): ImageDraw.Draw(im).text((tw0 / 2, pitch * i + fnt.size * 1.06), x, 255, fnt, anchor="ms")
    title, asp = np.asarray(im), tw0 / fnt.size

    def ringlight(t):
        """Độ sáng (h, w) 0-255 của vòng đèn, gân trong lòng chụp và tấm phản quang."""
        cx, cy, A, r, ph = geo(t)
        A *= mix(wide, 1, seg(t, 2.5, 3.15)) * U / Q
        cx, cy, f = cx * w, (cy * h if land else .47 * h + (cy - .5) * U / Q * .5625), math.radians(ph)
        e1, e2 = np.array([math.cos(f), math.sin(f)]), np.array([-math.sin(f), math.cos(f)])       # trục dài, trục ngắn
        tilt = math.sqrt(max(0, 1 - r * r))
        a0, a1 = (math.radians(v) for v in arc(t))

        def flat(v):
            """Góc nhìn thấy trên ảnh -> góc trên vòng tròn chưa nghiêng."""
            q = v - f
            k = round(q / math.pi)
            return math.atan2(math.sin(q - k * math.pi) / r, math.cos(q - k * math.pi)) + k * math.pi
        t0, t1 = flat(a0), flat(a1)

        def ring(th, s):
            """Điểm trên thành chụp: s = 0 miệng ngoài, càng lớn càng sâu vào trong."""
            k = A * (1 - .07 * min(s, 1) - .08 * max(0, s - 1) / 5)
            back = A * tilt * (.115 * min(s, 1) + .50 * max(0, s - 1) / 5)
            return np.array([cx, cy]) + k * np.cos(th)[:, None] * e1 + k * r * np.sin(th)[:, None] * e2 + back * e2
        lamp, wall = np.zeros((h, w), np.uint8), np.zeros((h, w), np.float32)
        m = 180
        th = np.linspace(t0, t1, m + 1)
        o, i_ = ring(th, 0), ring(th, 1)
        e = 22 if t1 - t0 > .6 else 0
        cv2.fillPoly(lamp, [(np.vstack([o[e:m + 1 - e], i_[e:m + 1 - e][::-1]]) * 8).astype(np.int32)], 255, cv2.LINE_AA, 3)
        if e:                                                             # hai đầu vệt sáng nhạt dần
            for j in range(22):
                for g in ((j, j + 1), (m - j - 1, m - j)):
                    q = np.vstack([o[list(g)], i_[list(g)][::-1]])
                    cv2.fillPoly(lamp, [(q * 8).astype(np.int32)], int(255 * (j / 22) ** .9), cv2.LINE_8, 3)
            lamp = cv2.GaussianBlur(lamp, (0, 0), max(.5, .0012 * U / Q))
        inner = np.zeros((h, w), np.uint8)
        full = np.linspace(0, 2 * math.pi, 121)
        cv2.fillPoly(inner, [(ring(full, 1) * 8).astype(np.int32)], 255, cv2.LINE_AA, 3)
        L = lamp.astype(np.float32)
        small = cv2.resize(lamp, (max(8, w // 4), max(8, h // 4)), interpolation=cv2.INTER_AREA)
        big = lambda sig: cv2.resize(cv2.GaussianBlur(small.astype(np.float32), (0, 0), sig * U / Q / 4), (w, h), interpolation=cv2.INTER_LINEAR)
        g1, g2, g3, g4 = cv2.GaussianBlur(L, (0, 0), .008 * U / Q), big(.035), big(.085), big(.17)
        spill = np.zeros((max(8, h // 4), max(8, w // 4)), np.uint8)       # hai đầu vòng hắt vệt sáng ra ngoài
        for v, sign, k in ((t0, -1, 1), (t1, 1, seg(t, .9, 1.4))):
            p, q = ring(np.array([v, v + sign * .02]), 0)
            d = (q - p) / (np.hypot(*(q - p)) + 1e-6) * .45 + (p - [cx, cy]) / (np.hypot(*(p - [cx, cy])) + 1e-6) * .9
            nrm = np.array([-d[1], d[0]])
            for j in range(8, 0, -1):                                     # càng xa càng nhạt
                e = p + d * .11 * j * A
                cv2.fillPoly(spill, [(np.array([p - nrm * .05 * A, p + nrm * .05 * A, e + nrm * (.05 + .035 * j) * A, e - nrm * (.05 + .035 * j) * A]) * 2).astype(np.int32)], int(230 * k * (1 - j / 9) ** 1.3), cv2.LINE_AA, 3)
        spill = cv2.resize(cv2.GaussianBlur(spill.astype(np.float32), (0, 0), .020 * U / Q / 4), (w, h), interpolation=cv2.INTER_LINEAR)
        out_ = L + g1 * .45 + g2 * .55 + g3 * 1.35 + g4 * 1.5 + spill * .45 * seg(t, .1, .3)
        far = cv2.distanceTransform(255 - (lamp > 60).astype(np.uint8) * 255, cv2.DIST_L2, cv2.DIST_MASK_PRECISE) / A      # cách vòng đèn bao xa thì tối dần
        soft = cv2.blur(np.clip(.95 * np.exp(-(far / lin(t, [(.5, .20), (1.1, .32), (1.6, .42), (2.4, .46), (2.76, .60), (3.0, .60)])) ** 2) + g3 / 255 * .5, 0, 1), (max(3, round(.02 * U / Q)),) * 2)
        rib = lin(t, [(1.25, 0), (1.7, 1), (2.75, .8), (3.0, .35)])
        lines = np.zeros((h, w), np.uint8)
        if rib > 0:
            for s in np.linspace(1.15, 6, 17):
                cv2.polylines(lines, [(ring(full, s) * 8).astype(np.int32)], True, int(255 * (1 - .05 * s)), max(1, round(U / Q * .0016)), cv2.LINE_AA, 3)
        hole = np.zeros((h, w), np.uint8)
        cv2.fillPoly(hole, [(ring(full, 2.2) * 8).astype(np.int32)], 255, cv2.LINE_AA, 3)
        hole = hole.astype(np.float32) / 255
        wall = soft * (165 - 35 * rib + 100 * rib * lines.astype(np.float32) / 255) 
        pl = lin(t, [(1.5, 0), (1.72, .5), (1.9, .85), (2.08, .80), (2.2, .25), (2.34, 0), (2.6, 0), (2.78, .55), (2.95, .75), (3.1, .8)])
        if pl > 0:                                                        # tấm phản quang trượt qua
            reach = np.maximum(hole, lin(t, [(2.5, .35), (2.8, 1)]) * (inner / 255.))
            v_ = (yy - cy) / A
            along = (xx - cx) / A - (.42 * v_ if t < 2.4 else .10 * v_ - .25 * v_ * v_)
            edge = lin(t, [(1.5, -1.1), (1.78, -.35), (1.92, .35), (2.05, 1.2), (2.5, -1.2), (2.76, -.75), (2.9, -.30), (3.04, .12), (3.2, .5)])
            sheet = smooth(.09, -.02, along - edge) * (.66 + .30 * smooth(edge - 1.4, edge, along)) + .16 * smooth(.5, -.1, along - edge)
            wall = wall * (1 - .6 * pl * reach) + sheet * (150 + 75 * soft) * pl * reach
        k = inner.astype(np.float32) / 255 * (1 - L / 255)
        return out_ * (1 - k) + (wall + g1 * .35) * k

    steady = getattr(a, "steady", False)
    beat = [(3.3, 0), (3.72, 0), (3.80, .60), (3.9, .25), (4.0, .05), (4.12, .1), (4.22, .8), (4.33, .4), (4.40, .05), (4.5, .5), (4.68, .8), (4.82, .25), (4.94, .5), (5.05, .9), (5.18, 1), (5.29, .05), (5.42, .25),
            (5.55, 1), (5.78, 1), (5.9, .2), (6.05, .15), (6.18, 1), (6.27, .9), (6.36, .05), (6.48, 1), (6.68, 1), (6.80, .25), (7.0, .55), (7.4, .6)]
    calm = [(3.6, 0), (4.4, .75), (5.4, .55), (6.4, .8), (7.4, .65)]
    rim = [(3.2, .8), (3.6, .5), (4.05, .3), (4.4, .1), (4.62, .3), (4.78, .95), (4.95, .8), (5.15, .3), (5.32, .2), (5.45, .9), (5.65, .6), (5.8, .1), (6.2, .2), (6.5, .4), (7.4, .35)]

    def disc(t):
        """Logo tròn, viền sáng, quầng, tia lướt, tên."""
        R = float(size(t)[0]) * U
        cx, cy = W / 2, H * .5 - (0 if land else .03 * H)
        k = seg(t, 3.06, 3.24)
        glow_ = lin(t, calm if steady else beat)
        lum = np.zeros((h, w), np.float32)
        ro = np.hypot(xx - cx / Q, yy - cy / Q) / (R / Q)
        if glow_ > 0: lum = 92 * glow_ * smooth(1.05, 1.32, ro) * np.exp(-np.maximum(ro - 1.25, 0) ** 1.2 * 1.15)
        edge = lin(t, rim) * k
        lum += 235 * edge * np.exp(-((ro - 1.015) / (.018 + .012 * edge)) ** 2) + 60 * edge * np.exp(-np.abs(ro - 1.02) / .07)
        lum = cv2.resize(np.clip(lum + grain * (lum > 1), 0, 255), (W, H), interpolation=cv2.INTER_LINEAR)
        out = np.repeat(lum[..., None], 4, 2).astype(np.uint8)
        n = round(2 * R)
        f = cv2.resize(face, (n, n), interpolation=cv2.INTER_AREA).astype(np.float32)
        al = f[..., 3:] / 255
        yv, xv = np.mgrid[0:n, 0:n].astype(np.float32) / R - 1
        q = -xv * math.sin(math.radians(28)) + yv * math.cos(math.radians(28))                  # trục lướt của tia: từ trên phải xuống dưới trái
        for t0, t1 in ((4.18, 5.55), (5.66, 6.62), (6.7, 8.4)):
            if not t0 < t < t1: continue
            p = mix(-1.15, 1.25, (t - t0) / (t1 - t0))
            amp = math.sin(math.pi * clamp((t - t0) / (t1 - t0))) ** .5 * np.clip(1.05 - .35 * xv * xv, 0, 1)
            wash = np.exp(-((q - p) / .42) ** 2) * .42 * amp
            f[..., :3] = f[..., :3] * (1 - wash[..., None]) + np.array([215, 40, 190], np.float32) * wash[..., None]
            beam = (np.exp(-((q - p) / .06) ** 2) + .7 * np.exp(-((q - p + .17) / .03) ** 2) + .35 * np.exp(-((q - p - .10) / .10) ** 2)) * amp
            beam = np.clip(beam, 0, 1)[..., None] * .92
            f[..., :3] = f[..., :3] * (1 - beam) + np.array([196, 222, 255], np.float32) * beam
        veil = lin(t, [(3.2, .42), (3.66, .30), (3.85, 0)])
        f[..., :3] = f[..., :3] * (1 - veil) + np.array([225, 222, 222], np.float32) * veil
        if 3.72 < t < 4.2:                                                # vệt nhiễu dọc lúc màu vừa lên
            col = np.random.default_rng(int(t * 30)).random(n) > .90
            f[..., :3] += (col[None] * smooth(.2, 1, np.abs(yv)) * 60 * (1 - abs(t - 3.95) / .25))[..., None]
        f[..., :3] *= 1 - .22 * smooth(.80, 1.0, np.hypot(xv, yv))[..., None]
        f = np.concatenate([np.clip(f[..., :3], 0, 255) * al, f[..., 3:]], 2) * k
        x, y = round(cx - R), round(cy - R)
        out[y:y + n, x:x + n] = over(out[y:y + n, x:x + n].copy(), f.clip(0, 255).astype(np.uint8))
        if t > 3.74:
            full = seg(t, 4.5, 5.6)
            seen = 1.0 if steady else mix(float(np.random.default_rng(int(t * 15) + 7).random() > .22), 1, full)
            tw = min(1.95 * R * min(1, asp / 4.2) * max(1, asp / 8), 3.4 * R, .88 * W)            # tên ngắn không to quá, tên dài rộng hơn mặt logo
            g = cv2.resize(title, (max(2, round(tw)), max(2, round(title.shape[0] * tw / title.shape[1]))), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
            v = (np.arange(g.shape[0], dtype=np.float32) * len(names) / g.shape[0] % 1)[:, None] * 1.25 - .17      # 0 đầu chữ hoa, 1 chân chữ, tính riêng từng dòng
            cut = mix(.42, 1.35, e_io(full))                              # lúc đầu chỉ nửa trên chữ, sau lộ dần cả chữ
            g = g * smooth(cut + .16, cut - .16, v) * (1 - .38 * v) * mix(.25, 1, seen) * seg(t, 3.74, 3.84)
            x, y = round(cx - g.shape[1] / 2), round(cy + 1.22 * R)
            col = np.array([*rgb(a.color), 255], np.float32)
            z = out[y:y + g.shape[0], x:x + g.shape[1]]
            z[:] = over(z.copy(), (g[:z.shape[0], :z.shape[1], None] * col).astype(np.uint8))
        return out

    def fn(t):
        if t >= 3.34: return disc(t)
        L = ringlight(t) * seg(t, .1, .2) * lin(t, [(3.14, 1), (3.32, 0)])
        L = cv2.resize(np.clip(L + grain * (L > 1), 0, 255), (W, H), interpolation=cv2.INTER_LINEAR).astype(np.uint8)
        out = cv2.merge([L] * 4)
        return over(out, disc(t)) if t > 3.06 else out
    return DUR, fn
