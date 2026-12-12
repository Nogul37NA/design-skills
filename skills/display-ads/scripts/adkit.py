"""adkit.py - dựng bộ banner quảng cáo hiển thị từ một spec: HTML5 (nhiều khung hình, clickTag, ảnh dự phòng, zip)
và ảnh tĩnh cho mạng xã hội; kiểm thông số (dung lượng, thời lượng, vòng lặp, clickTag, viền, tràn chữ, tương phản).
Chỉ thư viện chuẩn; ảnh dự phòng/ PNG/ đo tràn chữ cần Microsoft Edge + `py -m pip install playwright`.

  py adkit.py build campaign.json --out out [--png]
        # out/html5/<cỡ>/index.html + <cỡ>.zip, out/static/<cỡ>.jpg, out/backup/<cỡ>.jpg,
        # out/overview.png (mọi cỡ, khung cuối), out/frames-<cỡ>.png (từng khung của cỡ đầu tiên)
  py adkit.py check out                 # kiểm lại thư mục đã dựng (zip, tệp, clickTag, thời lượng, dung lượng ảnh)

Mã thoát: 1 nếu có LỖI. Thông số nền tảng thay đổi - đối chiếu trang thông số hiện hành của nền tảng trước khi nộp.
"""
import argparse
import html
import json
import pathlib
import re
import shutil
import sys
import unicodedata
import zipfile

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

HERE = pathlib.Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets"
esc = html.escape

LIMITS = {  # giới hạn thường gặp (kiểm lại với nền tảng)
    "google-ads": {"zip_kb": 150, "files": 40, "anim_s": 30, "image_kb": 150},
    "generic": {"zip_kb": 150, "files": 100, "anim_s": 30, "image_kb": 150},
}
ALLOWED_EXT = {".html", ".css", ".js", ".png", ".jpg", ".jpeg", ".gif", ".svg", ".woff", ".woff2", ".json"}
FONT_FILES = {"Be Vietnam Pro": ("BeVietnamPro", 500), "Playfair Display": ("PlayfairDisplay", 500)}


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


def hex_rgb(h):
    h = h.lstrip("#")
    return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]


def lum(h):
    c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in hex_rgb(h)]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def ratio(a, b):
    la, lb = lum(a), lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def kind_of(w, h):
    r = w / h
    if h <= 100:
        return "strip"
    if r >= 1.7:
        return "wide"
    if r <= 0.62:
        return "tall"
    return "box"


