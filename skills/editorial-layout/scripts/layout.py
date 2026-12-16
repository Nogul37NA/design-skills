"""layout.py - công cụ dàn trang cho sách, tạp chí, báo cáo, catalogue (nhiều trang, khổ in thật).

    py layout.py grid      --page 148x210 [--margins 20,22,24,18 | --canon vandegraaf] --cols 6 --gutter 4 --leading 15 --out grid.svg
    py layout.py copyfit   --words 20000 --page 148x210 --margins 20,22,24,18 --font 10.5 --leading 15 [--cols 1]
    py layout.py signature --pages 62 [--type saddle|perfect --sig 16]
    py layout.py spine     --pages 240 --gsm 80 [--bulk 1.25 --board 2]
    py layout.py check     bai-viet.md                      # lỗi chữ/ dấu câu/ số trong bản thảo (tiếng Việt)
    py layout.py build     layout.json --out ./book [--pdf] [--preview]

Quy ước: kích thước mm; lề "trên,ngoài,dưới,trong" (top,outer,bottom,inner) cho trang phải (recto), trang trái đối xứng.
  grid       tính vùng chữ, cột, module, đường cơ sở; vẽ SVG hai trang đối diện (spread) để lót lên thiết kế.
  copyfit    ước lượng số trang từ số chữ (tiếng Việt: 1 chữ = 1 âm tiết); sai số +-10%: dàn thử để chắc.
  signature  số trang theo tay (tờ gập 4 trang), thứ tự ghép bản (imposition) cho sách ghim/ keo.
  spine      ước lượng độ dày gáy; luôn hỏi nhà in số chính xác theo loại giấy.
  check      kiểm bản thảo: nháy thẳng, ba chấm, hai dấu cách, khoảng trắng trước dấu câu, gạch nối khoảng số,
             số kiểu lẫn (1,250 vs 1.250), chữ in hoa cả đoạn, NFC, đoạn quá dài.
  build      markdown + layout.json -> index.html (+ book.pdf nhờ Edge/ Playwright): bìa, trang tên sách, bản quyền,
             mục lục TỰ ĐIỀN SỐ TRANG (đếm trang theo từng chương), chương bắt đầu trang phải, đầu trang theo chương,
             số trang ngoài lề, ảnh + chú thích, trích dẫn nổi, khung bên, bảng. --preview xuất PNG từng trang
             (cần `pip install pymupdf`, tuỳ chọn).

Chỉ dùng thư viện chuẩn; build --pdf cần Microsoft Edge + `py -m pip install playwright`.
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
PT = 25.4 / 72  # mm / pt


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


def parse_size(s):
    w, h = s.lower().replace("×", "x").split("x")
    return float(w), float(h)


def parse_margins(s):
    v = [float(x) for x in s.split(",")]
    if len(v) == 1:
        v = v * 4
    if len(v) != 4:
        sys.exit("--margins cần 4 số: trên,ngoài,dưới,trong")
    return v


# --------------------------------------------------------------------- grid
def canon_margins(w, h, kind):
    if kind == "vandegraaf":      # trong 1/9 w, trên 1/9 h, ngoài 2/9 w, dưới 2/9 h
        return [h / 9, 2 * w / 9, 2 * h / 9, w / 9]
    if kind == "tschichold":      # 2:3:4:6 theo trong:trên:ngoài:dưới
        u = w / 12
        return [3 * u, 4 * u, 6 * u, 2 * u]
    sys.exit("canon: vandegraaf | tschichold")


def cmd_grid(a):
    w, h = parse_size(a.page)
    m = canon_margins(w, h, a.canon) if a.canon else parse_margins(a.margins or "18,20,22,16")
    top, outer, bottom, inner = m
    tw, th = w - inner - outer, h - top - bottom
    cols, g = a.cols, a.gutter
    cw = (tw - g * (cols - 1)) / cols
    lead_mm = a.leading * PT
    lines = int(th // lead_mm)
    th_snap = lines * lead_mm
    rows = a.rows
    rh = (th_snap - (rows - 1) * lead_mm) / rows if rows > 1 else th_snap
    print(f"Khổ {w:g}x{h:g} mm · lề trên {top:.1f}, ngoài {outer:.1f}, dưới {bottom:.1f}, trong {inner:.1f}")
    print(f"Vùng chữ {tw:.1f} x {th:.1f} mm ({tw / w * 100:.0f}% x {th / h * 100:.0f}% của khổ)")
    print(f"Lưới {cols} cột: cột {cw:.2f} mm, rãnh {g:g} mm · {rows} hàng module cao {rh:.2f} mm")
    print(f"Đường cơ sở {a.leading:g} pt = {lead_mm:.3f} mm · {lines} dòng/ trang → cao vùng chữ khớp lưới {th_snap:.1f} mm (dư {th - th_snap:.1f} mm cho lề dưới)")
    for fs in (9, 10, 10.5, 11, 12):
        cpl = (tw / PT) / (fs * 0.5)
        print(f"  chữ {fs:>4} pt (1 cột): ~{cpl:.0f} ký tự/ dòng {'(hợp lý 45-75)' if 45 <= cpl <= 75 else ('(quá dài)' if cpl > 75 else '(hẹp)')}")
    if cols >= 2:
        print(f"  một cột {cw:.1f} mm ở 10 pt: ~{(cw / PT) / 5:.0f} ký tự/ dòng")
    # SVG hai trang đối diện
    S = 3.0
    W2, H = 2 * w, h
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W2 * S:.0f} {H * S:.0f}" width="{W2 * S:.0f}" height="{H * S:.0f}">',
         f'<rect width="{W2 * S}" height="{H * S}" fill="#fff"/>',
         f'<line x1="{w * S}" y1="0" x2="{w * S}" y2="{H * S}" stroke="#888" stroke-dasharray="6 4"/>']
    for pg in (0, 1):
        x0 = pg * w
        left = x0 + (outer if pg == 0 else inner)
        o.append(f'<rect x="{x0 * S:.1f}" y="0" width="{w * S:.1f}" height="{h * S:.1f}" fill="none" stroke="#bbb"/>')
        o.append(f'<rect x="{left * S:.1f}" y="{top * S:.1f}" width="{tw * S:.1f}" height="{th * S:.1f}" fill="none" stroke="#d6336c" stroke-width="1.2"/>')
        for c in range(cols):
            cx = left + c * (cw + g)
            o.append(f'<rect x="{cx * S:.1f}" y="{top * S:.1f}" width="{cw * S:.1f}" height="{th * S:.1f}" fill="#4dabf7" fill-opacity=".18"/>')
        y = top
        while y <= top + th_snap + 0.01:
            o.append(f'<line x1="{left * S:.1f}" y1="{y * S:.1f}" x2="{(left + tw) * S:.1f}" y2="{y * S:.1f}" stroke="#74c0fc" stroke-width=".5"/>')
            y += lead_mm
    o.append("</svg>")
    out = pathlib.Path(a.out)
    out.write_text("\n".join(o), encoding="utf-8")
    print(f"Đã vẽ lưới hai trang đối diện -> {out}")


# ------------------------------------------------------------------ copyfit
def cmd_copyfit(a):
    w, h = parse_size(a.page)
    top, outer, bottom, inner = parse_margins(a.margins)
    tw, th = w - inner - outer, h - top - bottom
    col_w = (tw - a.gutter * (a.cols - 1)) / a.cols
    cpl = (col_w / PT) / (a.font * a.avg)
    lpp = (th / PT) / a.leading
    chars_page = cpl * lpp * a.cols * a.fill
    chars = a.words * a.cpw
    pages = chars / chars_page
    print(f"Vùng chữ {tw:.1f} x {th:.1f} mm, {a.cols} cột: ~{cpl:.0f} ký tự/ dòng × {lpp:.0f} dòng = ~{chars_page:.0f} ký tự/ trang (đã trừ {int((1 - a.fill) * 100)}% cho đoạn/ tiêu đề)")
    print(f"{a.words:,} chữ ≈ {chars:,.0f} ký tự → ~{pages:.0f} trang chữ (+-10%)".replace(",", "."))
    extra = a.front + a.images
    tot = math.ceil(pages) + extra
    print(f"Cộng {a.front} trang đầu sách + {a.images} trang ảnh/ trống = ~{tot} trang; làm tròn bội 4: {math.ceil(tot / 4) * 4}, bội 8: {math.ceil(tot / 8) * 8}, bội 16: {math.ceil(tot / 16) * 16}")
    print("Ước lượng thô: dàn thử một chương thật để chốt (py layout.py build).")


# ---------------------------------------------------------------- signature
def cmd_signature(a):
    n = a.pages
    if a.type == "saddle":
        tot = math.ceil(n / 4) * 4
        print(f"Sách ghim giữa (saddle stitch): {n} trang → {tot} trang ({tot - n} trang trắng cuối). Giới hạn thực tế ~ 64-80 trang tuỳ giấy.")
        sheets = tot // 4
        print(f"{sheets} tờ gập lồng nhau. Thứ tự ghép bản (mỗi tờ in hai mặt):")
        for k in range(1, sheets + 1):
            print(f"  Tờ {k}: mặt ngoài [{tot - 2 * k + 2} | {2 * k - 1}]   mặt trong [{2 * k} | {tot - 2 * k + 1}]")
        print("Số trang chia 4 là bắt buộc; trang đầu là bìa 1, trang cuối là bìa 4 nếu bìa cùng giấy.")
    else:
        sig = a.sig
        tot = math.ceil(n / sig) * sig
        print(f"Sách vào keo/ khâu chỉ (perfect/ sewn): {n} trang → {tot} trang ({tot - n} trang trắng), {tot // sig} thếp {sig} trang.")
        print("Nhà in chọn thếp 16/ 32 (khổ máy lớn) hoặc 8 trang: hỏi trước để không dư trang trắng. Bù trang trắng ở cuối, hoặc dùng làm trang ghi chú/ giới thiệu sách khác.")
    print("Trang đầu của nội dung luôn là trang phải (lẻ); trang 1 là trang tên sách (hoặc trang nửa tên).")


# -------------------------------------------------------------------- spine
def cmd_spine(a):
    leaf = a.gsm * a.bulk / 1000.0       # mm mỗi tờ (một lá = 2 trang)
    body = a.pages / 2 * leaf
    spine = body + 2 * a.board
    print(f"{a.pages} trang = {a.pages // 2} lá × {leaf:.3f} mm (giấy {a.gsm} gsm, độ xốp {a.bulk}) = {body:.1f} mm ruột")
    print(f"Cộng bìa (2 × {a.board:g} mm) → gáy ≈ {spine:.1f} mm (làm tròn {round(spine * 2) / 2:g} mm)")
    print("ƯỚC LƯỢNG. Độ xốp giấy mỗi loại khác nhau (couche ~0,9-1,0; offset/ bãi bằng ~1,1-1,3; giấy xốp 1,5+). Hỏi nhà in độ dày thật của giấy đã chọn và đặt gáy theo mẫu thử (dummy).")
    print(f"Bìa trải phẳng (ví dụ khổ trang 148x210): rộng = 2×148 + {spine:.1f} + 2×3 (tràn lề) = {2 * 148 + spine + 6:.1f} mm.")


# -------------------------------------------------------------------- check
def cmd_check(a):
    p = pathlib.Path(a.file)
    raw = p.read_text(encoding="utf-8")
    issues = []
    if unicodedata.normalize("NFC", raw) != raw:
        issues.append((0, "Văn bản không ở dạng NFC (dấu tách rời); chuẩn hoá bằng unicodedata.normalize('NFC', ...)"))
    nums_dot, nums_comma = 0, 0
    paras = 0
    for i, line in enumerate(raw.splitlines(), 1):
        t = line.rstrip("\n")
        if re.match(r"^\s*(```|\|)", t) or t.startswith("![") or t.startswith(":::"):
            continue
        if "  " in t.strip() and not t.startswith(("    ", "\t")):
            issues.append((i, "hai dấu cách liền nhau"))
        if '"' in t:
            issues.append((i, 'nháy thẳng " (nên dùng “ ” khi dàn trang; build có smart_quotes)'))
        if "..." in t:
            issues.append((i, "ba dấu chấm '...' → dùng dấu chấm lửng … (một ký tự)"))
        if re.search(r"\s[,.;:!?]", t) and not re.search(r"\s\.\.", t):
            issues.append((i, "khoảng trắng đứng trước dấu câu"))
        if re.search(r"[,.;:!?][^\s\"')\]”’*_\d.,:;!?…—–-]", t) and not re.search(r"https?://|www\.|\w+\.\w+@|\w\.\w", t):
            issues.append((i, "thiếu khoảng trắng sau dấu câu"))
        if re.search(r"\d\s?-\s?\d", t):
            issues.append((i, "khoảng số/ năm viết bằng gạch nối '-': dùng gạch ngang en (–) ví dụ 2020–2024"))
        if re.search(r"\w\s-\s\w", t):
            issues.append((i, "gạch nối có khoảng trắng hai bên ' - ': dùng gạch ngang em/ en (— hoặc –)"))
        if t.strip() and len(t.strip()) > 12 and t.strip() == t.strip().upper() and re.search(r"[A-ZÀ-Ỹ]{4}", t) and not t.startswith("#"):
            issues.append((i, "cả đoạn VIẾT HOA: khó đọc, đổi sang chữ thường và dùng kiểu chữ để nhấn"))
        nums_dot += len(re.findall(r"\b\d{1,3}(?:\.\d{3})+\b", t))
        nums_comma += len(re.findall(r"\b\d{1,3}(?:,\d{3})+\b", t))
        if t.strip() and not t.startswith(("#", ">", "-", "*", "|", "!", ":")):
            paras += 1
            if len(t.split()) > 220:
                issues.append((i, f"đoạn {len(t.split())} chữ: dài; ngắt đoạn"))
    if nums_dot and nums_comma:
        issues.append((0, f"số viết lẫn kiểu: {nums_dot} chỗ 1.250.000 và {nums_comma} chỗ 1,250,000; chọn một (tiếng Việt: dấu chấm hàng nghìn, dấu phẩy thập phân)"))
    for ln, msg in issues:
        print((f"dòng {ln}: " if ln else "") + msg)
    words = len(re.findall(r"\w+", raw, flags=re.U))
    print(f"\n{words:,} chữ · {paras} đoạn · {len(issues)} điểm cần xem".replace(",", "."))
    sys.exit(1 if issues else 0)


# -------------------------------------------------------------------- build
def esc(s):
    return html.escape(s, quote=False)


def smart(s, on=True):
    if not on:
        return s
    s = s.replace("...", "…").replace(" -- ", " – ").replace("--", "–")
    s = re.sub(r'(^|[\s(\[—–])"', lambda m: m.group(1) + "“", s)
    s = s.replace('"', "”")
    s = re.sub(r"(\w)'(\w)", "\\1’\\2", s)
    return s


def inline(s, sq):
    s = unicodedata.normalize("NFC", s)
    s = smart(esc(s), sq)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(?<![\w*])\*(.+?)\*(?![\w*])", r"<i>\1</i>", s)
    s = re.sub(r"(?<![\w_])_(.+?)_(?![\w_])", r"<i>\1</i>", s)
    s = re.sub(r"`(.+?)`", r"<code>\1</code>", s)
    s = re.sub(r"\[(.+?)\]\((.+?)\)", r"\1", s)
    return s


def parse_md(text, base, out_dir, sq):
    """Trả về danh sách chương: {title, id, html}. Mọi nội dung trước '# ' đầu tiên bị bỏ qua."""
    chapters, cur = [], None
    lines = text.replace("\r\n", "\n").split("\n")
    i = 0
    para = []
    lst = None

    def flush_para():
        nonlocal para
        if para:
            cur["html"].append("<p>" + inline(" ".join(para), sq) + "</p>")
            para = []

    def flush_list():
        nonlocal lst
        if lst:
            tag = lst[0]
            cur["html"].append(f"<{tag}>" + "".join(f"<li>{inline(x, sq)}</li>" for x in lst[1]) + f"</{tag}>")
            lst = None

    while i < len(lines):
        ln = lines[i]
        s = ln.strip()
        m = re.match(r"^(#{1,3})\s+(.*)$", s)
        if m:
            if cur is not None:
                flush_para(); flush_list()
            lvl, title = len(m.group(1)), m.group(2).strip()
            if lvl == 1:
                cur = {"title": title, "id": f"ch{len(chapters) + 1}", "html": [], "kicker": ""}
                chapters.append(cur)
            elif cur is not None:
                cur["html"].append(f"<h{lvl}>{inline(title, sq)}</h{lvl}>")
            i += 1
            continue
        if cur is None:
            i += 1
            continue
        if not s:
            flush_para(); flush_list()
            i += 1
            continue
        if s == "---" or s == "***":
            flush_para(); flush_list()
            cur["html"].append('<p class="scene">· · ·</p>')
        elif s.startswith("> "):
            flush_para(); flush_list()
            q = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                q.append(lines[i].strip()[1:].strip())
                i += 1
            by = ""
            if q and q[-1].startswith("—"):
                by = f'<footer>{inline(q.pop(), sq)}</footer>'
            cur["html"].append("<blockquote>" + "".join(f"<p>{inline(x, sq)}</p>" for x in q if x) + by + "</blockquote>")
            continue
        elif re.match(r"^[-*]\s+", s):
            flush_para()
            if not lst or lst[0] != "ul":
                flush_list(); lst = ("ul", [])
            lst[1].append(re.sub(r"^[-*]\s+", "", s))
        elif re.match(r"^\d+[.)]\s+", s):
            flush_para()
            if not lst or lst[0] != "ol":
                flush_list(); lst = ("ol", [])
            lst[1].append(re.sub(r"^\d+[.)]\s+", "", s))
        elif s.startswith("!["):
            flush_para(); flush_list()
            mm = re.match(r"^!\[(.*?)\]\((.*?)\)(?:\{(\w+)\})?$", s)
            if mm:
                cap, src, cls = mm.group(1), mm.group(2), mm.group(3) or ""
                p = (base / src)
                if p.exists():
                    (out_dir / "images").mkdir(parents=True, exist_ok=True)
                    shutil.copy2(p, out_dir / "images" / p.name)
                    img = f'<img src="images/{p.name}" alt="{html.escape(cap)}">'
                else:
                    img = f'<div class="ph">[không thấy ảnh: {esc(src)}]</div>'
                cur["html"].append(f'<figure class="{cls}">{img}' + (f"<figcaption>{inline(cap, sq)}</figcaption>" if cap else "") + "</figure>")
        elif s.startswith(":::pull"):
            flush_para(); flush_list()
            cur["html"].append(f'<aside class="pull">{inline(s[7:].strip(), sq)}</aside>')
        elif s.startswith(":::box"):
            flush_para(); flush_list()
            title = s[6:].strip()
            body = []
            i += 1
            while i < len(lines) and lines[i].strip() != ":::":
                body.append(lines[i].strip())
                i += 1
            ps = [x for x in " ".join(body).split("  ") if x]
            txt = " ".join(body)
            cur["html"].append(f'<aside class="box"><h4>{inline(title, sq)}</h4><p>{inline(txt, sq)}</p></aside>')
        elif s.startswith("|"):
            flush_para(); flush_list()
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            rows = [r for r in rows if not all(re.match(r"^:?-+:?$", c) for c in r)]
            t = "<table><thead><tr>" + "".join(f"<th>{inline(c, sq)}</th>" for c in rows[0]) + "</tr></thead><tbody>"
            for r in rows[1:]:
                t += "<tr>" + "".join(f"<td>{inline(c, sq)}</td>" for c in r) + "</tr>"
            cur["html"].append(t + "</tbody></table>")
            continue
        else:
            para.append(s)
        i += 1
    if cur is not None:
        flush_para(); flush_list()
    return chapters


STYLE_DEFAULTS = {
    "book": dict(font_size=10.5, leading=15.5, columns=1, body="Lora", head="Playfair Display", justify=False, indent=True),
    "magazine": dict(font_size=9.5, leading=14, columns=2, body="Lora", head="Playfair Display", justify=False, indent=False),
    "report": dict(font_size=10, leading=15, columns=1, body="Be Vietnam Pro", head="Be Vietnam Pro", justify=False, indent=False),
}


def build_css(cfg, chapters):
    st = cfg.get("style", "book")
    d = dict(STYLE_DEFAULTS[st])
    for k in d:
        if k in cfg:
            d[k] = cfg[k]
    w, h = parse_size(cfg.get("page", "148x210"))
    top, outer, bottom, inner = parse_margins(",".join(str(x) for x in cfg.get("margins", [20, 22, 24, 18])))
    accent = cfg.get("accent", "#9C4F1E")
    ink = cfg.get("ink", "#1f1b16")
    gap = cfg.get("column_gap", 6)
    head_font = f"'{d['head']}',Georgia,serif" if d["head"] != "Be Vietnam Pro" else "'Be Vietnam Pro','Segoe UI',Arial,sans-serif"
    body_font = f"'{d['body']}',Georgia,'Times New Roman',serif" if d["body"] != "Be Vietnam Pro" else "'Be Vietnam Pro','Segoe UI',Arial,sans-serif"
    book_title = cfg.get("title", "")
    opener = opener_mode(cfg)
    folio_pos = cfg.get("folio", "outer")
    run = cfg.get("running_head", True)

    def q(s):
        return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'

    css = [f"""
