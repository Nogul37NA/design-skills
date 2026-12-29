"""TVC Tết khoảng 25-30 giây: người cầm sản phẩm, dàn sản phẩm, hộp quà, ba gương mặt, trao quà gia đình, logo.

    python tetkit.py --mau tet.json                      # ghi tệp mẫu để sửa chữ, ảnh
    python tetkit.py tet.json --sheet xem.jpg --draft    # xem nhanh
    python tetkit.py tet.json --out tet.mp4              # mặc định ngang 1920x1080; dọc: --size 1080x1920
    python tetkit.py tet.json --capcut du-an/ --name "TVC Tet"

Tệp .json: thương hiệu, màu, danh sách cảnh. Các khoá của từng cảnh: references/tet.md
"""
import argparse
import json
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
from layerkit import (FONT, Layer, blank, clamp, common, cover, deliver, die, e_back, e_expo, e_io, e_out, fade, from_pil,  # noqa: E402
                      load, mix, over, rgb, seg, show_from)

WIN = "C:/Windows/Fonts/"
FONTS = {"font": WIN + "seguibl.ttf", "font_italic": WIN + "seguibli.ttf", "font_script": ""}
SCRIPTS = [WIN + f for f in ("BRUSHSCI.TTF", "segoescb.ttf", "segoesc.ttf")]
PEN = KIT.parents[1] / "hand-drawn-video" / "scripts"
COLORS = {"sky": "#86D2F2", "navy": "#0E2F86", "yellow": "#FFC71F", "red": "#C4060A", "orange": "#FF6A00", "glow": "#FFF6D2", "blue": "#0A6FD8"}
DUR = {"loi-ich": 3.35, "dan-hang": 3.4, "hop-qua": 6.2, "guong-mat": 5.35, "trao-tay": 5.25, "logo": 0.9}
SAMPLE = {
    "brand": "PHỐ NHỎ",
    "scenes": [
        {"type": "loi-ich", "image": "nguoi.png", "title": ["*UỐNG* 2 LON", "*PHỐ NHỎ* MỖI NGÀY"],
         "items": [["la", "TRÀ LÊN MEN|TỰ NHIÊN"], ["giot", "ÍT ĐƯỜNG|NHẸ BỤNG"], ["sao", "THƠM VỊ|TRÁI CÂY"]]},
        {"type": "dan-hang", "products": ["lon1.png", "lon2.png", "lon3.png"], "title": ["Sống", "Thật vui", "Uống", "Thanh lành"],
         "badge": "MỚI", "seals": ["100%|TRÀ THẬT", "ÍT|ĐƯỜNG"]},
        {"type": "hop-qua", "products": ["lon1.png", "lon2.png", "lon3.png"], "title": ["Trao quà", "SUM VẦY"], "note": "HỘP QUÀ TẾT 12 LON - 4 VỊ TRÁI CÂY"},
        {"type": "guong-mat", "images": ["a.jpg", "b.jpg", "c.jpg"], "names": ["Tặng|Chị", "Tặng|Em", "Tặng|Mẹ"], "title": ["Tết", "ĐẸP", "chuẩn", "Phố"]},
        {"type": "logo", "dur": 0.55},
        {"type": "trao-tay", "image": "gia-dinh.jpg", "hand": "tay.png", "title": "Quà tặng gia đình"},
        {"type": "logo"}],
}


def nfc(s): return unicodedata.normalize("NFC", s)
def pair(s): return [x.strip() for x in nfc(s).split("|")]
def spring(p): return e_back(clamp(p)) if p > 0 else 0.0


# ------------------------------------------------------------------ dán ảnh
def put(out, im, cx, cy, sx=1.0, sy=None, rot=0.0, k=1.0):
    """Dán ảnh (đã nhân alpha) có tâm ở (cx, cy), co giãn hai chiều, xoay thuận kim đồng hồ. Chỉ tính trong vùng ảnh chiếm."""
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
    return im[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]


def fit_h(im, h):
    k = h / im.shape[0]
    return cv2.resize(im, (max(1, round(im.shape[1] * k)), max(1, round(h))), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)


def pad(im, n): return cv2.copyMakeBorder(im, n, n, n, n, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))


def tint(im, color):
    a = im[..., 3].astype(np.float32) / 255
    return np.dstack([a * c for c in rgb(color)] + [a * 255]).round().astype(np.uint8)


def shadow(im, dx, dy, blur, color="#000000", k=0.35):
    """Ảnh kèm bóng đổ mềm, khung nới thêm cho đủ chỗ."""
    n = round(abs(dx) + abs(dy) + blur * 3)
    im = pad(im, n)
    s = cv2.GaussianBlur(im, (0, 0), max(0.6, blur))
    s = np.roll(fade(tint(s, color), k), (round(dy), round(dx)), (0, 1))
    return over(s, im)


def shine(im, p, k=0.8):
    """Vệt sáng xiên quét qua ảnh, p từ 0 tới 1."""
    if p <= 0 or p >= 1: return im
    h, w = im.shape[:2]
    x = (np.arange(w, dtype=np.float32)[None] + np.arange(h, dtype=np.float32)[:, None] * 0.45) / (w + h * 0.45)
    m = np.exp(-((x - mix(-0.15, 1.15, p)) / 0.055) ** 2) * k * (im[..., 3].astype(np.float32) / 255)
    f = im.astype(np.float32)
    f[..., :3] += (im[..., 3:4] - f[..., :3]) * m[..., None]
    return f.clip(0, 255).astype(np.uint8)


# ------------------------------------------------------------------ chữ
def face(path, size): return ImageFont.truetype(path if Path(path).is_file() else FONT, max(6, round(size)))


def missing(path, text):
    f = face(path, 60)
    nd = bytes(f.getmask("\uffff"))
    return sorted({c for c in text if not c.isspace() and bytes(f.getmask(c)) == nd})


def line(parts, stroke=0.0, sc="#FFFFFF"):
    """Một dòng gồm các đoạn (chữ, font, cỡ, màu), chung chân chữ."""
    fs = [face(f, s) for _, f, s, _ in parts]
    n = round(max(s for _, _, s, _ in parts) * 0.5)
    asc, desc = max(f.getmetrics()[0] for f in fs), max(f.getmetrics()[1] for f in fs)
    w = sum(f.getlength(t) for f, (t, *_) in zip(fs, parts))
    im = Image.new("RGBA", (round(w) + 2 * n, asc + desc + 2 * n), (0, 0, 0, 0))
    d, x = ImageDraw.Draw(im), n
    for f, (t, _, s, c) in zip(fs, parts):
        d.text((x, n + asc), t, font=f, fill=c, anchor="ls", stroke_width=round(s * stroke), stroke_fill=sc)
        x += f.getlength(t)
    return crop(from_pil(im))


def script(text, path, size, color, bold=0.0):
    """Dòng chữ viết tay. Font viết tay của Windows thiếu dấu tiếng Việt: bộ penkit (skill hand-drawn-video) tự vẽ dấu."""
    path = path or next((p for p in SCRIPTS if Path(p).is_file()), "")
    if not Path(path).is_file() or not (PEN / "penkit.py").is_file():
        return line([(text, FONTS["font_italic"], size, color)])
    if str(PEN) not in sys.path: sys.path.insert(0, str(PEN))
    from penkit import Hand
    n = round(size * 2)
    h = Hand(path, n)
    w = h.line(None, 0, 0, text)
    im = Image.new("L", (round(w + n * 2), n * 4))
    h.line(ImageDraw.Draw(im), n, n * 2.4, text)
    m = np.array(im)
    r = round(size * bold)
    if r > 0: m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
    m = cv2.resize(m, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
    return crop(tint(np.dstack([m] * 4), color))


def stack(rows, gap, shift=None, align=0.5):
    """Xếp các dòng chồng nhau. shift: độ lệch ngang từng dòng (px)."""
    shift = shift or [0] * len(rows)
    lo = min(s - r.shape[1] * align for r, s in zip(rows, shift))
    hi = max(s + r.shape[1] * (1 - align) for r, s in zip(rows, shift))
    out = blank(math.ceil(hi - lo) + 2, sum(r.shape[0] for r in rows) + round(gap) * (len(rows) - 1))
    y = 0
    for r, s in zip(rows, shift):
        x = round(s - r.shape[1] * align - lo)
        out[y:y + r.shape[0], x:x + r.shape[1]] = over(out[y:y + r.shape[0], x:x + r.shape[1]], r)
        y += r.shape[0] + round(gap)
    return out


def limit(im, w, h=1e9):
    k = min(1, w / im.shape[1], h / im.shape[0])
    return im if k == 1 else cv2.resize(im, (round(im.shape[1] * k), round(im.shape[0] * k)), interpolation=cv2.INTER_AREA)


def bend(im, fn):
    """Uốn ảnh theo đường cong: cột ở vị trí u (0-1) dời xuống fn(u) px."""
    h, w = im.shape[:2]
    d = np.array([fn(x / max(1, w - 1)) for x in range(w)], np.float32)
    n = math.ceil(np.abs(d).max()) + 2
    X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h + 2 * n, dtype=np.float32))
    return crop(cv2.remap(im, X, Y - n - d[None], cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0)))


