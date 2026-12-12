"""textile.py - công cụ thiết kế thời trang và họa tiết vải (chỉ thư viện chuẩn; PNG/PDF cần Edge + `pip install playwright`).

  py textile.py repeat   print.json --out out [--png]     # họa tiết lặp: thẳng/ so le dọc (half-drop)/ so le ngang (brick)/ đối xứng
                                                         # -> tile.svg (khối lặp sản xuất, đúng mm) + preview.svg + colorways.html
  py textile.py techpack style.json --out out [--pdf]     # tech pack A4 ngang: bìa + hình phẳng, bảng thông số nhảy cỡ,
                                                         # BOM, phối màu, thành phần sợi, bảo quản, nhãn; lint
  py textile.py fabric   --gsm 180                         # đổi g/m² <-> oz/yd², ước khối lượng và mét vải:
                         [--width 150 --area 1.2 --qty 100 --efficiency 0.8 --shrink 4]

Đơn vị: họa tiết theo mm; thông số may theo cm. Mã thoát techpack: 1 nếu có LỖI.
"""
import argparse
import html
import json
import math
import pathlib
import re
import sys

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

HERE = pathlib.Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets"
esc = html.escape


def _launch_browser(pw, **kw):
    """Mở Chromium qua Playwright: Edge -> Chrome -> Chromium của Playwright.
    Đặt biến DESIGN_BROWSER=<đường dẫn tới chrome/msedge/chromium> để chỉ định trình duyệt."""
    import os
    exe = os.environ.get("DESIGN_BROWSER")
    tries = ([{"executable_path": exe}] if exe else []) + [{"channel": "msedge"}, {"channel": "chrome"}, {}]
    err = None
    for t in tries:
        try:
            return pw.chromium.launch(**t, **kw)
        except Exception as e:  # thử trình duyệt kế tiếp
            err = e
    raise RuntimeError("Không mở được trình duyệt (Edge/Chrome/Chromium). Cài Edge hoặc Chrome, "
                       "hoặc chạy: python -m playwright install chromium, hoặc đặt DESIGN_BROWSER.\n" + str(err))


def vn(x, d=0):
    s = f"{x:,.{d}f}".replace(",", "§").replace(".", ",").replace("§", ".")
    return s


def num(x):
    """Tối đa 2 chữ số thập phân, bỏ số 0 thừa, kiểu Việt (17,25; 18,5; 54)."""
    s = vn(round(x + 1e-9, 2), 2)
    return s.rstrip("0").rstrip(",") if "," in s else s


