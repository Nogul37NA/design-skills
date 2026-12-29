"""Ba kiểu poster của introkit.py: giant (chữ khổng lồ sau lưng), gold (vàng kim), split (bóng người chia đôi). Không chạy riêng."""
import math
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

from introlib import HEAVY, SLANT, WF, font, mid, music, noise, on_beat, paste, solid, text  # noqa: E402  (nạp trước: thêm đường dẫn tới layerkit)
from layerkit import Layer, blank, clamp, cover, cv2, die, e_in, e_io, e_out, fade, from_pil, load, mix, over, place, rgb, seg  # noqa: E402

BAHN = WF + "bahnschrift.ttf"                     # chữ vuông, có Bold và Bold Condensed, đủ dấu tiếng Việt


def bahn(size, style="Bold"):
    try:
        f = ImageFont.truetype(BAHN, max(8, round(size)))
        f.set_variation_by_name(style)
        return f
    except OSError: return font(HEAVY, size)


def letters(s, size, style="Bold", fat=0.0, lean=0.0, track=0.0, space=1.0):
    """Từng chữ cái của một dòng: [(mặt nạ 0-255, x, y)], bề rộng, bề cao mực (y tính từ đỉnh mực). lean: ngả phải, phần của chiều cao."""
    f = bahn(size, style)
    st, pad = round(size * fat), round(size * 0.5)
    H = round(size * 1.9)
    out, x = [], 0.0
    marked = any(len(unicodedata.normalize("NFD", c)) > 1 for c in s)
    for ch in s:
        w = f.getlength(ch)
        if ch != " ":
            im = Image.new("L", (round(w) + 2 * pad, H))
            ImageDraw.Draw(im).text((pad, round(size * 0.35)), ch, 255, f)
            if st: im = Image.fromarray(cv2.dilate(np.asarray(im), np.ones((1 if marked else 2 * st + 1, 2 * st + 1), np.uint8)))      # đậm thêm mà góc vẫn vuông; có dấu thì chỉ đậm ngang để dấu khỏi dính
            if lean: im = im.transform(im.size, Image.AFFINE, (1, lean, -lean * size * 1.05, 0, 1, 0), Image.BICUBIC)
            b = im.getbbox()
            if b: out.append((np.asarray(im.crop(b)), x + b[0] - pad, b[1]))
        x += (w * space if ch == " " else w) + size * track + st * 1.2
    if not out: die(f"chữ '{s}' trống")
    x0, y0 = min(o[1] for o in out), min(o[2] for o in out)
    W = max(o[1] + o[0].shape[1] for o in out) - x0
    return [(m, a - x0, b - y0) for m, a, b in out], W, max(b + m.shape[0] for m, a, b in out) - y0


def fit(m, w, h):
    """Đổi cỡ mặt nạ; phóng to thì nội suy mượt để mép chữ không răng cưa."""
    w, h = max(1, round(w)), max(1, round(h))
    return cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA if w <= m.shape[1] and h <= m.shape[0] else cv2.INTER_CUBIC)


def two_lines(name, spare):
    """Tên thành hai dòng cân nhau; tên một từ thì dòng kia là spare, không có thì lặp lại."""
    w = name.upper().split()
    if len(w) < 2: return [spare.upper() or w[0], w[0]] if w else None
    k = min(range(1, len(w)), key=lambda i: abs(len(" ".join(w[:i])) - len(" ".join(w[i:]))))
    return [" ".join(w[:k]), " ".join(w[k:])]


def block(lines, x, y, w, h, gap, most=2.2, grow=0.0, **kw):
    """Xếp các dòng cho kín hộp (x, y, w, h). Trả về [(mặt nạ, tâm x, tâm y, dòng)] theo thứ tự đọc."""
    rows = [letters(s, 400, **kw) for s in lines]
    if grow:                                                    # dấu mũ, dấu sắc nhô lên trên hộp chứ không ép thân chữ lùn xuống
        flat = sum(letters("".join("H" if c != " " else c for c in s), 400, **kw)[2] for s in lines)
        full = sum(r[2] for r in rows)
        add = h * min(grow, full / flat - 1)
        y, h = y - add * .75, h + add
    sy = (h - gap * (len(rows) - 1)) / sum(r[2] for r in rows)
    out, top = [], y
    for i, (gl, gw, gh) in enumerate(rows):
        sx = min(w / gw, sy * most)
        left = x + (w - gw * sx) / 2
        for m, a, b in gl:
            q = fit(m, m.shape[1] * sx, m.shape[0] * sy)
            out.append((q, left + (a + m.shape[1] / 2) * sx, top + (b + m.shape[0] / 2) * sy, i))
        top += gh * sy + gap
    return out


def stamp(W, H, glyphs, dx=0, dy=0):
    """Mặt nạ cả khối chữ."""
    f = np.zeros((H, W), np.uint8)
    for m, cx, cy, _ in glyphs:
        h, w = m.shape
        x, y = round(cx - w / 2 + dx), round(cy - h / 2 + dy)
        x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
        if x0 < x1 and y0 < y1: f[y0:y1, x0:x1] = np.maximum(f[y0:y1, x0:x1], m[y0 - y:y1 - y, x0 - x:x1 - x])
    return f


def aim(p, W, H, x, top, head, wide):
    """Người phóng sao cho đầu cao head, đỉnh đầu ở top, trục đầu ở x; bề ngang không quá wide. Trả về ảnh, góc trái trên, hệ số phóng."""
    hx, _, hh = p.head()
    k = min(max(head / hh, (H - top) / p.cut.shape[0] * 1.02), wide / p.cut.shape[1])       # người phải chạm đáy khung, không lơ lửng
    im = p.sized(p.cut.shape[0] * k)
    return im, x - hx * k, top, k


def push(a, W, H, x, y, z, cx, cy):
    """Ảnh a có góc trái trên (x, y), phóng z quanh điểm (cx, cy)."""
    M = np.float32([[z, 0, cx + (x - cx) * z], [0, z, cy + (y - cy) * z]])
    return cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))


def wrap(s, f, w):
    rows, row = [], ""
    for q in s.split():
        if row and f.getlength(row + " " + q) > w: rows, row = rows + [row], q
        else: row = (row + " " + q).strip()
    return rows + [row]


def upright(s, h, fill, size, path=SLANT):
    """Dòng chữ dựng dọc, đọc từ dưới lên, dài tối đa h."""
    return cv2.rotate(text(s, path, size, h, fill), cv2.ROTATE_90_COUNTERCLOCKWISE)


# ------------------------------------------------------------------ giant: chữ khổng lồ sau lưng
def giant(a, sh):
    W, H, U = sh.W, sh.H, min(sh.W, sh.H)
    land = W >= H
    beat, at0 = music(a, sh)
    each = sh.snap(on_beat(a.each or 4.0, beat, 2))
    if each < 1.6: die("giant cần --each từ 1.6 giây trở lên")
    colors = [rgb(c.strip()) for c in a.colors.split(",")]
    T, cuts = 0.0, []
    for i, p in enumerate(a.people):
        n = len(p.poses)
        cuts += [T + each * j for j in range(n)]
        _giant(a, sh, p, i, T, each, np.minimum(np.array(colors[i % len(colors)], np.float32) * 1.08, 255), W, H, U, land)
        T += each * n
    if not a.no_flash:
        below = list(sh.overlays)

        def comp(t):
            sc, s0 = sh.scenes[0], 0.0
            for s in sh.scenes:
                if s0 - 1e-6 <= t < s0 + s.dur - 1e-6: sc = s; break
                s0 += s.dur
            f = sc.fn(t - s0)
            for o in below:
                if o.start - 1e-6 <= t < o.start + o.dur - 1e-6: f = over(f, o.fn(t - o.start))
            return f
        F = 1 / sh.fps
        for j, c in enumerate(cuts[1:]):
            s = sh.snap(c - 2 / 30)
            sh.overlays.append(Layer(f"giat-{j + 1}", s, sh.snap(6 / 30) or F, lambda t, s=s: glitch(comp(s + t), int(t * 30 + 1e-4), W, H, U)))
    return at0


