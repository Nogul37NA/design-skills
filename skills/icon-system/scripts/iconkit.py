"""iconkit.py - kiểm và đóng gói một bộ icon SVG nhất quán.
Chỉ thư viện chuẩn; đo hình bằng trình duyệt và xuất PNG cần Microsoft Edge + `py -m pip install playwright`.

  py iconkit.py grid --size 24 --out keyline.svg
        # khung vẽ mẫu: vùng đệm, vùng vẽ, các hình khoá (tròn, vuông, chữ nhật đứng/ nằm)
  py iconkit.py lint icons/ [--grid 24 --stroke 2 --style stroke] [--no-render]
        # từng tệp: viewBox, màu viết cứng (phải là currentColor), độ dày nét, đầu nét/ góc nối, transform,
        #           phần tử cấm (ảnh, chữ, style), rác từ phần mềm vẽ, toạ độ lệch lưới, tên tệp, trùng lặp
        # cả bộ (dựng hình bằng trình duyệt): chạm mép/ lấn vùng đệm, quá nhỏ, lệch tâm, đậm nhạt lệch so với bộ
  py iconkit.py build icons/ --out dist [--png] [--export 24,48]
        # svg/ đã làm sạch, sprite.svg (<symbol>), icons.json, icons.css, preview.html (+ preview.png),
        # --export: PNG nền trong suốt theo từng cỡ

Thiết lập bộ icon: tệp iconset.json trong thư mục icon (name, prefix, grid, stroke, style, linecap, linejoin, padding, tags).
Mã thoát: 1 nếu có LỖI.
"""
import argparse
import hashlib
import html
import json
import pathlib
import re
import statistics
import sys
import urllib.parse
import xml.etree.ElementTree as ET

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

esc = html.escape
SVG_NS = "http://www.w3.org/2000/svg"
FORBID = {"image": "ảnh điểm", "text": "chữ (chuyển thành đường nét)", "style": "khối <style>", "script": "script",
          "foreignObject": "foreignObject", "filter": "bộ lọc", "font": "phông nhúng"}
SOFT = {"linearGradient": "chuyển màu", "radialGradient": "chuyển màu", "clipPath": "clipPath", "mask": "mask",
        "pattern": "pattern", "use": "<use>"}
DROP_TAGS = {"metadata", "title", "desc", "namedview"}
SHAPES = {"path", "rect", "circle", "ellipse", "line", "polyline", "polygon"}
OK_COLORS = {"none", "currentcolor", "inherit", ""}
NUM = re.compile(r"-?\d*\.?\d+(?:[eE][-+]?\d+)?")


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


def vn(x, d=1):
    s = f"{x:,.{d}f}".replace(",", "§").replace(".", ",").replace("§", ".")
    if d and "," in s:
        s = s.rstrip("0").rstrip(",")
    return s


def local(tag):
    return tag.split("}", 1)[1] if isinstance(tag, str) and "}" in tag else tag


def load_cfg(folder, a):
    cfg = {"name": pathlib.Path(folder).resolve().name, "prefix": "i", "grid": 24, "stroke": 2, "style": "stroke",
           "linecap": "round", "linejoin": "round", "tags": {}}
    f = pathlib.Path(folder) / "iconset.json"
    if f.exists():
        cfg.update(json.loads(f.read_text(encoding="utf-8")))
    for k in ("grid", "stroke", "style"):
        v = getattr(a, k, None)
        if v is not None:
            cfg[k] = v
    cfg.setdefault("padding", cfg["grid"] / 12)
    return cfg


def fmt_num(x):
    s = f"{float(x):.3f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def inherited(el, parents, attr):
    """Giá trị thuộc tính trình bày, tính cả kế thừa từ phần tử cha (không đọc CSS)."""
    cur = el
    while cur is not None:
        if cur.get(attr) is not None:
            return cur.get(attr)
        cur = parents.get(cur)
    return None