# =============================================================== bố cục
def layout(w, h, story=False):
    """Trả về cỡ chữ và vùng (left, top, width, height) theo loại khung."""
    k = kind_of(w, h)
    u = min(w, h)
    L = {"kind": k}
    if k == "strip":
        pad = round(h * 0.14)
        logo_w = round(min(w * 0.16, h * 2.4))
        cta_w = round(min(w * 0.2, max(80, h * 1.9)))
        prod = h - 2 * pad if h >= 80 and w >= 600 else 0
        L.update(pad=pad, logo=(pad, (h - h * 0.42) / 2, logo_w, h * 0.42),
                 cta=(w - pad - cta_w, (h - min(h * 0.62, 44)) / 2, cta_w, min(h * 0.62, 44)),
                 prod=(w - pad * 2 - cta_w - prod, pad, prod, prod) if prod else None)
        tx = pad * 2 + logo_w
        tw = (L["prod"][0] if prod else L["cta"][0]) - tx - pad
        L["msg"] = (tx, pad * 0.6, tw, h - pad * 1.2)
        L["fs"] = {"head": round(min(h * 0.3, 30)), "sub": round(min(h * 0.19, 17)), "cta": round(min(h * 0.24, 16)), "legal": 9}
        L["legal"] = None
    elif k == "wide":
        pad = round(h * 0.1)
        prod = min(h - 2 * pad, w * 0.36)
        L.update(pad=pad, logo=(pad, pad, w * 0.14, h * 0.13), prod=(w - pad - prod, (h - prod) / 2, prod, prod))
        tw = w - prod - 3 * pad
        legal_h, cta_h = h * 0.09, h * 0.16
        legal_top = h - pad - legal_h
        cta_top = legal_top - h * 0.03 - cta_h
        msg_top = pad + h * 0.17
        L["msg"] = (pad, msg_top, tw, cta_top - h * 0.04 - msg_top)
        L["cta"] = (pad, cta_top, min(h * 0.95, tw * 0.6), cta_h)
        L["legal"] = (pad, legal_top, tw, legal_h)
        L["fs"] = {"head": round(h * 0.15), "sub": round(h * 0.075), "cta": round(h * 0.068), "legal": max(9, round(h * 0.042))}
    elif k == "tall":
        pad = round(w * 0.08)
        top = round(h * 0.14) if story else pad
        bottom = round(h * 0.2) if story else pad
        avail = h - top - bottom
        L.update(pad=pad, logo=(pad, top, w * 0.5, w * 0.12))
        msg_top = top + w * 0.18
        msg_h = avail * 0.26
        cta_top = h - bottom - avail * 0.19
        prod_top = msg_top + msg_h + avail * 0.02
        prod = min(w - 2 * pad, cta_top - prod_top - avail * 0.03)
        L["msg"] = (pad, msg_top, w - 2 * pad, msg_h)
        L["prod"] = ((w - prod) / 2, prod_top, prod, prod)
        L["cta"] = (pad, cta_top, w - 2 * pad, min(avail * 0.09, w * 0.2))
        L["legal"] = (pad, h - bottom - avail * 0.075, w - 2 * pad, avail * 0.075)
        L["fs"] = {"head": round(w * 0.13), "sub": round(w * 0.072), "cta": round(w * 0.075), "legal": max(9, round(w * 0.045))}
    else:
        pad = round(u * 0.06)
        L.update(pad=pad, logo=(pad, pad, w * 0.3, h * 0.1))
        prod = min(w * 0.38, h * 0.5)
        L["prod"] = (w - pad - prod, h * 0.3, prod, prod)
        L["msg"] = (pad, h * 0.2, w - prod - 2.2 * pad, h * 0.5)
        L["cta"] = (pad, h * 0.74, min(w * 0.5, w - prod - 2 * pad), h * 0.12)
        L["legal"] = (pad, h * 0.89, w - 2 * pad, h * 0.08)
        L["fs"] = {"head": round(u * 0.105), "sub": round(u * 0.056), "cta": round(u * 0.055), "legal": max(9, round(u * 0.034))}
    return L


def fit_fs(frames, bw, bh, fs, show_sub, max_lines=2, min_head=11):
    """Co cỡ tiêu đề/ phụ đề tới khi mọi khung vừa hộp (ước theo bề rộng ký tự; trình duyệt đo lại khi --png)."""
    import math
    head, sub = fs["head"], fs["sub"]
    for step in range(0, 12):
        k = 1 - step * 0.05
        h, s = max(min_head, round(head * k)), max(9, round(sub * k))
        ok = True
        for f in frames:
            lines = math.ceil(len(f.get("text", "")) * h * 0.6 / bw)
            if lines > max_lines:
                ok = False
                break
            need = lines * h * 1.12
            if show_sub and f.get("sub"):
                need += math.ceil(len(f["sub"]) * s * 0.56 / bw) * s * 1.3 + max(2, s * 0.35)
            if need > bh:
                ok = False
                break
        if ok:
            break
    out = dict(fs)
    out["head"], out["sub"] = h, s
    return out


def box(r):
    return f"left:{r[0]:.0f}px;top:{r[1]:.0f}px;width:{r[2]:.0f}px;height:{r[3]:.0f}px"