def glitch(f, k, W, H, U):
    """Sáu nấc của cú giật: tách màu, loá trong dải nghiêng, gần tắt hẳn, dải nghiêng vỡ, vỡ rộng dần, tách màu."""
    if k in (0, 5):
        d = max(2, round(U * .006))
        return np.dstack([np.roll(f[..., 0], d, 1), np.roll(f[..., 1:3], -d, 1), f[..., 3]])
    wash = cv2.convertScaleAbs(f[..., :3], alpha=1.5 if k == 1 else 1.3, beta=22 if k == 1 else 14)
    g = cv2.cvtColor(wash, cv2.COLOR_RGB2GRAY)[..., None]
    wash = (wash * .50 + g * .50 * np.ones(3)).clip(0, 255).astype(np.uint8)
    m = np.zeros((H, W), np.uint8)
    q = lambda pts: cv2.fillPoly(m, [np.int32([(x * W, y * H) for x, y in pts])], 255)
    if k == 1: q([(.10, .23), (.72, .08), (1, .06), (1, .77), (.55, .85), (.08, .95), (.08, .78), (0, .80), (0, .28), (.10, .27)])
    elif k == 2: q([(.62, .69), (.92, .63), (.94, .79), (.66, .87), (.62, .86)])
    elif k == 3:
        q([(.09, .20), (.38, .16), (.39, .33), (.10, .39)])
        q([(0, .47), (.10, .45), (1, .26), (1, .73), (.42, .86), (.10, .94), (.10, .75), (0, .77)])
    else:
        q([(.19, .16), (.49, .10), (.60, .19), (.73, .19), (.73, .12), (1, .06), (1, .77), (.48, .87), (.10, .95), (.10, .78), (0, .80), (0, .33), (.19, .29)])
    out = np.zeros_like(f)
    out[m > 0, :3] = wash[m > 0]
    if k >= 2:                                                  # vụn đỏ rơi lại
        rng = np.random.default_rng(k)
        for _ in range(16):
            x, y = rng.normal(.31, .06) * W, rng.normal(.46, .035) * H
            w, h = rng.uniform(.01, .05) * W, rng.uniform(.008, .03) * H
            cv2.rectangle(out, (round(x), round(y)), (round(x + w), round(y + h)), (int(rng.uniform(90, 210)), 12, 14, 255), -1)
    out[..., 3] = 255
    return out


def rays(mask, cx, cy, reach, n=6):
    """Vệt sáng toả ra từ chữ: chồng các bản phóng to dần quanh (cx, cy)."""
    h, w = mask.shape
    f = mask.astype(np.float32) / 255
    z = reach
    for _ in range(n):
        s = 1 + z
        f = f * .5 + .5 * cv2.warpAffine(f, np.float32([[s, 0, cx * (1 - s)], [0, s, cy * (1 - s)]]), (w, h), flags=cv2.INTER_LINEAR)
        z /= 2
    return f


