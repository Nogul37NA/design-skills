"""dockit.py - dựng và kiểm tài liệu doanh nghiệp A4 (báo giá, đề xuất, thư/ công văn, biên bản, thoả thuận) từ spec JSON.
Chỉ thư viện chuẩn; xuất PDF/ PNG cần Microsoft Edge + `py -m pip install playwright`.

  py dockit.py build quote.json --out out [--png]
        # <name>.html + <name>.pdf (A4, số trang ở chân), --png thêm preview.png; tự cộng bảng hàng,
        # chiết khấu, thuế GTGT theo từng mức, số tiền bằng chữ; đo bảng/ chữ tràn lề bằng trình duyệt
  py dockit.py check quote.json
        # lint: trường bắt buộc theo loại, số học (expect_total), ngày, MST, điện thoại, email, chỗ trống
        #       chưa điền ([...], TODO, xxx), NFC, mức thuế lạ, thiếu điều khoản/ chữ ký, tương phản màu
  py dockit.py words 123456789
        # số tiền bằng chữ tiếng Việt

Mã thoát: 1 nếu có LỖI. Tài liệu là khung trình bày - nội dung pháp lý, thuế, hợp đồng cần người có chuyên môn rà soát.
"""
import argparse
import datetime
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

DEFAULT_BRAND = {"primary": "#1F4F8A", "text": "#1F1F1F", "muted": "#5F5F5A", "line": "#D9D9D4", "tint": "#F4F5F7",
                 "font": "Be Vietnam Pro", "heading_font": "Be Vietnam Pro"}

L = {
    "vi": {"quote": "BÁO GIÁ", "proposal": "ĐỀ XUẤT", "letter": "", "minutes": "BIÊN BẢN", "agreement": "THOẢ THUẬN",
           "payment": "ĐỀ NGHỊ THANH TOÁN", "no": "Số", "date": "Ngày", "valid": "Hiệu lực đến", "to": "Kính gửi",
           "attn": "Người nhận", "addr": "Địa chỉ", "tax": "MST", "tel": "ĐT", "stt": "STT", "item": "Hạng mục",
           "unit": "ĐVT", "qty": "SL", "price": "Đơn giá", "disc": "CK", "amount": "Thành tiền", "subtotal": "Cộng tiền hàng",
           "discount": "Chiết khấu", "vat": "Thuế GTGT", "total": "Tổng thanh toán", "words": "Bằng chữ",
           "ex_vat": "Đơn giá chưa gồm thuế GTGT.", "in_vat": "Đơn giá đã gồm thuế GTGT.", "page": "Trang",
           "article": "Điều", "subject": "V/v", "bank": "Thông tin chuyển khoản", "acc_name": "Chủ tài khoản",
           "acc_no": "Số tài khoản", "bank_name": "Ngân hàng", "content": "Nội dung", "novat": "KCT",
           "sign_hint": "(Ký, ghi rõ họ tên)"},
    "en": {"quote": "QUOTATION", "proposal": "PROPOSAL", "letter": "", "minutes": "MEETING MINUTES",
           "agreement": "AGREEMENT", "payment": "PAYMENT REQUEST", "no": "No.", "date": "Date", "valid": "Valid until",
           "to": "To", "attn": "Attn", "addr": "Address", "tax": "Tax code", "tel": "Tel", "stt": "#", "item": "Item",
           "unit": "Unit", "qty": "Qty", "price": "Unit price", "disc": "Disc.", "amount": "Amount",
           "subtotal": "Subtotal", "discount": "Discount", "vat": "VAT", "total": "Total due", "words": "In words",
           "ex_vat": "Unit prices exclude VAT.", "in_vat": "Unit prices include VAT.", "page": "Page",
           "article": "Article", "subject": "Re", "bank": "Bank transfer details", "acc_name": "Account name",
           "acc_no": "Account number", "bank_name": "Bank", "content": "Reference", "novat": "N/A",
           "sign_hint": "(Signature, full name)"},
}

REQUIRED = {
    "quote": ["doc.number", "doc.date", "doc.valid_until", "to.name"],
    "proposal": ["doc.title", "doc.date", "to.name"],
    "letter": ["doc.date", "to.name", "doc.subject"],
    "minutes": ["doc.title", "doc.date"],
    "agreement": ["doc.title", "doc.date", "doc.number"],
    "payment": ["doc.number", "doc.date", "to.name"],
}
VAT_COMMON = (0, 5, 8, 10)


# ---------- số và chữ ----------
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


def num(x, lang="vi", d=0):
    if lang == "en":
        s = f"{x:,.{d}f}"
        return s.rstrip("0").rstrip(".") if d and "." in s else s
    return vn(x, d)


DIG = ["không", "một", "hai", "ba", "bốn", "năm", "sáu", "bảy", "tám", "chín"]


def _three(n, full):
    tr, ch, dv = n // 100, n // 10 % 10, n % 10
    out = []
    if tr or full:
        out += [DIG[tr], "trăm"]
    if ch == 0:
        if dv:
            if out:
                out.append("lẻ")
            out.append(DIG[dv])
    elif ch == 1:
        out.append("mười")
        if dv:
            out.append("lăm" if dv == 5 else DIG[dv])
    else:
        out += [DIG[ch], "mươi"]
        if dv:
            out.append({1: "mốt", 4: "tư", 5: "lăm"}.get(dv, DIG[dv]))
    return out


def _below_billion(n, full):
    out = []
    for div, name in ((10 ** 6, "triệu"), (10 ** 3, "nghìn"), (1, "")):
        g = n // div % 1000
        if g:
            out += _three(g, full or bool(out))
            if name:
                out.append(name)
        full = full or bool(out)
    return out


def words_vi(n):
    """Đọc số nguyên không âm thành chữ tiếng Việt (chưa kèm đơn vị tiền)."""
    n = int(n)
    if n == 0:
        return "không"
    if n < 0:
        return "âm " + words_vi(-n)
    hi, lo = divmod(n, 10 ** 9)
    out = []
    if hi:
        out += words_vi(hi).split() + ["tỷ"]
    out += _below_billion(lo, bool(hi))
    return " ".join(out)


def money_words(n):
    w = words_vi(round(n))
    return w[0].upper() + w[1:] + " đồng"


