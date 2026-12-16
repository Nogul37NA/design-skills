# -*- coding: utf-8 -*-
"""cvkit.py - soát và dựng CV, đối chiếu với tin tuyển dụng, soát bài case study trong portfolio.

  py cvkit.py check cv.json                       soát nội dung CV
  py cvkit.py build cv.json --out out             dựng cv.html + cv.pdf (A4) + cv.png + cv.txt
        [--template classic|sidebar]
  py cvkit.py match cv.json --jd jd.txt [--keywords "Figma,design system"]
  py cvkit.py case case.json                      soát cấu trúc một bài case study

check/ match/ case chỉ dùng thư viện chuẩn; build cần Playwright + Microsoft Edge.
Các ngưỡng là quy tắc kinh nghiệm, không phải yêu cầu của nhà tuyển dụng nào.
"""
import argparse
import datetime
import html
import json
import re
import sys
import unicodedata
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

HERE = Path(__file__).resolve().parent
FONTS = HERE.parent / "assets" / "fonts" / "fonts.css"

L10N = {
    "vi": {"summary": "Tóm tắt", "experience": "Kinh nghiệm", "education": "Học vấn", "skills": "Kỹ năng", "projects": "Dự án",
           "certs": "Chứng chỉ", "languages": "Ngoại ngữ", "awards": "Giải thưởng", "present": "nay", "contact": "Liên hệ"},
    "en": {"summary": "Summary", "experience": "Experience", "education": "Education", "skills": "Skills", "projects": "Projects",
           "certs": "Certifications", "languages": "Languages", "awards": "Awards", "present": "Present", "contact": "Contact"},
}
CLICHES = ["năng động", "nhiệt tình", "chăm chỉ", "ham học hỏi", "chịu được áp lực", "chịu áp lực cao", "cầu tiến", "hoà đồng", "hòa đồng",
           "team player", "hard-working", "hardworking", "detail-oriented", "passionate", "self-motivated", "results-driven",
           "go-getter", "think outside the box", "đam mê"]
WEAK = ["chịu trách nhiệm", "phụ trách", "tham gia", "hỗ trợ", "giúp", "làm việc với", "được giao", "responsible for", "helped",
        "worked on", "assisted", "participated in", "involved in", "duties included", "tasked with"]
SENSITIVE = {"dob": "ngày sinh", "birthday": "ngày sinh", "birth": "ngày sinh", "gender": "giới tính", "sex": "giới tính",
             "marital": "tình trạng hôn nhân", "marital_status": "tình trạng hôn nhân", "id_number": "số CCCD", "cccd": "số CCCD",
             "cmnd": "số CMND", "religion": "tôn giáo", "ethnicity": "dân tộc", "nationality": "quốc tịch", "address": "địa chỉ nhà đầy đủ",
             "height": "chiều cao", "weight": "cân nặng"}
PLACEHOLDER = re.compile(r"lorem ipsum|\bTODO\b|\bxxx+\b|\[[^\]]{0,30}\]|\.\.\.\s*$|<[^>]+>", re.I)
EMAIL = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
STOP = set("""và của là có cho các những một được với trong khi này đó để từ theo về tại trên dưới hoặc hay như cũng đã sẽ đang rất
nhiều ít hơn nhất bạn chúng tôi ta công ty việc làm ứng viên yêu cầu mô tả vị trí kinh nghiệm năm tháng khả năng tốt biết thành thạo sử dụng
ưu tiên quyền lợi lương thưởng nơi thời gian toàn bán cần phải thể không trở lên ít nhất tối thiểu liên quan các the and or of to in for with a an
is are be as on at by from you we our your will have has years year experience ability strong good excellent work working team must should
required requirements preferred plus etc job role position company candidate including such that this""".split())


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


def vn(x, nd=1):
    s = f"{x:,.{nd}f}".replace(",", "\x00").replace(".", ",").replace("\x00", ".")
    if "," in s:
        s = s.rstrip("0").rstrip(",")
    return s


class Rep:
    def __init__(self):
        self.i, self.w, self.e = [], [], []

    def show(self):
        for tag, lst in (("THÔNG TIN", self.i), ("CẢNH BÁO", self.w), ("LỖI", self.e)):
            seen = set()
            for m in lst:
                if m not in seen:
                    seen.add(m)
                    print(f"{tag} {m}")
        if not self.w and not self.e:
            print("Không có cảnh báo theo các quy tắc đã kiểm.")
        return 1 if self.e else 0


