"""Các cảnh dựng cho beltkit.py: hành lang ảnh 3D, màn hình phối cảnh kèm dải phim, tường ảnh soi bóng nước, cột lời nhạc, đĩa than. Không chạy trực tiếp."""
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "capcut-draft" / "scripts"))
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
from layerkit import cv2  # noqa: E402
from layerkit import Clip, blank, clamp, die, e_back, e_io, e_out, fade, from_pil, load, over, place, rgb  # noqa: E402

TINTS = ["#C9C21E", "#E8452F", "#F062F0", "#5A3BE0", "#F2F2F2", "#C6F01E", "#E8506A", "#28C8E8"]  # mỗi ảnh hành lang một màu


def solid(m, color):
    """Mặt nạ 0..255 thành lớp một màu (đã nhân alpha)."""
    return np.dstack([cv2.convertScaleAbs(m, alpha=v / 255) for v in rgb(color)] + [m])


def warp(im, quad, W, H):
    """Kéo ảnh vào tứ giác (trên trái, trên phải, dưới phải, dưới trái), giữ mép mịn."""
    h, w = im.shape[:2]
    p = cv2.copyMakeBorder(im, 2, 2, 2, 2, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
    M = cv2.getPerspectiveTransform(np.float32([[2, 2], [w + 2, 2], [w + 2, h + 2], [2, h + 2]]), np.float32(quad))
    return cv2.warpPerspective(p, M, (W, H), flags=cv2.INTER_LINEAR)


def stick(out, im, x, y):
    """Dán ảnh nhỏ, tâm (x, y), tự cắt phần ngoài khung."""
    H, W = out.shape[:2]
    h, w = im.shape[:2]
    X, Y = round(x - w / 2), round(y - h / 2)
    x0, y0, x1, y1 = max(0, X), max(0, Y), min(W, X + w), min(H, Y + h)
    if x1 > x0 and y1 > y0: out[y0:y1, x0:x1] = over(out[y0:y1, x0:x1], im[y0 - Y:y1 - Y, x0 - X:x1 - X])


def write(text, font, size, color, width=None, shadow=0):
    f = ImageFont.truetype(font, max(8, round(size)))
    b = f.getbbox(text or " ")
    if width and b[2] - b[0] > width: f = ImageFont.truetype(font, max(8, int(size * width / (b[2] - b[0]))))
    b, pad = f.getbbox(text or " "), 4 + round(size * 0.3)
    im = Image.new("RGBA", (b[2] - b[0] + 2 * pad, round(size * 1.5) + 2 * pad), (*rgb(color), 0))
    ImageDraw.Draw(im).text((im.width / 2, im.height / 2), text, font=f, fill=(*rgb(color), 255), anchor="mm")
    a = from_pil(im)
    if not shadow: return a
    m = cv2.convertScaleAbs(cv2.GaussianBlur(a[..., 3], (0, 0), max(1, size * 0.07)), alpha=shadow)
    return over(np.dstack([np.zeros((*m.shape, 3), np.uint8), m]), a)


# ---------------------------------------------------------------- lời nhạc
def read_lyrics(path, total):
    """SRT, LRC (có mốc giờ) hoặc TXT (chia đều). Trả [(bắt đầu, kết thúc, câu)]."""
    if not Path(path).is_file(): die(f"không thấy tệp {path}")
    s = Path(path).read_text("utf-8-sig").replace("\r", "")
    ext, out = Path(path).suffix.lower(), []
    if ext == ".srt":
        T = r"(\d+):(\d+):(\d+)[,.](\d+)"
        for h, m, a, b, h2, m2, a2, b2, tx in re.findall(T + r"\s*-->\s*" + T + r"[^\n]*\n(.*?)(?:\n\n|\Z)", s, re.S):
            out.append((int(h) * 3600 + int(m) * 60 + float(f"{a}.{b}"), int(h2) * 3600 + int(m2) * 60 + float(f"{a2}.{b2}"), " ".join(tx.split())))
    elif ext == ".lrc":
        q = sorted((int(m) * 60 + float(x), tx.strip()) for m, x, tx in re.findall(r"\[(\d+):(\d+(?:\.\d+)?)\]([^\[\n]*)", s) if tx.strip())
        out = [(t, q[i + 1][0] if i + 1 < len(q) else t + 4, tx) for i, (t, tx) in enumerate(q)]
    else:
        q = [x.strip() for x in s.split("\n") if x.strip()]
        out = [(i * total / len(q), (i + 1) * total / len(q), x) for i, x in enumerate(q)]
    if not out: die(f"{Path(path).name}: không đọc được câu nào (nhận .srt, .lrc, .txt)")
    return out


def lyric_column(c, cx, y0, pitch, size, width, before, after, fill=None):
    """Cột lời cuộn: câu đang hát to đậm, chữ đổi màu dần theo lời (fill), câu khác xám mờ."""
    ly = read_lyrics(c.a.lyrics, c.total)
    dim = [write(x, c.a.font_lyric, size, "#B9BCC2", width) for *_, x in ly]
    lit = [write(x, c.a.font, size * 1.16, "#FFFFFF", width * 1.12) for *_, x in ly]
    col = [write(x, c.a.font, size * 1.16, fill, width * 1.12) if fill else None for *_, x in ly]

    def fn(t):
        out = blank(c.W, c.H)
        i = max(0, sum(s <= t for s, *_ in ly) - 1)
        pos = i - 1 + e_io(clamp((t - ly[i][0]) / 0.4)) if i else 0
        for j in range(max(0, i - before - 1), min(len(ly), i + after + 2)):
            d = j - pos
            k = clamp(before + 1 + d) if d < 0 else clamp(after + 1 - d)
            on, y = clamp(1 - abs(d) * 1.6), y0 + d * pitch
            if on < 1: stick(out, fade(dim[j], k * (0.75 if d > 0 else 0.5) * (1 - on)), cx, y)
            if on <= 0: continue
            im = lit[j]
            if fill:
                n, im = 4 + round(size * 0.35), im.copy()
                e = round(n + (im.shape[1] - 2 * n) * clamp((t - ly[j][0]) / max(0.2, (ly[j][1] - ly[j][0]) * 0.92))) if t >= ly[j][0] else 0
                im[:, :e] = col[j][:, :e]
            stick(out, fade(im, on * k), cx, y)
        return out
    return fn


def disc(c, cx, cy, r, photo):
    """Đĩa than quay, ảnh tròn ở giữa, cần đọc bên phải."""
    s = round(r * 2) * 2
    y, x = np.mgrid[-1:1:s * 1j, -1:1:s * 1j]
    d, a = np.hypot(x, y), np.arctan2(y, x)
    g = 26 + 9 * np.sin(d * 190) + 58 * np.abs(np.cos(a * 1 + 0.6)) ** 14 + 30 * np.abs(np.cos(a + 2.0)) ** 10
    al = np.clip((1 - d) * s / 2, 0, 1)
    rec = np.dstack([np.clip(g * al, 0, 255)] * 3 + [al * 255]).astype(np.uint8)
    n = round(s * 0.4)
    m = Image.new("L", (n * 2, n * 2), 0)
    ImageDraw.Draw(m).ellipse((0, 0, n * 2 - 1, n * 2 - 1), fill=255)
    lab = cv2.multiply(Clip(photo, n, n, c.fps, 0, 1, c.a.focus).at(0), cv2.merge([np.array(m.resize((n, n), Image.LANCZOS))] * 4), scale=1 / 255)
    stick(rec, lab, s / 2, s / 2)
    cv2.circle(rec, (s // 2, s // 2), max(2, s // 50), (0, 0, 0, 255), -1, cv2.LINE_AA)
    k = 16
    arm = np.zeros((c.H, c.W), np.uint8)
    P = [(cx + r * 1.32, cy - r * 0.92), (cx + r * 1.28, cy + r * 0.35), (cx + r * 0.82, cy + r * 0.78)]
    cv2.polylines(arm, [np.int32([(round(u * k), round(v * k)) for u, v in P])], False, 235, max(2, round(r * 0.045)), cv2.LINE_AA, 4)
    cv2.circle(arm, (round(P[0][0] * k), round(P[0][1] * k)), round(r * 0.13 * k), 235, -1, cv2.LINE_AA, 4)
    cv2.line(arm, tuple(round(v * k) for v in P[2]), (round((P[2][0] - r * 0.12) * k), round((P[2][1] + r * 0.1) * k)), 255, max(3, round(r * 0.1)), cv2.LINE_AA, 4)
    arm = solid(arm, "#D9DADD")
    return lambda t: over(place(rec, c.W, c.H, cx, cy, 0.5, t * 100 % 360), arm)


# ---------------------------------------------------------------- hành lang ảnh 3D
def hall(c):
    """Hành lang 3D: ảnh phát sáng dựng hai bên, trồi lên từng tấm, logo ở giữa, cảnh nền mở tròn rồi loé trắng."""
    a, W, H = c.a, c.W, c.H
    n, U = len(a.items), min(H, W * 1.15)
    if not 4 <= n <= 12: die(f"hall cần 4 đến 12 ảnh, đang có {n}")
    left = n // 2
    tint = [] if a.tint == "none" else a.tint.split(",") if a.tint else TINTS
    cy = H * a.cy * (0.96 if H <= W else 1)

    def edge(d):  # độ sâu 0 (sát máy) đến 1 (cuối hành lang): (khoảng cách tới tâm theo W, chiều cao tấm)
        h = 1 / ((1 - d) / 0.68 + d / 0.3)
        return (h - 0.245) / 0.8, h * U

    panels = []
    for i, p in enumerate(a.items):
        side, k, m = (-1, i, left) if i < left else (1, i - left, n - left)
        d0, d1 = k / m, (k + 0.84) / m
        (x0, h0), (x1, h1) = edge(d0), edge(d1)
        ph = round(h0 * 1.05)
        pw = round(ph * 0.92)
        im = Clip(p, pw, ph, c.fps, 0, 1, a.focus).at(0).copy()
        col = tint[i % len(tint)] if tint else a.border
        if tint:  # ảnh ám một màu như chiếu đèn
            g = cv2.cvtColor(im[..., :3], cv2.COLOR_RGB2GRAY).astype(np.float32)[..., None]
            duo = np.clip(g * 1.25, 0, 255) / 255 * np.array(rgb(col), np.float32)
            im[..., :3] = np.clip(im[..., :3] * 0.28 + duo * 0.8, 0, 255).astype(np.uint8)
        b = max(2, round(ph * 0.012))
        cv2.rectangle(im, (b // 2, b // 2), (pw - b // 2 - 1, ph - b // 2 - 1), (*[int(v * 0.5 + 127) for v in rgb(col)], 255), b)
        halo = np.zeros((H, W), np.uint8)
        q = [(-x0, -h0 / 2), (-x1, -h1 / 2), (-x1, h1 / 2), (-x0, h0 / 2)] if side < 0 else [(x1, -h1 / 2), (x0, -h0 / 2), (x0, h0 / 2), (x1, h1 / 2)]
        panels.append((im, q, col, halo))
    T = [i * a.each + (a.each * 0.9 if i >= left else 0) for i in range(n)]
    logo, mid_w = None, 0.2 if W > H else 0.13
    if a.logo:
        im = load(a.logo)
        k = min(U * 0.34 / im.shape[0], W * mid_w / im.shape[1])
        logo = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
    elif a.text:
        rows = [write(x, a.font, U * 0.085, "#FFFFFF", W * mid_w) for x in a.text.split("|")]
        w, h = max(r.shape[1] for r in rows), round(U * 0.1)
        logo = blank(w, h * len(rows) + 40)
        for i, r in enumerate(rows): stick(logo, r, w / 2, 20 + h * (i + 0.5))
    if logo is not None:  # quầng sáng trắng quanh logo
        pad = round(U * 0.07)
        logo = cv2.copyMakeBorder(logo, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
        g = cv2.GaussianBlur(logo[..., 3], (0, 0), pad * 0.32)
        logo = over(cv2.merge([cv2.convertScaleAbs(g, alpha=1.7)] * 4), logo)
    t1 = T[-1] + a.each * 1.6  # logo
    t2 = t1 + 0.55  # cảnh nền mở tròn
    end = c.total

    def burn(im, t):  # cuối đoạn cả cảnh cháy sáng dần như phim lộ sáng
        k = clamp((t - (end - 0.6)) / 0.45) ** 1.5 if a.flash else 0
        if k <= 0: return im
        al = im[..., 3:].astype(np.float32)
        return np.dstack([np.minimum(im[..., :3] * (1 + 3.2 * k) + al * 0.3 * k, al), al]).astype(np.uint8)

    def zoom(t): return 1 + 0.03 * clamp(t / t2) + 0.2 * clamp((t - t2) / max(0.3, end - t2)) ** 1.6

    def walls(t):
        out, z = blank(W, H), zoom(t)
        lum = 0.62 + 0.38 * clamp((t - t2) / 0.5)
        order = sorted(range(n), key=lambda i: -(i if i < left else i - left))
        for i in order:
            p = clamp((t - T[i]) / 0.75)
            if p <= 0: continue
            im, q, col, _ = panels[i]
            up = (1 - e_out(p)) * H * 0.85
            v = (1 - p) ** 2 * 3 / 0.75 * H * 0.85 / c.fps  # px mỗi khung, để nhoè khi trồi lên
            Q = [(W / 2 + x * W * z, cy + y * z + up) for x, y in q]
            if v >= 4: im = cv2.blur(im, (1, max(3, int(v * 0.6))))
            w = warp(im, Q, W, H)
            m = np.zeros((H // 4, W // 4), np.uint8)
            cv2.fillConvexPoly(m, np.int32([(x * 4, y * 4) for x, y in Q]), 255, cv2.LINE_AA, 4)
            m = cv2.resize(cv2.GaussianBlur(m, (0, 0), max(1, U * 0.0045)), (W, H))
            out = over(out, solid(cv2.convertScaleAbs(m, alpha=0.6 * lum * p), col))
            w[..., :3] = cv2.convertScaleAbs(w[..., :3], alpha=lum)
            out = over(out, fade(w, clamp(p * 3)))
        return burn(out, t)

    ls = [("hanh-lang", walls, False)]
    if a.bg and not a.bg.startswith("#"):
        v = Clip(a.bg, W, H, c.fps, a.start, None if Path(a.bg).suffix.lower() in (".jpg", ".jpeg", ".png", ".webp", ".bmp") else c.total, a.focus)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        dist = np.hypot((xx - W / 2), (yy - cy)) / math.hypot(W / 2, H / 2)

        def scene(t):
            p = clamp((t - t2) / 0.6)
            if p <= 0: return blank(W, H)
            r = e_out(p) * 1.3
            m = (np.clip((r - dist) / 0.16, 0, 1) * 255).astype(np.uint8)
            return burn(cv2.multiply(place(v.at(max(0, t - t2)), W, H, W / 2, H / 2, zoom(t) * 0.985, 0, True), cv2.merge([m] * 4), scale=1 / 255), t)
        ls.insert(0, ("canh-nen", scene, False))
    if logo is not None:
        def mid(t):
            p = clamp((t - t1) / 0.55)
            return blank(W, H) if p <= 0 else fade(place(logo, W, H, W / 2, cy + U * 0.03 + (1 - e_out(p)) * H * 0.6, zoom(t) * (0.8 + 0.2 * p)), clamp(p * 3))
        ls.append(("logo", mid, False))
    if a.flash:
        def white(t):
            k = clamp((t - (end - 0.26)) / 0.2) ** 1.4
            return np.full((H, W, 4), round(k * 255), np.uint8)
        ls.append(("loe-trang", white, False))
    return ls


# ---------------------------------------------------------------- màn hình phối cảnh và dải phim
def waves(c, y0, h):
    """Hai dải sóng hạt xanh trôi chậm, một trên một dưới."""
    r, W, H = np.random.default_rng(c.a.seed), c.W, c.H
    n = round(clamp(W * h / 921600, 0.2, 3) * 24000)  # mật độ hạt như nhau ở mọi cỡ khung
    x, j, sp = r.uniform(0, 1, n), r.integers(0, 24, n), r.normal(0, 1, n)
    lum, size = r.uniform(0.15, 1, n) ** 2.5, r.random(n)
    top = j < 12
    w, q = W // 2, H // 2
    col = np.array(rgb(c.a.wave), np.float32) / 255

    def fn(t):
        ph = 2 * math.pi * t / max(8, c.total)
        X = (x + t * 0.012 * (1 + size)) % 1
        A = 0.055 * np.sin(X * 7 + j * 0.13 + ph) + 0.03 * np.sin(X * 13 - j * 0.21 + ph * 2)
        Y = y0 + h * (np.where(top, 0.17, 0.87) + A * (0.35 + 0.1 * (j % 12)) + sp * (0.0012 + 0.035 * size ** 9))
        px, py = (X * (w - 1)).astype(int), (Y / H * q).astype(int)
        ok = (py >= 0) & (py < q)
        m = np.zeros((q, w), np.float32)
        np.add.at(m, (py[ok], px[ok]), (lum * (0.75 + 0.25 * np.sin(ph * 6 + size * 40)))[ok] * 1.1)
        m = cv2.GaussianBlur(m, (0, 0), 0.7) * 1.9 + cv2.GaussianBlur(m, (0, 0), 3) * 0.9 + cv2.GaussianBlur(m, (0, 0), 14) * 1.1
        m = cv2.resize(m, (W, H))[..., None]
        return np.dstack([np.clip(m * col * 190 + np.clip(m - 0.9, 0, 1) * 150 + np.array([3, 7, 16]), 0, 255), np.full((H, W), 255)]).astype(np.uint8)
    return fn


def cinema(c, Belt):
    """Màn hình lớn phối cảnh chiếu clip chính, dải phim uốn theo chạy bên dưới, lời bài hát bên trái, nền sóng hạt xanh."""
    a, W, H = c.a, c.W, c.H
    if not a.bg: die("cinema cần --bg là clip hoặc ảnh chiếu trên màn hình lớn")
    h = min(H, W * 0.95)
    y0 = H * a.cy - h / 2
    P = lambda *q: [(x * W, y0 + y * h) for x, y in q]  # noqa: E731
    sw = round(W * 0.6)
    sh = round(sw * (0.56 if W > H else 1.05))
    photo = Path(a.bg).suffix.lower() in (".jpg", ".jpeg", ".png", ".webp", ".bmp")
    main = Clip(a.bg, sw // 2 * 2, sh // 2 * 2, c.fps, a.start, None if photo else c.total, a.focus)
    b = max(4, round(sw * 0.016))
    mark = write("SUPER 400     12A", a.font, b * 0.85, "#D9772B")

    def screen(t):
        im = cv2.copyMakeBorder(main.at(t), b * 2, b, b, b, cv2.BORDER_CONSTANT, value=(10, 10, 12, 255))
        stick(im, mark, sw * 0.13, b)
        out = warp(im, P((0.29, 0.165), (0.852, -0.005), (0.852, 0.6), (0.29, 0.565)), W, H)
        flip = cv2.GaussianBlur(cv2.convertScaleAbs(im[::-1], alpha=0.5), (0, 0), 3)
        flip = cv2.multiply(flip, cv2.merge([np.repeat(np.linspace(255, 60, flip.shape[0]).astype(np.uint8)[:, None], flip.shape[1], 1)] * 4), scale=1 / 255)
        return over(warp(flip, P((0.29, 0.69), (0.852, 0.85), (0.852, 1.32), (0.29, 0.95)), W, H), out)

    th = round(h * 0.36)
    belt = Belt(c, a.items, th, True, 0.04, 0.02, a.ratio, film=True)
    k = 0.62 if H > W else 1  # khung dọc: dải ngắn hơn nên lấy ít ô hơn
    seg = [round(th * v * k) for v in (2.1, 3.4, 0.8)]
    quads = [P((0.06, 0.52), (0.268, 0.525), (0.268, 0.715), (0.06, 0.70)), P((0.264, 0.522), (0.85, 0.54), (0.85, 0.905), (0.264, 0.718)), P((0.858, 0.54), (1.002, 0.54), (1.002, 0.872), (0.858, 0.872))]

    def film(t):
        w, out, x = c.roll(belt, t, sum(seg), a.reverse), blank(W, H), 0
        for i, (n, q) in enumerate(zip(seg, quads)):
            part = np.ascontiguousarray(w[:, x:x + n])
            if i != 1: part[..., :3] = cv2.convertScaleAbs(part[..., :3], alpha=0.8)
            out, x = over(out, warp(part, q, W, H)), x + n
        return out
    ls = [("song-hat", waves(c, y0, h), False), ("man-hinh", screen, False), ("dai-phim", film, False)]
    if a.lyrics: ls.append(("loi", lyric_column(c, W * 0.15, y0 + h * 0.31, h * 0.088, h * 0.036, W * 0.24, 2, 2) if W > H else lyric_column(c, W / 2, H * 0.13, W * 0.085, W * 0.045, W * 0.8, 1, 1), False))
    return ls


# ---------------------------------------------------------------- tường ảnh soi bóng nước
def tile_noise(r, n, fx, fy, gain=0.55):
    """Nhiễu lặp kín cạnh, cỡ n x n, trung bình 0. fx, fy: số gợn theo ngang và dọc."""
    f = np.fft.fftfreq(n, 1 / n).astype(np.float32)
    kx, ky = np.meshgrid(f, f)
    q = np.hypot(kx / fx, ky / fy)
    g = np.fft.ifft2(np.fft.fft2(r.normal(0, 1, (n, n))) * np.exp(-(q ** gain) * 2.2) * (q > 0.25)).real
    return (g / g.std()).astype(np.float32)


def dust(c, y0, y1):
    """Khói xanh loang và bụi sáng xanh ngọc bay xiên, phủ trên cùng, lặp kín."""
    r, W, H = np.random.default_rng(c.a.seed + 5), c.W, c.H
    u, col = min(W, H), np.array(rgb(c.a.wave), np.float32) / 255
    n = round(46 * max(1, c.total / 8) * clamp(W * H / (u * u * 1.78), 0.6, 1.4))
    x, y, sz, th = r.uniform(-0.05, 1.05, n), r.uniform(0, 1, n), 0.0025 + 0.012 * r.random(n) ** 3, r.normal(1.05, 0.35, n)
    ph, sp = r.uniform(0, 1, n), r.integers(1, 4, n)
    tone = np.array([(70, 225, 235), (60, 150, 255), (90, 255, 190), (150, 235, 255)], np.float32)[r.integers(0, 4, n)]
    big = np.argsort(sz)[-max(2, n // 24):]
    fog, w, h = tile_noise(r, 256, 4, 5, 0.62), W // 8, H // 8
    gy, gx = np.mgrid[0:h, 0:w].astype(np.float32)
    spot = np.exp(-(((gx / w - 0.56) / 0.36) ** 2 + ((gy / h - 0.60) / 0.30) ** 2))
    turns = max(1, round(c.total / 9))

    def fn(t):
        k = t / c.total
        m = cv2.remap(fog, gx / w * 120 + k * 256 * turns, gy / w * 120 + 30 * math.sin(2 * math.pi * k), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        m = np.clip(0.28 + 0.42 * m, 0, 1.3) * spot * 0.38
        out = cv2.resize(m[..., None] * col[None, None] * np.array([90, 190, 255], np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
        lay = np.zeros((H, W, 3), np.uint8)
        for i in range(n):
            q = (y[i] + k * sp[i] * max(1, round(c.total / 5))) % 1
            a = math.sin(math.pi * q) ** 0.5 * (0.45 + 0.55 * math.sin(2 * math.pi * (k * 5 * sp[i] + ph[i])) ** 2)
            X, Y = (x[i] - 0.10 * q + 0.012 * math.sin(9 * q + 6 * ph[i])) * W, (y0 + (y1 - y0) * (q * 1.1 - 0.05)) * H
            g, d = th[i] + 0.4 * math.sin(5 * q + 9 * ph[i]), sz[i] * u * (1.6 if i in big else 1) / 2 * 1.6
            p = (int((X - math.cos(g) * d) * 8), int((Y - math.sin(g) * d) * 8)), (int((X + math.cos(g) * d) * 8), int((Y + math.sin(g) * d) * 8))
            cv2.line(lay, p[0], p[1], tuple(int(v * a) for v in tone[i]), max(1, round(u * (0.0022 + sz[i] * 0.16))), cv2.LINE_AA, 3)
        out = cv2.add(cv2.convertScaleAbs(out), cv2.convertScaleAbs(cv2.GaussianBlur(lay, (0, 0), max(0.6, u * 0.0009)), alpha=1.15))
        a, b, e = cv2.split(out)
        return cv2.merge([a, b, e, cv2.max(cv2.max(a, b), e)])
    return fn


def dusk(im, k):
    """Ám đêm tím xanh, tăng tương phản: ảnh chụp ban ngày cũng hợp cảnh nước tối. k: 0..1."""
    x = np.arange(256, dtype=np.float32) / 255
    deep = (np.clip(x, 0, 1) ** 1.75 * 255).astype(np.uint8)
    pts = np.array([(2, 3, 24), (22, 18, 120), (66, 50, 236), (160, 112, 255), (250, 238, 255)], np.float32)
    duo = np.stack([np.interp(x ** 1.1, [0, 0.28, 0.55, 0.80, 1], pts[:, i]) for i in range(3)], 1).astype(np.uint8)
    g = cv2.cvtColor(im[..., :3], cv2.COLOR_RGB2GRAY)
    a = cv2.LUT(cv2.merge([g, g, g]), duo[None])
    out = im.copy()
    out[..., :3] = cv2.addWeighted(cv2.LUT(im[..., :3], deep), 1 - 0.55 * k, a, 0.55 * k, 0)
    g = cv2.merge([cv2.cvtColor(out[..., :3], cv2.COLOR_RGB2GRAY)] * 3)
    out[..., :3] = cv2.addWeighted(out[..., :3], 1 + 0.45 * k, g, -0.45 * k, 0)      # đẩy đậm màu
    return cv2.min(out, cv2.merge([im[..., 3]] * 4))


def water(c, Belt):
    """Tường ảnh cong lõm trôi ngang, bên dưới là mặt nước gợn soi ngược cả bức tường, khói xanh và bụi sáng."""
    a, W, H = c.a, c.W, c.H
    HZ, LOW = a.cy - 0.002, a.cy + 0.031                                    # chân tường và mép nước, đo theo clip gốc
    Z, KU, KV = 0.955, 0.11, 0.236                                       # ống kính góc rộng: thu giữa, nở dần ra rìa
    w2, top = round(W * 1.08) // 2 * 2, round(H * HZ)
    belt = Belt(c, a.items, round(H * max(HZ, 1 - LOW) * 1.0), True, 0.015, 0, a.ratio or (16 / 9 if W > H * 1.3 else 1.15 if W > H * 0.8 else 0.92))
    th = belt.th
    r = np.random.default_rng(a.seed)
    low = round(H * LOW)
    n = H - low + round(H * 0.04)                                        # số hàng mặt nước (dư một chút cho mép cong)
    # gợn nước: hai lớp nhiễu trải theo phối cảnh, trôi ngược nhau
    N = 1024
    tex = [tile_noise(r, N, 11, 40, 0.75), tile_noise(r, N, 34, 110, 0.9), tile_noise(r, N, 60, 300, 1.0)]
    full = np.mgrid[0:n, 0:w2].astype(np.float32)[1]
    gy, gx = np.mgrid[0:n, 0:w2 // 3].astype(np.float32)                  # gợn dài theo ngang nên chỉ tính một phần ba bề ngang
    gx *= 3
    d = gy / (H * 0.47)                                                  # 0 ở chân tường, 1 ở mép dưới khung
    zz = 1 / (d + 0.16)
    px, py = (gx - w2 / 2) / H * 210 * (0.55 + 0.45 * zz / 3), 260 * np.log1p(d * 9) / math.log(10) * 1.25
    ay = H * (0.007 + 0.044 * np.minimum(d, 0.6) ** 0.8)                 # chỉ xô dọc: vạch ngăn giữa các ảnh vẫn thẳng như clip gốc
    spin = max(1, round(c.total / 7))
    dim = cv2.resize(0.96 - 0.18 * np.clip(d, 0, 1.1), (w2, n))
    dim = (cv2.merge([dim * 0.90, dim * 0.95, dim, np.ones_like(dim)]) * 255).astype(np.uint8)
    # ống kính: từ điểm trên khung tìm điểm trên tấm phẳng
    v, u = np.mgrid[0:H, 0:W].astype(np.float32)
    v, u = (v + 0.5) / H - a.cy, (u + 0.5) / W - 0.5
    k = u * u
    top_edge = 0.070 - 0.052 * (2 * u) ** 2               # mép trên bị mảng elip đen che, võng ở giữa
    trim = np.clip((v + a.cy - top_edge) * H + 0.5, 0, 1)
    su, sv = u / Z, v / Z
    for _ in range(6):
        f = Z * (1 + KU * su * su + KV * sv * sv)
        su, sv = u / f, v / f
    mx, my = su * W + w2 / 2 - 0.5, (sv + a.cy) * H - 0.5
    trim = cv2.merge([(trim * 255).astype(np.uint8)] * 4)

    def fn(t):
        s = belt.window(c.offset(belt, t, w2, a.reverse), w2, t)
        if a.night: s = dusk(s, a.night)
        flat = np.zeros((low + n, w2, 4), np.uint8)
        m = min(th, top)
        flat[top - m:top] = s[th - m:]
        g = 2 * math.pi * t / c.total * spin                              # nước lững lờ đi vòng nhỏ nên cuối nối khít vào đầu
        q, o = 11 * math.sin(g), 11 * math.cos(g)
        n1 = cv2.remap(tex[0], px + o, py - q, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        n2 = cv2.remap(tex[1], px * 1.3 - q * 1.4, py * 1.2 + o * 1.3, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        n3 = cv2.remap(tex[2], px * 1.1 + q * 1.8, py * 0.8 - o * 1.2, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)      # vằn ngang mảnh
        yy = th - 1 - (gy * min(1, th / n * 1.04) + (n1 + 0.62 * n2 + 0.42 * n3) * ay)
        yy = cv2.resize(np.abs(yy), (w2, n), interpolation=cv2.INTER_LINEAR)      # quá đỉnh ảnh thì soi ngược lại, không hở đen
        im = cv2.remap(cv2.blur(s, (1, max(1, round(H * 0.011)))), full, yy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
        flat[low:] = cv2.multiply(im, dim, scale=1 / 255)
        return cv2.multiply(cv2.remap(flat, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0)), trim, scale=1 / 255)
    c.pitch = belt.L / len(belt.tiles) / W
    return [("tuong-nuoc", fn, False), ("khoi-bui", dust(c, 0.0, 1.0), False)]