def font_css(spec, rel, files):
    out = []
    fams = [spec["brand"].get("font", "Be Vietnam Pro")]
    hf = spec["brand"].get("heading_font")
    if hf and hf not in fams:
        fams.append(hf)
    if spec.get("font_mode", "embed") != "embed":
        return ""
    ranges = {"latin": "U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2212",
              "vietnamese": "U+0102-0103,U+0110-0111,U+0128-0129,U+0168-0169,U+01A0-01A1,U+01AF-01B0,U+0300-0301,U+0303-0304,U+0308-0309,U+0323,U+0329,U+1EA0-1EF9,U+20AB"}
    for fam in fams:
        if fam not in FONT_FILES:
            continue
        stem, wt = FONT_FILES[fam]
        for sub, rng in ranges.items():
            fn = f"{stem}-{wt}-{sub}.woff2"
            files.append((ASSETS / "fonts" / fn, fn))
            out.append(f"@font-face{{font-family:'{fam}';font-weight:400 700;src:url({rel}{fn}) format('woff2');unicode-range:{rng}}}")
    return "".join(out)


def render(spec, w, h, mode, base, static=False, files=None):
    """mode: 'ad' (HTML5 nộp), 'preview'."""
    b = dict({"bg": "#FFFFFF", "text": "#1F1F1F", "primary": "#1F4F8A", "on_primary": "#FFFFFF", "accent": "#B3261E",
              "font": "Be Vietnam Pro"}, **spec.get("brand", {}))
    story = static and h / w > 1.6
    L = layout(w, h, story)
    files = files if files is not None else []
    frames = spec["frames"]
    if static:
        frames = [spec.get("static_frame") or frames[-1]]
    durs = [f.get("dur", 3) for f in frames]
    total = sum(durs)
    loops = 1 if static else min(spec.get("loops", 1), 3)
    fam = b["font"]
    hfam = b.get("heading_font", fam)
    stack = f"'{fam}', Arial, Helvetica, sans-serif"
    hstack = f"'{hfam}', Georgia, serif" if hfam != fam else stack
    max_lines = {"strip": 1 if h < 90 else 2, "tall": 3}.get(L["kind"], 2)
    fs = fit_fs(frames, L["msg"][2], L["msg"][3], L["fs"], L["kind"] != "strip" or h >= 90, max_lines)
    fs["cta"] = max(9, min(fs["cta"], int((L["cta"][2] - 12) / (max(1, len(spec["cta"])) * 0.6))))
    top_align = "flex-start" if L["kind"] == "tall" else "center"
    css = [font_css(spec, "", files),
           f"*{{margin:0;padding:0;box-sizing:border-box}}html,body{{width:{w}px;height:{h}px;overflow:hidden}}",
           f"#ad{{position:relative;width:{w}px;height:{h}px;overflow:hidden;background:{b['bg']};color:{b['text']};"
           f"font-family:{stack};cursor:pointer;display:block;text-decoration:none}}",
           ".abs{position:absolute}",
           f".msg .f{{position:absolute;inset:0;display:flex;flex-direction:column;justify-content:{top_align};opacity:0}}",
           f".head{{font-family:{hstack};font-weight:500;line-height:1.12;font-size:{fs['head']}px}}",
           f".sub{{font-weight:500;line-height:1.3;font-size:{fs['sub']}px;margin-top:{max(2, fs['sub'] * 0.35):.0f}px;opacity:.9}}",
           f".cta{{display:flex;align-items:center;justify-content:center;background:{b['primary']};color:{b['on_primary']};"
           f"font-weight:600;font-size:{fs['cta']}px;border-radius:{max(3, round(min(w, h) * 0.015))}px;text-align:center;line-height:1.1;padding:0 6px;white-space:nowrap}}",
           f".legal{{font-size:{fs['legal']}px;line-height:1.25;opacity:.75;display:flex;align-items:center}}",
           ".prod img,.logo img{width:100%;height:100%;object-fit:contain;object-position:left center;display:block}",
           ".prod img{object-position:center}"]
    if lum(b["bg"]) > 0.85 and spec.get("border", True):
        css.append("#ad::after{content:'';position:absolute;inset:0;border:1px solid #9C9C9C;pointer-events:none}")
    # khung hình: mỗi khung hiện trong khoảng [t0, t1] của một vòng; khung cuối giữ tới hết vòng cuối
    if not static:
        T = total
        fade = 0.4
        for i, d in enumerate(durs):
            t0 = sum(durs[:i])
            t1 = t0 + d
            p = lambda t: f"{max(0, min(100, t / T * 100)):.2f}%"
            if i == len(durs) - 1:
                kf = f"0%,{p(t0)}{{opacity:0;transform:translateY(6px)}}{p(min(t0 + fade, T))},100%{{opacity:1;transform:none}}"
            elif i == 0:
                kf = (f"0%{{opacity:0;transform:translateY(6px)}}{p(fade)},{p(t1 - fade)}{{opacity:1;transform:none}}"
                      f"{p(t1)},100%{{opacity:0}}")
            else:
                kf = (f"0%,{p(t0)}{{opacity:0;transform:translateY(6px)}}{p(t0 + fade)},{p(t1 - fade)}{{opacity:1;transform:none}}"
                      f"{p(t1)},100%{{opacity:0}}")
            css.append(f"@keyframes f{i}{{{kf}}}.f{i}{{animation:f{i} {T}s linear {loops} both}}")
        css.append(f"@keyframes pin{{0%{{opacity:0;transform:translateX(12%) scale(.96)}}100%{{opacity:1;transform:none}}}}"
                   f".prod{{animation:pin .8s ease-out .2s both}}")
        css.append("@media (prefers-reduced-motion:reduce){.msg .f,.prod{animation:none!important}.msg .f{opacity:0}"
                   f".msg .f{len(durs) - 1}{{opacity:1}}}}")
    else:
        css.append(".msg .f{opacity:1}")
    fr_html = []
    for i, f in enumerate(frames):
        show_sub = bool(f.get("sub")) and (L["kind"] != "strip" or h >= 90)
        sub = f"<p class='sub'>{esc(f['sub'])}</p>" if show_sub else ""
        fr_html.append(f"<div class='f f{i}'><p class='head'>{esc(f['text'])}</p>{sub}</div>")
    imgs = []
    if spec.get("logo"):
        files.append((base / spec["logo"], spec["logo"]))
        imgs.append(f"<div class='abs logo' style='{box(L['logo'])}'><img src='{spec['logo']}' alt='{esc(spec.get('brand_name', ''), True)}'></div>")
    if spec.get("product") and L.get("prod"):
        files.append((base / spec["product"], spec["product"]))
        imgs.append(f"<div class='abs prod' style='{box(L['prod'])}'><img src='{spec['product']}' alt=''></div>")
    legal = ""
    if spec.get("legal") and L.get("legal"):
        legal = f"<div class='abs legal' style='{box(L['legal'])}'>{esc(spec['legal'])}</div>"
    cta = f"<div class='abs cta' style='{box(L['cta'])}'>{esc(spec['cta'])}</div>"
    msg = f"<div class='abs msg' style='{box(L['msg'])}'>{''.join(fr_html)}</div>"
    url = spec["click_url"]
    if spec.get("platform", "google-ads") == "google-ads":
        click = f"<script>var clickTag = \"{url}\";</script>"
        opener = "<a id='ad' href='javascript:window.open(window.clickTag)'"
    else:
        click = ("<script>var clickTag = (new URLSearchParams(location.search).get('clickTag') || new URLSearchParams(location.search).get('clickTAG') || "
                 f"\"{url}\");</script>")
        opener = "<a id='ad' href='javascript:window.open(window.clickTag)'"
    label = spec.get("aria_label") or f"{spec.get('brand_name', '')}: {frames[-1]['text']}. {spec['cta']}"
    doc = (f"<!DOCTYPE html><html lang='{spec.get('lang', 'vi')}'><head><meta charset='utf-8'>"
           f"<meta name='ad.size' content='width={w},height={h}'><title>{esc(spec.get('name', 'ad'))} {w}x{h}</title>"
           f"{click if not static else ''}<style>{''.join(css)}</style></head><body>"
           f"{opener if not static else '<div id=' + chr(39) + 'ad' + chr(39)} aria-label='{esc(label, True)}'>"
           f"{''.join(imgs)}{msg}{cta}{legal}{'</a>' if not static else '</div>'}</body></html>")
    meta = {"w": w, "h": h, "kind": L["kind"], "anim_s": total * loops if not static else 0, "loops": loops,
            "frames": durs, "fs": fs}
    return doc, files, meta


