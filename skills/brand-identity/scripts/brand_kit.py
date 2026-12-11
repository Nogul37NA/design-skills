"""brand_kit.py - từ brand.json sinh tokens.css, bảng tương phản và trang brand guideline (HTML).

    py brand_kit.py brand.json --out-dir ./brand

Đầu ra trong --out-dir:
    tokens.css            biến CSS: màu, font, bo góc, khoảng cách
    contrast.txt          tỉ lệ tương phản (WCAG) cho mọi cặp chữ/nền khai trong "text_pairs"
    brand-guideline.html  trang guideline: bìa, định vị, logo (vùng trống, cỡ nhỏ nhất), màu (HEX/RGB/CMYK gần đúng),
                          chữ (mẫu có tiếng Việt), ma trận tương phản, giọng nói
    fonts/                (nếu dùng font Playfair Display / Be Vietnam Pro: chép từ ../assets/fonts)

Mã thoát 1 nếu có cặp chữ/nền < 4,5:1 (chữ thường). Cặp 3,0-4,5 vẫn dùng được cho chữ lớn (>= 24 px).
CMYK ở đây là QUY ĐỔI THÔ từ RGB, chỉ để tham khảo; màu in chuẩn phải do nhà in/ Pantone/ profile xác nhận.
"""
import argparse
import html
import json
import pathlib
import shutil
import sys

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")