def lum(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


# =============================================================== repeat
def load_motif(path, k):
    """Đọc SVG họa tiết -> (symbol, tỉ lệ cao/rộng)."""
    t = pathlib.Path(path).read_text(encoding="utf-8")
    m = re.search(r'viewBox="([\d.\-\s]+)"', t)
    vb = [float(v) for v in m.group(1).split()] if m else [0, 0, 100, 100]
    body = re.sub(r"(?s)^.*?<svg[^>]*>", "", t)
    body = re.sub(r"(?s)</svg>\s*$", "", body)
    body = re.sub(r"(?s)<title>.*?</title>|<desc>.*?</desc>", "", body)
    return f'<symbol id="m{k}" viewBox="{" ".join(map(str, vb))}" overflow="visible">{body}</symbol>', vb[3] / vb[2]


def lattice(kind, W, H):
    """Khối lặp thẳng (bw, bh) và hàm vị trí ô (i, j) -> (x, y) cùng cờ lật."""
    if kind == "half-drop":
        return 2 * W, H, lambda i, j: (i * W, j * H + (H / 2 if i % 2 else 0), 1, 1)
    if kind == "brick":
        return W, 2 * H, lambda i, j: (i * W + (W / 2 if j % 2 else 0), j * H, 1, 1)
    if kind == "mirror":
        return 2 * W, 2 * H, lambda i, j: (i * W, j * H, -1 if i % 2 else 1, -1 if j % 2 else 1)
    return W, H, lambda i, j: (i * W, j * H, 1, 1)


def build_tile(spec, base, colors=None):
    W, H = spec["tile"]
    kind = spec.get("type", "straight")
    bw, bh, pos = lattice(kind, W, H)
    defs, uses = [], []
    for k, m in enumerate(spec.get("motifs", [])):
        sym, ar = load_motif(base / m["src"], k)
        defs.append(sym)
        mw = m.get("w", W * 0.4)
        mh = mw * ar
        for i in range(-2, int(bw / W) + 3):
            for j in range(-2, int(bh / H) + 3):
                ox, oy, fx, fy = pos(i, j)
                # ô gốc (0,0) có kích thước W x H; trong ô lật thì vị trí họa tiết lật theo
                lx = m["x"] if fx == 1 else W - m["x"]
                ly = m["y"] if fy == 1 else H - m["y"]
                cx, cy = ox + lx, oy + ly
                if cx + mw < -1 or cx - mw > bw + 1 or cy + mh < -1 or cy - mh > bh + 1:
                    continue
                tr = f"translate({cx:.3f} {cy:.3f}) scale({fx} {fy}) rotate({m.get('rot', 0)}) scale({-1 if m.get('flip') else 1} 1)"
                uses.append(f'<use href="#m{k}" x="{-mw / 2:.3f}" y="{-mh / 2:.3f}" width="{mw:.3f}" height="{mh:.3f}" transform="{tr}"/>')
    pal = spec.get("palette", [])
    ground = spec.get("ground", pal[0] if pal else "#FFFFFF")
    inner = (f'<defs>{"".join(defs)}<clipPath id="blk"><rect width="{bw}" height="{bh}"/></clipPath></defs>'
             f'<rect width="{bw}" height="{bh}" fill="{ground}"/><g clip-path="url(#blk)">{"".join(uses)}</g>')
    if colors:
        inner = recolor(inner, pal, colors)
    return inner, bw, bh


def recolor(svg, base, new):
    # thay qua mã tạm để tránh thay dây chuyền (A->B rồi B->C)
    for k, b in enumerate(base):
        svg = re.sub(re.escape(b), f"@@{k}@@", svg, flags=re.I)
    for k, n in enumerate(new):
        svg = svg.replace(f"@@{k}@@", n)
    return svg


def used_colors(svg):
    return sorted({c.upper() for c in re.findall(r"#[0-9a-fA-F]{6}\b", svg)})


def cmd_repeat(a):
    p = pathlib.Path(a.spec)
    spec = json.loads(p.read_text(encoding="utf-8"))
    base = p.resolve().parent
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    inner, bw, bh = build_tile(spec, base)
    W, H = spec["tile"]
    kind = spec.get("type", "straight")
    pal = [c.upper() for c in spec.get("palette", [])]
    cols = used_colors(inner)
    extra = [c for c in cols if c not in pal]
    tile = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{bw}mm" height="{bh}mm" viewBox="0 0 {bw} {bh}">'
            f'<title>{esc(spec.get("name", "Họa tiết"))} - khối lặp {num(bw)} x {num(bh)} mm ({kind})</title>{inner}</svg>')
    (out / "tile.svg").write_text(tile, encoding="utf-8")
    nx, ny = spec.get("preview", [3, 3]) if isinstance(spec.get("preview"), list) else (3, 3)
    pw, ph = bw * nx, bh * ny
    marks = ""
    if a.marks or spec.get("marks", True):
        marks = (f'<rect width="{bw}" height="{bh}" fill="none" stroke="#E4572E" stroke-width="{max(bw, bh) / 300:.2f}" stroke-dasharray="{bw / 40:.1f} {bw / 60:.1f}"/>')
    prev = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {pw} {ph}" width="{pw}mm" height="{ph}mm">'
            f'<defs><pattern id="rep" width="{bw}" height="{bh}" patternUnits="userSpaceOnUse">{inner}</pattern></defs>'
            f'<rect width="{pw}" height="{ph}" fill="url(#rep)"/>{marks}</svg>')
    (out / "preview.svg").write_text(prev, encoding="utf-8")
    print(f"Khối lặp {num(bw)} x {num(bh)} mm ({kind}; ô gốc {num(W)} x {num(H)} mm) -> {out / 'tile.svg'}")
    print(f"Xem thử {nx} x {ny} khối ({num(pw)} x {num(ph)} mm) -> {out / 'preview.svg'}")
    print(f"Số màu: {len(cols)} ({', '.join(cols)})" + ("  - in lưới/ in trục: mỗi màu một khuôn/ trục" if cols else ""))
    if extra:
        print(f"CẢNH BÁO: màu ngoài bảng 'palette' (không đổi được theo phối màu): {', '.join(extra)}")
    ws = spec.get("fabric_width")
    if ws:
        r = ws * 10 / bw
        print(f"Khổ vải {ws} cm = {vn(r, 2)} khối ngang" + ("" if abs(r - round(r)) < 0.02 else " - lẻ khối: mép vải cắt ngang họa tiết; cân nhắc chỉnh bề rộng khối là ước của khổ in"))
    # phối màu
    cws = spec.get("colorways", [])
    cards = []
    for cw in [{"name": spec.get("palette_name", "Gốc"), "colors": spec.get("palette", [])}] + cws:
        c = cw["colors"]
        if len(c) != len(pal):
            print(f"LỖI: phối màu '{cw['name']}' có {len(c)} màu, cần {len(pal)}")
            continue
        n = len(cards)
        inn = recolor(inner, pal, c)
        inn = (inn.replace('id="blk"', f'id="blk{n}"').replace("url(#blk)", f"url(#blk{n})")
               .replace('id="m', f'id="c{n}m').replace('href="#m', f'href="#c{n}m'))
        sw = "".join(f'<i style="background:{x}" title="{x}"></i>' for x in c)
        ratio = contrast(c[0], c[1]) if len(c) > 1 else 0
        cards.append(f'<figure><svg viewBox="0 0 {bw * 2} {bh * 2}"><defs><pattern id="p{n}" width="{bw}" height="{bh}" patternUnits="userSpaceOnUse">'
                     f'{inn}</pattern></defs><rect width="{bw * 2}" height="{bh * 2}" fill="url(#p{n})"/></svg>'
                     f'<figcaption><b>{esc(cw["name"])}</b><span class="sw">{sw}</span><small>{" · ".join(c)} · nền/ màu chính {vn(ratio, 1)}:1</small></figcaption></figure>')
    fonts = (ASSETS / "fonts" / "fonts.css").resolve().as_uri()
    doc = f"""<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><title>Phối màu - {esc(spec.get('name', ''))}</title>
<link rel="stylesheet" href="{fonts}"><style>
body{{margin:0;font-family:'Be Vietnam Pro',sans-serif;background:#F4F1EA;color:#1F2328}}.page{{padding:36px;width:1400px;box-sizing:border-box}}
h1{{font-family:'Playfair Display',serif;font-weight:500;font-size:34px;margin:0}}.sub{{color:#5B636E;margin:4px 0 22px}}
.g{{display:grid;grid-template-columns:repeat({min(4, max(1, len(cards)))},1fr);gap:22px}}figure{{margin:0;background:#fff;padding:10px;border-radius:6px;box-shadow:0 1px 3px #0001}}
figure svg{{width:100%;display:block;aspect-ratio:{bw}/{bh}}}figcaption{{margin-top:8px;font-size:13px}}figcaption small{{display:block;color:#5B636E;margin-top:4px;font-size:11px}}
.sw{{float:right}}.sw i{{display:inline-block;width:16px;height:16px;border-radius:3px;margin-left:3px;border:1px solid #0002}}
</style></head><body><div class="page"><h1>{esc(spec.get('name', 'Họa tiết'))}</h1>
<div class="sub">Khối lặp {num(bw)} × {num(bh)} mm · {esc({'straight': 'lặp thẳng', 'half-drop': 'so le dọc (half-drop)', 'brick': 'so le ngang (brick)', 'mirror': 'đối xứng gương'}.get(kind, kind))} · {len(pal)} màu · {len(cards)} phối màu</div>
<div class="g">{''.join(cards)}</div></div></body></html>"""
    (out / "colorways.html").write_text(doc, encoding="utf-8")
    print(f"Phối màu: {len(cards)} -> {out / 'colorways.html'}")
    if a.png:
        shoot(out / "colorways.html", out / "colorways.png", ".page")
        wrap = out / "_preview.html"
        sized = prev.replace(f'width="{pw}mm" height="{ph}mm"', f'width="1200" height="{1200 * ph / pw:.0f}"')
        wrap.write_text('<!DOCTYPE html><html><body style="margin:0">' + sized + "</body></html>", encoding="utf-8")
        shoot(wrap, out / "preview.png", "svg")
        wrap.unlink()
    return 0