# =============================================================== dựng
FIT_JS = """() => { const out = [];
  document.querySelectorAll('.msg .f, .cta, .legal').forEach((el, i) => {
    const box = el.classList.contains('f') ? el.parentElement : el;
    const kids = el.classList.contains('f') ? [...el.children] : [el];
    const h = kids.reduce((s, k) => s + k.getBoundingClientRect().height, 0) + (kids.length > 1 ? parseFloat(getComputedStyle(kids[1]).marginTop) : 0);
    const over = el.scrollWidth > el.clientWidth + 1 || h > box.clientHeight + 1;
    out.push({what: el.classList.contains('f') ? 'khung ' + (el.className.match(/f(\\d+)/)[1] * 1 + 1) : el.className.split(' ').pop(),
              over, need: Math.round(h), have: Math.round(box.clientHeight)}); });
  return out; }"""


def cmd_build(a):
    path = pathlib.Path(a.spec)
    spec = json.loads(path.read_text(encoding="utf-8"))
    base = path.parent
    out = pathlib.Path(a.out)
    if out.exists():
        for sub in ("html5", "static", "backup"):
            shutil.rmtree(out / sub, ignore_errors=True)
    issues = {"err": [], "warn": [], "info": []}
    lint_spec(spec, issues)
    built = []
    for sz in spec.get("html5_sizes", []):
        w, h = (int(x) for x in sz.lower().split("x"))
        d = out / "html5" / f"{w}x{h}"
        d.mkdir(parents=True, exist_ok=True)
        doc, files, meta = render(spec, w, h, "ad", base)
        (d / "index.html").write_text(doc, encoding="utf-8")
        for n, s in dict((n, s) for s, n in files).items():
            shutil.copy(s, d / n)
        zp = out / "html5" / f"{spec.get('name', 'ad')}_{w}x{h}.zip"
        with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
            for f in sorted(d.iterdir()):
                z.write(f, f.name)
        meta["zip"] = zp
        meta["dir"] = d
        built.append(meta)
        print(f"HTML5 {w}x{h} ({meta['kind']}): {vn(zp.stat().st_size / 1024)} KB zip, hoạt ảnh {vn(meta['anim_s'], 0)} s -> {zp}")
    statics = []
    for sz in spec.get("static_sizes", []):
        w, h = (int(x) for x in sz.lower().split("x"))
        d = out / "static" / "_src" / f"{w}x{h}"
        d.mkdir(parents=True, exist_ok=True)
        doc, files, meta = render(spec, w, h, "ad", base, static=True)
        (d / "index.html").write_text(doc, encoding="utf-8")
        for n, s in dict((n, s) for s, n in files).items():
            shutil.copy(s, d / n)
        meta["dir"] = d
        statics.append(meta)
    for m in built:
        check_ad_dir(m["dir"], m["zip"], spec.get("platform", "google-ads"), issues, m)
    if a.png:
        shoot(spec, out, built, statics, issues)
    return report(issues)


