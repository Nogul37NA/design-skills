"""genart.py - nghệ thuật sinh bằng thuật toán (generative art) ra SVG, bảng hài hoà màu và lưới bố cục. Chỉ dùng thư viện chuẩn.

Lệnh:
    py genart.py flow    --seed 7  --out dong-chay.svg           dòng chảy theo trường nhiễu (streamline thưa đều)
    py genart.py truchet --seed 3  --cols 14 --out truchet.svg   ô Truchet (cung tròn) ghép ngẫu nhiên
    py genart.py ridges  --seed 5  --out nui.svg                 các đường lượn xếp chồng (kiểu sóng/ núi)
    py genart.py pack    --seed 2  --out vong.svg                xếp vòng tròn không chồng lên nhau
    py genart.py phyllo  --out huong-duong.svg                   xoắn ốc hướng dương (góc vàng 137.5 độ)
    py genart.py palette "#b13e53" --scheme triad                hài hoà màu từ một màu gốc
    py genart.py palette --named dong-ho                         bảng màu gợi ý theo chất liệu Việt
    py genart.py guides  --w 1600 --h 1000 --out luoi.svg        lưới bố cục: 1/3, tỉ lệ vàng, đường chéo

Tuỳ chọn chung của các lệnh vẽ: --w 1200 --h 800 --seed N --bg "#f4efe6" --colors "#hex,#hex,..." --png (xuất PNG bằng Edge).
Cùng seed + tham số = cùng bức tranh (tái lập được); đổi seed để thử biến thể. Ghi seed vào tên file khi chọn tác phẩm.
Bảng màu mặc định: "ấm đất" 5 màu; đổi bằng --colors.
"""
import argparse
import colorsys
import math
import pathlib
import random
import re
import sys

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

DEFAULT_COLORS = ["#9c4f1e", "#d98e4a", "#2f3b2c", "#8e9e80", "#b13e53"]
NAMED = {
    "dong-ho": ("Đông Hồ (màu tự nhiên từ điệp, chàm, son, hoè, than tre; gần đúng)",
                ["#f1ead3", "#2b2b2b", "#b23a2e", "#e2b93b", "#2e4a6b", "#5e7f4c"]),
    "son-mai": ("Sơn mài (đen, đỏ, vàng, bạc, nâu; gần đúng)",
                ["#1a1512", "#7a1f1a", "#c9a24b", "#bfc3c5", "#4a2c1d"]),
    "cham": ("Chàm / gốm xanh trắng (gần đúng)",
             ["#f6f4ee", "#1f3a5f", "#3f6a9a", "#9db7d1", "#2b2b2b"]),
    "thuy-mac": ("Thuỷ mặc (mực nhạt đến đậm trên giấy; gần đúng)",
                 ["#f2efe8", "#cfcac0", "#8d8a84", "#4a4844", "#1c1b19"]),
    "hoang-hon": ("Hoàng hôn ấm (gợi ý)", ["#2d1b3d", "#7a2e5e", "#d14a54", "#f2874b", "#ffd27d"]),
    "rung": ("Rừng sâu (gợi ý)", ["#10231c", "#1f4d3a", "#4d8a5e", "#a9c47f", "#f1e6b9"]),
}


# ---------------------------------------------------------------- utils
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
    return f"{v:.1f}".rstrip("0").rstrip(".")


