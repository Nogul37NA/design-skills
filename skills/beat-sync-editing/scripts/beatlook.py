"""Các cảnh dựng trọn gói cho beatkit.py: columns, halves, mono, trio, bands. Không chạy riêng.

Mỗi hàm nhận c (mục trong spec, c["marks"]: giây của từng chỗ đổi hình tính từ đầu cảnh), khung W x H,
trả về fn(t) vẽ khung hình ở giây t.
"""
import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "capcut-draft" / "scripts"))
from layerkit import FONT, IMG, Clip, blank, clamp, cover, cv2, die, e_io, e_out, fade, from_pil, load, mix, over, place, seg  # noqa: E402

RIM = ((150, 60, 205), (40, 105, 225), (190, 120, 200), (0, 175, 215), (255, 120, 85))  # viền màu quanh bóng đổ, xoay vòng theo cột


def ramp(stops):
    """Bảng 256 màu từ các mốc (độ sáng 0-1, màu)."""
    x = np.linspace(0, 1, 256)
    p = [s[0] for s in stops]
    return np.stack([np.interp(x, p, [s[1][i] for s in stops]) for i in range(3)], 1).round().astype(np.uint8)


RED = ramp(((0, (16, 28, 46)), (0.24, (46, 40, 72)), (0.46, (142, 44, 62)), (0.7, (222, 60, 62)), (1, (252, 98, 80))))
ICE = ramp(((0, (244, 239, 222)), (0.34, (238, 237, 222)), (0.5, (190, 218, 218)), (0.68, (96, 150, 170)), (0.86, (30, 72, 92)), (1, (8, 24, 36))))


def tone(im, lut):
    g = cv2.cvtColor(im[..., :3], cv2.COLOR_RGB2GRAY)
    out = np.empty_like(im)
    out[..., :3], out[..., 3] = lut[g], 255
    return out


def solid(im):
    im[..., 3] = 255
    return im


