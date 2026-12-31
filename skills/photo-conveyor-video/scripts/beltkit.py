"""Băng ảnh trôi: băng cong, dải dọc kèm lời nhạc, hành lang ảnh 3D, màn hình phối cảnh có dải phim, tường ảnh soi bóng nước, vòng ảnh đồng hồ, tường nghiêng.

    python beltkit.py list
    python beltkit.py belt   anh/*.jpg --enter --text "SINCE 2019|MÙA HÈ" --sparkle --out bang.mp4
    python beltkit.py rise   anh/*.jpg --enter --lyrics loi.srt --disc --music nhac.mp3 --out dai-doc.mp4
    python beltkit.py hall   anh/*.jpg --bg san.jpg --logo logo.png --out hanh-lang.mp4
    python beltkit.py cinema canh/*.mp4 --bg chinh.mp4 --lyrics loi.srt --out man-hinh.mp4
    python beltkit.py water anh/*.jpg --enter --size 1920x1080 --out soi-nuoc.mp4
    python beltkit.py bands canh1.mp4 canh2.mp4 anh/*.jpg --bg chinh.mp4 --out phim.mp4
    python beltkit.py wall  anh/*.jpg --cols 3 --tilt 38,-16 --out tuong.mp4
    python beltkit.py clock nguoi/*.png --bg pho.jpg --text "Yêu em nhiều" --after a.jpg b.jpg --music nhac.mp3 --out dong-ho.mp4

Đưa vào ảnh, clip hoặc trộn cả hai. Bỏ trống --dur thì độ dài đúng một vòng: cuối video nối khít vào đầu (trừ clock).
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
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
from layerkit import cv2  # noqa: E402  (báo cách cài nếu thiếu)
from layerkit import (FONT, IMG, Clip, Layer, blank, clamp, common, cover, deliver, detect_beats, die, e_back, e_io, e_out,  # noqa: E402
                      fade, from_pil, load, media_dur, mix, over, place, rgb, run, seg, show_from)
import beltscenes as S  # noqa: E402

SERIF = next((f for f in ("C:/Windows/Fonts/timesbd.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf") if Path(f).is_file()), FONT)


def is_photo(p): return Path(p).suffix.lower() in IMG


def ratio_of(p):
    if is_photo(p):
        h, w = load(p).shape[:2]
        return w / h
    s = json.loads(run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:stream_side_data=rotation", "-of", "json", p]))["streams"]
    if not s: die(f"{Path(p).name}: không có hình")
    r = s[0]["width"] / s[0]["height"]
    turn = next((abs(int(x["rotation"])) for x in s[0].get("side_data_list", []) if "rotation" in x), 0)
    return 1 / r if turn % 180 == 90 else r  # clip điện thoại quay dọc


def round_mask(w, h, r):
    m = Image.new("L", (w * 3, h * 3), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 3 - 1, h * 3 - 1), r * 3, fill=255)
    return np.array(m.resize((w, h), Image.LANCZOS))


class Tile:
    """Một ô ảnh hoặc clip, cỡ w x h, bo góc, viền."""

    def __init__(self, c, path, w, h, r=0, edge=0):
        self.w, self.h, self.edge = w, h, edge
        iw, ih = w - 2 * edge, h - 2 * edge
        self.photo = is_photo(path)
        self.clip = Clip(path, iw if self.photo else max(16, iw // 2 * 2), ih if self.photo else max(16, ih // 2 * 2), c.fps, 0, c.total, c.a.focus)
        self.len = None if self.photo else max(1 / c.fps, min(media_dur(path), c.total))
        self.mask = cv2.merge([round_mask(iw, ih, max(0, r - edge))] * 4)
        self.frame = np.dstack([cv2.convertScaleAbs(round_mask(w, h, r), alpha=v / 255) for v in (*rgb(c.a.border), 255)]) if edge else blank(w, h)
        self.cache = None

    def at(self, t):
        if self.cache is not None: return self.cache
        im = self.clip.at(0 if self.photo else t % self.len)
        ih, iw = self.mask.shape[:2]
        if im.shape[:2] != (ih, iw): im = cv2.resize(im, (iw, ih))
        im = cv2.multiply(im, self.mask, scale=1 / 255)
        out, e = self.frame.copy(), self.edge
        out[e:e + ih, e:e + iw] = over(out[e:e + ih, e:e + iw], im)
        if self.photo: self.cache = out
        return out


class Belt:
    """Dải ô nối vòng. horiz: chạy ngang. th: bề dày (cao nếu ngang, rộng nếu dọc). film: nền phim có lỗ; "thin": viền đen mảnh, vạch cam."""

    def __init__(self, c, paths, th, horiz=True, gap=0.05, r=0.05, ratio=None, film=False, edge=0):
        self.horiz, self.th = horiz, th
        pad = round(th * (0.055 if film == "thin" else 0.15)) if film else 0
        inner, self.tiles, x, g = th - 2 * pad, [], 0, max(2, round(th * gap))
        for p in paths:
            q = ratio or clamp(ratio_of(p), 0.62, 1.8)
            n = max(16, round(inner * q if horiz else inner / q))
            w, h = (n, inner) if horiz else (inner, n)
            self.tiles.append((x + g // 2, Tile(c, p, w, h, round(min(w, h) * r), edge)))
            x += n + g
        self.L, self.pad, self.once, self.black = x, pad, c.a.enter, (6, 6, 7, 255) if film == "thin" else (14, 13, 12, 255)
        self.base = np.zeros((th, x, 4) if horiz else (x, th, 4), np.uint8)
        if film == "thin": self.thin(th, g, c.a.font)
        elif film: self.film(x, th, pad)
        self.live = any(not t.photo for _, t in self.tiles)
        self.centers = [x0 + (t.w if horiz else t.h) / 2 for x0, t in self.tiles]
        self.draw(0)

    def film(self, L, th, pad):
        k = max(4, round(L / (pad * 1.15)))
        s = 3
        im = Image.new("RGBA", (L * s, pad * s), (14, 13, 12, 255))
        d, step = ImageDraw.Draw(im), L * s / k
        for i in range(k): d.rounded_rectangle((i * step + step * 0.25, pad * s * 0.24, i * step + step * 0.75, pad * s * 0.76), pad * s * 0.1, fill=(0, 0, 0, 0))
        rail = from_pil(im.resize((L, pad), Image.LANCZOS))
        b = np.zeros((th, L, 4), np.uint8)
        b[:] = (14, 13, 12, 255)
        b[:pad], b[-pad:] = rail, rail
        self.base = b if self.horiz else np.ascontiguousarray(b.transpose(1, 0, 2))

    def thin(self, th, g, font):
        """Viền đen mảnh, chữ và vạch cam nhỏ ở khe giữa các ảnh, như mép phim màu."""
        self.base[:] = self.black
        a, b = S.write("SUPER 400", font, g * 0.24, "#A8582A"), S.write("12A", font, g * 0.24, "#A8582A")
        for x, t in self.tiles:
            for im, k in ((a, 0.16), (b, 0.72), (a, 0.9)) if t.w > a.shape[1] * 5 else ((a, 0.2), (b, 0.86)): S.stick(self.base, im, *((x + t.w * k, self.pad * 0.5) if self.horiz else (self.pad + t.w * k, x - g * 0.24)))
            if not self.horiz:
                for k in (0.2, 0.62, 0.8): cv2.rectangle(self.base, (int(self.pad + t.w * k), int(x + t.h + g * 0.16)), (int(self.pad + t.w * k + g * 0.16), int(x + t.h + g * 0.24)), (201, 104, 42, 255), -1)

    def draw(self, t):
        for x, tl in self.tiles:
            if t and tl.photo: continue
            y0, x0 = (self.pad, x) if self.horiz else (x, self.pad)
            r = self.base[y0:y0 + tl.h, x0:x0 + tl.w]
            im = tl.at(t)
            if self.pad: r[:] = self.black
            r[:] = over(r, im) if self.pad else im

    def window(self, off, n, t, speed=0.0):
        """n điểm ảnh của dải bắt đầu từ off (lẻ cũng được), nối vòng. speed: px mỗi khung, để nhoè chuyển động."""
        if self.live and t: self.draw(t)
        i = math.floor(off)
        f = off - i
        ix = np.arange(i, i + n + 1)
        w = np.take(self.base, ix % self.L, axis=1 if self.horiz else 0)
        if self.once:  # chạy một lượt: trước ảnh đầu và sau ảnh cuối để trống
            off = (ix < 0) | (ix >= self.L)
            if self.horiz: w[:, off] = 0
            else: w[off] = 0
        a, b = (w[:, :-1], w[:, 1:]) if self.horiz else (w[:-1], w[1:])
        out = cv2.addWeighted(a, 1 - f, b, f, 0) if f > 1e-3 else np.ascontiguousarray(a)
        k = int(abs(speed) * 0.45)
        return cv2.blur(out, (k, 1) if self.horiz else (1, k)) if k >= 3 else out


class Ctx:
    """Thời gian chung: pos(t) là số ô đã đi qua (số thực)."""

    def __init__(self, a, sh, n, total, beats):
        self.a, self.W, self.H, self.fps, self.n, self.total, self.beats = a, sh.W, sh.H, sh.fps, n, total, beats

    def pos(self, t):
        a = self.a
        if not a.step: return t / a.each
        k, (b0, b1) = self.beat(t)
        return k + e_io(clamp((t - b0) / min(0.45, (b1 - b0) * 0.8)))

    def beat(self, t):
        """(thứ tự nấc đang chạy, (lúc bắt đầu, lúc nấc sau bắt đầu)); trước phách đầu là -1."""
        k = int(np.searchsorted(self.beats, t + 1e-6)) - 1
        if k < 0: return -1, (self.beats[0] - self.a.each, self.beats[0])
        return k, (self.beats[k], self.beats[k + 1] if k + 1 < len(self.beats) else self.beats[k] + self.a.each)

    def offset(self, b, t, win, back=False):
        """Điểm đầu cửa sổ trên dải b. Đi hết n ô là đúng một vòng dải."""
        if b.once:
            k = clamp(t / self.total)
            return (b.L + win) * (1 - k if back else k) - win
        p = self.pos(t)
        if back: p = -p
        if not self.a.step: return b.L * p / len(b.tiles) + b.centers[0] - win / 2
        i, m = math.floor(p), len(b.tiles)
        at = lambda j: b.centers[j % m] + (j // m) * b.L  # noqa: E731
        return mix(at(i), at(i + 1), p - i) - win / 2

    def roll(self, b, t, win, back=False):
        o = self.offset(b, t, win, back)
        v = self.offset(b, t + 0.5 / self.fps, win, back) - self.offset(b, t - 0.5 / self.fps, win, back)
        return b.window(o, win, t, v)


def shade_edges(W, H, c0, c1, k=0.85):
    """Tối dần ở hai đầu theo chiều ngang: mặt nạ 0..255."""
    x = np.abs(np.linspace(-1, 1, W))
    return np.repeat((np.clip((x - c0) / (c1 - c0), 0, 1) ** 1.6 * 255 * k)[None], H, 0).astype(np.uint8)


# ---------------------------------------------------------------- các kiểu: trả [(tên lớp, hàm, đứng yên?)]
def belt(c):
    """Băng ảnh kín khung trôi ngang, hai mảng đen hình elip úp trên dưới như màn hình cong."""
    a, W, H = c.a, c.W, c.H
    th = round(min(H * (a.thick or (1 if W > H else 0.42)), W * 1.15))
    b = Belt(c, a.items, th, True, 0.004, 0, a.ratio or (4 / 3 if W > H else None))
    y0 = round(H * a.cy - th / 2)

    def photos(t):
        out = blank(W, H)
        w = c.roll(b, t, W, a.reverse)
        s0, s1 = max(0, -y0), min(th, H - y0)
        out[y0 + s0:y0 + s1] = w[s0:s1]
        return out

    def frame(t):
        yy, xx = np.arange(H)[:, None], (np.arange(W)[None] - (W - 1) / 2) / (W * 0.525)
        dip = a.curve * th * np.sqrt(np.clip(1 - xx ** 2, 0, 1))  # hai elip nằm ngang, sâu nhất ở giữa
        m = np.maximum(np.clip(y0 + dip - yy + 0.5, 0, 1), np.clip(yy - (y0 + th - 1 - dip) + 0.5, 0, 1))
        return S.solid((m * 255).astype(np.uint8), a.panel)
    return [("anh", photos, False), ("mep-cong", frame, True)]


def rise(c):
    """Dải ảnh viền phim mảnh trôi lên bên phải; bên trái là cột lời đổi màu theo lời hát và đĩa than quay."""
    a, W, H = c.a, c.W, c.H
    th = round(W * (a.thick or (0.52 if H > W else 0.47)))
    b = Belt(c, a.items, th, False, 0.11 if not a.holes else 0.05, 0.035, a.ratio or (None if H > W else 1.78), film="" if a.plain else True if a.holes else "thin")
    ang = a.angle or 0
    n = round(H / math.cos(math.radians(ang)) + th * abs(math.sin(math.radians(ang)))) + 8
    cx = W * (a.cx if a.cx is not None else 0.73 if H > W else 0.745)
    ls = [("dai-anh", lambda t: place(c.roll(b, t, n, a.reverse), W, H, cx, H / 2, 1, ang), False)]
    u, tall = min(H, W), H > W
    lx = W * 0.235 if tall else W * 0.21
    if a.lyrics: ls.append(("loi", S.lyric_column(c, lx, H * (0.32 if tall else 0.25), u * (0.075 if tall else 0.094), u * (0.034 if tall else 0.041), W * (0.38 if tall else 0.3), 1, 14 if tall else 7, a.accent), False))
    if a.disc: ls.append(("dia-than", S.disc(c, lx - u * 0.02 if tall else W * 0.425, H * (0.17 if tall else 0.18), u * (0.13 if tall else 0.105), a.items[0]), False))
    return ls


def bands(c):
    """Hai dải phim trôi ngược chiều nhau, kẹp trên và dưới clip chính (--bg)."""
    a, W, H = c.a, c.W, c.H
    if not a.bg: die("bands cần --bg là clip hoặc ảnh chính nằm giữa")
    th = round(H * (a.thick or (0.17 if H > W else 0.24)))
    half = len(a.items) // 2 if len(a.items) >= 8 else 0
    A = Belt(c, a.items, th, True, 0.05, 0.03, a.ratio, film=not a.plain)
    B = Belt(c, a.items[half:] + a.items[:half] if half else a.items[::-1], th, True, 0.05, 0.03, a.ratio, film=not a.plain)
    m = round(H * 0.035)

    def fn(b, y, back):
        def f(t):
            out = blank(W, H)
            out[y:y + th] = c.roll(b, t, W, back)
            return out
        return f
    return [("dai-tren", fn(A, m, a.reverse), False), ("dai-duoi", fn(B, H - m - th, not a.reverse), False)]


def wall(c):
    """Tường ảnh nhiều cột nghiêng 3D, cột chẵn lẻ trôi ngược chiều."""
    a, W, H = c.a, c.W, c.H
    try: rx, rz = (float(v) for v in a.tilt.split(","))
    except ValueError: die("--tilt cần hai số: ngả sau, xoay nghiêng. Ví dụ 38,-16")
    if not (0 <= rx <= 60 and abs(rz) <= 45): die("--tilt: ngả sau 0-60 độ, xoay nghiêng -45 đến 45 độ")
    n = a.cols or (3 if H > W else 5)
    if len(a.items) < n: die(f"wall {n} cột cần ít nhất {n} ảnh")
    cols = [a.items[i::n] for i in range(n)]
    most = max(map(len, cols))
    cols = [(q + [p for p in a.items if p not in q])[:max(most, min(4, len(a.items)))] for q in cols]  # cột nào cũng đủ ảnh như nhau
    # phẳng: canvas CW x CH, tâm trùng tâm khung; tính bằng cách chiếu ngược 4 góc khung hình lên mặt tường
    ax, az, f = math.radians(rx), math.radians(rz), 1.5 * max(W, H)
    Rx = np.array([[1, 0, 0], [0, math.cos(ax), -math.sin(ax)], [0, math.sin(ax), math.cos(ax)]])
    Rz = np.array([[math.cos(az), -math.sin(az), 0], [math.sin(az), math.cos(az), 0], [0, 0, 1]])
    R = Rx @ Rz
    P = np.array([[f, 0, W / 2], [0, f, H / 2], [0, 0, 1]]) @ np.column_stack([R[:, 0], R[:, 1], [0, 0, f]])
    corner = cv2.perspectiveTransform(np.float32([[[0, 0], [W, 0], [W, H], [0, H]]]), np.linalg.inv(P))[0]
    CH = math.ceil(np.abs(corner[:, 1]).max() * 2) + 8
    need = np.abs(corner[:, 0]).max() * 2
    gap = max(4, round(W * 0.02))
    tw = round((W * 1.06 - gap * (n - 1)) / n)
    m = n + 2 * math.ceil(max(0, need - W * 1.06) / 2 / (tw + gap))  # thêm cột hai bên cho kín góc
    CW = m * (tw + gap)
    edge = max(2, round(tw * 0.02)) if a.edge else 0
    belts = [Belt(c, q, tw, False, gap / tw, 0.05, a.ratio or 0.8, edge=edge) for q in cols]
    M = P @ np.array([[1, 0, -CW / 2 + 0.5], [0, 1, -CH / 2 + 0.5], [0, 0, 1.0]])
    extra = (m - n) // 2

    def fn(t):
        flat = blank(CW, CH)
        for j in range(m):
            i = (j - extra) % n
            o = c.offset(belts[i], t, CH, (j - extra) % 2 == 1) + (0.5 * tw if (j - extra) % 2 else 0) + (j - extra - i) / n * 0.37 * belts[i].L
            x = j * (tw + gap) + gap // 2
            flat[:, x:x + tw] = belts[i].window(o, CH, t)
        return cv2.warpPerspective(flat, M, (W, H), flags=cv2.INTER_LINEAR)

    def vignette(t):
        y, x = np.mgrid[-1:1:H * 1j, -1:1:W * 1j]
        k = np.clip((np.hypot(x * 0.8, y * 0.8) - 0.45) / 0.75, 0, 1) ** 1.5 * 200
        if a.text: k = np.maximum(k, 185 * np.exp(-((y - 2 * (0.5 if a.text_y is None else a.text_y) + 1) / 0.42) ** 2))  # tối phía sau tiêu đề cho dễ đọc
        k = k.astype(np.uint8)
        return np.dstack([np.zeros((H, W, 3), np.uint8), k])
    return [("tuong-anh", fn, False), ("toi-goc", vignette, True)]


def clock(c):
    """Người tách nền hiện dần quanh mặt đồng hồ, mỗi phách một người một số trắng to, lời gõ ở giữa, rồi ảnh lớn đổi theo phách."""
    a, W, H = c.a, c.W, c.H
    n = len(a.items)
    if not 4 <= n <= 12: die(f"clock cần 4 đến 12 ảnh, đang có {n}")
    u = min(W, H)
    rx, ry = (u * 0.385, min(u * 0.385 * 1.35, H * 0.4)) if H > W else (u * 0.385 * 1.25, u * 0.385)
    d = round(min(u * 0.25, 2 * math.pi * (rx + ry) / 2 / n * 1.12))
    cy = H * a.cy
    ims = []
    for p in a.items:
        cut = is_photo(p) and load(p)[..., 3].min() < 128
        if cut:  # ảnh đã tách nền: giữ dáng, không cắt tròn
            im = load(p)
            ys, xs = np.nonzero(im[..., 3] > 8)
            im = im[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
            k = d / max(im.shape[:2])
            im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
            ims.append((lambda t, im=im: im))
        else:
            e = round(d * 0.86)
            ims.append(Tile(c, p, e, e, e // 2, max(2, round(d * 0.03))).at)
    tag = [S.write(str(12 if n == 12 and i == 11 else i + 1), a.font_number, d * 0.36, "#FFFFFF", shadow=0.55) for i in range(n)]
    off = 1 if n == 12 else 0  # đủ 12 ảnh thì số 1 ở vị trí 1 giờ như đồng hồ thật

    def paste(out, im, x, y, k, al=1.0):
        s = math.ceil(max(im.shape[:2]) * max(k, 0.01)) + 4
        X, Y = math.floor(x - s / 2), math.floor(y - s / 2)
        x0, y0, x1, y1 = max(0, X), max(0, Y), min(W, X + s), min(H, Y + s)
        if x1 <= x0 or y1 <= y0: return
        p = fade(place(im, s, s, x - X, y - Y, k), al)[y0 - Y:y1 - Y, x0 - X:x1 - X]
        out[y0:y1, x0:x1] = over(out[y0:y1, x0:x1], p)

    def turn(t):  # --turn: đủ ảnh rồi mỗi phách cả vòng nhích một nấc
        k, (b0, b1) = c.beat(t)
        return 0.0 if k < n or not a.turn else min(a.turn, k - n + e_back(clamp((t - b0) / min(0.35, (b1 - b0) * 0.7))))

    def ang(i, t): return math.radians((i + off + turn(t)) * 360 / n - 90)

    def ring(t):
        out = blank(W, H)
        k, _ = c.beat(t)
        spots = [(W / 2 + rx * math.cos(ang(i, t)), cy + ry * math.sin(ang(i, t))) for i in range(min(n, k + 1))]
        for i, (x, y) in enumerate(spots):
            p = clamp((t - c.beats[i]) / 0.2)
            paste(out, ims[i](t), x, y, 0.8 + 0.2 * e_back(p), clamp(p * 3))
        for i, (x, y) in enumerate(spots):  # số to đè lên người, lệch về tâm
            p = clamp((t - c.beats[i] - 0.05) / 0.2)
            if p > 0: paste(out, tag[i], x + (W / 2 - x) * 0.08, y + d * 0.16, 0.8 + 0.2 * e_back(p), p)
        return out

    def hand(t):
        k, (b0, b1) = c.beat(t)
        if k < 0: return blank(W, H)
        i = min(k, n - 1)
        th = ang(mix(max(0, i - 1), i, e_back(clamp((t - b0) / min(0.3, (b1 - b0) * 0.7)))) if k < n else n - 1, t)
        m = np.zeros((H * 2, W * 2), np.uint8)
        p = lambda r: (round((W / 2 + r * rx * math.cos(th)) * 32), round((cy + r * ry * math.sin(th)) * 32))  # noqa: E731
        cv2.line(m, p(-0.08), p(0.52), 255, max(2, round(u * 0.009)), cv2.LINE_AA, 4)
        cv2.circle(m, p(0), round(u * 0.013 * 32), 255, -1, cv2.LINE_AA, 4)
        return S.solid(cv2.convertScaleAbs(cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA), alpha=clamp((t - c.beats[0]) / 0.2)), "#FFFFFF")
    ls = [("nguoi", ring, False)] + ([("kim", hand, False)] if a.hand else [])
    if a.text:  # lời gõ từng chữ ở giữa vòng
        tx = a.text.replace("|", " ")
        size = u * 0.062
        f = ImageFont.truetype(a.font_number, round(size))
        while f.getlength(tx) > rx * 1.25: f = ImageFont.truetype(a.font_number, f.size - 1)
        steps = []
        for m in range(len(tx) + 1):
            im = Image.new("RGBA", (round(rx * 1.4), round(size * 2.4)), (255, 255, 255, 0))
            ImageDraw.Draw(im).text(((im.width - f.getlength(tx)) / 2, im.height / 2), tx[:m], font=f, fill="#FFFFFF", anchor="lm")
            q = from_pil(im)
            sh = cv2.convertScaleAbs(cv2.GaussianBlur(q[..., 3], (0, 0), size * 0.06), alpha=0.6)
            steps.append(over(S.solid(sh, "#000000"), q))
        t0, t1 = c.beats[min(3, n - 1)], c.beats[n - 1]

        def typed(t):
            out = blank(W, H)
            S.stick(out, steps[round(seg(t, t0, max(t0 + 0.5, t1)) * len(tx))], W / 2, H * (a.text_y or a.cy))
            return out
        ls.append(("loi-go", typed, False))
    if a.after:
        big = [Clip(p, W, H, c.fps, 0, 3, a.focus) for p in a.after]
        t2, hold = c.after, c.hold

        def album(t):
            k = math.floor((t - t2) / hold + 1e-6)
            if k < 0: return blank(W, H)
            k = min(k, len(big) - 1)
            im = big[k].at(t - t2 - k * hold).copy()
            im[..., :3] = cv2.convertScaleAbs(im[..., :3], alpha=1 - seg(t, c.total - 0.6, c.total - 0.05))
            return im
        ls.append(("anh-lon", album, False))
    return ls


MODES = {"belt": belt, "rise": rise, "hall": S.hall, "cinema": lambda c: S.cinema(c, Belt), "water": lambda c: S.water(c, Belt), "bands": bands, "wall": wall, "clock": clock}
EACH = {"belt": 1.6, "rise": 1.7, "hall": 0.24, "cinema": 1.1, "water": 1.0, "bands": 1.2, "wall": 1.6, "clock": 0.5}


# ---------------------------------------------------------------- lớp phủ
def sparkle(c, y0, y1):
    """Bụi sáng li ti nhấp nháy, lác đác hạt to có bốn cánh, lặp kín theo độ dài video."""
    r, W, H, u = np.random.default_rng(c.a.seed), c.W, c.H, min(c.W, c.H)
    s = round(u * 0.05) * 2 + 1
    y, x = np.mgrid[-1:1:s * 1j, -1:1:s * 1j]
    g = np.exp(-np.abs(x) * 26 - np.abs(y) * 5) + np.exp(-np.abs(y) * 26 - np.abs(x) * 5) + np.exp(-(x * x + y * y) * 60)
    star = cv2.merge([(np.clip(g, 0, 1) * np.clip(1.4 - 1.4 * np.maximum(np.abs(x), np.abs(y)), 0, 1) * 255).astype(np.uint8)] * 4)
    pts = [(r.uniform(0.03, 0.97) * W, r.uniform(y0, y1) * H, 0.12 + 0.6 * r.random() ** 4, r.uniform(0, c.total), r.uniform(0.5, 1.1)) for _ in range(max(16, round(c.total * 22)))]

    def fn(t):
        out = blank(W, H)
        for px, py, z, t0, d in pts:
            p = ((t - t0) % c.total) / d
            if p >= 1: continue
            k = math.sin(math.pi * p)
            n = s + 4
            X, Y = round(px - n / 2), round(py - n / 2)
            a, b, e, f = max(0, X), max(0, Y), min(W, X + n), min(H, Y + n)
            if e <= a or f <= b: continue
            out[b:f, a:e] = cv2.add(out[b:f, a:e], fade(place(star, n, n, n / 2, n / 2, z * (0.4 + 0.6 * k)), k)[b - Y:f - Y, a - X:e - X])
        return out
    return fn


def old_film(c):
    """Phim cũ: ám nâu, tối góc, bụi, xước dọc, nhấp nháy 12 lần mỗi giây."""
    W, H, u = c.W, c.H, min(c.W, c.H)
    y, x = np.mgrid[-1:1:H * 1j, -1:1:W * 1j]
    vig = np.clip((np.hypot(x, y) - 0.6) / 0.85, 0, 1) ** 1.6
    last = [None, None]

    def fn(t):
        k = int(t * 12 + 1e-6)
        if last[0] == k: return last[1]
        r = np.random.default_rng(c.a.seed * 1000 + k)
        al = np.clip(0.13 + vig * 0.6 + r.uniform(-0.025, 0.025), 0, 1).astype(np.float32)
        out = np.dstack([al * v for v in (66, 38, 14)] + [al * 255])
        d, l = np.zeros((H, W), np.uint8), np.zeros((H, W), np.uint8)
        for _ in range(r.integers(4, 12)): cv2.circle(d if r.random() < 0.6 else l, (int(r.integers(W)), int(r.integers(H))), int(r.integers(1, max(2, u // 260) + 1)), int(r.integers(90, 200)), -1, cv2.LINE_AA)
        if r.random() < 0.5:  # sợi tóc
            p = np.cumsum(r.normal(0, u * 0.012, (9, 2)), 0) + (r.uniform(0, W), r.uniform(0, H))
            cv2.polylines(d, [p.astype(np.int32)], False, 150, 1, cv2.LINE_AA)
        for j in range(2):  # vết xước dọc trôi chậm
            q = np.random.default_rng(c.a.seed * 77 + j + k // 9 * 5)
            x0 = int(q.uniform(0, W) + r.normal(0, 1.5))
            if q.random() < 0.6: cv2.line(l, (x0, 0), (x0 + int(q.uniform(-4, 4)), H), int(r.integers(30, 80)), 1, cv2.LINE_AA)
        d, l = d[..., None] / 255.0, l[..., None] / 255.0
        out = out * (1 - d) + np.array([10, 8, 6, 255]) * d
        out = out * (1 - l) + np.array([245, 235, 215, 255]) * l
        last[:] = k, np.clip(out, 0, 255).astype(np.uint8)
        return last[1]
    return fn


def background(c):
    """Cảnh nền: --bg clip/ ảnh/ mã màu; bỏ trống thì ảnh đầu tiên làm mờ và tối (belt, wall: màu --panel)."""
    a, W, H = c.a, c.W, c.H
    if a.mode in ("hall", "cinema") or (a.mode == "rise" and not a.bg):
        im = blank(W, H, a.bg if (a.bg or "").startswith("#") else a.panel)
        return Layer("nen", 0, c.total, lambda t: im, still=True)
    if a.bg and not a.bg.startswith("#"):
        if is_photo(a.bg):
            im = Clip(a.bg, W, H, c.fps, 0, None, a.focus).at(0)
            return Layer("nen", 0, c.total, lambda t: im, still=True)
        ln = media_dur(a.bg) - a.start
        if ln < c.total - 0.05: die(f"--bg từ giây {a.start:g} còn {max(0, ln):.1f}s, cần {c.total:.1f}s. Ghi --dur {max(1, math.floor(ln * 10) / 10):g} hoặc giảm --each")
        v = Clip(a.bg, W, H, c.fps, a.start, c.total, a.focus)
        return Layer("nen", 0, c.total, v.at, src=a.bg, src_in=a.start)
    if a.bg or a.mode in ("belt", "wall", "water"): im = blank(W, H, a.bg or a.panel)
    else:
        im = Clip(a.items[0], W, H, c.fps, 0, 1, a.focus).at(0)
        im = cv2.convertScaleAbs(cv2.GaussianBlur(im, (0, 0), min(W, H) * 0.09), alpha=0.38)
        im[..., 3] = 255
    return Layer("nen", 0, c.total, lambda t: im, still=True)


def has_audio(p):
    return bool(run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", p]).strip())


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("mode", choices=[*MODES, "list"])
    p.add_argument("items", nargs="*", help="ảnh và clip theo thứ tự xuất hiện")
    common(p)
    p.add_argument("--bg", help="nền: clip, ảnh hoặc mã màu #RRGGBB; bands bắt buộc có")
    p.add_argument("--start", type=float, default=0, help="lấy clip nền từ giây thứ mấy")
    p.add_argument("--each", type=float, help="giây mỗi ô (clock: giây mỗi ảnh khi không có nhạc)")
    p.add_argument("--dur", type=float, help="tổng số giây; bỏ trống là đúng một vòng, lặp kín")
    p.add_argument("--enter", action="store_true", help="belt, rise, bands, cinema, water: ảnh đi từ ngoài khung vào rồi ra hết, không lặp vòng")
    p.add_argument("--lyrics", help="rise, cinema: lời bài hát .srt, .lrc hoặc .txt")
    p.add_argument("--disc", action="store_true", help="rise: đĩa than quay cạnh lời")
    p.add_argument("--holes", action="store_true", help="rise: viền phim đục lỗ thay vì viền mảnh vạch cam")
    p.add_argument("--logo", help="hall: PNG ở giữa; không có thì dùng --text")
    p.add_argument("--tint", help="hall: màu từng ảnh, cách nhau dấu phẩy; none để giữ màu gốc")
    p.add_argument("--no-flash", dest="flash", action="store_false", help="hall: bỏ loé trắng cuối")
    p.add_argument("--wave", default="#3FA0FF", help="cinema: màu sóng hạt; water: màu khói")
    p.add_argument("--night", type=float, default=0, help="water: ám đêm tím xanh cho ảnh sáng, 0-1")
    p.add_argument("--after", nargs="+", default=[], help="clock: ảnh lớn kín khung đổi theo phách sau khi đủ vòng")
    p.add_argument("--sub", default="", help="belt: dòng chữ nhỏ ở mép dưới, | để xuống dòng")
    p.add_argument("--step", action="store_true", help="belt, rise, bands: đi từng nấc rồi dừng, thay vì trôi đều")
    p.add_argument("--beats", type=int, help="mỗi nấc mấy phách khi có nhạc; mặc định 2, clock 1")
    p.add_argument("--reverse", action="store_true", help="đổi chiều trôi")
    p.add_argument("--thick", type=float, help="bề dày dải theo khung: 0.1-0.9")
    p.add_argument("--ratio", type=float, help="ép mọi ô cùng tỉ lệ rộng/cao, ví dụ 0.8; bỏ trống giữ tỉ lệ ảnh (wall: 0.8)")
    p.add_argument("--curve", type=float, default=0.17, help="belt: độ cong mép, 0 là thẳng, tới 0.3")
    p.add_argument("--cols", type=int, help="wall: số cột nhìn thấy")
    p.add_argument("--tilt", default="38,-16", help="wall: ngả sau, xoay nghiêng (độ)")
    p.add_argument("--angle", type=float, help="rise: độ nghiêng dải")
    p.add_argument("--cx", type=float, help="rise: tâm dải theo chiều ngang, 0-1")
    p.add_argument("--cy", type=float, default=0.5, help="belt, clock: tâm theo chiều cao, 0-1; water: chân tường")
    p.add_argument("--plain", action="store_true", help="rise, bands: bỏ viền phim đục lỗ")
    p.add_argument("--no-edge", dest="edge", action="store_false", help="wall: bỏ viền ảnh")
    p.add_argument("--hand", action="store_true", help="clock: thêm kim")
    p.add_argument("--turn", type=int, default=0, help="clock: đủ ảnh rồi quay thêm mấy nấc")
    p.add_argument("--text", default="", help="tiêu đề, là chữ sửa được trong CapCut; dấu | để xuống dòng")
    p.add_argument("--text-y", type=float, help="tiêu đề ở đâu theo chiều cao, 0-1")
    p.add_argument("--text-size", type=float, help="cỡ chữ CapCut")
    p.add_argument("--sparkle", action="store_true", help="thêm lớp đốm sáng nhấp nháy")
    p.add_argument("--old", action="store_true", help="thêm lớp phim cũ")
    p.add_argument("--panel", default="#000000", help="màu nền đen của belt, rise, wall, hall")
    p.add_argument("--border", default="#FFFFFF", help="wall, clock: màu viền ảnh")
    p.add_argument("--accent", default="#1FA98C", help="rise: màu chữ đang hát")
    p.add_argument("--color", default="#FFFFFF", help="màu tiêu đề")
    p.add_argument("--font", default=FONT)
    p.add_argument("--font-lyric", default="C:/Windows/Fonts/segoeui.ttf", help="font các câu lời chưa hát")
    p.add_argument("--font-number", default=SERIF, help="font có chân: số của clock, chữ của belt")
    p.add_argument("--focus", type=float, default=0.4, help="cắt ảnh: 0 giữ phần trên, 1 giữ phần dưới")
    p.add_argument("--music", help="nhạc nền; --step và clock đi theo phách")
    p.add_argument("--music-in", type=float, default=0)
    p.add_argument("--bpm", type=float, help="ghi tay khi dò sai")
    p.add_argument("--seed", type=int, default=3)
    a = p.parse_args()
    if a.mode == "list":
        for k, f in MODES.items(): print(f"{k:<8}{({'cinema': S.cinema, 'water': S.water}.get(k, f)).__doc__.splitlines()[0]}")
        return
    need = 4 if a.mode in ("clock", "hall") else 3
    if not Path(a.font_lyric).is_file(): a.font_lyric = a.font
    if len(a.items) < need: die(f"{a.mode} cần ít nhất {need} ảnh hoặc clip, đang có {len(a.items)}")
    for f in [*a.items, *([a.bg] if a.bg and not a.bg.startswith("#") else []), *([a.music] if a.music else []), *([a.logo] if a.logo else []), *a.after, a.font, a.font_number]:
        if not Path(f).is_file(): die(f"không thấy tệp {f}")
    for k, lo, hi in (("thick", 0.1, 0.9), ("ratio", 0.3, 3), ("curve", 0, 0.3), ("cols", 2, 8), ("cx", 0, 1), ("cy", 0.1, 0.9), ("angle", -30, 30), ("focus", 0, 1), ("each", 0.15, 20), ("beats", 1, 16), ("turn", 0, 60), ("text_y", 0, 1), ("night", 0, 1)):
        v = getattr(a, k)
        if v is not None and not lo <= v <= hi: die(f"--{k.replace('_', '-')} từ {lo} đến {hi}")
    if a.step and (a.enter or a.mode in ("wall", "hall", "cinema", "water")): die("--step chỉ cho belt, rise, bands và không đi cùng --enter")
    if a.enter and a.mode in ("wall", "hall", "clock"): die("--enter chỉ cho belt, rise, bands, cinema, water")
    if a.mode == "hall" and a.music and not a.each: a.each = 30 / (a.bpm or detect_beats(a.music, a.music_in)[0])  # mỗi nửa phách một tấm
    a.step = a.step or a.mode == "clock"
    sh = show_from(a, f"bang anh {a.mode}")
    n, beats = len(a.items), None
    a.each = a.each or EACH[a.mode]
    if a.step:
        if a.music or a.bpm:
            m = a.beats or (1 if a.mode == "clock" else 2)
            if a.bpm: per, first = 60 / a.bpm, 0.0
            else:
                bpm, bs, *_ = detect_beats(a.music, a.music_in)
                per, first = 60 / bpm, bs[0] if bs else 0.0
                print(f"  nhạc {bpm:.1f} BPM, mỗi nấc {m} phách = {per * m:.2f}s")
            a.each = per * m
        else: first = 0.0
        if a.mode == "clock" and first < 0.12: first += a.each if a.music else 0.2  # chừa một nhịp trống trước ảnh đầu
        beats = [first + i * a.each for i in range(2000)]
        if a.each < 0.33: print(f"  cảnh báo: mỗi nấc {a.each:.2f}s, đổi trên 3 lần mỗi giây dễ gây khó chịu. Dùng --beats 2")
    if a.dur: total = a.dur
    elif a.mode == "clock":
        total = beats[n + max(a.turn, 4)]
        if a.after: total += len(a.after) * 2 * a.each
    elif a.mode == "hall": total = a.each * (n + 1.5) + 0.55 + 1.35
    elif a.enter: total = a.each * (n + (2.2 if a.mode == "rise" else 1.2 if a.mode == "belt" else (2.2 if sh.W > sh.H * 1.3 else 1.9 if sh.W > sh.H * .8 else 1.4) if a.mode == "water" else 4))
    elif a.step: total = n * a.each
    elif a.mode == "wall": total = a.each * max(math.ceil(n / (a.cols or (3 if sh.H > sh.W else 5))), min(4, n))
    else: total = n * a.each
    total = max(1, round(total * sh.fps)) / sh.fps
    if total < 1: die("video cần ít nhất 1 giây")
    if not a.step and not a.dur and not a.enter and a.mode != "hall":  # khớp đúng số khung để vòng lặp khít
        k = max(math.ceil(n / (a.cols or (3 if sh.H > sh.W else 5))), min(4, n)) if a.mode == "wall" else n
        a.each = total / k
    c = Ctx(a, sh, n, total, beats)
    if a.mode == "clock": c.hold, c.after = 2 * a.each, total - len(a.after) * 2 * a.each
    if a.mode == "clock" and a.after and c.after < beats[n - 1] + 0.2: die("--dur quá ngắn cho vòng ảnh cộng --after")
    sh.scenes.append(background(c))
    for name, fn, still in MODES[a.mode](c): sh.overlays.append(Layer(name, 0, total, fn, still=still))
    if a.sparkle: sh.overlays.append(Layer("lap-lanh", 0, total, sparkle(c, *((0.02, 0.98) if a.mode == "belt" else (0.05, 0.95)))))
    if a.old: sh.overlays.append(Layer("phim-cu", 0, total, old_film(c)))
    if a.mode == "belt" and (a.text or a.sub):  # chữ nằm trong hai mảng elip đen: dòng đầu nhỏ, dòng sau to
        th = 1 if sh.W > sh.H else min(0.42 if not a.thick else a.thick, sh.W * 1.15 / sh.H)
        if a.thick and sh.W > sh.H: th = a.thick
        top, low, g = a.cy - th / 2 + a.curve * th * 0.5, a.cy + th / 2 - a.curve * th * 0.45, 0.052 if sh.W > sh.H else 0.034
        size = a.text_size or (4.6 if sh.W > sh.H else 9)
        if sh.W < sh.H: top, low = top - 0.035, low + 0.03
        q = a.text.split("|") if a.text else []
        for i, x in enumerate(q): sh.texts.append({"text": x, "start": 0, "duration": total, "x": 0.5, "y": (a.text_y or top) + (i - (len(q) - 1) / 2) * g * 1.1, "size": size * (1.35 if i and i == len(q) - 1 else 0.85 if len(q) > 1 else 1.2), "width": 0.6, "color": a.color, "font": a.font_number})
        if a.sub: sh.texts.append({"text": a.sub.replace("|", "\n"), "start": 0, "duration": total, "x": 0.5, "y": low, "size": size * 0.62, "width": 0.6, "color": a.color, "font": a.font_number})
    elif a.text and a.mode not in ("clock", "hall"):
        y = a.text_y if a.text_y is not None else {"rise": 0.92, "bands": 0.5, "wall": 0.5, "cinema": 0.92, "water": 0.76}[a.mode]
        sh.texts.append({"text": a.text.replace("|", "\n"), "start": 0, "duration": total, "x": 0.5, "y": y, "size": a.text_size or (20 if a.mode == "wall" else 14), "width": 0.86, "color": a.color, "font": a.font})
    if a.music:
        have = media_dur(a.music) - a.music_in
        if have < total: print(f"  cảnh báo: nhạc còn {have:.1f}s, video dài {total:.1f}s")
        sh.audio.append({"src": a.music, "start": 0, "in": a.music_in, "duration": min(total, have), "fade_out": min(0.8, total / 4)})
    own = not a.music and (bool(sh.scenes[0].src) or (a.mode == "cinema" and not is_photo(a.bg))) and has_audio(a.bg)
    cap, a.capcut = a.capcut, None
    if own: sh.audio.append({"src": a.bg, "start": 0, "in": a.start, "duration": total})
    deliver(sh, a)
    if cap:
        inside = own and bool(sh.scenes[0].src)
        if inside: sh.audio = []  # tiếng nằm ngay trong clip gốc
        sh.capcut(cap)
        if inside:
            f = Path(cap) / "spec.json"
            spec = json.loads(f.read_text("utf-8"))
            spec["scenes"][0]["volume"] = 1
            f.write_text(json.dumps(spec, ensure_ascii=False, indent=1), "utf-8")


if __name__ == "__main__":
    main()
