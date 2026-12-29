"""Phần dùng chung của introkit.py và intropost.py: người, chữ, chất liệu. Không chạy riêng."""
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
from layerkit import (FONT, Layer, blank, clamp, common, deliver, detect_beats, die, e_io, e_out, fade,  # noqa: E402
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
        cut, *more = cut.split("+")
        self.file, self.photo = Path(cut), photo or None
        self.poses = [self] + [Person(m) for m in more]            # giant: các dáng khác của cùng một người, "a.png+b.png"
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

    share = None                                                    # --head: đầu chiếm bao nhiêu phần chiều cao ảnh đã cắt sát

    def head(self):
        """Đầu trong ảnh đã cắt sát: (tâm x, đỉnh, chiều cao đầu gồm cả tóc, mũ), điểm ảnh."""
        h = self.cut.shape[0]
        if not self.share:
            self.share = 0.27 if self.half else 0.155               # tỉ lệ thường gặp, dùng khi không thấy cổ
            solid_ = self.cut[..., 3] > 128
            for _ in range(2):
                x = min(solid_.shape[1] - 1, round(self._axis(self.share)))
                w = np.zeros(round(h * .56))
                for y in range(len(w)):                             # bề ngang của mảng liền chứa trục đầu
                    if solid_[y, x]:
                        gap = np.flatnonzero(~solid_[y])
                        k = np.searchsorted(gap, x)
                        w[y] = (gap[k] if k < len(gap) else solid_.shape[1]) - (gap[k - 1] if k else -1)
                w = np.convolve(w, np.ones(max(3, h // 100)) / max(3, h // 100), "same")
                top = np.maximum.accumulate(w)
                low = [y for y in range(round(h * .08), len(w) - 2) if w[y] < top[y] * .72 and w[y] == w[max(0, y - h // 40):y + h // 40].min() and w[y:].max() > w[y] * 1.5]
                if low:                                             # chỗ thắt đầu tiên dưới khối tóc là cổ
                    y = low[0] + int(np.argmin(w[low[0]:low[0] + round(h * .08)]))
                    self.share = clamp(y / h, .15, .52)           # sàn .15: người đầu nhỏ không bị phóng quá to
        return self._axis(self.share), 0, round(h * self.share)

    def _axis(self, share):
        w = (self.cut[:max(4, round(self.cut.shape[0] * share)), :, 3] > 128).sum(0).astype(np.float64) ** 2      # đầu là khối cao nhất; kiếm, tay giơ thì mỏng
        return float((w * np.arange(len(w))).sum() / max(1, w.sum()))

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
