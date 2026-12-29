"""Kiểu may-bay của countkit.py: máy bay húc văng số cũ, kéo số mới vào, rồi máy quay lao xuyên qua nét số ra cảnh pháo hoa.
Không chạy trực tiếp: gọi `countkit.py may-bay`. Mốc giây và tỉ lệ đo từ clip gốc (references/cach-lam.md)."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "capcut-draft" / "scripts"))
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
from layerkit import IMG, Clip, Layer, clamp, cover, cv2, die, e_io, load, media_dur, mix, rgb, seg  # noqa: E402

WF = "C:/Windows/Fonts/"
HIT = 0.525        # mũi máy bay chạm chân số cũ
DIVE = 3.0         # bắt đầu phóng xuyên
RATE = 41.5        # mỗi giây phóng thêm bấy nhiêu lần, tăng đều
SPIN = 830         # số cũ xoay ngược chiều kim đồng hồ, độ mỗi giây
SS = 3             # vẽ số to gấp ba rồi thu lại, để lúc phóng không vỡ nét


# ------------------------------------------------------------------ chữ số và máy bay: đều là mặt nạ 0-255
def heavy(text, path, size):
    if path: return ImageFont.truetype(path, size)
    if Path(WF + "impact.ttf").is_file() and text.isascii(): return ImageFont.truetype(WF + "impact.ttf", size)
    f = ImageFont.truetype(WF + "bahnschrift.ttf", size)
    f.set_variation_by_name("Bold Condensed")
    return f


def glyphs(text, path, h):
    """[(thứ tự ký tự, mặt nạ cắt sát, x trái, y đỉnh)], chữ số cao đúng h điểm; và bề ngang cả cụm."""
    f = heavy(text, path, 400)
    b = f.getbbox("0", anchor="ls")
    f = heavy(text, path, max(8, round(400 * h / (b[3] - b[1]))))
    b0 = f.getbbox("0", anchor="ls")
    out, x = [], 0.0
    for i, c in enumerate(text):
        b = f.getbbox(c, anchor="ls")
        if b[2] > b[0] and b[3] > b[1]:
            im = Image.new("L", (b[2] - b[0] + 4, b[3] - b[1] + 4))
            ImageDraw.Draw(im).text((2 - b[0], 2 - b[1]), c, 255, f, "ls")
            out.append((i, np.array(im), x + b[0] - 2, b[1] - 2 - b0[1]))
        x += f.getlength(c) + h * .018
    return out, x - h * .018


def plane(n):
    """Máy bay chở khách nhìn từ trên, mũi hướng lên; dài n điểm. Trả về ảnh xám: chỗ tối là bóng thân, khe cánh."""
    S, w = 4, 1.18
    im = Image.new("L", (round(n * w) * S, n * S))
    d, k, cx = ImageDraw.Draw(im), n * S, n * w * S / 2
    P = lambda *q: [(cx + x * k, y * k) for x, y in q]                                      # noqa: E731
    both = lambda c, *q: [d.polygon(P(*[(s * x, y) for x, y in q]), c) for s in (1, -1)]   # noqa: E731
    both(214, (.03, .285), (.14, .355), (.34, .49), (.56, .625), (.575, .668), (.50, .652), (.30, .60), (.15, .575), (.03, .59))
    both(214, (.02, .86), (.185, .975), (.19, 1.0), (.10, .985), (.02, .965))
    both(150, (.03, .572), (.15, .558), (.30, .584), (.50, .640), (.575, .668), (.50, .652), (.30, .60), (.15, .575), (.03, .59))
    for x, y in ((.17, .345), (.325, .455)):
        for s in (1, -1):
            d.rounded_rectangle((cx + (s * x - .024) * k, y * k, cx + (s * x + .024) * k, (y + .10) * k), .02 * k, 236)
            d.rectangle((cx + (s * x - .024) * k, (y + .012) * k, cx + (s * x + .024) * k, (y + .02) * k), 130)
    r = .054
    body = [(math.sin(a) * r , .11 - math.cos(a) * .11) for a in np.linspace(0, math.pi / 2, 14)] + [(r, .60), (.036, .78), (.016, .97), (0, .985)]
    d.polygon(P(*body, *[(-x, y) for x, y in body[::-1]]), 255)
    d.polygon(P((.012, .70), (.040, .72), (.030, .80), (.012, .97)), 205)
    d.polygon(P((-.026, .052), (.026, .052), (.031, .070), (-.031, .070)), 90)
    return np.array(im.resize((round(n * w), n), Image.LANCZOS))


def stamp(M, a, cx, cy, k=1.0, rot=0.0):
    """Đặt mặt nạ a (tâm cx, cy, phóng k, xoay ngược chiều kim đồng hồ rot độ) vào M; chỗ chồng lấy cái sáng hơn."""
    h, w = a.shape
    c, s = math.cos(math.radians(rot)) * k, math.sin(math.radians(rot)) * k
    T = np.float32([[c, s, cx - (c * w + s * h) / 2], [-s, c, cy - (c * h - s * w) / 2]])
    np.maximum(M, cv2.warpAffine(a, T, (M.shape[1], M.shape[0]), flags=cv2.INTER_AREA if k < .5 else cv2.INTER_LINEAR), out=M)


# ------------------------------------------------------------------ cảnh pháo hoa tự vẽ: khói đổi màu theo từng loạt, thành phố sáng đèn
class Gala:
    WAVES = ((-1, "#1B4E9E"), (.24, "#E0407E"), (1.25, "#D8478F"), (1.62, "#24548F"), (2.62, "#2A5C96"), (2.78, "#F02A3C"),
             (4.7, "#E8305A"), (6.0, "#D83A6E"), (6.8, "#2E62D8"), (8.3, "#8A4BD8"), (9.6, "#E8407A"))

    def __init__(self, sky, W, H, seed, colors=None, photo=None, dive=DIVE):
        g = np.random.default_rng(seed + 40)
        self.sky, self.W, self.H = sky, W, H
        sky.haze = None
        if colors: self.WAVES = [(t, colors[i % len(colors)]) for i, (t, _) in enumerate(self.WAVES)]
        z = max(W, H) / 1920
        y = np.linspace(0, 1, H, dtype=np.float32)[:, None]
        tr = np.zeros((H, W), np.uint8)                       # vệt khói: tia phóng cũ để lại, uốn lượn, toả từ chân trời
        n = round(74 * max(1, W / H))
        for i in range(n):
            x0 = g.uniform(-.05, 1.05)
            top, Y = g.uniform(.05, .72), np.linspace(1.02, 0, 60)
            q = np.linspace(0, 1, 60)
            wob = np.cumsum(g.normal(size=60)); wob = np.convolve(wob - wob.mean(), np.ones(9) / 9, "same") * .0062 * min(1, H / W * 1.4)
            P = np.stack([(x0 + (x0 - .5) * .42 * q ** 1.2 + wob * (.3 + q)) * W, (1.02 - (1.02 - top) * q) * H], 1)
            cv2.polylines(tr, [np.round(P * 8).astype(np.int32)], False, int(g.uniform(50, 215)), max(1, round(g.uniform(1, 3.6) * z)), cv2.LINE_AA, 3)
        soft = cv2.GaussianBlur(tr, (0, 0), 7 * z)
        cloud = cv2.resize(g.random((5, 9)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
        lit = (.55 + .50 * cloud) * (.62 + .5 * y)
        self.wash = np.clip(lit * 270 + soft * .5, 0, 255).astype(np.uint8)
        self.line = cv2.addWeighted(tr, .5, soft, .5, 0)
        self.fans = []                                        # chùm tia vàng xoè từ chân trời, đúng lúc phóng xuyên
        for t0 in (dive - .10, dive + .95, dive + 3.6):
            for i, u in enumerate(np.linspace(-1, 1, 11)):
                self.fans.append((t0 + g.uniform(0, .22), math.radians(u * 40 + g.uniform(-4, 4)), g.uniform(.80, 1.02) * (1 - .14 * abs(u))))
        self.z = z
        if photo:
            p = cover(load(photo), W, H, 1.0).astype(np.float32)
            lum = p[..., :3].max(2, keepdims=True)
            self.town = p * np.array([1, 1, 1, 0], np.float32), np.zeros((1, 1, 3), np.float32)      # ảnh thành phố: pháo hoa cộng sáng lên trên
            self.sky_only = np.clip(1.15 - cv2.GaussianBlur(lum, (0, 0), 6 * z)[..., None] / 150, .1, 1) * np.clip((.92 - y[..., None]) / .25, .08, 1)
        else: self.town, self.sky_only = self.city(g, W, H), None

    @staticmethod
    def city(g, W, H):
        """Thành phố đêm: ba lớp nhà tối, cửa sổ li ti, đèn đường hắt từ chân lên. Trả về RGBA nhân sẵn và quầng đèn."""
        S, u = 2, (.30 if W > H else .19) * H * 2
        w, h, base = W * S, H * S, H * S
        out = np.zeros((h, w, 4), np.float32)
        warm, cool = np.array([255, 178, 84], np.float32), np.array([176, 220, 255], np.float32)
        for layer, (hi, lo, bw, body, lit) in enumerate(((.90, .45, .20, (34, 16, 22), .6), (.70, .30, .25, (30, 15, 12), .9), (.40, .14, .32, (24, 12, 8), 1.1))):
            x = -g.uniform(0, bw) * u
            while x < w:
                b = int(g.uniform(.55, 1.25) * bw * u)
                t = int(g.uniform(lo, hi) * u * (1.18 if layer == 0 and g.random() < .18 else 1))
                x0, x1, y0 = max(0, int(x)), min(w, int(x) + b), base - t
                x += b * g.uniform(.86, 1.12)
                if x1 - x0 < 6: continue
                box = out[y0:base, x0:x1]
                box[:] = (*body, 255)
                rise = np.linspace(0, 1, t, dtype=np.float32)[:, None, None] ** 2.2
                box[..., :3] += rise * np.array([190, 98, 26], np.float32) * (.62 + .25 * layer)      # đèn đường hắt lên
                cw, ch = max(5, round(u * .021)), max(6, round(u * .028))
                n, m = (x1 - x0) // cw - 1, t // ch - 1
                if n > 0 and m > 0:
                    on = g.random((m, n)) < g.uniform(.35, .85)
                    if g.random() < .3: on |= (g.random((m, 1)) < .25)                              # vài tầng sáng trọn
                    val = on * g.uniform(.5, 1, (m, n)) * lit
                    col = (warm if g.random() < .78 else cool) * val[..., None]
                    cell = np.zeros((ch, cw, 1), np.float32)
                    cell[1:max(2, round(ch * .55)), 1:max(2, round(cw * .62))] = 1
                    win = np.kron(col.astype(np.float32), cell)
                    ox = (x1 - x0 - n * cw) // 2
                    np.maximum(box[ch // 2:ch // 2 + m * ch, ox:ox + n * cw, :3], win, out=box[ch // 2:ch // 2 + m * ch, ox:ox + n * cw, :3])
                if g.random() < .4:                                                                 # viền đèn trang trí trên nóc
                    c = (warm if g.random() < .6 else np.array([255, 70, 90], np.float32)) * .9
                    box[:max(2, round(u * .008)), :, :3] = c
                    box[:, :2, :3] = np.maximum(box[:, :2, :3], c * .5); box[:, -2:, :3] = np.maximum(box[:, -2:, :3], c * .5)
        a = cv2.resize(out, (W, H), interpolation=cv2.INTER_AREA)
        lamp = cv2.GaussianBlur(a[..., :3], (0, 0), H * .012) * .6 + cv2.GaussianBlur(a[..., :3], (0, 0), H * .05) * .4
        return a, lamp

    def fan(self, img, t):
        """Tia vàng to vọt lên thành hình quạt, đuôi tàn dần."""
        W, H = self.W, self.H
        L = min(H, W * 1.1)
        lay, live = np.zeros((H, W, 3), np.uint8), False
        for t0, ang, far in self.fans:
            a = t - t0
            if not 0 < a < 1.9: continue
            live = True
            q = 1 - np.exp(-3.4 * np.linspace(max(0, a - .62), a, 12))
            X, Y = W / 2 + np.sin(ang) * q * far * L, H * .94 - np.cos(ang) * q * far * L
            dim = 1 - seg(a, .9, 1.9)
            for k in range(11):
                c = (np.array([255, 188, 70]) * (k + 1) / 11 + 60 * (k > 7)) * dim
                cv2.line(lay, (int(X[k] * 8), int(Y[k] * 8)), (int(X[k + 1] * 8), int(Y[k + 1] * 8)), tuple(float(min(255, v)) for v in c), max(1, round((2 + 7 * k / 11) * self.z)), cv2.LINE_AA, 3)
        if not live: return img
        sm = cv2.GaussianBlur(cv2.resize(lay, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 2.6 * self.z + .4)
        return cv2.add(cv2.add(img, lay), cv2.resize(sm, (W, H)))

    def tint(self, t):
        for (t0, c0), (t1, c1) in zip(self.WAVES, self.WAVES[1:]):
            if t < t1: return np.array(rgb(c0), np.float32) * (1 - e_io(seg(t, t0, t1))) + np.array(rgb(c1), np.float32) * e_io(seg(t, t0, t1))
        return np.array(rgb(self.WAVES[-1][1]), np.float32)

    def at(self, t):
        c = self.tint(t)
        on = .82 + .18 * math.sin(t * 6.1) * math.sin(t * 2.7 + 1)
        sk = self.sky.at(t)[..., :3]
        wash = cv2.merge([cv2.convertScaleAbs(self.wash, alpha=float(v) / 255 * on) for v in c])
        line = cv2.merge([cv2.convertScaleAbs(self.line, alpha=float(v) / 255 * .8) for v in c * .55 + 115])
        img = self.fan(cv2.add(cv2.add(wash, line), sk), t)
        a, lamp = self.town
        if self.sky_only is not None: img = a[..., :3] + img * self.sky_only
        else: img = img * (1 - a[..., 3:] / 255) + a[..., :3] * (.8 + .2 * on) + lamp + (a[..., 3:] / 255) * c * .05     # nhà ửng màu pháo
        return np.dstack([img.clip(0, 255).astype(np.uint8), np.full(img.shape[:2], 255, np.uint8)])


# ------------------------------------------------------------------ mặt nạ: nền đen khoét chữ và máy bay
class Matte:
    def __init__(self, old, new, W, H, a):
        i = 0
        while i < min(len(old), len(new)) and old[i] == new[i]: i += 1
        if i == max(len(old), len(new)): die(f'số cũ và số mới giống nhau: "{old}"')
        self.W, self.H = W, H
        land = W >= H
        h = .337 * H * a.scale if land else .42 * H * a.scale
        lim = (.62 if land else .84) * W
        wide = max(glyphs(old, a.digits, 400)[1], glyphs(new, a.digits, 400)[1]) / 400
        h = min(h, lim / wide)
        self.h = h
        go, wo = glyphs(old, a.digits, round(h))
        gn, _ = glyphs(new, a.digits, round(h * SS))
        x0 = (.456 if land else .5) * W - max(wo, wide * h) / 2                    # khung ngang: cụm số lệch trái một chút như clip gốc
        y0 = (.509 if a.cy == .5 else a.cy) * H - h / 2
        self.keep = np.zeros((H, W), np.uint8)
        self.out, self.new = [], []
        for c, m, x, y in go:
            p = (m, x0 + x + m.shape[1] / 2, y0 + y + m.shape[0] / 2)
            if c < i: stamp(self.keep, *p)
            else: self.out.append(p)
        gn = [(c, m, x + (.055 * h * SS if c >= i else 0), y) for c, m, x, y in gn]       # số mới đứng tách ra một chút
        self.big = np.zeros((round((h + 8) * SS), W * SS), np.uint8)               # cả số mới, to gấp SS, để phóng xuyên
        self.top = y0 - 4
        for c, m, x, y in gn:
            stamp(self.big, m, x0 * SS + x + m.shape[1] / 2, 4 * SS + y + m.shape[0] / 2)
            if c >= i: self.new.append((cv2.resize(m, None, fx=1 / SS, fy=1 / SS, interpolation=cv2.INTER_AREA), x0 + (x + m.shape[1] / 2) / SS, y0 + (y + m.shape[0] / 2) / SS))
        if not self.new: die("số mới phải dài ít nhất bằng số cũ, và có chữ khác ở cuối")
        xs = [p[1] - p[0].shape[1] / 2 for p in self.new] + [p[1] + p[0].shape[1] / 2 for p in self.new]
        n = round(.98 * h)
        if a.pull:
            im = load(a.pull)
            if (im[..., 3] > 250).mean() > .97: die(f"{Path(a.pull).name}: cần ảnh tách nền, PNG trong suốt")
            ys, xs_ = np.nonzero(im[..., 3] > 20)
            if not len(ys): die(f"{Path(a.pull).name}: ảnh trống")
            im = im[ys.min():ys.max() + 1, xs_.min():xs_.max() + 1]
            k = min(n / im.shape[0], 1.25 * h / im.shape[1])
            im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA).astype(np.float32)
            grey = im[..., :3].max(2) / np.maximum(im[..., 3], 1)
            self.ship = (im[..., 3] * (.62 + .38 * grey)).clip(0, 255).astype(np.uint8)       # giữ chút sáng tối của ảnh
        else: self.ship = plane(n)
        self.n, self.sx = self.ship.shape[0], (min(xs) + max(xs)) / 2 + .015 * h
        self.y1, self.yt = y0 + h, y0 + h * .02
        self.v = (H - self.y1) / HIT                                               # mũi chạm đáy khung ở giây 0
        self.dock = (H + self.n - self.yt) / self.v                                # đuôi rời số mới: số đã vào chỗ
        self.gone = (H + self.n) / self.v
        self.dive = max(a.dive if a.dive else DIVE, self.dock + .25)
        self.aim()
        flat = np.zeros((H, W), np.uint8)
        self.flat = cv2.max(flat, self.zoom(1.0))

    def aim(self):
        """Điểm phóng tới: nằm sâu trong nét số, gần giữa khung. Rồi tìm mức phóng mà nét số phủ kín khung."""
        d = cv2.distanceTransform((self.big > 127).astype(np.uint8), cv2.DIST_L2, 5) / SS
        y, x = np.mgrid[0:d.shape[0], 0:d.shape[1]].astype(np.float32)
        far = np.hypot(x / SS - .511 * self.W, y / SS + self.top - self.H / 2)
        j = int(np.argmax(np.minimum(d, .11 * self.h) - far * .06))
        self.c = (float(x.flat[j]) / SS, float(y.flat[j]) / SS + self.top)
        self.full = next((s for s in range(8, 160, 2) if self.zoom(s).min() > 250), 160)
        self.rate = max(RATE, self.full / 1.25)                                    # nét mảnh thì phóng nhanh hơn, vẫn xong trong khoảng một giây
        self.end = self.dive + (self.full - 1) / self.rate

    def zoom(self, s):
        k = s / SS
        T = np.float32([[k, 0, self.c[0] * (1 - s)], [0, k, self.c[1] + (self.top - self.c[1]) * s]])
        m = cv2.warpAffine(self.big, T, (self.W, self.H), flags=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
        if k > 1.5: m = cv2.convertScaleAbs(cv2.subtract(m, 127.5 - 127.5 / min(k, 9) ** .8), alpha=min(k, 9) ** .8)    # phóng to vẫn sắc mép
        return m

    def mask(self, t):
        if t >= self.dive: return self.zoom(1 + self.rate * (t - self.dive))
        if t >= self.gone: return self.flat
        M = self.keep.copy()
        p, q = t - HIT, t - self.dock
        for j, (m, x, y) in enumerate(self.out):
            s = clamp((p - .012) / .346, 0, 9)
            f = s ** .88
            far = self.W / self.H if self.W < self.H else 1
            lean = 1 + .16 * (j - len(self.out) + 1)                               # nhiều số thì văng toả ra
            stamp(M, m, x + .345 * self.W * f * lean * (1 if far == 1 else 1.05), y - .44 * self.H * f * (1 if far == 1 else .72), mix(1, .56, clamp(s)), SPIN * lean * .346 * s)
        for m, x, y in self.new: stamp(M, m, x, y + max(0, -q) * self.v * 1.11)    # số mới móc theo đuôi, tới chỗ thì đứng
        stamp(M, self.ship, self.sx, self.H - self.v * t + self.n / 2)
        return M

    def at(self, t):
        a = 255 - self.mask(t)
        z = np.zeros_like(a)
        return cv2.merge([z, z, z, a])


def under(im, size):
    """Lót bóng tối mềm dưới lời chúc: pháo nổ trắng phía sau vẫn đọc được."""
    b = cv2.GaussianBlur(im[..., 3], (0, 0), max(1.0, size * .42)).astype(np.float32) * 2.1
    out = im.copy()
    out[..., 3] = np.maximum(im[..., 3], b.clip(0, 170).astype(np.uint8))
    return out


def pair(a):
    """'2026>2027' hoặc --year 2027."""
    v = a.value.strip()
    if not v: return str(a.year - 1), str(a.year)
    q = [s.strip() for s in v.split(">")]
    if len(q) != 2 or not all(q): die(f'may-bay nhận "cũ>mới", ví dụ "{a.year - 1}>{a.year}" hoặc "30%>50%"; nhận "{v}"')
    if max(map(len, q)) > 8: die("may-bay: mỗi bên tối đa 8 ký tự")
    return q


def fly(sh, a, kit):
    """kit: chính module countkit (Sky, script_mask, note, dim)."""
    W, H = sh.W, sh.H
    old, new = pair(a)
    mt = Matte(old, new, W, H, a)
    end = sh.snap(mt.end + 1 / sh.fps)
    T = sh.snap(mt.dive + a.after)
    if T < end + .3: die(f"--after ít nhất {end + .3 - mt.dive:.1f} giây: phóng xuyên xong mới hết cảnh")
    if a.clip:
        if Path(a.clip).suffix.lower() not in IMG and media_dur(a.clip) - a.start < T - .05:
            print(f"  cảnh báo: {Path(a.clip).name} còn {media_dur(a.clip) - a.start:.2f}s, cần {T:.2f}s: MP4 giữ khung cuối, CapCut sẽ báo lỗi")
        c = Clip(a.clip, W, H, sh.fps, a.start, T, a.focus)
        sh.scenes.append(Layer("canh", 0, T, c.at, src=a.clip, src_in=a.start))
    else:
        cols = [c.strip() for c in a.fire.split(",") if c.strip()] if a.fire else None
        gala = Gala(kit.Sky(W, H, T, a.seed, cols), W, H, a.seed, cols, a.photo, mt.dive)
        sh.scenes.append(Layer("phao-hoa", 0, T, gala.at))
    sh.overlays.append(Layer("so-may-bay", 0, end, mt.at))
    say = [s.strip() for s in (a.say or "").split("|") if s.strip()][:2]
    if say:
        size = round((W if W < H else H * 1.15) * .088)
        t0, room = end + .05, (T - end - .05) / len(say)
        for i, s in enumerate(say):
            b, e = sh.snap(t0 + i * room), sh.snap(t0 + (i + 1) * room)
            m = kit.script_mask(W, H, s, a.hand, size, round(H * (.44 if W < H else .40)))
            f = kit.note(m, size, False, (e - b) if i < len(say) - 1 else 0)
            sh.overlays.append(Layer(f"loi-{i + 1}", b, e - b, lambda t, f=f: under(f(t), size)))
    if a.music:
        cut = (a.drop - mt.dive) if a.drop is not None else 0.0
        s0, have = max(0.0, -cut), media_dur(a.music) - max(0.0, cut)
        if have < 1: die("--drop vượt quá bài nhạc")
        sh.audio.append({"src": a.music, "start": s0, "in": max(0.0, cut), "duration": min(T - s0, have), "fade_out": 1.0})
    print(f"  chạm số cũ {HIT:.2f}s, số mới vào chỗ {mt.dock:.2f}s, phóng xuyên {mt.dive:.2f}-{mt.end:.2f}s, tổng {T:.2f}s")