def parse_date(s):
    try:
        return datetime.date.fromisoformat(str(s))
    except (ValueError, TypeError):
        return None


def fmt_date(s, lang="vi", long=False):
    d = parse_date(s)
    if not d:
        return str(s or "")
    if lang == "en":
        return f"{d.day} {d.strftime('%B')} {d.year}"
    if long:
        return f"ngày {d.day:02d} tháng {d.month:02d} năm {d.year}"
    return f"{d.day:02d}/{d.month:02d}/{d.year}"


def rich(t):
    t = esc(str(t))
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    return t.replace("\n", "<br>")


def get(spec, path, default=None):
    cur = spec
    for k in path.split("."):
        if not isinstance(cur, dict) or k not in cur:
            return default
        cur = cur[k]
    return cur


# ---------- tính bảng hàng ----------
def compute_items(block, nd=0):
    """Trả về (dòng đã tính, tổng hợp). Tiền làm tròn theo từng dòng (VND: tới đồng; ngoại tệ: 2 số lẻ)."""
    def rd(x):
        return round(x, nd) if nd else round(x)

    incl = bool(block.get("prices_include_vat"))
    rows, sub, disc_total, vat_by = [], 0, 0, {}
    for it in block.get("items", []):
        qty = float(it.get("qty", 1) or 0)
        price = float(it.get("price", 0) or 0)
        gross = qty * price
        disc = rd(gross * float(it.get("discount_pct", 0) or 0) / 100)
        amount = rd(gross) - disc
        rate = it.get("vat", block.get("vat"))
        rows.append(dict(it, _qty=qty, _price=price, _disc=disc, _amount=amount, _rate=rate))
        sub += rd(gross)
        disc_total += disc
        if rate is not None:
            vat_by.setdefault(float(rate), 0)
            vat_by[float(rate)] += amount
    net = sub - disc_total
    extra = rd(net * float(block.get("discount_pct", 0) or 0) / 100) + rd(float(block.get("discount", 0) or 0))
    ratio = (net - extra) / net if net else 1
    vats = {}
    for rate, base in sorted(vat_by.items()):
        base = base * ratio
        vats[rate] = rd(base - base / (1 + rate / 100)) if incl else rd(base * rate / 100)
    total = net - extra + (0 if incl else sum(vats.values()))
    return rows, {"subtotal": sub, "line_discount": disc_total, "extra_discount": extra, "vats": vats,
                  "total": total, "incl": incl}


