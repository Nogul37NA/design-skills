"""illu.py - công cụ cho minh hoạ SVG: hoạ tiết lặp liền mạch, kiểm lỗi SVG, viền sticker, xuất PNG.

Lệnh:
    py illu.py pattern <loại> [tuỳ chọn]      sinh tile SVG liền mạch + bản xem lặp 4x4
    py illu.py check   hinh.svg               kiểm lỗi: màu, nét, ảnh raster, chữ chưa outline, gradient...
    py illu.py sticker hinh.svg --margin 10   thêm viền trắng quanh hình (cắt sticker)
    py illu.py png     hinh.svg --width 1200  xuất PNG (nền trong suốt) bằng Microsoft Edge

pattern: loại = dots | waves | scales | chevron | rings | leaves
    --size 48           kích thước ô cơ bản (px, đơn vị SVG)
    --bg "#fbf6ec" --c1 "#b13e53" --c2 "#ef7d57"     màu nền, màu chính, màu phụ
    --stroke 3          độ dày nét (waves, chevron, scales, rings)
    --out ten.svg       ghi tile; bản xem lặp ghi thành ten_preview.svg (và --png để xuất ten_preview.png)
Tile liền mạch: mọi hình tràn mép đều được vẽ lặp ở ô lân cận. Kiểm bằng ten_preview.svg: không thấy đường nối.

check báo: kích thước viewBox, số phần tử, số màu (cảnh báo > 12), gradient/filter/ảnh raster nhúng, <text> (nên outline),
nhiều độ dày nét (> 3 giá trị), id trùng, thiếu viewBox, dung lượng. Mã thoát 1 nếu có lỗi nặng (thiếu viewBox, ảnh raster).
"""
import argparse
import copy
import math
import pathlib
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", NS)
ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")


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


def f(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


# ------------------------------------------------------------------ pattern
def gen_dots(s, c1, c2, sw):
    # tile 1s x 2s, chấm so le (half-drop)
    w, h = s, 2 * s
    r = s * 0.16
    out = []
    for x, y, c in ((s / 2, s / 2, c1), (0, 1.5 * s, c2), (s, 1.5 * s, c2)):
        out.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{c}"/>')
    return w, h, out


def gen_waves(s, c1, c2, sw):
    w, h = s * 2, s
    out = []
    amp = s * 0.22
    for row, c in ((-1, c2), (0, c1), (1, c2)):
        pts = []
        n = 48
        for i in range(-2, n + 3):
            x = w * i / n
            y = s / 2 + row * s + amp * math.sin(2 * math.pi * x / w)
            pts.append(f"{f(x)},{f(y)}")
        out.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{c}" stroke-width="{f(sw)}" stroke-linecap="round" stroke-linejoin="round"/>')
    return w, h, out


def gen_scales(s, c1, c2, sw):
    # vảy cá / sóng biển: vòng cung đồng tâm xếp so le; tile 2r x 2r (r = s/2)
    r = s / 2
    w, h = 2 * r, 2 * r
    out = []
    for j in range(-2, 4):
        for i in range(-2, 3):
            cx = i * 2 * r + (r if j % 2 else 0)
            cy = j * r
            out.append(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r)}" fill="{c2}" stroke="{c1}" stroke-width="{f(sw)}"/>')
            out.append(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r * 0.66)}" fill="none" stroke="{c1}" stroke-width="{f(sw)}"/>')
            out.append(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(r * 0.33)}" fill="none" stroke="{c1}" stroke-width="{f(sw)}"/>')
    return w, h, out


def gen_chevron(s, c1, c2, sw):
    w, h = s, s
    out = []
    for k, c in ((-1, c2), (0, c1), (1, c2)):
        y0 = k * s * 0.5
        pts = [(-s * 0.5, y0 + s * 0.5), (0, y0), (s * 0.5, y0 + s * 0.5), (s, y0), (s * 1.5, y0 + s * 0.5)]
        out.append(f'<polyline points="{" ".join(f(x) + "," + f(y) for x, y in pts)}" fill="none" stroke="{c}" stroke-width="{f(sw)}" stroke-linejoin="round" stroke-linecap="round"/>')
    return w, h, out


