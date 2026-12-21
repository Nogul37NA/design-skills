#!/usr/bin/env python3
"""comfykit.py - dựng video dọc theo phong cách reel của iComfy từ clip có sẵn và một tệp spec.

    python comfykit.py check spec.json                      # soát spec: font, chữ, vùng an toàn, nhịp
    python comfykit.py sheet spec.json --out xem.jpg        # bảng khung hình, xem trước khi dựng
    python comfykit.py build spec.json --out video.mp4      # dựng video có tiếng (--draft: nửa độ phân giải)
    python comfykit.py capcut spec.json --dir capcut        # tách lớp chữ trong suốt + spec cho capkit.py

Cần: Python 3.9+, Pillow, numpy, ffmpeg và skill video-effects nằm cạnh skill này.
"""
import argparse, json, math, os, random, shutil, subprocess, sys, tempfile
from pathlib import Path
from types import SimpleNamespace as NS
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "video-effects" / "scripts")); sys.dont_write_bytecode = True
try:
    import fxkit as fx
except ImportError:
    sys.exit("Thiếu skill video-effects: đặt thư mục video-effects cạnh icomfy-video-style")
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import numpy as np

BRAND = json.loads((HERE.parent / "assets" / "brand.json").read_text("utf-8"))
C = BRAND["colors"]
STYLES = {"gia", "sale", "trainghiem", "tukhoa", "hop", "nhan"}
LAYOUTS = {"full", "split4", "card", "product", "review"}
INTO = {"cut", "blur", "push", "zoom"}
TXT_KEYS = {"style", "small", "big", "text", "start", "duration", "x", "y", "size", "ring", "rays", "icon"}
SC_KEYS = {"src", "in", "duration", "layout", "zoom", "focus", "into", "volume", "title", "items", "product", "reviews", "text"}
fx_die = fx.die
mix, seg, e_out, e_in, e_io, e_back, clamp = fx.mix, fx.seg, fx.e_out, fx.e_in, fx.e_io, fx.e_back, fx.clamp


# ------------------------------------------------------------------ font và chữ
def find_fonts(spec, base):
    """(đậm, đậm nghiêng, có phải font thương hiệu không)."""
    f = spec.get("font") or {}
    if f:
        r = [str((base / f[k]).resolve()) if k in f else None for k in ("bold", "italic")]
        for p in r:
            if p and not Path(p).exists(): fx_die(f"không thấy font {p}")
        return r[0] or r[1], r[1], True
    r = [(BRAND.get("font_files") or {}).get(k, "") for k in ("bold", "italic")]  # đường dẫn font riêng, nếu khai báo
    if r[0] and Path(r[0]).is_file(): return r[0], r[1] if r[1] and Path(r[1]).is_file() else None, True
    local = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft/Windows/Fonts"
    for d in (HERE.parent / "assets" / "fonts", local, Path("C:/Windows/Fonts"), Path.home() / "Library/Fonts"):
        b, i = d / "Montserrat-ExtraBold.ttf", d / "Montserrat-ExtraBoldItalic.ttf"
        if b.exists(): return str(b), str(i) if i.exists() else None, True
    for b, i in (("C:/Windows/Fonts/seguibl.ttf", "C:/Windows/Fonts/seguibli.ttf"), ("/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/System/Library/Fonts/Supplemental/Arial Bold Italic.ttf")):
        if Path(b).exists(): return b, i, False
    fx_die("không có font đậm nào: bỏ Montserrat-ExtraBold.ttf vào assets/fonts/")


class Type:
    def __init__(self, spec, base, W, H):
        self.bold, self.ital, self.brand = find_fonts(spec, base); self.W, self.H = W, H

    def font(self, size, italic=False): return ImageFont.truetype((self.ital if italic else None) or self.bold, max(8, round(size)))

    def sprite(self, text, size, fill, stroke=None, sw=0, italic=False, shadow=.5, box=None, outer=None):
        """Một cụm chữ thành ảnh trong suốt. outer: viền ngoài thứ hai (màu, bề dày theo cỡ chữ)."""
        f = self.font(size, italic); s = round(size * sw); o = round(size * outer[1]) if outer else 0; pad = round(size * .35) + s + o; w = math.ceil(f.getlength(text)); asc, desc = f.getmetrics()
        im = Image.new("RGBA", (w + pad * 2, asc + desc + pad * 2), (0, 0, 0, 0)); xy = (pad, pad)
        if box:
            fill_box, rad = box; m = size * .26; ImageDraw.Draw(im).rounded_rectangle((pad - m, pad + asc * .13 - m * .35, pad + w + m, pad + asc + desc * .62 + m * .35), size * rad, fill=fill_box)
        elif shadow:
            sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).text((xy[0], xy[1] + size * .04), text, font=f, fill=(6, 18, 60, int(255 * shadow)), stroke_width=s + o, stroke_fill=(6, 18, 60, int(255 * shadow)))
            im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(size * .055)))
        d = ImageDraw.Draw(im)
        if outer: d.text(xy, text, font=f, fill=outer[0], stroke_width=s + o, stroke_fill=outer[0])
        d.text(xy, text, font=f, fill=fill, stroke_width=s, stroke_fill=stroke or fill); return im

    def fit(self, text, size, maxw, italic=False):
        l = self.font(200, italic).getlength(text) / 200 * size
        return size if l <= maxw else size * maxw / l