def hex_to_rgb(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rgb_to_hex(rgb):
    return "#%02x%02x%02x" % tuple(max(0, min(255, round(v))) for v in rgb)


def parse_colors(s):
    return [c.strip() for c in s.split(",") if c.strip()] if s else DEFAULT_COLORS


class Noise:
    """Nhiễu giá trị 2D có hạt giống, mượt (smoothstep) + fbm."""

    def __init__(self, seed):
        r = random.Random(seed)
        self.t = [[r.random() for _ in range(64)] for _ in range(64)]

    def _v(self, x, y):
        return self.t[y & 63][x & 63]

    def at(self, x, y):
        x0, y0 = math.floor(x), math.floor(y)
        fx, fy = x - x0, y - y0
        fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
        a = self._v(x0, y0) * (1 - fx) + self._v(x0 + 1, y0) * fx
        b = self._v(x0, y0 + 1) * (1 - fx) + self._v(x0 + 1, y0 + 1) * fx
        return a * (1 - fy) + b * fy

    def fbm(self, x, y, o=3):
        v, amp, fr, tot = 0, 1, 1, 0
        for _ in range(o):
            v += self.at(x * fr, y * fr) * amp
            tot += amp
            amp *= 0.5
            fr *= 2
        return v / tot


def svg_wrap(w, h, bg, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">\n'
            f'<rect width="{w}" height="{h}" fill="{bg}"/>\n{body}\n</svg>\n')


def write_out(a, svg, name):
    out = pathlib.Path(a.out or name)
    out.write_text(svg, encoding="utf-8")
    print(f"-> {out}  (seed {getattr(a, 'seed', '-')}, {len(svg) / 1024:.0f} KB)")
    if getattr(a, "png", False):
        do_png(out, out.with_suffix(".png"))
        print(f"-> {out.with_suffix('.png')}")


def do_png(svg, png):
    from playwright.sync_api import sync_playwright
    text = pathlib.Path(svg).read_text(encoding="utf-8")
    m = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', text)
    W, H = int(float(m.group(1))), int(float(m.group(2)))
    with sync_playwright() as p:
        b = _launch_browser(p)
        pg = b.new_page(viewport={"width": W, "height": H})
        pg.set_content(f'<!doctype html><body style="margin:0">{text}</body>')
        pg.screenshot(path=str(png), clip={"x": 0, "y": 0, "width": W, "height": H})
        b.close()


# ---------------------------------------------------------------- generators
def gen_flow(a):
    w, h, rnd = a.w, a.h, random.Random(a.seed)
    noise = Noise(a.seed)
    cols = parse_colors(a.colors)
    dsep = a.sep
    cell = {}
    sc = 1 / a.scale

    def occ(x, y):
        return (int(x // dsep), int(y // dsep))

    def free(x, y, own):
        k = occ(x, y)
        return cell.get(k) in (None, own)

    out, n = [], 0
    starts = [(rnd.uniform(0, w), rnd.uniform(0, h)) for _ in range(a.n * 6)]
    for sx, sy in starts:
        if n >= a.n:
            break
        if not free(sx, sy, None):
            continue
        pts, x, y = [(sx, sy)], sx, sy
        n += 1
        for _ in range(a.length):
            ang = noise.fbm(x * sc, y * sc, 3) * math.pi * 4
            x += math.cos(ang) * 3
            y += math.sin(ang) * 3
            if not (0 <= x < w and 0 <= y < h) or not free(x, y, n):
                break
            cell[occ(x, y)] = n
            pts.append((x, y))
        if len(pts) < 8:
            continue
        c = cols[int(noise.fbm(sx * sc * 0.6 + 9, sy * sc * 0.6, 2) * len(cols) * 1.0) % len(cols)]
        d = "M" + " L".join(f"{f(px)},{f(py)}" for px, py in pts)
        out.append(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{f(a.stroke)}" stroke-linecap="round" stroke-opacity="0.9"/>')
    write_out(a, svg_wrap(w, h, a.bg, "\n".join(out)), "flow.svg")


def gen_truchet(a):
    rnd = random.Random(a.seed)
    cols = parse_colors(a.colors)
    s = a.w / a.cols
    rows = int(a.h // s) + 1
    r = s / 2
    out = []
    for j in range(rows):
        for i in range(a.cols):
            x, y = i * s, j * s
            c1, c2 = rnd.choice(cols), rnd.choice(cols)
            if rnd.random() < 0.5:
                arcs = [f"M{f(x + r)},{f(y)} A{f(r)},{f(r)} 0 0 1 {f(x)},{f(y + r)}",
                        f"M{f(x + s)},{f(y + r)} A{f(r)},{f(r)} 0 0 1 {f(x + r)},{f(y + s)}"]
            else:
                arcs = [f"M{f(x + r)},{f(y)} A{f(r)},{f(r)} 0 0 0 {f(x + s)},{f(y + r)}",
                        f"M{f(x)},{f(y + r)} A{f(r)},{f(r)} 0 0 1 {f(x + r)},{f(y + s)}"]
            for d, c in zip(arcs, (c1, c2)):
                out.append(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{f(a.stroke)}" stroke-linecap="round"/>')
    write_out(a, svg_wrap(a.w, a.h, a.bg, "\n".join(out)), "truchet.svg")


def gen_ridges(a):
    w, h = a.w, a.h
    noise = Noise(a.seed)
    cols = parse_colors(a.colors)
    rows = a.rows
    top, bot = h * 0.18, h * 0.92
    out = []
    for r in range(rows):
        t = r / (rows - 1)
        base = top + (bot - top) * t
        pts = []
        steps = 120
        for i in range(steps + 1):
            x = w * (0.08 + 0.84 * i / steps)
            u = i / steps
            env = math.exp(-((u - 0.5) ** 2) / 0.05)          # chuông giữa
            amp = a.amp * h * (0.35 + 0.65 * t) * env
            y = base - amp * noise.fbm(u * 6, r * 0.28, 3)
            pts.append((x, y))
        d = f"M{f(pts[0][0])},{f(base + 40)} " + " ".join(f"L{f(x)},{f(y)}" for x, y in pts) + f" L{f(pts[-1][0])},{f(base + 40)} Z"
        c = cols[r % len(cols)] if a.multi else cols[0]
        out.append(f'<path d="{d}" fill="{a.bg}"/>')
        line = "M" + " L".join(f"{f(x)},{f(y)}" for x, y in pts)
        out.append(f'<path d="{line}" fill="none" stroke="{c}" stroke-width="{f(a.stroke)}" stroke-linejoin="round" stroke-linecap="round"/>')
    write_out(a, svg_wrap(w, h, a.bg, "\n".join(out)), "ridges.svg")


def gen_pack(a):
    w, h, rnd = a.w, a.h, random.Random(a.seed)
    cols = parse_colors(a.colors)
    circles = []
    rmax, rmin, gap = a.rmax, a.rmin, a.gap
    tries = 0
    while tries < 40000 and len(circles) < a.n:
        tries += 1
        r = rnd.uniform(rmin, rmax) * (1 if tries < 4000 else 0.5)
        x, y = rnd.uniform(r, w - r), rnd.uniform(r, h - r)
        if all((x - cx) ** 2 + (y - cy) ** 2 >= (r + cr + gap) ** 2 for cx, cy, cr in circles):
            circles.append((x, y, r))
    out = []
    for i, (x, y, r) in enumerate(sorted(circles, key=lambda c: -c[2])):
        c = cols[(i + int(x // 140)) % len(cols)]
        out.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{c}"/>')
    print(f"{len(circles)} vòng")
    write_out(a, svg_wrap(w, h, a.bg, "\n".join(out)), "pack.svg")


def gen_phyllo(a):
    w, h = a.w, a.h
    cols = parse_colors(a.colors)
    cx, cy = w / 2, h / 2
    n = a.n
    R = min(w, h) * 0.46
    c = R / math.sqrt(n)
    ga = math.radians(a.angle)
    out = []
    for i in range(1, n + 1):
        r = c * math.sqrt(i)
        t = i * ga
        x, y = cx + r * math.cos(t), cy + r * math.sin(t)
        dot = 1.2 + 4.2 * (r / R)
        out.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(dot)}" fill="{cols[i % len(cols)]}"/>')
    write_out(a, svg_wrap(w, h, a.bg, "\n".join(out)), "phyllo.svg")


# ---------------------------------------------------------------- palette
def lum(rgb):
    def ch(c):
        c /= 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def cmd_palette(a):
    if a.named:
        if a.named not in NAMED:
            raise SystemExit("bảng có sẵn: " + ", ".join(NAMED))
        desc, cols = NAMED[a.named]
        print(desc)
    elif a.base:
        h, l, s = colorsys.rgb_to_hls(*(v / 255 for v in hex_to_rgb(a.base)))
        sch = {"analogous": [-30, -15, 0, 15, 30], "complement": [0, 0, 180, 180, 0], "triad": [0, 120, 240],
               "split": [0, 150, 210], "tetrad": [0, 90, 180, 270], "mono": [0, 0, 0, 0, 0]}[a.scheme]
        cols = []
        for i, d in enumerate(sch):
            hh = (h + d / 360) % 1
            ll = l if a.scheme != "mono" else min(0.92, max(0.12, 0.15 + 0.17 * i))
            if a.scheme == "complement":
                ll = [0.28, 0.5, 0.5, 0.78, 0.88][i]
            r, g, b = colorsys.hls_to_rgb(hh, ll, s)
            cols.append(rgb_to_hex((r * 255, g * 255, b * 255)))
        print(f"{a.scheme} từ {a.base}")
    else:
        raise SystemExit("cần màu gốc hoặc --named")
    for c in cols:
        rgb = hex_to_rgb(c)
        print(f"  {c}  sáng {lum(rgb):.2f}")
    print("  gợi ý: ba mức giá trị (sáng/giữa/tối), tỉ lệ 60-30-10; kiểm ảnh xám trước khi chốt")
    return 0


# ---------------------------------------------------------------- guides
def cmd_guides(a):
    w, h = a.w, a.h
    phi = 0.381966
    lines = []

    def line(x1, y1, x2, y2, c, dash=""):
        lines.append(f'<line x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}" stroke="{c}" stroke-width="2" {dash}/>')

    for k in (1 / 3, 2 / 3):                                   # quy tắc 1/3
        line(w * k, 0, w * k, h, "#e6007e"); line(0, h * k, w, h * k, "#e6007e")
    for k in (phi, 1 - phi):                                   # tỉ lệ vàng
        line(w * k, 0, w * k, h, "#f2a900", 'stroke-dasharray="10 8"'); line(0, h * k, w, h * k, "#f2a900", 'stroke-dasharray="10 8"')
    line(0, 0, w, h, "#00a0e3", 'stroke-dasharray="4 10"'); line(w, 0, 0, h, "#00a0e3", 'stroke-dasharray="4 10"')   # đường chéo
    lines.append(f'<circle cx="{f(w / 2)}" cy="{f(h / 2)}" r="6" fill="none" stroke="#999" stroke-width="2"/>')
    legend = (f'<g font-family="Arial" font-size="22" fill="#222"><rect x="20" y="20" width="360" height="104" fill="#fff" fill-opacity=".85"/>'
              f'<text x="32" y="48" fill="#e6007e">— quy tắc 1/3 (giao điểm: điểm nhìn mạnh)</text>'
              f'<text x="32" y="76" fill="#f2a900">- - tỉ lệ vàng 0.382 / 0.618</text>'
              f'<text x="32" y="104" fill="#00a0e3">· · đường chéo (hướng dẫn mắt)</text></g>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">\n'
           f'<rect width="{w}" height="{h}" fill="none"/>\n' + "\n".join(lines) + "\n" + legend + "\n</svg>\n")
    out = pathlib.Path(a.out)
    out.write_text(svg, encoding="utf-8")
    print(f"-> {out}  (đặt lớp này đè lên ảnh/ tranh để kiểm bố cục; tắt khi giao)")
    return 0


def common(p):
    p.add_argument("--w", type=int, default=1200); p.add_argument("--h", type=int, default=800)
    p.add_argument("--seed", type=int, default=1); p.add_argument("--bg", default="#f4efe6")
    p.add_argument("--colors", default=None); p.add_argument("--out", default=None); p.add_argument("--png", action="store_true")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("flow"); common(p); p.add_argument("--n", type=int, default=900); p.add_argument("--length", type=int, default=120)
    p.add_argument("--sep", type=float, default=7); p.add_argument("--scale", type=float, default=260); p.add_argument("--stroke", type=float, default=2)
    p = sub.add_parser("truchet"); common(p); p.add_argument("--cols", type=int, default=14); p.add_argument("--stroke", type=float, default=10)
    p = sub.add_parser("ridges"); common(p); p.add_argument("--rows", type=int, default=34); p.add_argument("--amp", type=float, default=0.22)
    p.add_argument("--stroke", type=float, default=2.2); p.add_argument("--multi", action="store_true")
    p = sub.add_parser("pack"); common(p); p.add_argument("--n", type=int, default=420); p.add_argument("--rmax", type=float, default=90)
    p.add_argument("--rmin", type=float, default=8); p.add_argument("--gap", type=float, default=4)
    p = sub.add_parser("phyllo"); common(p); p.add_argument("--n", type=int, default=900); p.add_argument("--angle", type=float, default=137.508)
    p = sub.add_parser("palette"); p.add_argument("base", nargs="?"); p.add_argument("--scheme", default="analogous", choices=["analogous", "complement", "triad", "split", "tetrad", "mono"])
    p.add_argument("--named", default=None)
    p = sub.add_parser("guides"); p.add_argument("--w", type=int, default=1600); p.add_argument("--h", type=int, default=1000); p.add_argument("--out", default="luoi.svg")
    a = ap.parse_args()
    fn = {"flow": gen_flow, "truchet": gen_truchet, "ridges": gen_ridges, "pack": gen_pack, "phyllo": gen_phyllo,
          "palette": cmd_palette, "guides": cmd_guides}[a.cmd]
    return fn(a) or 0


if __name__ == "__main__":
    sys.exit(main())
