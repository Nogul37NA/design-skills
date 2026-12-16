"""mapkit.py - dựng bản đồ SVG/PNG/PDF từ GeoJSON: bản đồ chỉ dẫn (địa điểm, đường, sông, khu vực, điểm đánh số)
và bản đồ số liệu theo vùng (choropleth) có phân lớp, chú giải, thước tỉ lệ, mũi tên bắc, nguồn dữ liệu.
Chỉ thư viện chuẩn; PNG/PDF cần Microsoft Edge + `py -m pip install playwright`.

  py mapkit.py render  map.json --out out [--png] [--pdf]   # map.svg (+ .png/.pdf), báo nhãn bị bỏ do chồng
  py mapkit.py classify 12 15 18 22 40 --k 4 [--method quantile|equal|jenks]   # ngưỡng phân lớp
  py mapkit.py check   map.json                             # lint: tiêu đề, nguồn, thước, chú giải, choropleth, nhãn

Toạ độ: "crs": "lonlat" (GeoJSON chuẩn, độ kinh/ vĩ, chiếu Web Mercator) hoặc "local" (mét trên mặt phẳng - sơ đồ khu, sự kiện).
Mã thoát: 1 nếu có LỖI.
"""
import argparse
import html
import json
import math
import pathlib
import sys
import unicodedata

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

HERE = pathlib.Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets"
esc = html.escape
R = 6378137.0
PX_MM = 96 / 25.4
CHAR_W = 0.58   # bề rộng trung bình ký tự / cỡ chữ (Be Vietnam Pro, ước thận trọng)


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


def vn(x, d=None):
    if d is None:
        d = 0 if abs(x) >= 100 or float(x).is_integer() else (1 if abs(x) >= 10 else 2)
    s = f"{x:,.{d}f}".replace(",", "§").replace(".", ",").replace("§", ".")
    if d and "," in s:
        s = s.rstrip("0").rstrip(",")
    return s


# =============================================================== màu
def hex_rgb(h):
    h = h.lstrip("#")
    return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]


def to_hex(c):
    return "#" + "".join(f"{round(max(0, min(1, x)) * 255):02X}" for x in c)


def _lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _gam(c):
    c = max(0.0, min(1.0, c))
    return c * 12.92 if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def oklab(h):
    r, g, b = (_lin(c) for c in hex_rgb(h))
    l = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    return (0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
            1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
            0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s)


def from_oklab(L, A, B):
    l = (L + 0.3963377774 * A + 0.2158037573 * B) ** 3
    m = (L - 0.1055613458 * A - 0.0638541728 * B) ** 3
    s = (L - 0.0894841775 * A - 1.2914855480 * B) ** 3
    return to_hex([_gam(4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s),
                   _gam(-1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s),
                   _gam(-0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s)])


def ramp(stops, n):
    """n màu nội suy đều trong OKLab qua các điểm mốc."""
    labs = [oklab(c) for c in stops]
    out = []
    for i in range(n):
        t = i / (n - 1) if n > 1 else 0
        seg = min(int(t * (len(labs) - 1)), len(labs) - 2)
        u = t * (len(labs) - 1) - seg
        a, b = labs[seg], labs[seg + 1]
        out.append(from_oklab(*(a[j] + (b[j] - a[j]) * u for j in range(3))))
    return out


SEQ = {
    "xanh-la": ["#EEF5E9", "#9CC49A", "#3E7D4F", "#173F2A"],
    "xanh-lam": ["#EEF3FA", "#9DBBE0", "#3F70B0", "#163460"],
    "cam": ["#FDF1E4", "#F3B47A", "#D2652B", "#7A2E12"],
    "tim": ["#F3EEF8", "#BDA7D8", "#7A55A8", "#3B2163"],
    "xam": ["#F2F2F2", "#B9B9B9", "#6E6E6E", "#2B2B2B"],
}
DIV = {"lam-do": ["#1F4E8C", "#8FB2D9", "#F4F1EC", "#E29A80", "#9C2B1F"],
       "luc-tim": ["#2F6B3A", "#9CC49A", "#F4F1EC", "#C4A6D6", "#5E2E83"]}
CAT = ["#2F6FAF", "#D9822B", "#3F8F55", "#B83A3A", "#7A55A8", "#8A6A3A", "#C2559B", "#5F6B73"]


def lum(h):
    r, g, b = (_lin(c) for c in hex_rgb(h))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ink_for(fill):
    return "#1C1C1A" if lum(fill) > 0.28 else "#FFFFFF"


# =============================================================== phân lớp
def breaks(values, k, method):
    v = sorted(x for x in values if x is not None)
    if not v:
        return []
    k = max(1, min(k, len(set(v))))
    lo, hi = v[0], v[-1]
    if method == "equal":
        return [lo + (hi - lo) * i / k for i in range(k + 1)]
    if method == "quantile":
        b = [lo]
        for i in range(1, k):
            b.append(v[min(len(v) - 1, math.ceil(i * len(v) / k) - 1)])
        b.append(hi)
        return sorted(set(b)) if len(set(b)) == len(b) else _dedupe(b)
    # jenks (Fisher - quy hoạch động, ổn cho vài trăm giá trị)
    n = len(v)
    mat1 = [[0] * (k + 1) for _ in range(n + 1)]
    mat2 = [[0.0] * (k + 1) for _ in range(n + 1)]
    for j in range(1, k + 1):
        mat1[1][j] = 1
        for i in range(2, n + 1):
            mat2[i][j] = float("inf")
    for l in range(2, n + 1):
        s1 = s2 = w = 0.0
        var = 0.0
        for m in range(1, l + 1):
            i3 = l - m + 1
            val = v[i3 - 1]
            s2 += val * val
            s1 += val
            w += 1
            var = s2 - s1 * s1 / w
            i4 = i3 - 1
            if i4:
                for j in range(2, k + 1):
                    if mat2[l][j] >= var + mat2[i4][j - 1]:
                        mat1[l][j] = i3
                        mat2[l][j] = var + mat2[i4][j - 1]
        mat1[l][1] = 1
        mat2[l][1] = var
    out = [0.0] * (k + 1)
    out[k] = v[-1]
    out[0] = v[0]
    kk = n
    for j in range(k, 1, -1):
        idx = mat1[kk][j] - 2
        out[j - 1] = v[idx]
        kk = mat1[kk][j] - 1
    return out


