"""Dừng hình: đứng khung rồi giới thiệu nhân vật, chụp thành ảnh rơi, phân thân, tàn ảnh.

    python freezekit.py list
    python freezekit.py intro  clip.mp4 --stop "1.5 | Minh Anh | Đầu bếp" --stop "4 | Tuấn | Phụ bếp" --look tia --out gioi-thieu.mp4
    python freezekit.py snap   clip.mp4 --stop "1 | Hội An" --stop "2.5 | Đà Nẵng" --wall 2 --out anh-roi.mp4
    python freezekit.py clones clip.mp4 --stop 1 --stop 2 --stop 3 --capcut thu-muc --name "Tên"
    python freezekit.py trail  clip.mp4 --copies 5 --lag 0.1 --colors "#FF2D6F,#22D3EE" --out tan-anh.mp4

Giây trong --stop tính theo clip gốc (sau --start). Ghi p5 = phách thứ 5 của --music trên video thành phẩm.
intro, clones, trail tách người bằng rembg (python -m pip install rembg onnxruntime) hoặc --key "#00FF00" cho phông xanh.
"""
import argparse
import json
import math
import sys
import unicodedata
from collections import OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for _need in ("capcut-draft/scripts/layerkit.py", "subject-text-video/scripts/subjectkit.py"):
    if not (ROOT / _need).is_file():
        sys.exit(f"LỖI: cần skill {_need.split('/')[0]} cạnh skill này ({ROOT / _need})")
    sys.path.insert(0, str((ROOT / _need).parent))
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFont, ImageOps  # noqa: E402
import capkit  # noqa: E402
from layerkit import cv2  # noqa: E402  (báo cách cài nếu thiếu)
from layerkit import (FONT, IMG, Clip, Layer, blank, clamp, common, deliver, detect_beats, die, e_back, e_expo, e_io, e_out,  # noqa: E402
                      fade, from_pil, media_dur, mix, over, place, rgb, seg, show_from)
from subjectkit import Matte, behind_mask, has_audio, soft_shadow  # noqa: E402

OUT = 0.24  # số giây lớp thu về trước khi clip chạy tiếp


def nfc(s): return unicodedata.normalize("NFC", s.strip())
def light(c): return (0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]) > 150
def tone(c, k): return tuple(int(clamp(v * k if k <= 1 else v + (255 - v) * (k - 1), 0, 255)) for v in c)


class Still:
    """Một khung đứng yên, để Matte tách như ảnh."""
    photo = True
    def __init__(self, im): self.im = im
    def at(self, t): return self.im


