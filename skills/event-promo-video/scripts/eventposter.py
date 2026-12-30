"""Kiểu poster của eventkit.py: poster nhiều lớp có tia lửa, máy quay ghé từng người rồi lùi về cả poster.

Không chạy trực tiếp. Mỗi lớp có vị trí lúc poster đứng yên (u, v tính từ tâm khung, đơn vị U) và độ sâu Z;
máy quay tiến theo Z nên lớp gần lớn nhanh hơn lớp xa.
"""
import math
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "capcut-draft" / "scripts"))
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
from layerkit import FONT, Layer, clamp, cover, cv2, die, e_io, e_out, load, mix, rgb, seg  # noqa: E402

NARROW = "C:/Windows/Fonts/bahnschrift.ttf"
WIDE = "C:/Windows/Fonts/seguibl.ttf"
# u, v đỉnh đầu, chiều cao (theo H), Z của từng chỗ đứng
SPOTS = [(0.0, -.268, .84, 1.0), (-.30, -.325, .74, 1.35), (.29, -.32, .74, 1.36), (-.01, -.418, .62, 1.72), (-.46, -.37, .60, 1.75), (.46, -.37, .60, 1.76)]


def curve(t, ks, ease=e_io):
    """Nội suy êm qua các mốc (giây, giá trị)."""
    if t <= ks[0][0]: return ks[0][1]
    for (a, x), (b, y) in zip(ks, ks[1:]):
        if t < b: return mix(x, y, ease((t - a) / (b - a)))
    return ks[-1][1]


def lin_(t, ks): return curve(t, ks, lambda v: v)