class Icon:
    def __init__(self, path):
        self.path = pathlib.Path(path)
        self.name = self.path.stem
        self.raw = self.path.read_text(encoding="utf-8-sig", errors="replace")
        self.err = None
        try:
            self.root = ET.fromstring(self.raw)
        except ET.ParseError as e:
            self.root, self.err = None, str(e)

    def clean(self):
        """Chuỗi SVG tối giản: bỏ rác phần mềm vẽ, id, kích thước cứng; làm tròn số."""
        def walk(el):
            tag = local(el.tag)
            if not isinstance(el.tag, str) or tag in DROP_TAGS:
                return ""
            if tag == "defs" and not len(el):
                return ""
            attrs = []
            for k, v in el.attrib.items():
                if k.startswith("{") or ":" in k:
                    continue
                if k in ("id", "class", "version", "xml:space", "enable-background") or k.startswith("data-"):
                    if not (k == "id" and tag in SOFT):
                        continue
                if tag == "svg" and k in ("width", "height", "x", "y"):
                    continue
                if k in ("d", "points", "viewBox") or re.fullmatch(r"[-\d.eE]+", v or ""):
                    v = NUM.sub(lambda m: fmt_num(m.group(0)), v)
                    if k == "d":
                        v = re.sub(r"\s+", " ", v).strip()
                attrs.append((k, v))
            order = ["viewBox", "fill", "stroke", "stroke-width", "stroke-linecap", "stroke-linejoin"]
            attrs.sort(key=lambda kv: (order.index(kv[0]) if kv[0] in order else 99, kv[0]))
            a = "".join(f' {k}="{esc(v, quote=True)}"' for k, v in attrs)
            if tag == "svg":
                a = f' xmlns="{SVG_NS}"' + a
            kids = "".join(walk(c) for c in el)
            return f"<{tag}{a}>{kids}</{tag}>" if kids else f"<{tag}{a}/>"
        return walk(self.root)