def gen_rings(s, c1, c2, sw):
    # vòng đồng tâm (gợi hoạ tiết trống đồng): tile s x s
    w, h = s, s
    cx = cy = s / 2
    out = []
    for rr, kind in ((0.42, "s"), (0.30, "s"), (0.18, "s")):
        out.append(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(s * rr)}" fill="none" stroke="{c1}" stroke-width="{f(sw)}"/>')
    out.append(f'<circle cx="{f(cx)}" cy="{f(cy)}" r="{f(s * 0.07)}" fill="{c2}"/>')
    # tia nhỏ giữa các ô
    for x, y in ((0, 0), (s, 0), (0, s), (s, s)):
        out.append(f'<circle cx="{x}" cy="{y}" r="{f(s * 0.06)}" fill="{c2}"/>')
    return w, h, out


def leaf_path(L):
    # lá dài L, rộng ~L*0.42, trục dọc, gốc ở (0,0), ngọn ở (0,-L)
    wd = L * 0.21
    return (f"M0,0 C{f(wd * 1.6)},{f(-L * 0.25)} {f(wd * 1.2)},{f(-L * 0.75)} 0,{f(-L)} "
            f"C{f(-wd * 1.2)},{f(-L * 0.75)} {f(-wd * 1.6)},{f(-L * 0.25)} 0,0 Z")


def gen_leaves(s, c1, c2, sw):
    w, h = 2 * s, 2 * s
    L = s * 0.78
    out = []
    for cx, cy, ang, c in ((s / 2, s / 2 + L / 2, -32, c1), (1.5 * s, 1.5 * s + L / 2, 32, c2), (1.5 * s, s / 2 + L / 2, 32, c2), (s / 2, 1.5 * s + L / 2, -32, c1)):
        g = (f'<g transform="translate({f(cx)} {f(cy)}) rotate({ang})">'
             f'<path d="{leaf_path(L)}" fill="{c}"/>'
             f'<path d="M0,0 L0,{f(-L * 0.9)}" stroke="#ffffff" stroke-opacity="0.55" stroke-width="{f(max(1, sw * 0.5))}" fill="none" stroke-linecap="round"/></g>')
        out.append(g)
    return w, h, out


PATTERNS = {"dots": gen_dots, "waves": gen_waves, "scales": gen_scales, "chevron": gen_chevron, "rings": gen_rings, "leaves": gen_leaves}


def cmd_pattern(a):
    w, h, body = PATTERNS[a.kind](a.size, a.c1, a.c2, a.stroke)
    inner = "\n  ".join(body)
    tile = (f'<svg xmlns="{NS}" viewBox="0 0 {f(w)} {f(h)}" width="{f(w)}" height="{f(h)}">\n'
            f'  <rect width="{f(w)}" height="{f(h)}" fill="{a.bg}"/>\n  {inner}\n</svg>\n')
    out = pathlib.Path(a.out)
    out.write_text(tile, encoding="utf-8")
    prev = out.with_name(out.stem + "_preview.svg")
    prev.write_text(
        f'<svg xmlns="{NS}" viewBox="0 0 {f(w * 4)} {f(h * 4)}" width="{f(w * 4)}" height="{f(h * 4)}">\n'
        f'<defs><pattern id="p" width="{f(w)}" height="{f(h)}" patternUnits="userSpaceOnUse">\n'
        f'<rect width="{f(w)}" height="{f(h)}" fill="{a.bg}"/>\n  {inner}\n</pattern></defs>\n'
        f'<rect width="100%" height="100%" fill="url(#p)"/></svg>\n', encoding="utf-8")
    print(f"tile {f(w)}x{f(h)} -> {out}\nxem lặp 4x4 -> {prev}")
    if a.png:
        do_png(prev, prev.with_suffix(".png"), None)
        print(f"-> {prev.with_suffix('.png')}")
    return 0


# ------------------------------------------------------------------ check
COLOR_RE = re.compile(r"#[0-9a-fA-F]{3,8}\b|rgba?\([^)]*\)")
NAMED = {"red", "blue", "green", "black", "white", "yellow", "orange", "purple", "pink", "gray", "grey", "brown"}


def norm_hex(c):
    c = c.lower()
    if len(c) == 4:
        c = "#" + "".join(ch * 2 for ch in c[1:])
    return c[:7]


def tag(e):
    return e.tag.split("}")[-1]


