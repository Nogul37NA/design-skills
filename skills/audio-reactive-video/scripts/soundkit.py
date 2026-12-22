"""Hình chạy theo âm thanh thật: dây đàn rung, vòng neon loang màu, đốm màu trên ảnh đen trắng, vật cháy sáng theo phách, vòng phổ, thanh phổ.

    python soundkit.py list
    python soundkit.py string clip.mp4 --music nhac.mp3 --strings 3 --out day-dan.mp4
    python soundkit.py ring   nen.jpg  --music nhac.mp3 --logo logo.png --out vong-pho.mp4
    python soundkit.py bars   noi.mp4  --capcut du-an                                  # lấy tiếng ngay trong clip
    python soundkit.py lights anh1.jpg anh2.jpg anh3.jpg --music nhac.mp3 --dur 8 --out vong-neon.mp4
    python soundkit.py color  anh1.jpg anh2.jpg --music nhac.mp3 --spots "0.3,0.4 0.7,0.5" --out dom-mau.mp4
    python soundkit.py flash  phong.jpg --music nhac.mp3 --box 0.1,0.5,0.3,0.8 --box 0.6,0.4,0.9,0.7 --out vat-nhay.mp4
    python soundkit.py ring,string nen.mp4 --music nhac.mp3 --out ghep.mp4             # ghép nhiều kiểu

Clip gốc giữ nguyên, phần chạy theo tiếng là lớp trong suốt. Toạ độ 0-1 theo khung hình, trái trên là 0,0.
"""
import argparse
import json
import math
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parents[2] / "capcut-draft" / "scripts"
if not (KIT / "layerkit.py").is_file():
    sys.exit(f"LỖI: cần skill capcut-draft cạnh skill này ({KIT / 'layerkit.py'})")
sys.path.insert(0, str(KIT))
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402
from layerkit import cv2  # noqa: E402  (báo cách cài nếu thiếu)
from layerkit import (IMG, Clip, Layer, blank, clamp, common, cover, deliver, detect_beats, die, e_expo, e_out,  # noqa: E402
                      fade, load, media_dur, over, place, rgb, run, show_from)

SR = 22050


def is_photo(p): return Path(p).suffix.lower() in IMG