def lint_icon(ic, cfg, E, W, I):
    n = ic.name
    if ic.err:
        E.append(f"{n}: SVG không đọc được ({ic.err})")
        return None
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", n):
        W.append(f"{n}: tên tệp nên là chữ thường không dấu, nối bằng gạch ngang (arrow-right.svg)")
    root, G = ic.root, cfg["grid"]
    if local(root.tag) != "svg":
        E.append(f"{n}: phần tử gốc không phải <svg>")
        return None
    vb = root.get("viewBox")
    want = [0.0, 0.0, float(G), float(G)]
    try:
        got = [float(x) for x in re.split(r"[\s,]+", (vb or "").strip())]
    except ValueError:
        got = []
    if got != want:
        E.append(f"{n}: viewBox là '{vb}' - phải là '0 0 {G} {G}'")
    if root.get("width") or root.get("height"):
        I.append(f"{n}: có width/ height cứng trên <svg> - bỏ để icon co giãn theo CSS (build tự bỏ)")
    parents = {c: p for p in root.iter() for c in p}
    widths, caps, joins, has_stroke, has_fill, n_shapes, d_len, nums = set(), set(), set(), False, False, 0, 0, []
    for el in root.iter():
        tag = local(el.tag)
        if not isinstance(el.tag, str):
            continue
        if tag in FORBID:
            E.append(f"{n}: có {FORBID[tag]} (<{tag}>) - icon chỉ gồm hình vector đơn sắc")
        elif tag in SOFT:
            W.append(f"{n}: dùng {SOFT[tag]} (<{tag}>) - khó đổi màu bằng currentColor và không vào được phông icon")
        if el.get("transform"):
            W.append(f"{n}: <{tag}> có transform - áp vào toạ độ (flatten) để các công cụ xử lý đúng")
        if el.get("style"):
            W.append(f"{n}: <{tag}> có style nội tuyến - chuyển thành thuộc tính (stroke, fill…)")
        for k in el.attrib:
            if k.startswith("{") and SVG_NS not in k and "xml" not in k.lower():
                W.append(f"{n}: còn thuộc tính của phần mềm vẽ ({local(k)}) - xuất SVG sạch")
                break
        for attr in ("fill", "stroke"):
            v = (el.get(attr) or "").strip().lower()
            if v not in OK_COLORS and not v.startswith("url("):
                E.append(f"{n}: {attr}=\"{el.get(attr)}\" viết cứng màu - dùng currentColor để icon theo màu chữ")
        if tag in SHAPES:
            n_shapes += 1
            st = (inherited(el, parents, "stroke") or "none").lower()
            fl = (inherited(el, parents, "fill") or "black").lower()
            if st != "none":
                has_stroke = True
                try:
                    widths.add(float(inherited(el, parents, "stroke-width") or 1))
                except ValueError:
                    W.append(f"{n}: stroke-width không phải số")
                caps.add(inherited(el, parents, "stroke-linecap") or "butt")
                joins.add(inherited(el, parents, "stroke-linejoin") or "miter")
            if fl != "none":
                has_fill = True
            d = el.get("d") or el.get("points") or ""
            d_len += len(d)
            nums += [float(x) for x in NUM.findall(re.sub(r"[aA][^a-zA-Z]*", "", d))]
            for k in ("x", "y", "cx", "cy", "x1", "y1", "x2", "y2", "width", "height"):
                if el.get(k):
                    try:
                        nums.append(float(el.get(k)))
                    except ValueError:
                        pass
    if not n_shapes:
        E.append(f"{n}: không có hình nào")
        return None
    style = "stroke" if has_stroke and not has_fill else "fill" if has_fill and not has_stroke else "mixed" if has_fill else None
    if cfg["style"] == "stroke":
        if has_fill:
            W.append(f"{n}: có hình tô đặc trong bộ icon nét - đặt fill=\"none\" trên <svg>, hoặc xác nhận đây là chi tiết đặc có chủ ý")
        bad = sorted(w for w in widths if abs(w - cfg["stroke"]) > 0.01)
        if bad:
            W.append(f"{n}: độ dày nét {', '.join(vn(w, 2) for w in bad)} khác chuẩn bộ {vn(cfg['stroke'], 2)}")
        if has_stroke and caps != {cfg["linecap"]}:
            W.append(f"{n}: stroke-linecap {sorted(caps)} - chuẩn bộ là '{cfg['linecap']}'")
        if has_stroke and joins != {cfg["linejoin"]}:
            W.append(f"{n}: stroke-linejoin {sorted(joins)} - chuẩn bộ là '{cfg['linejoin']}'")
    elif has_stroke:
        W.append(f"{n}: có nét (stroke) trong bộ icon đặc - chuyển nét thành hình (outline stroke)")
    if any(len(m.split(".")[1]) > 3 for m in re.findall(r"\d+\.\d+", ic.raw)):
        I.append(f"{n}: số có hơn 3 chữ số thập phân - build sẽ làm tròn")
    if nums:
        off = sum(1 for v in nums if abs(v * 2 - round(v * 2)) > 0.01) / len(nums)
        if off > 0.45 and len(nums) >= 8:
            I.append(f"{n}: {vn(off * 100, 0)}% toạ độ lệch lưới nửa đơn vị - nét thẳng dễ mờ ở cỡ nhỏ; bám lưới cho đường ngang/ dọc")
    if n_shapes > 10 or d_len > 1400:
        I.append(f"{n}: phức tạp ({n_shapes} hình, {d_len} ký tự đường nét) - xem lại ở 16 px, giản lược chi tiết")
    if len(ic.raw.encode("utf-8")) > 3000:
        I.append(f"{n}: tệp {vn(len(ic.raw.encode('utf-8')) / 1024)} KB - lớn với một icon; xuất sạch/ giản lược")
    return style


METRIC_JS = """async ({icons, G, S}) => {
  const out = {};
  for (const [name, svg] of icons) {
    const img = new Image();
    const ok = await new Promise(res => { img.onload = () => res(true); img.onerror = () => res(false);
      img.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg); });
    if (!ok) { out[name] = null; continue; }
    const c = document.createElement('canvas'); c.width = c.height = G * S;
    const x = c.getContext('2d'); x.drawImage(img, 0, 0, G * S, G * S);
    const d = x.getImageData(0, 0, G * S, G * S).data;
    let l = 1e9, t = 1e9, r = -1, b = -1, n = 0, sx = 0, sy = 0;
    for (let py = 0; py < G * S; py++) for (let px = 0; px < G * S; px++) {
      const al = d[(py * G * S + px) * 4 + 3];
      if (al > 40) { n++; sx += px; sy += py; if (px < l) l = px; if (px > r) r = px; if (py < t) t = py; if (py > b) b = py; }
    }
    out[name] = n ? {l: l / S, t: t / S, r: (r + 1) / S, b: (b + 1) / S, cov: n / (G * S * G * S), cx: sx / n / S, cy: sy / n / S} : {empty: true};
  }
  return out;
}"""


