"""Đếm ngược bằng đồng hồ lật: thẻ số lật từng giây, tới vạch 0 thì pháo hoa bung, rồi số năm nổ thành tia lửa.

    python countkit.py nam-moi --year 2027 --sheet xem.jpg --draft
    python countkit.py nam-moi --year 2027 --end "2027|Chúc mừng năm mới" --music nhac.mp3 --drop 21.4 --out giao-thua.mp4
    python countkit.py nam-moi --year 2027 --clip phao-hoa.mp4 --capcut du-an/ --name "Giao thua"      # cảnh pháo hoa thật
    python countkit.py gio "20:00:00" --say "Mở bán lúc 20 giờ|Vào mua thôi" --out mo-ban.mp4
    python countkit.py lui "10" --cards 1 --say "Chuẩn bị|Bắt đầu!" --out dem-10.mp4                   # 10, 9, 8 … 0
    python countkit.py may-bay --year 2027 --clip phao-hoa.mp4 --size 1920x1080 --out 2027.mp4         # máy bay húc văng số 6, kéo số 7 vào
    python countkit.py may-bay "30%>50%" --clip san-pham.mp4 --out giam-gia.mp4
"""
import argparse
import datetime
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
KIT = Path(__file__).resolve().parents[2] / "capcut-draft" / "scripts"
if not (KIT / "layerkit.py").is_file():
    sys.exit(f"LỖI: cần skill capcut-draft cạnh skill này ({KIT / 'layerkit.py'})")
sys.path.insert(0, str(KIT))
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
from layerkit import cv2  # noqa: E402  (báo cách cài nếu thiếu)
from layerkit import (FONT, IMG, Clip, Layer, blank, clamp, common, deliver, die, e_io, e_out, fade, media_dur, mix, rgb,  # noqa: E402
                      seg, show_from)

WF = "C:/Windows/Fonts/"
DIGIT = WF + "bahnschrift.ttf"                                  # DIN đậm, số thẳng nét như clip gốc
SCRIPT = (WF + "segoescb.ttf", WF + "segoesc.ttf", WF + "Inkfree.ttf")
PEN = Path(__file__).resolve().parents[2] / "hand-drawn-video" / "scripts"
DAYS = ("Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ nhật")
FLIP = 0.67       # một lần lật, quay đều; đổi số đúng giữa chừng
MID = 0.53        # số đổi hẳn ở giây lẻ .53 của mỗi nhịp
OPEN = 0.07       # pháo hoa vào sau khi thẻ qua vạch 0
INTRO = 0.87      # mở màn: nét vòng tròn co về nét thật
ENDSEC = 3.0      # mỗi cụm chữ tia lửa


# ------------------------------------------------------------------ chữ
def font(path, size, bold=False):
    try: f = ImageFont.truetype(path if Path(path).is_file() else FONT, size)
    except OSError: die(f"không mở được font {path}")
    if bold:
        try: f.set_variation_by_name("Bold")
        except (OSError, ValueError, AttributeError): pass
    return f


def line_mask(W, H, text, path, size, y, limit=0.92):
    """Mặt nạ một dòng chữ canh giữa, tâm dòng ở y. Dài quá thì tự thu nhỏ."""
    f = font(path, size)
    if f.getlength(text) > W * limit: f = font(path, max(8, int(size * W * limit / f.getlength(text))))
    im = Image.new("L", (W, H))
    ImageDraw.Draw(im).text((W / 2, y), text, 255, f, "mm")
    return np.array(im)


def script_mask(W, H, text, path, size, y, limit=0.9):
    """Chữ viết tay có đủ dấu tiếng Việt (font thiếu dấu thì tự vẽ dấu)."""
    path = path or next((p for p in SCRIPT if Path(p).is_file()), None)
    if not path or not (PEN / "penkit.py").is_file(): return line_mask(W, H, text, path or FONT, size, y, limit)
    if str(PEN) not in sys.path: sys.path.insert(0, str(PEN))
    from penkit import Hand
    S = 2
    h = Hand(path, size * S)
    w = h.line(None, 0, 0, text)
    if w > W * limit * S:
        h = Hand(path, max(8, int(size * S * W * limit * S / w)))
        w = h.line(None, 0, 0, text)
    im = Image.new("L", (W * S, H * S))
    h.line(ImageDraw.Draw(im), W * S / 2 - w / 2, y * S + h.z * 0.28, text)
    return np.array(im.resize((W, H), Image.LANCZOS))


def paint(mask, color=(255, 255, 255), k=1.0):
    a = mask.astype(np.float32) * k
    return np.dstack([a * c / 255 for c in color] + [a]).clip(0, 255).astype(np.uint8)


def ring(mask, r):
    """Nét chữ vẽ bằng vòng tròn bán kính r: chữ mảnh thành chuỗi vòng, chữ đậm phình ra."""
    if r < 0.6: return mask
    n = int(math.ceil(r)) + 1
    y, x = np.mgrid[-n:n + 1, -n:n + 1]
    k = (abs(np.hypot(x, y) - r) <= max(0.7, r * 0.17)).astype(np.uint8)
    return cv2.dilate(mask, k)


def puff(t): return 1 - e_io(seg(t, 0.28, INTRO))


