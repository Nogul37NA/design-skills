"""mailkit.py - dựng và kiểm email HTML (newsletter, khuyến mãi, giao dịch) chạy được trên Gmail, Outlook, Apple Mail.
Chỉ thư viện chuẩn; --png cần Microsoft Edge + `py -m pip install playwright`.

  py mailkit.py build email.json --out out [--png]
        # email.html (bảng lồng, CSS inline, nút chống vỡ, cột co giãn, chế độ tối, preheader, ghost table cho Outlook)
        # email.txt (bản chữ thuần), preview/: desktop, mobile, tối, tắt ảnh + previews.png ghép
  py mailkit.py check out/email.html [--send]
        # lint: dung lượng (Gmail cắt > 102 KB), alt, ảnh tương đối/ SVG, link rỗng/ http, hủy đăng ký,
        #       preheader, tiêu đề, chữ nhỏ, bề rộng, thẻ/ CSS không hỗ trợ, biến {{ }} lệch, tỉ lệ chữ/ ảnh
        #       --send: chế độ gửi thật (ảnh phải là URL https tuyệt đối, không còn example.com)

Mã thoát: 1 nếu có LỖI. Kiểm tự động không thay được việc gửi thử tới hộp thư thật/ dịch vụ xem trước nhiều trình đọc mail.
"""
import argparse
import html
import json
import pathlib
import re
import sys
import unicodedata
import urllib.parse
from html.parser import HTMLParser

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

HERE = pathlib.Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets"
esc = html.escape
W = 600          # bề rộng email chuẩn
PAD = 32         # lề trong desktop

DEFAULT = {
    "bg": "#F2F2F0", "surface": "#FFFFFF", "text": "#222222", "muted": "#5F5F5A", "primary": "#1F4F8A",
    "on_primary": "#FFFFFF", "accent": "#B3261E", "border": "#E3E3DE",
    "font": "Arial, Helvetica, sans-serif", "heading_font": "Arial, Helvetica, sans-serif",
    "dark": {"bg": "#121212", "surface": "#1E1E1E", "text": "#ECECEC", "muted": "#B5B5B0", "primary": "#8DB5E8",
             "on_primary": "#0E1A2B", "border": "#333333"},
}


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


class Ctx:
    def __init__(self, spec, local=False, base_dir=None):
        self.s = spec
        b = dict(DEFAULT)
        b.update({k: v for k, v in spec.get("brand", {}).items() if k != "dark"})
        dk = dict(DEFAULT["dark"])
        dk.update(spec.get("brand", {}).get("dark", {}))
        b["dark"] = dk
        for f in ("font", "heading_font"):  # thuộc tính style dùng nháy đơn -> tên phông phải dùng nháy kép
            b[f] = b[f].replace("'", '"')
        self.b = b
        self.local = local
        self.base_dir = base_dir
        self.utm = spec.get("utm", {})

    def img(self, f):
        if re.match(r"https?://", f):
            return f
        if self.local and self.base_dir and (self.base_dir / f).exists():
            return (self.base_dir / f).resolve().as_uri()
        return self.s.get("asset_base", "") + f

    def url(self, u):
        if not u or "{{" in u or not re.match(r"https?://", u) or not self.utm:
            return u
        p = urllib.parse.urlsplit(u)
        q = urllib.parse.parse_qsl(p.query)
        have = {k for k, _ in q}
        q += [(k, v) for k, v in self.utm.items() if k not in have]
        return urllib.parse.urlunsplit((p.scheme, p.netloc, p.path, urllib.parse.urlencode(q), p.fragment))


def font(c, kind="body"):
    return c.b["heading_font"] if kind == "h" else c.b["font"]


def p_style(c, size=16, color=None, kind="body", weight=400, lh=1.6, extra=""):
    return (f"margin:0;font-family:{font(c, kind)};font-size:{size}px;line-height:{lh};font-weight:{weight};"
            f"color:{color or c.b['text']};{extra}")