# =============================================================== playwright
def browser(p):
    try:
        return _launch_browser(p, args=["--allow-file-access-from-files"])
    except Exception:
        return p.chromium.launch(args=["--allow-file-access-from-files"])


def shoot(src, out, selector):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        raise SystemExit("Cần: py -m pip install playwright")
    with sync_playwright() as p:
        b = browser(p)
        pg = b.new_page(viewport={"width": 1400, "height": 900})
        pg.goto(src.resolve().as_uri())
        pg.wait_for_timeout(500)
        pg.locator(selector).first.screenshot(path=str(out))
        b.close()
    print("PNG:", out)


# =============================================================== techpack
CARE_SYM = {  # ký hiệu bảo quản vẽ giản lược (tham khảo hệ ký hiệu ISO 3758) + mô tả chữ
    "wash30": ("tub", "30", "Giặt máy 30 °C"), "wash40": ("tub", "40", "Giặt máy 40 °C"), "hand": ("tub", "hand", "Giặt tay"),
    "nowash": ("tub", "x", "Không giặt"), "nobleach": ("tri", "x", "Không dùng chất tẩy"), "bleach": ("tri", "", "Được dùng chất tẩy"),
    "notumble": ("sq", "x", "Không sấy máy"), "tumblelow": ("sq", "1", "Sấy máy nhiệt thấp"), "lineshade": ("sq", "line", "Phơi treo trong bóng râm"),
    "flatdry": ("sq", "flat", "Phơi phẳng"), "iron1": ("iron", "1", "Là nhiệt thấp (110 °C)"), "iron2": ("iron", "2", "Là nhiệt vừa (150 °C)"),
    "noiron": ("iron", "x", "Không là"), "dryclean": ("circ", "P", "Giặt khô chuyên nghiệp"), "nodryclean": ("circ", "x", "Không giặt khô"),
}


