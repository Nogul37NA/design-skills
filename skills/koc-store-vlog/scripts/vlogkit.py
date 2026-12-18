#!/usr/bin/env python3
"""vlogkit.py - dựng video dọc kiểu KOC đi sắm tại cửa hàng: cảnh quay tay + khung facecam bo góc + chữ nhỏ ghi chú.

    python vlogkit.py mau clip-mau.mp4 --dir mau                 # phân tích clip mẫu: bảng khung theo giây, điểm cắt, âm lượng
    python vlogkit.py check spec.json                            # soát spec: vùng an toàn, tốc độ đọc, móc mở đầu, khai báo quảng cáo
    python vlogkit.py sheet spec.json --out xem.jpg              # bảng khung hình của bản dựng, xem trước
    python vlogkit.py build spec.json --out video.mp4            # dựng MP4 có tiếng (--draft: nửa độ phân giải)
    python vlogkit.py capcut spec.json --out capcut.json         # spec cho capkit.py: chữ CapCut sửa được, facecam là lớp hình

Cần: Python 3.9+, Pillow, numpy, ffmpeg và skill video-effects nằm cạnh skill này.
"""
import argparse, json, math, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
from types import SimpleNamespace as NS
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "video-effects" / "scripts")); sys.dont_write_bytecode = True
try:
    import fxkit as fx
except ImportError:
    sys.exit("Thiếu skill video-effects: đặt thư mục video-effects cạnh koc-store-vlog")
from PIL import Image, ImageDraw, ImageFilter, ImageFont

STYLE = json.loads((HERE.parent / "assets" / "style.json").read_text("utf-8"))
C = STYLE["colors"]
STYLES = {"tieude", "ghichu", "gia", "sticker", "diachi"}
INTO = {"cut", "blur", "whip"}
SC_KEYS = {"src", "in", "duration", "zoom", "focus", "into", "volume", "pip", "note"}
PIP_KEYS = {"src", "in", "x", "y", "w", "ratio", "round", "volume", "focus"}
TXT_KEYS = {"style", "text", "small", "big", "lead", "name", "price", "note", "src", "start", "duration", "x", "y", "size", "nen", "w"}
SPEC_KEYS = {"name", "size", "fps", "font", "scenes", "texts", "music", "music_in", "music_volume", "audio", "quangcao", "W", "H", "base", "dur", "T"}
die = fx.die
mix, seg, e_out, e_back, clamp = fx.mix, fx.seg, fx.e_out, fx.e_back, fx.clamp
READ_CPS = 15  # ký tự mỗi giây người xem đọc kịp, chữ tiếng Việt trên điện thoại


# ------------------------------------------------------------------ font
FALLBACK = {
    "sans": ["C:/Windows/Fonts/segoeui.ttf", "/System/Library/Fonts/Supplemental/Arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"],
    "bold": ["C:/Windows/Fonts/segoeuib.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"],
    "serif": ["C:/Windows/Fonts/georgiai.ttf", "/System/Library/Fonts/Supplemental/Georgia Italic.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"],
}
WANT = {"sans": "BeVietnamPro-Medium.ttf", "bold": "BeVietnamPro-Bold.ttf", "serif": "PlayfairDisplay-Italic.ttf"}


def find_fonts(spec, base):
    """{khoá: (đường dẫn, có phải font chọn sẵn không)}. Thứ tự: spec "font" -> assets/fonts -> font hệ thống."""
    got, user = {}, spec.get("font") or {}
    local = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft/Windows/Fonts"
    for k, name in WANT.items():
        if k in user:
            p = (base / user[k]).resolve()
            if not p.exists(): die(f"không thấy font {p}")
            got[k] = (str(p), True); continue
        hit = next((d / name for d in (HERE.parent / "assets" / "fonts", local, Path("C:/Windows/Fonts"), Path.home() / "Library/Fonts", Path.home() / ".fonts") if (d / name).exists()), None)
        if hit: got[k] = (str(hit), True); continue
        sysf = next((p for p in FALLBACK[k] if Path(p).exists()), None)
        if not sysf: die(f"không có font cho {k}: bỏ {name} vào assets/fonts/")
        got[k] = (sysf, False)
    return got


class Type:
    def __init__(self, spec, base, W, H):
        self.files = find_fonts(spec, base); self.W, self.H = W, H
        self.fake_italic = "italic" not in Path(self.files["serif"][0]).name.lower() and not self.files["serif"][0].lower().endswith("i.ttf")

    def font(self, key, size): return ImageFont.truetype(self.files[key][0], max(8, round(size)))

    def fallback(self): return [WANT[k] for k, (_, ok) in self.files.items() if not ok]