# ---------- dựng HTML ----------
class Doc:
    def __init__(self, spec, base):
        self.s = spec
        self.base = base
        self.lang = spec.get("lang", "vi") if spec.get("lang") in L else "vi"
        self.t = L[self.lang]
        self.b = dict(DEFAULT_BRAND)
        self.b.update(spec.get("brand", {}))
        self.type = spec.get("type", "quote")
        self.admin = spec.get("layout") == "admin"
        self.cur = spec.get("currency", "VND")
        self.dec = 0 if self.cur == "VND" else 2
        self.totals = []

    def money(self, x):
        return num(x, self.lang, self.dec)

    # --- đầu trang ---
    def head_brand(self):
        o, d, t = self.s.get("org", {}), self.s.get("doc", {}), self.t
        logo = f"<img class='logo' src='{esc(o['logo'])}' alt='{esc(o.get('name', ''))}'>" if o.get("logo") else ""
        contact = " · ".join(esc(x) for x in (o.get("phone"), o.get("email"), o.get("website")) if x)
        tax = f"{t['tax']}: {esc(o['tax_code'])}" if o.get("tax_code") else ""
        title = d.get("title") or t.get(self.type, "")
        meta = []
        if d.get("number"):
            meta.append((t["no"], d["number"]))
        if d.get("date"):
            meta.append((t["date"], fmt_date(d["date"], self.lang)))
        if d.get("valid_until"):
            meta.append((t["valid"], fmt_date(d["valid_until"], self.lang)))
        for k, v in d.get("meta", []):
            meta.append((k, v))
        mrows = "".join(f"<tr><td>{esc(str(k))}</td><td>{esc(str(v))}</td></tr>" for k, v in meta)
        sub = f"<p class='doc-sub'>{rich(d['subtitle'])}</p>" if d.get("subtitle") else ""
        return (f"<header class='brand'><div class='org'>{logo}<div><p class='org-name'>{esc(o.get('name', ''))}</p>"
                f"<p class='org-line'>{esc(o.get('address', ''))}</p><p class='org-line'>{contact}</p>"
                f"<p class='org-line'>{tax}</p></div></div></header>"
                f"<section class='titlebar'><div><h1>{esc(title)}</h1>{sub}</div><table class='docmeta'>{mrows}</table></section>")

    def head_admin(self):
        o, d = self.s.get("org", {}), self.s.get("doc", {})
        parent = f"<p>{esc(o['parent'])}</p>" if o.get("parent") else ""
        number = f"<p class='adm-no'>Số: {esc(d['number'])}</p>" if d.get("number") else ""
        subj = f"<p class='adm-subj'>V/v {rich(d['subject'])}</p>" if d.get("subject") and self.type == "letter" else ""
        place = esc(d.get("place", ""))
        date = fmt_date(d.get("date"), "vi", long=True)
        dateline = f"{place}, {date}" if place else date[0].upper() + date[1:]
        title = d.get("title") or self.t.get(self.type, "")
        th = ""
        if title:
            st = f"<p class='adm-sub'>{rich(d['subtitle'])}</p>" if d.get("subtitle") else ""
            if self.type != "letter" and d.get("subject"):
                st += f"<p class='adm-sub'>{rich(d['subject'])}</p>"
            th = f"<div class='adm-title'><h1>{esc(title)}</h1>{st}</div>"
        return (f"<header class='adm'><div class='adm-l'>{parent}<p class='adm-org'>{esc(o.get('name', '').upper())}</p>"
                f"<i class='rule'></i>{number}{subj}</div>"
                f"<div class='adm-r'><p class='adm-qh'>CỘNG HOÀ XÃ HỘI CHỦ NGHĨA VIỆT NAM</p>"
                f"<p class='adm-tn'>Độc lập - Tự do - Hạnh phúc</p><i class='rule'></i>"
                f"<p class='adm-date'>{dateline}</p></div></header>{th}")

    def to_block(self):
        to, t = self.s.get("to"), self.t
        if not to:
            return ""
        if self.admin:
            lines = [to.get("name", "")] + list(to.get("also", []))
            if len(lines) == 1:
                return f"<p class='adm-to'>{t['to']}: {esc(lines[0])}</p>"
            li = "".join(f"<p>- {esc(x)};</p>" for x in lines)
            return f"<div class='adm-to multi'><p>{t['to']}:</p><div>{li}</div></div>"
        rows = [f"<p class='to-name'>{esc(to.get('name', ''))}</p>"]
        if to.get("contact"):
            rows.append(f"<p>{t['attn']}: {esc(to['contact'])}</p>")
        if to.get("address"):
            rows.append(f"<p>{t['addr']}: {esc(to['address'])}</p>")
        extra = " · ".join(x for x in (f"{t['tax']}: {esc(to['tax_code'])}" if to.get("tax_code") else "",
                                       esc(to.get("phone", "")), esc(to.get("email", ""))) if x)
        if extra:
            rows.append(f"<p>{extra}</p>")
        subj = self.s.get("doc", {}).get("subject")
        sj = f"<p class='subject'><b>{t['subject']}:</b> {rich(subj)}</p>" if subj else ""
        return f"<section class='to'><p class='lbl'>{t['to']}</p>{''.join(rows)}</section>{sj}"

    # --- khối nội dung ---
    def b_heading(self, k):
        lv = 3 if int(k.get("level", 2)) >= 3 else 2
        return f"<h{lv}>{rich(k.get('text', ''))}</h{lv}>"

    def b_text(self, k):
        cls = " class='lead'" if k.get("lead") else ""
        return "".join(f"<p{cls}>{rich(p)}</p>" for p in re.split(r"\n\s*\n", str(k.get("text", ""))) if p.strip())

    def b_list(self, k):
        tag = "ol" if k.get("ordered") else "ul"
        return f"<{tag}>" + "".join(f"<li>{rich(x)}</li>" for x in k.get("items", [])) + f"</{tag}>"

    def b_meta(self, k):
        cols = int(k.get("cols", 2))
        cells = "".join(f"<div><span>{esc(str(a))}</span><b>{rich(b)}</b></div>" for a, b in k.get("rows", []))
        return f"<div class='meta c{cols}'>{cells}</div>"

    def b_table(self, k):
        cols = k.get("columns", [])
        cg = "".join("<col style='width:%s'>" % esc(c["width"]) if isinstance(c, dict) and c.get("width") else "<col>"
                     for c in cols)
        def al(i):
            c = cols[i] if i < len(cols) else {}
            return (c.get("align") if isinstance(c, dict) else None) or "left"
        th = "".join("<th class='%s'>%s</th>" % (al(i), esc(c["label"] if isinstance(c, dict) else str(c)))
                     for i, c in enumerate(cols))
        body = ""
        for r in k.get("rows", []):
            body += "<tr>" + "".join("<td class='%s'>%s</td>" % (al(i), rich(v)) for i, v in enumerate(r)) + "</tr>"
        cap = f"<p class='caption'>{rich(k['caption'])}</p>" if k.get("caption") else ""
        return f"<table class='grid'><colgroup>{cg}</colgroup><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table>{cap}"

    def b_items(self, k):
        t = self.t
        rows, tot = compute_items(k, self.dec)
        self.totals.append(tot)
        has_disc = any(r["_disc"] for r in rows)
        has_vat = any(r["_rate"] is not None for r in rows)
        head = [("c", t["stt"]), ("left", t["item"]), ("c", t["unit"]), ("r", t["qty"]), ("r", t["price"])]
        if has_disc:
            head.append(("r", t["disc"]))
        if has_vat:
            head.append(("r", t["vat"]))
        head.append(("r", t["amount"]))
        th = "".join(f"<th class='{c}'>{esc(x)}</th>" for c, x in head)
        body = ""
        for i, r in enumerate(rows, 1):
            desc = f"<span class='desc'>{rich(r['desc'])}</span>" if r.get("desc") else ""
            q = r["_qty"]
            qs = num(q, self.lang, 0 if q == int(q) else 2)
            tds = [f"<td class='c'>{i}</td>", f"<td class='left'><b>{rich(r.get('name', ''))}</b>{desc}</td>",
                   f"<td class='c'>{esc(str(r.get('unit', '')))}</td>", f"<td class='r'>{qs}</td>",
                   f"<td class='r'>{self.money(r['_price'])}</td>"]
            if has_disc:
                dp = r.get("discount_pct")
                tds.append(f"<td class='r'>{num(float(dp), self.lang, 1)}%</td>" if dp else "<td class='r'></td>")
            if has_vat:
                rt = r["_rate"]
                tds.append(f"<td class='r'>{num(float(rt), self.lang, 1)}%</td>" if rt is not None
                           else f"<td class='r'>{t['novat']}</td>")
            tds.append(f"<td class='r'>{self.money(r['_amount'])}</td>")
            body += "<tr>" + "".join(tds) + "</tr>"
        sums = [(t["subtotal"], self.money(tot["subtotal"]), "")]
        d = tot["line_discount"] + tot["extra_discount"]
        if d:
            sums.append((t["discount"], "- " + self.money(d), ""))
        for rate, v in tot["vats"].items():
            sums.append((f"{t['vat']} {num(rate, self.lang, 1)}%", self.money(v), ""))
        sums.append((t["total"] + f" ({self.cur})", self.money(tot["total"]), "grand"))
        srows = "".join(f"<tr class='{c}'><td>{esc(a)}</td><td>{b}</td></tr>" for a, b, c in sums)
        words = ""
        if self.cur == "VND" and self.lang == "vi":
            words = f"<p class='words'><i>{t['words']}: {esc(money_words(tot['total']))}.</i></p>"
        notes = []
        if has_vat:
            notes.append(t["in_vat"] if tot["incl"] else t["ex_vat"])
        if k.get("note"):
            notes.append(str(k["note"]))
        note = f"<p class='caption'>{rich(' '.join(notes))}</p>" if notes else ""
        return (f"<table class='grid items'><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table>"
                f"<div class='sumwrap'><div class='sumnote'>{note}</div><table class='sums'>{srows}</table></div>{words}")

    def b_terms(self, k):
        ti = f"<h3>{rich(k['title'])}</h3>" if k.get("title") else ""
        return f"<div class='terms'>{ti}<ol>" + "".join(f"<li>{rich(x)}</li>" for x in k.get("items", [])) + "</ol></div>"

    def b_clauses(self, k):
        out = ""
        for i, c in enumerate(k.get("items", []), int(k.get("start", 1))):
            out += f"<h3 class='clause'>{self.t['article']} {i}. {rich(c.get('title', ''))}</h3>"
            if c.get("text"):
                out += self.b_text(c)
            if c.get("items"):
                out += "<ol class='sub'>" + "".join(
                    f"<li><span>{i}.{j}.</span><div>{rich(x)}</div></li>" for j, x in enumerate(c["items"], 1)) + "</ol>"
        return out

    def b_bank(self, k):
        t = self.t
        rows = [(t["acc_name"], k.get("account_name")), (t["acc_no"], k.get("number")),
                (t["bank_name"], " - ".join(x for x in (k.get("bank"), k.get("branch")) if x)),
                (t["content"], k.get("content"))]
        cells = "".join(f"<div><span>{esc(a)}</span><b>{rich(b)}</b></div>" for a, b in rows if b)
        return f"<div class='box'><h3>{esc(k.get('title') or t['bank'])}</h3><div class='meta c2'>{cells}</div></div>"

    def b_note(self, k):
        ti = f"<b>{rich(k['title'])}</b> " if k.get("title") else ""
        return f"<div class='note'>{ti}{rich(k.get('text', ''))}</div>"

    def b_signatures(self, k):
        cols = ""
        for p in k.get("parties", []):
            role = f"<p class='role'>{rich(p.get('role', ''))}</p>"
            title = f"<p class='stitle'>{rich(p['title'])}</p>" if p.get("title") else ""
            hint = f"<p class='hint'>{esc(p.get('hint') or self.t['sign_hint'])}</p>"
            name = f"<p class='sname'>{rich(p.get('name', ''))}</p>"
            cols += f"<div>{role}{title}{hint}<div class='space'></div>{name}</div>"
        recv = ""
        if k.get("recipients"):
            li = "".join(f"<p>- {esc(x)};</p>" for x in k["recipients"])
            recv = f"<div class='recv'><p><b><i>Nơi nhận:</i></b></p>{li}</div>"
        n = len(k.get("parties", [])) + (1 if recv else 0)
        return f"<section class='sign n{n}'>{recv}{cols}</section>"

    def b_pagebreak(self, k):
        return "<div class='pb'></div>"

    def body(self):
        out = []
        for k in self.s.get("blocks", []):
            fn = getattr(self, "b_" + str(k.get("type")), None)
            out.append(fn(k) if fn else f"<p class='caption'>[khối không hỗ trợ: {esc(str(k.get('type')))}]</p>")
        return "\n".join(out)

    def css(self):
        b = self.b
        if self.admin:
            font = head = "'Times New Roman', Times, serif"
            size = "13.5pt"
        else:
            font = f"'{b['font']}', Arial, sans-serif"
            head = f"'{b['heading_font']}', Arial, sans-serif"
            size = "10pt"
        return f"""
@page {{ size: A4; margin: 0; }}
* {{ box-sizing: border-box; }}
html {{ background: #fff; }}
body {{ margin: 0; font-family: {font}; font-size: {size}; line-height: 1.5; color: {b['text']};
  -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
main {{ width: 100%; }}
p {{ margin: 0 0 2.2mm; }}
b {{ font-weight: 500; }}
h1, h2, h3 {{ font-family: {head}; font-weight: 500; margin: 0; break-after: avoid; }}
h2 {{ font-size: 13pt; color: {b['primary']}; margin: 6mm 0 2.5mm; }}
h3 {{ font-size: 10.5pt; margin: 4mm 0 1.5mm; }}
ul, ol {{ margin: 0 0 2.5mm; padding-left: 5mm; }}
li {{ margin-bottom: 1mm; }}
.lead {{ font-size: 11.5pt; line-height: 1.5; }}
.brand {{ display: flex; justify-content: space-between; border-bottom: 0.6mm solid {b['primary']}; padding-bottom: 4mm; }}
.org {{ display: flex; gap: 4mm; align-items: center; }}
.logo {{ height: 15mm; width: auto; max-width: 40mm; object-fit: contain; }}
.org-name {{ font-family: {head}; font-size: 12pt; font-weight: 500; margin: 0 0 0.8mm; }}
.org-line {{ font-size: 8pt; color: {b['muted']}; margin: 0; line-height: 1.45; }}
.titlebar {{ display: flex; justify-content: space-between; align-items: flex-end; gap: 8mm; margin: 7mm 0 6mm; }}
.titlebar h1 {{ font-size: 24pt; line-height: 1.15; color: {b['primary']}; letter-spacing: 0.01em; }}
.doc-sub {{ margin: 1.5mm 0 0; color: {b['muted']}; font-size: 10.5pt; }}
.docmeta {{ border-collapse: collapse; font-size: 9pt; flex: none; }}
.docmeta td {{ padding: 0.6mm 0 0.6mm 4mm; white-space: nowrap; }}
.docmeta td:first-child {{ color: {b['muted']}; padding-left: 0; }}
.docmeta td:last-child {{ font-weight: 500; text-align: right; }}
.to {{ background: {b['tint']}; border-left: 0.8mm solid {b['primary']}; padding: 3mm 4mm; margin-bottom: 4mm; }}
.to p {{ margin: 0; font-size: 9pt; }}
.to .lbl {{ font-size: 7.5pt; text-transform: uppercase; letter-spacing: 0.08em; color: {b['muted']}; }}
.to .to-name {{ font-size: 11pt; font-weight: 500; margin: 0.5mm 0; }}
.subject {{ margin: 0 0 4mm; }}
.meta {{ display: grid; gap: 2mm 6mm; margin: 0 0 4mm; }}
.meta.c1 {{ grid-template-columns: 1fr; }} .meta.c2 {{ grid-template-columns: 1fr 1fr; }}
.meta.c3 {{ grid-template-columns: 1fr 1fr 1fr; }}
.meta span {{ display: block; font-size: 7.5pt; text-transform: uppercase; letter-spacing: 0.06em; color: {b['muted']}; }}
.meta b {{ font-weight: 400; }}
table.grid {{ width: 100%; border-collapse: collapse; margin: 2mm 0 2mm; font-size: 9pt; }}
table.grid thead {{ display: table-header-group; }}
table.grid th {{ background: {b['primary']}; color: #fff; font-weight: 500; padding: 2mm 2mm; font-size: 8.5pt; text-align: left; }}
table.grid td {{ padding: 2mm 2mm; border-bottom: 0.2mm solid {b['line']}; vertical-align: top; }}
table.grid tr {{ break-inside: avoid; }}
.c {{ text-align: center !important; }} .r, .right {{ text-align: right !important; }} .center {{ text-align: center !important; }}
td.r, td.right {{ font-variant-numeric: tabular-nums; white-space: nowrap; }}
.desc {{ display: block; color: {b['muted']}; font-size: 8.5pt; margin-top: 0.5mm; }}
.caption {{ font-size: 8pt; color: {b['muted']}; margin: 1mm 0 3mm; }}
.sumwrap {{ display: flex; justify-content: space-between; gap: 8mm; break-inside: avoid; break-before: avoid; }}
.sumnote {{ flex: 1; }}
.sums {{ border-collapse: collapse; font-size: 9.5pt; min-width: 72mm; }}
.sums td {{ padding: 1.3mm 2mm; }}
.sums td:last-child {{ text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }}
.sums .grand td {{ border-top: 0.4mm solid {b['text']}; font-weight: 500; font-size: 11.5pt; padding-top: 2mm; color: {b['primary']}; }}
.words {{ text-align: right; margin: 1.5mm 0 4mm; break-before: avoid; }}
.terms {{ font-size: 9pt; }}
.terms ol {{ padding-left: 5mm; }}
.box {{ border: 0.3mm solid {b['line']}; padding: 3mm 4mm; margin: 4mm 0; break-inside: avoid; }}
.box h3 {{ margin-top: 0; }} .box .meta {{ margin-bottom: 0; }}
.note {{ background: {b['tint']}; padding: 3mm 4mm; margin: 3mm 0; font-size: 9pt; break-inside: avoid; }}
.clause {{ margin-top: 5mm; }}
ol.sub {{ list-style: none; padding: 0; }}
ol.sub li {{ display: flex; gap: 2mm; }} ol.sub li span {{ flex: none; min-width: 9mm; }}
.sign {{ display: grid; gap: 8mm; margin-top: 9mm; text-align: center; break-inside: avoid; }}
.sign.n1 {{ grid-template-columns: 1fr 1fr; }} .sign.n1 > div {{ grid-column: 2; }}
.sign.n2 {{ grid-template-columns: 1fr 1fr; }} .sign.n3 {{ grid-template-columns: 1fr 1fr 1fr; }}
.sign.n4 {{ grid-template-columns: 1fr 1fr 1fr 1fr; }}
.sign p {{ margin: 0; }}
.sign .role {{ font-weight: 500; text-transform: uppercase; font-size: 9.5pt; }}
.sign .stitle {{ font-weight: 500; }}
.sign .hint {{ font-size: 8pt; color: {b['muted']}; font-style: italic; }}
.sign .space {{ height: 22mm; }}
.sign .sname {{ font-weight: 500; }}
.sign .recv {{ text-align: left; font-size: 8.5pt; }}
.pb {{ break-after: page; }}
/* thể thức hành chính */
.adm {{ display: grid; grid-template-columns: 42% 58%; text-align: center; margin-bottom: 6mm; }}
.adm p {{ margin: 0; line-height: 1.35; }}
.adm-l p {{ font-size: 12.5pt; }} .adm-org {{ font-weight: 700; }}
.adm-qh {{ font-weight: 700; font-size: 12.5pt; white-space: nowrap; }}
.adm-tn {{ font-weight: 700; font-size: 13.5pt; }}
.adm .rule {{ display: block; height: 0; border-top: 0.25mm solid #000; margin: 1mm auto 2.5mm; }}
.adm-l .rule {{ width: 22mm; }} .adm-r .rule {{ width: 56mm; }}
.adm-no {{ font-size: 13pt !important; }} .adm-subj {{ font-size: 12pt !important; margin-top: 1.5mm !important; }}
.adm-date {{ font-style: italic; font-size: 13.5pt; }}
.adm-title {{ text-align: center; margin: 4mm 0 5mm; }}
.adm-title h1 {{ font-size: 14pt; font-weight: 700; }}
.adm-sub {{ font-weight: 700; margin: 0; }}
.adm-to {{ text-align: center; margin: 2mm 0 6mm; }}
.adm-to.multi {{ display: flex; justify-content: center; gap: 2mm; text-align: left; }} .adm-to.multi p {{ margin: 0; }}
body.admin b, body.admin h1, body.admin h2, body.admin h3 {{ font-weight: 700; }}
body.admin h2 {{ font-size: 13.5pt; color: inherit; margin: 4mm 0 2mm; }}
body.admin h3 {{ font-size: 13.5pt; }}
body.admin main > p {{ text-align: justify; text-indent: 10mm; margin-bottom: 2.2mm; }}
body.admin table.grid, body.admin .terms, body.admin .note {{ font-size: 12pt; }}
body.admin table.grid th {{ background: none; color: inherit; font-weight: 700; border: 0.2mm solid #000; font-size: 12pt; text-align: center; }}
body.admin table.grid td {{ border: 0.2mm solid #000; }}
body.admin .sign .role, body.admin .sign .stitle, body.admin .sign .sname {{ font-weight: 700; font-size: 13.5pt; }}
body.admin .sign .recv {{ font-size: 11pt; }} body.admin .sign .hint {{ font-size: 11pt; }}
body.admin .caption, body.admin .desc {{ font-size: 11pt; }} body.admin .sums {{ font-size: 12pt; }}
body.admin .meta span {{ font-size: 10pt; }}
@media screen {{ html {{ background: #e9e9e6; }} body {{ width: 210mm; margin: 0 auto; background: #fff;
  padding: {self.margins(True)}; min-height: 297mm; }} }}
"""

    def margins(self, css=False):
        m = self.s.get("margins_mm") or ([20, 20, 20, 30] if self.admin else [16, 18, 18, 18])  # trên phải dưới trái
        if css:
            return " ".join(f"{x}mm" for x in m)
        return {"top": f"{m[0]}mm", "right": f"{m[1]}mm", "bottom": f"{m[2]}mm", "left": f"{m[3]}mm"}

    def html(self, fonts_href):
        link = "" if self.admin or not fonts_href else f"<link rel='stylesheet' href='{fonts_href}'>"
        head = self.head_admin() if self.admin else self.head_brand()
        cls = "admin" if self.admin else "brand"
        title = get(self.s, "doc.title") or self.t.get(self.type, "") or get(self.s, "doc.subject", "")
        return (f"<!doctype html><html lang='{self.lang}'><head><meta charset='utf-8'><title>{esc(str(title))}"
                f" {esc(str(get(self.s, 'doc.number', '')))}</title>{link}<style>{self.css()}</style></head>"
                f"<body class='{cls}'><main>{head}{self.to_block()}{self.body()}</main></body></html>")

    def footer_tpl(self):
        o, d = self.s.get("org", {}), self.s.get("doc", {})
        left = " · ".join(esc(str(x)) for x in (o.get("name"), d.get("number")) if x)
        if self.s.get("footer_note"):
            left = esc(self.s["footer_note"])
        m = self.margins()
        fam = "Times New Roman, serif" if self.admin else "Arial, sans-serif"
        return (f"<div style='font-size:7.5pt;font-family:{fam};color:#666;width:100%;padding:0 {m['right']} 0 {m['left']};"
                f"display:flex;justify-content:space-between'><span>{left}</span>"
                f"<span>{self.t['page']} <span class='pageNumber'></span>/<span class='totalPages'></span></span></div>")