def load(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        sys.exit(f"LỖI không thấy tệp: {path}")
    except json.JSONDecodeError as ex:
        sys.exit(f"LỖI JSON hỏng ở {path}: {ex}")


def nfc(s):
    return unicodedata.normalize("NFC", str(s))


def words(s):
    return re.findall(r"[^\W_]+(?:[-'’.+#][^\W_]+)*[+#]*", nfc(s), re.UNICODE)


def parse_ym(v, present):
    """'2022-03' | '2022' | 'present' -> (năm, tháng) hoặc None."""
    if v is None or v == "":
        return None
    s = str(v).strip().lower()
    if s in ("present", "now", "nay", "hiện tại", "hien tai", "current"):
        return present
    m = re.match(r"^(\d{4})(?:-(\d{1,2}))?$", s)
    if not m:
        raise ValueError(v)
    mo = int(m.group(2) or 1)
    if not 1 <= mo <= 12:
        raise ValueError(v)
    return int(m.group(1)), mo


def fmt_ym(v, lang):
    s = str(v or "").strip()
    if s.lower() in ("present", "now", "nay", "hiện tại", "current"):
        return L10N[lang]["present"]
    m = re.match(r"^(\d{4})-(\d{1,2})$", s)
    if m:
        return f"{int(m.group(2)):02d}/{m.group(1)}"
    return s


def all_text(cv):
    out = []

    def walk(o, key=None):
        if isinstance(o, dict):
            for k, v in o.items():
                if k not in ("style", "photo", "url"):
                    walk(v, k)
        elif isinstance(o, list):
            for v in o:
                walk(v, key)
        elif isinstance(o, str):
            out.append(o)
    walk(cv)
    return out


def check_cv(cv, r):
    today = datetime.date.today()
    present = (today.year, today.month)
    lang = cv.get("lang", "vi")
    if lang not in L10N:
        r.e.append("lang phải là vi hoặc en")
        cv["lang"] = lang = "vi"
    if not cv.get("name"):
        r.e.append("thiếu name (họ tên)")
    if not cv.get("title"):
        r.w.append("thiếu title - một dòng chức danh/ định vị ngay dưới tên giúp người đọc xếp bạn vào đúng vị trí")
    c = cv.get("contact") or {}
    if not c.get("email"):
        r.e.append("thiếu contact.email")
    elif not EMAIL.match(c["email"]):
        r.e.append(f"email không hợp lệ: {c['email']}")
    else:
        local = c["email"].split("@")[0]
        if re.search(r"\d{4,}|cute|baby|kute|pro\d|xinh|love", local, re.I):
            r.i.append(f"email '{c['email']}' trông chưa nghiêm túc - nên dùng dạng họ tên")
    ph = re.sub(r"[\s.\-()]", "", str(c.get("phone", "")))
    if not ph:
        r.w.append("thiếu contact.phone")
    elif not re.match(r"^(0\d{9}|\+84\d{9}|\+\d{8,14})$", ph):
        r.w.append(f"số điện thoại '{c.get('phone')}' không đúng dạng 0xxxxxxxxx hoặc +84xxxxxxxxx")
    for k in list(c) + [k for k in cv if k in SENSITIVE]:
        if k in SENSITIVE:
            r.i.append(f"có {SENSITIVE[k]} ({k}) - thường không cần trong CV và có thể gây thiên vị; chỉ giữ khi nơi tuyển yêu cầu")
    if cv.get("photo"):
        r.i.append("có ảnh chân dung - tuỳ thị trường: phổ biến ở Việt Nam, nhiều công ty nước ngoài (Mỹ, Anh…) khuyên không kèm ảnh")
    links = c.get("links") or []
    for l in links:
        u = l.get("url", "") if isinstance(l, dict) else str(l)
        if u and not re.match(r"^https://", u):
            r.w.append(f"liên kết '{u}' nên bắt đầu bằng https://")
    # tóm tắt
    sm = cv.get("summary", "")
    if not sm:
        r.i.append("chưa có summary - 2-3 câu nói bạn là ai, mạnh gì, muốn gì ở vị trí này")
    else:
        n = len(words(sm))
        if n > 70:
            r.w.append(f"summary dài {n} từ (> 70) - rút còn 2-3 câu")
    # sáo ngữ
    blob = nfc(" \n ".join(all_text(cv))).lower()
    found = [w for w in CLICHES if w in blob]
    if found:
        r.w.append(f"từ sáo rỗng: {', '.join(found)} - thay bằng việc đã làm và kết quả chứng minh điều đó")
    for t in all_text(cv):
        m = PLACEHOLDER.search(t)
        if m:
            r.e.append(f"còn chỗ chưa điền/ ký tự lạ: '{m.group(0)}' trong \"{t[:50]}\"")
    # kinh nghiệm
    exp = cv.get("experience") or []
    if not exp and not cv.get("projects"):
        r.w.append("chưa có experience hoặc projects")
    spans, bullets_all = [], []
    months_total = 0
    for i, e in enumerate(exp):
        nm = f"{e.get('role', '?')} @ {e.get('company', '?')}"
        if not e.get("role") or not e.get("company"):
            r.e.append(f"experience[{i + 1}]: thiếu role hoặc company")
        try:
            st, en = parse_ym(e.get("start"), present), parse_ym(e.get("end"), present)
        except ValueError as ex:
            r.e.append(f"{nm}: ngày '{ex}' không đúng dạng YYYY-MM, YYYY hoặc present")
            st = en = None
        if st is None:
            r.w.append(f"{nm}: thiếu start")
        elif en is None:
            r.w.append(f"{nm}: thiếu end (dùng \"present\" nếu đang làm)")
        else:
            if st > en:
                r.e.append(f"{nm}: ngày bắt đầu sau ngày kết thúc")
            if st > present or en > present:
                r.e.append(f"{nm}: ngày ở tương lai")
            spans.append((st, en, nm))
            months_total += max(0, (en[0] - st[0]) * 12 + en[1] - st[1])
        bl = e.get("bullets") or []
        if not bl:
            r.w.append(f"{nm}: chưa có gạch ý - nêu 2-5 việc đã làm kèm kết quả")
        elif len(bl) > 6:
            r.i.append(f"{nm}: {len(bl)} gạch ý (> 6) - giữ những ý mạnh và liên quan nhất")
        bullets_all += [(nm, b) for b in bl]
    for a, b in zip(spans, spans[1:]):
        if b[0] > a[0]:
            r.w.append(f"experience chưa xếp mới nhất lên đầu: '{b[2]}' bắt đầu sau '{a[2]}'")
            break
    srt = sorted(spans, key=lambda s: s[0])
    for a, b in zip(srt, srt[1:]):
        gap = (b[0][0] - a[1][0]) * 12 + b[0][1] - a[1][1]
        if gap > 6:
            r.i.append(f"khoảng trống {gap} tháng giữa '{a[2]}' và '{b[2]}' - chuẩn bị một dòng giải thích (học, dự án riêng, việc gia đình)")
    for p in cv.get("projects") or []:
        bullets_all += [(p.get("name", "dự án"), b) for b in p.get("bullets") or []]
    seen = {}
    nnum = 0
    ends = set()
    for nm, b in bullets_all:
        t = nfc(b).strip()
        low = t.lower()
        n = len(words(t))
        if n > 32:
            r.w.append(f"{nm}: gạch ý dài {n} từ (> 32) - \"{t[:45]}…\"; tách hoặc rút")
        elif n < 4:
            r.i.append(f"{nm}: gạch ý quá ngắn - \"{t}\"; thêm bối cảnh hoặc kết quả")
        for w in WEAK:
            if low.startswith(w):
                r.i.append(f"{nm}: \"{t[:40]}…\" mở đầu bằng '{w}' - đổi sang động từ nói rõ bạn làm gì (thiết kế, dựng, rút ngắn, tăng…)")
                break
        if re.search(r"(^|\s)(tôi|em|mình)\s", low) or re.match(r"^(i|my)\s", low):
            r.i.append(f"{nm}: \"{t[:40]}…\" dùng ngôi thứ nhất - CV bỏ chủ ngữ, mở đầu bằng động từ")
        if re.search(r"\d", t):
            nnum += 1
        ends.add(t.endswith("."))
        if low in seen:
            r.w.append(f"gạch ý lặp lại ở '{seen[low]}' và '{nm}': \"{t[:45]}\"")
        seen[low] = nm
    if len(bullets_all) >= 4:
        share = nnum / len(bullets_all)
        if share < 0.3:
            r.w.append(f"chỉ {nnum}/{len(bullets_all)} gạch ý có con số - thêm kết quả đo được (%, số người dùng, thời gian, doanh thu) ở những ý quan trọng; không bịa số")
        if len(ends) == 2:
            r.i.append("gạch ý lúc có chấm cuối lúc không - chọn một kiểu")
    # kỹ năng
    sk = cv.get("skills") or []
    items = []
    for g in sk:
        its = g.get("items", []) if isinstance(g, dict) else [g]
        for it in its:
            if isinstance(it, dict):
                if "level" in it or "percent" in it or "rating" in it:
                    r.w.append(f"kỹ năng '{it.get('name')}' chấm điểm/ thanh phần trăm - không có nghĩa với người đọc và máy lọc hồ sơ; bỏ, hoặc ghi mức bằng chữ")
                items.append(str(it.get("name", "")))
            else:
                items.append(str(it))
    if not items:
        r.w.append("chưa có skills")
    elif len(items) > 25:
        r.w.append(f"{len(items)} kỹ năng (> 25) - giữ những gì liên quan vị trí ứng tuyển, bỏ kỹ năng hiển nhiên (Word, email)")
    if not (cv.get("education") or []):
        r.i.append("chưa có education")
    for e in cv.get("education") or []:
        try:
            parse_ym(e.get("start"), present), parse_ym(e.get("end"), present)
        except ValueError as ex:
            r.e.append(f"{e.get('school', 'education')}: ngày '{ex}' không đúng dạng")
    creative = re.search(r"design|thiết kế|ux|ui|illustrat|minh hoạ|nhiếp ảnh|photo|art|creative|sáng tạo|video|motion|kiến trúc", nfc(cv.get("title", "")).lower())
    if creative and not links:
        r.w.append("nghề sáng tạo mà chưa có liên kết portfolio trong contact.links")
    yrs = months_total / 12
    return yrs


# ---------- dựng ----------
def esc(s):
    return html.escape(nfc(s), quote=True)


CSS = """
@page { size: A4; margin: 0; }
* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; }
body { font-family: 'Be Vietnam Pro', 'Segoe UI', Arial, sans-serif; font-size: %(fs)spt; line-height: 1.45; color: #1c1c1c;
  -webkit-print-color-adjust: exact; print-color-adjust: exact; }
h1 { font-size: 2.3em; line-height: 1.15; margin: 0; font-weight: 500; letter-spacing: -0.01em; }
.title { font-size: 1.15em; color: %(accent)s; margin-top: .25em; font-weight: 500; }
h2 { font-size: .9em; text-transform: uppercase; letter-spacing: .09em; color: %(accent)s; font-weight: 500; margin: 1.5em 0 .55em;
  padding-bottom: .3em; border-bottom: 1px solid #d9d9d9; break-after: avoid; }
p { margin: 0 0 .4em; }
ul { margin: .3em 0 0; padding-left: 1.15em; }
li { margin: 0 0 .22em; }
a { color: inherit; text-decoration: none; }
.contact { margin-top: .7em; color: #444; font-size: .95em; }
.contact span + span::before { content: "  ·  "; white-space: pre; color: #aaa; }
.item { margin-bottom: .95em; break-inside: avoid; }
.row { display: flex; justify-content: space-between; gap: 1em; align-items: baseline; }
.role { font-weight: 500; }
.org { color: #444; }
.date { color: #666; font-size: .93em; white-space: nowrap; font-variant-numeric: tabular-nums; }
.skills p { margin-bottom: .3em; }
.skills b { font-weight: 500; }
.photo { width: 28mm; height: 28mm; border-radius: 50%%; object-fit: cover; }
/* classic */
.classic { padding: 14mm 17mm; }
.classic header { display: flex; justify-content: space-between; align-items: flex-start; gap: 8mm; }
/* sidebar */
.sidebar { display: grid; grid-template-columns: 1fr 58mm; min-height: 297mm; }
.sidebar main { padding: 16mm 9mm 14mm 16mm; }
.sidebar aside { background: %(tint)s; padding: 16mm 8mm 14mm; font-size: .94em; }
.sidebar aside h2:first-child { margin-top: 0; }
.sidebar aside .contact span { display: block; margin-bottom: .3em; overflow-wrap: anywhere; }
.sidebar aside .contact span + span::before { content: none; }
.sidebar aside .photo { display: block; margin-bottom: 6mm; }
"""


def tint(hexc):
    h = hexc.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return "#%02x%02x%02x" % tuple(round(v + (255 - v) * 0.9) for v in (r, g, b))


def render(cv, template):
    lang = cv.get("lang", "vi")
    T = L10N[lang]
    st = cv.get("style") or {}
    accent = st.get("accent", "#1F4E79")
    if not re.match(r"^#[0-9a-fA-F]{6}$", accent):
        accent = "#1F4E79"
    c = cv.get("contact") or {}

    def contact():
        o = []
        if c.get("email"):
            o.append(f'<span><a href="mailto:{esc(c["email"])}">{esc(c["email"])}</a></span>')
        if c.get("phone"):
            o.append(f"<span>{esc(c['phone'])}</span>")
        if c.get("location"):
            o.append(f"<span>{esc(c['location'])}</span>")
        for l in c.get("links") or []:
            u = l.get("url", "") if isinstance(l, dict) else str(l)
            lb = (l.get("label") if isinstance(l, dict) else None) or re.sub(r"^https?://", "", u).rstrip("/")
            o.append(f'<span><a href="{esc(u)}">{esc(lb)}</a></span>')
        return '<div class="contact">' + "".join(o) + "</div>"

    def sec(key, body):
        return f"<section><h2>{T[key]}</h2>{body}</section>" if body else ""

    def dates(e):
        a, b = fmt_ym(e.get("start"), lang), fmt_ym(e.get("end"), lang)
        return f"{a} – {b}" if a and b else a or b

    def bl(lst):
        return "<ul>" + "".join(f"<li>{esc(b)}</li>" for b in lst) + "</ul>" if lst else ""

    exp = "".join(
        f'<div class="item"><div class="row"><div><span class="role">{esc(e.get("role", ""))}</span>'
        f'<span class="org"> · {esc(e.get("company", ""))}{", " + esc(e["location"]) if e.get("location") else ""}</span></div>'
        f'<div class="date">{esc(dates(e))}</div></div>{bl(e.get("bullets"))}</div>' for e in cv.get("experience") or [])
    prj = "".join(
        f'<div class="item"><div class="row"><div><span class="role">{esc(p.get("name", ""))}</span>'
        f'{"<span class=org> · " + esc(p["role"]) + "</span>" if p.get("role") else ""}</div>'
        f'<div class="date">{"<a href=" + chr(34) + esc(p["url"]) + chr(34) + ">" + esc(re.sub(r"^https?://", "", p["url"])) + "</a>" if p.get("url") else esc(p.get("year", ""))}</div></div>'
        f'{"<p>" + esc(p["desc"]) + "</p>" if p.get("desc") else ""}{bl(p.get("bullets"))}</div>' for p in cv.get("projects") or [])
    edu = "".join(
        f'<div class="item"><div class="row"><div><span class="role">{esc(e.get("degree", ""))}</span>'
        f'<span class="org"> · {esc(e.get("school", ""))}</span></div><div class="date">{esc(dates(e))}</div></div>'
        f'{"<p>" + esc(e["notes"]) + "</p>" if e.get("notes") else ""}</div>' for e in cv.get("education") or [])
    sk = ""
    for g in cv.get("skills") or []:
        if isinstance(g, dict):
            its = [i.get("name", "") if isinstance(i, dict) else str(i) for i in g.get("items", [])]
            sk += f"<p><b>{esc(g.get('group', ''))}:</b> {esc(', '.join(its))}</p>" if g.get("group") else f"<p>{esc(', '.join(its))}</p>"
        else:
            sk += f"<p>{esc(g)}</p>"
    sk = f'<div class="skills">{sk}</div>' if sk else ""
    cert = "".join(f"<p>{esc(x.get('name', ''))}{' · ' + esc(x['issuer']) if x.get('issuer') else ''}{' · ' + esc(x['year']) if x.get('year') else ''}</p>"
                   for x in cv.get("certs") or [])
    lng = "".join(f"<p>{esc(x.get('name', ''))}{' – ' + esc(x['level']) if x.get('level') else ''}</p>" for x in cv.get("languages") or [])
    awd = "".join(f"<p>{esc(x.get('name', '') if isinstance(x, dict) else x)}{' · ' + esc(x['year']) if isinstance(x, dict) and x.get('year') else ''}</p>"
                  for x in cv.get("awards") or [])
    photo = ""
    if cv.get("photo"):
        pp = Path(cv["photo"])
        if not pp.is_absolute():
            pp = Path(cv.get("_dir", ".")) / pp
        if pp.exists():
            photo = f'<img class="photo" src="{pp.resolve().as_uri()}" alt="">'
    head = f'<div><h1>{esc(cv.get("name", ""))}</h1>{"<div class=title>" + esc(cv["title"]) + "</div>" if cv.get("title") else ""}'
    summ = f"<p>{esc(cv['summary'])}</p>" if cv.get("summary") else ""
    css = CSS % {"fs": st.get("font_size", 10), "accent": accent, "tint": tint(accent)}
    if template == "sidebar":
        body = (f'<div class="sidebar"><main><header>{head}</div></header>{sec("summary", summ)}{sec("experience", exp)}{sec("projects", prj)}'
                f'{sec("education", edu)}</main><aside>{photo}<section><h2>{T["contact"]}</h2>{contact()}</section>{sec("skills", sk)}'
                f'{sec("languages", lng)}{sec("certs", cert)}{sec("awards", awd)}</aside></div>')
    else:
        body = (f'<div class="classic"><header>{head}{contact()}</div>{photo}</header>{sec("summary", summ)}{sec("experience", exp)}'
                f'{sec("projects", prj)}{sec("skills", sk)}{sec("education", edu)}{sec("certs", cert)}{sec("languages", lng)}{sec("awards", awd)}</div>')
    return (f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><title>CV - {esc(cv.get("name", ""))}</title>'
            f'<link rel="stylesheet" href="{FONTS.as_uri()}"><style>{css}</style></head><body>{body}</body></html>')


def plain(cv):
    lang = cv.get("lang", "vi")
    T = L10N[lang]
    c = cv.get("contact") or {}
    o = [nfc(cv.get("name", "")), nfc(cv.get("title", ""))]
    o.append(" | ".join(str(x) for x in [c.get("email"), c.get("phone"), c.get("location")] if x))
    for l in c.get("links") or []:
        o.append(l.get("url", "") if isinstance(l, dict) else str(l))
    if cv.get("summary"):
        o += ["", T["summary"].upper(), nfc(cv["summary"])]
    if cv.get("experience"):
        o += ["", T["experience"].upper()]
        for e in cv["experience"]:
            o.append(f"{e.get('role', '')} - {e.get('company', '')} ({fmt_ym(e.get('start'), lang)} - {fmt_ym(e.get('end'), lang)})")
            o += [f"- {nfc(b)}" for b in e.get("bullets") or []]
    if cv.get("projects"):
        o += ["", T["projects"].upper()]
        for p in cv["projects"]:
            o.append(f"{p.get('name', '')}{' - ' + p['role'] if p.get('role') else ''}{' - ' + p['url'] if p.get('url') else ''}")
            if p.get("desc"):
                o.append(nfc(p["desc"]))
            o += [f"- {nfc(b)}" for b in p.get("bullets") or []]
    if cv.get("skills"):
        o += ["", T["skills"].upper()]
        for g in cv["skills"]:
            if isinstance(g, dict):
                its = [i.get("name", "") if isinstance(i, dict) else str(i) for i in g.get("items", [])]
                o.append((g.get("group", "") + ": " if g.get("group") else "") + ", ".join(its))
            else:
                o.append(str(g))
    if cv.get("education"):
        o += ["", T["education"].upper()]
        for e in cv["education"]:
            o.append(f"{e.get('degree', '')} - {e.get('school', '')} ({fmt_ym(e.get('start'), lang)} - {fmt_ym(e.get('end'), lang)})")
    for k in ("certs", "languages", "awards"):
        if cv.get(k):
            o += ["", T[k].upper()]
            for x in cv[k]:
                o.append(" - ".join(str(v) for v in x.values()) if isinstance(x, dict) else str(x))
    return "\n".join(o) + "\n"


def cmd_build(a):
    r = Rep()
    cv = load(a.spec)
    cv["_dir"] = str(Path(a.spec).resolve().parent)
    yrs = check_cv(cv, r)
    tpl = a.template or (cv.get("style") or {}).get("template", "classic")
    if tpl not in ("classic", "sidebar"):
        r.e.append("template phải là classic hoặc sidebar")
        tpl = "classic"
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "cv.html").write_text(render(cv, tpl), encoding="utf-8")
    (out / "cv.txt").write_text(plain(cv), encoding="utf-8")
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print(f"-> {out}: cv.html, cv.txt")
        r.w.append("chưa cài Playwright nên chưa xuất PDF/ PNG: py -m pip install playwright")
        return r
    with sync_playwright() as p:
        br = _launch_browser(p, args=["--allow-file-access-from-files"])
        pg = br.new_page(viewport={"width": 794, "height": 1123})
        pg.goto((out / "cv.html").resolve().as_uri())
        pg.evaluate("document.fonts.ready")
        pg.wait_for_timeout(200)
        over = pg.evaluate("""() => [...document.querySelectorAll('h1,.title,.row,li,p,.contact span')]
            .filter(e => e.scrollWidth > e.clientWidth + 1).map(e => e.textContent.trim().slice(0, 40))""")
        fam = pg.evaluate("[...document.fonts].filter(f => f.status === 'loaded').length")
        pg.emulate_media(media="print")
        hpx = pg.evaluate("document.documentElement.scrollHeight")
        pg.pdf(path=str(out / "cv.pdf"), format="A4", print_background=True, prefer_css_page_size=True)
        pg.screenshot(path=str(out / "cv.png"), clip={"x": 0, "y": 0, "width": 794, "height": 1123})
        br.close()
    pages = len(re.findall(rb"/Type\s*/Page(?![s\w])", (out / "cv.pdf").read_bytes()))
    print(f"-> {out}: cv.html, cv.pdf ({pages} trang A4, mẫu {tpl}), cv.png (trang 1), cv.txt")
    for t in over:
        r.w.append(f"chữ tràn khung: \"{t}\"")
    if not fam:
        r.w.append("phông Be Vietnam Pro không nạp được - bản dựng đang dùng phông hệ thống")
    fill = (hpx % 1123) / 1123
    if pages > 1 and 0 < fill < 0.25:
        r.i.append(f"trang cuối chỉ chứa khoảng {vn(fill * 100, 0)}% - rút vài dòng hoặc giảm style.font_size 0,5 pt để gọn về {pages - 1} trang")
    if pages > 2:
        r.w.append(f"CV dài {pages} trang (> 2) - cắt bớt việc cũ, ý yếu; chi tiết để vào portfolio/ LinkedIn")
    elif pages == 2 and yrs < 5:
        r.i.append(f"CV 2 trang với khoảng {vn(yrs)} năm kinh nghiệm - dưới 5-7 năm thường một trang là đủ")
    if tpl == "sidebar":
        r.i.append("mẫu sidebar hai cột: đẹp khi gửi trực tiếp cho người đọc; nộp qua hệ thống lọc hồ sơ (ATS) thì dùng mẫu classic một cột và kiểm cv.txt")
    r.i.append("mở cv.txt: đó là thứ máy đọc được - thứ tự và nội dung phải còn nguyên nghĩa")
    return r