def cmd_check(a):
    p = pathlib.Path(a.svg)
    raw = p.read_text(encoding="utf-8")
    root = ET.fromstring(raw)
    bad = 0
    print(f"{p.name}: {len(raw) / 1024:.1f} KB")
    vb = root.get("viewBox")
    if not vb:
        print("  LỖI: thiếu viewBox (không co giãn được)"); bad += 1
    else:
        print(f"  viewBox {vb}")
    colors, widths, ids, tags = {}, set(), {}, {}
    grads = filt = 0
    for e in root.iter():
        t = tag(e)
        tags[t] = tags.get(t, 0) + 1
        if t in ("linearGradient", "radialGradient"):
            grads += 1
        if t == "filter":
            filt += 1
        i = e.get("id")
        if i:
            ids[i] = ids.get(i, 0) + 1
        style = e.get("style", "")
        for attr in ("fill", "stroke", "stop-color", "color"):
            for src in (e.get(attr, ""), re.findall(attr + r"\s*:\s*([^;]+)", style)):
                for v in ([src] if isinstance(src, str) else src):
                    for m in COLOR_RE.findall(v or ""):
                        colors[norm_hex(m) if m.startswith("#") else m] = 1
                    if (v or "").strip().lower() in NAMED:
                        colors[(v or "").strip().lower()] = 1
        sw = e.get("stroke-width")
        if sw:
            widths.add(sw)
        for m in re.findall(r"stroke-width\s*:\s*([^;]+)", style):
            widths.add(m.strip())
        if t == "text":
            pass
    # CSS trong <style>
    for st in root.iter(f"{{{NS}}}style"):
        for m in COLOR_RE.findall(st.text or ""):
            colors[norm_hex(m) if m.startswith("#") else m] = 1
        for m in re.findall(r"stroke-width\s*:\s*([^;}]+)", st.text or ""):
            widths.add(m.strip())
    print(f"  phần tử: " + ", ".join(f"{k} {v}" for k, v in sorted(tags.items(), key=lambda x: -x[1])[:8]))
    print(f"  màu: {len(colors)}" + (" (khá nhiều: gộp bớt vào một palette)" if len(colors) > 12 else ""))
    if len(colors) > 12:
        print("  CẢNH BÁO: > 12 màu")
    if grads:
        print(f"  gradient: {grads} (hợp tả khối mềm; in/thu nhỏ có thể lệch; dùng ít)")
    if filt:
        print(f"  CẢNH BÁO: {filt} filter (blur/bóng/noise): nặng, không hiển thị đều ở mọi phần mềm; hạn chế")
    if tags.get("image"):
        print("  LỖI: có <image> (raster nhúng) - minh hoạ vector không nên nhúng ảnh"); bad += 1
    if tags.get("text"):
        print(f"  CẢNH BÁO: {tags['text']} thẻ <text>: chữ phụ thuộc font máy xem; chuyển thành outline khi giao")
    if len(widths) > 3:
        print(f"  CẢNH BÁO: {len(widths)} độ dày nét khác nhau ({', '.join(sorted(widths)[:6])}...): chuẩn hoá còn 2-3 giá trị")
    dup = [k for k, v in ids.items() if v > 1]
    if dup:
        print(f"  CẢNH BÁO: id trùng: {', '.join(dup)}")
    if len(raw) > 300 * 1024:
        print("  CẢNH BÁO: > 300 KB: tối giản đường dẫn (ít điểm hơn)")
    print("OK" if not bad else f"{bad} lỗi nặng")
    return 1 if bad else 0