def has_audio(p):
    return bool(run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", p]).strip())


def levels(path, start, dur, fps, n):
    """Mức 0..1 của n dải tần (trầm tới bổng) cho từng khung hình; cửa sổ phân tích nằm giữa khung nên không trễ."""
    raw = run(["ffmpeg", "-v", "error", "-ss", start, "-t", dur + 0.2, "-i", path, "-ac", "1", "-ar", SR, "-f", "s16le", "-"])
    x = np.frombuffer(raw, "<i2").astype(np.float32) / 32768
    if not len(x) or np.abs(x).max() < 1e-3: die(f"{Path(path).name}: đoạn này không có tiếng")
    N, k = 2048, round(dur * fps)
    x = np.pad(x, (N // 2, N + max(0, round(dur * SR) - len(x))))
    at = np.minimum((np.arange(k) / fps * SR).astype(int), len(x) - N)
    S = np.abs(np.fft.rfft(np.stack([x[i:i + N] for i in at]) * np.hanning(N), axis=1))
    f = np.fft.rfftfreq(N, 1 / SR)
    edge = np.geomspace(45, 9000, n + 1)
    B = np.empty((k, n), np.float32)
    for j in range(n):
        m = (f >= edge[j]) & (f < edge[j + 1])
        B[:, j] = S[:, m].mean(1) if m.any() else [np.interp(math.sqrt(edge[j] * edge[j + 1]), f, s) for s in S]
    B = np.log1p(B * 4)
    P = np.pad(B, ((0, 0), (2, 2)), 'edge')
    B = np.maximum(B, 0.1 * P[:, :-4] + 0.22 * P[:, 1:-3] + 0.36 * P[:, 2:-2] + 0.22 * P[:, 3:-1] + 0.1 * P[:, 4:])  # một nốt lẻ kéo cả các thanh bên cạnh, nhìn liền mạch
    top = np.percentile(B, 97, axis=0)
    B = B / np.maximum(0.5 * top + 0.5 * top.max(), 1e-6)  # cân bớt cho dải bổng khỏi lép
    B = np.clip((B - 0.18) / 0.82, 0, 1) ** 1.35
    drop = 0.82 ** (30 / fps)
    for i in range(1, k): B[i] = np.maximum(B[i], B[i - 1] * drop)  # lên tức thì, xuống từ từ
    return B


class Ctx:
    def __init__(self, a, sh, clips, total):
        self.a, self.clips, self.clip, self.shots, self.total, self.W, self.H, self.fps, self.u = a, clips, clips[0], [(0.0, total, 0)], total, sh.W, sh.H, sh.fps, min(sh.W, sh.H)
        self._beats, self._lv = None, {}

    def cuts(self, marks):
        """Chia video thành các cảnh tại những giây `marks`, ảnh đưa vào quay vòng."""
        at = [0.0, *(round(t * self.fps) / self.fps for t in marks if 0.05 < t < self.total - 0.05), self.total]
        self.shots = [(x, y, i % len(self.clips)) for i, (x, y) in enumerate(zip(at, at[1:]))]

    def shot(self, t):
        """(khung hình màu, số thứ tự cảnh, giây bắt đầu cảnh)."""
        i = next((i for i, (x, y, _) in enumerate(self.shots) if t < y - 1e-6), len(self.shots) - 1)
        x, _, k = self.shots[i]
        return self.clips[k].at(max(0.0, t - x)), i, x

    def gray(self, im):
        g = cv2.cvtColor(im[..., :3], cv2.COLOR_RGB2GRAY)
        return cv2.convertScaleAbs(g, alpha=self.a.dark * 1.12, beta=-10)

    def lv(self, n):
        if n not in self._lv: self._lv[n] = levels(self.a.sound, self.a.sound_in, self.total, self.fps, n)
        return self._lv[n]

    def at(self, n, t): return self.lv(n)[int(clamp(round(t * self.fps), 0, len(self.lv(n)) - 1))]

    def bass(self, t): return float(self.at(48, t)[:9].mean())

    @property
    def beats(self):
        """Giây của các phách dùng để ra hiệu ứng (đã bỏ bớt theo --beats)."""
        if self._beats is None:
            a = self.a
            if a.bpm: per, first = 60 / a.bpm, a.first or 0.0
            else:
                bpm, bs, *_ = detect_beats(a.sound, a.sound_in)
                per, first = 60 / bpm, bs[0] if a.first is None else a.first
                print(f"  nhạc {bpm:.1f} BPM, phách đầu ở {first:.2f}s")
            m = a.beats
            while per * m < 0.33: m += 1
            if m != a.beats: print(f"  phách quá dày, dùng {m} phách một lần cho dễ chịu mắt")
            self._beats = [round(t * self.fps) / self.fps for t in np.arange(first, self.total, per * m).tolist() if t >= 0]  # trùng khung hình
            if len(self._beats) < 2: die("đoạn này chưa đủ 2 phách, lấy --dur dài hơn hoặc ghi --bpm")
        return self._beats

    def beat(self, t):
        """(số thứ tự phách vừa qua, đã qua bao nhiêu giây, khoảng tới phách sau); chưa tới phách đầu thì -1."""
        b = self.beats
        k = int(np.searchsorted(b, t + 1e-6)) - 1
        gap = b[1] - b[0]
        return (-1, 0.0, gap) if k < 0 else (k, t - b[k], gap)

    def spots(self, default):
        if not self.a.spots: return default
        try: p = [tuple(float(v) for v in s.split(",")) for s in self.a.spots.split()]
        except ValueError: die('--spots cần dạng "x,y x,y", số từ 0 đến 1')
        if any(len(q) != 2 or not (0 <= q[0] <= 1 and 0 <= q[1] <= 1) for q in p): die('--spots cần dạng "x,y x,y", số từ 0 đến 1')
        return p


def rich(im, k):
    """Tăng độ rực và tương phản nhẹ cho ảnh màu."""
    f = im[..., :3].astype(np.float32) / 255
    g = f.mean(2, keepdims=True)
    f = np.clip(g + (f - g) * k, 0, 1)
    f = f + (f * f * (3 - 2 * f) - f) * min(1, k - 1) if k > 1 else f
    return np.dstack([(f * 255).astype(np.uint8), im[..., 3]])


# ---------------------------------------------------------------- vẽ
def paint(m, cmap): return np.dstack([cv2.multiply(cmap, cv2.merge([m] * 3), scale=1 / 255), m])


def lit(m, cmap, r, k=1.0):
    """Nét sáng: quầng mờ bên dưới, nét rõ bên trên."""
    h, w = m.shape
    g = cv2.GaussianBlur(cv2.resize(m, (w // 4, h // 4), interpolation=cv2.INTER_AREA), (0, 0), max(1, r / 4))
    g = cv2.convertScaleAbs(cv2.resize(g, (w, h), interpolation=cv2.INTER_LINEAR), alpha=1.5 * k)
    return over(paint(g, cmap), paint(m, cv2.addWeighted(cmap, 0.55, np.full_like(cmap, 255), 0.45, 0)))


def ramp(W, H, c0, c1, axis="x", cx=0, cy=0):
    """Bản đồ màu chuyển từ c0 sang c1: theo x, hoặc theo góc quanh (cx, cy) đối xứng hai bên."""
    if axis == "x": p = np.repeat(np.linspace(0, 1, W)[None], H, 0)
    else:
        y, x = np.mgrid[0:H, 0:W]
        p = np.abs(np.arctan2(x - cx, y - cy)) / math.pi
    return (np.array(rgb(c0)) * (1 - p[..., None]) + np.array(rgb(c1)) * p[..., None]).astype(np.uint8)


def hue_flat(W, H, c): return np.full((H, W, 3), rgb(c), np.uint8)


def pt(x, y): return round(x * 16), round(y * 16)


# ---------------------------------------------------------------- các kiểu: trả [(tên lớp, hàm, đứng yên?)]
def string(c):
    """Dây đàn trắng mảnh có bóng đen sát dưới, gảy theo phách rồi rung tắt dần, vòng sáng lớn toả ra ở chỗ gảy."""
    a, W, H = c.a, c.W, c.H
    vert = a.vertical
    L, D = (H, W) if vert else (W, H)
    n, pos = a.strings, a.cx if vert else a.cy
    ys = [D * pos + (i - (n - 1) / 2) * D * a.gap for i in range(n)]
    if ys[0] < 0 or ys[-1] > D: die("dây ra ngoài khung: giảm --strings, --gap hoặc đổi --cy/--cx")
    cmap = ramp(W, H, a.accent, a.accent2)
    lw = max(1, round(c.u * 0.0026))
    s = np.linspace(0, 1, 160)
    r = np.random.default_rng(a.seed)
    where = r.uniform(0.25, 0.75, 4000)
    c.beats

    def fn(t):
        k, _, gap = c.beat(t)
        m, soft = np.zeros((H, W), np.uint8), np.zeros((H, W), np.uint8)
        b = c.bass(t)
        glow = blank(W, H)
        for i, y0 in enumerate(ys):
            last = k - (k - i) % n if k >= i else -1  # phách gần nhất gảy dây này
            dt = t - c.beats[last] if last >= 0 else 9
            p = where[max(0, last) * 7 % 4000]
            amp = c.u * a.amp * math.exp(-dt * 3.2) * clamp(dt / 0.03)
            env = np.zeros_like(s)
            wave = np.zeros_like(s)
            for h in (1, 2, 3, 4):  # hoạ âm của dây gảy tại p
                q = np.sin(h * math.pi * p) / h ** 1.3 * np.sin(h * math.pi * s)
                wave += q * math.cos(2 * math.pi * (7.3 + i * 1.1) * h * dt) * math.exp(-dt * (h - 1) * 2)
                env += np.abs(q) * math.exp(-dt * (h - 1) * 2)
            env = env / 1.6 * amp + c.u * 0.006 * b * np.sin(math.pi * s)
            y = y0 + wave / 1.6 * amp + c.u * 0.006 * b * np.sin(math.pi * s * 5) * math.sin(t * 31 + i)
            xy = lambda v: np.array([pt(*((q, x) if vert else (x, q))) for x, q in zip(s * L, v)], np.int32)  # noqa: E731
            cv2.fillPoly(soft, [np.concatenate([xy(y0 - env), xy(y0 + env)[::-1]])], 38, cv2.LINE_AA, 4)  # vệt rung
            cv2.polylines(m, [xy(y)], False, 255, lw, cv2.LINE_AA, 4)
            if dt < 0.9:  # vòng sáng toả ra từ chỗ gảy
                g, k4 = np.zeros((H // 4, W // 4), np.uint8), c.u / 4
                q = (y0 / 4, p * L / 4) if vert else (p * L / 4, y0 / 4)
                e = e_out(dt / 0.9)
                cv2.circle(g, pt(*q), round(k4 * (0.06 + 0.5 * e) * 16), 255, max(2, round(k4 * 0.05 * (1 - 0.5 * e))), cv2.LINE_AA, 4)
                g = cv2.addWeighted(cv2.GaussianBlur(g, (0, 0), k4 * 0.012), 0.5, cv2.GaussianBlur(g, (0, 0), k4 * 0.05), 0.9, 0)
                g = cv2.convertScaleAbs(cv2.resize(g, (W, H)), alpha=0.75 * (1 - dt / 0.9) ** 1.3 * clamp(dt / 0.04))
                glow = over(glow, paint(g, cmap))
        off = max(2, round(c.u * 0.0055))
        dark = cv2.warpAffine(m, np.float32([[1, 0, off if vert else 0], [0, 1, 0 if vert else off]]), (W, H))
        shadow = np.dstack([np.zeros((H, W, 3), np.uint8), cv2.convertScaleAbs(dark, alpha=0.78)])
        return over(over(over(glow, shadow), paint(soft, cmap)), lit(m, cmap, c.u * 0.006, 0.5))
    return [("day-dan", fn, False)]


def ring(c):
    """Vòng phổ toả quanh tâm, đối xứng hai bên, giật theo tiếng trầm; có thể đặt logo hoặc ảnh tròn ở giữa."""
    a, W, H = c.a, c.W, c.H
    N, cx, cy, R = 48, W * a.cx, H * a.cy, c.u * a.radius
    cmap = ramp(W, H, a.accent, a.accent2, "goc", cx, cy)
    d = round(R * 2)
    logo = None
    if a.logo:
        im = load(a.logo)
        if im[..., 3].min() > 250:
            im = cover(im, d, d, 0.4, Path(a.logo).name)
            k = Image.new("L", (d * 3, d * 3), 0)
            ImageDraw.Draw(k).ellipse((0, 0, d * 3 - 1, d * 3 - 1), fill=255)
            logo = cv2.multiply(im, cv2.merge([np.array(k.resize((d, d), Image.LANCZOS))] * 4), scale=1 / 255)
        else:  # logo nền trong suốt: để nguyên dáng, vừa trong vòng
            k = d * 0.72 / max(im.shape[:2])
            logo = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
    lw = max(2, round(2 * math.pi * R * 1.08 / (2 * N) * 0.5))
    c.lv(N)

    def fn(t):
        v, b = c.at(N, t), c.bass(t)
        r0 = R * (1.08 + 0.06 * b)
        m = np.zeros((H, W), np.uint8)
        for i in range(2 * N):
            k = i if i < N else 2 * N - 1 - i
            th = math.pi / 2 + math.pi * (i + 0.5) / N  # tiếng trầm ở đáy vòng
            q0, q1 = r0 + lw, r0 + lw + c.u * (0.006 + a.amp * 1.6 * float(v[k]))
            cv2.line(m, pt(cx + math.cos(th) * q0, cy + math.sin(th) * q0), pt(cx + math.cos(th) * q1, cy + math.sin(th) * q1), 255, lw, cv2.LINE_AA, 4)
        cv2.circle(m, pt(cx, cy), round(r0 * 16), 255, max(1, lw // 3), cv2.LINE_AA, 4)
        out = lit(m, cmap, c.u * 0.014, 0.5 + 0.8 * b)
        return over(out, place(logo, W, H, cx, cy, 1 + 0.06 * b)) if logo is not None else out
    return [("vong-pho", fn, False)]


def bars(c):
    """Hàng thanh phổ bo tròn, trầm ở giữa toả ra hai bên, hợp podcast và nhạc."""
    a, W, H = c.a, c.W, c.H
    N = 24 if H > W else 32
    y = H * (a.cy if a.cy_set else 0.86)
    step = W * 0.84 / (2 * N)
    lw = max(2, round(step * 0.55))
    cmap = ramp(W, H, a.accent, a.accent2)
    c.lv(N)

    def fn(t):
        v = c.at(N, t)
        m = np.zeros((H, W), np.uint8)
        for i in range(2 * N):
            k = i - N if i >= N else N - 1 - i
            x, h = W * 0.08 + (i + 0.5) * step, c.u * (0.003 + a.amp * 0.95 * float(v[k]))
            cv2.line(m, pt(x, y - h), pt(x, y + h), 255, lw, cv2.LINE_AA, 4)
        return lit(m, cmap, c.u * 0.008, 0.5)
    return [("thanh-pho", fn, False)]


def neon(c, x, y, R, spin, al):
    """Vòng neon đôi chuyển màu hồng - tím - xanh."""
    k = round(R * 1.9)
    q = np.arange(-k, k + 1, dtype=np.float32)
    X, Y = np.meshgrid(q, q)
    d, th = np.hypot(X, Y), np.arctan2(Y, X)
    lw = max(1.2, R * 0.075)
    d2 = np.hypot(X - math.cos(spin) * R * 0.09, Y - math.sin(spin) * R * 0.09)
    line = np.clip(np.exp(-((d - R) / lw) ** 2) + 0.55 * np.exp(-((d2 - R * 1.02) / (lw * 0.7)) ** 2), 0, 1)
    halo = 0.5 * np.exp(-np.abs(d - R) / (R * 0.2)) * np.clip((k - d) / (R * 0.4), 0, 1)
    m = (np.cos(th - spin) * 0.5 + 0.5)[..., None]
    col = np.float32(rgb(c.a.accent)) * m + np.float32(rgb(c.a.accent2)) * (1 - m)
    col = col + (255 - col) * (line * 0.55)[..., None]
    A = np.clip(line + halo, 0, 1) * al
    return stamp(c, np.dstack([col * A[..., None], A * 255]).clip(0, 255).astype(np.uint8), x - k, y - k)


def ball(c, x, y, R):
    """Quả bóng sáng tím xanh."""
    k = math.ceil(R * 2.2)
    q = np.arange(-k, k + 1, dtype=np.float32)
    X, Y = np.meshgrid(q, q)
    d = np.hypot(X, Y)
    A = np.clip(np.clip(R - d + 0.5, 0, 1) * 0.95 + 0.4 * np.exp(-(d / (R * 1.1)) ** 2), 0, 1)
    m = np.clip(0.5 + (Y - X) / (3 * R), 0, 1)[..., None]
    col = np.float32((196, 142, 255)) * (1 - m) + np.float32(rgb(c.a.accent2)) * m
    return stamp(c, np.dstack([col * A[..., None], A * 255]).clip(0, 255).astype(np.uint8), x - k, y - k)


def stamp(c, im, x, y):
    out, x, y = blank(c.W, c.H), round(x), round(y)
    h, w = im.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(c.W, x + w), min(c.H, y + h)
    if x1 > x0 and y1 > y0: out[y0:y1, x0:x1] = im[y0 - y:y1 - y, x0 - x:x1 - x]
    return out


def lights(c):
    """Mỗi phách một ảnh đen trắng: bóng tím nhảy vào vòng neon, màu loang tròn từ đó ra kín khung, rồi sang ảnh kế."""
    a, W, H = c.a, c.W, c.H
    r, b = np.random.default_rng(a.seed), c.beats
    lead = min(a.lead, max(0, len(b) - 2))
    pts, last = [], (0.5, 0.45)
    for _ in range(400):  # chỗ mới cách chỗ cũ đủ xa cho bóng nhảy
        q = last
        while math.hypot(q[0] - last[0], q[1] - last[1]) < 0.28: q = (float(r.uniform(0.16, 0.84)), float(r.uniform(0.16, 0.8)))
        pts.append(last)
        last = q
    pts = c.spots(pts)
    hit = b[lead:]  # phách mà màu bắt đầu loang
    c.cuts(hit[1:])
    gap = b[1] - b[0]
    wait, grow = min(0.28 * gap, 0.2), min(0.55 * gap, 0.42)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dist = [np.hypot(xx - x * W, yy - y * H) for x, y in pts[:24]]
    R = c.u * a.radius * 0.36

    def where(t):
        """(cảnh thứ mấy, đã qua bao lâu từ phách của cảnh đó)."""
        i = max(0, int(np.searchsorted(hit, t + 1e-6)) - 1)
        return i, t - hit[i]

    def bw(t):
        i, u = where(t)
        im, *_ = c.shot(t)
        g = c.gray(im)
        d = dist[i % len(pts) % len(dist)]
        p = clamp((u - wait) / grow)
        if p <= 0: return np.dstack([g, g, g, np.full_like(g, 255)])
        rad = R + (float(d.max()) * 1.03 - R) * (0.35 * p + 0.65 * p * p)
        if p >= 1: return blank(W, H)
        al = np.clip(d - rad + 0.5, 0, 1)
        g = g * (1 - 0.62 * np.exp(-np.maximum(0, d - rad) / (c.u * 0.022)))  # bóng tối ôm mép vòng
        return np.dstack([g * al] * 3 + [al * 255]).clip(0, 255).astype(np.uint8)

    def neons(t):
        i, u = where(t)
        x, y = pts[i % len(pts)]
        al = 1 if u < wait else 1 - 0.75 * clamp((u - wait) / grow)
        beat = math.exp(-max(0, u) * 9) if u >= 0 else 0
        out = neon(c, x * W, y * H, R * (1 + 0.16 * beat), t * 5, al)
        if u < 0 or u < wait:  # mở đầu bóng nảy tại chỗ theo phách, đáp đúng tâm vòng
            q = 0.0
            if u < 0:
                k, dt, _ = c.beat(t)
                q = math.sin(math.pi * clamp((dt if k >= 0 else gap - (b[0] - t)) / gap))
            return over(out, ball(c, x * W, y * H + q * H * 0.17, R * 0.45))
        nx, ny = pts[(i + 1) % len(pts)]
        p = clamp((u - wait) / max(0.05, gap - wait))
        q = p * p * (3 - 2 * p)
        return over(out, ball(c, (x + (nx - x) * q) * W, (y + (ny - y) * q) * H - math.sin(math.pi * p) * H * 0.07, R * 0.45))
    return [("den-trang", bw, False), ("vong-neon", neons, False)]


def color(c):
    """Ảnh đen trắng sáng, mỗi phách một đốm màu mép mềm nở ra rồi giữ nguyên, đốm cuối loang kín khung, sang ảnh kế làm lại."""
    a, W, H = c.a, c.W, c.H
    b, n = c.beats, a.pulses
    if len(b) < n + 1: die(f"cần {n + 1} phách cho {n} đốm màu, đoạn này có {len(b)}. Lấy dài hơn hoặc giảm --pulses, --beats")
    P, gap = n + 2, b[1] - b[0]
    if len(c.clips) > 1: c.cuts([b[i] for i in range(P, len(b), P)])
    pts = c.spots([(0.26, 0.56), (0.76, 0.4), (0.5, 0.72), (0.2, 0.32), (0.8, 0.62), (0.48, 0.3)])
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dist = [np.hypot(xx - x * W, yy - y * H) for x, y in pts]
    f = c.u * a.soft

    def fn(t):
        im, i, _ = c.shot(t)
        t0 = b[min(i * P, len(b) - 1)] if len(c.clips) > 1 else b[0]
        g = c.gray(im)
        hole = np.zeros((H, W), np.float32)
        for j in range(n):
            u = t - t0 - j * gap
            if u < 0: break
            d = dist[(i * n + j) % len(pts)]
            rad = c.u * a.size_spot * (0.72 * e_expo(clamp(u / 0.4)) + 0.28 * clamp(u / (2 * gap)))
            if j == n - 1:
                p = clamp((u - 0.35 * gap) / min(0.6, gap))
                if p >= 1: return blank(W, H)
                rad += (float(d.max()) + f) * p * p
            q = np.clip((rad - d) / f + 0.5, 0, 1)
            hole = np.maximum(hole, q * q * (3 - 2 * q))
        al = 1 - hole
        return np.dstack([g * al] * 3 + [al * 255]).clip(0, 255).astype(np.uint8)
    return [("den-trang", fn, False)]


def matte(im, box, name):
    """Tách một vật trong khung chữ nhật bằng GrabCut, trả mặt nạ 0..255 mép mềm."""
    H, W = im.shape[:2]
    s = min(1, 700 / max(W, H))
    sm = cv2.resize(im[..., :3], None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    h, w = sm.shape[:2]
    box = [0.0 if v < 0.02 else 1.0 if v > 0.98 else v for v in box]
    x0, y0, x1, y1 = round(box[0] * w), round(box[1] * h), round(box[2] * w), round(box[3] * h)
    if x1 - x0 < 12 or y1 - y0 < 12: die(f"--box {name}: vùng quá nhỏ")
    m = np.zeros((h, w), np.uint8)
    cv2.setRNGSeed(1)
    cv2.grabCut(cv2.cvtColor(sm, cv2.COLOR_RGB2BGR), m, (x0, y0, x1 - x0, y1 - y0), np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_RECT)
    m = np.where((m == 1) | (m == 3), 255, 0).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    if n > 1:  # bỏ mảnh vụn
        big = st[1:, 4].max()
        m[np.isin(lab, [i for i in range(1, n) if st[i, 4] < big * 0.08])] = 0
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(255 - m)
    for i in range(1, n):  # lấp lỗ thủng nhỏ bên trong (bóng, vệt phản chiếu); lỗ lớn thật như quai cốc thì giữ
        x, y, bw, bh, area = st[i]
        if area < 0.05 * (m > 0).sum() and x > 0 and y > 0 and x + bw < w and y + bh < h: m[lab == i] = 255
    part = (m > 0).sum() / ((x1 - x0) * (y1 - y0))
    if part < 0.08 or part > 0.97: print(f"  cảnh báo: vật {name} tách được {part:.0%} khung, xem lại bảng khung hoặc đưa PNG bằng --cut")
    m = cv2.GaussianBlur(cv2.resize(m, (W, H), interpolation=cv2.INTER_CUBIC), (0, 0), max(0.8, 0.9 / s))
    return np.clip((m.astype(np.float32) - 70) * 255 / 130, 0, 255).astype(np.uint8)


def flash(c):
    """Ảnh giữ nguyên, từng vật thay nhau cháy sáng khoảng ba khung hình đúng phách rồi tắt ngay."""
    a, W, H = c.a, c.W, c.H
    if not (a.box or a.cut): die('flash cần --box "x0,y0,x1,y1" cho từng vật, hoặc --cut vat1.png vat2.png (PNG cỡ bằng ảnh gốc)')
    if not is_photo(a.clip): die("flash cần ảnh: vật trong clip chuyển động sẽ lệch khỏi mặt nạ")
    im = c.clip.at(0)
    ms = []
    for i, s in enumerate(a.box or [], 1):
        try: q = [float(v) for v in s.split(",")]
        except ValueError: q = []
        if len(q) != 4 or not (0 <= q[0] < q[2] <= 1 and 0 <= q[1] < q[3] <= 1): die(f'--box "{s}" cần 4 số x0,y0,x1,y1 từ 0 đến 1')
        ms.append(matte(im, q, i))
    if a.cut:
        size = load(a.clip).shape[:2]
        for f in a.cut:
            q = load(f, keep=True)
            if q.shape[:2] != size: die(f"{Path(f).name}: phải cùng cỡ ảnh gốc {size[1]}x{size[0]} để chồng khít")
            ms.append(cover(q, W, H, a.focus)[..., 3])
    n = len(ms)
    f = im[..., :3].astype(np.float32) / 255
    hot = (np.clip((1 - (1 - f) ** 1.9) * a.bright + 0.06, 0, 1) * 255).astype(np.uint8)  # kéo sáng hết cỡ, vẫn còn màu
    obj = [paint(m, hot) for m in ms]
    gap = c.beats[1] - c.beats[0]
    half = 0.5 if gap >= 0.42 and n > 1 and not a.calm else 1  # nhiều vật thì nháy cả nửa phách
    hits = [c.beats[0] + i * gap * half for i in range(int((c.total - c.beats[0]) / (gap * half)) + 1)]
    r, order = np.random.default_rng(a.seed), []
    while len(order) < len(hits):  # lượt đầu theo thứ tự đã ghi, sau đó đảo, không lặp vật vừa nháy
        q = list(range(n)) if not order else r.permutation(n).tolist()
        if order and n > 1 and q[0] == order[-1]: q = q[1:] + q[:1]
        order += q

    def objs(t):
        i = int(np.searchsorted(hits, t + 1e-6)) - 1
        return obj[order[i]] if i >= 0 and t - hits[i] < a.on - 1e-6 else blank(W, H)
    return [("vat-chay-sang", objs, False)]


MODES = {"string": string, "ring": ring, "bars": bars, "lights": lights, "color": color, "flash": flash}
TINT = {"string": ("#FFFFFF", "#D8F6FF"), "lights": ("#FF8AD8", "#6C7BFF")}
AMP = {"string": 0.04, "ring": 0.1, "bars": 0.1}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("mode", help="list, hoặc một hay nhiều kiểu cách nhau bằng dấu phẩy: " + ", ".join(MODES))
    p.add_argument("clips", nargs="*", metavar="clip", help="clip hoặc ảnh nền; lights, color nhận nhiều ảnh nối nhau")
    common(p)
    p.add_argument("--music", help="nhạc hoặc giọng nói; bỏ trống thì dùng tiếng trong clip")
    p.add_argument("--music-in", type=float, default=0, help="lấy nhạc từ giây thứ mấy")
    p.add_argument("--start", type=float, default=0, help="lấy clip từ giây thứ mấy")
    p.add_argument("--dur", type=float, help="số giây; bỏ trống là hết clip, ảnh thì 8 giây")
    p.add_argument("--bpm", type=float, help="ghi tay khi dò sai")
    p.add_argument("--first", type=float, help="giây của phách đầu, khi dò lệch")
    p.add_argument("--beats", type=int, default=1, help="mấy phách ra một lần hiệu ứng")
    p.add_argument("--accent", help="màu thứ nhất")
    p.add_argument("--accent2", help="màu thứ hai")
    p.add_argument("--cx", type=float, default=0.5, help="tâm theo chiều ngang, 0-1")
    p.add_argument("--cy", type=float, help="tâm theo chiều cao, 0-1")
    p.add_argument("--amp", type=float, help="độ mạnh của chuyển động, 0.01-0.3")
    p.add_argument("--strings", type=int, default=1, help="string: số dây, 1-6")
    p.add_argument("--gap", type=float, default=0.06, help="string: khoảng cách dây")
    p.add_argument("--vertical", action="store_true", help="string: dây dọc")
    p.add_argument("--logo", help="ring: ảnh hoặc logo đặt giữa vòng")
    p.add_argument("--radius", type=float, default=0.23, help="ring, lights: cỡ vòng theo cạnh ngắn")
    p.add_argument("--spots", help='color, lights: các tâm "x,y x,y"')
    p.add_argument("--pulses", type=int, default=3, help="color: mấy đốm màu, đốm cuối loang kín")
    p.add_argument("--soft", type=float, default=0.09, help="color: độ mềm mép đốm")
    p.add_argument("--size-spot", type=float, default=0.24, help="color: cỡ đốm theo cạnh ngắn")
    p.add_argument("--lead", type=int, default=2, help="lights: số phách bóng nảy tại chỗ trước khi màu loang")
    p.add_argument("--vivid", type=float, help="độ rực của ảnh màu: color 1.4, lights 1.15; 1 = giữ nguyên")
    p.add_argument("--dark", type=float, help="lights, color: độ sáng phần đen trắng")
    p.add_argument("--box", action="append", help='flash: khung quanh một vật "x0,y0,x1,y1", lặp lại theo thứ tự sáng')
    p.add_argument("--cut", nargs="+", help="flash: PNG từng vật đã tách, cùng cỡ ảnh gốc")
    p.add_argument("--on", type=float, default=0.1, help="flash: mỗi lần sáng bao nhiêu giây")
    p.add_argument("--bright", type=float, default=1.12, help="flash: độ sáng của vật, 1-1.6")
    p.add_argument("--calm", action="store_true", help="flash: chỉ nháy đúng phách, không nháy nửa phách")
    p.add_argument("--focus", type=float, default=0.5, help="cắt khung: 0 giữ phần trên, 1 giữ phần dưới")
    p.add_argument("--seed", type=int, default=3)
    a = p.parse_args()
    if a.mode == "list":
        for k, f in MODES.items(): print(f"{k:<7}{f.__doc__.splitlines()[0]}")
        return
    kinds = a.mode.split(",")
    for k in kinds:
        if k not in MODES: die(f"không có kiểu '{k}'. Chọn: {', '.join(MODES)}")
    if len(set(kinds)) < len(kinds) : die("mỗi kiểu dùng một lần")
    kinds.sort(key=lambda k: k not in ("color", "flash", "lights"))  # lớp phủ kín nằm dưới
    if not a.clips: die("chưa ghi clip hoặc ảnh")
    for f in a.clips:
        if not Path(f).is_file(): die(f"không thấy clip hoặc ảnh {f}")
    a.clip, multi = a.clips[0], {"lights", "color"} & set(kinds)
    if len(multi) > 1 or (multi and "flash" in kinds): die("lights, color, flash đều đổi cả khung hình: chỉ chọn một, ghép thêm string, ring hoặc bars")
    if len(a.clips) > 1 and not multi: die("nhiều ảnh nối nhau chỉ dùng cho lights hoặc color")
    tint = TINT.get(kinds[0], ("#FF5CA8", "#6FE3FF"))
    a.accent, a.accent2 = a.accent or tint[0], a.accent2 or tint[1]
    a.vivid = a.vivid or {"color": 1.4, "lights": 1.15}.get(next(iter(multi), ""), 1)
    a.dark = a.dark or (1.08 if "color" in kinds else 1)
    for f in (a.music, a.logo, *(a.cut or [])):
        if f and not Path(f).is_file(): die(f"không thấy tệp {f}")
    a.cy_set = a.cy is not None
    a.cy = 0.5 if a.cy is None else a.cy
    for k, lo, hi in (("cx", 0, 1), ("cy", 0, 1), ("amp", 0.01, 0.3), ("strings", 1, 6), ("gap", 0.01, 0.4), ("radius", 0.08, 0.4), ("pulses", 1, 12), ("soft", 0.005, 0.3), ("dark", 0.1, 1.2), ("on", 0.03, 0.4), ("bright", 0.5, 1.6), ("vivid", 0, 2.5), ("size_spot", 0.05, 0.8), ("lead", 0, 16), ("beats", 1, 16), ("focus", 0, 1), ("bpm", 40, 260), ("start", 0, 1e6), ("music_in", 0, 1e6)):
        v = getattr(a, k)
        if v is not None and not lo <= v <= hi: die(f"--{k.replace('_', '-')} từ {lo:g} đến {hi:g}")
    photo = is_photo(a.clip) or len(a.clips) > 1  # nhiều ảnh/ clip: độ dài theo nhạc
    if not a.music and (photo or not has_audio(a.clip)): die("không có tiếng để chạy theo: thêm --music")
    a.sound, a.sound_in = (a.music, a.music_in) if a.music else (a.clip, a.start)
    have = media_dur(a.sound) - a.sound_in
    left = 1e9 if photo else media_dur(a.clip) - a.start
    if min(left, have) < 1: die("đoạn lấy ngắn hơn 1 giây, xem lại --start, --music-in")
    sh = show_from(a, f"{'-'.join(kinds)} {Path(a.clip).stem}")
    total = math.floor(min(a.dur or (8 if photo else left), left, have) * sh.fps + 1e-6) / sh.fps
    if a.dur and total < a.dur - 0.05: print(f"  chỉ dựng được {total:.2f}s vì hết {'nhạc' if have < left else 'clip'}")
    if total < 1: die("--dur ít nhất 1 giây")
    clips = [Clip(f, sh.W, sh.H, sh.fps, a.start if len(a.clips) == 1 else 0, None if is_photo(f) else total if len(a.clips) == 1 else min(total, 6), a.focus) for f in a.clips]
    if a.vivid != 1:
        for q in clips:
            if q.photo: q.at = (lambda t, im=rich(q.at(0), a.vivid): im)
    c = Ctx(a, sh, clips, total)
    amp = a.amp
    for k in kinds:
        a.amp = amp or AMP.get(k, 0.1)
        for name, fn, still in MODES[k](c):
            def call(t, fn=fn, v=a.amp):
                a.amp = v
                return fn(t)
            sh.overlays.append(Layer(name, 0, total, call, still=still))
    for i, (x, y, k) in enumerate(c.shots):
        q = clips[k]
        sh.scenes.append(Layer(f"canh-{i + 1}", x, y - x, q.at, src=None if q.photo else a.clips[k], src_in=a.start if len(a.clips) == 1 else 0, still=q.photo))
    sh.notes.append("lớp đã khớp với tiếng: dời nhạc thì dời cả lớp, đổi nhạc thì chạy lại")
    cap, a.capcut = a.capcut, None
    sh.audio.append({"src": a.sound, "start": 0, "in": a.sound_in, "duration": total, **({"fade_out": min(0.8, total / 4)} if a.music else {})})
    deliver(sh, a)
    if cap:
        if not a.music: sh.audio = []  # tiếng nằm ngay trong clip gốc
        sh.capcut(cap)
        if not a.music:
            f = Path(cap) / "spec.json"
            spec = json.loads(f.read_text("utf-8"))
            spec["scenes"][0]["volume"] = 1
            f.write_text(json.dumps(spec, ensure_ascii=False, indent=1), "utf-8")


if __name__ == "__main__":
    main()