def hex_rgb(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def lum(rgb):
    def f(c):
        c /= 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (f(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(a, b):
    la, lb = lum(hex_rgb(a)), lum(hex_rgb(b))
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def cmyk_rough(rgb):
    r, g, b = (c / 255 for c in rgb)
    k = 1 - max(r, g, b)
    if k >= 1:
        return 0, 0, 0, 100
    c = (1 - r - k) / (1 - k)
    m = (1 - g - k) / (1 - k)
    y = (1 - b - k) / (1 - k)
    return tuple(round(v * 100) for v in (c, m, y, k))


def grade(r):
    if r >= 7:
        return "AAA"
    if r >= 4.5:
        return "AA"
    if r >= 3:
        return "chỉ chữ lớn"
    return "KHÔNG ĐẠT"


def tokens_css(b):
    lines = [":root{"]
    for k, v in b["colors"].items():
        lines.append(f"  --color-{k}:{v['hex']};")
    f = b.get("fonts", {})
    for k, v in f.items():
        fam = v["family"]
        fallback = "Georgia, serif" if k == "display" else '"Segoe UI", sans-serif'
        lines.append(f'  --font-{k}:"{fam}", {fallback};')
    t = b.get("tokens", {})
    base = t.get("base", 8)
    lines.append(f"  --radius:{t.get('radius', '4px')};")
    for i, m in enumerate((0.5, 1, 2, 3, 4, 6, 8), 1):
        lines.append(f"  --space-{i}:{round(base * m)}px;")
    lines.append("}")
    return "\n".join(lines) + "\n"


def contrast_report(b):
    cols = b["colors"]
    out, bad = [], 0
    out.append(f"Tương phản chữ/nền - {b['name']}")
    out.append("(cặp chữ -> nền: tỉ lệ, mức)\n")
    rows = []
    for fg, bg in b.get("text_pairs", []):
        if fg not in cols or bg not in cols:
            out.append(f"! cặp không hợp lệ: {fg} / {bg}")
            continue
        r = ratio(cols[fg]["hex"], cols[bg]["hex"])
        g = grade(r)
        if r < 4.5:
            bad += 1
        rows.append((fg, bg, r, g))
        out.append(f"{fg:>10} -> {bg:<10} {r:5.2f}:1  {g}" + ("   <-- cần sửa nếu dùng cho chữ thường" if r < 4.5 else ""))
    return "\n".join(out) + "\n", rows, bad


def esc(s):
    return html.escape(str(s))


def guideline_html(b, rows, out_dir, assets_dir):
    cols = b["colors"]
    name = b["name"]
    logo = b.get("logo", {})
    logo_file = logo.get("file")
    logo_tag = ""
    if logo_file:
        src = pathlib.Path(assets_dir) / logo_file if not pathlib.Path(logo_file).is_absolute() else pathlib.Path(logo_file)
        if src.exists():
            shutil.copy(src, out_dir / src.name)
            logo_tag = f'<img src="{esc(src.name)}" alt="Logo {esc(name)}">'
    if not logo_tag:
        logo_tag = f'<div class="logo-text">{esc(name)}</div>'
    cs = logo.get("clearspace_ratio", 0.5)
    minmm = logo.get("min_width_mm", 20)
    minpx = logo.get("min_width_px", 80)

    primary = cols.get("primary", next(iter(cols.values())))["hex"]
    paper = cols.get("paper", {"hex": "#fff"})["hex"]
    ink = cols.get("primary", {"hex": "#222"})["hex"]
    accent = cols.get("accent", {"hex": primary})["hex"]

    swatches = []
    for k, v in cols.items():
        rgb = hex_rgb(v["hex"])
        c, m, y, kk = cmyk_rough(rgb)
        tc = "#fff" if lum(rgb) < 0.4 else "#111"
        swatches.append(
            f'<div class="sw" style="background:{v["hex"]};color:{tc}"><b>{esc(k)}</b>'
            f'<span>{v["hex"].upper()}</span><span>RGB {rgb[0]} {rgb[1]} {rgb[2]}</span>'
            f'<span>CMYK~ {c} {m} {y} {kk}</span><em>{esc(v.get("role", ""))}</em></div>')

    matrix = []
    for fg, bg, r, g in rows:
        ok = r >= 4.5
        matrix.append(
            f'<div class="pair" style="background:{cols[bg]["hex"]};color:{cols[fg]["hex"]}">'
            f'<span class="aa">Aa Ắ Ệ Ữ Ợ</span><small>{esc(fg)} / {esc(bg)}<br>{r:.2f}:1 · {esc(g)}</small>'
            f'<i class="{ "ok" if ok else "no"}">{ "đạt" if ok else "chữ lớn" if r >= 3 else "KHÔNG" }</i></div>')

    fonts = b.get("fonts", {})
    specimens = []
    for k, v in fonts.items():
        specimens.append(
            f'<div class="spec"><small>{esc(k)} · {esc(v["family"])} · {esc(v.get("weights", ""))} · {esc(v.get("use", ""))}</small>'
            f'<p class="p-{esc(k)}" style="font-family:var(--font-{esc(k)})">Trà ấm buổi sớm, hương dịu chiều muộn</p>'
            f'<p class="vn" style="font-family:var(--font-{esc(k)})">Ắ Ệ Ữ Ợ Ẳ ắ ệ ữ ợ ẳ · 0123456789 · Đường Hoa, Quận 1</p></div>')

    voice = b.get("voice", {})
    ex = "".join(f'<li><b>{esc(k)}:</b> {esc(v)}</li>' for k, v in voice.get("examples", {}).items())
    rules = "".join(f"<li>{esc(r)}</li>" for r in voice.get("rules", []))
    chips = lambda arr: "".join(f"<span class='chip'>{esc(x)}</span>" for x in arr)

    return f"""<!doctype html>
<html lang="vi"><head><meta charset="utf-8"><title>Brand guideline - {esc(name)}</title>
<link rel="stylesheet" href="fonts/fonts.css">
<link rel="stylesheet" href="tokens.css">
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:var(--font-body,sans-serif);background:{paper};color:{ink};line-height:1.55}}
.page{{max-width:1100px;margin:0 auto;padding:56px 40px;border-bottom:1px solid {ink}22}}
h1{{font-family:var(--font-display,serif);font-weight:500;font-size:52px;line-height:1.15;padding-top:4px}}
h2{{font-family:var(--font-display,serif);font-weight:500;font-size:30px;margin-bottom:16px;line-height:1.2;padding-top:3px}}
.eyebrow{{font-size:12px;letter-spacing:.2em;text-transform:uppercase;color:{accent};font-weight:500;margin-bottom:12px}}
.lead{{font-size:20px;max-width:720px;margin-top:20px}}
.chips{{margin-top:12px}} .chip{{display:inline-block;padding:4px 12px;border:1px solid {ink};border-radius:999px;margin:0 8px 8px 0;font-size:14px}}
.cs-wrap{{display:flex;gap:40px;flex-wrap:wrap;align-items:flex-start;margin-top:12px}}
.cs{{display:inline-block;padding:calc(60px * {cs});outline:1px dashed {accent};background:#fff;position:relative}}
.cs::before{{content:"x = {cs} × cao logo";position:absolute;top:2px;left:6px;font-size:10px;color:{accent}}}
.cs img{{height:60px;display:block}} .logo-text{{font-family:var(--font-display);font-size:28px}}
.mins{{display:flex;gap:24px;align-items:flex-end}} .mins div{{text-align:center;font-size:12px}}
.mins img{{display:block;margin:0 auto 4px}}
.swatches{{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:12px}}
.sw{{padding:18px;min-height:170px;display:flex;flex-direction:column;gap:2px;border-radius:var(--radius,4px);border:1px solid {ink}22;font-size:13px}}
.sw b{{font-size:16px;margin-bottom:6px}} .sw em{{margin-top:auto;font-style:normal;opacity:.85}}
.note{{font-size:13px;opacity:.75;margin-top:10px;max-width:760px}}
.pairs{{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:10px}}
.pair{{padding:14px;border-radius:var(--radius,4px);border:1px solid {ink}22;display:flex;flex-direction:column;gap:4px;position:relative}}
.pair .aa{{font-size:26px;font-family:var(--font-display)}} .pair small{{font-size:12px}}
.pair i{{position:absolute;top:10px;right:10px;font-size:11px;font-style:normal;padding:1px 8px;border-radius:999px;border:1px solid currentColor}}
.spec{{margin-bottom:22px}} .spec small{{opacity:.7;font-size:12px}}
.p-display{{font-size:40px;line-height:1.2;padding-top:3px}} .p-body{{font-size:20px}} .vn{{font-size:16px;opacity:.85}}
ul{{padding-left:20px}} li{{margin:4px 0}}
@media print{{.page{{break-after:page}}}}
</style></head><body>

<section class="page">
  <div class="eyebrow">Brand guideline</div>
  <h1>{esc(name)}</h1>
  <p class="lead">{esc(b.get("tagline", ""))}</p>
  <p class="lead" style="font-size:16px">{esc(b.get("positioning", ""))}</p>
</section>

<section class="page">
  <div class="eyebrow">Chiến lược</div><h2>Giá trị, cá tính, giọng nói</h2>
  <p>Giá trị</p><div class="chips">{chips(b.get("values", []))}</div>
  <p style="margin-top:12px">Cá tính</p><div class="chips">{chips(b.get("personality", []))}</div>
  <p style="margin-top:12px">Không phải</p><div class="chips">{chips(b.get("not", []))}</div>
  <p style="margin-top:16px">Xưng hô: <b>{esc(voice.get("pronoun", ""))}</b></p>
  <ul>{rules}</ul>
  <h2 style="margin-top:24px;font-size:22px">Ví dụ</h2><ul>{ex}</ul>
</section>

<section class="page">
  <div class="eyebrow">Logo</div><h2>Vùng trống và cỡ nhỏ nhất</h2>
  <div class="cs-wrap">
    <div class="cs">{logo_tag}</div>
    <div>
      <div class="mins"><div>{logo_tag.replace('<img', f'<img style="width:{minpx}px;height:auto"')}<span>{minpx} px</span></div>
      <div>{logo_tag.replace('<img', f'<img style="width:{round(minmm*3.78)}px;height:auto"')}<span>{minmm} mm in</span></div></div>
      <p class="note">Vùng trống x = {cs} × chiều cao logo. Cỡ nhỏ nhất: {minmm} mm khi in, {minpx} px trên màn hình.
      Thử thêm ở 16 px (favicon), đen trắng và nền ảnh trước khi duyệt.</p>
    </div>
  </div>
</section>

<section class="page">
  <div class="eyebrow">Màu</div><h2>Bảng màu</h2>
  <div class="swatches">{''.join(swatches)}</div>
  <p class="note">CMYK ở đây là quy đổi thô từ RGB để tham khảo. Màu in chuẩn cần nhà in/ Pantone/ profile xác nhận và in thử.</p>
</section>

<section class="page">
  <div class="eyebrow">Chữ</div><h2>Font và mẫu tiếng Việt</h2>{''.join(specimens)}
</section>

<section class="page">
  <div class="eyebrow">Tương phản</div><h2>Cặp chữ/nền được duyệt</h2>
  <div class="pairs">{''.join(matrix)}</div>
  <p class="note">Chữ thường cần >= 4,5:1. Cặp ghi "chữ lớn" (3-4,5:1) chỉ dùng cho chữ từ 24 px hoặc 18,66 px đậm.</p>
</section>
</body></html>
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("brand_json")
    ap.add_argument("--out-dir", default="./brand")
    a = ap.parse_args()
    src = pathlib.Path(a.brand_json).resolve()
    b = json.loads(src.read_text(encoding="utf-8"))
    out = pathlib.Path(a.out_dir).resolve()
    out.mkdir(parents=True, exist_ok=True)

    (out / "tokens.css").write_text(tokens_css(b), encoding="utf-8")
    report, rows, bad = contrast_report(b)
    (out / "contrast.txt").write_text(report, encoding="utf-8")

    fonts_src = pathlib.Path(__file__).resolve().parent.parent / "assets" / "fonts"
    if fonts_src.exists():
        shutil.copytree(fonts_src, out / "fonts", dirs_exist_ok=True)
    (out / "brand-guideline.html").write_text(guideline_html(b, rows, out, src.parent), encoding="utf-8")

    print(report)
    print(f"-> {out / 'tokens.css'}\n-> {out / 'contrast.txt'}\n-> {out / 'brand-guideline.html'}")
    if bad:
        print(f"\n{bad} cặp chữ/nền < 4,5:1: không dùng cho chữ thường hoặc đổi màu.")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