def _dedupe(b):
    out = []
    for x in b:
        if not out or x > out[-1]:
            out.append(x)
    return out


def class_of(x, br):
    for i in range(1, len(br)):
        if x <= br[i]:
            return i - 1
    return len(br) - 2


# =============================================================== hình học
def load_features(layer, base):
    d = layer.get("data")
    if isinstance(d, str):
        gj = json.loads((base / d).read_text(encoding="utf-8"))
    else:
        gj = d or {"type": "FeatureCollection", "features": []}
    feats = gj["features"] if gj.get("type") == "FeatureCollection" else [gj]
    flt = layer.get("filter")
    if flt:
        feats = [f for f in feats if all(f.get("properties", {}).get(k) == v for k, v in flt.items())]
    return feats


def rings(geom):
    t, c = geom["type"], geom["coordinates"]
    if t == "Polygon":
        return [c]
    if t == "MultiPolygon":
        return list(c)
    if t == "LineString":
        return [[c]]
    if t == "MultiLineString":
        return [[x] for x in c]
    if t == "Point":
        return [[[c]]]
    if t == "MultiPoint":
        return [[[p]] for p in c]
    return []


class Proj:
    def __init__(self, crs):
        self.crs = crs

    def __call__(self, p):
        x, y = p[0], p[1]
        if self.crs == "local":
            return x, y
        lat = max(-85, min(85, y))
        return R * math.radians(x), R * math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))

    def inv_lat(self, my):
        return math.degrees(2 * math.atan(math.exp(my / R)) - math.pi / 2)


def ring_area(pts):
    a = 0.0
    for i in range(len(pts) - 1):
        a += pts[i][0] * pts[i + 1][1] - pts[i + 1][0] * pts[i][1]
    return a / 2


def ring_centroid(pts):
    a = ring_area(pts)
    if abs(a) < 1e-9:
        xs, ys = zip(*pts)
        return sum(xs) / len(xs), sum(ys) / len(ys)
    cx = cy = 0.0
    for i in range(len(pts) - 1):
        f = pts[i][0] * pts[i + 1][1] - pts[i + 1][0] * pts[i][1]
        cx += (pts[i][0] + pts[i + 1][0]) * f
        cy += (pts[i][1] + pts[i + 1][1]) * f
    return cx / (6 * a), cy / (6 * a)


def inside(pt, poly):
    x, y = pt
    ins = False
    for ring in poly:
        for i in range(len(ring) - 1):
            (x1, y1), (x2, y2) = ring[i], ring[i + 1]
            if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
                ins = not ins
    return ins


def label_point(poly):
    """Tâm hình nếu nằm trong; không thì trung điểm đoạn cắt ngang rộng nhất ở cao độ tâm."""
    c = ring_centroid(poly[0])
    if inside(c, poly):
        return c
    y = c[1]
    xs = []
    for ring in poly:
        for i in range(len(ring) - 1):
            (x1, y1), (x2, y2) = ring[i], ring[i + 1]
            if (y1 > y) != (y2 > y):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
    xs.sort()
    best = None
    for i in range(0, len(xs) - 1, 2):
        w = xs[i + 1] - xs[i]
        if best is None or w > best[0]:
            best = (w, (xs[i] + xs[i + 1]) / 2)
    return (best[1], y) if best else c


def nice(x):
    e = 10 ** math.floor(math.log10(x))
    for m in (5, 2, 1):
        if m * e <= x:
            return m * e
    return e


def overlap(a, b, pad=2):
    return not (a[2] + pad < b[0] or b[2] + pad < a[0] or a[3] + pad < b[1] or b[3] + pad < a[1])


