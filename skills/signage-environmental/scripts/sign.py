"""sign.py - hệ thống biển báo và định hướng (wayfinding): cỡ chữ theo khoảng cách nhìn, bảng biển (sign schedule),
bản vẽ mặt biển và mặt đứng lắp đặt, sơ đồ vị trí biển. Chỉ thư viện chuẩn; PDF/PNG cần Edge + `pip install playwright`.

  py sign.py size  15 [--speed 0] [--words 4]         # cỡ chữ hoa (mm) cho khoảng cách nhìn 15 m (+ xe chạy: km/h, số từ)
  py sign.py check signs.json                         # lint: chữ đủ lớn, vừa mặt biển, song ngữ, mũi tên, tương phản, Unicode
  py sign.py build signs.json --out out [--pdf] [--png]
        # index.html: tóm tắt, bảng biển, mặt biển theo tỉ lệ, mặt đứng lắp đặt (người 1,7 m làm thước), sơ đồ vị trí
        # + schedule.csv; --pdf: A3 ngang; --png: ảnh từng phần

Đơn vị: mm cho kích thước biển và độ cao lắp; mét cho khoảng cách nhìn; sơ đồ mặt bằng theo mm.
Mã thoát check: 1 nếu có LỖI.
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

# Hệ số kinh nghiệm (chữ hoa sans đậm vừa, tương phản tốt, ban ngày). Luôn làm mẫu 1:1 và đứng thử tại chỗ.
K_COMFORT = 4.0   # mm chữ hoa cho mỗi mét: đọc thoải mái, người lớn tuổi/ thị lực kém
K_MIN = 2.8       # mm/m: giới hạn đọc được trong điều kiện tốt (tương đương chỉ số dễ đọc ~30 ft/in)
CHAR_W = 0.72     # bề rộng trung bình một ký tự / chiều cao chữ hoa (Be Vietnam Pro Medium, có dấu; ước thận trọng)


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
    return f"{x:,.{d}f}".replace(",", "§").replace(".", ",").replace("§", ".")


def need_cap(dist_m, speed=0, words=0):
    d = dist_m
    if speed:
        v = speed / 3.6
        d = max(d, v * (2.5 + 0.33 * max(words, 1)))  # phản xạ 2,5 s + đọc 0,33 s/từ (ước lượng)
    return d, d * K_MIN, d * K_COMFORT


def cmd_size(a):
    d, mn, cf = need_cap(a.dist, a.speed, a.words)
    print(f"Khoảng cách đọc: {vn(d, 1)} m" + (f" (xe {a.speed:g} km/h, {a.words} từ: cần bắt đầu đọc từ {vn(d, 1)} m)" if a.speed else ""))
    print(f"  Chữ hoa tối thiểu ~ {vn(mn)} mm · thoải mái ~ {vn(cf)} mm (chữ thường x-height ~ 0,7 lần)")
    print(f"  Mũi tên/ biểu tượng ~ {vn(cf * 1.6)}-{vn(cf * 2)} mm; dòng phụ (tiếng Anh) ~ {vn(cf * 0.65)} mm")
    print("  Kinh nghiệm, không phải quy chuẩn: làm mẫu 1:1 và đứng thử tại vị trí thật; biển an toàn/ PCCC theo quy chuẩn hiện hành.")


# =============================================================== màu
def lum(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


# =============================================================== biểu tượng (lưới 100)
def picto(name, fg, bg):
    S = f'stroke="{fg}" fill="none" stroke-linecap="round" stroke-linejoin="round"'
    man = (f'<circle cx="50" cy="13" r="10" fill="{fg}"/><rect x="33" y="27" width="34" height="36" rx="7" fill="{fg}"/>'
           f'<rect x="35" y="58" width="13" height="38" rx="5" fill="{fg}"/><rect x="52" y="58" width="13" height="38" rx="5" fill="{fg}"/>'
           f'<rect x="21" y="28" width="10" height="34" rx="5" fill="{fg}"/><rect x="69" y="28" width="10" height="34" rx="5" fill="{fg}"/>')
    woman = (f'<circle cx="50" cy="13" r="10" fill="{fg}"/><path d="M38 27H62L76 70H24Z" fill="{fg}" stroke="{fg}" stroke-width="6" stroke-linejoin="round"/>'
             f'<rect x="37" y="66" width="11" height="30" rx="5" fill="{fg}"/><rect x="52" y="66" width="11" height="30" rx="5" fill="{fg}"/>'
             f'<rect x="20" y="29" width="9" height="30" rx="4.5" fill="{fg}" transform="rotate(14 24 29)"/><rect x="71" y="29" width="9" height="30" rx="4.5" fill="{fg}" transform="rotate(-14 76 29)"/>')
    P = {
        "man": man, "woman": woman,
        "wc": f'<g transform="translate(0 8) scale(.48 .84)">{man}</g><g transform="translate(52 8) scale(.48 .84)">{woman}</g><line x1="50" y1="6" x2="50" y2="94" stroke="{fg}" stroke-width="3"/>',
        "accessible": (f'<circle cx="46" cy="12" r="9" fill="{fg}"/><path d="M44 26V56H70L80 82" {S} stroke-width="10"/>'
                       f'<path d="M44 40H64" {S} stroke-width="8"/><path d="M30 46A26 26 0 1 0 70 76" {S} stroke-width="8"/>'),
        "elevator": (f'<rect x="16" y="8" width="68" height="84" rx="6" {S} stroke-width="6"/>'
                     f'<path d="M34 42L50 24L66 42Z" fill="{fg}"/><path d="M34 58L50 76L66 58Z" fill="{fg}"/>'),
        "stairs": f'<path d="M8 88H28V70H48V52H68V34H88V16" {S} stroke-width="9"/>',
        "info": f'<circle cx="50" cy="50" r="44" fill="{fg}"/><circle cx="50" cy="27" r="7" fill="{bg}"/><rect x="43" y="40" width="14" height="38" rx="3" fill="{bg}"/>',
        "exit": (f'<rect x="56" y="8" width="34" height="84" {S} stroke-width="6"/><path d="M10 50H44M30 34L46 50L30 66" {S} stroke-width="9"/>'),
        "cafe": (f'<path d="M18 40H66V64A16 16 0 0 1 50 80H34A16 16 0 0 1 18 64Z" fill="{fg}"/><path d="M66 46H74A10 10 0 0 1 74 66H66" {S} stroke-width="6"/>'
                 f'<path d="M32 30C28 24 36 20 32 12M46 30C42 24 50 20 46 12" {S} stroke-width="4"/><rect x="12" y="84" width="62" height="6" rx="3" fill="{fg}"/>'),
        "parking": (f'<rect x="8" y="8" width="84" height="84" rx="12" fill="{fg}"/>'
                    f'<path d="M36 76V24H54A15 15 0 0 1 54 54H36" stroke="{bg}" fill="none" stroke-width="10" stroke-linejoin="round"/>'),
        "reception": (f'<path d="M18 70A32 32 0 0 1 82 70Z" fill="{fg}"/><rect x="10" y="74" width="80" height="8" rx="3" fill="{fg}"/>'
                      f'<circle cx="50" cy="32" r="5" fill="{fg}"/>'),
        "no_smoking": (f'<rect x="20" y="46" width="52" height="10" fill="{fg}"/><rect x="74" y="46" width="6" height="10" fill="{fg}"/>'
                       f'<circle cx="50" cy="50" r="42" fill="none" stroke="#C8102E" stroke-width="8"/><line x1="21" y1="21" x2="79" y2="79" stroke="#C8102E" stroke-width="8"/>'),
        "meeting": (f'<rect x="18" y="44" width="64" height="12" rx="3" fill="{fg}"/><circle cx="30" cy="28" r="8" fill="{fg}"/><circle cx="70" cy="28" r="8" fill="{fg}"/>'
                    f'<circle cx="30" cy="74" r="8" fill="{fg}"/><circle cx="70" cy="74" r="8" fill="{fg}"/>'),
    }
    return P.get(name)


ARROWS = {"right": 0, "left": 180, "up": -90, "ahead": -90, "down": 90, "up-right": -45, "up-left": -135, "down-right": 45, "down-left": 135}


def arrow(direction, fg):
    r = ARROWS.get(direction, 0)
    return (f'<g transform="rotate({r} 50 50)"><path d="M14 50H78M54 24L82 50L54 76" stroke="{fg}" stroke-width="13" fill="none" '
            f'stroke-linecap="square" stroke-linejoin="miter"/></g>')


# =============================================================== bố cục mặt biển
def type_of(spec, code):
    for t in spec.get("types", []):
        if t["code"] == code:
            return t
    return None


def layout(spec, sign):
    """Trả (svg_inner, issues) cho mặt biển ở hệ toạ độ mm."""
    t = type_of(spec, sign["type"])
    pal = dict(spec.get("palette", {}))
    pal.update(t.get("palette", {}))
    bg, fg, acc = pal.get("bg", "#1F3A33"), pal.get("fg", "#FFFFFF"), pal.get("accent", "#E3B04B")
    W, H = t["w"], t["h"]
    cap = t.get("cap") or math.ceil(need_cap(t.get("view_dist", 10))[2] / 5) * 5
    pad = t.get("pad", cap * 0.9)
    items = sign.get("items", [])
    en = any(i.get("en") for i in items)
    row_h = cap * (2.15 if en else 1.7)
    gap = cap * 0.55
    issues = []
    o = [f'<rect width="{W}" height="{H}" rx="{t.get("radius", 0)}" fill="{bg}"/>']
    if t.get("band"):
        o.append(f'<rect width="{W}" height="{cap * 0.35}" fill="{acc}"/>')
    if sign.get("title"):  # biển định danh: tên phòng lớn, số phòng
        tc = t.get("title_cap", cap * 1.4)
        o.append(f'<text x="{pad}" y="{pad + tc}" font-size="{tc / 0.72:.1f}" font-weight="600" fill="{fg}">{esc(sign["title"])}</text>')
        if sign.get("title_en"):
            o.append(f'<text x="{pad}" y="{pad + tc + cap * 1.3}" font-size="{cap * 0.65 / 0.72:.1f}" fill="{fg}" opacity=".8">{esc(sign["title_en"])}</text>')
        if sign.get("number"):
            o.append(f'<text x="{W - pad}" y="{pad + tc}" font-size="{tc / 0.72:.1f}" font-weight="700" text-anchor="end" fill="{acc}">{esc(sign["number"])}</text>')
        need_w = len(sign["title"]) * tc * CHAR_W + (len(sign.get("number", "")) * tc * CHAR_W + pad if sign.get("number") else 0)
        if need_w > W - 2 * pad:
            issues.append(f"tên '{sign['title']}' rộng ~{vn(need_w)} mm > {vn(W - 2 * pad)} mm khả dụng")
        top = pad + tc + (cap * 1.9 if sign.get("title_en") else cap * 0.8)
    else:
        top = pad
    n = len(items)
    cols = max(1, min(t.get("columns", 1), n or 1))  # biển treo trần: điểm đến xếp ngang theo cột
    nrow = math.ceil(n / cols) if n else 0
    total = nrow * row_h + max(nrow - 1, 0) * gap
    if top + total > H - pad + 0.5:
        issues.append(f"{nrow} dòng cần ~{vn(top + total + pad)} mm cao > {vn(H)} mm")
    y_start = top + (H - pad - top - total) / 2 if not sign.get("title") else top
    psz = cap * 1.55
    colgap = cap * 1.5
    cw = (W - 2 * pad - (cols - 1) * colgap) / cols
    if cols > 1:
        for c in range(1, cols):
            xd = pad + c * cw + (c - 0.5) * colgap
            o.append(f'<line x1="{xd:.1f}" y1="{pad:.1f}" x2="{xd:.1f}" y2="{H - pad:.1f}" stroke="{fg}" stroke-opacity=".35" stroke-width="{max(cap * 0.04, 1):.1f}"/>')
    for k, it in enumerate(items):
        col, row = k % cols, k // cols
        y = y_start + row * (row_h + gap)
        side = "right" if it.get("arrow", "").endswith("right") else "left"
        x0 = pad + col * (cw + colgap)
        x1 = x0 + cw
        if it.get("arrow"):
            ax = x1 - psz if side == "right" else x0
            o.append(f'<g transform="translate({ax:.1f} {y + (row_h - psz) / 2:.1f}) scale({psz / 100:.4f})">{arrow(it["arrow"], acc if t.get("arrow_accent") else fg)}</g>')
            if side == "right":
                x1 -= psz + cap * 0.6
            else:
                x0 += psz + cap * 0.6
        if it.get("picto"):
            g = picto(it["picto"], fg, bg)
            if g is None:
                issues.append(f"không có biểu tượng '{it['picto']}'")
            else:
                o.append(f'<g transform="translate({x0:.1f} {y + (row_h - psz) / 2:.1f}) scale({psz / 100:.4f})">{g}</g>')
                x0 += psz + cap * 0.6
        tx = it.get("text", "")
        ty = y + (row_h - (cap * 1.65 if en else cap)) / 2 + cap
        o.append(f'<text x="{x0:.1f}" y="{ty:.1f}" font-size="{cap / 0.72:.1f}" font-weight="500" fill="{fg}">{esc(tx)}</text>')
        if it.get("en"):
            o.append(f'<text x="{x0:.1f}" y="{ty + cap * 1.05:.1f}" font-size="{cap * 0.62 / 0.72:.1f}" fill="{fg}" opacity=".78">{esc(it["en"])}</text>')
        wneed = max(len(tx) * cap * CHAR_W, len(it.get("en", "")) * cap * 0.62 * CHAR_W)
        if wneed > x1 - x0 + 0.5:
            issues.append(f"'{tx}' rộng ~{vn(wneed)} mm > {vn(x1 - x0)} mm khả dụng (rút gọn chữ hoặc biển rộng hơn)")
    if sign.get("footer"):
        o.append(f'<text x="{pad}" y="{H - pad * 0.6}" font-size="{cap * 0.5 / 0.72:.1f}" fill="{fg}" opacity=".7">{esc(sign["footer"])}</text>')
    return "".join(o), issues, cap


# =============================================================== check
def lint(spec):
    errs, warns = [], []
    types = {t["code"]: t for t in spec.get("types", [])}
    pal = spec.get("palette", {})
    for code, t in types.items():
        p = dict(pal)
        p.update(t.get("palette", {}))
        c = contrast(p.get("bg", "#1F3A33"), p.get("fg", "#FFFFFF"))
        lrv = abs(lum(p.get("bg", "#1F3A33")) - lum(p.get("fg", "#FFFFFF"))) * 100
        reg = t.get("regulated")  # biển theo quy chuẩn riêng (PCCC, an toàn): chỉ báo lỗi cứng
        if c < 4.5:
            errs.append(f"loại {code}: tương phản chữ/ nền {vn(c, 1)}:1 < 4,5:1")
        elif c < 7 and not reg:
            warns.append(f"loại {code}: tương phản {vn(c, 1)}:1 - biển nên >= 7:1 (chênh độ sáng ~{vn(lrv)} điểm)")
        cap = t.get("cap") or math.ceil(need_cap(t.get("view_dist", 10))[2] / 5) * 5
        _, mn, cf = need_cap(t.get("view_dist", 10))
        if cap < mn:
            errs.append(f"loại {code}: chữ hoa {vn(cap)} mm < tối thiểu ~{vn(mn)} mm cho {t.get('view_dist', 10)} m")
        elif cap < cf and not reg:
            warns.append(f"loại {code}: chữ hoa {vn(cap)} mm < mức thoải mái ~{vn(cf)} mm cho {t.get('view_dist', 10)} m")
        b = t.get("bottom")
        if t.get("mount") == "treo trần" and b is not None and b < 2100:
            errs.append(f"loại {code}: biển treo đáy ở {vn(b)} mm - người đi lại có thể va (nên >= 2.100-2.400 mm, kiểm chiều cao trần/ sprinkler)")
        if t.get("mount") == "tường" and t.get("center") and not t.get("over_door") and not 1200 <= t["center"] <= 1700:
            warns.append(f"loại {code}: tâm biển tường {vn(t['center'])} mm ngoài vùng tầm mắt 1.200-1.700 mm")
    ids = set()
    for s in spec.get("signs", []):
        sid = s.get("id", "?")
        if sid in ids:
            errs.append(f"trùng mã biển {sid}")
        ids.add(sid)
        if s.get("type") not in types:
            errs.append(f"{sid}: loại '{s.get('type')}' chưa khai báo")
            continue
        _, iss, _ = layout(spec, s)
        for i in iss:
            errs.append(f"{sid}: {i}")
        texts = [s.get("title", "")] + [i.get("text", "") for i in s.get("items", [])]
        for tx in texts:
            if tx and unicodedata.normalize("NFC", tx) != tx:
                errs.append(f"{sid}: '{tx}' không ở dạng Unicode NFC (dấu tách rời, có thể vỡ khi cắt CNC/ in)")
        if spec.get("bilingual"):
            for it in s.get("items", []):
                if it.get("text") and not it.get("en"):
                    warns.append(f"{sid}: '{it['text']}' thiếu tiếng Anh (dự án song ngữ)")
            if s.get("title") and not s.get("title_en"):
                warns.append(f"{sid}: tên '{s['title']}' thiếu tiếng Anh")
        for it in s.get("items", []):
            if it.get("arrow") and it["arrow"] not in ARROWS:
                errs.append(f"{sid}: mũi tên '{it['arrow']}' không hợp lệ ({', '.join(ARROWS)})")
        if len(s.get("items", [])) > types[s["type"]].get("max_items", 6):
            warns.append(f"{sid}: {len(s['items'])} điểm đến > {types[s['type']].get('max_items', 6)} - người đi chỉ đọc được 4-6 mục một lần")
        if not s.get("location"):
            warns.append(f"{sid}: thiếu vị trí lắp")
    # tên điểm đến nhất quán (cùng điểm đến phải cùng chữ)
    seen = {}
    for s in spec.get("signs", []):
        for it in s.get("items", []):
            seen.setdefault(it.get("picto") or "", set()).add(unicodedata.normalize("NFC", it.get("text", "")))
    for p, names in seen.items():
        if p and len(names) > 1:
            warns.append(f"biểu tượng '{p}' đi với nhiều tên: {', '.join(sorted(names))} - cùng điểm đến nên cùng một tên")
    return errs, warns


def cmd_check(a):
    spec = json.loads(pathlib.Path(a.spec).read_text(encoding="utf-8"))
    errs, warns = lint(spec)
    for e in errs:
        print("LỖI:", e)
    for w in warns:
        print("CẢNH BÁO:", w)
    print(f"{len(spec.get('signs', []))} biển, {len(spec.get('types', []))} loại: {len(errs)} lỗi, {len(warns)} cảnh báo")
    return 1 if errs else 0


# =============================================================== build
def dim_h(x0, x1, y, label, off=-60, sw=3, fs=40):
    a = f'stroke="#5B636E" stroke-width="{sw:.2f}"'
    return (f'<g><line x1="{x0}" y1="{y + off}" x2="{x1}" y2="{y + off}" {a}/><line x1="{x0}" y1="{y}" x2="{x0}" y2="{y + off * 1.3}" {a}/>'
            f'<line x1="{x1}" y1="{y}" x2="{x1}" y2="{y + off * 1.3}" {a}/>'
            f'<text x="{(x0 + x1) / 2}" y="{y + off - fs * 0.4 if off < 0 else y + off + fs * 1.1}" text-anchor="middle" font-size="{fs:.1f}" fill="#5B636E">{label}</text></g>')


def dim_v(x, y0, y1, label, off=60, sw=3, fs=40):
    a = f'stroke="#5B636E" stroke-width="{sw:.2f}"'
    return (f'<g><line x1="{x + off}" y1="{y0}" x2="{x + off}" y2="{y1}" {a}/><line x1="{x}" y1="{y0}" x2="{x + off * 1.3}" y2="{y0}" {a}/>'
            f'<line x1="{x}" y1="{y1}" x2="{x + off * 1.3}" y2="{y1}" {a}/>'
            f'<text x="{x + off + fs * 0.4}" y="{(y0 + y1) / 2}" dominant-baseline="middle" font-size="{fs:.1f}" fill="#5B636E">{label}</text></g>')


def face_svg(spec, s, maxw=520):
    t = type_of(spec, s["type"])
    inner, iss, cap = layout(spec, s)
    W, H = t["w"], t["h"]
    big = max(W, H)
    sc = min(maxw / (W * 1.35), 340 / (H * 1.25))  # px / mm, khung tối đa maxw x ~340 px
    fs, sw = 11 / sc, 1.2 / sc
    top, right = 30 / sc, 62 / sc
    return (f'<svg viewBox="-4 {-top:.1f} {W + right + 4:.1f} {H + top + 4:.1f}" width="{(W + right + 8) * sc:.0f}" height="{(H + top + 4) * sc:.0f}" class="face" font-family="Be Vietnam Pro">'
            f'{inner}{dim_h(0, W, 0, vn(W) + " mm", -12 / sc, sw, fs)}{dim_v(W, 0, H, vn(H), 8 / sc, sw, fs)}</svg>', iss, cap)


def elevation_svg(spec, t):
    """Mặt đứng: sàn, người 1.700 mm, biển ở độ cao lắp."""
    W, H = t["w"], t["h"]
    if t.get("bottom") is not None:
        y_bot = t["bottom"]
    elif t.get("center"):
        y_bot = t["center"] - H / 2
    else:
        y_bot = 1400 - H / 2
    top = y_bot + H
    ceil = t.get("ceiling") or max(top + 400, 3000)
    span = max(W + 1600, 2600)
    sc = 300 / ceil
    fy = lambda v: ceil - v  # đổi độ cao thành toạ độ svg
    pal = dict(spec.get("palette", {}))
    pal.update(t.get("palette", {}))
    o = [f'<svg viewBox="-200 -150 {span + 900} {ceil + 400}" width="{(span + 1100) * sc:.0f}" height="{(ceil + 550) * sc:.0f}" font-family="Be Vietnam Pro">',
         f'<line x1="-200" y1="{fy(0)}" x2="{span + 600}" y2="{fy(0)}" stroke="#1F2328" stroke-width="{3 / sc:.1f}"/>',
         f'<text x="-180" y="{fy(0) + 40 / sc * 0.1 + 120}" font-size="{11 / sc:.1f}" fill="#5B636E">Sàn hoàn thiện ±0</text>']
    if t.get("mount") == "treo trần":
        o.append(f'<line x1="-200" y1="{fy(ceil)}" x2="{span + 600}" y2="{fy(ceil)}" stroke="#8C8478" stroke-width="{2 / sc:.1f}" stroke-dasharray="40 30"/>')
        sx = 800
        o.append(f'<line x1="{sx + 100}" y1="{fy(ceil)}" x2="{sx + 100}" y2="{fy(top)}" stroke="#5B636E" stroke-width="{2 / sc:.1f}"/>'
                 f'<line x1="{sx + W - 100}" y1="{fy(ceil)}" x2="{sx + W - 100}" y2="{fy(top)}" stroke="#5B636E" stroke-width="{2 / sc:.1f}"/>')
    elif t.get("mount") == "chân đứng":
        sx = 800
        o.append(f'<rect x="{sx + W / 2 - 40}" y="{fy(y_bot)}" width="80" height="{y_bot}" fill="#8C8478"/><rect x="{sx + W / 2 - 300}" y="{fy(20)}" width="600" height="20" fill="#5B636E"/>')
    else:
        sx = 800
        o.append(f'<rect x="{sx - 200}" y="{fy(ceil)}" width="{W + 400}" height="{ceil}" fill="#EFEAE0"/>')
    o.append(f'<rect x="{sx}" y="{fy(top)}" width="{W}" height="{H}" fill="{pal.get("bg", "#1F3A33")}" rx="{t.get("radius", 0)}"/>')
    # người 1.700 mm
    px, hh = 120, 1700
    o.append(f'<g fill="#B8B0A2"><circle cx="{px}" cy="{fy(hh - 110)}" r="110"/><rect x="{px - 170}" y="{fy(hh - 240)}" width="340" height="700" rx="80"/>'
             f'<rect x="{px - 150}" y="{fy(hh - 900)}" width="130" height="{hh - 900}"/><rect x="{px + 20}" y="{fy(hh - 900)}" width="130" height="{hh - 900}"/></g>'
             f'<text x="{px}" y="{fy(hh) - 40}" text-anchor="middle" font-size="{10 / sc:.1f}" fill="#5B636E">1.700</text>')
    o.append(f'<line x1="-100" y1="{fy(1550)}" x2="{sx - 60}" y2="{fy(1550)}" stroke="#C2662D" stroke-dasharray="30 24" stroke-width="{2 / sc:.1f}"/>'
             f'<text x="-100" y="{fy(1550) - 30}" font-size="{10 / sc:.1f}" fill="#C2662D">tầm mắt ~1.550</text>')
    fs, sw = 10 / sc, 1.2 / sc
    o.append(dim_v(sx + W, fy(y_bot), fy(0), f"{vn(y_bot)}", 120, sw, fs))
    o.append(dim_v(sx + W, fy(top), fy(y_bot), f"{vn(H)}", 120, sw, fs))
    o.append(dim_h(sx, sx + W, fy(top), f"{vn(W)}", -120 if t.get("mount") != "treo trần" else 120 + H, sw, fs))
    o.append("</svg>")
    return "".join(o)


def plan_svg(spec):
    pl = spec.get("plan")
    if not pl:
        return ""
    W, H = pl["w"], pl["h"]
    cols = ["#C2662D", "#2E86AB", "#6A994E", "#9B5DE5", "#E3B04B", "#D1495B"]
    tcol = {t["code"]: cols[k % len(cols)] for k, t in enumerate(spec.get("types", []))}
    xs = [s["x"] for s in spec.get("signs", []) if "x" in s] + [e["x"] for e in pl.get("entrances", [])]
    ys = [s["y"] for s in spec.get("signs", []) if "y" in s] + [e["y"] + 1900 for e in pl.get("entrances", [])]
    bx0, by0 = min([0] + xs) - 900, min([0] + ys) - 900
    bx1, by1 = max([W] + xs) + 900, max([H] + ys) + 900
    sc = 1100 / (bx1 - bx0)
    leg_y = by1 + 18 / sc
    o = [f'<svg viewBox="{bx0} {by0} {bx1 - bx0} {leg_y + 24 / sc - by0}" width="{(bx1 - bx0) * sc:.0f}" height="{(leg_y + 24 / sc - by0) * sc:.0f}" font-family="Be Vietnam Pro">',
         f'<rect x="0" y="0" width="{W}" height="{H}" fill="#FBF8F2" stroke="#1F2328" stroke-width="{3 / sc:.1f}"/>']
    for r in pl.get("rooms", []):
        o.append(f'<rect x="{r["x"]}" y="{r["y"]}" width="{r["w"]}" height="{r["h"]}" fill="{r.get("fill", "#EFEAE0")}" stroke="#8C8478" stroke-width="{1.5 / sc:.1f}"/>'
                 f'<text x="{r["x"] + r["w"] / 2}" y="{r["y"] + r["h"] / 2}" text-anchor="middle" dominant-baseline="middle" font-size="{11 / sc:.1f}" fill="#5B636E">{esc(r["name"])}</text>')
    for e in pl.get("entrances", []):
        o.append(f'<path d="M{e["x"]} {e["y"] + 700}l-450 650h900z" fill="#1F2328"/><text x="{e["x"]}" y="{e["y"] + 1700}" text-anchor="middle" font-size="{11 / sc:.1f}" fill="#1F2328">{esc(e.get("name", "Lối vào"))}</text>')
    for s in spec.get("signs", []):
        if "x" not in s:
            continue
        c = tcol.get(s["type"], "#1F2328")
        r = 9 / sc
        rot = {"n": 0, "e": 90, "s": 180, "w": 270}.get(s.get("face", "s"), s.get("face", 180) if isinstance(s.get("face"), (int, float)) else 180)
        o.append(f'<g transform="translate({s["x"]} {s["y"]})"><path d="M0 {-r * 2.1}L{r * 0.9} {-r * 0.6}H{-r * 0.9}Z" fill="{c}" transform="rotate({rot})"/>'
                 f'<circle r="{r}" fill="{c}"/><text y="{r * 2.6}" text-anchor="middle" font-size="{9.5 / sc:.1f}" font-weight="700" fill="#1F2328">{esc(s["id"])}</text></g>')
    lx = bx0
    for code, c in tcol.items():
        t = type_of(spec, code)
        o.append(f'<circle cx="{lx + 8 / sc:.0f}" cy="{leg_y:.0f}" r="{7 / sc:.0f}" fill="{c}"/><text x="{lx + 20 / sc:.0f}" y="{leg_y:.0f}" dominant-baseline="middle" font-size="{11 / sc:.1f}" fill="#1F2328">{esc(code)} · {esc(t["name"])}</text>')
        lx += (len(t["name"]) + 8) * 6.6 / sc
    o.append("</svg>")
    return "".join(o)


CSS = """
@page{size:A3 landscape;margin:12mm}
*{box-sizing:border-box}body{margin:0;font-family:'Be Vietnam Pro',sans-serif;color:#1F2328;background:#fff;font-size:10pt}
section{padding:8mm 0;break-after:page}section:last-child{break-after:auto}
.sheet{max-width:396mm;margin:0 auto}
h1{font-family:'Playfair Display',serif;font-weight:500;font-size:28pt;margin:0}h2{font-size:12pt;letter-spacing:.12em;text-transform:uppercase;color:#8A4B22;border-bottom:2px solid #1F2328;padding-bottom:4px;margin:0 0 10px}
table{width:100%;border-collapse:collapse}th{text-align:left;font-size:8pt;text-transform:uppercase;letter-spacing:.06em;color:#5B636E;border-bottom:1.5px solid #1F2328;padding:4px 6px}
td{border-bottom:1px solid #E1DACD;padding:5px 6px;vertical-align:top}tr{break-inside:avoid}
.faces{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:14px 22px;align-items:end}
.faces figure,.elev figure{margin:0;break-inside:avoid}.faces figcaption,.elev figcaption{font-size:9pt;color:#5B636E;margin-top:4px}.faces b,.elev b{color:#1F2328}
.elev{display:flex;flex-wrap:wrap;gap:20px 34px;align-items:flex-end}
.issue{color:#B3261E;font-size:8.5pt}.sum{display:flex;gap:28px;margin:10px 0 18px}.sum div{font-size:9pt;color:#5B636E}.sum b{display:block;font-size:20pt;color:#1F2328}
.note{background:#F6F1E7;border-left:3px solid #8A4B22;padding:6px 10px;margin-top:10px;font-size:9pt}
"""


def cmd_build(a):
    spec = json.loads(pathlib.Path(a.spec).read_text(encoding="utf-8"))
    errs, warns = lint(spec)
    for e in errs:
        print("LỖI:", e)
    for w in warns:
        print("CẢNH BÁO:", w)
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    types = spec.get("types", [])
    signs = spec.get("signs", [])
    qty = {}
    for s in signs:
        qty[s["type"]] = qty.get(s["type"], 0) + s.get("qty", 1)
    rows_t = "".join(
        f"<tr><td><b>{esc(t['code'])}</b></td><td>{esc(t['name'])}</td><td>{vn(t['w'])} × {vn(t['h'])}</td><td>{esc(t.get('mount', ''))}"
        f"{' · đáy ' + vn(t['bottom']) if t.get('bottom') is not None else ''}{' · tâm ' + vn(t['center']) if t.get('center') else ''}</td>"
        f"<td>{t.get('view_dist', '')} m · chữ {vn(layout(spec, {'type': t['code'], 'items': []})[2])} mm</td><td>{esc(t.get('material', ''))}</td><td>{esc(t.get('illum', ''))}</td><td>{qty.get(t['code'], 0)}</td></tr>"
        for t in types)
    rows_s = ""
    for s in signs:
        msg = "; ".join(((i.get("arrow", "") and "→ " if i.get("arrow") in ("right", "up-right", "down-right") else "← " if i.get("arrow") in ("left", "up-left", "down-left") else "↑ " if i.get("arrow") in ("up", "ahead") else "↓ " if i.get("arrow") == "down" else "") + i.get("text", "")) for i in s.get("items", []))
        if s.get("title"):
            msg = f"<b>{esc(s['title'])}</b> {esc(s.get('number', ''))}" + (" · " + esc(msg) if msg else "")
        else:
            msg = esc(msg)
        rows_s += f"<tr><td><b>{esc(s['id'])}</b></td><td>{esc(s['type'])}</td><td>{esc(s.get('location', ''))}</td><td>{msg}</td><td>{s.get('qty', 1)}</td><td>{esc(s.get('notes', ''))}</td></tr>"
    faces = ""
    for s in signs:
        svg, iss, _ = face_svg(spec, s, 300)
        faces += f"<figure>{svg}<figcaption><b>{esc(s['id'])}</b> · {esc(type_of(spec, s['type'])['name'])}<br>{esc(s.get('location', ''))}" + "".join(f"<div class='issue'>⚠ {esc(i)}</div>" for i in iss) + "</figcaption></figure>"
    elev = "".join(f"<figure>{elevation_svg(spec, t)}<figcaption><b>{esc(t['code'])}</b> · {esc(t['name'])} · {esc(t.get('mount', ''))}</figcaption></figure>" for t in types)
    plan = plan_svg(spec)
    fonts = (ASSETS / "fonts" / "fonts.css").resolve().as_uri()
    doc = f"""<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><title>Hệ thống biển - {esc(spec.get('project', ''))}</title>
<link rel="stylesheet" href="{fonts}"><style>{CSS}</style></head><body><div class="sheet">
<section id="summary"><div style="color:#8A4B22;letter-spacing:.14em;font-size:9pt;text-transform:uppercase">Hệ thống biển báo · định hướng</div><h1>{esc(spec.get('project', ''))}</h1>
<div style="color:#4A5059;margin-top:4px">{esc(spec.get('description', ''))}</div>
<div class="sum"><div><b>{len(signs)}</b>vị trí biển</div><div><b>{sum(qty.values())}</b>biển (gồm số lượng)</div><div><b>{len(types)}</b>loại biển</div><div><b>{len(errs)}</b>lỗi · {len(warns)} cảnh báo</div></div>
<h2>Loại biển</h2><table><thead><tr><th>Mã</th><th>Loại</th><th>Kích thước (mm)</th><th>Lắp đặt (mm)</th><th>Khoảng nhìn · chữ hoa</th><th>Vật liệu</th><th>Chiếu sáng</th><th>SL</th></tr></thead><tbody>{rows_t}</tbody></table>
<div class="note">{esc(spec.get('notes', 'Kích thước, vật liệu, chiếu sáng là đề xuất thiết kế - xác nhận với đơn vị thi công; biển thoát hiểm/ PCCC và biển cho người khuyết tật theo quy chuẩn hiện hành.'))}</div></section>
<section id="schedule"><h2>Bảng biển (sign schedule)</h2><table><thead><tr><th>Mã</th><th>Loại</th><th>Vị trí</th><th>Nội dung</th><th>SL</th><th>Ghi chú</th></tr></thead><tbody>{rows_s}</tbody></table></section>
<section id="faces"><h2>Mặt biển (theo tỉ lệ)</h2><div class="faces">{faces}</div></section>
<section id="elevations"><h2>Mặt đứng lắp đặt</h2><div class="elev">{elev}</div></section>
{'<section id="plan"><h2>Sơ đồ vị trí biển</h2>' + plan + '</section>' if plan else ''}
</div></body></html>"""
    p = out / "index.html"
    p.write_text(doc, encoding="utf-8")
    print("HTML:", p)
    csv = ["﻿ma,loai,vi_tri,noi_dung,noi_dung_en,so_luong,rong_mm,cao_mm,lap_dat,vat_lieu,ghi_chu"]
    for s in signs:
        t = type_of(spec, s["type"]) or {}
        cells = [s["id"], s["type"], s.get("location", ""), " | ".join(filter(None, [s.get("title", "")] + [i.get("text", "") for i in s.get("items", [])])),
                 " | ".join(filter(None, [s.get("title_en", "")] + [i.get("en", "") for i in s.get("items", [])])), s.get("qty", 1), t.get("w", ""), t.get("h", ""),
                 t.get("mount", ""), t.get("material", ""), s.get("notes", "")]
        csv.append(",".join('"' + str(c).replace('"', '""') + '"' for c in cells))
    (out / "schedule.csv").write_text("\n".join(csv), encoding="utf-8")
    print("CSV:", out / "schedule.csv")
    if a.pdf or a.png:
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            raise SystemExit("Cần: py -m pip install playwright")
        with sync_playwright() as pw:
            try:
                b = _launch_browser(pw, args=["--allow-file-access-from-files"])
            except Exception:
                b = pw.chromium.launch(args=["--allow-file-access-from-files"])
            pg = b.new_page(viewport={"width": 1500, "height": 1000})
            pg.goto(p.resolve().as_uri())
            pg.wait_for_timeout(600)
            if a.pdf:
                pg.pdf(path=str(out / "signage.pdf"), prefer_css_page_size=True, print_background=True)
                print("PDF:", out / "signage.pdf")
            if a.png:
                for sec in ("summary", "schedule", "faces", "elevations", "plan"):
                    loc = pg.locator(f"#{sec}")
                    if loc.count():
                        loc.screenshot(path=str(out / f"{sec}.png"))
                print("PNG:", out)
            b.close()
    return 1 if errs else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("size")
    p.add_argument("dist", type=float)
    p.add_argument("--speed", type=float, default=0)
    p.add_argument("--words", type=int, default=4)
    p = sp.add_parser("check")
    p.add_argument("spec")
    p = sp.add_parser("build")
    p.add_argument("spec")
    p.add_argument("--out", default="out")
    p.add_argument("--pdf", action="store_true")
    p.add_argument("--png", action="store_true")
    a = ap.parse_args()
    sys.exit({"size": cmd_size, "check": cmd_check, "build": cmd_build}[a.cmd](a) or 0)


if __name__ == "__main__":
    main()
