"""Kiểu tear của introkit.py: tay cạy khe giấy, xé toạc, nhân vật chui ra thành poster. Không chạy riêng."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

from introlib import SERIF, WF, font, music, noise, on_beat, paste, solid  # noqa: E402  (nạp trước: thêm đường dẫn tới layerkit)
from intropost import aim, bahn, letters, two_lines, wrap  # noqa: E402
from layerkit import Layer, blank, cv2, die, e_out, fade, from_pil, load, mix, over, rgb, seg  # noqa: E402

# giây tính từ đầu mỗi người, đo từng khung clip gốc
FINGER, GRIP, RIP, POP, FLASH, POSTER = 0.92, 1.95, 2.20, 2.30, 2.6667, 2.80
# đường khe giấy: (x, y) theo bề ngang khung dọc, y tính từ giữa khung
OPEN = [(-.1, .20), (0, .155), (.138, .091), (.273, .049), (.382, .014), (.61, -.063), (.728, -.101), (.843, -.136), (1, -.175), (1.1, -.195)]      # đường giấy rách
GAP = [(2.20, .085), (2.2333, .185), (2.2667, .262), (2.30, .252)]                          # khe mở bao nhiêu phần bề cao, mỗi phía
BLUR = [(0, 0), (2.10, .045), (2.1333, .008), (2.1667, .045), (2.20, .05), (2.2333, .022), (2.2667, 0)]      # từ giây nào thì nhoè dọc bao nhiêu
# bàn tay dưới, đơn vị 1/780 bề ngang; gốc toạ độ là chỗ cổ tay chạm mép giấy. Mỗi thế tay: (nét từng ngón, nét ngón cái, mảng mu bàn tay, khe tối giữa hai ngón)
OPENED = ([[(121, 136), (96, 142), (67, 149), (57, 168), (41, 199), (31, 214), (34, 220), (43, 219), (53, 208), (68, 186), (80, 168), (97, 165)],
           [(303, 121), (283, 109), (262, 101), (238, 98), (212, 101), (180, 111), (150, 120), (130, 129), (118, 141), (100, 161), (83, 184), (76, 206), (68, 233), (69, 252), (71, 267), (77, 269), (84, 262), (89, 239), (94, 217), (101, 199), (118, 183)],
           [(141, 148), (128, 168), (119, 184), (108, 201), (113, 218), (119, 243), (122, 266), (127, 271), (134, 266), (138, 250), (137, 227), (133, 202), (150, 178), (159, 165), (166, 164)],
           [(168, 157), (161, 181), (153, 206), (155, 237), (158, 258), (163, 262), (169, 256), (172, 240), (173, 209), (181, 192), (187, 180)]],
          [(184, 183), (202, 177), (219, 169), (245, 166), (256, 160), (262, 148)],
          [(303, 121), (283, 109), (262, 101), (238, 98), (212, 101), (180, 111), (150, 120), (130, 129), (112, 150), (102, 164), (118, 183), (141, 160), (166, 166), (186, 183), (202, 177), (219, 169), (245, 166), (256, 160), (262, 148), (280, 134)],
          [(142, 147), (128, 163), (117, 184), (121, 181), (132, 166)])
SHUT = ([[(46, 164), (40, 184), (33, 206), (28, 226), (33, 229), (40, 226), (47, 215), (55, 196), (64, 176), (72, 158)],
         [(90, 150), (79, 171), (69, 189), (67, 214), (65, 236), (70, 254), (74, 268), (80, 268), (85, 261), (86, 244), (85, 225), (88, 204), (92, 192), (102, 176), (113, 158), (118, 148)],
         [(120, 144), (113, 160), (105, 180), (98, 198), (106, 213), (116, 237), (122, 258), (127, 261), (133, 256), (135, 242), (131, 220), (121, 196), (131, 172), (137, 158), (144, 156)],
         [(147, 142), (145, 160), (142, 180), (140, 197), (146, 213), (152, 236), (155, 246), (159, 246), (165, 238), (164, 222), (160, 205), (158, 192), (162, 177), (167, 166)]],
        [(166, 169), (175, 164), (189, 154), (205, 147), (221, 141), (229, 133), (230, 118)],
        [(100, 136), (150, 120), (230, 100), (230, 122), (229, 133), (221, 141), (205, 147), (189, 154), (175, 164), (166, 169), (156, 164), (144, 158), (128, 158), (100, 158)],
        [(115, 154), (108, 168), (104, 179), (107, 175), (116, 158)])      # lúc chưa xé: mu bàn tay còn sau giấy, chỉ ngón cái nằm dọc khe


def key(t, ks):
    return float(np.interp(t, [k[0] for k in ks], [k[1] for k in ks]))


def bend(pts, r=7.0, closed=False):
    """Đường gấp khúc bo góc nhẹ: khớp ngón gãy góc, đốt ngón thẳng, đúng kiểu tay truyện tranh."""
    p, out = [np.array(q, np.float64) for q in pts], []
    n = len(p)
    for i, q in enumerate(p):
        if not closed and i in (0, n - 1): out.append(q); continue
        a, b = p[i - 1] - q, p[(i + 1) % n] - q
        la, lb = max(1e-6, float(np.hypot(*a))), max(1e-6, float(np.hypot(*b)))
        a, b = q + a / la * min(r, la / 2), q + b / lb * min(r, lb / 2)
        out += [(1 - u) ** 2 * a + 2 * u * (1 - u) * q + u * u * b for u in np.linspace(0, 1, 9)]
    return out


def hand(U, skin, own, pose):
    """Bàn tay truyện tranh bám mép giấy, ngón chỉ xuống. Trả ảnh và vị trí gốc (cổ tay chạm mép giấy) trong ảnh."""
    if own:
        a = load(own, keep=True)
        if a[..., 3].min() > 250: die(f"{own} chưa tách nền")
        ys, xs = np.nonzero(a[..., 3] > 24)
        a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        k = 0.24 * U / a.shape[0]
        a = cv2.resize(a, (max(1, round(a.shape[1] * k)), max(1, round(a.shape[0] * k))), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
        return a, (a.shape[1] * .85, a.shape[0] * .12)
    k, S, x0, y0 = U / 780, 4, 20, 84
    z = k * S
    w, h = round(300 * z), round(200 * z)
    fingers, thumb, palm, gap = pose
    base = np.array(rgb(skin), np.float32)
    pale = np.clip(base * np.array([1.005, 1.09, 1.05], np.float32), 0, 255)       # mu bàn tay ngả kem, ngón ngả hồng
    dusk = base * np.array([.86, .78, .80], np.float32)

    def at(pts): return [((x - x0) * z, (y - y0) * z) for x, y in pts]

    def mask(q):
        m = Image.new("L", (w, h))
        ImageDraw.Draw(m).polygon(at(q), fill=255)
        return np.asarray(m, np.float32) / 255
    rgb_, al = np.zeros((h, w, 3), np.float32), np.zeros((h, w), np.float32)

    def fill(q, tone, dx, dy, deep=1.0):
        """Tô một mảng; mép phía (dx, dy) tối dần cho có khối."""
        m = mask(q)
        inner = cv2.GaussianBlur(cv2.warpAffine(m, np.float32([[1, 0, -dx * z], [0, 1, -dy * z]]), (w, h)), (0, 0), 1.3 * z)
        s = np.clip(1.15 - inner * 1.3, 0, 1)[..., None] * deep
        c = tone * (1 - s) + tone * (dusk / base) * s
        rgb_[:] = rgb_ * (1 - m[..., None]) + c * m[..., None]
        np.maximum(al, m, out=al)

    def stroke(q, thick=1.9, taper=(1, 1)):
        """Nét mực: đầu cuối thuôn nhọn."""
        p = np.array(at(q))
        d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
        t = np.arange(0, d[-1], max(.5, .35 * z))
        x, y = np.interp(t, d, p[:, 0]), np.interp(t, d, p[:, 1])
        r = np.full(len(t), thick * z / 2)
        if taper[0]: r *= np.clip(.25 + t / (16 * z), 0, 1)
        if taper[1]: r *= np.clip(.25 + (d[-1] - t) / (16 * z), 0, 1)
        m = Image.new("L", (w, h))
        dr = ImageDraw.Draw(m)
        for a, b, c in zip(x, y, r): dr.ellipse((a - c, b - c, a + c, b + c), fill=255)
        ink(np.asarray(m, np.float32) / 255)

    def ink(m):
        rgb_[:] = rgb_ * (1 - m[..., None]) + np.array([26, 14, 20], np.float32) * m[..., None]
        np.maximum(al, m, out=al)
    yy = (np.arange(h, dtype=np.float32) / z + y0)[:, None, None]
    down_ = np.clip((yy - 146) / 44, 0, 1)
    tone = pale * (1 - down_) + base * down_                             # hồng dần về đầu ngón
    f = [bend(q) for q in fingers]
    side = np.clip((np.arange(w, dtype=np.float32)[None, :, None] / z + x0 - 206) / 26, 0, 1)       # bóng chỉ ở mép dưới ngón cái, không vắt ngang gốc ngón
    fill(f[0], np.broadcast_to(base, (h, w, 3)), 3.5, 1.5)
    stroke(f[0], taper=(0, 0))
    fill(f[1], tone, 3.5, 0, np.clip((yy - 178) / 12, 0, 1))
    fill(bend(palm, 9, True), tone, 0, 3.5, .55 * side)
    for q in f[2:]: fill(q, tone, 3.5, 0, np.clip((yy - 178) / 12, 0, 1))
    ink(mask(gap))
    for i, q in enumerate(f[1:]): stroke(q, taper=(i > 0 or pose is OPENED, 1))
    stroke(bend(thumb, 9), taper=(1, 1))
    a = np.dstack([rgb_ * al[..., None], al * 255])
    a = cv2.resize(a, (round(300 * k), round(200 * k)), interpolation=cv2.INTER_AREA)
    return np.clip(a, 0, 255).astype(np.uint8), ((303 - x0) * k, (121 - y0) * k)


def ease(a, b, v): return (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))


def sheet(W, H, U, rift, rng):
    """Tờ giấy kem loang màu nước; khe là mảng cọ xám loang tím, trên có viền trắng và vài sợi mảnh, dưới toả lông tơ."""
    warm, tone = noise(W, H, 3, rng, 3), noise(W, H, 5, rng, 5)
    x = np.linspace(0, 1, W, dtype=np.float32)[None]
    p = np.array([249, 248, 245], np.float32) + (tone[..., None] - .5) * np.array([5, 6, 8], np.float32)
    p += (np.clip(warm - .45, 0, 1) * np.clip(1 - x * 2.2, 0, 1))[..., None] * np.array([6, -14, -30], np.float32)
    mid_ = rift(np.arange(W))
    r0, r1 = max(0, int(mid_.min() - .10 * U)), min(H, int(mid_.max() + .15 * U))
    band, hh = p[r0:r1], r1 - r0
    q = (np.arange(r0, r1, dtype=np.float32)[:, None] - mid_[None]) / U          # cách đường rách bao xa
    X = np.repeat(x, hh, 0)

    def brush(cu, cv, shear):
        """Vân cọ chạy dọc khe: nhiễu kéo dài theo chiều khe."""
        g = cv2.resize(rng.random((cv, cu)).astype(np.float32), (1024, 1024), interpolation=cv2.INTER_CUBIC)
        return cv2.remap(g, X * 1023, np.clip((q + .11 + shear * (X - .5)) / .28 * 1023, 0, 1023).astype(np.float32), cv2.INTER_LINEAR)
    n1, n2, n3 = brush(6, 34, .02), brush(11, 90, -.03), brush(5, 12, .05)
    soft = lambda ks, vs: cv2.GaussianBlur(np.interp(x, ks, vs).astype(np.float32), (0, 0), .05 * W, borderType=cv2.BORDER_REPLICATE)
    top = soft([0, .2, .5, .8, 1], [.002, -.008, -.036, -.032, -.026])
    bot = soft([0, .12, .3, .5, .8, 1], [.080, .066, .046, .034, .030, .034])
    env = soft([0, .10, .24, .8, 1], [.40, .62, 1, .95, .75])
    v = q + (n3 - .5) * .022 + (n1 - .5) * .014

    def lay(color, k):
        nonlocal band
        k = np.clip(k, 0, 1)[..., None]
        band[:] = band * (1 - k) + color * k
    grey = np.array([.985, .99, 1.02], np.float32)
    fur = ease(-.012, .004, v - bot) * (1 - ease(.010, .078, v - bot))
    lay((208 + (n1 - .5) * 54 + (n2 - .5) * 40)[..., None] * grey, fur * (.45 + .55 * n2) * env * .95)
    core = ease(-.006, .006, v - top) * (1 - ease(-.012, .010, v - bot))
    body = (166 + (n1 - .5) * 62 + (n2 - .5) * 48 + (n3 - .5) * 26)[..., None] * grey
    lilac = np.clip((noise(W, hh, 6, rng, 3) - .54) * 3.2 + ease(.16, .02, X) * .5, 0, 1)[..., None]       # vệt loang tím nhạt
    lay(body * (1 - lilac * .75) + np.array([206, 211, 229], np.float32) * lilac * .75, core * env * .88)
    lay(np.array([253, 253, 252], np.float32), np.exp(-((v - top + .009) / .0065) ** 2) * .85 * np.clip(x * 5, 0, 1))
    lay(np.array([252, 252, 253], np.float32), np.clip((brush(4, 40, .10) - .70) * 3, 0, 1) * fur * .55)

    def hair(a, b, off, k, thick):
        """Sợi mảnh hơi lệch hướng khe, hai đầu nhạt dần."""
        u = np.linspace(a, b, 80)
        c = np.stack([u * W, rift(u * W) + off(u) * U - r0], 1)
        m = np.zeros((hh, W), np.uint8)
        cv2.polylines(m, [np.round(c * 8).astype(np.int32)], False, 255, max(1, round(U * thick)), cv2.LINE_AA, 3)
        e = np.clip(np.minimum(x[0] - a, b - x[0]) / (.22 * (b - a)), 0, 1)
        lay(np.array([128, 129, 134], np.float32), cv2.blur(m, (5, 3)).astype(np.float32) / 255 * e[None] * k)
    at_top = lambda u: np.interp(u, x[0], top[0])
    wave = [rng.uniform(0, 6.3, 2) for _ in range(9)]

    def near(i, base, slope, c): return lambda u: base(u) + slope * (u - c) + .0022 * np.sin(5 * u + wave[i][0]) + .0012 * np.sin(13 * u + wave[i][1])
    flat = lambda u: np.zeros_like(u)
    for i, (a, b, base, d, slope, k, thick) in enumerate([
            (.06, .72, at_top, -.016, -.008, .50, .0014), (.30, 1.08, at_top, -.020, -.016, .42, .0016), (.14, .52, at_top, -.010, -.012, .35, .0022),
            (.46, 1.08, at_top, -.006, -.040, .42, .0030), (.66, 1.08, at_top, .000, -.050, .40, .0042),
            (.30, .46, flat, .064, -.07, .80, .0026), (.12, .40, flat, .086, -.03, .30, .0018), (.50, .94, flat, .052, .035, .30, .0024), (.24, .78, flat, .078, .02, .20, .0030)]):
        hair(a, b, near(i, lambda u, f=base, d=d: f(u) + d, slope, a), k, thick)
    return np.clip(p, 0, 255)


def line(s, cap, maxw, color, U, track=.04, lean=.2, space=1.25):
    """Dòng chữ hoa nghiêng, chữ hoa cao cap, bóng mềm lệch xuống phải. Trả ảnh, lề quanh chữ, bề rộng chữ, chỗ chân dòng."""
    size = cap / .7
    for _ in range(5):
        g, w, h = letters(s, size, "Bold SemiCondensed", .018, lean, track, space)
        if w <= maxw: break
        size *= .995 * maxw / w
    f = bahn(size)
    top = -min(f.getbbox(c, anchor="ls")[1] for c in s if c != " ")       # từ chân dòng lên đỉnh dấu
    pad = round(U * .03)
    m = np.zeros((round(h) + 2 * pad, round(w) + 2 * pad), np.uint8)
    for q, x, y in g:
        x, y = round(x) + pad, round(y) + pad
        v = m[y:y + q.shape[0], x:x + q.shape[1]]
        np.maximum(v, q[:v.shape[0], :v.shape[1]], out=v)
    return shaded(m, color, U), pad, w, pad + top


def stack(s, cap, maxw):
    """Dòng quá dài thì tách hai hàng cân nhau, chữ khỏi bị thu nhỏ tí xíu."""
    _, w, _ = letters(s, cap / .7, "Bold SemiCondensed", .018, .2, .05, 1.25)
    return two_lines(s, "") if w > maxw * 1.45 and " " in s else [s]


def shaded(m, color, U):
    n = U * .009
    s = cv2.GaussianBlur(cv2.warpAffine(m, np.float32([[1, 0, n], [0, 1, n * 1.1]]), m.shape[::-1]), (0, 0), U * .0055)
    return over(solid((58, 62, 74), s / 255. * .72), solid(rgb(color), m / 255.))


def lines(s, size, maxw, rows, U):
    """Câu giới thiệu: chữ có chân, nghiêng, tối đa mấy dòng."""
    p = WF + "cambriaz.ttf"
    for _ in range(12):
        f = font(p if Path(p).is_file() else SERIF, size)
        rs = wrap(s, f, maxw)
        if len(rs) <= rows and (len(rs) < 2 or " " in rs[-1]) and all(f.getlength(r) <= maxw for r in rs): break
        size *= .93
    pad, step = round(U * .03), round(size * 1.42)
    m = Image.new("L", (round(maxw) + 2 * pad, step * len(rs) + 2 * pad))
    for i, r in enumerate(rs): ImageDraw.Draw(m).text((pad, pad + i * step), r, 255, f)
    return shaded(np.asarray(m), "#0C0C0E", U), pad


def spread(a, p):
    """Chữ mở từ giữa ra hai bên, mép đang mở bị kéo thành vệt ngang. p 0-1."""
    if p >= 1: return a
    h, w = a.shape[:2]
    half, tail = max(1.0, w / 2 * p), w * .10
    x = np.arange(w, dtype=np.float32) - w / 2
    src = np.clip(x, -half, half) + w / 2
    g = cv2.remap(a, np.repeat(src[None], h, 0).astype(np.float32), np.repeat(np.arange(h, dtype=np.float32)[:, None], w, 1), cv2.INTER_LINEAR)
    return (g * (np.abs(x) < half + tail)[None, :, None]).astype(np.uint8)


def flare(a, k):
    """Loé cháy sáng kiểu phim âm bản: chỗ sáng cháy trắng, chỗ tối nổi màu gắt, đen vẫn đen."""
    if k <= 0: return a
    al = a[..., 3:].astype(np.float32)
    c = a[..., :3].astype(np.float32) / np.maximum(al, 1)
    g = np.power(np.clip(c, 0, 1), np.array([.62, .54, .46], np.float32)) * 1.2 - .05
    m = g.mean(2, keepdims=True)
    g = m + (g - m) * 1.4 + np.clip(.45 - m, 0, 1) * np.array([-.10, .13, .13], np.float32)      # vùng tối ngả xanh rêu
    g = np.clip(g, 0, 1)
    return np.concatenate([(c * (1 - k) + g * k) * al, al], 2).clip(0, 255).astype(np.uint8)


def tear(a, sh):
    W, H, U = sh.W, sh.H, min(sh.W, sh.H)
    land = W >= H
    beat, at0 = music(a, sh)
    each = sh.snap(on_beat(a.each or 6.0, beat, 2))
    if each < 3.4: die("tear cần --each từ 3.4 giây trở lên (2,8 giây đầu là đoạn cạy và xé)")
    colors = [c.strip() for c in a.colors.split(",")] if a.colors_set else ["#A30E10"]
    T = 0.0
    for i, p in enumerate(a.people):
        _tear(a, sh, p, i, T, each, colors[i % len(colors)], W, H, U, land)
        T += each
    return at0


def _tear(a, sh, p, i, T, each, red, W, H, U, land):
    rng = np.random.default_rng(a.seed + i)
    amp = W if not land else .78 * H

    def curve(ks):
        u = np.linspace(-.1, 1.1, 241)
        v = np.interp(u, [q[0] for q in ks], [q[1] for q in ks])
        v = np.convolve(np.pad(v, 12, mode="reflect", reflect_type="odd"), np.hanning(27)[1:-1] / np.hanning(27).sum(), "valid")      # bớt góc gãy giữa các điểm đo
        return lambda x: (.515 * H + np.interp(np.asarray(x, np.float64) / W, u, v) * amp).astype(np.float32)
    rift = curve(OPEN)
    whole = sheet(W, H, U, rift, rng)
    x, y = np.arange(W), np.arange(H, dtype=np.float32)[:, None]
    rough = np.interp(x, np.linspace(0, W, 90), rng.normal(0, .0004 * H, 90)) + np.interp(x, np.linspace(0, W, 14), rng.normal(0, .0009 * H, 14))
    up = np.clip(rift(x)[None] + rough[None] - y + .5, 0, 1)
    lip = [up, 1 - up]                                                   # tờ trên, tờ dưới
    paper = [solid(whole, m) for m in lip]
    dark = [cv2.GaussianBlur(cv2.copyMakeBorder(m.astype(np.float32), H // 3, H // 3, W // 8, W // 8, cv2.BORDER_REPLICATE), (0, 0), .017 * H)[H // 3:-(H // 3), W // 8:-(W // 8)] for m in lip]
    far = np.clip(np.array([228, 230, 234], np.float32) + (noise(W, H, 4, rng, 4)[..., None] - .5) * 9, 0, 255)
    (h0, (ox, oy)), (h1, _) = (hand(U, a.skin, a.hand, q) for q in (OPENED, SHUT))
    ax, ay = .388 * W, float(rift(.388 * W)) + .018 * H                  # cổ tay chạm mép giấy dưới

    def down(img, dy): return cv2.warpAffine(img, np.float32([[1, 0, 0], [0, 1, dy]]), (W, H), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))

    def gap(t): return 0 if t + 1e-3 < RIP else H * (key(t, GAP) + (.038 * min(1, (t - 2.30) / 5.6) if t > 2.30 else 0))

    def smear(t): return next(k for s, k in reversed(BLUR) if t + 1e-3 >= s) * H

    def light(t):
        """Đèn chập chờn từng khung từ lúc giấy rách."""
        return 1.0 if t + 1e-3 < POP else 1 - .13 * float(np.random.default_rng(int(t * 30 + 1e-3) + 991 * i).random()) ** 1.3 - .03

    def finish(f, t):
        k = smear(t)
        if k > 1.5: f = cv2.blur(f, (1, max(1, round(k))), borderType=cv2.BORDER_REPLICATE)
        if FLASH <= t + 1e-3 < POSTER and not a.no_flash: return flare(f, 1.0)
        g = light(t)
        if g < 1: f = cv2.multiply(f, (g, g, g, 1.0))
        return f

    def gripping(t):
        """Bàn tay dưới trên khung trống, chưa tính khe mở."""
        f = blank(W, H)
        if t < FINGER: return f
        q, z = seg(t, FINGER, GRIP), e_out(seg(t, RIP - .03, 2.2667))
        dx, dy = mix(mix(.122, .090, q), 0, z), mix(mix(-.170, -.033, q), 0, z)
        M = np.float32([[1, 0, ax - ox + dx * U], [0, 1, ay - oy + dy * U]])
        f = cv2.warpAffine(h1 if t + 1e-3 < RIP else h0, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
        if t + 1e-3 < RIP: f = (f * (1 - lip[0])[..., None]).astype(np.uint8)    # ngón tay từ trong khe thò ra
        return f
    turn = .503 * H   # tâm xoay nửa vòng ra bàn tay trên

    def upper(t):
        g = gripping(t)[::-1, ::-1]
        f = down(g.copy(), 2 * turn - H)
        if t + 1e-3 < RIP: f = (f * (1 - lip[1])[..., None]).astype(np.uint8)
        return f

    opaque = lambda c: np.dstack([c, np.full((H, W), 255, np.uint8)]).astype(np.uint8)
    full, deep, q4 = opaque(whole), opaque(far), (max(8, W // 4), max(8, H // 4))
    small = [cv2.resize(m, q4, interpolation=cv2.INTER_AREA) for m in dark]          # bóng mờ sẵn nên tính ở cỡ 1/4 cho nhanh
    edge = .60 + .22 * np.clip(1 - np.linspace(0, 2.2, q4[0], dtype=np.float32), 0, 1)[None]

    def ground(t):
        if t + 1e-3 < RIP: return finish(full, t)
        z = q4[1] / H
        s = np.maximum(*(cv2.warpAffine(m, np.float32([[1, 0, 0], [0, 1, d * z]]), q4) for m, d in zip(small, (.010 * H - gap(t), gap(t) - .004 * H))))
        k = cv2.resize(1 - edge * np.clip(s * 1.3, 0, 1) ** 1.5, (W, H), interpolation=cv2.INTER_LINEAR)
        return finish(cv2.merge([*(cv2.multiply(c, k, dtype=cv2.CV_8U) for c in cv2.split(deep)[:3]), deep[..., 3]]), t)
    sh.scenes.append(Layer(f"nen-giay-{i + 1}", T, each, ground))
    D = each - sh.snap(RIP)
    s0 = sh.snap(RIP)
    sh.overlays.append(Layer(f"giay-tren-{i + 1}", T + s0, D, lambda t: finish(down(paper[0], -gap(s0 + t)), s0 + t)))
    title, role, big = (a.team or p.role).upper(), (p.role if a.team else "").upper(), p.name.upper()
    heads = stack(title, .100 * U, .93 * W if not land else .52 * W) if title else []
    more = .034 if len(heads) > 1 else 0.0                               # tiêu đề hai hàng: người thấp xuống nhường chỗ
    # --- người đặt trước để câu giới thiệu né ra
    im, fx, fy, _ = aim(p, W, H, (.54 if not land else .53) * W, ((.115 if not land else .10) + more) * H, (.235 if not land else .36) * H, (1.16 if not land else .80) * W)
    fig = paste(blank(W, H), im, fx, fy)

    # --- chữ
    s1 = sh.snap(2.7333)
    top, low = [], []
    for n, q in enumerate(heads):
        im, pad, w, base = line(q, (.100 if not more else .078) * U, .93 * W if not land else .52 * W, red, U, .085, .2, 1.5)
        top.append((im, .034 * W - pad, ((.0875 if not land else .135) - (.027 if more else 0)) * H + n * .112 * U - base))
    if p.line:
        y0 = (.122 if not land else .185) * H + more * H
        near = np.flatnonzero((fig[round(y0):round(y0 + .10 * H), :, 3] > 90).any(0))
        free = (near[0] if len(near) else W) - .085 * W                  # chỗ trống bên trái người
        im, pad = lines(p.line.upper(), .038 * U, min(max(free, .27 * W), (.56 if not land else .34) * W), 5, U)
        top.append((im, .056 * W - pad, y0 - pad))
    more = 0.0
    if big:
        wide = .86 * W if not land else .50 * W
        rows = stack(big, .088 * U, wide)
        for n, q in enumerate(rows[::-1]):
            im, pad, w, base = line(q, .088 * U, wide, "#060607", U, .035)
            low.append((im, .968 * W - w - pad, (.9665 if not land else .955) * H - n * .122 * U - base))
        more = (len(rows) - 1) * .122 * U
    if role:
        im, pad, w, base = line(role, .049 * U, .60 * W, red, U, .085)
        low.append((im, .978 * W - w - pad, (.9015 if not land else .845) * H - more - base))

    def words(rows):
        full = blank(W, H)
        for im, x, y in rows: paste(full, im, x, y)

        def fn(t):
            f = full
            if t < .0657 and not a.no_flash:                             # hai khung cuối của chớp: chữ mờ, đang kéo rộng ra
                q, k = (.55, .16) if t < .0323 else (.92, .40)
                f = blank(W, H)
                for im, x, y in rows: paste(f, fade(spread(im, q), k), x, y)
            return finish(f, s1 + t)
        return fn
    if top: sh.overlays.append(Layer(f"chu-tren-{i + 1}", T + s1, each - s1, words(top)))
    s2 = sh.snap(FINGER)
    sh.overlays.append(Layer(f"tay-tren-{i + 1}", T + s2, each - s2, lambda t: finish(down(upper(s2 + t), -gap(s2 + t)), s2 + t)))
    # --- người
    def man(t):
        t += s0
        f = fig
        if t + 1e-3 < POP: f = (fig * (1 - down(lip[0].astype(np.float32), -gap(t)))[..., None]).astype(np.uint8)     # còn nấp sau tờ giấy trên
        return finish(f, t)
    sh.overlays.append(Layer(f"nguoi-{i + 1}", T + s0, D, man))

    def lower(t):
        t += s2
        f = gripping(t)
        if t + 1e-3 >= RIP: f = down(over(paper[1], f), gap(t))
        return finish(f, t)
    sh.overlays.append(Layer(f"giay-duoi-{i + 1}", T + s2, each - s2, lower))
    if low: sh.overlays.append(Layer(f"chu-duoi-{i + 1}", T + s1, each - s1, words(low)))