def extrude(im, dx, dy, color, edge=None):
    """Chữ nổi khối: chồng nhiều bản màu color lệch dần."""
    n = math.ceil(max(abs(dx), abs(dy))) + 3
    im = pad(im, n)
    out, base = np.zeros_like(im), tint(im, color)
    for i in range(n, 0, -1):
        M = np.float32([[1, 0, dx * i / n], [0, 1, dy * i / n]])
        out = over(out, cv2.warpAffine(base, M, (im.shape[1], im.shape[0])))
    if edge:
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        out = over(out, tint(cv2.dilate(im, k), edge))
    return over(out, im)


# ------------------------------------------------------------------ vật Tết vẽ sẵn
def blossom(size, core="#F07A00"):
    """Hoa mai vàng nổi khối."""
    n = size * 3
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    x, y = (xx - n / 2) / (n / 2), (yy - n / 2) / (n / 2)
    out = np.zeros((n, n, 4), np.float32)
    lo, hi = np.array(rgb("#F39A00"), np.float32), np.array(rgb("#FFE45C"), np.float32)
    for i in range(5):
        a = -math.pi / 2 + i * 2 * math.pi / 5
        u, v = x * math.cos(a) + y * math.sin(a) - 0.5, -x * math.sin(a) + y * math.cos(a)
        r = np.sqrt((u / 0.42) ** 2 + (v / 0.37) ** 2)
        m = np.clip((1 - r) * n * 0.2, 0, 1)
        lum = np.clip(0.75 - 0.55 * r ** 3 + 0.35 * (-(x + y)) * 0.5 + 0.35 * np.clip(u + 0.45, 0, 1), 0, 1)
        c = lo + (hi - lo) * lum[..., None]
        out[..., :3] = out[..., :3] * (1 - m[..., None]) + c * m[..., None]
        out[..., 3] = out[..., 3] * (1 - m) + 255 * m
    r = np.hypot(x, y)
    m = np.clip((0.15 - r) * n * 0.3, 0, 1)[..., None]
    out[..., :3] = out[..., :3] * (1 - m) + np.array(rgb(core), np.float32) * m
    im = out.clip(0, 255).astype(np.uint8)
    for i in range(10):
        a = i * math.pi / 5 + 0.3
        p0, p1 = [(round(n / 2 + k * n / 2 * math.cos(a)), round(n / 2 + k * n / 2 * math.sin(a))) for k in (0.1, 0.26)]
        cv2.line(im, p0, p1, (*rgb(core), 255), max(1, n // 110), cv2.LINE_AA)
        cv2.circle(im, p1, max(1, n // 60), (*rgb("#FFF3B0"), 255), -1, cv2.LINE_AA)
    return cv2.resize(im, (size, size), interpolation=cv2.INTER_AREA)


def curve(pts, n=240):
    """Đường cong mượt qua các điểm (Catmull-Rom)."""
    P = np.array([pts[0], *pts, pts[-1]], np.float32)
    out = []
    m = len(pts) - 1
    for i in range(m):
        a, b, c, d = P[i:i + 4]
        for t in np.linspace(0, 1, n // m, endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [P[-2]], np.float32)


GOLD = [(0, "#7A4300"), (0.2, "#B96F06"), (0.45, "#F2B324"), (0.62, "#FFE98A"), (0.75, "#F5BE35"), (1, "#C98208")]


def ramp(v, stops=GOLD):
    xs = [s for s, _ in stops]
    cs = np.array([rgb(c) for _, c in stops], np.float32)
    return np.stack([np.interp(v, xs, cs[:, i]) for i in range(3)], -1)


def ribbon(W, H, pts, width, twist, p0=0.0, p1=1.0):
    """Ruy băng vàng xoắn chạy theo đường cong, vẽ phần từ p0 tới p1. twist: số nửa vòng xoắn."""
    if p1 - p0 < 0.02: return blank(W, H)
    S = 2
    c = curve([(x * W * S, y * H * S) for x, y in pts], 220)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]   # chia đều theo chiều dài cho mép không gãy
    n = 420
    c = np.stack([np.interp(np.linspace(0, s[-1], n), s, c[:, i]) for i in range(2)], 1).astype(np.float32)
    out = np.zeros((H * S, W * S, 4), np.uint8)
    u = np.linspace(0, 1, n)
    ph = u * twist * math.pi + 0.5
    # bề rộng nhìn thấy đổi theo góc xoắn; hướng ngang là pháp tuyến pha chút phương đứng cho ra dải vải
    g = np.gradient(c, axis=0)
    g = cv2.GaussianBlur(cv2.copyMakeBorder(g.astype(np.float32), 40, 40, 0, 0, cv2.BORDER_REPLICATE), (1, 0), sigmaX=.1, sigmaY=11)[40:-40]
    g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-6
    nor = np.stack([-g[:, 1], g[:, 0]], 1)
    wv = width * S / 2 * (0.18 + 0.82 * np.abs(np.cos(ph)))
    a, b = c - nor * wv[:, None], c + nor * wv[:, None]
    lum = 0.5 + 0.42 * np.sin(ph * 2 + 0.6) + 0.12 * np.sin(u * 40)
    back = np.cos(ph) < 0
    col = ramp(np.clip(np.where(back, lum * 0.62, lum), 0, 1))
    i0, i1 = int(p0 * (n - 1)), int(p1 * (n - 1))
    for i in range(i0, i1):
        q = np.array([a[i], a[i + 1], b[i + 1], b[i]])
        cv2.fillConvexPoly(out, (q * 8).round().astype(np.int32), (*[float(v) for v in col[i]], 255), cv2.LINE_AA, 3)
    for e in (a, b):  # viền sáng hai mép
        cv2.polylines(out, [(e[i0:i1 + 1] * 8).round().astype(np.int32)], False, (*rgb("#FFE9A0"), 255), S, cv2.LINE_AA, 3)
    return cv2.resize(out, (W, H), interpolation=cv2.INTER_AREA)


def burst(size, color, seed):
    """Pháo hoa kiểu hoạ tiết: nhiều vòng nét mảnh toả ra. Trả danh sách ảnh theo độ nở."""
    rng = np.random.default_rng(seed)
    n = size * 2
    rays = [(a + rng.uniform(-.03, .03), rng.uniform(.8, 1)) for a in np.linspace(0, 2 * math.pi, 44, endpoint=False)]
    out = []
    for f in range(14):
        p = (f + 1) / 14
        im = np.zeros((n, n, 4), np.uint8)
        for j, (a, l) in enumerate(rays):
            R = n / 2 * 0.96 * l * e_out(p) * (1 if j % 2 else 0.68)
            r0 = R * mix(0.1, 0.42, p)
            for q in range(3):
                s0, s1 = mix(r0, R, q / 3), mix(r0, R, q / 3 + 0.22)
                P = [(round(n / 2 + s * math.cos(a)), round(n / 2 + s * math.sin(a) + 0.03 * n * (s / n) ** 2)) for s in (s0, s1)]
                cv2.line(im, P[0], P[1], (*rgb(color), 255), max(1, round(n / 105)), cv2.LINE_AA)
            cv2.circle(im, (round(n / 2 + R * math.cos(a)), round(n / 2 + R * math.sin(a))), max(1, round(n / 75)), (*rgb(color), 255), -1, cv2.LINE_AA)
        im = cv2.multiply(im, cv2.merge([im[..., 3]] * 4), scale=1 / 255)
        im[..., 3] = np.maximum(im[..., 3], im[..., :3].max(2))
        out.append(cv2.resize(im, (size, size), interpolation=cv2.INTER_AREA))
    return out


def crackers(h, color):
    """Dây pháo giấy treo, làm hoạ tiết chìm."""
    S = 3
    im = Image.new("RGBA", (round(h * 0.42) * S, h * S), (0, 0, 0, 0))
    d, w, n = ImageDraw.Draw(im), im.width, 9
    for i in range(n):
        y = (i + 0.4) * im.height / (n + 0.6)
        for s in (-1, 1):
            g = Image.new("RGBA", im.size, (0, 0, 0, 0))
            q = ImageDraw.Draw(g)
            cw, ch = w * 0.36, im.height / n * 0.62
            x = w / 2 + s * w * 0.21
            q.rounded_rectangle((x - cw / 2, y - ch / 2, x + cw / 2, y + ch / 2), ch * 0.18, fill=color)
            for e in (-0.32, 0.32): q.line((x + e * cw, y - ch / 2, x + e * cw, y + ch / 2), fill="#FFFFFF60", width=S)
            im.alpha_composite(g.rotate(s * 24, center=(x, y), resample=Image.BICUBIC))
    d.line((w / 2, 0, w / 2, im.height), fill=color, width=S * 2)
    return from_pil(im.resize((im.width // S, h), Image.LANCZOS))


def icon(kind, n, color):
    """Biểu tượng nét đơn giản: la, giot, tim, sao, khien, tick, hoặc tệp PNG."""
    if Path(kind).suffix.lower() == ".png": return limit(crop(load(kind, True)), n, n)
    S = 4
    m = n * S
    im = Image.new("RGBA", (m, m), (0, 0, 0, 0))
    d, w = ImageDraw.Draw(im), round(m * 0.075)

    def path(pts, close=True): d.line([(x * m, y * m) for x, y in (pts + pts[:2] if close else pts)], fill=color, width=w, joint="curve")
    T = np.linspace(0, 2 * math.pi, 70)
    if kind == "la":
        path([(0.5 + 0.40 * math.cos(t) * abs(math.cos(t)) ** 0.0 * (0.7 + 0.3 * math.cos(t)) * 0.7 - 0.28 * math.sin(t) * 0.9,
               0.5 - 0.40 * math.cos(t) * (0.7 + 0.3 * math.cos(t)) * 0.7 - 0.28 * math.sin(t) * 0.9) for t in T])
        path([(0.16, 0.86), (0.40, 0.60), (0.66, 0.34)], False)
    elif kind == "giot":
        path([(0.5 + 0.30 * math.sin(t) * math.sin(t / 2) ** 1.3, 0.52 - 0.40 * math.cos(t)) for t in T])
        path([(0.40, 0.70), (0.47, 0.77), (0.57, 0.77)], False)
    elif kind == "tim":
        path([(0.5 + 0.024 * 16 * math.sin(t) ** 3, 0.47 - 0.024 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in T])
    elif kind == "sao":
        for cx, cy, r in ((0.42, 0.55, 0.36), (0.80, 0.22, 0.16)):
            path([(cx + r * (abs(math.cos(t)) ** 3) * np.sign(math.cos(t)), cy + r * (abs(math.sin(t)) ** 3) * np.sign(math.sin(t))) for t in T])
    elif kind == "khien":
        path([(0.5, 0.08), (0.84, 0.2), (0.82, 0.55), (0.5, 0.92), (0.18, 0.55), (0.16, 0.2)])
        path([(0.34, 0.48), (0.46, 0.61), (0.68, 0.36)], False)
    elif kind == "tick":
        d.polygon([(x * m, y * m) for x, y in ((0.12, 0.5), (0.25, 0.44), (0.42, 0.66), (0.86, 0.1), (0.46, 0.92), (0.38, 0.92))], fill=color)
    else: die(f"biểu tượng '{kind}': chọn la, giot, tim, sao, khien, tick hoặc tệp PNG")
    return from_pil(im.resize((n, n), Image.LANCZOS))


def bubble(n):
    """Bong bóng kính mỏng."""
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    x, y = (xx - n / 2 + .5) / (n / 2), (yy - n / 2 + .5) / (n / 2)
    r = np.hypot(x, y)
    a = 0.16 + 0.55 * np.clip(r, 0, 1) ** 9 + 0.35 * np.exp(-(((x + 0.45) / 0.3) ** 2 + ((y + 0.55) / 0.2) ** 2))
    a = np.clip(a, 0, 1) * np.clip((1 - r) * n / 3, 0, 1)
    return (np.dstack([a] * 4) * 255).astype(np.uint8)


# ------------------------------------------------------------------ hộp quà dựng khối
class Box:
    """Hộp quà chữ nhật: mặt trên xanh, thân đỏ, chữ vàng. Dựng bằng ba mặt ảnh chiếu phối cảnh."""
    A, B, C = 1.5, 1.0, 0.80  # dài, rộng, cao

    def __init__(self, k, px, title):
        self.k, C = k, k.c
        w = round(px)
        q = lambda v: round(v * w / 1.5)
        flower = blossom(q(0.17))

        def art(aw, ah, top, lines, grid=False):
            W, H = q(aw), q(ah)
            im = np.zeros((H, W, 4), np.uint8)
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
            u, v = xx / W, yy / H
            red = np.array(rgb("#D9141A"), np.float32) * (1.05 - 0.3 * np.abs(v - 0.5)[..., None])
            blue = np.array(rgb("#5CC3EE"), np.float32) + (np.array(rgb("#F2FBFF"), np.float32) - np.array(rgb("#5CC3EE"), np.float32)) * np.clip(1.25 - np.hypot((u - 0.5) * 1.6, v * 2.2), 0, 1)[..., None]
            edge = (0.40 + 0.10 * np.cos((u - 0.42) * 4.2)) if top else 1.0 - 0.13 - 0.05 * np.sin(u * 7)
            m = np.clip((edge - v) * H / 1.5, 0, 1)[..., None] if top else np.clip((v - edge) * H / 1.5, 0, 1)[..., None]
            im[..., :3] = (red * (1 - m) + blue * m).clip(0, 255)
            im[..., 3] = 255
            rng = np.random.default_rng(4)
            for _ in range(90):  # hoạ tiết nhũ chìm
                x, y, r = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(.01, .035) * W
                a0 = rng.uniform(0, 360)
                cv2.ellipse(im, (round(x), round(y)), (round(r), round(r)), 0, a0, a0 + 130, (232, 74, 40, 255) if m[min(H - 1, int(y)), min(W - 1, int(x)), 0] < .5 else (255, 255, 255, 255), max(1, w // 500), cv2.LINE_AA)
            y = np.arange(0, 1.001, 0.02)  # viền vàng nơi hai màu gặp nhau
            ed = [(0.40 + 0.10 * math.cos((x - 0.42) * 4.2)) if top else 0.87 - 0.05 * math.sin(x * 7) for x in y]
            cv2.polylines(im, [np.array([[x * W, e * H] for x, e in zip(y, ed)]).round().astype(np.int32)], False, (*rgb("#F7C948"), 255), max(2, w // 130), cv2.LINE_AA)
            for x0, y0, s in lines:
                put(im, flower, x0 * W, y0 * H, s, rot=x0 * 90)
            for x0, y0, r, a0 in ((0.12, 0.62, .10, 200), (0.90, 0.60, .09, 20), (0.80, 0.90, .07, 160)):  # nét sóng vàng
                for j in range(3):
                    cv2.ellipse(im, (round(x0 * W), round(y0 * H)), (round((r - j * .02) * W), round((r - j * .02) * W * .6)), 0, a0, a0 + 170, (*rgb("#F2B32C"), 255), max(1, w // 220), cv2.LINE_AA)
            return im
        gold = lambda s, f, z: line([(s, f, z, "#FFD75A")], 0.05, "#8E0A0A")
        rows = [r for r in title if r] or [k.brand]
        top = art(self.A, self.B, True, [(.08, .86, .8), (.93, .52, .6), (.2, .55, .5), (.62, .93, .5)])
        H, W = top.shape[:2]
        put(top, k.logo_im(C["navy"], q(0.17)), W * 0.5, H * 0.17)
        big = stack([limit(script(r, k.f["font_script"], q(.17), "#FFD75A", .02) if i == 0 and len(rows) > 1 else gold(r, k.f["font"], q(.24)), W * .72) for i, r in enumerate(rows)], q(0.012))
        put(top, limit(big, W * .74, H * .40), W * 0.52, H * 0.70)
        front = art(self.A, self.C, False, [(.10, .28, .9), (.90, .30, .7), (.84, .66, .5)])
        H, W = front.shape[:2]
        put(front, limit(big, W * .60, H * .56), W * 0.5, H * 0.45)
        side = art(self.B, self.C, False, [(.14, .2, .6), (.86, .74, .6)])
        H, W = side.shape[:2]
        for i in range(8):  # các ô tròn ghi vị
            cx, cy = W * (0.2 + 0.2 * (i % 4)), H * (0.30 + 0.28 * (i // 4))
            cv2.circle(side, (round(cx), round(cy)), round(H * .105), (255, 255, 255, 255), -1, cv2.LINE_AA)
            put(side, flower, cx, cy, 0.62 * H * .21 / (q(0.17) * .62) * 0.8)
        self.faces = {"top": top, "front": front, "side": side}
        self.unit = px / 1.5
        self.cache = {}

    def draw(self, out, cx, cy, scale=1.0, yaw=-33.0, pitch=38.0, roll=-9.0, k=1.0, gloss=0.0):
        key = (round(cx, 1), round(cy, 1), round(scale, 3), round(yaw, 2), round(pitch, 2), round(roll, 2))
        H, W = out.shape[:2]
        if key not in self.cache:
            ry, rx, rz = (math.radians(v) for v in (yaw, pitch, roll))
            R = (np.array([[math.cos(rz), -math.sin(rz), 0], [math.sin(rz), math.cos(rz), 0], [0, 0, 1]])
                 @ np.array([[1, 0, 0], [0, math.cos(rx), -math.sin(rx)], [0, math.sin(rx), math.cos(rx)]])
                 @ np.array([[math.cos(ry), 0, math.sin(ry)], [0, 1, 0], [-math.sin(ry), 0, math.cos(ry)]]))
            a, b, c = self.A / 2, self.B / 2, self.C / 2  # x phải, y xuống, z ra xa
            cor = {"top": [(-a, -c, b), (a, -c, b), (a, -c, -b), (-a, -c, -b)], "front": [(-a, -c, -b), (a, -c, -b), (a, c, -b), (-a, c, -b)],
                   "side": [(-a, -c, b), (-a, -c, -b), (-a, c, -b), (-a, c, b)] if yaw < 0 else [(a, -c, -b), (a, -c, b), (a, c, b), (a, c, -b)]}
            im, D = blank(W, H), 5.2
            for name, light in (("side", 0.72), ("front", 0.95), ("top", 1.06)):
                P = np.array(cor[name]) @ R.T
                s = D / (D + P[:, 2]) * self.unit * scale
                Q = np.stack([cx + P[:, 0] * s, cy + P[:, 1] * s], 1).astype(np.float32)
                f = self.faces[name]
                h, w = f.shape[:2]
                M = cv2.getPerspectiveTransform(np.float32([[2, 2], [w + 2, 2], [w + 2, h + 2], [2, h + 2]]), Q)
                k2 = max(1, int(w / max(1.0, np.linalg.norm(Q[1] - Q[0]), 1)))
                g = pad(f if light >= 1 else np.dstack([cv2.convertScaleAbs(f[..., :3], alpha=light), f[..., 3]]), 2)
                if k2 > 1: g = cv2.blur(g, (k2, k2))
                im = over(im, cv2.warpPerspective(g, M, (W, H), flags=cv2.INTER_AREA if k2 > 1 else cv2.INTER_LINEAR))
            if len(self.cache) > 3: self.cache.clear()
            self.cache[key] = im
        im = self.cache[key]
        return over(out, fade(shine(im, gloss) if 0 < gloss < 1 else im, k))


# ------------------------------------------------------------------ dùng chung cho các cảnh
class Kit:
    def __init__(self, spec, folder, W, H):
        self.W, self.H, self.dir, self.spec = W, H, folder, spec
        self.wide = W > H
        self.U = min(W, H)
        self.c = {**COLORS, **spec.get("colors", {})}
        for k, v in self.c.items(): rgb(v)
        self.f = {k: spec.get(k, v) for k, v in FONTS.items()}
        self.brand = nfc(spec.get("brand", "")).strip()
        if not self.brand: die("tệp mô tả thiếu 'brand'")
        self._logo, self._img, self._box = {}, {}, None

    def img(self, name, cut=False):
        if (name, cut) not in self._img:
            p = Path(name)
            p = p if p.is_absolute() else self.dir / p
            im = load(p, cut)
            self._img[name, cut] = crop(im) if cut else im
        return self._img[name, cut]

    def logo_im(self, color, h):
        """Logo cao h px: ảnh logo.png đổi về một màu, hoặc hoa năm cánh + tên thương hiệu."""
        key = (color, round(h))
        if key not in self._logo:
            if self.spec.get("logo"):
                im = tint(fit_h(self.img(self.spec["logo"], True), h), color)
            else:
                n = round(h * 0.62)
                m = Image.new("L", (n * 4, n * 4), 0)
                d, R = ImageDraw.Draw(m), n * 2
                for i in range(5):
                    a = -math.pi / 2 + i * 2 * math.pi / 5
                    x, y, r = R + R * .56 * math.cos(a), R + R * .56 * math.sin(a), R * .36
                    d.ellipse((x - r, y - r, x + r, y + r), fill=255)
                d.regular_polygon((R, R, R * .42), 5, fill=0)
                d.regular_polygon((R, R, R * .22), 5, rotation=36, fill=255)
                m = np.array(m.resize((n, n), Image.LANCZOS))
                mark = tint(np.dstack([m] * 4), color)
                im = stack([mark, line([(self.brand, self.f["font"], h * 0.36, color)])], h * 0.06)
            self._logo[key] = im
        return self._logo[key]

    def corner(self, out, color, right=False):
        im = self.logo_im(color, self.U * (0.125 if self.wide else 0.13))
        m = self.U * (0.06 if self.wide else 0.055)
        return put(out, im, self.W - m - im.shape[1] / 2 if right else m + im.shape[1] / 2, m * 0.8 + im.shape[0] / 2)

    @property
    def box(self):
        if self._box is None:
            t = next((s.get("box_title") or s.get("title") for s in self.spec["scenes"] if s["type"] == "hop-qua"), [self.brand])
            self._box = Box(self, self.U * (0.67 if self.wide else 0.74), [nfc(x) for x in t])
        return self._box

    def glow_bg(self, stops, cx, cy, rx, ry, rot=0.0):
        """Nền toả màu theo hình bầu dục: stops [(khoảng cách, màu)]."""
        yy, xx = np.mgrid[0:self.H, 0:self.W].astype(np.float32)
        x, y = xx / self.W - cx, yy / self.H - cy
        if rot: y *= self.H / self.W   # nghiêng đúng góc: cả rx, ry tính theo bề ngang
        a = math.radians(rot)
        x, y = x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)
        r = np.hypot(x / rx, y / ry)
        g = ramp(r, stops) + np.random.default_rng(1).uniform(-1.2, 1.2, (self.H, self.W, 1))  # rải hạt nhẹ, hết sọc màu
        return np.dstack([g.clip(0, 255), np.full((self.H, self.W), 255)]).astype(np.uint8)

    def sky(self):
        if not hasattr(self, "_sky"):
            s = self.c["sky"]
            self._sky = self.glow_bg([(0, "#FFFFFF"), (0.35, "#F4FBFE"), (1, s), (3, s)], *((0.27, 0.72, 0.36, 0.72) if self.wide else (0.5, 0.72, 0.62, 0.36)))
        return self._sky

    def fire_bg(self, cx, cy, rx, ry, rot):
        c = self.c
        bg = self.glow_bg([(0, "#FFFFFF"), (0.28, c["glow"]), (0.60, "#FFBE58"), (0.92, c["orange"]), (1.75, "#F2280A"), (2.6, c["red"]), (3.6, "#8E0008")], cx, cy, rx, ry, rot)
        U, W, H = self.U, self.W, self.H
        cr = crackers(round(U * 0.46), "#FF3A12")
        put(bg, cr, W * 0.035, H * (0.52 if self.wide else 0.36), 1, rot=4, k=0.34)
        put(bg, cr, W * 0.965, H * 0.14, 0.95, rot=-5, k=0.42)
        fl = cv2.GaussianBlur(tint(blossom(round(U * 0.30)), "#FF7B3A"), (0, 0), U * 0.004)
        put(bg, fl, W * 0.80, H * 0.96, 1, k=0.40)
        put(bg, fl, W * 0.10, H * 1.0, 0.7, k=0.25)
        return bg

    def flowers(self, spots):
        """spots: (x, y, cỡ theo cạnh ngắn, giây hiện, độ nghiêng)."""
        ims = {}
        U = self.U

        def fn(out, t):
            for x, y, s, t0, r in spots:
                p = seg(t, t0, t0 + 0.4)
                if p <= 0: continue
                n = round(s * U)
                if n not in ims: ims[n] = shadow(blossom(n), 0, n * .10, n * .07, "#6B1500", .40)
                put(out, ims[n], x * self.W, (y + 0.004 * math.sin(t * 1.5 + x * 9)) * self.H, spring(p), rot=r + (1 - e_out(p)) * -120 + 5 * math.sin(t * 1.1 + y * 7))
            return out
        return fn

    def bursts(self, spots, color, life=2.1):
        ims = {}

        def fn(out, t):
            for i, (x, y, s, t0) in enumerate(spots):
                u = t - t0
                if u <= 0 or u >= life: continue
                n = round(s * self.U)
                if n not in ims: ims[n] = burst(n, color, i)
                put(out, ims[n][min(13, int(e_out(clamp(u / 0.8)) * 13.99))], x * self.W, y * self.H, 1 + 0.06 * u, k=1 - seg(u, life * 0.55, life))
            return out
        return fn


def flag(rows, k, size, width, lift):
    """Tiêu đề uốn như lá cờ: trái thấp, vươn lên rồi ngả ngang."""
    ims = []
    for i, r in enumerate(rows):
        parts, z = [], size[min(i, len(size) - 1)]
        for j, s in enumerate(nfc(r).split("*")):   # *chữ trắng, nhỏ hơn*
            if s: parts.append((s if j % 2 == 0 else s, k.f["font_italic"], z * (0.62 if j % 2 else 1), "#FFFFFF" if j % 2 else k.c["yellow"]))
        ims.append(line(parts))
    im = limit(stack(ims, size[0] * 0.10, [0, *[size[0] * .10] * (len(ims) - 1)]), width)
    im = bend(im, lambda u: -lift * math.sin(u * math.pi * 0.62) * 1.0)
    return shadow(im, size[0] * .02, size[0] * .05, size[0] * .035, "#1D6FA8", 0.55)


def lineup(k, names, h, spread=0.62):
    """Dàn sản phẩm hình chữ V: giữa to nhất, hai bên nhỏ và lùi dần. Trả [(ảnh, lệch x, lệch chân, thứ tự)]."""
    ims = [k.img(n, True) for n in names]
    mid = len(ims) // 2
    out, xs = [], {mid: 0.0}
    hs = [h * (1 - 0.125 * abs(i - mid)) for i in range(len(ims))]
    ws = [im.shape[1] / im.shape[0] * z for im, z in zip(ims, hs)]
    for s in (-1, 1):
        x, i = 0.0, mid + s
        while 0 <= i < len(ims):
            x += (ws[i - s] / 2 + ws[i] / 2) * mix(0.72, 0.95, spread)
            xs[i] = s * x
            i += s
    for i in sorted(range(len(ims)), key=lambda i: -abs(i - mid)):
        out.append((fit_h(ims[i], hs[i]), xs[i], -h * 0.035 * abs(i - mid), abs(i - mid)))
    return out


# ------------------------------------------------------------------ các cảnh: mỗi cảnh trả nền và các lớp (tên, hàm vẽ)
def sc_benefit(k, s):
    W, H, U = k.W, k.H, k.U
    who = k.img(s["image"], True)
    room = (W * 0.55, H * 0.78) if k.wide else (W * 0.98, H * 0.52)
    q = min(room[0] / who.shape[1], room[1] / who.shape[0])
    who = cv2.resize(who, (round(who.shape[1] * q), round(who.shape[0] * q)), interpolation=cv2.INTER_AREA if q < 1 else cv2.INTER_CUBIC)
    px = W * (s.get("x", 0.29) if k.wide else 0.5)
    n = len(s["title"])
    head = flag(s["title"], k, [U * (0.135 if n < 3 else 0.095)] + [U * (0.098 if n < 3 else 0.092)] * 3, W * (0.47 if k.wide else 0.86), U * 0.075)
    hx, hy = (W * 0.705, H * 0.165) if k.wide else (W * 0.5, H * 0.165)
    hy = max(hy, head.shape[0] * 0.535 + H * (0.02 if k.wide else 0.095))
    items = s.get("items", [])
    zig = any(i[0] != "tick" for i in items)
    m = max(1, len(items))
    cells = []
    for i, (ic, txt) in enumerate(items):
        r = U * ((0.15 if i % 2 == 0 else 0.12) if zig else 0.09)
        ball = bubble(round(r))
        g = icon(ic if not ic.lower().endswith(".png") else str(k.dir / ic), round(r * (0.58 if zig else 0.62)), k.c["navy"])
        ball = put(ball.copy(), g, r / 2, r / 2)
        lab = stack([line([(x, k.f["font"], U * (0.043 if zig else 0.041), k.c["navy"])]) for x in pair(txt)], U * 0.016, align=0)
        if k.wide:
            cx = W * ((0.585, 0.665, 0.62, 0.68)[i % 4] if zig else 0.60)
            cy = H * (mix(0.43 if zig else 0.48, 0.84, i / max(1, m - 1)) if m > 1 else 0.6)
        else:
            cx, cy = W * (0.11 + (0.47 if i % 2 else 0)), H * (0.345 + 0.075 * (i // 2))
        cells.append((ball, limit(lab, W * .97 - cx - r * .7) if k.wide else lab, cx, cy, r, 0.90 + i * (0.66 if zig else 0.48)))

    if not k.wide and cells:   # khung dọc: mọi nhãn cùng một cỡ
        z = min(1, *[(W * .45 - c[4] * .75 - U * .03) / c[1].shape[1] for c in cells])
        cells = [(c[0], limit(c[1], c[1].shape[1] * z), *c[2:]) for c in cells]

    def person(out, t):
        p = seg(t, 0.03, 0.36)
        z = mix(0.12, 1, e_io(p) * 0.6 + p * 0.4) * (1 + 0.012 * max(0, t - .36))
        return put(out, who, px, H + 2 - who.shape[0] * z / 2, z) if p > 0 else out

    def title(out, t):
        z = mix(0.05, 1.07, e_out(seg(t, 0.36, 0.68))) - 0.07 * e_io(seg(t, 0.68, 0.98))
        return put(out, head, hx, hy + (1 - min(1, z)) * U * .12, z, k=seg(t, 0.36, 0.44))

    def lists(out, t):
        for ball, lab, cx, cy, r, t0 in cells:
            put(out, ball, cx, cy + U * .003 * math.sin(t * 2 + cy), spring(seg(t, t0, t0 + 0.22)))
            p = e_out(seg(t, t0 + 0.12, t0 + 0.42))
            if p > 0: put(out, lab, cx + r * 0.70 + lab.shape[1] / 2, cy, max(.02, p), 1, k=min(1, p * 1.6))
        return out
    return lambda t: k.corner(k.sky().copy(), k.c["navy"]), [("nguoi", person), ("tieu-de", title), ("loi-ich", lists)]


def sc_lineup(k, s):
    W, H, U = k.W, k.H, k.U
    cx, foot = (W * 0.665, H * 0.915) if k.wide else (W * 0.5, H * 0.855)
    row = lineup(k, s["products"], H * 0.63 if k.wide else H * 0.40, 0.45)
    tot = max(abs(x) + im.shape[1] / 2 for im, x, _, _ in row) * 2
    q = min(1, W * (0.58 if k.wide else 0.94) / tot)
    group = blank(round(tot * q) + 60, round(max(im.shape[0] for im, *_ in row) * q) + 60)
    gh, gw = group.shape[:2]
    yy, xx = np.mgrid[0:gh, 0:gw].astype(np.float32)
    sh = np.exp(-(((xx - gw / 2) / (gw * .31)) ** 2 + ((yy - gh + 34) / 13) ** 2) * 1.6) * 0.42
    group = over(group, (np.dstack([sh * c / 255 for c in rgb("#0B4A78")] + [sh]) * 255).astype(np.uint8))
    for im, x, dy, _ in row: put(group, im, gw / 2 + x * q, gh - 30 + dy * q - im.shape[0] * q / 2, q)
    big = (1.0, 1.25, 1.6, 1.15)
    rows = [script(nfc(r), k.f["font_script"], U * 0.150 * big[i % 4], k.c["navy"], 0.022) for i, r in enumerate(s["title"])]
    off = [-U * .09, U * .03, 0, U * .04]
    slog = limit(stack(rows, -U * 0.012, [off[i % 4] for i in range(len(rows))]), W * (0.335 if k.wide else 0.8), H * (0.66 if k.wide else 0.30))
    slog = bend(slog, lambda u: -U * 0.05 * u)
    sx, sy = (W * 0.235, H * 0.575) if k.wide else (W * 0.5, H * 0.255)
    seals = []
    for t in s.get("seals", []):
        if t.lower().endswith(".png"): seals.append(limit(k.img(t, True), U * .16, U * .12)); continue
        n = round(U * 0.135)
        d = Image.new("RGBA", (n * 4, n * 4), (0, 0, 0, 0))
        g = ImageDraw.Draw(d)
        g.ellipse((8, 8, n * 4 - 8, n * 4 - 8), outline=k.c["navy"], width=round(n * .17))
        im = from_pil(d.resize((n, n), Image.LANCZOS))
        tx = stack([line([(x, k.f["font"], n * (.24 if j == 0 else .16), k.c["navy"])]) for j, x in enumerate(pair(t))], n * .05)
        seals.append(put(im, limit(tx, n * .74), n / 2, n / 2))
    badge = None
    if s.get("badge"):
        if s["badge"].lower().endswith(".png"): badge = fit_h(k.img(s["badge"], True), U * .2)
        else:
            n = round(U * 0.20)
            d = Image.new("RGBA", (n * 4, n * 4), (0, 0, 0, 0))
            g = ImageDraw.Draw(d)
            for m, c in ((0, "#FFFFFF"), (.035, k.c["navy"]), (.065, "#FFFFFF"), (.09, "#D9141A")):
                P = [(.5, .02), (.70, .10), (.92, .11), (.90, .60), (.5, .98), (.10, .60), (.08, .11), (.30, .10)]
                g.polygon([((.5 + (x - .5) * (1 - 2 * m)) * n * 4, (.5 + (y - .5) * (1 - 2 * m)) * n * 4) for x, y in P], fill=c)
            badge = from_pil(d.resize((n, n), Image.LANCZOS))
            put(badge, limit(stack([line([(x, k.f["font"], n * .2, "#FFFFFF")]) for x in pair(s["badge"])], n * .04), n * .70, n * .42), n / 2, n * .44)
        badge = shadow(badge, 0, U * .004, U * .008, "#0B4A78", .35)

    def goods(out, t):
        p = seg(t, 0.12, 0.34)
        if p <= 0: return out
        z = mix(0.80, 1.0, e_out(p)) + 0.025 * math.sin(math.pi * seg(t, 0.3, 0.7))
        return put(out, shine(group, seg(t, 2.45, 3.0), .75), cx, foot - (gh / 2 - 30) * z, z, k=seg(t, 0.12, 0.2))

    def marks(out, t):
        if badge is not None:
            p = seg(t, 0.38, 0.56)
            put(out, badge, cx - tot * q * 0.30, foot - gh * 0.86, spring(p), rot=(1 - e_out(p)) * -40)
        n = len(seals)
        for i, im in enumerate(seals):
            p = e_out(seg(t, 0.78 + i * 0.36, 1.08 + i * 0.36))
            x, y = (W * mix(0.56, 0.90, i / max(1, n - 1)), H * 0.125) if k.wide else (W * (0.5 + (i - (n - 1) / 2) * 0.2), H * 0.925)
            put(out, im, x, y, p, 1, k=min(1, p * 2))
        return out

    def words(out, t):
        p = seg(t, 0.52, 0.80)
        return put(out, slog, mix(-slog.shape[1] * .6, sx, e_out(p)) + U * .012 * math.sin(math.pi * seg(t, .74, 1.1)), sy) if p > 0 else out
    return lambda t: k.corner(k.sky2().copy(), k.c["navy"]), [("san-pham", goods), ("huy-hieu", marks), ("khau-hieu", words)]


def _sky2(self):
    if not hasattr(self, "_s2"):
        self._s2 = self.glow_bg([(0, "#FFFFFF"), (0.4, "#EAF7FD"), (1.05, self.c["sky"]), (3, self.c["sky"])], 0.5, 0.62, 0.62, 0.72)
    return self._s2


Kit.sky2 = _sky2


def tet_title(k, rows, sizes, width, slant, extr, fonts):
    ims = [line([(nfc(r), fonts[i % len(fonts)], sizes[i % len(sizes)], "#FFFFFF")]) for i, r in enumerate(rows)]
    im = limit(stack(ims, k.U * .014), width)
    im = bend(im, lambda u: -im.shape[1] * math.tan(math.radians(slant)) * u)
    return shadow(extrude(im, *extr), 0, k.U * .006, k.U * .012, "#7A0A00", .45)


RIB = {True: [([(.335, -.06), (.375, .13), (.425, .185), (.475, .115), (.505, .17), (.515, .28), (.535, .40)], 1.6, 0.95),
              ([(.665, .77), (.685, .66), (.71, .535), (.75, .50), (.82, .62), (.90, .645), (1.04, .52)], 1.9, .88)],
       False: [([(-.04, .34), (.08, .41), (.18, .425), (.27, .39), (.33, .44), (.36, .52)], 1.6, 1.0),
               ([(.56, .70), (.63, .66), (.70, .615), (.79, .635), (.90, .675), (1.06, .635)], 1.9, 1.05)]}


def sc_box(k, s):
    W, H, U = k.W, k.H, k.U
    bg = k.fire_bg(*((0.63, 0.42, 0.50, 0.235, -32) if k.wide else (0.5, 0.55, 0.62, 0.32, -30)))
    bx, by = (W * 0.655, H * 0.455) if k.wide else (W * 0.5, H * 0.555)
    user = fit_h(k.img(s["box"], True), U * 0.72) if s.get("box") else None
    row = lineup(k, s["products"], U * 0.335 if k.wide else H * 0.155, 0.25) if s.get("products") else []
    cx, foot = (W * 0.235, H * 0.865) if k.wide else (W * 0.5, H * 0.915)
    refl = []
    for im, x, dy, o in row:   # ảnh soi bóng mặt sàn
        r = im[::-1].copy()
        r = (r.astype(np.float32) * np.clip(0.34 - np.arange(r.shape[0]) / (r.shape[0] * .75), 0, 1)[:, None, None]).astype(np.uint8)
        refl.append(r)
    head = tet_title(k, s["title"], [U * .085, U * .135][-min(2, len(s["title"])):], W * (.325 if k.wide else .8), 7, (U * .006, U * .007, "#C3200A"), [k.f["font_italic"]])
    hx, hy = (W * 0.235, H * 0.325) if k.wide else (W * 0.5, H * 0.235)
    note = limit(line([(nfc(s["note"]), k.f["font"], U * .024, "#FFFFFF")]), W * (.36 if k.wide else .86)) if s.get("note") else None
    flow = k.flowers([(.525, .10, .10, 1.35, 10), (.885, .50, .165, 1.45, -8), (.40, .83, .105, 1.5, 20)] if k.wide else
                     [(.14, .47, .12, 1.35, 10), (.88, .455, .18, 1.45, -8), (.12, .70, .13, 1.5, 20)])
    fire = k.bursts([(.10, .30, .16, 2.95), (.29, .17, .27, 3.15), (.80, .07, .22, 3.5), (.93, .22, .13, 3.65), (.13, .32, .15, 4.6), (.40, .10, .20, 4.75)] if k.wide else
                    [(.14, .20, .26, 2.95), (.84, .15, .36, 3.15), (.60, .07, .24, 3.5), (.10, .34, .2, 3.8), (.9, .36, .22, 4.6)], "#FFD9A0")
    rib = [(p, w, a) for p, w, a in RIB[k.wide]]
    full = [ribbon(W, H, p, U * .092 * a, w) for p, w, a in rib]
    d = s["dur"]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    away = np.hypot((xx - bx * .9) / W, (yy - by) / H) * 1.1

    def ribs(out, t, i):
        p = e_out(seg(t, 0.95 + i * .12, 1.65 + i * .12))
        if p <= 0: return out
        return over(out, full[i] if p >= 1 else ribbon(W, H, rib[i][0], U * .092 * rib[i][2], rib[i][1], 1 - p if i == 0 else 0, 1 if i == 0 else p))

    def gift(out, t):
        out = ribs(out, t, 0)
        p = e_out(seg(t, 0.05, 0.80))
        w = seg(t, 0.8, 1.15)
        z = mix(1.12, 1.0, p) - 0.03 * math.sin(math.pi * w)
        x, y = mix(W * 1.18, bx, p), mix(-H * .22, by, p) + U * .012 * math.sin(math.pi * w) + U * .004 * math.sin(max(0, t - 1.2) * 1.4)
        g = max(seg(t, 3.45, 4.1), seg(t, 5.55, 6.1) if t > 5.5 else 0) if t < 4.1 or t > 5.5 else 0
        if p > 0:
            if user is not None: put(out, shine(user, g), x, y, z, rot=mix(24, 0, p))
            else: out = k.box.draw(out, x, y, z, mix(-62, -33, p), mix(20, 38, p), mix(20, -9, p), gloss=g)
        return ribs(out, t, 1)

    def goods(out, t):
        for (im, x, dy, o), r in zip(row, refl):
            t0 = 1.15 + o * 0.42 + (0.12 if x > 0 else 0)
            p = seg(t, t0, t0 + 0.3)
            if p <= 0: continue
            px = cx + x * mix(0.62, 1, e_out(p))
            put(out, r, px, foot + dy + r.shape[0] / 2 + 1, k=p)
            put(out, im, px, foot + dy - im.shape[0] / 2, k=p)
        if note is not None: put(out, note, cx, foot + U * (.052 if k.wide else .06), k=seg(t, 2.35, 2.7))
        return out

    def words(out, t):
        p = seg(t, 2.45, 2.72)
        z = mix(0.35, 1.10, e_out(p)) - 0.10 * e_io(seg(t, 2.75, 3.25))
        return put(out, head, hx, hy, z, k=seg(t, 2.45, 2.56))

    def melt(out, t):   # cuối cảnh mọi thứ tan vào quầng sáng, còn lại nền cho cảnh sau
        q = seg(t, d - 0.24, d - 0.03)
        if q <= 0: return out
        out = over(out, cv2.multiply(bg, cv2.merge([(np.clip(q * 1.9 - away, 0, 1) * 255).astype(np.uint8)] * 4), scale=1 / 255))
        return k.corner(out, "#FFFFFF")
    return lambda t: k.corner(bg.copy(), "#FFFFFF"), [("phao-hoa", fire), ("hop-qua", gift), ("san-pham", goods), ("hoa", flow), ("tieu-de", words), ("tan", melt)]


def sc_faces(k, s):
    W, H, U = k.W, k.H, k.U
    bg = k.fire_bg(*((0.63, 0.42, 0.50, 0.235, -32) if k.wide else (0.5, 0.20, 0.55, 0.26, -20)))
    names = s.get("names", [])
    n = len(s["images"])
    if not 2 <= n <= 4: die("cảnh guong-mat cần 2-4 ảnh")
    x0, y0 = (0.27, 0.0) if k.wide else (0.0, 0.40)
    lean = [.055, -.065, .05]
    base = [mix(x0 if k.wide else 0, 1, (i + 1) / n) for i in range(n - 1)]
    if k.wide and n == 3: base = [.515, .80]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = np.clip((yy / H - y0) / (1 - y0), 0, 1)
    edges = [W * (b + (lean[i % 3] if k.wide else lean[i % 3] * .8) * v) for i, b in enumerate(base)]
    pans = []
    for i, name in enumerate(s["images"]):
        lo = edges[i - 1] if i else np.full_like(xx, W * x0 if k.wide else -9)
        hi = edges[i] if i < n - 1 else np.full_like(xx, W + 9)
        a, b = max(0, int(lo.min())), min(W, int(hi.max()) + 1)
        im = blank(W, H)
        ph = cover(k.img(name), b - a, round(H * (1 - y0)), s.get("focus", [0.3] * n)[i], name)
        im[H - ph.shape[0]:, a:b] = ph
        m = np.clip(xx - lo, 0, 1) * np.clip(hi - xx, 0, 1)
        if i == 0 and k.wide: m *= np.clip((xx - W * x0) / (W * .12), 0, 1)   # tan dần vào nền đỏ
        if not k.wide: m *= np.clip((yy - H * y0) / (H * .05), 0, 1)
        pans.append((im.astype(np.float32) * m[..., None], a, b))
    gold = blank(W, H)
    for i, e in enumerate(edges):
        P = np.array([[e[y, 0], y] for y in range(round(H * y0), H, 4)] + [[e[-1, 0], H]])
        cv2.polylines(gold, [(P * 8).round().astype(np.int32)], False, (*rgb("#F2B32C"), 255), max(2, round(U * .006)), cv2.LINE_AA, 3)
    sizes = [U * .175, U * .175, U * .085, U * .135]
    head = tet_title(k, s["title"], sizes if len(s["title"]) == 4 else [U * .16], W * (.235 if k.wide else .56), 7, (-U * .016, U * .013, "#FF8A00"), [k.f["font_italic"]])
    head = limit(head, 1e9, H * (.66 if k.wide else .27))
    hx, hy = (W * .172, H * .56) if k.wide else (W * .5, H * .255)
    tags = []
    for i, nm in enumerate(names[:n]):
        a, b = pair(nm) if "|" in nm else ("", nfc(nm))
        light = s.get("name_color", ["#D9141A", "#FFFFFF", "#D9141A"])[i % 3]
        rows = [line([(x, k.f["font_italic"], U * z, light)]) for x, z in ((a, .032), (b, .058)) if x]
        c0, c1 = pans[i][1], pans[i][2]
        tag = shadow(limit(stack(rows, U * .004, [-U * .02, 0][:len(rows)]), (c1 - c0) * .8), 0, U * .003, U * .006, "#FFFFFF" if light != "#FFFFFF" else "#7A2A10", .7)
        tags.append((tag, (c0 + c1) / 2 + (W * .035 if i == 0 and k.wide else 0), H * (y0 + (.105 if k.wide else .07))))
    fire = k.bursts([(.02, .32, .24, .75), (.17, .17, .15, .60), (.05, .34, .2, 2.6), (.19, .13, .14, 3.0), (.03, .3, .22, 4.0)] if k.wide else
                    [(.12, .24, .3, .75), (.88, .18, .24, .6), (.1, .3, .26, 2.6), (.9, .28, .24, 3.2)], "#FFB08A")
    T = [0.38, 1.42, 2.2, 2.9]

    def people(out, t):
        for i, (im, a, b) in enumerate(pans):
            p = seg(t, T[i], T[i] + 0.42)
            if p <= 0: continue
            if p < 1:   # khung đầu mở từ trên xuống, các khung sau mở từ trái sang; mép mềm
                soft = .35
                pos = (yy / H - y0) / (1 - y0) if i == 0 else (xx - a) / (b - a)
                m = np.clip((e_io(p) * (1 + soft) - pos) / soft, 0, 1)
                out = over(out, (im * m[..., None]).astype(np.uint8))
            else:
                if im.dtype != np.uint8: pans[i] = (im.round().astype(np.uint8), a, b)
                out = over(out, pans[i][0])
        for i, e in enumerate(edges):
            q = e_out(seg(t, T[i] + .2, T[i] + .6))
            if q > 0:
                y = round(mix(H * y0, H, q))
                xa, xb = int(e.min()) - 9, int(e.max()) + 9
                out[:y, max(0, xa):xb] = over(out[:y, max(0, xa):xb], gold[:y, max(0, xa):xb])
        return out

    def tagsf(out, t):
        for i, (im, x, y) in enumerate(tags):
            p = seg(t, T[i] + .62, T[i] + .95)
            put(out, im, x + U * .05 * (1 - e_out(p)), y, k=p)
        return out

    def words(out, t):
        z = mix(.12, 1.12, e_out(seg(t, 0, .36))) - .12 * e_io(seg(t, .5, 1.0))
        return put(out, head, hx + U * .05 * (1 - seg(t, 0, .4)), hy, z, k=seg(t, 0, .1))
    return lambda t: k.corner(bg.copy(), "#FFFFFF"), [("phao-hoa", fire), ("nguoi", people), ("ten", tagsf), ("tieu-de", words)]


def sc_give(k, s):
    W, H, U = k.W, k.H, k.U
    photo = k.img(s["image"])
    cut = round(photo.shape[0] * W / H)   # ảnh rộng hơn khung: focus_x 0 giữ bên trái, 1 giữ bên phải
    if cut < photo.shape[1]: photo = photo[:, round((photo.shape[1] - cut) * clamp(s.get("focus_x", 0.5))):][:, :cut]
    photo = cover(photo, round(W * 1.05), round(H * 1.05), s.get("focus", 0.4), s["image"])
    S = 2
    fr = np.zeros((H * S, W * S, 4), np.uint8)
    yy, xx = np.mgrid[0:H * S, 0:W * S].astype(np.float32)
    u, v = xx / (W * S), yy / (H * S)
    q = 1 if k.wide else .56   # khung dọc: dải cong mỏng lại theo bề cao
    top = q * (0.02 + 0.62 * np.clip(u - .36, 0, 1) ** 1.35)            # dải trên phải: phía trên đường này là xanh
    bot = 1 - q * (0.40 - 1.00 * u + 0.86 * u ** 2) if k.wide else 1 - .56 * (.52 - .62 * u + .40 * u ** 2)
    b1, b2 = np.array(rgb(k.c["blue"]), np.float32), np.array(rgb("#29C4F5"), np.float32)

    def region(d, th):   # d: khoảng cách vào trong vùng xanh (theo bề cao)
        g = np.clip(d / th, 0, 1)
        gold = ramp(np.clip(.25 + .5 * g + .25 * np.sin(u * 9), 0, 1))
        blue = b2 + (b1 - b2) * np.clip((d - th) / .22, 0, 1)[..., None]
        blue = blue * (1 - .35 * np.clip((d - th) / .4, 0, 1))[..., None]
        c = np.where((d < th)[..., None], gold, blue)
        a = np.clip(d * H * S, 0, 1)
        return c, a
    for d, th in ((top - v, .035 * q), (v - bot, .035 * q)):
        c, a = region(d, th)
        fr[..., :3] = np.where(a[..., None] > 0, c, fr[..., :3])
        fr[..., 3] = np.maximum(fr[..., 3], a * 255)
    # góc dưới phải ngả đỏ cam cho hợp hộp quà
    w = np.clip((u - .46) / .2, 0, 1) * np.clip((v - bot - .035 * q) * 40, 0, 1)
    warm = ramp(np.clip(1.6 - 1.1 * u + (v - .8) * .5, 0, 1), [(0, "#C4060A"), (.5, "#FF5A00"), (1, "#FFB648")])
    fr[..., :3] = fr[..., :3] * (1 - w[..., None]) + warm * w[..., None]
    fr = cv2.resize(fr, (W, H), interpolation=cv2.INTER_AREA)
    fr[..., :3] = np.minimum(fr[..., :3], fr[..., 3:4])
    tw = W * (.37 if k.wide else .72)
    tx = limit(line([(nfc(s["title"]), k.f["font_italic"], U * (.078 if k.wide else .088), "#FFFFFF")]), tw)
    a0 = .035 if k.wide else .06

    def wave(x): return float(np.interp(x * W * S, xx[0], bot[0])) * H * (.62 if k.wide else .8)
    base = wave(a0 + tx.shape[1] / W / 2)
    mid = float(np.interp((a0 + tx.shape[1] / W / 2) * W * S, xx[0], bot[0])) * H
    txt = shadow(bend(tx, lambda z: wave(a0 + z * tx.shape[1] / W) - base), 0, U * .005, U * .008, "#04338C", .5)
    tx0 = W * a0 + tx.shape[1] / 2
    ty0 = min(mid + H * (.10 if k.wide else .075), H * .985 - txt.shape[0] / 2)
    bx, by = (W * .755, H * .585) if k.wide else (W * .56, H * .66)
    user = fit_h(k.img(s["box"], True), U * .74) if s.get("box") else None
    hand = fit_h(k.img(s["hand"], True), U * (.62 if k.wide else .6) * s.get("hand_size", 1)) if s.get("hand") else None
    hp = s.get("hand_at", [.95, .80] if k.wide else [.93, .74])
    rib = [([(-.03, .22), (.03, .30), (.08, .20), (.10, .06), (.16, .03), (.22, -.05)], 1.7, 1.0),
           ([(.455, 1.05), (.47, .90), (.50, .80), (.525, .74), (.53, .66)], 1.5, .8)] if k.wide else \
          [([(-.03, .13), (.06, .17), (.16, .12), (.22, .04), (.34, .02), (.44, -.03)], 1.7, 1.0)]
    full = [ribbon(W, H, p, U * .095 * a, w2) for p, w2, a in rib]
    flow = k.flowers([(.52, .06, .10, .75, 0), (.67, .10, .13, .85, 12), (.80, .235, .10, .95, -14), (.01, .52, .13, 1.15, 0), (.085, .70, .10, 1.25, 25), (.49, .76, .10, 1.1, 9)] if k.wide else
                     [(.60, .06, .14, .75, 0), (.80, .16, .18, .85, 12), (.95, .24, .12, .95, -14), (.03, .55, .16, 1.15, 0), (.14, .63, .12, 1.25, 25)])
    fire = k.bursts([(.80, .05, .30, 1.1), (.97, .14, .30, 2.4), (.62, .03, .16, 2.3), (.93, .10, .26, 3.7)] if k.wide else
                    [(.85, .05, .4, 1.1), (.97, .12, .4, 2.4), (.7, .03, .3, 3.6)], "#CFEFFF")

    def bg(t):
        z = 1.03 - .03 * clamp(t / s["dur"])
        out = blank(W, H, "#FFFFFF")
        put(out, photo, W / 2, H / 2, z / 1.03)
        return out

    def frame(out, t):
        return k.corner(over(out, fr), "#FFFFFF", True)

    def gift(out, t):
        p = e_out(seg(t, .15, .80))
        for i in range(len(rib)):
            q = e_out(seg(t, .35 + .15 * i, .95 + .15 * i))
            if q > 0: out = over(out, full[i] if q >= 1 else ribbon(W, H, rib[i][0], U * .095 * rib[i][2], rib[i][1], 0, q))
        if p <= 0: return out
        dx, dy = (1 - p) * W * .55, (1 - p) * H * .12 + U * .004 * math.sin(max(0, t - .8) * 1.6)
        g = seg(t, 2.6, 3.2)
        if user is not None: put(out, shine(user, g), bx + dx, by + dy, 1, rot=mix(14, 0, p))
        else: out = k.box.draw(out, bx + dx, by + dy, 1.03, mix(-48, -31, p), mix(26, 33, p), mix(8, -7, p), gloss=g)
        if hand is not None: put(out, hand, hp[0] * W + dx, hp[1] * H + dy, 1)
        return out

    def words(out, t):
        p = seg(t, .75, 1.15)
        return put(out, txt, tx0 + (1 - e_out(p)) * W * .30, ty0 + (1 - e_out(p)) * H * .06, k=p)

    return bg, [("khung", frame), ("phao-hoa", fire), ("hop-qua", gift), ("hoa", flow), ("loi-chuc", words)]


def sc_logo(k, s):
    im = k.logo_im(k.c["navy"], k.U * .27)

    def mark(out, t): return put(out, im, k.W / 2, k.H / 2, 1 + .035 * t)
    return lambda t: blank(k.W, k.H, "#FFFFFF"), [("logo", mark)]


SCENES = {"loi-ich": sc_benefit, "dan-hang": sc_lineup, "hop-qua": sc_box, "guong-mat": sc_faces, "trao-tay": sc_give, "logo": sc_logo}
NEED = {"loi-ich": ("image", "title"), "dan-hang": ("products", "title"), "hop-qua": ("title",), "guong-mat": ("images", "title"), "trao-tay": ("image", "title"), "logo": ()}


def smoke_mask(W, H, seed=3):
    """Mặt nạ đám mây trắng nở từ giữa ra, dùng để lộ logo."""
    rng = np.random.default_rng(seed)
    n = sum(cv2.resize(rng.random((round(4 * 2 ** i), round(7 * 2 ** i))).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) / 2 ** i for i in range(4))
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.hypot((xx - W / 2) / max(W, H), (yy - H / 2) / max(W, H) * 1.2)
    return r + (n / n.max() - .5) * .22


def texts_of(v):
    if isinstance(v, str): return [v]
    if isinstance(v, (list, tuple)): return [x for i in v for x in texts_of(i)]
    return []


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    common(p, "1920x1080")
    p.add_argument("spec", nargs="?", help="tệp mô tả .json")
    p.add_argument("--mau", metavar="TEP", help="ghi tệp mô tả mẫu rồi dừng")
    p.add_argument("--music", help="nhạc nền")
    a = p.parse_args()
    if a.mau:
        if Path(a.mau).exists(): die(f"{a.mau} đã có, chọn tên khác")
        Path(a.mau).write_text(json.dumps(SAMPLE, ensure_ascii=False, indent=1), "utf-8")
        print(f"Đã ghi {a.mau}. Sửa tên ảnh, chữ rồi chạy lại với --sheet")
        return
    if not a.spec or not Path(a.spec).is_file(): die("cần tệp mô tả .json (tạo mẫu: --mau tet.json)")
    if a.music and not Path(a.music).is_file(): die(f"không thấy nhạc {a.music}")
    try: spec = json.loads(Path(a.spec).read_text("utf-8-sig"))
    except ValueError as e: die(f"{a.spec} sai cú pháp JSON: {e}")
    if not spec.get("scenes"): die("tệp mô tả chưa có 'scenes'")
    for i, s in enumerate(spec["scenes"], 1):
        if s.get("type") not in SCENES: die(f"cảnh {i}: type phải là một trong {', '.join(SCENES)}")
        for n in NEED[s["type"]]:
            if not s.get(n): die(f"cảnh {i} ({s['type']}) thiếu '{n}'")
        s["dur"] = float(s.get("dur", DUR[s["type"]]))
        if isinstance(s.get("title"), str) and s["type"] != "trao-tay": s["title"] = pair(s["title"])
    sh = show_from(a, "tvc tet")
    k = Kit(spec, Path(a.spec).resolve().parent, sh.W, sh.H)
    words = {}
    words["font"] = words["font_italic"] = k.brand + "".join(x for s in spec["scenes"] for q in ("title", "items", "names", "seals", "badge", "note", "box_title")
                                                             if s["type"] != "dan-hang" or q != "title" for x in texts_of(s.get(q, "")) if not x.lower().endswith(".png"))
    for f, t in words.items():
        no = missing(k.f[f], nfc(t).replace("|", "").replace("*", "")) if Path(k.f[f]).is_file() else []
        if no: die(f"font {Path(k.f[f]).name} không có chữ: {' '.join(no)}. Đổi '{f}' trong tệp mô tả")

    done, cloud = [], None
    for s in spec["scenes"]:
        s["dur"] = sh.snap(s["dur"])
        done.append((s, *SCENES[s["type"]](k, s)))

    def flat(i):
        """Cả cảnh i trong một hàm vẽ, kèm mây trắng mở logo ở cuối cảnh nếu cảnh sau là logo."""
        s, bg, parts = done[i]

        def fn(t):
            out = bg(t)
            for _, f in parts: out = f(out, t + 1e-4)
            return out
        return fn

    def reveal(prev, nxt, dur):
        nonlocal cloud
        cloud = smoke_mask(sh.W, sh.H) if cloud is None else cloud

        def fn(out, t):
            q = seg(t, dur - .30, dur)
            if q <= 0: return out
            m = (np.maximum(np.clip((q ** 1.5 * .85 - cloud) / .12, 0, 1), q * q * .8) * 255).astype(np.uint8)
            return over(out, cv2.multiply(nxt(0), cv2.merge([m] * 4), scale=1 / 255))
        return fn
    for i in range(len(done) - 1):
        if done[i + 1][0]["type"] == "logo" and done[i][0]["type"] != "logo":
            done[i][2].append(("may-trang", reveal(None, flat(i + 1), done[i][0]["dur"])))
    split, t0 = bool(a.capcut) and not (a.out or a.sheet), 0.0
    if a.capcut and not split: die("--capcut chạy riêng, không kèm --out hay --sheet")
    for i, (s, bg, parts) in enumerate(done):
        if not split: sh.scenes.append(Layer(s["type"], 0, s["dur"], flat(i)))
        else:
            sh.scenes.append(Layer(s["type"], 0, s["dur"], bg))
            for name, f in parts:
                a0 = max(0.0, s["dur"] - .30) if name in ("may-trang", "tan") else 0.0
                sh.overlays.append(Layer(f"{s['type']}-{name}", t0 + a0, s["dur"] - a0, lambda t, f=f, a0=a0: f(blank(sh.W, sh.H), t + a0 + 1e-4)))
        t0 += s["dur"]
    if a.music: sh.audio.append({"src": a.music, "start": 0, "duration": t0, "volume": 0.9, "fade_out": 0.8})
    deliver(sh, a)


if __name__ == "__main__":
    main()