def renderable(ic, G):
    s = ic.clean().replace("currentColor", "#000").replace("currentcolor", "#000")
    return s.replace("<svg ", f'<svg width="{G}" height="{G}" ', 1)


def measure(icons, cfg, page):
    G = cfg["grid"]
    return page.evaluate(METRIC_JS, {"icons": [[ic.name, renderable(ic, G)] for ic in icons if not ic.err], "G": G, "S": 10})


def lint_metrics(metrics, cfg, E, W, I):
    G, pad = cfg["grid"], cfg["padding"]
    live = G - 2 * pad
    covs = [m["cov"] for m in metrics.values() if m and not m.get("empty")]
    med = statistics.median(covs) if covs else 0
    for n, m in metrics.items():
        if m is None:
            E.append(f"{n}: trình duyệt không dựng được SVG")
            continue
        if m.get("empty"):
            E.append(f"{n}: dựng ra hình trống (không thấy nét nào - kiểm fill/ stroke)")
            continue
        sides = {"trái": m["l"], "trên": m["t"], "phải": G - m["r"], "dưới": G - m["b"]}
        cut = [k for k, v in sides.items() if v <= 0.05]
        tight = [f"{k} {vn(v)}" for k, v in sides.items() if 0.05 < v < pad - 1.01]
        if cut:
            E.append(f"{n}: hình chạm mép khung ở cạnh {', '.join(cut)} - sẽ bị cắt (tính cả độ dày nét)")
        elif tight:
            W.append(f"{n}: lấn vùng đệm ({'; '.join(tight)} đơn vị, chuẩn {vn(pad)}) - chỉ nên lấn khi cần bù quang học")
        bw, bh = m["r"] - m["l"], m["b"] - m["t"]
        if max(bw, bh) < 0.7 * live:
            W.append(f"{n}: hình {vn(bw)} x {vn(bh)} trong vùng vẽ {vn(live)} - trông nhỏ hơn các icon khác")
        dx, dy = m["cx"] - G / 2, m["cy"] - G / 2
        if max(abs(dx), abs(dy)) > G * 0.12:
            I.append(f"{n}: trọng tâm hình lệch tâm khung ({vn(dx)}; {vn(dy)}) - chấp nhận nếu là hình có hướng (mũi tên, bong bóng thoại)")
        if med and (m["cov"] > med * 1.8 or m["cov"] < med * 0.45):
            I.append(f"{n}: độ phủ mực {vn(m['cov'] * 100)}% so với trung vị bộ {vn(med * 100)}% - trông "
                     f"{'đậm' if m['cov'] > med else 'nhạt'} hơn bộ")


def gather(folder):
    files = sorted(pathlib.Path(folder).glob("*.svg"))
    return [Icon(f) for f in files]