def shoot(spec, out, built, statics, issues):
    from playwright.sync_api import sync_playwright
    (out / "backup").mkdir(parents=True, exist_ok=True)
    (out / "static").mkdir(parents=True, exist_ok=True)
    lim = LIMITS[spec.get("platform", "google-ads")]
    with sync_playwright() as p:
        br = _launch_browser(p, args=["--allow-file-access-from-files"])
        for group, items in (("html5", built), ("static", statics)):
            for m in items:
                w, h = m["w"], m["h"]
                pg = br.new_page(viewport={"width": w, "height": h})
                pg.goto((m["dir"] / "index.html").resolve().as_uri())
                pg.evaluate("document.fonts.ready")
                pg.wait_for_timeout(200)
                for r in pg.evaluate(FIT_JS):
                    if r["over"]:
                        issues["err"].append(f"{w}x{h}: chữ tràn ở {r['what']} (cần ~{r['need']} px, có {r['have']} px) - rút gọn chữ")
                if group == "html5" and spec.get("frames_sheet", True) and m is built[0]:
                    shots = []
                    t = 0
                    for i, d in enumerate(m["frames"]):
                        mid = (t + d - 0.3) * 1000
                        pg.evaluate(f"document.getAnimations().forEach(a => {{ a.pause(); a.currentTime = {mid}; }})")
                        f = out / f"_frame{i}.png"
                        pg.screenshot(path=str(f))
                        shots.append(f)
                        t += d
                    sheet(br, out / f"frames-{w}x{h}.png", shots, [f"Khung {i + 1} · {d} s" for i, d in enumerate(m["frames"])], w)
                    for f in shots:
                        f.unlink()
                pg.evaluate("document.getAnimations().forEach(a => a.finish())")
                pg.wait_for_timeout(50)
                dest = (out / "backup" / f"{spec.get('name', 'ad')}_{w}x{h}.jpg") if group == "html5" else (out / "static" / f"{spec.get('name', 'ad')}_{w}x{h}.jpg")
                pg.screenshot(path=str(dest), type="jpeg", quality=86)
                kb = dest.stat().st_size / 1024
                if kb > lim["image_kb"]:
                    issues["warn"].append(f"Ảnh {dest.name} {vn(kb)} KB > {lim['image_kb']} KB - giảm chất lượng/ chi tiết")
                m["shot"] = dest
                pg.close()
        allm = built + statics
        cells = "".join(f"<figure><img src='{m['shot'].resolve().as_uri()}' width='{m['w'] * sc(m):.0f}'>"
                        f"<figcaption>{m['w']}x{m['h']}{' · tĩnh' if m in statics else ''}</figcaption></figure>" for m in allm)
        ov = out / "overview.html"
        ov.write_text("<!doctype html><meta charset='utf-8'><style>body{margin:0;padding:20px;background:#E4E2DD;font:13px Arial}"
                      "#g{display:flex;flex-wrap:wrap;gap:22px;align-items:flex-start;width:1500px}figure{margin:0}"
                      "img{display:block;box-shadow:0 1px 3px rgba(0,0,0,.25)}figcaption{padding-top:6px;color:#333}</style>"
                      f"<div id='g'>{cells}</div>", encoding="utf-8")
        pg = br.new_page(viewport={"width": 1540, "height": 400})
        pg.goto(ov.resolve().as_uri())
        pg.wait_for_timeout(300)
        pg.locator("#g").screenshot(path=str(out / "overview.png"))
        br.close()
    shutil.rmtree(out / "static" / "_src", ignore_errors=True)
    print(f"Ảnh dự phòng -> {out / 'backup'} · ảnh tĩnh -> {out / 'static'} · tổng quan -> {out / 'overview.png'}")


