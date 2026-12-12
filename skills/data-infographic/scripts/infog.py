"""infog.py - biểu đồ SVG và infographic dài (HTML -> PNG) từ dữ liệu JSON, theo nguyên tắc kể chuyện bằng số liệu.

    py infog.py chart   chart.json --out ./out [--png]        # 1 biểu đồ: SVG + khung (tiêu đề kết luận, nguồn) + PNG
    py infog.py compose page.json  --out ./out [--png --scale 2]   # infographic dài nhiều khối -> index.html (+ PNG)
    py infog.py check   spec.json                              # lint: tiêu đề là kết luận, nguồn, đơn vị, số phần, tổng %, trục
    py infog.py themes                                         # màu theme + tỉ lệ tương phản

Loại biểu đồ ("type"): hbar, column, line, donut, waffle, stacked, dumbbell. Trường chung: title (câu KẾT LUẬN),
subtitle, unit, decimals, source, highlight ("max" | "all" | tên | [tên...]), data / series, illustrative (true = số liệu minh hoạ).
  hbar/column  data:[{label,value}], sort, max
  line         x:[nhãn], series:[{name,values:[...]}], zero (true = trục từ 0), highlight: tên chuỗi
  donut        data:[{label,value}] (<= 5 phần), center:{value,label}
  waffle       data:[{label,value}] (giá trị theo % của 100) hoặc value:37 + label
  stacked      parts:[tên...], rows:[{label,parts:[số...]}], normalize (mặc định true: 100%)
  dumbbell     a_name, b_name, data:[{label,a,b}]
Khối trong compose: header, stats, chart (đặt loại biểu đồ ở "kind": hbar|column|...), text, timeline, steps, callout, footer
(xem assets/infographic.example.json). Ở lệnh chart riêng, loại biểu đồ nằm ở "type".

Số kiểu Việt: 1.250 (chấm hàng nghìn), 3,5 (phẩy thập phân). Chỉ dùng thư viện chuẩn; --png cần Edge + `pip install playwright`.
Mã thoát check: 1 nếu có LỖI.
"""
import argparse
import html
import json
import math
import pathlib
import re
import shutil
import sys
import unicodedata

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

HERE = pathlib.Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets"

THEMES = {
    "ink": dict(bg="#FBF7F0", fg="#1F1B16", muted="#5E554A", grid="#E3DACB", gray="#8C8478", gray2="#C9C0B1", accent="#9C4F1E",
                card="#F1E9DC", cat=["#9C4F1E", "#2F6B45", "#1F5FA8", "#8A6A00", "#6B4C9A", "#B02A3A"]),
    "night": dict(bg="#101826", fg="#EEF2F8", muted="#A9B6CA", grid="#2D3B55", gray="#7F8DA3", gray2="#3A4A66", accent="#FFB066",
                  card="#1A2538", cat=["#FFB066", "#6FD39A", "#7FB2FF", "#F2D45C", "#C3A0F0", "#FF8A9A"]),
}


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


def hex_rgb(h):
    h = h.lstrip("#")
    return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]


def lum(h):
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in hex_rgb(h)]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def cr(a, b):
    la, lb = lum(a), lum(b)
    if la < lb:
        la, lb = lb, la
    return (la + 0.05) / (lb + 0.05)


def on_color(bg, th):
    """Chữ trắng hay chữ tối trên nền bg, chọn cái tương phản hơn."""
    w, d = "#FFFFFF", "#111111"
    return w if cr(w, bg) >= cr(d, bg) else d


def e(s):
    return html.escape(unicodedata.normalize("NFC", str(s)), quote=True)


def fmt(v, dec=0, unit="", prefix=False):
    s = f"{abs(v):,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    if v < 0:
        s = "−" + s
    if not unit:
        return s
    if unit in ("%", "đ", "₫"):
        return s + unit
    return f"{unit}{s}" if prefix else f"{s} {unit}"


def wrap(text, n):
    words, lines, cur = str(text).split(), [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > n:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        lines.append(cur)
    return lines or [""]


def pick_hl(spec, labels):
    h = spec.get("highlight", "max")
    if h == "all":
        return set(labels)
    if isinstance(h, list):
        return set(h)
    if h == "max":
        return {None}
    return {h}


FONT = "'Be Vietnam Pro','Segoe UI',Arial,sans-serif"


def T(x, y, s, size=20, fill="#000", anchor="start", weight=400, extra=""):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" {extra}>{e(s)}</text>'


def svg_wrap(body, W, H, title, desc):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H:.0f}" width="{W}" height="{H:.0f}" role="img" '
            f'aria-labelledby="t d"><title id="t">{e(title)}</title><desc id="d">{e(desc)}</desc>{body}</svg>')


