"""deck.py - dựng, kiểm và xuất bài thuyết trình (slide deck) từ một file outline JSON.

    py deck.py themes                                    # liệt kê theme + tương phản
    py deck.py build outline.json --out ./deck           # sinh deck/index.html (+ fonts/, assets/)
    py deck.py lint  outline.json [--minutes 20]         # kiểm nội dung: quá chữ, quá ý, thiếu ghi chú, nhịp
    py deck.py export deck/index.html [--pdf] [--png] [--out ./deck/export]   # PDF 16:9 vector, PNG 1920x1080 từng slide

Outline JSON (xem assets/outline.example.json):
    {"title": "...", "theme": "ink|forest|night|sun", "footer": "Tên | 2026",
     "slides": [{"layout": "title|section|bullets|two-col|compare|stat|quote|image|timeline|closing", ...}]}
Trường theo layout:
    title    title, subtitle, meta
    section  title, kicker
    bullets  title, bullets[]              (hỗ trợ **đậm** trong câu)
    two-col  title, left{heading,bullets[]}, right{heading,bullets[]}, highlight: "right"
    compare  title, columns[{heading,points[]}]   (2-3 cột)
    stat     title, stats[{value,label}]           (1-4 số)
    quote    quote, by
    image    title, src, caption                   (ảnh toàn nền; thiếu ảnh -> khung giữ chỗ)
    timeline title, steps[{label,text}]            (3-5 mốc)
    closing  title, contact[]
Mọi slide: "notes" (lời thuyết trình, bấm N khi trình chiếu để xem).

Chỉ dùng thư viện chuẩn; export cần Microsoft Edge + `py -m pip install playwright`.
Mã thoát lint: 1 nếu có lỗi (error), 0 nếu chỉ có cảnh báo.
"""
import argparse
import html
import json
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
    "ink": dict(bg="#FBF7F0", fg="#1F1B16", muted="#5E554A", accent="#9C4F1E", bg2="#1F1B16", fg2="#FBF7F0",
                accent2="#E3B27A", card="#F1E9DC", line="#D9CDBB", on_accent="#FFFFFF"),
    "forest": dict(bg="#F4F7F2", fg="#16261C", muted="#4A5E50", accent="#2F6B45", bg2="#16261C", fg2="#F4F7F2",
                   accent2="#9ED0AB", card="#E4ECE2", line="#C5D3C7", on_accent="#FFFFFF"),
    "night": dict(bg="#101826", fg="#EEF2F8", muted="#A9B6CA", accent="#7FB2FF", bg2="#0A101B", fg2="#EEF2F8",
                  accent2="#7FB2FF", card="#1A2538", line="#2D3B55", on_accent="#0A101B"),
    "sun": dict(bg="#FFFBF2", fg="#231A12", muted="#6A5A48", accent="#B3361B", bg2="#B3361B", fg2="#FFFBF2",
                accent2="#FFE08A", card="#FBEFD6", line="#E8D6B0", on_accent="#FFFFFF"),
}
# cặp chữ/nền cần đạt tương phản (min)
THEME_PAIRS = [("fg", "bg", 4.5), ("muted", "bg", 4.5), ("accent", "bg", 4.5), ("fg", "card", 4.5),
               ("muted", "card", 4.5), ("fg2", "bg2", 4.5), ("accent2", "bg2", 4.5), ("on_accent", "accent", 4.5)]
LAYOUTS = {"title", "section", "bullets", "two-col", "compare", "stat", "quote", "image", "timeline", "closing"}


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