# ---------- vệt sáng dùng chung ----------
def rays(W, H, seed, k):
    """Nét phấn trắng toả ra tới mép khung, đi từng cặp, mặt nét nhám; k 0..1 là độ vươn."""
    m, rnd, a = np.zeros((H, W), np.uint8), random.Random(seed), 0.0
    while a < 2 * math.pi:
        a += rnd.choice((0.07, 0.16, 0.24, 0.36)) * rnd.uniform(0.8, 1.25)
        r0 = rnd.uniform(0.5, 0.82)
        r1 = r0 + rnd.uniform(0.4, 0.9) * k
        p, q = [(W / 2 + math.cos(a) * r * W * 0.52, H / 2 + math.sin(a) * r * H * 0.66) for r in (r0, r1)]
        w = rnd.uniform(0.003, 0.0062) * max(W, H)
        n = (-(q[1] - p[1]), q[0] - p[0])
        z = max(1.0, math.hypot(*n))
        n = (n[0] / z * w / 2, n[1] / z * w / 2)
        pts = np.array([(p[0], p[1]), (q[0] + n[0], q[1] + n[1]), (q[0] - n[0], q[1] - n[1])])
        cv2.fillConvexPoly(m, np.int32(pts * 16), rnd.randint(185, 250), cv2.LINE_AA, 4)
    c = max(1, round(max(W, H) / 900))
    grit = np.random.default_rng(seed).integers(120, 256, (H // c + 1, W // c + 1), np.uint8)
    m = cv2.multiply(m, cv2.resize(grit, (W, H), interpolation=cv2.INTER_LINEAR), scale=1 / 215)
    return cv2.merge([m] * 4)


def arc(W, H, seed, k):
    """Quầng sáng cong mờ lướt ra mép khung; k 0..1."""
    rnd, s = random.Random(seed), 4
    w, h = W // s, H // s
    m = np.zeros((h, w), np.uint8)
    r = mix(0.27, 0.56, e_out(k)) * max(w, h)
    for a in (rnd.uniform(0, 360), rnd.uniform(0, 360)):
        cv2.ellipse(m, (w // 2, h // 2), (round(r), round(r * 0.86)), 0, a, a + 78, 255, max(2, round(0.026 * max(w, h))), cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), 0.008 * max(w, h))
    return fade(cv2.merge([cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)] * 4), 0.55 * math.sin(math.pi * clamp(k)))


def shake(im, k):
    """Rung nhoè: năm bóng chồng dọc tách rời nhau, nhoè ngang nhẹ. k 1 -> 0."""
    if k < 0.03: return im
    H, W = im.shape[:2]
    acc = np.zeros(im.shape, np.float32)
    n = int(W * 0.05 * k) | 1
    soft = cv2.blur(im, (n, max(1, int(H * 0.012 * k)) | 1))
    for i in range(6):
        cv2.accumulate(cv2.warpAffine(soft, np.float32([[1, 0, (i % 2 - 0.5) * W * 0.024 * k], [0, 1, (i - 2.5) * H * 0.034 * k]]), (W, H), borderMode=cv2.BORDER_REFLECT_101), acc)
    return solid(cv2.convertScaleAbs(acc, alpha=1 / 6))


def burst(im, k):
    """Phóng nhoè từ tâm, càng mạnh càng loá."""
    if k < 0.02: return im
    H, W = im.shape[:2]
    small, acc = cv2.resize(im, (W // 2, H // 2), interpolation=cv2.INTER_AREA), np.zeros((H // 2, W // 2, 4), np.float32)
    for i in range(20): cv2.accumulate(place(small, W // 2, H // 2, W / 4, H / 4, 1 + k * 0.42 * i / 19, edge=True), acc)
    return solid(cv2.resize(cv2.convertScaleAbs(acc, alpha=(1 + 0.8 * k) / 20), (W, H), interpolation=cv2.INTER_LINEAR))


# ---------- columns ----------
def night(W, H):
    """Nền mặc định: biển đêm có trăng. Trả (ảnh nền, lớp sương tím trôi)."""
    s = 2
    w, h = W // s, H // s
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    x, y = xx / w, yy / h
    rnd = np.random.default_rng(4)

    def cloud(cx, cy):
        n = cv2.resize(rnd.random((cy, cx)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
        return n + 0.5 * cv2.resize(rnd.random((cy * 2, cx * 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    base = np.stack([21 + 9 * (1 - y), 21 + 10 * (1 - y), 32 + 15 * (1 - y)], 2)
    r = np.hypot((x - 0.5) * w, (y - 0.25) * h) / min(w, h)
    base += (np.exp(-r * 5.5) * 92)[..., None] * np.float32([0.92, 0.94, 1.1])
    sea = np.clip((y - 0.6) / 0.4, 0, 1)
    off = np.abs(x - 0.5) * (1 if W >= H else W / H * 1.6)
    slope = np.clip((sea + 0.04 - off * 0.45) * 330, 0, 359).astype(np.float32)  # gợn nước dốc từ dưới trăng ra hai bên

    def crest(rows, cols, sharp):
        n = cv2.resize(rnd.random((rows, cols)).astype(np.float32), (w, 360), interpolation=cv2.INTER_CUBIC)
        return np.exp(-np.abs(cv2.remap(n, xx, slope, cv2.INTER_LINEAR) - 0.5) * sharp)
    spark = np.clip(cloud(16, 24) - 0.92, 0, 1) * 1.9
    wave = crest(24, 5, 15) * 0.17 * np.exp(-off * 4) * np.clip(cloud(7, 9) - 0.4, 0, 1) + crest(34, 6, 10) * spark * (np.exp(-(off / 0.12) ** 2) + 0.06)
    wave = wave * (sea > 0) * (0.15 + 0.85 * np.sin(np.pi * np.clip(sea * 1.05, 0, 1)))
    base = base * (1 - 0.42 * sea[..., None]) + (wave * 440)[..., None] * np.float32([0.93, 0.95, 1.05])
    disc = np.clip((0.098 - r) * min(w, h) + 0.5, 0, 1)[..., None]
    base = base * (1 - disc) + np.float32([232, 230, 244]) * disc
    line = np.exp(-np.abs(y - 0.235) * h / 0.9) * np.clip(1 - np.abs(x - 0.5) / 0.42, 0, 1) ** 1.4  # vệt mây mỏng cắt ngang trăng
    tail = np.clip((0.5 - x) * w / min(w, h) - 0.085, 0, None)  # đuôi mây vuốt từ mép trái mặt trăng xuống vạch ngang
    lip = (0.235 - y) * h / min(w, h)
    curl = np.clip((0.05 * np.exp(-tail / 0.045) - lip) * min(w, h) / 1.5, 0, 1) * (lip > 0) * (x < 0.5) * np.exp(-tail / 0.12) * (1 - disc[..., 0])
    base = base * (1 - 0.6 * line[..., None] * disc) + (line[..., None] * (1 - disc)) * np.float32([120, 120, 140])
    base = base * (1 - curl[..., None]) + np.float32([226, 224, 238]) * curl[..., None]
    bg = np.dstack([np.clip(base, 0, 255), np.full((h, w), 255, np.float32)]).astype(np.uint8)
    veil = np.zeros((h, w), np.float32)
    wx, wy = x + 0.09 * (cloud(4, 3) - 0.75), y + 0.13 * (cloud(5, 4) - 0.75)
    for y0, tilt, amp, bend, ph in ((0.02, 0.5, 0.09, 6.0, 0.3), (0.62, -0.26, 0.05, 7.0, 2.0), (0.88, -0.1, 0.05, 9.0, 4.1), (0.28, 0.42, 0.07, 8.0, 5.0), (0.52, 0.2, 0.06, 5.0, 1.2)):
        gap = wy - y0 - tilt * (wx - 0.5) - amp * np.sin(wx * bend + ph)  # dải lụa uốn: một mép sắc, một mép tan
        lit = np.clip(np.sin(wx * 6.1 + 2.3 * ph) * 0.6 + 0.42 + 0.5 * np.abs(wx - 0.5), 0, 1.1) ** 1.4
        veil += lit * (np.exp(-np.abs(gap) * 26) * 0.27 + np.exp(-np.abs(gap) * np.where(gap > 0, 7, 17)) * 0.5)
    for hx, hy, hw, hh, a in ((0.9, 0.34, 0.075, 0.035, 0.75), (0.96, 0.53, 0.085, 0.035, 0.8), (0.55, 0.68, 0.06, 0.03, 0.4), (0.04, 0.5, 0.05, 0.05, 0.45), (0.33, 0.93, 0.11, 0.04, 0.45)):
        veil += a * np.exp(-np.abs((x - hx) / hw) ** 1.3 - np.abs((y - hy - 0.25 * (x - hx)) / hh) ** 1.3)  # chỗ sương tụ sáng
    veil = np.tanh(veil * (0.5 + 0.55 * cloud(9, 7)))
    veil = cv2.GaussianBlur(np.clip(veil * 1.1, 0, 1.1).astype(np.float32), (0, 0), h * 0.006)[..., None]
    fog = np.dstack([veil * np.float32([112, 102, 196]) + veil ** 3 * np.float32([66, 66, 44]), veil * 255 * 0.55]).clip(0, 255).round().astype(np.uint8)
    return tuple(cv2.resize(v, (W, H), interpolation=cv2.INTER_LINEAR) for v in (bg, fog))


def streak(im, k, seed, tear=True):
    """Xé ngang: từng dải mảnh bị kéo lệch và nhoè dài. k 0..1, gần 1 thì cả khung thành sợi.
    tear=False: hình còn nguyên, chỉ vài sợi sáng rỉ ra."""
    if k < 0.02: return im
    H, W = im.shape[:2]
    rnd, unit = np.random.default_rng(seed), max(1, H // 200)
    n = H // unit + 1
    if not tear:
        far = int(W * (0.015 + 0.2 * k)) | 1
        long = cv2.blur(cv2.dilate(im, np.ones((1, far), np.uint8)), (far, 1))
        hit = np.repeat((rnd.random(n) < 0.05 + 0.6 * k).astype(np.float32) * rnd.uniform(0.35, 0.95, n).astype(np.float32), unit)[:H]
        side = np.repeat(rnd.integers(-far // 2, far // 2 + 1, n), unit)[:H].astype(np.float32)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        long = cv2.remap(long, xx + side[:, None], yy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
        hit = hit[:, None, None]
        return solid((im * (1 - hit) + long * hit).astype(np.uint8))
    pull = rnd.normal(0, 1, n) * (rnd.random(n) < 0.25 + 0.75 * k)
    dx = np.repeat(pull, unit)[:H].astype(np.float32) * W * 0.055 * k ** 1.2
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    torn = cv2.remap(im, xx + dx[:, None], yy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    long = cv2.blur(torn, (int(W * (0.03 + 0.4 * k ** 2)) | 1, 1))
    if k > 0.7: long = cv2.blur(long, (int(W * 0.2 * k) | 1, 1))
    hit = np.repeat((rnd.random(n) < 0.12 + 0.35 * k + clamp((k - 0.6) / 0.35)).astype(np.float32), unit)[:H][:, None, None]
    return solid((torn * (1 - hit) + long * hit).astype(np.uint8))


def column(path, h, i):
    """Một cột cao h: (tấm nền có bóng đổ, người tách nền, lệch người so với tâm tấm). Người bị cắt ở đáy tấm."""
    w = round(h * 0.545)
    a = load(path, keep=True)
    ys, xs = np.where(a[..., 3] > 12)
    if not len(ys) or a[..., 3].min() > 250: die(f"{Path(path).name}: columns cần PNG nền trong suốt")
    a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]

    def body(tall, wide):
        k = clamp(wide / a.shape[1], tall / a.shape[0], 1.3 * tall / a.shape[0])  # người đứng thẳng thì phóng tới vừa bề ngang, cắt ngang đùi
        b = cv2.resize(a, (max(1, round(a.shape[1] * k)), max(1, round(a.shape[0] * k))), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
        return b[:round(tall)]
    man, big = body(h * 0.8, w * 0.92), body(h * 0.955, w * 1.1)
    side = 1 if i % 2 == 0 else -1  # người lệch một bên, bóng lệch bên kia
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    v = 1 - 0.6 * np.clip(np.hypot((xx / w - 0.5) * 0.95, (yy / h - 0.42) * 0.9) / 0.66, 0, 1) ** 2
    pad = round(w * 0.3)
    wall, foot = np.zeros((h, w + 2 * pad, 4), np.uint8), round(h * 0.035)
    wall[:, pad:pad + w] = np.dstack([v * 232, v * 230, v * 234, np.full((h, w), 255, np.float32)]).astype(np.uint8)
    m = np.zeros((h, w + 2 * pad), np.uint8)
    x0 = pad + round(w / 2 - side * w * 0.17 - big.shape[1] / 2)
    s0, s1 = max(0, -x0), min(big.shape[1], m.shape[1] - x0)
    m[h - big.shape[0]:, x0 + s0:x0 + s1] = big[:, s0:s1, 3]
    keep = np.zeros(m.shape[1], np.float32)
    keep[pad - round(w * 0.03):pad + w + round(w * 0.03)] = 1  # bóng chỉ tràn mép tấm một chút
    m = (m * keep[None]).astype(np.uint8)
    b = round(h * 0.012)
    rim = cv2.GaussianBlur(cv2.dilate(m, np.ones((1, 2 * b + 1), np.uint8)), (0, 0), h * 0.013)
    rim = np.roll(rim, -side * b, 1)[..., None].astype(np.float32) / 255 * 0.5
    wall = over(wall, (rim * np.float32([*RIM[i % len(RIM)], 255])).round().astype(np.uint8))
    m = cv2.GaussianBlur(m, (0, 0), h * 0.0022)
    dark = np.zeros((*m.shape, 4), np.uint8)
    dark[..., 3] = (m * 0.985).astype(np.uint8)
    wall = cv2.copyMakeBorder(over(wall, dark), foot, foot, 0, 0, cv2.BORDER_CONSTANT)
    gx = np.exp(-((np.arange(w + 2 * pad) - pad - w / 2 + side * w * 0.12) / (w * 0.3)) ** 2)[None, :, None]
    gy = np.exp(-(((np.arange(foot) + 0.5) / foot - 0.3) / 0.24) ** 2)[:, None, None]
    wall[-foot:] = (gx * gy * np.float32([*RIM[(i + 2) % len(RIM)], 255]) * 0.75).round().astype(np.uint8)  # vệt màu hắt xuống nước dưới chân tấm
    return wall, man, side * w * (0.47 if i == 0 else 0.16)


def columns(c, W, H, fps, d, font=None):
    """Máy quay lia qua dãy cột nhân vật: mỗi mốc thêm một cột bung ra từ một vạch, mốc cuối lùi ra thấy cả dãy."""
    marks, n = c["marks"], len(c["cells"])
    wide = W >= H
    near = 1.11 * H if wide else 1.38 * W  # chiều cao một cột lúc gần
    pitch, slim = 0.633, 0.545  # khoảng cách, bề rộng tính theo chiều cao cột
    far = min(0.8 * H, max(0.0 if wide else 0.4 * H, 1.03 * W / (pitch * (n - 1) + slim)))
    first = min(0.61 * H, near * 0.7)
    cols = [column(p, round(near), i) for i, p in enumerate(c["cells"])]
    if c.get("bg"): bg, fog = Clip(c["bg"], W, H, fps, c.get("bg_in", 0), d), None
    else: bg, fog = night(W, H)
    spot = lambda i: mix(0.23, 0.83, (i / max(1, n - 1)) ** 1.4) if wide else mix(0.44, 0.56, i / max(1, n - 1))  # noqa: E731  chỗ đứng trên khung
    span = lambda ph: pitch * ph  # noqa: E731

    def view(t):
        """(chiều cao cột, x của cột 0, y tâm cột, mức gần 0-1, vị trí nền 0-1)"""
        i = max(k for k, m in enumerate(marks) if t >= m - 1e-6)
        u, ln = t - marks[i], (marks[i + 1] if i + 1 < len(marks) else d) - marks[i]
        f = clamp(ln / 2.0, 0.35, 1.0)
        if i < n:
            x = W * (spot(i) - 0.05 * clamp(u / ln)) - i * span(near)
            if i == 0:
                p = e_io(seg(u, 0.22 * f, 1.4 * f)) if n > 1 or ln > 1 else 1.0
                return mix(first, near, p), mix(0.13 * W if wide else 0.5 * W, x, p), 0.455 * H, p, 0.0
            p = e_out(clamp(u / (0.55 * f)))
            back = W * (spot(i - 1) - 0.05) - (i - 1) * span(near)
            return near, mix(back, x, p), 0.455 * H, 1.0, (i - 1 + p) / max(1, n - 1)
        p = 0.42 * e_out(clamp(u / (0.14 * f))) + 0.58 * e_io(clamp(u / (0.95 * f))) if wide else e_out(clamp(u / f))  # giật ra rồi lùi tiếp
        ph, end = mix(near, far, p), (n - 1) * span(far)
        rest = (W - end) / 2
        if end + slim * far > 1.15 * W: rest = mix(W * 0.62 - end, W * 0.38, e_io(clamp(u / ln)))  # dãy dài hơn khung: lia ngược về cột đầu
        return ph, mix(W * (spot(n - 1) - 0.05) - (n - 1) * span(near), rest, p) - 0.012 * W * u / ln, 0.455 * H, 1 - p, 1.0

    def fn(t):
        ph, x0, cy, close, q = view(t)
        z = mix(1.06, 2.0, close)
        cx = W / 2 + close * mix(0.45, -0.45, q) * W
        im = place(bg.at(t) if fog is None else bg, W, H, cx, H / 2 + 0.1 * H * close, z, edge=True)
        if fog is not None: im = over(im, fade(place(fog, W, H, cx + math.sin(t * 0.5) * 0.06 * W, H / 2 - 0.02 * H * t / 2, z * 1.1, 2 * math.sin(t * 0.3), edge=True), (0.78 + 0.22 * math.sin(t * 1.7 + 1)) * mix(0.72, 0.34, close)))
        if fog is not None and q > 0: im = solid(cv2.convertScaleAbs(im, alpha=1 - 0.3 * q))  # càng lia xa trăng càng tối
        k = ph / near
        for i, (wall, man, off) in enumerate(cols):
            if t < marks[i] - 1e-6: break
            cxi = x0 + i * span(ph)
            if not -0.5 * ph < cxi < W + 0.5 * ph: continue
            f = clamp((marks[i + 1] - marks[i]) / 2.0, 0.35, 1.0)
            s = mix(0.11 if i == 0 else 0.035, 1, 1 - (1 - clamp((t - marks[i] - (0.22 if i == 0 else 0.03) * f) / (0.42 * f))) ** 2.6)  # tấm và người cùng bung từ hai vạch riêng
            for lay, x, y in ((wall, cxi, cy), (man, cxi + off * k, cy + ph / 2 - man.shape[0] * k / 2)):
                M = np.float32([[k * s, 0, x - k * s * (lay.shape[1] - 1) / 2], [0, k, y - k * (lay.shape[0] - 1) / 2]])
                src = lay
                if k < 0.55: src, M = cv2.resize(lay, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA), M @ np.float32([[2, 0, 0], [0, 2, 0], [0, 0, 1]])
                im = over(im, cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT))
        k, tear = 0.0, True
        for m in marks[1:]:  # xé ngang quanh mỗi mốc: rỉ dần 0,17 giây trước, tắt nhanh sau mốc
            if m - 0.17 < t < m - 1e-6: k, tear = 0.05 + 0.75 * ((t - m + 0.17) / 0.17) ** 1.8, False
            elif m - 1e-6 <= t < m + 0.13: k = 1 - 0.92 * (max(0.0, t - m) / 0.13) ** 0.7
        return streak(im, k, int(t * fps), tear)
    return fn


# ---------- halves ----------
def note(tx, size):
    """Nhãn chữ có chân nghiêng 45 độ, mũi tên chỉ lên bên trái. Trả (lớp, chỗ đầu mũi tên trong lớp)."""
    path = "C:/Windows/Fonts/times.ttf"
    f = ImageFont.truetype(path if Path(path).is_file() else FONT, max(9, round(size)))
    w = f.getlength(tx)
    R = round(w / 2 + size * 3.4)
    im = Image.new("RGBA", (2 * R, 2 * R), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((R, R), tx, font=f, fill="#FFFFFF", anchor="mm")
    im = im.rotate(45, Image.BICUBIC)
    dr, a, b = ImageDraw.Draw(im), (R - size * 0.75, R - size * 0.75), (R - size * 2.2, R - size * 2.0)
    lw = max(1, round(size * 0.09))
    dr.line([a, b], fill="#FFFFFF", width=lw)
    dr.line([(b[0], b[1] + size * 0.72), b, (b[0] + size * 0.72, b[1])], fill="#FFFFFF", width=lw)
    lay = from_pil(im)
    m = np.zeros_like(lay)
    m[..., 3] = cv2.convertScaleAbs(cv2.GaussianBlur(lay[..., 3], (0, 0), size * 0.16), alpha=1.1)
    return over(m, lay), b  # bóng mờ để chữ còn đọc được trên nền sáng


def halves(c, W, H, fps, d, font=None):
    """Nửa đầu khung là ảnh chính, máy quay nhảy tới từng chỗ; nửa kia đổi ảnh mỗi mốc."""
    marks = c["marks"]  # marks[0] = 0: ảnh chính đứng một mình; marks[1:]: từng ảnh bên kia
    side = W >= H  # khung ngang chia trái phải, khung dọc chia trên dưới
    w, h = (W // 2, H) if side else (W, H // 2)
    a = load(c["main"])
    ih, iw = a.shape[:2]
    a[..., 3] = 255
    small = cv2.resize(a, (iw // 2, ih // 2), interpolation=cv2.INTER_AREA)
    fill = max(w / iw, h / ih)
    refs = [Clip(p, w, h, fps, s, e - m, fo) for (p, s, fo), m, e in zip(c["cells"], marks[1:], [*marks[2:], d])]
    spots, tags = [], []
    for at, tx, tag in c["spots"]:
        spots.append(at or (spots[-1] if spots else (0.5, 0.3, 2.0)))
        tags.append((tx if tx is not None else tags[-1][0] if tags and not at else "", tag or (tags[-1][1] if tags and not at else (0.63, 0.58))))
    notes = {tx: note(tx, min(w, h) * 0.058) for tx, _ in tags if tx.strip()}
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dark = 1 - 0.66 * np.clip((np.hypot((xx / W - 0.5) * 1.55, (yy / H - 0.5) * 1.5) - 0.42) / 0.68, 0, 1) ** 1.3
    dark = np.dstack([dark, dark, dark, np.ones_like(dark)]).astype(np.float32)

    def pose(at):  # tâm (x, y) của ảnh chính nằm giữa nửa khung, không để hở mép
        s = fill * at[2]
        cx = clamp(at[0], w / 2 / s / iw, 1 - w / 2 / s / iw)
        cy = clamp(at[1], h / 2 / s / ih, 1 - h / 2 / s / ih)
        return cx, cy, s
    start = (0.5, c.get("focus", 0.3), 1.0)

    def fn(t):
        i = max(k for k, m in enumerate(marks) if t >= m - 1e-6)
        now = pose(start if i == 0 else spots[i - 1])
        nxt = pose(spots[i]) if i < len(spots) else now
        end = marks[i + 1] if i + 1 < len(marks) else d
        ln = min(0.24, 0.55 * (end - marks[i]))
        moving = nxt != now and t > end - ln
        q = clamp((t - end + ln) / ln * 0.96 + 0.04)
        p = 0.0 if not moving else e_io(q) if i else 1 - (1 - q) ** 1.6
        s = math.exp(mix(math.log(now[2]), math.log(nxt[2]), p))
        x, y = mix(now[0], nxt[0], p), mix(now[1], nxt[1], p)

        im = cv2.warpAffine(small if s < 0.55 else a, np.float32([[s * (2 if s < 0.55 else 1), 0, w / 2 - x * iw * s], [0, s * (2 if s < 0.55 else 1), h / 2 - y * ih * s]]), (W, H),
                            flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        out = blank(W, H, "#0B0A0B")
        cut = 1.0 if i else 1 + p  # đoạn mở: ảnh chính vừa phóng vừa lấn sang nửa kia
        X, Y = (round(w * cut), H) if side else (W, round(h * cut))
        out = over(out, np.where((xx < X)[..., None] & (yy < Y)[..., None], im, 0).astype(np.uint8))
        if i:
            pic = refs[i - 1].at(t - marks[i])
            if side: out[:, w:w + pic.shape[1]] = pic
            else: out[h:h + pic.shape[0]] = pic
            tx, (tx_, ty) = tags[i - 1]
            if tx.strip() and not moving:
                lay, tip = notes[tx]
                x0, y0 = round(tx_ * w - tip[0]), round(ty * h - tip[1])
                out = over(out, cv2.warpAffine(lay, np.float32([[1, 0, x0], [0, 1, y0]]), (W, H)))
        return solid((out * dark).astype(np.uint8))
    return fn


# ---------- mono, trio ----------
BOX = ((0.735, 0.43, 0.19), (0.755, 0.03, 0.215), (0.1, 0.0, 0.225), (0.39, 0.29, 0.17), (0.19, 0.6, 0.18), (0.675, 0.47, 0.175))  # trái, trên, cạnh (theo bề ngang)


def mono(c, W, H, fps, d, shot, font=None):
    """Cả cảnh ngả đỏ, một ô vuông âm bản xanh kèm con trỏ chuột nhảy chỗ mỗi mốc."""
    marks, u, own = c["marks"], max(W, H), c.get("boxes")
    boxes = own or [b if W >= H else (clamp(b[0] - 0.08, 0.05, 0.6), b[1], b[2] * 1.75) for b in BOX]
    k = u / 1280
    mouse = Image.new("RGBA", (round(33 * k), round(40 * k)), (0, 0, 0, 0))
    ImageDraw.Draw(mouse).polygon([(v[0] * k * 1.25, v[1] * k * 1.25) for v in ((3, 2), (3, 24), (9, 19), (13, 28), (17, 26), (13, 18), (21, 17))], fill="#F4F1E6")
    mouse = from_pil(mouse)

    # Theo clip gốc: ô đứng chỗ đầu 0,1 giây rồi mới nhảy, mỗi lần nhảy trễ hơn phách một chút, cuối cảnh nhảy thêm một lần.
    # Tự đặt boxes thì ô k đứng đúng phách k.
    if own: hops = [(0.0, 0)] + [(m, k + 1) for k, m in enumerate(marks[1:])]
    else: hops = [(0.0, 0)] + [(m + (0.05 if k else min(0.11, 0.3 * d / len(marks))), k % 5 + 1) for k, m in enumerate(marks)] + ([(d - 0.08, 1)] if d > 1 else [])
    say = words(c.get("next_word") or "", W, H, font)

    def fn(t):
        j = max(i for i, m in enumerate(marks) if t >= m - 1e-6)
        s = t - marks[j]
        im = shot.at(t)
        im = place(im, W, H, W / 2, H / 2, 1.0 + 0.05 * t / d + 0.035 * (1 - e_out(clamp(s / 0.22))), edge=True)
        out = tone(im, RED)
        n = max(i for i, h in enumerate(hops) if t >= h[0] - 1e-6)
        now, was, g = boxes[hops[n][1] % len(boxes)], boxes[hops[max(0, n - 1)][1] % len(boxes)], t - hops[n][0]
        p = e_out(clamp((g + 1 / fps) / 0.13)) if n else 1.0  # trượt sang chỗ mới, thấy một khung hình ở giữa đường
        x, y, z = [mix(a, b, p) for a, b in zip(was, now)]
        x, y, z = round(x * W), round((y - 0.03 * min(g, 0.4)) * H), round(z * W)
        x, y = min(max(0, x), W - z), min(max(0, y), H - z)
        cell = tone(cv2.convertScaleAbs(im[y:y + z, x:x + z], alpha=1.12, beta=-16), ICE)
        r = max(2, round(4 * k))
        m = np.zeros((z, z), np.uint8)
        cv2.rectangle(m, (r, r), (z - r - 1, z - r - 1), 255, -1)
        m = cv2.GaussianBlur(cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))), (3, 3), 0)[..., None].astype(np.float32) / 255
        out[y:y + z, x:x + z] = (out[y:y + z, x:x + z] * (1 - m) + cell * m).astype(np.uint8)
        g = max(2, round(3.4 * k))
        for px, py in ((x, y), (x + z, y + z)): cv2.rectangle(out, (px - g, py - g), (px + g, py + g), (244, 241, 230, 255), -1)
        out = over(out, cv2.warpAffine(mouse, np.float32([[1, 0, x + z + 4 * k], [0, 1, y + z + 9 * k]]), (W, H)))
        b = j + s / max(1e-3, (marks[j + 1] if j + 1 < len(marks) else d) - marks[j])  # đang ở phách thứ mấy
        v = b % 5
        if 1.4 < v < 3.05: out = over(out, fade(rays(W, H, int(t * fps / 3) + 7, 0.35 + 0.65 * clamp((v - 1.4) / 0.35)), 0.95 * min(1, (3.05 - v) / 0.3)))
        for q, a in enumerate((0.35, 2.1, 2.75, 4.3)):
            if a < v < a + 0.75: out = over(out, arc(W, H, 17 * q + 3 + int(b // 5), (v - a) / 0.75))
        if d > 1 and t > d - 0.075: say(out, 0)  # chữ của cảnh trio kế tiếp ló ra trước hai khung hình
        return solid(out)
    return fn


def shine(im, W, H, j, s, ln, side, fps, k):
    """Hai mốc có quầng sáng cong rồi hai mốc có nét phấn."""
    if j % 4 in (2, 3): return over(im, fade(rays(W, H, side * 31 + int((s + j) * fps / 3), 0.5 + 0.5 * clamp(s / ln)), k * (min(1, s / 0.08) if j % 4 == 2 else 1 - 0.5 * s / ln)))
    return over(im, fade(arc(W, H, side * 17 + j, clamp(s / ln)), k))


def words(tx, W, H, font):
    """Một chữ xếp ba lần. Trả hàm vẽ thẳng lên khung: chữ thứ j đặc, hai chữ kia chỉ có viền."""
    tx = tx.strip().upper()
    if not tx: return lambda im, j: im
    f = ImageFont.truetype(font, 200)
    l, t0, r, b = f.getbbox(tx)
    fat = 4 if any(ord(q) > 127 for q in tx) else 9  # chữ có dấu thì đắp mỏng hơn, kẻo dấu dính vào thân
    lay = []
    for full in (True, False):
        im = Image.new("RGBA", (round(r - l) + 60, round(b - t0) + 60), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((30 - l, 30 - t0), tx, font=f, fill="#FFFFFF" if full else (0, 0, 0, 0), stroke_width=fat if full else fat + 5, stroke_fill="#FFFFFF")
        if not full:  # chỉ giữ viền
            core = Image.new("L", im.size, 0)
            ImageDraw.Draw(core).text((30 - l, 30 - t0), tx, font=f, fill=255, stroke_width=fat, stroke_fill=255)
            v = np.array(im)
            v[..., 3] = np.minimum(v[..., 3], 255 - np.array(core))
            im = Image.fromarray(v)
        a = from_pil(im)
        wide = W >= H
        box = (0.193 * W, 0.095 * H) if wide else (0.62 * W, 0.07 * H)
        hh = min(box[1], box[0] / (a.shape[1] * 1.45) * a.shape[0])  # kéo ngang 1,45 lần cho ra chữ bè
        ww = min(box[0], hh * a.shape[1] / a.shape[0] * 1.45)
        lay.append(cv2.resize(a, (max(2, round(ww)), max(2, round(hh))), interpolation=cv2.INTER_AREA))
    for i, a in enumerate(lay):  # viền tối mảnh để chữ trắng còn đọc được trên nền trắng
        g = max(2, round(a.shape[0] * 0.09))
        a = cv2.copyMakeBorder(a, g, g, g, g, cv2.BORDER_CONSTANT)
        m = np.zeros_like(a)
        m[..., 3] = cv2.convertScaleAbs(cv2.GaussianBlur(a[..., 3], (0, 0), g * 0.45), alpha=0.8)
        lay[i] = over(m, a if i == 0 else fade(a, 0.88))

    def draw(im, j):
        for i in range(3):
            x, y = (W * (0.5 + 0.223 * (i - 1)), H * 0.5) if W >= H else (W / 2, H * (0.5 + 0.082 * (i - 1)))
            a = lay[0] if i == j % 3 else lay[1]
            x0, y0 = round(x - a.shape[1] / 2), round(y - a.shape[0] / 2)
            im[y0:y0 + a.shape[0], x0:x0 + a.shape[1]] = over(im[y0:y0 + a.shape[0], x0:x0 + a.shape[1]], a)
        return im
    return draw


def trio(c, W, H, fps, d, shot, font):
    """Một chữ xếp ba lần; mỗi mốc một chữ đặc, hai chữ viền; ảnh màu, đen trắng, rồi màu gắt."""
    marks, say = c["marks"], words(c.get("word") or "", W, H, font)

    def look(im, j):
        if j % 3 == 1:
            g = cv2.cvtColor(im[..., :3], cv2.COLOR_RGB2GRAY)
            g = cv2.merge([g, g, g, im[..., 3]])
            return solid(np.clip(cv2.addWeighted(g, 0.86, im, 0.14, 0) * np.float32([1.02, 1.0, 1.06, 1]), 0, 255).astype(np.uint8))
        if j % 3 == 2:  # màu gắt: vàng và xanh ngọc
            v = im[..., :3].astype(np.float32)
            g = v.mean(2, keepdims=True)
            v = np.clip((g + (v - g) * 1.5 - 118) * 1.24 + 126, 0, 255)
            hot = np.clip((v[..., :1] - v[..., 2:] + 20) / 110, 0, 1)
            w = 0.36 + 0.16 * (1 - hot)
            v = v * np.float32([1, 1.04, 0.9]) * (1 - w) + w * (g / 255 * 0.75 + 0.42) * (hot * np.float32([255, 222, 40]) + (1 - hot) * np.float32([0, 208, 160]))
            return np.dstack([np.clip(v, 0, 255), np.full(g.shape[:2], 255, np.float32)]).astype(np.uint8)
        return im

    def fn(t):
        j = max(i for i, m in enumerate(marks) if t >= m - 1e-6)
        s = t - marks[j]
        im = place(shot.at(t), W, H, W / 2, H / 2, 1.02 + 0.03 * t / d, edge=True)
        im = shake(look(im, j), 1 - clamp((s - 1 / fps) / 0.045))  # chỉ rung hai khung hình
        ln = (marks[j + 1] if j + 1 < len(marks) else d) - marks[j]
        im = shine(im, W, H, j + 1, s, ln, c["side"] + 5, fps, 0.55)
        say(im, j)
        return solid(im)
    return fn


# ---------- bands ----------
def bands(c, W, H, fps, d, font=None):
    """Lùi từ một khung đầy ra ba dải phim lặp hình, mỗi mốc đổi clip, mốc cuối tiến vào lại đầy khung rồi nhoè tâm."""
    marks = c["marks"]
    ends = [*marks[1:], d]
    shots = [Clip(p, W, H, fps, s, e - m + 0.3, fo) for (p, s, fo), m, e in zip(c["cells"], marks, ends)]
    gx, gy = round(W * 0.021), round(H * 0.043)
    near = 0.52 if W >= H else 0.72  # bề ngang một ô lúc lùi hết
    f = ImageFont.truetype(FONT, max(8, round(gy * 0.42)))
    strip = Image.new("RGBA", (W + gx, H + gy), "#0D0D0D")
    dr = ImageDraw.Draw(strip)
    for x, tx in ((0.07, "125 PX"), (0.42, "42"), (0.445, ">"), (0.86, "42 A"), (0.96, "»")): dr.text((W * x, H + gy * 0.5), tx, font=f, fill="#8F8A7E", anchor="lm")
    strip = np.array(strip)
    rc = round(0.009 * max(W, H))  # ô phim bo góc
    hold = np.zeros((H, W), np.uint8)
    cv2.rectangle(hold, (rc, 0), (W - rc, H), 255, -1)
    cv2.rectangle(hold, (0, rc), (W, H - rc), 255, -1)
    for x, y in ((rc, rc), (W - rc - 1, rc), (rc, H - rc - 1), (W - rc - 1, H - rc - 1)): cv2.circle(hold, (x, y), rc, 255, -1, cv2.LINE_AA)
    hold = hold[..., None].astype(np.float32) / 255
    small = cv2.resize(np.random.default_rng(9).random((7, 11)).astype(np.float32), (W // 4, H // 4), interpolation=cv2.INTER_CUBIC)
    noise = cv2.resize((small - small.min()) / (small.max() - small.min()), (W, H), interpolation=cv2.INTER_LINEAR)[..., None]

    def fn(t):
        i = max(k for k, m in enumerate(marks) if t >= m - 1e-6)
        s = t - marks[i]
        pic = shots[i].at(s)
        blend = min(0.17, 0.4 * (ends[i] - marks[i]))
        if i and s < blend:  # tan loang: chỗ nào nhiễu thấp thì sang hình mới trước
            m = np.clip((mix(-0.25, 1.25, (s + 0.4 / fps) / blend) - noise) / 0.25, 0, 1)
            old = shots[i - 1].at(ends[i - 1] - marks[i - 1] + s)
            pic = (old * (1 - m) + pic * m).astype(np.uint8)
        tile = strip.copy()
        tile[:H, :W] = (pic * hold + tile[:H, :W] * (1 - hold)).astype(np.uint8)
        into = c["full"]  # giây đã tiến vào đầy khung
        back = e_io(clamp((t - into + 0.22) / 0.3))  # tiến vào tới khi còn thấy viền đen mảnh, rồi trôi nốt qua viền
        p = e_out(clamp((t + 0.5 / fps) / 0.26)) * (1 - back)
        z = math.exp(mix(0, math.log(near), p)) * mix(1, mix(0.92, 1.05, e_out(clamp((t - into - 0.02) / max(0.12, 0.6 * (d - into))))), back) * (1 + 0.05 * (1 - clamp(t / 0.1)))
        if z < 0.62: tile_ = cv2.resize(tile, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)
        else: tile_ = tile
        r = tile.shape[1] / tile_.shape[1]
        im = np.zeros((H, W, 4), np.uint8)
        pw, ph = (W + gx) * z, (H + gy) * z
        drift = (0.055 * W - 0.045 * W * t) * p
        for row in range(-2, 3):
            top = H / 2 - H * z / 2 + row * ph
            y0, y1 = max(0, math.floor(top)), min(H, math.ceil(top + ph))
            if y1 <= y0: continue
            x = W / 2 - W * z / 2 + drift + (0 if row == 0 else (-0.1 - 0.05 * t) * W * p if row % 2 else 0) + (0.05 + 0.13 * t) * W * p * (row > 0)
            M = np.float32([[z * r, 0, x % pw - pw], [0, z * r, top - y0]])
            im[y0:y1] = cv2.warpAffine(tile_, M, (W, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        if p > 0.6: im = shine(solid(im), W, H, i + 1, s, ends[i] - marks[i], 3, fps, 0.5)
        return burst(solid(im), clamp((t - into - 0.08) / max(0.1, d - into - 0.1)) ** 1.3)
    return fn