def sc(m):
    return 0.25 if m["w"] >= 1000 else 1


def sheet(b, dest, shots, labels, w):
    cells = "".join(f"<figure><img src='{s.resolve().as_uri()}'><figcaption>{l}</figcaption></figure>" for s, l in zip(shots, labels))
    f = dest.with_suffix(".html")
    f.write_text("<!doctype html><meta charset='utf-8'><style>body{margin:0;padding:16px;background:#E4E2DD;font:13px Arial}"
                 "#g{display:flex;gap:16px}figure{margin:0}img{display:block;box-shadow:0 1px 3px rgba(0,0,0,.25)}"
                 f"figcaption{{padding-top:6px}}</style><div id='g'>{cells}</div>", encoding="utf-8")
    pg = b.new_page(viewport={"width": (w + 16) * len(shots) + 40, "height": 300})
    pg.goto(f.resolve().as_uri())
    pg.wait_for_timeout(200)
    pg.locator("#g").screenshot(path=str(dest))
    pg.close()
    f.unlink()


# =============================================================== kiểm
def lint_spec(spec, I):
    E, W, N = I["err"], I["warn"], I["info"]
    b = spec.get("brand", {})
    for k in ("click_url", "cta", "frames"):
        if not spec.get(k):
            E.append(f"Thiếu '{k}'")
    url = spec.get("click_url", "")
    if url and not url.startswith("https://"):
        E.append("click_url phải là https://")
    if "example.com" in url:
        W.append("click_url vẫn là địa chỉ mẫu example.com")
    if url and "utm_" not in url:
        N.append("click_url chưa có UTM - khó đo hiệu quả theo kênh/ cỡ")
    fr = spec.get("frames", [])
    total = sum(f.get("dur", 3) for f in fr) * min(spec.get("loops", 1), 3)
    lim = LIMITS[spec.get("platform", "google-ads")]
    if spec.get("loops", 1) > 3:
        W.append("loops > 3 - nhiều nền tảng chỉ cho tối đa 3 vòng; script đã giới hạn 3")
    if total > lim["anim_s"]:
        E.append(f"Tổng hoạt ảnh {total} s > {lim['anim_s']} s")
    for i, f in enumerate(fr):
        n = len(f.get("text", "").split())
        if n > 8:
            W.append(f"Khung {i + 1}: tiêu đề {n} tiếng - banner đọc lướt 1-2 giây, nên <= 6-8 tiếng")
        if f.get("dur", 3) < 2:
            W.append(f"Khung {i + 1}: {f.get('dur')} s quá nhanh để đọc")
        for t in (f.get("text", ""), f.get("sub", "")):
            if t and unicodedata.normalize("NFC", t) != t:
                W.append(f"Khung {i + 1}: chưa chuẩn hoá NFC")
            if t and re.search(r"!{2,}|\b[A-ZĐ]{5,}\b.*\b[A-ZĐ]{5,}\b", t):
                W.append(f"Khung {i + 1}: nhiều VIẾT HOA/ '!!' - nền tảng có thể từ chối, trông kém tin cậy")
    if b:
        r = ratio(b.get("text", "#1F1F1F"), b.get("bg", "#FFFFFF"))
        if r < 4.5:
            E.append(f"Tương phản chữ/ nền {vn(r, 2)}:1 < 4,5:1")
        r2 = ratio(b.get("on_primary", "#FFFFFF"), b.get("primary", "#1F4F8A"))
        if r2 < 4.5:
            W.append(f"Chữ trên nút {vn(r2, 2)}:1 < 4,5:1")
    if not spec.get("logo"):
        W.append("Không có logo - người xem không biết ai quảng cáo")
    if spec.get("legal") and len(spec["legal"]) > 90:
        W.append("Dòng điều kiện dài - trên cỡ nhỏ sẽ không đọc được; đưa chi tiết lên trang đích")
    if total and fr:
        N.append(f"Hoạt ảnh {len(fr)} khung, {sum(f.get('dur', 3) for f in fr)} s/ vòng × {min(spec.get('loops', 1), 3)} vòng = {total} s; dừng ở khung cuối")


