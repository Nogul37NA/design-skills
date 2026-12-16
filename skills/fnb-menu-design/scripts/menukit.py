"""menukit.py - dựng và kiểm thực đơn (nhà hàng, quán cà phê, trà sữa, bar) từ một spec JSON.
Chỉ thư viện chuẩn; xuất PDF/ PNG cần Microsoft Edge + `py -m pip install playwright`.

  py menukit.py build menu.json --out out [--png]
        # print/<name>.pdf  (A4, A3, A5, DL, A4 ngang; nhiều cột; tự co chữ cho vừa số trang mong muốn)
        # mobile/index.html (thực đơn điện thoại cho mã QR: thanh mục dính, chữ lớn, món hết hàng)
        # board/board.png   (bảng thực đơn màn hình 1920x1080, tự co chữ cho vừa)
  py menukit.py check menu.json
        # lint: thiếu giá/ tên, giá lẻ, số món mỗi mục, mô tả dài, nhấn quá nhiều món, song ngữ thiếu,
        #       mã dị ứng lạ, thiếu ghi chú thuế/ phí phục vụ/ dị ứng, NFC, tương phản
  py menukit.py engineer menu.json
        # phân tích thực đơn theo mục từ `cost` (giá vốn) và `sold` (số bán): % giá vốn, lãi gộp,
        # xếp nhóm Ngôi sao/ Ngựa thồ/ Câu đố/ Yếu và gợi ý

Mã thoát: 1 nếu có LỖI.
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
esc = html.escape

FORMATS = {"a4": (210, 297, 2), "a3": (297, 420, 3), "a5": (148, 210, 1), "dl": (99, 210, 1), "a4l": (297, 210, 3)}
BRAND = {"bg": "#FBF7EF", "text": "#26221C", "muted": "#6B6257", "accent": "#8A3B1F", "line": "#D8CFC0",
         "font": "Be Vietnam Pro", "heading_font": "Playfair Display"}
TAGS = {"chay": ("Chay", "Vegetarian"), "thuan-chay": ("Thuần chay", "Vegan"), "cay": ("Cay", "Spicy"),
        "moi": ("Mới", "New"), "ban-chay": ("Bán chạy", "Bestseller"), "dac-biet": ("Đặc biệt", "Signature"),
        "khong-gluten": ("Không gluten", "Gluten-free"), "co-con": ("Có cồn", "Alcohol")}
ALLERGENS = [("gluten", "Ngũ cốc chứa gluten", "Gluten"), ("giap-xac", "Giáp xác (tôm, cua)", "Crustaceans"),
             ("trung", "Trứng", "Eggs"), ("ca", "Cá", "Fish"), ("dau-phong", "Đậu phộng (lạc)", "Peanuts"),
             ("dau-nanh", "Đậu nành", "Soy"), ("sua", "Sữa", "Milk"), ("hat", "Hạt cây (điều, hạnh nhân…)", "Tree nuts"),
             ("can-tay", "Cần tây", "Celery"), ("mu-tat", "Mù tạt", "Mustard"), ("me", "Mè (vừng)", "Sesame"),
             ("sulfite", "Sulfite", "Sulphites"), ("lupin", "Đậu lupin", "Lupin"), ("nhuyen-the", "Nhuyễn thể (nghêu, mực)", "Molluscs")]
A_IDX = {a[0]: i + 1 for i, a in enumerate(ALLERGENS)}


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
    s = f"{x:,.{d}f}".replace(",", "§").replace(".", ",").replace("§", ".")
    if d and "," in s:
        s = s.rstrip("0").rstrip(",")
    return s


class Menu:
    def __init__(self, spec):
        self.s = spec
        self.b = dict(BRAND)
        self.b.update(spec.get("brand", {}))
        self.langs = spec.get("lang") or ["vi"]
        if isinstance(self.langs, str):
            self.langs = [self.langs]
        self.en = "en" in self.langs
        self.style = spec.get("price_style", "short")
        self.cur = spec.get("currency", "VND")
        self.fmt = spec.get("format", "a4") if spec.get("format", "a4") in FORMATS else "a4"
        self.w, self.h, dc = FORMATS[self.fmt]
        self.cols = int(spec.get("columns", dc))
        self.margin = float(spec.get("margin_mm", 12 if self.fmt in ("a5", "dl") else 15))
        self.bleed = float(spec.get("bleed_mm", 0))
        self.used_allergens = sorted({A_IDX[a] for sec in spec.get("sections", []) for it in sec.get("items", [])
                                      for a in it.get("allergens", []) if a in A_IDX})

    # --- giá ---
    def price(self, p):
        if p is None:
            return ""
        if isinstance(p, str):
            return esc(p)
        if self.cur != "VND":
            return vn(p, 2)
        if self.style == "full":
            return vn(p)
        k = p / 1000
        s = vn(k, 0 if k == int(k) else 1)
        return s + "K" if self.style == "k" else s

    def price_note(self):
        if self.cur == "VND" and self.style in ("short", "k"):
            return "Giá tính bằng nghìn đồng." + (" Prices in thousand VND." if self.en else "")
        if self.cur == "VND":
            return "Giá tính bằng đồng." + (" Prices in VND." if self.en else "")
        return f"Giá tính bằng {self.cur}."

    # --- khối dùng chung ---
    def tags(self, it):
        out = ""
        for t in it.get("tags", []):
            if t in TAGS:
                cls = "tag hot" if t in ("moi", "ban-chay", "dac-biet") else "tag"
                out += f"<span class='{cls}'>{TAGS[t][0]}</span>"
        return out

    def item(self, it, sec, mode):
        sizes = sec.get("sizes")
        name = esc(it.get("name", ""))
        al = ""
        if mode == "print":
            nums = sorted(A_IDX[a] for a in it.get("allergens", []) if a in A_IDX)
            if nums:
                al = "<sup>" + ",".join(str(n) for n in nums) + "</sup>"
        if sizes:
            ps = list(it.get("prices", []))
            pr = "".join(f"<span class='pc'>{self.price(p)}</span>" for p in ps)
        elif it.get("prices"):
            pr = "<span class='pv'>" + " · ".join(f"<i>{esc(str(v.get('label', '')))}</i> {self.price(v.get('price'))}"
                                                  for v in it["prices"]) + "</span>"
        else:
            pr = f"<span class='p1'>{self.price(it.get('price', it.get('price_text')))}</span>"
        en = f"<p class='en'>{esc(it['name_en'])}</p>" if self.en and it.get("name_en") else ""
        desc = f"<p class='desc'>{esc(it['desc'])}</p>" if it.get("desc") and not (mode == "board" and not self.s.get("board_desc")) else ""
        if mode == "mobile" and self.en and it.get("desc_en"):
            desc += f"<p class='desc en2'>{esc(it['desc_en'])}</p>"
        alm = ""
        if mode == "mobile" and it.get("allergens"):
            names = [ALLERGENS[A_IDX[a] - 1][1].split(" (")[0].lower() for a in it["allergens"] if a in A_IDX]
            if names:
                alm = f"<p class='al'>Dị ứng: {esc(', '.join(names))}</p>"
        cls = "item" + (" feat" if it.get("featured") else "") + (" out" if it.get("sold_out") else "")
        out = "<span class='so'>Tạm hết</span>" if it.get("sold_out") and mode == "mobile" else ""
        lead = "<span class='lead'></span>" if self.s.get("leaders") and mode == "print" and not sizes else ""
        return (f"<div class='{cls}'><div class='row'><span class='nm'>{name}{al}{self.tags(it)}{out}</span>{lead}"
                f"<span class='pr'>{pr}</span></div>{en}{desc}{alm}</div>")

    def section(self, sec, i, mode):
        en = f"<span class='ten'>{esc(sec['title_en'])}</span>" if self.en and sec.get("title_en") else ""
        sz = ""
        if sec.get("sizes"):
            sz = "<div class='sizes'>" + "".join(f"<span class='pc'>{esc(str(x))}</span>" for x in sec["sizes"]) + "</div>"
        note = f"<p class='snote'>{esc(sec['note'])}</p>" if sec.get("note") else ""
        items = "".join(self.item(it, sec, mode) for it in sec.get("items", []))
        brk = " brk-" + sec["break_before"] if sec.get("break_before") in ("column", "page") and mode != "mobile" else ""
        return (f"<section class='sec{brk}' id='s{i}'><div class='shead'><h2>{esc(sec.get('title', ''))}{en}</h2>{sz}</div>"
                f"{note}{items}</section>")

    def legend(self):
        if not self.used_allergens:
            return ""
        parts = [f"<b>{n}</b> {esc(ALLERGENS[n - 1][1])}" for n in self.used_allergens]
        return "<p class='legend'>Chất gây dị ứng: " + " · ".join(parts) + "</p>"

    def notes(self):
        ns = [self.price_note()] + [str(n) for n in self.s.get("notes", [])]
        return "".join(f"<p>{esc(n)}</p>" for n in ns)

    def venue_line(self):
        v = self.s.get("venue", {})
        bits = [v.get("address"), v.get("phone"), v.get("hours"), ("Wi-Fi: " + v["wifi"]) if v.get("wifi") else None]
        return " · ".join(esc(x) for x in bits if x)

    def mast(self):
        v = self.s.get("venue", {})
        logo = f"<img class='logo' src='{esc(v['logo'])}' alt='{esc(v.get('name', ''))}'>" if v.get("logo") else \
            f"<p class='vname'>{esc(v.get('name', ''))}</p>"
        tg = f"<p class='tagline'>{esc(v['tagline'])}</p>" if v.get("tagline") else ""
        ti = f"<p class='mtitle'>{esc(self.s['title'])}</p>" if self.s.get("title") else ""
        return f"<header class='mast'>{logo}{tg}{ti}</header>"

    def base_css(self):
        b = self.b
        return f"""