# ---------- đối chiếu tin tuyển dụng ----------
def low(s):
    return re.sub(r"\s+", " ", nfc(s).lower())


def has_term(text, term):
    return re.search(r"(?<![^\W_])" + re.escape(term) + r"(?![^\W_])", text) is not None


def cmd_match(a):
    r = Rep()
    cv = load(a.spec)
    try:
        jd_raw = Path(a.jd).read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        sys.exit(f"LỖI không thấy tệp: {a.jd}")
    jd = low(jd_raw)
    cvt = low("\n".join(all_text(cv)))
    terms = {}
    # 1) từ khoá người dùng đưa
    for k in (a.keywords or "").split(","):
        k = low(k).strip()
        if k:
            terms[k] = "đưa vào"
    # 2) thuật ngữ kiểu tên riêng/ viết tắt: Figma, UX, SQL, A/B, C++…
    for m in re.finditer(r"(?<![^\W_])([A-Z][A-Za-z0-9+#]*(?:[ /&-][A-Z][A-Za-z0-9+#]*){0,2}|[a-z]+[A-Z][A-Za-z0-9]*)(?![^\W_])", nfc(jd_raw)):
        t = m.group(1)
        if re.search(r"[À-ỹĐđ]", t):
            continue
        prev = re.search(r"([^\W_]+)\s$", jd_raw[max(0, m.start() - 12):m.start()])
        if prev and prev.group(1)[0].isupper() and re.search(r"[À-ỹĐđ]", prev.group(1)):
            continue  # phần đuôi của một cụm tiếng Việt viết hoa (Tiếng Anh…)
        first = jd_raw[max(0, m.start() - 2):m.start()]
        sentence_start = m.start() == 0 or re.search(r"[.!?:\n•\-–]\s*$", first) is not None
        tl = low(t)
        if tl in STOP or len(tl) < 2 or (sentence_start and " " not in t and not t.isupper() and not re.search(r"[A-Z].*[A-Z]|\d|[+#]", t) and jd.count(tl) < 2):
            continue
        terms.setdefault(tl, "thuật ngữ")
    # 3) cụm 2 từ lặp >= 2 lần
    toks = [w.lower() for w in words(jd_raw)]
    cnt = {}
    for x, y in zip(toks, toks[1:]):
        if x in STOP or y in STOP or len(x) < 2 or len(y) < 2 or x.isdigit() or y.isdigit():
            continue
        cnt[x + " " + y] = cnt.get(x + " " + y, 0) + 1
    for k, n in cnt.items():
        if n >= 2:
            terms.setdefault(k, f"lặp {n} lần")
    if not terms:
        r.w.append("không rút được từ khoá nào từ tin tuyển dụng - đưa bằng --keywords")
        return r
    hit = sorted(t for t in terms if has_term(cvt, t))
    miss = sorted(t for t in terms if not has_term(cvt, t))
    print(f"Tin tuyển dụng: {len(terms)} từ khoá rút ra; CV có {len(hit)} ({vn(len(hit) / len(terms) * 100, 0)}%)")
    if hit:
        print("  Có trong CV : " + ", ".join(hit))
    if miss:
        print("  Chưa thấy   : " + ", ".join(f"{t} ({terms[t]})" for t in miss))
    r.i.append("Chỉ thêm từ khoá bạn THẬT SỰ có - đặt vào gạch ý có ngữ cảnh, đúng cách viết của tin tuyển dụng; không nhồi, không chữ trắng ẩn")
    r.i.append("Rút từ khoá bằng quy tắc đơn giản (viết hoa, cụm lặp) - đọc lại tin và bổ sung bằng --keywords; mỗi hệ thống lọc hồ sơ chấm một kiểu, tỉ lệ này không phải điểm ATS")
    return r