def describe(spec):
    t = spec.get("type")
    u, d = spec.get("unit", ""), spec.get("decimals", 0)
    if t in ("hbar", "column", "donut"):
        return "; ".join(f'{x["label"]}: {fmt(x["value"], d, u)}' for x in spec.get("data", []))
    if t == "waffle":
        if spec.get("data"):
            return "; ".join(f'{x["label"]}: {fmt(x["value"], d, "%")}' for x in spec["data"])
        return f'{spec.get("label", "")}: {fmt(spec.get("value", 0), d, "%")}'
    if t == "line":
        return "; ".join(f'{s["name"]} từ {fmt(s["values"][0], d, u)} ({spec["x"][0]}) đến {fmt(s["values"][-1], d, u)} ({spec["x"][-1]})' for s in spec.get("series", []))
    if t == "stacked":
        return "; ".join(f'{r["label"]}: ' + ", ".join(f"{p} {fmt(v, d, u)}" for p, v in zip(spec["parts"], r["parts"])) for r in spec.get("rows", []))
    if t == "dumbbell":
        return "; ".join(f'{x["label"]}: {spec.get("a_name", "A")} {fmt(x["a"], d, u)}, {spec.get("b_name", "B")} {fmt(x["b"], d, u)}' for x in spec.get("data", []))
    return ""


# ------------------------------------------------------------------ biểu đồ
def hbar(spec, th, W):
    data = list(spec["data"])
    if spec.get("sort", True):
        data.sort(key=lambda x: -x["value"])
    u, dec = spec.get("unit", ""), spec.get("decimals", 0)
    fs = 22
    longest = max(len(x["label"]) for x in data)
    label_w = min(max(longest * fs * 0.52, 120), W * 0.36)
    chars = max(int(label_w / (fs * 0.52)), 6)
    val_w = 28 + max(len(fmt(x["value"], dec, u)) for x in data) * fs * 0.62
    x0 = label_w + 18
    plot_w = W - x0 - val_w
    vmax = spec.get("max") or max(x["value"] for x in data)
    hl = pick_hl(spec, [x["label"] for x in data])
    top = max(data, key=lambda x: x["value"])["label"]
    y, out = 6, []
    for x in data:
        lines = wrap(x["label"], chars)
        rh = max(54, len(lines) * 27 + 18)
        mid = y + rh / 2
        is_hl = x["label"] in hl or (None in hl and x["label"] == top)
        col = th["accent"] if is_hl else th["gray"]
        bl = max(x["value"] / vmax * plot_w, 2)
        ly = mid - (len(lines) - 1) * 13.5 + 7
        for k, ln in enumerate(lines):
            out.append(T(label_w, ly + k * 27, ln, fs, th["fg"], "end", 500 if is_hl else 400))
        out.append(f'<rect x="{x0}" y="{mid - 16}" width="{bl:.1f}" height="32" rx="4" fill="{col}"/>')
        out.append(T(x0 + bl + 10, mid + 8, fmt(x["value"], dec, u), fs, th["fg"], "start", 700 if is_hl else 500))
        y += rh
    out.append(f'<line x1="{x0}" y1="0" x2="{x0}" y2="{y}" stroke="{th["fg"]}" stroke-width="1.5"/>')
    return svg_wrap("".join(out), W, y + 6, spec["title"], describe(spec))


def column(spec, th, W):
    data = list(spec["data"])
    if spec.get("sort", False):
        data.sort(key=lambda x: -x["value"])
    u, dec = spec.get("unit", ""), spec.get("decimals", 0)
    n = len(data)
    plot_h, top = 340, 44
    vmax = spec.get("max") or max(x["value"] for x in data)
    slot = W / n
    bw = min(96, slot * 0.62)
    hl = pick_hl(spec, [x["label"] for x in data])
    topl = max(data, key=lambda x: x["value"])["label"]
    chars = max(int(slot / 11), 5)
    maxl = max(len(wrap(x["label"], chars)) for x in data)
    out = []
    for i, x in enumerate(data):
        cx = slot * (i + 0.5)
        h = max(x["value"] / vmax * plot_h, 2)
        is_hl = x["label"] in hl or (None in hl and x["label"] == topl)
        out.append(f'<rect x="{cx - bw / 2:.1f}" y="{top + plot_h - h:.1f}" width="{bw:.1f}" height="{h:.1f}" rx="4" fill="{th["accent"] if is_hl else th["gray"]}"/>')
        out.append(T(cx, top + plot_h - h - 10, fmt(x["value"], dec, u), 22, th["fg"], "middle", 700 if is_hl else 500))
        for k, ln in enumerate(wrap(x["label"], chars)):
            out.append(T(cx, top + plot_h + 30 + k * 24, ln, 20, th["fg"] if is_hl else th["muted"], "middle", 500 if is_hl else 400))
    out.append(f'<line x1="0" y1="{top + plot_h}" x2="{W}" y2="{top + plot_h}" stroke="{th["fg"]}" stroke-width="1.5"/>')
    return svg_wrap("".join(out), W, top + plot_h + 30 + maxl * 24 + 10, spec["title"], describe(spec))