def check_ad_dir(d, zp, platform, I, meta=None):
    E, W, N = I["err"], I["warn"], I["info"]
    lim = LIMITS.get(platform, LIMITS["generic"])
    name = d.name
    kb = zp.stat().st_size / 1024 if zp and zp.exists() else sum(f.stat().st_size for f in d.iterdir()) / 1024
    if kb > lim["zip_kb"]:
        E.append(f"{name}: zip {vn(kb)} KB > {lim['zip_kb']} KB")
    elif kb > lim["zip_kb"] * 0.85:
        W.append(f"{name}: zip {vn(kb)} KB sát giới hạn {lim['zip_kb']} KB")
    files = list(d.iterdir())
    if len(files) > lim["files"]:
        E.append(f"{name}: {len(files)} tệp > {lim['files']}")
    for f in files:
        if f.suffix.lower() not in ALLOWED_EXT:
            E.append(f"{name}: tệp không cho phép {f.name}")
        if not re.fullmatch(r"[A-Za-z0-9._-]+", f.name):
            E.append(f"{name}: tên tệp có dấu/ khoảng trắng: {f.name}")
    idx = d / "index.html"
    if not idx.exists():
        E.append(f"{name}: thiếu index.html")
        return
    t = idx.read_text(encoding="utf-8")
    if "ad.size" not in t:
        E.append(f"{name}: thiếu <meta name='ad.size'>")
    if "clickTag" not in t:
        E.append(f"{name}: không có clickTag")
    if re.search(r"window\.open\(\s*['\"]https?:", t) or re.search(r"href=['\"]https?://", t):
        E.append(f"{name}: URL đích viết cứng - nền tảng không theo dõi được lượt bấm, dùng clickTag")
    for m in re.finditer(r"(?:src|href)=['\"](https?://[^'\"]+)", t):
        W.append(f"{name}: tải tài nguyên ngoài {m.group(1)[:50]} - nhiều nền tảng chặn/ tính vào dung lượng")
    if re.search(r"<(iframe|video|audio|form)\b", t):
        W.append(f"{name}: có iframe/ video/ form - kiểm quy định nền tảng")
    m = re.findall(r"animation:\s*\w+\s+([\d.]+)s\s+\w+\s+(\d+|infinite)", t)
    for dur, it in m:
        if it == "infinite":
            E.append(f"{name}: hoạt ảnh lặp vô hạn")
        elif float(dur) * int(it) > lim["anim_s"]:
            E.append(f"{name}: hoạt ảnh {vn(float(dur) * int(it), 0)} s > {lim['anim_s']} s")
    fs = [int(x) for x in re.findall(r"font-size:(\d+)px", t)]
    if fs and min(fs) < 9:
        W.append(f"{name}: chữ {min(fs)} px quá nhỏ")
    if meta and meta["kind"] == "strip" and meta["h"] <= 50:
        N.append(f"{name}: banner rất thấp - chỉ giữ một dòng thông điệp + nút")


