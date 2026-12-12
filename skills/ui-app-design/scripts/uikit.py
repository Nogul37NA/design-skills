"""uikit.py - công cụ thiết kế UI/ ứng dụng: bảng màu + token, prototype từ spec JSON, kiểm HTML.

    py uikit.py palette --brand "#2F6B45" [--name Lá] [--out ./tokens]      # thang màu, vai trò sáng/tối, kiểm tương phản
    py uikit.py proto   spec.json --out ./proto [--png]                    # prototype bấm được + ảnh từng màn
    py uikit.py audit   trang.html|URL [--desktop] [--json]                # kiểm: vùng chạm, cỡ chữ, nhãn, alt, tương phản

palette  -> tokens.css (biến CSS sáng + tối), palette.json, contrast.txt. Thang 50-900 dựng trong OKLCH; mọi cặp chữ/nền
            được CHỈNH để đạt WCAG (chữ >= 4,5:1, viền điều khiển/ focus >= 3:1). Mã thoát 1 nếu còn cặp không đạt.
proto    -> index.html (xem một màn trong khung máy, bấm 'goto' để chuyển; ?all xem lưới mọi màn; ?only=id một màn);
            --png xuất ảnh 2x từng màn bằng Edge.
audit    -> mở trang bằng Edge (Playwright), kiểm vùng chạm (mobile >= 44, desktop >= 24 px), chữ nhỏ (< 12 px),
            input thiếu nhãn, ảnh thiếu alt, nút/ liên kết không tên, lang, viewport, tương phản chữ (nền đặc),
            thứ tự heading, cuộn ngang. Chỉ báo, không sửa. Mã thoát 1 nếu có lỗi.

Chỉ dùng thư viện chuẩn; proto --png và audit cần Microsoft Edge + `py -m pip install playwright`.
"""
import argparse
import html
import json
import math
import pathlib
import shutil
import sys
import unicodedata

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

HERE = pathlib.Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets"

# ------------------------------------------------------------------ màu (OKLCH)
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
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]


def to_hex(rgb):
    return "#%02X%02X%02X" % tuple(max(0, min(255, round(c * 255))) for c in rgb)


def _lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _gam(c):
    c = max(0.0, min(1.0, c))
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def rgb_oklch(rgb):
    r, g, b = (_lin(c) for c in rgb)
    l = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    L = 0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s
    a = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s
    bb = 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s
    return L, math.hypot(a, bb), math.degrees(math.atan2(bb, a)) % 360


