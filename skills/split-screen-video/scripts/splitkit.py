"""Chia màn hình: so sánh trước sau, nhiều ô cùng lúc, cặp ảnh theo phách, khung nhỏ góc màn hình.

    python splitkit.py list
    python splitkit.py compare truoc.mp4 sau.mp4 --labels "TRƯỚC|SAU" --out so-sanh.mp4
    python splitkit.py panels a.mp4 b.mp4 c.mp4 --music nhac.mp3 --slant 8 --hero 2 --out ba-o.mp4
    python splitkit.py duo anh1.jpg anh2.jpg anh3.jpg anh4.jpg --music nhac.mp3 --size 1920x1080 --out cap-anh.mp4
    python splitkit.py pip man-hinh.mp4 mat.mp4 --shape circle --swap 4,8 --capcut du-an

Mỗi ô là một lớp trong suốt riêng, tắt hoặc đổi được trong CapCut. Mọi clip chạy cùng một mốc giờ.
"""
import argparse
import math
import subprocess
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parents[2] / "capcut-draft" / "scripts"
if not (KIT / "layerkit.py").is_file():
    sys.exit(f"LỖI: cần skill capcut-draft cạnh skill này ({KIT / 'layerkit.py'})")
sys.path.insert(0, str(KIT))
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
from layerkit import cv2  # noqa: E402  (báo cách cài nếu thiếu)
from layerkit import (FONT, IMG, Clip, Layer, blank, blur_time, clamp, common, deliver, detect_beats, die, e_back, e_expo, e_io,  # noqa: E402
                      fade, load, media_dur, mix, over, rgb, run, seg, show_from)


SERIF = "C:/Windows/Fonts/times.ttf"


def is_photo(p): return Path(p).suffix.lower() in IMG