def report(I):
    for k in I:
        I[k] = list(dict.fromkeys(I[k]))
    for x in I["info"]:
        print("THÔNG TIN", x)
    for x in I["err"]:
        print("LỖI     ", x)
    for x in I["warn"]:
        print("CẢNH BÁO", x)
    if not I["err"] and not I["warn"]:
        print("Không phát hiện lỗi. Vẫn xem trước trên công cụ xem trước/ kiểm tra của nền tảng trước khi nộp.")
    return 1 if I["err"] else 0


def cmd_check(a):
    out = pathlib.Path(a.dir)
    I = {"err": [], "warn": [], "info": []}
    dirs = sorted(p for p in (out / "html5").glob("*x*") if p.is_dir()) if (out / "html5").exists() else []
    zips = {z.stem.rsplit("_", 1)[-1]: z for z in (out / "html5").glob("*.zip")} if dirs else {}
    for d in dirs:
        check_ad_dir(d, zips.get(d.name), a.platform, I)
    for img in list((out / "backup").glob("*.jpg")) + list((out / "static").glob("*.jpg")):
        kb = img.stat().st_size / 1024
        if kb > LIMITS[a.platform]["image_kb"]:
            I["warn"].append(f"{img.name}: {vn(kb)} KB > {LIMITS[a.platform]['image_kb']} KB")
    if not dirs:
        I["err"].append("Không thấy thư mục html5/<cỡ>")
    I["info"].append(f"Đã kiểm {len(dirs)} banner HTML5")
    return report(I)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    b = sp.add_parser("build")
    b.add_argument("spec")
    b.add_argument("--out", default="out")
    b.add_argument("--png", action="store_true")
    c = sp.add_parser("check")
    c.add_argument("dir")
    c.add_argument("--platform", default="google-ads", choices=list(LIMITS))
    a = ap.parse_args()
    sys.exit({"build": cmd_build, "check": cmd_check}[a.cmd](a) or 0)


if __name__ == "__main__":
    main()
