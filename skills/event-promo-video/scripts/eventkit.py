"""Video quảng bá giải đấu, sự kiện, đêm nhạc: khối màu neon đẩy ngang chữ nghiêng to, hoặc poster nhiều lớp có tia lửa.

    python eventkit.py list
    python eventkit.py blocks "GIẢI ĐẤU|KHAI MẠC|HÔM NAY" --photos a.mp4,b.jpg --size 1920x1080 --out khoi.mp4
    python eventkit.py blocks "CHUNG KẾT|20.04|ĐẾN NGAY" --photos a.jpg,b.jpg --end "GIẢI PHỐ NHỎ|20.04.2027|Nhà thi đấu quận" --out khoi.mp4
    python eventkit.py poster "ĐÊM HỘI" --cast "a.png:MINH ANH,b.png:QUỐC BÌNH,c.png,d.png" --date "CHỦ NHẬT • 18.07" --time "19:00-23:00" --host "Phố Nhỏ|tổ chức" --details "Vé vào cửa tự do|Sân vận động trung tâm|Mở cổng từ 18 giờ" --out poster.mp4
"""
import argparse
import math
import sys
import unicodedata
from pathlib import Path

KIT = Path(__file__).resolve().parents[2] / "capcut-draft" / "scripts"
if not (KIT / "layerkit.py").is_file():
    sys.exit(f"LỖI: cần skill capcut-draft cạnh skill này ({KIT / 'layerkit.py'})")
sys.path[:0] = [str(KIT), str(Path(__file__).resolve().parent)]
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
from layerkit import FONT, IMG, Clip, Layer, clamp, common, cv2, deliver, die, e_expo, e_io, e_out, media_dur, mix, rgb, seg, show_from  # noqa: E402

SLANT = "C:/Windows/Fonts/seguibli.ttf"      # Segoe UI Black nghiêng: đủ dấu tiếng Việt


def lin(t, ks): return float(np.interp(t, [k[0] for k in ks], [k[1] for k in ks]))


# ------------------------------------------------------------------ blocks
# mép trái của màn mới (1 = mép phải khung) theo giây, đo trên clip gốc
WIPE = [(0, 1), (.015, .90), (.055, .63), (.095, .41), (.135, .28), (.185, .13), (.225, .08), (.305, .02), (.36, 0)]
PUSH = [(0, 1), (.08, .965), (.135, .92), (.245, .855), (.305, .79), (.355, .73), (.415, .60), (.465, .43), (.525, .33), (.575, .20), (.635, .105), (.685, .07), (.745, .02), (.80, 0)]
WHIP = [(0, 1), (.06, .92), (.11, .56), (.17, .38), (.22, .20), (.30, .06), (.40, 0)]