# ---------- case study ----------
CASE_TYPES = {"context": "bối cảnh", "problem": "vấn đề/ mục tiêu", "process": "quá trình", "solution": "giải pháp", "result": "kết quả", "learning": "bài học"}


def cmd_case(a):
    r = Rep()
    cs = load(a.spec)
    if not cs.get("title"):
        r.e.append("thiếu title")
    elif len(words(cs["title"])) > 14:
        r.i.append("title dài - tiêu đề tốt nói được sản phẩm + kết quả trong một dòng")
    for k, lb in (("role", "vai trò của bạn"), ("duration", "thời gian"), ("team", "nhóm làm cùng")):
        if not cs.get(k):
            (r.w if k == "role" else r.i).append(f"thiếu {k} ({lb}) - người xem cần biết phần nào là của bạn")
    if not cs.get("summary"):
        r.w.append("thiếu summary - 2-3 câu đầu bài: vấn đề, bạn làm gì, kết quả; phần lớn người xem chỉ đọc đoạn này")
    elif len(words(cs["summary"])) > 70:
        r.w.append(f"summary dài {len(words(cs['summary']))} từ (> 70)")
    if not cs.get("cover"):
        r.i.append("chưa có cover - ảnh đại diện là thứ quyết định người xem có bấm vào không")
    secs = cs.get("sections") or []
    types = [s.get("type") for s in secs]
    for t in types:
        if t not in CASE_TYPES:
            r.w.append(f"type lạ '{t}' (dùng: {', '.join(CASE_TYPES)})")
    for need in ("problem", "process", "result"):
        if need not in types:
            r.w.append(f"thiếu phần {need} ({CASE_TYPES[need]})")
    if "learning" not in types:
        r.i.append("chưa có phần learning - điều bạn sẽ làm khác đi cho thấy khả năng tự nhìn lại")
    if "result" in types and "problem" in types and types.index("result") < types.index("problem"):
        r.i.append("phần result đứng trước problem - ổn nếu cố ý mở bằng kết quả; nếu không, xếp lại")
    wc = {}
    nimg = 0
    for i, s in enumerate(secs):
        n = len(words(s.get("text", "")))
        wc[s.get("type")] = wc.get(s.get("type"), 0) + n
        if n > 220:
            r.w.append(f"phần {i + 1} ({s.get('type')}) dài {n} từ (> 220) - chia nhỏ, thêm tiêu đề phụ hoặc hình")
        if PLACEHOLDER.search(s.get("text", "")):
            r.e.append(f"phần {i + 1} ({s.get('type')}): còn chỗ chưa điền")
        for im in s.get("images") or []:
            nimg += 1
            if not im.get("alt"):
                r.w.append(f"ảnh '{im.get('src', '?')}' thiếu alt")
            if not im.get("caption"):
                r.i.append(f"ảnh '{im.get('src', '?')}' thiếu caption - chú thích nói ảnh chứng minh điều gì")
    total = sum(wc.values())
    if total > 1200:
        r.w.append(f"bài dài {total} từ (> 1.200) - người tuyển dụng xem lướt; cắt còn phần quyết định")
    elif 0 < total < 200:
        r.w.append(f"bài chỉ {total} từ (< 200) - chưa đủ để thấy cách bạn nghĩ")
    if total and wc.get("process", 0) / total > 0.6:
        r.i.append("phần process chiếm hơn 60% bài - kể các quyết định và lý do, không liệt kê từng bước phương pháp")
    if secs and nimg == 0:
        r.w.append("chưa có hình nào - cho xem sản phẩm, bản nháp, trước/ sau")
    res = " ".join(s.get("text", "") for s in secs if s.get("type") == "result") + " " + " ".join(cs.get("results") or [])
    if "result" in types and not re.search(r"\d", res):
        r.w.append("phần result không có con số - nêu chỉ số trước/ sau, hoặc nói rõ chưa đo được và bằng chứng định tính thay thế; không bịa số")
    if "process" in types and not re.search(r"vì|bởi|do đó|nên |because|so that|quyết định|chọn|đánh đổi|trade-?off", low(" ".join(s.get("text", "") for s in secs if s.get("type") == "process"))):
        r.i.append("phần process chưa thấy lý do của các quyết định (vì…, nên chọn…) - đó là thứ người phỏng vấn muốn đọc")
    if cs.get("confidential") and not cs.get("permission"):
        r.w.append("dự án đánh dấu confidential - xin phép, che số liệu/ tên khách, hoặc để sau mật khẩu (ghi permission khi đã được đồng ý)")
    print(f"{cs.get('title', 'Case study')}: {len(secs)} phần, {total} từ, {nimg} hình, đọc ~{max(1, round(total / 200))} phút")
    return r


def main():
    ap = argparse.ArgumentParser(description="Soát và dựng CV, đối chiếu tin tuyển dụng, soát case study")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("check"); p.add_argument("spec")
    p = sub.add_parser("build"); p.add_argument("spec"); p.add_argument("--out", default="out"); p.add_argument("--template", choices=["classic", "sidebar"])
    p = sub.add_parser("match"); p.add_argument("spec"); p.add_argument("--jd", required=True); p.add_argument("--keywords")
    p = sub.add_parser("case"); p.add_argument("spec")
    a = ap.parse_args()
    if a.cmd == "check":
        r = Rep()
        cv = load(a.spec)
        yrs = check_cv(cv, r)
        nb = sum(len(e.get("bullets") or []) for e in cv.get("experience") or [])
        print(f"{cv.get('name', '?')}: {len(cv.get('experience') or [])} vị trí, {nb} gạch ý, khoảng {vn(yrs)} năm kinh nghiệm, {sum(len(words(t)) for t in all_text(cv))} từ")
    elif a.cmd == "build":
        r = cmd_build(a)
    elif a.cmd == "match":
        r = cmd_match(a)
    else:
        r = cmd_case(a)
    return r.show()


if __name__ == "__main__":
    sys.exit(main())