def stick(bg, im, cx, cy, scale=1.0, rot=0.0, alpha=1.0):
    if alpha <= .01 or scale <= .01: return
    if abs(scale - 1) > .002: im = im.resize((max(1, round(im.width * scale)), max(1, round(im.height * scale))), Image.BILINEAR)
    if abs(rot) > .05: im = im.rotate(-rot, Image.BICUBIC, expand=True)
    if alpha < 1: im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    x, y = round(cx - im.width / 2), round(cy - im.height / 2)
    if x < bg.width and y < bg.height and x + im.width > 0 and y + im.height > 0: bg.alpha_composite(im, (max(x, 0), max(y, 0)), (max(-x, 0), max(-y, 0)))


def tint(im, color):
    o = Image.new("RGBA", im.size, color); o.putalpha(im.getchannel("A")); return o


def make_text(T, t):
    """Trả về draw(canvas RGBA, u): vẽ chữ ở giây u tính từ lúc chữ bắt đầu."""
    W, H = T.W, T.H; st, D = t["style"], t["duration"]; k = t.get("size", 1.0); cx = t.get("x", .5) * W; cy = t.get("y", .62) * H; mw = min(cx, W - cx) * 2 * .93; small, big = t.get("small", ""), t.get("big", "")

    def out(u): return 1 - seg(u, D - .14, D)

    if st in ("gia", "sale"):  # chữ nhỏ trắng rơi từng ký tự, số lớn xanh viền trắng hiện bằng nhiễu tách màu
        s1, s2 = T.fit(small, W * .112 * k, mw, True), T.fit(big, W * .19 * k, mw * .96, True); hot = st == "sale"
        f1 = T.font(s1, True); w1 = f1.getlength(small); top = cy - (s2 * .62 if big else 0); letters = []
        for i, ch in enumerate(small):
            if ch != " ": letters.append((T.sprite(ch, s1, C["navy"] if hot else C["white"], C["white"] if hot else None, .07 if hot else 0, True, .55), cx - w1 / 2 + f1.getlength(small[:i]) + f1.getlength(ch) / 2, i))
        B = T.sprite(big, s2, C["red"] if hot else C["blue"], C["white"], .075, True, .6) if big else None; t2 = min(.12 + len(small) * .028 + .12, D * .35) if small else 0; rng = random.Random(7)
        R_, C_ = (tint(B, "#FF1F3D"), tint(B, "#12E5F5")) if B else (None, None); cuts = [rng.uniform(-1, 1) for _ in range(9)]

        def draw(bg, u):
            a = out(u)
            for im, x, i in letters:
                p = seg(u, i * .028, i * .028 + .22)
                if p > 0: stick(bg, im, x, top + s1 * .06 - s1 * .75 * (1 - e_back(p)), 1, 14 * (1 - e_out(p)), a * min(1, p * 2.5))
            if not B or u < t2: return
            p = seg(u, t2, t2 + .34); q = 1 - p; y = top + s1 * .55 + s2 * .62; sc = 1 + .10 * q * q + .05 * math.sin(math.pi * seg(u, t2 + .34, t2 + .6))
            if q > .02:
                d = s2 * .10 * q; stick(bg, B, cx, y - s2 * .32 * q, sc, 0, .35 * q * a); stick(bg, B, cx, y + s2 * .36 * q, sc, 0, .28 * q * a); stick(bg, R_, cx + d, y, sc, 0, .75 * a); stick(bg, C_, cx - d, y, sc, 0, .75 * a)
                arr = np.array(B); n = len(cuts)
                for i, c in enumerate(cuts):
                    y0, y1 = arr.shape[0] * i // n, arr.shape[0] * (i + 1) // n; arr[y0:y1] = np.roll(arr[y0:y1], int(c * s2 * .22 * q), 1)
                stick(bg, Image.fromarray(arr), cx, y, sc, 0, a)
            else: stick(bg, B, cx, y, sc, 0, a)
        return draw

    if st == "trainghiem":  # dòng xanh viền trắng trồi lên, dòng vàng nghiêng thu về, tia sáng bật ra
        s1, s2 = T.fit(small, W * .10 * k, mw), T.fit(big, W * .135 * k, mw * .95, True); A = T.sprite(small, s1, C["royal"], C["white"], .085) if small else None; words = []; f2 = T.font(s2, True); w2 = f2.getlength(big); pre = ""
        for w in big.split(" "): words.append((T.sprite(w, s2, C["yellow"], C["blue"], .07, True, .45), cx - w2 / 2 + f2.getlength(pre) + f2.getlength(w) / 2)); pre += w + " "
        y1 = cy - (s2 * (.72 if t.get("ring") else .52) if big else 0); y2 = cy + (s1 * .55 if small else 0); t2 = .26 if small else 0; ring, rays = t.get("ring"), t.get("rays", bool(big))

        def draw(bg, u):
            a = out(u)
            if A:
                p = e_out(seg(u, 0, .26)); clip = A.crop((0, 0, A.width, max(1, round(A.height * p)))); c = Image.new("RGBA", A.size, (0, 0, 0, 0)); c.paste(clip, (0, A.height - clip.height)); stick(bg, c, cx, y1, 1, 0, a)
            q = seg(u, t2 + .2, t2 + .6)
            if rays and 0 < q < 1:
                d = ImageDraw.Draw(bg)
                for i, g in enumerate((-118, -90, -62, 62, 90, 118)):
                    r = math.radians(g); rx, ry = w2 * .30, s2 * .75; o0, o1 = e_out(q), e_out(clamp(q * 1.6)); p = lambda o: (cx + math.cos(r) * (rx + s2 * 1.1 * o), y2 + math.sin(r) * (ry + s2 * .75 * o)); d.line([p(o0 * .95), p(o1)], fill=C["white"] if i % 3 == 1 else C["yellow"], width=max(3, round(s2 * .06)))
            for i, (im, x) in enumerate(words):
                p = seg(u, t2 + i * .11, t2 + i * .11 + .22)
                if p > 0: stick(bg, im, x, y2, mix(1.45, 1, e_out(p)), 0, a * min(1, p * 1.6))
            if ring:
                p = e_io(seg(u, t2 + .3, t2 + .75)); n = 44; R1, R2 = min(w2 * .62, W * .47), s2 * .70; d = ImageDraw.Draw(bg); tl = math.radians(-6)
                for j in range(int(n * p)):
                    pts = []
                    for e in (j, j + .62):
                        th = 2 * math.pi * e / n + u * .5; x, y = R1 * math.cos(th), R2 * math.sin(th); pts.append((cx + x * math.cos(tl) - y * math.sin(tl), y2 + s2 * .10 + x * math.sin(tl) + y * math.cos(tl)))
                    if a > .5: d.line(pts, fill=C["blue"], width=round(s2 * .10)); d.line(pts, fill=C["white"], width=round(s2 * .055))
        return draw

    if st == "tukhoa":  # câu trắng hiện từng từ, từ khoá nằm trong hộp xanh
        s = W * .062 * k; f = T.font(s); sp = f.getlength(" ") * 1.15; toks = []; hi = False
        for w in t["text"].replace("\n", " \n ").split(" "):
            if not w: continue
            if w == "\n": toks.append(None); continue
            on = hi or w.startswith("*"); hi = on and not w.rstrip(".,!?").endswith("*"); toks.append((w.replace("*", ""), on))
        lines, cur, cw = [], [], 0
        for tk in toks:
            l = f.getlength(tk[0]) if tk else 0
            if tk is None or (cur and cw + l > min(mw, W * .80)): lines.append((cur, cw - sp)); cur, cw = [], 0
            if tk: cur.append((tk, l)); cw += l + sp
        lines.append((cur, cw - sp)); items = []
        for r, (ln, lw) in enumerate(lines):
            x = cx - lw / 2
            for (w, on), l in ln: items.append((T.sprite(w, s, C["white"], shadow=0 if on else .95, box=(C["highlight"], .18) if on else None), x + l / 2, cy + (r - (len(lines) - 1) / 2) * s * 1.42)); x += l + sp
        per = min(.16, D * .5 / max(1, len(items)))

        def draw(bg, u):
            a = out(u)
            for i, (im, x, y) in enumerate(items):
                p = seg(u, i * per, i * per + .16)
                if p > 0: stick(bg, im, x, y + s * .25 * (1 - e_out(p)), 1, 0, a * p)
        return draw

    txt = t["text"]; s = T.fit(txt, W * (.082 if st == "hop" else .046) * k, mw * .88); im = T.sprite(txt, s, C["white"], shadow=0, box=(C["navy_box"], .16) if st == "hop" else (C["blue"], .16))

    def draw(bg, u): p = seg(u, 0, .28); stick(bg, im, cx, cy, e_back(p) if p < 1 else 1, 0, out(u) * min(1, p * 3))
    return draw


