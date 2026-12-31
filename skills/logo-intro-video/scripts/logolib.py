"""Dụng cụ chung của logokit.py và logo3d.py: nội suy, đặt ảnh, chữ, logo. Không chạy riêng."""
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
from layerkit import blank, cv2, die, e_io, from_pil, load, mix, rgb  # noqa: E402

SANS = "C:/Windows/Fonts/seguibl.ttf"   # Segoe UI Black: đủ dấu tiếng Việt
SERIF = "C:/Windows/Fonts/cambriab.ttf"
SLANT = "C:/Windows/Fonts/seguibli.ttf"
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