@page{{size:{w}mm {h}mm;margin:{top}mm {outer}mm {bottom}mm {inner}mm}}
@page:right{{margin:{top}mm {outer}mm {bottom}mm {inner}mm}}
@page:left{{margin:{top}mm {inner}mm {bottom}mm {outer}mm}}
@page cover{{margin:0;@top-left{{content:none}}@top-right{{content:none}}@bottom-left{{content:none}}@bottom-right{{content:none}}@bottom-center{{content:none}}}}
@page front{{margin:{top}mm {outer}mm {bottom}mm {inner}mm}}
@page front:left{{margin:{top}mm {inner}mm {bottom}mm {outer}mm}}
"""]
    folio_font = f"font:8.5pt {body_font};color:#6a6258"
    for c in chapters:
        n = c["id"]
        parts = [f"@page {n}{{"]
        if folio_pos == "center":
            parts.append(f"@bottom-center{{content:counter(page);{folio_font}}}")
        else:
            parts.append(f"@bottom-right{{content:counter(page);{folio_font}}}")
        parts.append("}")
        if folio_pos != "center":
            parts.append(f"@page {n}:left{{@bottom-right{{content:none}}@bottom-left{{content:counter(page);{folio_font}}}"
                         + (f"@top-left{{content:{q(book_title)};font:italic 8.5pt {body_font};color:#6a6258}}" if run else "") + "}")
            parts.append(f"@page {n}:right{{" + (f"@top-right{{content:{q(c['title'])};font:italic 8.5pt {body_font};color:#6a6258}}" if run else "") + "}")
        css.append("".join(parts))
    fs, lead = d["font_size"], d["leading"]
    ind = "1.4em" if d["indent"] else "0"
    ptag = "margin:0;text-indent:%s" % ind if d["indent"] else "margin:0 0 %.1fpt" % (lead * 0.5)
    css.append(f"""