def run_img(T, text, key, size, fill):
    """Một đoạn chữ cùng font thành ảnh trong suốt; trả (ảnh, đường chân chữ tính từ mép trên)."""
    f = T.font(key, size); asc, desc = f.getmetrics(); pad = math.ceil(size * .12); w = math.ceil(f.getlength(text))
    im = Image.new("RGBA", (w + pad * 2, asc + desc + pad * 2), (0, 0, 0, 0)); ImageDraw.Draw(im).text((pad, pad), text, font=f, fill=fill)
    if key == "serif" and T.fake_italic:  # font hệ thống không có nghiêng: nghiêng giả 12 độ
        k = .21; im = im.transform((im.width + round(k * im.height), im.height), Image.AFFINE, (1, k, -k * im.height, 0, 1, 0), Image.BICUBIC)
    return im, pad + asc


def pin_img(size, color):
    """Ghim địa điểm vẽ tay, cao bằng cỡ chữ."""
    s = 4; h = round(size * 1.05) * s; w = round(h * .72); im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = w / 2
    d.ellipse((0, 0, w - 1, w - 1), fill=color); d.polygon([(w * .12, r * 1.35), (w * .88, r * 1.35), (r, h - 1)], fill=color); q = r * .42; d.ellipse((r - q, r - q, r + q, r + q), fill="#FFFFFF")
    im = im.resize((w // s, h // s), Image.LANCZOS); return im, round(im.height * .80)


def block(lines, gap, shadow=.6, pill=None):
    """Ghép nhiều dòng, mỗi dòng nhiều đoạn (ảnh, chân chữ), căn giữa; bóng mềm, có thể có nền bo tròn."""
    rows = []
    for ln in lines:
        base = max(b for _, b in ln); below = max(im.height - b for im, b in ln); rows.append((ln, base, below, sum(im.width for im, _ in ln)))
    W = max(r[3] for r in rows); Hh = sum(r[1] + r[2] for r in rows) + gap * (len(rows) - 1); m = round(gap * 1.6)
    im = Image.new("RGBA", (W + m * 2, Hh + m * 2), (0, 0, 0, 0)); y = m
    for ln, base, below, w in rows:
        x = m + (W - w) // 2
        for r, b in ln: im.alpha_composite(r, (x, y + base - b)); x += r.width
        y += base + below + gap
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    if pill:
        col, a = pill; bb = im.getchannel("A").getbbox() or (0, 0, im.width, im.height); p = gap * .9
        bx = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(bx).rounded_rectangle((bb[0] - p, bb[1] - p * .7, bb[2] + p, bb[3] + p * .7), radius=gap * 1.4, fill=Image.new("RGB", (1, 1), col).getpixel((0, 0)) + (round(255 * a),)); out.alpha_composite(bx)
    if shadow:
        sh = Image.new("RGBA", im.size, C["shadow"]); sh.putalpha(im.getchannel("A").filter(ImageFilter.GaussianBlur(max(1, gap * .45))).point(lambda v: int(v * shadow))); out.alpha_composite(sh, (0, max(1, round(gap * .12))))
    out.alpha_composite(im); return out


def stick(bg, im, cx, cy, scale=1.0, rot=0.0, alpha=1.0):
    if alpha <= .01 or scale <= .01: return
    if abs(scale - 1) > .002: im = im.resize((max(1, round(im.width * scale)), max(1, round(im.height * scale))), Image.BILINEAR)
    if abs(rot) > .05: im = im.rotate(-rot, Image.BICUBIC, expand=True)
    if alpha < 1: im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    x, y = round(cx - im.width / 2), round(cy - im.height / 2)
    if x < bg.width and y < bg.height and x + im.width > 0 and y + im.height > 0: bg.alpha_composite(im, (max(x, 0), max(y, 0)), (max(-x, 0), max(-y, 0)))


def bright_under(bg, im, cx, cy):
    """Nền dưới cụm chữ sáng tới đâu: (độ sáng trung bình 0-1, tỉ lệ điểm rất sáng)."""
    x0, y0 = max(0, round(cx - im.width / 2)), max(0, round(cy - im.height / 2)); box = bg.crop((x0, y0, min(bg.width, x0 + im.width), min(bg.height, y0 + im.height))).convert("L")
    h = box.histogram(); n = max(1, sum(h)); return sum(i * v for i, v in enumerate(h)) / n / 255, sum(h[200:]) / n


# ------------------------------------------------------------------ chữ
def default_y(st): return {"tieude": .29, "ghichu": .21, "gia": .21, "sticker": .30, "diachi": .37}[st]


def text_lines(T, t):
    """Các dòng của một cụm chữ (để vẽ và để đo), cỡ chữ tính theo bề ngang khung."""
    W = T.W; k = t.get("size", 1.0); s = W * STYLE["sizes"]["ghichu"] * k; st = t["style"]; col = C["text"]
    if st in ("ghichu", "sticker"):
        return [[run_img(T, ln, "sans", s, col)] for ln in t.get("text", "").split("\n") if ln.strip()], s
    if st == "diachi":
        return [[pin_img(s, C["pin"]), run_img(T, "  " + t["text"], "sans", s, col)]], s
    if st == "gia":
        first = ([run_img(T, t["lead"] + "  ", "sans", s, col)] if t.get("lead") else []) + ([run_img(T, t["name"], "serif", s * 1.12, col)] if t.get("name") else [])
        rows = [first] if first else []
        if t.get("price"): rows.append([run_img(T, t["price"], "bold", s * 1.25, col)])
        if t.get("note"): rows.append([run_img(T, t["note"], "sans", s, col)])
        return rows, s
    return [], s


def make_text(T, t, notes):
    """Trả về draw(khung RGBA, u): vẽ cụm chữ ở giây u tính từ lúc nó hiện."""
    W, H = T.W, T.H; st, D = t["style"], t["duration"]; cx, cy = t.get("x", .5) * W, t.get("y", default_y(st)) * H

    def out(u): return 1 - seg(u, D - .15, D)

    if st == "tieude":  # dòng nhỏ không chân ở trên, tên nơi đến nghiêng có chân rất lớn, xanh nhạt
        k = t.get("size", 1.0); s1 = W * STYLE["sizes"]["ghichu"] * k; s2 = W * STYLE["sizes"]["tieude"] * k
        f2 = T.font("serif", s2); s2 = min(s2, s2 * W * .86 / max(1, f2.getlength(t.get("big", ""))))
        A = block([[run_img(T, t["small"], "sans", s1, C["text"])]], round(s1 * .3)) if t.get("small") else None
        B = block([[run_img(T, t["big"], "serif", s2, C["title"])]], round(s2 * .12), .75) if t.get("big") else None
        ya = cy - (B.height * .42 if B else 0); yb = cy + (A.height * .18 if A else 0)

        def draw(bg, u):
            a = out(u)
            if A: p = seg(u, 0, .3); stick(bg, A, cx, ya + s1 * .3 * (1 - e_out(p)), 1, 0, a * p)
            if B: p = seg(u, .15, .6); stick(bg, B, cx, yb, mix(1.12, 1, e_out(p)), 0, a * p)
        return draw

    if st == "sticker":  # ảnh dán bật lên rồi lắc nhẹ, chữ ghi chú ở trên
        S = None
        if t.get("src"):
            S = Image.open(T.base / t["src"]).convert("RGBA"); bb = S.getchannel("A").getbbox(); S = S.crop(bb) if bb else S; w = W * t.get("w", .26); S = S.resize((round(w), max(1, round(S.height * w / S.width))), Image.LANCZOS)
        rows, s = text_lines(T, t); L = block(rows, round(s * .32)) if rows else None
        ys = cy + (L.height * .5 if L else 0); yl = cy - (S.height * .5 if S else 0)

        def draw(bg, u):
            a = out(u)
            if L: p = seg(u, 0, .18); stick(bg, L, cx, yl, 1, 0, a * p)
            if S: p = seg(u, .08, .42); stick(bg, S, cx, ys, e_back(p), 4 * math.sin(u * 5.5) * seg(u, .4, .7), a * min(1, p * 3))
        return draw

    rows, s = text_lines(T, t); gap = round(s * .32); plain = block(rows, gap); boxed = block(rows, gap, .5, (C["pill"], STYLE["pill_alpha"])); mode = t.get("nen", "auto"); pick = {}

    def draw(bg, u):
        if "im" not in pick:  # chọn nền chữ một lần, theo khung hình đầu tiên chữ hiện ra
            lum, hot = bright_under(bg, plain, cx, cy); need = lum > .66 or hot > .35
            pick["im"] = boxed if mode is True or (mode == "auto" and need) else plain
            if mode == "auto" and need: notes.append(f"\"{((t.get('text') or t.get('name') or '').replace(chr(10), ' ') or t.get('name') or t.get('price') or '')[:28]}\": nền sáng ({lum:.0%}), đã thêm nền tối mờ cho đọc được")
            if mode is False and need: notes.append(f"\"{(t.get('text') or '')[:28]}\": nền sáng ({lum:.0%}) mà tắt nền chữ, chữ trắng khó đọc")
        p = seg(u, 0, .18); stick(bg, pick["im"], cx, cy + s * .25 * (1 - e_out(p)), 1, 0, out(u) * p)
    return draw


# ------------------------------------------------------------------ cảnh
def pip_geom(T, p):
    W, H = T.W, T.H; d = STYLE["pip"]; w = round(W * p.get("w", d["w"])); h = round(w / p.get("ratio", d["ratio"])); w -= w % 2; h -= h % 2
    return w, h, p.get("x", d["x"]) * W, p.get("y", d["y"]) * H


def pip_frame(w, h, r):
    """Mặt nạ bo góc và bóng mềm cho khung facecam."""
    m = fx.rounded((w, h), r); o = round(r * 1.2); sh = Image.new("L", (w + o * 2, h + o * 2)); sh.paste(m.point(lambda v: v * .45), (o, o + round(r * .2))); sh = sh.filter(ImageFilter.GaussianBlur(r * .45))
    base = Image.new("RGBA", sh.size, C["shadow"]); base.putalpha(sh); return m, base, o


def make_scene(T, c, ctx, prev_pip):
    W, H = T.W, T.H; D = c["duration"]; z0, z1 = c.get("zoom", [1.0, 1.04])
    load = lambda p, w, h, i0, foc: fx.Src(str(ctx.base / p), w, h, NS(fps=ctx.fps, bg="#000000", focus=foc, src_in=i0, max_src=D + .6))
    a = load(c["src"], W, H, c.get("in", 0), c.get("focus", .5)); P = c.get("pip")
    if not P: return lambda u: a.get(u, mix(z0, z1, u / D)).convert("RGBA")
    w, h, px, py = pip_geom(T, P); r = w * P.get("round", STYLE["pip"]["round"]); b = load(P["src"], w, h, P.get("in", 0), P.get("focus", .35)); m, sh, o = pip_frame(w, h, r); pop = not prev_pip

    def f(u):
        im = a.get(u, mix(z0, z1, u / D)).convert("RGBA"); card = sh.copy(); v = b.get(u).convert("RGBA"); v.putalpha(m); card.alpha_composite(v, (o, o))
        p = seg(u, 0, .3) if pop else 1; stick(im, card, px, py, e_back(p) if pop else 1, 0, min(1, p * 3)); return im
    return f


# ------------------------------------------------------------------ spec
def load_spec(path, draft=False, quiet=False):
    p = Path(path).resolve()
    if not p.exists(): die(f"không thấy {path}")
    try: s = json.loads(p.read_text("utf-8"))
    except json.JSONDecodeError as e: die(f"{p.name} dòng {e.lineno}: {e.msg}")
    W, H = s.get("size", [1080, 1920]); s["W"], s["H"] = (W // 4 * 2, H // 4 * 2) if draft else (W, H); s["fps"] = s.get("fps", 30); s["base"] = p.parent; err, warn = [], []; t = 0.0
    need = lambda f, w: err.append(f"{w}: không thấy {f}") if not (p.parent / f).exists() else None
    bad = set(s) - SPEC_KEYS
    if bad: err.append(f"khoá lạ ở ngoài cùng: {', '.join(sorted(bad))}")
    pd = STYLE["pip"]; pip_boxes = []
    for i, c in enumerate(s.get("scenes", []), 1):
        w = f"cảnh {i}"; bad = set(c) - SC_KEYS
        if bad: err.append(f"{w}: khoá lạ {', '.join(sorted(bad))}")
        if "src" not in c or not c.get("duration"): err.append(f"{w}: thiếu src hoặc duration"); continue
        need(c["src"], w)
        if c.get("into", "cut") not in INTO: err.append(f"{w}: into phải là {'/'.join(sorted(INTO))}")
        P = c.get("pip")
        if P:
            bad = set(P) - PIP_KEYS
            if bad: err.append(f"{w}: pip có khoá lạ {', '.join(sorted(bad))}")
            if not P.get("src"): err.append(f"{w}: pip thiếu src")
            else: need(P["src"], w + " pip")
            pw = P.get("w", pd["w"]); ph = pw / P.get("ratio", pd["ratio"]) * W / H; x, y = P.get("x", pd["x"]), P.get("y", pd["y"])
            pip_boxes.append((t, t + c["duration"], x - pw / 2, y - ph / 2, x + pw / 2, y + ph / 2))
            if x + pw / 2 > .86 and .45 < y + ph / 2: warn.append(f"{w}: facecam lấn cột nút bên phải của TikTok (x > 0.86)")
        if c["duration"] > 6 and not P: warn.append(f"{w}: đứng {c['duration']:.1f}s không đổi hình: cắt xen cận cảnh tay, sản phẩm hoặc đổi cỡ khung")
        c["t0"] = t; t += c["duration"]
    s["dur"] = t
    if not s.get("scenes"): err.append("chưa có scenes")
    for i, x in enumerate(s.get("texts", []), 1):
        w = f"chữ {i}"; bad = set(x) - TXT_KEYS
        if bad: err.append(f"{w}: khoá lạ {', '.join(sorted(bad))}")
        st = x.get("style")
        if st not in STYLES: err.append(f"{w}: style phải là {'/'.join(sorted(STYLES))}"); continue
        if st == "tieude" and not x.get("big"): err.append(f"{w}: tieude cần big"); continue
        if st == "gia" and not (x.get("price") or x.get("name")): err.append(f"{w}: gia cần price hoặc name"); continue
        if st in ("ghichu", "diachi") and not x.get("text"): err.append(f"{w}: thiếu text"); continue
        if st == "sticker" and not (x.get("src") or x.get("text")): err.append(f"{w}: sticker cần src và/ hoặc text"); continue
        if x.get("src"): need(x["src"], w)
        if "start" not in x or not x.get("duration"): err.append(f"{w}: thiếu start hoặc duration"); continue
        if x["start"] + x["duration"] > t + .04: err.append(f"{w}: kết thúc {x['start'] + x['duration']:.2f}s, video chỉ {t:.2f}s")
        y = x.get("y", default_y(st))
        if not .10 <= y <= .78: warn.append(f"{w}: y={y} ngoài vùng an toàn 0.10-0.78 (thanh trên và chú thích dưới của TikTok che)")
        chars = len(re.sub(r"\s+", " ", " ".join(str(x.get(k, "")) for k in ("small", "big", "text", "lead", "name", "price", "note"))).strip())
        if chars / x["duration"] > READ_CPS: warn.append(f"{w}: {chars} ký tự trong {x['duration']:.1f}s, cần ít nhất {chars / READ_CPS:.1f}s để đọc kịp")
        if x.get("text") and (x["text"].count("\n") > 1 or max(len(l) for l in x["text"].split("\n")) > 38): warn.append(f"{w}: tối đa 2 dòng, mỗi dòng dưới 38 ký tự - chia thành hai cụm")
        for b in pip_boxes:
            if b[0] < x["start"] + x["duration"] and x["start"] < b[1] and b[2] - .02 < x.get("x", .5) < b[4] + .02 and b[3] - .03 < y < b[5] + .03 and st != "sticker":
                warn.append(f"{w}: nằm đè lên khung facecam"); break
    tx = [x for x in s.get("texts", []) if "start" in x and x.get("duration")]
    if not any(x["start"] < 1.5 for x in tx) and not s.get("scenes", [{}])[0].get("pip"): warn.append("1,5 giây đầu chưa có chữ hay facecam: cần một câu móc (vấn đề của người mua) ngay từ đầu")
    if not any(x["style"] == "tieude" and x["start"] < 6 for x in tx): warn.append("chưa có tieude trong 6 giây đầu: người xem chưa biết đang ở cửa hàng nào")
    if not any(x["style"] == "diachi" for x in tx): warn.append("chưa có diachi: video dắt khách đến cửa hàng phải có địa chỉ ở cuối")
    elif not any(x["style"] == "diachi" and x["start"] + x["duration"] > t - 1 for x in tx): warn.append("diachi không còn trên hình ở giây cuối")
    if "quangcao" not in s: warn.append("chưa khai báo \"quangcao\": true/false. Video được trả tiền phải ghi rõ là quảng cáo (bật nhãn nội dung thương hiệu trên TikTok)")
    for i, a in enumerate(tx):
        for b in tx[i + 1:]:
            if a["start"] < b["start"] + b["duration"] - .05 and b["start"] < a["start"] + a["duration"] - .05 and abs(a.get("y", default_y(a["style"])) - b.get("y", default_y(b["style"]))) < .08 and a["style"] != "sticker" and b["style"] != "sticker":
                warn.append(f"chữ {tx.index(a) + 1} và {tx.index(b) + 1} trùng giờ, chồng lên nhau")
    for k in ("music",):
        if s.get(k): need(s[k], k)
    for a in s.get("audio", []): need(a.get("src", "?"), "audio")
    if not err:
        s["T"] = Type(s, p.parent, s["W"], s["H"]); s["T"].base = p.parent
        miss = s["T"].fallback()
        if miss: warn.append(f"đang dùng font tạm cho {', '.join(miss)}: bỏ các tệp đó vào assets/fonts/ (xem DOC-TOI.txt) hoặc khai báo \"font\"")
    if not quiet:
        for m in warn: print("  cảnh báo:", m)
    for m in err: print("  LỖI:", m)
    if err: sys.exit(1)
    if not quiet: print(f"Ổn: {len(s['scenes'])} cảnh, {len(s.get('texts', []))} chữ, {t:.2f}s, trung bình {t / len(s['scenes']):.1f}s mỗi cảnh")
    return s


def composer(s):
    T, W, H = s["T"], s["W"], s["H"]; ctx = NS(base=s["base"], fps=s["fps"]); sc, prev = [], None
    for c in s["scenes"]: sc.append((c, make_scene(T, c, ctx, prev))); prev = c.get("pip")
    notes = []; tx = [(t, make_text(T, t, notes)) for t in s.get("texts", [])]

    def at(t):
        i = max(k for k, (c, _) in enumerate(sc) if c["t0"] <= t + 1e-6); c, f = sc[i]; u = t - c["t0"]; im = f(min(u, c["duration"])); into = c.get("into", "cut")
        if i and into == "blur" and u < .16: p = 1 - e_out(u / .16); im = fx.blurred(im.convert("RGB"), W * .04 * p + 1).convert("RGBA")
        if i and into == "whip" and u < .2:  # lia máy: nhoè ngang, khung trượt
            p = 1 - e_out(u / .2); small = im.convert("RGB").resize((max(2, W // 8), H // 8)).filter(ImageFilter.BoxBlur(1 + 6 * p)); im = fx.cam(small.resize((W, H), Image.BILINEAR), W, H, 1 + .08 * p, 0, -.25 * p, 0).convert("RGBA")
        for x, dr in tx:
            if x["start"] <= t < x["start"] + x["duration"]: dr(im, t - x["start"])
        return im.convert("RGB")
    at.notes = notes; return at


def show_notes(at):
    for m in dict.fromkeys(at.notes): print("  lưu ý:", m)


# ------------------------------------------------------------------ tiếng
def has_audio(p): return bool(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", str(p)], capture_output=True, text=True).stdout.strip())


def audio_args(s):
    """Tiếng gốc của cảnh và của facecam + nhạc nền + tiếng động, chuẩn hoá -14 LUFS."""
    inp, flt, n, D, b, tr = [], [], 1, s["dur"], s["base"], []
    for c in s["scenes"]:
        P = c.get("pip"); pv = P.get("volume", 1) if P else 0; pip_has = P and pv and has_audio(b / P["src"]); v = c.get("volume", .0 if pip_has else 1)
        if v and Path(c["src"]).suffix.lower() not in fx.IMG and has_audio(b / c["src"]): tr.append((b / c["src"], c.get("in", 0), c["duration"], c["t0"], v, .03))
        if pip_has: tr.append((b / P["src"], P.get("in", 0), c["duration"], c["t0"], pv, .03))
    if s.get("music"): tr.append((b / s["music"], s.get("music_in", 0), D, 0, s.get("music_volume", .08 if tr else .8), .8))
    for a in s.get("audio", []): tr.append((b / a["src"], a.get("in", 0), a.get("duration", D), a.get("start", 0), a.get("volume", .5), 0))
    for p, i0, d, t0, v, fd in tr:
        d = min(d, D - t0); inp += ["-ss", str(i0), "-t", f"{d:.3f}", "-i", str(p)]; fade = f",afade=t=in:d={min(fd, .05)},afade=t=out:st={max(0, d - fd):.3f}:d={fd}" if fd else ""
        flt.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,volume={v}{fade},adelay={int(t0 * 1000)}:all=1[a{n}]"); n += 1
    if not tr: return [], []
    return inp, ["-filter_complex", ";".join(flt) + ";" + "".join(f"[a{i}]" for i in range(1, n)) + f"amix=inputs={n - 1}:normalize=0:duration=longest,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,apad[a]", "-map", "0:v", "-map", "[a]", "-c:a", "aac", "-b:a", "192k", "-t", f"{D:.3f}"]


# ------------------------------------------------------------------ lệnh
def with_tmp(fn):
    fx.TMP = tempfile.mkdtemp(prefix="vlog-")
    try: return fn()
    finally: shutil.rmtree(fx.TMP, ignore_errors=True)


def encode(out, W, H, fps, frames, inp=(), tail=()):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", *inp, *tail, "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        for f in frames: p.stdin.write(f.tobytes())
        p.stdin.close()
    except (BrokenPipeError, OSError): pass
    e = p.stderr.read().decode("utf8", "replace")
    if p.wait(): die("ffmpeg: " + e[-400:])


def job_gate(start, skip=None):
    """Có job.md ở thư mục này hoặc trên nó (tối đa 4 cấp) thì phải qua cổng soat.py của skill video-editing."""
    here = Path(start).resolve(); job = next((d / "job.md" for d in [here, *here.parents][:5] if (d / "job.md").is_file()), None)
    tool = HERE.parents[1] / "video-editing" / "scripts" / "soat.py"
    if not job or "```soat" not in job.read_text("utf-8", "replace"): return print("  lưu ý: không có job.md, không qua cổng soát")
    if skip: return print(f"  BỎ QUA CỔNG SOÁT, lý do: {skip}")
    if not tool.is_file(): sys.exit(f"LỖI: có {job} nhưng thiếu skill video-editing (soat.py)")
    sys.stdout.flush()
    if subprocess.run([sys.executable, str(tool), "truoc", str(job)]).returncode: sys.exit("DỪNG: chưa qua cổng soát. Sửa LỖI ở trên; chỉ dùng --bo-cong \"lý do\" khi người dùng đồng ý.")


def cmd_sheet(a):
    s = load_spec(a.spec, True)

    def go():
        at = composer(s); ts = [float(x) for x in a.at.split(",")] if a.at else [s["dur"] * (i + .5) / a.frames for i in range(a.frames)]; w = 240; h = round(w * s["H"] / s["W"]); cols = min(7, len(ts))
        S = Image.new("RGB", (cols * (w + 4), math.ceil(len(ts) / cols) * (h + 4)), "#777777"); d = ImageDraw.Draw(S); f = s["T"].font("bold", 18)
        for i, t in enumerate(ts):
            x, y = i % cols * (w + 4) + 2, i // cols * (h + 4) + 2; S.paste(at(min(t, s["dur"] - .02)).resize((w, h), Image.LANCZOS), (x, y)); d.text((x + 6, y + 4), f"{t:.1f}s", font=f, fill="#FFE14D", stroke_width=2, stroke_fill="#000000")
        S.save(a.out, quality=90); show_notes(at); print("Bảng xem:", a.out)
    with_tmp(go)


def cmd_build(a):
    s = load_spec(a.spec, a.draft)
    if not a.draft: job_gate(s["base"], a.bo_cong)

    def go():
        at = composer(s); inp, tail = audio_args(s); n = round(s["dur"] * s["fps"]); encode(a.out, s["W"], s["H"], s["fps"], (at(i / s["fps"]) for i in range(n)), inp, tail)
        show_notes(at); print(f"Đã dựng: {a.out} ({s['W']}x{s['H']}, {s['dur']:.2f}s{'' if tail else ', không có tiếng'})")
    with_tmp(go)


def cmd_capcut(a):
    """Spec cho capkit.py của capcut-draft: cảnh là clip gốc, facecam và ảnh dán là lớp hình, chữ là chữ CapCut sửa được."""
    s = load_spec(a.spec, quiet=True); W, b = s["W"], s["base"]; ab = lambda f: str((b / f).resolve()); T = s["T"]; fonts = {k: v[0] for k, v in T.files.items() if v[1]}
    unit = lambda px, key: round(px / (6.7 * W / 1080), 1)  # 1 đơn vị CapCut = 6,7px ở khung rộng 1080 (Segoe UI); font khác: đo và ghi font_unit
    sc, ov, tx = [], [], []
    for c in s["scenes"]:
        P = c.get("pip"); v = c.get("volume", 0 if P and P.get("volume", 1) else 1)
        sc.append({"src": ab(c["src"]), "in": c.get("in", 0), "duration": c["duration"], "zoom": c.get("zoom", [1.0, 1.04]), "volume": v})
        if P:
            w, h, px, py = pip_geom(T, P); ov.append({"src": ab(P["src"]), "in": P.get("in", 0), "start": c["t0"], "duration": c["duration"], "x": px / W, "y": py / s["H"], "scale": round(w / W, 3), "volume": P.get("volume", 1)})
    for t in s.get("texts", []):
        st = t["style"]; k = t.get("size", 1.0); y = t.get("y", default_y(st)); base = {"start": t["start"], "duration": t["duration"], "x": t.get("x", .5), "color": C["text"], "stroke": None}
        small = unit(W * STYLE["sizes"]["ghichu"] * k, "sans"); boxed = {"bg": C["pill"], "bg_alpha": STYLE["pill_alpha"]} if t.get("nen") is True else {}
        add = lambda text, yy, size, font=None, color=None: tx.append({**base, **boxed, "text": text, "y": round(yy, 3), "size": size, **({"font": font} if font else {}), **({"color": color} if color else {})})
        if st == "tieude":
            if t.get("small"): add(t["small"], y - .055, small, fonts.get("sans"))
            add(t["big"], y + .015, unit(W * STYLE["sizes"]["tieude"] * k, "serif"), fonts.get("serif"), C["title"])
        elif st == "gia":
            rows = [x for x in (" ".join(v for v in (t.get("lead"), t.get("name")) if v), t.get("price"), t.get("note")) if x]
            add("\n".join(rows), y, small, fonts.get("sans"))
        elif st == "diachi": add("📍 " + t["text"], y, small, fonts.get("sans"))
        else:
            if t.get("text"): add(t["text"], y - (.06 if st == "sticker" and t.get("src") else 0), small, fonts.get("sans"))
            if st == "sticker" and t.get("src"): ov.append({"src": ab(t["src"]), "start": t["start"], "duration": t["duration"], "x": t.get("x", .5), "y": y + .03, "scale": t.get("w", .26)})
    au = ([{"src": ab(s["music"]), "volume": s.get("music_volume", .08)}] if s.get("music") else []) + [{**x, "src": ab(x["src"])} for x in s.get("audio", [])]
    out = Path(a.out); out.write_text(json.dumps({"name": s.get("name", Path(a.spec).stem), "size": [s["W"], s["H"]], "fps": s["fps"], "scenes": sc, "overlays": ov, "texts": tx, "audio": au}, ensure_ascii=False, indent=1), "utf-8")
    print(f"Đã viết {out}: {len(sc)} cảnh, {len(ov)} lớp hình, {len(tx)} chữ CapCut.")
    print("  Trong CapCut: thêm Mặt nạ chữ nhật bo góc cho lớp facecam; chữ tiêu đề và giá không còn hai font trên một dòng.")
    print(f"  Tiếp: python ../capcut-draft/scripts/capkit.py build \"{out}\"")


def cmd_mau(a):
    """Phân tích clip mẫu: bảng khung theo từng giây, điểm cắt cảnh, nhịp, âm lượng. Chỉ để học cách dựng."""
    src = Path(a.video).resolve(); d = Path(a.dir); d.mkdir(parents=True, exist_ok=True)
    if not src.exists(): die(f"không thấy {a.video}")
    if not shutil.which("ffmpeg"): die("chưa cài ffmpeg")
    pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=width,height,codec_type", "-of", "json", str(src)], capture_output=True, text=True).stdout or "{}")
    dur = float(pr.get("format", {}).get("duration", 0)); vs = next((x for x in pr.get("streams", []) if x.get("codec_type") == "video"), {})
    log = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(src), "-an", "-vf", f"scale=270:-2,select='gt(scene,{a.nguong})',showinfo", "-f", "null", "-"], capture_output=True, text=True).stderr
    cuts = [round(float(x), 2) for x in re.findall(r"pts_time:([0-9.]+)", log)]
    lu = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(src), "-vn", "-af", "ebur128=framelog=quiet", "-f", "null", "-"], capture_output=True, text=True).stderr
    I = re.findall(r"I:\s+(-?[0-9.]+) LUFS", lu); lufs = float(I[-1]) if I else None
    tmp = Path(tempfile.mkdtemp(prefix="mau-"))
    try:
        subprocess.run(["ffmpeg", "-v", "error", "-i", str(src), "-vf", "fps=1,scale=270:-2", str(tmp / "%04d.jpg")], check=True)
        fr = sorted(tmp.glob("*.jpg")); per = 16; f = ImageFont.truetype(next(p for p in FALLBACK["bold"] if Path(p).exists()), 26) if any(Path(p).exists() for p in FALLBACK["bold"]) else ImageFont.load_default(); sheets = []
        for k in range(0, len(fr), per):
            ims = [Image.open(p).convert("RGB") for p in fr[k:k + per]]; w, h = ims[0].size; S = Image.new("RGB", (8 * w, math.ceil(len(ims) / 8) * h), "#000000"); dr = ImageDraw.Draw(S)
            for i, im in enumerate(ims):
                x, y = i % 8 * w, i // 8 * h; S.paste(im, (x, y)); sec = k + i; mark = " cắt" if any(sec <= c < sec + 1 for c in cuts) else ""
                dr.text((x + 6, y + 4), f"{sec}s{mark}", font=f, fill="#FFE14D", stroke_width=3, stroke_fill="#000000")
            o = d / f"khung-{k // per + 1:02d}.jpg"; S.save(o, quality=88); sheets.append(o.name)
    finally: shutil.rmtree(tmp, ignore_errors=True)
    shots = [b - a_ for a_, b in zip([0] + cuts, cuts + [dur])]
    rep = {"video": src.name, "giay": round(dur, 2), "khung": [vs.get("width"), vs.get("height")], "so_lan_cat": len(cuts), "diem_cat": cuts,
           "canh_tb_giay": round(dur / (len(cuts) + 1), 2) if dur else None, "canh_dai_nhat_giay": round(max(shots), 2) if shots else None, "canh_dau_giay": round(shots[0], 2) if shots else None, "lufs": lufs, "bang_khung": sheets}
    (d / "mau.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1), "utf-8")
    print(f"{src.name}: {dur:.1f}s, {vs.get('width')}x{vs.get('height')}, {len(cuts)} lần cắt, trung bình {rep['canh_tb_giay']}s/cảnh, cảnh dài nhất {rep['canh_dai_nhat_giay']}s, âm lượng {lufs} LUFS")
    if lufs is not None and lufs < -16: print("  lưu ý: nhỏ hơn mức -14 LUFS hay dùng trên TikTok/ Reels")
    print(f"  Bảng khung ({len(sheets)} tệp, 'cắt' = giây có cắt cảnh) và mau.json trong {d}. Mở từng bảng ra xem, ghi nhận xét theo references/danh-gia.md.")


def main():
    for x in (sys.stdout, sys.stderr): x.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Dựng video dọc kiểu KOC đi sắm tại cửa hàng"); sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("mau", help="phân tích clip mẫu"); p.add_argument("video"); p.add_argument("--dir", required=True); p.add_argument("--nguong", type=float, default=.3, help="độ nhạy dò cắt cảnh, 0.2-0.4"); p.set_defaults(fn=cmd_mau)
    p = sub.add_parser("check"); p.add_argument("spec"); p.set_defaults(fn=lambda a: load_spec(a.spec))
    p = sub.add_parser("sheet"); p.add_argument("spec"); p.add_argument("--out", required=True); p.add_argument("--frames", type=int, default=14); p.add_argument("--at", help="các giây, ví dụ 0.5,1.2,3"); p.set_defaults(fn=cmd_sheet)
    p = sub.add_parser("build"); p.add_argument("spec"); p.add_argument("--out", required=True); p.add_argument("--draft", action="store_true", help="bản nháp nửa cỡ, không qua cổng soát"); p.add_argument("--bo-cong", metavar="LY_DO", help="bỏ qua cổng soát job.md, chỉ khi người dùng đồng ý"); p.set_defaults(fn=cmd_build)
    p = sub.add_parser("capcut"); p.add_argument("spec"); p.add_argument("--out", required=True); p.set_defaults(fn=cmd_capcut)
    a = ap.parse_args(); a.fn(a)


if __name__ == "__main__": main()