def has_audio(p):
    return not is_photo(p) and bool(run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", p]).strip())


def dims(p, start):
    """Cỡ khung nhìn thấy (đã xoay đúng chiều với clip quay dọc)."""
    if is_photo(p):
        h, w = load(p).shape[:2]
        return w, h
    raw = run(["ffmpeg", "-v", "error", "-ss", start, "-i", p, "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"])
    if len(raw) < 24: die(f"{Path(p).name}: không đọc được khung hình nào từ giây {start:g}")
    return int.from_bytes(raw[16:20], "big"), int.from_bytes(raw[20:24], "big")


class Src:
    """Một clip hoặc ảnh giữ nguyên tỉ lệ, nạp vừa đủ nét cho ô lớn nhất nó phải lấp."""

    def __init__(self, c, i, boxes):
        a, p = c.a, c.a.files[i]
        self.w0, self.h0 = dims(p, a.starts[i])
        k = max(max(w / self.w0, h / self.h0) for w, h in boxes)
        if k > 1.6: print(f"  cảnh báo: {Path(p).name} nhỏ ({self.w0}x{self.h0}), phóng {k:.1f} lần sẽ mờ")
        self.w, self.h = math.ceil(self.w0 * k / 2) * 2, math.ceil(self.h0 * k / 2) * 2
        self.fx, self.fy = a.focus_x[i], a.focus[i]
        self.clip = Clip(p, self.w, self.h, c.fps, a.starts[i], None if is_photo(p) else c.total, 0.5)

    def fill(self, W, H, x, y, w, h, t, zoom=1.0, flip=False):
        """Ảnh W x H, trong đó khung (x, y, w, h) được nguồn này lấp kín."""
        im = self.clip.at(t)
        s = max(w / self.w, h / self.h) * zoom
        while s < 0.5:
            im = cv2.resize(im, (im.shape[1] // 2, im.shape[0] // 2), interpolation=cv2.INTER_AREA)
            s *= 2
        ih, iw = im.shape[:2]
        tx, ty = x + (w - iw * s) * self.fx, y + (h - ih * s) * self.fy
        M = np.float32([[-s, 0, tx + iw * s], [0, s, ty]] if flip else [[s, 0, tx], [0, s, ty]])
        return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


class Ctx:
    def __init__(self, a, sh, total, steps):
        self.a, self.sh, self.total, self.steps = a, sh, total, steps
        self.W, self.H, self.fps, self.u = sh.W, sh.H, sh.fps, min(sh.W, sh.H)
        self.n = len(a.files)
        self.lead = 0.0

    def base(self, i):
        """Clip thứ i làm cảnh nền kín khung; dùng thẳng tệp gốc khi không cắt lệch."""
        a, p = self.a, self.a.files[i]
        clip = Clip(p, self.W, self.H, self.fps, a.starts[i], None if is_photo(p) else self.total, a.focus[i])
        raw = is_photo(p) or a.focus[i] != 0.5
        self.sh.scenes.append(Layer("canh", 0, self.total, clip.at, src=None if raw else p, src_in=a.starts[i], still=is_photo(p)))
        return clip

    def label(self, text, start, end, x, y, width, size=None):
        if text.strip() and end - start > 0.2:
            a = self.a
            self.sh.texts.append({"text": text.strip(), "start": self.sh.snap(start), "duration": self.sh.snap(end - start), "x": x, "y": y,
                                  "size": size or a.text_size, "width": width, "color": a.color, "font": a.font})


# ---------------------------------------------------------------- hình khung
def curve(q, r):
    """Đa giác 4 góc bo tròn r px; ô vuông bo hết cỡ thành hình tròn."""
    q = np.asarray(q, np.float64)
    if r < 0.5: return q
    out, s = [], np.linspace(0, 1, 14)[:, None]
    for i in range(4):
        p, a, b = q[i], q[i - 1] - q[i], q[(i + 1) % 4] - q[i]
        la, lb = np.hypot(*a), np.hypot(*b)
        k = min(r, la / 2, lb / 2)
        a, b = p + a / la * k, p + b / lb * k
        c, d = a + (p - a) * 0.5523, b + (p - b) * 0.5523
        out.append((1 - s) ** 3 * a + 3 * (1 - s) ** 2 * s * c + 3 * (1 - s) * s * s * d + s ** 3 * b)
    return np.concatenate(out)


def mask(W, H, pts):
    m = np.zeros((H, W), np.uint8)
    cv2.fillPoly(m, [np.round((np.asarray(pts) - 0.5) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    return m


def cell(c, src, q, t, r=0.0, zoom=1.0, flip=False, border=0.0, shadow=False):
    """Một ô: nguồn lấp trong tứ giác q, bo góc, viền, bóng."""
    q = np.asarray(q, np.float64)
    (x0, y0), (x1, y1) = q.min(0), q.max(0)
    if x1 <= 0 or y1 <= 0 or x0 >= c.W or y0 >= c.H or x1 - x0 < 2 or y1 - y0 < 2: return blank(c.W, c.H)
    pts = curve(q, r)
    m = mask(c.W, c.H, pts)
    out = cv2.multiply(src.fill(c.W, c.H, x0, y0, x1 - x0, y1 - y0, t, zoom, flip), cv2.merge([m] * 4), scale=1 / 255)
    if border > 0.5:
        e = np.zeros((c.H, c.W), np.uint8)
        cv2.polylines(e, [np.round((pts - 0.5) * 16).astype(np.int32)], True, 255, max(1, round(border)), cv2.LINE_AA, 4)
        out = over(out, cv2.merge([*(cv2.convertScaleAbs(e, alpha=v / 255) for v in rgb(c.a.accent)), e]))
    if shadow:
        h, w = c.H // 4, c.W // 4
        s = cv2.GaussianBlur(cv2.resize(cv2.warpAffine(m, np.float32([[1, 0, 0], [0, 1, c.u * 0.012]]), (c.W, c.H)), (w, h)), (0, 0), c.u * 0.006)
        s = cv2.convertScaleAbs(cv2.resize(s, (c.W, c.H)), alpha=0.5)
        z = np.zeros_like(s)
        out = over(cv2.merge([z, z, z, s]), out)
    return out


def layout(c):
    """Chia khung thành các hàng, mỗi hàng một số ô; trả tứ giác từng ô theo thứ tự đọc."""
    a, n, W, H = c.a, c.n, c.W, c.H
    if a.rows:
        try: rows = [int(v) for v in a.rows.split(",")]
        except ValueError: rows = []
        if sum(rows) != n or min(rows, default=0) < 1: die(f"--rows cần tổng bằng số clip ({n}), ví dụ --rows {'2,' * (n // 2)}{n % 2 or ''}".rstrip(","))
    elif H > W: rows = {2: [1, 1], 3: [1, 1, 1], 4: [2, 2], 5: [2, 1, 2], 6: [2, 2, 2]}[n]
    else: rows = {2: [2], 3: [3], 4: [2, 2], 5: [3, 2], 6: [3, 3]}[n]
    g, mg = c.u * a.gap, c.u * a.margin
    tan = math.tan(math.radians(a.slant))
    if a.slant and max(rows) > 1 and len(rows) > 1: die("--slant chỉ dùng khi các ô xếp một hàng hoặc một cột")
    out, R = [], len(rows)
    ch = (H - 2 * mg - g * (R - 1)) / R
    for j, k in enumerate(rows):
        cw = (W - 2 * mg - g * (k - 1)) / k
        for i in range(k):
            x0, y0 = mg + i * (cw + g), mg + j * (ch + g)
            x1, y1 = x0 + cw, y0 + ch
            q = np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1]])
            if a.slant and R == 1:  # vách đứng nghiêng
                if i: q[[0, 3], 0] += np.array([H / 2 - y0, H / 2 - y1]) * tan
                if i < k - 1: q[[1, 2], 0] += np.array([H / 2 - y0, H / 2 - y1]) * tan
            elif a.slant:  # vách ngang nghiêng
                if j: q[[0, 1], 1] += np.array([W / 2 - x0, W / 2 - x1]) * tan
                if j < R - 1: q[[2, 3], 1] += np.array([W / 2 - x1, W / 2 - x0]) * tan
            if (q[2] - q[0]).min() < c.u * 0.05 or (q[1, 0] - q[3, 0]) < c.u * 0.05 or q[3, 1] - q[1, 1] < c.u * 0.05: die("ô bị ép quá nhỏ: giảm --slant, --gap, --margin")
            out.append((q, i, j))
    return out


def box(q): return tuple((np.max(q, 0) - np.min(q, 0)).tolist())


def grain(c, k=0.028):
    r = np.random.default_rng(5)
    g = [cv2.resize(r.integers(0, 2, (c.H // 2, c.W // 2), np.uint8) * 255, (c.W, c.H), interpolation=cv2.INTER_LINEAR) for _ in range(6)]
    g = [cv2.convertScaleAbs(m, alpha=k) for m in g]
    g = [cv2.merge([m] * 4) for m in g]
    return lambda t: g[int(t * 12) % 6]


def glow_text(c, text, x, y, size):
    """Chữ nhỏ có chân, phát sáng, vệt loé mảnh ngang dọc rất nhạt."""
    f = ImageFont.truetype(c.a.font if c.a.font != FONT or not Path(SERIF).is_file() else SERIF, max(8, round(size)))
    m = Image.new("L", (c.W, c.H), 0)
    ImageDraw.Draw(m).text((x, y), text, font=f, fill=255, anchor="mm")
    m = np.array(m)
    s = m[::4, ::4]
    up = lambda q, k: cv2.convertScaleAbs(cv2.resize(q, (c.W, c.H)), alpha=k)  # noqa: E731
    halo = up(cv2.GaussianBlur(s, (0, 0), size * 0.09), 1.0)
    side = up(cv2.GaussianBlur(s, (0, 0), sigmaX=size * 0.45, sigmaY=size * 0.05), 1.1)
    rays = cv2.max(up(cv2.GaussianBlur(s, (0, 0), sigmaX=size * 1.6, sigmaY=size * 0.5), 0.35), up(cv2.GaussianBlur(s, (0, 0), sigmaX=size * 0.4, sigmaY=size * 2.2), 0.3))
    out = blank(c.W, c.H)
    for q in (rays, side, halo, m): out = over(out, cv2.merge([q] * 4))
    return out


# ---------------------------------------------------------------- các kiểu
def compare(c):
    """So sánh trước sau: thanh kéo quét ngang, lắc qua lại rồi mở hết phần sau."""
    a, W, H, T = c.a, c.W, c.H, c.total
    if c.n != 2: die("compare cần đúng 2 tệp: trước rồi sau")
    c.base(0)
    b = Src(c, 1, [(W, H)])
    ax = int(a.vertical)
    L = H if a.vertical else W
    tan = math.tan(math.radians(a.slant)) * (W if a.vertical else H) / 2
    far = 1 + abs(tan) / L + 0.03
    keys = [(0, far), (0.13, far), (0.30, 0.5), (0.40, 0.66), (0.54, 0.34), (0.64, 0.5), (0.76, 0.5), (0.90, 1 - far), (1.01, 1 - far)]
    ts = [k[0] * T for k in keys]

    def pos(t):
        i = min(max(0, int(np.searchsorted(ts, t, "right")) - 1), len(keys) - 2)
        return mix(keys[i][1], keys[i + 1][1], e_io(seg(t, ts[i], ts[i + 1]))) * L

    def ends(t):
        p = pos(t)
        return ((0, p - tan), (W, p + tan)) if a.vertical else ((p + tan, 0), (p - tan, H))

    def after(t):
        p, q = ends(t)
        e = L * 3
        return cv2.multiply(b.fill(W, H, 0, 0, W, H, t), cv2.merge([mask(W, H, [p, q, (W, e), (0, e)] if a.vertical else [p, (e, 0), (e, H), q])] * 4), scale=1 / 255)

    col = rgb(a.accent)

    def bar(t):
        p, q = np.array(ends(t))
        m, z, k = np.zeros((H, W), np.uint8), np.zeros((H, W), np.uint8), lambda v: tuple(int(round(x * 16)) for x in v)
        lw, r = max(2, round(c.u * 0.006)), c.u * 0.045
        ct = (p + q) / 2
        if -r < ct[ax] < L + r:
            ct[1 - ax] = (W if a.vertical else H) * a.handle
            ct[ax] = mix(p[ax], q[ax], a.handle)
        cv2.line(m, k(p), k(q), 255, lw, cv2.LINE_AA, 4)
        cv2.circle(m, k(ct), round(r * 16), 255, -1, cv2.LINE_AA, 4)
        sh = cv2.convertScaleAbs(cv2.GaussianBlur(m, (0, 0), c.u * 0.008), alpha=0.6)
        out = over(cv2.merge([z, z, z, sh]), cv2.merge([*(cv2.convertScaleAbs(m, alpha=v / 255) for v in col), m]))
        ar = np.zeros((H, W), np.uint8)
        for s in (-1, 1):  # hai mũi tên trên núm
            tip = np.array([[s * 0.62, 0], [s * 0.22, -0.32], [s * 0.22, 0.32]])[:, ::-1 if a.vertical else 1] * r + ct
            cv2.fillPoly(ar, [np.round(tip * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
        dark = 30 if sum(col) > 330 else 245
        return over(out, cv2.merge([cv2.convertScaleAbs(ar, alpha=dark / 255)] * 3 + [ar]))
    c.sh.overlays += [Layer("sau", 0, T, after), Layer("thanh-keo", 0, T, bar)]
    lb = a.labels or ["TRƯỚC", "SAU"]
    if len(lb) != 2: die('compare cần 2 nhãn: --labels "TRƯỚC|SAU"')
    c.label(lb[0], 0.0, T * 0.79, 0.5 if a.vertical else 0.25, 0.16, 0.42)
    c.label(lb[1], T * 0.26, T, 0.5 if a.vertical else 0.75, 0.80 if a.vertical else 0.16, 0.42)


def panels(c):
    """Nhiều ô cùng lúc: từng ô trượt vào theo phách, cuối có thể phóng một ô kín khung."""
    a, W, H, T = c.a, c.W, c.H, c.total
    if not 2 <= c.n <= 6: die("panels cần 2 tới 6 tệp")
    if a.hero and a.hero > c.n: die(f"--hero từ 1 đến {c.n}")
    cells = layout(c)
    one = max(q[1] for q in cells) == 0  # xếp một cột
    full = np.array([[0, 0], [W, 0], [W, H], [0, H]], float)
    grow = c.sh.snap(a.hero_at if a.hero_at else T * 0.68) if a.hero else None
    inn = c.steps[:c.n]
    if a.hero and not inn[-1] + 0.6 <= grow <= T - 0.8: die(f"ô phóng to lúc {grow:.1f}s không vừa: các ô vào xong lúc {inn[-1] + 0.5:.1f}s, video dài {T:.1f}s. Đổi --hero-at, --dur hoặc --each")
    bg = blank(W, H, a.bg)
    c.sh.scenes.append(Layer("nen", 0, T, lambda t: bg, still=True))
    if a.labels and len(a.labels) != c.n: die(f"--labels cần {c.n} nhãn, cách nhau bằng dấu |")
    order = [i for i in range(c.n) if i + 1 != a.hero] + ([a.hero - 1] if a.hero else [])  # ô phóng to nằm trên cùng
    for i in order:
        q, col, row = cells[i]
        hero = a.hero == i + 1
        src = Src(c, i, [box(q)] + ([(W, H)] if hero else []))
        s0, side = inn[i], 1 if (row if one else i) % 2 else -1
        shift = np.array([side * W, 0.0]) if one else np.array([0.0, side * H])

        def at(t, q=q, src=src, s0=s0, shift=shift, hero=hero):
            p = e_expo(seg(t, 0, 0.55))
            g = e_io(seg(t + s0, grow, grow + 0.6)) if hero else 0
            z = 1 + 0.10 * (1 - e_expo(seg(t, 0.1, 0.9)))
            return cell(c, src, mix(q, full, g) + shift * (1 - p), t + s0, c.u * a.radius * (1 - g), z, border=c.u * a.border * (1 - g))

        def fn(t, at=at): return blur_time(at, t, 0.6 / c.fps, 10) if 0 < t < 0.3 else at(t)
        end = T if hero or not a.hero else min(T, grow + 0.7)
        c.sh.overlays.append(Layer(f"o-{i + 1}", s0, c.sh.snap(end - s0), fn))
        if a.labels:
            x, y = q.mean(0)
            c.label(a.labels[i], s0 + 0.35, grow if a.hero else T, x / W, (q[2:, 1].mean() - c.u * 0.075) / H, box(q)[0] / W * 0.9)


def duo(c):
    """Một ảnh nhân đôi đứng sát nhau trong thẻ bo góc: hiện một phách, tắt đen một phách, tên nhỏ phát sáng luôn ở giữa."""
    a, W, H, T = c.a, c.W, c.H, c.total
    bg = blank(W, H, a.bg)
    c.sh.scenes.append(Layer("nen", 0, T, lambda t: bg, still=True))
    mg, g = c.u * max(a.margin, 0.025), c.u * (0 if a.gap == 0.012 else a.gap)  # hai ảnh chạm nhau, trừ khi ghi --gap
    w, h = W - 2 * mg, min(H - 2 * mg, (W - 2 * mg) * 1.25)
    x, y, half = (W - w) / 2, (H - h) / 2, (w - g) / 2
    card = mask(W, H, curve([[x, y], [x + w, y], [x + w, y + h], [x, y + h]], c.u * (a.radius or 0.045)))
    card = cv2.GaussianBlur(card, (0, 0), c.u * 0.0035)  # mép mềm như mặt nạ có làm mờ
    card = cv2.merge([card] * 4)

    def show(im): return cv2.multiply(im, card, scale=1 / 255)

    def pair(src, t):
        out = blank(W, H)
        for j, x0 in enumerate((x, x + half + g)): out = over(out, cell(c, src, [[x0, y], [x0 + half, y], [x0 + half, y + h], [x0, y + h]], t, flip=bool(j) and a.mirror))
        return show(out)
    st, files = c.steps, list(range(c.n))
    if c.lead:  # clip mở đầu chiếm cả thẻ, sáng dần từ đen
        op = Src(c, files.pop(0), [(w, h)])
        q = [[x, y], [x + w, y], [x + w, y + h], [x, y + h]]
        c.sh.overlays.append(Layer("clip-mo", 0, c.lead, lambda t: fade(show(cell(c, op, q, t)), e_io(seg(t, 0.1, min(1.1, c.lead / 2))))))
    srcs = {i: Src(c, i, [(half, h)]) for i in files}
    on = [k for k in range(0, len(st) - 1, 2) if st[k] < T - 0.1]
    for n, k in enumerate(on):
        i, d = files[n % len(files)], min(st[k + 1], T) - st[k]
        photo = is_photo(a.files[i])
        c.sh.overlays.append(Layer(f"cap-{n + 1}", st[k], c.sh.snap(d), lambda t, i=i, s0=st[k], photo=photo: pair(srcs[i], 0 if photo else t + s0), still=photo))
    print(f"  {len(on)} lượt ảnh, hiện ở: " + ", ".join(f"{st[k]:.2f}" for k in on) + "s: đặt tiếng trống hoặc màn trập")
    if a.capcut: c.sh.notes.append("hạt nhiễu rất nhẹ không xuất ra lớp vì tệp quá nặng: thích thì thêm hiệu ứng hạt nhiễu của CapCut")
    else: c.sh.overlays.append(Layer("hat-phim", 0, T, grain(c)))
    if a.labels:
        im = glow_text(c, a.labels[0], W / 2, H / 2, c.u * 0.052 * a.text_size / 11)
        c.sh.overlays.append(Layer("ten-phat-sang", 0, T, lambda t: im, still=True))


def pip(c):
    """Khung nhỏ ở góc: nảy vào, đổi chỗ với khung lớn ở những giây chọn trước."""
    a, W, H, T = c.a, c.W, c.H, c.total
    if c.n != 2: die("pip cần đúng 2 tệp: khung lớn rồi khung nhỏ")
    sw = a.swap or []
    if any(y - x < 1.5 for x, y in zip([0.8] + sw, sw + [T + 0.7])): die("--swap: các lần đổi cách nhau, cách đầu và cuối video ít nhất 1,5 giây")
    c.base(0)
    w = c.u * a.scale
    h = w if a.shape == "circle" else w / a.ratio
    mg = c.u * 0.05
    x = mg if "trai" in a.corner else W - mg - w
    y = H * (0.09 if H > W else 0) + mg if "tren" in a.corner else H * (0.8 if H > W else 1) - mg - h  # chừa phần nút, mô tả của TikTok
    small = np.array([[x, y], [x + w, y], [x + w, y + h], [x, y + h]])
    full = np.array([[0, 0], [W, 0], [W, H], [0, H]], float)
    rad, bd = (w / 2 if a.shape == "circle" else c.u * max(a.radius, 0.03)), c.u * (a.border or 0.007)
    big, mini = Src(c, 1, [(w, h), (W, H)] if sw else [(w, h)]), Src(c, 0, [(w, h)]) if sw else None

    def pop(q, k): return (q - q.mean(0)) * max(0.001, k) + q.mean(0)

    def second(t):  # khung thứ hai: nhỏ, phóng kín, thu về
        t += 0.3
        g = 0.0
        for i, s in enumerate(sw): g = (e_io(seg(t, s, s + 0.55)) if i % 2 == 0 else 1 - e_io(seg(t, s, s + 0.55))) if t >= s else g
        q = mix(pop(small, e_back(seg(t, 0.3, 0.75))), full, g)
        return cell(c, big, q, t, mix(rad, 0, g) * (1 if g else e_back(seg(t, 0.3, 0.75))), border=bd * (1 - g), shadow=g < 1)
    c.sh.overlays.append(Layer("khung-2", 0.3, c.sh.snap(T - 0.3), second))
    for i in range(0, len(sw), 2):  # khung thứ nhất thu nhỏ, chỉ hiện khi khung thứ hai đang lớn
        s0 = c.sh.snap(sw[i] + 0.45)
        s1 = c.sh.snap(min(T, sw[i + 1] + 0.12)) if i + 1 < len(sw) else T

        def first(t, s0=s0, d=s1 - s0, last=s1 == T):
            k = e_back(seg(t, 0, 0.4)) * (1 if last else 1 - seg(t, d - 0.15, d))
            return cell(c, mini, pop(small, k), t + s0, rad * k, border=bd, shadow=True)
        c.sh.overlays.append(Layer(f"khung-1-nho-{i // 2 + 1}", s0, c.sh.snap(s1 - s0), first))


MODES = {"compare": compare, "panels": panels, "duo": duo, "pip": pip}


def numbers(s, name, n=None, lo=0.0, hi=1e6):
    try: v = [float(x) for x in s.split(",")]
    except ValueError: die(f"--{name} cần các số cách nhau bằng dấu phẩy")
    if any(not lo <= x <= hi for x in v): die(f"--{name}: mỗi số từ {lo:g} đến {hi:g}")
    if n and len(v) == 1: v *= n
    if n and len(v) != n: die(f"--{name} cần 1 số hoặc {n} số, đang có {len(v)}")
    return v


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("mode", choices=["list", *MODES])
    p.add_argument("files", nargs="*", help="clip hoặc ảnh, theo thứ tự")
    common(p)
    p.add_argument("--dur", type=float, help="số giây; bỏ trống thì tự tính theo clip và số ô")
    p.add_argument("--starts", default="0", help='lấy mỗi clip từ giây thứ mấy, ví dụ "0,2.5"')
    p.add_argument("--focus", default="0.5", help='giữ phần nào theo chiều cao, 0 trên, 1 dưới; một số hoặc mỗi clip một số')
    p.add_argument("--focus-x", default="0.5", help="giữ phần nào theo chiều ngang, 0 trái, 1 phải (không áp dụng cho khung nền)")
    p.add_argument("--labels", help='nhãn cách nhau bằng |, ví dụ "TRƯỚC|SAU"')
    p.add_argument("--text-size", type=float, default=11)
    p.add_argument("--color", default="#FFFFFF", help="màu chữ")
    p.add_argument("--font", default=FONT)
    p.add_argument("--accent", default="#FFFFFF", help="màu thanh kéo, viền ô")
    p.add_argument("--bg", default="#000000", help="panels, duo: màu nền giữa các ô")
    p.add_argument("--gap", type=float, default=0.012, help="khe giữa các ô, theo cạnh ngắn")
    p.add_argument("--margin", type=float, default=0.0, help="lề ngoài, theo cạnh ngắn")
    p.add_argument("--radius", type=float, default=0.0, help="bo góc, theo cạnh ngắn")
    p.add_argument("--border", type=float, default=0.0, help="viền ô, theo cạnh ngắn, ví dụ 0.005")
    p.add_argument("--slant", type=float, default=0.0, help="compare, panels: độ nghiêng của vách, -25 tới 25")
    p.add_argument("--vertical", action="store_true", help="compare: thanh kéo chạy lên xuống")
    p.add_argument("--handle", type=float, default=0.5, help="compare: vị trí núm trên thanh, 0-1")
    p.add_argument("--lead", type=float, help="duo: tệp đầu mở màn kín thẻ mấy giây; mặc định 3 nếu tệp đầu là clip, 0 là không mở màn")
    p.add_argument("--mirror", action="store_true", help="duo: lật ảnh bên phải thành soi gương")
    p.add_argument("--rows", help='panels: số ô mỗi hàng, ví dụ "1,2"')
    p.add_argument("--hero", type=int, help="panels: ô thứ mấy phóng kín khung ở cuối")
    p.add_argument("--hero-at", type=float, help="panels: giây bắt đầu phóng")
    p.add_argument("--shape", choices=["round", "circle"], default="round", help="pip: khung nhỏ bo góc hoặc tròn")
    p.add_argument("--corner", choices=["tren-trai", "tren-phai", "duoi-trai", "duoi-phai"], default="tren-phai")
    p.add_argument("--scale", type=float, default=0.36, help="pip: bề rộng khung nhỏ theo cạnh ngắn")
    p.add_argument("--ratio", type=float, default=0.75, help="pip: tỉ lệ rộng/cao khung nhỏ")
    p.add_argument("--swap", help='pip: các giây đổi chỗ, ví dụ "4,8"')
    p.add_argument("--music")
    p.add_argument("--music-in", type=float, default=0)
    p.add_argument("--music-vol", type=float, default=None, help="âm lượng nhạc 0-1; mặc định 1, có tiếng clip thì 0.25")
    p.add_argument("--sound", type=int, help="giữ tiếng của clip thứ mấy; 0 là tắt hết. Mặc định compare, pip giữ clip 1 nếu không có nhạc")
    p.add_argument("--each", type=float, help="panels, duo: số giây giữa hai lần vào")
    p.add_argument("--beats", type=int, default=1, help="mấy phách một lần, khi có nhạc")
    a = p.parse_args()
    if a.mode == "list":
        for k, f in MODES.items(): print(f"{k:<8}{f.__doc__}")
        return
    if not a.files: die("chưa ghi clip hoặc ảnh")
    for f in (*a.files, *([a.music] if a.music else [])):
        if not Path(f).is_file(): die(f"không thấy tệp {f}")
    if not Path(a.font).is_file(): die(f"không thấy font {a.font}, ghi --font")
    n = len(a.files)
    for k, lo, hi in (("gap", 0, 0.15), ("margin", 0, 0.2), ("radius", 0, 0.2), ("border", 0, 0.03), ("slant", -25, 25), ("handle", 0.05, 0.95), ("scale", 0.15, 0.7), ("ratio", 0.4, 2.2), ("text_size", 4, 40), ("music_in", 0, 1e6), ("music_vol", 0, 2), ("each", 0.1, 20), ("beats", 1, 16), ("lead", 0, 60), ("sound", 0, n), ("hero", 1, 6), ("dur", 1, 600)):
        v = getattr(a, k)
        if v is not None and not lo <= v <= hi: die(f"--{k.replace('_', '-')} từ {lo:g} đến {hi:g}")
    a.starts, a.focus, a.focus_x = numbers(a.starts, "starts", n), numbers(a.focus, "focus", n, 0, 1), numbers(a.focus_x, "focus-x", n, 0, 1)
    a.swap = numbers(a.swap, "swap") if a.swap else None
    a.labels = a.labels.split("|") if a.labels else None
    for v in (a.accent, a.bg, a.color): rgb(v)

    sh = show_from(a, f"{a.mode} {Path(a.files[0]).stem}")
    have = [1e9 if is_photo(f) else media_dur(f) - s for f, s in zip(a.files, a.starts)]
    for f, h in zip(a.files, have):
        if h < 1: die(f"{Path(f).name}: đoạn lấy ngắn hơn 1 giây, xem lại --starts")
    steps = []
    if a.mode in ("panels", "duo"):
        first, each = 0.0, a.each or (0.45 if a.mode == "panels" else 0.6)
        if a.music:
            bpm, bs, *_ = detect_beats(a.music, a.music_in)
            if not a.each:
                m = a.beats
                while a.mode == "duo" and 60 / bpm * m < 0.4: m += 1
                each = 60 / bpm * m
            first = bs[0] % each if bs else 0.0
            print(f"  nhạc {bpm:.1f} BPM, mỗi lần đổi {each:.2f}s, lần đầu ở {first:.2f}s")
        if a.mode == "duo" and each < 0.25: print(f"  cảnh báo: sáng tối mỗi {each:.2f}s, dễ gây khó chịu cho người nhạy cảm ánh sáng")
        steps = [sh.snap(first + i * each) for i in range(4000)]
        if first > 0.02: steps = [0.0] + steps[1 if first < 0.3 else 0:]  # không để đầu video trống
    lead = 0.0
    if a.mode == "duo":
        lead = a.lead if a.lead is not None else (3.0 if n > 1 and not is_photo(a.files[0]) else 0.0)
        if lead and n < 2: die("duo có mở màn thì cần thêm ít nhất 1 ảnh sau tệp đầu")
        if lead:
            lead = next(s for s in steps if s >= min(lead, have[0]) - 0.02 and s > 0.4) if have[0] > 0.5 else 0.0
            steps = [s for s in steps if s > lead + 0.02]  # tắt đen một phách rồi mới tới cặp ảnh đầu
    want = a.dur or {"compare": min(8, *have), "pip": min(have), "panels": min(steps[n - 1] + (5 if a.hero else 3.5), *have) if steps else 0, "duo": steps[2 * max(n - bool(lead), 4)] if steps else 0}[a.mode]
    if a.mode == "pip" and want > 1e8: want = 8
    total = sh.snap(want)
    if a.mode in ("compare", "pip") and total > min(have): total = math.floor(min(have) * sh.fps) / sh.fps; print(f"  chỉ dựng được {total:.2f}s vì hết clip")
    for f, h in zip(a.files, have):
        if h < total - 0.05: print(f"  cảnh báo: {Path(f).name} hết ở giây {h:.1f}, sau đó đứng hình")
    if a.mode == "compare" and total < 3: die("compare cần ít nhất 3 giây để kịp nhìn")
    if a.mode == "panels" and total < steps[n - 1] + 0.8: die(f"--dur quá ngắn: ô cuối vào lúc {steps[n - 1]:.1f}s")
    if a.mode == "duo": steps = [s for s in steps if s < total - 0.1] + [total]
    c = Ctx(a, sh, total, steps)
    c.lead = lead
    MODES[a.mode](c)

    snd = a.sound if a.sound is not None else (1 if a.mode in ("compare", "pip") and not a.music and has_audio(a.files[0]) else 0)
    if snd:
        f = a.files[snd - 1]
        if not has_audio(f): die(f"--sound {snd}: {Path(f).name} không có tiếng")
        src, at = f, a.starts[snd - 1]
        if a.capcut:  # CapCut cần tệp tiếng riêng cho dải âm thanh
            src = Path(a.capcut) / "lop" / f"tieng-clip-{snd}.m4a"
            src.parent.mkdir(parents=True, exist_ok=True)
            r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(at), "-i", str(f), "-t", str(total), "-vn", "-c:a", "aac", "-b:a", "192k", str(src)], capture_output=True)
            if r.returncode: die("không tách được tiếng: " + r.stderr.decode("utf8", "replace")[-200:])
            at = 0
        sh.audio.append({"src": src, "start": 0, "in": at, "duration": min(total, have[snd - 1])})
    if a.music:
        left = media_dur(a.music) - a.music_in
        if left < 1: die("--music-in vượt quá độ dài bài nhạc")
        if left < total: print(f"  cảnh báo: nhạc còn {left:.1f}s, video dài {total:.1f}s")
        d = min(total, left)
        sh.audio.append({"src": a.music, "start": 0, "in": a.music_in, "duration": d, "volume": a.music_vol if a.music_vol is not None else (0.25 if snd else 1), "fade_out": min(0.8, d / 4)})
    deliver(sh, a)


if __name__ == "__main__":
    main()