def oklch_rgb(L, C, H, clip=True):
    a, b = C * math.cos(math.radians(H)), C * math.sin(math.radians(H))
    l = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s = (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
    r = 4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s
    g = -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s
    bl = -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s
    return r, g, bl


def make(L, C, H):
    """Màu OKLCH trong gam sRGB: giảm chroma tới khi vừa."""
    for _ in range(60):
        r, g, b = oklch_rgb(L, C, H)
        if all(-0.0005 <= x <= 1.0005 for x in (r, g, b)):
            return to_hex([_gam(r), _gam(g), _gam(b)])
        C *= 0.94
    return to_hex([_gam(L)] * 3)


def lum(h):
    r, g, b = (_lin(c) for c in hex_rgb(h))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def cr(a, b):
    la, lb = lum(a), lum(b)
    if la < lb:
        la, lb = lb, la
    return (la + 0.05) / (lb + 0.05)


def solve(H, C, bg, target, start_L, direction):
    """Chỉnh L của (H,C) từ start_L theo direction (-1 tối đi, +1 sáng lên) tới khi cr(màu, bg) >= target."""
    L = start_L
    for _ in range(200):
        col = make(L, C, H)
        if cr(col, bg) >= target:
            return col
        L += 0.005 * direction
        if not 0 <= L <= 1:
            break
    return "#000000" if direction < 0 else "#FFFFFF"


STEPS = [50, 100, 200, 300, 400, 500, 600, 700, 800, 900, 950]
LSTEP = [0.975, 0.945, 0.895, 0.83, 0.74, 0.65, 0.56, 0.47, 0.38, 0.29, 0.21]


def scale(H, C):
    return {s: make(L, C * (0.35 + 0.65 * math.sin(math.pi * min(1, max(0, (L - 0.1) / 0.95)))), H)
            for s, L in zip(STEPS, LSTEP)}


STATUS = {"success": 152, "warning": 75, "danger": 25, "info": 245}


def roles(brand, mode):
    L0, C0, H0 = rgb_oklch(hex_rgb(brand))
    C0 = max(C0, 0.04)
    nH, nC = H0, 0.012
    out = {}
    if mode == "light":
        out["bg"] = make(0.975, nC, nH)
        out["surface"] = "#FFFFFF"
        out["surface-2"] = make(0.955, nC, nH)
        out["text"] = make(0.22, nC, nH)
        out["muted"] = solve(nH, nC, out["surface-2"], 4.6, 0.50, -1)
        out["border"] = make(0.90, nC, nH)
        out["border-strong"] = solve(nH, nC, out["surface"], 3.0, 0.70, -1)
        out["on-primary"] = "#FFFFFF"
        out["primary"] = solve(H0, C0, out["on-primary"], 4.6, min(L0, 0.62), -1)
        out["primary-hover"] = make(max(rgb_oklch(hex_rgb(out["primary"]))[0] - 0.05, 0.1), C0, H0)
        out["primary-text"] = solve(H0, C0, out["surface"], 4.6, 0.55, -1)
        out["primary-soft"] = make(0.95, C0 * 0.35, H0)
        out["on-primary-soft"] = solve(H0, C0, out["primary-soft"], 4.6, 0.40, -1)
        out["focus"] = solve(H0, C0, out["surface"], 3.0, 0.62, -1)
        for k, h in STATUS.items():
            out[k] = solve(h, 0.17, out["surface"], 4.6, 0.55, -1)
            out[k + "-soft"] = make(0.95, 0.04, h)
            out["on-" + k + "-soft"] = solve(h, 0.15, out[k + "-soft"], 4.6, 0.42, -1)
    else:
        out["bg"] = make(0.16, nC, nH)
        out["surface"] = make(0.21, nC, nH)
        out["surface-2"] = make(0.26, nC, nH)
        out["text"] = make(0.95, nC * 0.5, nH)
        out["muted"] = solve(nH, nC, out["surface-2"], 4.6, 0.72, 1)
        out["border"] = make(0.30, nC, nH)
        out["border-strong"] = solve(nH, nC, out["surface"], 3.0, 0.50, 1)
        out["on-primary"] = make(0.16, nC, nH)
        out["primary"] = solve(H0, C0, out["on-primary"], 4.6, max(L0, 0.70), 1)
        out["primary-hover"] = make(min(rgb_oklch(hex_rgb(out["primary"]))[0] + 0.05, 0.95), C0, H0)
        out["primary-text"] = solve(H0, C0, out["surface"], 4.6, 0.72, 1)
        out["primary-soft"] = make(0.28, C0 * 0.4, H0)
        out["on-primary-soft"] = solve(H0, C0, out["primary-soft"], 4.6, 0.80, 1)
        out["focus"] = solve(H0, C0, out["surface"], 3.0, 0.72, 1)
        for k, h in STATUS.items():
            out[k] = solve(h, 0.15, out["surface"], 4.6, 0.72, 1)
            out[k + "-soft"] = make(0.28, 0.05, h)
            out["on-" + k + "-soft"] = solve(h, 0.12, out[k + "-soft"], 4.6, 0.82, 1)
    return out


PAIRS = [("text", "bg", 4.5), ("text", "surface", 4.5), ("muted", "surface-2", 4.5), ("muted", "surface", 4.5),
         ("on-primary", "primary", 4.5), ("primary-text", "surface", 4.5), ("on-primary-soft", "primary-soft", 4.5),
         ("border-strong", "surface", 3.0), ("focus", "surface", 3.0)] + \
        [(k, "surface", 4.5) for k in STATUS] + [("on-" + k + "-soft", k + "-soft", 4.5) for k in STATUS]


def cmd_palette(a):
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    brand = a.brand if a.brand.startswith("#") else "#" + a.brand
    L0, C0, H0 = rgb_oklch(hex_rgb(brand))
    pal = scale(H0, max(C0, 0.04))
    neutral = scale(H0, 0.012)
    light, dark = roles(brand, "light"), roles(brand, "dark")
    bad = []
    lines = [f"Thương hiệu {brand} (OKLCH L={L0:.2f} C={C0:.3f} H={H0:.0f})", ""]
    for mode, rl in (("SÁNG", light), ("TỐI", dark)):
        lines.append(f"[{mode}]")
        for fg, bg, mn in PAIRS:
            r = cr(rl[fg], rl[bg])
            ok = r >= mn
            if not ok:
                bad.append((mode, fg, bg, r))
            lines.append(f"  {fg:>20} {rl[fg]} / {bg:<14} {rl[bg]}  {r:5.2f}:1  {'ok' if ok else 'KHÔNG ĐẠT (cần ' + str(mn) + ')'}")
        lines.append("")
    (out / "contrast.txt").write_text("\n".join(lines), encoding="utf-8")
    css = ["/* Sinh bởi uikit.py palette. Sáng mặc định; tối theo hệ thống hoặc [data-theme=dark]. */", ":root{"]
    for s in STEPS:
        css.append(f"  --brand-{s}:{pal[s]};")
    for s in STEPS:
        css.append(f"  --neutral-{s}:{neutral[s]};")
    css += [f"  --{k}:{v};" for k, v in light.items()]
    css += ["  --font:'Be Vietnam Pro','Segoe UI',Roboto,system-ui,sans-serif;",
            "  --r-sm:8px;--r-md:12px;--r-lg:16px;--r-full:999px;",
            "  --s-1:4px;--s-2:8px;--s-3:12px;--s-4:16px;--s-5:24px;--s-6:32px;--s-7:48px;--s-8:64px;",
            "  --shadow-1:0 1px 2px rgba(0,0,0,.06),0 1px 3px rgba(0,0,0,.08);--shadow-2:0 4px 12px rgba(0,0,0,.12);",
            "  --dur-fast:120ms;--dur:200ms;--ease:cubic-bezier(.2,0,0,1);",
            "}",
            "@media (prefers-color-scheme:dark){:root:not([data-theme=light]){"]
    css += [f"  --{k}:{v};" for k, v in dark.items()]
    css += ["}}", "[data-theme=dark]{"] + [f"  --{k}:{v};" for k, v in dark.items()] + ["}"]
    (out / "tokens.css").write_text("\n".join(css), encoding="utf-8")
    (out / "palette.json").write_text(json.dumps({"brand": brand, "scale": pal, "neutral": neutral,
                                                  "light": light, "dark": dark}, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Đã ghi {out}/tokens.css, palette.json, contrast.txt")
    print("Thang thương hiệu:", " ".join(f"{s}:{pal[s]}" for s in (100, 300, 500, 700, 900)))
    print(f"Vai trò (sáng): primary {light['primary']} · primary-text {light['primary-text']} · bg {light['bg']}")
    print(f"Vai trò (tối):  primary {dark['primary']} · primary-text {dark['primary-text']} · bg {dark['bg']}")
    if bad:
        for m, fg, bg, r in bad:
            print(f"KHÔNG ĐẠT [{m}] {fg}/{bg} = {r:.2f}:1")
        sys.exit(1)
    print("Mọi cặp chữ/ nền đạt WCAG AA (chữ 4,5:1, viền điều khiển/ focus 3:1).")


# ------------------------------------------------------------------ prototype
ICONS = {
    "home": '<path d="M3 11l9-8 9 8v9a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/>',
    "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4 4-6 8-6s8 2 8 6"/>',
    "bell": '<path d="M6 17V11a6 6 0 0 1 12 0v6l2 2H4z"/><path d="M10 21h4"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "settings": '<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M5 5l2 2M17 17l2 2M19 5l-2 2M7 17l-2 2"/>',
    "chevron": '<path d="M9 5l7 7-7 7"/>',
    "back": '<path d="M15 5l-7 7 7 7"/>',
    "heart": '<path d="M12 21s-8-5-8-11a4.5 4.5 0 0 1 8-2.5A4.5 4.5 0 0 1 20 10c0 6-8 11-8 11z"/>',
    "cart": '<path d="M3 4h3l2 12h11l2-8H7"/><circle cx="9" cy="20" r="1.5"/><circle cx="18" cy="20" r="1.5"/>',
    "list": '<path d="M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01"/>',
    "wallet": '<path d="M3 7a2 2 0 0 1 2-2h13v4"/><path d="M3 7v11a2 2 0 0 0 2 2h15V9H5a2 2 0 0 1-2-2z"/><circle cx="16.5" cy="14.5" r="1"/>',
    "check": '<path d="M5 12l5 5 9-10"/>',
    "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7.5h.01"/>',
}


def icon(name, size=24):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS.get(name, ICONS["info"])}</svg>')


def e(s):
    return html.escape(unicodedata.normalize("NFC", str(s)), quote=True)


def go(c):
    return f' data-goto="{e(c["goto"])}" role="link" tabindex="0"' if c.get("goto") else ""


def comp(c):
    t = c.get("type")
    if t == "appbar":
        back = f'<button class="iconbtn" aria-label="Quay lại"{go({"goto": c["back"]}) if isinstance(c.get("back"), str) else ""}>{icon("back")}</button>' if c.get("back") else ""
        act = f'<button class="iconbtn" aria-label="{e(c.get("action_label", c["action"]))}">{icon(c["action"])}</button>' if c.get("action") else ""
        return f'<header class="appbar">{back}<h1>{e(c.get("title", ""))}</h1>{act}</header>'
    if t == "heading":
        tag = "h1" if c.get("_h1") else "h2"
        return f'<div class="heading"><{tag}>{e(c.get("text", ""))}</{tag}>' + (f'<p class="muted">{e(c["sub"])}</p>' if c.get("sub") else "") + "</div>"
    if t == "text":
        return f'<p class="{"muted " if c.get("muted") else ""}body">{e(c.get("text", ""))}</p>'
    if t == "input":
        err = c.get("error")
        return (f'<label class="field{" err" if err else ""}"><span class="lbl">{e(c.get("label", ""))}</span>'
                f'<input type="{e(c.get("kind", "text"))}" placeholder="{e(c.get("placeholder", ""))}" value="{e(c.get("value", ""))}"'
                f'{" aria-invalid=true" if err else ""}>'
                + (f'<span class="hint err-t">{e(err)}</span>' if err else (f'<span class="hint">{e(c["hint"])}</span>' if c.get("hint") else ""))
                + "</label>")
    if t == "button":
        k = c.get("kind", "primary")
        return f'<button class="btn {k}{" full" if c.get("full", True) else ""}"{go(c)}>{e(c.get("label", ""))}</button>'
    if t == "list":
        rows = ""
        for it in c.get("items", []):
            rows += (f'<div class="row"{go(it)}>' + (f'<span class="ic">{icon(it["icon"])}</span>' if it.get("icon") else "")
                     + f'<span class="tx"><b>{e(it.get("title", ""))}</b>' + (f'<small>{e(it["sub"])}</small>' if it.get("sub") else "") + "</span>"
                     + (f'<span class="meta">{e(it["meta"])}</span>' if it.get("meta") else "")
                     + (f'<span class="chev">{icon("chevron", 20)}</span>' if it.get("goto") else "") + "</div>")
        return f'<div class="list">{rows}</div>'
    if t == "card":
        return (f'<div class="card"{go(c)}>' + ('<div class="img" role="img" aria-label="Ảnh minh hoạ"></div>' if c.get("image") else "")
                + f'<div class="cb"><b>{e(c.get("title", ""))}</b>' + (f'<p class="muted">{e(c["text"])}</p>' if c.get("text") else "")
                + (f'<span class="price">{e(c["price"])}</span>' if c.get("price") else "") + "</div></div>")
    if t == "chips":
        return '<div class="chips">' + "".join(f'<span class="chip{" on" if i == c.get("active", 0) else ""}">{e(x)}</span>' for i, x in enumerate(c.get("items", []))) + "</div>"
    if t == "segmented":
        return '<div class="seg">' + "".join(f'<span class="{"on" if i == c.get("active", 0) else ""}">{e(x)}</span>' for i, x in enumerate(c.get("items", []))) + "</div>"
    if t == "stats":
        return '<div class="stats">' + "".join(f'<div class="stat"><b>{e(x.get("value", ""))}</b><small>{e(x.get("label", ""))}</small></div>' for x in c.get("items", [])) + "</div>"
    if t == "banner":
        k = c.get("kind", "info")
        return f'<div class="banner {k}" role="status">{icon("info", 20)}<span>{e(c.get("text", ""))}</span></div>'
    if t == "toggle":
        return f'<div class="toggle"><span>{e(c.get("label", ""))}</span><i class="sw{" on" if c.get("on") else ""}" role="switch" aria-checked="{"true" if c.get("on") else "false"}" tabindex="0"></i></div>'
    if t == "empty":
        return (f'<div class="empty"><div class="eic">{icon(c.get("icon", "search"), 40)}</div><b>{e(c.get("title", ""))}</b>'
                f'<p class="muted">{e(c.get("text", ""))}</p>'
                + (f'<button class="btn primary"{go(c)}>{e(c["button"])}</button>' if c.get("button") else "") + "</div>")
    if t == "spacer":
        return f'<div style="height:{int(c.get("size", 16))}px"></div>'
    if t == "tabbar":
        return ('<nav class="tabbar" aria-label="Điều hướng chính">' + "".join(
            f'<a class="tab{" on" if x.get("active") else ""}"{go(x)}>{icon(x.get("icon", "home"))}<span>{e(x.get("label", ""))}</span></a>' for x in c.get("items", [])) + "</nav>")
    return f'<!-- component không biết: {e(t)} -->'


SIZES = {"mobile": (390, 844), "tablet": (820, 1180), "desktop": (1280, 800)}


def cmd_proto(a):
    src = pathlib.Path(a.spec)
    spec = json.loads(src.read_text(encoding="utf-8"))
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    shutil.copytree(ASSETS / "fonts", out / "fonts", dirs_exist_ok=True)
    brand = spec.get("brand", "#2F6B45")
    mode = spec.get("mode", "light")
    rl = roles(brand, mode)
    vars_css = "\n".join(f"  --{k}:{v};" for k, v in rl.items())
    radius = int(spec.get("radius", 12))
    size = spec.get("size", "mobile")
    w, h = SIZES.get(size, SIZES["mobile"])
    screens = spec.get("screens", [])
    ids = [s["id"] for s in screens]
    secs = []
    for s in screens:
        comps = s.get("components", [])
        top = [c for c in comps if c.get("type") == "appbar"]
        bot = [c for c in comps if c.get("type") == "tabbar"]
        mid = [c for c in comps if c.get("type") not in ("appbar", "tabbar")]
        if not top:
            for c in mid:
                if c.get("type") == "heading":
                    c["_h1"] = True
                    break
        secs.append(
            f'<section class="screen" id="s-{e(s["id"])}" data-id="{e(s["id"])}" data-title="{e(s.get("title", s["id"]))}">'
            f'<div class="device"><div class="statusbar"><span>9:41</span><span>●●● 100%</span></div>'
            + "".join(comp(c) for c in top) + f'<main class="content">' + "".join(comp(c) for c in mid) + "</main>"
            + "".join(comp(c) for c in bot) + "</div></section>")
        for g in [x.get("goto") for c in comps for x in ([c] + [i for i in c.get("items", []) if isinstance(i, dict)])]:
            if g and g not in ids:
                print(f"CẢNH BÁO: màn '{s['id']}' goto tới '{g}' không tồn tại")
    tpl = (ASSETS / "proto-template.html").read_text(encoding="utf-8")
    page = (tpl.replace("{{TITLE}}", e(spec.get("name", "Prototype"))).replace("{{VARS}}", vars_css)
            .replace("{{RADIUS}}", str(radius)).replace("{{W}}", str(w)).replace("{{H}}", str(h))
            .replace("{{SCREENS}}", "\n".join(secs)).replace("{{FIRST}}", ids[0] if ids else ""))
    (out / "index.html").write_text(page, encoding="utf-8")
    print(f"Đã dựng {len(screens)} màn ({size} {w}x{h}, {mode}) -> {out / 'index.html'}")
    print("Xem: mở index.html (bấm phần tử có goto) · ?all lưới mọi màn · ?only=<id> một màn")
    if a.png:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b = _launch_browser(p, args=["--allow-file-access-from-files"])
            pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=2)
            for sid in ids:
                pg.goto(src_uri(out / "index.html") + f"?only={sid}")
                pg.evaluate("document.fonts.ready")
                pg.wait_for_timeout(250)
                pg.screenshot(path=str(out / f"screen-{sid}.png"))
            pg2 = b.new_page(viewport={"width": 1600, "height": 900})
            pg2.goto(src_uri(out / "index.html") + "?all")
            pg2.wait_for_timeout(400)
            pg2.screenshot(path=str(out / "overview.png"), full_page=True)
            b.close()
        print(f"PNG: {out}/screen-<id>.png (x2) và overview.png")


def src_uri(p):
    return pathlib.Path(p).resolve().as_uri()


# ------------------------------------------------------------------ audit
AUDIT_JS = r"""
(opts) => {
  const res = {errors: [], warns: [], info: []};
  const E = (m) => res.errors.push(m), W = (m) => res.warns.push(m);
  const vis = el => { const r = el.getBoundingClientRect(), cs = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && cs.visibility !== 'hidden' && cs.display !== 'none' && cs.opacity !== '0'; };
  const label = el => (el.getAttribute('aria-label') || el.innerText || el.value || el.getAttribute('title') || el.alt || '').trim();
  const desc = el => el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + (el.className && typeof el.className === 'string' ? '.' + el.className.trim().split(/\s+/)[0] : '') + ' "' + label(el).slice(0, 24) + '"';
  if (!document.documentElement.lang) W('thiếu thuộc tính lang trên <html> (đặt lang="vi")');
  if (!document.querySelector('meta[name=viewport]')) W('thiếu <meta name="viewport"> (mobile bị thu nhỏ)');
  if (!document.title) W('thiếu <title>');
  if (document.documentElement.scrollWidth > innerWidth + 2) E('cuộn ngang: nội dung rộng ' + document.documentElement.scrollWidth + ' > ' + innerWidth);
  // vùng chạm
  const minT = opts.desktop ? 24 : 44;
  const targets = [...document.querySelectorAll('a[href],button,input:not([type=hidden]),select,textarea,[role=button],[role=link],[role=switch],[role=tab],[tabindex]:not([tabindex="-1"])')].filter(vis);
  let small = 0;
  targets.forEach(el => { const r = el.getBoundingClientRect();
    const t = el.type === 'checkbox' || el.type === 'radio';
    if (!t && (r.width < minT || r.height < minT) && small++ < 12) E('vùng chạm nhỏ ' + Math.round(r.width) + 'x' + Math.round(r.height) + ' (< ' + minT + '): ' + desc(el)); });
  if (small > 12) E('... và ' + (small - 12) + ' vùng chạm nhỏ khác');
  // tên truy cập
  targets.forEach(el => { if (['INPUT', 'SELECT', 'TEXTAREA'].includes(el.tagName)) {
      const id = el.id, has = (id && document.querySelector('label[for="' + id + '"]')) || el.closest('label') || el.getAttribute('aria-label') || el.getAttribute('aria-labelledby');
      if (!has) E('ô nhập thiếu nhãn (label/ aria-label): ' + desc(el)); }
    else if (!label(el) && !el.querySelector('img[alt]:not([alt=""])')) E('nút/ liên kết không có tên truy cập: ' + desc(el)); });
  document.querySelectorAll('img').forEach(im => { if (vis(im) && !im.hasAttribute('alt')) E('ảnh thiếu alt: ' + (im.getAttribute('src') || '').slice(0, 40)); });
  // heading
  let prev = 0; const hs = [...document.querySelectorAll('h1,h2,h3,h4,h5,h6')].filter(vis);
  if (hs.filter(h => h.tagName === 'H1').length !== 1) W('nên có đúng 1 <h1> (hiện ' + hs.filter(h => h.tagName === 'H1').length + ')');
  hs.forEach(h => { const n = +h.tagName[1]; if (prev && n > prev + 1) W('heading nhảy cấp h' + prev + ' -> h' + n + ': ' + label(h).slice(0, 24)); prev = n; });
  // chữ nhỏ + tương phản
  const parse = c => { const m = c.match(/rgba?\(([^)]+)\)/); if (!m) return null; const p = m[1].split(/[ ,\/]+/).filter(Boolean).map(Number); return {r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1}; };
  const L = c => { const f = v => { v /= 255; return v <= .03928 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); }; return .2126 * f(c.r) + .7152 * f(c.g) + .0722 * f(c.b); };
  const bgOf = el => { let layers = []; for (let n = el; n; n = n.parentElement) { const cs = getComputedStyle(n);
      if (cs.backgroundImage !== 'none') return null; const c = parse(cs.backgroundColor); if (c && c.a > 0) { layers.push(c); if (c.a >= 1) break; } }
    let base = {r: 255, g: 255, b: 255}; for (let i = layers.length - 1; i >= 0; i--) { const c = layers[i]; base = {r: c.r * c.a + base.r * (1 - c.a), g: c.g * c.a + base.g * (1 - c.a), b: c.b * c.a + base.b * (1 - c.a)}; } return base; };
  const seen = new Set(); let tiny = 0, lowc = 0, unknown = 0;
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (walker.nextNode()) { const tn = walker.currentNode; if (!tn.textContent.trim()) continue; const el = tn.parentElement; if (!el || !vis(el) || seen.has(el)) continue; seen.add(el);
    const cs = getComputedStyle(el), fs = parseFloat(cs.fontSize);
    if (fs < 12 && tiny++ < 6) E('chữ nhỏ ' + fs + 'px (< 12): ' + desc(el));
    else if (fs < (opts.desktop ? 14 : 16) && el.tagName !== 'LABEL' && tiny < 6 && !/^(SMALL|SPAN|FIGCAPTION|TIME)$/.test(el.tagName) && fs < 14) W('chữ ' + fs + 'px khá nhỏ cho nội dung: ' + desc(el));
    const fg = parse(cs.color), bg = bgOf(el); if (!fg) continue; if (!bg) { unknown++; continue; }
    const a = fg.a, f2 = {r: fg.r * a + bg.r * (1 - a), g: fg.g * a + bg.g * (1 - a), b: fg.b * a + bg.b * (1 - a)};
    let l1 = L(f2), l2 = L(bg); if (l1 < l2) [l1, l2] = [l2, l1]; const ratio = (l1 + .05) / (l2 + .05);
    const large = fs >= 24 || (fs >= 18.66 && parseInt(cs.fontWeight) >= 700); const need = large ? 3 : 4.5;
    if (ratio < need && lowc++ < 10) E('tương phản ' + ratio.toFixed(2) + ':1 (cần ' + need + '): ' + desc(el)); }
  if (lowc > 10) E('... và ' + (lowc - 10) + ' chỗ tương phản thấp khác');
  if (unknown) res.info.push(unknown + ' khối chữ trên nền ảnh/ gradient: kiểm tương phản bằng mắt');
  const focusCss = [...document.styleSheets].some(s => { try { return [...s.cssRules].some(r => /:focus(-visible)?/.test(r.selectorText || '')); } catch (e) { return true; } });
  if (!focusCss) W('không thấy kiểu :focus/:focus-visible nào - người dùng bàn phím mất vị trí');
  res.info.push(targets.length + ' phần tử tương tác · ' + seen.size + ' khối chữ');
  return res;
}
"""


def cmd_audit(a):
    from playwright.sync_api import sync_playwright
    t = a.target
    if t.startswith(("http://", "https://", "file:")):
        url = t
    else:
        path, _, qs = t.partition("?")
        url = pathlib.Path(path).resolve().as_uri() + ("?" + qs if qs else "")
    vp = {"width": 1280, "height": 800} if a.desktop else {"width": 390, "height": 844}
    with sync_playwright() as p:
        b = _launch_browser(p, args=["--allow-file-access-from-files"])
        pg = b.new_page(viewport=vp, has_touch=not a.desktop)
        pg.goto(url)
        pg.wait_for_timeout(500)
        res = pg.evaluate(AUDIT_JS, {"desktop": a.desktop})
        b.close()
    if a.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        for m in res["info"]:
            print("THÔNG TIN", m)
        for m in res["errors"]:
            print("LỖI     ", m)
        for m in res["warns"]:
            print("CẢNH BÁO", m)
        if not res["errors"] and not res["warns"]:
            print("Không phát hiện vấn đề (kiểm tự động chỉ bắt được một phần; vẫn cần thử bằng bàn phím và trình đọc màn hình).")
    sys.exit(1 if res["errors"] else 0)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("palette")
    p.add_argument("--brand", required=True)
    p.add_argument("--name", default="")
    p.add_argument("--out", default="tokens")
    p.set_defaults(fn=cmd_palette)
    q = sp.add_parser("proto")
    q.add_argument("spec")
    q.add_argument("--out", default="proto")
    q.add_argument("--png", action="store_true")
    q.set_defaults(fn=cmd_proto)
    r = sp.add_parser("audit")
    r.add_argument("target")
    r.add_argument("--desktop", action="store_true")
    r.add_argument("--json", action="store_true")
    r.set_defaults(fn=cmd_audit)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
