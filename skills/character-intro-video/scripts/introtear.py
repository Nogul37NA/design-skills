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
OPEN = [(-.1, .20), (0, .155), (.138, .091), (.273, .049), (.382, .014), (.61, -.063), (.728, -.101), (.843, -.136), (1, -.175), (1.1, -.195)]      # đường giấy rách, sát mép trên của khe
SLIT = [(-.1, .215), (0, .180), (.128, .128), (.256, .074), (.385, .030), (.526, -.030), (.667, -.077), (.769, -.105), (1, -.172), (1.1, -.198)]
GAP = [(2.20, .085), (2.2333, .185), (2.2667, .262), (2.30, .252)]                          # khe mở bao nhiêu phần bề cao, mỗi phía
BLUR = [(0, 0), (2.10, .045), (2.1333, .008), (2.1667, .045), (2.20, .05), (2.2333, .022), (2.2667, 0)]      # từ giây nào thì nhoè dọc bao nhiêu
# bàn tay dưới, đơn vị 1/780 bề ngang; gốc toạ độ là chỗ cổ tay chạm mép giấy
PALM = [(303, 121), (283, 108), (262, 100), (235, 97), (205, 102), (175, 112), (145, 124), (122, 133), (110, 145), (118, 156), (140, 160), (165, 168), (188, 182),
        (200, 178), (215, 169), (240, 163), (256, 156), (263, 148), (282, 135)]
THUMB = [(104, 172), (148, 140), (180, 128), (205, 120), (226, 116), (234, 122), (229, 135), (211, 146), (190, 154), (172, 164), (150, 166), (125, 170)]      # lúc chưa xé: lòng bàn tay còn sau giấy, chỉ ngón cái nằm dọc khe
FINGERS = [[(126, 132), (95, 143), (66, 151), (57, 166), (44, 191), (32, 213), (34, 219), (42, 217), (56, 200), (72, 181), (84, 167), (108, 160), (124, 148)],
           [(142, 140), (112, 160), (87, 186), (76, 201), (70, 225), (67, 250), (70, 265), (78, 268), (84, 260), (89, 235), (99, 210), (114, 192), (140, 164), (156, 152)],
           [(168, 148), (136, 182), (110, 204), (112, 221), (121, 245), (122, 264), (130, 270), (137, 264), (137, 240), (131, 215), (152, 190), (178, 166)],
           [(190, 170), (176, 190), (158, 200), (152, 212), (157, 240), (159, 257), (166, 262), (172, 255), (173, 234), (172, 212), (187, 196), (204, 176)]]
TIGHT = [(100, 150), (84, 175), (70, 205), (68, 228), (67, 250), (70, 265), (78, 268), (84, 260), (87, 235), (92, 212), (104, 188), (116, 166), (122, 150)], \
        [(150, 140), (128, 166), (102, 197), (108, 221), (121, 245), (122, 264), (130, 270), (137, 264), (137, 240), (129, 215), (126, 198), (142, 172), (160, 150)], \
        [(176, 150), (160, 172), (150, 196), (150, 215), (157, 240), (159, 257), (166, 262), (172, 255), (173, 234), (168, 212), (167, 190), (172, 172), (184, 158)]      # ngón 2, 3, 4 lúc chưa xé


def key(t, ks):
    return float(np.interp(t, [k[0] for k in ks], [k[1] for k in ks]))


def smooth(pts, n=9):
    """Đường cong khép kín đi qua các điểm."""
    p = np.array(pts, np.float64)
    a, b, c, d = np.roll(p, 1, 0), p, np.roll(p, -1, 0), np.roll(p, -2, 0)
    u = np.linspace(0, 1, n, endpoint=False)[None, :, None]
    a, b, c, d = (q[:, None] for q in (a, b, c, d))
    return (0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3)).reshape(-1, 2)