* {{ box-sizing: border-box; }}
html {{ background: {b['bg']}; color: {b['text']}; font-family: '{b['font']}', Arial, sans-serif;
  -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
body {{ margin: 0; line-height: 1.4; }}
p {{ margin: 0; }}
h2 {{ font-family: '{b['heading_font']}', Georgia, serif; font-weight: 500; margin: 0; color: {b['accent']}; }}
.ten {{ font-family: '{b['font']}', Arial, sans-serif; font-size: 0.5em; letter-spacing: 0.12em; text-transform: uppercase;
  color: {b['muted']}; margin-left: 0.8em; font-weight: 400; }}
.shead {{ display: flex; justify-content: space-between; align-items: flex-end; border-bottom: 1px solid {b['line']};
  padding-bottom: 0.35em; margin-bottom: 0.7em; }}
.sizes, .pr {{ display: flex; flex: none; }}
.pc {{ display: inline-block; width: 2.9em; text-align: right; }}
.sizes .pc {{ font-size: 0.72em; color: {b['muted']}; letter-spacing: 0.06em; width: 4.03em; }}
.snote {{ font-size: 0.8em; color: {b['muted']}; font-style: italic; margin: -0.3em 0 0.7em; }}
.item {{ break-inside: avoid; margin-bottom: 0.75em; }}
.row {{ display: flex; align-items: baseline; gap: 0.6em; }}
.nm {{ font-weight: 500; flex: 1 1 auto; }}
.lead {{ flex: 1 1 1em; border-bottom: 1px dotted {b['line']}; transform: translateY(-0.25em); min-width: 1em; }}
.row:has(.lead) .nm {{ flex: 0 1 auto; }}
.pr {{ font-variant-numeric: tabular-nums; white-space: nowrap; }}
.pv i {{ font-style: normal; font-size: 0.78em; color: {b['muted']}; }}
.en {{ font-size: 0.8em; font-style: italic; color: {b['muted']}; }}
.desc {{ font-size: 0.84em; color: {b['muted']}; margin-top: 0.1em; padding-right: 3em; }}
sup {{ font-size: 0.6em; color: {b['muted']}; margin-left: 0.2em; font-weight: 400; }}
.tag {{ display: inline-block; font-size: 0.62em; font-weight: 500; letter-spacing: 0.04em; text-transform: uppercase;
  border: 1px solid {b['line']}; color: {b['muted']}; border-radius: 0.3em; padding: 0.05em 0.45em; margin-left: 0.6em;
  vertical-align: 0.15em; white-space: nowrap; }}
.tag.hot {{ border-color: {b['accent']}; color: {b['accent']}; }}
.feat {{ border: 1px solid {b['accent']}; padding: 0.6em 0.7em; border-radius: 0.3em; margin: 0.2em -0.7em 0.9em; }}
.out .nm, .out .pr, .out .desc, .out .en {{ opacity: 0.45; }}
.mast {{ text-align: center; }}
.vname {{ font-family: '{b['heading_font']}', Georgia, serif; font-size: 2.6em; line-height: 1.1; font-weight: 500; }}
.logo {{ height: 4.2em; width: auto; }}
.tagline {{ font-size: 0.86em; letter-spacing: 0.14em; text-transform: uppercase; color: {b['muted']}; margin-top: 0.5em; }}
.mtitle {{ font-family: '{b['heading_font']}', Georgia, serif; font-size: 1.2em; color: {b['accent']}; margin-top: 0.6em; }}
.foot {{ font-size: 0.74em; color: {b['muted']}; text-align: center; border-top: 1px solid {b['line']}; padding-top: 0.9em; }}
.foot p {{ margin-bottom: 0.25em; }}
.legend b {{ font-weight: 500; color: {b['text']}; }}
"""

    def html_print(self, pt, fonts):
        m, bl = self.margin, self.bleed
        W, H = self.w + 2 * bl, self.h + 2 * bl
        secs = "".join(self.section(s, i, "print") for i, s in enumerate(self.s.get("sections", [])))
        css = self.base_css() + f"""
@page {{ size: {W}mm {H}mm; margin: {m + bl}mm; }}
html {{ font-size: {pt}pt; }}
h2 {{ font-size: 1.75em; }}
.mast {{ margin-bottom: 2em; }}
main {{ column-count: {self.cols}; column-gap: {max(8, m * 0.8)}mm; column-fill: balance; }}
.sec {{ margin-bottom: 1.8em; }}
.shead {{ break-after: avoid; break-inside: avoid; }}
.brk-column {{ break-before: column; }} .brk-page {{ break-before: page; }}
.foot {{ margin-top: 0.6em; break-inside: avoid; }}
@media screen {{ body {{ width: {W}mm; min-height: {H}mm; padding: {m + bl}mm; margin: 0 auto; }} }}
"""
        return (f"<!doctype html><html lang='vi'><head><meta charset='utf-8'><title>{esc(self.s.get('venue', {}).get('name', 'Thực đơn'))}</title>"
                f"<link rel='stylesheet' href='{fonts}'><style>{css}</style></head><body>{self.mast()}<main>{secs}</main>"
                f"<footer class='foot'>{self.notes()}{self.legend()}<p>{self.venue_line()}</p></footer></body></html>")

    def html_board(self, fonts):
        cols = int(self.s.get("board_columns", 3))
        secs = "".join(self.section(s, i, "board") for i, s in enumerate(self.s.get("sections", [])))
        v = self.s.get("venue", {})
        css = self.base_css() + f"""
html {{ font-size: 30px; }}
body {{ width: 1920px; height: 1080px; overflow: hidden; padding: 48px 64px 36px; display: flex; flex-direction: column; }}
.mast {{ display: flex; align-items: baseline; justify-content: space-between; text-align: left; margin-bottom: 0.9em;
  border-bottom: 2px solid {self.b['accent']}; padding-bottom: 0.4em; flex: none; }}
.vname {{ font-size: 1.9em; }} .tagline {{ margin: 0; }} .mtitle {{ display: none; }}
main {{ flex: 1 1 0; min-height: 0; column-count: {cols}; column-gap: 72px; column-fill: auto; }}
h2 {{ font-size: 1.45em; }}
.sec {{ margin-bottom: 1.1em; break-inside: avoid; }}
.item {{ margin-bottom: 0.45em; }}
.desc {{ font-size: 0.7em; }} .en {{ font-size: 0.68em; }}
.feat {{ padding: 0.3em 0.5em; margin: 0.1em -0.5em 0.5em; }}
.foot {{ flex: none; border: 0; padding: 0; font-size: 0.55em; text-align: right; }}
"""
        return (f"<!doctype html><html lang='vi'><head><meta charset='utf-8'><title>Bảng thực đơn</title>"
                f"<link rel='stylesheet' href='{fonts}'><style>{css}</style></head><body>{self.mast()}<main>{secs}</main>"
                f"<footer class='foot'><p>{esc(self.price_note())}</p></footer></body></html>")

    def html_mobile(self, fonts):
        b = self.b
        secs = self.s.get("sections", [])
        nav = "".join(f"<a href='#s{i}'>{esc(s.get('title', ''))}</a>" for i, s in enumerate(secs))
        body = "".join(self.section(s, i, "mobile") for i, s in enumerate(secs))
        upd = f"<p>Cập nhật: {esc(self.s['updated'])}</p>" if self.s.get("updated") else ""
        css = self.base_css() + f"""
html {{ font-size: 17px; scroll-behavior: smooth; scroll-padding-top: 64px; }}
body {{ max-width: 560px; margin: 0 auto; padding: 0 18px 40px; }}
.mast {{ padding: 28px 0 14px; }} .vname {{ font-size: 2em; }}
nav {{ position: sticky; top: 0; z-index: 2; background: {b['bg']}; display: flex; gap: 8px; overflow-x: auto;
  padding: 10px 18px; margin: 0 -18px 18px; border-bottom: 1px solid {b['line']}; scrollbar-width: none; }}
nav a {{ flex: none; min-height: 44px; display: flex; align-items: center; padding: 0 16px; border: 1px solid {b['line']};
  border-radius: 22px; color: {b['text']}; text-decoration: none; font-size: 0.9em; }}
nav a:focus-visible {{ outline: 2px solid {b['accent']}; outline-offset: 2px; }}
h2 {{ font-size: 1.5em; }}
.ten {{ display: block; margin: 0.3em 0 0; }}
.sec {{ margin-bottom: 30px; }}
.item {{ margin-bottom: 0; padding: 12px 0; border-bottom: 1px solid {b['line']}; }}
.feat {{ margin: 8px -10px; padding: 12px 10px; border-bottom: 1px solid {b['accent']}; }}
.desc {{ padding-right: 0; font-size: 0.86em; }} .en2 {{ font-style: italic; }}
.al {{ font-size: 0.76em; color: {b['muted']}; margin-top: 0.25em; }}
.so {{ font-size: 0.68em; background: {b['line']}; color: {b['text']}; border-radius: 0.3em; padding: 0.1em 0.5em;
  margin-left: 0.6em; font-weight: 400; white-space: nowrap; }}
.foot {{ text-align: left; font-size: 0.8em; }}
@media (prefers-reduced-motion: reduce) {{ html {{ scroll-behavior: auto; }} }}
"""
        return (f"<!doctype html><html lang='vi'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width, initial-scale=1'>"
                f"<title>Thực đơn - {esc(self.s.get('venue', {}).get('name', ''))}</title><link rel='stylesheet' href='{fonts}'>"
                f"<style>{css}</style></head><body>{self.mast()}<nav aria-label='Mục thực đơn'>{nav}</nav><main>{body}</main>"
                f"<footer class='foot'>{self.notes()}{upd}<p>{self.venue_line()}</p></footer></body></html>")


# ---------- lint ----------
def lum(hexc):
    h = hexc.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    v = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        v.append(c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]


def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def item_prices(it):
    if isinstance(it.get("prices"), list):
        return [p.get("price") if isinstance(p, dict) else p for p in it["prices"]]
    return [it.get("price")]


def lint(spec):
    errs, warns, infos = [], [], []
    m = Menu(spec)
    if not spec.get("venue", {}).get("name"):
        errs.append("Thiếu venue.name (tên quán)")
    secs = spec.get("sections", [])
    if not secs:
        errs.append("Thực đơn chưa có mục (sections)")
    if spec.get("format", "a4") not in FORMATS:
        errs.append(f"format '{spec.get('format')}' không hỗ trợ (dùng: {', '.join(FORMATS)})")
    total, feat_total, no_en, names, any_al = 0, 0, 0, {}, False
    for si, sec in enumerate(secs):
        st = sec.get("title") or f"mục {si + 1}"
        if not sec.get("title"):
            errs.append(f"sections[{si}]: thiếu tiêu đề mục")
        if m.en and not sec.get("title_en"):
            warns.append(f"'{st}': thiếu title_en (thực đơn song ngữ)")
        items = sec.get("items", [])
        if not items:
            errs.append(f"'{st}': mục rỗng")
        if len(items) > 10:
            warns.append(f"'{st}': {len(items)} món - quá 7-10 món một mục khách khó chọn; tách mục hoặc bỏ món bán chậm")
        feats = [it for it in items if it.get("featured")]
        feat_total += len(feats)
        if len(feats) > 2:
            warns.append(f"'{st}': {len(feats)} món được đóng khung - nhấn quá nhiều là không nhấn (tối đa 1-2 món/ mục)")
        nums = []
        for ii, it in enumerate(items):
            total += 1
            nm = it.get("name", "")
            where = f"'{st}' > '{nm or ii + 1}'"
            if not nm:
                errs.append(f"{where}: thiếu tên món")
            key = nm.strip().lower()
            if key:
                if key in names:
                    warns.append(f"{where}: trùng tên với món ở '{names[key]}'")
                names[key] = st
            if len(nm) > 4 and nm == nm.upper() and re.search(r"[A-ZÀ-Ỹ]", nm):
                infos.append(f"{where}: tên VIẾT HOA toàn bộ - khó đọc với chữ Việt có dấu")
            if len(nm.split()) > 8:
                infos.append(f"{where}: tên món dài {len(nm.split())} tiếng - rút gọn, đưa chi tiết xuống mô tả")
            for f in ("name", "desc", "name_en", "desc_en"):
                v = it.get(f)
                if isinstance(v, str) and v != unicodedata.normalize("NFC", v):
                    errs.append(f"{where}: {f} chưa ở dạng NFC")
            d = it.get("desc", "")
            if len(d.split()) > 22:
                warns.append(f"{where}: mô tả {len(d.split())} tiếng - giữ dưới ~20 tiếng (nguyên liệu chính, cách chế biến, điểm riêng)")
            if d and d.rstrip().endswith("."):
                infos.append(f"{where}: mô tả kết thúc bằng dấu chấm - thực đơn thường bỏ")
            if m.en and not it.get("name_en"):
                no_en += 1
            sizes = sec.get("sizes")
            ps = item_prices(it)
            if sizes and (not isinstance(it.get("prices"), list) or len(ps) != len(sizes)):
                errs.append(f"{where}: mục có {len(sizes)} cỡ ({', '.join(str(x) for x in sizes)}) nhưng món có {len(ps) if it.get('prices') else 0} giá")
            if all(p is None for p in ps) and not it.get("price_text"):
                errs.append(f"{where}: thiếu giá (dùng price_text cho 'Theo thời giá')")
            for p in ps:
                if isinstance(p, (int, float)):
                    if p <= 0:
                        errs.append(f"{where}: giá {p} không hợp lệ")
                    elif m.cur == "VND":
                        if p < 1000:
                            errs.append(f"{where}: giá {vn(p)} đồng - có lẽ nhập thiếu ba số 0 (giá ghi bằng đồng)")
                        elif p % 1000:
                            warns.append(f"{where}: giá {vn(p)} lẻ dưới 1.000 đồng - khó hiển thị kiểu rút gọn")
                    nums.append(p)
            for a in it.get("allergens", []):
                any_al = True
                if a not in A_IDX:
                    errs.append(f"{where}: mã dị ứng '{a}' không có (dùng: {', '.join(A_IDX)})")
            for t in it.get("tags", []):
                if t not in TAGS:
                    errs.append(f"{where}: nhãn '{t}' không có (dùng: {', '.join(TAGS)})")
            if it.get("cost") is not None and isinstance(ps[0], (int, float)) and it["cost"] >= ps[0]:
                warns.append(f"{where}: giá vốn {vn(it['cost'])} >= giá bán {vn(ps[0])}")
        firsts = [item_prices(it)[0] for it in items if isinstance(item_prices(it)[0], (int, float))]
        if len(firsts) >= 5 and firsts == sorted(firsts) and len(set(firsts)) > 2:
            infos.append(f"'{st}': món xếp theo giá tăng dần - khách dễ dò theo giá; xếp theo vai trò (món muốn bán đặt đầu/ cuối mục)")
    if m.en and no_en:
        warns.append(f"{no_en}/{total} món thiếu name_en")
    if total and feat_total / total > 0.2:
        warns.append(f"{feat_total}/{total} món được đóng khung (> 20%)")
    per_page = {"a4": 45, "a3": 80, "a5": 20, "dl": 16, "a4l": 45}[m.fmt] * int(spec.get("pages", 1))
    if total > per_page:
        warns.append(f"{total} món cho khổ {m.fmt} x {spec.get('pages', 1)} trang - thường vừa khoảng {per_page} món; chữ sẽ bị co nhỏ")
    notes = " ".join(str(n) for n in spec.get("notes", [])).lower()
    if not re.search(r"vat|thuế|gtgt", notes):
        warns.append("notes chưa nêu giá đã gồm thuế GTGT hay chưa")
    if not re.search(r"phí phục vụ|service", notes):
        infos.append("notes chưa nêu có phí phục vụ hay không (nếu có thu, phải ghi rõ)")
    if not re.search(r"dị ứng|allerg", notes):
        warns.append("notes chưa có lời nhắc dị ứng ('Vui lòng báo nhân viên nếu bạn dị ứng thực phẩm')")
    if not any_al:
        infos.append("Chưa món nào khai allergens - cân nhắc đánh dấu các chất gây dị ứng phổ biến")
    b = m.b
    try:
        c = contrast(b["text"], b["bg"])
        if c < 4.5:
            errs.append(f"Chữ {b['text']} trên nền {b['bg']} tương phản {vn(c, 1)}:1 < 4,5:1")
        c = contrast(b["muted"], b["bg"])
        if c < 4.5:
            warns.append(f"Chữ phụ {b['muted']} trên nền {b['bg']} tương phản {vn(c, 1)}:1 < 4,5:1 - mô tả khó đọc trong ánh sáng yếu")
        c = contrast(b["accent"], b["bg"])
        if c < 3:
            warns.append(f"Màu nhấn {b['accent']} trên nền {b['bg']} tương phản {vn(c, 1)}:1 < 3:1")
        if lum(b["bg"]) < 0.92 and not m.bleed:
            infos.append("Nền có màu: in tràn lề cần bleed_mm: 3 và xén sau in (xem print-production); in văn phòng sẽ có viền trắng")
    except (ValueError, KeyError):
        errs.append("Mã màu trong brand không hợp lệ (dạng #RRGGBB)")
    return errs, warns, infos


def report(errs, warns, infos):
    seen = set()
    for tag, arr in (("THÔNG TIN", infos), ("CẢNH BÁO", warns), ("LỖI", errs)):
        for msg in arr:
            if (tag, msg) not in seen:
                seen.add((tag, msg))
                print(f"{tag} {msg}")
    if not errs and not warns:
        print("Không phát hiện lỗi. Vẫn in thử ở kích thước thật và đọc trong ánh sáng của quán.")
    return 1 if errs else 0


# ---------- lệnh ----------
def load(path):
    p = pathlib.Path(path)
    return json.loads(p.read_text(encoding="utf-8")), p.parent


def cmd_build(a):
    spec, base = load(a.spec)
    errs, warns, infos = lint(spec)
    out = pathlib.Path(a.out)
    name = re.sub(r"[^A-Za-z0-9_.-]+", "-", str(spec.get("name") or pathlib.Path(a.spec).stem)).strip("-")
    outputs = spec.get("outputs") or ["print", "mobile", "board"]
    fd = out / "fonts"
    if not fd.exists():
        out.mkdir(parents=True, exist_ok=True)
        shutil.copytree(ASSETS / "fonts", fd)
    logo = spec.get("venue", {}).get("logo")
    m = Menu(spec)
    for sub in outputs:
        (out / sub).mkdir(parents=True, exist_ok=True)
        if logo and not re.match(r"https?:|data:", logo):
            src = base / logo
            if src.exists():
                shutil.copyfile(src, out / sub / src.name)
            elif sub == outputs[0]:
                errs.append(f"Không thấy tệp logo {src}")
    if logo and not re.match(r"https?:|data:", logo):
        spec["venue"]["logo"] = pathlib.Path(logo).name
    fonts = "../fonts/fonts.css"
    pt0 = float(spec.get("font_pt", {"a3": 11, "a5": 9, "dl": 8.5}.get(m.fmt, 10)))
    want = int(spec.get("pages", 1))
    hp = out / "print" / (name + ".html")
    if "print" in outputs:
        hp.write_text(m.html_print(pt0, fonts), encoding="utf-8")
    if "mobile" in outputs:
        mp = out / "mobile" / "index.html"
        mp.write_text(m.html_mobile(fonts), encoding="utf-8")
        print(f"Điện thoại -> {mp}")
    if "board" in outputs:
        bp = out / "board" / "board.html"
        bp.write_text(m.html_board(fonts), encoding="utf-8")
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("CẢNH BÁO chưa cài playwright - chỉ xuất HTML (py -m pip install playwright)")
        return report(errs, warns, infos)
    with sync_playwright() as p:
        br = _launch_browser(p, args=["--allow-file-access-from-files"])
        if "print" in outputs:
            W, H = m.w + 2 * m.bleed, m.h + 2 * m.bleed
            pg = br.new_page(viewport={"width": round(W * 96 / 25.4), "height": round(H * 96 / 25.4)})
            pdf = out / "print" / (name + ".pdf")
            pt, pages = pt0, 0
            floor = max(7.5, pt0 * 0.78)
            while True:
                hp.write_text(m.html_print(round(pt, 2), fonts), encoding="utf-8")
                pg.goto(hp.resolve().as_uri())
                pg.wait_for_load_state("networkidle")
                pg.evaluate("() => document.fonts.ready.then(() => true)")
                pg.pdf(path=str(pdf), width=f"{W}mm", height=f"{H}mm", print_background=True, prefer_css_page_size=True)
                pages = len(re.findall(rb"/Type\s*/Page[^s]", pdf.read_bytes()))
                if pages <= want or pt * 0.96 < floor or spec.get("autofit") is False:
                    break
                pt *= 0.96
            msg = f"In -> {pdf} ({m.fmt.upper()} {vn(m.w)}x{vn(m.h)} mm, {m.cols} cột, {pages} trang, chữ {vn(pt, 1)} pt)"
            print(msg)
            if pages > want:
                errs.append(f"Thực đơn in ra {pages} trang, mong muốn {want} - bớt món/ mô tả, tăng số cột, đổi khổ lớn hơn hoặc đặt pages: {pages}")
            elif pt < pt0 - 0.01:
                infos.append(f"Đã co chữ từ {vn(pt0, 1)} xuống {vn(pt, 1)} pt để vừa {want} trang")
            if pt < 8.5 and m.fmt != "dl":
                warns.append(f"Chữ thân {vn(pt, 1)} pt - mô tả chỉ còn ~{vn(pt * 0.84, 1)} pt, khó đọc trong ánh sáng quán (nên >= 9 pt)")
            over = pg.evaluate("""() => [...document.querySelectorAll('.row')].filter(r => r.scrollWidth > r.clientWidth + 1)
                .map(r => r.querySelector('.nm').textContent.trim().slice(0, 30)).slice(0, 5)""")
            for o in over:
                errs.append(f"Bản in: dòng '{o}' tràn bề rộng cột")
            if a.png:
                pg.screenshot(path=str(out / "print" / "preview.png"), full_page=True)
            pg.close()
        if "mobile" in outputs and a.png:
            pg = br.new_page(viewport={"width": 390, "height": 844})
            pg.goto((out / "mobile" / "index.html").resolve().as_uri())
            pg.wait_for_load_state("networkidle")
            pg.evaluate("() => document.fonts.ready.then(() => true)")
            if pg.evaluate("() => document.documentElement.scrollWidth > window.innerWidth + 1"):
                errs.append("Bản điện thoại: trang bị cuộn ngang ở bề rộng 390 px")
            pg.screenshot(path=str(out / "mobile" / "preview.png"))
            pg.close()
        if "board" in outputs:
            pg = br.new_page(viewport={"width": 1920, "height": 1080})
            pg.goto((out / "board" / "board.html").resolve().as_uri())
            pg.wait_for_load_state("networkidle")
            pg.evaluate("() => document.fonts.ready.then(() => true)")
            size = pg.evaluate("""() => {
              const m = document.querySelector('main'); let s = 34;
              const over = () => m.scrollWidth > m.clientWidth + 1 || m.scrollHeight > m.clientHeight + 1
                || document.body.scrollHeight > 1081;
              document.documentElement.style.fontSize = s + 'px';
              while (over() && s > 14) { s -= 1; document.documentElement.style.fontSize = s + 'px'; }
              return over() ? 0 : s;
            }""")
            png = out / "board" / "board.png"
            pg.screenshot(path=str(png))
            if not size:
                errs.append("Bảng màn hình: không vừa 1920x1080 kể cả khi co chữ - chia nhiều màn hình hoặc bớt món (board_columns, bỏ mô tả)")
            else:
                print(f"Bảng màn hình -> {png} (1920x1080, chữ {size} px)")
                bp.write_text(m.html_board(fonts).replace("html { font-size: 30px; }", "html { font-size: %dpx; }" % size), encoding="utf-8")
                if size < 22:
                    warns.append(f"Bảng màn hình: chữ {size} px - khó đọc từ quầy (màn 43 inch nhìn từ 3 m nên >= 24 px); chia 2 màn hình")
            pg.close()
        br.close()
    return report(errs, warns, infos)


def cmd_check(a):
    spec, _ = load(a.spec)
    return report(*lint(spec))


def cmd_engineer(a):
    spec, _ = load(a.spec)
    vat = float(spec.get("vat_included_pct", 0) or 0)
    any_data = False
    for sec in spec.get("sections", []):
        rows = []
        for it in sec.get("items", []):
            p = next((x for x in item_prices(it) if isinstance(x, (int, float))), None)
            if isinstance(p, (int, float)) and it.get("cost") is not None and it.get("sold") is not None:
                net = p / (1 + vat / 100)
                rows.append({"name": it.get("name", ""), "price": p, "net": net, "cost": float(it["cost"]),
                             "sold": float(it["sold"]), "cm": net - float(it["cost"])})
        if len(rows) < 2:
            continue
        any_data = True
        n_sold = sum(r["sold"] for r in rows)
        if not n_sold:
            continue
        avg_cm = sum(r["cm"] * r["sold"] for r in rows) / n_sold
        pop_min = 0.7 / len(rows)
        rev = sum(r["net"] * r["sold"] for r in rows)
        cost = sum(r["cost"] * r["sold"] for r in rows)
        print(f"\n== {sec.get('title', '')} == {len(rows)} món, {vn(n_sold)} phần, doanh thu {vn(rev)}, giá vốn {vn(cost / rev * 100, 1)}%, "
              f"lãi gộp TB {vn(avg_cm)}/ phần, ngưỡng phổ biến {vn(pop_min * 100, 1)}%")
        print(f"{'Món':<34}{'Giá':>9}{'Vốn%':>7}{'Lãi gộp':>10}{'Tỉ trọng':>10}  Nhóm")
        tips = {"Ngôi sao": "giữ vị trí nổi bật, giữ chất lượng, đừng giảm giá",
                "Ngựa thồ": "bán chạy nhưng lãi mỏng: tăng giá nhẹ, giảm giá vốn/ định lượng, bán kèm món lãi cao",
                "Câu đố": "lãi cao nhưng bán chậm: đổi tên/ mô tả, đưa lên vị trí nổi bật, nhân viên gợi ý",
                "Yếu": "cân nhắc bỏ, hoặc đổi công thức/ giá; đừng dành chỗ đẹp"}
        seen = []
        for r in sorted(rows, key=lambda r: -r["cm"] * r["sold"]):
            mix = r["sold"] / n_sold
            hi_p, hi_m = mix >= pop_min, r["cm"] >= avg_cm
            grp = "Ngôi sao" if hi_p and hi_m else "Ngựa thồ" if hi_p else "Câu đố" if hi_m else "Yếu"
            if grp not in seen:
                seen.append(grp)
            print(f"{r['name'][:32]:<34}{vn(r['price']):>9}{vn(r['cost'] / r['net'] * 100, 1):>6}%{vn(r['cm']):>10}{vn(mix * 100, 1):>9}%  {grp}")
        for g in seen:
            print(f"  {g}: {tips[g]}")
    if not any_data:
        print("Chưa đủ dữ liệu: mỗi mục cần ít nhất 2 món có `cost` (giá vốn một phần) và `sold` (số phần bán trong kỳ).")
        return 1
    print("\nGhi chú: lãi gộp = giá bán" + (f" (đã trừ thuế {vn(vat, 1)}%)" if vat else "") +
          " - giá vốn nguyên liệu; chưa tính nhân công, mặt bằng. So sánh trong cùng một mục và cùng một kỳ bán.")
    return 0


def main():
    ap = argparse.ArgumentParser(description="Dựng và kiểm thực đơn")
    sp = ap.add_subparsers(dest="cmd", required=True)
    b = sp.add_parser("build")
    b.add_argument("spec")
    b.add_argument("--out", default="out")
    b.add_argument("--png", action="store_true")
    b.set_defaults(fn=cmd_build)
    c = sp.add_parser("check")
    c.add_argument("spec")
    c.set_defaults(fn=cmd_check)
    e = sp.add_parser("engineer")
    e.add_argument("spec")
    e.set_defaults(fn=cmd_engineer)
    a = ap.parse_args()
    sys.exit(a.fn(a))


if __name__ == "__main__":
    main()
