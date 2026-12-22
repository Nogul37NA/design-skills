"""Mở đầu vlog: 2-4 giây đầu có tên chuyến đi, rồi vào thẳng clip đang chạy. Ra MP4 hoặc dự án CapCut giữ clip gốc.

    python vlogkit.py list
    python vlogkit.py gate clip.mp4 --photos 1.jpg 2.jpg 3.jpg 4.jpg --text "ĐÀ LẠT" --sub "Tập 3" --out mo.mp4
    python vlogkit.py fill clip.mp4 --text "PHÚ|QUỐC" --sub "3 ngày 2 đêm" --sheet xem.jpg --draft
    python vlogkit.py fill clip.mp4 --count 2005-2026 --out nam.mp4                # số chạy rồi phóng xuyên vào cảnh
    python vlogkit.py torn clip.mp4 --text "SA PA" --music nhac.mp3 --capcut thu-muc --name "Tên"
    python vlogkit.py fog  clip.mp4 --text "Mưa" --out suong.mp4

Dấu | trong --text là xuống dòng.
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
from layerkit import (FONT, IMG, Clip, Layer, blank, clamp, common, damped, deliver, detect_beats, die, e_back, e_expo,  # noqa: E402
                      e_in, e_io, e_out, fade, from_pil, media_dur, mix, over, place, rgb, run, seg, show_from)


def nfc(s): return unicodedata.normalize("NFC", s or "")
def split(s): return [x.strip() for x in nfc(s).split("|") if x.strip()]


class Words:
    """Chữ dàn giữa khung, cỡ tự vừa bề ngang; giữ vị trí từng ký tự."""

    def __init__(self, a, W, H, lines, cy, maxw=0.86, big=0.3):
        self.W, self.H, self.lines = W, H, lines
        size = round(min(W, H) * big * (1.25 if len(lines) == 1 else 1))
        while size > 10:
            f = ImageFont.truetype(a.font, size)
            if max(f.getlength(s) for s in lines) <= W * maxw and size * 1.16 * len(lines) <= H * 0.6: break
            size = int(size * 0.97)
        self.f, self.size, self.cap = f, f.size, -f.getbbox("H", anchor="ls")[1]
        self.rows, self.glyphs = [], []
        for i, s in enumerate(lines):
            x = (W - f.getlength(s)) / 2
            b = H * cy + self.cap / 2 + (i - (len(lines) - 1) / 2) * size * 1.16
            self.rows.append((x, b))
            self.glyphs += [(c, x + f.getlength(s[:j]), b) for j, c in enumerate(s) if c != " "]
        self.top, self.bottom = self.rows[0][1] - self.cap, self.rows[-1][1]

    def mask(self, stroke=0):
        im = Image.new("L", (self.W, self.H), 0)
        for s, (x, b) in zip(self.lines, self.rows): ImageDraw.Draw(im).text((x, b), s, font=self.f, fill=255, anchor="ls", stroke_width=stroke)
        return np.array(im)

    def tile(self, c, color, stroke=0, fill=True):
        k = round(self.size * 2.2)
        im, hole = Image.new("L", (k, k), 0), Image.new("L", (k, k), 0)
        xy = (k / 2 - self.f.getlength(c) / 2, k / 2 + self.cap / 2)
        ImageDraw.Draw(im).text(xy, c, font=self.f, fill=255, anchor="ls", stroke_width=stroke)
        m = np.array(im)
        if not fill:
            ImageDraw.Draw(hole).text(xy, c, font=self.f, fill=255, anchor="ls")
            m = cv2.subtract(m, np.array(hole))
        return solid(m, color)


def solid(m, color):
    """Mặt nạ + màu thành lớp RGBA đã nhân alpha."""
    return np.dstack([cv2.convertScaleAbs(m, alpha=c / 255) for c in rgb(color)] + [m])


def sub_line(a, W, H, y, color):
    """Dòng phụ nhỏ, giãn chữ, hai vạch mảnh hai bên."""
    s = nfc(a.sub).strip()
    if not s: return None
    size = round(min(W, H) * 0.042)
    while True:
        f = ImageFont.truetype(a.font, size)
        tr = size * 0.12
        w = sum(f.getlength(c) + tr for c in s) - tr
        if w <= W * 0.74 or size < 10: break
        size -= 1
    im = Image.new("L", (W, H), 0)
    d, x = ImageDraw.Draw(im), (W - w) / 2
    for c in s: d.text((x, y), c, font=f, fill=255, anchor="lm"); x += f.getlength(c) + tr
    ln = min(W * 0.09, (W * 0.92 - w) / 2 - size * 0.7)
    if ln > size * 0.5:
        for x0 in ((W - w) / 2 - size * 0.7 - ln, (W + w) / 2 + size * 0.7): d.rectangle((x0, y - 1, x0 + ln, y + max(1, size * 0.05)), fill=255)
    return solid(np.array(im), color)


def title(a, W, H, ln):
    """Tên chuyến đi trên clip: chữ rỗng nhấp nhô vào, đầy lên thành chữ đặc, dòng phụ hiện sau. Lớp trong suốt dài ln giây."""
    lines = split(a.text)
    if not lines: return None
    w = Words(a, W, H, lines, a.cy)
    st = max(2, round(w.size * 0.022))
    hollow = [w.tile(c, a.color, st, False) for c, *_ in w.glyphs]
    full = [w.tile(c, a.color, st) for c, *_ in w.glyphs]  # trùm cả viền để không lộ đường nối
    sub = sub_line(a, W, H, w.bottom + w.size * 0.42, a.color)
    sh = cv2.GaussianBlur(w.mask(st), (0, 0), W * 0.022)

    def fn(t):
        out = blank(W, H)
        q = e_in(seg(t, ln - 0.4, ln))
        out[..., 3] = cv2.convertScaleAbs(sh, alpha=0.42 * e_out(seg(t, 0.1, 0.8)) * (1 - q))
        for i, (c, x, b) in enumerate(w.glyphs):
            u = t - i * 0.045
            if u <= 0: continue
            p = e_back(clamp(u / 0.5))
            y = b - w.cap / 2 + (1 - p) * w.size * 0.8 + math.sin(t * 4 - i * 0.7) * w.size * 0.035 * (1 - seg(t, 1.0, 1.6)) - q * w.size * 0.5
            cx = x + w.f.getlength(c) / 2
            k = clamp(u / 0.15) * (1 - q)
            f = seg(t, 0.7 + i * 0.04, 1.0 + i * 0.04)
            out = over(out, fade(place(hollow[i], W, H, cx, y), k))
            if f > 0: out = over(out, fade(place(full[i], W, H, cx, y), k * f))
        if sub is not None: out = over(out, fade(sub, e_out(seg(t, 0.9, 1.3)) * (1 - q)))
        return out
    return fn


def neon(a, W, H, text, cy, size, color="#FFE45C", tilt=-9):
    """Chữ viền neon nghiêng, từng chữ nhấp nhô như sóng. Trả hàm vẽ (t, độ mờ, tỉ lệ)."""
    f = ImageFont.truetype(a.font, round(size))
    while f.getlength(text) * 1.12 > W * 0.8 and f.size > 12: f = ImageFont.truetype(a.font, round(f.size * 0.95))
    st, k = max(2, round(f.size * 0.045)), round(f.size * 2.4)
    tiles, x = [], 0.0
    for c in text:
        w = f.getlength(c) * 1.1
        if c != " ":
            big, hole = Image.new("L", (k, k), 0), Image.new("L", (k, k), 0)
            for im, q in ((big, st), (hole, 0)): ImageDraw.Draw(im).text((k / 2 - f.getlength(c) / 2, k / 2 + f.size * 0.36), c, font=f, fill=255, anchor="ls", stroke_width=q)
            m = cv2.subtract(np.array(big), np.array(hole))
            g = cv2.convertScaleAbs(cv2.GaussianBlur(m, (0, 0), st * 2.2), alpha=0.8)
            tiles.append((over(solid(g, color), solid(m, color)), x + w / 2))
        x += w
    mid, th = x / 2, math.radians(tilt)

    def fn(t, op=1.0, z=1.0):
        out = blank(W, H)
        for i, (im, cx) in enumerate(tiles):
            u = clamp((t - i * 0.05) / 0.25)
            if u <= 0: continue
            d = (cx - mid) * z
            y = math.sin(t * 5 - i * 0.8) * f.size * 0.1 * z
            out = over(out, fade(place(im, W, H, W / 2 + d * math.cos(th), H * cy + d * math.sin(th) + y, z * (0.5 + 0.5 * e_back(u)), tilt + 5 * math.sin(t * 5 - i * 0.8)), u * op))
        return out
    return fn


def poster(a, W, H):
    """Tấm bìa: tường xám dán chồng giấy đỏ, tên chuyến đi chữ đen thật lớn."""
    r = np.random.default_rng(a.seed)
    wall = 122 + cv2.GaussianBlur(r.normal(0, 60, (H, W)).astype(np.float32), (0, 0), 1.1)
    for k, amp in ((9, 9), (40, 5)): wall += cv2.resize(r.normal(0, amp, (k, k)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    wall *= 1.08 - 0.72 * ((x / W - 0.5) ** 2 + (y / H - 0.5) ** 2)
    im = Image.fromarray(np.dstack([np.clip(wall, 0, 255).astype(np.uint8)] * 3))
    lines = split(a.text) or ["VLOG"]
    w = Words(a, W, H, lines, 0.5, maxw=0.72, big=0.34)
    red, ink, u = np.array(rgb(a.accent)), "#17090B", min(W, H)
    small = split(a.sub) or ["nhật ký", "chuyến đi", "vlog"]
    bw = max(w.f.getlength(t) for t in lines)

    def card(cx, cy, cw, ch, text=""):
        box = [cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2]
        sd = Image.new("L", (W, H), 0)
        ImageDraw.Draw(sd).rectangle([q + u * 0.008 for q in box], fill=150)
        im.paste((20, 18, 20), (0, 0, W, H), Image.fromarray(cv2.GaussianBlur(np.array(sd), (0, 0), u * 0.006)))
        d = ImageDraw.Draw(im)
        d.rectangle(box, fill=tuple(int(v) for v in np.clip(red * r.uniform(0.9, 1.04), 0, 255)))
        if text:
            z = ch * 0.5
            while z > 8 and ImageFont.truetype(a.font, round(z)).getlength(text) > cw * 0.84: z *= 0.92
            d.text((cx, cy), text, font=ImageFont.truetype(a.font, round(z)), fill=ink, anchor="mm")
    top, bot, h, n = w.top - w.size * 0.34, w.bottom + w.size * 0.3, u * 0.085, 0
    for lv, m in ((2.6, 1), (1.55, 2), (0.5, 3)):  # giấy nhỏ dán so le trên và dưới
        for side in (-1, 1):
            cy = top - h * lv * 0.95 if side < 0 else bot + h * lv * 0.95
            span = bw * (1.3 - lv * 0.32)
            for i in range(m):
                cw = span / m * r.uniform(0.86, 1.05)
                card(W / 2 + (i - (m - 1) / 2) * span / m + r.uniform(-0.06, 0.06) * bw, cy + r.uniform(-0.12, 0.12) * h, cw, h * r.uniform(0.86, 1.15), small[n % len(small)] if r.random() < 0.8 else "")
                n += 1
    for (_, b), t in zip(w.rows, lines): card(W / 2, b - w.cap / 2, w.f.getlength(t) + w.size * 0.55, w.size * 1.22)
    d = ImageDraw.Draw(im)
    for (x0, b), t in zip(w.rows, lines): d.text((x0, b), t, font=w.f, fill=ink, anchor="ls")
    return np.dstack([np.array(im), np.full((H, W), 255, np.uint8)])


# ---------------------------------------------------------------- các kiểu
def gate(a, sh, clip):
    """Tấm bìa tách ngang mở dần, ảnh chuyến đi đổi liên tục trong khe, rồi cụm ảnh xoay 3D và một thẻ phóng ra thành clip."""
    W, H = sh.W, sh.H
    if not a.photos: die("gate cần --photos (ít nhất 1 ảnh, đẹp nhất là 6-12)")
    for p in [*a.photos, *([a.cover] if a.cover else [])]:
        if not Path(p).is_file(): die(f"không thấy ảnh {p}")
        if Path(p).suffix.lower() not in IMG: die(f"{Path(p).name}: --photos, --cover chỉ nhận ảnh")
    ims = [Clip(p, W, H, sh.fps, focus=a.focus).im for p in a.photos]
    cov = Clip(a.cover, W, H, sh.fps, focus=a.focus).im if a.cover else poster(a, W, H)
    wait, step = 0.3, max(3, round((a.step or 0.17) * sh.fps)) / sh.fps
    m = max(2, round((wait + 2.0) / step))
    for i in range(m):  # ảnh đổi ngay trong khe đang mở; tấm cuối nằm thêm một nhịp
        k = i % len(ims)
        sh.scenes.append(Layer(f"anh-{i + 1}", sh.snap(i * step), sh.snap(step + (0.3 if i == m - 1 and not a.short else 0)), lambda t, im=ims[k]: im, src=a.photos[k] if a.capcut else None))
    t0 = sh.scenes[-1].start + sh.scenes[-1].dur
    open_ = sh.snap(m * step)
    th = math.radians(a.angle)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32) + 0.5
    d = (y - H / 2) * math.cos(th) - (x - W / 2) * math.sin(th)
    # chỉ trượt dọc (khe nằm) hoặc chỉ trượt ngang (khe đứng) để hai mép khung không hở
    c, sn = math.cos(th), math.sin(th)
    nx, ny = (0.0, 1.0) if abs(c) >= abs(sn) else (1.0 if -sn > 0 else -1.0, 0.0)
    far = (H / 2 + W / 2 * abs(sn / c) if ny else W / 2 + H / 2 * abs(c / sn)) + W * 0.03
    halves = []
    for side in (-1, 1):
        q = (np.clip(d * side + 0.5, 0, 1) * 255).astype(np.uint8)
        s = blank(W, H)
        s[..., 3] = cv2.convertScaleAbs(cv2.GaussianBlur(cv2.copyMakeBorder(q, 60, 60, 60, 60, cv2.BORDER_REPLICATE), (0, 0), W * 0.008)[60:-60, 60:-60], alpha=0.6)
        halves.append((side, cv2.multiply(cov, cv2.merge([q] * 4), scale=1 / 255), s))

    def door(t):
        u = clamp((t - wait) / (open_ - wait))
        p = 0.75 * u ** 1.7 + 0.25 * u * u
        if p <= 0: return cov
        out = blank(W, H)
        for side, im, s in halves:
            M = np.float32([[1, 0, nx * side * far * p], [0, 1, ny * side * far * p]])
            out = over(out, over(cv2.warpAffine(s, M, (W, H)), cv2.warpAffine(im, M, (W, H))))
        return out
    layers = [("bia", 0.0, open_, door)]
    print(f"  tích tắc mỗi {step:.2f}s từ {wait:.2f}s, mở hết ở {open_:.2f}s")
    if a.short: return t0, layers, t0 + 0.2
    # cụm ảnh xoay: ba tầng thẻ quanh trụ đứng, nhìn từ phía trước
    spin, dive = 1.95, 0.5
    cw, ch, R = W * 0.23, H * 0.23, min(W * 0.3, H * 0.36)
    first = clip.at(0)
    tw, tz = max(8, round(cw * 1.3)), max(8, round(ch * 1.3))
    bd = max(2, round(min(tw, tz) * 0.022))

    def card(im):
        q = cv2.resize(im, (tw, tz), interpolation=cv2.INTER_AREA)
        ms = []
        for e in (0, bd * 2):
            v = Image.new("L", (tw * 2, tz * 2), 0)
            ImageDraw.Draw(v).rounded_rectangle([e, e, tw * 2 - 1 - e, tz * 2 - 1 - e], min(tw, tz) * 0.14, fill=255)
            ms.append(np.array(v.resize((tw, tz), Image.LANCZOS)))
        return over(solid(ms[0], "#DCE9F2"), cv2.multiply(q, cv2.merge([ms[1]] * 4), scale=1 / 255))
    pics = [card(first)] + [card(im) for im in ims]
    cards = [(row, 2 * math.pi * j / 4 + (-0.7, 0.0, 0.55)[row + 1], 0 if (row, j) == (0, 0) else 1 + ((row + 1) * 4 + j) % len(ims)) for row in (-1, 0, 1) for j in range(4)]
    name = " ".join(split(a.text))
    sign = neon(a, W, H, name, 0.5, min(W, H) * 0.16) if name else None
    cam = R * 4.2

    def quad(cx, cy, cz, ang, z, im):
        """Thẻ phẳng xoay quanh trục đứng, chiếu phối cảnh lên khung."""
        pts = []
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            X, Y, Z = cx + sx * cw / 2 * z * math.cos(ang), cy + sy * ch / 2 * z, cz - sx * cw / 2 * z * math.sin(ang)
            k = cam / max(cam * 0.2, cam - Z)
            pts.append((W / 2 + X * k, H / 2 + Y * k))
        if abs(pts[1][0] - pts[0][0]) < 1.5: return None
        h, w = im.shape[:2]
        return cv2.warpPerspective(im, cv2.getPerspectiveTransform(np.float32([(0, 0), (w, 0), (w, h), (0, h)]), np.float32(pts)), (W, H))

    def ring(t):
        out = blank(W, H, "#000000")
        z = e_back(clamp(t / 0.35)) * 0.9 + 0.1
        turn = -3 * math.pi * (1 - e_out(clamp(t / (spin - 0.35))))  # một vòng rưỡi, chậm dần, dừng khi thẻ clip quay mặt ra
        go = t - spin
        for row, th0, k in sorted(cards, key=lambda q: math.cos(q[1] + turn)):
            if k == 0 and go > 0: continue
            g = th0 + turn
            q = quad(R * z * math.sin(g), row * ch * 1.06 * z, R * z * math.cos(g), g, z, pics[k])
            if q is None: continue
            if math.cos(g) < 0: q = np.dstack([cv2.convertScaleAbs(q[..., :3], alpha=0.72), q[..., 3]])  # thẻ phía sau tối hơn
            out = over(out, q)
        if sign is not None and t < spin - 0.1: out = over(out, sign(t - 0.12, 1 - seg(t, spin - 0.4, spin - 0.15), z))
        if go > 0:  # thẻ clip lật một cú rồi phóng kín khung
            p = clamp(go / dive)
            ang = 1.45 * e_in(clamp(p / 0.45)) if p < 0.45 else -1.1 * (1 - e_out((p - 0.45) / 0.55))
            cz = R * (1 - p)
            size = mix(cam / (cam - R), W / cw, e_io(p)) * (cam - cz) / cam
            q = quad(0, 0, cz, ang, size, first)
            if q is not None:
                b = math.sin(math.pi * p) * H * 0.05
                if b > 2: q = cv2.blur(q, (1, max(1, round(b))))
                out = over(out, q)
        return out
    ln = sh.snap(spin + dive)
    layers.append(("vong-anh", t0, ln, ring))
    print(f"  cụm ảnh xoay từ {t0:.2f}s; whoosh phóng ra ở {t0 + spin:.2f}s, vào clip ở {t0 + ln:.2f}s")
    flat = blank(W, H, "#000000")
    sh.scenes.append(Layer("nen", t0, ln, lambda t: flat, still=True))
    return sh.snap(t0 + ln), layers, None


def jet(size):
    """Máy bay sticker viền trắng, quay mũi sang phải."""
    k, q = round(size * 1.9), 3
    u = k * q / 100
    big, col = Image.new("L", (k * q, k * q), 0), Image.new("RGBA", (k * q, k * q), (0, 0, 0, 0))
    d, dm = ImageDraw.Draw(col), ImageDraw.Draw(big)
    parts = [([(30, 47), (20, 33), (27, 33), (42, 46)], "#7A4FC0"), ([(16, 52), (8, 36), (15, 36), (28, 49)], "#7A4FC0"), ([(12, 52), (24, 47), (74, 45), (86, 49), (88, 52), (84, 56), (72, 58), (26, 57)], "#E4ECFF"),
             ([(12, 53), (88, 53), (84, 56), (72, 58), (26, 57)], "#7A4FC0"), ([(46, 54), (30, 76), (39, 76), (62, 54)], "#5B9BEF"), ([(76, 46), (83, 48), (84, 50), (76, 50)], "#47C6F2")]
    for pts, c in parts:
        pts = [(x * u, y * u) for x, y in pts]
        d.polygon(pts, fill=c)
        dm.polygon(pts, fill=255)
        dm.line(pts + pts[:1], fill=255, width=round(5 * u), joint="curve")
    for i in range(5): d.ellipse([(36 + i * 7) * u, 48.5 * u, (39 + i * 7) * u, 51.5 * u], fill="#47C6F2")
    rim = Image.new("RGBA", big.size, (255, 255, 255, 255))
    rim.putalpha(big)
    rim.alpha_composite(col)
    return from_pil(rim.resize((k, k), Image.LANCZOS))


def foil(size):
    """Một chiếc lá xanh."""
    k = max(8, round(size * 2))
    im = Image.new("RGBA", (k * 4, k * 4), (0, 0, 0, 0))
    wing = [(k * (0.4 + 0.16 * i), k * 0.68 * math.sin(math.pi * i / 20)) for i in range(21)]
    d = ImageDraw.Draw(im)
    d.polygon([(x, k * 2 - y) for x, y in wing] + [(x, k * 2 + y) for x, y in wing[::-1]], fill="#6FBF2A")
    d.line([(k * 0.4, k * 2), (k * 3.6, k * 2)], fill="#B9E26A", width=max(1, k // 6))
    return from_pil(im.resize((k, k), Image.LANCZOS))


def fill(a, sh, clip):
    """Nền đen, clip chạy trong lòng chữ to: chữ hiện từng cái (hoặc số năm chạy) rồi phóng xuyên qua chữ vào cảnh."""
    W, H = sh.W, sh.H
    fps = sh.fps
    if a.count:
        try: n0, n1 = (int(v) for v in a.count.replace("–", "-").split("-"))
        except ValueError: die("--count dạng 2005-2026")
        if n0 == n1: die("--count cần hai số khác nhau")
        nums = list(range(n0, n1 + (1 if n1 > n0 else -1), 1 if n1 > n0 else -1))
        st = max(2, round((a.step or 5 / 30) * fps))
        while len(nums) * st / fps > 4 and st > 2: st -= 1
        if len(nums) * st / fps > 4:  # nhiều số quá: nhảy cóc nhưng luôn tới số cuối
            k = math.ceil(len(nums) * st / fps / 4)
            nums = nums[::-1][::k][::-1]
        faces = [Words(a, W, H, [str(v)], a.cy, big=0.42).mask() for v in nums]
        last = Words(a, W, H, [str(nums[-1])], a.cy, big=0.42)
        t_in = len(nums) * st / fps
        what = f"tích tắc mỗi {st / fps:.2f}s tới {t_in:.2f}s"
    else:
        lines = split(a.text)
        if not lines: die("fill cần --text hoặc --count")
        last = Words(a, W, H, lines, a.cy, big=0.42)
        step = a.step or 0.24
        tiles = [last.tile(c, "#FFFFFF") for c, *_ in last.glyphs]
        rz = np.random.default_rng(a.seed)
        wild = [(rz.uniform(-4, 4), rz.uniform(-0.035, 0.035)) for _ in tiles]  # chữ xô lệch nhẹ như cắt tay
        t_in = len(tiles) * step + 0.25
        what = f"mỗi chữ một tiếng pop, cách nhau {step:.2f}s"
    if last.size < min(W, H) * 0.13: print("  cảnh báo: chữ nhỏ nên thấy ít cảnh bên trong, tách dòng bằng | hoặc rút ngắn")
    q = 3  # đo khoảng cách tới mép chữ trên bản lớn gấp 3 để phóng to không răng cưa
    big = Image.new("L", (W * q, H * q), 0)
    fq = ImageFont.truetype(a.font, last.size * q)
    for s, (x, b) in zip(last.lines, last.rows): ImageDraw.Draw(big).text((x * q, b * q), s, font=fq, fill=255, anchor="ls")
    m = np.array(big)
    sdq = cv2.distanceTransform((m > 127).astype(np.uint8), cv2.DIST_L2, 5) - cv2.distanceTransform((m <= 127).astype(np.uint8), cv2.DIST_L2, 5)
    sdq = cv2.GaussianBlur(sdq, (0, 0), 1.6) / q
    sdf = sdq[q // 2::q, q // 2::q]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    score = sdf - np.hypot(xx - W / 2, yy - H * a.cy) * 0.02  # điểm phóng tới: chỗ nét dày nhất, ưu tiên gần giữa
    py, px = np.unravel_index(score.argmax(), score.shape)
    r = max(2.0, float(sdf[py, px]))
    z1 = math.hypot(W, H) / r * 1.1
    wait, dive = a.wait, 0.6
    t2 = sh.snap(t_in + wait)
    ln = sh.snap(t2 + dive)
    bg = blank(W, H, a.bg)
    extra = not (a.count or a.plain)
    plane, leaf, ln2 = jet(last.size * 0.85) if extra else None, foil(last.size * 0.12), sh.snap(2.2)
    rl = np.random.default_rng(a.seed + 1)
    leaves = [(rl.uniform(0, 1), rl.uniform(0, 1), rl.uniform(0.5, 1.3), rl.uniform(0, 6)) for _ in range(14 if extra else 0)]
    name = " ".join(split(a.sub))
    sign = neon(a, W, H, name, a.cy, min(W, H) * 0.17, tilt=-4) if name else None

    def fn(t):
        if t < t2:
            if a.count: hole = faces[min(len(faces) - 1, int(t * fps + 0.01) // st)]
            else:
                hole = np.zeros((H, W), np.uint8)
                for i, (c, x, b) in enumerate(last.glyphs):
                    u = t - i * step
                    if u <= 0: continue
                    k, (rot, dy) = 1 - seg(t, t2 - 0.22, t2 - 0.04), wild[i]  # đứng thẳng lại trước khi phóng
                    g = place(tiles[i], W, H, x + last.f.getlength(c) / 2, b - last.cap / 2 + dy * last.size * k, mix(0.8, 1, e_back(clamp(u / 0.2))), rot * k)[..., 3]
                    hole = np.maximum(hole, cv2.convertScaleAbs(g, alpha=clamp(u / 0.1)))
            if a.count and t > t_in - 0.02:  # số cuối lớn dần trước khi phóng
                k = 1 + 0.12 * e_io(seg(t, t_in, t2))
                hole = cv2.warpAffine(hole, np.float32([[k, 0, px * (1 - k)], [0, k, py * (1 - k)]]), (W, H))
        else:
            p = (t - t2) / dive
            z0 = 1.12 if a.count else 1.0
            z = z0 * math.exp(math.log(z1 / z0) * e_io(clamp(p)) ** 1.15)
            k = e_io(clamp(p * 1.4))  # điểm phóng trôi về giữa màn hình
            cx, cy = mix(px, W / 2, k), mix(py, H / 2, k)
            M = np.float32([[z / q, 0, cx - px * z], [0, z / q, cy - py * z]])
            d = cv2.warpAffine(sdq, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=-1e4)
            hole = (np.clip(d * z + 0.5, 0, 1) * 255).astype(np.uint8)
        out = cv2.multiply(bg, cv2.merge([255 - hole] * 4), scale=1 / 255)
        if plane is not None and t < t2 + 0.1:  # máy bay kéo chữ ra, rồi bay khuất mép phải
            i = clamp(t / step, 0, len(last.glyphs) - 1)
            at = [x + last.f.getlength(c) * 0.75 for c, x, _ in last.glyphs]
            fx = mix(at[int(i)], at[min(int(i) + 1, len(at) - 1)], i - int(i)) + e_in(seg(t, t_in - 0.3, t2 + 0.05)) * W * 1.1
            out = over(out, place(plane, W, H, fx, last.top - last.size * 0.42 + math.sin(t * 5) * last.size * 0.03, 1, -7 + 3 * math.sin(t * 4)))
        return out

    def after(t):  # dòng phụ viền neon viết trên cảnh, lá bay theo gió
        out = blank(W, H)
        for lx, ly, lz, ph in leaves:
            q = (lx + t * 0.42 * lz) % 1.3 - 0.15
            out = over(out, place(leaf, W, H, q * W, (ly * 0.7 + 0.1 * math.sin(t * 2 + ph) + t * 0.06) * H, lz, 40 * math.sin(t * 3 + ph) + ph * 60))
        if sign is not None: out = over(out, sign(t))
        return fade(out, seg(t, 0, 0.2) * (1 - seg(t, ln2 - 0.35, ln2)))
    layers = [("chu-lo-canh", 0.0, ln, fn)]
    if sign is not None or extra: layers.append(("dong-phu", sh.snap(ln - 0.15), ln2, after))
    print(f"  {what}; whoosh lúc phóng xuyên {t2:.2f}s, chạm cảnh ở {ln:.2f}s")
    return 0.0, layers, None


def subject(a, sh, clip):
    """Mặt nạ vật chính ở khung đầu: --box thì khoanh trong khung đó, không thì tìm người hoặc vật nổi nhất. None nếu không có."""
    W, H = sh.W, sh.H
    im = clip.at(0)
    if a.box:
        try: x0, y0, x1, y1 = (float(v) for v in a.box.split(","))
        except ValueError: die('--box dạng "x0,y0,x1,y1", số từ 0 đến 1')
        if not (0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1): die('--box dạng "x0,y0,x1,y1", số từ 0 đến 1, góc trái trên trước')
        k = 480 / max(W, H)
        sm = cv2.resize(im[..., :3], (round(W * k), round(H * k)), interpolation=cv2.INTER_AREA)
        h, w = sm.shape[:2]
        m = np.full((h, w), cv2.GC_BGD, np.uint8)
        m[int(y0 * h):math.ceil(y1 * h), int(x0 * w):math.ceil(x1 * w)] = cv2.GC_PR_FGD
        if (m == cv2.GC_PR_FGD).all(): m[:2] = cv2.GC_BGD
        cv2.setRNGSeed(1)
        cv2.grabCut(cv2.cvtColor(sm, cv2.COLOR_RGB2BGR), m, None, np.zeros((1, 65)), np.zeros((1, 65)), 5, cv2.GC_INIT_WITH_MASK)
        m = np.isin(m, (cv2.GC_FGD, cv2.GC_PR_FGD)).astype(np.uint8)
        if m.mean() < 0.004: die("--box không tách được vật, nới khung rộng hơn hoặc chọn vật khác màu nền")
    else:
        f = KIT.parents[1] / "subject-text-video" / "scripts"
        if not (f / "subjectkit.py").is_file(): return None
        sys.path.insert(0, str(f))
        from subjectkit import Matte
        ns = argparse.Namespace(**{**vars(a), "clip": str(a.clip), "model": "u2net", "key": None, "key_range": None})
        try: q = np.asarray(Matte(ns, clip, W, H, 1 / sh.fps).at(0), np.float32)
        except SystemExit: return None  # chưa cài mô hình tách nền: chỉ chia hai mảnh
        m = (q > (0.5 if q.max() <= 1.01 else 127)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    if n < 2: return None
    m = (lab == 1 + int(st[1:, 4].argmax())).astype(np.uint8)
    e = max(3, round(max(m.shape) * 0.012)) | 1
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((e, e), np.uint8))
    m = (cv2.GaussianBlur(cv2.resize(m * 255, (W, H), interpolation=cv2.INTER_CUBIC), (0, 0), max(1, W * 0.002)) > 127).astype(np.uint8)
    return m if 0.004 < m.mean() < 0.7 else None


def skyline(im, sub):
    """Đường cắt ngang bám theo chỗ đổi màu mạnh nhất ở khoảng giữa khung (chân trời, mép bờ, mép bàn)."""
    H, W = im.shape[:2]
    w, h = 200, round(200 * H / W)
    g = cv2.GaussianBlur(cv2.cvtColor(cv2.resize(im[..., :3], (w, h), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2LAB).astype(np.float32), (0, 0), 1.6)
    e = np.abs(cv2.Sobel(g, cv2.CV_32F, 0, 1)).sum(2)
    if sub is not None: e[cv2.dilate(cv2.resize(sub, (w, h)), np.ones((5, 5), np.uint8)) > 0] = np.median(e)
    e = e / (e.max() + 1e-6) - 5 * np.clip(np.abs(np.arange(h) / h - 0.56) - 0.14, 0, 1)[:, None]
    cost, back = e[:, 0], []
    for x in range(1, w):  # đường đi tốt nhất từ trái qua phải, mỗi cột lệch tối đa một hàng
        pad = np.pad(cost, 1, constant_values=-99)
        near = np.stack([pad[:-2] - 0.05, pad[1:-1], pad[2:] - 0.05])
        back.append(near.argmax(0) - 1)
        cost = near.max(0) + e[:, x]
    row = [int(cost.argmax())]
    for k in back[::-1]: row.append(int(np.clip(row[-1] + k[row[-1]], 0, h - 1)))
    return cv2.resize(cv2.GaussianBlur(np.float32(row[::-1])[None], (0, 0), 1.5), (W, 1), interpolation=cv2.INTER_CUBIC)[0] * H / h


def torn(a, sh, clip):
    """Khung đầu của clip xé thành trời, tiền cảnh, vật chính có mép giấy trắng; mỗi mảnh vào một phách trên nền đen rồi cảnh chạy tiếp."""
    W, H = sh.W, sh.H
    rng = np.random.default_rng(a.seed)
    im = clip.at(0)
    y = np.arange(H, dtype=np.float32)[:, None] + 0.5
    if a.parts:  # chia dải ngang, không tách vật
        n = a.parts
        lines = [np.full(W, -1e4)] + [H * (i / n + rng.uniform(-0.04, 0.04) / n) + (np.arange(W) - W / 2) * rng.uniform(-0.09, 0.09) for i in range(1, n)] + [np.full(W, 1e4)]
        masks = [((y >= lines[i]) & (y < lines[i + 1])).astype(np.uint8) for i in range(n)]
        ways = [(-1 if i % 2 else 1, 0) for i in range(n)]
    else:
        sub = subject(a, sh, clip)
        up = (y < skyline(im, sub)).astype(np.uint8)
        masks, ways = [up, 1 - up], [(0, -1), (0, 1)]
        if sub is not None:
            masks = [m * (1 - sub) for m in masks] + [sub]
            ways.append((-1 if np.nonzero(sub.any(0))[0].mean() < W / 2 else 1, 0))
        else: print("  không tìm thấy vật chính rõ: chỉ tách hai mảnh trên dưới. Ghi --box quanh vật để có mảnh thứ ba")
    n = len(masks)
    if a.music:
        bpm, b, _, _ = detect_beats(a.music, a.music_in)
        beat = 60 / (a.bpm or bpm)
        while beat < 0.3: beat *= 2
        first = b[0] if b[0] > 0.12 else b[0] + beat
        hits = [first + beat * i for i in range(n)]
        print(f"  nhạc {a.bpm or bpm:.1f} BPM")
    else:
        beat = a.step or 0.6
        hits = [0.4 + beat * i for i in range(n)]
    t0 = sh.snap(hits[-1] + beat * 0.6)
    # mép giấy: viền trắng dày mỏng thất thường ôm ngoài từng mảnh
    rough = sum(cv2.resize(rng.normal(0, amp, (max(2, k * H // W), k)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) for k, amp in ((14, 0.4), (60, 0.35), (W // 5, 0.22)))
    wide = max(3.0, min(W, H) * 0.011) * np.clip(1 + rough, 0.15, 2.4)
    grain = np.clip(242 + rng.normal(0, 9, (H, W)), 200, 255).astype(np.float32)
    sheets = []
    for m in masks:
        al = np.clip(wide - cv2.distanceTransform(1 - m, cv2.DIST_L2, 5) + 0.5, m, 1)[..., None]
        inside = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 0.8)[..., None]
        col = im[..., :3] * inside + grain[..., None] * (1 - inside)
        sheets.append(np.concatenate([col * al, al * 255], 2).astype(np.uint8))
    fly = min(0.34, beat * 0.7)

    def fn(t):
        out = blank(W, H)
        for s, h, (wx, wy) in zip(sheets, hits, ways):
            u = (t - h + fly) / fly
            if u <= 0: continue
            far = 1 - e_out(clamp(u))
            hit = damped(t - h, 5, 12) if t >= h else 0
            M = np.float32([[1, 0, wx * W * (far - hit * 0.006)], [0, 1, wy * H * (far * 0.75 - hit * 0.008)]])
            out = over(out, cv2.warpAffine(s, M, (W, H), borderMode=cv2.BORDER_REPLICATE if u >= 1 else cv2.BORDER_CONSTANT))
        return fade(out, 1 - e_io(seg(t, t0, t0 + 0.15)))
    flat = blank(W, H, a.bg)
    sh.scenes.append(Layer("nen", 0, t0, lambda t: flat, still=True))
    print("  tiếng xé giấy, thịch ở: " + ", ".join(f"{h:.2f}s" for h in hits) + f"; cảnh chạy từ {t0:.2f}s")
    return t0, [("giay-xe", 0.0, sh.snap(t0 + 0.15), fn)], t0 + 0.4


def fog(a, sh, clip):
    """Kính ướt mưa mờ đục, tên hiện trong trên kính; tay lau quét chữ thành khoảng trống loang dần rồi quét kín, cảnh rõ ra."""
    W, H = sh.W, sh.H
    lines = split(a.text)
    if not lines: die("fog cần --text")
    w = Words(a, W, H, lines, a.cy, maxw=0.66, big=0.26)
    rng = np.random.default_rng(a.seed)
    s = 2
    hw, hh = W // s, H // s
    m = cv2.resize(w.mask(), (hw, hh), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    t1 = sh.snap(0.35 + a.wait)
    slow, fast = 2.3, 0.45  # lau quanh chữ rồi quét kín khung
    x0, x1 = min(q[0] for q in w.rows) / s, max(q[0] + w.f.getlength(t) for q, t in zip(w.rows, lines)) / s
    top, bot = (w.top - w.size * 0.3) / s, (w.bottom + w.size * 0.3) / s
    yy, xx = np.mgrid[0:hh, 0:hw].astype(np.float32)

    def swipe(xa, xb, ya, yb, rad):
        """Giờ (0-1) mỗi điểm được lau tới: các nét quét lên xuống chồng nhau, đầu nét tròn nên mép lượn sóng."""
        k = max(3, math.ceil((xb - xa) / (rad * 0.62)))
        when = np.full((hh, hw), 9, np.float32)
        lean = (yb - ya) * 0.22
        for i in range(k):
            cx = mix(xa, xb, i / (k - 1))
            e0, e1 = ya + rng.uniform(-0.55, 0.55) * rad, yb + rng.uniform(-0.55, 0.55) * rad
            along = np.clip((yy - e0) / max(1, e1 - e0), 0, 1)
            d = np.hypot(xx - (cx + lean * (0.5 - along)), yy - (e0 + along * (e1 - e0)))
            when = np.where(d < rad, np.minimum(when, (i + (along if i % 2 == 0 else 1 - along)) / k), when)
        return when
    pad = (bot - top) * 0.12
    a1 = swipe(x0 - pad, x1 + pad, top, bot, max((bot - top) * 0.2, 6))
    big = min(hw, hh) * 0.2
    a2 = np.minimum(swipe(-big * 0.3, hw + big * 0.3, -big * 0.2, hh + big * 0.2, big), 1.0)
    rain = np.zeros((hh, hw), np.float32)  # giọt mưa đọng và vệt chảy dọc
    u = min(hw, hh) / 540
    for _ in range(round(620 * hw * hh / (u * u) / (960 * 540))):
        z = rng.gamma(1.5, 1.1) * u + 0.7
        cv2.ellipse(rain, (int(rng.integers(hw)), int(rng.integers(hh))), (max(1, int(z * 0.8)), max(1, int(z * 1.3))), 0, 0, 360, float(rng.uniform(0.25, 0.8)), -1, cv2.LINE_AA)
    for _ in range(round(70 * hw / (u * 960)) + 12):
        x, y0, tail = rng.uniform(0, hw), rng.uniform(-0.1, 0.9) * hh, rng.uniform(0.06, 0.4) * hh
        pts = np.int32([(x + math.sin(k * 0.9 + x) * 1.6 * u, y0 + tail * k / 9) for k in range(10)])
        cv2.polylines(rain, [pts], False, float(rng.uniform(0.2, 0.55)), max(1, round(rng.uniform(0.7, 2) * u)), cv2.LINE_AA)
        cv2.circle(rain, tuple(int(v) for v in pts[-1]), max(1, round(2 * u)), 0.9, -1, cv2.LINE_AA)
    rain = cv2.GaussianBlur(rain, (0, 0), 0.6)
    lit = rain - np.roll(rain, (-max(1, round(1.5 * u)), -1), (0, 1)) * 0.75  # mỗi giọt một mép sáng, một mép tối
    ln = sh.snap(t1 + slow + fast)
    sub = sub_line(a, W, H, min(H * 0.94, w.bottom + w.size * 0.75), "#FFFFFF")

    def fn(t):
        d8 = cv2.resize(clip.at(t)[..., :3], (max(8, W // 12), max(8, H // 12)), interpolation=cv2.INTER_AREA)
        base = cv2.resize(cv2.GaussianBlur(d8, (0, 0), min(W, H) / 12 * 0.055), (hw, hh), interpolation=cv2.INTER_CUBIC).astype(np.float32)
        col = np.clip(base * 0.72 + np.float32([206, 214, 222]) * 0.28 + np.roll(lit, int(t * 9 * u), 0)[..., None] * 62, 0, 255)
        clear = m * e_out(seg(t, 0.15, 0.45))
        if t > t1: clear = np.maximum(clear, np.clip((clamp((t - t1) / slow) * 1.02 - a1) * 60, 0, 1))
        if t > t1 + slow: clear = np.maximum(clear, np.clip((clamp((t - t1 - slow) / fast) * 1.05 - a2) * 40, 0, 1))
        al = 1 - np.clip(cv2.GaussianBlur(np.float32(clear), (0, 0), 0.9), 0, 1)
        if t >= ln - 1.01 / sh.fps: al = al * 0
        out = cv2.resize(np.concatenate([col * al[..., None], al[..., None] * 255], 2).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR)
        if sub is not None: out = over(out, fade(sub, 0.92 * e_out(seg(t, 0.3, 0.7)) * (1 - seg(t, t1, t1 + 0.3))))
        return out
    print(f"  mưa nền từ đầu; tiếng lau kính {t1:.2f}-{t1 + slow:.2f}s, quét mạnh tới {ln:.2f}s")
    sh.notes.append("chỉnh màu clip thì chạy lại lệnh: lớp kính ướt chứa sẵn cảnh mờ của clip gốc")
    return 0.0, [("kinh-uot", 0.0, ln, fn)], None


MODES = {"gate": gate, "fill": fill, "torn": torn, "fog": fog}


def has_audio(p):
    return bool(run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", p]).strip())


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("mode", choices=[*MODES, "list"])
    p.add_argument("clip", nargs="?", help="clip chính (hoặc ảnh) hiện ra sau phần mở đầu")
    common(p)
    p.add_argument("--text", default="", help="tên chuyến đi; dấu | để xuống dòng")
    p.add_argument("--sub", default="", help="dòng phụ nhỏ: tập, ngày, số ngày đêm")
    p.add_argument("--photos", nargs="+", default=[], help="gate: ảnh đổi trong khe và trên các thẻ xoay")
    p.add_argument("--cover", help="gate: ảnh bìa bị tách đôi; bỏ trống thì vẽ tường dán giấy đỏ có tên")
    p.add_argument("--accent", default="#D8304E", help="gate: màu giấy của tấm bìa tự vẽ")
    p.add_argument("--short", action="store_true", help="gate: bỏ cụm ảnh xoay, mở bìa xong vào thẳng clip")
    p.add_argument("--box", help='torn: khung quanh vật chính "x0,y0,x1,y1"')
    p.add_argument("--plain", action="store_true", help="fill: bỏ máy bay và lá bay")
    p.add_argument("--count", help="fill: số chạy, ví dụ 2005-2026")
    p.add_argument("--start", type=float, default=0, help="lấy clip từ giây thứ mấy")
    p.add_argument("--dur", type=float, default=8, help="tổng số giây muốn dựng, kể cả phần mở đầu")
    p.add_argument("--focus", type=float, default=0.5, help="cắt khung: 0 giữ phần trên, 1 giữ phần dưới")
    p.add_argument("--color", default="#FFFFFF", help="màu chữ")
    p.add_argument("--bg", help="fill: màu màn che; torn: màu nền dưới giấy; mặc định đen")
    p.add_argument("--font", help="mặc định: font đậm của máy; số chạy dùng Impact nếu có")
    p.add_argument("--cy", type=float, default=0.46, help="tâm chữ theo chiều cao, 0-1")
    p.add_argument("--step", type=float, help="giây mỗi ảnh/ chữ/ số/ dải; bỏ trống theo từng kiểu")
    p.add_argument("--wait", type=float, default=0.6, help="fill, fog: giữ chữ bao lâu trước khi mở cảnh")
    p.add_argument("--hold", type=float, default=3.0, help="gate, torn: tên nằm trên clip bao lâu")
    p.add_argument("--parts", type=int, help="torn: chia 2-6 dải ngang thay vì tách theo vật")
    p.add_argument("--angle", type=float, default=0, help="gate: độ nghiêng khe, 0 là ngang, 90 là dọc")
    p.add_argument("--music", help="nhạc nền; torn khớp theo phách")
    p.add_argument("--music-in", type=float, default=0)
    p.add_argument("--bpm", type=float, help="ghi tay khi dò sai")
    p.add_argument("--seed", type=int, default=3, help="đổi hình xé, giọt nước")
    a = p.parse_args()
    if a.mode == "list":
        for k, f in MODES.items(): print(f"{k:<6}{f.__doc__.splitlines()[0]}")
        return
    if not a.clip or not Path(a.clip).is_file(): die(f"không thấy clip {a.clip or '(chưa ghi)'}")
    imp = Path("C:/Windows/Fonts/impact.ttf")
    a.font = a.font or (str(imp) if a.count and imp.is_file() else FONT)
    if not Path(a.font).is_file(): die(f"không thấy font {a.font}")
    if a.music and not Path(a.music).is_file(): die(f"không thấy nhạc {a.music}")
    if not 0.05 < a.cy < 0.95: die("--cy từ 0.05 đến 0.95")
    if a.parts is not None and not 2 <= a.parts <= 6: die("--parts từ 2 đến 6")
    if a.step is not None and a.step < 0.03 or a.wait < 0 or a.hold < 1.5 or a.start < 0: die("--step từ 0.03, --wait từ 0, --hold từ 1.5, --start không âm")
    a.bg = a.bg or "#000000"
    sh = show_from(a, f"mo dau {Path(a.clip).stem}")
    W, H, photo = sh.W, sh.H, Path(a.clip).suffix.lower() in IMG
    left = 1e9 if photo else media_dur(a.clip) - a.start
    if left < 0.5: die(f"clip chỉ dài {left + a.start:.1f}s, --start vượt quá cuối clip")
    clip = Clip(a.clip, W, H, sh.fps, a.start, None if photo else min(left, a.dur), a.focus)
    t0, layers, t_title = MODES[a.mode](a, sh, clip)  # t0: lúc clip bắt đầu chạy
    need = max(max(s + d for _, s, d, _ in layers) + 0.5, (t_title or 0) + 2.0 if t_title and a.text else 0)
    if a.dur < need: print(f"  --dur {a.dur:g} quá ngắn, dùng {need:.1f}s")
    body = math.floor(min(max(a.dur, need) - t0, left) * sh.fps + 1e-6) / sh.fps
    if t0 + body < need - 0.05: die(f"clip cần dài ít nhất {need - t0:.1f}s từ --start, hiện còn {left:.1f}s")
    sh.scenes.append(Layer("canh", 0, body, clip.at, src=a.clip, src_in=a.start))
    for name, s, d, fn in layers: sh.overlays.append(Layer(name, s, d, fn))
    if t_title is not None and a.text:
        s = sh.snap(t_title)
        ln = sh.snap(min(a.hold, t0 + body - s))
        sh.overlays.append(Layer("ten", s, ln, title(a, W, H, ln)))
    total = t0 + body
    if a.music:
        have = media_dur(a.music) - a.music_in
        if have < total: print(f"  cảnh báo: nhạc còn {have:.1f}s, video dài {total:.1f}s")
        sh.audio.append({"src": a.music, "start": 0, "in": a.music_in, "duration": min(total, have), "fade_out": 0.8})
    own = not a.music and not photo and has_audio(a.clip)
    cap, a.capcut = a.capcut, None
    if own: sh.audio.append({"src": a.clip, "start": t0, "in": a.start, "duration": body})
    deliver(sh, a)
    if cap:
        if own: sh.audio = []  # tiếng nằm ngay trong clip gốc
        sh.capcut(cap)
        if own:
            f = Path(cap) / "spec.json"
            spec = json.loads(f.read_text("utf-8"))
            spec["scenes"][-1]["volume"] = 1
            f.write_text(json.dumps(spec, ensure_ascii=False, indent=1), "utf-8")


if __name__ == "__main__":
    main()
