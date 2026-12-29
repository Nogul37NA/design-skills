"""Video giới thiệu thời trang, bộ ảnh, KOL kiểu poster đỏ đen, 9,8 giây tám cảnh, từ 1-8 ảnh người.

    python lookkit.py --photos a.jpg,b.jpg,c.jpg --title "THỜI TRANG" --script "Chủ nhật" --words "NÓI|ĐỎ|LÊN" --sheet xem.jpg --draft
    python lookkit.py --photos ... --names "MAI ANH|HÀ LINH" --big "BỘ SƯU TẬP|MÙA HÈ" --energy "NĂNG LƯỢNG" --boom "BÙNG CHÁY" --music nhac.mp3 --out look.mp4
    python lookkit.py --photos ... --scenes poster,lineup,boom,double --capcut du-an/ --name "Bo anh moi"

Khung dọc xếp ba dải giống nhau như clip gốc; khung ngang (--size 1920x1080) ra một khung kín. Mốc: references/canh.md
"""
import argparse
import math
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KIT = ROOT / "capcut-draft" / "scripts"
if not (KIT / "layerkit.py").is_file():
    sys.exit(f"LỖI: cần skill capcut-draft cạnh skill này ({KIT / 'layerkit.py'})")
sys.path.insert(0, str(KIT))
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
from layerkit import cv2  # noqa: E402  (báo cách cài nếu thiếu)
from layerkit import (FONT, Clip, Layer, blank, clamp, common, cover, deliver, die, e_in, e_io, e_out, fade, from_pil, load, mix, over,  # noqa: E402
                      place, rgb, seg, show_from)

WF = "C:/Windows/Fonts/"
NARROW, WIDE, SERIF, SLANT, HAND = WF + "bahnschrift.ttf", WF + "seguibl.ttf", WF + "constanb.ttf", WF + "segoeuiz.ttf", WF + "segoescb.ttf"
CUT = {"poster": (0.0, 1.0), "lineup": (1.0, 2.02), "duo": (2.02, 3.2), "energy": (3.2, 4.33), "crawl": (4.33, 5.25), "boom": (5.25, 6.13),
       "night": (6.13, 7.25), "board": (7.25, 8.2), "double": (8.2, 9.8)}


def face(path, size):
    f = ImageFont.truetype(path, max(6, round(size)))
    if Path(path).name.lower() == "bahnschrift.ttf": f.set_variation_by_name("Bold Condensed")
    return f


def shade(c, k): return "#%02X%02X%02X" % tuple(min(255, round(v * k)) for v in rgb(c))


def light(c):
    """Độ sáng tương đối (WCAG)."""
    v = [x / 255 for x in rgb(c)]
    v = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
    return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]


def missing(path, text):
    f = face(path, 60)
    nd = bytes(f.getmask("\uffff"))
    return sorted({c for c in text if not c.isspace() and bytes(f.getmask(c)) == nd})


def split(s): return [x.strip() for x in unicodedata.normalize("NFC", s).split("|") if x.strip()]


# ------------------------------------------------------------------ ảnh
def paste(out, im, x, y, k=1.0):
    H, W = out.shape[:2]
    x, y = round(x), round(y)
    h, w = im.shape[:2]
    a, b, c, d = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if a < c and b < d and k > 0: out[b:d, a:c] = over(out[b:d, a:c], fade(im[b - y:d - y, a - x:c - x], k))
    return out


def resize(im, w, h):
    w, h = max(1, round(w)), max(1, round(h))
    return cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA if h < im.shape[0] else cv2.INTER_CUBIC)


def gray(im, gain=1.15, lift=-18):
    """Đen trắng tương phản cao, giữ alpha."""
    g = im[..., :3] @ np.array([0.3, 0.59, 0.11], np.float32)
    al = im[..., 3].astype(np.float32)
    g = np.clip(g * gain + lift * al / 255, 0, al)
    return np.dstack([g, g, g, al]).astype(np.uint8)


def duo(im, dark, light):
    """Hai màu theo độ sáng."""
    al = im[..., 3:4].astype(np.float32) / 255
    g = (im[..., :3] @ np.array([0.3, 0.59, 0.11], np.float32) / 255)[..., None]
    g = np.clip(g / np.maximum(al, 0.01) * 1.15 - 0.05, 0, 1)
    c = (np.array(rgb(dark)) * (1 - g) + np.array(rgb(light)) * g) * al
    return np.dstack([c, al * 255]).astype(np.uint8)


def flat(im, color, k=1.0):
    """Phủ một màu lên vật, k = 1 là bóng một màu."""
    al = im[..., 3:4].astype(np.float32) / 255
    c = im[..., :3] * (1 - k) + np.array(rgb(color)) * al * k
    return np.dstack([c, im[..., 3]]).astype(np.uint8)


def mul(out, box, color):
    """Dải màu nhân lên ảnh: chỗ trắng thành màu, chỗ đen giữ đen."""
    x0, y0, x1, y1 = (round(v) for v in box)
    p = out[y0:y1, x0:x1, :3]
    p[:] = (p.astype(np.float32) * np.array(rgb(color)) / 255).astype(np.uint8)
    return out


def noise(w, h, cell, rng):
    """Nhiễu mượt ghép liền mép (cuộn mãi không lộ đường nối)."""
    n, m = max(3, round(h / cell)), max(3, round(w / cell))
    g = np.pad(rng.random((n, m)).astype(np.float32), 2, "wrap")
    kx, ky = w / m, h / n
    b = cv2.resize(g, (round((m + 4) * kx), round((n + 4) * ky)), interpolation=cv2.INTER_CUBIC)
    x, y = round(2 * kx), round(2 * ky)
    return np.clip(b[y:y + h, x:x + w], 0, 1)


def ramp(v, stops):
    xs = [s[0] for s in stops]
    cols = np.array([rgb(s[1]) for s in stops], np.float32)
    return np.dstack([np.interp(v, xs, cols[:, c]) for c in range(3)] + [np.full(v.shape, 255.0)]).astype(np.uint8)


class Text:
    """Dòng chữ đã vẽ, cắt sát. outline: chỉ có nét viền."""

    def __new__(cls, text, font, size, color, track=0.0, outline=0, bold=0.0):
        f = face(font, size)
        S = round(size * 0.3)
        adv = [f.getlength(c) + track * size for c in text]
        asc, desc = f.getmetrics()
        im = Image.new("RGBA", (round(sum(adv)) + 2 * S, asc + desc + 2 * S), (0, 0, 0, 0))
        d, x = ImageDraw.Draw(im), S
        lw = max(1, round(outline)) if outline else round(size * bold)
        for c, a in zip(text, adv):
            d.text((x, S + asc), c, font=f, fill=color, anchor="ls", stroke_width=lw, stroke_fill=color)
            if outline: d.text((x, S + asc), c, font=f, fill=(0, 0, 0, 0), anchor="ls")
            x += a
        a = np.array(im)
        ys, xs = np.where(a[..., 3] > 0)
        if not len(ys): return np.zeros((4, 4, 4), np.uint8)
        return from_pil(im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)))


