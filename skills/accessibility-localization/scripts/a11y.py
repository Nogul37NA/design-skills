"""a11y.py - tiếp cận (accessibility) và bản địa hoá (localization) cho sản phẩm thiết kế.
Chỉ thư viện chuẩn; --png và --fit cần Microsoft Edge + `py -m pip install playwright`.

  py a11y.py contrast "#2F4A3A" "#F3EBDD"                 # tỉ lệ tương phản WCAG + gợi ý màu đạt nếu trượt
  py a11y.py contrast --palette palette.json --out out [--png]   # ma trận mọi cặp chữ/ nền
  py a11y.py cvd palette.json --out out [--png]           # mô phỏng mù màu bảng màu, báo cặp dễ lẫn
  py a11y.py cvd page.html|anh.png|hinh.svg --out out     # ảnh 5 ô: bình thường, đỏ, lục, lam, đơn sắc
  py a11y.py strings strings.json --out out [--fit] [--png]   # lint chuỗi đa ngôn ngữ + đo tràn chữ
  py a11y.py pseudo  strings.json --out strings.pseudo.json [--from en] [--expand 0.35]
  py a11y.py text    noidung.md                           # ngôn ngữ dễ hiểu, alt ảnh, chữ link, tiêu đề

Mã thoát: 1 nếu có LỖI. Kiểm tự động chỉ bắt một phần - vẫn cần người thật, bàn phím, trình đọc màn hình.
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


def vn(x, d=2):
    s = f"{x:,.{d}f}".replace(",", "§").replace(".", ",").replace("§", ".")
    if d and "," in s:
        s = s.rstrip("0").rstrip(",")
    return s


class Report:
    def __init__(self):
        self.err, self.warn, self.info = [], [], []

    def e(self, m):
        self.err.append(m)

    def w(self, m):
        self.warn.append(m)

    def i(self, m):
        self.info.append(m)

    def show(self, ok_msg):
        for m in self.info:
            print("THÔNG TIN", m)
        for m in self.err:
            print("LỖI     ", m)
        for m in self.warn:
            print("CẢNH BÁO", m)
        if not self.err and not self.warn:
            print(ok_msg)
        return 1 if self.err else 0


# =============================================================== màu
def hex_rgb(h):
    h = h.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if not re.fullmatch(r"[0-9a-fA-F]{6}", h):
        raise ValueError(f"mã màu không hợp lệ: {h}")
    return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]


def to_hex(rgb):
    return "#" + "".join(f"{round(max(0, min(1, c)) * 255):02X}" for c in rgb)


def lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def gam(c):
    c = max(0.0, min(1.0, c))
    return c * 12.92 if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def lum_rgb(rgb):
    r, g, b = (lin(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio_rgb(a, b):
    la, lb = lum_rgb(a), lum_rgb(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def ratio(a, b):
    return ratio_rgb(hex_rgb(a), hex_rgb(b))


def rgb_oklab(rgb):
    r, g, b = (lin(c) for c in rgb)
    l = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
    l, m, s = (math.copysign(abs(x) ** (1 / 3), x) for x in (l, m, s))
    return (0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
            1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
            0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s)


def oklab_lin(L, A, B):
    l = (L + 0.3963377774 * A + 0.2158037573 * B) ** 3
    m = (L - 0.1055613458 * A - 0.0638541728 * B) ** 3
    s = (L - 0.0894841775 * A - 1.2914855480 * B) ** 3
    return (4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
            -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
            -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s)


def oklab_rgb(L, A, B):
    """Chuyển về sRGB; ngoài gam thì giảm độ bão hoà (giữ sắc độ, độ sáng)."""
    for k in range(41):
        f = 1 - k / 40
        c = oklab_lin(L, A * f, B * f)
        if all(-1e-4 <= x <= 1 + 1e-4 for x in c):
            return [gam(x) for x in c]
    return [gam(x) for x in oklab_lin(L, 0, 0)]


def fix_color(fg, bg, target):
    """Đổi độ sáng OKLab của màu chữ (giữ sắc độ) tới khi đạt tỉ lệ mục tiêu; trả hex gần nhất."""
    L, A, B = rgb_oklab(hex_rgb(fg))
    bgl = lum_rgb(hex_rgb(bg))
    best = None
    for direction in (-1, 1):
        for k in range(1, 201):
            nl = L + direction * k / 200
            if not 0 <= nl <= 1:
                break
            rgb = oklab_rgb(nl, A, B)
            if ratio_rgb(rgb, hex_rgb(bg)) >= target:
                cand = (abs(nl - L), to_hex(rgb))
                if best is None or cand[0] < best[0]:
                    best = cand
                break
    if best is None:
        return "#000000" if bgl > 0.18 else "#FFFFFF"
    return best[1]


LEVELS = [("Chữ thường AA", 4.5), ("Chữ thường AAA", 7), ("Chữ lớn AA (>= 24 px, hoặc >= 18,7 px đậm)", 3),
          ("Chữ lớn AAA", 4.5), ("Thành phần giao diện/ đồ hoạ (viền ô nhập, biểu tượng)", 3)]


def badge(r):
    if r >= 7:
        return "AAA"
    if r >= 4.5:
        return "AA"
    if r >= 3:
        return "Lớn"
    return "✗"


def load_palette(p):
    d = json.loads(pathlib.Path(p).read_text(encoding="utf-8"))
    cols = d.get("colors", d) if isinstance(d, dict) else d
    out = []
    for i, c in enumerate(cols):
        if isinstance(c, str):
            out.append({"name": c.upper(), "hex": c.upper()})
        else:
            out.append({"name": c.get("name", c["hex"]), "hex": to_hex(hex_rgb(c["hex"])),
                        "role": c.get("role", "")})
    return d if isinstance(d, dict) else {}, out


PAGE_CSS = """*{box-sizing:border-box}body{margin:0;padding:28px;font-family:'Be Vietnam Pro',sans-serif;color:#1d1d1b;background:#fff}
h1{font-size:22px;margin:0 0 6px;font-weight:500}p.sub{margin:0 0 18px;color:#555;font-size:13px}
table{border-collapse:collapse}td,th{font-size:12px;padding:0;border:1px solid #fff}th{font-weight:500;text-align:left;padding:4px 6px;color:#444}
.note{font-size:12px;color:#555;margin-top:14px;max-width:900px}"""


def head(title):
    return (f"<!doctype html><html lang='vi'><head><meta charset='utf-8'><title>{esc(title)}</title>"
            f"<link rel='stylesheet' href='fonts/fonts.css'><style>{PAGE_CSS}</style></head><body>")


def copy_fonts(out):
    dst = out / "fonts"
    if not dst.exists():
        shutil.copytree(ASSETS / "fonts", dst)


def shoot(html_path, png, width=1200, selector=None, full=True):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = _launch_browser(p, args=["--allow-file-access-from-files"])
        pg = b.new_page(viewport={"width": width, "height": 200}, device_scale_factor=1)
        pg.goto(pathlib.Path(html_path).resolve().as_uri())
        pg.evaluate("document.fonts.ready")
        pg.wait_for_timeout(300)
        if selector:
            pg.locator(selector).screenshot(path=str(png))
        else:
            pg.screenshot(path=str(png), full_page=full)
        b.close()


def cmd_contrast(a):
    if not a.palette:
        if len(a.colors) != 2:
            sys.exit("Cần 2 màu: py a11y.py contrast CHỮ NỀN (hoặc --palette file.json)")
        fg, bg = (to_hex(hex_rgb(c)) for c in a.colors)
        r = ratio(fg, bg)
        print(f"{fg} trên {bg}: {vn(r)}:1")
        for name, t in LEVELS:
            ok = r >= t
            line = f"  {'ĐẠT ' if ok else 'TRƯỢT'} {name} (>= {vn(t, 1)}:1)"
            if not ok:
                line += f" -> thử chữ {fix_color(fg, bg, t)}"
            print(line)
        print("  WCAG 2.x. Tương phản đủ chưa chắc dễ đọc: kiểm thêm cỡ chữ, độ đậm, nền ảnh, màn hình ngoài trời.")
        return 0 if r >= 4.5 else 1
    meta, cols = load_palette(a.palette)
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    copy_fonts(out)
    rows = []
    good = []
    for bg in cols:
        cells = []
        for fg in cols:
            if fg["hex"] == bg["hex"]:
                cells.append("<td style='background:#f4f4f4;width:112px;height:64px'></td>")
                continue
            r = ratio(fg["hex"], bg["hex"])
            bd = badge(r)
            dim = "" if r >= 3 else "opacity:.35;"
            cells.append(f"<td style='background:{bg['hex']};color:{fg['hex']};width:112px;height:64px;padding:6px 8px;{dim}'>"
                         f"<div style='font-size:17px;font-weight:500'>Chữ Aa</div>"
                         f"<div style='font-size:11px'>{vn(r)}:1 · {bd}</div></td>")
            if r >= 4.5:
                good.append((r, fg["name"], bg["name"]))
        rows.append(f"<tr><th>{esc(bg['name'])}<br><span style='color:#888'>{bg['hex']}</span></th>{''.join(cells)}</tr>")
    hdr = "".join(f"<th>{esc(c['name'])}</th>" for c in cols)
    page = (head("Ma trận tương phản") + f"<h1>Ma trận tương phản {esc(meta.get('name', ''))}</h1>"
            "<p class='sub'>Hàng = nền, cột = chữ. AAA >= 7:1 · AA >= 4,5:1 (chữ thường) · Lớn >= 3:1 (chữ lớn, biểu tượng, viền) · ✗ không dùng cho chữ (làm mờ).</p>"
            f"<table><tr><th>nền \\ chữ</th>{hdr}</tr>{''.join(rows)}</table>"
            "<p class='note'>WCAG 2.x, tính theo độ chói tương đối. Chữ trên ảnh/ chuyển màu: đo ở vùng sáng nhất sau chữ. Không dùng màu là cách duy nhất để truyền thông tin.</p></body></html>")
    (out / "contrast.html").write_text(page, encoding="utf-8")
    print(f"Ma trận {len(cols)} x {len(cols)} -> {out / 'contrast.html'}")
    print(f"Cặp đạt chữ thường (>= 4,5:1): {len(good)}/{len(cols) * (len(cols) - 1)}")
    for r, f, b in sorted(good, reverse=True)[:12]:
        print(f"  {vn(r)}:1  {f} trên {b}")
    if a.png:
        shoot(out / "contrast.html", out / "contrast.png", width=200 + 116 * len(cols))
        print(f"PNG -> {out / 'contrast.png'}")
    return 0


# =============================================================== mù màu
# Machado, Oliveira & Fernandes (2009), mức nặng 1,0; áp trên RGB tuyến tính.
CVD = {
    "protan": ("Mù đỏ (protanopia)", [[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216], [-0.003882, -0.048116, 1.051998]]),
    "deutan": ("Mù lục (deuteranopia)", [[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.011820, 0.042940, 0.968881]]),
    "tritan": ("Mù lam (tritanopia)", [[1.255528, -0.076749, -0.178779], [-0.078411, 0.930809, 0.147602], [0.004733, 0.691367, 0.303900]]),
    "achro": ("Đơn sắc (achromatopsia)", [[0.2126, 0.7152, 0.0722]] * 3),
}


def simulate(rgb, kind):
    m = CVD[kind][1]
    l = [lin(c) for c in rgb]
    return [gam(sum(m[i][j] * l[j] for j in range(3))) for i in range(3)]


def dist(a, b):
    p, q = rgb_oklab(a), rgb_oklab(b)
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(p, q)))


def cmd_cvd(a):
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    copy_fonts(out)
    t = pathlib.Path(a.target)
    if t.suffix.lower() == ".json":
        return cvd_palette(t, out, a)
    return cvd_page(t, out, a)


def cvd_palette(path, out, a):
    meta, cols = load_palette(path)
    rep = Report()
    kinds = ["normal"] + list(CVD)
    sim = {k: [hex_rgb(c["hex"]) if k == "normal" else simulate(hex_rgb(c["hex"]), k) for c in cols] for k in kinds}
    for i in range(len(cols)):
        for j in range(i + 1, len(cols)):
            d0 = dist(sim["normal"][i], sim["normal"][j])
            for k in CVD:
                if k == "achro":
                    continue
                d = dist(sim[k][i], sim[k][j])
                if d < 0.06 and d0 >= 0.1:
                    rep.w(f"{cols[i]['name']} và {cols[j]['name']} gần như trùng với người {CVD[k][0].lower()} "
                          f"(khoảng cách OKLab {vn(d, 3)}, bình thường {vn(d0, 3)}) - đừng chỉ dựa vào màu để phân biệt")
            lr = ratio_rgb(sim["normal"][i], sim["normal"][j])
            if d0 >= 0.1 and lr < 1.3:
                rep.i(f"{cols[i]['name']} / {cols[j]['name']}: độ sáng gần nhau ({vn(lr)}:1) - khi in đen trắng hoặc đơn sắc sẽ lẫn")
    rows = []
    for k in kinds:
        label = "Bình thường" if k == "normal" else CVD[k][0]
        cells = "".join(f"<td style='background:{to_hex(c)};width:110px;height:56px;box-shadow:inset 0 0 0 1px rgba(0,0,0,.08)'></td>" for c in sim[k])
        rows.append(f"<tr><th style='width:190px'>{esc(label)}</th>{cells}</tr>")
    names = "".join(f"<th>{esc(c['name'])}<br><span style='color:#888'>{c['hex']}</span></th>" for c in cols)
    page = (head("Mô phỏng mù màu") + f"<h1>Mô phỏng thị giác màu {esc(meta.get('name', ''))}</h1>"
            "<p class='sub'>Mô phỏng Machado 2009 mức nặng nhất; người thật đa số ở mức nhẹ hơn. Khoảng 8% nam và 0,5% nữ có thiếu hụt sắc giác đỏ-lục.</p>"
            f"<table><tr><th></th>{names}</tr>{''.join(rows)}</table>"
            "<p class='note'>Cặp màu lẫn: thêm khác biệt độ sáng, nhãn chữ trực tiếp, hoa văn/ nét đứt, biểu tượng - không chỉ đổi màu.</p></body></html>")
    (out / "cvd.html").write_text(page, encoding="utf-8")
    print(f"Mô phỏng {len(cols)} màu -> {out / 'cvd.html'}")
    if a.png:
        shoot(out / "cvd.html", out / "cvd.png", width=260 + 114 * len(cols))
        print(f"PNG -> {out / 'cvd.png'}")
    return rep.show("Không có cặp màu nào lẫn nghiêm trọng khi mô phỏng.")


def cvd_page(t, out, a):
    if not t.exists():
        sys.exit(f"Không thấy {t}")
    src = out / "_source.png"
    if t.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp", ".gif"):
        shutil.copy(t, src)
    else:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b = _launch_browser(p, args=["--allow-file-access-from-files"])
            pg = b.new_page(viewport={"width": a.width, "height": a.height})
            if t.suffix.lower() == ".svg":
                wrap = out / "_wrap.html"
                wrap.write_text(f"<!doctype html><body style='margin:0'><img src='{t.resolve().as_uri()}' style='max-width:100%'></body>",
                                encoding="utf-8")
                pg.goto(wrap.as_uri())
            else:
                pg.goto(t.resolve().as_uri())
            pg.wait_for_timeout(600)
            pg.screenshot(path=str(src), full_page=False)
            b.close()
    filters = []
    for k, (label, m) in CVD.items():
        vals = " ".join(" ".join(f"{x:.6f}" for x in row) + " 0 0" for row in m) + " 0 0 0 1 0"
        filters.append(f"<filter id='{k}' color-interpolation-filters='linearRGB'><feColorMatrix type='matrix' values='{vals}'/></filter>")
    panels = [("Bình thường", "none")] + [(lab, f"url(#{k})") for k, (lab, _) in CVD.items()]
    cells = "".join(f"<figure><img src='_source.png' style='filter:{f}'><figcaption>{esc(lab)}</figcaption></figure>" for lab, f in panels)
    page = (head("Mô phỏng mù màu") +
            f"<svg width='0' height='0' style='position:absolute'><defs>{''.join(filters)}</defs></svg>"
            "<style>#grid{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;width:1500px}figure{margin:0}"
            "img{width:100%;display:block;border:1px solid #ddd}figcaption{font-size:14px;padding:6px 0 0;font-weight:500}</style>"
            f"<h1>Mô phỏng thị giác màu: {esc(t.name)}</h1><p class='sub'>Machado 2009, mức nặng nhất. Thông tin nào biến mất ở ô nào thì phải có cách nhận biết khác ngoài màu.</p>"
            f"<div id='grid'>{cells}</div></body></html>")
    (out / "cvd.html").write_text(page, encoding="utf-8")
    shoot(out / "cvd.html", out / "cvd.png", width=1560)
    print(f"Ảnh so sánh 5 ô -> {out / 'cvd.png'}")
    return 0


# =============================================================== chuỗi đa ngôn ngữ
PH_RE = re.compile(r"\{\{?\s*([A-Za-z_][A-Za-z0-9_.]*)\s*(?=[},])|%(?:\d+\$)?[sdif@]|%\{[A-Za-z_]\w*\}")
TAG_RE = re.compile(r"</?([a-zA-Z][a-zA-Z0-9]*)[^>]*>")
VI_MARKS = set("ăâđêôơưáàảãạắằẳẵặấầẩẫậéèẻẽẹếềểễệíìỉĩịóòỏõọốồổỗộớờởỡợúùủũụứừửữựýỳỷỹỵ")
BAD_LINK = ["bấm vào đây", "nhấn vào đây", "click vào đây", "tại đây", "ở đây", "xem thêm", "click here", "here", "read more", "link"]


def placeholders(s):
    out = []
    for m in PH_RE.finditer(s):
        out.append(m.group(1) or m.group(0))
    return sorted(out)


def tags(s):
    return sorted(m.group(0).split()[0].rstrip(">").lower() for m in TAG_RE.finditer(s))


def strip_ph(s):
    return TAG_RE.sub("", PH_RE.sub("", s))


def looks_unaccented_vi(s):
    t = strip_ph(icu_branch(s, 2)).lower()
    words = [w for w in re.findall(r"[^\W\d_]+", t) if len(w) > 1]
    return len(words) >= 3 and not any(ch in VI_MARKS for ch in t)


def text_of(v):
    return v if isinstance(v, str) else (v or {}).get("text", "")


def lint_strings(d):
    rep = Report()
    src = d.get("source", "vi")
    locs = d.get("locales") or [src]
    allow = set(d.get("allow_same", []))
    glossary = d.get("glossary", {})
    S = d.get("strings", {})
    if not S:
        rep.e("Không có 'strings'")
        return rep, {}
    stats = {}
    for key, ent in S.items():
        base = ent.get(src)
        if not base:
            rep.e(f"{key}: thiếu chuỗi nguồn ({src})")
            continue
        for loc in locs:
            s = ent.get(loc)
            if s is None or s == "":
                rep.e(f"{key} [{loc}]: chưa dịch")
                continue
            if unicodedata.normalize("NFC", s) != s:
                rep.w(f"{key} [{loc}]: chưa chuẩn hoá Unicode NFC (dấu tổ hợp) - có thể hiển thị/ tìm kiếm sai")
            if s != s.strip():
                rep.w(f"{key} [{loc}]: thừa khoảng trắng đầu/ cuối")
            if "  " in s:
                rep.w(f"{key} [{loc}]: hai dấu cách liền nhau")
            if re.search(r"\s[,.;:!?]", s) and loc.startswith("vi"):
                rep.w(f"{key} [{loc}]: dấu câu đứng sau khoảng trắng")
            if loc != src:
                if placeholders(s) != placeholders(base):
                    rep.e(f"{key} [{loc}]: biến không khớp nguồn {placeholders(base)} vs {placeholders(s)}")
                if tags(s) != tags(base):
                    rep.e(f"{key} [{loc}]: thẻ HTML không khớp nguồn")
                if s == base and s not in allow and len(strip_ph(s)) > 3:
                    rep.w(f"{key} [{loc}]: giống hệt nguồn - chưa dịch? (thêm vào allow_same nếu cố ý)")
                eb, es = base.rstrip()[-1:], s.rstrip()[-1:]
                if eb in ".!?:" and es not in ".!?:…。" and loc != "pseudo":
                    rep.i(f"{key} [{loc}]: nguồn kết thúc bằng '{eb}', bản dịch không")
            if loc.startswith("vi"):
                if looks_unaccented_vi(s) and s not in allow:
                    rep.w(f"{key} [{loc}]: tiếng Việt không dấu? \"{s[:40]}\"")
                if re.search(r"(?<![\d.,])\d{1,3}(,\d{3})+(?![\d,])", s):
                    rep.w(f"{key} [{loc}]: số kiểu Anh (1,250) - tiếng Việt viết 1.250 và 3,5")
            if loc.startswith("en"):
                if re.search(r"(?<![\d.,])\d{1,3}(\.\d{3})+(?![\d.])", s):
                    rep.w(f"{key} [{loc}]: số kiểu Việt (1.250) trong tiếng Anh - viết 1,250")
                if re.search(r"\d\s?đ\b|\d\s?đồng", s):
                    rep.w(f"{key} [{loc}]: tiền tệ 'đ' trong tiếng Anh - dùng VND hoặc ₫")
                if re.search(r"\b\d{1,2}/\d{1,2}/\d{2,4}\b", s):
                    rep.i(f"{key} [{loc}]: ngày dạng số dễ hiểu nhầm DD/MM vs MM/DD - nên viết 7 Dec 2026")
                if re.search(r"\{\s*\w+\s*,\s*plural", s) and not re.search(r"\bone\s*\{", s):
                    rep.w(f"{key} [{loc}]: plural tiếng Anh thiếu nhánh 'one'")
                if any(ch in VI_MARKS for ch in strip_ph(s).lower()) and s not in allow:
                    rep.w(f"{key} [{loc}]: có chữ tiếng Việt có dấu trong bản tiếng Anh - chưa dịch?")
            if re.search(r"\{\s*\w+\s*,\s*plural", s) and not re.search(r"\bother\s*\{", s):
                rep.e(f"{key} [{loc}]: plural thiếu nhánh 'other'")
            mx = ent.get("max")
            if mx and len(strip_ph(s)) > mx:
                rep.e(f"{key} [{loc}]: {len(strip_ph(s))} ký tự > giới hạn {mx}")
            low = strip_ph(s).lower().strip(" .!")
            if ent.get("link") and low in BAD_LINK:
                rep.w(f"{key} [{loc}]: chữ liên kết \"{s}\" không nói đích đến - người dùng trình đọc màn hình nghe danh sách link rời")
        for term, tr in glossary.items():
            if term.lower() in base.lower():
                for loc, want in tr.items():
                    s = ent.get(loc, "")
                    if s and want.lower() not in s.lower():
                        rep.w(f"{key} [{loc}]: thuật ngữ \"{term}\" nên dịch là \"{want}\" (bảng thuật ngữ)")
        for loc in locs:
            if loc != src and ent.get(loc):
                stats.setdefault(loc, []).append(len(ent[loc]) / max(1, len(base)))
    for loc, rs in stats.items():
        rs.sort()
        rep.i(f"Độ dài {loc}/{src}: trung vị {vn(rs[len(rs) // 2])} lần, dài nhất {vn(rs[-1])} lần ({len(rs)} chuỗi)")
    return rep, stats


FIT_JS = """() => [...document.querySelectorAll('.box')].map(b => {
  const over = b.scrollWidth > b.clientWidth + 1 || b.scrollHeight > b.clientHeight + 1;
  if (over) b.classList.add('over');
  return {key: b.dataset.key, loc: b.dataset.loc, over, need: b.scrollWidth, have: b.clientWidth, lines: Math.round(b.scrollHeight / parseFloat(getComputedStyle(b).lineHeight))};
})"""


def icu_branch(s, n):
    """Chọn nhánh plural/select theo n (one nếu n == 1 và có, ngược lại other); thay # bằng n."""
    out, i = [], 0
    while i < len(s):
        m = re.compile(r"\{\s*(\w+)\s*,\s*(plural|select|selectordinal)\s*,").match(s, i)
        if not m:
            out.append(s[i])
            i += 1
            continue
        j, depth, body = m.end(), 1, ""
        while j < len(s) and depth:
            depth += {"{": 1, "}": -1}.get(s[j], 0)
            if depth:
                body += s[j]
            j += 1
        branches = dict(re.findall(r"(=?\w+)\s*\{((?:[^{}]|\{[^{}]*\})*)\}", body))
        pick = branches.get("=%d" % n) or (branches.get("one") if n == 1 else None) or branches.get("other", "")
        out.append(icu_branch(pick, n).replace("#", str(n)))
        i = j
    return "".join(out)


def sample_text(s, ent, loc):
    smp = ent.get("sample", {})
    n = int(smp.get("_n", 12)) if isinstance(smp.get("_n", 12), (int, float)) else 12
    s = icu_branch(s, n)

    def rep(m):
        v = smp.get(m.group(1))
        if isinstance(v, dict):
            v = v.get(loc, v.get("en", next(iter(v.values()))))
        return str(v) if v is not None else "{" + m.group(1) + "}"
    return re.sub(r"\{\{?\s*([A-Za-z_][A-Za-z0-9_.]*)\s*\}?\}", rep, s)


SAFE_TAG = re.compile(r"&lt;(/?)(b|strong|i|em|br)&gt;")


def cmd_strings(a):
    path = pathlib.Path(a.file)
    d = json.loads(path.read_text(encoding="utf-8"))
    rep, _ = lint_strings(d)
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    copy_fonts(out)
    src = d.get("source", "vi")
    locs = d.get("locales") or [src]
    font = d.get("font", {})
    fam, size, wt = font.get("family", "Be Vietnam Pro"), font.get("size", 16), font.get("weight", 500)
    lh = font.get("line_height", 1.4)
    rows = []
    for key, ent in d.get("strings", {}).items():
        mpx = ent.get("max_px")
        lines = ent.get("lines", 1)
        st = ent.get("style", {})
        fs, fw = st.get("size", size), st.get("weight", wt)
        cells = []
        for loc in locs:
            s = sample_text(ent.get(loc, ""), ent, loc)
            wcss = f"width:{mpx}px;" if mpx else "max-width:320px;"
            hcss = f"height:{lines * fs * lh:.1f}px;" if mpx else ""
            ws = "white-space:nowrap;" if lines == 1 else ""
            cls = "box" if mpx else "free"
            shown = SAFE_TAG.sub(r"<\1\2>", esc(s))
            lang = esc(loc if loc != "pseudo" else "en")
            cells.append(f"<td><div class='{cls}' lang='{lang}' data-key='{esc(key)}' data-loc='{esc(loc)}' "
                         f"style='{wcss}{hcss}{ws}font-size:{fs}px;font-weight:{fw};line-height:{lh}'>{shown}</div></td>")
        lim = (f"{mpx} px" + (f" · {lines} dòng" if lines > 1 else "")) if mpx else "—"
        note = esc(ent.get("note", ""))
        rows.append(f"<tr><th><code>{esc(key)}</code><br><span class='m'>{lim}</span><br><span class='m'>{note}</span></th>{''.join(cells)}</tr>")
    hdr = "".join(f"<th>{esc(l)}</th>" for l in locs)
    issues = "".join(f"<li class='e'>{esc(m)}</li>" for m in rep.err) + "".join(f"<li class='w'>{esc(m)}</li>" for m in rep.warn)
    page = (head("Kiểm chuỗi đa ngôn ngữ") +
            f"<style>.box,.free{{font-family:'{esc(fam)}',sans-serif;overflow:hidden;background:#EEF3EF;outline:1px dashed #7A9A85;padding:0}}"
            ".free{background:none;outline:none}.box.over{background:#FBE3E0;outline:2px solid #B3261E}"
            "td{padding:10px 14px 10px 0;vertical-align:top;border-bottom:1px solid #e6e6e6}th{vertical-align:top;padding:10px 14px 10px 0;border-bottom:1px solid #e6e6e6}"
            ".m{color:#777;font-weight:400}code{font-size:12px}li.e{color:#B3261E}li.w{color:#7A5A00}ul{font-size:12px;padding-left:18px}</style>"
            f"<h1>Kiểm chuỗi đa ngôn ngữ: {esc(path.name)}</h1>"
            f"<p class='sub'>Phông {esc(fam)} {size}px/{wt}. Ô viền đỏ = tràn khung (đo bằng trình duyệt). Ô xanh = khung giới hạn thật.</p>"
            f"<table><tr><th>Khoá</th>{hdr}</tr>{''.join(rows)}</table>"
            f"<ul>{issues}</ul></body></html>")
    (out / "strings.html").write_text(page, encoding="utf-8")
    print(f"Báo cáo -> {out / 'strings.html'}")
    if a.fit or a.png:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b = _launch_browser(p, args=["--allow-file-access-from-files"])
            pg = b.new_page(viewport={"width": 300 + 340 * len(locs), "height": 800})
            pg.goto((out / "strings.html").resolve().as_uri())
            pg.evaluate("document.fonts.ready")
            pg.wait_for_timeout(300)
            res = pg.evaluate(FIT_JS)
            for r in res:
                if r["over"]:
                    msg = f"{r['key']} [{r['loc']}]: tràn khung - cần {r['need']} px, có {r['have']} px"
                    if r["lines"] > 1:
                        msg += f" ({r['lines']} dòng)"
                    rep.e(msg)
            if a.png:
                pg.screenshot(path=str(out / "strings.png"), full_page=True)
                print(f"PNG -> {out / 'strings.png'}")
            b.close()
    return rep.show("Không phát hiện lỗi chuỗi.")


# =============================================================== pseudo-localization
ACC = dict(zip("aceinorsuyAEIOUCNYgklt", "àçéîñöŕšûýÅÉÎÖÜÇÑÝĝķļţ"))


def pseudo(s, expand):
    parts = re.split(r"(\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}|%(?:\d+\$)?[sdif@]|<[^>]+>)", s)
    outp = []
    letters = 0
    for i, p in enumerate(parts):
        if i % 2:
            outp.append(p)
        else:
            outp.append("".join(ACC.get(c, c) for c in p))
            letters += sum(c.isalpha() for c in p)
    pad = "~" * max(1, round(letters * expand))
    return "⟦" + "".join(outp) + " " + pad + "⟧"


def cmd_pseudo(a):
    path = pathlib.Path(a.file)
    d = json.loads(path.read_text(encoding="utf-8"))
    frm = a.src or ("en" if "en" in (d.get("locales") or []) else d.get("source", "vi"))
    n = 0
    for key, ent in d.get("strings", {}).items():
        if ent.get(frm):
            ent["pseudo"] = pseudo(ent[frm], a.expand)
            n += 1
    locs = d.get("locales") or [d.get("source", "vi")]
    if "pseudo" not in locs:
        locs.append("pseudo")
    d["locales"] = locs
    outp = pathlib.Path(a.out)
    outp.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Tạo {n} chuỗi giả lập từ '{frm}' (dài thêm ~{round(a.expand * 100)}%, ký tự có dấu, khung ⟦ ⟧) -> {outp}")
    print("Chạy `strings` với --fit để thấy chỗ tràn; chữ nào không có ⟦ ⟧ trên giao diện là chuỗi viết cứng chưa qua tệp dịch.")
    return 0


# =============================================================== ngôn ngữ dễ hiểu
def cmd_text(a):
    path = pathlib.Path(a.file)
    raw = path.read_text(encoding="utf-8")
    rep = Report()
    if unicodedata.normalize("NFC", raw) != raw:
        rep.w("Văn bản chưa chuẩn hoá NFC")
    last = 0
    for ln, line in enumerate(raw.splitlines(), 1):
        m = re.match(r"^(#{1,6})\s", line)
        if m:
            lv = len(m.group(1))
            if last and lv > last + 1:
                rep.w(f"Dòng {ln}: tiêu đề nhảy từ cấp {last} xuống cấp {lv}")
            last = lv
        for m in re.finditer(r"!\[([^\]]*)\]\(([^)]+)\)", line):
            alt = m.group(1).strip()
            if not alt:
                rep.w(f"Dòng {ln}: ảnh {m.group(2)} không có alt (nếu ảnh trang trí thì ghi rõ trong mã HTML alt=\"\")")
            elif re.match(r"(hình ảnh|ảnh|hình|image of|picture of|photo of)\b", alt.lower()):
                rep.i(f"Dòng {ln}: alt bắt đầu bằng \"{alt.split()[0]}\" - trình đọc màn hình đã báo là ảnh, vào thẳng nội dung")
            elif len(alt) > 160:
                rep.i(f"Dòng {ln}: alt dài {len(alt)} ký tự - ảnh phức tạp (biểu đồ) nên có mô tả dài bên cạnh")
            elif re.search(r"\.(jpe?g|png|webp|svg)$", alt.lower()):
                rep.w(f"Dòng {ln}: alt là tên tệp")
        for m in re.finditer(r"(?<!!)\[([^\]]+)\]\(([^)]+)\)", line):
            if m.group(1).strip().lower().strip(".!") in BAD_LINK:
                rep.w(f"Dòng {ln}: chữ liên kết \"{m.group(1)}\" không nói đích đến")
        run = best = 0
        for wd in re.findall(r"[^\W\d_]+", line):
            run = run + 1 if (len(wd) > 1 and wd.isupper()) else 0
            best = max(best, run)
        if best >= 4:
            rep.i(f"Dòng {ln}: đoạn VIẾT HOA dài - khó đọc, trình đọc màn hình có thể đánh vần")
    body = re.sub(r"```.*?```", "", raw, flags=re.S)
    body = re.sub(r"!\[[^\]]*\]\([^)]+\)", "", body)
    body = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", body)
    kept = []
    for line in body.splitlines():
        st = line.strip()
        words = re.findall(r"[^\W\d_]+", st)
        if st.startswith(("#", "|")) or (len(words) >= 3 and sum(1 for w in words if len(w) > 1 and w.isupper()) >= 0.8 * len(words)):
            kept.append("")  # tiêu đề, bảng, dòng viết hoa: không tính câu/ viết tắt
            continue
        kept.append(re.sub(r"^\s*([-*+>]|\d+[.)])\s+", "", line))
    body = "\n".join(kept)
    paras = [p for p in re.split(r"\n\s*\n", body) if p.strip()]
    sents_all = []
    for pi, p in enumerate(paras, 1):
        sents = [s for s in re.split(r"(?<=[.!?…])\s+", " ".join(p.split())) if s.strip()]
        sents_all += sents
        if len(sents) > 6:
            rep.i(f"Đoạn {pi}: {len(sents)} câu - cân nhắc tách đoạn")
        for s in sents:
            n = len(s.split())
            if n > a.max_words:
                rep.w(f"Đoạn {pi}: câu {n} tiếng: \"{s[:70]}…\" - tách thành câu ngắn")
    acr = sorted(set(re.findall(r"\b[A-ZĐ]{2,6}\b", body)))
    unexplained = [x for x in acr if not re.search(r"\(\s*" + re.escape(x) + r"\s*\)|\b" + re.escape(x) + r"\s*\(", body)
                   and x not in ("OK", "TP", "VN", "PDF", "URL", "HTML", "CSS", "QR", "ID")]
    if unexplained:
        rep.i("Viết tắt chưa giải thích lần đầu: " + ", ".join(unexplained[:15]))
    if sents_all:
        avg = sum(len(s.split()) for s in sents_all) / len(sents_all)
        rep.i(f"{len(paras)} đoạn, {len(sents_all)} câu, trung bình {vn(avg, 1)} tiếng/ câu "
              f"(tiếng Việt đếm theo âm tiết; dễ đọc cho đại chúng ~ 15-25 tiếng/ câu)")
    return rep.show("Không phát hiện vấn đề rõ ràng. Vẫn nên thử đọc với người dùng thật.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    c = sp.add_parser("contrast")
    c.add_argument("colors", nargs="*")
    c.add_argument("--palette")
    c.add_argument("--out", default="out")
    c.add_argument("--png", action="store_true")
    v = sp.add_parser("cvd")
    v.add_argument("target")
    v.add_argument("--out", default="out")
    v.add_argument("--png", action="store_true")
    v.add_argument("--width", type=int, default=1280)
    v.add_argument("--height", type=int, default=800)
    s = sp.add_parser("strings")
    s.add_argument("file")
    s.add_argument("--out", default="out")
    s.add_argument("--fit", action="store_true")
    s.add_argument("--png", action="store_true")
    p = sp.add_parser("pseudo")
    p.add_argument("file")
    p.add_argument("--out", required=True)
    p.add_argument("--from", dest="src")
    p.add_argument("--expand", type=float, default=0.35)
    t = sp.add_parser("text")
    t.add_argument("file")
    t.add_argument("--max-words", type=int, default=40)
    a = ap.parse_args()
    fn = {"contrast": cmd_contrast, "cvd": cmd_cvd, "strings": cmd_strings, "pseudo": cmd_pseudo, "text": cmd_text}[a.cmd]
    sys.exit(fn(a) or 0)


if __name__ == "__main__":
    main()
