"""Kiểu may-bay của countkit.py: máy bay húc văng số cũ, kéo số mới vào, rồi máy quay lao xuyên qua nét số ra cảnh pháo hoa.
Không chạy trực tiếp: gọi `countkit.py may-bay`. Mốc giây và tỉ lệ đo từ clip gốc (references/cach-lam.md)."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "capcut-draft" / "scripts"))
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
from layerkit import IMG, Clip, Layer, clamp, cover, cv2, die, load, media_dur, mix, rgb, seg  # noqa: E402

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
    for x, y in ((.265, .325), (.405, .415)):                                               # bốn động cơ nhô ra trước cánh
        for s in (1, -1):
            d.rounded_rectangle((cx + (s * x - .036) * k, y * k, cx + (s * x + .036) * k, (y + .13) * k), .022 * k, 250)
            d.rectangle((cx + (s * x - .036) * k, (y + .016) * k, cx + (s * x + .036) * k, (y + .024) * k), 165)
    both(236, (.02, .275), (.085, .315), (.24, .395), (.42, .50), (.565, .625), (.59, .668), (.47, .632), (.30, .588), (.15, .565), (.02, .57))
    both(190, (.03, .548), (.15, .546), (.30, .570), (.47, .616), (.59, .668), (.47, .632), (.30, .588), (.15, .565), (.03, .568))
    both(232, (0, .83), (.055, .855), (.140, .920), (.190, 1.0), (.115, .972), (.05, .955), (0, .95))
    r = .060
    body = [(math.sin(a) * r, .13 - math.cos(a) * .13) for a in np.linspace(0, math.pi / 2, 14)] + [(r, .55), (.045, .72), (.028, .86), (0, .93)]
    d.polygon(P(*body, *[(-x, y) for x, y in body[::-1]]), 255)
    d.polygon(P((-.028, .058), (.028, .058), (.034, .076), (-.034, .076)), 140)
    return np.array(im.resize((round(n * w), n), Image.LANCZOS))


def stamp(M, a, cx, cy, k=1.0, rot=0.0):
    """Đặt mặt nạ a (tâm cx, cy, phóng k, xoay ngược chiều kim đồng hồ rot độ) vào M; chỗ chồng lấy cái sáng hơn."""
    h, w = a.shape
    c, s = math.cos(math.radians(rot)) * k, math.sin(math.radians(rot)) * k
    T = np.float32([[c, s, cx - (c * w + s * h) / 2], [-s, c, cy - (c * h - s * w) / 2]])
    np.maximum(M, cv2.warpAffine(a, T, (M.shape[1], M.shape[0]), flags=cv2.INTER_AREA if k < .5 else cv2.INTER_LINEAR), out=M)


# ------------------------------------------------------------------ cảnh pháo hoa tự vẽ: trời xanh đen, vệt khói xoắn, quả pháo chấm sáng, chùm tia vàng, phố xa lên đèn
RED, PALE, GOLD, BLUE = "#FF1E26", "#FFE4DC", "#FFCB3E", "#2478FF"


def splat(buf, P, C, r):
    """Cộng các hạt sáng tròn mềm vào buf (float32). P: n x 2 điểm ảnh; C: n x 3; r: bán kính."""
    H, W = buf.shape[:2]
    k = max(1, math.ceil(r))
    X, Y = np.floor(P[:, 0]).astype(int), np.floor(P[:, 1]).astype(int)
    fx, fy = P[:, 0] - X, P[:, 1] - Y
    ok = (X >= k) & (X < W - k - 1) & (Y >= k) & (Y < H - k - 1)
    X, Y, fx, fy, C = X[ok], Y[ok], fx[ok], fy[ok], C[ok]
    if not len(X): return
    flat = buf.reshape(-1, 3)
    for j in range(-k, k + 2):
        for i in range(-k, k + 2):
            w = np.clip(r + .5 - np.hypot(i - fx, j - fy), 0, 1)
            np.add.at(flat, (Y + j) * W + X + i, C * w[:, None])


class Gala:
    """Lịch tính theo giây, viết lại từ clip gốc. Giây trước lúc phóng xuyên là số tuyệt đối, sau đó tính từ `dive`."""

    def __init__(self, W, H, dur, seed, colors=None, photo=None, dive=DIVE):
        g = np.random.default_rng(seed + 40)
        self.W, self.H, self.g = W, H, g
        land = W >= H
        self.sw = W if land else W * 1.62                      # khung dọc: lấy phần giữa của cảnh ngang
        self.sh = H if land else H * .80
        self.z = self.sw / 1920
        role = [RED, PALE, GOLD, BLUE]
        if colors: role = [colors[i % len(colors)] for i in range(4)]
        self.red, self.pale, self.gold, self.blue = (np.array(rgb(c), np.float32) for c in role)
        self.haze, self.wet = np.float32([58, 62, 92]) * np.ones((H // 2, W // 2, 3), np.float32), None      # màu khói khi không có pháo rọi vào
        self.lights, self.shells, self.comets, self.stars = [], [], [], []
        D = dive
        self.lamp(-.4, .52, .20, .50, self.red * .94 + self.blue * .22, .95, 1.62, .42)
        self.lamp(-.4, .30, .74, .20, np.float32([110, 200, 215]), .55, 2.2, .7)
        self.shell(.10, .33, .42, .17, self.pale, self.red, 210, 1.9)
        self.shell(.22, .60, .36, .17, self.pale, self.red, 210, 2.0)
        self.rise(g, .75, 26, (.22, .56), (.42, .74), np.float32([150, 215, 235]), 1.35)
        self.lamp(1.30, .42, .52, .62, self.blue * .38 + np.float32([24, 84, 88]), .74, max(.1, D - 2.2), .5)      # số mới vào chỗ rồi vẫn đọc được
        self.lamp(D - .75, .46, .50, .34, np.float32([190, 92, 70]), .75, .30, .4)
        t = D
        while t < dur + .4:
            self.round(g, t)
            t += 5.6
        w, h = self.w, self.h = W // 2, H // 2                 # trời và khói vốn mềm: tính ở nửa cỡ cho nhanh
        y = np.linspace(0, 1, h, dtype=np.float32)[:, None]
        big = lambda a, b: cv2.resize(g.random((a, b)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)     # noqa: E731
        self.cloud = cv2.merge([(.72 + .56 * (big(6, 11) * .6 + big(14, 26) * .4)) * .80] * 3)
        self.base = (np.float32([6, 8, 26]) + np.float32([10, 14, 34]) * y[..., None]) * np.ones((1, w, 1), np.float32)
        self.wisp = self.trails(g)
        self.scar = cv2.merge([self.scars()] * 3)
        q = self.q = max(2, W // 160)
        self.gy, self.gx = np.mgrid[0:H // q + 1, 0:W // q + 1].astype(np.float32) * q
        if photo: rgbs, al = self.ground(photo)
        else: rgbs, al = self.skyline(g)
        self.y0 = int(np.argmax(al.max(1) > .004))             # chỉ ghép cảnh dưới đất từ hàng này trở xuống
        rgbs, al = rgbs[self.y0:], cv2.merge([al[self.y0:]] * 3)
        self.town, self.town_a, self.hole = rgbs * al, al, 1 - al
        sm = cv2.resize(cv2.copyMakeBorder(self.town, self.y0, 0, 0, 0, cv2.BORDER_CONSTANT), (W // 8, H // 8), interpolation=cv2.INTER_AREA)
        self.city_glow = cv2.resize(cv2.GaussianBlur(sm, (0, 0), 10 * self.z), (w, h)) * .35

    # -------------------------------------------- lịch bắn
    def px(self, x, y): return self.W / 2 + (x - .5) * self.sw, self.H - (1 - y) * self.sh

    def lamp(self, t, x, y, r, c, power, hold, fall): self.lights.append((t, *self.px(x, y), r * self.sw, np.float32(c), power, hold, fall))

    def shell(self, t, x, y, r, hot, cold, n, life=1.35, petal=0.0):
        v = self.g.normal(size=(n, 3))
        v = v[:, :2] / np.linalg.norm(v, axis=1, keepdims=True) * self.g.uniform(.90, 1.04, (n, 1))
        self.shells.append((t, *self.px(x, y), r * self.sw, hot, cold, v.astype(np.float32), self.g.random(n).astype(np.float32), life, petal))

    def rise(self, g, t, n, xs, ys, c, life):
        """Đốm sáng nhỏ vọt lên từ quảng trường, đuôi mảnh."""
        for i in range(n):
            x1 = mix(xs[0], xs[1], (i + g.uniform(.1, .9)) / n)
            self.stars.append((t + g.uniform(0, .45), self.px(.5 + (x1 - .5) * .62, .90), self.px(x1, g.uniform(*ys)), c, life * g.uniform(.85, 1.1), g.uniform(.7, 1.15)))

    def round(self, g, D):
        """Một lượt 5,6 giây: chớp đỏ, chùm tia vàng, hai quả chấm, loạt hồng, rồi đốm xanh."""
        r, p, y, b = self.red, self.pale, self.gold, self.blue
        rose = r * .95 + np.float32([12, 14, 34])
        self.lamp(D - .28, .46, .46, .44, r, 1.20, 1.4, .80)
        self.shell(D - .34, .335, .30, .135, p, r, 230, 1.15)
        self.shell(D + .02, .625, .33, .078, y * .75 + 40, y, 120, .75, .42)
        self.shell(D + .28, .30, .44, .128, p, r, 260, 1.55)
        self.shell(D + .36, .685, .30, .128, p, r, 260, 1.60)
        for x0, x1, y1, dt in ((.505, .325, .16, .08), (.408, .397, .10, .0), (.532, .478, .09, .10), (.548, .552, .07, .02), (.480, .590, .13, .0), (.492, .628, .27, .05),
                               (.545, .725, .42, .22), (.552, .745, .48, .28), (.500, .297, .33, .24), (.494, .290, .41, .30)):      # vài tia bắt chéo nhau ở gốc
            self.comet(g, D - .06 + dt * 1.2, x0, x1 + g.uniform(-.006, .006), y1)
        self.shell(D + 1.72, .447, .33, .048, np.float32([240, 170, 130]), r * .5 + 90, 110, .85, .6)
        self.lamp(D + 2.12, .42, .46, .46, rose, .95, .55, .5)
        self.shell(D + 2.10, .312, .46, .098, p * .8, rose, 200, 1.1, .16)
        self.shell(D + 2.16, .445, .29, .105, p, rose, 230, 1.3)
        self.shell(D + 2.22, .575, .61, .057, y * .75 + 40, y, 110, .8, .5)
        self.shell(D + 2.42, .285, .45, .150, p * .42 + rose * .58, rose, 420, 1.45, .03)
        self.shell(D + 2.50, .620, .56, .148, p * .42 + rose * .58, rose, 420, 1.50, .03)
        self.lamp(D + 3.45, .47, .60, .40, b, .92, 1.75, .7)
        self.rise(g, D + 3.4, 30, (.04, .84), (.18, .56), b * .6 + np.float32([80, 120, 102]), 2.3)
        for s in (-1, 1): self.lamp(D + 4.0, .5 + s * .13, .88, .07, r + 20, .7, .4, .5); self.shell(D + 3.95, .5 + s * .13, .88, .05, r * .5 + 120, r, 70, .9)

    def comet(self, g, t, x0, x1, y1):
        n = 2200
        a, b = np.float32(self.px(x0, .84)), np.float32(self.px(x1, y1))
        bend = np.float32([(b[0] - a[0]) * .10, -abs(b[0] - a[0]) * .22])
        s = np.sort(g.random(n).astype(np.float32)) * 1.75
        self.comets.append((t, a, b, bend, s, g.normal(size=(n, 2)).astype(np.float32), g.random(n).astype(np.float32), g.uniform(1.0, 1.9, n).astype(np.float32)))

    @staticmethod
    def along(c, s):
        """Chỗ đầu tia sau s giây: nhanh lúc đầu, chậm dần, hơi cong xuống."""
        q = ((1 - np.exp(-1.35 * np.asarray(s, np.float32))) / .92)[..., None]
        return c[1] + (c[2] - c[1]) * q + c[3] * (4 * q * (1 - q)) * .5

    # -------------------------------------------- khói
    def trails(self, g):
        """Vệt khói còn lại của loạt trước: hai sợi quấn nhau như dây thừng, toả hình quạt, đầu vệt cuộn thành búi."""
        w, h, z = self.w, self.h, self.z / 2
        m = np.zeros((h, w), np.float32)
        N = 260
        q = np.linspace(0, 1, N)
        def wob(k): return np.convolve(g.normal(size=N + k), np.hanning(k) / np.sqrt((np.hanning(k) ** 2).sum()), "same")[:N]   # noqa: E306
        for x1 in np.concatenate([np.linspace(-.03, .36, 12), np.linspace(.42, .62, 4), np.linspace(.67, 1.01, 11)]):
            x1 += g.uniform(-.014, .014)
            x0, y1 = .5 + (x1 - .5) * .52 + g.uniform(-.015, .015), .05 + .62 * abs(x1 - .5) ** 1.5 + g.uniform(0, .20)
            amp = .0012 + .0085 * q ** 1.4
            x = x0 + (x1 - x0) * q ** 1.25 + (wob(70) + .42 * wob(26)) * amp
            y = .93 + (y1 - .93) * q + wob(60) * amp * .7
            wide = (1.4 + 6.2 * q ** .9) * (.75 + .3 * np.abs(wob(16)))
            lum = np.clip(.62 + wob(30) * .24, .16, 1) * np.clip(q * 6, 0, 1) * g.uniform(.4, 1) * (1 - .25 * q)
            turn = np.cumsum(.16 + .05 * wob(20))
            one = np.zeros_like(m)
            for side in (0, math.pi):
                off, dep = np.sin(turn + side) * wide * .62 / self.sw, .62 + .38 * np.cos(turn + side)
                P = np.stack(self.px(x + off, y), 1) / 2
                for i in range(N - 1):
                    cv2.line(one, (int(P[i, 0] * 8), int(P[i, 1] * 8)), (int(P[i + 1, 0] * 8), int(P[i + 1, 1] * 8)), float(lum[i] * dep[i]), max(1, round(wide[i] * z)), cv2.LINE_AA, 3)
            np.maximum(m, one, out=m)
        rough = cv2.resize(g.random((round(h / 7 / z), round(w / 7 / z))).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
        m = cv2.GaussianBlur(m, (0, 0), 1.7 * z + .35) * (.5 + .8 * rough)
        return m * 1.0 + cv2.GaussianBlur(m, (0, 0), 6 * z) * .42 + cv2.GaussianBlur(m, (0, 0), 22 * z) * .30

    def scars(self):
        """Khói mảnh nằm lại trên đường các tia vàng đã bay."""
        m = np.zeros((self.h, self.w), np.float32)
        for c in self.comets[:10]:
            P = self.along(c, np.linspace(0, 1.9, 60)) / 2
            cv2.polylines(m, [np.round(P * 8).astype(np.int32)], False, .34, max(1, round(1.4 * self.z)), cv2.LINE_AA, 3)
        return cv2.GaussianBlur(m, (0, 0), .9 * self.z + .3)

    # -------------------------------------------- cảnh dưới đất: (RGB, độ đặc), cỡ khung thật
    def ground(self, path):
        """Ảnh chụp đêm: vùng trời tối liền với mép trên thành lỗ trống cho pháo hoa. PNG tách nền thì dùng luôn nền trong suốt."""
        W, H = self.W, self.H
        p = load(path)
        if W < H and p.shape[1] > p.shape[0]:                                                 # khung dọc, ảnh ngang: đặt sát đáy, trên là trời
            k = max(W, self.sw) / p.shape[1]
            p = cv2.resize(p, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
            x = (p.shape[1] - W) // 2
            p = p[max(0, p.shape[0] - H):, x:x + W]
            p = cv2.copyMakeBorder(p, H - p.shape[0], 0, 0, 0, cv2.BORDER_CONSTANT)
        else: p = cover(p, W, H, 1.0)
        c, a = p[..., :3].astype(np.float32), p[..., 3].astype(np.float32) / 255
        if (a < .05).mean() < .12 or (W < H and a[-H // 3:].min() > .95):
            lum = cv2.GaussianBlur(c.max(2), (0, 0), 1.2 * self.z + .3)
            dark = ((lum < 62) | (a < .05)).astype(np.uint8)
            _, lab = cv2.connectedComponents(cv2.erode(dark, np.ones((3, 3), np.uint8)))
            top = np.unique(lab[:max(2, H // 40)])
            sky = np.isin(lab, top[top > 0])
            if sky.mean() < .12: print(f"  cảnh báo: {Path(path).name} không có trời tối ở phía trên, pháo hoa sẽ đè mờ lên ảnh")
            a = 1 - cv2.GaussianBlur(cv2.dilate(sky.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 1.3 * self.z + .3)
            if sky.mean() < .12: a = np.clip(lum / 140, .25, 1)
        return c, a

    def skyline(self, g):
        """Phố xa bên kia sông: nhà thấp mờ trong quầng đèn, cửa sổ li ti, bóng đèn kéo dài trên mặt nước."""
        W, H, z = self.W, self.H, self.z
        S, hor = 2, .905
        w, h = W * S, H * S
        yh, u = round(h * hor), self.sw * .5625 * S
        im, al = np.zeros((h, w, 3), np.float32), np.zeros((h, w), np.float32)
        for layer in range(3):                                                                # xa trước, gần sau; càng xa càng chìm trong quầng sáng
            x = -g.uniform(0, .02) * u
            while x < w:
                b = int(g.uniform(.014, .046) * u)
                c = abs(x / w - .5) * 2
                t = int(u * g.uniform(.020, .062) * (1.25 - .45 * c) * (1.9 if g.random() < .09 else 1) * (1 - .14 * layer))
                x0, x1 = max(0, int(x)), min(w, int(x) + b)
                x += b * g.uniform(.9, 1.25)
                if x1 - x0 < 6: continue
                box = im[yh - t:yh, x0:x1]
                k = np.linspace(0, 1, t, dtype=np.float32)[:, None, None]
                box[:] = np.float32([24, 17, 30]) * (1.5 - .4 * layer) + k ** 1.6 * np.float32([92, 50, 26]) * (1.1 - .2 * layer)
                al[yh - t:yh, x0:x1] = 1
                cw, ch = max(3, round(2.5 * z * S)), max(4, round(3.1 * z * S))
                n, m = (x1 - x0) // cw - 1, t // ch - 1
                if n < 1 or m < 1: continue
                on = (g.random((m, n)) < g.uniform(.12, .55)) * g.uniform(.25, 1, (m, n)) ** 1.6
                col = np.float32([255, 196, 116]) if g.random() < .8 else np.float32([190, 222, 255])
                cell = np.zeros((ch, cw), np.float32); cell[1:max(2, ch // 2), 1:max(2, cw * 2 // 3)] = 1
                win = np.kron(on, cell)[..., None].astype(np.float32) * col
                box[ch // 2:ch // 2 + m * ch, 1:1 + n * cw] += win
                if g.random() < .16: im[yh - t:yh - t + round(1.4 * z * S), x0:x1] = np.float32([[255, 150, 60], [255, 70, 80], [120, 190, 255]][int(g.integers(3))])
        for _ in range(round(150 * W / self.sw)):                                             # đèn đường, bảng hiệu sát mặt nước
            x, r = int(g.uniform(0, w)), g.uniform(.7, 1.9) * z * S
            cv2.circle(im, (x, yh - int(g.uniform(1, 9) * z * S)), max(1, round(r)), [(255, 190, 96), (255, 214, 150), (255, 110, 70), (170, 215, 255)][int(g.choice(4, p=[.5, .3, .1, .1]))], -1, cv2.LINE_AA)
        im = cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA)
        al = cv2.resize(al, (W, H), interpolation=cv2.INTER_AREA)
        yh //= S
        im += cv2.GaussianBlur(im, (0, 0), 2.2 * z) * .5
        n = H - yh                                                                            # mặt nước: bóng lật ngược, nhoè dọc, gợn ngang
        up = cv2.resize(im[yh - round(n * .75):yh][::-1], (W, n), interpolation=cv2.INTER_LINEAR)
        up = cv2.blur(cv2.GaussianBlur(up, (0, 0), .8 * z + .3), (1, max(3, round(34 * z))))
        rip = cv2.resize(g.random((max(4, round(n / 3.2 / z)), max(8, round(W / 34 / z)))).astype(np.float32), (W, n), interpolation=cv2.INTER_CUBIC)
        k = np.linspace(1, .25, n, dtype=np.float32)[:, None, None]
        im[yh:] = up * (.45 + 1.5 * rip[..., None] ** 2) * k * 1.25 + np.float32([5, 7, 18])
        self.wet = np.zeros((H, W), np.float32)
        self.wet[yh:] = (.10 + .5 * rip ** 2) * k[..., 0]                                     # chỗ nước hắt màu pháo hoa
        al[yh:] = 1
        return im, cv2.GaussianBlur(al, (0, 0), .5 * z + .2)

    # -------------------------------------------- từng khung
    def light(self, t):
        """Ánh sáng hắt lên trời và khói, tính trên lưới thưa."""
        L = np.zeros((*self.gx.shape, 3), np.float32)
        for t0, x, y, r, c, power, hold, fall in self.lights:
            a = t - t0
            if not 0 < a < hold + fall * 4: continue
            k = power * seg(a, 0, .16) * math.exp(-max(0, a - hold) / fall * 1.5) * (.94 + .06 * math.sin(t * 31 + x))
            L += (np.exp(-(((self.gx - x) / r) ** 2 + ((self.gy - y) / (r * .82)) ** 2) * .9) * k)[..., None] * c
        for t0, x, y, r, hot, cold, v, q, life, petal in self.shells:
            a = t - t0
            if not 0 < a < life: continue
            k = .55 * seg(a, 0, .08) * (1 - seg(a, .1, life)) ** 1.4
            L += (np.exp(-((self.gx - x) ** 2 + (self.gy - y) ** 2) / (1.25 * r) ** 2) * k)[..., None] * cold
        return cv2.resize(L, (self.w, self.h), interpolation=cv2.INTER_LINEAR)

    def sparks(self, t):
        W, H, z = self.W, self.H, self.z
        fx, pen = np.zeros((H, W, 3), np.float32), np.zeros((H, W, 3), np.uint8)              # nét vẽ trên ảnh 8 bit thì mép mới mịn, hạt cộng sáng trên ảnh thực
        ink = lambda p, q, c, th: cv2.line(pen, (int(p[0] * 8), int(p[1] * 8)), (int(q[0] * 8), int(q[1] * 8)), tuple(float(min(255, v)) for v in c), max(1, round(th)), cv2.LINE_AA, 3)     # noqa: E731
        for t0, x, y, R, hot, cold, v, q, life, petal in self.shells:
            a = t - t0
            if not 0 < a < life: continue
            far, tail = 1 - math.exp(-4.2 * a), 1 - math.exp(-4.2 * max(0, a - (.035 + .30 * petal)))
            dim = (1 - seg(a, life * .55, life)) ** 1.1
            c0 = hot * (1 - .55 * seg(a, .35, life)) + cold * .55 * seg(a, .35, life)
            if petal > .3: dim *= .34 + .5 * seg(a, .05, .45)
            on = (.62 + .38 * np.sin(t * 38 + q * 40)) if a > .45 else np.ones_like(q)
            P = np.stack([x + v[:, 0] * R * far, y + v[:, 1] * R * far + R * .10 * a * a], 1)
            Q = np.stack([x + v[:, 0] * R * tail, y + v[:, 1] * R * tail + R * .10 * a * a], 1)
            for i in range(len(P)):
                if q[i] > 1.35 - .5 * seg(a, .5 * life, life): continue
                ink(Q[i], P[i], c0 * dim * on[i] * (.55 + .45 * q[i]), ((1.5 if len(P) > 300 else 2.0) + 1.5 * q[i]) * z)
            splat(fx, P, c0[None] * (dim * on * (.5 + .5 * q))[:, None], 1.5 * z)
        for c in self.comets:
            a = t - c[0]
            if not 0 < a < 3.6: continue
            t0, _, _, _, s, e, q, life = c
            fly = min(a, 1.9)
            up = 1 - seg(a, 1.45, 1.9)
            age = a - s
            ok = (age > 0) & (age < life)
            if ok.any():                                                                      # bụi vàng rơi khỏi đuôi, vừa tản vừa nhấp nháy
                g0, k = age[ok], 1 - age[ok] / life[ok]
                P = self.along(c, s[ok]) + e[ok] * ((3.0 + 5.4 * np.minimum(g0, 1.4)) * z)[:, None]
                P[:, 1] += 30 * z * g0 ** 2
                tw = .35 + .65 * (np.sin(t * 47 + q[ok] * 90) > -.15)
                col = self.gold[None] * (1.25 * k ** .7 * tw * (.55 + .7 * q[ok]))[:, None] + 90 * (k ** 5)[:, None]
                splat(fx, P, col, 1.75 * z)
            if up > 0:
                S = np.linspace(max(0, fly - .60), fly, 15)
                P = self.along(c, S)
                young = 1 - seg(a, .2, .9)                                                    # lúc mới phóng thì trắng, sau ngả vàng
                for i in range(14):
                    k = (i + 1) / 14
                    ink(P[i], P[i + 1], (self.gold * (1 - .6 * young) + 255 * .6 * young) * k ** 1.3 * up, (3.5 + 8.5 * k ** 1.1) * z)
                ink(P[-3], P[-1], np.float32([255, 236, 214]) * up, 7 * z)
        for t0, p, q, c, life, big in self.stars:
            a = t - t0
            if not 0 < a < life: continue
            r = lambda s: 1 - math.exp(-2.3 * max(0, s))                                       # noqa: E731
            A, B, C = (tuple(p[j] + (q[j] - p[j]) * r(s) for j in (0, 1)) for s in (a, a - .05, a - .6))
            dim = seg(a, 0, .1) * (1 - seg(a, life * .72, life))
            ink(C, A, c * .22 * dim, 1.3 * z)
            ink(B, A, c * .8 * dim, 9 * z * big)
            ink(tuple(.6 * a0 + .4 * b0 for a0, b0 in zip(A, B)), A, (c * .4 + 153) * dim, 4.5 * z * big)
        return cv2.add(fx, pen, dtype=cv2.CV_32F)

    def at(self, t):
        L = self.light(t)
        W, H, w, h, z = self.W, self.H, self.w, self.h, self.z
        fx = self.sparks(t)
        sm = cv2.resize(fx, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        halo = cv2.addWeighted(cv2.GaussianBlur(sm, (0, 0), 2.2 * z + .3), .50, cv2.GaussianBlur(sm, (0, 0), 9 * z), .55, 0)
        halo = cv2.multiply(cv2.resize(halo, (w, h), interpolation=cv2.INTER_LINEAR), (*(float(v * .45 + 140) / 255 for v in self.red), 0))
        drift = np.float32([[1, 0, 0], [0, 1 + .008 * t, -.008 * t * h * .93]])                # khói bốc lên thật chậm
        wisp = cv2.warpAffine(self.wisp, drift, (w, h))
        full = np.clip(L.max(2) / 215, 0, 1)
        amb = self.haze * (1 - .8 * full)[..., None]                                            # pháo rực thì khói ăn màu pháo, không còn xám
        img = cv2.multiply(L, self.cloud) * (.30 + .78 * full)[..., None] + self.base + halo + self.city_glow
        img += cv2.multiply(cv2.merge([wisp] * 3), cv2.addWeighted(L, .85, amb, 1, 0))
        t0 = self.comets[0][0]
        k = seg(t, t0 + 1.5, t0 + 2.4) * (1 - seg(t, t0 + 4.6, t0 + 6.4))
        if k > 0: img += cv2.multiply(self.scar, cv2.addWeighted(L, .8 * k, amb, 1.1 * k, 0))
        over = np.clip(img.max(2) - 255, 0, 400) * .14                                         # sáng quá thì ngả trắng dần, không bệt một màu
        img = cv2.resize(img + cv2.merge([over] * 3), (W, H), interpolation=cv2.INTER_LINEAR)
        y0 = self.y0
        low = cv2.resize(L[y0 // 2:], (W, H - y0), interpolation=cv2.INTER_LINEAR)
        img[y0:] = cv2.multiply(img[y0:], self.hole) + self.town + cv2.multiply(low, self.town, scale=.0018)
        if self.wet is not None: img[y0:] += cv2.multiply(low, self.wet[y0:, :, None] * np.ones((1, 1, 3), np.float32))
        fx[y0:] = cv2.multiply(fx[y0:], self.hole)                                             # pháo nằm sau công trình
        img = np.minimum(cv2.add(img, fx), 255)
        return np.dstack([img.astype(np.uint8), np.full((H, W), 255, np.uint8)])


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
    """kit: chính module countkit (script_mask, note)."""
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
        gala = Gala(W, H, T, a.seed, cols, a.photo, mt.dive)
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