def noise(rng, w, h, cells, octaves=5, gain=.55, ax=1.0):
    """Vân mây 0-1; ax > 1 kéo dài theo chiều ngang."""
    out, amp, tot = np.zeros((h, w), np.float32), 1.0, 0.0
    for o in range(octaves):
        n = cells * 2 ** o
        gw, gh = max(2, round(n * w / h / ax)) + 3, n + 3
        out += amp * cv2.resize(rng.random((gh, gw), np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
        tot += amp
        amp *= gain
    out = out / tot
    lo, hi = np.percentile(out, 1), np.percentile(out, 99)
    return np.clip((out - lo) / (hi - lo), 0, 1)


class Sprite:
    """Ảnh RGBA nhân sẵn alpha, có các bản thu nhỏ. px: bề rộng lúc poster đứng yên."""

    def __init__(self, a, px):
        self.mips, self.px = [a], px
        while min(self.mips[-1].shape[:2]) > 24:
            m = self.mips[-1]
            self.mips.append(cv2.resize(m, (m.shape[1] // 2, m.shape[0] // 2), interpolation=cv2.INTER_AREA))

    def draw(self, img, cx, cy, k=1.0, alpha=1.0, blur=0.0, rot=0.0, add=False):
        """Đặt tâm ảnh vào (cx, cy) px. blur tính bằng px trên khung."""
        if alpha <= .004: return
        w = self.px * k
        i = 0
        while i + 1 < len(self.mips) and self.mips[i + 1].shape[1] >= w: i += 1
        if blur > 2:                                                    # nhoè nhiều thì dùng bản nhỏ cho nhanh
            while i + 1 < len(self.mips) and blur * self.mips[i].shape[1] / w > 5: i += 1
        m = self.mips[i]
        if blur > .5:
            sg = max(.3, blur * m.shape[1] / w)
            p = math.ceil(sg * 3)
            m = cv2.GaussianBlur(cv2.copyMakeBorder(m, p, p, p, p, cv2.BORDER_CONSTANT), (0, 0), sg)
        s = w / self.mips[i].shape[1]
        h0, w0 = m.shape[:2]
        c, n = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        bw, bh = (abs(c) * w0 + abs(n) * h0) * s / 2 + 1, (abs(n) * w0 + abs(c) * h0) * s / 2 + 1
        H, W = img.shape[:2]
        x0, x1, y0, y1 = max(0, math.floor(cx - bw)), min(W, math.ceil(cx + bw)), max(0, math.floor(cy - bh)), min(H, math.ceil(cy + bh))
        if x1 <= x0 or y1 <= y0: return
        M = np.float32([[s * c, -s * n, 0], [s * n, s * c, 0]])
        M[0, 2] = cx - x0 - (M[0, 0] * w0 + M[0, 1] * h0) / 2
        M[1, 2] = cy - y0 - (M[1, 0] * w0 + M[1, 1] * h0) / 2
        p = cv2.warpAffine(m, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR)
        if alpha < .996: p = cv2.convertScaleAbs(p, alpha=alpha)
        r, fg = img[y0:y1, x0:x1], cv2.cvtColor(p, cv2.COLOR_RGBA2RGB)
        if not add:
            inv = 255 - p[..., 3]
            r = cv2.multiply(r, cv2.merge([inv] * 3), scale=1 / 255)
        img[y0:y1, x0:x1] = cv2.add(r, fg)


def pack(col, al):
    """Màu (h, w, 3) 0-1 và alpha 0-1 -> RGBA nhân sẵn."""
    al = np.clip(al, 0, 1)[..., None]
    return (np.concatenate([np.clip(col, 0, 1) * al, al], 2) * 255 + .5).astype(np.uint8)


def bahn(size, style="Bold Condensed"):
    f = ImageFont.truetype(NARROW if Path(NARROW).is_file() else FONT, size)
    try: f.set_variation_by_name(style)
    except (OSError, ValueError): pass
    return f


def gold(text, font, size, base, rng, stretch=1.0, track=0.0, grunge=1.0):
    """Chữ vàng xước, viền tối, cạnh vát. Trả (ảnh cả chữ, [(ảnh nét viền, ảnh đầy, tâm x)] từng chữ, bề rộng)."""
    f = font(size)
    pad = round(size * .35)
    up, dn = round(size * 1.25), round(size * .42)
    glyphs, x = [], 0.0
    for c in text:
        w = f.getlength(c)
        glyphs.append((c, x, w))
        x += w + track * size
    W = round(x - track * size) + 2 * pad
    scr = noise(rng, W, up + dn, 7, 6, .82)
    dots = noise(rng, W, up + dn, 46, 2, .7)
    gy_, gx_ = np.mgrid[0:up + dn, 0:W].astype(np.float32) * (2 * np.pi / max(3.0, size * .036))
    net = np.sin(gx_ + gy_) * np.sin(gx_ - gy_) * .5 + .5                          # xước kiểu in lưới: đốm nhỏ thành cụm
    scuff = np.clip((scr - .56) * 5 - net * .9, 0, 1) * (.4 + dots) * grunge
    g = np.linspace(0, 1, up + dn, dtype=np.float32)[:, None]
    lit = np.interp(g, [0, .30, .52, .74, 1], [1.12, 1.08, .98, .88, .84]).astype(np.float32) * (.86 + .22 * noise(rng, W, up + dn, 5, 3))
    parts, full = [], None
    for c, x, w in glyphs:
        im, big = Image.new("L", (W, up + dn)), Image.new("L", (W, up + dn))
        sw = max(2, round(size * .020))
        ImageDraw.Draw(im).text((pad + x, up), c, 255, f, anchor="ls")
        ImageDraw.Draw(big).text((pad + x, up), c, 255, f, anchor="ls", stroke_width=sw)
        m, b = np.asarray(im, np.float32) / 255, np.asarray(big, np.float32) / 255
        s = cv2.GaussianBlur(m, (0, 0), size * .009)
        rim = np.clip((s - np.roll(s, (round(size * .012), round(size * .008)), (0, 1))) * 1.1, -.30, .38)
        col = np.array(base, np.float32) / 255 * lit[..., None]
        col = col * (1 - np.clip(.80 * scuff, 0, .86)[..., None]) + rim[..., None] * np.array([1, .92, .6], np.float32)
        body = pack(col * m[..., None] + np.array([.20, .15, .06], np.float32) * (1 - m[..., None]), b)
        edge = np.clip(b - m * .93, 0, 1)
        line = pack(np.broadcast_to(np.array([.32, .24, .10], np.float32), col.shape), edge)
        x0, x1 = max(0, round(pad + x - pad * .6)), min(W, round(pad + x + w + pad * .6))
        parts.append((line[:, x0:x1].copy(), body[:, x0:x1].copy(), (x0 + x1) / 2 - W / 2))
        if full is None: full = body
        else:
            inv = 255 - body[..., 3]
            full = cv2.add(body, cv2.multiply(full, cv2.merge([inv] * 4), scale=1 / 255))
    sh = cv2.GaussianBlur(full[..., 3], (0, 0), size * .05)
    sh = np.roll(sh, round(size * .05), 0)
    under = np.dstack([np.zeros((*sh.shape, 3), np.uint8), cv2.convertScaleAbs(sh, alpha=.45)])
    inv = 255 - full[..., 3]
    full = cv2.add(full, cv2.multiply(under, cv2.merge([inv] * 4), scale=1 / 255))
    if stretch != 1: full = cv2.resize(full, (round(W * stretch), up + dn), interpolation=cv2.INTER_CUBIC)
    return full, parts, W


def plain(text, f, color, size, track=0.0):
    """Dòng chữ có bóng, trả ảnh RGBA nhân sẵn, chữ nằm giữa. track: giãn chữ; color là hai màu thì chuyển từ trên xuống."""
    w, pad = round(f.getlength(text) + track * size * max(0, len(text) - 1)), round(size * .3)
    im = Image.new("RGBA", (w + 2 * pad, round(size * 1.7)))
    d = ImageDraw.Draw(im)
    y = size * 1.22
    x, top, low = pad, color[0] if isinstance(color[0], tuple) else color, color[1] if isinstance(color[0], tuple) else color
    put = [(c, x + f.getlength(text[:k]) + track * size * k) for k, c in enumerate(text)] if track else [(text, x)]
    for c, x in put: d.text((x + size * .04, y + size * .05), c, (0, 0, 0, 210), f, anchor="ls", stroke_width=max(1, round(size * .03)))
    a = np.array(im).astype(np.float32)
    ink = Image.new("L", im.size)
    for c, x in put: ImageDraw.Draw(ink).text((x, y), c, 255, f, anchor="ls")
    m = np.asarray(ink, np.float32)[..., None] / 255
    g = np.clip((np.arange(im.height, dtype=np.float32) - (y - size * .72)) / (size * .72), 0, 1)[:, None, None]
    col = np.array(top, np.float32) * (1 - g) + np.array(low, np.float32) * g
    al = m + a[..., 3:] / 255 * (1 - m)
    return np.concatenate([col * m, al * 255], 2).astype(np.uint8)


def plates(rng, w, h, n, ax, tilt):
    """Mặt đá vỡ thành phiến: mỗi ô một mặt phẳng nghiêng riêng. Trả độ cao."""
    x, y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    warp = noise(rng, w, h, 5, 4, .6) * h * .045
    px, py = rng.uniform(0, w, n), rng.uniform(-.1 * h, 1.1 * h, n)
    px, py, nx, ny, hc = (v.astype(np.float32) for v in (px, py, rng.normal(0, tilt, n) / h, rng.normal(0, tilt, n) / h, rng.random(n)))
    best, out, face = np.full((h, w), 1e12, np.float32), np.zeros((h, w), np.float32), np.zeros((h, w), np.float32)
    for i in range(n):
        dx, dy = x - px[i], y - py[i] + warp
        a_, b_ = (dx + .38 * dy) / ax, dy - .30 * dx                               # phiến dài, chếch xuống phải
        d = a_ * a_ + b_ * b_
        m = d < best
        best = np.where(m, d, best)
        out = np.where(m, hc[i] + nx[i] * dx + ny[i] * dy, out)
        face = np.where(m, hc[i], face)
    return out, face


def rocks(rng, w, h):
    """Gờ đá tối vỡ phiến, cạnh trên bắt sáng, chìm dần vào bóng đen."""
    k = 600 / w                                                                   # tính ở cỡ nhỏ rồi phóng, hạt mịn thêm sau
    sw, sh_ = 600, max(8, round(h * k))
    big, face = plates(rng, sw, sh_, 70, 3.2, 1.3)
    fine, chip = plates(rng, sw, sh_, 420, 3.4, 2.2)
    ht = cv2.GaussianBlur((big + .5 * fine).astype(np.float32), (0, 0), .7) + .10 * noise(rng, sw, sh_, 26, 3, .7, 5)
    gx, gy = cv2.Sobel(ht, cv2.CV_32F, 1, 0, ksize=3), cv2.Sobel(ht, cv2.CV_32F, 0, 1, ksize=3)
    vein = noise(rng, sw, sh_, 30, 3, .7, 7)                                       # thớ đá chạy dọc phiến
    lit = np.clip(face * 1.25 - .45, 0, 1) ** 1.6 * (.12 + 1.0 * chip) * (.45 + .9 * vein)      # chỉ vài mặt phiến hứng sáng
    lum = .020 + 1.05 * lit + np.clip(gy * .30 - gx * .14 - .06, 0, .7) * (.30 + face)
    lum = lum * np.clip(1.9 * noise(rng, sw, sh_, 3, 3, .5, 1.6) - .20, .16, 1.45)              # từng cụm sáng, còn lại chìm
    y = np.linspace(0, 1, sh_, dtype=np.float32)[:, None]
    x = np.linspace(0, 1, sw, dtype=np.float32)
    top = .13 + .07 * np.sin(x * 5.2 + .6) + .06 * np.abs(x - .45) + .07 * np.interp(x, np.linspace(0, 1, 15), rng.random(15)) + .022 * np.interp(x, np.linspace(0, 1, 70), rng.random(70))
    deep = y - top[None]
    lum = lum * np.interp(deep, [0, .05, .10, .18, .28, 1], [1.6, 1.2, .55, .13, .03, .0]).astype(np.float32) + .10 * np.exp(-(np.maximum(deep, 0) / .010) ** 2) * (.3 + face)
    lum = cv2.resize(lum.astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * (.72 + .56 * noise(rng, w, h, 120, 3, .8))
    al = np.clip(cv2.resize(deep.astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * h / 2, 0, 1)
    return pack(np.clip(lum, 0, 1)[..., None] * np.array([.88, .90, .78], np.float32) + np.array([.004, .010, .011], np.float32), al)


def flame(rng, n):
    """Lửa cộng sáng: lõi kem loang lổ, vệt nắng rộng. Trả (quầng rộng lúc bùng, quầng gọn lúc cháy âm ỉ)."""
    y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n * 2 - 1
    puff, lump = .70 + .60 * noise(rng, n, n, 4, 5, .6), noise(rng, n, n, 9, 5, .65)
    r = np.sqrt(x * x + y * y) + 1e-4
    th = (np.arctan2(y, x) / (2 * np.pi) + .5)
    ring = np.zeros(2048, np.float32)
    for c, amp in ((11, 1.0), (27, .8), (70, .35)):
        v = rng.random(c, np.float32)
        ring += amp * np.interp(np.arange(2048) / 2048 * c, np.arange(c + 1), np.append(v, v[0]))
    ring = np.clip((ring / ring.max() - .45) / .55, 0, 1)
    ray = cv2.remap(ring[None], (th * 2047).astype(np.float32), np.zeros_like(th), cv2.INTER_LINEAR)
    fall = np.clip(1 - r, 0, 1)
    rr = r * (1.35 - .75 * lump)                                                   # mép lõi lồi lõm, không tròn vo
    core = np.exp(-(rr / .058) ** 2) * 1.2 + np.exp(-(rr / .115) ** 2) * .55
    hot = np.exp(-(rr / .21) ** 2) * .62
    beam = ray * np.exp(-(r / .78) ** 2) * .80 * np.clip(r / .16, 0, 1) * fall
    wide = (np.exp(-(r / .36) ** 2) * .38 + fall ** 1.3 * .36) * puff
    tint = lambda m, c: m[..., None] * np.array(c, np.float32)
    base = tint(core, [1, .95, .72]) + tint(hot, [1, .66, .12]) + tint(beam, [1, .55, .12])
    rim = np.clip(fall * 6, 0, 1)[..., None]
    return [((base + tint(g, [1, .44, .07])) * rim).astype(np.float32) for g in (wide, np.exp(-(r / .30) ** 2) * .40 * puff)]


def relight(im, i, u):
    """Đánh sáng lại người tách nền cho hợp cảnh đêm: giữa thân sáng, rìa tối, viền trên hứng sáng lạnh, viền phía lửa hứng sáng ấm."""
    h, w = im.shape[:2]
    a = im[..., 3].astype(np.float32) / 255
    c = im[..., :3].astype(np.float32) / 255
    g = c @ np.array([.3, .59, .11], np.float32)
    c = g[..., None] * .22 + c * .78
    c = np.clip(c, 0, 1) ** 1.22 * 1.10
    q = max(1, h // 500)

    def soft(m, r):
        k = cv2.GaussianBlur(cv2.copyMakeBorder(cv2.resize(m, (max(1, w // q), max(1, h // q)), interpolation=cv2.INTER_AREA), 0, 0, 40, 40, cv2.BORDER_CONSTANT), (0, 0), r * h / q)
        return cv2.resize(k[:, 40:-40], (w, h), interpolation=cv2.INTER_LINEAR)
    vol = np.clip((soft(a, .035) - .42) / .58, 0, 1)                               # càng sát rìa càng tối: ảnh phẳng cũng ra khối
    y = np.arange(h, dtype=np.float32)[:, None] / h
    c *= (.50 + .50 * vol ** .8)[..., None] * np.interp(y, [0, .30, .62, 1], [1.10, 1.02, .78, .55]).astype(np.float32)[..., None]
    c *= 1 - (1 - np.array([.80, .96, 1.0], np.float32)) * np.clip(1 - g * 1.7, 0, 1)[..., None]
    d = max(1, round(h * .0045))
    s = soft(a, .0025)

    def rim(dx, dy): return np.clip(a - np.roll(s, (dy, dx), (0, 1)), 0, 1) ** 1.3
    warm = rim(-d if u < -.05 else d, 0) if abs(u) > .05 else rim(d, -d) + rim(-d, -d)
    c += rim(0, d)[..., None] * np.array([.42, .52, .55], np.float32) + warm[..., None] * np.array([.50, .27, .08], np.float32) * np.clip(y * 2.4 - .1, 0, 1)[..., None]
    if i > 2: c *= .78
    im = im.copy()
    im[..., :3] = np.minimum(np.clip(c, 0, 1) * 255, im[..., 3:]).astype(np.uint8)
    return im


def poster(a, sh):
    """Poster nhiều lớp: tia lửa bùng lên, nhóm người và tên vàng dựng thành poster, máy quay ghé từng người rồi lùi về"""
    W, H = sh.W, sh.H
    land = W > H
    U = H * .5625 * (1.12 if land else 1.0) if land or W / H > .6 else W           # một đơn vị ngang
    wide = clamp(W / U, 1, 2.6)
    spread = 1 + (wide - 1) * .55
    rng = np.random.default_rng(a.seed)
    cast = []
    for it in [c.strip() for c in a.cast.split(",") if c.strip()]:
        f, name = it, ""
        if ":" in it[2:]:
            i = it.index(":", 2)
            f, name = it[:i], it[i + 1:].strip()
        im = load(f, keep=True)
        ys, xs = np.flatnonzero(im[..., 3].max(1) > 20), np.flatnonzero(im[..., 3].max(0) > 20)
        if not len(ys): die(f"{f}: ảnh trong suốt hoàn toàn")
        cast.append((im[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1], unicodedata.normalize("NFC", name)))
    if not cast: die('poster cần --cast "a.png:TÊN,b.png:TÊN" (PNG đã tách nền)')
    if len(cast) > len(SPOTS): die(f"poster nhận nhiều nhất {len(SPOTS)} người")
    title = unicodedata.normalize("NFC", a.text).strip().upper()
    ember, base = rgb(a.accent2 or "#FF9A1E"), rgb(a.accent or "#DDB445")

    # ---------------------------------------------------------- các lớp
    big = 1 if max(W, H) >= 1500 else .6
    if a.wall:
        wl = cover(load(a.wall), round(W * 1.25), round(H * 1.25), a.focus)
        wl[..., 3] = 255
        wall = Sprite(cv2.convertScaleAbs(wl, alpha=.55), W * 1.25)
        wall.mips[0][..., 3] = 255
        for m in wall.mips: m[..., 3] = 255
    else:
        ww, wh = round(W * 1.25), round(H * 1.25)
        n1, n2 = noise(rng, ww, wh, 4, 7, .62), noise(rng, ww, wh, 26, 4, .7)
        yy, xx = np.linspace(-1, 1, wh, dtype=np.float32)[:, None], np.linspace(-1, 1, ww, dtype=np.float32)[None]
        lum = np.clip(.075 + .19 * n1 ** 2.0 + .055 * (n2 - .5), .012, 1) * np.clip(1.15 - .66 * (xx ** 2 * .7 + (yy + .15) ** 2 * .9), .12, 1.2)
        wall = Sprite(pack(lum[..., None] * np.array([.60, 1.0, .94], np.float32), np.ones_like(lum)), ww)
    rush = np.zeros((*wall.mips[1].shape[:2], 3), np.float32)                      # tường nhoè theo hướng lao tới
    src = wall.mips[1][..., :3]
    c = np.array([src.shape[1] * .5, src.shape[0] * .5])
    for i in range(20):
        z = 1 + .035 * i
        rush += cv2.warpAffine(src, np.float32([[z, 0, c[0] * (1 - z)], [0, z, c[1] * (1 - z)]]), (src.shape[1], src.shape[0]))
    rush = np.clip(rush / 20 * 2.3, 0, 255).astype(np.uint8)
    rush = Sprite(np.dstack([rush, np.full(rush.shape[:2], 255, np.uint8)]), wall.px)

    people = []
    for i, (im, name) in enumerate(cast):
        u, v, tall, Z = SPOTS[i]
        if len(cast) == 2: u = (-.17, .19)[i]                                      # hai người thì đứng hai bên, không ai giữa
        tall *= 1 + .42 * clamp((wide - 1) / .8)                                    # khung ngang: người to hơn, chân khuất sau đá
        h, w = im.shape[:2]
        tall *= clamp(.42 + .24 * h / w, .68, 1)                                        # ảnh nửa người: đừng phóng to như ảnh toàn thân
        lim = round(H * tall * 2.3)
        if h > lim: im = cv2.resize(im, (round(w * lim / h), lim), interpolation=cv2.INTER_AREA)
        h, w = im.shape[:2]
        fade = np.interp(np.arange(h), [h * (.80 if i else .90), h * .99], [1, 0]).astype(np.float32)[:, None, None]
        im = (im * fade).astype(np.uint8)
        im = relight(im, i, u)
        if (im[-1, :, 3] > 128).mean() > .04:                                      # ảnh cắt ngang thân: mép dưới tan vào bóng tối
            im = cv2.convertScaleAbs(im.astype(np.float32) * np.interp(np.arange(h) / h, [.86, 1], [1, 0]).astype(np.float32)[:, None, None])
        px = tall * H * w / h
        ghost = im.copy()
        ghost[..., :3] = 0
        ghost = cv2.resize(ghost, (max(2, w // 4), max(2, h // 4)), interpolation=cv2.INTER_AREA)
        people.append(dict(s=Sprite(im, px), g=Sprite(ghost, px), u=u * spread, v=v * H / U, h=tall * H / U, w=px / U, Z=Z, name=name))
    rk = Sprite(rocks(rng, round(max(W * 1.7, U * 2) * big), round(H * .62 * big)), max(W * 1.7, U * 2))
    rk_h = rk.px * rk.mips[0].shape[0] / rk.mips[0].shape[1] / U
    fl = [[cv2.resize(f, (q, q), interpolation=cv2.INTER_AREA) for q in (900, 450)] for f in flame(rng, 900)]

    seat = lambda s: ImageFont.truetype(a.font if a.font else WIDE if Path(WIDE).is_file() else FONT, s)
    size = round(150 * big)
    words, rows = title.split(), [title]
    if len(title) > 13 and len(words) > 1:                                         # tên dài: hai dòng cho đều
        k = min(range(1, len(words)), key=lambda k: abs(len(" ".join(words[:k])) - len(" ".join(words[k:]))))
        rows = [" ".join(words[:k]), " ".join(words[k:])]
    made = [gold(r, seat, size, base, rng, 1.12, .015) for r in rows]
    room = min(.84 * U * (1 + (wide - 1) * .5), .9 * W)
    fit = min([room / (g[0].shape[1] - size * .78) for g in made] + [(.125 if len(rows) > 1 else .16) * H / size])
    names = [Sprite(g[0], g[0].shape[1] * fit) for g in made]
    cap_h = size * .72 * fit / U
    step = cap_h * 1.72
    ty0 = .128 * H / U - step * (len(rows) - 1) * .62
    det = [s.strip() for s in unicodedata.normalize("NFC", a.details).split("|") if s.strip()][:3]
    info = []
    for i, s in enumerate(det):
        px = (.040 if i == 0 else .0245) * H * (1.22 if land else 1)
        f = bahn(round(px * 2), "Bold Condensed")
        im = plain(s.upper(), f, (250, 250, 246), round(px * 2))
        info.append(Sprite(im, min(im.shape[1] / 2, .86 * W)))
    tags = []
    for p in people:
        if not p["name"]:
            tags.append(None)
            continue
        s = round(130 * big)
        full, parts, w = gold(p["name"].upper(), lambda q: bahn(q, "Bold Condensed"), s, base, rng, 1.0, .0, 1.0)
        k = min(.108 * H / s, .60 * W / max(1, w - .7 * s))
        tags.append((Sprite(full, w * k), [(Sprite(l, l.shape[1] * k), Sprite(b, b.shape[1] * k), x * k) for l, b, x in parts], w * k, rng.permutation(len(parts))))
    head = []                                                                      # chữ đầu khung, đứng yên suốt video
    y_top = .070 if not land else .085
    hh = min(H, W * 1.25)

    def topline(text, y, px, kind, x, t0, room):
        if not text: return
        s = round(px * hh * 2)
        im = gold(text, lambda q: bahn(q, "Bold SemiCondensed"), s, base, rng, 1, .0, .3)[0] if kind == "gold" else \
            plain(text, bahn(s, "Bold Condensed" if kind == "white" else "Bold SemiCondensed"), (252, 252, 250) if kind == "white" else ((255, 226, 150), (244, 112, 40)), s, 0 if kind == "white" else .10)
        head.append((Sprite(im, min(im.shape[1] / 2, room * W)), x * W, y * H, t0))
    host = [s.strip() for s in a.host.split("|") if s.strip()][:2]
    side = .175 if not land else .12
    topline(unicodedata.normalize("NFC", a.time), y_top + .010, .030, "gold", side, .55, .27)
    for i, s in enumerate(host): topline(unicodedata.normalize("NFC", s), y_top + (.0 if len(host) > 1 else .008) + .024 * i * hh / H, .028, "gold", 1 - side, .55, .27)
    small = title if len(title) <= 22 else ""
    if a.date:
        topline("- " + small + " -" if small else "", y_top, .036, "amber", .5, 2.2, .42)
        topline(unicodedata.normalize("NFC", a.date), y_top + (.029 * hh / H if small else 0), .027, "white", .5, 2.25, .38)

    # ---------------------------------------------------------- mốc thời gian (0 = clip gốc giây 0.4)
    T_IN = 3.76                                                                    # chớp sáng thứ nhất, bắt đầu ghé người đầu
    hold, move = [2.19, 1.80, 1.60, 1.20, 1.60, 1.60], [.90, 1.45, 1.40, 1.30, 1.30]
    shots, t = [], T_IN
    for i in range(len(people)):
        shots.append((t, t + hold[i]))
        t += hold[i] + (move[i] if i + 1 < len(people) else 0)
    T_OUT = shots[-1][1]                                                           # chớp cầu vồng, máy quay lùi về
    T_WAVE = T_OUT + 1.72                                                          # chớp thứ ba kèm gợn nước
    total = sh.snap(max(T_WAVE + 3.6, a.dur or 0) / a.speed)

    def aim(p, i):
        """Máy quay đứng đâu để người này lấp khung: (cx, cy, cz)."""
        k = [1.62, 1.85, 1.90, 2.25, 2.25, 2.25][i] if not land else [1.40, 1.75, 1.6, 1.8, 1.9, 1.9][i]
        d = p["Z"] / k
        cz = p["Z"] - d
        side_ = 0 if i == 0 else (-.02 if p["u"] < 0 else .03) - (.12 if land else 0) * np.sign(p["u"] or 1)
        return p["u"] * p["Z"] - side_ * d, p["v"] * p["Z"] + (.5 * H / U - (.10 if i else .085) * H / U) * d, cz
    cams = [aim(p, i) for i, p in enumerate(people)]
    keys = [(0, (0, 0, .62)), (.55, (.10, 0, .62)), (1.1, (.02, -.01, .22)), (1.5, (.01, 0, .18)), (1.86, (0, 0, .02)), (3.0, (0, 0, 0)), (3.3, (0, .015, .10)), (3.45, (0, .02, .11))]
    for i, (s, e) in enumerate(shots):
        x, y, z = cams[i]
        if i == 0:
            keys += [(T_IN - .06, (x, y * .7, z * .66)), (T_IN, (x, y * .88, z * .84)), (T_IN + .75, (x, y * .92, z * .88)), (T_IN + 1.2, (x + .02, y, z)), (e, (x + (-.05 if len(people) > 1 else 0), y, z))]
        else: keys += [(s, (x, y, z)), (e, (x + .006, y - .004, z + .015))]
    x, y, z = cams[-1]
    keys += [(T_OUT + .52, (x, y, z * .97)), (T_OUT + .76, (x * .8, y * .75, z * .74)), (T_OUT + .94, (x * .4, y * .4, z * .42)), (T_OUT + 1.10, (0, 0, .015)), (total * a.speed + 1, (0, 0, .0))]

    def camera(t):
        for (a0, p), (b0, q) in zip(keys, keys[1:]):
            if t < b0:
                u = (t - a0) / (b0 - a0)
                e = .5 - .5 * math.cos(math.pi * u) if b0 - a0 > .32 else u
                return [mix(m, n, e) for m, n in zip(p, q)]
        return list(keys[-1][1])
    FIRE = (.10 * spread, .115 * H / U, 1.95)                                      # chỗ bùng lửa
    lone = 2 if len(people) > 2 else None
    burn = [(0, 0), (.50, 0), (.60, 1.12), (1.2, .95), (1.5, .92), (1.62, .72), (1.72, .46), (1.85, .30), (2.4, .24), (2.8, .22), (T_IN + 1.5, .24)]
    if lone: burn += [(shots[2][0] - 1.0, .30), (shots[2][0] - .5, 1.0), (shots[2][1], .95), (shots[2][1] + .9, .34)]
    burn += [(T_OUT, .35), (T_OUT + .5, .40), (T_OUT + .72, 1.0), (T_OUT + 1.08, .95), (T_OUT + 1.26, .12), (T_WAVE + 1, .06)]
    burn = sorted(burn)

    haze = cv2.resize(.35 + .95 * noise(rng, 270, 480, 3, 4), (W // 2, H // 2), interpolation=cv2.INTER_CUBIC)
    N = 620
    sp = dict(th=rng.uniform(0, 2 * math.pi, N), v=rng.gamma(1.5, .34, N) + .05, bend=rng.normal(0, .55, N), life=rng.uniform(.35, 1.3, N), ph=rng.uniform(0, 2, N), th_=rng.integers(1, 4, N))
    M = 46
    bk = dict(u=rng.uniform(-1, 1, M), v=rng.uniform(-1, 1, M), z=rng.uniform(.75, 2.1, M), r=rng.uniform(.004, .013, M), sp=rng.uniform(.015, .06, M), hot=rng.random(M))
    chips = []
    for _ in range(9):                                                             # mảnh đá, cánh hoa bay
        q = 96
        im, n = Image.new("L", (q, q)), rng.integers(5, 9)
        ang = np.sort(rng.uniform(0, 2 * math.pi, n))
        pts = [(q / 2 + math.cos(v) * q * r_ * .45, q / 2 + math.sin(v) * q * r_ * .34) for v, r_ in zip(ang, rng.uniform(.6, 1, n))]
        ImageDraw.Draw(im).polygon(pts, 255)
        m = cv2.GaussianBlur(np.asarray(im, np.float32) / 255, (0, 0), 1.2)
        tex = .10 + .75 * np.clip((noise(rng, q, q, 3, 4) - .45) * 2.2, 0, 1)
        chips.append(Sprite(pack(tex[..., None] * np.array([.92, .96, .90], np.float32), m), q))
    petal = Image.new("L", (96, 96))
    ImageDraw.Draw(petal).ellipse((8, 34, 88, 62), fill=255)
    pm = cv2.GaussianBlur(np.asarray(petal, np.float32) / 255, (0, 0), 2)
    chips += [Sprite(pack(np.broadcast_to(np.array([.95, .46, .62], np.float32), (96, 96, 3)), pm), 96)] * 2
    F = 30
    fly = dict(u=rng.uniform(-.75, .75, F), v=rng.uniform(-1, 1, F), z=rng.uniform(.55, 1.9, F), s=rng.uniform(.010, .030, F) * rng.choice([1, 1, 1, 2.1], F), k=rng.integers(0, len(chips), F), w=rng.uniform(-70, 70, F), sp=rng.uniform(.02, .07, F))

    def frame(t):
        t = t * a.speed
        cx, cy, cz = camera(t)

        def at(u, v, Z):
            """Vị trí px, độ phóng và độ mờ khi sát ống kính."""
            d = Z - cz
            if d < .10: return None
            return W / 2 + U * (u * Z - cx) / d, H / 2 + U * (v * Z - cy) / d, Z / d, clamp((d - .10) / .12)
        img = np.zeros((H, W, 3), np.uint8)
        if t < .56:
            rush.draw(img, W / 2, H / 2, 1.02 + .05 * t)
        else:
            p = at(0, 0, 3.6)
            wall.draw(img, clamp(p[0], W / 2 - W * .1, W / 2 + W * .1), clamp(p[1], H / 2 - H * .1, H / 2 + H * .1), max(1.0, p[2] * .97), blur=5 * (1 - seg(t, .6, 1.4)) * U / 1080)
        rush_ = 1 - seg(t, .60, 1.45)                                              # còn đang lao: mọi thứ nhoè
        soft = max(curve(t, [(3.40, 0), (3.50, 1), (3.74, 1), (3.78, 0)], lambda v: v), curve(t, [(T_OUT - .02, 0), (T_OUT + .16, 1), (T_OUT + .36, 1), (T_OUT + .52, 0)], lambda v: v))
        for i, (s, e) in enumerate(shots[:-1]):
            soft = max(soft, .30 * math.sin(math.pi * seg(t, e + .05, shots[i + 1][0] - .05)) ** 2)
        blur = soft * 26 * U / 1080

        fire = curve(t, burn, lambda v: v)
        fp = at(*FIRE)
        if fp and t < 2.6:                                                         # lúc bùng: từ mép phải trôi vào giữa
            m = 1 - seg(t, 1.6, 2.3)
            fp = (mix(fp[0], W * curve(t, [(.55, .97), (.72, .90), (.85, .80), (1.05, .68), (1.3, .61)], lambda v: v), m), mix(fp[1], H * .575, m), mix(fp[2], curve(t, [(.55, 1.30), (.9, 1.12), (1.4, .95)], lambda v: v), m), 1)
        elif fp and lone and shots[2][0] - 1.4 < t < shots[2][1] + .9:            # cảnh người thứ ba: lửa ở góc trái dưới, cạnh người
            m = min(seg(t, shots[2][0] - 1.0, shots[2][0] - .3), 1 - seg(t, shots[2][1], shots[2][1] + .8))
            fp = (mix(fp[0], .06 * W, m), mix(fp[1], .80 * H, m), mix(fp[2], 1.05, m), 1)
        elif fp and T_OUT + .5 < t < T_OUT + 1.5: fp = (.52 * W, .60 * H, .72, 1)
        if fire > .01 and fp:                                                      # lửa nằm sau nhóm người
            flick = 1 + .07 * math.sin(t * 37) + .05 * math.sin(t * 61 + 1)
            ignite(img, fp, fire * flick * (.30 if 2.6 < t < T_OUT and fire > .5 and len(people) > 2 else 1), t, rush_)
        for i in range(M):
            hot = clamp(fire * 1.1 + .15) if bk["hot"][i] < .75 else .55
            v = (bk["v"][i] * H / U * .9 - t * bk["sp"][i] * 1.4) % (1.8 * H / U) - .9 * H / U
            p = at(bk["u"][i] * wide * .75, v, bk["z"][i])
            if not p or t < .58: continue
            r = bk["r"][i] * U * p[2]
            if r > .05 * U: continue
            dot(img, p[0], p[1], r, np.array(ember if bk["hot"][i] < .6 else (255, 214, 120), np.float32) * (.45 + .5 * hot) * (1 if t > .7 else (t - .58) / .12))

        for i in sorted(range(len(people)), key=lambda i: -people[i]["Z"]):
            q = people[i]
            u, v = q["u"], q["v"] + q["h"] / 2
            back = seg(t, T_OUT + .90, T_OUT + 1.12) if t > T_OUT + .3 and len(people) > 1 else 1        # lúc lùi về: người trước ập vào sau cùng
            if i == 0:
                if t < 2.7:                                                        # đỉnh đầu nhô dần lên từ đáy khung
                    y = curve(t, [(.6, .80), (.8, .735), (1.0, .72), (1.5, .635), (1.6, .52), (1.7, .47), (1.8, .44), (1.9, .41), (2.0, .37), (2.1, .33), (2.2, .30), (2.4, .25), (2.7, .232)], lambda v: v)
                    v = cy + (y - .5) * H / U * (1 - cz) + q["h"] / 2
                u -= 1.15 * (1 - back) * wide
            elif i in (1, 2, 4, 5):
                u += np.sign(q["u"]) * curve(t, [(.6, .60), (1.0, .36), (1.5, .30), (1.64, .13), (1.82, 0)], lambda v: v)
                if q["u"] < 0: u -= .9 * (1 - seg(t, T_OUT + .84, T_OUT + 1.10)) * (t > T_OUT + .3 and len(people) - 1 != i)
            else: v += 1.5 * (1 - e_out(seg(t, 1.50, 2.35)))
            p = at(u, v, q["Z"])
            if not p or t < .62: continue
            near = clamp((p[2] / 2.4 - 1) * .9, 0, 1) * 5 * U / 1080
            q["g"].draw(img, p[0], p[1] + .012 * H * p[2], p[2] * 1.02, .62 * p[3] * seg(t, 1.8, 2.4), max(blur, .020 * U * p[2]))      # bóng đổ lên người phía sau
            q["s"].draw(img, p[0], p[1], p[2], p[3] * seg(t, .62, .74), max(blur, near, rush_ * 16 * U / 1080))
            if fp and fire > .5 and i == (1 if t < 2.6 else 0 if t < T_OUT else 2):                    # hắt sáng ra trước người
                ignite(img, fp, fire * (.22 if t < 2.6 else 1.0 if t < T_OUT else .45), t, 1, t > 2.6)
        p = at(0, .115 * H / U + rk_h / 2, .86)
        if p and t < 2.2:                                                          # lúc mở đầu: mép đá dâng lên che ngang vai người trước
            y = curve(t, [(.7, 1.02), (.9, .86), (1.1, .755), (1.5, .725), (1.6, .70), (1.8, .665)], lambda v: v) * H - .16 * rk_h * U * p[2]
            p = (p[0], mix(y + rk_h * U * p[2] / 2, p[1], seg(t, 1.75, 2.2)), p[2], p[3])
        if p and t > .7: rk.draw(img, p[0], p[1], p[2], p[3], max(blur, 9 * (1 - seg(t, 1.2, 1.7)) * U / 1080))
        for i in range(F):
            if t < 1.6: break
            v = (fly["v"][i] * H / U + t * fly["sp"][i]) % (1.9 * H / U) - .95 * H / U
            p = at(fly["u"][i] * wide * .8, v, fly["z"][i])
            if not p or p[2] > 5: continue
            c_ = chips[fly["k"][i]]
            clear = clamp(math.hypot((p[0] / W - .5) / .34, (p[1] / H - .27) / .20) * 2 - 1.6)      # tránh đậu lên mặt người
            if clear < .02: continue
            c_.draw(img, p[0], p[1], fly["s"][i] * U * p[2] / c_.px, p[3] * .95 * clear, max(blur, abs(p[2] - 1.2) * 1.6 * U / 1080), fly["w"][i] * t + i * 40)
        flash = white(t, 3.55, 3.68, .06, .05) + white(t, T_OUT + .13, T_OUT + .20, .09, .16)
        if flash > .01: leak(img, flash, t)

        back = T_OUT + .3 < t < T_OUT + 1.12                                       # lùi về: chữ lao từ đáy khung lên chỗ cũ
        if back:
            cx, cz = 0, lin_(t, [(T_OUT + .52, .52), (T_OUT + .74, .44), (T_OUT + .84, .36), (T_OUT + .96, .22), (T_OUT + 1.08, .015)])
            cy = lin_(t, [(T_OUT + .52, -.16), (T_OUT + .74, -.10), (T_OUT + .84, -.05), (T_OUT + .96, -.02), (T_OUT + 1.08, 0)]) * H / U
        w = t - T_WAVE
        if 0 <= w < 1.0: img = ripple(img, w)                                      # chữ nằm trên nên không bị gợn
        if t > 1.46 and not (back and t < T_OUT + .52):                                                               # tên sự kiện: rơi từ sát ống kính về chỗ
            drop = curve(t, [(1.46, 5.2), (1.62, 2.5), (1.72, 1.35), (1.80, 1.0)], lambda v: v)
            for i, s in enumerate(names):
                p = at(0, ty0 + step * i * drop + (drop - 1) * .075 * H / U, .80)
                if not p: continue
                s.draw(img, p[0], p[1], p[2] * drop, p[3] * seg(t, 1.46, 1.54), 7 * clamp((drop - 1.3) / 3) * U / 1080)
        for i, s in enumerate(info):
            q = seg(t, 2.36 + .10 * i, 2.62 + .10 * i)
            if not q or (back and t < T_OUT + .50): continue
            y = ty0 + step * (len(rows) - 1) + cap_h * .5 + (.052 + (0 if not i else .012 + .029 * i)) * (1.22 if land else 1) * H / U
            p = at(0, y, .74)
            if not p: continue
            s.draw(img, p[0], p[1], p[2], p[3] * min(1, .35 + q * 1.4), 6 * (1 - q) * U / 1080)
            if .3 < q < 1: s.draw(img, p[0], p[1], p[2], (1 - q) * 1.2, 5 * U / 1080, add=True)

        for i, tag in enumerate(tags):
            if tag: label(img, tag, i, t)
        for s, x_, y_, t0 in head:
            k = seg(t, t0, t0 + .30)
            if k: s.draw(img, x_, y_, 1, k, 3 * (1 - k) * U / 1080)
        return np.dstack([img, np.full((H, W), 255, np.uint8)])

    def dot(img, x, y, r, col):
        if not (-r < x < W + r and -r < y < H + r): return
        n = max(3, math.ceil(r * 1.4))
        x0, y0, x1, y1 = max(0, int(x) - n), max(0, int(y) - n), min(W, int(x) + n + 1), min(H, int(y) + n + 1)
        if x1 <= x0 or y1 <= y0: return
        gx, gy = np.arange(x0, x1) - x, np.arange(y0, y1)[:, None] - y
        m = np.clip((r - np.sqrt(gx * gx + gy * gy)) / max(1.2, r * .28) + .5, 0, 1)[..., None]
        img[y0:y1, x0:x1] = np.clip(img[y0:y1, x0:x1] + m * col, 0, 255)

    def ignite(img, p, k, t, rush_, sparks=True):
        """Cộng lửa vào ảnh ở nửa độ phân giải."""
        hw, hh_ = W // 2, H // 2
        x, y, s = p[0] / 2, p[1] / 2, p[2]
        span = 2.45 * U * s / 2
        f = fl[0 if t < 2.0 else 1][0 if span > 600 else 1]
        z = span / f.shape[0]
        ang = .05 * math.sin(t * 5)
        c, n = math.cos(ang) * z, math.sin(ang) * z
        o = f.shape[0] / 2
        lay = cv2.warpAffine(f, np.float32([[c, -n, x - c * o + n * o], [n, c, y - n * o - c * o]]), (hw, hh_), flags=cv2.INTER_LINEAR) * (255 * k)
        lay = lay * (np.array(ember, np.float32) / np.array([255, 154, 30], np.float32)) if ember != (255, 154, 30) else lay
        if rush_ > 0 and sparks and t < 2:                                         # vừa bùng: cả khung ngập cam
            lay = lay + np.array(ember, np.float32) * np.array([.62, .50, .30], np.float32) * (rush_ * min(1, k) * haze)[..., None]
        lay = np.clip(lay, 0, 255).astype(np.uint8)
        if sparks:
            can = np.zeros((hh_, hw, 3), np.uint8)
            age = (t + sp["ph"]) % sp["life"] / sp["life"]
            if t < 1.3: age = np.clip((t - .56) / sp["life"] * 1.3, 0, 1)          # vừa bùng: tất cả bay ra cùng lúc
            reach = sp["v"] * U * s / 2 * .95
            r1, r0 = reach * (1 - np.exp(-3.2 * age)), reach * (1 - np.exp(-3.2 * np.maximum(0, age - .012 - .018 * rush_)))
            hot = np.clip(1.15 - age, 0, 1) * min(1, k * 1.1)
            c1, n1_ = np.cos(sp["th"] + sp["bend"] * age), np.sin(sp["th"] + sp["bend"] * age)     # tia vụn bay cong
            cs, sn = np.cos(sp["th"] + sp["bend"] * (age - .03)), np.sin(sp["th"] + sp["bend"] * (age - .03))
            g_ = .16 * U * s / 2 * age ** 2
            for i in np.flatnonzero((hot > .05) & (k > .12)):
                q0, q1 = (x + cs[i] * r0[i], y + sn[i] * r0[i] + g_[i]), (x + c1[i] * r1[i], y + n1_[i] * r1[i] + g_[i])
                if not (-40 < q1[0] < hw + 40 and -40 < q1[1] < hh_ + 40): continue
                b = hot[i]
                cv2.line(can, (int(q0[0] * 8), int(q0[1] * 8)), (int(q1[0] * 8), int(q1[1] * 8)), (int(255 * b), int((150 + 90 * b) * b), int(90 * b * b)), max(1, int((.5 + .5 * sp["th_"][i]) * U / 1300 * min(2, s))), cv2.LINE_AA, 3)
            for i in range(0, N, 5):                                               # đốm than to, tròn méo, nhiều sắc
                if hot[i] < .1: continue
                rr = max(1.0, (.003 + .0075 * sp["ph"][i] / 2) * U * min(1.6, s) / 2 * 1.5)
                q = (int((x + cs[i] * r1[i] * 1.5) * 8), int((y + sn[i] * r1[i] * 1.6 - .1 * U * age[i]) * 8))
                tone = ((255, 176, 62), (255, 214, 120), (240, 120, 58), (232, 128, 104))[i // 5 % 4]
                cv2.ellipse(can, q, (int(rr * 8), int(rr * 8 * (.62 + .19 * (i % 3)))), i * 37 % 180, 0, 360, tuple(int(v * (.35 + .6 * hot[i])) for v in tone), -1, cv2.LINE_AA, 3)
            for i in range(3, N, 47):                                              # vài tia toé hình sao
                tw = math.sin(math.pi * ((t * 2.3 + sp["ph"][i]) % 1))
                if tw < .25 or k < .4: continue
                q = (x + cs[i] * r1[i] * .9, y + sn[i] * r1[i] * .9 + g_[i])
                for m in range(9):
                    g = m * .698 + i
                    e = (.008 + .018 * ((m * 7 + i) % 5) / 4) * U * min(1.5, s) / 2 * tw * 1.5
                    cv2.line(can, (int(q[0] * 8), int(q[1] * 8)), (int((q[0] + math.cos(g) * e) * 8), int((q[1] + math.sin(g) * e) * 8)), (255, 226, 140), 1, cv2.LINE_AA, 3)
            halo = cv2.GaussianBlur(cv2.resize(can, (hw // 2, hh_ // 2), interpolation=cv2.INTER_AREA), (0, 0), 3 * U / 1080)
            lay = cv2.add(cv2.add(lay, can), cv2.convertScaleAbs(cv2.resize(halo, (hw, hh_)), alpha=1.25))
        lay = cv2.resize(lay, (W, H), interpolation=cv2.INTER_LINEAR)
        img[:] = 255 - cv2.multiply(255 - img, 255 - lay, scale=1 / 255)           # hoà kiểu Screen để lõi không bệt

    def white(t, a_, b_, stay, fall): return seg(t, a_ - .10, b_) if t < b_ + stay else 1 - seg(t, b_ + stay, b_ + stay + fall)
    gy_, gx_ = np.mgrid[0:H // 8, 0:W // 8].astype(np.float32)
    gx_, gy_ = gx_ / (W / 8), gy_ / (H / 8)

    def leak(img, k, t):
        """Chớp trắng có vệt sáng màu trôi qua."""
        k = clamp(k)
        warm = np.exp(-(((gx_ - .3 - .5 * math.sin(t * 6)) / .5) ** 2 + ((gy_ - .25) / .4) ** 2))[..., None] * np.array([.0, 16, 95], np.float32)
        cool = np.exp(-(((gx_ - .75) / .4) ** 2 + ((gy_ - .75 - .2 * math.sin(t * 9)) / .3) ** 2))[..., None] * np.array([44, 0, 14], np.float32)
        lay = cv2.resize(np.clip(255 - (warm + cool) * (1.30 - k), 0, 255), (W, H), interpolation=cv2.INTER_CUBIC)
        q = k ** 1.2
        img[:] = np.clip(img * (1 + 3.4 * k) * (1 - q) + lay * q + np.array([46, 34, 24], np.float32) * k * (1 - k) * 2, 0, 255).astype(np.uint8)   # cháy sáng dần, không xám
        if .1 < k < .9:                                                            # vệt cầu vồng thấu kính sát đáy
            r = np.sqrt(((gx_ - .42) / .34) ** 2 + ((gy_ - 1.06) / .12) ** 2)
            bow = np.stack([np.exp(-((r - c_) / .24) ** 2) for c_ in (1.0, .80, .60)], 2) * 120 * math.sin(math.pi * k)
            img[:] = cv2.add(img, cv2.resize(bow, (W, H)).astype(np.uint8))

    def ripple(img, w):
        """Chớp trắng, bong bóng nước phồng lên, rồi gợn sóng ba màu lệch nhau lặng dần."""
        x, y = (gx_ - .5) * W / H, gy_ - .47
        r = np.sqrt(x * x + y * y) + 1e-3
        amp = .105 * (1 - w) ** 2.2 * seg(w, .10, .24)
        wave = np.sin(r * 21 - w * 24) * np.clip(r * 4 - .5, 0, 1) + .55 * np.sin(gx_ * 15 + w * 14) * np.sin(gy_ * 19 - w * 11) * np.clip(r * 3 - .4, 0, 1)
        zoom = 1 - .62 * (1 - seg(w, .08, .30)) ** 1.5                             # lúc đầu hình phóng to, mờ
        out = np.empty_like(img)
        for c_, k in enumerate((.70, 1.0, 1.34)):
            d = wave * amp * k
            mx, my = (.5 + (gx_ - .5) * (zoom - .05 * (1 - zoom) * k) + x / r * d * H / W) * W, (.47 + (gy_ - .47) * zoom + y / r * d) * H
            out[..., c_] = cv2.remap(img[..., c_], cv2.resize(mx, (W, H)), cv2.resize(my, (W, H)), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        k = 1 - seg(w, .10, .30)
        if k > 0:
            out = cv2.resize(cv2.GaussianBlur(cv2.resize(out, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), .5 + 7 * k * U / 1080), (W, H))
            R_ = .20 + .9 * w
            ball = np.clip((R_ - r) * 60, 0, 1)
            edge = np.exp(-((r - R_) / .012) ** 2)
            m = np.clip(ball * k * 1.25 + (1 - ball) * k * .30 - edge * .25, 0, 1) if w > .06 else np.clip(1.05 - .55 * np.abs(gx_ - .5) * (1 - gy_) - edge * .1, 0, 1)
            m = cv2.resize(m.astype(np.float32), (W, H))[..., None]
            out = np.clip(out * (1 - m) + 255 * m, 0, 255).astype(np.uint8)
        return out

    def label(img, tag, i, t):
        """Tên từng người: chữ hiện lẻ tẻ thành nét viền rồi đầy vàng; lúc đi thì ngược lại."""
        s, e = shots[i]
        s, e = s + [.55, .35, -.40, -.75, -.6, -.6][i], e - .06 if i < 3 else e - .30
        if not s <= t < e + .36: return
        side_ = 1 if i % 2 == 0 else -1
        x = W * (.5 + side_ * (.215 if not land else .20))
        x = clamp(x, tag[2] / 2 + .01 * W, W - tag[2] / 2 - .01 * W)
        y = H * [.545, .640, .610, .56, .60, .58][i]
        if land and i == 0: x, y = x + .06 * W, y - .13 * H                        # khung ngang: tránh tên sự kiện
        full, parts, _, order = tag
        n = len(parts)
        if s + .42 < t < e:
            full.draw(img, x, y)
            return
        for j, (line, body, dx) in enumerate(parts):
            o = order[j] / max(1, n)
            p = seg(t, s + .22 * o, s + .22 * o + .20) if t < e else 1 - seg(t, e + .18 * o, e + .18 * o + .18)
            if p <= 0: continue
            line.draw(img, x + dx, y, 1, min(1, p * 3))
            if p > .45: body.draw(img, x + dx, y, 1, min(1, (p - .45) / .35))
    cuts = [0, T_IN, *[s for s, _ in shots[1:]], T_OUT + .5, total * a.speed]      # tách cảnh để thay từng khúc trong CapCut
    for i, (s, e) in enumerate(zip(cuts, cuts[1:])):
        s, e = sh.snap(s / a.speed), sh.snap(e / a.speed)
        sh.scenes.append(Layer(f"canh{i + 1}", s, e - s, lambda t, s=s: frame(s + t)))