# ------------------------------------------------------------------ đồng hồ
class Clock:
    def __init__(self, a, W, H):
        self.a, self.W, self.H, self.n = a, W, H, a.cards
        self.s = max(8, round(min(W * {3: 0.259, 2: 0.33, 1: 0.44}[a.cards], H * 0.47) * a.scale / 2) * 2)   # khung ngang ít thẻ: giới hạn theo chiều cao
        if self.s * self.n + self.s * 0.21 * (self.n - 1) > W * 0.98: die("--scale quá lớn, thẻ tràn khung")
        self.gap, self.cy = round(self.s * 0.21), round(H * a.cy)
        if not self.s * 0.88 < self.cy < H - self.s * 0.88: die("--cy đẩy thẻ hoặc chữ ra ngoài khung, hoặc --scale quá lớn")
        w = self.s * self.n + self.gap * (self.n - 1)
        self.x = [round((W - w) / 2) + i * (self.s + self.gap) for i in range(self.n)]
        self.faces = {}
        r = self.s * 0.11
        S = 3
        one = Image.new("L", (W * S, self.s * S))
        d = ImageDraw.Draw(one)
        for x in self.x: d.rounded_rectangle([x * S, 0, (x + self.s) * S - 1, self.s * S - 1], r * S, 255)
        self.cards = np.array(one.resize((W, self.s), Image.LANCZOS))
        d.rounded_rectangle([self.x[0] * S, 0, (self.x[-1] + self.s) * S - 1, self.s * S - 1], r * S, 255)
        self.panel = np.array(one.resize((W, self.s), Image.LANCZOS))     # sau vạch 0: ba thẻ nhập thành một tấm kính
        dot = Image.new("L", (W * S, self.s * S))
        d = ImageDraw.Draw(dot)
        for x in self.x[:-1]:
            for v in (-0.213, 0.213):
                cx, cy, q = x + self.s + self.gap / 2, self.s * (0.5 + v), self.s * 0.036
                d.ellipse([(cx - q) * S, (cy - q) * S, (cx + q) * S, (cy + q) * S], 255)
        self.dots = np.array(dot.resize((W, self.s), Image.LANCZOS))
        b = max(2, round(self.s * 0.02))
        self.slit = np.zeros((self.s, W), np.uint8)
        self.slit[self.s // 2 - b // 2:self.s // 2 - b // 2 + b] = 255
        self.slit = np.minimum(self.slit, self.cards)

    def face(self, txt):
        """Hai chữ số trên thẻ, mỗi số một ô rộng bằng nhau."""
        if txt not in self.faces:
            S, s = 2, self.s

            def ink(ch, size):   # khung mực thật của một số
                f, im = font(self.a.digits, size, True), Image.new("L", (size * 2, size * 2))
                ImageDraw.Draw(im).text((size // 2, size * 3 // 2), ch, 255, f, "ls")
                b = im.getbbox()
                if not b: die(f"font số không có chữ {ch}: đổi --digits")
                return im, b

            q = ink("0", 200)[1]
            size = max(8, round(200 * s * S * 0.55 / (q[3] - q[1])))
            q = ink("0", size)[1]
            wide = clamp(s * S * 0.337 / (q[2] - q[0]), 0.85, 1.3)   # số rộng đúng tỉ lệ clip gốc
            im = Image.new("L", (s * S, s * S))
            for i, ch in enumerate(txt):
                g, b = ink(ch, size)
                g = g.crop((b[0], q[1], b[2], q[3])).resize((max(1, round((b[2] - b[0]) * wide)), q[3] - q[1]), Image.LANCZOS)
                x = s * S / 2 + (i - (len(txt) - 1) / 2) * s * S * 0.42 - g.width / 2
                im.paste(255, (round(x), round((s * S - g.height) / 2)), g)
            self.faces[txt] = np.array(im.resize((s, s), Image.LANCZOS))
        return self.faces[txt]

    def turn(self, a, b, p):
        """Thẻ gập quanh khe giữa: nửa trên số cũ gập xuống, nửa dưới số mới mở ra."""
        A, B, h = self.face(a), self.face(b), self.s // 2
        if a == b or p <= 0: return A
        if p >= 1: return B
        out = np.vstack([B[:h], A[h:]])
        k = round(h * abs(math.cos(math.pi * p)))
        if k < 1: return out
        if p < 0.5: out[h - k:h] = cv2.resize(A[:h], (self.s, k), interpolation=cv2.INTER_AREA)
        else: out[h:h + k] = cv2.resize(B[h:], (self.s, k), interpolation=cv2.INTER_AREA)
        return out

    def draw(self, t, texts, zero):
        """texts(giây) -> (chữ cũ, chữ mới, tiến độ lật)."""
        W, s = self.W, self.s
        old, new, p = texts(t)
        D = np.zeros((s, W), np.uint8)
        for x, a, b in zip(self.x, old, new): D[:, x:x + s] = self.turn(a, b, p)
        D = np.maximum(D, self.dots)
        glass = t >= zero
        P, tone, A = (self.panel, rgb(self.a.glass), self.a.glassk) if glass else (self.cards, rgb(self.a.card), 1.0)
        m = round(s * 0.18)
        pad = lambda v: cv2.copyMakeBorder(v, m, m, 0, 0, cv2.BORDER_CONSTANT, value=0)  # noqa: E731
        P, D, L = pad(P), pad(D), pad(self.slit)
        r = puff(t) * s * 0.04
        if r >= 0.6:
            D = cv2.GaussianBlur(ring(D, r), (0, 0), max(0.4, r * 0.12))
            P = cv2.GaussianBlur(P, (0, 0), r * 0.9)
            L = (L * (1 - puff(t))).astype(np.uint8)
        P, D, L = (v.astype(np.float32)[..., None] / 255 for v in (P, D, L))
        ink = np.array(rgb(self.a.color), np.float32)
        al = P * A
        if glass:   # bóng mềm sau số, đọc được cả trên cảnh sáng
            sh = cv2.GaussianBlur(D, (0, 0), s * 0.045)[..., None] * 0.5
            col, al = al * np.array(tone, np.float32) * (1 - sh * 0.5), al + (1 - al) * sh
        else: col = al * np.array(tone, np.float32)
        col, al = col * (1 - D) + D * ink, al * (1 - D) + D
        L = L * 0.88
        col, al = col * (1 - L), al * (1 - L) + L
        out = blank(W, self.H)
        y = self.cy - s // 2 - m
        y0, y1 = max(0, y), min(self.H, y + s + 2 * m)
        out[y0:y1] = np.concatenate([col, al * 255], 2)[y0 - y:y1 - y].clip(0, 255).astype(np.uint8)
        return out


# ------------------------------------------------------------------ pháo hoa
PINK, WHITE, RED, GOLD, VIO = (255, 96, 190), (255, 236, 226), (255, 58, 34), (255, 176, 74), (190, 90, 255)


class Sky:
    """Pháo hoa vẽ bằng tia: quả lớn trên cao, quả đỏ và tia vọt sát đất, khói ửng màu."""

    def __init__(self, W, H, dur, seed=5, colors=None):
        g = np.random.default_rng(seed)
        self.W, self.H, self.u = W, H, min(W, H * 1.1)
        self.z = max(W, H) / 1920
        cols = [rgb(c) for c in colors] if colors else [PINK, WHITE, PINK, VIO, WHITE, GOLD]
        up = 0.40 if W >= H else 0.36
        self.B, self.R = [], []
        big = 0.27 if W >= H else 0.42
        self.add(g, -0.62, 0.36, up + 0.04, big * 1.05, cols[0], 460)
        self.add(g, -0.70, 0.67, up - 0.09, big, cols[1 % len(cols)], 400)
        t, i = 0.35, 2
        while t < dur:
            x = [0.30, 0.72, 0.50, 0.22, 0.80, 0.60, 0.40][i % 7] + g.uniform(-.05, .05)
            self.add(g, t, x, up + g.uniform(-0.16, 0.10), big * g.uniform(0.62, 1.05), cols[i % len(cols)], int(g.integers(260, 420)))
            t, i = t + g.uniform(0.30, 0.55), i + 1
        t = -1.0
        while t < dur:
            self.add(g, t, g.uniform(0.04, 0.96), g.uniform(0.80, 0.97), self.u / W * g.uniform(0.07, 0.15), RED if g.random() < .72 else GOLD, 70)
            t += g.uniform(0.05, 0.13)
        t = -1.0
        while t < dur:
            self.R.append((t, g.uniform(0.02, 0.98), g.uniform(-0.05, 0.05), g.uniform(0.18, 0.5), GOLD if g.random() < .6 else RED, g.random(9) - 0.5))
            t += g.uniform(0.07, 0.17)
        self.grain = self.glitter(g)
        y = np.linspace(0, 1, H, dtype=np.float32)[:, None]
        low = 0.44 * min(1.0, 0.25 + W / H * 0.62)   # khung dọc: khói chỉ ôm sát đất
        lop = lambda k: abs(2 * cv2.resize(g.random((max(3, int(H / W * k * 0.7)) + 1, k)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) - 1)  # noqa: E731
        vein = np.clip(1 - (lop(16) * .5 + lop(37) * .32 + lop(83) * .18) * 1.75, 0, 1) ** 2.2     # khói lửa thành sợi, không thành đám
        self.smoke = (vein * np.clip((y - 1 + low) / low * 1.35, 0, 1) * 330)[..., None] * np.array([1, .20, .09], np.float32)
        self.smoke = self.smoke.clip(0, 255).astype(np.uint8)
        self.haze = (np.clip((y - 0.98 + low) / low * 0.55, 0, 1) ** 1.6 * 90)[..., None] * np.array([1, .10, .06], np.float32) + np.array([22, 3, 13], np.float32)
        self.haze = (self.haze * np.ones((1, W, 1), np.float32)).clip(0, 255).astype(np.uint8)

    def glitter(self, g):
        """Hạt sáng tối theo từng đốm nhỏ: tia pháo đứt quãng lấp lánh, không phải nét liền."""
        k = max(2, round(3 * self.z))
        n = g.random((self.H // k + 2, self.W // k + 2)).astype(np.float32) ** 1.5 * 1.25 + 0.28
        n = cv2.resize(n, None, fx=k, fy=k, interpolation=cv2.INTER_LINEAR)[:self.H, :self.W]
        return cv2.merge([(n * 160).astype(np.uint8)] * 3)

    def add(self, g, t, x, y, r, color, n):
        v = g.normal(size=(n, 3))
        v = v[:, :2] / np.linalg.norm(v, axis=1, keepdims=True) * g.uniform(0.74, 1.08, (n, 1))
        self.B.append((t, x * self.W, y * self.H, r * self.W, np.array(color, np.float32), v.astype(np.float32), g.random(n)))

    def at(self, t):
        W, H = self.W, self.H
        out = np.zeros((H, W, 3), np.uint8)
        haze = 0.75 + 0.25 * math.sin(t * 5.1) * math.sin(t * 2.3)
        thick = max(1, round(self.z * 1.2))
        for t0, x, y, R, col, v, q in self.B:
            a, big = t - t0, R > self.u * 0.2
            life = 2.3 if big else 1.1
            if not 0 <= a < life: continue
            drag = 3.4 if big else 5.0
            T = np.linspace(max(0, a - (0.62 if big else 0.3)), a, 9)
            rad = 1 - np.exp(-drag * T)
            P = np.array([x, y]) + v[:, None] * (R * rad)[None, :, None]
            P[..., 1] += (R * 0.075 * T ** 2)[None]
            lo = np.maximum(P.min((0, 1)).astype(int) - 3, 0)
            hi = np.minimum(P.max((0, 1)).astype(int) + 4, (W, H))
            if (hi <= lo).any(): continue
            lay = np.zeros((hi[1] - lo[1], hi[0] - lo[0], 3), np.uint8)
            P = np.round((P - lo) * 8).astype(np.int32)
            dim = (1 - seg(a, life * 0.5, life)) ** 1.2
            for k in range(8):
                hot = (k / 7) ** 2 * (0.6 if big else 0.3) + 0.5 * (1 - seg(a, 0, 0.5)) * (1 - k / 7 * 0.5)
                c = (col * (1 - hot) + 255 * hot) * dim * (0.30 + 0.70 * (k + 1) / 8)
                for j in range(3):  # ba nhóm tia sáng tối khác nhau, nhấp nháy về cuối
                    sel = (q * 3).astype(int) == j
                    tw = 1 - 0.55 * seg(a, 0.7, 1.4) * (0.5 + 0.5 * math.sin(a * 41 + j * 2.1))
                    cv2.polylines(lay, list(P[sel, k:k + 2]), False, tuple(float(z) for z in c * (0.45 + 0.27 * j) * tw), thick, cv2.LINE_AA, 3)
            box = out[lo[1]:hi[1], lo[0]:hi[0]]
            box[:] = cv2.add(box, lay)
        for t0, x, lean, h, col, wob in self.R:
            a = t - t0
            if not 0 <= a < 1.3: continue
            T = np.linspace(max(0, a - 0.75), a, 10)
            rise = 1 - np.exp(-2.6 * T)
            X = (x + lean * rise) * W + np.append(0, np.cumsum(wob)) * self.u * 0.004
            P = np.stack([X, H * (1.02 - h * rise)], 1)
            lo = np.maximum(P.min(0).astype(int) - 4, 0)
            hi = np.minimum(P.max(0).astype(int) + 5, (W, H))
            if (hi <= lo).any(): continue
            P = P - lo
            lay = np.zeros((hi[1] - lo[1], hi[0] - lo[0], 3), np.uint8)
            for k in range(9):
                c = (np.array(col) * 0.75 + 60) * (k + 1) / 9 * (1 - seg(a, 0.8, 1.3)) * 1.25
                cv2.line(lay, tuple(int(z * 8) for z in P[k]), tuple(int(z * 8) for z in P[k + 1]), tuple(float(z) for z in c), thick + 1, cv2.LINE_AA, 3)
            box = out[lo[1]:hi[1], lo[0]:hi[0]]
            box[:] = cv2.add(box, lay)
        sm = cv2.resize(out, (max(1, W // 4), max(1, H // 4)), interpolation=cv2.INTER_AREA)
        near, far = cv2.GaussianBlur(sm, (0, 0), 2.2 * self.z + .3), cv2.GaussianBlur(sm, (0, 0), 16 * self.z + .5)
        soft = cv2.resize(cv2.addWeighted(near, 1.01, far, 1.28, 0), (W, H), interpolation=cv2.INTER_LINEAR)
        img = cv2.add(cv2.multiply(out, self.grain, scale=1.75 / 160), soft)
        if self.haze is not None:
            img = cv2.add(img, cv2.addWeighted(self.haze, haze, self.smoke, 0.65 + 0.35 * math.sin(t * 6.3) * math.sin(t * 3.7 + 1), 0))
        return cv2.merge([*cv2.split(img), np.full((H, W), 255, np.uint8)])


# ------------------------------------------------------------------ chữ nổ thành tia lửa
class Burst:
    """Chữ sáng trắng phóng từ giữa ra, mọc tia tua tủa, rồi vỡ thành bụi lửa trôi ra ngoài và tắt."""

    def __init__(self, text, W, H, path, seed=1):
        g = np.random.default_rng(seed)
        self.W, self.H, self.z = W, H, max(W, H) / 1920
        words = text.split()
        size = round(min(W * (0.30 if len(text) <= 5 else 0.15), H * 0.42))
        rows = [text]
        if len(words) > 1 and font(path, size).getlength(text) > W * 0.8:
            cut = min(range(1, len(words)), key=lambda i: abs(len(" ".join(words[:i])) - len(" ".join(words[i:]))))
            rows = [" ".join(words[:cut]), " ".join(words[cut:])]
        size = int(min(size, *(size * W * 0.8 / font(path, size).getlength(r) for r in rows)))
        M, lh = np.zeros((H, W), np.uint8), size * 1.12
        for i, r in enumerate(rows): M = np.maximum(M, line_mask(W, H, r, path, size, H * 0.47 + (i - (len(rows) - 1) / 2) * lh))
        self.M = M
        core = cv2.GaussianBlur(cv2.erode(M, np.ones((3, 3), np.uint8), iterations=max(1, round(size * 0.022))), (0, 0), max(.6, size * 0.012))
        self.M = (M - core * 0.42).clip(0, 255).astype(np.uint8)     # ruột hơi rỗng, viền cháy sáng
        y, x = np.nonzero(M > 120)
        if not len(x): die(f'--end "{text}": font không có chữ này')
        edge = cv2.distanceTransform((M > 120).astype(np.uint8), cv2.DIST_L2, 3)[y, x]
        n = 15000
        pick = g.choice(len(x), n, p=(1 / (0.6 + edge)) / (1 / (0.6 + edge)).sum())   # viền dày tia hơn ruột
        self.p = np.stack([x[pick], y[pick]], 1).astype(np.float32)
        c = np.array([W / 2, H * 0.47], np.float32)
        d = self.p - c
        d /= np.maximum(1, np.hypot(d[:, 0], d[:, 1]))[:, None]
        ang = g.uniform(0, 2 * math.pi, n)
        d = d * 0.75 + np.stack([np.cos(ang), np.sin(ang)], 1) * 0.6
        self.v = (d * size * 0.30 * g.power(0.75, n)[:, None]).astype(np.float32)
        self.q, self.c = g.random(n).astype(np.float32), c

    def at(self, t):
        W, H = self.W, self.H
        grow = 0.12 + 0.88 * e_out(seg(t, 0, 0.45))
        hot = 1 - e_io(seg(t, 0.55, 1.5))
        a = max(0.0, t - 0.12)
        go = 1 - math.exp(-0.95 * a)
        P = self.p + self.v * go * 1.25
        P[:, 1] += H * 0.012 * a * a
        P = self.c + (P - self.c) * grow * (1 + 0.05 * t)
        lum = np.zeros((H, W), np.float32)
        tw = 0.45 + 0.55 * np.sin(self.q * 70 + t * 23 * (0.6 + self.q)) ** 2
        k = (tw * (0.35 + 0.65 * self.q) * (1 - seg(t, 1.9, ENDSEC - 0.1)) * 720).astype(np.float32)
        r = max(1, round(self.z * 1.5))
        X, Y = P[:, 0].astype(int), P[:, 1].astype(int)
        first = np.argsort(k)     # chấm sáng ghi sau cùng nên không bị chấm tối đè
        X, Y, k = X[first], Y[first], k[first]
        for ox in range(-(r // 2), r - r // 2):
            for oy in range(-(r // 2), r - r // 2):
                ok = (X + ox >= 0) & (X + ox < W) & (Y + oy >= 0) & (Y + oy < H)
                lum[Y[ok] + oy, X[ok] + ox] = k[ok]
        if hot > 0.02:   # tia tua tủa quanh chữ
            lay = np.zeros((H, W), np.uint8)
            Q = P - self.v * grow * 0.42 * min(1, a * 5)
            sel = self.q > 0.62
            cv2.polylines(lay, list(np.round(np.stack([Q, P], 1)[sel] * 8).astype(np.int32)), False, 165.0 * hot, max(1, round(self.z * 1.2)), cv2.LINE_AA, 3)
            lum = np.maximum(lum, lay)
            A = np.array([[grow, 0, self.c[0] * (1 - grow)], [0, grow, self.c[1] * (1 - grow)]], np.float32)
            lum = lum + cv2.warpAffine(self.M, A, (W, H)).astype(np.float32) * hot * 0.80
        sm = cv2.resize(lum, (max(1, W // 4), max(1, H // 4)), interpolation=cv2.INTER_AREA)
        near, far = cv2.GaussianBlur(sm, (0, 0), 2.5 * self.z + .3), cv2.GaussianBlur(sm, (0, 0), 14 * self.z + .5)
        w = hot * 0.8
        kn, kf = 1.25 - hot * 0.75, 1.1 - hot * 0.3
        ch = []
        for body, a1, a2, floor in ((1, 1, 1, 8), (mix(.70, .97, w), mix(.45, .74, w), .46, 9), (mix(.42, .84, w), mix(.14, .30, w), .10, 16)):
            soft = cv2.resize(cv2.addWeighted(near, a1 * kn, far, a2 * kf, floor), (W, H), interpolation=cv2.INTER_LINEAR)
            ch.append(cv2.convertScaleAbs(cv2.scaleAdd(lum, body, soft)))
        return cv2.merge([*ch, np.full((H, W), 255, np.uint8)])


class Finale:
    """Các cụm chữ nối tiếp, hai bên có pháo hoa nhỏ màu cam."""

    def __init__(self, items, W, H, path, seed):
        self.t = [Burst(s, W, H, path, seed + i) for i, s in enumerate(items)]
        self.sky = Sky.__new__(Sky)
        s, g = self.sky, np.random.default_rng(seed + 50)
        s.W, s.H, s.u, s.z, s.B, s.R = W, H, min(W, H * 1.1), max(W, H) / 1920, [], []
        s.haze, s.smoke, s.grain = None, None, s.glitter(g)
        k = s.u / W
        for i in range(len(items)):
            full = i == 0     # cụm đầu nổ kín nền như clip gốc, các cụm sau thưa hơn để đọc chữ
            for side in (0.12, 0.88):
                for j in range(6 if full else 3):
                    s.add(g, i * ENDSEC - (0.5 if full else -0.15) + j * 0.3 + g.uniform(0, .15), side + g.uniform(-.1, .1), g.uniform(0.12, 0.62 if full else 0.3) if W >= H else g.uniform(0.2, 0.34),
                          k * g.uniform(0.16, 0.30), (255, 132, 62), 240)
            for j in range(26 if full else 9):
                s.add(g, i * ENDSEC + g.uniform(-.8 if full else -.2, 1.3), g.uniform(0, 1), g.uniform(0.74, 1.0), k * g.uniform(.09, .22), (255, 92, 32), 130)
            for j in range(14 if full else 0): s.R.append((i * ENDSEC + g.uniform(-.8, 1.0), g.uniform(0, 1), g.uniform(-.06, .06), g.uniform(.3, .95), GOLD, g.random(9) - 0.5))

    def at(self, t):
        i = min(int(t / ENDSEC), len(self.t) - 1)
        a, b = self.sky.at(t), self.t[i].at(t - i * ENDSEC)
        out = cv2.add(a, b)
        end = len(self.t) * ENDSEC
        return out if t < end - 0.3 else dim(out, 1 - seg(t, end - 0.3, end))


def dim(img, k):
    if k >= 1: return img
    out = cv2.convertScaleAbs(img, alpha=k)
    out[..., 3] = 255
    return out


# ------------------------------------------------------------------ lời và ngày
def note(mask, size, first, last):
    """Dòng chữ viết tay có quầng: đầu clip nở vòng tròn, sau vạch 0 thì loé ngang rồi rõ dần."""
    halo = cv2.GaussianBlur(mask, (0, 0), size * 0.13)
    still = paint(np.maximum(mask, (halo * 0.85).clip(0, 255).astype(np.uint8)))

    def fn(t):
        if first:
            r = puff(t) * size * 0.13
            return still if r < 0.6 else paint(ring(mask, r), k=mix(1, 0.6, puff(t)))
        p, g = e_out(seg(t, 0, 0.28)), 1 - e_out(seg(t, 0.1, 1.5))
        m = mask.astype(np.float32)
        if p < 0.99: m = cv2.blur(m, (max(1, int((1 - p) * size * 3.2)) | 1, max(1, int((1 - p) * size * 0.5)) | 1)) * (1 + (1 - p) * 0.8)
        if g > 0.02: m = m + cv2.GaussianBlur(m, (0, 0), size * 0.2) * 1.8 * g
        else: return still
        m = np.maximum(m, halo * 0.85) if p > 0.99 else m
        return fade(paint(m.clip(0, 255)), seg(t, 0, 0.12))
    return fn if not last else lambda t: fade(fn(t), 1 - seg(t, last - 0.12, last))


def shade(im, size):
    """Bóng tối mềm sau chữ để đọc được trên pháo hoa sáng."""
    b = cv2.GaussianBlur(im[..., 3], (0, 0), max(1.0, size * 0.22)).astype(np.float32) * 0.9
    out = im.copy()
    out[..., 3] = np.maximum(im[..., 3], b.clip(0, 190).astype(np.uint8))
    return out


def hms(v): return f"{v // 3600:02d}", f"{v // 60 % 60:02d}", f"{v % 60:02d}"


def secs(s):
    if not re.fullmatch(r"\d{1,4}|\d{1,2}(:\d{1,2}){1,2}", s): die(f'không hiểu "{s}": ghi HH:MM:SS, MM:SS hoặc số giây')
    q = [int(v) for v in s.split(":")]
    if len(q) > 1 and max(q[1:]) > 59: die(f'"{s}": phút và giây tối đa 59')
    return sum(v * 60 ** i for i, v in enumerate(reversed(q)))


def pair(s, n, flag):
    q = [v.strip() for v in s.split("|")]
    if len(q) > n: die(f"{flag} nhận tối đa {n} phần cách nhau bằng dấu |")
    return q + [""] * (n - len(q))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("mode", choices=("nam-moi", "gio", "lui", "may-bay"),
                   help="nam-moi: 23:59:55 tới 00:00:00; gio: tới một giờ bất kỳ; lui: số lùi về 0; may-bay: máy bay kéo số cũ đi, số mới vào")
    p.add_argument("value", nargs="?", default="", help='gio: HH:MM:SS; lui: số giây hoặc MM:SS; may-bay: "2026>2027"')
    common(p)
    p.add_argument("--year", type=int, default=0, help="năm mới (nam-moi)")
    p.add_argument("--say", help='lời dưới đồng hồ: "trước|sau|sau nữa"')
    p.add_argument("--date", help='dòng nhỏ phía trên: "trước|sau"')
    p.add_argument("--before", type=int, help="số nhịp lật trước vạch 0 (mặc định 5; lui: bằng số giây)")
    p.add_argument("--after", type=float, default=5.2, help="giây giữ đồng hồ sau vạch 0")
    p.add_argument("--end", default="", help='chữ nổ thành tia lửa ở cuối: "2027|Chúc mừng năm mới"')
    p.add_argument("--clip", help="cảnh sau vạch 0 (video pháo hoa, ảnh sản phẩm); bỏ trống thì tự vẽ pháo hoa")
    p.add_argument("--start", type=float, default=0.0, help="lấy --clip từ giây này")
    p.add_argument("--photo", help="cảnh trước vạch 0 (mặc định nền đen); may-bay: ảnh thành phố đêm dưới pháo hoa tự vẽ")
    p.add_argument("--dim", type=float, default=0.55, help="làm tối --photo 0-1")
    p.add_argument("--focus", type=float, default=0.5)
    p.add_argument("--fire", help='màu pháo hoa: "#FF60BE,#FFECE2"')
    p.add_argument("--cards", type=int, choices=(1, 2, 3), help="số thẻ: 3 giờ-phút-giây, 2 phút-giây, 1 giây")
    p.add_argument("--card", default="#2C2A2B", help="màu thẻ trước vạch 0")
    p.add_argument("--glass", default="#FFFFFF", help="màu tấm kính sau vạch 0; cảnh sáng thì dùng #000000")
    p.add_argument("--color", default="#FFFFFF", help="màu số")
    p.add_argument("--scale", type=float, default=1.0)
    p.add_argument("--cy", type=float, default=0.5, help="tâm đồng hồ theo chiều cao, 0-1")
    p.add_argument("--digits", default="", help="font số")
    p.add_argument("--hand", default="", help="font lời viết tay")
    p.add_argument("--font", default=WF + "segoeui.ttf", help="font dòng ngày")
    p.add_argument("--endfont", default=WF + "seguibli.ttf", help="font chữ tia lửa")
    p.add_argument("--music", help="nhạc nền")
    p.add_argument("--drop", type=float, help="giây trong bài nhạc rơi đúng vạch 0")
    p.add_argument("--seed", type=int, default=5)
    p.add_argument("--pull", help="may-bay: ảnh tách nền thay máy bay, đầu hướng lên trên")
    p.add_argument("--dive", type=float, help="may-bay: giây bắt đầu phóng xuyên qua số (mặc định 3.0)")
    a = p.parse_args()

    # ---- giờ đích và số nhịp
    if a.mode in ("nam-moi", "may-bay"):
        a.year = a.year or datetime.date.today().year + 1
        if not 1901 <= a.year <= 9999: die("--year không hợp lệ")
        if a.mode == "may-bay":
            if a.drop is not None and not a.music: die("--drop cần --music")
            if not .4 <= a.scale <= 1.4: die("--scale từ 0.4 đến 1.4")
            for f in (a.clip, a.photo, a.music, a.pull, a.digits):
                if f and not Path(f).is_file(): die(f"không thấy tệp {f}")
            from countfly import fly
            sh = show_from(a, "may bay keo so")
            fly(sh, a, sys.modules[__name__])
            return deliver(sh, a)
        goal, d1 = 0, datetime.date(a.year, 1, 1)
        d0 = d1 - datetime.timedelta(1)
        if a.date is None: a.date = "|".join(f"{DAYS[d.weekday()]}, {d.day}/{d.month}/{d.year}" for d in (d0, d1))
        if a.say is None: a.say = f"Gác lại chuyện cũ {a.year - 1}|Xin chào {a.year}|Năm mới vui hơn năm cũ"
    elif not a.value: die(f'{a.mode} cần giá trị, ví dụ: {a.mode} "{"20:00:00" if a.mode == "gio" else "10"}"')
    else: goal = secs(a.value) if ":" in a.value or a.mode == "lui" else secs(a.value + ":00:00")
    if a.mode == "gio" and goal > 86400: die("giờ đích tối đa 24:00:00")
    if a.mode == "lui" and not goal: die("lui cần số lớn hơn 0")
    n = a.before if a.before is not None else (goal if a.mode == "lui" else 5)
    if not 1 <= n <= 600: die("số nhịp trước vạch 0 từ 1 đến 600: ghi --before")
    if a.mode == "lui" and n > goal: die(f"--before tối đa {goal}")
    a.digits = a.digits or DIGIT
    a.cards = a.cards or (3 if a.mode != "lui" or goal >= 3600 else 2 if goal >= 60 else 1)
    if a.mode == "lui" and a.cards < 2 and n > 99: die("một thẻ chỉ đếm từ 99 trở xuống")
    if not 0.4 <= a.scale <= 1.4: die("--scale từ 0.4 đến 1.4")
    if a.after < 0.5: die("--after ít nhất 0.5 giây")
    a.glassk = 0.17 if sum(rgb(a.glass)) > 380 else 0.45
    if a.drop is not None and not a.music: die("--drop cần --music")
    for f in (a.clip, a.photo, a.music):
        if f and not Path(f).is_file(): die(f"không thấy tệp {f}")

    def shown(k):   # k: số giây so với vạch 0
        if a.mode == "lui": v = max(0, -k)
        else: v = (goal + k) % 86400
        return ((f"{v:02d}",) if a.cards == 1 and a.mode == "lui" else hms(v)[3 - a.cards:])

    def texts(t):
        i = math.floor(t)
        return shown(i - n), shown(i + 1 - n), (t - i - MID) / FLIP + 0.5

    sh = show_from(a, "dem nguoc")
    W, H = sh.W, sh.H
    ck = Clock(a, W, H)
    zero = sh.snap(n - 1 + MID + OPEN)
    T = sh.snap(zero + a.after)
    items = [v.strip() for v in a.end.split("|") if v.strip()]
    out = 0.3 if items else 0.0

    # ---- cảnh
    if a.photo:
        c0 = Clip(a.photo, W, H, sh.fps, 0, zero, a.focus)
        sh.scenes.append(Layer("truoc", 0, zero, lambda t: dim(c0.at(t), 1 - clamp(a.dim))))
    else:
        flat = blank(W, H, "#000000")
        sh.scenes.append(Layer("den", 0, zero, lambda t: flat, still=True))
    if a.clip:
        if Path(a.clip).suffix.lower() not in IMG and media_dur(a.clip) - a.start < T - zero - 0.05:
            print(f"  cảnh báo: {Path(a.clip).name} còn {media_dur(a.clip) - a.start:.2f}s, cần {T - zero:.2f}s: MP4 giữ khung cuối, CapCut sẽ báo lỗi")
        c1 = Clip(a.clip, W, H, sh.fps, a.start, T - zero, a.focus)
        sh.scenes.append(Layer("sau", zero, T - zero, c1.at, src=a.clip, src_in=a.start))
    else:
        sky = Sky(W, H, a.after, a.seed, [c.strip() for c in a.fire.split(",") if c.strip()] if a.fire else None)
        sh.scenes.append(Layer("phao-hoa", zero, T - zero, lambda t: dim(sky.at(t), 1 - seg(t, a.after - out, a.after)) if out else sky.at(t)))
    if items:
        fin = Finale(items, W, H, a.endfont, a.seed)
        sh.scenes.append(Layer("tia-lua", T, len(items) * ENDSEC, fin.at))

    # ---- đồng hồ, ngày, lời
    quit = lambda im, t: fade(im, 1 - seg(t, T - out, T)) if out else im  # noqa: E731
    sh.overlays.append(Layer("dong-ho", 0, T, lambda t: quit(ck.draw(t, texts, zero), t)))
    u = ck.s / 0.259 if a.cards == 3 else W * a.scale
    up, down = round(ck.cy - ck.s * 0.71), round(ck.cy + ck.s * 0.73)
    for i, s in enumerate(pair(a.date or "", 2, "--date")):
        if not s: continue
        size = round(u * (0.046 if H > W else 0.035))   # khung dọc xem trên điện thoại: chữ to hơn
        m = line_mask(W, H, s, a.font, size, up)
        st = paint(m, k=0.96)
        if i == 0: sh.overlays.append(Layer("ngay-truoc", 0, zero, lambda t, m=m, st=st, z=size: st if puff(t) * z < 1.5 else paint(ring(m, puff(t) * z * 0.27), k=mix(0.96, 0.62, puff(t)))))
        else:
            st = shade(st, size * 1.6)
            sh.overlays.append(Layer("ngay-sau", zero, T - zero, lambda t, st=st: quit(st, t + zero)))
    say, size = pair(a.say or "", 3, "--say"), round(u * 0.058)
    third = sh.snap(min(2.4, a.after * 0.46))
    spans = [(0, zero), (0.07, (third if say[2] else a.after)), (third, a.after)]
    for i, (s, (t0, t1)) in enumerate(zip(say, spans)):
        if not s: continue
        t0, t1 = (0, zero) if i == 0 else (sh.snap(zero + t0), sh.snap(zero + t1))
        m = script_mask(W, H, s, a.hand, size, down)
        sh.overlays.append(Layer(f"loi-{i + 1}", t0, t1 - t0, note(m, size, i == 0, (t1 - t0) if i == 1 and say[2] else 0 if i < 2 and not out else (t1 - t0 if i else 0))))
    if a.music:
        hit = n - 1 + MID
        cut = (a.drop if a.drop is not None else hit) - hit
        total = T + len(items) * ENDSEC
        s0 = max(0.0, -cut)
        have = media_dur(a.music) - max(0.0, cut)
        if have < 1: die("--drop vượt quá bài nhạc")
        sh.audio.append({"src": a.music, "start": s0, "in": max(0.0, cut), "duration": min(total - s0, have), "fade_out": 1.0})
    print(f"  vạch 0 ở giây {n - 1 + MID:g}, cảnh sau vào ở {zero:.2f}, tổng {T + len(items) * ENDSEC:.2f}s")
    deliver(sh, a)


if __name__ == "__main__":
    main()