# ---------- lint ----------
PLACEHOLDER = re.compile(r"\[[^\]]{0,40}\]|\bTODO\b|\bTBD\b|x{3,}|\.{5,}|_{4,}|lorem ipsum", re.I)


def walk_text(o, path=""):
    if isinstance(o, str):
        yield path, o
    elif isinstance(o, dict):
        for k, v in o.items():
            yield from walk_text(v, f"{path}.{k}" if path else k)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from walk_text(v, f"{path}[{i}]")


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


def lint(spec, today=None):
    errs, warns, infos = [], [], []
    typ = spec.get("type", "quote")
    if typ not in REQUIRED:
        errs.append(f"type '{typ}' không hỗ trợ (dùng: {', '.join(REQUIRED)})")
        typ = "quote"
    if not get(spec, "org.name"):
        errs.append("Thiếu org.name (tên đơn vị phát hành)")
    for f in REQUIRED[typ]:
        if not get(spec, f):
            errs.append(f"Thiếu {f} (bắt buộc với loại {typ})")
    blocks = spec.get("blocks", [])
    if not blocks:
        errs.append("Tài liệu chưa có khối nội dung (blocks)")
    kinds = [b.get("type") for b in blocks]
    d0, d1 = parse_date(get(spec, "doc.date")), parse_date(get(spec, "doc.valid_until"))
    if get(spec, "doc.date") and not d0:
        errs.append("doc.date phải theo dạng YYYY-MM-DD")
    if get(spec, "doc.valid_until") and not d1:
        errs.append("doc.valid_until phải theo dạng YYYY-MM-DD")
    if d0 and d1 and d1 < d0:
        errs.append("Ngày hiệu lực (valid_until) trước ngày lập")
    today = today or datetime.date.today()
    if d1 and d1 < today:
        warns.append(f"Tài liệu đã hết hiệu lực từ {fmt_date(str(d1))}")
    # mã số thuế, điện thoại, email
    for who in ("org", "to"):
        tax = get(spec, who + ".tax_code")
        if tax and not re.fullmatch(r"\d{10}(-\d{3})?|\d{12}", str(tax).strip()):
            warns.append(f"{who}.tax_code '{tax}' không đúng dạng thường gặp (10 số, 10 số-3 số, hoặc 12 số)")
        ph = get(spec, who + ".phone")
        if ph and not re.fullmatch(r"(\+84|0)[\d .\-]{8,13}|(1[89]00)[\d .]{4,6}", str(ph).strip()):
            warns.append(f"{who}.phone '{ph}' có dạng lạ")
        em = get(spec, who + ".email")
        if em and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[A-Za-z]{2,}", str(em).strip()):
            errs.append(f"{who}.email '{em}' sai dạng")
    if typ in ("quote", "payment") and not get(spec, "org.tax_code"):
        warns.append("Thiếu mã số thuế của đơn vị phát hành (org.tax_code)")
    logo = get(spec, "org.logo")
    if spec.get("layout") != "admin" and not logo:
        infos.append("Chưa có logo (org.logo)")
    # chữ
    sample = False
    for path, t in walk_text(spec):
        if t != unicodedata.normalize("NFC", t):
            errs.append(f"{path}: chữ chưa ở dạng NFC (dấu tổ hợp rời) - chuẩn hoá trước khi dựng")
        m = PLACEHOLDER.search(t)
        if m and not path.startswith("brand"):
            warns.append(f"{path}: còn chỗ trống chưa điền '{m.group(0)}'")
        if "example.com" in t or "example.vn" in t:
            sample = True
        if "  " in t.strip():
            infos.append(f"{path}: có hai dấu cách liền nhau")
        if path.endswith(".text") and len(t.split()) > 130 and "\n" not in t:
            infos.append(f"{path}: đoạn dài {len(t.split())} tiếng - tách đoạn hoặc chuyển thành gạch đầu dòng")
    if sample:
        warns.append("Còn địa chỉ mẫu example.com")
    # bảng hàng
    n_items = 0
    for i, b in enumerate(blocks):
        if b.get("type") != "items":
            continue
        n_items += 1
        nd = 0 if spec.get('currency', 'VND') == 'VND' else 2
        rows, tot = compute_items(b, nd)
        if not rows:
            errs.append(f"blocks[{i}]: bảng hàng rỗng")
        rates = set()
        for j, r in enumerate(rows, 1):
            where = f"blocks[{i}] dòng {j}"
            if not r.get("name"):
                errs.append(f"{where}: thiếu tên hạng mục")
            if r["_qty"] <= 0:
                errs.append(f"{where}: số lượng phải > 0")
            if r["_price"] < 0:
                errs.append(f"{where}: đơn giá âm")
            if r["_price"] == 0:
                warns.append(f"{where}: đơn giá bằng 0 - nếu tặng kèm, ghi rõ trong mô tả")
            if not r.get("unit"):
                warns.append(f"{where}: thiếu đơn vị tính")
            dp = float(r.get("discount_pct", 0) or 0)
            if dp < 0 or dp > 100:
                errs.append(f"{where}: chiết khấu {vn(dp, 1)}% ngoài 0-100")
            rates.add(r["_rate"])
            if r["_rate"] is not None and float(r["_rate"]) not in VAT_COMMON:
                warns.append(f"{where}: mức thuế GTGT {r['_rate']}% không thuộc các mức thường gặp - kiểm quy định hiện hành")
        if None in rates and len(rates) > 1:
            infos.append(f"blocks[{i}]: có dòng không ghi thuế GTGT (hiện 'KCT') lẫn dòng có thuế - kiểm lại")
        if rates == {None} and typ == "quote":
            warns.append(f"blocks[{i}]: chưa nêu thuế GTGT - người nhận không biết giá đã gồm thuế hay chưa")
        exp = b.get("expect_total")
        if exp is not None and round(float(exp), nd) != round(tot["total"], nd):
            errs.append(f"blocks[{i}]: tổng tính được {vn(tot['total'], nd)} khác expect_total {vn(float(exp), nd)}")
        if exp is None:
            infos.append(f"blocks[{i}]: tổng thanh toán {vn(tot['total'], nd)} {spec.get('currency', 'VND')} "
                         f"(thêm expect_total để đối chiếu với bảng tính gốc)")
    if typ in ("quote", "payment") and not n_items:
        errs.append(f"Loại {typ} cần ít nhất một khối items")
    if typ == "quote" and "terms" not in kinds:
        warns.append("Báo giá chưa có khối terms (thanh toán, giao hàng, bảo hành, phạm vi)")
    if typ == "payment" and "bank" not in kinds:
        warns.append("Đề nghị thanh toán chưa có khối bank (thông tin chuyển khoản)")
    if "bank" in kinds:
        infos.append("Có thông tin chuyển khoản - đối chiếu từng chữ số với nguồn chính thức trước khi gửi")
    if typ in ("letter", "minutes", "agreement", "quote", "proposal") and "signatures" not in kinds:
        (warns if typ in ("letter", "minutes", "agreement") else infos).append("Chưa có khối signatures (người ký/ đại diện)")
    if typ == "agreement":
        if "clauses" not in kinds:
            warns.append("Thoả thuận chưa có khối clauses (các điều khoản)")
        infos.append("Thoả thuận/ hợp đồng: đây là khung trình bày - nội dung cần người có chuyên môn pháp lý rà soát")
    if typ == "minutes" and "meta" not in kinds:
        warns.append("Biên bản chưa có khối meta (thời gian, địa điểm, thành phần)")
    for i, b in enumerate(blocks):
        if b.get("type") == "signatures":
            for p in b.get("parties", []):
                if not p.get("name"):
                    infos.append(f"blocks[{i}]: bên ký '{p.get('role', '')}' chưa có họ tên")
        if b.get("type") == "table":
            nc = len(b.get("columns", []))
            for j, r in enumerate(b.get("rows", []), 1):
                if len(r) != nc:
                    errs.append(f"blocks[{i}] dòng {j}: {len(r)} ô, tiêu đề có {nc} cột")
            if nc > 7:
                warns.append(f"blocks[{i}]: bảng {nc} cột - khó đọc trên A4 dọc, tách bảng hoặc bỏ cột")
    if kinds and kinds[-1] == "pagebreak":
        warns.append("Khối cuối là pagebreak - sẽ sinh trang trắng")
    pr = get(spec, "brand.primary")
    if pr and re.fullmatch(r"#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})", pr):
        c = contrast(pr, "#FFFFFF")
        if c < 4.5:
            warns.append(f"brand.primary {pr} tương phản với trắng {vn(c, 1)}:1 < 4,5:1 - tiêu đề bảng và tiêu đề khó đọc")
    return errs, warns, infos