def care_svg(code, size=34):
    shape, mark, _ = CARE_SYM[code]
    s = 'stroke="#1F2328" stroke-width="3" fill="none" stroke-linejoin="round"'
    o = f'<svg viewBox="0 0 60 60" width="{size}" height="{size}">'
    if shape == "tub":
        o += f'<path d="M6 18L12 50H48L54 18" {s}/><path d="M6 18Q15 26 22 18T38 18T54 18" {s}/>'
        if mark == "hand":
            o += f'<path d="M24 34c0-6 12-6 12 0v8" {s}/>'
        elif mark and mark != "x":
            o += f'<text x="30" y="44" font-size="14" text-anchor="middle" font-family="Be Vietnam Pro" font-weight="600">{mark}</text>'
    elif shape == "tri":
        o += f'<path d="M30 8L56 52H4Z" {s}/>'
    elif shape == "sq":
        o += f'<rect x="8" y="8" width="44" height="44" {s}/>'
        if mark in ("1", "x"):
            o += f'<circle cx="30" cy="30" r="15" {s}/>' + ('<circle cx="30" cy="30" r="3" fill="#1F2328"/>' if mark == "1" else "")
        elif mark == "line":
            o += f'<path d="M24 14V46M32 14V46M8 20L20 8" {s}/>'
        elif mark == "flat":
            o += f'<path d="M16 30H44" {s}/>'
    elif shape == "iron":
        o += f'<path d="M8 46H52L48 22Q46 14 36 14H20V22H40" {s}/><path d="M8 46Q8 30 22 26H48" {s}/>'
        if mark in ("1", "2"):
            o += "".join(f'<circle cx="{30 + (k - (int(mark) - 1) / 2) * 9:.0f}" cy="37" r="3" fill="#1F2328"/>' for k in range(int(mark)))
    elif shape == "circ":
        o += f'<circle cx="30" cy="30" r="22" {s}/>'
        if mark not in ("x",):
            o += f'<text x="30" y="36" font-size="18" text-anchor="middle" font-family="Be Vietnam Pro" font-weight="600">{mark}</text>'
    if mark == "x":
        o += '<path d="M8 8L52 52M52 8L8 52" stroke="#1F2328" stroke-width="3"/>'
    return o + "</svg>"