def _giant(a, sh, p, i, T, each, red, W, H, U, land):
    n = len(p.poses)
    life, last = each * n, T == 0
    rng = np.random.default_rng([a.seed, i])
    name = p.name or p.file.stem
    # hộp chữ to; khung dọc đặt cao hơn để đầu người không che hết
    X0, Y0, BW, BH, gap = (.140 * W, .168 * H, .715 * W, .474 * H, .036 * H) if land else (.10 * W, .125 * H, .80 * W, .30 * H, .020 * H)
    gl = block(two_lines(name, a.team or p.role), X0, Y0, BW, BH, gap, fat=.028)
    whole = stamp(W, H, gl)
    e = max(1, round(U * .0052))
    edge = np.maximum(cv2.dilate(whole, np.ones((max(1, e // 2),) * 2, np.uint8)), stamp(W, H, gl, -e, -e * .8))
    white = solid((250, 250, 250), edge.astype(np.float32) / 255)
    done = over(white.copy(), solid(red, whole.astype(np.float32) / 255))
    # --- nền: đen, khe tối giữa hai dòng, nửa dưới đỏ, vệt sáng toả
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    cx, cy = .5 * W, Y0 + BH * .5
    slit = Y0 + BH / 2
    lo = np.clip((yy - slit) / (H - slit), 0, 1)[..., None]
    up = np.clip(1 - np.abs(yy / slit - .45) / .55, 0, 1)[..., None]
    base = up * 22 + lo ** 1.7 * red * .58
    dark = np.clip((np.abs(yy - slit - .004 * H) / H - .012) / .045, 0, 1)[..., None] ** .7        # khe tối
    hw, hh = W // 2, H // 2
    halo = rays(cv2.resize(edge, (hw, hh), interpolation=cv2.INTER_AREA), cx / 2, cy / 2, .75)
    near = cv2.GaussianBlur(cv2.resize(edge, (hw, hh)).astype(np.float32) / 255, (0, 0), U * .010)
    ang = ((np.arctan2(yy[::2, ::2][:hh, :hw] - cy, xx[::2, ::2][:hh, :hw] - cx) / (2 * math.pi) + .5) * 1024).astype(np.int32) % 1024
    k = rng.random((3, 1024)).astype(np.float32)
    k = np.stack([cv2.GaussianBlur(np.tile(r, 3)[None], (0, 0), 7)[0][1024:2048] for r in k])
    k = np.clip((k - k.mean(1, keepdims=True)) / k.std(1, keepdims=True) * .42 + .62, .08, 1.6)
    tint = (np.array([255., 250., 248.]) * (1 - lo) + (red * .45 + 140) * lo)

    def back(t):
        lit = seg(t, .72, 1.0)
        r = np.roll(k[0], int(t * 9)) * .55 + np.roll(k[1], -int(t * 13)) * .45
        g = halo * r[ang] * .66 + near * .52
        g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)[..., None] * lit
        f = (base + tint * np.minimum(g, .92)) * dark
        return np.dstack([f, np.full((H, W), 255.)]).clip(0, 255).astype(np.uint8)
    # --- người, ảnh gốc khớp đúng chỗ người
    hx, top, head, wide = (.5 * W, .075 * H, .345 * H, .98 * W) if land else (.5 * W, .265 * H, .215 * H, 1.35 * W)
    figs = [aim(q, W, H, hx, top, head, wide) for q in p.poses]
    photo = None
    if p.photo:
        ph = load(p.photo)
        q = cv2.resize(ph, (p.im.shape[1], p.im.shape[0]), interpolation=cv2.INTER_AREA) if ph.shape[:2] != p.im.shape[:2] else ph
        im, x, y, s = figs[0]
        x -= p.box[0] * s; y -= p.box[1] * s
        photo = cover(ph, W, H, .3)
        photo = cv2.GaussianBlur(photo, (0, 0), U * .03)
        photo = over(photo, cv2.warpAffine(q, np.float32([[s, 0, x], [0, s, y]]), (W, H), flags=cv2.INTER_AREA, borderValue=(0, 0, 0, 0)))
    else:
        im, x, y, s = figs[0]
        big = cv2.GaussianBlur(push(im, W, H, x, y, 1.9, hx, H * .5), (0, 0), U * .045).astype(np.float32)
        c = noise(W, H, 5, rng)[..., None]
        photo = np.dstack([(np.array([30, 24, 22]) + c * 46) * (1 - big[..., 3:] / 255 * .7) + big[..., :3] * .55, np.full((H, W), 255.)]).clip(0, 255).astype(np.uint8)

    def scene(t):
        """Nền; trong 0,45 giây khép cửa thì ảnh gốc còn một dải ở giữa."""
        q = seg(t, .44, .85)
        if q >= 1: return back(t)
        shot = push(photo, W, H, 0, 0, 1.06 - .06 * seg(t, 0, .9), W / 2, H * .4)
        if q <= 0: return shot
        shot = cv2.convertScaleAbs(shot, alpha=1 - .45 * seg(t, .44, .62))
        q = q ** .82
        y0, y1 = round(mix(0, slit, q)), round(mix(H, slit + H * .02, q))
        f = back(t)
        f[y0:y1] = shot[y0:y1]
        return f
    sh.scenes.append(Layer(f"nen-{i + 1}", T, life, scene))
    # --- chữ to: bản trắng quét từ phải sang, chữ màu bay vào từng cái
    N = len(gl)

    def words(t):
        if t >= .94: return done
        if t < .46: return blank(W, H)
        q = seg(t, .46, .77)
        xb = mix(1.02 * W, X0 - .12 * W, q)
        m = np.clip((xx - xb - (yy - slit) * .55) / (.004 * W) + .5, 0, 1)[..., None]
        f = (white * m).astype(np.uint8)
        for j, (g, gx, gy, _) in enumerate(gl):
            at = .745 + .18 * j / max(1, N - 1)
            u = seg(t, at - .18, at)
            if u <= 0: continue
            for lag, al in ((.030, .16), (.015, .28), (0, 1)) if u < 1 else ((0, 1),):
                v = 1 - (1 - clamp(u - lag / .18)) ** 1.8 if u < 1 else 1
                r = 1 - v
                s = place(np.dstack([g] * 4), W, H, gx + r * .38 * W, gy - r * .05 * H * (-1) ** j, 1 + r * .25, r * 150)
                f = over(f, solid(red, s[..., 3].astype(np.float32) / 255 * al * min(1, .15 + u * 1.1)))
        return f
    sh.overlays.append(Layer(f"chu-{i + 1}", T, life, words))
    # --- khung vuông phát sáng xoay sau lưng, và mép khung thứ hai bên phải
    side = .507 * H if land else .60 * W
    ox, oy = .502 * W, (.445 * H if land else .40 * H)

    def turn(t): return 45 - 700 * (1 - seg(t, .42, .93)) ** 2.2 + 74 * max(0, t - 1.02)

    def neon(t):
        q = seg(t, .55, .70)
        if q <= 0: return blank(W, H)
        c = np.zeros((H, W), np.uint8)
        for bx, by, an, sz in ((ox, oy, turn(t), side), (W * (1.117 if land else 1.20), oy - .075 * H * land, turn(min(t, 1.02)), side)):
            r = sz / math.sqrt(2)
            pt = [(bx + r * math.cos(math.radians(an + 45 + 90 * d)), by + r * math.sin(math.radians(an + 45 + 90 * d))) for d in range(4)]
            cv2.polylines(c, [np.int32([(round(u * 16), round(v * 16)) for u, v in pt])], True, 255, max(2, round(U * .0185)), cv2.LINE_AA, 4)
        m = c.astype(np.float32) / 255
        lo_ = cv2.resize(m, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        halo2 = cv2.resize(cv2.GaussianBlur(lo_, (0, 0), U * .0045) * .75 + cv2.GaussianBlur(lo_, (0, 0), U * .012) * .7, (W, H))
        return fade(solid((255, 250, 250), np.maximum(m, halo2)), q)
    sh.overlays.append(Layer(f"khung-{i + 1}", T, life, neon))
    # --- người
    for j, (im, x, y, _) in enumerate(figs):
        s0 = T + each * j

        def actor(t, im=im, x=x, y=y, j=j):
            z = 1 + .035 * (t / each) - (.02 * (1 - e_out(seg(t, 0, .5))) if j == 0 else 0)
            return push(im, W, H, x + W * .004 * math.sin(t * 1.1), y, z, hx, H * .62)
        sh.overlays.append(Layer(f"nguoi-{i + 1}" + (f"-{j + 1}" if j else ""), s0, each, actor))
    # --- màn đỏ dâng lên nửa dưới, phủ cả thân người
    g = np.clip((yy / H - (.47 if land else .56)) / .36, 0, 1) ** 1.1 * .76
    veil = solid(red * .80, g)
    sh.overlays.append(Layer(f"man-do-{i + 1}", T, life, lambda t: veil if t >= .95 else fade(veil, seg(t, .45, .95)), still=False))
    # --- thông tin
    sh.overlays.append(Layer(f"thong-tin-{i + 1}", T, life, info(a, p, red, W, H, U, land, figs[0], photo if p.photo else None)))
    if last:                                                    # vệt mực đỏ lúc mở màn
        nz = noise(W, H, 6, rng, 5)
        d = np.hypot((xx - .60 * W) / (.36 * U * (1.25 if land else 1)), (yy - .52 * H) / (.42 * U))
        ink = np.clip((1.0 - d + (nz - .5) * 1.5) * 26, 0, 1)
        far = np.clip((nz - .60 - .25 * np.hypot((xx - .85 * W) / W, (yy - .15 * H) / H)) * 14, 0, 1) * .8
        blot = solid(red * .92, np.maximum(cv2.GaussianBlur(ink, (0, 0), U * .0015), far * np.clip(1.9 - d, 0, 1)))
        sh.overlays.append(Layer("muc-do", 0, sh.snap(.4), lambda t: fade(blot, 1 - seg(t, .19, .39))))


def info(a, p, red, W, H, U, land, fig, photo):
    """Lớp chữ nhỏ, hộp trắng, khung viền. Trả về fn(t); sau 0,95 giây là ảnh đứng yên."""
    L = dict(ava=(.061, .095, .068), quote=(.0565, .53, .66), bar=(.082, (.114, .250, .370), (.628, .748, .885)), tri=(.881, .185, .0455),
             name=(.755, .130, .315), role=(.755, .565, .285), box1=(.128, .837, .346, .104), box2=(.500, .837, .398, .098)) if land else \
        dict(ava=(.085, .052, .055), quote=(.045, .36, .40), bar=(.050, (.16, .30, .44), (.56, .70, .94)), tri=(.955, .145, .024),
             name=(.735, .08, .84), role=(.777, .08, .84), box1=(.08, .812, .84, .058), box2=(.08, .882, .84, .062))
    name = (p.name or p.file.stem)
    shade = np.clip(red, 0, 255)
    put = lambda f, im, x, y: paste(f, im, x, y)

    def cap(s, spec, size):
        y, x, w = spec
        t = text(s.upper(), HEAVY, U * size, W * w)
        d = max(1, round(U * .005))
        f = blank(t.shape[1] + d, t.shape[0] + d)
        paste(f, solid(shade, t[..., 3].astype(np.float32) / 255), d, d)
        return paste(f, t, 0, 0), x * W, y * H - mid(t, s.upper(), HEAVY)
    caps = [cap(name, L["name"], .076 if land else .080)]
    if p.role: caps.append(cap(p.role, L["role"], .076 if land else .058))
    # ảnh nhỏ: cắt từ người và ảnh gốc, hoặc tệp đưa vào
    bh = round(L["box1"][3] * H)
    ic = round(bh * .84)
    pics = [cover(load(s.strip()), ic, ic, .3) for s in a.thumbs.split(",")][:5] if a.thumbs else tiles(p, ic, red)
    bw1, bw2 = round(L["box1"][2] * W), round(L["box2"][2] * W)

    def label(s, w, h):
        """Nhãn hai dòng chữ đỏ, kín ô."""
        q = blank(w, h)
        rows = s.upper().split()
        rows = [" ".join(rows[:(len(rows) + 1) // 2]), " ".join(rows[(len(rows) + 1) // 2:])] if len(rows) > 1 and w < h * 2.6 else [" ".join(rows)]
        for j, r in enumerate(rows):
            t = text(r, HEAVY, h * .60, 1e9, tuple(int(c) for c in shade))
            t = cv2.resize(t, (min(w, round(t.shape[1] * h * .45 / t.shape[0])), round(h * .45)), interpolation=cv2.INTER_AREA)
            paste(q, t, (w - t.shape[1]) / 2, h * ((j + .5) / len(rows)) - t.shape[0] / 2)
        return q
    pad = round(bh * .08)
    step = ic + round(bh * .11)
    room = bw1 - step * len(pics) - 2 * pad
    lab = label(a.label_box, max(8, round(room * .95)), round(bh * .74))
    box2 = blank(bw2, round(L["box2"][3] * H), "#FAFAFA")
    b2 = box2.shape[0]
    mark = blank(round(b2 * .80), round(b2 * .80))
    mark[:] = (*[int(c) for c in shade], 255)
    ch = text(name.split()[-1][0].upper(), HEAVY, b2 * .72, b2 * .7, (24, 6, 6))
    paste(mark, ch, (mark.shape[1] - ch.shape[1]) / 2, (mark.shape[0] - ch.shape[0]) / 2)
    paste(box2, mark, b2 * .10, b2 * .10)
    said = p.line or a.sub or a.team or name
    tw, size = bw2 - b2 * 1.15, b2 * .56
    while size > 9:
        f = font(HEAVY, size)
        rows = wrap(said, f, tw)
        if len(rows) * size * 1.22 <= b2 * .92 and max(map(f.getlength, rows)) <= tw: break
        size *= .94
    im = Image.fromarray(box2)
    d = ImageDraw.Draw(im)
    for j, r in enumerate(rows): d.text((b2 * 1.04, b2 / 2 + (j - (len(rows) - 1) / 2) * size * 1.2), r, tuple(int(c) for c in shade * .95), f, "lm")
    box2 = np.asarray(im).copy()
    ar = round(L["ava"][2] * U)
    src = photo if photo is not None else None
    him, hx0, hy0, hk = fig
    c0 = p.head()
    hs = c0[2] * hk
    face = blank(ar * 4, ar * 4, "#%02X%02X%02X" % tuple(int(v * .55) for v in shade))
    z = ar * 4 / (hs * 1.5)
    face = over(face, cv2.warpAffine(him, np.float32([[z, 0, ar * 2 - c0[0] * hk * z], [0, z, ar * .5]]), (ar * 4, ar * 4), flags=cv2.INTER_AREA, borderValue=(0, 0, 0, 0)))
    ring = Image.new("L", (ar * 4, ar * 4))
    ImageDraw.Draw(ring).ellipse((4, 4, ar * 4 - 5, ar * 4 - 5), fill=255)
    face = (face * (np.asarray(ring, np.float32)[..., None] / 255)).astype(np.uint8)
    cv2.circle(face, (ar * 2, ar * 2), ar * 2 - 7, (226, 200, 176, 255), max(3, ar // 9), cv2.LINE_AA)
    face = cv2.resize(face, (ar * 2, ar * 2), interpolation=cv2.INTER_AREA)
    say = a.sub or (p.line if len(p.line) > 3 else "")
    side = upright("“" + say + "”", L["quote"][2] * H, (240, 236, 232), U * .030) if say else None

    def bars(f, dy, al):
        S = Image.new("L", (W, round(U * .05)))
        dr = ImageDraw.Draw(S)
        my, hb = S.height / 2, U * .0125
        for (x0, x1, x2), flip in ((L["bar"][1], 0), (L["bar"][2], 1)):
            h0, h1 = (x1, x2) if flip else (x0, x1)
            l0, l1 = (x0, x1) if flip else (x1, x2)
            st = U * .0142
            for j in range(int((h1 - h0) * W / st) + 1):
                q = h0 * W + j * st
                dr.polygon([(q + hb * .45, my - hb), (q + hb * .45 + st * .52, my - hb), (q - hb * .45 + st * .52, my + hb), (q - hb * .45, my + hb)], fill=255)
            dr.line([(l0 * W, my), (l1 * W, my)], fill=255, width=max(1, round(U * .0035)))
        m = np.asarray(S, np.float32) / 255 * al
        paste(f, solid((240, 238, 236), m), 0, L["bar"][0] * H + dy - S.height / 2)

    def draw(t):
        f = blank(W, H)
        q = seg(t, .44, .56)
        if q <= 0: return f
        r = seg(t, .46, .62)
        for k in ((0,) if r >= 1 else (0, 1, 2)): bars(f, k * U * .030 * (1 - r), q * (1 if k == 0 else .6))
        put(f, fade(face, q), L["ava"][0] * W - ar, L["ava"][1] * H - ar)
        if side is not None:
            cut = round(side.shape[0] * (1 - seg(t, .46, .62)))
            put(f, side[cut:], L["quote"][0] * W - side.shape[1] / 2, L["quote"][1] * H - side.shape[0] / 2 + cut)
        g = Image.new("L", (W, H)) if r > 0 else None           # cột tam giác lật dần rồi chúi xuống
        if g is not None:
            dg = ImageDraw.Draw(g)
            tx, ty, dt = L["tri"]
            rad, an = U * .0125 * r, math.radians(90 + 270 * (1 - e_out(seg(t, .56, .89))))
            for k in range(6):
                X, Y = tx * W, (ty + dt * k) * H
                dg.polygon([(X + rad * math.cos(an + s) * w, Y + rad * math.sin(an + s) * w) for s, w in ((0, 1), (2.2, 1.12), (-2.2, 1.12))], fill=255)
            f = over(f, solid((250, 250, 250), np.asarray(g, np.float32) / 255))
        for j, (c, x, y) in enumerate(caps):                    # tên: quét từ trái, mép quét rung
            q = seg(t, .47, .74)
            w = round(c.shape[1] * q)
            if w > 1: put(f, c[:, :w], x, y)
        x1, y1, x2, y2 = L["box1"][0] * W, L["box1"][1] * H, L["box2"][0] * W, L["box2"][1] * H
        q = seg(t, .44, .82)
        if t < .92:                                             # thanh trắng chạy từ mép trái, đậm dần
            w = round(mix(.18 * W, (L["box2"][0] + L["box2"][2] * .92) * W if land else .92 * W, e_out(q)))
            bar = blank(w, bh, "#F6F2F2")
            left = mix(0, x1, e_in(seg(t, .74, .90)))
            put(f, fade(bar, .35 + .6 * seg(t, .48, .72)), left, y1)
            if not land: put(f, fade(bar, .35 + .6 * seg(t, .52, .78)), left, y2)
        else: put(f, blank(bw1, bh, "#FAFAFA"), x1, y1)
        put(f, fade(lab, seg(t, .42, .5)), x1 + pad + (room - lab.shape[1]) / 2, y1 + (bh - lab.shape[0]) / 2)
        for j, im in enumerate(pics):
            u = seg(t, .60 + .045 * j, .67 + .045 * j)
            if u <= 0: continue
            X, Y = x1 + pad + room + step * j + ic / 2, y1 + bh / 2
            ang = 45 * (1 - e_io(seg(t, .84, .92)))
            if ang < .5: put(f, im, X - ic / 2, Y - ic / 2)
            else:
                n = round(ic * 1.6)
                put(f, place(im, n, n, n / 2, n / 2, .78 * u if ang > 40 else mix(1, .78, ang / 45), ang), X - n / 2, Y - n / 2)
        if t < .92:
            w = round(bw2 * seg(t, .46, .86))
            if w > 2: put(f, fade(box2[:, :w], .5 + .5 * seg(t, .5, .8)), x2, y2)
        else: put(f, box2, x2, y2)
        return f
    keep = {}

    def fn(t):
        if t < .95: return draw(t)
        if "f" not in keep: keep["f"] = draw(1.0)
        return keep["f"]
    return fn


def tiles(p, s, red):
    """Năm ảnh vuông cạnh s cắt từ các chỗ khác nhau của người, nền tối ngả màu."""
    h, w = p.cut.shape[:2]
    hx, _, hh = p.head()
    spots = [(hx, hh * .55, hh * 1.15), (hx, hh * 1.75, hh * 1.5), (hx - hh * .9, hh * 1.9, hh * 1.2), (hx + hh * .9, hh * 2.2, hh * 1.2), (hx, hh * 1.5, hh * 3.4)]
    out = []
    for j, (x, y, r) in enumerate(spots):
        z = s / r
        g = np.linspace(.75, .22, s)[:, None, None] * (red if j % 2 == 0 else red * .35 + 26)
        f = np.dstack([np.repeat(g, s, 1), np.full((s, s), 255.)]).clip(0, 255).astype(np.uint8)
        y = min(y, h - r * .5)
        im = p.cut if z > .5 else cv2.resize(p.cut, None, fx=min(1, z * 2), fy=min(1, z * 2), interpolation=cv2.INTER_AREA)
        k = im.shape[1] / w
        out.append(over(f, cv2.warpAffine(im, np.float32([[z / k, 0, s / 2 - x * z], [0, z / k, s / 2 - y * z]]), (s, s), flags=cv2.INTER_AREA, borderValue=(0, 0, 0, 0))))
    return out


# ------------------------------------------------------------------ gold: dải chéo vàng kim rồi chữ khoét
SEPIA = ((0, (24, 17, 9)), (.30, (58, 43, 24)), (.55, (118, 100, 66)), (.78, (196, 190, 146)), (1, (246, 250, 224)))
AURUM = ((0, (14, 7, 2)), (.28, (62, 34, 10)), (.55, (150, 96, 26)), (.80, (222, 186, 74)), (1, (250, 240, 160)))
RISE = 0.272                                      # độ dốc dòng chữ: lên 0,272 mỗi điểm sang phải
STEEP = 0.309                                     # độ dốc mép hai tấm, gắt hơn chữ một chút


def lut(stops):
    x = np.linspace(0, 1, 256)
    return np.stack([np.interp(x, [s[0] for s in stops], [s[1][i] for s in stops]) for i in range(3)], 1).astype(np.uint8)


def screen(g, U, k=.34, cell=.0068):
    """Chấm in: cộng lưới chấm nghiêng 45 độ vào ảnh xám 0..1."""
    h, w = g.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    f = math.pi / max(1.6, U * cell) / math.sqrt(2)
    return np.clip(g + np.sin(xx * f) * np.sin(yy * f) * k * .5, 0, 1)


def tint(g, table):
    c = table[(np.clip(g, 0, 1) * 255).astype(np.uint8)]
    return np.dstack([c, np.full(g.shape, 255, np.uint8)])


def hall(W, H, rng):
    """Sảnh lớn tự vẽ, ảnh xám 0..1: cửa vòm sáng ở giữa, cột và vòm hai bên, cầu thang. Dùng khi không có ảnh nền."""
    U = min(W, H)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    cx = W / 2
    px = max(1.0, U / 540)
    line = lambda d, w: np.clip(1.2 - np.abs(d) / (w * px), 0, 1)
    f = .10 + .13 * noise(W, H, 9, rng, 5)
    x, i = U * .22, 0
    while x < W / 2 + U * .3:                                   # xa dần ra hai mép: cột có rãnh, đầu cột, vòm nối sang cột sau
        r, nx = U * (.026 + .013 * i), x + U * (.17 + .075 * i)
        y0 = H * (.27 - .05 * i)
        for s in (-1, 1):
            ax, ar = cx + s * (x + nx) / 2, (nx - x) / 2
            d = np.hypot(xx - ax, (yy - y0) * 1.0)
            f = np.where((yy < y0 + U * .01) & (np.abs(d - ar) < r * .9), .40 - .05 * i + .16 * np.cos((d - ar) / r * 7), f)
            f = np.where((d < ar - r * .9) & (yy < y0) | (np.abs(xx - ax) < ar - r) & (yy >= y0), f * np.clip(.35 + (yy - y0) / H * 1.1, .35, 1), f)
            d = (xx - cx - s * x) / r
            shade = np.sqrt(np.clip(1 - d ** 2, 0, 1)) * (.66 - .09 * i) * (.62 + .38 * np.cos(np.arcsin(np.clip(d, -1, 1)) * 11))
            f = np.where((np.abs(d) < 1) & (yy > y0), .05 + shade * np.clip(1.25 - yy / H * .85, 0, 1), f)
            for k, wd in ((0, 1.6), (.022, 1.35), (.044, 1.15)): f = np.where((np.abs(d) < wd) & (np.abs(yy - y0 - U * k) < U * .008), .62 - .07 * i - k * 4, f)
        x, i = nx, i + 1
    ww, top, bot = U * .135, H * .10, H * .57
    d = np.where(yy < top + ww, np.hypot(xx - cx, yy - top - ww) - ww, np.abs(xx - cx) - ww)
    d = np.maximum(d, yy - bot)
    win = np.clip(-d / px + .5, 0, 1)
    ro = np.hypot(xx - cx, yy - top - ww)                       # song cửa: nan quạt ở vòm, ô vuông ở dưới
    fan = np.minimum(line(np.mod(np.arctan2(yy - top - ww, xx - cx), math.pi / 7) * ro - ro * math.pi / 14, 1.4), 1) + line(ro - ww * .45, 1.8) + line(ro - ww * .78, 1.6)
    net = line(np.mod(xx - cx + ww / 4, ww / 2) - ww / 4, 1.8) + line(np.mod(yy - top - ww, U * .075), 1.8)
    f = f * (1 - win) + win * (1 - .62 * np.clip(np.where(yy < top + ww, fan, net), 0, 1) * (.55 + .45 * yy / bot))
    f = np.where((d > 0) & (d < U * .022), .58 + .18 * np.cos(d / U * 700), f)
    q = np.clip((yy - bot) / (H - bot), 0, 1)                   # bậc thang loe dần, hai lan can sáng
    half = U * (.16 + .46 * q ** 1.2)
    n = np.mod(q ** .75 * 12, 1)
    f = np.where((yy > bot) & (np.abs(xx - cx) < half), .16 + .42 * (n < .34) * (1 - q * .45) + .10 * (n > .86), f)
    f = np.where((yy > bot - U * .05) & (np.abs(np.abs(xx - cx) - half - U * .012) < U * (.006 + .012 * q)), .74 - .2 * q, f)
    f = f + .42 * np.exp(-((xx - cx) ** 2 + (yy - H * .33) ** 2) / (2 * (U * .20) ** 2)) * (1 - win) + .12 * np.exp(-((xx - cx) ** 2 / (2 * (U * .42) ** 2))) * (1 - win)
    for s in (-1, 1):                                           # hai chùm nến
        for k in range(7):
            u = (k - 3) / 3
            f += (.9 if k % 2 else 1.1) * np.exp(-((xx - cx - s * U * .45 - u * U * .07) ** 2 + ((yy - H * (.60 + .035 * u * u)) * .7) ** 2) / (2 * (U * .0065) ** 2))
        f += .30 * np.exp(-((xx - cx - s * U * .45) ** 2 + (yy - H * .60) ** 2) / (2 * (U * .05) ** 2))
    return np.clip(f, 0, 1).astype(np.float32)


def gold(a, sh):
    W, H, U = sh.W, sh.H, min(sh.W, sh.H)
    beat, at0 = music(a, sh)
    each = sh.snap(on_beat(a.each or 2.0, beat, 2))
    if each < 1.4: die("gold cần --each từ 1.4 giây trở lên")
    rng = np.random.default_rng(a.seed)
    bgs = [load(s.strip()) for s in a.bg.split(",")] if a.bg else []
    for i, p in enumerate(a.people):
        T, first = sh.snap(i * each), sh.snap(on_beat(each * .455, beat))
        pic = bgs[i % len(bgs)] if bgs else load(p.photo) if p.photo else None
        if pic is None: g = hall(W, H, rng)
        else:
            g = cv2.cvtColor(cover(pic, W, H)[..., :3], cv2.COLOR_RGB2GRAY).astype(np.float32) / 255
            lo, hi = np.percentile(g, (2, 98))
            g = np.clip((g - lo) / max(.05, hi - lo), 0, 1) ** 1.25
        _band(a, sh, p, i, T, first, g, W, H, U)
        _hollow(a, sh, p, i, T + first, sh.snap(T + each) - T - first, g, W, H, U)
    rail = marks(W, H, U)
    sh.overlays.append(Layer("khung-vien", 0, sh.snap(each * len(a.people)), lambda t: rail, still=True))
    return at0


def marks(W, H, U):
    """Gạch đứt và sao bốn cánh ở góc trên phải, góc dưới trái."""
    S = 2
    im = Image.new("L", (W * S, H * S))
    d = ImageDraw.Draw(im)
    s = U * S
    for sg, x, y in ((-1, W * S - .035 * s, .040 * s), (1, .035 * s, H * S - .040 * s)):
        for j in range(3):
            c, r = x + sg * j * .048 * s, .0165 * s
            pt = [(c + r * (1 if k % 2 == 0 else .36) * math.cos(k * math.pi / 4), y + r * (1 if k % 2 == 0 else .36) * math.sin(k * math.pi / 4)) for k in range(8)]
            d.polygon(pt, fill=255 if j != 1 else 0, outline=255, width=max(1, round(.002 * s)))
        x += sg * .125 * s
        w = max(1, round(.0032 * s))
        room = min(.55 * s, W * S * .42)
        for u0, u1 in [(0, .015), (.03, .41), (.44, .455), (.48, .57)] + [(.60 + .024 * k, .614 + .024 * k) for k in range(17)]:
            d.line([(x + sg * u0 * room, y), (x + sg * u1 * room, y)], fill=190, width=w)
    return solid((236, 232, 214), np.asarray(im.resize((W, H), Image.LANCZOS), np.float32) / 255)


def slanted(s, W, H, x0, x1, tall, most=1.25, **kw):
    """Dòng chữ đặt trên dải chéo, đứng thẳng nhưng chân chữ dốc theo dải. Trả về [(mặt nạ, tâm x, tâm y tính từ đường giữa dòng tại x0)], bề cao."""
    gl, gw, gh = letters(s, 400, **kw)
    f = bahn(400, kw.get("style", "Bold"))
    cap = -f.getbbox("H", anchor="ls")[1]
    base = max(b + m.shape[0] for (m, a, b), c in zip(gl, s.replace(" ", "")) if c not in ",;Q") if len(gl) else gh
    sy = min(tall / cap, (x1 - x0) / gw * 1.25)
    sx = min((x1 - x0) / gw, sy * most)
    off = ((x1 - x0) - gw * sx) / 2
    out = []
    for m, a, b in gl:
        q = fit(m, m.shape[1] * sx, m.shape[0] * sy)
        h, w = q.shape
        e = math.ceil(w * RISE / 2) + 1
        q = cv2.warpAffine(q, np.float32([[1, 0, 0], [-RISE, 1, e + RISE * w / 2]]), (w, h + 2 * e), flags=cv2.INTER_LINEAR)
        cx = x0 + off + (a + m.shape[1] / 2) * sx
        out.append((q, cx, (b + m.shape[0] / 2 - base + cap / 2) * sy - RISE * (cx - x0), 0))
    return out, cap * sy


def _band(a, sh, p, i, T, D, g, W, H, U):
    land = W >= H
    name = (p.name or p.file.stem).upper()
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    c1, c2 = (.452 * H, .527 * H + STEEP * W) if land else (.335 * H, .74 * H + STEEP * W)
    slope = STEEP
    photo = tint(screen(g, U), lut(SEPIA))
    # hai tấm vàng nâu có hình người in chấm
    grain = screen(np.full((H, W), .5, np.float32), U, .10)
    dim = np.clip(xx / W * .45 + .55, 0, 1)

    def panel(lo, hi, x, top, head, flip=False):
        k = (grain * dim)[..., None]
        f = np.array(lo) * (1 - k) + np.array(hi) * k
        im, px, py, _ = aim(p, W, H, x, top, head, 9e9)
        if flip: im, px = cv2.flip(im, 1), 2 * x - px - im.shape[1]
        m = np.float32([[1, 0, px], [0, 1, py]])
        q = cv2.warpAffine(im, m, (W, H), borderValue=(0, 0, 0, 0))
        gr = cv2.cvtColor(q[..., :3], cv2.COLOR_RGB2GRAY).astype(np.float32) / 255
        gr = screen(np.clip((gr - .12) * 1.25, 0, 1), U, .30)[..., None]
        al = q[..., 3:].astype(np.float32) / 255 * .92
        f = f * (1 - al) + (np.array([62, 46, 24]) * (1 - gr) + np.array([190, 178, 138]) * gr) * al
        return np.dstack([f, np.full((H, W), 255.)]).clip(0, 255).astype(np.uint8)
    A = panel((48, 32, 12), (142, 104, 48), (.27 if land else .30) * W, -.50 * H if land else -.20 * H, .70 * H if land else .44 * H)
    B = panel((60, 42, 16), (134, 98, 46), (.86 if land else .80) * W, -.30 * H if land else .12 * H, .55 * H if land else .34 * H, True)

    def scene(t):
        z = 1.05 - .05 * e_out(seg(t, 0, D))
        f = place(photo, W, H, W / 2, H / 2, z, edge=True)
        u, v = mix(-.02 * H, c1, e_out(seg(t, .06, .40))), mix(c2 + .55 * H, c2, e_out(seg(t, .06, .40)))
        for im, k in ((A, u - slope * xx - yy), (B, yy - v + slope * xx)):
            soft = np.clip(1 + k / (U * .035), 0, 1) * (k < 0) * .55                     # bóng đổ của tấm lên ảnh
            f[..., :3] = (f[..., :3] * (1 - soft[..., None])).astype(np.uint8)
            m = np.clip(k + .5, 0, 1)[..., None]
            f = (f * (1 - m) + im * m).astype(np.uint8)
        return f
    sh.scenes.append(Layer(f"dai-cheo-{i + 1}", T, D, scene))
    # chữ trắng chạy theo mép tấm trên: trồi lên từ mép
    word = name + " "
    rep = max(2, math.ceil(26 / len(word)))
    sg, sc = slanted((word * rep).strip(), W, H, .05 * W, (.765 if land else 1.02) * W, (.070 if land else .032) * H, style="Bold Condensed", lean=.16, fat=.035, track=.05)
    line_y = c1 - slope * .05 * W - sc * .5 + U * .030

    def ribbon(t):
        q = e_out(seg(t, .28, .43))
        if q <= 0: return blank(W, H)
        m = stamp(W, H, [(m, x, y + line_y + (1 - q) * sc * 1.7, 0) for m, x, y, _ in sg]).astype(np.float32) / 255
        m *= np.clip(c1 + U * (.055 + .5 * seg(t, .41, .43)) - slope * xx - yy + .5, 0, 1)
        return solid((252, 252, 250), m)
    whole = {}

    def ribbon_(t):
        if t < .45: return ribbon(t)
        if "f" not in whole: whole["f"] = ribbon(1)
        return whole["f"]
    sh.overlays.append(Layer(f"chu-trang-{i + 1}", T, D, ribbon_))
    # chữ viền ở tấm dưới
    og, oc = slanted(name, W, H, (.36 if land else .15) * W, 1.02 * W, (.155 if land else .07) * H, style="Bold Condensed", lean=.16, track=.05)
    m = stamp(W, H, [(q, x, y + (.965 * H if land else .945 * H), 0) for q, x, y, _ in og])
    w = max(1, round(U * .0022))
    rim = cv2.subtract(cv2.dilate(m, np.ones((2 * w + 1,) * 2, np.uint8)), m).astype(np.float32) / 255
    out = solid((206, 190, 140), rim * .55)
    # chữ vàng: hiện từ hai đầu vào giữa
    x0, x1 = (.07 * W, .93 * W) if land else (.05 * W, .95 * W)
    gg, gc = slanted(name, W, H, x0, x1, (.190 if land else .13) * H, style="Bold Condensed", lean=.13, fat=.035, track=.07)
    mid_y = (.735 * H if land else .665 * H)
    N, tab = len(gg), lut(((0, (112, 88, 20)), (.35, (164, 134, 40)), (.62, (232, 216, 104)), (.80, (250, 244, 160)), (1, (150, 116, 30))))
    # chỉ số mỗi chữ cái tính từ đầu gần nhất
    lit = []
    for j, (q, x, y, _) in enumerate(gg):
        h, wd = q.shape
        v = (np.arange(h)[:, None] / h + (np.arange(wd)[None] - wd / 2) * RISE / h).astype(np.float32)
        v = np.clip(.94 - np.abs(v - .30) * 1.25 + .10 * math.sin(j * 1.9), 0, 1)
        lit.append(solid(tab[(v * 255).astype(np.uint8)], q.astype(np.float32) / 255))

    def golden(t):
        f = blank(W, H)
        if t > .16: f = over(f, fade(push(out, W, H, W * .10 * (1 - e_out(seg(t, .16, .45))) - W * .02 * seg(t, .45, D), 0, 1, 0, 0), seg(t, .16, .34)))
        for j, (q, x, y, _) in enumerate(gg):
            at = .06 + .30 * min(j, N - 1 - j) / max(1, (N - 1) / 2)
            u = seg(t, at, at + .12)
            if u > 0: paste(f, fade(lit[j], u), x - q.shape[1] / 2, y + mid_y - q.shape[0] / 2)
        return f
    keep = {}

    def golden_(t):
        return golden(t)
    sh.overlays.append(Layer(f"chu-vang-{i + 1}", T, D, golden_))
    # tia điện vàng quấn quanh người
    seed = np.random.default_rng([a.seed, i, 7])
    ks = [int(v) for v in seed.integers(0, 9999, 40)]

    def bolt(t):
        if not .03 < t < .62: return blank(W, H)
        r = np.random.default_rng(ks[int(t * 15) % 40])
        c = np.zeros((H, W), np.uint8)
        q = seg(t, .03, .22)
        X, Y, R = .5 * W, (.40 if land else .44) * H, U * mix(.07, .27, e_out(q))
        fat_ = U * .024 * (1 - seg(t, .36, .62)) + 1

        def draw(pts):
            n = len(pts)
            for j in range(n - 1):
                w = max(1, round(fat_ * math.sin(math.pi * (j + .7) / n) ** 1.4))
                cv2.line(c, tuple(int(v) for v in pts[j]), tuple(int(v) for v in pts[j + 1]), 255, w, cv2.LINE_AA)
        for _ in range(3 if q > .5 else 1):
            s, e = r.uniform(0, 6.28), r.uniform(1.2, 2.6)
            an = np.linspace(s, s + e, 26)
            rr = R * (1 + .10 * np.sin(an * 2 + s) + np.cumsum(r.normal(0, .006, 26)))
            draw(np.stack([X + rr * np.cos(an), Y + rr * np.sin(an)], 1))
        if .14 < t < .42:                                       # hai nhánh phóng ra mép khung
            for e0, e1 in (((X + R * .7, Y - R * .6), (W * 1.02, H * r.uniform(-.02, .20))), ((X - R * .8, Y + R * .6), (W * r.uniform(-.02, .12), H * r.uniform(.72, .92)))):
                k = np.linspace(0, 1, 16)[:, None]
                pt = np.array(e0) * (1 - k) + np.array(e1) * k
                pt[1:-1] += r.normal(0, U * .011, (14, 2))
                draw(pt)
        m = c.astype(np.float32) / 255
        s = cv2.resize(m, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        g1 = cv2.resize(cv2.GaussianBlur(s, (0, 0), U * .0022) * 1.2, (W, H))
        g2 = cv2.resize(cv2.GaussianBlur(s, (0, 0), U * .008) * 1.3, (W, H))
        al = np.clip(np.maximum(m, np.maximum(g1, g2 * .8)), 0, 1)
        hot = np.clip(m + g1 * .5, 0, 1)[..., None]
        return fade(solid(np.array([255, 196, 40]) * (1 - hot) + np.array([255, 252, 225]) * hot, al), 1 - seg(t, .50, .62))
    sh.overlays.append(Layer(f"tia-dien-{i + 1}", T, min(D, sh.snap(.64)), bolt))
    # người trồi lên, chớp bóng cam mấy khung đầu, cuối cảnh lướt sang trái
    head = (.185 if land else .135) * H * (1.25 if p.half else 1)
    end = .105 if land else .29
    im, px, py, _ = aim(p, W, H, .5 * W, end * H, head, (.62 if land else 1.15) * W)
    ty = np.interp(np.arange(0, .56, .01), [0, .033, .10, .167, .2, .233, .267, .3, .333, .4, .5, .55], np.array([.52, .44, .30, .20, .15, .10, .073, .055, .04, .015, .003, 0]) + end)
    fire = solid(np.linspace(0, 1, im.shape[0])[:, None, None] * np.array([26, 30, 24]) + np.array([200, 122, 40]), im[..., 3].astype(np.float32) / 255)

    def actor(t):
        k = int(t * 30 + 1e-4)
        if k in (2, 4): return blank(W, H)                      # hai khung tắt hẳn
        y = np.interp(t, np.arange(0, .56, .01), ty) * H
        x = px - .20 * W * seg(t, D - .30, D + .02) ** 1.7
        f = blank(W, H)
        return paste(f, fire if k in (0, 3, 6) else im, x, y)
    sh.overlays.append(Layer(f"nguoi-{i + 1}", T, D, actor))


def _hollow(a, sh, p, i, T, D, g, W, H, U):
    """Nền đen, chữ to khoét lộ ảnh vàng, chân dung trượt từ phải vào giữa chữ."""
    land = W >= H
    s = (p.role or a.team or p.name or p.file.stem).upper()
    lines = two_lines(s, "") if len(s) > (13 if land else 6) and " " in s else [s]
    box = ((.083, .300, .848, .380) if len(lines) == 1 else (.083, .225, .848, .530)) if land else ((.06, .39, .88, .20) if len(lines) == 1 else (.06, .33, .88, .33))
    gl = block(lines, box[0] * W, box[1] * H, box[2] * W, box[3] * H, .03 * H, most=2.4, grow=.38, style="Bold Condensed", lean=.16, fat=.030, track=.005, space=.55)
    m = stamp(W, H, gl).astype(np.float32)[..., None] / 255
    xx = np.arange(W)[None, :, None] / W
    pic = tint(np.clip(g, 0, 1), lut(AURUM)).astype(np.float32)
    pic[..., :3] *= .50 + .62 * np.exp(-((xx - .5) / .26) ** 2)
    pic = pic.clip(0, 255).astype(np.uint8)
    head, two = (.43 if land else .20) * H, len(lines) > 1
    if two: head *= 1.4
    im, px, py, _ = aim(p, W, H, .5 * W, (.235 - .07 * two if land else .375 - .04 * two) * H, head, 9e9)

    def fn(t):
        x = mix(.66 * W, 0, 1 - (1 - seg(t, .14, .68)) ** 2.4)
        z = 1 + .03 * t / D
        f = place(pic, W, H, W / 2, H / 2, 1.04 + .04 * t / D, edge=True)
        f = over(f, push(im, W, H, px + x, py, z, W / 2, H / 2))
        k = m if t < 1e-6 else cv2.warpAffine(m, np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z)]]), (W, H))[..., None]
        f = (f * (k * (.6 + .4 * seg(t, 0, .1)))).astype(np.uint8)
        f[..., 3] = 255
        return f
    sh.scenes.append(Layer(f"chu-khoet-{i + 1}", T, D, fn))


# ------------------------------------------------------------------ split: bóng người chia đôi
def lines_of(im, U, cut=26):
    """Nét trong bóng người: chỗ sẫm hơn hẳn xung quanh (nếp áo, cổ áo, mắt), 0..1."""
    al = im[..., 3].astype(np.float32) / 255
    g = cv2.cvtColor(im[..., :3], cv2.COLOR_RGB2GRAY).astype(np.float32)
    g = cv2.GaussianBlur(g, (0, 0), max(.6, U * .0009))
    s = U * .012
    around = cv2.GaussianBlur(g, (0, 0), s) / np.maximum(cv2.GaussianBlur(al, (0, 0), s), .05)
    inner = cv2.erode(al, np.ones((max(2, round(U * .006)),) * 2, np.uint8))
    return np.clip((around - g - cut) / 14, 0, 1) * inner


def split(a, sh):
    W, H, U = sh.W, sh.H, min(sh.W, sh.H)
    land = W >= H
    ps = a.people
    if not 2 <= len(ps) <= 3: die("split cần 2 người, thêm người thứ ba nếu muốn dùng riêng cho đoạn chân dung mở đầu")
    beat, at0 = music(a, sh)
    E = sh.snap(on_beat(a.each or 1.4, beat, 2))
    if E < 1.1: die("split cần --each từ 1.1 giây trở lên (độ dài đoạn chân dung mở đầu)")
    end = sh.snap(E + on_beat(3.3 + a.hold, beat, 4))
    light, dark = (np.array(rgb(c.strip()), np.float32) for c in a.duo.split(","))
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

    def side(t):
        """1 là phía sáng. Đường chia nằm ngang rồi xoay ngược chiều kim đồng hồ thành dọc."""
        q = seg(t, E - .27, E)
        an = math.pi / 2 * (q * .75 + .25 * e_io(q))
        n = (xx - W / 2) * math.sin(an) + (yy - H / 2) * math.cos(an)
        return np.clip(.5 - n, 0, 1)

    def shown(m, li, s, k):
        """Bóng người ngược màu với nền phía sau, nét bên trong mang màu nền."""
        v = (s * (1 - li) + (1 - s) * li)[..., None]             # 1 là màu tối
        return fade(solid(light * (1 - v) + dark * v, m), k)
    still = {}

    def scene(t):
        if E - .27 < t < E: s = side(t)[..., None]
        else:
            key = t >= E
            if key not in still: still[key] = side(E if key else 0)[..., None]
            s = still[key]
        return np.dstack([light * s + dark * (1 - s), np.full((H, W), 255.)]).astype(np.uint8)
    sh.scenes.append(Layer("nen-chia-doi", 0, end, scene))
    # --- chân dung mở đầu: phần đầu và vai, đáy bo tròn
    p = ps[-1] if len(ps) == 3 else ps[0]
    hx, _, hh = p.head()
    tall = (.60 if land else .36) * H
    crop = min(p.cut.shape[0], round(hh * (1.45 if p.half else 1.62)))
    k = tall / crop
    im = cv2.resize(p.cut[:crop], None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
    h, w = im.shape[:2]
    Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
    r = h * .52                                                 # cắt vai bằng cung tròn quanh trục đầu
    keep = np.where(Y < h - r, 1, np.clip(r - np.hypot((X - hx * k) * .92, Y - (h - r)) + .5, 0, 1))
    ba, bl = im[..., 3] / 255 * keep, lines_of(im, U)

    def bust(t):
        y = np.interp(t, [0, .067, .133, .2, .267, .333, .4, .467, .533, .6], np.array([.60, .47, .34, .23, .19, .155, .11, .08, .035, 0])) * H + (.20 if land else .32) * H
        M = np.float32([[1, 0, .475 * W - hx * k], [0, 1, y]])
        m, li = (cv2.warpAffine(v.astype(np.float32), M, (W, H)) for v in (ba, bl))
        return shown(m, li, side(t), 1 - .62 * seg(t, E - .50, E - .20) - .38 * seg(t, E - .20, E - .02))
    sh.overlays.append(Layer("chan-dung", 0, E, bust))
    names = (p.name or p.file.stem).upper().split()
    two = [" ".join(names[:(len(names) + 1) // 2]), " ".join(names[(len(names) + 1) // 2:])]
    if not two[1]: two[1] = (p.role or a.team).upper()

    def soft(s, size, mw, path=HEAVY):
        """Chữ trắng có bóng mờ lệch xuống phải: đọc được trên cả hai nửa."""
        t = text(s, path, size, mw)
        e = round(size * .30)
        f = blank(t.shape[1] + 2 * e, t.shape[0] + 2 * e)
        paste(f, t, e, e)
        g = cv2.warpAffine(f[..., 3], np.float32([[1, 0, size * .045], [0, 1, size * .06]]), (f.shape[1], f.shape[0])).astype(np.float32) / 255
        g = np.clip(cv2.GaussianBlur(g, (0, 0), size * .035) * 1.1 + cv2.GaussianBlur(g, (0, 0), size * .11) * .9, 0, .92)
        return over(solid((10, 10, 12), g), f)
    tags = blank(W, H)
    c = soft(two[0], U * .082, W * .40)
    paste(tags, c, W * .05 - U * .02, H * (.185 if land else .16) - c.shape[0] / 2)
    if two[1]:
        c = soft(two[1], U * .082, W * .40)
        paste(tags, c, W * .955 - c.shape[1] + U * .02, H * (.885 if land else .84) - c.shape[0] / 2)
    sh.overlays.append(Layer("ten-mo-dau", 0, E, lambda t: fade(tags, seg(t, .0, .40) * (1 - seg(t, E - .14, E - .06)))))
    # --- hai bóng người chồng nhau ở giữa rồi tách sang hai bên
    quiet = 1 - .85 * np.clip((yy / H - (.60 if land else .68)) / .08, 0, 1)       # sau hàng chữ thì bớt nét cho dễ đọc
    half = still.setdefault(True, side(E)[..., None])[..., 0]
    for q, c0, c1, tag in ((ps[0], .478, .395 if land else .29, "trai"), (ps[1], .505, .595 if land else .71, "phai")):
        top, head = (.135 * H, .165 * H) if land else (.25 * H, .125 * H)
        im, px, py, _ = aim(q, W, H, 0, top, head * (1.2 if q.half else 1), (.52 if land else .95) * W)
        m0, l0 = im[..., 3].astype(np.float32) / 255, lines_of(im, U, 40)

        def figure(t, m0=m0, l0=l0, px=px, py=py, c0=c0, c1=c1):
            x = W * mix(c0, c1, 1 - (1 - seg(t, 0, 1.15)) ** 3)
            M = np.float32([[1, 0, px + x], [0, 1, py]])
            m, li = (cv2.warpAffine(v, M, (W, H)) for v in (m0, l0))
            li *= quiet
            return shown(m, li, half, seg(t, -.03, .42) ** 1.1)
        sh.overlays.append(Layer(f"bong-{tag}", E, end - E, figure))
    if not a.no_branch:
        br = branch(W, H, U, a.seed)

        def twig(t):
            q = e_out(seg(t, .95, 1.9))
            if q <= 0: return blank(W, H)
            m = br * np.clip((q * .30 * W * (1 if land else 2) - xx) / (.02 * W) + .5, 0, 1)
            return solid(dark, m)
        sh.overlays.append(Layer("canh-cay", E, end - E, twig))
    # --- tên phim, tên đội: từng chữ hiện mờ dần theo thứ tự lộn xộn
    big = (a.team or " & ".join(q.name or q.file.stem for q in ps[:2])).upper()
    size, mw = (.105 * U, .74 * W) if land else (.105 * U, .90 * W)
    f = font(HEAVY, size)
    sp = size * .07
    wide = f.getlength(big) + sp * (len(big) - 1)
    if wide > mw: size *= mw / wide; f = font(HEAVY, size); sp = size * .07; wide = f.getlength(big) + sp * (len(big) - 1)
    x, y0 = (W - wide) / 2, (.782 if land else .80) * H
    base = mid_of(f)
    rng = np.random.default_rng(a.seed)
    order, ims = rng.permutation(len(big)), []
    for j, ch in enumerate(big):
        if ch != " ":
            e = round(size * .5)
            t_ = Image.new("RGBA", (round(f.getlength(ch)) + 2 * e, round(size * 1.6) + 2 * e))
            ImageDraw.Draw(t_).text((e, e + base), ch, (255, 255, 255, 255), f, anchor="ls")
            t_ = from_pil(t_)
            g = cv2.warpAffine(t_[..., 3], np.float32([[1, 0, size * .045], [0, 1, size * .06]]), (t_.shape[1], t_.shape[0])).astype(np.float32) / 255
            g = np.clip(cv2.GaussianBlur(g, (0, 0), size * .035) * .9 + cv2.GaussianBlur(g, (0, 0), size * .11) * .8, 0, .85)
            ims.append((solid((10, 10, 12), g), t_, x - e, y0 - e - base + size * .36, .05 + 1.05 * float(order[j]) / max(1, len(big) - 1)))
        x += f.getlength(ch) + sp

    def title(t):
        f = blank(W, H)
        for pick in (0, 1):                                     # bóng của mọi chữ nằm dưới, khỏi đè chữ bên cạnh
            for it in ims:
                q = seg(t, it[4], it[4] + 1.0) ** 1.4
                if q > 0: paste(f, fade(it[pick], q), it[2], it[3])
        return f
    sh.overlays.append(Layer("ten-lon", E, end - E, title))
    small = blank(W, H)
    if a.sub:
        c = soft(a.sub, U * .062, W * .6, SLANT)
        paste(small, c, W / 2 - c.shape[1] / 2, (.635 if land else .735) * H - c.shape[0] / 2)
    for q, X_ in ((ps[0], .405 if land else .27), (ps[1], .605 if land else .73)):
        if q.name or q.role:
            c = soft(q.role or q.name, U * .044, W * (.19 if land else .44))
            paste(small, c, X_ * W - c.shape[1] / 2, (.912 if land else .862) * H - c.shape[0] / 2)
    sh.overlays.append(Layer("chu-nho", E, end - E, lambda t: fade(small, seg(t, .35, 1.5))))
    return at0


def mid_of(f): return -f.getbbox("Ấ", anchor="ls")[1]


def branch(W, H, U, seed):
    """Cành khô và con chim đậu ở góc trên trái, mặt nạ 0..1."""
    S = 2
    im = Image.new("L", (W * S, H * S))
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng([seed, 11])
    u = U * S

    def grow(x, y, an, ln, w, dep):
        n = 7
        for j in range(n):
            an += rng.normal(0, .16)
            q = x + ln / n * math.cos(an), y + ln / n * math.sin(an)
            wd = w * (1 - .62 * j / n)
            d.line([(x, y), q], fill=255, width=max(1, round(wd)))
            d.ellipse([q[0] - wd / 2, q[1] - wd / 2, q[0] + wd / 2, q[1] + wd / 2], fill=255)
            x, y = q
            if dep and j in (2, 4, 5): grow(x, y, an + rng.choice((-1, 1)) * rng.uniform(.45, .95), ln * rng.uniform(.34, .55), wd * .62, dep - 1)
    y = (.215 if W >= H else .13) * H * S
    grow(-.01 * u, y - .01 * u, .10, .20 * u, .0085 * u, 2)
    grow(.17 * u, y + .012 * u, -.38, .17 * u, .0042 * u, 2)
    x, y = .046 * u, y - .030 * u                               # chim: thân, đầu, mỏ, đuôi
    d.ellipse([x - .013 * u, y - .026 * u, x + .013 * u, y + .024 * u], fill=255)
    d.ellipse([x - .009 * u, y - .042 * u, x + .013 * u, y - .020 * u], fill=255)
    d.polygon([(x + .010 * u, y - .036 * u), (x + .024 * u, y - .031 * u), (x + .010 * u, y - .026 * u)], fill=255)
    d.polygon([(x - .011 * u, y + .010 * u), (x + .004 * u, y + .020 * u), (x - .006 * u, y + .062 * u), (x - .014 * u, y + .058 * u)], fill=255)
    return np.asarray(im.resize((W, H), Image.LANCZOS), np.float32) / 255