def report(errs, warns, infos):
    seen = set()
    for tag, arr in (("THÔNG TIN", infos), ("CẢNH BÁO", warns), ("LỖI", errs)):
        for m in arr:
            if (tag, m) not in seen:
                seen.add((tag, m))
                print(f"{tag} {m}")
    if not errs and not warns:
        print("Không phát hiện lỗi. Vẫn đọc lại bản PDF và nhờ một người khác soát số trước khi gửi.")
    return 1 if errs else 0


# ---------- lệnh ----------
FIT_JS = """() => {
  const out = [], w = document.querySelector('main').getBoundingClientRect();
  document.querySelectorAll('main *').forEach(e => {
    const r = e.getBoundingClientRect();
    if (r.width && (r.right > w.right + 1.5 || r.left < w.left - 1.5))
      out.push((e.className || e.tagName) + ': ' + (e.textContent || '').trim().slice(0, 40));
  });
  document.querySelectorAll('img').forEach(i => { if (!i.naturalWidth) out.push('ảnh không tải được: ' + i.getAttribute('src')); });
  return out.slice(0, 8);
}"""


PAGES_JS = """(H) => {
  const main = document.querySelector('main'), top0 = main.getBoundingClientRect().top;
  let off = 0; const out = [];
  const place = (e, label) => {
    const r = e.getBoundingClientRect();
    if (!r.height) return;
    let t = r.top - top0 + off, b = r.bottom - top0 + off;
    if (Math.floor(t / H) !== Math.floor((b - 1) / H) && r.height < H) {
      const push = Math.ceil(t / H) * H - t; off += push; t += push; b += push;
    }
    if (label) out.push({k: label, p: Math.floor(t / H) + 1, e: Math.floor((b - 1) / H) + 1});
  };
  for (const e of main.children) {
    if (e.classList.contains('pb')) {
      const t = e.getBoundingClientRect().top - top0 + off; off += Math.ceil(t / H) * H - t; continue;
    }
    if (e.tagName === 'TABLE' && e.classList.contains('grid')) {
      const before = out.length;
      e.querySelectorAll('tr').forEach(tr => place(tr, 'tr'));
      const rows = out.splice(before);
      if (rows.length) out.push({k: 'table', p: rows[0].p, e: rows[rows.length - 1].e});
      continue;
    }
    place(e, (e.className || e.tagName).toString().split(' ')[0].toLowerCase());
  }
  return out;
}"""