# ------------------------------------------------------------------ sticker
def cmd_sticker(a):
    p = pathlib.Path(a.svg)
    root = ET.fromstring(p.read_text(encoding="utf-8"))
    vb = root.get("viewBox")
    if not vb:
        raise SystemExit("cần viewBox")
    x, y, w, h = (float(v) for v in vb.replace(",", " ").split())
    m = a.margin
    art = [copy.deepcopy(c) for c in root if tag(c) not in ("defs", "style")]
    defs = [copy.deepcopy(c) for c in root if tag(c) in ("defs", "style")]
    halo = ET.Element(f"{{{NS}}}g", {"id": "sticker-halo", "stroke-linejoin": "round", "stroke-linecap": "round"})
    for c in art:
        if tag(c) in ("title", "desc"):
            continue
        cc = copy.deepcopy(c)
        for t_el in [e for e in cc.iter() if tag(e) in ("title", "desc")]:
            for par in cc.iter():
                if t_el in list(par):
                    par.remove(t_el)
        for e in cc.iter():
            e.attrib.pop("id", None)  # tránh id trùng với bản gốc
            if tag(e) in ("g", "svg", "defs", "title", "desc"):
                continue
            e.set("fill", a.color)
            e.set("stroke", a.color)
            try:
                sw = float(re.sub(r"[^0-9.]", "", e.get("stroke-width", "0")) or 0)
            except ValueError:
                sw = 0
            e.set("stroke-width", f(sw + 2 * m))
            e.attrib.pop("style", None)
            e.attrib.pop("opacity", None)
            e.attrib.pop("filter", None)
            e.attrib.pop("class", None)
        halo.append(cc)
    out = ET.Element(f"{{{NS}}}svg", {"viewBox": f"{f(x - m)} {f(y - m)} {f(w + 2 * m)} {f(h + 2 * m)}"})
    for k in ("width", "height"):
        if root.get(k):
            out.set(k, root.get(k))
    for d in defs:
        out.append(d)
    out.append(halo)
    g = ET.SubElement(out, f"{{{NS}}}g", {"id": "art"})
    for c in art:
        g.append(c)
    dest = pathlib.Path(a.out) if a.out else p.with_name(p.stem + "_sticker.svg")
    ET.ElementTree(out).write(dest, encoding="utf-8", xml_declaration=True)
    print(f"-> {dest} (viền {f(m)} đơn vị; kiểm viền ở chỗ lõm/ nhỏ)")
    return 0


# ------------------------------------------------------------------ png
def do_png(svg, png, width):
    from playwright.sync_api import sync_playwright
    root = ET.fromstring(pathlib.Path(svg).read_text(encoding="utf-8"))
    vb = root.get("viewBox")
    vw, vh = [float(v) for v in vb.replace(",", " ").split()[2:4]] if vb else (float(re.sub(r"[^0-9.]", "", root.get("width", "800"))), float(re.sub(r"[^0-9.]", "", root.get("height", "600"))))
    W = int(width or vw)
    H = int(round(W * vh / vw))
    svg_text = pathlib.Path(svg).read_text(encoding="utf-8")
    svg_text = re.sub(r"^<\?xml[^>]*\?>", "", svg_text.strip())
    html = f'<!doctype html><html><body style="margin:0;background:transparent">{svg_text}</body></html>'
    with sync_playwright() as p:
        b = _launch_browser(p)
        pg = b.new_page(viewport={"width": W, "height": H})
        pg.set_content(html)
        pg.evaluate("(d)=>{const s=document.querySelector('svg');s.setAttribute('width',d[0]);s.setAttribute('height',d[1]);}", [W, H])
        pg.screenshot(path=str(png), omit_background=True, clip={"x": 0, "y": 0, "width": W, "height": H})
        b.close()


def cmd_png(a):
    src = pathlib.Path(a.svg)
    out = pathlib.Path(a.out) if a.out else src.with_suffix(".png")
    do_png(src, out, a.width)
    print(f"-> {out}")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("pattern"); p.add_argument("kind", choices=sorted(PATTERNS))
    p.add_argument("--size", type=float, default=48); p.add_argument("--bg", default="#fbf6ec")
    p.add_argument("--c1", default="#b13e53"); p.add_argument("--c2", default="#ef7d57")
    p.add_argument("--stroke", type=float, default=3); p.add_argument("--out", default="pattern.svg"); p.add_argument("--png", action="store_true")
    c = sub.add_parser("check"); c.add_argument("svg")
    s = sub.add_parser("sticker"); s.add_argument("svg"); s.add_argument("--margin", type=float, default=10)
    s.add_argument("--color", default="#ffffff"); s.add_argument("--out", default=None)
    g = sub.add_parser("png"); g.add_argument("svg"); g.add_argument("--width", type=int, default=None); g.add_argument("--out", default=None)
    a = ap.parse_args()
    return {"pattern": cmd_pattern, "check": cmd_check, "sticker": cmd_sticker, "png": cmd_png}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