# ------------------------------------------------------------------ cảnh
def star(d, x, y, r, col): d.polygon([(x + r * (1 if i % 2 == 0 else .45) * math.sin(i * math.pi / 5), y - r * (1 if i % 2 == 0 else .45) * math.cos(i * math.pi / 5)) for i in range(10)], fill=col)


def panel(w, h, r, fill="#FFFFFF", line=None):
    """Thẻ bo góc có bóng mềm."""
    p = round(r * 1.2); im = Image.new("RGBA", (w + p * 2, h + p * 2), (0, 0, 0, 0)); sh = Image.new("L", im.size); ImageDraw.Draw(sh).rounded_rectangle((p, p + r * .25, p + w, p + h + r * .25), r, fill=70); sh = sh.filter(ImageFilter.GaussianBlur(r * .5)); im = Image.new("RGBA", im.size, (20, 40, 100, 255)); im.putalpha(sh); m = fx.rounded((w, h), r); im.paste(Image.new("RGBA", (w, h), fill), (p, p), m)
    if line: ImageDraw.Draw(im).rounded_rectangle((p, p, p + w - 1, p + h - 1), r, outline=line, width=max(2, round(r * .12)))
    return im


def product(path, box, outline=True):
    """Ảnh sản phẩm PNG tách nền, thêm viền trắng kiểu sticker."""
    im = Image.open(path).convert("RGBA"); bb = im.getchannel("A").getbbox(); im = im.crop(bb) if bb else im; k = min(box[0] / im.width, box[1] / im.height); im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS); p = round(box[0] * .07); o = Image.new("RGBA", (im.width + p * 2, im.height + p * 2), (0, 0, 0, 0)); al = Image.new("L", o.size); al.paste(im.getchannel("A"), (p, p)); sh = al.filter(ImageFilter.GaussianBlur(p * .5)).point(lambda v: int(v * .45)); dark = Image.new("RGBA", o.size, "#0A1E5A"); dark.putalpha(sh); o.alpha_composite(dark)
    if outline:
        ed = al.filter(ImageFilter.GaussianBlur(p * .16)).point(lambda v: 255 if v > 14 else 0).filter(ImageFilter.GaussianBlur(1)); w = Image.new("RGBA", o.size, "#FFFFFF"); w.putalpha(ed); o.alpha_composite(w)
    o.alpha_composite(im, (p, p)); return o