:root{{--fs:{fs}pt;--lead:{lead}pt;--accent:{accent};--ink:{ink};--body:{body_font};--head:{head_font}}}
*{{box-sizing:border-box}}
html{{font-family:var(--body);font-size:var(--fs);line-height:var(--lead);color:var(--ink);hyphens:none;-webkit-font-smoothing:antialiased;
  font-kerning:normal;font-variant-ligatures:common-ligatures;widows:2;orphans:2}}
body{{margin:0}}
.cover{{page:cover;width:{w}mm;height:{h}mm;margin:0;padding:{top + 8}mm {outer + 4}mm;background:{accent};color:#fff;display:flex;flex-direction:column;justify-content:space-between;break-after:page;overflow:hidden}}
.cover .t{{font-family:var(--head);font-weight:500;font-size:34pt;line-height:1.18;padding-top:.06em;text-wrap:balance}}
.cover .s{{font-size:13pt;line-height:1.45;margin-top:8mm;opacity:.95}}
.cover .a{{font-size:12pt;letter-spacing:.14em;text-transform:uppercase}}
.front{{page:front;break-before:page}}
.titlepage{{text-align:center;padding-top:{h * 0.22:.0f}mm}}
.titlepage h1{{font:500 28pt/1.2 var(--head);margin:0 0 6mm;padding-top:.06em}}
.titlepage p{{margin:0;text-indent:0}}.titlepage .a{{margin-top:14mm;font-size:13pt;letter-spacing:.1em}}
.colophon{{font-size:8.5pt;line-height:12.5pt;color:#4a443c;padding-top:{h * 0.55:.0f}mm}}.colophon p{{margin:0 0 3pt;text-indent:0}}
.toc h2{{font:500 20pt/1.2 var(--head);margin:0 0 10mm;padding-top:.06em}}
.toc ol{{list-style:none;margin:0;padding:0}}
.toc li{{display:flex;align-items:baseline;gap:6px;margin:0 0 7pt;font-size:11pt;line-height:1.35}}
.toc li .dots{{flex:1;border-bottom:1px dotted #8a8175;transform:translateY(-3px)}}.toc li b{{font-weight:500}}
.chapter,.chapter-open,.blank{{break-before:page}}
.blank span{{display:block;height:1px}}
.chapter-open{{display:flex;flex-direction:column;justify-content:center;height:{h - top - bottom - 2:.0f}mm;text-align:center}}
.chapter-open h1{{font:500 30pt/1.2 var(--head);margin:0;padding-top:.06em;text-wrap:balance}}
.chapter-open h1::before{{content:attr(data-n);display:block;font:500 11pt/1 var(--body);letter-spacing:.2em;text-transform:uppercase;color:var(--accent);margin-bottom:16pt}}
.chapter-open h1::after{{content:"";display:block;width:14mm;height:1.5pt;background:var(--accent);margin:{lead * 1.2:.0f}pt auto 0}}
.chapter>h1{{font:500 {26 if st != 'magazine' else 34}pt/1.18 var(--head);margin:{h * 0.12:.0f}mm 0 {lead * 2}pt;padding-top:.06em;text-wrap:balance;{'column-span:all' if d['columns'] > 1 else ''}}}
.chapter>h1::before{{content:attr(data-n);display:block;font:500 11pt/1 var(--body);letter-spacing:.2em;text-transform:uppercase;color:var(--accent);margin-bottom:12pt}}
h2{{font:500 14pt/{lead * 1.25:.1f}pt var(--head);margin:{lead * 1.5}pt 0 {lead * 0.5}pt;break-after:avoid;{'color:var(--accent);' if st == 'report' else ''}}}
h3{{font:500 {fs}pt/{lead}pt var(--body);font-style:italic;margin:{lead}pt 0 0;break-after:avoid}}
{'.chapter-body{column-count:%d;column-gap:%smm}' % (d['columns'], gap) if d['columns'] > 1 else ''}
p{{{ptag};{'text-align:justify;' if d['justify'] else ''}text-wrap:pretty}}
h1+p,h2+p,h3+p,.scene+p,blockquote+p,figure+p,.chapter>h1+p,.chapter.text>p:first-child{{text-indent:0}}
.chapter>h1+p::first-letter,.chapter.text>p:first-child::first-letter{{{'' if not cfg.get('dropcap', st == 'book') else f'font:500 {lead * 3 - 4:.0f}pt/{lead * 2.6:.0f}pt var(--head);float:left;margin:2pt 6pt 0 0;color:var(--accent)'}}}
ul,ol{{margin:0 0 {lead * 0.5}pt;padding-left:1.4em}}li{{margin:0 0 3pt}}
blockquote{{margin:{lead * 0.6}pt {inner * 0.5}mm {lead * 0.6}pt {inner * 0.6}mm;font-style:italic;break-inside:avoid}}
blockquote p{{text-indent:0;margin:0 0 4pt}}blockquote footer{{font-style:normal;font-size:.9em;color:#6a6258;margin-top:3pt}}
.scene{{text-align:center;text-indent:0;margin:{lead * 0.6}pt 0;color:var(--accent);letter-spacing:.3em}}
.pull{{font:500 15pt/1.35 var(--head);color:var(--accent);margin:{lead}pt 0;padding:{lead * 0.7}pt 0;border-top:1.5pt solid var(--accent);border-bottom:1.5pt solid var(--accent);break-inside:avoid;{'column-span:all;' if d['columns'] > 1 else ''}}}
.box{{background:#f3ece1;border-left:3pt solid var(--accent);padding:{lead * 0.6}pt {lead * 0.8}pt;margin:{lead * 0.6}pt 0;break-inside:avoid;font-size:.95em;line-height:{lead * 0.93:.1f}pt}}
.box h4{{font:500 11pt/1.3 var(--head);margin:0 0 4pt;color:var(--accent)}}.box p{{margin:0;text-indent:0}}
figure{{margin:{lead * 0.8}pt 0;break-inside:avoid;text-align:left}}
figure img{{display:block;width:100%;max-height:{h * 0.42:.0f}mm;object-fit:cover}}
figure.wide img{{max-height:{h * 0.6:.0f}mm}}figure.small img{{width:60%;max-height:{h * 0.3:.0f}mm}}
figcaption{{font-size:8.5pt;line-height:11.5pt;color:#6a6258;margin-top:4pt;text-indent:0}}
.ph{{height:40mm;background:#eee;display:grid;place-items:center;color:#777;font-size:9pt}}
table{{width:100%;border-collapse:collapse;margin:{lead * 0.6}pt 0;font-size:.92em;break-inside:avoid;font-variant-numeric:tabular-nums}}
th{{text-align:left;font-weight:500;border-bottom:1.2pt solid var(--ink);padding:3pt 6pt 3pt 0}}td{{border-bottom:.5pt solid #cfc6b8;padding:3pt 6pt 3pt 0}}
code{{font-family:Consolas,monospace;font-size:.9em}}
""")
    return "\n".join(css)


def opener_mode(cfg):
    """'page': tựa chương một trang riêng (đầu trang chạy theo chương gọn gàng); 'inline': tựa và chữ chung trang.
    Chromium chưa hỗ trợ :first theo từng nhóm trang nên 'inline' sẽ có đầu trang/ số trang trên trang mở chương."""
    m = cfg.get("opener")
    if m in ("page", "inline"):
        return m
    return "page" if (cfg.get("style", "book") == "book" and cfg.get("running_head", True)) else "inline"


def page_doc(cfg, chapters, css, parts, toc_nums=None, blanks=()):
    """parts: iterable trong {'cover','front','ch:<i>'}"""
    sq = cfg.get("smart_quotes", True)
    title = unicodedata.normalize("NFC", cfg.get("title", ""))
    body = []
    if "cover" in parts and cfg.get("cover", True):
        body.append(f'<section class="cover"><div><div class="t">{esc(title)}</div>'
                    + (f'<div class="s">{esc(cfg["subtitle"])}</div>' if cfg.get("subtitle") else "") + f'</div><div class="a">{esc(cfg.get("author", ""))}</div></section>')
    if "front" in parts:
        body.append(f'<section class="front titlepage"><h1>{esc(title)}</h1>'
                    + (f'<p>{esc(cfg["subtitle"])}</p>' if cfg.get("subtitle") else "")
                    + f'<p class="a">{esc(cfg.get("author", ""))}</p></section>')
        col = cfg.get("colophon")
        if col is None:
            col = [f"© {cfg.get('year', '')} {cfg.get('author', '')}".strip(), "Mọi quyền được bảo lưu."]
        body.append('<section class="front colophon">' + "".join(f"<p>{esc(c)}</p>" for c in col) + "</section>")
        if cfg.get("toc", True) and chapters:
            lis = ""
            for k, c in enumerate(chapters):
                num = (toc_nums or {}).get(k, "")
                lis += f'<li><span><b>{k + 1:02d}</b> &nbsp;{esc(c["title"])}</span><span class="dots"></span><span>{num}</span></li>'
            body.append(f'<section class="front toc"><h2>{esc(cfg.get("toc_title", "Mục lục"))}</h2><ol>{lis}</ol></section>')
    opener = opener_mode(cfg)
    for k, c in enumerate(chapters):
        if f"ch:{k}" in parts:
            if k in blanks:
                body.append('<section class="blank" style="page:blankpg"><span>&#8203;</span></section>')
            inner = "".join(c["html"])
            if cfg.get("style") == "magazine":
                inner = f'<div class="chapter-body">{inner}</div>'
            label = f'{cfg.get("chapter_label", "Chương")} {k + 1}'
            if opener == "page":
                body.append(f'<section class="chapter-open" style="page:blankpg"><h1 data-n="{label}">{esc(c["title"])}</h1></section>')
                body.append(f'<section class="chapter text" style="page:{c["id"]}">{inner}</section>')
            else:
                body.append(f'<section class="chapter" style="page:{c["id"]}"><h1 data-n="{label}">{esc(c["title"])}</h1>{inner}</section>')
    fonts = '<link rel="stylesheet" href="fonts/fonts.css">'
    return (f'<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><title>{esc(title)}</title>{fonts}<style>{css}</style></head>'
            f"<body>{''.join(body)}</body></html>")


def count_pages(pdf_path):
    return len(re.findall(rb"/Type\s*/Page[^s]", pathlib.Path(pdf_path).read_bytes()))


def cmd_build(a):
    cfgp = pathlib.Path(a.config)
    cfg = json.loads(cfgp.read_text(encoding="utf-8"))
    base = cfgp.parent
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    shutil.copytree(ASSETS / "fonts", out / "fonts", dirs_exist_ok=True)
    md = (base / cfg.get("source", "book.md")).read_text(encoding="utf-8")
    chapters = parse_md(md, base, out, cfg.get("smart_quotes", True))
    if not chapters:
        sys.exit("Không có chương nào: bản thảo cần ít nhất một dòng '# Tên chương'")
    css = build_css(cfg, chapters)
    n = len(chapters)
    all_parts = ["cover", "front"] + [f"ch:{k}" for k in range(n)]
    toc_nums, blanks = {}, set()
    if a.pdf:
        from playwright.sync_api import sync_playwright
        import tempfile
        with sync_playwright() as p:
            b = _launch_browser(p, args=["--allow-file-access-from-files"])

            def render(parts, path, nums=None, blanks=()):
                (out / "_tmp.html").write_text(page_doc(cfg, chapters, css, parts, nums, blanks), encoding="utf-8")
                pg = b.new_page()
                pg.goto((out / "_tmp.html").as_uri())
                pg.evaluate("document.fonts.ready")
                pg.wait_for_timeout(300)
                pg.pdf(path=str(path), prefer_css_page_size=True, print_background=True)
                pg.close()
                return count_pages(path)

            tmp = out / "_count.pdf"
            front_n = render(["front"], tmp, {k: "00" for k in range(n)})
            front_body = front_n
            cover_n = 0
            lens = [render([f"ch:{k}"], tmp) for k in range(n)]
            # trang PDF bắt đầu mỗi chương; chương mở ở trang phải (lẻ) nếu recto, chèn trang trắng khi cần
            recto = cfg.get("chapter_start", "recto") == "recto"
            pos = front_n + 1
            starts, blanks = [], set()
            if cfg.get("opener_sides", True) is False:
                recto = False
            for k, L in enumerate(lens):
                if recto and pos % 2 == 0:
                    blanks.add(k)
                    pos += 1
                starts.append(pos)
                pos += L
            toc_nums = {k: str(sp) for k, sp in enumerate(starts)}
            final = out / "book.pdf"
            total = render(["front"] + [f"ch:{k}" for k in range(n)], final, toc_nums, blanks)
            cover_pdf = None
            if cfg.get("cover", True):
                cover_pdf = out / "cover.pdf"
                render(["cover"], cover_pdf)
            b.close()
        (out / "_tmp.html").unlink(missing_ok=True)
        (out / "_count.pdf").unlink(missing_ok=True)
        expect = pos - 1
        print(f"PDF ruột: {final} · {total} trang (đầu sách {front_body} + {n} chương: {', '.join(str(x) for x in lens)} trang)")
        if cover_pdf:
            print(f"Bìa (mặt trước, 1 trang): {cover_pdf}. Bìa in thật cần bìa trải phẳng có gáy: py layout.py spine ...")
        if total != expect:
            print(f"CẢNH BÁO: tổng trang {total} khác dự tính {expect}; số trang trong mục lục có thể lệch, kiểm lại.")
        print("Số trang in = thứ tự trang trong PDF ruột (trang tên sách là trang 1); trang đầu sách và trang mở chương không in số.")
        pages_note = total
        if cfg.get("print_note", True):
            if total % 4:
                print(f"Số trang {total} không chia hết 4: thêm {4 - total % 4} trang trắng/ nội dung nếu đóng ghim/ keo (py layout.py signature --pages {total}).")
    (out / "index.html").write_text(page_doc(cfg, chapters, css, all_parts, toc_nums, blanks if a.pdf else ()), encoding="utf-8")
    print(f"HTML: {out / 'index.html'} ({n} chương, kiểu {cfg.get('style', 'book')}, khổ {cfg.get('page', '148x210')})")
    if a.pdf and a.preview:
        try:
            import pymupdf
        except ImportError:
            print("Chưa có pymupdf: py -m pip install pymupdf (tuỳ chọn, chỉ để xuất ảnh xem thử)")
        else:
            d = pymupdf.open(str(out / "book.pdf"))
            pv = out / "preview"
            pv.mkdir(exist_ok=True)
            for i, pgx in enumerate(d, 1):
                pgx.get_pixmap(dpi=a.dpi).save(str(pv / f"p{i:03d}.png"))
            print(f"Ảnh xem thử: {pv}/p001.png ... p{len(d):03d}.png")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    g = sp.add_parser("grid")
    g.add_argument("--page", default="148x210")
    g.add_argument("--margins")
    g.add_argument("--canon")
    g.add_argument("--cols", type=int, default=6)
    g.add_argument("--rows", type=int, default=1)
    g.add_argument("--gutter", type=float, default=4)
    g.add_argument("--leading", type=float, default=15)
    g.add_argument("--out", default="grid.svg")
    g.set_defaults(fn=cmd_grid)
    c = sp.add_parser("copyfit")
    c.add_argument("--words", type=int, required=True)
    c.add_argument("--page", default="148x210")
    c.add_argument("--margins", default="20,22,24,18")
    c.add_argument("--font", type=float, default=10.5)
    c.add_argument("--leading", type=float, default=15.5)
    c.add_argument("--cols", type=int, default=1)
    c.add_argument("--gutter", type=float, default=6)
    c.add_argument("--avg", type=float, default=0.5, help="độ rộng ký tự trung bình theo em (serif 0,48-0,52)")
    c.add_argument("--cpw", type=float, default=5.0, help="ký tự mỗi chữ tiếng Việt kể cả khoảng trắng")
    c.add_argument("--fill", type=float, default=0.88)
    c.add_argument("--front", type=int, default=6)
    c.add_argument("--images", type=int, default=0)
    c.set_defaults(fn=cmd_copyfit)
    s = sp.add_parser("signature")
    s.add_argument("--pages", type=int, required=True)
    s.add_argument("--type", default="saddle", choices=["saddle", "perfect"])
    s.add_argument("--sig", type=int, default=16)
    s.set_defaults(fn=cmd_signature)
    t = sp.add_parser("spine")
    t.add_argument("--pages", type=int, required=True)
    t.add_argument("--gsm", type=float, default=80)
    t.add_argument("--bulk", type=float, default=1.25)
    t.add_argument("--board", type=float, default=2.0, help="độ dày mỗi bìa (mm)")
    t.set_defaults(fn=cmd_spine)
    k = sp.add_parser("check")
    k.add_argument("file")
    k.set_defaults(fn=cmd_check)
    b = sp.add_parser("build")
    b.add_argument("config")
    b.add_argument("--out", default="book")
    b.add_argument("--pdf", action="store_true")
    b.add_argument("--preview", action="store_true")
    b.add_argument("--dpi", type=int, default=60)
    b.set_defaults(fn=cmd_build)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