class Word:
    """Một từ chữ nghiêng, vẽ một lần cỡ lớn rồi co về cỡ cần dùng. Toạ độ tính theo thân chữ hoa, dấu nằm ngoài."""

    def __init__(self, text, font, size=420):
        f = ImageFont.truetype(font, size)
        self.cap, self.pad = -f.getbbox("H", anchor="ls")[1], round(size * .5)
        track, x, xs = -size * .035, 0.0, []
        for c in text:
            xs.append(x)
            x += f.getlength(c) + track
        self.w = max(1.0, x - track)
        W, H = round(self.w) + 2 * self.pad, self.cap + 2 * self.pad
        self.fill, self.line = Image.new("L", (W, H)), Image.new("L", (W, H))
        base, sw = self.pad + self.cap, max(3, round(size * .011))
        for c, x in zip(text, xs):
            ImageDraw.Draw(self.fill).text((self.pad + x, base), c, 255, f, anchor="ls")
            one, core = Image.new("L", (W, H)), Image.new("L", (W, H))
            ImageDraw.Draw(one).text((self.pad + x, base), c, 255, f, anchor="ls", stroke_width=sw)
            ImageDraw.Draw(core).text((self.pad + x, base), c, 255, f, anchor="ls")
            self.line.paste(255, (0, 0), Image.fromarray(cv2.subtract(np.asarray(one), np.asarray(core))))      # viền từng chữ, chồng nhau thấy cả nét khuất
        self.fill, self.line = np.array(self.fill), np.array(self.line)

    def draw(self, W, H, cx, cy, width, outline=False):
        """Mặt nạ (H, W) 0-255: thân chữ rộng width, tâm (cx, cy)."""
        s = width / self.w
        src, k = (self.line if outline else self.fill), 1.0
        while s < .5 and min(src.shape) > 16:
            src = cv2.resize(src, (src.shape[1] // 2, src.shape[0] // 2), interpolation=cv2.INTER_AREA)
            s, k = s * 2, k * .5
        M = np.float32([[s, 0, cx - s * (self.pad + self.w / 2) * k], [0, s, cy - s * (self.pad + self.cap / 2) * k]])
        return cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LINEAR)


def paint(img, mask, color, k=1.0):
    """Tô màu lên ảnh RGB theo mặt nạ."""
    ys, xs = np.flatnonzero(mask.any(1)), np.flatnonzero(mask.any(0))
    if not len(ys): return
    y0, y1, x0, x1 = ys[0], ys[-1] + 1, xs[0], xs[-1] + 1
    m = mask[y0:y1, x0:x1].astype(np.float32)[..., None] * (k / 255)
    v = img[y0:y1, x0:x1]
    v[:] = (v * (1 - m) + np.array(color, np.float32) * m + .5).astype(np.uint8)


def box(img, x0, y0, x1, y1, color):
    """Khối chữ nhật, toạ độ 0-1 theo khung."""
    H, W = img.shape[:2]
    a, b, c, d = (int(clamp(v) * n + .5) for v, n in ((x0, W), (x1, W), (y0, H), (y1, H)))
    if b <= a or d <= c: return
    if color == "invert": img[c:d, a:b] = 255 - img[c:d, a:b]
    else: img[c:d, a:b] = color


def runner(img, t, t0, x0, x1, y, h, color, tip=None, grow=.24, hold=.05, shrink=.26):
    """Thanh chạy ngang: đầu phải lao đi trước, đuôi trái đuổi theo. tip: màu khúc đầu."""
    a, b = e_io(seg(t, t0 + grow + hold, t0 + grow + hold + shrink)), e_io(seg(t, t0, t0 + grow))
    if b <= 0 or a >= 1: return
    l, r = mix(x0, x1, a), mix(x0, x1, b)
    box(img, l, y, r, y + h, color)
    if tip is not None: box(img, max(l, r - .36 * (x1 - x0) * min(1, b * 1.2)), y, r, y + h, tip)


def blocks(a, sh):
    """Khối màu neon đẩy ngang, chữ nghiêng to nhảy cỡ theo nhịp, ô đảo màu và thanh nhỏ chạy ngang; mỗi từ một màn"""
    W, H = sh.W, sh.H
    land = W >= H
    words = [w.strip() for w in unicodedata.normalize("NFC", a.text).split("|") if w.strip()]
    if not words: die("blocks cần các từ cách nhau bằng dấu |")
    if len(words) > 12: die("blocks nhận nhiều nhất 12 từ")
    neon, hot = rgb(a.accent or "#14FF00"), rgb(a.accent2 or "#EA00FF")
    neon_lum = .3 * neon[0] + .59 * neon[1] + .11 * neon[2]
    dark = (0, 0, 0) if neon_lum > 90 else (255, 255, 255)                 # chữ trên nền neon
    flip = (255, 255, 255) if .3 * hot[0] + .59 * hot[1] + .11 * hot[2] < 165 else (0, 0, 0)   # chữ nằm trong ô chớp
    files = [f.strip() for f in (a.photos or "").split(",") if f.strip()]
    kinds = [("dark", "flat", "band")[i % 3] for i in range(len(words))]
    if not files:
        kinds = ["flat"] * len(words)
        print("  lưu ý: chưa có --photos nên mọi màn đều là nền màu phẳng")
    long_ = {"dark": .735, "flat": .78, "band": 1.90}               # từ lúc ló vào tới lúc màn sau ló vào
    starts, t = [], 0.0
    for k in kinds:
        starts.append(t)
        t += long_[k] + (a.pace - 1) * 1.2 + (.20 if k == "dark" and starts[1:] else 0)
    end = [s.strip() for s in unicodedata.normalize("NFC", a.end).split("|") if s.strip()]
    if end:
        kinds.append("end"); words.append(end[0]); starts.append(t)
        t += 3.2
    skin = []                                                             # (nền, chữ) của màn phẳng; hai màn phẳng liền nhau thì đảo màu
    for i, k in enumerate(kinds):
        same = i and kinds[i - 1] in ("flat", "end") and k in ("flat", "end") and skin[-1][0] == neon
        skin.append(((10, 10, 13), neon if neon_lum > 110 else (255, 255, 255)) if same else (neon, dark))
    total = sh.snap(max(t / a.speed, a.dur or 0))
    font = a.font or SLANT
    font = font if Path(font).is_file() else FONT
    expo = [1.0] * len(words)                                             # hạ sáng ảnh trời, tường trắng để chữ trắng nổi
    glyphs = [Word(w.upper(), font) for w in words]
    clips, n = [None] * len(words), 0
    for i, k in enumerate(kinds):
        if k in ("dark", "band"):
            f = files[n % len(files)]
            n += 1
            need = (long_[k] + (a.pace - 1) * 1.2 + .8) / a.speed
            if Path(f).suffix.lower() not in IMG and media_dur(f) - a.start < need: print(f"  cảnh báo: {Path(f).name} còn {media_dur(f) - a.start:.2f}s, màn cần {need:.2f}s: khung cuối sẽ đứng yên")
            big = 1.2 if Path(f).suffix.lower() in IMG else 1                # ảnh giữ dư điểm ảnh để lia không mờ
            clips[i] = Clip(f, round(W * big), round(H * big), sh.fps, a.start, need, a.focus)
            expo[i] = clamp(.27 * 255 / max(1.0, float(clips[i].at(0)[..., :3].mean())), .35, .95)

    def fit(g, frac, tall=.30):
        """Bề rộng chữ: frac bề ngang khung, nhưng thân chữ không cao quá tall chiều cao."""
        return min(frac * W, tall * H * g.w / g.cap)

    def shot(i, t):
        """Khung clip của màn i ở giây t; ảnh tĩnh thì lia, lắc tay, giật vào theo nhịp chữ cho giống cảnh quay."""
        c = clips[i]
        im = c.at(t / a.speed)[..., :3]
        if not c.photo: return im.copy()
        side = 1 if i % 2 else -1

        def pan(q): return side * (.050 - .085 * e_out(clamp(q / 1.5)) - .012 * q)
        z = 1.13 + .045 * clamp(t / 1.9)
        if kinds[i] == "dark": z += sum(.085 * math.exp(-(t - k) / .07) for k in (.045, .27, .48) if t >= k)
        else: z += .10 * (1 - e_out(clamp(t / .9)))
        dx = pan(t) + .0045 * math.sin(t * 11 + i) + .003 * math.sin(t * 23.7)
        dy = .006 * math.sin(t * 13.3 + 2 * i) + .004 * math.sin(t * 29 + 1)
        g = math.radians(side * (.9 - 1.3 * clamp(t / 1.9)) + .25 * math.sin(t * 9))
        k, (h, w) = z * W / im.shape[1], im.shape[:2]
        cs, sn = k * math.cos(g), k * math.sin(g)
        img = cv2.warpAffine(im, np.float32([[cs, -sn, W * (.5 + dx) - cs * w / 2 + sn * h / 2], [sn, cs, H * (.48 + dy) - sn * w / 2 - cs * h * .48]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
        smear = round(abs(pan(t + .5 / 24) - pan(t - .5 / 24 if t > .03 else t)) * W * .55)      # nhoè theo hướng lia
        return cv2.blur(img, (smear | 1, 1)) if smear > 2 else img
    yy = np.arange(H, dtype=np.float32) / H
    scan = np.clip(.62 + .5 * np.sin(yy * 9 + 1) * np.sin(yy * 31), .30, 1.0)[:, None]          # dải sáng tối ngang trên nền neon
    bar = .062 if land else .024                                          # bề dày thanh nhỏ
    F0, F1, F2 = (1.72, .86, .54) if land else (2.5, 1.35, .86)

    def scene_dark(i, t):
        g, src = glyphs[i], shot(i, t)
        if t < .045: return src
        step = 0 if t < .27 else 1 if t < .48 else 2
        lum = cv2.convertScaleAbs(cv2.cvtColor(src, cv2.COLOR_RGB2GRAY), alpha=expo[i])
        back = cv2.resize(lum[H // 6:H - H // 6, W // 6:W - W // 6], (W, H), interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255
        tone = np.clip(back * 1.5 + .06, 0, 1) * scan
        img = (tone[..., None] * np.array(neon, np.float32) * .62).astype(np.uint8)
        m = (.05, .10, .155)[step] + .012 * seg(t, 0, 1)
        x0, x1, y0, y1 = round(m * W), round((1 - m) * W), round(m * .95 * H), round((1 - m * .95) * H)
        img[y0:y1] = (img[y0:y1] * .26).astype(np.uint8)
        img[y0:y1, x0:x1] = cv2.addWeighted(cv2.convertScaleAbs(src[y0:y1, x0:x1], alpha=expo[i]), .30, cv2.cvtColor(lum[y0:y1, x0:x1], cv2.COLOR_GRAY2RGB), .70, 0)
        wide = (fit(g, F0, .75), fit(g, F1, .42), fit(g, F2))[step] * (1.03 - .05 * (seg(t, .045, .27) if step == 0 else seg(t, .27, .48) if step == 1 else seg(t, .48, 1.1)))
        big = max(fit(g, F0, .75), W * 1.35) if step == 0 else max(1.06 * W, fit(g, 1.06, .5))
        gap = big * g.cap / g.w * 1.32
        rows = [H / 2 + s * gap * ((.62 if step == 0 else .82) if land else 1) for s in ((-1, 1) if land else (-3, -2, -1, 1, 2, 3))]
        for cy in rows:
            if -gap < cy < H + gap: paint(img, g.draw(W, H, W / 2 - (t - .3) * W * .02, cy, big, True), neon, .95 if step == 0 else .50)
        paint(img, g.draw(W, H, W / 2, H / 2, wide), (255, 255, 255))
        if .07 <= t < .19: box(img, .56, .64, .99, .83, "invert")
        if .20 <= t < .47: box(img, 0, .10, .44 - .02 * seg(t, .27, .47), .29, "invert")
        runner(img, t, .25, .38, .82, .11, bar, (255, 255, 255), grow=.24, hold=.0, shrink=.36)
        runner(img, t, .24, .035, .49, .85, bar, neon, (255, 255, 255), grow=.34, hold=.0, shrink=.24)
        for k in (.44, .72): runner(img, t, k, .575, 1.02, .64, .19 if land else .075, (255, 255, 255), grow=.19, hold=.0, shrink=.13)
        return img

    def scene_flat(i, t):
        g, (paper, ink) = glyphs[i], skin[i]
        img = np.empty((H, W, 3), np.uint8)
        img[:] = paper
        wide = fit(g, .66 if land else .86)
        cx = W * lin(t, [(0, -.05), (.095, .225), (.135, .315), (.185, .40), (.225, .435), (.305, .47), (.42, .495), (.80, .47)])  # chữ trườn ngược chiều mảng màu
        m = g.draw(W, H, cx, H / 2, wide)
        paint(img, m, ink)
        half = wide / W / 2
        ch = wide * g.cap / g.w / H / 2                                   # nửa thân chữ
        for lo, hi, x0, y0, x1, y1 in ((.29, .365, .49, -1.45, 1, .95), (.365, .50, 0, .75, .43, 1.35), (.50, .58, .5 - half * .6, -1.1, .5 + half * 1.05, -.42)):
            if not lo <= t < hi: continue
            y0, y1 = .5 + y0 * ch, .5 + y1 * ch
            box(img, x0, y0, x1, y1, hot)
            a_, b_, c_, d_ = (int(clamp(v) * n + .5) for v, n in ((x0, W), (x1, W), (y0, H), (y1, H)))
            cut = np.zeros_like(m)
            cut[c_:d_, a_:b_] = m[c_:d_, a_:b_]
            paint(img, cut, flip)                              # chữ trong ô hồng đổi sang trắng
        white, tall = (255, 255, 255), .19 if land else .075
        if t > .63:
            r = e_out(seg(t, .63, .72))
            y = .5 + ch * 1.55
            box(img, .575, y, .575 + .43 * r, y + tall, hot)
            runner(img, t, .64, .58, 1.03, y - tall * .35, tall * .72, white, ink if ink != (255, 255, 255) else hot, grow=.16, hold=.08, shrink=.22)
        runner(img, t, .02, .37, .82, .11, bar, ink, grow=.14, hold=.04, shrink=.5)
        runner(img, t, .15, -.05, .40, .055 if land else .07, bar, white, grow=.2, hold=.0, shrink=.4)
        runner(img, t, .20, .03, .50, .85, bar, ink, white, grow=.32, hold=.02, shrink=.40)
        runner(img, t, .47, .58, 1.02, .5 + ch * 1.15, tall, white, grow=.14, hold=.0, shrink=.12)
        if t > .78: runner(img, t, .78, .37, .84, .11, bar, ink, grow=.13, hold=.0, shrink=.5)
        if t > .86: runner(img, t, .86, -.05, .38, .055 if land else .07, bar, white, grow=.2, hold=.0, shrink=.4)
        return img

    def scene_band(i, t):
        g, img = glyphs[i], shot(i, t)
        h = .35 if land else .20
        y0, y1 = round((.5 - h / 2) * H), round((.5 + h / 2) * H)
        x = lin(t, [(.54, 1), (.575, .85), (.635, .71), (.685, .56), (.745, .36), (.795, .26), (.855, .11), (.905, .01), (.95, 0)])
        if x < 1:
            v = img[y0:y1, round(x * W):]
            lum = np.clip(v.astype(np.float32).max(2, keepdims=True) / 255 * 1.12, 0, 1)
            v[:] = (lum * np.array(neon, np.float32) * .84).astype(np.uint8)       # dải neon nhân vào ảnh: người trong ảnh vẫn hiện sẫm
        big = max(1.62 * W, fit(g, 1.62, .46)) if land else 2.4 * W
        big = min(big, .46 * H * g.w / g.cap) if land else big
        ox = .5 + lin(t, [(.54, 1.25), (.635, .97), (.745, .76), (.855, .50), (.965, .27), (1.075, .12), (1.24, .04), (1.5, 0), (3, -.04)]) * big / W / 1.62
        if ox < 1.5: paint(img, g.draw(W, H, ox * W, H / 2, big, True), (255, 255, 255), .75)
        wide = min(fit(g, .64 if land else .84), h * .66 * H * g.w / g.cap)
        cx = .5 + lin(t, [(.70, .95), (.745, .78), (.795, .71), (.855, .58), (.905, .44), (.965, .37), (1.015, .25), (1.075, .13), (1.125, .09), (1.185, .03), (1.24, .0), (1.6, -.012)])
        if cx < 1.4: paint(img, g.draw(W, H, cx * W, H / 2, wide), (255, 255, 255))
        runner(img, t, .38, .10, .49, .85, bar, (0, 0, 0), (255, 255, 255), grow=.12, hold=.02, shrink=.46)
        return img
    small = None
    if len(end) > 1:                                                      # màn cuối: các dòng thông tin
        im = Image.new("L", (W, H))
        d, size = ImageDraw.Draw(im), round((.074 if land else .044) * H)
        y = .5 * H + fit(glyphs[-1], .72 if land else .88) * glyphs[-1].cap / glyphs[-1].w * .5 + size * 1.5
        small = []
        for s in end[1:4]:
            f, sz = ImageFont.truetype(font, size), size
            while f.getlength(s) > .86 * W and sz > 12:
                sz = int(sz * .95)
                f = ImageFont.truetype(font, sz)
            im = Image.new("L", (W, H))
            ImageDraw.Draw(im).text((W / 2, y), s, 255, f, anchor="mm")
            small.append(np.array(im))
            y += size * 1.45
            size = round(size * .80)

    def scene_end(i, t):
        g, (paper, ink) = glyphs[i], skin[i]
        img = np.empty((H, W, 3), np.uint8)
        img[:] = paper
        z = 1.35 - .35 * e_expo(seg(t, .1, .6)) - .02 * seg(t, .6, 3)
        lift = (.09 if land else .05) * H if small else 0
        paint(img, g.draw(W, H, W / 2, H / 2 - lift, fit(g, .72 if land else .88) * z), ink)
        for k, m in enumerate(small or []):
            r = e_out(seg(t, .55 + .16 * k, .85 + .16 * k))
            if r <= 0: continue
            cut = m.copy()
            cut[:, int(r * W):] = 0
            paint(img, np.roll(cut, -round(lift), 0), ink)
            if r < 1:
                ys = np.flatnonzero(m.any(1)) - round(lift)
                box(img, r - .03, ys[0] / H, r, ys[-1] / H, hot)
        runner(img, t, .25, .40, .84, .08, bar, ink, grow=.25, hold=.1, shrink=.4)
        runner(img, t, .35, .04, .50, .90, bar, (255, 255, 255), hot, grow=.3, hold=.1, shrink=.4)
        runner(img, t, 1.5, .55, 1.0, .08, bar, hot, grow=.3, hold=.1, shrink=.5)
        return img

    def scene(i, t):
        """t tính từ lúc màn bắt đầu ló vào"""
        k = kinds[i]
        if k == "dark": return scene_dark(i, max(0.0, t - (.20 if i else 0)))
        return {"flat": scene_flat, "band": scene_band, "end": scene_end}[k](i, t)

    def frame(t):
        t = min(t * a.speed, total * a.speed - 1e-4)
        i = max(j for j, s in enumerate(starts) if s <= t + 1e-9)
        img = scene(i, t - starts[i])
        if not i: return np.dstack([img, np.full((H, W), 255, np.uint8)])
        wipe = kinds[i] in ("flat", "end")
        x = round(lin(t - starts[i], WIPE if wipe else PUSH if kinds[i - 1] == "flat" else WHIP) * W)     # mép màn mới
        if x > 0:
            prev = scene(i - 1, t - starts[i - 1])
            if wipe: prev[:, x:] = img[:, x:]                             # nền neon trùm lên màn cũ đứng yên
            else: prev = np.concatenate([prev[:, W - x:], img[:, :W - x]], 1)      # ảnh mới đẩy cả màn cũ sang trái
            img = prev
        return np.dstack([img, np.full((H, W), 255, np.uint8)])
    for i, s in enumerate(starts):
        e = starts[i + 1] if i + 1 < len(starts) else total * a.speed
        s0, s1 = sh.snap(s / a.speed), sh.snap(e / a.speed)
        sh.scenes.append(Layer(f"man{i + 1}", s0, s1 - s0, lambda t, s0=s0: frame(s0 + t)))


MODES = {"blocks": blocks}


def main():
    from eventposter import poster
    MODES["poster"] = poster
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("mode", choices=[*MODES, "list"])
    p.add_argument("text", nargs="?", default="", help="blocks: các từ cách nhau bằng |; poster: tên sự kiện")
    common(p)
    p.add_argument("--photos", help="blocks: ảnh hoặc clip, cách nhau bằng dấu phẩy; dùng cho màn 1, 3, 4, 6...")
    p.add_argument("--end", default="", help='blocks: màn cuối "TÊN|ngày|địa điểm"')
    p.add_argument("--pace", type=float, default=1.0, help="blocks: 1 = nhịp clip gốc; 1.3 = mỗi màn đứng lâu hơn")
    p.add_argument("--start", type=float, default=0, help="blocks: lấy clip từ giây thứ mấy")
    p.add_argument("--focus", type=float, default=.4, help="ảnh giữ phần nào khi cắt: 0 trên, 1 dưới")
    p.add_argument("--cast", default="", help='poster: 1-6 ảnh người đã tách nền, "a.png:TÊN,b.png:TÊN"')
    p.add_argument("--date", default="", help="poster: dòng ngày ở đầu khung")
    p.add_argument("--time", default="", help="poster: chữ góc trái trên")
    p.add_argument("--host", default="", help="poster: chữ góc phải trên, xuống dòng bằng |")
    p.add_argument("--details", default="", help="poster: 1-3 dòng thông tin dưới tên, cách nhau bằng |")
    p.add_argument("--wall", help="poster: ảnh nền thay cho tường tối")
    p.add_argument("--accent", help="blocks: màu neon #14FF00; poster: màu chữ vàng #E8B830")
    p.add_argument("--accent2", help="blocks: màu ô chớp #EA00FF; poster: màu lửa #FF9A1E")
    p.add_argument("--font", help="font chữ tên")
    p.add_argument("--seed", type=int, default=4)
    p.add_argument("--dur", type=float, help="kéo dài màn cuối tới giây này")
    p.add_argument("--speed", type=float, default=1.0)
    a = p.parse_args()
    if a.mode == "list":
        for k, f in MODES.items(): print(f"{k:<8}{f.__doc__.splitlines()[0]}")
        return
    if not a.text.strip(): die("chưa có chữ")
    if a.speed <= 0 or not .5 <= a.pace <= 4: die("--speed phải lớn hơn 0, --pace từ 0.5 đến 4")
    if a.font and not Path(a.font).is_file(): die(f"không thấy font {a.font}")
    sh = show_from(a, f"su kien {a.mode}")
    MODES[a.mode](a, sh)
    deliver(sh, a)


if __name__ == "__main__":
    main()