def rich(t):
    """Chữ có **đậm** và [chữ](url); còn lại thoát HTML."""
    t = esc(t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    return t


def links_in(c, t):
    def rep(m):
        return (f"<a href='{esc(c.url(html.unescape(m.group(2))), True)}' class='dm-link' "
                f"style='color:{c.b['primary']};text-decoration:underline'>{m.group(1)}</a>")
    return re.sub(r"\[([^\]]+)\]\(([^)]+)\)", rep, t)


def para(c, t, **kw):
    return links_in(c, rich(t))


def button(c, b, align="left", full=False):
    bg, fg = b.get("bg", c.b["primary"]), b.get("color", c.b["on_primary"])
    u = esc(c.url(b["url"]), True)
    w = "width:100%;" if full else ""
    return (f"<table role='presentation' cellspacing='0' cellpadding='0' border='0' align='{align}' style='margin:0;{w}'><tr>"
            f"<td align='center' bgcolor='{bg}' class='dm-btn' style='border-radius:6px;background:{bg};mso-padding-alt:14px 28px'>"
            f"<a href='{u}' class='dm-btn-a' style='display:inline-block;padding:14px 28px;font-family:{c.b['font']};font-size:16px;"
            f"line-height:1.2;font-weight:600;color:{fg};text-decoration:none;border-radius:6px;{w}box-sizing:border-box'>"
            f"{esc(b['label'])}</a></td></tr></table>")


def row(inner, pad_top=0, pad_bottom=24, cls="px", style=""):
    return (f"<tr><td class='{cls}' style='padding:{pad_top}px {PAD}px {pad_bottom}px {PAD}px;{style}'>{inner}</td></tr>")


def image(c, src, alt, width, height=None, link=None, radius=0, cls="fluid"):
    h = f" height='{height}'" if height else ""
    tag = (f"<img src='{esc(c.img(src), True)}' width='{width}'{h} alt='{esc(alt, True)}' class='{cls}' "
           f"style='display:block;width:100%;max-width:{width}px;height:auto;border:0;outline:none;text-decoration:none;"
           f"border-radius:{radius}px;font-family:{c.b['font']};font-size:14px;color:{c.b['muted']}'>")
    if link:
        return f"<a href='{esc(c.url(link), True)}' style='display:block'>{tag}</a>"
    return tag


# ---------------------------------------------------------------- khối
def b_header(c, k):
    logo = image(c, k["logo"], k.get("alt", c.s.get("from_name", "")), k.get("logo_w", 140), k.get("logo_h"),
                 k.get("link"), cls="")
    align = k.get("align", "center")
    extra = ""
    if k.get("view_online"):
        extra = (f"<p style='{p_style(c, 12, c.b['muted'], extra='padding-top:10px')}' class='dm-muted'>"
                 f"<a href='{esc(k['view_online'], True)}' class='dm-muted' style='color:{c.b['muted']}'>Xem email trên trình duyệt</a></p>")
    inner = f"<table role='presentation' align='{align}' cellspacing='0' cellpadding='0' border='0'><tr><td>{logo}</td></tr></table>"
    band = f"background:{k['bg']};" if k.get("bg") else ""  # dải nền cố định (không đổi ở chế độ tối) giữ logo tối đọc được
    return row(f"<div style='text-align:{align}'>{inner}</div>{extra}", 28, 24, cls="px", style=band)


def b_hero(c, k):
    out = ""
    if k.get("image"):
        out += f"<tr><td style='padding:0'>{image(c, k['image'], k.get('alt', ''), W, k.get('image_h'), k.get('link'))}</td></tr>"
    inner = ""
    if k.get("eyebrow"):
        inner += f"<p class='dm-accent' style='{p_style(c, 13, c.b['accent'], weight=600, extra='letter-spacing:.08em;text-transform:uppercase;padding-bottom:8px')}'>{esc(k['eyebrow'])}</p>"
    if k.get("title"):
        inner += f"<h1 class='dm-text h1' style='{p_style(c, 32, kind='h', weight=500, lh=1.25)}'>{esc(k['title'])}</h1>"
    if k.get("text"):
        inner += f"<p class='dm-text' style='{p_style(c, 17, extra='padding-top:12px')}'>{para(c, k['text'])}</p>"
    if k.get("button"):
        inner += f"<div style='padding-top:24px'>{button(c, k['button'], 'left')}</div>"
    if inner:
        out += row(inner, 32, 32)
    return out


def b_text(c, k):
    inner = ""
    if k.get("title"):
        inner += f"<h2 class='dm-text h2' style='{p_style(c, 22, kind='h', weight=500, lh=1.3, extra='padding-bottom:10px')}'>{esc(k['title'])}</h2>"
    ps = k.get("text", [])
    if isinstance(ps, str):
        ps = [ps]
    for i, t in enumerate(ps):
        pt = "padding-top:12px" if i else ""
        inner += f"<p class='dm-text' style='{p_style(c, 16, extra=pt)}'>{para(c, t)}</p>"
    for it in k.get("list", []):
        inner += (f"<p class='dm-text' style='{p_style(c, 16, extra='padding:6px 0 0 18px;text-indent:-18px')}'>"
                  f"&bull;&nbsp;&nbsp;{para(c, it)}</p>")
    return row(inner, 8, 24)


def b_button(c, k):
    align = k.get("align", "center")
    return row(f"<div style='text-align:{align}'>{button(c, k, align)}</div>", 0, 28)


def b_columns(c, k):
    items = k["items"]
    n = len(items)
    gap = 16
    colw = (W - 2 * PAD - gap * (n - 1)) // n
    cells, ghost = [], []
    for i, it in enumerate(items):
        body = ""
        if it.get("image"):
            body += f"<div style='padding-bottom:12px'>{image(c, it['image'], it.get('alt', ''), colw, None, (it.get('link') or {}).get('url'), 6)}</div>"
        if it.get("title"):
            body += f"<h3 class='dm-text' style='{p_style(c, 18, kind='h', weight=500, lh=1.3)}'>{esc(it['title'])}</h3>"
        if it.get("price"):
            body += f"<p class='dm-accent' style='{p_style(c, 16, c.b['accent'], weight=600, extra='padding-top:4px')}'>{esc(it['price'])}</p>"
        if it.get("text"):
            body += f"<p class='dm-muted' style='{p_style(c, 15, c.b['muted'], extra='padding-top:6px')}'>{para(c, it['text'])}</p>"
        if it.get("link"):
            lk = it["link"]
            body += (f"<p style='{p_style(c, 15, extra='padding-top:10px')}'><a href='{esc(c.url(lk['url']), True)}' class='dm-link' "
                     f"style='color:{c.b['primary']};font-weight:600;text-decoration:underline'>{esc(lk['label'])}</a></p>")
        mr = gap if i < n - 1 else 0
        cells.append(f"<div class='col' style='display:inline-block;width:100%;max-width:{colw}px;vertical-align:top;margin-right:{mr}px'>"
                     f"<table role='presentation' width='100%' cellspacing='0' cellpadding='0' border='0'><tr>"
                     f"<td class='col-td' style='padding:0 0 20px 0;font-size:16px;text-align:left'>{body}</td></tr></table></div>")
        ghost.append(colw)
    html_ = ""
    for i, cell in enumerate(cells):
        if i == 0:
            html_ += f"<!--[if mso]><table role='presentation' width='100%' cellspacing='0' cellpadding='0'><tr><td width='{ghost[0]}' valign='top'><![endif]-->"
        else:
            html_ += f"<!--[if mso]></td><td width='{gap}'></td><td width='{ghost[i]}' valign='top'><![endif]-->"
        html_ += cell
    html_ += "<!--[if mso]></td></tr></table><![endif]-->"
    title = ""
    if k.get("title"):
        title = row(f"<h2 class='dm-text h2' style='{p_style(c, 22, kind='h', weight=500, lh=1.3)}'>{esc(k['title'])}</h2>", 8, 16)
    return title + f"<tr><td class='px cols' style='padding:0 {PAD}px 8px {PAD}px;font-size:0;text-align:left'>{html_}</td></tr>"


def b_quote(c, k):
    inner = (f"<p class='dm-text' style='{p_style(c, 20, kind='h', lh=1.45, extra='font-style:italic')}'>&ldquo;{esc(k['text'])}&rdquo;</p>"
             + (f"<p class='dm-muted' style='{p_style(c, 14, c.b['muted'], extra='padding-top:10px')}'>{esc(k['by'])}</p>" if k.get("by") else ""))
    return row(f"<table role='presentation' width='100%' cellspacing='0' cellpadding='0' border='0'><tr>"
               f"<td class='dm-border' style='border-left:3px solid {c.b['accent']};padding:4px 0 4px 18px'>{inner}</td></tr></table>", 4, 28)


def b_divider(c, k):
    return row(f"<table role='presentation' width='100%' cellspacing='0' cellpadding='0' border='0'><tr>"
               f"<td class='dm-border' style='border-top:1px solid {c.b['border']};font-size:0;line-height:0;height:1px'>&nbsp;</td></tr></table>", 4, 24)


def b_spacer(c, k):
    h = k.get("h", 16)
    return f"<tr><td style='height:{h}px;font-size:0;line-height:0'>&nbsp;</td></tr>"


def b_footer(c, k):
    m = c.b["muted"]
    parts = []
    if k.get("social"):
        parts.append(" &nbsp;·&nbsp; ".join(
            f"<a href='{esc(c.url(s['url']), True)}' class='dm-muted' style='color:{m};text-decoration:underline'>{esc(s['label'])}</a>"
            for s in k["social"]))
    if k.get("company"):
        parts.append(f"<strong>{esc(k['company'])}</strong>")
    if k.get("address"):
        parts.append(esc(k["address"]))
    if k.get("contact"):
        parts.append(esc(k["contact"]))
    if k.get("reason"):
        parts.append(esc(k["reason"]))
    links = []
    if k.get("unsubscribe"):
        links.append(f"<a href='{esc(k['unsubscribe'], True)}' class='dm-muted' style='color:{m};text-decoration:underline'>{esc(k.get('unsubscribe_label', 'Hủy đăng ký'))}</a>")
    if k.get("preferences"):
        links.append(f"<a href='{esc(k['preferences'], True)}' class='dm-muted' style='color:{m};text-decoration:underline'>Tuỳ chỉnh loại email nhận</a>")
    if links:
        parts.append(" &nbsp;·&nbsp; ".join(links))
    inner = "".join(f"<p class='dm-muted' style='{p_style(c, 13, m, lh=1.6, extra='padding-top:8px' if i else '')}'>{p}</p>"
                    for i, p in enumerate(parts))
    return (f"<tr><td class='px dm-footer' style='padding:24px {PAD}px 32px {PAD}px;background:{c.b['bg']};text-align:center'>{inner}</td></tr>")


BLOCKS = {"header": b_header, "hero": b_hero, "text": b_text, "button": b_button, "columns": b_columns,
          "quote": b_quote, "divider": b_divider, "spacer": b_spacer, "footer": b_footer}


def css(c):
    d = c.b["dark"]
    return f"""
:root{{color-scheme:light dark;supported-color-schemes:light dark}}
body{{margin:0!important;padding:0!important;width:100%!important;-webkit-text-size-adjust:100%;-ms-text-size-adjust:100%}}
table,td{{mso-table-lspace:0pt;mso-table-rspace:0pt}} img{{-ms-interpolation-mode:bicubic}}
a[x-apple-data-detectors]{{color:inherit!important;text-decoration:none!important}}
@media screen and (max-width:620px){{
  .container{{width:100%!important}}
  .px{{padding-left:20px!important;padding-right:20px!important}}
  .col{{max-width:100%!important;display:block!important;margin-right:0!important}}
  .col .fluid{{max-width:100%!important}}
  .h1{{font-size:26px!important}} .h2{{font-size:20px!important}}
}}
@media (prefers-color-scheme:dark){{
  .dm-bg{{background:{d['bg']}!important}} .dm-surface{{background:{d['surface']}!important}}
  .dm-text{{color:{d['text']}!important}} .dm-muted{{color:{d['muted']}!important}}
  .dm-link{{color:{d['primary']}!important}} .dm-accent{{color:{d.get('accent', d['primary'])}!important}}
  .dm-btn{{background:{d['primary']}!important}} .dm-btn-a{{color:{d['on_primary']}!important}}
  .dm-border{{border-color:{d['border']}!important}} .dm-footer{{background:{d['bg']}!important}}
}}
[data-ogsc] .dm-text{{color:{d['text']}!important}} [data-ogsc] .dm-muted{{color:{d['muted']}!important}}
[data-ogsb] .dm-surface{{background:{d['surface']}!important}} [data-ogsb] .dm-bg{{background:{d['bg']}!important}}
"""


def merge(t, sample):
    return re.sub(r"\{\{\s*(\w+)\s*\}\}", lambda m: str(sample.get(m.group(1), m.group(0))), t)


def render(spec, local=False, base_dir=None):
    c = Ctx(spec, local, base_dir)
    rows = "".join(BLOCKS[k["type"]](c, k) for k in spec["blocks"])
    pre = esc(spec.get("preheader", ""))
    filler = "&#847;&zwnj;&nbsp;" * 60
    webfont = ""
    if spec.get("brand", {}).get("webfont_url") and not local:
        webfont = (f"<!--[if !mso]><!--><link href='{esc(spec['brand']['webfont_url'], True)}' rel='stylesheet'><!--<![endif]-->")
    if local:
        webfont = f"<link rel='stylesheet' href='{(ASSETS / 'fonts' / 'fonts.css').resolve().as_uri()}'>"
    lang = spec.get("lang", "vi")
    doc = f"""<!DOCTYPE html>
<html lang="{lang}" xmlns="http://www.w3.org/1999/xhtml" xmlns:v="urn:schemas-microsoft-com:vml" xmlns:o="urn:schemas-microsoft-com:office:office">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="X-UA-Compatible" content="IE=edge">
<meta name="x-apple-disable-message-reformatting">
<meta name="format-detection" content="telephone=no, date=no, address=no, email=no, url=no">
<meta name="color-scheme" content="light dark">
<meta name="supported-color-schemes" content="light dark">
<title>{esc(spec.get('subject', ''))}</title>
<!--[if mso]><noscript><xml><o:OfficeDocumentSettings><o:PixelsPerInch>96</o:PixelsPerInch></o:OfficeDocumentSettings></xml></noscript><![endif]-->
{webfont}
<style>{css(c)}</style>
</head>
<body class="dm-bg" style="margin:0;padding:0;background:{c.b['bg']}">
<div style="display:none;font-size:1px;line-height:1px;max-height:0;max-width:0;opacity:0;overflow:hidden;mso-hide:all">{pre}{filler}</div>
<div role="article" aria-roledescription="email" aria-label="{esc(spec.get('subject', ''), True)}" lang="{lang}">
<table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" class="dm-bg" style="background:{c.b['bg']}">
<tr><td align="center" style="padding:24px 8px">
<!--[if mso]><table role="presentation" width="{W}" align="center" cellspacing="0" cellpadding="0" border="0"><tr><td><![endif]-->
<table role="presentation" class="container dm-surface" width="{W}" cellspacing="0" cellpadding="0" border="0" style="width:100%;max-width:{W}px;margin:0 auto;background:{c.b['surface']};border-radius:8px;overflow:hidden">
{rows}
</table>
<!--[if mso]></td></tr></table><![endif]-->
</td></tr></table>
</div>
</body>
</html>
"""
    if local:
        doc = merge(doc, spec.get("sample", {}))
    return doc


def upper_keep(t):
    """Viết hoa nhưng giữ nguyên biến {{ ... }}."""
    return "".join(x if x.startswith("{{") else x.upper() for x in re.split(r"(\{\{.*?\}\})", t))


def plain(spec):
    c = Ctx(spec)
    L = []

    def strip(t):
        t = re.sub(r"\*\*(.+?)\*\*", r"\1", t)
        return re.sub(r"\[([^\]]+)\]\(([^)]+)\)", lambda m: f"{m.group(1)} ({c.url(m.group(2))})", t)
    for k in spec["blocks"]:
        t = k["type"]
        if t == "header":
            L.append(upper_keep(spec.get("from_name", k.get("alt", ""))))
            if k.get("view_online"):
                L.append(f"Xem trên trình duyệt: {k['view_online']}")
        elif t == "hero":
            for f in ("eyebrow", "title"):
                if k.get(f):
                    L.append(upper_keep(k[f]) if f == "title" else k[f])
            if k.get("text"):
                L.append(strip(k["text"]))
            if k.get("button"):
                L.append(f"{k['button']['label']}: {c.url(k['button']['url'])}")
        elif t == "text":
            if k.get("title"):
                L.append(upper_keep(k["title"]))
            ps = k.get("text", [])
            L += [strip(p) for p in ([ps] if isinstance(ps, str) else ps)]
            L += [f"- {strip(x)}" for x in k.get("list", [])]
        elif t == "button":
            L.append(f"{k['label']}: {c.url(k['url'])}")
        elif t == "columns":
            if k.get("title"):
                L.append(upper_keep(k["title"]))
            for it in k["items"]:
                s = "* " + it.get("title", "")
                if it.get("price"):
                    s += f" - {it['price']}"
                L.append(s + ("\n  " + strip(it["text"]) if it.get("text") else "")
                         + (f"\n  {it['link']['label']}: {c.url(it['link']['url'])}" if it.get("link") else ""))
        elif t == "quote":
            L.append(f"\"{k['text']}\"" + (f" - {k['by']}" if k.get("by") else ""))
        elif t == "divider":
            L.append("-" * 40)
        elif t == "footer":
            L.append("-" * 40)
            for f in ("company", "address", "contact", "reason"):
                if k.get(f):
                    L.append(k[f])
            for s in k.get("social", []):
                L.append(f"{s['label']}: {c.url(s['url'])}")
            if k.get("unsubscribe"):
                L.append(f"{k.get('unsubscribe_label', 'Hủy đăng ký')}: {k['unsubscribe']}")
            if k.get("preferences"):
                L.append(f"Tuỳ chỉnh loại email nhận: {k['preferences']}")
    return "\n\n".join(x for x in L if x) + "\n"


IMAGES_OFF_JS = """() => { document.querySelectorAll('img').forEach(i => {
  const s = document.createElement('div');
  const w = i.getAttribute('width') || 120;
  s.textContent = i.alt; s.style.cssText = 'box-sizing:border-box;width:100%;max-width:' + w + 'px;min-height:40px;padding:10px;' +
    'border:1px dashed #999;font:14px Arial;color:#555;background:transparent';
  if (!i.alt) { s.textContent = '(ảnh không có alt)'; s.style.color = '#B3261E'; }
  i.replaceWith(s); }); }"""


def previews(local_html, out):
    from playwright.sync_api import sync_playwright
    pv = out / "preview"
    shots = [("desktop", 760, "light", False), ("mobile", 390, "light", False), ("dark", 390, "dark", False),
             ("images-off", 390, "light", True)]
    with sync_playwright() as p:
        b = _launch_browser(p, args=["--allow-file-access-from-files"])
        for name, w, scheme, off in shots:
            pg = b.new_page(viewport={"width": w, "height": 300}, device_scale_factor=1)
            pg.emulate_media(color_scheme=scheme)
            pg.goto(local_html.resolve().as_uri())
            pg.evaluate("document.fonts.ready")
            pg.wait_for_timeout(400)
            if off:
                pg.evaluate(IMAGES_OFF_JS)
            pg.screenshot(path=str(pv / f"{name}.png"), full_page=True)
            pg.close()
        cells = "".join(f"<figure><figcaption>{lab}</figcaption><img src='{n}.png'></figure>" for n, lab in
                        [("desktop", "Máy tính (760 px)"), ("mobile", "Điện thoại (390 px)"), ("dark", "Chế độ tối"),
                         ("images-off", "Tắt ảnh (hiện alt)")])
        (pv / "previews.html").write_text(
            "<!doctype html><meta charset='utf-8'><style>body{margin:0;padding:20px;background:#d9d9d6;font:15px Arial}"
            "#g{display:flex;gap:18px;align-items:flex-start}figure{margin:0}figcaption{padding:0 0 8px;font-weight:bold}"
            f"img{{display:block;box-shadow:0 1px 4px rgba(0,0,0,.2)}}</style><div id='g'>{cells}</div>", encoding="utf-8")
        pg = b.new_page(viewport={"width": 2100, "height": 300})
        pg.goto((pv / "previews.html").resolve().as_uri())
        pg.wait_for_timeout(300)
        pg.locator("#g").screenshot(path=str(out / "previews.png"))
        b.close()


def cmd_build(a):
    path = pathlib.Path(a.spec)
    spec = json.loads(path.read_text(encoding="utf-8"))
    for k in spec.get("blocks", []):
        if k.get("type") not in BLOCKS:
            sys.exit(f"Khối không hỗ trợ: {k.get('type')} (có: {', '.join(BLOCKS)})")
    out = pathlib.Path(a.out)
    (out / "preview").mkdir(parents=True, exist_ok=True)
    doc = render(spec)
    (out / "email.html").write_text(doc, encoding="utf-8")
    (out / "email.txt").write_text(plain(spec), encoding="utf-8")
    local = out / "preview" / "email.local.html"
    local.write_text(render(spec, local=True, base_dir=path.parent), encoding="utf-8")
    size = len(doc.encode("utf-8"))
    print(f"email.html {vn(size / 1024)} KB -> {out / 'email.html'}")
    print(f"email.txt (bản chữ thuần, gửi kèm multipart) -> {out / 'email.txt'}")
    print(f"Xem thử cục bộ (ảnh từ thư mục spec, biến đã thay mẫu) -> {local}")
    print(f"Tiêu đề: {spec.get('subject', '')} ({len(spec.get('subject', ''))} ký tự) | Preheader: {len(spec.get('preheader', ''))} ký tự")
    if a.png:
        previews(local, out)
        print(f"Ảnh xem thử -> {out / 'previews.png'} (+ preview/desktop|mobile|dark|images-off.png)")
    rc = check_file(out / "email.html", False, quiet_ok=True)
    return rc


# ---------------------------------------------------------------- kiểm
class Scan(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.imgs, self.links, self.tags, self.title = [], [], {}, ""
        self.text = []
        self._a = None
        self._t = False
        self.html_lang = None
        self.widths = []
        self.styles = []
        self.hidden_first = None
        self._hidden_depth = 0
        self.preheader = ""

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        self.tags[tag] = self.tags.get(tag, 0) + 1
        st = d.get("style", "") or ""
        if st and "display:none" not in st.replace(" ", ""):
            self.styles.append(st)
        if tag == "html":
            self.html_lang = d.get("lang")
        if tag == "title":
            self._t = True
        if tag == "img":
            self.imgs.append(d)
        if tag == "a":
            self._a = {"href": d.get("href"), "text": ""}
        if tag in ("table", "td", "img") and d.get("width", "").isdigit():
            self.widths.append((tag, int(d["width"])))
        if tag == "div" and self.hidden_first is None and "display:none" in st.replace(" ", ""):
            self.hidden_first = True
            self._hidden_depth = 1
        elif tag == "div" and self._hidden_depth:
            self._hidden_depth += 1
        elif tag == "div" and self.hidden_first is None:
            self.hidden_first = False

    def handle_endtag(self, tag):
        if tag == "title":
            self._t = False
        if tag == "a" and self._a is not None:
            self.links.append(self._a)
            self._a = None
        if tag == "div" and self._hidden_depth:
            self._hidden_depth -= 1

    def handle_data(self, data):
        if self._t:
            self.title += data
        if self._hidden_depth:
            self.preheader += data
            return
        if self._a is not None:
            self._a["text"] += data
        if data.strip() and not self._t:
            self.text.append(data.strip())


BAD_LINK = {"bấm vào đây", "nhấn vào đây", "tại đây", "ở đây", "click here", "here", "xem thêm", "link"}
UNSUPPORTED_TAGS = {"script": "LỖI", "form": "LỖI", "iframe": "LỖI", "video": "CẢNH BÁO", "audio": "LỖI",
                    "svg": "CẢNH BÁO", "input": "LỖI", "button": "CẢNH BÁO", "embed": "LỖI", "object": "LỖI"}


def check_file(path, send, quiet_ok=False):
    raw = pathlib.Path(path).read_text(encoding="utf-8")
    E, Wn, I = [], [], []
    size = len(raw.encode("utf-8"))
    I.append(f"Dung lượng HTML {vn(size / 1024)} KB")
    if size > 102 * 1024:
        E.append(f"HTML {vn(size / 1024)} KB > 102 KB - Gmail cắt bớt (ẩn phần cuối, kể cả link hủy đăng ký)")
    elif size > 80 * 1024:
        Wn.append(f"HTML {vn(size / 1024)} KB gần ngưỡng cắt 102 KB của Gmail (dịch vụ gửi còn chèn mã theo dõi)")
    if unicodedata.normalize("NFC", raw) != raw:
        Wn.append("Chưa chuẩn hoá Unicode NFC - dấu tiếng Việt có thể vỡ ở một số trình đọc mail")
    s = Scan()
    s.feed(raw)
    if not s.title.strip():
        Wn.append("Thiếu <title> (nhiều trình đọc mail/ trình duyệt hiển thị)")
    if not s.html_lang:
        Wn.append("Thiếu lang ở <html> - trình đọc màn hình đọc sai giọng")
    if not s.hidden_first:
        Wn.append("Không thấy preheader ẩn ở đầu <body> - hộp thư sẽ lấy chữ đầu tiên (thường là 'Xem trên trình duyệt')")
    else:
        pl = len(s.preheader.replace("͏", "").replace("‌", "").replace("\xa0", "").strip())
        if pl < 30:
            Wn.append(f"Preheader quá ngắn ({pl} ký tự) - nên 40-110 ký tự bổ sung cho tiêu đề")
    tl = len(s.title.strip())
    if tl > 60:
        Wn.append(f"Tiêu đề {tl} ký tự - trên điện thoại thường chỉ thấy ~35-45 ký tự đầu")
    if re.search(r"!!|\b[A-ZĐ]{4,}\b.*\b[A-ZĐ]{4,}\b", s.title):
        Wn.append("Tiêu đề nhiều dấu chấm than/ VIẾT HOA - dễ bị lọc spam và trông kém tin cậy")
    for tag, lv in UNSUPPORTED_TAGS.items():
        if s.tags.get(tag):
            (E if lv == "LỖI" else Wn).append(f"Thẻ <{tag}> x{s.tags[tag]}: không hỗ trợ/ bị gỡ ở nhiều trình đọc mail")
    for im in s.imgs:
        src = im.get("src", "") or ""
        name = src.rsplit("/", 1)[-1][:40]
        if im.get("alt") is None:
            E.append(f"Ảnh {name} thiếu thuộc tính alt (ảnh trang trí: alt=\"\")")
        elif re.search(r"\.(png|jpe?g|gif|webp)$", im.get("alt", ""), re.I):
            Wn.append(f"Ảnh {name}: alt là tên tệp")
        if not (im.get("width") or "").isdigit():
            Wn.append(f"Ảnh {name} thiếu width bằng số - Outlook hiển thị kích thước gốc")
        if src.lower().endswith(".svg") or src.startswith("data:image/svg"):
            E.append(f"Ảnh {name}: SVG không hiển thị trên Gmail/ Outlook - dùng PNG/JPG")
        if src.startswith("data:"):
            Wn.append(f"Ảnh nhúng base64 ({name}) - nhiều trình đọc chặn và làm phình dung lượng")
        if not re.match(r"https?://", src) and not src.startswith(("data:", "cid:")):
            (E if send else Wn).append(f"Ảnh {name}: đường dẫn tương đối/ cục bộ - khi gửi phải là URL https tuyệt đối")
        elif src.startswith("http://"):
            Wn.append(f"Ảnh {name}: http - dùng https")
        if send and "example.com" in src:
            E.append(f"Ảnh {name}: vẫn là địa chỉ mẫu example.com")
    unsub = False
    for lk in s.links:
        h = (lk["href"] or "").strip()
        t = " ".join(lk["text"].split())
        if re.search(r"hủy đăng ký|huỷ đăng ký|unsubscribe|ngừng nhận", t + " " + h, re.I):
            unsub = True
        if not h or h == "#":
            E.append(f"Link \"{t[:30]}\" không có địa chỉ")
        elif h.startswith("http://"):
            Wn.append(f"Link http (không bảo mật): {h[:60]}")
        elif send and "example.com" in h:
            E.append(f"Link vẫn là địa chỉ mẫu: {h[:60]}")
        if t.lower().strip(" .!") in BAD_LINK:
            Wn.append(f"Chữ link \"{t}\" không nói đích đến")
    if not unsub:
        E.append("Không thấy link hủy đăng ký - bắt buộc với email quảng cáo/ newsletter (và Gmail/ Yahoo yêu cầu với người gửi số lượng lớn)")
    small = sorted({int(m) for st in s.styles for m in re.findall(r"font-size:\s*(\d+)px", st) if int(m) < 13})
    if small:
        Wn.append(f"Có chữ {', '.join(map(str, small))} px - dưới 13 px khó đọc trên điện thoại (iOS tự phóng chữ < 13 px)")
    wide = [w for t, w in s.widths if t == "table" and w > 640]
    if wide:
        Wn.append(f"Bảng rộng {max(wide)} px > 640 px - nhiều khung xem thử cắt ngang")
    cut = [st for st in s.styles if st.rstrip().endswith(":")]
    if cut:
        E.append(f"{len(cut)} thuộc tính style bị cắt giữa chừng (dấu nháy lồng nhau, ví dụ tên phông) - phần style sau đó mất")
    bad_css = set()
    for st in s.styles:
        for prop in ("position:", "display:flex", "display:grid", "float:"):
            if prop in st.replace(" ", ""):
                bad_css.add(prop.rstrip(":"))
    if bad_css:
        Wn.append("CSS hỗ trợ kém trong email: " + ", ".join(sorted(bad_css)) + " - dùng bảng")
    if re.search(r"background-image|background:\s*url", raw) and "v:rect" not in raw and "v:fill" not in raw:
        I.append("Có ảnh nền CSS - Outlook Windows không hiện (cần màu nền dự phòng hoặc VML)")
    txt = " ".join(s.text)
    words = len(txt.split())
    I.append(f"{len(s.imgs)} ảnh, {len(s.links)} link, ~{words} chữ hiển thị")
    if s.imgs and words < 60:
        Wn.append("Rất ít chữ so với ảnh - email toàn ảnh dễ vào spam và trống trơn khi tắt ảnh")
    opens = raw.count("{{")
    if opens != raw.count("}}"):
        E.append("Biến cá nhân hoá {{ }} không cân - kiểm cú pháp của dịch vụ gửi")
    tokens = sorted(set(re.findall(r"\{\{\s*(\w+)\s*\}\}", raw)))
    if tokens:
        I.append("Biến cá nhân hoá: " + ", ".join(tokens) + " (cần giá trị mặc định khi trống)")
    for m in I:
        print("THÔNG TIN", m)
    for m in E:
        print("LỖI     ", m)
    for m in Wn:
        print("CẢNH BÁO", m)
    if not E and not Wn and not quiet_ok:
        print("Không phát hiện lỗi. Vẫn gửi thử tới Gmail, Outlook, Apple Mail (điện thoại + máy tính, sáng + tối).")
    return 1 if E else 0


def cmd_check(a):
    return check_file(a.file, a.send)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    b = sp.add_parser("build")
    b.add_argument("spec")
    b.add_argument("--out", default="out")
    b.add_argument("--png", action="store_true")
    c = sp.add_parser("check")
    c.add_argument("file")
    c.add_argument("--send", action="store_true")
    a = ap.parse_args()
    sys.exit({"build": cmd_build, "check": cmd_check}[a.cmd](a) or 0)


if __name__ == "__main__":
    main()