def run_lint(folder, cfg, render=True, page=None):
    E, W, I = [], [], []
    icons = gather(folder)
    if not icons:
        E.append(f"Không thấy tệp .svg nào trong {folder}")
        return icons, {}, E, W, I
    styles, hashes = {}, {}
    for ic in icons:
        st = lint_icon(ic, cfg, E, W, I)
        if st:
            styles.setdefault(st, []).append(ic.name)
            h = hashlib.md5(re.sub(r"\s+", "", ic.clean()).encode()).hexdigest()
            if h in hashes:
                W.append(f"{ic.name}: nội dung trùng với {hashes[h]}")
            hashes[h] = ic.name
    if len(styles) > 1:
        main = max(styles, key=lambda k: len(styles[k]))
        for k, v in styles.items():
            if k != main:
                W.append(f"Bộ icon lẫn kiểu: {len(v)} icon kiểu '{k}' ({', '.join(v[:6])}) giữa {len(styles[main])} icon kiểu '{main}'")
    names = {ic.name for ic in icons}
    for a, b in (("left", "right"), ("right", "left"), ("up", "down"), ("down", "up")):
        for n in names:
            if n.endswith("-" + a) and n[:-len(a)] + b not in names:
                I.append(f"Có {n} nhưng thiếu {n[:-len(a)] + b} - icon theo cặp nên đủ cặp")
    for n in cfg.get("tags", {}):
        if n not in names:
            W.append(f"iconset.json có tags cho '{n}' nhưng không có tệp {n}.svg")
    metrics = {}
    if render:
        own = None
        try:
            if page is None:
                from playwright.sync_api import sync_playwright
                own = sync_playwright().start()
                br = _launch_browser(own)
                page = br.new_page()
            metrics = measure(icons, cfg, page)
            lint_metrics(metrics, cfg, E, W, I)
        except ImportError:
            I.append("Chưa cài playwright - bỏ qua phần đo hình (mép, kích thước, độ đậm)")
        finally:
            if own:
                own.stop()
    return icons, metrics, E, W, I


def report(E, W, I):
    seen = set()
    for tag, arr in (("THÔNG TIN", I), ("CẢNH BÁO", W), ("LỖI", E)):
        for m in arr:
            if (tag, m) not in seen:
                seen.add((tag, m))
                print(f"{tag} {m}")
    if not E and not W:
        print("Không phát hiện lỗi. Vẫn xem bộ icon ở 16 px và 24 px trên nền sáng lẫn tối.")
    return 1 if E else 0


def cmd_lint(a):
    cfg = load_cfg(a.folder, a)
    icons, metrics, E, W, I = run_lint(a.folder, cfg, render=not a.no_render)
    print(f"Bộ '{cfg['name']}': {len(icons)} icon, lưới {cfg['grid']}, kiểu {cfg['style']}"
          + (f", nét {vn(cfg['stroke'], 2)}" if cfg["style"] == "stroke" else ""))
    return report(E, W, I)


def cmd_grid(a):
    G = a.size
    pad = G / 12
    live = G - 2 * pad
    c = G / 2
    k = live / 20
    sw = G / 240
    shapes = (f"<rect x='{pad}' y='{pad}' width='{live}' height='{live}' fill='none' stroke='#E5484D' stroke-width='{sw}'/>"
              f"<circle cx='{c}' cy='{c}' r='{live / 2}' fill='none' stroke='#3E63DD' stroke-width='{sw}'/>"
              f"<rect x='{c - 9 * k}' y='{c - 9 * k}' width='{18 * k}' height='{18 * k}' rx='{k}' fill='none' stroke='#3E63DD' stroke-width='{sw}'/>"
              f"<rect x='{c - 8 * k}' y='{pad}' width='{16 * k}' height='{live}' rx='{k}' fill='none' stroke='#30A46C' stroke-width='{sw}'/>"
              f"<rect x='{pad}' y='{c - 8 * k}' width='{live}' height='{16 * k}' rx='{k}' fill='none' stroke='#30A46C' stroke-width='{sw}'/>"
              f"<path d='M0 {c}H{G}M{c} 0V{G}M0 0L{G} {G}M{G} 0L0 {G}' stroke='#B0B4BA' stroke-width='{sw / 2}'/>")
    lines = "".join(f"<path d='M{i} 0V{G}M0 {i}H{G}' stroke='#D9D9E0' stroke-width='{sw / 2}'/>" for i in range(1, G))
    svg = (f"<svg xmlns='{SVG_NS}' viewBox='0 0 {G} {G}' width='{G * 20}' height='{G * 20}'>"
           f"<rect width='{G}' height='{G}' fill='#fff'/>{lines}{shapes}</svg>")
    out = pathlib.Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(svg, encoding="utf-8")
    print(f"Khung vẽ {G}x{G}: vùng đệm {vn(pad)}, vùng vẽ {vn(live)}; hình khoá: tròn Ø{vn(live)}, vuông {vn(18 * k)}, "
          f"chữ nhật đứng {vn(16 * k)}x{vn(live)}, nằm {vn(live)}x{vn(16 * k)} -> {out}")
    return 0


