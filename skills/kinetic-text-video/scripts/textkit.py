"""Chữ động mở màn. Nền trong suốt (.mov cho CapCut), hoặc đặt trên màu/ ảnh/ clip rồi ra MP4.

    python textkit.py list
    python textkit.py slide "NHÀ MÌNH" --sub "HÀ NỘI" --out chu.mov
    python textkit.py hang  "KHAI TRƯƠNG|MÙA HÈ" --out treo.mp4                     # không ghi nền: nền đen
    python textkit.py wave  "ĐÀ LẠT" --photo canh.mp4 --out song.mp4
    python textkit.py echo  "SALE" --sheet xem.jpg --draft
    python textkit.py matte "XIN CHÀO" --shape khoi --photo canh.mp4 --out mo.mp4     # hoa văn mở ra lộ cảnh

Dấu | trong chữ là xuống dòng.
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
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
from layerkit import cv2  # noqa: E402  (báo cách cài nếu thiếu)
from layerkit import (FONT, Clip, Layer, blank, blur_time, clamp, common, deliver, die, e_back, e_expo, e_in, e_io,  # noqa: E402
                      e_out, fade, from_pil, mix, over, place, rgb, seg, show_from)

SHAPES = ("vach", "cao", "khoi", "tron", "soc", "ngang", "cheo", "xoay")
TINT = {"wave": ("#F01616", "#55EE12"), "echo": ("#C81420", "#38F03C")}  # màu của clip gốc; mẫu khác: trắng


class Words:
    """Dàn chữ vừa khung; toạ độ từng ký tự giữ đúng khoảng cách của font."""

    def __init__(self, a, W, H, cy=0.5, big=0.24, maxw=0.86, track=0.0, slant=0.0):
        self.slant, self.track = slant, track
        self.W, self.H = W, H
        self.lines = lines = [s.strip() for s in unicodedata.normalize("NFC", a.text).split("|") if s.strip()]
        if not lines: die("chưa có chữ")
        size = min(W, H * 0.9) * big
        while size > 10 and max(ImageFont.truetype(a.font, round(size)).getlength(s) + size * track * (len(s) - 1) for s in lines) > W * maxw: size *= 0.97
        self.f = f = ImageFont.truetype(a.font, round(size))
        self.size, self.cap = f.size, -f.getbbox("H", anchor="ls")[1]
        self.rows, self.glyphs, tr = [], [], f.size * track
        for i, s in enumerate(lines):
            w = f.getlength(s) + tr * (len(s) - 1)
            x0, base = (W - w) / 2, H * cy + self.cap / 2 + (i - (len(lines) - 1) / 2) * f.size * 1.2
            self.rows.append((x0, base, w))
            self.glyphs += [(c, x0 + f.getlength(s[:j]) + tr * j, base, f.getlength(c), i) for j, c in enumerate(s) if c != " "]

    def mask(self, stroke=0):
        """Mặt nạ xám của cả khối chữ, đúng giãn chữ và độ nghiêng."""
        out = np.zeros((self.H, self.W), np.uint8)
        for i, (_, b, _) in enumerate(self.rows):
            im = Image.new("L", (self.W, self.H), 0)
            d = ImageDraw.Draw(im)
            if self.track:
                for c, x, y, _, row in self.glyphs:
                    if row == i: d.text((x, y), c, font=self.f, fill=255, anchor="ls", stroke_width=stroke)
            else: d.text((self.rows[i][0], b), self.lines[i], font=self.f, fill=255, anchor="ls", stroke_width=stroke)
            m = np.array(im)
            if self.slant: m = cv2.warpAffine(m, np.float32([[1, -self.slant, self.slant * (b - self.cap / 2)], [0, 1, 0]]), (self.W, self.H))
            out = cv2.max(out, m)
        return out

    def full(self, color): return ink(self.mask(), color)

    def hollow(self, color):
        """Chỉ nét viền, lòng chữ trong suốt."""
        return ink(cv2.subtract(self.mask(max(1, round(self.size * 0.028))), self.mask()), color)

    def tile(self, c, color):
        """Một ký tự trên ô vuông riêng; tâm ô là tâm ngang của ký tự, giữa chiều cao chữ hoa."""
        k = round(self.size * 2.2)
        im = Image.new("RGBA", (k, k), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((k / 2 - self.f.getlength(c) / 2, k / 2 + self.cap / 2), c, font=self.f, fill=color, anchor="ls")
        return from_pil(im)


def ink(m, color):
    """Tô một màu theo mặt nạ xám."""
    return np.dstack([cv2.convertScaleAbs(m, alpha=c / 255) for c in rgb(color)] + [m])


def cut(a, m): return cv2.multiply(a, cv2.merge([m] * 4), scale=1 / 255)


def slide(a, W, H):
    """Vạch sáng quét qua lại: hắt luồng sáng, kéo chữ nghiêng ra, biến chữ thành nét viền rồi quét về tô đặc lại."""
    w = Words(a, W, H, big=0.2, maxw=0.66, track=0.1, slant=0.24)
    solid, line = w.full(a.color), fade(w.hollow(a.color), 0.9)
    x0, x1 = min(q[0] for q in w.rows) - w.size * 0.3, max(q[0] + q[2] for q in w.rows) + w.size * 0.26
    ya, yb = w.rows[0][1] - w.cap * 1.5, w.rows[-1][1] + w.cap * 0.5
    sub = subline = None
    if a.sub:
        k = max(0.2, 24 / w.size) if w.size * 0.3 < 24 else 0.3
        q = argparse.Namespace(text=a.sub.replace("|", " "), font=a.font)
        ws = Words(q, W, H, cy=(yb + w.cap * 0.32) / H, big=0.2 * w.size / (min(W, H * 0.9) * 0.2) * k, maxw=(x1 - x0) / W * 0.86, track=0.05, slant=0.24)
        sub, subline = ws.full(a.color), fade(ws.hollow(a.color), 0.85)
        yb = ws.rows[-1][1] + ws.cap * 0.5
    th, my, h0 = max(3, W * 0.0065), (ya + yb) / 2, (yb - ya) / 2
    X, Y = np.arange(W, dtype=np.float32)[None], np.abs(np.arange(H, dtype=np.float32)[:, None] - my)
    tone = rgb(a.accent)

    def fn(t):
        one = t < 3.45  # lượt 1: phải sang trái rồi về phải; lượt 2: trái sang phải
        if one: x = mix(x1, x0, e_io(seg(t, 1.1, 1.62))) if t < 2.15 else mix(x0, x1, e_io(seg(t, 2.15, 2.75)))
        else: x = mix(x0, x1, e_io(seg(t, 4.15, 4.7)))
        L = np.repeat((np.clip(x - X, 0, 1) * 255).astype(np.uint8), H, 0)
        R = 255 - L
        if t < 2.15: out = cut(solid, R)
        elif one:
            out = cv2.add(cut(solid, R), cut(line, L))
            if sub is not None: out = over(out, fade(cut(sub, L), 1 - seg(t, 3.0, 3.25)))
        else:
            out = cv2.add(cut(solid, L), cut(line, R))
            if sub is not None:
                q = seg(t, 5.15, 5.45)
                out = over(out, cv2.add(fade(cut(subline, L), 1 - q), fade(sub, q)))
        h = h0 * (e_expo(seg(t, 0.15, 0.55)) * (1 - e_in(seg(t, 3.0, 3.3))) if one else e_expo(seg(t, 3.45, 3.75)) * (1 - e_in(seg(t, 5.15, 5.4))))
        if h <= 1: return out
        beam = seg(t, 1.1, 1.4) * (1 - seg(t, 2.95, 3.25)) * a.beam
        if beam > 0:  # luồng sáng loe ra phía sau vạch
            d = (X - x) * (1 if t < 2.15 else -1)
            edge = np.clip((h + d * 0.42 - Y) / (h * 0.12 + np.abs(d) * 0.05 + 1), 0, 1)
            v = (np.where(d > 0, np.exp(-d / (W * 0.2)), 0) * edge * beam * 150).astype(np.uint8)
            out = over(ink(v, a.accent), out)
        m = np.zeros((H, W), np.uint8)
        cv2.rectangle(m, (round(x - th / 2), round(my - h)), (round(x + th / 2), round(my + h)), 255, -1)
        halo = cv2.resize(cv2.GaussianBlur(cv2.resize(m, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), max(1, th * 0.35)), (W, H))
        return over(out, over(ink(cv2.convertScaleAbs(halo, alpha=0.8), a.accent), np.dstack([cv2.convertScaleAbs(m, alpha=c / 255) for c in tone] + [m])))
    return 5.9, fn


def hang(a, W, H):
    """Chữ nằm nghiêng như đặt trên mặt bàn, treo bằng dây trắng thả từ trên xuống; đèn rọi sàn bật lên, bóng chữ in trong vũng sáng."""
    w = Words(a, W, H, cy=0.5, big=0.26, maxw=0.74, track=0.06)
    n, nl, k = len(w.glyphs), len(w.lines), round(w.size * 2.2)
    rot, tall = math.radians(-6), a.lie
    lean = np.float32([[1, -0.34], [0, tall]])  # ép dẹt và xô nghiêng
    M = np.float32([[math.cos(rot), -math.sin(rot)], [math.sin(rot), math.cos(rot)]]) @ lean
    mid = (W / 2, sum(b - w.cap / 2 for _, b, _ in w.rows) / nl)
    CY = H * (0.42 if W > H else 0.44)
    tw = max(q[2] for q in w.rows)
    parts = []
    for i, (c, x, base, cw, row) in enumerate(w.glyphs):
        A = np.hstack([M, np.float32([[k / 2], [k / 2]]) - M @ np.float32([[k / 2], [k / 2]])])
        im = cv2.warpAffine(w.tile(c, a.color), A, (k, k), flags=cv2.INTER_AREA)
        gx, gy = M @ np.float32([x + cw / 2 - mid[0], base - w.cap / 2 - mid[1]])
        cols = np.flatnonzero(im[..., 3].max(0) > 128)
        tie = []
        if len(cols):
            for f in ((0.3, 0.8) if len(cols) > w.size * 0.45 else (0.55,)):  # dây buộc đúng mép trên của nét chữ
                j = int(cols[int(f * (len(cols) - 1))])
                tie.append((j - k / 2, int(np.argmax(im[:, j, 3] > 128)) - k / 2 + 1))
        parts.append((im, W / 2 + float(gx), CY + float(gy), tie, (nl - 1 - row) * 0.3 + ((n - 1 - i) * 3 % n) / n * 0.65))
    low = max(q[2] for q in parts) + w.size * 0.5
    floor = min(H * 0.86, low + max(H * 0.14, w.size * 0.75))
    rx, ry = min(W * 0.47, tw * 0.62 + w.size * 0.25), max(w.size * 0.36, tw * 0.13)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    x, y = x - W / 2, y - floor
    c, z = math.cos(rot), math.sin(rot)
    d = np.sqrt(((x * c + y * z) / rx) ** 2 + ((y * c - x * z) / ry) ** 2)
    pool = np.clip((1.12 - d) / 0.42, 0, 1)
    pool = pool * pool * (3 - 2 * pool) * (0.72 + 0.2 * np.clip(y / ry, -1, 1))
    f = min(1.0, rx * 1.35 / tw)
    B = np.float32([[f, -0.55 * f], [0, 0.34 * f]])  # bóng chữ dẹt hơn nữa trên sàn
    B = np.float32([[c, -z], [z, c]]) @ B
    sh = cv2.warpAffine(w.mask(), np.hstack([B, np.float32([[W / 2], [floor]]) - B @ np.float32([[mid[0]], [mid[1]]])]), (W, H))
    sh = cv2.GaussianBlur(sh, (0, 0), max(1, w.size * 0.014)).astype(np.float32) / 255
    lamp = pool * 255
    spot = np.dstack([lamp * (1 - 0.72 * sh) * q / 255 for q in rgb(a.light)] + [lamp]).astype(np.uint8)
    lw = max(1, round(min(W, H) / 330))

    def fn(t):
        out = blank(W, H) if a.no_spot else fade(spot, e_io(seg(t, 1.9, 2.7)))
        ropes, letters = np.zeros((H, W), np.uint8), []
        swing = 1.5 * math.sin(2 * math.pi * 0.45 * t) * (0.45 + math.exp(-0.9 * max(0, t - 1.4)))
        for i, (im, cx, cy, tie, wait) in enumerate(parts):
            u = t - 0.1 - wait
            if u <= 0: continue
            y = mix(-w.size, cy, e_out(seg(u, 0, 1.0))) + H * 0.004 * math.sin(2.1 * t + i)
            s1 = math.radians(swing + 0.35 * math.sin(2.4 * t + i * 0.8))
            L = y + H * 0.35
            gx, gy = cx + L * math.sin(s1), y - L + L * math.cos(s1)
            for px, py in tie:
                cv2.line(ropes, (round((cx + px) * 16), round((y - L + py) * 16)), (round((gx + px) * 16), round((gy + py) * 16)), 255, lw, cv2.LINE_AA, 4)
            letters.append((im, gx, gy, -math.degrees(s1)))
        out = over(out, fade(ink(ropes, a.accent), 0.85))
        for im, gx, gy, q in letters: out = over(out, place(im, W, H, gx, gy, 1, q))
        return out
    return 5.0, fn


def wave(a, W, H):
    """Chữ trắng bị ba lớp sóng đỏ, lục, lam cuộn dâng từ chân lên, mảng màu trôi ngang liên tục."""
    w = Words(a, W, H, big=0.27, track=0.05)
    m, solid = w.mask(), w.full(a.color)
    tint = [ink(m, c) for c in (a.accent3, a.accent2, a.accent)]
    top, bot = w.rows[0][1] - w.cap * 1.35, w.rows[-1][1] + w.cap * 0.3
    X, Y, k = np.arange(W, dtype=np.float32) / w.size, np.arange(H, dtype=np.float32)[:, None], w.size

    def fn(t):
        out = fade(solid, e_out(seg(t, 0, 0.3)))
        lv = mix(bot + k * 0.05, top + k * 0.12, seg(t, 0.35, 4.0)) - k * 0.6 * e_in(seg(t, 3.9, 4.6))
        for i, im in enumerate(tint):  # lam, lục nhô lên sau lưng sóng đỏ ở những chỗ khác nhau
            amp = k * (0.2, 0.18, 0.13)[i]
            q = lv + k * (0.02, 0.03, 0.08)[i] + amp * (np.sin(X * (1.9, 2.3, 1.6)[i] - t * (4.6, 5.4, 3.7)[i] + i * 2.3) + 0.35 * np.sin(X * 4.1 + t * 3.1 + i))
            out = over(out, cut(im, (np.clip(Y - q + 0.5, 0, 1) * 255).astype(np.uint8)))
        return out
    return 5.0, fn


def glitch(im, t, k, u, c1, c2):
    """Xé ngang từng dải và tách hai màu; k 0-1 là độ mạnh, u là cỡ chữ."""
    r = np.random.default_rng(int(t * 15) + 7)
    H, W = im.shape[:2]
    y = np.arange(H, dtype=np.float32)
    dx = np.zeros(H, np.float32)
    for _ in range(9):
        a, h = r.uniform(0, H), r.uniform(0.04, 0.22) * u
        dx[(y > a) & (y < a + h)] = r.uniform(-0.35, 0.35) * u * k
    for _ in range(26): dx[(y + r.uniform(0, u)) % u < 0.05 * u] += r.uniform(-0.03, 0.03) * u * k
    gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), y)
    out = blank(W, H)
    for off, c in ((-0.075, c1), (0.075, c2), (0, None)):
        q = cv2.remap(im, gx - dx[:, None] * (1 if c is None else 1.4) - off * u * k, gy, cv2.INTER_LINEAR)
        out = over(out, q if c is None else ink(q[..., 3], c))
    return out


def echo(a, W, H):
    """Chữ biến sắc: nhiễu lục tím, viền neon đỏ, rồi chữ ánh ngọc nhảy to nhỏ và phóng sát mặt."""
    w = Words(a, W, H, big=0.2, maxw=0.7)
    m, k = w.mask(), w.size
    y, x = np.mgrid[0:H, 0:W].astype(np.float32) / k
    q = 0.5 + 0.5 * np.sin(x * 1.7 + 1.3 * np.sin(y * 2.1 + x * 0.6))
    v = 0.5 + 0.5 * np.sin(x * 3.1 - y * 2.6 + 2 * np.sin(x * 0.9))
    sheen = np.clip(np.sin((x + y * 0.8) * 5.3 + 2.5 * q) - 0.55, 0, 1)[..., None] * 1.5
    pearl = np.float32((112, 128, 226)) * (1 - q[..., None]) + np.float32((200, 208, 250)) * q[..., None]
    pearl = pearl * (1 - 0.35 * v[..., None]) + np.float32((158, 214, 250)) * 0.35 * v[..., None]
    pearl = np.clip(pearl + (255 - pearl) * sheen, 0, 255)
    gem = np.dstack([(pearl * (m[..., None] / 255.0)).astype(np.uint8), m])
    e = max(2, round(k * 0.03))
    rim = cv2.subtract(w.mask(e), cv2.erode(m, np.ones((max(1, e // 2),) * 2, np.uint8)))
    left = np.clip(1 - (x * k - min(z[0] for z in w.rows)) / (max(z[2] for z in w.rows) * 0.75), 0, 1)[..., None]
    edge = np.float32((255, 214, 208)) * (1 - left) + np.float32((178, 190, 250)) * left
    rimc = np.dstack([(edge * (rim[..., None] / 255.0)).astype(np.uint8), rim])
    halo = cv2.convertScaleAbs(cv2.GaussianBlur(w.mask(e), (0, 0), k * 0.055), alpha=0.95)
    neon = over(over(ink(halo, a.accent), ink(m, "#%02X%02X%02X" % tuple(round(z * 0.62) for z in rgb(a.accent)))), rimc)
    tiles = []
    for c, gx, base, cw, _ in w.glyphs:
        t0 = w.tile(c, "#FFFFFF")
        h = t0.shape[0]
        crop = cv2.getRectSubPix(pearl.astype(np.uint8), (h, h), (gx + cw / 2, base - w.cap / 2))
        tiles.append((np.dstack([(crop * (t0[..., 3:] / 255.0)).astype(np.uint8), t0[..., 3]]), gx + cw / 2, base - w.cap / 2))
    n = len(tiles)

    def jump(t, k2):  # từng chữ to nhỏ khác nhau, sóng chạy qua cả hàng
        out = blank(W, H)
        for i, (im, cx, cy) in enumerate(tiles):
            z = 1 + 0.34 * k2 * math.cos(i / max(1, n - 1) * 2 * math.pi + t * 9)
            out = over(out, place(im, W, H, W / 2 + (cx - W / 2) * (1 + 0.12 * k2), cy, z, 0))
        return out

    def zoom(im, z, blur):
        ims = [cv2.warpAffine(im, np.float32([[f, 0, W / 2 * (1 - f)], [0, f, H / 2 * (1 - f)]]), (W, H)) for f in np.linspace(z * (1 - blur), z, 13 if blur else 1)]
        return np.mean(np.stack(ims), 0).astype(np.uint8) if blur else ims[0]

    def fn(t):
        if t < 0.35: return glitch(fade(gem, seg(t, 0, 0.1)), t, 0.8, k, a.accent2, "#A42CF0")
        if t < 0.65: return glitch(neon if int(t * 15) % 2 else over(gem, rimc), t, 1, k, a.accent, "#7C86E8")
        if t < 1.75: return neon
        if t < 2.0: return glitch(neon, t, 1, k, a.accent2, "#A42CF0")
        if t < 2.2: return jump(t, 1)
        if t < 2.62: return zoom(gem, mix(1.35, 1.8, e_out(seg(t, 2.2, 2.32))) + 0.05 * seg(t, 2.32, 2.62), 0.1)
        if t < 3.05: return jump(t, 1 - e_out(seg(t, 2.62, 3.05)))
        return gem
    return 4.0, fn


def matte(a, W, H):
    """Cảnh hiện ra từ nền đen qua vạch dọc trượt lệch nhau, vạch cao dần hoặc mảng loang; --close để đóng lại."""
    s = W / a.cells
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    x, y = (x - W / 2) / s, (y - H / 2) / s
    gx, gy = np.floor(x + 0.5), np.floor(y + 0.5)
    u, v = x - gx, y - gy
    order = {"soc": np.abs(gx), "ngang": np.abs(gy)}.get(a.shape, np.hypot(gx, gy))
    delay = order / max(1e-6, float(order.max())) * 0.75  # mở từ giữa ra mép
    curtain = blank(W, H, a.bg or "#000000")
    if a.text.strip(): curtain = over(curtain, Words(a, W, H).full(a.color))
    hold, run = (1.1 if a.text.strip() else 0.15), 0.7
    total = hold + run + 0.75
    r = np.random.default_rng(a.seed)
    N = 11 if W > H else 7  # số vạch dọc
    col = np.minimum((np.arange(W) * N / W).astype(int), N - 1)
    far = np.abs(np.arange(N) - (N - 1) / 2 + r.uniform(-0.6, 0.6, N))
    far, low = far / far.max(), np.arange(H, dtype=np.float32)[:, None]
    if a.shape == "khoi":  # mảng loang từ vài điểm, mép lởm chởm
        pts = [(W * r.uniform(0.4, 0.7), H * r.uniform(0.45, 0.7), 0)] + [(W * r.uniform(0, 1), H * r.uniform(0, 1), r.uniform(0.15, 0.4)) for _ in range(5)]
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        near = np.min([np.hypot(xx - px, yy - py) / math.hypot(W, H) * 1.5 + q for px, py, q in pts], 0)
        for g, amt in ((6, 0.22), (22, 0.13), (70, 0.05)):
            near += cv2.resize(r.uniform(-0.5, 0.5, (max(2, round(g * H / W)) + 1, g + 1)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * amt
        near = (near - near.min()) / (near.max() - near.min())

    def fn(t):
        if a.shape in ("vach", "cao", "khoi"):
            q = ((total - t if a.close else t) - hold) / (run + 0.55)
            if a.shape == "khoi": hole = np.clip((mix(-0.03, 1.03, e_io(clamp(q))) - near) * 60, 0, 1)
            else:
                g = np.clip((q - (far if a.shape == "vach" else np.arange(N) / (N - 1)) * 0.5) / 0.5, 0, 1)
                g = 1 - (1 - g) ** 3
                if a.shape == "vach":  # vạch chạy lên xuống so le rồi khớp vào nhau
                    off = (1 - g) * np.where(np.arange(N) % 2, 0.45, -0.3) * H
                    lo, hi, al = off, H + off, np.clip(g * 3, 0, 1)
                else: lo, hi, al = H / 2 * (1 - g), H / 2 * (1 + g), np.clip(g * 4, 0, 1)
                hole = np.clip(np.minimum(low - lo[col] + 0.5, hi[col] - low), 0, 1) * al[col]
                if not a.close or q < 1: hole = hole * np.where((np.arange(W) * N % W < N * 2) & (g[col] < 0.97), 0.0, 1.0)
            return cut(curtain, ((1 - hole) * 255).astype(np.uint8))
        p = np.clip(((total - t if a.close else t) - hold - delay) / run, 0, 1)
        p = p * p * (3 - 2 * p)
        if a.shape == "tron": d = p * 0.74 - np.hypot(u, v)
        elif a.shape == "soc": d = p * 0.52 - np.abs(u)
        elif a.shape == "ngang": d = p * 0.52 - np.abs(v)
        elif a.shape == "cheo": d = (p * 1.04 - np.abs(u) - np.abs(v)) * 0.7
        else:  # ô vuông vừa quay một phần tư vòng vừa lớn lên, dừng thẳng hàng với lưới
            c, z = np.cos((1 - p) * math.pi / 2), np.sin((1 - p) * math.pi / 2)
            d = p * 0.52 - np.maximum(np.abs(u * c - v * z), np.abs(u * z + v * c))
        hole = np.where(p > 0, np.clip(d * s + 0.5, 0, 1), 0)
        return cut(curtain, ((1 - hole) * 255).astype(np.uint8))
    return total, fn


MODES = {"slide": slide, "hang": hang, "wave": wave, "echo": echo, "matte": matte}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("mode", choices=[*MODES, "list"])
    p.add_argument("text", nargs="?", default="", help="chữ; dấu | để xuống dòng")
    common(p)
    p.add_argument("--photo", help="ảnh hoặc clip làm cảnh phía sau")
    p.add_argument("--start", type=float, default=0, help="clip: lấy từ giây thứ mấy")
    p.add_argument("--focus", type=float, default=0.5)
    p.add_argument("--bg", help="màu nền; matte: màu của màn che")
    p.add_argument("--color", default="#FFFFFF")
    p.add_argument("--accent", help="vạch quét, dây treo: trắng; wave: sóng chính đỏ; echo: màu neon đỏ")
    p.add_argument("--accent2", help="wave: sóng thứ hai; echo: màu nhiễu")
    p.add_argument("--accent3", default="#1B4BE0", help="wave: sóng thứ ba")
    p.add_argument("--sub", default="", help="slide: dòng chữ nhỏ bên dưới")
    p.add_argument("--beam", type=float, default=1, help="slide: độ mạnh luồng sáng, 0 là tắt")
    p.add_argument("--lie", type=float, default=0.66, help="hang: độ dẹt của chữ, 1 là đứng thẳng")
    p.add_argument("--light", default="#F2F2F2", help="hang: màu đèn rọi sàn")
    p.add_argument("--no-spot", action="store_true", help="hang: bỏ đèn rọi và bóng chữ")
    p.add_argument("--seed", type=int, default=3)
    p.add_argument("--font", default=FONT)
    p.add_argument("--shape", choices=SHAPES, default="vach", help="matte: kiểu hoa văn")
    p.add_argument("--cells", type=int, default=5, help="matte: số ô theo chiều ngang, 2-16")
    p.add_argument("--close", action="store_true", help="matte: đóng màn thay vì mở")
    p.add_argument("--dur", type=float, help="kéo dài thêm: giữ khung cuối")
    p.add_argument("--speed", type=float, default=1.0)
    p.add_argument("--blur", type=int, default=1, help="số khung con nhoè chuyển động")
    a = p.parse_args()
    if a.mode == "list":
        for k, f in MODES.items(): print(f"{k:<8}{f.__doc__.splitlines()[0]}")
        return
    if a.mode != "matte" and not a.text.strip(): die("chưa có chữ")
    if not Path(a.font).is_file(): die(f"không thấy font {a.font}")
    if not 2 <= a.cells <= 16: die("--cells từ 2 đến 16")
    if a.speed <= 0: die("--speed phải lớn hơn 0")
    if not 0.3 <= a.lie <= 1: die("--lie từ 0.3 đến 1")
    if not 0 <= a.beam <= 1.6: die("--beam từ 0 đến 1.6")
    tint = TINT.get(a.mode, ("#FFFFFF", "#FFFFFF"))
    a.accent, a.accent2 = a.accent or tint[0], a.accent2 or tint[1]
    mov = a.out and Path(a.out).suffix.lower() == ".mov"
    if mov and (a.photo or (a.bg and a.mode != "matte")): die(".mov là nền trong suốt, bỏ --photo, --bg")
    if a.out and not mov and not a.photo and a.mode == "matte": die("matte cần cảnh để lộ ra: thêm --photo, hoặc xuất .mov")
    sh = show_from(a, f"chu {a.mode}")
    W, H = sh.W, sh.H
    dur, fn = MODES[a.mode](a, W, H)
    draw = lambda t: blur_time(lambda u: fn(clamp(u * a.speed, 0, dur)), t, 0.6 / sh.fps, a.blur)  # noqa: E731
    total = sh.snap(max(a.dur or 0, dur / a.speed))
    if a.photo:
        c = Clip(a.photo, W, H, sh.fps, a.start, total, a.focus)
        sh.scenes.append(Layer("canh", 0, total, c.at, src=a.photo, src_in=a.start))
    else:
        flat = blank(W, H, "#3A6B5C" if a.mode == "matte" else a.bg or "#000000")
        sh.scenes.append(Layer("nen", 0, total, lambda t: flat, still=True))
    sh.overlays.append(Layer(a.mode, 0, total, draw))
    if mov:
        sh.pipe(a.out, round(total * sh.fps), draw, True)
        print(f"Xong: {a.out} ({total:.2f}s, nền trong suốt). Đưa vào overlays[] của capkit.py")
        a.out = None
    deliver(sh, a)


if __name__ == "__main__":
    main()