def make_scene(T, s, ctx):
    W, H = T.W, T.H; base, fps = ctx.base, ctx.fps; D = s["duration"]; lay = s.get("layout", "full"); srcs = s["src"] if isinstance(s["src"], list) else [s["src"]]; z0, z1 = s.get("zoom", [1.0, 1.05])
    load = lambda p, w, h: fx.Src(str(base / p), w, h, NS(fps=fps, bg="#FFFFFF", focus=s.get("focus", .5), src_in=s.get("in", 0), max_src=D + .6))
    P = product(base / s["product"], (W * (.62 if lay == "product" else .27), H * (.34 if lay == "product" else .2)), lay != "product") if s.get("product") else None

    if lay == "full":
        a = load(srcs[0], W, H); return lambda u: a.get(u, mix(z0, z1, u / D)).convert("RGBA")
    if lay == "split4":  # bốn cảnh, hiện lần lượt
        g = max(2, W // 180); hw, hh = (W - g) // 2, (H - g) // 2; a = [load(p, hw, hh) for p in srcs]

        def f(u):
            im = Image.new("RGBA", (W, H), "#FFFFFF")
            for i, q in enumerate(a[:4]):
                p = e_out(seg(u, i * .14, i * .14 + .28))
                if p > 0: im.paste(q.get(u, 1.25 - .2 * p), (i % 2 * (hw + g), i // 2 * (hh + g) + round((1 - p) * hh * .25)))
            return im
        return f
    if lay == "product":  # nền là cảnh trước làm mờ, sản phẩm bật lên
        a = load(srcs[0], W, H); tx = T.sprite(s.get("title", ""), T.fit(s.get("title", ""), W * .105, W * .8, True), C["white"], italic=True, shadow=.7) if s.get("title") else None

        def f(u):
            im = fx.blurred(a.get(u), W * .05 * e_out(seg(u, 0, .25)) + 1, .95).convert("RGBA"); p = seg(u, .12, .5); stick(im, P, W / 2, H * .47, e_back(p) + .015 * math.sin(u * 3), 5 * math.sin(u * 2.2) * .5, min(1, p * 3))
            if tx: q = seg(u, 0, .25); stick(im, tx, W * .5 - P.width * .22, H * .47 - P.height * .60, e_back(q), -10, min(1, q * 3))
            return im
        return f
    if lay == "review":  # thẻ đánh giá thật của khách xếp quanh người nói
        a = load(srcs[0], W, H); cards = []; spots = [(.27, .16, -4), (.73, .20, 4), (.66, .56, 3), (.30, .68, -3)]
        for r, (x, y, g) in zip(s["reviews"], spots):
            w, h = round(W * .50), round(W * .27); c = panel(w, h, W * .03, line=C["blue"]); d = ImageDraw.Draw(c); o = round(W * .03 * 1.2) + W * .03
            for i in range(int(r.get("stars", 5))): star(d, o + W * .012 + i * W * .032, o + W * .008, W * .013, C["yellow"])
            d.text((o, o + W * .028), r["name"], font=T.font(W * .027), fill=C["navy"]); y0 = o + W * .070; line = ""; fo = T.font(W * .0245)
            for word in r["text"].split() + [None]:
                if word is None or fo.getlength(line + word) > w - W * .06:
                    d.text((o, y0), line.strip(), font=fo, fill="#33415F"); y0 += W * .035; line = ""
                    if word is None or y0 > h: break
                line += word + " "
            cards.append((c, x * W, y * H, g))

        def f(u):
            im = a.get(u, mix(z0, z1, u / D)).convert("RGBA")
            for i, (c, x, y, g) in enumerate(cards): p = seg(u, .15 + i * .32, .5 + i * .32); stick(im, c, x, y, e_back(p), g + 1.2 * math.sin(u * 2 + i), min(1, p * 3))
            return im
        return f
    # card: nền xanh nhạt kẻ ô, khung video bo góc, tên sản phẩm hai màu, danh sách tích
    cw, ch = round(W * .5), round(H * .5); a = [load(p, cw, ch) for p in srcs]; m = fx.rounded((cw, ch), W * .045); bg = Image.new("RGBA", (W, H), C["paper"]); d = ImageDraw.Draw(bg); grid = round(W / 9)
    for x in range(grid // 2, W, grid): d.line((x, 0, x, H), fill="#DCE6F5", width=1)
    for y in range(grid // 2, H, grid): d.line((0, y, W, y), fill="#DCE6F5", width=1)
    sh = panel(cw, ch, W * .045); items = s.get("items", []); fi = T.font(W * .042); bh = round(W * (.05 + .078 * len(items))); bw = round(min(W * .86, max([fi.getlength(i) for i in items] or [0]) + W * .19)); box = panel(bw, bh, W * .03); ti = []
    if s.get("title"):
        ws = s["title"].split(" "); head, tail = (" ".join(ws[:-1]), ws[-1]) if len(ws) > 1 else (ws[0], ""); sz = T.fit(s["title"], W * .105, W * .84); f0 = T.font(sz); full = f0.getlength(s["title"]); x = W / 2 - full / 2
        for w, c, st in ((head, C["navy"], x), (tail, C["blue_mid"], x + f0.getlength(head + " "))):
            if w: ti.append((T.sprite(w, sz, c, shadow=0), st + f0.getlength(w) / 2))
    cy = H * .38; step = min(.8, max(.25, (D - 1.0) / max(1, len(items))))

    def f(u):
        im = bg.copy(); p = e_back(seg(u, 0, .4)); i = min(len(a) - 1, int(u / D * len(a))); v = a[i].get(u, 1.0 + .06 * u / D).convert("RGBA"); v.putalpha(m); c = sh.copy(); o = (sh.width - cw) // 2; c.paste(v, (o, o), m); stick(im, c, W / 2, cy + H * .06 * (1 - p), .85 + .15 * p, 0, min(1, seg(u, 0, .2)))
        if P: q = seg(u, .35, .7); stick(im, P, W * .70, cy + ch * .36, e_back(q), 5, min(1, q * 3))
        y = cy + ch / 2
        if items:
            q = e_back(seg(u, .25, .55)); by = y + bh * .30; stick(im, box, W / 2, by, .8 + .2 * q, 0, seg(u, .25, .4)); dr = ImageDraw.Draw(im); x0 = W / 2 - bw / 2 + W * .055
            for j, it in enumerate(items):
                r = seg(u, .5 + j * step, .75 + j * step)
                if r <= 0: continue
                yy = by - bh / 2 + W * .064 + j * W * .078; rr = W * .021 * e_back(r); dr.ellipse((x0 - rr, yy - rr, x0 + rr, yy + rr), fill=C["blue_mid"]); dr.line([(x0 - rr * .45, yy), (x0 - rr * .1, yy + rr * .38), (x0 + rr * .5, yy - rr * .4)], fill="#FFFFFF", width=max(2, round(W * .006)))
                n = max(1, round(len(it) * e_out(r))); dr.text((x0 + W * .045, yy), it[:n], font=fi, fill=C["navy"], anchor="lm")
            y = by + bh / 2
        for j, (im2, x) in enumerate(ti): q = seg(u, .2 + j * .16, .45 + j * .16); stick(im, im2, x, y + H * .05 + H * .02 * (1 - e_out(q)), 1, 0, q)
        return im
    return f


# ------------------------------------------------------------------ spec
def load_spec(path, draft=False):
    p = Path(path).resolve()
    if not p.exists(): fx_die(f"không thấy {path}")
    try: s = json.loads(p.read_text("utf-8"))
    except json.JSONDecodeError as e: fx_die(f"{p.name} dòng {e.lineno}: {e.msg}")
    W, H = s.get("size", [1080, 1920]); s["W"], s["H"] = (W // 4 * 2, H // 4 * 2) if draft else (W, H); s["fps"] = s.get("fps", 30); s["base"] = p.parent; err, warn = [], []; t = 0.0
    need_file = lambda f, w: err.append(f"{w}: không thấy {f}") if not (p.parent / f).exists() else None
    for i, c in enumerate(s.get("scenes", []), 1):
        w = f"cảnh {i}"; bad = set(c) - SC_KEYS
        if bad: err.append(f"{w}: khoá lạ {', '.join(sorted(bad))}")
        if "src" not in c or not c.get("duration"): err.append(f"{w}: thiếu src hoặc duration"); continue
        lay = c.get("layout", "full"); n = c["src"] if isinstance(c["src"], list) else [c["src"]]
        if lay not in LAYOUTS: err.append(f"{w}: layout phải là {'/'.join(sorted(LAYOUTS))}")
        if c.get("into", "cut") not in INTO: err.append(f"{w}: into phải là {'/'.join(sorted(INTO))}")
        for f in n: need_file(f, w)
        if lay == "split4" and len(n) != 4: err.append(f"{w}: split4 cần đúng 4 src")
        if lay == "product" and not c.get("product"): err.append(f"{w}: thiếu product (PNG tách nền)")
        if c.get("product"): need_file(c["product"], w)
        if lay == "review":
            if not c.get("reviews"): err.append(f"{w}: thiếu reviews")
            for r in c.get("reviews", []):
                if not r.get("name") or not r.get("text"): err.append(f"{w}: mỗi review cần name và text")
            warn.append(f"{w}: đánh giá phải là của khách thật và được phép dùng")
        if len(c.get("items", [])) > 4: warn.append(f"{w}: {len(c['items'])} ý, nên tối đa 4")
        if c["duration"] > 5 and lay == "full": warn.append(f"{w}: đứng {c['duration']:.1f}s, page thường đổi hình sau 2-4 giây - chèn cảnh minh hoạ hoặc đổi cỡ khung")
        c["t0"] = t; t += c["duration"]
    s["dur"] = t
    if not s.get("scenes"): err.append("chưa có scenes")
    for i, x in enumerate(s.get("texts", []), 1):
        w = f"chữ {i}"; bad = set(x) - TXT_KEYS
        if bad: err.append(f"{w}: khoá lạ {', '.join(sorted(bad))}")
        if x.get("style") not in STYLES: err.append(f"{w}: style phải là {'/'.join(sorted(STYLES))}"); continue
        pair = x["style"] in ("gia", "sale", "trainghiem")
        if pair and not (x.get("small") or x.get("big")): err.append(f"{w}: cần small và/ hoặc big"); continue
        if not pair and not x.get("text"): err.append(f"{w}: thiếu text"); continue
        if "start" not in x or not x.get("duration"): err.append(f"{w}: thiếu start hoặc duration"); continue
        if x["start"] + x["duration"] > t + .04: err.append(f"{w}: kết thúc {x['start'] + x['duration']:.2f}s, video chỉ {t:.2f}s")
        if x["duration"] < 1: warn.append(f"{w}: chỉ {x['duration']:.1f}s, khó đọc kịp")
        if not .10 <= x.get("y", .62) <= .80: warn.append(f"{w}: y={x['y']} ngoài vùng an toàn 0.10-0.80")
        if pair and (len(x.get("small", "")) > 22 or len(x.get("big", "")) > 14): warn.append(f"{w}: chữ dài, nên small tối đa 22 và big tối đa 14 ký tự")
        if not pair and len(x["text"]) > 60: warn.append(f"{w}: {len(x['text'])} ký tự, nên cắt dưới 60")
    tx = [x for x in s.get("texts", []) if "start" in x and x.get("duration")]
    if tx and min(x["start"] for x in tx) > 1: warn.append("giây đầu chưa có chữ: page đặt chữ lớn ngay từ đầu")
    for i, a in enumerate(tx):
        for b in tx[i + 1:]:
            if a["start"] < b["start"] + b["duration"] - .05 and b["start"] < a["start"] + a["duration"] - .05 and abs(a.get("y", .62) - b.get("y", .62)) < .13 and abs(a.get("x", .5) - b.get("x", .5)) < .3: warn.append(f"chữ \"{a.get('big') or a.get('text') or a.get('small')}\" và \"{b.get('big') or b.get('text') or b.get('small')}\" trùng giờ, sát nhau")
    for k in ("music", "voice"):
        if s.get(k): need_file(s[k], k)
    for a in s.get("audio", []): need_file(a.get("src", "?"), "audio")
    if not err:
        s["T"] = Type(s, p.parent, s["W"], s["H"])
        if not s["T"].brand: warn.append(f"CHƯA dùng font thương hiệu (đang tạm {Path(s['T'].bold).name}): bỏ Montserrat-ExtraBold.ttf và Montserrat-ExtraBoldItalic.ttf vào assets/fonts/ hoặc khai báo \"font\"")
    for m in warn: print("  cảnh báo:", m)
    for m in err: print("  LỖI:", m)
    if err: sys.exit(1)
    print(f"Ổn: {len(s['scenes'])} cảnh, {len(s.get('texts', []))} chữ, {t:.2f}s, trung bình {t / len(s['scenes']):.1f}s mỗi cảnh"); return s


def composer(s):
    T, W, H = s["T"], s["W"], s["H"]; ctx = NS(base=s["base"], fps=s["fps"]); sc = [(c, make_scene(T, c, ctx)) for c in s["scenes"]]; tx = [(t, make_text(T, t)) for t in s.get("texts", [])]

    def at(t):
        i = max(k for k, (c, _) in enumerate(sc) if c["t0"] <= t + 1e-6); c, f = sc[i]; u = t - c["t0"]; im = f(min(u, c["duration"])); into = c.get("into", "cut"); nxt = sc[i + 1][0].get("into", "cut") if i + 1 < len(sc) else "cut"; left = c["duration"] - u
        if i and into == "blur" and u < .18: p = 1 - e_out(u / .18); im = fx.blurred(fx.cam(im.convert("RGB"), W, H, 1 + .18 * p), W * .05 * p + 1).convert("RGBA")
        if i and into == "zoom" and u < .2: im = fx.cam(im.convert("RGB"), W, H, 1 + .35 * (1 - e_out(u / .2))).convert("RGBA")
        if i and into == "push" and u < .26:
            p = e_io(u / .26); pc, pf = sc[i - 1]; o = Image.new("RGBA", (W, H)); prev = pf(pc["duration"] - 1 / s["fps"]); x = round(W * (1 - p)); o.paste(prev, (x - W, 0)); o.paste(im, (x, 0)); im = o
        if nxt == "blur" and left < .12: p = 1 - left / .12; im = fx.blurred(fx.cam(im.convert("RGB"), W, H, 1 + .10 * p), W * .04 * p + 1).convert("RGBA")
        for x, dr in tx:
            if x["start"] <= t < x["start"] + x["duration"]: dr(im, t - x["start"])
        return im.convert("RGB")
    return at


def has_audio(p): return bool(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", str(p)], capture_output=True, text=True).stdout.strip())


def audio_args(s):
    """Tiếng gốc của cảnh + lời đọc + nhạc nền + tiếng động."""
    inp, flt, n, D = [], [], 1, s["dur"]; b = s["base"]; tr = []
    for c in s["scenes"]:
        src = c["src"] if isinstance(c["src"], str) else None; v = c.get("volume", 0 if s.get("voice") else 1)
        if src and v and Path(src).suffix.lower() not in fx.IMG and c.get("layout", "full") in ("full", "review") and has_audio(b / src): tr.append((b / src, c.get("in", 0), c["duration"], c["t0"], v, .03))
    if s.get("voice"): tr.append((b / s["voice"], 0, D, 0, 1, 0))
    if s.get("music"): tr.append((b / s["music"], s.get("music_in", 0), D, 0, s.get("music_volume", .14 if tr else .8), .6))
    for a in s.get("audio", []): tr.append((b / a["src"], a.get("in", 0), a.get("duration", D), a.get("start", 0), a.get("volume", .5), 0))
    for p, i0, d, t0, v, fd in tr:
        d = min(d, D - t0); inp += ["-ss", str(i0), "-t", f"{d:.3f}", "-i", str(p)]; fade = f",afade=t=in:d={min(fd, .05)},afade=t=out:st={max(0, d - fd):.3f}:d={fd}" if fd else ""; flt.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,volume={v}{fade},adelay={int(t0 * 1000)}:all=1[a{n}]"); n += 1
    if not tr: return [], []
    return inp, ["-filter_complex", ";".join(flt) + ";" + "".join(f"[a{i}]" for i in range(1, n)) + f"amix=inputs={n - 1}:normalize=0:duration=longest,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,apad[a]", "-map", "0:v", "-map", "[a]", "-c:a", "aac", "-b:a", "192k", "-t", f"{D:.3f}"]


def with_tmp(fn):
    fx.TMP = tempfile.mkdtemp(prefix="comfy-")
    try: return fn()
    finally: shutil.rmtree(fx.TMP, ignore_errors=True)


def cmd_sheet(a):
    s = load_spec(a.spec, True)

    def go():
        at = composer(s); ts = [float(x) for x in a.at.split(",")] if a.at else [s["dur"] * (i + .5) / a.frames for i in range(a.frames)]; w = 240; h = round(w * s["H"] / s["W"]); S = Image.new("RGB", (min(7, len(ts)) * (w + 4), math.ceil(len(ts) / 7) * (h + 4)), "#777777")
        for i, t in enumerate(ts): S.paste(at(min(t, s["dur"] - .02)).resize((w, h), Image.LANCZOS), (i % 7 * (w + 4) + 2, i // 7 * (h + 4) + 2))
        S.save(a.out, quality=90); print("Bảng xem:", a.out)
    with_tmp(go)


def encode(out, W, H, fps, frames, pix, vargs, inp=(), tail=()):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", pix, "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", *inp, *tail, *vargs, str(out)], stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        for f in frames: p.stdin.write(f.tobytes())
        p.stdin.close()
    except (BrokenPipeError, OSError): pass
    e = p.stderr.read().decode("utf8", "replace")
    if p.wait(): fx_die("ffmpeg: " + e[-400:])


H264 = ["-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart"]


def job_gate(start, video=None, skip=None):
    """Có job.md ở thư mục này hoặc trên nó (tối đa 4 cấp) thì phải qua cổng soat.py của skill video-editing."""
    import subprocess
    here = Path(start).resolve()
    job = next((d / "job.md" for d in [here, *here.parents][:5] if (d / "job.md").is_file()), None)
    tool = Path(__file__).resolve().parents[2] / "video-editing" / "scripts" / "soat.py"
    if not job or "```soat" not in job.read_text("utf-8", "replace"):
        return print("  lưu ý: không có job.md, không qua cổng soát")
    if skip:
        return print(f"  BỎ QUA CỔNG SOÁT, lý do: {skip}")
    if not tool.is_file():
        sys.exit(f"LỖI: có {job} nhưng thiếu skill video-editing (soat.py)")
    if video == "":
        sys.exit("LỖI: thêm --duyet VIDEO.mp4 (bản đã soát và đã nghe) để qua cổng gửi")
    sys.stdout.flush()
    cmd = ["gui", str(job), str(video)] if video else ["truoc", str(job)]
    if subprocess.run([sys.executable, str(tool), *cmd]).returncode:
        sys.exit("DỪNG: chưa qua cổng soát. Sửa LỖI ở trên; chỉ dùng --bo-cong \"lý do\" khi người dùng đồng ý.")


def cmd_build(a):
    s = load_spec(a.spec, a.draft)
    if not a.draft: job_gate(s["base"], skip=a.bo_cong)

    def go():
        at = composer(s); inp, tail = audio_args(s); n = round(s["dur"] * s["fps"]); encode(a.out, s["W"], s["H"], s["fps"], (at(i / s["fps"]) for i in range(n)), "rgb24", H264, inp, tail); print(f"Đã dựng: {a.out} ({s['W']}x{s['H']}, {s['dur']:.2f}s{'' if tail else ', không có tiếng'})")
    with_tmp(go)


def cmd_capcut(a):
    """Cảnh thường giữ clip gốc; bố cục đặc biệt dựng thành MP4; mỗi chữ là một MOV trong suốt."""
    s = load_spec(a.spec); d = Path(a.dir).resolve(); d.mkdir(parents=True, exist_ok=True); fps, W, H = s["fps"], s["W"], s["H"]

    def go():
        sc, ov, ctx = [], [], NS(base=s["base"], fps=fps)
        for i, c in enumerate(s["scenes"], 1):
            if c.get("layout", "full") == "full": sc.append({"src": str((s["base"] / (c["src"] if isinstance(c["src"], str) else c["src"][0])).resolve()), "in": c.get("in", 0), "duration": c["duration"], "zoom": c.get("zoom", [1, 1.05]), "volume": c.get("volume", 0 if s.get("voice") else 1)})
            else:
                f = make_scene(s["T"], c, ctx); o = d / f"canh{i}.mp4"; encode(o, W, H, fps, (f(k / fps).convert("RGB") for k in range(round(c["duration"] * fps) + 2)), "rgb24", H264); sc.append({"src": str(o), "duration": c["duration"], "volume": 0})
                if c.get("layout") == "review" and isinstance(c["src"], str) and has_audio(s["base"] / c["src"]): print(f"  lưu ý: cảnh {i} (review) mất tiếng gốc, thêm lại tiếng trong CapCut")
        for i, t in enumerate(s.get("texts", []), 1):
            dr = make_text(s["T"], t); o = d / f"chu{i}.mov"

            def fr():
                for k in range(round(t["duration"] * fps)): im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr(im, k / fps); yield im.convert("RGBa")  # CapCut đọc .mov theo màu nhân sẵn alpha
            encode(o, W, H, fps, fr(), "rgba", ["-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", "-alpha_bits", "16", "-vendor", "apl0"]); ov.append({"src": str(o), "start": t["start"], "duration": t["duration"]})
        au = [{"src": str((s["base"] / s[k]).resolve()), "volume": v} for k, v in (("voice", 1), ("music", s.get("music_volume", .14))) if s.get(k)] + [{**x, "src": str((s["base"] / x["src"]).resolve())} for x in s.get("audio", [])]
        out = d / "capcut.json"; out.write_text(json.dumps({"name": s.get("name", Path(a.spec).stem), "size": [W, H], "fps": fps, "scenes": sc, "overlays": ov, "audio": au}, ensure_ascii=False, indent=1), "utf-8"); print(f"Đã xuất {len(ov)} lớp chữ. Tiếp: python capkit.py build \"{out}\"")
    with_tmp(go)


def main():
    for x in (sys.stdout, sys.stderr): x.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Dựng video dọc theo phong cách iComfy"); sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("check"); p.add_argument("spec"); p.set_defaults(fn=lambda a: load_spec(a.spec))
    p = sub.add_parser("sheet"); p.add_argument("spec"); p.add_argument("--out", required=True); p.add_argument("--frames", type=int, default=14); p.add_argument("--at", help="các giây, ví dụ 0.5,1.2,3"); p.set_defaults(fn=cmd_sheet)
    p = sub.add_parser("build"); p.add_argument("spec"); p.add_argument("--out", required=True); p.add_argument("--draft", action="store_true", help="bản nháp nửa cỡ, không cần qua cổng soát"); p.add_argument("--bo-cong", metavar="LY_DO", help="bỏ qua cổng soát job.md, chỉ khi người dùng đồng ý"); p.set_defaults(fn=cmd_build)
    p = sub.add_parser("capcut"); p.add_argument("spec"); p.add_argument("--dir", required=True); p.set_defaults(fn=cmd_capcut)
    a = ap.parse_args(); a.fn(a)


if __name__ == "__main__": main()