def nice_ticks(lo, hi, n=4):
    if hi == lo:
        hi = lo + 1
    raw = (hi - lo) / n
    mag = 10 ** math.floor(math.log10(raw))
    step = min((s * mag for s in (1, 2, 2.5, 5, 10) if s * mag >= raw), default=raw)
    start = math.floor(lo / step) * step
    ticks, v = [], start
    while True:
        ticks.append(v)
        if v >= hi - step * 0.001:
            break
        v += step
    return ticks


def line(spec, th, W):
    xs, series = spec["x"], spec["series"]
    u, dec = spec.get("unit", ""), spec.get("decimals", 0)
    H, L, R, Tp, B = 430, 70, 190, 20, 56
    allv = [v for s in series for v in s["values"]]
    lo = 0 if spec.get("zero", False) else min(allv)
    ticks = nice_ticks(lo, max(allv), 4)
    ymin, ymax = (0 if spec.get("zero", False) else ticks[0]), ticks[-1]
    pw, ph = W - L - R, H - Tp - B
    X = lambda i: L + (pw * i / (len(xs) - 1) if len(xs) > 1 else pw / 2)
    Y = lambda v: Tp + ph - (v - ymin) / (ymax - ymin) * ph
    out = []
    for t in ticks:
        out.append(f'<line x1="{L}" y1="{Y(t):.1f}" x2="{W - R}" y2="{Y(t):.1f}" stroke="{th["grid"]}" stroke-width="1.5"/>')
        out.append(T(L - 10, Y(t) + 6, fmt(t, dec if dec else (1 if t != int(t) else 0), ""), 18, th["muted"], "end"))
    step = max(1, math.ceil(len(xs) / 8))
    for i, xl in enumerate(xs):
        if i % step == 0 or i == len(xs) - 1:
            out.append(T(X(i), H - B + 30, xl, 18, th["muted"], "middle"))
    hl = spec.get("highlight")
    labels = []
    for k, s in enumerate(series):
        is_hl = (hl == s["name"]) if hl else True
        col = (th["accent"] if is_hl and hl else th["cat"][k % len(th["cat"])]) if (hl or len(series) > 1) else th["accent"]
        if hl and not is_hl:
            col = th["gray"]
        pts = " ".join(f"{X(i):.1f},{Y(v):.1f}" for i, v in enumerate(s["values"]))
        out.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="{5 if (is_hl and hl) or not hl else 3.5}" stroke-linejoin="round" stroke-linecap="round"/>')
        lx, ly = X(len(xs) - 1), Y(s["values"][-1])
        out.append(f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="6.5" fill="{col}"/>')
        labels.append([ly, s["name"], s["values"][-1], col, is_hl])
    labels.sort(key=lambda a: a[0])
    for i in range(1, len(labels)):
        if labels[i][0] - labels[i - 1][0] < 46:
            labels[i][0] = labels[i - 1][0] + 46
    for ly, name, v, col, is_hl in labels:
        out.append(T(W - R + 16, ly + 2, name, 20, th["fg"] if is_hl else th["muted"], "start", 700 if is_hl else 400))
        out.append(T(W - R + 16, ly + 24, fmt(v, dec, u), 18, th["muted"], "start"))
    return svg_wrap("".join(out), W, H, spec["title"], describe(spec))


def arc(cx, cy, R, r, a0, a1):
    def pt(a, rad):
        return cx + rad * math.cos(a), cy + rad * math.sin(a)
    if a1 - a0 >= 2 * math.pi - 1e-6:
        a1 = a0 + 2 * math.pi - 1e-4
    x0, y0, x1, y1 = (*pt(a0, R), *pt(a1, R))
    x2, y2, x3, y3 = (*pt(a1, r), *pt(a0, r))
    big = 1 if a1 - a0 > math.pi else 0
    return f"M{x0:.1f},{y0:.1f}A{R},{R} 0 {big} 1 {x1:.1f},{y1:.1f}L{x2:.1f},{y2:.1f}A{r},{r} 0 {big} 0 {x3:.1f},{y3:.1f}Z"


def donut(spec, th, W):
    data = spec["data"]
    u, dec = spec.get("unit", "%"), spec.get("decimals", 0)
    tot = sum(x["value"] for x in data)
    R, r, cx, cy, H = 170, 108, 190, 190, 380
    out, a = [], -math.pi / 2
    hl = pick_hl(spec, [x["label"] for x in data])
    topl = max(data, key=lambda x: x["value"])["label"]
    use_gray = "highlight" in spec
    shades = [th["gray"], th["gray2"], th["grid"], th["muted"]]
    for i, x in enumerate(data):
        sweep = x["value"] / tot * 2 * math.pi
        is_hl = x["label"] in hl or (None in hl and x["label"] == topl)
        if use_gray:
            col = th["accent"] if is_hl else shades[i % len(shades)]
        else:
            col = th["cat"][i % len(th["cat"])]
        out.append(f'<path d="{arc(cx, cy, R, r, a, a + sweep)}" fill="{col}" stroke="{th["bg"]}" stroke-width="3"/>')
        x["_c"] = col
        a += sweep
    c = spec.get("center")
    if c:
        out.append(T(cx, cy + 10, c.get("value", ""), 48 if len(str(c.get("value", ""))) <= 5 else 32, th["fg"], "middle", 700))
        out.append(T(cx, cy + 42, c.get("label", ""), 20, th["muted"], "middle"))
    ly = 70
    for x in data:
        pct = x["value"] / tot * 100 if u == "%" else x["value"]
        out.append(f'<rect x="{cx + R + 50}" y="{ly - 18}" width="22" height="22" rx="4" fill="{x["_c"]}"/>')
        out.append(T(cx + R + 84, ly, f'{x["label"]}', 22, th["fg"], "start", 500))
        out.append(T(cx + R + 84, ly + 26, fmt(x["value"] if u != "%" else pct, dec, u), 22, th["muted"], "start", 700))
        ly += 62
    return svg_wrap("".join(out), W, max(H, ly), spec["title"], describe(spec))


def waffle(spec, th, W):
    cols, cell, gap = spec.get("cols", 10), 40, 6
    if spec.get("data"):
        items = [(x["label"], x["value"]) for x in spec["data"]]
    else:
        items = [(spec.get("label", ""), spec["value"])]
    total_cells = cols * cols
    counts, acc = [], 0
    for _, v in items:
        n = round(v / 100 * total_cells)
        counts.append(n)
        acc += n
    cols_cat = [th["accent"]] + th["cat"][1:] if len(items) > 1 else [th["accent"]]
    seq = []
    for i, n in enumerate(counts):
        seq += [i] * n
    seq += [-1] * (total_cells - len(seq))
    out = []
    for k in range(total_cells):
        row, col = divmod(k, cols)
        ry = cols - 1 - row     # đầy từ dưới lên
        i = seq[k]
        fill = cols_cat[i % len(cols_cat)] if i >= 0 else th["gray2"]
        out.append(f'<rect x="{col * (cell + gap)}" y="{ry * (cell + gap)}" width="{cell}" height="{cell}" rx="6" fill="{fill}"/>')
    gx = cols * (cell + gap) + 40
    y = 70
    for i, (lab, v) in enumerate(items):
        out.append(T(gx, y, fmt(v, spec.get("decimals", 0), "%"), 64, cols_cat[i % len(cols_cat)] if th["bg"] > "#888" else cols_cat[i % len(cols_cat)], "start", 700))
        for k, ln in enumerate(wrap(lab, 26)):
            out.append(T(gx, y + 36 + k * 28, ln, 24, th["fg"], "start"))
        y += 120 + 28 * (len(wrap(lab, 26)) - 1)
    out.append(T(gx, cols * (cell + gap) - 6, "Mỗi ô = 1% (100 ô)", 18, th["muted"], "start"))
    return svg_wrap("".join(out), W, max(cols * (cell + gap), y), spec["title"], describe(spec))


def stacked(spec, th, W):
    parts, rows = spec["parts"], spec["rows"]
    u, dec = spec.get("unit", "%"), spec.get("decimals", 0)
    norm = spec.get("normalize", True)
    fs = 20
    label_w = min(max(max(len(r["label"]) for r in rows) * fs * 0.52, 110), W * 0.3)
    x0, pw = label_w + 16, W - label_w - 16
    cols = [th["accent"]] + th["cat"][1:]
    out, x = [], x0
    for i, p in enumerate(parts):
        out.append(f'<rect x="{x}" y="0" width="22" height="22" rx="4" fill="{cols[i % len(cols)]}"/>')
        out.append(T(x + 30, 18, p, 20, th["fg"]))
        x += 30 + len(p) * 11.5 + 28
    y = 56
    gmax = max(sum(r["parts"]) for r in rows)
    for r in rows:
        tot = sum(r["parts"])
        out.append(T(label_w, y + 31, r["label"], fs, th["fg"], "end", 500))
        xx = x0
        for i, v in enumerate(r["parts"]):
            w = (v / tot if norm else v / gmax) * pw
            col = cols[i % len(cols)]
            out.append(f'<rect x="{xx:.1f}" y="{y}" width="{w:.1f}" height="44" fill="{col}" stroke="{th["bg"]}" stroke-width="2"/>')
            if w > 62:
                val = v / tot * 100 if norm else v
                out.append(T(xx + w / 2, y + 29, fmt(val, dec, "%" if norm else u), 20, on_color(col, th), "middle", 700))
            xx += w
        y += 66
    return svg_wrap("".join(out), W, y + 4, spec["title"], describe(spec))


def dumbbell(spec, th, W):
    data = list(spec["data"])
    u, dec = spec.get("unit", ""), spec.get("decimals", 0)
    an, bn = spec.get("a_name", "Trước"), spec.get("b_name", "Sau")
    fs = 22
    label_w = min(max(max(len(x["label"]) for x in data) * fs * 0.52, 120), W * 0.34)
    x0, pw = label_w + 24, W - label_w - 24 - 90
    vals = [v for x in data for v in (x["a"], x["b"])]
    lo, hi = (0 if spec.get("zero", True) else min(vals)), max(vals)
    X = lambda v: x0 + 40 + (v - lo) / (hi - lo) * (pw - 60)
    out = [f'<circle cx="{x0}" cy="12" r="10" fill="{th["gray"]}"/>', T(x0 + 18, 19, an, 20, th["fg"]),
           f'<circle cx="{x0 + 40 + len(an) * 12 + 30}" cy="12" r="10" fill="{th["accent"]}"/>', T(x0 + 58 + len(an) * 12 + 30, 19, bn, 20, th["fg"])]
    y = 62
    for x in sorted(data, key=lambda z: -(z["b"] - z["a"])) if spec.get("sort", True) else data:
        lines = wrap(x["label"], max(int(label_w / (fs * 0.52)), 6))
        out.append(T(label_w, y + 8 - (len(lines) - 1) * 13, lines[0], fs, th["fg"], "end", 500))
        for k, ln in enumerate(lines[1:], 1):
            out.append(T(label_w, y + 8 - (len(lines) - 1) * 13 + k * 27, ln, fs, th["fg"], "end", 500))
        xa, xb = X(x["a"]), X(x["b"])
        out.append(f'<line x1="{xa:.1f}" y1="{y}" x2="{xb:.1f}" y2="{y}" stroke="{th["gray2"]}" stroke-width="8" stroke-linecap="round"/>')
        out.append(f'<circle cx="{xa:.1f}" cy="{y}" r="12" fill="{th["gray"]}"/><circle cx="{xb:.1f}" cy="{y}" r="12" fill="{th["accent"]}"/>')
        left, right = (xa, xb) if xa <= xb else (xb, xa)
        lv, rv = (x["a"], x["b"]) if xa <= xb else (x["b"], x["a"])
        out.append(T(left - 20, y + 7, fmt(lv, dec, u), 20, th["muted"], "end"))
        out.append(T(right + 20, y + 7, fmt(rv, dec, u), 20, th["fg"], "start", 700))
        y += 60 + 27 * (len(lines) - 1)
    return svg_wrap("".join(out), W, y, spec["title"], describe(spec))


CHARTS = {"hbar": hbar, "column": column, "line": line, "donut": donut, "waffle": waffle, "stacked": stacked, "dumbbell": dumbbell}


def figure(spec, th, W):
    svg = CHARTS[spec["type"]](spec, th, W)
    ill = '<span class="ill">Số liệu minh hoạ</span>' if spec.get("illustrative") else ""
    src = f'<figcaption>{ill}Nguồn: {e(spec["source"])}</figcaption>' if spec.get("source") else (f"<figcaption>{ill}</figcaption>" if ill else "")
    return (f'<figure class="chart"><h3>{e(spec.get("title", ""))}</h3>'
            + (f'<p class="sub">{e(spec["subtitle"])}</p>' if spec.get("subtitle") else "") + svg + src + "</figure>"), svg


# ------------------------------------------------------------------ compose
def css(th, W):
    return f"""
:root{{--bg:{th['bg']};--fg:{th['fg']};--muted:{th['muted']};--accent:{th['accent']};--card:{th['card']};--grid:{th['grid']}}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:{W}px;margin:0 auto;background:var(--bg);color:var(--fg);font-family:{FONT};-webkit-font-smoothing:antialiased}}
.page{{padding:72px 64px 56px;display:flex;flex-direction:column;gap:64px}}
.hdr .kicker{{font-size:24px;letter-spacing:.14em;text-transform:uppercase;color:var(--accent);font-weight:500;margin-bottom:22px;line-height:1.4}}
.hdr h1{{font-family:'Playfair Display',Georgia,serif;font-weight:500;font-size:66px;line-height:1.18;letter-spacing:-.01em;text-wrap:balance;padding-top:.06em}}
.hdr .lede{{font-size:30px;line-height:1.5;color:var(--muted);margin-top:26px}}
.hdr .rule{{width:96px;height:6px;border-radius:3px;background:var(--accent);margin-top:34px}}
.stats{{display:grid;gap:28px;grid-template-columns:repeat(var(--n,3),1fr)}}
.stat{{background:var(--card);border-radius:20px;padding:30px 28px}}
.stat b{{display:block;font-family:'Playfair Display',Georgia,serif;font-weight:500;font-size:68px;line-height:1.1;color:var(--accent);white-space:nowrap;padding-top:.04em}}
.stat span{{display:block;font-size:24px;line-height:1.4;margin-top:10px}}
.chart h3{{font-family:'Playfair Display',Georgia,serif;font-weight:500;font-size:38px;line-height:1.25;text-wrap:balance;padding-top:.05em}}
.chart .sub{{font-size:24px;color:var(--muted);line-height:1.4;margin:8px 0 22px}}
.chart svg{{display:block;width:100%;height:auto;margin-top:22px}}.chart .sub+svg{{margin-top:0}}
.chart figcaption{{font-size:20px;color:var(--muted);margin-top:18px;line-height:1.4}}
.ill{{display:inline-block;border:1.5px solid var(--muted);border-radius:999px;padding:1px 12px;margin-right:12px;font-size:18px}}
.txt h2{{font-family:'Playfair Display',Georgia,serif;font-weight:500;font-size:38px;line-height:1.25;margin-bottom:16px;padding-top:.05em}}
.txt p{{font-size:28px;line-height:1.55}}
.callout{{background:var(--accent);color:{on_color(th['accent'], th)};border-radius:24px;padding:40px 44px;font-family:'Playfair Display',Georgia,serif;font-size:40px;line-height:1.35;text-wrap:balance}}
.tl{{list-style:none;border-left:4px solid var(--grid);padding-left:36px;display:flex;flex-direction:column;gap:30px;margin-left:12px}}
.tl li{{position:relative}}.tl li::before{{content:"";position:absolute;left:-52px;top:10px;width:22px;height:22px;border-radius:50%;background:var(--accent);border:5px solid var(--bg)}}
.tl b{{display:block;font-size:26px;color:var(--accent);font-weight:500;margin-bottom:4px}}.tl span{{font-size:28px;line-height:1.45}}
.steps{{list-style:none;display:flex;flex-direction:column;gap:22px;counter-reset:s}}
.steps li{{counter-increment:s;display:grid;grid-template-columns:72px 1fr;gap:24px;align-items:start;background:var(--card);border-radius:20px;padding:26px 28px}}
.steps li::before{{content:counter(s);width:72px;height:72px;border-radius:50%;background:var(--accent);color:{on_color(th['accent'], th)};display:grid;place-items:center;font-family:'Playfair Display',Georgia,serif;font-size:36px}}
.steps b{{display:block;font-size:28px;line-height:1.3;font-weight:500;margin-bottom:4px}}.steps span{{font-size:24px;line-height:1.45;color:var(--muted)}}
.ftr{{border-top:2px solid var(--grid);padding-top:26px;font-size:20px;line-height:1.5;color:var(--muted)}}
"""


def block(b, th, W, page):
    t = b.get("type")
    if t == "header":
        return ('<header class="hdr">' + (f'<div class="kicker">{e(b["kicker"])}</div>' if b.get("kicker") else "")
                + f'<h1>{e(b.get("title", page.get("title", "")))}</h1>' + (f'<p class="lede">{e(b["lede"])}</p>' if b.get("lede") else "") + '<div class="rule"></div></header>')
    if t == "stats":
        it = b["items"]
        return f'<div class="stats" style="--n:{len(it)}">' + "".join(f'<div class="stat"><b>{e(x["value"])}</b><span>{e(x["label"])}</span></div>' for x in it) + "</div>"
    if t == "chart":
        b = dict(b, type=b.get("kind", "hbar"))
        if page.get("illustrative") and "illustrative" not in b:
            b["illustrative"] = True
        return figure(b, th, W - 128)[0]
    if t == "text":
        return f'<section class="txt"><h2>{e(b.get("heading", ""))}</h2><p>{e(b.get("body", ""))}</p></section>'
    if t == "callout":
        return f'<div class="callout">{e(b["text"])}</div>'
    if t == "timeline":
        return ('<section class="txt">' + (f'<h2>{e(b["heading"])}</h2>' if b.get("heading") else "") + '<ul class="tl">'
                + "".join(f'<li><b>{e(x["label"])}</b><span>{e(x["text"])}</span></li>' for x in b["items"]) + "</ul></section>")
    if t == "steps":
        return ('<section class="txt">' + (f'<h2>{e(b["heading"])}</h2>' if b.get("heading") else "") + '<ol class="steps">'
                + "".join(f'<li><div><b>{e(x["title"])}</b><span>{e(x.get("text", ""))}</span></div></li>' for x in b["items"]) + "</ol></section>")
    if t == "footer":
        ill = '<span class="ill">Số liệu minh hoạ</span> ' if page.get("illustrative") else ""
        return (f'<footer class="ftr">{ill}' + (f'Nguồn: {e(b["source"])}<br>' if b.get("source") else "")
                + (f'{e(b["credit"])}' if b.get("credit") else "") + "</footer>")
    return f"<!-- khối không biết: {e(t)} -->"


def render_png(url, png, W, scale, full=True):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = _launch_browser(p, args=["--allow-file-access-from-files"])
        pg = b.new_page(viewport={"width": W, "height": 800}, device_scale_factor=scale)
        pg.goto(url)
        pg.evaluate("document.fonts.ready")
        pg.wait_for_timeout(400)
        pg.locator(".page").first.screenshot(path=str(png))
        b.close()


def cmd_chart(a):
    spec = json.loads(pathlib.Path(a.spec).read_text(encoding="utf-8"))
    th = THEMES[spec.get("theme", "ink")]
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    shutil.copytree(ASSETS / "fonts", out / "fonts", dirs_exist_ok=True)
    W = spec.get("width", 880)
    fig, svg = figure(spec, th, W)
    (out / "chart.svg").write_text(svg, encoding="utf-8")
    page = (f'<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><title>{e(spec.get("title", ""))}</title>'
            f'<link rel="stylesheet" href="fonts/fonts.css"><style>{css(th, W + 128)}.page{{padding:48px 64px;gap:0}}</style></head>'
            f'<body><div class="page">{fig}</div></body></html>')
    (out / "chart.html").write_text(page, encoding="utf-8")
    print(f"SVG: {out / 'chart.svg'} · HTML: {out / 'chart.html'}")
    if a.png:
        render_png((out / "chart.html").resolve().as_uri(), out / "chart.png", W + 128, a.scale)
        print(f"PNG: {out / 'chart.png'}")
    lint_one(spec, "chart", [], [], quiet=False)


def cmd_compose(a):
    spec = json.loads(pathlib.Path(a.spec).read_text(encoding="utf-8"))
    th = THEMES[spec.get("theme", "ink")]
    W = spec.get("width", 1080)
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    shutil.copytree(ASSETS / "fonts", out / "fonts", dirs_exist_ok=True)
    body = "".join(block(b, th, W, spec) for b in spec["blocks"])
    page = (f'<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{e(spec.get("title", "Infographic"))}</title><link rel="stylesheet" href="fonts/fonts.css"><style>{css(th, W)}</style></head>'
            f'<body><main class="page">{body}</main></body></html>')
    (out / "index.html").write_text(page, encoding="utf-8")
    print(f"HTML: {out / 'index.html'} ({len(spec['blocks'])} khối, rộng {W}px)")
    if a.png:
        render_png((out / "index.html").resolve().as_uri(), out / "infographic.png", W, a.scale)
        print(f"PNG: {out / 'infographic.png'} (rộng {W * a.scale}px)")
    n = lint_spec(spec, quiet=True)
    if n:
        print(f"{n} điểm cần xem: py infog.py check {a.spec}")


# ------------------------------------------------------------------ check
def lint_one(c, where, errs, warns, quiet=True):
    E = lambda m: errs.append(f"{where}: {m}")
    W_ = lambda m: warns.append(f"{where}: {m}")
    t = c.get("type")
    if t not in CHARTS:
        E(f"loại biểu đồ không biết: {t}")
        return
    title = c.get("title", "")
    if len(title.split()) < 5:
        W_("tiêu đề quá ngắn/ là nhãn chủ đề; viết thành câu KẾT LUẬN (ví dụ 'Trà xanh dẫn đầu với 42% lượt chọn')")
    if len(title.split()) > 18:
        W_("tiêu đề dài (> 18 từ)")
    if not c.get("source") and not c.get("illustrative"):
        W_("thiếu nguồn ('source') hoặc chưa đánh dấu số liệu minh hoạ ('illustrative': true)")
    if not c.get("unit") and t not in ("waffle", "donut", "stacked"):
        W_("thiếu đơn vị ('unit'): người đọc không biết đo bằng gì")
    d = c.get("data", [])
    if t in ("hbar", "column", "donut"):
        labs = [x.get("label") for x in d]
        if len(labs) != len(set(labs)):
            E("nhãn trùng nhau")
        if any(x["value"] < 0 for x in d) and t != "line":
            W_("có giá trị âm: cột/ donut cần xử lý riêng")
        if t == "donut":
            if len(d) > 5:
                W_(f"donut {len(d)} phần (> 5): khó so sánh; gộp phần nhỏ vào 'Khác' hoặc dùng hbar")
            if len(d) < 2:
                E("donut cần >= 2 phần")
            if c.get("unit", "%") == "%" and abs(sum(x["value"] for x in d) - 100) > 1 and sum(x["value"] for x in d) > 0:
                W_(f"tổng các phần = {sum(x['value'] for x in d):g}, không phải 100: có thể thiếu phần 'Khác'? (donut tự quy về %)")
        if t == "hbar" and len(d) > 12:
            W_(f"hbar {len(d)} hàng (> 12): chỉ hiện top hoặc chia nhóm")
        if t == "column" and len(d) > 12:
            W_(f"column {len(d)} cột (> 12): dùng line hoặc hbar")
        if t == "column" and c.get("max") and c["max"] < max(x["value"] for x in d):
            E("max nhỏ hơn giá trị lớn nhất")
        if c.get("highlight") not in (None, "max", "all") and not (isinstance(c["highlight"], list) or c["highlight"] in labs):
            W_(f"highlight '{c.get('highlight')}' không khớp nhãn nào")
        if t in ("hbar", "column") and "highlight" not in c:
            pass
    if t == "waffle":
        vals = [x["value"] for x in d] if d else [c.get("value", 0)]
        if sum(vals) > 100.5 or any(v < 0 for v in vals):
            E("waffle: giá trị phải là % (0-100) và tổng <= 100")
    if t == "line":
        if len(c.get("series", [])) > 4:
            W_("line > 4 chuỗi: tô sáng một chuỗi, các chuỗi còn lại xám")
        for s in c.get("series", []):
            if len(s["values"]) != len(c["x"]):
                E(f"chuỗi '{s['name']}' có {len(s['values'])} giá trị nhưng trục x có {len(c['x'])}")
        if len(c.get("x", [])) < 3:
            W_("line ít hơn 3 điểm: dùng dumbbell/ cột")
        if not c.get("zero", False):
            W_("line không bắt đầu từ 0: ghi chú rõ trên biểu đồ; cột/ thanh thì BẮT BUỘC từ 0")
    if t == "stacked":
        for r in c.get("rows", []):
            if len(r["parts"]) != len(c["parts"]):
                E(f"hàng '{r['label']}' sai số phần")
        if len(c.get("parts", [])) > 5:
            W_("stacked > 5 phần: khó đọc")
    if t == "dumbbell" and len(d) > 12:
        W_("dumbbell > 12 hàng")
    if c.get("illustrative") is None and not c.get("source"):
        pass


def lint_spec(spec, quiet=False):
    errs, warns = [], []
    blocks = spec.get("blocks")
    if blocks is None:
        lint_one(spec, "biểu đồ", errs, warns)
    else:
        if not any(b.get("type") == "footer" for b in blocks):
            warns.append("không có khối 'footer' (nguồn, tác giả, năm)")
        if not blocks or blocks[0].get("type") != "header":
            warns.append("nên bắt đầu bằng khối 'header' (tiêu đề + dẫn nhập)")
        nchart = 0
        for i, b in enumerate(blocks, 1):
            if b.get("type") == "chart":
                nchart += 1
                bb = dict(b, type=b.get("kind", "hbar"))
                if spec.get("illustrative"):
                    bb["illustrative"] = True
                lint_one(bb, f"khối {i}", errs, warns)
            if b.get("type") == "stats" and len(b.get("items", [])) not in (2, 3, 4):
                warns.append(f"khối {i}: stats nên 2-4 số")
            if b.get("type") == "stats":
                for x in b.get("items", []):
                    if len(str(x["value"])) > 9:
                        warns.append(f"khối {i}: số '{x['value']}' dài; số lớn nên ngắn (<= 6-8 ký tự)")
        if nchart > 6:
            warns.append(f"{nchart} biểu đồ: infographic dài trên 6 biểu đồ dễ mỏi; tách thành chuỗi")
        if not spec.get("illustrative") and not any(b.get("source") for b in blocks if b.get("type") in ("footer",)) and not all(b.get("source") for b in blocks if b.get("type") == "chart"):
            warns.append("chưa đủ nguồn dữ liệu: ghi 'source' mỗi biểu đồ hoặc ở footer; hoặc đặt 'illustrative': true")
    if not quiet:
        for m in errs:
            print("LỖI    ", m)
        for m in warns:
            print("CẢNH BÁO", m)
        if not errs and not warns:
            print("Không có vấn đề.")
    return len(errs) + len(warns) if quiet else (errs, warns)


def cmd_check(a):
    spec = json.loads(pathlib.Path(a.spec).read_text(encoding="utf-8"))
    errs, warns = lint_spec(spec)
    sys.exit(1 if errs else 0)


def cmd_themes(a):
    for name, th in THEMES.items():
        print(f"\n[{name}] nền {th['bg']} chữ {th['fg']}")
        print(f"   chữ/nền {cr(th['fg'], th['bg']):.2f} · muted/nền {cr(th['muted'], th['bg']):.2f}")
        print(f"   đối tượng đồ hoạ (cần >= 3:1 so với nền): accent {cr(th['accent'], th['bg']):.2f} · gray {cr(th['gray'], th['bg']):.2f}")
        for i, c in enumerate(th["cat"]):
            print(f"   cat{i + 1} {c}  {cr(c, th['bg']):.2f}:1 {'ok' if cr(c, th['bg']) >= 3 else 'THẤP'}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    c = sp.add_parser("chart")
    c.add_argument("spec")
    c.add_argument("--out", default="chart")
    c.add_argument("--png", action="store_true")
    c.add_argument("--scale", type=float, default=2)
    c.set_defaults(fn=cmd_chart)
    d = sp.add_parser("compose")
    d.add_argument("spec")
    d.add_argument("--out", default="infographic")
    d.add_argument("--png", action="store_true")
    d.add_argument("--scale", type=float, default=1)
    d.set_defaults(fn=cmd_compose)
    k = sp.add_parser("check")
    k.add_argument("spec")
    k.set_defaults(fn=cmd_check)
    sp.add_parser("themes").set_defaults(fn=cmd_themes)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