# =============================================================== dựng
class Map:
    def __init__(self, spec, base):
        self.s = spec
        self.base = base
        st = spec.get("style", {})
        self.st = {"bg": "#F4F1EA", "water": "#BFD6E6", "land": "#F4F1EA", "ink": "#1C1C1A", "muted": "#5C5C57",
                   "font": "Be Vietnam Pro, Arial, sans-serif", "label_size": 13, "halo": "#FFFFFF"}
        self.st.update(st)
        if "size_mm" in spec:
            self.W, self.H = (round(v * PX_MM) for v in spec["size_mm"])
        else:
            self.W, self.H = spec.get("size", [1200, 900])
        self.proj = Proj(spec.get("crs", "lonlat"))
        self.issues = {"err": [], "warn": [], "info": []}
        self.dropped = []
        self.legend = []
        self.placed = []

    # --- khung
    def layout(self):
        top = 96 if self.s.get("title") else 24
        if self.s.get("subtitle"):
            top += 24
        bottom = 44
        self.frame = (24, top, self.W - 24, self.H - bottom)
        pts = []
        layers = self.s["layers"]
        for L in layers:
            if L.get("fit", True) is False:
                continue
            for f in load_features(L, self.base):
                for poly in rings(f["geometry"]):
                    for ring in poly:
                        pts += [self.proj(p) for p in ring]
        if self.s.get("bounds"):
            b = self.s["bounds"]
            pts = [self.proj((b[0], b[1])), self.proj((b[2], b[3]))]
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        pad = self.s.get("padding", 0.06)
        dx, dy = (x1 - x0) or 1, (y1 - y0) or 1
        x0, x1, y0, y1 = x0 - dx * pad, x1 + dx * pad, y0 - dy * pad, y1 + dy * pad
        fw, fh = self.frame[2] - self.frame[0], self.frame[3] - self.frame[1]
        self.k = min(fw / (x1 - x0), fh / (y1 - y0))
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        self.cx, self.cy = cx, cy
        self.ox = self.frame[0] + fw / 2
        self.oy = self.frame[1] + fh / 2

    def xy(self, p):
        X, Y = self.proj(p)
        return self.ox + (X - self.cx) * self.k, self.oy - (Y - self.cy) * self.k

    def m_per_px(self):
        if self.proj.crs == "local":
            return 1 / self.k
        return math.cos(math.radians(self.proj.inv_lat(self.cy))) / self.k

    def path(self, poly, close=True):
        d = []
        for ring in poly:
            pts = [self.xy(p) for p in ring]
            d.append("M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + (" Z" if close else ""))
        return " ".join(d)

    # --- nhãn
    def text(self, x, y, s, size=None, weight=500, anchor="middle", color=None, halo=True, italic=False, rot=0, ls=0):
        size = size or self.st["label_size"]
        color = color or self.st["ink"]
        it = " font-style='italic'" if italic else ""
        tr = f" transform='rotate({rot:.1f} {x:.1f} {y:.1f})'" if rot else ""
        lsp = f" letter-spacing='{ls}'" if ls else ""
        h = ""
        common = (f"x='{x:.1f}' y='{y:.1f}' font-family='{self.st['font']}' font-size='{size}' font-weight='{weight}' "
                  f"text-anchor='{anchor}'{it}{tr}{lsp}")
        if halo:
            hc = self.st["halo"] if lum(color) < 0.5 else "#1C1C1A"
            h = (f"<text {common} fill='none' stroke='{hc}' stroke-width='{max(2.5, size / 4):.1f}' stroke-linejoin='round' "
                 f"stroke-opacity='.9'>{esc(s)}</text>")
        return h + f"<text {common} fill='{color}'>{esc(s)}</text>"

    def box(self, x, y, s, size, anchor):
        w = len(s) * size * CHAR_W
        x0 = x - w / 2 if anchor == "middle" else (x if anchor == "start" else x - w)
        return (x0, y - size * 0.95, x0 + w, y + size * 0.3)

    def try_place(self, s, cands, size, priority_name):
        for x, y, anchor in cands:
            b = self.box(x, y, s, size, anchor)
            if b[0] < self.frame[0] or b[2] > self.frame[2] or b[1] < self.frame[1] or b[3] > self.frame[3]:
                continue
            if any(overlap(b, o) for o in self.placed):
                continue
            self.placed.append(b)
            return x, y, anchor
        self.dropped.append(priority_name)
        return None

    # --- lớp
    def poly_layer(self, L, feats, out, labels):
        ch = L.get("choropleth")
        style = L.get("style", {})
        fill_of = {}
        if ch:
            vals = [f["properties"].get(ch["field"]) for f in feats]
            nums = [v for v in vals if isinstance(v, (int, float))]
            k = ch.get("k", 5)
            br = ch.get("breaks") or breaks(nums, k, ch.get("method", "quantile"))
            k = len(br) - 1
            if ch.get("diverging"):
                pal = ramp(DIV.get(ch.get("palette", "lam-do"), DIV["lam-do"]), k)
            else:
                pal = ramp(SEQ.get(ch.get("palette", "xanh-la"), SEQ["xanh-la"]), k + 1)[1:]
            for f, v in zip(feats, vals):
                fill_of[id(f)] = pal[class_of(v, br)] if isinstance(v, (int, float)) else "url(#nodata)"
            unit = ch.get("unit", "")
            items = []
            for i in range(k):
                lo, hi = br[i], br[i + 1]
                u = (" " + unit) if unit else ""
                items.append((pal[i], (f"{vn(lo)} - {vn(hi)}{u}" if i == 0 else f"> {vn(lo)} - {vn(hi)}{u}")))
            if any(not isinstance(v, (int, float)) for v in vals):
                items.append(("url(#nodata)", "Không có dữ liệu"))
            self.legend.append({"title": ch.get("title", ch["field"]), "kind": "fill", "items": items})
            self.ch_meta = {"layer": L, "values": nums, "breaks": br}
        else:
            cat_field = L.get("category")
            if cat_field:
                cats = []
                for f in feats:
                    c = f["properties"].get(cat_field)
                    if c not in cats:
                        cats.append(c)
                cmap = L.get("colors") or {}
                for i, c in enumerate(cats):
                    cmap.setdefault(c, CAT[i % len(CAT)])
                for f in feats:
                    fill_of[id(f)] = cmap[f["properties"].get(cat_field)]
                if L.get("legend", True):
                    self.legend.append({"title": L.get("legend_title", ""), "kind": "fill",
                                        "items": [(cmap[c], str(c)) for c in cats]})
        for f in feats:
            fill = fill_of.get(id(f), style.get("fill", "#E6E1D6"))
            for poly in rings(f["geometry"]):
                out.append(f"<path d='{self.path(poly)}' fill='{fill}' fill-rule='evenodd' stroke='{style.get('stroke', '#FFFFFF')}' "
                           f"stroke-width='{style.get('width', 1)}' stroke-linejoin='round'"
                           f"{' fill-opacity=' + repr(str(style['opacity'])) if 'opacity' in style else ''}/>")
            if L.get("label"):
                name = f["properties"].get(L["label"])
                if name:
                    biggest = max(rings(f["geometry"]), key=lambda p: abs(ring_area([self.xy(q) for q in p[0]])))
                    proj_poly = [[self.xy(q) for q in r] for r in biggest]
                    lxy = f["properties"].get("label_xy")
                    lx, ly = self.xy(lxy) if lxy else label_point(proj_poly)
                    size = L.get("label_size", self.st["label_size"])
                    col = L.get("label_color") or (ink_for(fill) if fill.startswith("#") else self.st["ink"])
                    labels.append({"name": str(name), "cands": [(lx, ly + size * 0.35, "middle")], "size": size,
                                   "color": col, "weight": L.get("label_weight", 600), "halo": L.get("halo", False),
                                   "italic": L.get("italic", False), "prio": L.get("priority", 2),
                                   "sub": (vn(f["properties"][ch["field"]]) + (" " + ch.get("unit", "") if ch.get("unit") else ""))
                                   if ch and ch.get("show_values") and isinstance(f["properties"].get(ch["field"]), (int, float)) else None})

    def line_layer(self, L, feats, out, labels):
        styles = L.get("styles", {})
        fld = L.get("style_field")
        base = L.get("style", {})
        cas, top = [], []
        for f in feats:
            st = dict(base)
            if fld:
                st.update(styles.get(f["properties"].get(fld), {}))
            for poly in rings(f["geometry"]):
                d = self.path(poly, close=False)
                dash = f" stroke-dasharray='{st['dash']}'" if st.get("dash") else ""
                if st.get("casing"):
                    cas.append(f"<path d='{d}' fill='none' stroke='{st['casing']}' stroke-width='{st.get('width', 2) + 2 * st.get('casing_w', 1.5)}' "
                               f"stroke-linecap='round' stroke-linejoin='round'/>")
                top.append(f"<path d='{d}' fill='none' stroke='{st.get('stroke', '#888')}' stroke-width='{st.get('width', 2)}' "
                           f"stroke-linecap='round' stroke-linejoin='round'{dash}/>")
            if L.get("label") and f["properties"].get(L["label"]):
                pts = [self.xy(p) for p in rings(f["geometry"])[0][0]]
                segs = sorted(((math.dist(pts[i], pts[i + 1]), i) for i in range(len(pts) - 1)), reverse=True)
                name = str(f["properties"][L["label"]])
                size = L.get("label_size", self.st["label_size"] - 1)
                cands = []
                for ln, i in segs[:3]:
                    if ln < len(name) * size * CHAR_W * 0.9:
                        continue
                    (x1, y1), (x2, y2) = pts[i], pts[i + 1]
                    ang = math.degrees(math.atan2(y2 - y1, x2 - x1))
                    if ang > 90:
                        ang -= 180
                    elif ang < -90:
                        ang += 180
                    sa, ca = math.sin(math.radians(ang)), math.cos(math.radians(ang))
                    off = 0 if L.get("label_on_line") else st.get("width", 2) / 2 + size * 0.6
                    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
                    cands.append((mx + sa * off - sa * size * 0.35, my - ca * off + ca * size * 0.35, "middle", ang))
                if cands:
                    labels.append({"name": name, "cands": cands, "size": size, "color": L.get("label_color", self.st["ink"]),
                                   "weight": L.get("label_weight", 500), "halo": True, "italic": L.get("italic", False),
                                   "prio": L.get("priority", 3), "line": True})
                else:
                    self.dropped.append(name + " (đường quá ngắn cho nhãn)")
        out += cas + top
        if L.get("legend"):
            items = []
            if fld and styles:
                for k, sv in styles.items():
                    s2 = dict(base)
                    s2.update(sv)
                    items.append((s2, sv.get("legend", k)))
            else:
                items.append((base, L["legend"] if isinstance(L["legend"], str) else L.get("name", "")))
            self.legend.append({"title": L.get("legend_title", ""), "kind": "line", "items": items})

    def point_layer(self, L, feats, out, labels):
        sym = L.get("symbol", "circle")
        size = L.get("size", 9)
        cat_field = L.get("category")
        cmap = dict(L.get("colors", {}))
        color = L.get("color", "#B83A3A")
        index = []
        for n, f in enumerate(feats, 1):
            pr = f.get("properties", {})
            c = color
            if cat_field:
                cv = pr.get(cat_field)
                if cv not in cmap:
                    cmap[cv] = CAT[len(cmap) % len(CAT)]
                c = cmap[cv]
            for poly in rings(f["geometry"]):
                x, y = self.xy(poly[0][0])
                num = pr.get("no", n)
                if sym == "number":
                    r = size + 2
                    out.append(f"<circle cx='{x:.1f}' cy='{y:.1f}' r='{r}' fill='{c}' stroke='#FFFFFF' stroke-width='2'/>"
                               f"<text x='{x:.1f}' y='{y + size * 0.45:.1f}' font-family='{self.st['font']}' font-size='{size * 1.25:.0f}' "
                               f"font-weight='700' text-anchor='middle' fill='{ink_for(c)}'>{num}</text>")
                    self.placed.append((x - r, y - r, x + r, y + r))
                    index.append((num, pr.get(L.get("label", "name"), ""), c))
                elif sym == "pin":
                    out.append(f"<path d='M{x:.1f} {y:.1f} c-{size * .9:.1f} -{size * 1.3:.1f} -{size * 1.6:.1f} -{size * 1.9:.1f} -{size * 1.6:.1f} -{size * 2.8:.1f} "
                               f"a{size * 1.6:.1f} {size * 1.6:.1f} 0 1 1 {size * 3.2:.1f} 0 c0 {size * .9:.1f} -{size * .7:.1f} {size * 1.5:.1f} -{size * 1.6:.1f} {size * 2.8:.1f}z' "
                               f"fill='{c}' stroke='#FFFFFF' stroke-width='1.5'/><circle cx='{x:.1f}' cy='{y - size * 2.8:.1f}' r='{size * .6:.1f}' fill='#FFFFFF'/>")
                    self.placed.append((x - size * 1.6, y - size * 4.4, x + size * 1.6, y))
                elif sym == "square":
                    out.append(f"<rect x='{x - size:.1f}' y='{y - size:.1f}' width='{2 * size}' height='{2 * size}' fill='{c}' stroke='#FFFFFF' stroke-width='1.5'/>")
                    self.placed.append((x - size, y - size, x + size, y + size))
                else:
                    out.append(f"<circle cx='{x:.1f}' cy='{y:.1f}' r='{size}' fill='{c}' stroke='#FFFFFF' stroke-width='2'/>")
                    self.placed.append((x - size, y - size, x + size, y + size))
                name = pr.get(L.get("label", "name"))
                if name and L.get("show_label", sym != "number"):
                    ls = L.get("label_size", self.st["label_size"])
                    dy = -size * 2.8 if sym == "pin" else 0
                    g = size + 4
                    cands = [(x + g, y + dy + ls * 0.35, "start"), (x - g, y + dy + ls * 0.35, "end"),
                             (x, y + dy - g - (size * 1.7 if sym == "pin" else 0), "middle"), (x, y + g + ls * 0.8, "middle"),
                             (x + g * 0.8, y + dy - g * 0.6, "start"), (x - g * 0.8, y + dy - g * 0.6, "end"),
                             (x + g * 0.8, y + dy + g + ls * 0.4, "start"), (x - g * 0.8, y + dy + g + ls * 0.4, "end")]
                    labels.append({"name": str(name), "cands": cands, "size": ls, "color": self.st["ink"],
                                   "weight": L.get("label_weight", 600), "halo": True, "italic": False, "prio": L.get("priority", 1)})
        if sym == "number" and L.get("index", True):
            self.legend.append({"title": L.get("legend_title", "Địa điểm"), "kind": "index", "items": index})
        elif cat_field and L.get("legend", True):
            self.legend.append({"title": L.get("legend_title", ""), "kind": "point", "sym": sym,
                                "items": [(c, str(k)) for k, c in cmap.items()]})
        elif L.get("legend"):
            self.legend.append({"title": "", "kind": "point", "sym": sym, "items": [(color, L["legend"])]})

    # --- trang trí
    def legend_svg(self):
        if not self.legend:
            return ""
        ls = 12
        lines = []
        y = 0
        width = 0
        for g in self.legend:
            if g["title"]:
                lines.append(("title", g["title"], y))
                width = max(width, len(g["title"]) * 12.5 * CHAR_W)
                y += 20
            if g["kind"] == "index":
                for num, name, c in g["items"]:
                    lines.append(("index", (num, name, c), y))
                    width = max(width, 26 + len(str(name)) * ls * CHAR_W)
                    y += 20
            else:
                for it in g["items"]:
                    lines.append((g["kind"], (it, g.get("sym")), y))
                    width = max(width, 40 + len(it[1]) * ls * CHAR_W)
                    y += 20
            y += 8
        h = y + 12
        w = width + 28
        pos = self.s.get("legend_position", "bottom-left")
        fx0, fy0, fx1, fy1 = self.frame
        x0 = fx0 + 12 if "left" in pos else fx1 - w - 12
        y0 = fy1 - h - 12 if "bottom" in pos else fy0 + 12
        self.placed.append((x0, y0, x0 + w, y0 + h))
        out = [f"<g id='legend'><rect x='{x0:.1f}' y='{y0:.1f}' width='{w:.1f}' height='{h:.1f}' rx='6' fill='#FFFFFF' fill-opacity='.97' stroke='#D8D3C8'/>"]
        F = self.st["font"]
        for kind, it, yy in lines:
            ty = y0 + 22 + yy
            if kind == "title":
                out.append(f"<text x='{x0 + 14:.1f}' y='{ty:.1f}' font-family='{F}' font-size='12.5' font-weight='700' fill='{self.st['ink']}'>{esc(it)}</text>")
            elif kind == "index":
                num, name, c = it
                out.append(f"<circle cx='{x0 + 22:.1f}' cy='{ty - 4:.1f}' r='8' fill='{c}'/><text x='{x0 + 22:.1f}' y='{ty:.1f}' font-family='{F}' "
                           f"font-size='10' font-weight='700' text-anchor='middle' fill='{ink_for(c)}'>{num}</text>"
                           f"<text x='{x0 + 38:.1f}' y='{ty:.1f}' font-family='{F}' font-size='{ls}' fill='{self.st['ink']}'>{esc(str(name))}</text>")
            elif kind == "fill":
                (c, lab), _ = it
                out.append(f"<rect x='{x0 + 14:.1f}' y='{ty - 11:.1f}' width='22' height='14' fill='{c}' stroke='#B9B3A6' stroke-width='.6'/>"
                           f"<text x='{x0 + 44:.1f}' y='{ty:.1f}' font-family='{F}' font-size='{ls}' fill='{self.st['ink']}'>{esc(lab)}</text>")
            elif kind == "line":
                (st, lab), _ = it
                dash = f" stroke-dasharray='{st['dash']}'" if st.get("dash") else ""
                if st.get("casing"):
                    out.append(f"<line x1='{x0 + 14:.1f}' y1='{ty - 4:.1f}' x2='{x0 + 36:.1f}' y2='{ty - 4:.1f}' stroke='{st['casing']}' "
                               f"stroke-width='{st.get('width', 2) + 2 * st.get('casing_w', 1.5)}' stroke-linecap='round'/>")
                out.append(f"<line x1='{x0 + 14:.1f}' y1='{ty - 4:.1f}' x2='{x0 + 36:.1f}' y2='{ty - 4:.1f}' stroke='{st.get('stroke', '#888')}' "
                           f"stroke-width='{min(st.get('width', 2), 8)}' stroke-linecap='round'{dash}/>"
                           f"<text x='{x0 + 44:.1f}' y='{ty:.1f}' font-family='{F}' font-size='{ls}' fill='{self.st['ink']}'>{esc(lab)}</text>")
            elif kind == "point":
                (c, lab), sym = it
                shape = (f"<rect x='{x0 + 19:.1f}' y='{ty - 10:.1f}' width='12' height='12' fill='{c}'/>" if sym == "square"
                         else f"<circle cx='{x0 + 25:.1f}' cy='{ty - 4:.1f}' r='6' fill='{c}'/>")
                out.append(shape + f"<text x='{x0 + 44:.1f}' y='{ty:.1f}' font-family='{F}' font-size='{ls}' fill='{self.st['ink']}'>{esc(lab)}</text>")
        out.append("</g>")
        return "".join(out)

    def scale_bar(self):
        mpp = self.m_per_px()
        target = 140 * mpp
        m = nice(target)
        px = m / mpp
        lab = f"{vn(m / 1000)} km" if m >= 1000 else f"{vn(m)} m"
        x1 = self.frame[2] - 16
        x0 = x1 - px
        y = self.frame[3] - 18
        self.placed.append((x0 - 4, y - 22, x1 + 4, y + 8))
        half = (x0 + x1) / 2
        return (f"<g id='scale'><rect x='{x0:.1f}' y='{y:.1f}' width='{px / 2:.1f}' height='5' fill='{self.st['ink']}'/>"
                f"<rect x='{half:.1f}' y='{y:.1f}' width='{px / 2:.1f}' height='5' fill='#FFFFFF' stroke='{self.st['ink']}' stroke-width='1'/>"
                + self.text(x0, y - 6, "0", 11, 500, "middle")
                + self.text(x1, y - 6, lab, 11, 500, "end") + "</g>")

    def north(self):
        x, y = self.frame[2] - 30, self.frame[1] + 34
        self.placed.append((x - 16, y - 30, x + 16, y + 22))
        return (f"<g id='north'><path d='M{x} {y - 22} L{x + 9} {y + 8} L{x} {y + 2} L{x - 9} {y + 8} Z' fill='{self.st['ink']}'/>"
                + self.text(x, y + 22, "B", 12, 700, "middle") + "</g>")

    def render(self):
        self.layout()
        out, labels = [], []
        for L in self.s["layers"]:
            feats = load_features(L, self.base)
            if not feats:
                self.issues["warn"].append(f"Lớp '{L.get('name', L.get('type'))}' không có đối tượng")
                continue
            {"polygon": self.poly_layer, "line": self.line_layer, "point": self.point_layer}[L["type"]](L, feats, out, labels)
        deco = []
        if self.s.get("north", True):
            deco.append(self.north())
        if self.s.get("scale_bar", True):
            deco.append(self.scale_bar())
        leg = self.legend_svg()
        lab_svg = []
        for lb in sorted(labels, key=lambda d: d["prio"]):
            res = None
            for cand in lb["cands"]:
                x, y, anchor = cand[0], cand[1], cand[2]
                rot = cand[3] if len(cand) > 3 else 0
                if rot:
                    w = len(lb["name"]) * lb["size"] * CHAR_W
                    ca, sa = abs(math.cos(math.radians(rot))), abs(math.sin(math.radians(rot)))
                    bw, bh = w * ca + lb["size"] * sa, w * sa + lb["size"] * ca
                    b = (x - bw / 2, y - bh / 2 - lb["size"] * 0.3, x + bw / 2, y + bh / 2 - lb["size"] * 0.3)
                    if any(overlap(b, o, 1) for o in self.placed):
                        continue
                    self.placed.append(b)
                    res = (x, y, anchor, rot)
                    break
                r = self.try_place(lb["name"], [(x, y, anchor)], lb["size"], None)
                if r:
                    res = (x, y, anchor, 0)
                    break
            if self.dropped and self.dropped[-1] is None:
                self.dropped.pop()
            while None in self.dropped:
                self.dropped.remove(None)
            if not res:
                self.dropped.append(lb["name"])
                continue
            x, y, anchor, rot = res
            lab_svg.append(self.text(x, y, lb["name"], lb["size"], lb["weight"], anchor, lb["color"], lb["halo"], lb["italic"], rot))
            if lb.get("sub"):
                lab_svg.append(self.text(x, y + lb["size"] * 1.15, lb["sub"], lb["size"] - 2, 500, anchor, lb["color"], lb["halo"]))
        F = self.st["font"]
        head = ""
        if self.s.get("title"):
            head += f"<text x='24' y='52' font-family='{F}' font-size='28' font-weight='700' fill='{self.st['ink']}'>{esc(self.s['title'])}</text>"
        if self.s.get("subtitle"):
            head += f"<text x='24' y='80' font-family='{F}' font-size='15' fill='{self.st['muted']}'>{esc(self.s['subtitle'])}</text>"
        foot = []
        if self.s.get("source"):
            foot.append("Nguồn: " + self.s["source"])
        if self.s.get("note"):
            foot.append(self.s["note"])
        foot_svg = (f"<text x='24' y='{self.H - 18}' font-family='{F}' font-size='11.5' fill='{self.st['muted']}'>{esc(' · '.join(foot))}</text>"
                    if foot else "")
        fx0, fy0, fx1, fy1 = self.frame
        svg = (f"<svg xmlns='http://www.w3.org/2000/svg' width='{self.W}' height='{self.H}' viewBox='0 0 {self.W} {self.H}'>"
               f"<title>{esc(self.s.get('title', 'Bản đồ'))}</title>"
               f"<desc>{esc(self.s.get('description', self.s.get('subtitle', '')))}</desc>"
               "<defs><pattern id='nodata' width='8' height='8' patternUnits='userSpaceOnUse' patternTransform='rotate(45)'>"
               "<rect width='8' height='8' fill='#EEEEEE'/><line x1='0' y1='0' x2='0' y2='8' stroke='#B5B5B5' stroke-width='2'/></pattern>"
               f"<clipPath id='frame'><rect x='{fx0}' y='{fy0}' width='{fx1 - fx0}' height='{fy1 - fy0}' rx='4'/></clipPath></defs>"
               f"<rect width='100%' height='100%' fill='#FFFFFF'/>{head}"
               f"<rect x='{fx0}' y='{fy0}' width='{fx1 - fx0}' height='{fy1 - fy0}' rx='4' fill='{self.st['bg']}'/>"
               f"<g clip-path='url(#frame)'>{''.join(out)}{''.join(lab_svg)}</g>"
               f"<rect x='{fx0}' y='{fy0}' width='{fx1 - fx0}' height='{fy1 - fy0}' rx='4' fill='none' stroke='#CFC9BC'/>"
               f"{''.join(deco)}{leg}{foot_svg}</svg>")
        return svg


def run_render(spec, base):
    m = Map(spec, base)
    svg = m.render()
    return m, svg


# =============================================================== lệnh
def lint(spec, m):
    E, Wn, I = m.issues["err"], m.issues["warn"], m.issues["info"]
    if not spec.get("title"):
        Wn.append("Thiếu tiêu đề - người xem cần biết bản đồ nói gì")
    if not spec.get("source"):
        E.append("Thiếu nguồn dữ liệu (source) - ghi nguồn ranh giới, đường, số liệu và năm; dữ liệu OpenStreetMap phải ghi '© OpenStreetMap contributors'")
    elif "openstreetmap" in spec["source"].lower() and "©" not in spec["source"] and "contributors" not in spec["source"].lower():
        Wn.append("Dữ liệu OpenStreetMap: ghi '© OpenStreetMap contributors' (giấy phép ODbL)")
    if spec.get("illustrative") and "minh hoạ" not in (spec.get("note", "") + spec.get("source", "")).lower() \
            and "minh họa" not in (spec.get("note", "") + spec.get("source", "")).lower():
        E.append("Dữ liệu minh hoạ nhưng chưa ghi 'minh hoạ' trên bản đồ (note)")
    if spec.get("scale_bar") is False and spec.get("crs") != "schematic":
        I.append("Không có thước tỉ lệ - chỉ bỏ khi là sơ đồ không theo tỉ lệ (ghi rõ 'không theo tỉ lệ')")
    for t in (spec.get("title", ""), spec.get("subtitle", ""), spec.get("source", "")):
        if t and unicodedata.normalize("NFC", t) != t:
            Wn.append("Chữ chưa chuẩn hoá NFC")
    ch = getattr(m, "ch_meta", None)
    for L in spec["layers"]:
        c = L.get("choropleth")
        if not c:
            continue
        if not c.get("normalized", False):
            Wn.append(f"Choropleth '{c['field']}': nếu là số đếm thô (dân số, số ca…) thì vùng lớn trông nổi bật sai - dùng tỉ lệ/ mật độ/ bình quân, "
                      "hoặc ký hiệu tròn tỉ lệ; khai 'normalized': true khi đã chuẩn hoá")
        k = c.get("k", 5)
        if k > 7:
            Wn.append(f"Choropleth {k} lớp - mắt khó phân biệt quá 5-7 bậc màu")
        if not c.get("unit") and not c.get("title"):
            Wn.append(f"Choropleth '{c['field']}' thiếu đơn vị/ tiêu đề chú giải")
        if ch and ch["values"]:
            vs = ch["values"]
            if min(vs) < 0 < max(vs) and not c.get("diverging"):
                I.append("Dữ liệu có cả âm và dương - cân nhắc bảng màu phân kỳ (diverging) quanh 0")
            if not c.get("method") and not c.get("breaks"):
                I.append("Phân lớp mặc định 'quantile' - ghi phương pháp phân lớp ở ghi chú nếu bản đồ dùng để phân tích")
        if c.get("palette") in DIV and not c.get("diverging"):
            Wn.append("Bảng màu phân kỳ dùng cho dữ liệu một chiều - dùng bảng màu tuần tự")
    for L in spec["layers"]:
        if L["type"] == "point" and L.get("category"):
            feats = load_features(L, m.base)
            n = len({f["properties"].get(L["category"]) for f in feats})
            if n > 8:
                Wn.append(f"Lớp điểm có {n} nhóm màu - quá 6-8 nhóm khó phân biệt, gộp nhóm hoặc dùng biểu tượng + chữ")
    small = [L.get("label_size") for L in spec["layers"] if L.get("label_size") and L.get("label_size") < 10]
    if small or m.st["label_size"] < 10:
        Wn.append("Nhãn < 10 px - khó đọc trên màn hình; bản in cần >= 6-7 pt")
    if m.dropped:
        Wn.append(f"{len(m.dropped)} nhãn bị bỏ vì chồng/ thiếu chỗ: " + ", ".join(str(x) for x in m.dropped[:10]))
    return E, Wn, I


def show(E, Wn, I, ok):
    for x in I:
        print("THÔNG TIN", x)
    for x in E:
        print("LỖI     ", x)
    for x in Wn:
        print("CẢNH BÁO", x)
    if not E and not Wn:
        print(ok)
    return 1 if E else 0


def cmd_render(a):
    path = pathlib.Path(a.spec)
    spec = json.loads(path.read_text(encoding="utf-8"))
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    m, svg = run_render(spec, path.parent)
    name = spec.get("name", path.stem.replace(".example", ""))
    (out / f"{name}.svg").write_text(svg, encoding="utf-8")
    print(f"SVG {m.W} x {m.H} px -> {out / (name + '.svg')}")
    print(f"Thước: 1 px ~ {vn(m.m_per_px(), 2)} m")
    if a.png or a.pdf:
        from playwright.sync_api import sync_playwright
        fonts = (ASSETS / "fonts" / "fonts.css").resolve().as_uri()
        page = out / f"{name}.html"
        page.write_text(f"<!doctype html><html lang='vi'><meta charset='utf-8'><link rel='stylesheet' href='{fonts}'>"
                        f"<style>@page{{size:{m.W / PX_MM:.1f}mm {m.H / PX_MM:.1f}mm;margin:0}}body{{margin:0}}svg{{display:block}}</style>{svg}",
                        encoding="utf-8")
        with sync_playwright() as p:
            b = _launch_browser(p, args=["--allow-file-access-from-files"])
            pg = b.new_page(viewport={"width": m.W, "height": m.H}, device_scale_factor=a.scale)
            pg.goto(page.resolve().as_uri())
            pg.evaluate("document.fonts.ready")
            pg.wait_for_timeout(300)
            if a.png:
                pg.screenshot(path=str(out / f"{name}.png"))
                print(f"PNG -> {out / (name + '.png')}")
            if a.pdf:
                pg.pdf(path=str(out / f"{name}.pdf"), width=f"{m.W / PX_MM:.1f}mm", height=f"{m.H / PX_MM:.1f}mm", print_background=True)
                print(f"PDF (vector) -> {out / (name + '.pdf')}")
            b.close()
    E, Wn, I = lint(spec, m)
    return show(E, Wn, I, "Không phát hiện vấn đề.")


def cmd_check(a):
    path = pathlib.Path(a.spec)
    spec = json.loads(path.read_text(encoding="utf-8"))
    m, _ = run_render(spec, path.parent)
    E, Wn, I = lint(spec, m)
    return show(E, Wn, I, "Không phát hiện vấn đề. Vẫn in thử/ xem ở kích thước thật.")


def cmd_classify(a):
    vals = [float(x.replace(",", ".")) for x in a.values]
    for meth in ([a.method] if a.method else ["quantile", "equal", "jenks"]):
        br = breaks(vals, a.k, meth)
        counts = [0] * (len(br) - 1)
        for v in vals:
            counts[class_of(v, br)] += 1
        rng = " | ".join(f"{vn(br[i])}-{vn(br[i + 1])} ({counts[i]})" for i in range(len(br) - 1))
        print(f"{meth:9s} {rng}")
    print("quantile: mỗi lớp số vùng bằng nhau · equal: khoảng đều · jenks: ngắt tự nhiên theo cụm dữ liệu")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    r = sp.add_parser("render")
    r.add_argument("spec")
    r.add_argument("--out", default="out")
    r.add_argument("--png", action="store_true")
    r.add_argument("--pdf", action="store_true")
    r.add_argument("--scale", type=float, default=1)
    c = sp.add_parser("check")
    c.add_argument("spec")
    k = sp.add_parser("classify")
    k.add_argument("values", nargs="+")
    k.add_argument("--k", type=int, default=5)
    k.add_argument("--method", choices=["quantile", "equal", "jenks"])
    a = ap.parse_args()
    sys.exit({"render": cmd_render, "check": cmd_check, "classify": cmd_classify}[a.cmd](a) or 0)


if __name__ == "__main__":
    main()