def hand(U, skin, own, palm):
    """Bàn tay truyện tranh bám mép giấy, ngón chỉ xuống. Trả ảnh và vị trí gốc (cổ tay chạm mép giấy) trong ảnh."""
    if own:
        a = load(own, keep=True)
        if a[..., 3].min() > 250: die(f"{own} chưa tách nền")
        ys, xs = np.nonzero(a[..., 3] > 24)
        a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        k = 0.24 * U / a.shape[0]
        a = cv2.resize(a, (max(1, round(a.shape[1] * k)), max(1, round(a.shape[0] * k))), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
        return a, (a.shape[1] * .85, a.shape[0] * .12)
    k, S, x0, y0 = U / 780, 3, 20, 84
    size = (round(300 * k * S), round(200 * k * S))
    base, line = np.array(rgb(skin), np.float32), max(1.0, 1.9 * k * S)
    pale, dark = np.clip(base * 1.02 + 6, 0, 255), base * np.array([.86, .80, .82])

    def at(pts): return [((x - x0) * k * S, (y - y0) * k * S) for x, y in pts]
    im = Image.new("RGBA", size, (*(int(v) for v in base), 0))
    d = ImageDraw.Draw(im)
    ink, wide = (14, 10, 12, 255), round(line * 2)

    def fill(q, c, shade):
        m = Image.new("L", size)
        ImageDraw.Draw(m).polygon(q, fill=255)
        layer = Image.new("RGBA", size, (*(int(v) for v in c), 255))
        if shade:                                                        # cạnh phải ngón tay tối hơn
            v = np.asarray(m, np.float32)
            v = np.clip(v - cv2.warpAffine(v, np.float32([[1, 0, -4 * k * S], [0, 1, -1.2 * k * S]]), size), 0, 255).astype(np.uint8)
            v[:round((178 - y0) * k * S)] = 0                           # gốc ngón liền với mu bàn tay, không đổ tối
            layer.paste(tuple(int(v) for v in dark) + (255,), (0, 0), Image.fromarray(v))
        im.paste(layer, (0, 0), m)
    open_ = palm is PALM
    f = [at(smooth(q)) for q in (FINGERS if open_ else (FINGERS[0], *TIGHT))]
    p = at(smooth(palm))
    d.line(f[0] + f[0][:2], fill=ink, width=wide, joint="curve")
    d.line(p[:154] if open_ else p + p[:2], fill=ink, width=wide, joint="curve")      # cổ tay khuất sau giấy: không có viền
    fill(f[0], base, True)
    fill(p, pale, False)
    for q, cut in zip(f[1:], (3, 2, 2)):                                 # ngón sau đè ngón trước, nét viền chạy vào mu bàn tay, gốc ngón để hở
        d.line(q[:len(q) - 9 * cut + 1], fill=ink, width=wide, joint="curve")
        fill(q, base, True)
    return from_pil(im.resize((size[0] // S, size[1] // S), Image.LANCZOS)), ((303 - x0) * k, (121 - y0) * k)


def sheet(W, H, U, slit, rng):
    """Tờ giấy kem loang màu nước, giữa có khe là chùm nét cọ xám."""
    warm, tone = noise(W, H, 3, rng, 3), noise(W, H, 5, rng, 5)
    x = np.linspace(0, 1, W, dtype=np.float32)[None]
    p = np.array([249, 248, 245], np.float32) + (tone[..., None] - .5) * np.array([5, 6, 8], np.float32)
    p += (np.clip(warm - .45, 0, 1) * np.clip(1 - x * 2.2, 0, 1))[..., None] * np.array([6, -14, -30], np.float32)
    r0, r1 = max(0, int(float(slit(W - 1)) - .11 * H)), min(H, int(float(slit(0)) + .11 * H))      # chỉ vẽ trong dải quanh khe cho nhanh
    band = p[r0:r1]
    for i in range(260):
        z = rng.normal(0, 1)
        far = rng.random() < .38                                        # nét chì mảnh, còn lại là vệt cọ bản to
        a0, a1 = sorted(rng.uniform(-.15, 1.15, 2))
        if a1 - a0 < .3: a0, a1 = a0 - .2, a1 + .2
        u = np.linspace(a0, a1, 60)
        off = z * .021 + rng.uniform(-.045, .045) * (u - u.mean()) + rng.uniform(-.03, .03) * (u - u.mean()) ** 2
        off *= np.clip(.35 + 2.2 * u, .35, 1)                           # đầu trái khe túm lại
        pts = np.stack([u * W, slit(u * W) + off * H - r0], 1)
        m = np.zeros((r1 - r0, W), np.uint8)
        cv2.polylines(m, [np.round(pts * 8).astype(np.int32)], False, 255, max(1, round(U * (rng.uniform(.001, .0024) if far else rng.uniform(.003, .013)))), cv2.LINE_AA, 3)
        m = cv2.blur(m, (round(U * .02) | 1, 1)).astype(np.float32) / 255
        white = z > .2 and rng.random() < .45
        c = np.array([250, 251, 252] if white else [172, 174, 180] if not far else [132, 133, 137], np.float32) + rng.uniform(-14, 14)
        k = m[..., None] * (rng.uniform(.06, .26) if not far else rng.uniform(.25, .6))
        band[:] = band * (1 - k) + c * k
    y = np.arange(H, dtype=np.float32)[:, None]
    core = np.exp(-((y - slit(np.arange(W))[None]) / (.0125 * H)) ** 2) * np.clip(np.minimum(x * 2.6, (1.12 - x) * 3), 0, 1)      # lòng khe tối hơn
    k = (core * (.02 + .30 * noise(W, H, 7, rng, 3)))[..., None]
    p = p * (1 - k) + np.array([112, 115, 124], np.float32) * k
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
    slit, rift = curve(SLIT), curve(OPEN)
    whole = sheet(W, H, U, slit, rng)
    x, y = np.arange(W), np.arange(H, dtype=np.float32)[:, None]
    rough = np.interp(x, np.linspace(0, W, 90), rng.normal(0, .0004 * H, 90)) + np.interp(x, np.linspace(0, W, 14), rng.normal(0, .0009 * H, 14))
    up = np.clip(rift(x)[None] + rough[None] - y + .5, 0, 1)
    lip = [up, 1 - up]                                                   # tờ trên, tờ dưới
    paper = [solid(whole, m) for m in lip]
    dark = [cv2.GaussianBlur(cv2.copyMakeBorder(m.astype(np.float32), H // 3, H // 3, W // 8, W // 8, cv2.BORDER_REPLICATE), (0, 0), .017 * H)[H // 3:-(H // 3), W // 8:-(W // 8)] for m in lip]
    far = np.clip(np.array([228, 230, 234], np.float32) + (noise(W, H, 4, rng, 4)[..., None] - .5) * 9, 0, 255)
    (h0, (ox, oy)), (h1, _) = (hand(U, a.skin, a.hand, q) for q in (PALM, THUMB))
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
