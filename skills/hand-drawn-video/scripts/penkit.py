"""Nét vẽ tay và chữ viết tay chạy trên clip: khoanh, gạch chân, mũi tên, ghi chú, chữ ký có tia sáng, viền phác quanh người.

    python penkit.py list
    python penkit.py clip.mp4 --mark "khoanh | 0.5,0.4,0.4,0.2 | 1.0" --mark "muiten | 0.2,0.75,0.4,0.52 | 1.6" --out ve.mp4
    python penkit.py clip.mp4 --note "Góc này đẹp nhất | 0.3,0.8 | 2 | co=0.07" --capcut du-an
    python penkit.py nen.jpg  --sign "Minh Anh | 0.5,0.5 | 0.4 | mau=#7FD4FF" --dur 5 --out chu-ky.mp4
    python penkit.py nguoi.jpg --trace nguoi-tach-nen.png --out vien.mp4

Mỗi mục là "nội dung | toạ độ | giây | tuỳ chọn". Toạ độ 0-1 theo khung hình, trái trên là 0,0.
Giây có thể ghi p3 = phách thứ 3 của --music. Mỗi nét vẽ là một lớp trong suốt riêng.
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
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
from layerkit import cv2  # noqa: E402  (báo cách cài nếu thiếu)
from layerkit import (IMG, Clip, Layer, blank, clamp, common, cover, deliver, detect_beats, die, fade, load, media_dur,  # noqa: E402
                      over, rgb, run, seg, show_from)

FXKIT = Path(__file__).resolve().parents[2] / "video-effects" / "scripts"
HAND = ("C:/Windows/Fonts/segoescb.ttf", "C:/Windows/Fonts/segoesc.ttf", "C:/Windows/Fonts/Inkfree.ttf")
PENS = {"long": "bút lông đặc", "phan": "phấn sần", "neon": "nét phát sáng", "nhan": "bút nhấn dòng trong suốt"}
SHAPES = {
    "khoanh": "vòng khoanh tay lố một đoạn; tâm x,y và rộng,cao",
    "gach": "gạch chân; tâm x,y và rộng (thêm số thứ tư để cao tuỳ ý)",
    "gach2": "gạch chân hai lượt",
    "song": "gạch chân lượn sóng",
    "nhan": "tô bút nhấn lên chữ; tâm x,y và rộng,cao",
    "khung": "khung chữ nhật vẽ tay",
    "cheo": "dấu X",
    "tick": "dấu đúng",
    "sao": "ngôi sao một nét",
    "tim": "trái tim",
    "tia": "các tia toả quanh vật; tâm x,y và rộng,cao của vật",
    "to": "tô nguệch ngoạc kín vùng",
    "muiten": "mũi tên cong; x,y đầu rồi x,y đích",
}


def is_photo(p): return Path(p).suffix.lower() in IMG


def has_audio(p):
    return bool(run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", p]).strip())


# ---------------------------------------------------------------- đường nét
def resample(p, step):
    p = np.asarray(p, np.float64)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    n = max(2, int(d[-1] / step) + 1)
    s = np.linspace(0, d[-1], n)
    return np.stack([np.interp(s, d, p[:, 0]), np.interp(s, d, p[:, 1])], 1)


def wobble(p, r, amp, wave):
    """Lệch nhẹ, êm theo chiều dài nét như tay người."""
    n = len(p)
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    k = max(4, int(d[-1] / wave) + 3)
    s = np.linspace(0, d[-1] or 1, k)
    out = p.copy()
    for a in (0, 1):
        v = np.interp(d, s, r.normal(0, amp, k))
        w = min(9, n // 2 * 2 - 1)
        out[:, a] += np.convolve(np.pad(v, w // 2, "edge"), np.ones(w) / w, "valid")[:n] if w > 2 else v
    return out


def shape(kind, v, W, H, r):
    """Danh sách nét (px) của một hình."""
    u = min(W, H)
    if kind == "muiten":
        a, b = np.array([v[0] * W, v[1] * H]), np.array([v[2] * W, v[3] * H])
        d = b - a
        L = np.hypot(*d)
        if L < u * 0.05: die("muiten: đầu và đích quá gần nhau")
        n = np.array([-d[1], d[0]]) / L
        m = (a + b) / 2 + n * L * 0.22 * (1 if d[0] >= 0 else -1) * (-1 if d[1] > 0 else 1)
        s = np.linspace(0, 1, 60)[:, None]
        body = (1 - s) ** 2 * a + 2 * (1 - s) * s * m + s * s * b
        t = b - m
        th, hd = math.atan2(t[1], t[0]), min(L * 0.32, u * 0.09)
        wing = [b - hd * np.array([math.cos(th + q), math.sin(th + q)]) for q in (0.55, -0.5)]
        return [body, np.array([wing[0], b, wing[1]])]
    x, y, w, h = v[0] * W, v[1] * H, v[2] * W, v[3] * H
    s = np.linspace(0, 1, 90)
    if kind == "khoanh":
        th = math.radians(-125) + s * math.radians(415)
        k = 0.95 + 0.11 * s
        return [np.stack([x + w / 2 * k * np.cos(th), y + h / 2 * k * np.sin(th)], 1)]
    if kind in ("gach", "gach2"):
        c = lambda q, dy: np.stack([x - w / 2 + w * q, y + dy + (h * 0.5 or u * 0.008) * np.sin(q * math.pi)], 1)  # noqa: E731
        if kind == "gach": return [c(s, 0)]
        back = c(s[::-1] * 0.94 + 0.03, u * 0.02)
        return [np.concatenate([c(s, 0), back, c(s * 0.7 + 0.15, u * 0.036)])]
    if kind == "song":
        n = max(3, round(w / (u * 0.07)))
        return [np.stack([x - w / 2 + w * s, y + (h / 2 or u * 0.012) * np.sin(s * n * 2 * math.pi)], 1)] if n <= 9 else [np.stack([x - w / 2 + w * q, y + (h / 2 or u * 0.012) * np.sin(q * n * 2 * math.pi)], 1) for q in [np.linspace(0, 1, n * 12)]]
    if kind == "nhan": return [np.array([[x - w / 2, y + h * 0.04], [x + w / 2, y - h * 0.04]])]
    if kind == "khung":
        a, b, o = w / 2, h / 2, u * 0.018
        return [np.array([[x - a - o, y - b], [x + a, y - b], [x + a, y + b], [x - a, y + b], [x - a, y - b - o]])]
    if kind == "cheo": return [np.array([[x - w / 2, y - h / 2], [x + w / 2, y + h / 2]]), np.array([[x + w / 2, y - h / 2], [x - w / 2, y + h / 2]])]
    if kind == "tick": return [np.array([[x - w / 2, y + h * 0.05], [x - w * 0.12, y + h / 2], [x + w / 2, y - h / 2]])]
    if kind == "sao":
        th = [math.radians(126 + 144 * i) for i in range(6)]
        return [np.array([[x + w / 2 * math.cos(q), y + h / 2 * math.sin(q)] for q in th])]
    if kind == "tim":
        q = s * 2 * math.pi
        return [np.stack([x + w / 2 * np.sin(q) ** 3, y - h / 2 * (13 * np.cos(q) - 5 * np.cos(2 * q) - 2 * np.cos(3 * q) - np.cos(4 * q)) / 15], 1)]
    if kind == "tia":
        n, out = 12, []
        for i in range(n):
            q = math.radians(-90 + 360 / n * i)
            k = u * (0.075 if i % 2 else 0.05) * r.uniform(0.85, 1.15)
            p = np.array([x + w / 2 * math.cos(q), y + h / 2 * math.sin(q)])
            e = np.array([math.cos(q), math.sin(q)])
            out.append(np.stack([p + e * u * 0.02, p + e * (u * 0.02 + k)]))
        return out
    n = max(4, round(w / (u * 0.028)))  # to: nét đưa qua đưa lại
    return [np.array([[x - w / 2 + w * i / n, y + (h / 2 if i % 2 else -h / 2) * r.uniform(0.86, 1)] for i in range(n + 1)])]


def draw(size, strokes, lw, k, taper=True, square=False):
    """Mặt nạ các nét đã vẽ tới tỉ lệ k (theo tổng chiều dài)."""
    W, H = size
    m = np.zeros((H, W), np.uint8)
    n = [len(s) for s in strokes]
    left = k * sum(n)
    for s, c in zip(strokes, n):
        q = min(c, int(round(left)))
        left -= c
        if q < 2: break
        p = np.round((s[:q] - 0.5) * 16).astype(np.int32)
        if square:  # đầu bút phẳng
            d = s[q - 1] - s[0]
            d = np.array([-d[1], d[0]]) / (np.hypot(*d) or 1) * lw / 2
            cv2.fillPoly(m, [np.round((np.array([s[0] - d, s[q - 1] - d * 0.92, s[q - 1] + d * 1.04, s[0] + d]) - 0.5) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
            continue
        if not taper:
            cv2.polylines(m, [p], False, 255, max(1, round(lw)), cv2.LINE_AA, 4)
            continue
        i = np.arange(q - 1)
        w = lw * (0.55 + 0.45 * np.clip(np.minimum(i / 7, (c - 1 - i) / 7), 0, 1)) * (0.92 + 0.10 * np.sin(i * 0.13 + c))
        for a, b, v in zip(p[:-1], p[1:], w): cv2.line(m, tuple(map(int, a)), tuple(map(int, b)), 255, max(1, round(v)), cv2.LINE_AA, 4)
    return m


class Ink:
    """Đổi mặt nạ nét thành màu theo loại bút."""

    def __init__(self, W, H, u):
        self.W, self.H, self.u, self._g = W, H, u, None

    @property
    def grit(self):
        if self._g is None:
            r = np.random.default_rng(7)
            f = cv2.GaussianBlur(r.random((self.H, self.W), np.float32), (0, 0), max(0.7, self.u / 900))
            f = (f - f.mean()) / f.std()
            self._g = np.clip(175 + f * 90, 45, 255).astype(np.uint8)
        return self._g

    def soft(self, m, r, gain):
        s = cv2.GaussianBlur(cv2.resize(m, (self.W // 4, self.H // 4), interpolation=cv2.INTER_AREA), (0, 0), max(0.6, r / 4))
        return cv2.convertScaleAbs(cv2.resize(s, (self.W, self.H)), alpha=gain)

    def tint(self, m, c): return cv2.merge([*(cv2.convertScaleAbs(m, alpha=v / 255) for v in rgb(c)), m])

    def paint(self, m, color, pen, flick=1.0):
        if not m.any(): return blank(self.W, self.H)
        z, u = np.zeros_like(m), self.u
        if pen == "nhan": return self.tint(cv2.convertScaleAbs(m, alpha=0.45), color)
        if pen == "phan": m = cv2.multiply(m, self.grit, scale=1 / 255)
        if pen == "neon":
            g = over(self.tint(self.soft(m, u * 0.028, 1.5 * flick), color), self.tint(self.soft(m, u * 0.008, 1.5 * flick), color))
            core = cv2.erode(m, np.ones((3, 3), np.uint8), iterations=max(1, round(u / 700)))
            return over(over(g, self.tint(m, color)), self.tint(cv2.GaussianBlur(core, (0, 0), max(0.6, u / 900)), "#FFFFFF"))
        sh = self.soft(cv2.warpAffine(m, np.float32([[1, 0, u * 0.002], [0, 1, u * 0.004]]), (self.W, self.H)), u * 0.006, 0.55)
        return over(cv2.merge([z, z, z, sh]), self.tint(m, color))


# ---------------------------------------------------------------- mục người dùng ghi
def options(s, name, known):
    o = {}
    for w in s.split():
        k, _, v = w.partition("=")
        if k not in known or not v: die(f"{name}: không hiểu tuỳ chọn '{w}'. Có: {', '.join(x + '=' for x in known)}")
        try: o[k] = v if known[k] is str else known[k](v)
        except ValueError: die(f"{name}: {k}= cần một số")
    if "mau" in o: rgb(o["mau"])
    if "but" in o and o["but"] not in PENS: die(f"{name}: but= có {', '.join(PENS)}")
    return o


KNOWN = {"mau": str, "but": str, "net": float, "ve": float, "den": float, "co": float}


def item(c, s, kind):
    """'nội dung | toạ độ | giây | tuỳ chọn' -> dict."""
    f = [x.strip() for x in s.split("|")]
    if len(f) < 3: die(f'--{kind} "{s}" cần dạng "nội dung | toạ độ | giây | tuỳ chọn"')
    try: v = [float(x) for x in f[1].split(",")]
    except ValueError: die(f'--{kind} "{f[0]}": toạ độ là các số cách nhau bằng dấu phẩy')
    if any(not -0.2 <= x <= 1.5 for x in v): die(f'--{kind} "{f[0]}": toạ độ tính theo khung hình, từ 0 đến 1')
    o = {"mau": c.a.color, "but": c.a.pen, **options(f[3] if len(f) > 3 else "", f'--{kind} "{f[0]}"', KNOWN)}
    try:
        if f[2][:1] in "pP":
            k = int(f[2][1:])
            if not 1 <= k <= len(c.beats): die(f'--{kind} "{f[0]}": đoạn này có {len(c.beats)} phách')
            t = c.beats[k - 1]
        else: t = float(f[2])
    except ValueError: die(f'--{kind} "{f[0]}": giây ghi số như 1.5, hoặc p3 là phách thứ 3')
    end = min(o.get("den", c.total), c.total)
    if not 0 <= t < end - 0.2: die(f'--{kind} "{f[0]}": bắt đầu lúc {t:g}s nhưng kết thúc lúc {end:g}s')
    for k, lo, hi in (("net", 0.1, 6), ("ve", 0.05, 20), ("co", 0.02, 0.5)):
        if k in o and not lo <= o[k] <= hi: die(f'--{kind} "{f[0]}": {k}= từ {lo:g} đến {hi:g}')
    return {"text": f[0], "v": v, "t": c.sh.snap(t), "end": c.sh.snap(end), **o}


class Ctx:
    def __init__(self, a, sh, total):
        self.a, self.sh, self.total = a, sh, total
        self.W, self.H, self.fps, self.u = sh.W, sh.H, sh.fps, min(sh.W, sh.H)
        self.lw, self.ink, self._b = self.u * 0.0105 * a.width, Ink(sh.W, sh.H, min(sh.W, sh.H)), None

    @property
    def beats(self):
        if self._b is None:
            if not self.a.music: die("ghi giây theo phách (p3) thì cần --music")
            bpm, _, *_ = r = detect_beats(self.a.music, self.a.music_in)
            per, first = 60 / bpm, r[1][0]
            print(f"  nhạc {bpm:.1f} BPM, phách đầu ở {first:.2f}s")
            self._b = np.arange(first, self.total, per).tolist()
        return self._b

    def boil(self, t): return int(t * self.a.boil + 1e-6) % 3 if self.a.boil else 0

    def add(self, name, it, fn):
        """Thêm lớp; nếu có den= thì tan nhanh ở cuối."""
        d = it["end"] - it["t"]
        cut = it["end"] < self.total - 1e-6
        self.sh.overlays.append(Layer(name, it["t"], self.sh.snap(d), (lambda t: fade(fn(t), 1 - seg(t, d - 0.25, d - 0.02))) if cut else fn))


def flicker(t): return 1 + 0.12 * math.sin(t * 23) * math.sin(t * 7.1)


def ease(p): return 0.45 * p + 0.55 * p * p * (3 - 2 * p)


def mark(c, s, i):
    it = item(c, s, "mark")
    kind, v, W, H = it["text"], it["v"], c.W, c.H
    if kind not in SHAPES: die(f"--mark: không có hình '{kind}'. Có: {', '.join(SHAPES)}")
    if kind in ("gach", "gach2", "song") and len(v) == 3: v = v + [0.0]
    if len(v) != 4: die(f"--mark {kind}: cần 4 số ({SHAPES[kind]})")
    if kind != "muiten" and (v[2] <= 0 or (v[3] <= 0 and kind not in ("gach", "gach2", "song"))): die(f"--mark {kind}: rộng, cao phải lớn hơn 0")
    pen = "nhan" if kind == "nhan" and "but=" not in s else it["but"]
    lw = v[3] * H if kind == "nhan" else c.lw * it.get("net", 1)
    if kind == "nhan" and "mau=" not in s: it["mau"] = "#FFE14D"
    base = shape(kind, v, W, H, np.random.default_rng(c.a.seed + i))
    sets = []
    for b in range(3):  # ba bản lệch nhẹ, thay nhau cho nét sống
        r = np.random.default_rng(c.a.seed * 100 + i * 10 + b)
        q = np.random.default_rng(c.a.seed * 100 + i)
        st = [resample(p, c.u * 0.008) for p in base]
        if kind != "nhan":
            st = [wobble(p, q, c.u * 0.0035, c.u * 0.16) for p in st]
            st = [wobble(p, r, c.u * 0.0016, c.u * 0.07) for p in st]
        sets.append(st)
    long = sum(len(p) for p in base and sets[0]) * c.u * 0.008
    dur = it.get("ve") or clamp(long / (c.u * 3.2), 0.22, 1.1)

    def fn(t):
        k = ease(clamp((t + 1 / c.fps) / dur))
        st = sets[c.boil(t)]
        if kind == "tia": st = [p[:max(2, round(len(p) * k))] for p in st]; k = 1  # các tia bung cùng lúc
        return c.ink.paint(draw((W, H), st, lw, k, pen != "nhan", kind == "nhan"), it["mau"], pen, flicker(t))
    c.add(f"net-{i + 1}-{kind}", it, fn)


TONE = {"\u0300": [(-.13, -.10), (.08, .05)], "\u0301": [(-.08, .05), (.13, -.10)], "\u0309": [(-.07, -.08), (.03, -.13), (.09, -.06), (.03, .0), (.0, .06)],
        "\u0303": [(-.17, .03), (-.09, -.06), (.02, .0), (.10, .03), (.18, -.06)], "\u0323": None}


class Hand:
    """Viết chữ Việt bằng font viết tay thiếu dấu: lấy chữ gốc của font, tự vẽ móc ơ ư, gạch đ, dấu thanh bằng nét bút."""

    def __init__(self, path, size):
        self.f, self.z, self.box = ImageFont.truetype(path, size), size, {}
        self.nil, self.horns = bytes(self.f.getmask("\uffff")), {}
        self.w = max(2.0, 1.6 * cv2.distanceTransform((self.draw("l") > 110).astype(np.uint8), cv2.DIST_L2, 5).max())  # bề dày nét thật của font

    def draw(self, ch):
        """Một chữ trên ô vuông 3z, gốc chữ ở (z, 2z)."""
        im = Image.new("L", (self.z * 3, self.z * 3))
        ImageDraw.Draw(im).text((self.z, self.z * 2), ch, 255, self.f, "ls")
        return np.array(im)

    def horned(self, ch):
        """Thân chữ o, u đã bỏ nét đuôi (móc mọc từ thân, không từ đuôi), chỗ mọc móc, mép trái và phải của thân."""
        if ch not in self.horns:
            a, z, w = self.draw(ch), self.z, self.w
            y, x = np.nonzero(a > 110)
            top, h = y.min(), y.max() - y.min()
            if ch in "oO":
                R = x[abs(y - top - h * 0.6) < h * 0.08].max()
                a[:, R + 1:] = 0
                row = np.nonzero((a[round(top + h * 0.2):round(top + h * 0.3)] > 110).any(0))[0].max()
                hx, hy = row - w * 0.5, top + h * 0.25
            else:
                half = x > (x.min() + x.max()) / 2
                hy = y[half].min()
                hx = x[half][y[half] <= hy + w * 0.4].mean()
                R = min(x.max(), round(hx + z * 0.17))
                cut = np.nonzero(a[:, R] > 110)[0] if R < x.max() else []
                a[:, R + 1:] = 0
                im = Image.fromarray(a)
                if len(cut): ImageDraw.Draw(im).ellipse([R - len(cut) * 0.4, cut.mean() - len(cut) * 0.42, R + len(cut) * 0.4, cut.mean() + len(cut) * 0.42], fill=255)  # đầu đuôi tròn lại
                a, hy = np.array(im), hy + w * 0.45
            self.horns[ch] = Image.fromarray(a), hx - z, hy - z * 2, x.min() - z, R - z
        return self.horns[ch]

    def has(self, ch):
        m = self.f.getmask(ch)
        return ch.isspace() or (bytes(m) != self.nil and m.getbbox() is not None)

    def ink(self, ch):
        """Khung mực (trái, trên, phải, dưới) so với gốc chữ, và mép phải của riêng phần đỉnh."""
        if ch not in self.box:
            z = self.z
            im = Image.new("L", (z * 3, z * 3))
            ImageDraw.Draw(im).text((z, z * 2), ch, 255, self.f, "ls")
            y, x = np.nonzero(np.array(im) > 90)
            hi = x[y <= y.min() + (y.max() - y.min()) * 0.28] if ch in "uUoO" else x
            self.box[ch] = tuple(int(v) - o for v, o in ((x.min(), z), (y.min(), z * 2), (x.max(), z), (y.max(), z * 2), (hi.max(), z)))
        return self.box[ch]

    def line(self, d, x, y, text):
        """Viết (d=None thì chỉ đo) một dòng từ x, chân chữ y; trả bề ngang."""
        z, x_in, w = self.z, x, self.w

        def pen(p, thin=0.0):
            if d is None: return
            p = np.array([p[0], *p, p[-1]], np.float64)
            for i in range(1, len(p) - 2):
                for t in np.linspace(0, 1, 24):
                    q = 0.5 * (2 * p[i] + (p[i + 1] - p[i - 1]) * t + (2 * p[i - 1] - 5 * p[i] + 4 * p[i + 1] - p[i + 2]) * t * t + (3 * p[i] - p[i - 1] - 3 * p[i + 1] + p[i + 2]) * t ** 3)
                    k = w / 2 * (1 - thin * (i - 1 + t) / (len(p) - 3))  # thon dần về cuối nét
                    d.ellipse((q[0] - k, q[1] - k, q[0] + k, q[1] + k), fill=255)

        for ch in unicodedata.normalize("NFC", text):
            if self.has(ch):
                if d: d.text((x, y), ch, 255, self.f, "ls")
                x += self.f.getlength(ch)
                continue
            q = unicodedata.normalize("NFD", ch)
            tones, horn = [m for m in q[1:] if m in TONE], "\u031b" in q
            b = unicodedata.normalize("NFC", "".join(m for m in q if m not in TONE and m != "\u031b"))
            if ch in "đĐ": b = "d" if ch == "đ" else "D"
            breve = "\u0306" in q and not self.has(b)
            if breve: b = q[0]
            if not self.has(b): die(f"font viết tay không có chữ '{ch}', đổi --font")
            body = self.horned(q[0]) if horn else None
            if d and horn: d.bitmap((round(x) - z, round(y) - z * 2), body[0], fill=255)
            elif d: d.text((x, y), b, 255, self.f, "ls")
            core = self.ink("ı" if q[0] == "i" and self.has("ı") else q[0])
            full = self.ink(b)
            top, mid = y + (core[1] if q[0] != "i" else full[1]), x + ((body[3] + body[4]) if horn else (core[0] + core[4])) / 2
            if horn: top, mid = top - z * .045, mid - z * .035  # dấu thanh né móc
            if ch == "đ": pen([(x + full[2] - z * .24, y + full[1] + z * .17), (x + full[2] + z * .07, y + full[1] + z * .15)])
            if ch == "Đ": pen([(x + full[0] - z * .06, y + (full[1] + full[3]) / 2), (x + full[0] + z * .24, y + (full[1] + full[3]) / 2)])
            if horn:  # móc mọc liền từ vai phải của thân chữ, cong lên rồi hơi ngả vào
                hx, hy = x + body[1], y + body[2]
                pen([(hx, hy), (hx + z * .07, hy - z * .005), (hx + z * .115, hy - z * .05), (hx + z * .105, hy - z * .115)], 0.35)
            hat = b != q[0]
            if breve:
                pen([(mid - z * .11, top - z * .16), (mid, top - z * .09), (mid + z * .11, top - z * .16)])
                top -= z * .08
            for m in tones:
                if m == "\u0323":
                    k = w * .72
                    cy = y + max(core[3], 0) + z * .15
                    if d: d.ellipse((mid - k, cy - k, mid + k, cy + k), fill=255)
                    continue
                up = y + full[1] if hat else top
                cx, cy = (mid + z * .20, up - z * .02) if hat and m != "\u0303" else (mid, up - z * .12)
                pen([(cx + u * z, cy + v * z) for u, v in TONE[m]], 0.3 if m in "\u0300\u0301" else 0.0)
            x += max(body[4] + z * .06, body[1] + z * .115 + w * .5 + z * .05) if horn else self.f.getlength(b)  # chừa chỗ cho móc, không đè chữ sau
        return x - x_in


def script(c, it, kind):
    """Chữ viết tay: mặt nạ chữ, đường đi của ngòi bút, và lúc mực tới từng điểm ảnh (0-1)."""
    if not (FXKIT / "fxkit.py").is_file(): die(f"chữ viết tay cần skill video-effects cạnh skill này ({FXKIT / 'fxkit.py'})")
    if str(FXKIT) not in sys.path: sys.path.insert(0, str(FXKIT))
    from fxkit import strokes, thin  # tìm đường đi của ngòi bút
    font = c.a.font or next((p for p in HAND if Path(p).is_file()), None)
    if not font or not Path(font).is_file(): die("không thấy font viết tay, ghi --font tệp.ttf")
    rows = it["text"].replace("\\n", "\n").split("\n")
    if not it["text"].strip(): die(f"--{kind}: chưa có chữ")
    z = it.get("co") or (0.15 if kind == "sign" else 0.085)
    S = 2  # vẽ lớn gấp đôi rồi thu lại cho mép mịn
    f = Hand(font, max(12, round(c.u * z)) * S)
    wide = [f.line(None, 0, 0, r) / S for r in rows]
    if max(wide) > c.W * 0.92:
        f = Hand(font, max(12, int(f.z / S * c.W * 0.92 / max(wide))) * S)
        wide = [f.line(None, 0, 0, r) / S for r in rows]
        if it.get("co"): print(f'  "{it["text"][:20]}" quá rộng, thu cỡ chữ còn {f.z / S / c.u:.3f}')
    size = f.z / S
    if len(it["v"]) != 2: die(f'--{kind} "{it["text"]}": toạ độ cần 2 số x,y là tâm chữ')
    x, y, lh = it["v"][0] * c.W, it["v"][1] * c.H, size * 1.4
    lo = c.W * 0.03 + max(wide) / 2
    if not lo <= x <= c.W - lo:  # kéo chữ vào trong khung
        x = clamp(x, lo, c.W - lo)
        print(f'  "{it["text"][:20]}" chạm mép khung, dời tâm về x={x / c.W:.2f}')
    M = Image.new("L", (c.W * S, c.H * S))
    d = ImageDraw.Draw(M)
    for i, r in enumerate(rows): f.line(d, (x - wide[i] / 2) * S, (y + (i - (len(rows) - 1) / 2) * lh + size * 0.28) * S, r)
    M = np.array(M.resize((c.W, c.H), Image.BOX))
    ys, xs = np.nonzero(M)
    if not len(ys): die(f'--{kind} "{it["text"]}": chữ nằm ngoài khung')
    x0, x1, y0, y1 = max(0, xs.min() - 4), min(c.W, xs.max() + 5), max(0, ys.min() - 4), min(c.H, ys.max() + 5)
    crop = M[y0:y1, x0:x1]
    K = max(1, round(size / 90))
    sm = cv2.resize(crop, (max(8, crop.shape[1] // K), max(8, crop.shape[0] // K)), interpolation=cv2.INTER_AREA) > 100
    ss = [s for s in strokes(thin(np.pad(sm, 2))) if len(s) > 1]
    if not ss: die(f"--{kind}: không dò được nét chữ, đổi --font hoặc tăng co=")
    fx, fy = crop.shape[1] / sm.shape[1], crop.shape[0] / sm.shape[0]
    ss = [(np.array(s, np.float64) - 2) * (fx, fy) + (x0, y0) for s in ss]
    top = y - (len(rows) - 1) / 2 * lh - lh / 2

    def key(s):  # đi từng dòng, trái sang phải; dấu đi sau thân chữ
        return (int(clamp((s[:, 1].mean() - top) // lh, 0, len(rows) - 1)), s[:, 0].min() + (size * 0.35 if len(s) * K < size * 0.35 else 0))
    pts, at, run_ = [], [], 0.0
    for s in sorted(ss, key=key):
        if pts: run_ += min(size * 0.15, np.hypot(*(s[0] - pts[-1])) * 0.35)
        for j, q in enumerate(s):
            if j: run_ += np.hypot(*(q - s[j - 1]))
            pts.append(q)
            at.append(run_)
    P, at = np.array(pts), np.array(at) / max(run_, 1)
    seed = np.full((y1 - y0, x1 - x0), 255, np.uint8)
    ix = np.clip(np.round(P - (x0, y0)).astype(int), 0, (x1 - x0 - 1, y1 - y0 - 1))
    seed[ix[:, 1], ix[:, 0]] = 0
    _, lab = cv2.distanceTransformWithLabels(seed, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    when = np.zeros(lab.max() + 1, np.float32)
    when[lab[ix[::-1, 1], ix[::-1, 0]]] = at[::-1]
    e = max(3, round(size * 0.07)) | 1
    T = cv2.erode(when[lab], cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (e, e)))  # nhánh cụt nhỏ hiện cùng nét chính, mép không sứt

    def ink(k):
        m = np.zeros((c.H, c.W), np.uint8)
        m[y0:y1, x0:x1] = (crop * np.clip((k - T) / 0.008 + (k >= 1), 0, 1)).astype(np.uint8)
        return m
    return ink, P, at, size, run_


def shaken(c, seed):
    """Ba trường lệch nhỏ để chữ cũng rung như nét vẽ."""
    out = []
    y, x = np.mgrid[0:c.H, 0:c.W].astype(np.float32)
    for b in range(3):
        r = np.random.default_rng(seed + b)
        g = [cv2.resize(r.normal(0, c.u * 0.0016, (max(4, c.H * 14 // c.u), 14)).astype(np.float32), (c.W, c.H), interpolation=cv2.INTER_CUBIC) for _ in (0, 1)]
        out.append((x + g[0], y + g[1]))
    return out


def note(c, s, i):
    it = item(c, s, "note")
    ink, _, _, z, long = script(c, it, "note")
    dur = it.get("ve") or clamp(long / (c.u * 3.5), 0.5, 2.6)
    dur = min(dur, max(0.3, it["end"] - it["t"] - 0.3))
    jig = shaken(c, c.a.seed + 50 + i) if c.a.boil else None

    def fn(t):
        m = ink(clamp((t + 1 / c.fps) / dur))
        if it["but"] == "phan": m = cv2.max(m, cv2.convertScaleAbs(cv2.dilate(m, np.ones((3, 3), np.uint8)), alpha=0.75))  # phấn ăn mòn nét mảnh, bù cho dễ đọc
        if jig: m = cv2.remap(m, *jig[c.boil(t)], cv2.INTER_LINEAR)
        return c.ink.paint(m, it["mau"], it["but"], flicker(t))
    c.add(f"ghi-chu-{i + 1}", it, fn)


def flight(P, at, z, H):
    """Đường bay của vệt sáng: từ dưới khung lao lên, viết hết các nét, giữa vài nét thì vút ra ngoài lượn một vòng rồi quay lại.
    Trả các điểm, quãng đường, và mực đã tới đâu (0-1) ở mỗi điểm."""
    cut = np.flatnonzero(np.hypot(*np.diff(P, axis=0).T) > z * 0.2) + 1
    runs = [(P[x:y], at[x:y]) for x, y in zip(np.r_[0, cut], np.r_[cut, len(P)])]

    def way(q, tail):  # hướng ngòi bút ở đầu hoặc cuối nét
        n = min(len(q) - 1, max(1, len(q) // 4))
        v = q[-1] - q[-1 - n] if tail else q[n] - q[0]
        return v / max(1e-6, np.hypot(*v))

    def bend(p, q, u, v):  # cong Hermite nối hai nét
        k = np.linspace(0, 1, 40)[1:-1, None]
        return (2 * k ** 3 - 3 * k * k + 1) * p + (k ** 3 - 2 * k * k + k) * u + (3 * k * k - 2 * k ** 3) * q + (k ** 3 - k * k) * v
    size = [np.hypot(*np.diff(q, axis=0).T).sum() if len(q) > 1 else 0 for q, _ in runs]
    gaps = sorted((j for j in range(1, len(runs)) if min(size[j - 1], size[j]) > z * 0.3), key=lambda j: -np.hypot(*(runs[j][0][0] - runs[j - 1][0][-1])))
    loops = set(gaps[:4])  # tên dài thì chỉ lượn ở bốn chỗ, còn lại nhảy ngắn
    first = runs[0][0]
    go = np.array([first[0][0] + z * 0.9, min(H + z * 0.4, first[0][1] + z * 3.2)])
    Q, K = [go[None], bend(go, first[0], np.array([-z * 1.5, -z * 2.0]), way(first, False) * z * 2.5)], [np.zeros(39)]
    for j, (q, k) in enumerate(runs):
        if j:
            o = runs[j - 1][0]
            if len(o) < 2 or len(q) < 2: u = v = np.zeros(2)
            else:
                g = np.hypot(*(q[0] - o[-1]))
                m = max(g * 1.5, z * 4.6) if j in loops else g * 0.8
                u, v = way(o, True) * m, way(q, False) * m
            Q.append(bend(o[-1], q[0], u, v))
            K.append(np.full(38, runs[j - 1][1][-1]))
        Q.append(q)
        K.append(k)
    Q, K = np.concatenate(Q), np.concatenate(K)
    keep = np.r_[True, np.hypot(*np.diff(Q, axis=0).T) > 1e-6]
    Q, K = Q[keep], K[keep]
    return Q, np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))], np.maximum.accumulate(K)


def sign(c, s, i):
    """Chữ ký: vệt sáng lao từ dưới lên, viết từng nét, vút ra ngoài lượn vòng giữa các chữ; đi tới đâu để lại chữ trắng tới đó."""
    it = item(c, s, "sign")
    ink, P, at, z, _ = script(c, it, "sign")
    Q, S, K = flight(P, at, z, c.H)
    d, far, tail = it["end"] - it["t"], S[-1], z * 1.5
    dur = min(it.get("ve") or clamp(far / (z * 5.5), 1.4, 4.5), max(0.4, d - 0.5))
    col = it["mau"] if "mau=" in s else "#0A14FF"
    pale = "#" + "".join(f"{round(v + (255 - v) * 0.55):02X}" for v in rgb(col))
    thick, W, H, u = z * 0.06 * it.get("net", 1), c.W, c.H, c.u

    def fn(t):
        head = far * min(1, (t + 1 / c.fps) / dur)
        q = max(0, t - dur)
        out = c.ink.tint(ink(1 if q else float(np.interp(head, S, K))), "#FFFFFF")
        life = 1 - seg(q, 0.1, 0.45)
        if life <= 0: return out
        lo = max(0, head - tail * (1 - 0.6 * seg(q, 0, 0.4)))
        at_ = np.linspace(lo, head, 90)
        L = np.zeros((H, W), np.uint8)
        px = np.stack([np.interp(at_, S, Q[:, 0]), np.interp(at_, S, Q[:, 1])], 1)
        for n in range(1, 90):  # đuôi thon, thân dày, đầu nhọn
            e = n / 90
            cv2.line(L, *(tuple(np.round(px[m] * 16).astype(int).tolist()) for m in (n - 1, n)), 255, max(1, round(thick * min(1, e / 0.45, (1.02 - e) / 0.12))), cv2.LINE_AA, 4)
        hot = np.zeros((H, W), np.uint8)
        cv2.circle(hot, tuple(np.round(px[62] * 16).astype(int).tolist()), round(thick * 0.9 * 16), 255, -1, cv2.LINE_AA, 4)
        k = life * flicker(t)
        glow = over(c.ink.tint(c.ink.soft(L, z * 0.2, 4.6 * k), col), c.ink.tint(c.ink.soft(L, z * 0.065, 2.4 * k), col))
        glow = over(glow, c.ink.tint(c.ink.soft(cv2.max(hot, L), z * 0.045, 0.9 * k), pale))
        return over(over(glow, out), fade(c.ink.tint(L, "#FFFFFF"), life))
    print(f"  chữ ký viết từ {it['t']:.2f}s đến {it['t'] + dur:.2f}s: đặt tiếng điện rè, vút theo quãng này")
    c.add(f"chu-ky-{i + 1}", it, fn)


def trace(c, a):
    """Viền phác tay quanh người trong ảnh, hai lượt nét, có thể thêm tia."""
    if not is_photo(a.clip): die("--trace cần ảnh. Người trong clip đang chạy: dùng viền của subject-text-video")
    cut = load(a.trace, keep=True)
    size = load(a.clip).shape[:2]
    if cut.shape[:2] != size: die(f"--trace: PNG tách nền phải cùng cỡ ảnh gốc {size[1]}x{size[0]}")
    m = cover(cut, c.W, c.H, a.focus)[..., 3]
    m = (m > 127).astype(np.uint8) * 255
    if not 0.005 < (m > 0).mean() < 0.95: die("--trace: phần tách nền trống hoặc phủ kín ảnh")
    r = max(3, round(c.u * a.offset))
    pad = r * 3
    big = cv2.copyMakeBorder(m, pad, pad, pad, pad, cv2.BORDER_REPLICATE)
    big = cv2.dilate(big, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)))
    big = (cv2.GaussianBlur(big, (0, 0), r * 0.6) > 127).astype(np.uint8)
    cs, _ = cv2.findContours(big, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    runs = []
    for q in cs:
        q = q[:, 0].astype(np.float64) - pad
        if cv2.contourArea(q.astype(np.float32)) < (c.u * 0.06) ** 2: continue
        ok = (q[:, 0] > -r * 0.5) & (q[:, 0] < c.W + r * 0.5) & (q[:, 1] > -r * 0.5) & (q[:, 1] < c.H + r * 0.5)
        if not ok.any(): continue
        if ok.all(): st = np.concatenate([q, q[:len(q) // 40]]); runs.append(st); continue
        q, ok = np.roll(q, -int(np.argmin(ok)), 0), np.roll(ok, -int(np.argmin(ok)))  # cắt ở phần ngoài khung
        edge = np.flatnonzero(np.diff(np.r_[0, ok.astype(int), 0]))
        runs += [q[x:y] for x, y in zip(edge[::2], edge[1::2]) if y - x > c.u * 0.05]
    if not runs: die("--trace: không dò được viền")
    sets = []
    for b in range(3):
        st = []
        for j, q in enumerate(runs):
            for lap in (0, 1):
                w = np.random.default_rng(a.seed + j * 10 + lap)
                p = wobble(resample(q, c.u * 0.008), w, c.u * (0.003 + 0.004 * lap), c.u * 0.12)
                st.append(wobble(p, np.random.default_rng(a.seed + 500 + b + j * 10 + lap * 3), c.u * 0.0018, c.u * 0.06))
        sets.append(st)
    it = {"t": c.sh.snap(a.trace_at), "end": c.total}
    if it["t"] > c.total - 0.5: die("--trace-at quá gần cuối video")
    dur = a.trace_dur

    def fn(t):
        k = ease(clamp((t + 1 / c.fps) / dur))
        return c.ink.paint(draw((c.W, c.H), sets[c.boil(t)], c.lw * 0.9, k), a.color, a.pen, flicker(t))
    c.add("vien-phac", it, fn)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("clip", help="clip hoặc ảnh nền; ghi list để xem các hình và loại bút")
    common(p)
    p.add_argument("--mark", action="append", default=[], help='"hình | toạ độ | giây | mau=#FF3B30 but=long net=1 ve=0.5 den=4"')
    p.add_argument("--note", action="append", default=[], help='"chữ | x,y | giây | co=0.085 ..." chữ viết tay, \\n để xuống dòng')
    p.add_argument("--sign", action="append", default=[], help='"tên | x,y | giây | mau=#0A14FF co=0.15" chữ ký do vệt sáng viết ra')
    p.add_argument("--trace", help="PNG tách nền cùng cỡ ảnh: vẽ viền phác quanh người")
    p.add_argument("--trace-at", type=float, default=0.3)
    p.add_argument("--trace-dur", type=float, default=1.6)
    p.add_argument("--offset", type=float, default=0.018, help="trace: khoảng cách viền tới người, theo cạnh ngắn")
    p.add_argument("--pen", choices=list(PENS), default="long", help="loại bút mặc định")
    p.add_argument("--color", default="#FFFFFF", help="màu nét mặc định")
    p.add_argument("--width", type=float, default=1.0, help="độ dày nét chung")
    p.add_argument("--boil", type=float, default=7, help="số lần nét rung mỗi giây, 0 là đứng yên")
    p.add_argument("--font", help="font viết tay .ttf")
    p.add_argument("--music")
    p.add_argument("--music-in", type=float, default=0)
    p.add_argument("--start", type=float, default=0, help="lấy clip từ giây thứ mấy")
    p.add_argument("--dur", type=float, help="số giây; bỏ trống là hết clip, ảnh thì 6 giây")
    p.add_argument("--focus", type=float, default=0.5, help="cắt khung: 0 giữ phần trên, 1 giữ phần dưới")
    p.add_argument("--seed", type=int, default=3)
    a = p.parse_args()
    if a.clip == "list":
        print("Hình cho --mark:")
        for k, v in SHAPES.items(): print(f"  {k:<8}{v}")
        print("Bút (but= hoặc --pen):")
        for k, v in PENS.items(): print(f"  {k:<8}{v}")
        return
    for f in (a.clip, a.music, a.trace):
        if f and not Path(f).is_file(): die(f"không thấy tệp {f}")
    if not (a.mark or a.note or a.sign or a.trace): die("chưa có nét nào: thêm --mark, --note, --sign hoặc --trace")
    for k, lo, hi in (("width", 0.2, 5), ("boil", 0, 15), ("offset", 0.003, 0.1), ("focus", 0, 1), ("start", 0, 1e6), ("music_in", 0, 1e6), ("trace_at", 0, 1e4), ("trace_dur", 0.2, 20)):
        if not lo <= getattr(a, k) <= hi: die(f"--{k.replace('_', '-')} từ {lo:g} đến {hi:g}")
    rgb(a.color)
    photo = is_photo(a.clip)
    left = 1e9 if photo else media_dur(a.clip) - a.start
    if left < 1: die("đoạn lấy ngắn hơn 1 giây, xem lại --start")
    sh = show_from(a, f"net ve {Path(a.clip).stem}")
    total = math.floor(min(a.dur or (6 if photo else left), left) * sh.fps + 1e-6) / sh.fps
    if total < 1: die("--dur ít nhất 1 giây")
    if a.dur and total < a.dur - 0.05: print(f"  chỉ dựng được {total:.2f}s vì hết clip")
    clip = Clip(a.clip, sh.W, sh.H, sh.fps, a.start, None if photo else total, a.focus)
    raw = photo or a.focus != 0.5
    sh.scenes.append(Layer("canh", 0, total, clip.at, src=None if raw else a.clip, src_in=a.start, still=photo))
    c = Ctx(a, sh, total)
    if a.trace: trace(c, a)
    for f, items in ((mark, a.mark), (note, a.note), (sign, a.sign)):
        for i, s in enumerate(items): f(c, s, i)
    if a.music:
        have = media_dur(a.music) - a.music_in
        if have < 1: die("--music-in vượt quá độ dài bài nhạc")
        d = min(total, have)
        sh.audio.append({"src": a.music, "start": 0, "in": a.music_in, "duration": d, "fade_out": min(0.8, d / 4)})
    own = not a.music and not photo and has_audio(a.clip)
    cap, a.capcut = a.capcut, None
    if own: sh.audio.append({"src": a.clip, "start": 0, "in": a.start, "duration": total})
    deliver(sh, a)
    if cap:
        if own: sh.audio = []  # tiếng nằm ngay trong clip gốc
        if own and raw: sh.audio = [{"src": a.clip, "start": 0, "in": a.start, "duration": total}]
        sh.capcut(cap)
        if own and not raw:
            f = Path(cap) / "spec.json"
            spec = json.loads(f.read_text("utf-8"))
            spec["scenes"][0]["volume"] = 1
            f.write_text(json.dumps(spec, ensure_ascii=False, indent=1), "utf-8")


if __name__ == "__main__":
    main()