def _lum(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def contrast(a, b):
    la, lb = _lum(a), _lum(b)
    if la < lb:
        la, lb = lb, la
    return (la + 0.05) / (lb + 0.05)


def esc(s):
    return html.escape(unicodedata.normalize("NFC", str(s)), quote=False)


def rich(s):
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", esc(s))


def words(s):
    return len(re.findall(r"\w+", str(s), flags=re.U))


# ---------------------------------------------------------------- render slides
def render_slide(s, idx, total, footer, out_assets):
    lay = s.get("layout", "bullets")
    notes = f'<aside class="notes">{esc(s["notes"])}</aside>' if s.get("notes") else ""
    foot = f'<div class="foot"><span>{esc(footer)}</span><span>{idx}</span></div>' if footer and lay not in ("title",) else ""
    t = esc(s.get("title", ""))
    if lay == "title":
        body = (f'<div class="body" style="justify-content:center"><h1>{t}</h1>'
                + (f'<p class="sub">{esc(s["subtitle"])}</p>' if s.get("subtitle") else "")
                + '<div class="rule"></div>'
                + (f'<p class="meta">{esc(s["meta"]).replace(chr(10), "<br>")}</p>' if s.get("meta") else "") + "</div>")
    elif lay == "section":
        body = ((f'<div class="kicker">{esc(s["kicker"])}</div>' if s.get("kicker") else "")
                + f'<h2>{t}</h2><div class="num">{esc(s.get("number", ""))}</div>')
    elif lay == "bullets":
        body = ((f'<div class="kicker">{esc(s["kicker"])}</div>' if s.get("kicker") else "")
                + f'<h2 class="title">{t}</h2><ul class="bullets">'
                + "".join(f"<li>{rich(b)}</li>" for b in s.get("bullets", [])) + "</ul>")
    elif lay in ("two-col", "compare"):
        if lay == "two-col":
            cols = [s.get("left", {}), s.get("right", {})]
            items = [(c.get("heading", ""), c.get("bullets", [])) for c in cols]
        else:
            items = [(c.get("heading", ""), c.get("points", [])) for c in s.get("columns", [])]
        hi = {"left": 0, "right": 1}.get(s.get("highlight"), s.get("highlight"))
        cards = ""
        for k, (h, pts) in enumerate(items):
            cls = "card hi" if hi == k else "card"
            cards += (f'<div class="{cls}"><h3>{esc(h)}</h3><ul>'
                      + "".join(f"<li>{rich(p)}</li>" for p in pts) + "</ul></div>")
        body = (f'<h2 class="title">{t}</h2><div class="cols c{min(max(len(items), 2), 3)}">{cards}</div>')
    elif lay == "stat":
        st = s.get("stats", [])[:4]
        body = (f'<h2 class="title">{t}</h2><div class="stats n{max(len(st), 1)}">'
                + "".join(f'<div class="stat"><div class="v">{esc(x.get("value", ""))}</div>'
                          f'<div class="l">{esc(x.get("label", ""))}</div></div>' for x in st) + "</div>")
    elif lay == "quote":
        body = (f'<div class="body" style="justify-content:center"><blockquote>{esc(s.get("quote", ""))}</blockquote>'
                + (f'<div class="by">— {esc(s["by"])}</div>' if s.get("by") else "") + "</div>")
    elif lay == "image":
        src = s.get("src", "")
        pic = '<div class="ph">[ảnh giữ chỗ - thêm "src"]</div>'
        if src:
            p = pathlib.Path(s["_base"]) / src
            if p.exists():
                out_assets.mkdir(parents=True, exist_ok=True)
                shutil.copy2(p, out_assets / p.name)
                pic = f'<div class="pic" style="background-image:url(assets/{p.name})"></div><div class="scrim"></div>'
            else:
                pic = f'<div class="ph">[không thấy ảnh: {esc(src)}]</div>'
        cap = (f'<div class="cap"><h2>{t}</h2>' + (f'<p>{esc(s["caption"])}</p>' if s.get("caption") else "") + "</div>")
        body = pic + cap
    elif lay == "timeline":
        st = s.get("steps", [])
        body = (f'<h2 class="title">{t}</h2><div class="steps" style="grid-template-columns:repeat({max(len(st), 1)},1fr)">'
                + "".join(f'<div class="step"><div class="t">{esc(x.get("label", ""))}</div>'
                          f'<div class="d">{esc(x.get("text", ""))}</div></div>' for x in st) + "</div>")
    elif lay == "closing":
        body = (f'<div class="body" style="justify-content:center"><h2>{t}</h2>'
                + '<div class="rule"></div>'
                + (f'<div class="contact">{"<br>".join(esc(c) for c in s.get("contact", []))}</div>' if s.get("contact") else "")
                + "</div>")
    else:
        body = f'<h2 class="title">{t}</h2>'
    inner = body if lay in ("title", "section", "quote", "closing", "image") else f'<div class="body">{body}</div>'
    return f'<section class="slide layout-{lay}" data-n="{idx}">{inner}{foot}{notes}</section>'


def cmd_build(a):
    src = pathlib.Path(a.outline)
    data = json.loads(src.read_text(encoding="utf-8"))
    theme = data.get("theme", "ink")
    if theme not in THEMES:
        sys.exit(f"theme không có: {theme} (dùng: {', '.join(THEMES)})")
    vars_ = THEMES[theme]
    vars_css = "\n".join(f"  --{k.replace('_', '-')}:{v};" for k, v in vars_.items())
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    shutil.copytree(ASSETS / "fonts", out / "fonts", dirs_exist_ok=True)
    slides = data.get("slides", [])
    secs = []
    sec_no = 0
    for i, s in enumerate(slides, 1):
        s["_base"] = str(src.parent)
        if s.get("layout") == "section" and "number" not in s:
            sec_no += 1
            s["number"] = f"{sec_no:02d}"
        secs.append(render_slide(s, i, len(slides), data.get("footer", ""), out / "assets"))
    tpl = (ASSETS / "deck-template.html").read_text(encoding="utf-8")
    page = (tpl.replace("{{TITLE}}", esc(data.get("title", "Bài thuyết trình")))
            .replace("{{THEME_VARS}}", vars_css).replace("{{SLIDES}}", "\n".join(secs)))
    (out / "index.html").write_text(page, encoding="utf-8")
    print(f"Đã dựng {len(slides)} slide, theme '{theme}' -> {out / 'index.html'}")
    print("Trình chiếu: mở index.html (←→ chuyển, N ghi chú, F toàn màn hình). Xuất: deck.py export")


# ---------------------------------------------------------------- lint
def slide_words(s):
    n = 0
    for k in ("title", "subtitle", "quote", "caption", "kicker"):
        n += words(s.get(k, ""))
    n += sum(words(b) for b in s.get("bullets", []))
    for side in ("left", "right"):
        c = s.get(side) or {}
        n += words(c.get("heading", "")) + sum(words(b) for b in c.get("bullets", []))
    for c in s.get("columns", []):
        n += words(c.get("heading", "")) + sum(words(b) for b in c.get("points", []))
    for x in s.get("stats", []):
        n += words(x.get("value", "")) + words(x.get("label", ""))
    for x in s.get("steps", []):
        n += words(x.get("label", "")) + words(x.get("text", ""))
    return n


def cmd_lint(a):
    src = pathlib.Path(a.outline)
    data = json.loads(src.read_text(encoding="utf-8"))
    slides = data.get("slides", [])
    errs, warns = [], []
    E = lambda i, m: errs.append(f"slide {i}: {m}")
    W = lambda i, m: warns.append(f"slide {i}: {m}")
    if not slides:
        sys.exit("outline không có slide")
    if data.get("theme", "ink") not in THEMES:
        errs.append(f"theme không hợp lệ: {data.get('theme')}")
    if slides[0].get("layout") != "title":
        warns.append("slide 1 nên là layout 'title'")
    if slides[-1].get("layout") not in ("closing", "quote"):
        warns.append("slide cuối nên là 'closing' (lời kêu gọi/ liên hệ), không phải 'Cảm ơn' trống")
    seen = {}
    run = 0
    prev = None
    no_notes = 0
    titles = []
    for i, s in enumerate(slides, 1):
        lay = s.get("layout", "bullets")
        if lay not in LAYOUTS:
            E(i, f"layout không biết: {lay}")
            continue
        raw = json.dumps(s, ensure_ascii=False)
        if unicodedata.normalize("NFC", raw) != raw:
            W(i, "văn bản không ở dạng NFC (dấu tách rời) - chuẩn hoá bằng unicodedata.normalize('NFC', ...)")
        t = s.get("title", "")
        if lay not in ("quote",) and not t:
            E(i, "thiếu title")
        if t:
            titles.append(t)
            if t in seen:
                W(i, f"title trùng slide {seen[t]}")
            seen[t] = i
            if words(t) > 14 and lay != "title":
                W(i, f"title {words(t)} từ - dài; viết thành MỘT câu kết luận <= 12 từ")
            if lay in ("bullets", "two-col", "compare") and not re.search(r"[a-zA-ZÀ-ỹ]{3,}\s+[a-zA-ZÀ-ỹ]{2,}\s+[a-zA-ZÀ-ỹ]{2,}", t):
                W(i, "title quá ngắn/ là nhãn chủ đề ('Giới thiệu') - nên là câu nêu kết luận")
        n = slide_words(s)
        cap = {"title": 35, "section": 20, "closing": 35, "quote": 45, "image": 35, "stat": 45, "timeline": 65,
               "bullets": 55, "two-col": 70, "compare": 80}.get(lay, 60)
        if n > cap * 1.35:
            E(i, f"{n} từ (> {int(cap * 1.35)}) - chắc chắn quá dày; tách slide hoặc chuyển chi tiết sang ghi chú/ tài liệu")
        elif n > cap:
            W(i, f"{n} từ (gợi ý <= {cap} cho layout {lay})")
        bl = s.get("bullets", [])
        if lay == "bullets":
            if len(bl) > 5:
                W(i, f"{len(bl)} gạch đầu dòng (> 5) - gom nhóm hoặc tách slide")
            if len(bl) == 1:
                W(i, "chỉ 1 gạch đầu dòng - dùng layout quote/ stat hoặc viết vào title")
        for b in bl + [p for c in s.get("columns", []) for p in c.get("points", [])]:
            if words(b) > 16:
                W(i, f"câu {words(b)} từ: «{b[:40]}…» - rút <= 12 từ")
                break
        if lay == "stat":
            for x in s.get("stats", []):
                if len(str(x.get("value", ""))) > 8:
                    W(i, f"số '{x.get('value')}' dài - số lớn nên ngắn (<= 6 ký tự, ví dụ 3,2 tỷ)")
            if len(s.get("stats", [])) > 4:
                E(i, "stat tối đa 4 số")
        if lay == "timeline" and not 3 <= len(s.get("steps", [])) <= 5:
            W(i, "timeline nên 3-5 mốc")
        if lay == "compare" and not 2 <= len(s.get("columns", [])) <= 3:
            E(i, "compare cần 2-3 cột")
        if lay == "image":
            sp = s.get("src")
            if sp and not (src.parent / sp).exists():
                E(i, f"không thấy ảnh: {sp}")
            if not sp:
                W(i, "ảnh giữ chỗ - chưa có 'src'")
        if not s.get("notes") and lay not in ("section",):
            no_notes += 1
        if lay == prev:
            run += 1
            if run >= 3:
                W(i, f"{run} slide liên tiếp cùng layout '{lay}' - đổi nhịp (stat/ quote/ ảnh)")
        else:
            run = 1
        prev = lay
    if no_notes > len(slides) / 2:
        warns.append(f"{no_notes}/{len(slides)} slide chưa có ghi chú 'notes' - slide ít chữ cần lời thuyết trình đi kèm")
    if a.minutes:
        per = a.minutes / len(slides)
        if per < 0.5:
            warns.append(f"{len(slides)} slide cho {a.minutes} phút = {per:.1f} phút/slide: quá dồn (gợi ý 1-2 phút/slide)")
        elif per > 3.5:
            warns.append(f"{len(slides)} slide cho {a.minutes} phút = {per:.1f} phút/slide: hơi ít slide")
        else:
            print(f"Nhịp: {per:.1f} phút/slide ({len(slides)} slide / {a.minutes} phút) - ổn")
    th = THEMES.get(data.get("theme", "ink"), THEMES["ink"])
    for fg, bg, mn in THEME_PAIRS:
        r = contrast(th[fg], th[bg])
        if r < mn:
            errs.append(f"theme: {fg} {th[fg]} trên {bg} {th[bg]} = {r:.2f}:1 (< {mn})")
    print(f"{len(slides)} slide · tổng {sum(slide_words(s) for s in slides)} từ · TB {sum(slide_words(s) for s in slides) // len(slides)} từ/slide")
    for m in errs:
        print("LỖI    ", m)
    for m in warns:
        print("CẢNH BÁO", m)
    if not errs and not warns:
        print("Không có vấn đề.")
    sys.exit(1 if errs else 0)


# ---------------------------------------------------------------- themes
def cmd_themes(a):
    for name, th in THEMES.items():
        print(f"\n[{name}] bg {th['bg']} · fg {th['fg']} · accent {th['accent']} · bg2 {th['bg2']}")
        for fg, bg, mn in THEME_PAIRS:
            r = contrast(th[fg], th[bg])
            print(f"   {fg:>9} / {bg:<7} {r:5.2f}:1 {'ok' if r >= mn else 'THẤP'}")


# ---------------------------------------------------------------- export
CHECK_JS = """
() => {
  const out = [];
  document.querySelectorAll('.slide').forEach((s, k) => {
    const r = s.getBoundingClientRect();
    const skip = el => el.closest('.foot') || el.closest('.notes') || el.classList.contains('num') ||
                       el.classList.contains('pic') || el.classList.contains('scrim') || el.classList.contains('ph');
    let worst = 0, over = [];
    s.querySelectorAll('*').forEach(el => {
      if (skip(el)) return;
      const b = el.getBoundingClientRect();
      if (!b.width || !b.height) return;
      const lim = r.bottom - 96;
      if (el.children.length === 0 || el.tagName === 'LI') {
        if (b.bottom > lim) { worst = Math.max(worst, b.bottom - lim); over.push((el.textContent || '').trim().slice(0, 30)); }
        if (b.right > r.right - 60) { over.push('ngang: ' + (el.textContent || '').trim().slice(0, 30)); }
      }
      if (el.scrollHeight > el.clientHeight + 4 && getComputedStyle(el).overflow === 'hidden' && el !== s) {
        over.push('bị cắt: ' + (el.className || el.tagName));
      }
    });
    out.push({n: k + 1, over: over.slice(0, 3)});
  });
  return out;
}
"""


def cmd_export(a):
    from playwright.sync_api import sync_playwright
    src = pathlib.Path(a.deck).resolve()
    out = pathlib.Path(a.out) if a.out else src.parent / "export"
    out.mkdir(parents=True, exist_ok=True)
    want_pdf = a.pdf or not (a.pdf or a.png)
    with sync_playwright() as p:
        b = _launch_browser(p, args=["--allow-file-access-from-files"])
        pg = b.new_page(viewport={"width": 1920, "height": 1080})
        pg.goto(src.as_uri() + "?print")
        pg.evaluate("document.fonts.ready")
        pg.wait_for_timeout(400)
        bad = pg.evaluate(CHECK_JS)
        n = len(bad)
        problems = [x for x in bad if x["over"]]
        for x in problems:
            print(f"TRÀN slide {x['n']}: " + "; ".join(x["over"]))
        if want_pdf:
            pg.pdf(path=str(out / "deck.pdf"), width="1920px", height="1080px", print_background=True,
                   prefer_css_page_size=True)
            print(f"PDF: {out / 'deck.pdf'}  ({n} trang)")
        if a.png:
            for k, el in enumerate(pg.query_selector_all(".slide"), 1):
                el.screenshot(path=str(out / f"slide-{k:02d}.png"))
            print(f"PNG: {out}/slide-01..{n:02d}.png (1920x1080)")
        b.close()
    if problems:
        print(f"{len(problems)} slide có nội dung sát/ tràn lề dưới hoặc bị cắt - rút chữ hoặc tách slide.")
        sys.exit(1)
    print("Không phát hiện tràn nội dung.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("themes").set_defaults(fn=cmd_themes)
    b = sp.add_parser("build")
    b.add_argument("outline")
    b.add_argument("--out", default="deck")
    b.set_defaults(fn=cmd_build)
    l = sp.add_parser("lint")
    l.add_argument("outline")
    l.add_argument("--minutes", type=float)
    l.set_defaults(fn=cmd_lint)
    e = sp.add_parser("export")
    e.add_argument("deck")
    e.add_argument("--pdf", action="store_true")
    e.add_argument("--png", action="store_true")
    e.add_argument("--out")
    e.set_defaults(fn=cmd_export)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