class Ctx:
    def __init__(self, a, sh, whole, total):
        self.a, self.sh, self.whole, self.total = a, sh, whole, total
        self.W, self.H, self.fps, self.u = sh.W, sh.H, sh.fps, min(sh.W, sh.H)
        self.accent, self._b, self._p = rgb(a.accent), None, None

    def beat(self, k):
        """Giây (trên video thành phẩm) của phách thứ k."""
        if self._b is None:
            if not self.a.music: die("ghi giây theo phách (p5) thì cần --music")
            bpm, bs, *_ = detect_beats(self.a.music, self.a.music_in)
            self._b = (bs[0], 60 / bpm)
            print(f"  nhạc {bpm:.1f} BPM, phách đầu ở {bs[0]:.2f}s, mỗi phách {60 / bpm:.2f}s")
        return self._b[0] + (k - 1) * self._b[1]

    def stops(self, hold=0.0, tail=0.1):
        """[(giây trong clip, [chữ...])]. hold: mỗi lần dừng làm video dài thêm bấy nhiêu."""
        if not self.a.stop: die(f'{self.a.mode} cần --stop, ví dụ --stop "1.5 | Minh Anh | Đầu bếp"')
        r = []
        for i, s in enumerate(self.a.stop):
            f = [nfc(x) for x in s.split("|")]
            try: t = self.beat(int(f[0][1:])) - i * hold if f[0][:1].lower() == "p" else float(f[0].replace(",", "."))
            except ValueError: die(f'--stop "{s}": phần đầu phải là số giây như 1.5, hoặc p5')
            t = self.sh.snap(t)
            if not 0.1 <= t <= self.total - tail + 1e-6: die(f'--stop "{s}": rơi vào giây {t:.2f}, cần nằm trong 0.1 đến {self.total - tail:.1f} của clip')
            if r and t < r[-1][0] + 0.2: die(f'--stop "{s}": phải sau mốc trước ít nhất 0.2 giây (đang là {t:.2f} sau {r[-1][0]:.2f})')
            r.append((t, [x for x in f[1:] if x]))
        return r

    def keep(self, m, im):
        """Chỉ giữ người: bỏ mảng nhỏ rời, bỏ ngoài --box, bỏ vật đứng yên khi có --fixed. Trả mảng mới."""
        W, H, a = self.W, self.H, self.a
        m = m.copy()
        if a.box:
            x0, y0, x1, y1 = (round(v * k) for v, k in zip(a.box, (W, H, W, H)))
            m[:y0] = m[y1:] = 0
            m[:, :x0] = m[:, x1:] = 0
        w, h = max(8, round(W * 0.25)), max(8, round(H * 0.25))
        k = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA)
        if a.fixed:
            d = np.abs(cv2.resize(im[..., :3], (w, h), interpolation=cv2.INTER_AREA).astype(np.int16) - self.plate(w, h)).max(2)
            e = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (max(3, w // 22 | 1),) * 2)
            g = cv2.morphologyEx(((d > 14) & (k > 40)).astype(np.uint8), cv2.MORPH_CLOSE, e)
            k = np.where(cv2.dilate(g, np.ones((3, 3))) > 0, k, 0).astype(np.uint8)
        n, lab, st, _ = cv2.connectedComponentsWithStats((k > 90).astype(np.uint8))
        if n > 1:
            area = st[1:, cv2.CC_STAT_AREA]
            ok = np.isin(lab, 1 + np.nonzero(area >= area.max() * 0.3)[0]).astype(np.uint8)
        else: ok = np.zeros((h, w), np.uint8)
        ok = cv2.dilate(ok, np.ones((5, 5)))  # chừa mép mềm và tóc
        return cv2.multiply(m, cv2.resize(ok * 255, (W, H), interpolation=cv2.INTER_LINEAR), scale=1 / 255)

    def plate(self, w, h):
        """Cảnh trống: trung vị của nhiều khung, đúng khi máy cố định và người đi lại."""
        if self._p is None:
            f = [cv2.resize(self.whole.at(t)[..., :3], (w, h), interpolation=cv2.INTER_AREA) for t in np.linspace(0, self.total - 1 / self.fps, 31)]
            self._p = np.median(np.stack(f), 0).astype(np.int16)
        return self._p

    def cut(self, t):
        """(khung hình, mặt nạ người) tại giây t của clip."""
        im = self.whole.at(t).copy()
        b = argparse.Namespace(**{**vars(self.a), "start": round(self.a.start + t, 4)})
        m = self.keep(Matte(b, Still(im), self.W, self.H, 1 / self.fps).at(0), im)
        k = (m > 127).mean()
        if k < 0.01: die(f"giây {t:.2f}: không thấy người hay vật nổi bật. Chọn giây khác, thử --model u2net_human_seg hoặc nới --box")
        if k > 0.85: print(f"  cảnh báo: giây {t:.2f} gần như cả khung bị coi là người, xem lại bằng --sheet")
        return im, m


class Live:
    """Mặt nạ người chạy theo clip, nhớ vài chục khung gần nhất."""

    def __init__(self, c):
        self.c, self.mt, self.mem, self.fps = c, Matte(c.a, c.whole, c.W, c.H, c.total), OrderedDict(), c.fps
        if not c.a.key: print(f"  tách người từng khung, lần đầu mất chừng {c.total * c.fps * 0.5 / 60:.1f} phút")

    def at(self, t):
        i = max(0, round(t * self.fps))
        if i not in self.mem:
            self.mem[i] = self.c.keep(self.mt.at(i / self.fps), self.c.whole.at(i / self.fps))
            if len(self.mem) > 48: self.mem.popitem(last=False)
        return self.mem[i]


def cutout(im, m):
    out = cv2.multiply(im, cv2.merge([m, m, m, m]), scale=1 / 255)
    out[..., 3] = m
    return out


def halftone(W, H, step, val, ang=20):
    """Mặt nạ chấm tròn; val(x, y) -> 0..1 là cỡ chấm."""
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    u, v = (x * c + y * s) / step, (-x * s + y * c) / step
    d = np.hypot(u - np.round(u), v - np.round(v)) * step
    r = np.sqrt(np.clip(val, 0, 1)) * step * 0.72
    return np.clip(r - d + 0.5, 0, 1)


def paint(shape, k, color):
    """Lớp một màu theo mặt nạ k (0..1)."""
    a = np.empty((*shape, 4), np.uint8)
    for i, v in enumerate((*color, 255)): a[..., i] = (k * v + 0.5).astype(np.uint8)
    return a


# ------------------------------------------------------------------ nền thay cho cảnh lúc dừng
def clean_plate(im, m):
    """Cảnh đã bỏ người ra, đủ cho nền mờ."""
    s = 240 / max(im.shape[:2])
    a = cv2.resize(im[..., :3], None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    k = cv2.dilate((cv2.resize(m, (a.shape[1], a.shape[0])) > 40).astype(np.uint8), np.ones((9, 9)))
    return cv2.inpaint(a, k, 5, cv2.INPAINT_TELEA)


def look_sticker(c, im, m, cx, cy):
    W, H, col = c.W, c.H, c.accent
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None].repeat(W, 1)
    bg = blank(W, H, c.a.accent)
    bg = over(bg, paint((H, W), halftone(W, H, c.u * 0.034, (y - 0.42) * 1.0), tone(col, 0.78)))
    bg = over(bg, paint((H, W), halftone(W, H, c.u * 0.034, (0.3 - y) * 1.0), tone(col, 1.35)))
    return lambda t: bg


def look_tia(c, im, m, cx, cy):
    W, H, col = c.W, c.H, c.accent
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    ang, r = np.arctan2(y - cy, x - cx), np.hypot(x - cx, y - cy)
    n, soft = 16, np.maximum(r, 1) * math.pi / 16
    def ray(rot):
        p = np.mod((ang + rot) / (2 * math.pi) * n, 1)
        return np.clip((np.abs(p - 0.5) - 0.25) * 2 * soft + 0.5, 0, 1)
    base = blank(W, H, c.a.accent)
    dots = paint((H, W), halftone(W, H, c.u * 0.03, (r / math.hypot(W, H) - 0.3) * 1.6), tone(col, 0.72))
    mem = {}
    def fn(t):
        i = int(t * 12 + 1e-6)  # đổi 12 lần mỗi giây cho ra chất hoạt hình
        if i not in mem:
            mem.clear()
            mem[i] = over(over(base, paint((H, W), ray(i * 0.012), tone(col, 1.45))), dots)
        return mem[i]
    return fn


def look_toi(c, im, m, cx, cy):
    p = cv2.GaussianBlur(clean_plate(im, m), (0, 0), 5).astype(np.float32)
    g = p.mean(2, keepdims=True)
    p = cv2.resize((g + (p - g) * 0.45) * 0.34, (c.W, c.H), interpolation=cv2.INTER_CUBIC)
    y, x = np.mgrid[0:c.H, 0:c.W].astype(np.float32)
    glow = np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / (2 * (c.u * 0.42) ** 2))[..., None] * 0.38
    rng = np.random.default_rng(1).normal(0, 1.6, (c.H, c.W, 1)).astype(np.float32)  # chút hạt cho khỏi sọc màu
    p = p + np.array(c.accent, np.float32) * glow + rng
    bg = np.dstack([np.clip(p, 0, 255).astype(np.uint8), np.full((c.H, c.W), 255, np.uint8)])
    return lambda t: bg


def look_bao(c, im, m, cx, cy):
    W, H = c.W, c.H
    rng = np.random.default_rng(2)
    n = cv2.resize(rng.normal(0, 1, (H // 6, W // 6)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * 5 + rng.normal(0, 3, (H, W)).astype(np.float32)
    bg = np.dstack([np.clip(v + n, 0, 255) for v in (238, 231, 216)] + [np.full((H, W), 255)]).astype(np.uint8)
    g = cv2.resize(cv2.cvtColor(clean_plate(im, m), cv2.COLOR_RGB2GRAY), (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    lo, hi = np.percentile(g, 2), np.percentile(g, 98) + 1
    bg = over(bg, paint((H, W), halftone(W, H, c.u * 0.018, np.clip(1 - (g - lo) / (hi - lo), 0, 1) * 0.62, 45) * 0.62, (40, 38, 44)))
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)  # vệt màu nghiêng sau lưng người
    d = np.abs((x - cx) * math.cos(0.24) + (y - H / 2) * math.sin(0.24)) - W * 0.27 + np.interp(y, np.linspace(0, H, 90), np.cumsum(rng.normal(0, 1, 90)) * 0.4 + rng.normal(0, 1, 90) * 1.2).astype(np.float32) * c.u * 0.0045
    bg = over(bg, paint((H, W), np.clip(0.5 - d, 0, 1) * 0.94, c.accent))
    return lambda t: bg


LOOKS = {"sticker": (look_sticker, "nền màu phẳng có chấm, người viền trắng như nhãn dán"),
         "tia": (look_tia, "nền tia truyện tranh nhích xoay, viền trắng thêm nét đen"),
         "toi": (look_toi, "cảnh cũ mờ và tối đi, người giữ màu, viền mảnh màu nhấn"),
         "bao": (look_bao, "giấy báo chấm in, người đen trắng, vệt màu sau lưng")}


# ------------------------------------------------------------------ người thành nhãn dán
def sticker(c, im, m, look):
    """Trả ảnh người có viền, rộng hơn khung R px mỗi phía; chỗ người chạm mép khung thì viền không quành vào."""
    R = round(c.u * 0.05)
    m = (np.clip((m.astype(np.float32) - 95) / 100, 0, 1) * 255).astype(np.uint8)  # bỏ vệt mờ ngoài mép, viền mới sạch
    r = round(c.u * {"toi": 0.007}.get(look, 0.017) * c.a.outline)
    if look == "bao":
        g = cv2.cvtColor(im[..., :3], cv2.COLOR_RGB2GRAY)
        g = cv2.createCLAHE(2.0, (8, 8)).apply(g)
        im = np.dstack([g, g, g, im[..., 3]])
    P = cv2.copyMakeBorder(cutout(im, m), R, R, R, R, cv2.BORDER_REPLICATE)
    if r < 1: return soft_shadow(P, c.u * 0.012, 0.4), R
    def grow(k): return cv2.dilate(P[..., 3], cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * k + 1, 2 * k + 1)))
    def cutline(k, rough):
        """Đường kéo cắt: nới ra, lấp khe hẹp, nắn thành các đoạn gần thẳng."""
        b = cv2.morphologyEx((grow(k) > 127).astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * k + 1,) * 2))
        cs, _ = cv2.findContours(b, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        o = np.zeros((b.shape[0] * 2, b.shape[1] * 2), np.uint8)
        cv2.fillPoly(o, [cv2.approxPolyDP(q, rough, True) * 2 for q in cs if cv2.contourArea(q) > (c.u * 0.02) ** 2], 255)
        return np.maximum(cv2.GaussianBlur(cv2.resize(o, b.shape[::-1], interpolation=cv2.INTER_AREA), (0, 0), 0.7), grow(max(1, k // 2)))
    shape = P.shape[:2]
    if look == "toi":
        line = cv2.GaussianBlur(grow(r), (0, 0), 1.2)
        halo = cv2.GaussianBlur(line, (0, 0), c.u * 0.02).astype(np.float32) / 255 * 0.75
        out = over(over(paint(shape, halo, c.accent), paint(shape, line.astype(np.float32) / 255, c.accent)), P)
        return out, R
    out = paint(shape, cutline(r, c.u * 0.0035).astype(np.float32) / 255, (255, 255, 255))
    if look == "tia":
        ink = cv2.GaussianBlur(cv2.dilate(out[..., 3], cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * max(2, r // 2) + 1,) * 2)), (0, 0), 0.8)
        out = over(paint(shape, ink.astype(np.float32) / 255, (18, 16, 22)), out)
    out = over(out, P)
    sh = np.zeros_like(out)  # bóng lệch xuống phải
    k = round(c.u * 0.012)
    sh[k:, k:, 3] = cv2.convertScaleAbs(cv2.GaussianBlur(out[..., 3], (0, 0), c.u * 0.008)[:-k, :-k], alpha=0.42)
    return over(sh, out), R


def slab(W, H, x0, x1, y0, y1, color, p, skew=0.22, left=True):
    """Thẻ chữ hình bình hành, p 0..1 là phần đã quét ra."""
    if p < 0.03: return blank(W, H)
    k = (y1 - y0) * skew
    a, b = (x0, mix(x0, x1, p)) if left else (mix(x1, x0, p), x1)
    s, im = 2, Image.new("L", (W * 2, round(y1 - y0 + 4) * 2), 0)
    ImageDraw.Draw(im).polygon([((a + k) * s, 4), ((b + k) * s, 4), ((b - k) * s, (y1 - y0) * s + 4), ((a - k) * s, (y1 - y0) * s + 4)], fill=255)
    q = np.array(im.resize((W, im.height // 2), Image.LANCZOS))
    o = blank(W, H)
    y = round(y0) - 2
    lo, hi = max(0, y), min(H, y + q.shape[0])
    if hi > lo: o[lo:hi] = paint((hi - lo, W), q[lo - y:hi - y].astype(np.float32) / 255, color)
    return o


def flash(c, t, k=0.9):
    """Lớp chớp trắng 4 khung."""
    w, d = blank(c.W, c.H, "#FFFFFF"), 4 / c.fps
    return Layer("chop", t, d, lambda s: fade(w, k * (1 - s / d) ** 1.4))


def fit_px(c, text, want, maxw):
    px = want
    while px > 10 and ImageFont.truetype(c.a.font, round(px)).getlength(text) > maxw: px *= 0.96
    if px < want * 0.3: die(f'chữ "{text}" quá dài, rút gọn lại')
    return px


# Mỗi kiểu nhận Ctx, thêm cảnh và lớp vào c.sh.
def intro(c):
    """Giới thiệu nhân vật: đang chạy thì đứng hình, người bật thành nhãn dán, đổi nền, hiện tên và vai."""
    a, sh, W, H, u = c.a, c.sh, c.W, c.H, c.u
    hold = sh.snap(a.hold if a.hold else a.beats * (c.beat(2) - c.beat(1)) if a.beats else 1.8)
    if hold < 0.9: die("mỗi lần dừng cần ít nhất 0.9 giây để đọc tên (--hold hoặc --beats lớn hơn)")
    looks = [x.strip() for x in a.look.split(",")]
    for x in looks:
        if x not in LOOKS: die(f"intro --look nhận {', '.join(LOOKS)} (xoay vòng bằng dấu phẩy), không có '{x}'")
    colors = a.colors.split(",") if a.colors else [a.accent]
    src = out = 0.0
    for i, (t, words) in enumerate(c.stops(hold)):
        part(c, src, t)
        out += t - src
        src, d, look = t, hold, looks[i % len(looks)]
        a.accent = colors[i % len(colors)].strip()
        c.accent = rgb(a.accent)
        if len(words) > 2: die(f'--stop "{t:g} | {" | ".join(words)}": chỉ nhận tên và một dòng vai')
        im, m = c.cut(t)
        ys, xs = np.nonzero(m > 127)
        x0, x1, y0, y1 = xs.min(), xs.max(), np.percentile(ys, 0.5), ys.max()
        cx, cy, low = (x0 + x1) / 2, mix(y0, y1, 0.3), y1 > H * 0.97
        sh.scenes.append(Layer("dung-hinh", 0, d, lambda s, im=im: im, still=True))
        bg = LOOKS[look][0](c, im, m, cx, cy)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        dist = np.hypot(xx - cx, yy - cy)
        far = dist.max() + 2
        def nen(s, bg=bg, dist=dist, far=far):
            p = e_out(seg(s, 0, 0.26)) * (1 - e_io(seg(s, d - OUT, d - 1 / c.fps)))
            if p >= 0.999: return bg(s)
            k = np.clip((p * far - dist) / 2 + 0.5, 0, 1).astype(np.float32)
            return cv2.convertScaleAbs(bg(s).astype(np.float32) * k[..., None]) if p > 0 else blank(W, H)
        st, R = sticker(c, im, m, look)
        room = (y0 - H * 0.05) / max(1, (H if low else mix(y0, y1, 0.5)) - y0)  # phóng tới đâu thì đầu chạm mép trên
        z = max(1.0, min(a.zoom, 1 + max(0, room)))
        ax, ay = cx, (H if low else (y0 + y1) / 2)
        def nguoi(s, st=st, R=R, z=z, ax=ax, ay=ay):
            k = mix(1, z, e_back(seg(s, 0, 0.32))) + 0.025 * seg(s, 0.3, d)
            q = e_io(seg(s, d - OUT, d - 1 / c.fps))
            k = mix(k, 1, q)
            f = place(st, W, H, ax + (W / 2 - 0.5 - ax) * k, ay + (H / 2 - 0.5 - ay) * k, k)
            return fade(f, 1 - seg(s, d - 3 / c.fps, d))
        sh.overlays += [Layer(f"{i + 1}-nen", out, d, nen), Layer(f"{i + 1}-nguoi", out, d, nguoi)]
        if words:
            y = a.y * H if a.y else clamp(mix(y0, y1, 0.66), H * 0.42, H * 0.74)
            name = words[0]
            px = fit_px(c, name, u * 0.115 * a.big, W * 0.76)
            rows = [(name, px, (20, 18, 24), (255, 255, 255), 0.10)]
            if len(words) > 1:
                bar = c.accent if look == "toi" else (255, 255, 255)
                rows.append((words[1], fit_px(c, words[1], min(px * 0.7, u * 0.058 * a.big), W * 0.72), bar, (20, 18, 24) if light(bar) else (255, 255, 255), 0.20))
            unit = capkit.font_unit(a.font) * W
            top, boxes = y, []
            wide = max(ImageFont.truetype(a.font, round(q)).getlength(tx) + q * 1.1 for tx, q, *_ in rows) / 2 + u * 0.07
            axis = clamp(mix(W / 2, cx, 0.8), wide, W - wide) if wide < W / 2 else W / 2  # thẻ tên đi theo người
            for j, (tx, q, col, ink, dl) in enumerate(rows):
                w = ImageFont.truetype(a.font, round(q)).getlength(tx) + q * 1.1
                h = q * 1.5
                mid = axis + (0 if j == 0 else -u * 0.03)
                boxes.append((mid - w / 2, mid + w / 2, top, top + h, col, dl))
                s0, s1 = sh.snap(out + dl + 0.1), sh.snap(out + d - OUT)
                sh.texts.append({"text": tx, "start": s0, "duration": s1 - s0, "x": mid / W, "y": (boxes[-1][2] + boxes[-1][3]) / 2 / H, "size": round(q / unit, 1),
                                 "width": 0.98, "color": "#%02X%02X%02X" % ink, "stroke": None, "font": a.font})
                top += h
            if top > H: die("--y thấp quá, thẻ tên tràn khỏi khung")
            def the(s, boxes=boxes):
                o = blank(W, H)
                for x0_, x1_, ya, yb, col, dl in reversed(boxes):
                    q = 1 - e_out(seg(s, d - OUT, d - 0.04))
                    o = over(o, slab(W, H, x0_, x1_, ya, yb, col, e_expo(seg(s, dl, dl + 0.16)) * q))
                return o
            sh.overlays.append(Layer(f"{i + 1}-the-ten", out, d, the))
        sh.overlays.append(flash(c, out))
        out += d
    if c.total - src > 1.5 / c.fps: part(c, src, c.total)
    sh.notes.append("thêm tiếng máy ảnh hoặc impact đúng chỗ lớp chop; tên là chữ sửa được, đổi dài hơn thì chạy lại để thẻ vừa chữ")


def part(c, t0, t1):
    """Một đoạn clip gốc chạy bình thường."""
    c.sh.scenes.append(Layer("clip", 0, t1 - t0, lambda s: c.whole.at(t0 + s), src=c.a.clip, src_in=round(c.a.start + t0, 4)))


def grid_for(n, W, H, ar, m=0.05):
    """Số cột để thẻ to nhất. Trả (cột, hàng, bề rộng thẻ)."""
    best = (0, 1, 1)
    for k in range(1, n + 1):
        r = math.ceil(n / k)
        w = min(W * (1 - m) / k, H * 0.8 / r * ar) * 0.88
        best = max(best, (w, k, r))
    return best[1], best[2], best[0]


def snap(c):
    """Chụp ảnh: chớp sáng, khung vừa chụp thành ảnh viền trắng bay lên góc; cuối video ghép thành tường ảnh."""
    a, sh, W, H, u = c.a, c.sh, c.W, c.H, c.u
    part(c, 0, c.total)
    wall = sh.snap(a.wall)
    st = c.stops(tail=1.0 + wall)
    n = len(st)
    if n > 9: die("snap nhận tối đa 9 tấm")
    end = c.total - wall
    pw = min(0.8 * W, 0.62 * H / 1.42)  # bề rộng tấm lúc vừa chụp
    b, ih = pw * 0.055, pw * 0.89 * a.ratio
    ch = b + ih + pw * 0.2
    ar = pw / ch
    sw = min(0.27 * u * 1.15, 0.9 * W / n * 1.04)
    cols, rows, gw = grid_for(n, W, H, ar)
    if wall:
        k = blank(W, H, "#101014")
        sh.overlays.append(Layer("nen-toi", end, wall, lambda s: fade(k, 0.72 * e_out(seg(s, 0, 0.4)))))
    rng = np.random.default_rng(a.seed)
    for i, (t, words) in enumerate(st):
        im = Image.fromarray(c.whole.at(t)[..., :3])
        s = 2 if pw < 500 else 1
        card = Image.new("RGB", (round(pw * s), round(ch * s)), "#FBFAF6")
        card.paste(ImageOps.fit(im, (round((pw - 2 * b) * s), round(ih * s)), Image.LANCZOS, centering=(0.5, a.focus)), (round(b * s), round(b * s)))
        if words:
            tx = " ".join(words)
            f = ImageFont.truetype(a.font, round(fit_px(c, tx, pw * 0.085, pw * 0.86) * s))
            ImageDraw.Draw(card).text((pw * s / 2, (ch - pw * 0.1) * s), tx, "#26242B", f, "mm")
        pad = round(pw * s * 0.06)
        A = blank(card.width + 2 * pad, card.height + 2 * pad)
        A[pad:-pad, pad:-pad] = from_pil(card)
        A = soft_shadow(A, pad * 0.3, 0.45)
        base = 1 / s
        x1 = W * ((i + 0.5) / n if n > 1 else 0.2) if n > 2 else W * (0.2 + 0.3 * i)
        x1, y1, r1 = (x1 - W / 2) * 0.94 + W / 2, (H * 0.045 + sw / ar / 2 if a.strip == "tren" else H * 0.74 - sw / ar / 2) + rng.uniform(-1, 1) * u * 0.008, (-1) ** i * rng.uniform(3, 7)
        row, col = divmod(i, cols)
        inrow = cols if row < rows - 1 else n - cols * (rows - 1)
        gx, gy = W / 2 + (col - (inrow - 1) / 2) * gw * 1.1, H * 0.48 + (row - (rows - 1) / 2) * gw / ar * 1.1
        gr, dl = rng.uniform(-4, 4), i * 0.06
        def fn(s, A=A, t=t, x1=x1, y1=y1, r1=r1, gx=gx, gy=gy, gr=gr, dl=dl, base=base):
            p = e_io(seg(s, 0.4, 0.85))
            k = mix(mix(1.08, 1, e_out(seg(s, 0, 0.2))), sw / pw, p)
            x, y, r = mix(W / 2, x1, p), mix(H * 0.47, y1, p), mix(-2.5, r1, p)
            if wall:
                q = t + s - end
                e = seg(q, dl, dl + 0.5)
                g = e_back(e) if e > 0 else 0
                x, y, k, r = mix(x, gx, g), mix(y, gy, g), mix(k, gw / pw, g), mix(r, gr, g)
            return place(A, W, H, x, y, k * base, r)
        sh.overlays.append(Layer(f"anh-{i + 1}", t, c.total - t, fn))
    for t, _ in st: sh.overlays.append(flash(c, t))
    sh.notes.append("thêm tiếng máy ảnh đúng chỗ lớp chop")


def moving_camera(c, st, live):
    """Máy có đứng yên không: so nền giữa các mốc, bỏ phần có người."""
    def small(t):
        i = cv2.resize(cv2.cvtColor(c.whole.at(t)[..., :3], cv2.COLOR_RGB2GRAY), (160, 160), interpolation=cv2.INTER_AREA).astype(np.float32)
        return cv2.GaussianBlur(i, (0, 0), 1), cv2.dilate(cv2.resize(live.at(t), (160, 160)), np.ones((9, 9))) < 40
    a, ka = small(st[0][0])
    b, kb = small(min(c.total - 1 / c.fps, st[-1][0] + 0.5))
    k = ka & kb
    return k.sum() > 500 and float(np.abs(a - b)[k].mean()) > 9


def clones(c):
    """Phân thân: người đi tới đâu để lại một bản đứng yên ở đó; người thật luôn đi phía trước."""
    a, sh = c.a, c.sh
    if a.look not in ("that", "mo", "bong"): die("clones --look nhận: that (y như thật), mo (trong mờ), bong (bóng một màu)")
    part(c, 0, c.total)
    st, live = c.stops(tail=0.4), Live(c)
    if moving_camera(c, st, live): print("  cảnh báo: máy quay có vẻ di chuyển, các bản đứng yên sẽ lệch khỏi cảnh. Kiểu này cần máy đặt cố định")
    n, colors = len(st), (a.colors or a.accent).split(",")
    for i, (t, _) in enumerate(st):
        im, m = c.cut(t)
        cp = cutout(im, m)
        if a.look == "bong": cp = fade(paint(m.shape, m.astype(np.float32) / 255, rgb(colors[i % len(colors)].strip())), 0.82)
        if a.look == "mo": cp = fade(cp, 0.55)
        gone = sh.snap(c.total - a.gone + i * a.gone / n) if a.gone else c.total
        if gone - t < 0.3: die(f"--gone {a.gone:g} quá dài, bản ở giây {t:g} chưa kịp hiện đã tan")
        def fn(s, cp=cp, t=t, d=gone - t):
            return fade(behind_mask(cp, live.at(t + s)), 1 - seg(s, d - 0.14, d) if a.gone else 1)
        sh.overlays.append(Layer(f"phan-than-{i + 1}", t, gone - t, fn))
    sh.notes.append("đừng cắt hay đổi tốc độ clip: phần người thật che bản phân thân đã khớp từng khung")


def trail(c):
    """Tàn ảnh: các bản trễ nhịp bám theo sau người, nhạt dần, giữ màu thật hoặc nhuộm màu."""
    a, sh, W, H = c.a, c.sh, c.W, c.H
    part(c, 0, c.total)
    t0 = sh.snap(a.from_)
    d = sh.snap(min(a.span or 1e9, c.total - t0))
    if d < 0.6: die("tàn ảnh cần ít nhất 0.6 giây (--from, --span)")
    live, cols = Live(c), [rgb(x) for x in a.colors.split(",")] if a.colors else None
    def fn(s):
        t = t0 + s
        env = e_out(seg(s, 0, 0.35)) * (1 - e_io(seg(s, d - 0.35, d))) if a.span or t0 else e_out(seg(s, 0, 0.35))
        o = blank(W, H)
        for k in range(a.copies, 0, -1):
            q = t - k * a.lag * env
            if q < 0: continue
            m = live.at(q)
            if cols:
                p = (k - 1) / max(1, a.copies - 1) * (len(cols) - 1)
                j = min(int(p), max(0, len(cols) - 2))
                col = tuple(mix(x, y, p - j) for x, y in zip(cols[j], cols[min(j + 1, len(cols) - 1)]))
                g = cv2.cvtColor(c.whole.at(q)[..., :3], cv2.COLOR_RGB2GRAY).astype(np.float32) / 255 * 0.55 + 0.45  # giữ chút khối sáng tối
                e = cutout(np.dstack([np.clip(g * v, 0, 255) for v in col] + [np.full(g.shape, 255)]).astype(np.uint8), m)
            else: e = cutout(c.whole.at(q), m)
            o = over(o, fade(e, a.strength * (1 - (k - 1) / (a.copies + 0.5))))
        return behind_mask(o, live.at(t))
    sh.overlays.append(Layer("tan-anh", t0, d, fn))
    sh.notes.append("đừng cắt hay đổi tốc độ clip: lớp tàn ảnh đã khớp từng khung")


MODES = {"intro": intro, "snap": snap, "clones": clones, "trail": trail}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("mode", choices=[*MODES, "list"])
    p.add_argument("clip", nargs="?", help="clip gốc")
    common(p)
    p.add_argument("--stop", action="append", default=[], help='mốc dừng: "giây | tên | vai", ghi nhiều lần; giây có thể là p5')
    p.add_argument("--start", type=float, default=0, help="lấy clip từ giây thứ mấy")
    p.add_argument("--dur", type=float, help="lấy mấy giây của clip; bỏ trống là hết clip")
    p.add_argument("--focus", type=float, default=0.5, help="cắt khung: 0 giữ phần trên, 1 giữ phần dưới")
    p.add_argument("--accent", default="#FF4D2E", help="màu nhấn")
    p.add_argument("--colors", help="nhiều màu cách nhau bằng dấu phẩy: mỗi lần dừng một màu, hoặc dải màu tàn ảnh")
    p.add_argument("--font", default=FONT)
    p.add_argument("--look", help="intro: sticker, tia, toi, bao; clones: that, mo, bong")
    p.add_argument("--hold", type=float, help="intro: đứng hình mấy giây (1.8)")
    p.add_argument("--beats", type=int, help="intro: đứng hình mấy phách của --music")
    p.add_argument("--zoom", type=float, default=1.12, help="intro: người phóng lên bao nhiêu")
    p.add_argument("--outline", type=float, default=1, help="intro: độ dày viền, 0 là không viền")
    p.add_argument("--y", type=float, help="intro: mép trên thẻ tên theo chiều cao, 0-1")
    p.add_argument("--big", type=float, default=1, help="intro: cỡ chữ so với mặc định")
    p.add_argument("--wall", type=float, default=0, help="snap: mấy giây cuối ghép tường ảnh, 0 là không")
    p.add_argument("--strip", choices=("tren", "duoi"), default="tren", help="snap: ảnh xếp ở đâu")
    p.add_argument("--ratio", type=float, default=1.15, help="snap: cao chia rộng của ảnh trong thẻ")
    p.add_argument("--seed", type=int, default=3, help="snap: đổi độ nghiêng")
    p.add_argument("--gone", type=float, default=0.6, help="clones: mấy giây cuối các bản lần lượt tan, 0 là ở lại")
    p.add_argument("--copies", type=int, default=5, help="trail: số bản")
    p.add_argument("--lag", type=float, default=0.1, help="trail: mỗi bản trễ mấy giây")
    p.add_argument("--strength", type=float, default=0.75, help="trail: độ đậm bản gần nhất, 0-1")
    p.add_argument("--from", dest="from_", type=float, default=0, help="trail: bắt đầu từ giây")
    p.add_argument("--span", type=float, help="trail: kéo dài mấy giây")
    p.add_argument("--music", help="tệp nhạc")
    p.add_argument("--music-in", type=float, default=0, help="lấy nhạc từ giây thứ mấy")
    p.add_argument("--clip-vol", type=float, help="tiếng gốc của clip, 0-1 (mặc định 1; có nhạc thì 0)")
    p.add_argument("--model", default="u2net", help="mô hình rembg: u2net, u2net_human_seg, isnet-general-use, birefnet-portrait")
    p.add_argument("--box", help="chỉ tách người trong vùng x0,y0,x1,y1 (0-1), khi trong khung còn người hay vật khác")
    p.add_argument("--fixed", action="store_true", help="máy cố định và người luôn di chuyển: bỏ vật đứng yên bị nhận nhầm là người")
    p.add_argument("--key", help="màu phông để tách, ví dụ #00FF00 (không dùng rembg)")
    p.add_argument("--key-range", type=float, default=28, help="độ rộng màu phông, tăng nếu còn sót nền")
    a = p.parse_args()
    if a.mode == "list":
        for k, f in MODES.items(): print(f"{k:<8}{f.__doc__.splitlines()[0]}")
        print("\nNền của intro (--look):")
        for k, (_, s) in LOOKS.items(): print(f"  {k:<8}{s}")
        return
    if not a.clip or not Path(a.clip).is_file(): die(f"không thấy clip {a.clip or '(chưa ghi)'}")
    if Path(a.clip).suffix.lower() in IMG: die("cần clip đang chuyển động, không phải ảnh. Ảnh tĩnh: xem photo-memory-video, subject-text-video")
    if not Path(a.font).is_file(): die(f"không thấy font {a.font}")
    if a.music and not Path(a.music).is_file(): die(f"không thấy nhạc {a.music}")
    if a.beats and not a.music: die("--beats cần --music")
    for k, lo, hi in (("focus", 0, 1), ("zoom", 1, 1.6), ("outline", 0, 3), ("big", 0.4, 1.6), ("wall", 0, 10), ("ratio", 0.6, 1.5), ("gone", 0, 5),
                      ("copies", 1, 12), ("lag", 0.03, 0.6), ("strength", 0.05, 1), ("y", 0.05, 0.92), ("clip_vol", 0, 2), ("hold", 0.9, 10), ("beats", 1, 32), ("key_range", 1, 200)):
        v = getattr(a, k)
        if v is not None and not lo <= v <= hi: die(f"--{k.replace('_', '-')} từ {lo:g} đến {hi:g}")
    if a.wall and a.wall < 1: die("--wall cần ít nhất 1 giây để kịp nhìn")
    if a.capcut and a.focus != 0.5: die("--capcut dùng clip gốc cắt giữa khung nên chỉ nhận --focus 0.5. Cắt clip về đúng khung trước rồi chạy lại")
    if a.start < 0 or a.music_in < 0 or a.from_ < 0: die("--start, --music-in, --from không âm")
    for x in (a.accent, *(a.colors.split(",") if a.colors else ())): rgb(x)
    if a.box:
        try: a.box = [float(v) for v in a.box.split(",")]
        except ValueError: die("--box ghi x0,y0,x1,y1, ví dụ 0.1,0,0.6,1")
        if len(a.box) != 4 or not (0 <= a.box[0] < a.box[2] <= 1 and 0 <= a.box[1] < a.box[3] <= 1): die("--box ghi x0,y0,x1,y1 từ 0 đến 1, góc trên trái trước")
    a.look = a.look or {"clones": "that"}.get(a.mode, "sticker")
    sh = show_from(a, f"{a.mode} {Path(a.clip).stem}")
    left = media_dur(a.clip) - a.start
    if left <= 0.5: die(f"clip chỉ dài {left + a.start:.1f}s, --start vượt quá cuối clip")
    if a.dur and a.dur > left + 0.05: print(f"  cảnh báo: clip chỉ còn {left:.1f}s, dùng hết phần còn lại")
    total = math.floor(min(a.dur or left, left) * sh.fps + 1e-6) / sh.fps
    c = Ctx(a, sh, Clip(a.clip, sh.W, sh.H, sh.fps, a.start, total, a.focus), total)
    MODES[a.mode](c)
    vol = a.clip_vol if a.clip_vol is not None else (0 if a.music else 1)
    sound, voice, t = has_audio(a.clip) and vol > 0, [], 0.0
    for s in sh.scenes:
        if s.src and sound: voice.append({"src": a.clip, "start": t, "in": s.src_in, "duration": s.dur, "volume": vol})
        t += s.dur
    music = []
    if a.music:
        have = media_dur(a.music) - a.music_in
        if have < 1: die("--music-in vượt quá độ dài bài nhạc")
        if have < t: print(f"  cảnh báo: nhạc còn {have:.1f}s, video dài {t:.1f}s")
        d = min(t, have)
        music.append({"src": a.music, "start": 0, "in": a.music_in, "duration": d, "fade_out": min(0.8, d / 4)})
    sh.audio = voice + music
    cap, a.capcut = a.capcut, None
    if a.out or a.sheet: deliver(sh, a)
    if cap:  # CapCut: tiếng gốc nằm ngay trong từng đoạn clip
        sh.audio = music
        sh.capcut(cap)
        f = Path(cap) / "spec.json"
        spec = json.loads(f.read_text("utf-8"))
        for s, it in zip(sh.scenes, spec["scenes"]):
            if s.src and sound: it["volume"] = vol
        f.write_text(json.dumps(spec, ensure_ascii=False, indent=1), "utf-8")


if __name__ == "__main__":
    main()