def size_for(font, text, width, track=0.0):
    return width / max(0.01, face(font, 200).getlength(text) / 200 + track * len(text))


def wavy(im, h, seed):
    """Kéo chữ cao và uốn lượn kiểu poster thập niên 70."""
    im = resize(im, im.shape[1], h)
    m = round(h * 0.13)
    im = cv2.copyMakeBorder(im, m, m, m, m, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
    H, W = im.shape[:2]
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    u, v = x / h, (y - m) / h
    top = 0.10 * np.sin(u * 5.2 + seed) * (1 - v)
    bot = 0.08 * np.sin(u * 7 + seed * 2) * v
    return cv2.remap(im, x + h * 0.028 * np.sin(v * 7 + u * 3), y + h * (top + bot), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)


def scratches(W, H, seed, n=2):
    """Vết ni lông nhăn: chùm tia trắng và vài mảnh tam giác."""
    rng, u, S = np.random.default_rng(seed), H / 1080, 2
    im = Image.new("L", (W * S, H * S), 0)
    d = ImageDraw.Draw(im)
    for _ in range(n):
        cx, cy, a0 = rng.uniform(0.1, 0.9) * W, rng.uniform(0.15, 0.85) * H, rng.uniform(0.2, 0.9)
        for _ in range(26):
            a, l = a0 + rng.normal(0, 0.22), rng.uniform(40, 330) * u
            x, y = cx + rng.normal(0, 120) * u, cy + rng.normal(0, 85) * u
            b = a + rng.normal(0, 0.25)
            pts = [(x, y), (x + l * 0.5 * math.cos(a), y + l * 0.5 * math.sin(a)), (x + l * math.cos(b), y + l * math.sin(b))]
            d.line([(p * S, q * S) for p, q in pts], fill=int(rng.uniform(80, 235)), width=max(1, round(rng.uniform(1.2, 6) * u * S)), joint="curve")
        for _ in range(4):
            x, y, r = cx + rng.normal(0, 160) * u, cy + rng.normal(0, 120) * u, rng.uniform(18, 70) * u
            d.polygon([((x + r * math.cos(t)) * S, (y + r * math.sin(t)) * S) for t in np.sort(rng.uniform(0, 6.28, 3))], fill=int(rng.uniform(90, 215)))
    g = np.asarray(im.resize((W, H), Image.LANCZOS), np.float32)
    g = np.clip(g + cv2.GaussianBlur(g, (0, 0), 7 * u + 0.5) * 0.5, 0, 255)
    return (g[..., None] * np.array([1, 0.9, 0.86, 1])).clip(0, 255).astype(np.uint8)


# ------------------------------------------------------------------ dựng
class Look:
    def __init__(self, a, w, h, fps):
        self.a, self.W, self.H, self.fps, self.c = a, w, h, fps, {}
        self.files = split(a.photos.replace(",", "|"))
        self.full = [load(p) for p in self.files]
        for f in self.full: f[..., 3] = 255
        self.cut = [self.matte(i) for i in range(len(self.files))]
        self.red, self.deep = a.red, shade(a.red, 0.86)
        self.hot, self.ink = shade(a.red, 1.38), "#0F0708" if light(a.red) > 0.045 else "#F6EEE4"
        rng = np.random.default_rng(7)
        self.n1, self.n2, self.n3 = (noise(w // 2 + 200, h // 2 * 3, c, rng) for c in (h * 0.15, h * 0.06, h * 0.022))
        self.heads = [self.head(c) for c in self.cut]
        self.scr = [scratches(w, h, s) for s in (3, 8)]

    # ---- chuẩn bị
    def matte(self, i):
        """Người đã tách nền, cắt sát, không quá 1100 px. Ưu tiên PNG trong suốt hoặc <tên>-tach.png có sẵn."""
        p, im = Path(self.files[i]), self.full[i]
        own = p.with_name(p.stem + "-tach.png")
        src = own if own.is_file() else p if p.suffix.lower() == ".png" and np.array(Image.open(p).convert("RGBA"))[..., 3].min() < 40 else None
        if src: cut = load(src, keep=True)
        else:
            k = min(1.0, 1280 / max(im.shape[:2]))
            W, H = round(im.shape[1] * k / 2) * 2, round(im.shape[0] * k / 2) * 2
            f = ROOT / "subject-text-video" / "scripts"
            if not (f / "subjectkit.py").is_file(): die(f"cần skill subject-text-video để tách người, hoặc đặt {own.name} cạnh ảnh")
            sys.path.insert(0, str(f))
            from subjectkit import Matte
            ns = argparse.Namespace(clip=str(p), start=0.0, fps=self.fps, focus=0.5, model="u2net", key=None, key_range=28)
            c = Clip(p, W, H, self.fps)
            m = Matte(ns, c, W, H, 1).at(0)
            if not 0.03 < (m > 127).mean() < 0.95: die(f"không thấy người rõ trong {p.name}: đổi ảnh, hoặc đặt {own.name} (nền trong suốt) cạnh ảnh")
            cut = cv2.multiply(c.at(0), cv2.merge([m] * 4), scale=1 / 255)
            cut[..., 3] = m
        ys, xs = np.where(cut[..., 3] > 60)
        cut = cut[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        return resize(cut, cut.shape[1] * 1100 / cut.shape[0], 1100) if cut.shape[0] > 1100 else cut

    @staticmethod
    def head(c):
        """(tâm ngang, cằm, cao mặt) ước theo dáng: đi từ đỉnh đầu xuống tới chỗ thân bè ra thành vai."""
        m = c[..., 3] > 110
        H, W = m.shape
        top = np.where(m[: max(3, H // 25)].any(0))[0]
        cx, w0, wide = float(top.mean()) if len(top) else W / 2, [], round(0.3 * H)
        xs = []
        for y in range(0, round(0.6 * H)):
            row = m[y]
            x = int(clamp(round(cx), 0, W - 1))
            if not row[x]:
                near = np.where(row)[0]
                if not len(near): continue
                x = int(near[np.argmin(np.abs(near - x))])
            a = b = x
            while a > 0 and row[a - 1]: a -= 1
            while b < W - 1 and row[b + 1]: b += 1
            w = b - a + 1
            if y > 0.07 * H and len(w0) > 8 and w > 1.45 * np.percentile(w0, 90): wide = y; break
            w0.append(w)
            xs.append((a + b) / 2)
            cx = 0.85 * cx + 0.15 * (a + b) / 2
        wide = clamp(wide, 0.08 * H, 0.5 * H)
        return float(np.median(xs[: max(1, round(0.7 * wide))])) if xs else W / 2, 0.88 * wide, 0.62 * wide

    def close(self, i, h, look="", flip=False, chin=0.62):
        """Cận mặt: mặt nằm giữa ngang, đáy cằm ở mức chin của chiều cao h (phần khung)."""
        def mk():
            c = self.cut[i % len(self.cut)]
            fx, fy, fh = self.heads[i % len(self.cut)]
            z = h * self.H * chin / fy                            # đỉnh tóc chạm mép trên, cằm ở mức chin
            z = min(z, 0.62 * h * self.H / fh, 3.2)
            hw = 0.62 * self.W / z                                # nửa bề ngang giữ lại
            x0, x1, y1 = round(fx - hw), round(fx + hw), round(h * self.H / z)
            a, b, d = max(0, x0), min(c.shape[1], x1), min(c.shape[0], y1)
            box = np.zeros((d, x1 - x0, 4), np.uint8)
            box[:, a - x0:b - x0] = c[:d, a:b]
            box = resize(box, box.shape[1] * z, box.shape[0] * z)
            if flip: box = box[:, ::-1].copy()
            return {"gray": lambda q: gray(q), "dark": lambda q: gray(q, 1.0, -30), "red": lambda q: duo(q, shade(self.a.red, 0.3), "#%02X%02X%02X" % tuple(round(v * 0.3 + 178) for v in rgb(self.a.red))),
                    "white": lambda q: flat(q, "#FFFFFF"), "": lambda q: q}[look](box)
        return self.memo(("close", i % len(self.cut), round(h, 3), look, flip, chin), mk)

    def memo(self, key, fn):
        if key not in self.c: self.c[key] = fn()
        return self.c[key]

    def who(self, i, h, look="", flip=False):
        """Người thứ i cao h phần khung (bị giới hạn bề ngang), kiểu màu look."""
        def mk():
            c = self.cut[i % len(self.cut)]
            k = min(h * self.H / c.shape[0], 0.78 * h * self.W / c.shape[1])
            c = resize(c, c.shape[1] * k, c.shape[0] * k)
            if flip: c = c[:, ::-1].copy()
            if look == "gray": c = gray(c)
            if look == "dark": c = gray(c, 0.95, -34)
            if look == "white": c = flat(c, "#FFFFFF")
            return c
        return self.memo(("who", i % len(self.cut), round(h, 4), look, flip), mk)

    def stand(self, out, im, cx, k=1.0, drop=0.0):
        """Đặt người chạm đáy khung, tâm ngang cx (phần khung)."""
        return paste(out, im, cx * self.W - im.shape[1] / 2, self.H - im.shape[0] + drop * self.H, k)

    def pic(self, i, w, h, look="gray", focus=0.12):
        def mk():
            c = cover(self.full[i % len(self.full)], round(w), round(h), focus)
            return gray(c, 1.1, -22) if look == "gray" else gray(c, 0.72, -20) if look == "dark" else c
        return self.memo(("pic", i % len(self.full), round(w), round(h), look), mk)

    def text(self, *k, **kw): return self.memo(("t", k, tuple(kw.items())), lambda: Text(*k, **kw))

    def smoke(self, t, stops, seed=0.0, zoom=1.0, ridge=True, rise=0.0):
        """Khói lửa cuộn: hai lớp nhiễu trôi ngược nhau, bẻ cong lẫn nhau."""
        w, h = self.W // 2, self.H // 2
        y, x = np.mgrid[0:h, 0:w].astype(np.float32)
        H1 = self.n1.shape[0]
        s = seed * 97
        def at(n, x, y): return cv2.remap(n, np.mod(x, n.shape[1] - 1).astype(np.float32), np.mod(y, H1 - 1).astype(np.float32), cv2.INTER_LINEAR)
        q = at(self.n1, x * 0.8 + s, y * 0.7 + t * h * 0.7 + s)
        r = at(self.n2, x + 0.25 * h * q + s, y * 0.55 + t * h * 1.3)
        v = at(self.n1, x * 1.5 / zoom + 0.35 * h * q, y * 0.6 / zoom + 0.4 * h * r + t * h * 1.1 + s)
        f = at(self.n3, x * 1.1 + 0.18 * h * v, y * 0.4 + 0.15 * h * q + t * h * 1.7)
        v = 0.5 * v + 0.33 * r + 0.17 * f
        v = 1 - np.abs(2 * np.clip((v - 0.5) * 1.5 + 0.5, 0, 1) - 1) if ridge else np.clip((v - 0.5) * 1.9 + 0.5 + rise * (y / h - 0.5), 0, 1)
        return cv2.resize(ramp(np.clip(v, 0, 1), stops), (self.W, self.H), interpolation=cv2.INTER_LINEAR)

    # ---- cảnh 1: poster
    def poster(self, t):
        W, H = self.W, self.H
        out = blank(W, H, self.red)
        paste(out, self.scr[0 if int(t * 7) % 3 else 1], 0, 0, 0.95 * (0.8 + 0.2 * math.sin(t * 17)))
        if t >= 0.49:
            k = seg(t, 0.62, 0.68)
            if t < 0.62:  # loé màu ở hai bên
                p = seg(t, 0.49, 0.58)
                g = np.exp(-((np.arange(W) / W - 0.21) / 0.05) ** 2) + np.exp(-((np.arange(W) / W - 0.82) / 0.05) ** 2)
                v = np.exp(-((np.arange(H) / H - 0.45) / 0.28) ** 2)
                m = np.outer(v, g).astype(np.float32) * p
                m = m[..., None] * 0.92
                out[..., :3] = (out[..., :3] * (1 - m) + np.array([226, 208, 240]) * m).astype(np.uint8)
            else:
                for cx, fl in ((0.12, False), (0.88, True)):
                    b = self.close(0, 1.0, "red", fl, 0.48)
                    self.stand(out, b, cx)
                    if k < 1: self.stand(out, self.close(0, 1.0, "white", fl, 0.48), cx, 1 - k)
                if k < 1: out = cv2.addWeighted(out, 1, blank(W, H, "#FFFFFF"), 0.5 * (1 - k), 0)
                paste(out, self.scr[0], 0, 0, 0.5)
        x0, x1 = round(0.26 * W), round(0.725 * W)
        out[:, x0:x1] = (*rgb("#F6EEE4"), 255)
        ti = " ".join(split(self.a.title))
        im = self.memo("title", lambda: resize(Text(ti, NARROW, size_for(NARROW, ti, 0.4 * W), self.deep, bold=0.02), 0.39 * W, 0.245 * H if not self.tall(ti) else 0.27 * H))
        cx = (x0 + x1) / 2
        paste(out, im, cx - im.shape[1] / 2, 0.02 * H)
        paste(out, im, cx - im.shape[1] / 2, 0.30 * H, 0.86)
        self.stand(out, self.who(0, 0.86), 0.4925)
        if 0.18 <= t < 0.47:  # vệt sáng ngang quét từ trên xuống
            y = mix(0.36, 0.72, seg(t, 0.2, 0.42))
            m = np.exp(-((np.arange(H) / H - y) / 0.13) ** 2) * seg(t, 0.18, 0.27) * (1 - seg(t, 0.36, 0.47))
            soft = cv2.blur(cv2.blur(out, (W // 3, 1)), (W // 3, max(1, H // 60)))
            yy = np.arange(H) / H - y
            pale = np.array([214, 200, 196]) * np.clip(1.05 + 1.6 * yy, 0.12, 1.1)[:, None]   # mép trên tối, dưới sáng như kim loại
            soft[..., :3] = np.clip(soft[..., :3] * 0.35 + pale[:, None] * 0.65, 0, 255).astype(np.uint8)
            keep = self.memo("keep", lambda: self.stand(blank(W, H), self.who(0, 0.86), 0.4925)[..., 3:].astype(np.float32) / 255)
            mm = m[:, None, None] * (1 - 0.75 * keep)
            out[..., :3] = (out[..., :3] * (1 - mm) + soft[..., :3] * mm).astype(np.uint8)
        s = " ".join(split(self.a.script))
        if s:
            f = HAND if Path(HAND).is_file() and not missing(HAND, s) else WF + "timesbi.ttf"
            im = self.memo("script", lambda: Text(s, f, min(0.23 * H, size_for(f, s, 0.56 * W)), "#141012"))
            im = self.memo("script2", lambda: self.rim(im))
            rot = self.memo("scriptr", lambda: place(im, W, H, 0.5 * W, 0.82 * H, 1, -7))
            edge = round(mix(0.2, 0.82, e_out(seg(t, 0.27, 0.42))) * W)  # viết dần từ trái
            if t >= 0.27: out[:, :edge] = over(out[:, :edge], rot[:, :edge])
        return out

    def rim(self, im):
        """Viền kem mảnh cho chữ tối đọc được trên ảnh tối."""
        m = max(2, round(0.006 * self.H))
        im = cv2.copyMakeBorder(im, 2 * m, 2 * m, 2 * m, 2 * m, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
        g = cv2.GaussianBlur(cv2.dilate(im[..., 3], cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * m + 1,) * 2)), (0, 0), max(0.6, m * 0.3))
        return over((g[..., None].astype(np.float32) * np.array([0.965, 0.93, 0.89, 1])).astype(np.uint8), im)

    @staticmethod
    def tall(s): return any(len(unicodedata.normalize("NFD", c)) > 1 for c in s)

    # ---- cảnh 2: dàn người
    def words(self, out, dy):
        W, H = self.W, self.H
        ws = split(self.a.words)
        def mk():
            z = 0.42 * H
            ims = [Text(w, SERIF, z, self.deep if i == len(ws) // 2 else "#0E0C0D", bold=0.03) for i, w in enumerate(ws)]
            gap = 0.02 * W
            k = (0.93 * W - gap * (len(ims) - 1)) / sum(i.shape[1] for i in ims)
            return [wavy(resize(i, i.shape[1] * k, i.shape[0]), 0.5 * H, n * 1.7 + 0.5) for n, i in enumerate(ims)], gap
        ims, gap = self.memo("words", mk)
        x = 0.035 * W
        for i in ims:
            m = round(0.5 * H * 0.13)
            paste(out, i, x - m, 0.09 * H + dy - m)
            x += i.shape[1] - 2 * m + gap
        return out

    def crew(self, out, t):
        """Hàng người bản sao: vào thưa rồi dồn khít, cuối cảnh giãn ra và trôi khỏi khung."""
        s = mix(0.56, 0.148, e_out(seg(t, 1.12, 1.52))) + 0.16 * e_in(seg(t, 1.9, 2.3))
        x0 = mix(0.27, 0.055, e_out(seg(t, 1.15, 1.45))) - 0.01 * (t - 1.5) - 1.35 * e_in(seg(t, 1.98, 2.42))
        for i in range(7):
            x = x0 + i * s
            if -0.3 < x < 1.3: self.stand(out, self.who(i if len(self.cut) > 1 else 0, 0.66 + 0.035 * (i % 3), "", i % 2 == 1), x)
        return out

    def lineup(self, t):
        W, H = self.W, self.H
        p = e_io(seg(t, 1.0, 1.3))
        out = self.words(blank(W, H, "#FFFFFF"), 0)
        k = seg(t, 1.42, 1.5)
        if k:
            nm = split(self.a.names)
            a = self.text(nm[-1], WIDE, 0.05 * H, "#141012")
            paste(out, a, 0.945 * W - a.shape[1], 0.05 * H, k)
            sc = " ".join(split(self.a.script))
            if sc:
                b = self.text(sc, WF + "timesbi.ttf", 0.06 * H, "#141012")
                paste(out, b, 0.24 * W - b.shape[1] / 2, 0.055 * H, k)
            for i in range(4):
                b = self.text(self.a.brand, NARROW, 0.02 * H, "#141012")
                paste(out, b, (0.12 + 0.2 * i) * W, 0.028 * H, k)
        self.crew(out, t)
        if p < 1:  # máy lia: poster trôi sang phải
            d = round(p * W)
            q = self.poster(1.0)
            out = np.hstack([out[:, W - d:], q[:, :W - d]]) if d else q
            n = round(W * 0.018 * math.sin(math.pi * p))
            if n > 2: out = cv2.blur(out, (n, 1))
        return out

    # ---- cảnh 3: hai tấm, dải đỏ, chữ lớn hai bên
    def duo_bg(self, t):
        W, H = self.W, self.H
        out = blank(W, H, "#FFFFFF")
        a, b = self.pic(1, 0.375 * W, 0.8 * H), self.pic(2, 0.4 * W, H, "dark")
        paste(out, a, 0.085 * W, 0)
        paste(out, b, 0.51 * W, 0)
        mul(out, (0, 0.16 * H, W, 0.335 * H), self.hot)
        nm = split(self.a.names)
        k = seg(t, 2.35, 2.42)
        for s, x, y in ((nm[0], 0.18, 0.375), (nm[-1], 0.48, 0.59)):
            im = self.text(s, WIDE, 0.042 * H, self.hot)
            if k: paste(out, im[:, :max(1, round(im.shape[1] * k))], x * W, y * H)
        bg = (split(self.a.big) + [""])[:2]
        def mk(s, w):
            i = Text(s, WIDE, 0.2 * H, self.deep, bold=0.03)
            hh = 0.15 * H * (1.35 if self.tall(s) else 1)
            return resize(i, min(w * W, i.shape[1] * 1.6 * hh / i.shape[0]), hh)
        if bg[0]:
            i = self.memo("big0", lambda: mk(bg[0], 0.62))
            n = round(i.shape[1] * e_out(seg(t, 2.38, 2.66)))
            if n: paste(out, i[:, :n], -0.012 * W, 0.65 * H - i.shape[0] / 2)
        if bg[1]:
            i = self.memo("big1", lambda: mk(bg[1], 0.62))
            n = round(i.shape[1] * e_out(seg(t, 2.38, 2.62)))
            if n: paste(out, i[:, -n:], 0.955 * W - n, 0.85 * H - i.shape[0] / 2)
        return out

    def duo(self, t):
        W, H = self.W, self.H
        p = e_io(seg(t, 2.0, 2.34))
        out = self.duo_bg(t)
        if p < 1:  # nền kéo xuống, hàng người vẫn đứng
            d = round(p * H)
            up = self.words(blank(W, H, "#FFFFFF"), 0)
            out = np.vstack([out[H - d:], up[:H - d]]) if d else up
        return self.crew(out, t) if t < 2.44 else out

    # ---- cảnh 4: chữ viền, khói đỏ
    def label(self, out, t, cx):
        W, H = self.W, self.H
        e, s = " ".join(split(self.a.energy)), " ".join(split(self.a.small))
        z = min(0.25 * H, size_for(SLANT, e, 0.5 * W))
        im = self.text(e, SLANT, z, "#FFFFFF", outline=max(1, 0.0034 * H))
        x, y = cx * W - im.shape[1] / 2, 0.5 * H - im.shape[0] / 2
        if t < 3.47:  # méo giật lúc hiện
            rng = np.random.default_rng(round(t * 30))
            for _ in range(3):
                a = rng.integers(0, max(1, im.shape[1] * 2 // 3))
                paste(out, im[:, a:a + im.shape[1] // 3], x + a + rng.normal(0, 0.03) * W, y)
        else: paste(out, im, x, y)
        if s:
            g = self.text(s, SLANT, min(z * 0.36, size_for(SLANT, s, 0.3 * W)), "#F5E11C")
            paste(out, g, x + im.shape[1] - g.shape[1], y - g.shape[0] - 0.035 * H)
        return out

    RED = [(0, "#000000"), (0.22, "#1C0000"), (0.42, "#8A0F00"), (0.5, "#D8330A"), (0.58, "#7A0A00"), (0.74, "#2A0000"), (0.86, "#B02006"), (1, "#FF6A22")]

    def free(self):
        """Tâm chữ viền sao cho người chỉ đè một hai chữ cuối, như gốc."""
        W, H = self.W, self.H
        p = self.close(1, 1.06, "", False, 0.55)
        y0 = p.shape[0] - round(1.06 * H)
        band = p[max(0, y0 + round(0.4 * H)):y0 + round(0.6 * H), :, 3].max(0) > 90
        left = 0.86 + ((np.argmax(band) if band.any() else 0) - p.shape[1] / 2) / W
        e = " ".join(split(self.a.energy))
        half = min(0.25 * H, size_for(SLANT, e, 0.5 * W)) * face(SLANT, 200).getlength(e) / 400 / W
        return clamp(left + 0.05 - half, half + 0.02, 0.5)

    def energy(self, t):
        W, H = self.W, self.H
        if t < 4.13:
            if t < 3.335: out, k = self.duo_bg(t), 0
            else:
                out, k = blank(W, H, "#000000"), 1
                if 3.46 <= t < 3.73 or 3.8 <= t < 4.13:
                    out = self.smoke(t * 0.5, self.RED, 1 if t < 3.75 else 5, 2.6, False)
                    m = np.clip(1.25 - np.abs(np.arange(W) / W - 0.36) * 2.1, 0, 1)[None, :, None]
                    out[..., :3] = (out[..., :3] * m).astype(np.uint8)
                if t >= 3.4: self.label(out, t, self.memo("free", self.free))
            p = self.close(1, 1.06, "", False, 0.55)
            cx = 0.86 + mix(0.04, 0, e_out(seg(t, 3.2, 3.4)))
            self.stand(out, p, cx, 1, 0.06)
            w = 1 - seg(t, 3.24, 3.34)
            if w > 0: self.stand(out, self.close(1, 1.06, "white", False, 0.55), cx, w * 0.95, 0.06)
            return out
        out = blank(W, H, "#050505")
        if 4.19 <= t < 4.3:
            m = self.smoke(t * 0.6, [(0, "#000000"), (0.6, "#1A0000"), (1, "#B00000")], 9, 2.2)
            out = cv2.add(out, m)
        if t >= 4.19: self.label(out, t, 0.64)
        return self.stand(out, self.close(2, 1.08, "gray", True, 0.6), 0.16, 1, 0.04)

    # ---- cảnh 5: người giữa, bản sao đen trắng, chữ chạy trên sàn
    def crawl_bg(self, t):
        W, H = self.W, self.H
        k = np.clip((np.arange(H) / H - 0.5) / 0.3, 0, 1)
        g = (255 * (1 - k * k * (3 - 2 * k))).astype(np.uint8)
        out = np.dstack([np.repeat(g[:, None], W, 1)] * 3 + [np.full((H, W), 255, np.uint8)])
        a = seg(t, 4.42, 4.6)
        fl = self.memo("fl", lambda: np.dstack([np.zeros((H, W, 3), np.uint8), np.repeat((255 * np.clip((np.arange(H) / H - 0.42) / 0.36, 0, 1)).astype(np.uint8)[:, None], W, 1)]))
        lay = blank(W, H)
        for i, x in enumerate((0.13, 0.355, 0.68, 0.93)):
            p = self.who(i + 1 if len(self.cut) > 1 else 0, 0.68, "gray", i % 2 == 0)
            paste(lay, p, x * W - p.shape[1] / 2, 0.06 * H)
        out = over(over(out, fade(lay, a)), fl)
        if t >= 4.5:
            sheet = self.memo("crawl", self.page)
            n = sheet.shape[0]
            v = (t - 4.5) * 0.32 * n
            sh, sw = round(0.62 * W), sheet.shape[1]
            idx = (np.arange(sh) + round(n - v)) % n
            src = np.float32([[0, 0], [sw, 0], [sw, sh], [0, sh]])
            dst = np.float32([[0.33 * W, 0.38 * H], [0.67 * W, 0.38 * H], [1.22 * W, 1.05 * H], [-0.22 * W, 1.05 * H]])
            fl2 = cv2.warpPerspective(sheet[idx], cv2.getPerspectiveTransform(src, dst), (W, H), flags=cv2.INTER_LINEAR)
            out = over(out, fade(fl2, seg(t, 4.5, 4.58)))
        return out

    def page(self):
        """Tờ chữ vàng để trải trên sàn."""
        W = self.W
        words = (" ".join(split(self.a.crawl)) + "  ").split() or ["*"]
        z = 0.052 * W
        f = face(SLANT, z)
        im = Image.new("RGBA", (W, round(z * 1.45 * 14)), (0, 0, 0, 0))
        d, n = ImageDraw.Draw(im), 0
        for r in range(14):
            row = []
            while f.getlength("  ".join(row + [words[n % len(words)]])) < W * 0.98 or not row:
                row.append(words[n % len(words)])
                n += 1
            gap = (W - sum(f.getlength(w) for w in row)) / max(1, len(row) - 1)
            x = 0.0
            for w in row:
                d.text((x, r * z * 1.45), w, font=f, fill="#F2B81E")
                x += f.getlength(w) + gap
        return from_pil(im)

    def crawl(self, t):
        W, H = self.W, self.H
        out = self.crawl_bg(t)
        if t < 4.42:  # người cảnh trước còn đó, nửa trên khung loé trắng
            k = seg(t, 4.33, 4.4)
            self.label(out, t, 0.64)
            self.stand(out, self.close(2, 1.08, "gray", True, 0.6), 0.16, 1, 0.04)
            return self.stand(out, self.close(2, 1.08, "white", True, 0.6), 0.16, 0.25 + 0.75 * k, 0.04)
        p = self.who(0, 0.93)
        cx = mix(0.72, 0.5, e_out(seg(t, 4.42, 4.6)))
        ca = 1 - seg(t, 4.5, 4.75)
        if ca > 0 and t > 4.42:  # viền lệch màu
            for dx, col in ((-0.012, "#3C6BFF"), (0.012, "#FF8A2A")): self.stand(out, flat(p, col), cx + dx * ca * 1.4, 0.8 * ca)
        for j in range(3):  # bóng trôi qua bên trái
            k = seg(t, 5.02, 5.1) * (1 - seg(t, 5.18, 5.26)) * 0.4
            if k > 0: self.stand(out, self.who(0, 0.86), 0.08 + 0.11 * j + 0.5 * (t - 5.02), k)
        self.stand(out, p, cx)
        if 4.98 <= t < 5.08: self.stand(out, self.who(0, 0.93, "white"), cx, 0.75 * (1 - seg(t, 5.0, 5.08)))
        if t < 4.72:  # người cảnh trước hoá trắng rồi tan
            g = 1 - seg(t, 4.36, 4.72)
            self.stand(out, self.close(2, 1.08, "white", True, 0.6), 0.16 + 0.18 * seg(t, 4.4, 4.72), g, 0.04)
        return out

    # ---- cảnh 6: chữ cháy
    FIRE = [(0, "#0E0400"), (0.26, "#2A0A00"), (0.42, "#C04000"), (0.6, "#F08A08"), (0.82, "#FFC02A"), (1, "#FFE98C")]

    def boom(self, t):
        W, H = self.W, self.H
        s = " ".join(split(self.a.boom))
        def mk():
            i = Text(s, NARROW, 0.6 * H, "#FFFFFF", bold=0.03)
            i = resize(i, min(0.6 * W, i.shape[1] * 0.68 * H / i.shape[0] * 1.25), 0.8 * H if self.tall(s) else 0.68 * H)
            i = cv2.copyMakeBorder(i, 12, 12, 12, 12, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
            m = i[..., 3]
            r = max(3, round(H * 0.007)) | 1
            return m, cv2.subtract(cv2.dilate(m, np.ones((r, r), np.uint8)), cv2.erode(m, np.ones((3, 3), np.uint8)))
        m, line = self.memo("boom", mk)
        y = mix(-0.9, 0.0, e_io(seg(t, 5.22, 5.48)))
        dark = seg(t, 5.56, 5.69)
        if t < 5.5:  # chữ rơi đẩy cảnh trước xuống
            d = round(clamp(y / 0.9 + 1) * H)
            bg = self.crawl(5.25)
            pl = blank(W, H, "#FFFFFF")
            out = np.vstack([pl[H - d:], bg[:H - d]]) if d else bg.copy()
        else: out = blank(W, H, "#%02X%02X%02X" % ((round(255 * (1 - dark)),) * 3))
        gh = seg(t, 5.5, 5.55) * (1 - dark) * 0.3
        if gh > 0:
            for i, x in enumerate((0.13, 0.4, 0.66, 0.92)): paste(out, self.who(i, 0.68, "gray", i % 2 == 0), x * W - 0.1 * W, 0.0, gh)
        if 5.72 <= t < 5.79 or 5.92 <= t < 5.99:
            out = cv2.add(out, self.smoke(t, [(0, "#000000"), (0.7, "#000000"), (1, "#8C8C8C")], 3, 1.2))
        fire = self.smoke(t * 0.9, self.FIRE, 2, 0.95, False, 0.35)
        h, w = m.shape
        x0, y0 = round(0.5 * W - w / 2), round((0.47 + y) * H - h / 2)
        a, b = max(0, y0), min(H, y0 + h)
        if a < b:
            k = m[a - y0:b - y0]
            box = cv2.multiply(fire[a:b, x0:x0 + w], cv2.merge([k] * 4), scale=1 / 255)
            box[..., 3] = k
            out[a:b, x0:x0 + w] = over(out[a:b, x0:x0 + w], box)
            e = line[a - y0:b - y0]
            edge = np.dstack([e.astype(np.float32) * c / 255 for c in rgb("#E2520E")] + [e]).astype(np.uint8)
            out[a:b, x0:x0 + w] = over(out[a:b, x0:x0 + w], edge)
        q = e_out(seg(t, 5.42, 5.62))
        if q > 0:
            self.stand(out, self.who(1, 0.55), 0.085, 1, 0.5 * (1 - q))
            self.stand(out, self.who(0, 0.76, "", True), 0.85, 1, 0.7 * (1 - q))
        if t > 5.66:
            for x, y1 in ((0.78, 0.03), (0.86, 0.95)): paste(out, self.text(self.a.brand, NARROW, 0.032 * H, "#C8480E"), x * W, y1 * H)
        return out

    # ---- cảnh 7: đêm, ô sáng cửa sổ, chữ dọc
    def room(self, t, i, cx, seed):
        W, H = self.W, self.H
        rng = np.random.default_rng(seed + int((t - 6.1) / 0.13))
        s = 4
        im = Image.new("L", (W // s, H // s), 6)
        d = ImageDraw.Draw(im)
        for _ in range(2):
            y, x, w, h = rng.uniform(-0.1, 0.75), rng.uniform(0, 0.6), rng.uniform(0.35, 0.8), rng.uniform(0.18, 0.5)
            sk = rng.uniform(-0.12, 0.12)
            d.polygon([(int(a * W / s), int(b * H / s)) for a, b in ((x, y), (x + w, y + sk), (x + w, y + h + sk), (x, y + h))], fill=int(rng.uniform(170, 235)))
        g = cv2.resize(cv2.GaussianBlur(np.asarray(im), (0, 0), 1.6), (W, H), interpolation=cv2.INTER_CUBIC)
        out = np.dstack([g, g, g, np.full_like(g, 255)])
        return self.stand(out, self.close(i, 1.12, "dark", False, 0.62), cx, 1, 0.0)

    def side(self, out, t):
        """Tên chạy dọc mép trái, từ dưới lên."""
        W, H = self.W, self.H
        def mk():
            i = Text((" ".join(split(self.a.names)) + "   ") * 2, NARROW, 0.12 * H, "#C9CDCE", track=0.32)
            return cv2.rotate(i, cv2.ROTATE_90_CLOCKWISE)
        return paste(out, self.memo("side", mk), 0.012 * W, 0.3 * H - (t - 6.13) * 0.95 * H)

    def tiles(self):
        w = " ".join(split(self.a.letters)).replace(" ", "")
        return [w[i % len(w)] for i in range(7)]

    CELLS = [(0, 1), (0, 3), (1, 4), (2, 3), (2, 1), (1, 0), (1, 2)]   # thứ tự chữ bật ra
    READ = [(0, 1), (0, 3), (1, 0), (1, 2), (1, 4), (2, 1), (2, 3)]    # thứ tự đọc

    def letter(self, out, r, c, k=1.0):
        W, H = self.W, self.H
        ch = self.tiles()[self.READ.index((r, c))]
        def mk():
            i = Text(ch, WIDE, 0.38 * H, shade(self.a.red, 1.16), bold=0.012)
            q = min(1.0, 0.31 * H / i.shape[0], 0.185 * W / i.shape[1])
            return resize(i, i.shape[1] * q, i.shape[0] * q)
        i = self.memo(("let", ch), mk)
        return paste(out, i, (c + 0.5) * W / 5 - i.shape[1] / 2, (r + 0.5) * H / 3 - i.shape[0] / 2, k)

    def night(self, t):
        W, H = self.W, self.H
        if t < 6.5:
            out = self.room(t, 2, 0.79, 10)
            if t >= 6.32:  # kéo mép ảnh thành sọc ngang
                x = round(mix(0.6, 1.0, e_in(seg(t, 6.32, 6.48))) * W) - 1
                out[:, :x] = out[:, x:x + 1]
                if t > 6.44: out = fade(out, 1 - 0.95 * seg(t, 6.44, 6.5)); out[..., 3] = 255
        else:
            out = self.room(t, 0, mix(0.72, 0.52, e_out(seg(t, 6.5, 6.8))), 40)
            x = round(mix(1.0, 0.0, e_io(seg(t, 6.42, 6.76))) * W * 0.9)
            if x > 3: out[:, :x] = out[:, x:x + 1]
        self.side(out, t)
        for i, (r, c) in enumerate(self.CELLS):
            t0 = 6.93 + 0.045 * i
            if t >= t0: self.letter(out, r, c)
        return self.star(out, t)

    # ---- cảnh 8: ô cờ, cửa sổ hình sao
    def star(self, out, t):
        if not 7.07 <= t < 7.88: return out
        W, H = self.W, self.H
        s = mix(0.1, 1.0, e_io(seg(t, 7.05, 7.42))) * (1 + 0.05 * seg(t, 7.36, 7.8)) * H * 0.78
        S, a0 = 2, math.radians(mix(-35, 0, e_out(seg(t, 7.07, 7.42))))
        cx, cy = mix(0.43, 0.49, seg(t, 7.07, 7.36)) * W, 0.5 * H
        im = Image.new("L", (W * S, H * S), 0)
        pts, tips = [], [(1.05, -0.62), (0.34, 0.6), (-1.1, 0.55), (-0.43, -0.52)]
        for i in range(4):  # cạnh lõm nối bốn đỉnh
            p, q = tips[i], tips[(i + 1) % 4]
            for j in range(24):
                u = j / 24
                m = (0.16 * (p[0] + q[0]), 0.16 * (p[1] + q[1]))
                x = (1 - u) ** 2 * p[0] + 2 * u * (1 - u) * m[0] + u * u * q[0]
                y = (1 - u) ** 2 * p[1] + 2 * u * (1 - u) * m[1] + u * u * q[1]
                pts.append(((cx + s * (x * math.cos(a0) - y * math.sin(a0))) * S, (cy + s * (x * math.sin(a0) + y * math.cos(a0))) * S))
        ImageDraw.Draw(im).polygon(pts, fill=255)
        m = np.array(im.resize((W, H), Image.LANCZOS))
        if t >= 7.74: src = blank(W, H, "#FFFFFF")
        else:
            def mk():  # chân dung hai màu: đỏ bên trái, lam bên phải
                n = self.a.star - 1 if self.a.star else (2 if len(self.cut) > 2 else 0)
                base = self.stand(blank(W, H, "#2A2E33"), self.close(n, 1.25, "", False, 0.7), 0.5, 1, 0.05)
                r, b = duo(base, "#3A0004", "#FF4A34"), duo(base, "#0A2A3A", "#CFF1F6")
                k = np.clip((np.arange(W) / W - 0.44) / 0.1, 0, 1)[None, :, None]
                return (r * (1 - k) + b * k).astype(np.uint8)
            src = self.memo("star", mk)
        lay = cv2.multiply(src, cv2.merge([m] * 4), scale=1 / 255)
        lay[..., 3] = m
        return over(out, lay)

    def grid(self, t):
        W, H = self.W, self.H
        def mk():
            out = blank(W, H, "#EDE3D3")
            n = 0
            for r in range(3):
                for c in range(5):
                    x0, x1, y0, y1 = round(c * W / 5), round((c + 1) * W / 5), round(r * H / 3), round((r + 1) * H / 3)
                    if (r, c) in self.READ: self.letter(out, r, c)
                    else:
                        f = self.full[n % len(self.full)]
                        h, w = f.shape[:2]
                        z = (1.0, 0.62, 0.8, 0.5)[n % 4]  # mỗi ô cắt một cỡ
                        cw, ch = round(w * z), round(h * z)
                        ox = round((w - cw) * (0.5, 0.35, 0.65, 0.5)[n % 4])
                        im = gray(cover(f[:ch, ox:ox + cw], x1 - x0, y1 - y0, 0.2), 1.1, -20)
                        out[y0:y1, x0:x1] = im if n % 2 else im[:, ::-1]
                        n += 1
            return out
        return self.memo("grid", mk).copy()

    def lying(self, out, t):
        """Người trồi lên trước ô cờ: bóng trắng, ửng đỏ, rồi đủ màu, sau đó tụt xuống."""
        if not 8.0 <= t < 8.5: return out
        dr = 0.75 * e_in(seg(t, 8.22, 8.48))
        self.stand(out, self.who(1, 0.7), 0.34, 1, dr)
        k = 1 - seg(t, 8.05, 8.14)
        if k > 0: self.stand(out, flat(self.who(1, 0.7), "#FFFFFF" if t < 8.06 else "#FFB9B9"), 0.34, k, dr)
        return out

    def board(self, t):
        out = self.grid(t)
        if t < 7.34: out = cv2.addWeighted(self.night(7.24), 1 - seg(t, 7.23, 7.34), out, seg(t, 7.23, 7.34), 0)
        return self.lying(self.star(out, t), t)

    # ---- cảnh 9: chồng bóng và bảng đỏ
    def double(self, t):
        W, H = self.W, self.H
        y = np.arange(H) / H
        g = (10 + 9 * (np.sin(y * 95) > 0.2)).astype(np.uint8)
        out = np.dstack([np.repeat(g[:, None], W, 1)] * 3 + [np.full((H, W), 255, np.uint8)])
        p = self.close(0, 1.14, "gray", False, 0.62)
        u = t - 8.2
        cx, o = 0.35 - 0.005 * u, 0.055 + 0.022 * math.sin(u * 1.6)
        self.stand(out, p, cx + 0.2 + 0.02 * u, 0.28, 0.06)
        self.stand(out, p, cx + 0.12 + 0.012 * u, 0.35, 0.04)
        self.stand(out, p, cx, 1, 0.04)
        two = self.stand(out.copy(), p, cx + o, 1, 0.04 + 0.012 * math.sin(u * 2))
        out = cv2.addWeighted(out, 0.55, two, 0.45, 0)
        x0 = round(mix(1.0, 0.705, e_out(seg(t, 8.18, 8.45))) * W)
        if x0 < W:
            pan = self.memo("pan", self.panel)
            out[:, x0:] = pan[:, :W - x0]
            q = 1 - e_out(seg(t, 8.25, 8.6))
            yy = 0.33 * H
            for i, im in enumerate(self.info()):
                if im is None: yy += 0.07 * H; continue
                n = i % 3
                lay = im
                xx = x0 + 0.022 * W + 0.09 * W * n * q
                paste(out, lay, xx, yy)
                yy += im.shape[0] + 0.012 * H
        return self.lying(out, t)

    def panel(self):
        W, H = self.W, self.H
        w = round(0.3 * W)
        out = blank(w, H, shade(self.red, 0.95))
        for s, y in ((21, -0.36), (35, 0.46)):
            t = scratches(w, H, s, 1)
            paste(out, t, 0, y * H, 0.45)
        for i in range(2):
            for j in range(4): paste(out, Text(self.a.brand, NARROW, 0.018 * H, "#F3DAD6"), (0.12 + 0.36 * i) * w, (0.76 + 0.03 * j) * H)
        return out

    def info(self):
        def mk():
            r, W, H = [], self.W, self.H
            for i, s in enumerate(split(self.a.info)):
                if i == 2: r.append(None)
                r.append(Text(s, WIDE, min(0.075 * H, size_for(WIDE, s, 0.25 * W)), self.ink))
            return r
        return self.memo("info", mk)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    common(p)
    p.add_argument("--photos", default="", help="1-8 ảnh người, cách nhau dấu phẩy; ảnh đầu là nhân vật chính")
    p.add_argument("--title", default="THỜI TRANG", help="tiêu đề poster đầu")
    p.add_argument("--script", default="", help="chữ viết tay đè lên poster")
    p.add_argument("--words", default="MẶC|ĐẸP|LÊN", help="2-4 từ lớn sau hàng người, từ giữa màu đỏ")
    p.add_argument("--names", default="", help="hai tên, cách nhau dấu |")
    p.add_argument("--big", default="BỘ SƯU TẬP|MÙA NÀY", help="hai dòng chữ lớn trượt từ hai bên")
    p.add_argument("--energy", default="NĂNG LƯỢNG", help="chữ viền cảnh khói đỏ")
    p.add_argument("--small", default="KHÔNG GIỚI HẠN", help="chữ vàng nhỏ phía trên")
    p.add_argument("--crawl", default="Mỗi bộ đồ là một câu chuyện. Mặc điều bạn thích, bước đi thật tự tin.", help="chữ vàng chạy trên sàn")
    p.add_argument("--boom", default="BÙNG CHÁY", help="chữ lửa, tối đa khoảng 9 ký tự")
    p.add_argument("--letters", default="TỎA SÁNG", help="7 chữ cái trên ô cờ")
    p.add_argument("--info", default="BỘ ẢNH|MỚI|RA MẮT|THÁNG NÀY", help="chữ trên bảng đỏ cuối, 2-5 dòng")
    p.add_argument("--brand", default="LOOKBOOK", help="chữ nhỏ trang trí: tên hãng, ngày")
    p.add_argument("--red", default="#8E0009", help="màu chủ đạo, nên là màu đậm")
    p.add_argument("--scenes", default="", help="chỉ lấy một số cảnh: " + ",".join(CUT))
    p.add_argument("--star", type=int, default=0, help="ảnh thứ mấy nằm trong cửa sổ hình sao (nên là ảnh nhìn thẳng)")
    p.add_argument("--music", help="nhạc nền")
    p.add_argument("--speed", type=float, default=1.0)
    a = p.parse_args()
    files = split(a.photos.replace(",", "|"))
    if not files: die("cần --photos ảnh người")
    if not 0 <= a.star <= len(files): die(f"--star từ 1 đến {len(files)}")
    if len(files) > 8: die("--photos tối đa 8 ảnh")
    if not split(a.names): a.names = a.brand
    for k in ("title", "words", "energy", "boom", "info", "brand", "letters", "crawl"):
        if not split(getattr(a, k)): die(f"--{k} đang trống")
    a.brand = " ".join(split(a.brand))
    if not 0.4 <= a.speed <= 2: die("--speed từ 0.4 đến 2")
    if a.music and not Path(a.music).is_file(): die(f"không thấy nhạc {a.music}")
    rgb(a.red)
    names = [s.strip() for s in a.scenes.split(",") if s.strip()] or list(CUT)
    for n in names:
        if n not in CUT: die(f"không có cảnh '{n}'. Có: {', '.join(CUT)}")
    for f in (NARROW, WIDE, SERIF, SLANT):
        if not Path(f).is_file(): die(f"thiếu font {f}")
    sh = show_from(a, "gioi thieu thoi trang")
    W, H = sh.W, sh.H
    tall = H > W
    gap = max(2, round(H * 0.004))
    w, h = (W, (H - 2 * gap) // 3) if tall else (W, H)
    lk = Look(a, w, h, sh.fps)

    def full(im):
        if not tall: return im
        out = blank(W, H, "#000000")
        for i in range(3): out[i * (h + gap):i * (h + gap) + h] = im
        return out
    for n in names:
        t0, t1 = CUT[n]
        d = sh.snap(t1 / a.speed) - sh.snap(t0 / a.speed)
        base = sh.snap(t0 / a.speed)
        fn = getattr(lk, n)
        sh.scenes.append(Layer(n, 0, d, lambda t, fn=fn, b=base: full(fn((t + b) * a.speed + 1e-4))))
    if a.music: sh.audio.append({"src": a.music, "start": 0, "duration": sh.dur, "volume": 0.9, "fade_out": 0.6})
    deliver(sh, a)


if __name__ == "__main__":
    main()