def grade_table(spec):
    sizes = spec["sizes"]
    bi = sizes.index(spec.get("base_size", sizes[len(sizes) // 2]))
    rows = []
    for m in spec.get("measurements", []):
        g = m.get("grade", 0)
        vals = []
        for k in range(len(sizes)):
            if isinstance(g, list):  # bước nhảy riêng giữa từng cỡ liền kề (len = số cỡ - 1)
                v = m["base"]
                if k > bi:
                    v += sum(g[bi:k])
                elif k < bi:
                    v -= sum(g[k:bi])
            else:
                v = m["base"] + (k - bi) * g
            vals.append(v)
        rows.append((m, vals))
    return sizes, bi, rows


def lint_style(s):
    errs, warns = [], []
    for k in ("style_no", "name", "season", "sizes", "measurements"):
        if not s.get(k):
            errs.append(f"thiếu '{k}'")
    if s.get("sizes") and s.get("base_size") and s["base_size"] not in s["sizes"]:
        errs.append(f"cỡ gốc '{s['base_size']}' không có trong {s['sizes']}")
        return errs, warns
    if s.get("sizes") and s.get("measurements"):
        sizes, bi, rows = grade_table(s)
        for m, vals in rows:
            if "tol" not in m:
                warns.append(f"điểm đo {m.get('code')}: thiếu dung sai (tol)")
            if min(vals) <= 0:
                errs.append(f"điểm đo {m.get('code')}: nhảy cỡ ra giá trị <= 0")
            if isinstance(m.get("grade"), list) and len(m["grade"]) != len(sizes) - 1:
                errs.append(f"điểm đo {m.get('code')}: grade dạng danh sách cần {len(sizes) - 1} bước")
            if not m.get("how"):
                warns.append(f"điểm đo {m.get('code')}: thiếu cách đo (how) - xưởng đo khác nhau sẽ ra số khác")
    comp = s.get("composition", [])
    for part in comp:
        tot = sum(f["pct"] for f in part.get("fibers", []))
        if abs(tot - 100) > 0.01:
            errs.append(f"thành phần '{part.get('part', 'vải chính')}': tổng {num(tot)}% khác 100%")
    if not comp:
        warns.append("thiếu thành phần sợi (bắt buộc trên nhãn sản phẩm dệt may)")
    for b in s.get("bom", []):
        if not b.get("qty"):
            warns.append(f"BOM '{b.get('item')}': thiếu định mức")
    if not s.get("care"):
        warns.append("thiếu hướng dẫn bảo quản")
    for c in s.get("care", []):
        if c not in CARE_SYM:
            errs.append(f"ký hiệu bảo quản '{c}' không có ({', '.join(CARE_SYM)})")
    if not s.get("origin"):
        warns.append("thiếu xuất xứ cho nhãn")
    return errs, warns


TP_CSS = """
@page{size:A4 landscape;margin:10mm}
*{box-sizing:border-box}body{margin:0;font-family:'Be Vietnam Pro',sans-serif;color:#1F2328;font-size:9pt;line-height:1.4}
.pg{break-after:page;position:relative;min-height:186mm;padding-bottom:12mm}.pg:last-child{break-after:auto}
.hd{display:flex;justify-content:space-between;align-items:flex-end;border-bottom:2.5px solid #1F2328;padding-bottom:6px;margin-bottom:10px}
.hd h1{font-family:'Playfair Display',serif;font-weight:500;font-size:20pt;margin:0}.hd .m{text-align:right;color:#4A5059;font-size:8.5pt}.hd .m b{color:#1F2328}
h2{font-size:9pt;letter-spacing:.12em;text-transform:uppercase;color:#8A4B22;border-bottom:1.2px solid #1F2328;padding-bottom:3px;margin:10px 0 6px}
table{width:100%;border-collapse:collapse}th{text-align:left;font-size:7.5pt;text-transform:uppercase;letter-spacing:.05em;color:#5B636E;border-bottom:1.3px solid #1F2328;padding:4px 5px}
td{border-bottom:1px solid #E1DACD;padding:4px 5px;vertical-align:top}td.n,th.n{text-align:right;font-variant-numeric:tabular-nums}td.base{background:#F3EEE4;font-weight:700}
.flats{display:flex;gap:18px;justify-content:center;align-items:flex-end}.flats figure{margin:0;text-align:center}.flats img{height:115mm}.flats figcaption{font-size:8pt;color:#5B636E}
.two{display:grid;grid-template-columns:1fr 1fr;gap:18px}.kv div{display:flex;gap:8px;padding:2px 0;border-bottom:1px dotted #CFC7B8}.kv span{color:#5B636E;min-width:90px}
.sw{display:inline-block;width:14px;height:14px;border-radius:3px;border:1px solid #0003;vertical-align:-3px;margin-right:4px}
.care{display:flex;gap:10px;flex-wrap:wrap}.care div{display:flex;align-items:center;gap:6px;font-size:8.5pt}
.label{border:1.5px dashed #8C8478;padding:8px 10px;width:62mm;font-size:8pt;line-height:1.45;background:#FBF8F2}
.ft{position:absolute;bottom:0;left:0;right:0;font-size:7.5pt;color:#8C8478;display:flex;justify-content:space-between;border-top:1px solid #E1DACD;padding-top:3px}
.issue{color:#B3261E}
"""


def cmd_techpack(a):
    p = pathlib.Path(a.spec)
    s = json.loads(p.read_text(encoding="utf-8"))
    base = p.resolve().parent
    errs, warns = lint_style(s)
    for e in errs:
        print("LỖI:", e)
    for w in warns:
        print("CẢNH BÁO:", w)
    if errs and not a.force:
        print("Sửa LỖI rồi dựng lại (hoặc --force).")
        return 1
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    fonts = (ASSETS / "fonts" / "fonts.css").resolve().as_uri()
    pages = []
    tot = 4

    def head(title, n):
        return (f'<div class="hd"><div><div style="color:#8A4B22;letter-spacing:.14em;font-size:8pt;text-transform:uppercase">Tech pack · {esc(title)}</div>'
                f'<h1>{esc(s.get("name", ""))}</h1></div><div class="m">Mã: <b>{esc(s.get("style_no", ""))}</b> · Mùa: <b>{esc(s.get("season", ""))}</b><br>'
                f'{esc(s.get("category", ""))} · Phiên bản {esc(str(s.get("version", "1")))} · {esc(s.get("date", ""))}</div></div>')

    def foot(n):
        return f'<div class="ft"><span>{esc(s.get("brand", ""))} · {esc(s.get("designer", ""))}</span><span>Bảo mật - chỉ dùng cho sản xuất mẫu {esc(s.get("style_no", ""))}</span><span>{n}/{tot}</span></div>'

    # trang 1: bìa + hình phẳng
    flats = "".join(f'<figure><img src="{(base / f["src"]).resolve().as_uri()}" alt=""><figcaption>{esc(f.get("label", ""))}</figcaption></figure>'
                    for f in s.get("flats", []) if (base / f["src"]).exists())
    info = [("Nhóm hàng", s.get("category")), ("Đối tượng", s.get("target")), ("Vải chính", s.get("main_fabric")), ("Phom dáng", s.get("fit")),
            ("Cỡ", " · ".join(s.get("sizes", [])) + (f" (gốc {s.get('base_size')})" if s.get("base_size") else "")), ("Giá mục tiêu", s.get("target_cost")),
            ("Số lượng", s.get("order_qty")), ("Hạn mẫu", s.get("sample_due"))]
    kv = '<div class="kv">' + "".join(f"<div><span>{esc(k)}</span><b>{esc(str(v))}</b></div>" for k, v in info if v) + "</div>"
    notes = "".join(f"<li>{esc(n)}</li>" for n in s.get("design_notes", []))
    pages.append(f'<div class="pg">{head("Tổng quan", 1)}<div style="display:grid;grid-template-columns:2.2fr 1fr;gap:18px"><div class="flats">{flats or "<i>Chưa có hình phẳng (flats)</i>"}</div>'
                 f'<div><h2>Thông tin</h2>{kv}<h2>Ghi chú thiết kế</h2><ul style="padding-left:16px;margin:0">{notes}</ul></div></div>{foot(1)}</div>')
    # trang 2: thông số
    sizes, bi, rows = grade_table(s)
    th = "".join(f'<th class="n">{esc(z)}</th>' for z in sizes)
    tr = ""
    for m, vals in rows:
        g = m.get("grade", 0)
        gtxt = "/".join(num(x) for x in g) if isinstance(g, list) else num(g)
        tr += (f'<tr><td><b>{esc(m["code"])}</b></td><td>{esc(m["name"])}<br><span style="color:#5B636E">{esc(m.get("how", ""))}</span></td>'
               f'<td class="n">±{num(m.get("tol", 0))}</td><td class="n">{gtxt}</td>' + "".join(f'<td class="n{" base" if k == bi else ""}">{num(v)}</td>' for k, v in enumerate(vals)) + "</tr>")
    pages.append(f'<div class="pg">{head("Bảng thông số", 2)}<h2>Thông số thành phẩm (cm) · cỡ gốc {esc(sizes[bi])} · đo khi đặt phẳng</h2>'
                 f'<table><thead><tr><th>Mã</th><th>Điểm đo · cách đo</th><th class="n">Dung sai</th><th class="n">Bước nhảy</th>{th}</tr></thead><tbody>{tr}</tbody></table>'
                 f'<p style="color:#5B636E;font-size:8pt">Bước nhảy: chênh lệch giữa hai cỡ liền kề. Số đo đối chiếu hình đánh dấu điểm đo trên hình phẳng. Thông số là của mẫu thiết kế - duyệt lại sau mẫu thử (fit sample).</p>{foot(2)}</div>')
    # trang 3: BOM + phối màu
    bom = "".join(f'<tr><td><b>{esc(b.get("item", ""))}</b></td><td>{esc(b.get("desc", ""))}</td><td>{esc(b.get("supplier", ""))}</td><td>{esc(b.get("color", ""))}</td>'
                  f'<td class="n">{esc(str(b.get("qty", "")))}</td><td>{esc(b.get("unit", ""))}</td><td>{esc(b.get("placement", ""))}</td></tr>' for b in s.get("bom", []))
    cws = ""
    for cw in s.get("colorways", []):
        parts = "".join(f'<td><span class="sw" style="background:{esc(c.get("hex", "#fff"))}"></span>{esc(c.get("name", ""))}<br><small style="color:#5B636E">{esc(c.get("ref", ""))}</small></td>' for c in cw.get("parts", []))
        cws += f'<tr><td><b>{esc(cw["name"])}</b></td>{parts}</tr>'
    cw_head = "".join(f"<th>{esc(x)}</th>" for x in s.get("colorway_parts", []))
    pages.append(f'<div class="pg">{head("Nguyên phụ liệu · phối màu", 3)}<h2>Định mức nguyên phụ liệu (BOM)</h2><table><thead><tr><th>Hạng mục</th><th>Mô tả</th><th>Nhà cung cấp</th><th>Màu</th><th class="n">Định mức</th><th>Đơn vị</th><th>Vị trí</th></tr></thead><tbody>{bom}</tbody></table>'
                 f'<h2>Phối màu (colorways)</h2><table><thead><tr><th>Phối</th>{cw_head}</tr></thead><tbody>{cws}</tbody></table>'
                 f'<p style="color:#5B636E;font-size:8pt">Màu duyệt theo mẫu vải thật (lab dip/ strike-off) dưới đèn D65; mã hex chỉ để hiển thị trên màn hình.</p>{foot(3)}</div>')
    # trang 4: may, nhãn, bảo quản
    cons = "".join(f"<tr><td><b>{esc(c.get('area', ''))}</b></td><td>{esc(c.get('detail', ''))}</td></tr>" for c in s.get("construction", []))
    care = "".join(f'<div>{care_svg(c)}<span>{esc(CARE_SYM[c][2])}</span></div>' for c in s.get("care", []) if c in CARE_SYM)
    comp = "<br>".join(f"{esc(x.get('part', 'Vải chính'))}: " + ", ".join(f"{num(f['pct'])}% {esc(f['fiber'])}" for f in x.get("fibers", [])) for x in s.get("composition", []))
    lab = s.get("label", {})
    label = (f'<div class="label"><b style="font-size:9pt">{esc(lab.get("product_name", s.get("name", "")))}</b><br>'
             f'Mã: {esc(s.get("style_no", ""))} · Cỡ: M<br>{comp}<br>'
             f'<span style="display:flex;gap:2px;margin:4px 0">{"".join(care_svg(c, 22) for c in s.get("care", []) if c in CARE_SYM)}</span>'
             f'{esc(lab.get("instructions", ""))}<br>Xuất xứ: {esc(s.get("origin", ""))}<br>{esc(lab.get("responsible", ""))}</div>')
    pages.append(f'<div class="pg">{head("Quy cách may · nhãn", 4)}<div class="two"><div><h2>Quy cách may</h2><table><tbody>{cons}</tbody></table></div>'
                 f'<div><h2>Thành phần sợi</h2><div>{comp}</div><h2>Bảo quản</h2><div class="care">{care}</div>'
                 f'<h2>Nhãn sản phẩm (bản phác - nội dung pháp lý do doanh nghiệp xác nhận)</h2>{label}'
                 f'<h2>Đóng gói</h2><div>{esc(s.get("packing", ""))}</div></div></div>{foot(4)}</div>')
    doc = (f'<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><title>Tech pack {esc(s.get("style_no", ""))}</title>'
           f'<link rel="stylesheet" href="{fonts}"><style>{TP_CSS}</style></head><body>{"".join(pages)}</body></html>')
    hp = out / "techpack.html"
    hp.write_text(doc, encoding="utf-8")
    print("HTML:", hp)
    csv = ["﻿ma,diem_do,dung_sai," + ",".join(sizes)]
    for m, vals in rows:
        csv.append(",".join(['"' + m["code"] + '"', '"' + m["name"].replace('"', '""') + '"', str(m.get("tol", ""))] + [f"{v:g}" for v in vals]))
    (out / "measurements.csv").write_text("\n".join(csv), encoding="utf-8")
    print("CSV:", out / "measurements.csv")
    if a.pdf:
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            raise SystemExit("Cần: py -m pip install playwright")
        with sync_playwright() as pw:
            b = browser(pw)
            pg = b.new_page()
            pg.goto(hp.resolve().as_uri())
            pg.wait_for_timeout(600)
            pg.pdf(path=str(out / "techpack.pdf"), prefer_css_page_size=True, print_background=True)
            b.close()
        print("PDF:", out / "techpack.pdf")
    return 1 if errs else 0


# =============================================================== fabric
def cmd_fabric(a):
    if a.gsm:
        print(f"{num(a.gsm)} g/m² = {vn(a.gsm / 33.906, 2)} oz/yd²  ({'mỏng: voan, lụa, áo sơ mi nhẹ' if a.gsm < 120 else 'vừa: sơ mi, áo phông' if a.gsm <= 190 else 'áo phông dày, nỉ mỏng, kaki nhẹ' if a.gsm < 260 else 'nỉ, denim, kaki dày, vải bọc'})")
    if a.oz:
        print(f"{vn(a.oz, 2)} oz/yd² = {num(round(a.oz * 33.906))} g/m²")
    if a.area and a.width:
        w = a.width / 100
        eff = a.efficiency
        shrink = 1 + a.shrink / 100
        per = a.area / (w * eff) * shrink
        print(f"Diện tích rập {vn(a.area, 2)} m²/sp, khổ {num(a.width)} cm, hiệu suất giác sơ đồ {num(eff * 100)}%, co rút {num(a.shrink)}%:")
        print(f"  ~ {vn(per, 2)} m vải/ sản phẩm" + (f"; {num(a.qty)} sp ~ {vn(per * a.qty, 1)} m (+3-5% hao hụt cắt, đầu cây: ~ {vn(per * a.qty * 1.04, 0)} m)" if a.qty else ""))
        if a.gsm:
            kg = per * w * a.gsm / 1000
            print(f"  ~ {vn(kg * 1000, 0)} g vải/ sp" + (f"; {num(a.qty)} sp ~ {vn(kg * a.qty * 1.04, 1)} kg" if a.qty else "") + " (vải dệt kim thường mua theo kg)")
        print("  Ước lượng để báo giá sơ bộ; định mức thật theo sơ đồ giác (marker) của xưởng.")
    if not (a.gsm or a.oz or (a.area and a.width)):
        print("Dùng: --gsm 180 | --oz 5.3 | --area 1.2 --width 150 [--qty 100 --efficiency 0.8 --shrink 4]")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("repeat")
    p.add_argument("spec")
    p.add_argument("--out", default="out")
    p.add_argument("--png", action="store_true")
    p.add_argument("--marks", action="store_true")
    p = sp.add_parser("techpack")
    p.add_argument("spec")
    p.add_argument("--out", default="out")
    p.add_argument("--pdf", action="store_true")
    p.add_argument("--force", action="store_true")
    p = sp.add_parser("fabric")
    p.add_argument("--gsm", type=float)
    p.add_argument("--oz", type=float)
    p.add_argument("--width", type=float, help="khổ vải cm")
    p.add_argument("--area", type=float, help="diện tích rập m²/ sản phẩm")
    p.add_argument("--qty", type=float)
    p.add_argument("--efficiency", type=float, default=0.8)
    p.add_argument("--shrink", type=float, default=0)
    a = ap.parse_args()
    sys.exit({"repeat": cmd_repeat, "techpack": cmd_techpack, "fabric": cmd_fabric}[a.cmd](a) or 0)


if __name__ == "__main__":
    main()