def load(path):
    p = pathlib.Path(path)
    return json.loads(p.read_text(encoding="utf-8")), p.parent


def cmd_build(a):
    spec, base = load(a.spec)
    errs, warns, infos = lint(spec)
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    name = re.sub(r"[^A-Za-z0-9_.-]+", "-", str(spec.get("name") or get(spec, "doc.number") or pathlib.Path(a.spec).stem)).strip("-")
    doc = Doc(spec, base)
    logo = get(spec, "org.logo")
    if logo and not re.match(r"https?:|data:", logo):
        src = (base / logo)
        if src.exists():
            shutil.copyfile(src, out / src.name)
            spec["org"]["logo"] = src.name
        else:
            errs.append(f"Không thấy tệp logo {src}")
            spec["org"].pop("logo")
    fonts_href = ""
    if not doc.admin:
        fd = out / "fonts"
        if not fd.exists():
            shutil.copytree(ASSETS / "fonts", fd)
        fonts_href = "fonts/fonts.css"
    hp = out / (name + ".html")
    hp.write_text(doc.html(fonts_href), encoding="utf-8")
    print(f"HTML -> {hp}")
    for tot in doc.totals:
        print(f"Tổng thanh toán: {vn(tot['total'], doc.dec)} {doc.cur}" + (f" ({money_words(tot['total'])})" if doc.cur == "VND" else ""))
    if not a.no_pdf:
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            print("CẢNH BÁO chưa cài playwright - bỏ qua PDF (py -m pip install playwright)")
            return report(errs, warns, infos)
        with sync_playwright() as p:
            br = _launch_browser(p, args=["--allow-file-access-from-files"])
            pg = br.new_page(viewport={"width": 794, "height": 1123})
            pg.goto(hp.resolve().as_uri())
            pg.wait_for_load_state("networkidle")
            pg.evaluate("() => document.fonts.ready.then(() => true)")
            for m in pg.evaluate(FIT_JS):
                errs.append(f"Tràn lề: {m}")
            mm = [float(x[:-2]) for x in (doc.margins()[k] for k in ("top", "right", "bottom", "left"))]
            pg.emulate_media(media="print")
            pg.set_viewport_size({"width": round((210 - mm[1] - mm[3]) * 96 / 25.4), "height": 1123})
            flow = pg.evaluate(PAGES_JS, (297 - mm[0] - mm[2]) * 96 / 25.4)
            pg.emulate_media(media="screen")
            pg.set_viewport_size({"width": 794, "height": 1123})
            if flow:
                last = flow[-1]["e"]
                tail = [f["k"] for f in flow if f["p"] == last]
                if last > 1 and tail == ["sign"]:
                    warns.append(f"Khối chữ ký rơi một mình sang trang {last} - rút gọn nội dung để vừa trang trước, "
                                 "hoặc đưa thêm nội dung (điều khoản, thông tin thanh toán) sang cùng trang chữ ký")
                elif last > 1 and len(tail) <= 2 and not set(tail) & {"sign", "table"}:
                    infos.append(f"Trang {last} chỉ có {len(tail)} khối ngắn ({', '.join(tail)}) - cân nhắc rút gọn cho vừa {last - 1} trang")
                for i, f in enumerate(flow[:-1]):
                    if f["k"] == "table" and flow[i + 1]["k"] == "sumwrap" and flow[i + 1]["p"] != f["e"]:
                        warns.append(f"Dòng tổng tiền rơi sang trang {flow[i + 1]['p']}, tách khỏi bảng hàng - thêm khối "
                                     "pagebreak trước bảng hoặc rút gọn phần phía trên")
                print("Ước lượng ngắt trang: " + "; ".join(
                    f"trang {n}: " + ", ".join(f["k"] for f in flow if f["p"] == n) for n in range(1, last + 1)
                    if any(f["p"] == n for f in flow)))
            pdf = out / (name + ".pdf")
            pg.pdf(path=str(pdf), format="A4", print_background=True, margin=doc.margins(),
                   display_header_footer=True, header_template="<span></span>", footer_template=doc.footer_tpl())
            data = pdf.read_bytes()
            pages = len(re.findall(rb"/Type\s*/Page[^s]", data))
            print(f"PDF -> {pdf} ({pages} trang, {vn(len(data) / 1024, 1)} KB)")
            if a.png:
                png = out / "preview.png"
                pg.screenshot(path=str(png), full_page=True)
                print(f"Ảnh xem thử (dòng chảy liên tục, không ngắt trang) -> {png}")
            br.close()
    return report(errs, warns, infos)


def cmd_check(a):
    spec, _ = load(a.spec)
    return report(*lint(spec))


def cmd_words(a):
    for n in a.number:
        v = int(re.sub(r"[^\d-]", "", n) or 0)
        print(f"{vn(v)}: {money_words(v)}")
    return 0


def main():
    ap = argparse.ArgumentParser(description="Dựng và kiểm tài liệu doanh nghiệp A4")
    sp = ap.add_subparsers(dest="cmd", required=True)
    b = sp.add_parser("build")
    b.add_argument("spec")
    b.add_argument("--out", default="out")
    b.add_argument("--png", action="store_true")
    b.add_argument("--no-pdf", action="store_true")
    b.set_defaults(fn=cmd_build)
    c = sp.add_parser("check")
    c.add_argument("spec")
    c.set_defaults(fn=cmd_check)
    w = sp.add_parser("words")
    w.add_argument("number", nargs="+")
    w.set_defaults(fn=cmd_words)
    a = ap.parse_args()
    sys.exit(a.fn(a))


if __name__ == "__main__":
    main()