def cmd_build(a):
    cfg = load_cfg(a.folder, a)
    out = pathlib.Path(a.out)
    (out / "svg").mkdir(parents=True, exist_ok=True)
    G, pre = cfg["grid"], cfg["prefix"]
    try:
        from playwright.sync_api import sync_playwright
        pw = sync_playwright().start()
        br = _launch_browser(pw, args=["--allow-file-access-from-files"])
        page = br.new_page(viewport={"width": 1280, "height": 900})
    except ImportError:
        pw = br = page = None
    icons, metrics, E, W, I = run_lint(a.folder, cfg, render=page is not None, page=page)
    good = [ic for ic in icons if not ic.err]
    symbols, manifest, cards = "", [], ""
    for ic in good:
        svg = ic.clean()
        (out / "svg" / (ic.name + ".svg")).write_text(svg + "\n", encoding="utf-8")
        inner = svg[svg.index(">") + 1: svg.rindex("</svg>")] if svg.endswith("</svg>") else ""
        root_attrs = "".join(f' {k}="{esc(v, quote=True)}"' for k, v in ic.root.attrib.items()
                             if k in ("fill", "stroke", "stroke-width", "stroke-linecap", "stroke-linejoin"))
        symbols += f'<symbol id="{pre}-{ic.name}" viewBox="0 0 {G} {G}"{root_attrs}>{inner}</symbol>'
        manifest.append({"name": ic.name, "id": f"{pre}-{ic.name}", "tags": cfg.get("tags", {}).get(ic.name, []),
                         "bytes": len(svg.encode("utf-8"))})
        sizes = "".join(f"<span style='font-size:{s}px'>{svg}</span>" for s in (16, 20, 24, 32, 48))
        tags = ", ".join(cfg.get("tags", {}).get(ic.name, []))
        cards += (f"<div class='card'><div class='big'><i class='kl'></i>{svg}</div><p class='nm'>{esc(ic.name)}</p>"
                  f"<p class='tg'>{esc(tags)}</p><div class='sz'>{sizes}</div><div class='sz dk'>{sizes}</div></div>")
    (out / "sprite.svg").write_text(f'<svg xmlns="{SVG_NS}" style="display:none">{symbols}</svg>\n', encoding="utf-8")
    (out / "icons.json").write_text(json.dumps({"name": cfg["name"], "grid": G, "style": cfg["style"], "stroke": cfg["stroke"],
                                                "prefix": pre, "count": len(manifest), "icons": manifest},
                                               ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "icons.css").write_text(
        ".icon { width: 1em; height: 1em; display: inline-block; vertical-align: -0.125em; flex: none;\n"
        "  fill: none; stroke: currentColor; }\n"
        ".icon--sm { font-size: 16px; } .icon--md { font-size: 20px; } .icon--lg { font-size: 24px; }\n"
        "/* Dùng: <svg class=\"icon\" aria-hidden=\"true\"><use href=\"sprite.svg#%s-home\"/></svg>\n"
        "   Icon mang nghĩa và đứng một mình: thêm role=\"img\" + aria-label, hoặc nhãn chữ ẩn cho nút. */\n" % pre,
        encoding="utf-8")
    pad = cfg["padding"]
    p100 = pad / G * 100
    css = f"""
* {{ box-sizing: border-box; }} body {{ margin: 0; padding: 32px; font-family: 'Segoe UI', Arial, sans-serif; color: #1F2328; background: #fff; }}
h1 {{ font-size: 24px; font-weight: 600; margin: 0 0 4px; }} .sub {{ color: #5B6470; margin: 0 0 24px; font-size: 14px; }}
.grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 12px; }}
.card {{ border: 1px solid #E3E6EA; border-radius: 8px; padding: 12px; }}
svg {{ width: 1em; height: 1em; display: block; }}
.big {{ position: relative; width: 96px; height: 96px; font-size: 96px; margin: 0 auto 8px;
  background-image: linear-gradient(#EEF0F3 1px, transparent 1px), linear-gradient(90deg, #EEF0F3 1px, transparent 1px);
  background-size: {96 / G}px {96 / G}px; outline: 1px solid #EEF0F3; }}
.kl {{ position: absolute; inset: {p100}%; border: 1px dashed #E5484D; opacity: .7; }}
.big svg {{ position: relative; }}
.nm {{ font: 500 13px/1.3 Consolas, monospace; margin: 0; text-align: center; }}
.tg {{ font-size: 11px; color: #5B6470; margin: 2px 0 8px; text-align: center; min-height: 14px; }}
.sz {{ display: flex; align-items: center; justify-content: center; gap: 8px; padding: 8px 0; border-radius: 6px; }}
.dk {{ background: #1F2328; color: #F2F4F7; margin-top: 4px; }}
"""
    hp = out / "preview.html"
    hp.write_text(f"<!doctype html><html lang='vi'><head><meta charset='utf-8'><title>{esc(cfg['name'])}</title><style>{css}</style></head>"
                  f"<body><h1>{esc(cfg['name'])}</h1><p class='sub'>{len(good)} icon · lưới {G} · kiểu {cfg['style']}"
                  + (f" · nét {vn(cfg['stroke'], 2)} · đầu nét {cfg['linecap']}" if cfg["style"] == "stroke" else "")
                  + f" · vùng đệm {vn(pad)} (khung đỏ) · cỡ 16, 20, 24, 32, 48 px</p><div class='grid'>{cards}</div></body></html>",
                  encoding="utf-8")
    print(f"Bộ '{cfg['name']}': {len(good)} icon -> {out} (svg/, sprite.svg {vn((out / 'sprite.svg').stat().st_size / 1024)} KB, "
          f"icons.json, icons.css, preview.html)")
    if page:
        if a.png:
            page.goto(hp.resolve().as_uri())
            page.screenshot(path=str(out / "preview.png"), full_page=True)
            print(f"Ảnh xem thử -> {out / 'preview.png'}")
        if a.export:
            sizes = [int(x) for x in a.export.split(",") if x.strip().isdigit()]
            for s in sizes:
                d = out / "png" / str(s)
                d.mkdir(parents=True, exist_ok=True)
                page.set_viewport_size({"width": s, "height": s})
                for ic in good:
                    color = a.color or "#000000"
                    svg = ic.clean().replace("currentColor", color)
                    page.set_content(f"<body style='margin:0;background:transparent'><div style='width:{s}px;height:{s}px'>"
                                     + svg.replace("<svg ", f"<svg width='{s}' height='{s}' ", 1) + "</div></body>")
                    page.screenshot(path=str(d / (ic.name + ".png")), omit_background=True)
            print(f"PNG nền trong suốt -> {out / 'png'} (cỡ {', '.join(str(s) for s in sizes)} px, màu {a.color or '#000000'})")
        br.close()
        pw.stop()
    elif a.png or a.export:
        W.append("Chưa cài playwright - không xuất được PNG")
    return report(E, W, I)


def main():
    ap = argparse.ArgumentParser(description="Kiểm và đóng gói bộ icon SVG")
    sp = ap.add_subparsers(dest="cmd", required=True)
    g = sp.add_parser("grid")
    g.add_argument("--size", type=int, default=24)
    g.add_argument("--out", default="keyline.svg")
    g.set_defaults(fn=cmd_grid)
    for name, fn in (("lint", cmd_lint), ("build", cmd_build)):
        p = sp.add_parser(name)
        p.add_argument("folder")
        p.add_argument("--grid", type=int)
        p.add_argument("--stroke", type=float)
        p.add_argument("--style", choices=["stroke", "fill"])
        if name == "lint":
            p.add_argument("--no-render", action="store_true")
        else:
            p.add_argument("--out", default="dist")
            p.add_argument("--png", action="store_true")
            p.add_argument("--export")
            p.add_argument("--color")
        p.set_defaults(fn=fn)
    a = ap.parse_args()
    sys.exit(a.fn(a))


if __name__ == "__main__":
    main()
