# -*- coding: utf-8 -*-
"""certkit.py - giấy chứng nhận/ giấy khen, phiếu quà tặng (voucher), vé: soát và in hàng loạt theo danh sách.

  py certkit.py check spec.json [--data list.csv]          soát mẫu và danh sách
  py certkit.py build spec.json [--data list.csv] --out out [--split] [--limit N]
                                                          dựng all.pdf (mỗi dòng một trang) + preview.png (cần Playwright + Edge)
  py certkit.py names list.csv --col name [--out fixed.csv]   chuẩn hoá họ tên tiếng Việt
  py certkit.py serial --prefix GCN-2026- --count 50 [--width 4] [--start 1] [--out so.csv]
  py certkit.py serial --random 8 --prefix QT- --data list.csv --col code --out list-co-ma.csv

Script không vẽ chữ ký, con dấu hay mã QR: chừa chỗ ký/ đóng dấu thật; mã QR lấy từ ảnh do công cụ tin cậy tạo (qr_dir).
"""
import argparse
import base64
import csv
import datetime as dt
import html
import io
import json
import re
import secrets
import sys
import unicodedata
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = Path(__file__).resolve().parent.parent
SIZES = {"A4L": (297, 210), "A4P": (210, 297), "A5L": (210, 148), "A5P": (148, 210), "DL": (210, 99), "VOUCHER": (180, 80), "TICKET": (160, 60)}
DEFAULT_SIZE = {"certificate": "A4L", "voucher": "DL", "ticket": "TICKET"}
TYPES_VI = {"certificate": "giấy chứng nhận/ giấy khen", "voucher": "phiếu quà tặng/ voucher", "ticket": "vé"}
SAFE_ALPHA = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"      # bỏ 0 O 1 I L dễ nhầm
PH = re.compile(r"\{([a-zA-Z_][a-zA-Z0-9_]*)\}")
TEXT_KEYS = ["org", "title", "preline", "name", "body", "date_place", "serial", "verify", "headline", "value", "code", "valid_from", "valid_to",
             "contact", "event", "datetime", "venue", "seat", "price", "note"]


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


def nfc(s):
    return unicodedata.normalize("NFC", str(s))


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
        sys.exit(f"LỖI JSON hỏng: {ex}")


def read_csv(path):
    try:
        txt = Path(path).read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        sys.exit(f"LỖI không thấy tệp: {path}")
    except UnicodeDecodeError:
        sys.exit(f"LỖI {path} không phải UTF-8 - lưu lại CSV dạng UTF-8 (Excel: 'CSV UTF-8')")
    first = txt.splitlines()[0] if txt.strip() else ""
    delim = ";" if first.count(";") > first.count(",") else "\t" if first.count("\t") > first.count(",") else ","
    rd = csv.DictReader(io.StringIO(txt), delimiter=delim)
    cols = [c.strip() for c in (rd.fieldnames or [])]
    rows = [{(k or "").strip(): (v or "") for k, v in r.items()} for r in rd]
    return cols, rows


def write_csv(path, cols, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)


def size_of(spec):
    s = str(spec.get("size") or DEFAULT_SIZE.get(spec.get("type"), "A4L")).upper()
    if s in SIZES:
        return SIZES[s]
    m = re.fullmatch(r"(\d+(?:\.\d+)?)X(\d+(?:\.\d+)?)", s)
    if m:
        return float(m.group(1)), float(m.group(2))
    return None


def all_text(spec):
    out = [(k, str(spec[k])) for k in TEXT_KEYS if spec.get(k)]
    out += [(f"terms[{i}]", str(t)) for i, t in enumerate(spec.get("terms") or [])]
    for i, s in enumerate(spec.get("signers") or []):
        out += [(f"signers[{i}].{k}", str(s[k])) for k in ("name", "role") if s.get(k)]
    return out


def lum(hexc):
    h = hexc.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    v = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    v = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in v]
    return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]


def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def parse_date(s):
    m = re.fullmatch(r"\s*(\d{1,2})[/.-](\d{1,2})[/.-](\d{4})\s*", str(s))
    if not m:
        return None
    try:
        return dt.date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
    except ValueError:
        return None


def fix_name(s):
    s = re.sub(r"\s+", " ", nfc(s)).strip()
    return " ".join(w[:1].upper() + w[1:].lower() if not re.fullmatch(r"[A-ZĐ]\.?", w) else w for w in s.split(" "))


def name_issues(s):
    out = []
    raw = str(s)
    if raw != nfc(raw):
        out.append("chưa chuẩn Unicode NFC (dấu tổ hợp)")
    if raw != raw.strip() or "  " in raw:
        out.append("thừa khoảng trắng")
    t = raw.strip()
    if re.search(r"\d", t):
        out.append("có chữ số")
    letters = [c for c in t if c.isalpha()]
    if letters and (all(c.isupper() for c in letters) or all(c.islower() for c in letters)):
        out.append("viết toàn hoa/ toàn thường")
    elif t and fix_name(t) != re.sub(r"\s+", " ", nfc(t)).strip():
        out.append("viết hoa không đều")
    if len(t.split()) == 1 and t:
        out.append("chỉ có một từ - thiếu họ?")
    return out


# ---------- lint ----------
def lint(spec, cols, rows, r):
    typ = spec.get("type")
    if typ not in TYPES_VI:
        r.e.append(f"type phải là một trong: {', '.join(TYPES_VI)}")
        return
    if size_of(spec) is None:
        r.e.append(f"size lạ '{spec.get('size')}' (dùng {', '.join(SIZES)} hoặc RỘNGxCAO mm)")
    need = {"certificate": [("org", "đơn vị cấp"), ("title", "tên giấy"), ("name", "tên người nhận"), ("body", "lý do/ nội dung chứng nhận"), ("date_place", "nơi, ngày cấp")],
            "voucher": [("org", "đơn vị phát hành"), ("value", "giá trị/ ưu đãi"), ("valid_to", "hạn dùng"), ("code", "mã phiếu"), ("contact", "nơi dùng/ liên hệ")],
            "ticket": [("event", "tên sự kiện"), ("datetime", "ngày giờ"), ("venue", "địa điểm"), ("serial", "số vé")]}[typ]
    for k, lb in need:
        if not str(spec.get(k) or "").strip():
            r.e.append(f"thiếu {k} ({lb})")
    texts = all_text(spec)
    used = set()
    for k, t in texts:
        used |= set(PH.findall(t))
        if t != nfc(t):
            r.w.append(f"{k}: chưa chuẩn Unicode NFC")
        if re.search(r"\b(xxx+|lorem|TODO|\.\.\.\.+)\b|\[[^\]]*\]", t, re.I):
            r.w.append(f"{k}: còn chỗ chưa điền: \"{t[:50]}\"")
    if cols is None:
        if used:
            r.i.append(f"mẫu có trường thay thế {{{'}, {'.join(sorted(used))}}} - cần --data danh-sach.csv để in hàng loạt")
    else:
        for p in sorted(used - set(cols)):
            r.e.append(f"trường {{{p}}} trong mẫu không có cột tương ứng trong CSV (cột: {', '.join(cols)})")
        extra = [c for c in cols if c and c not in used and c != "qr"]
        if extra:
            r.i.append(f"cột CSV không dùng trong mẫu: {', '.join(extra)}")
        if not rows:
            r.e.append("CSV không có dòng dữ liệu nào")
        name_col = next(iter(PH.findall(str(spec.get("name") or ""))), None)
        id_cols = [c for k in ("serial", "code") for c in PH.findall(str(spec.get(k) or ""))]
        seen = {c: {} for c in id_cols}
        names = {}
        for n, row in enumerate(rows, 2):
            for c in used & set(cols):
                if not row.get(c, "").strip():
                    r.e.append(f"dòng {n}: ô '{c}' trống")
            for c in id_cols:
                v = row.get(c, "").strip()
                if v and v in seen[c]:
                    r.e.append(f"dòng {n}: {c} '{v}' trùng dòng {seen[c][v]}")
                seen[c].setdefault(v, n)
            if name_col in row:
                nm = row[name_col]
                iss = name_issues(nm)
                if iss:
                    r.w.append(f"dòng {n}: tên \"{nm.strip()}\" - {'; '.join(iss)} (lệnh names để chuẩn hoá)")
                if len(nm.strip()) > 30:
                    r.i.append(f"dòng {n}: tên dài {len(nm.strip())} ký tự - xem trang này sau khi dựng (chữ tự co)")
                key = fix_name(nm).lower()
                if key in names:
                    r.i.append(f"dòng {n}: tên \"{nm.strip()}\" trùng dòng {names[key]} - hai người khác nhau hay nhập hai lần?")
                names.setdefault(key, n)
        if typ == "voucher":
            for c in id_cols:
                vals = [row.get(c, "").strip() for row in rows]
                nums = [int(m.group(1)) for v in vals for m in [re.search(r"(\d+)$", v)] if m]
                if len(nums) == len(vals) >= 3 and all(b - a == 1 for a, b in zip(nums, nums[1:])):
                    r.w.append(f"mã phiếu ở cột '{c}' chạy liên tiếp - đoán được mã kế tiếp; dùng mã ngẫu nhiên (serial --random 8) nếu phiếu có giá trị")
    col = spec.get("colors") or {}
    try:
        paper, ink, acc = col.get("paper", "#FFFFFF"), col.get("ink", "#1F2430"), col.get("accent", "#8A6A2F")
        c1 = contrast(ink, paper)
        if c1 < 4.5:
            r.w.append(f"tương phản chữ/ nền {vn(c1)}:1 (< 4,5:1) - khó đọc, nhất là khi in")
        if contrast(acc, paper) < 3:
            r.i.append(f"màu nhấn trên nền {vn(contrast(acc, paper))}:1 - chỉ dùng cho mảng/ đường trang trí, không cho chữ nhỏ")
    except (ValueError, IndexError):
        r.e.append("colors: mã màu phải dạng #RRGGBB")
    if spec.get("logo") and not (Path(spec["_dir"]) / spec["logo"]).exists():
        r.e.append(f"không thấy logo: {spec['logo']}")
    if typ == "certificate":
        sg = spec.get("signers") or []
        if not sg:
            r.w.append("chưa có signers - giấy chứng nhận cần người ký (tên, chức danh) và chỗ ký/ đóng dấu")
        for i, s in enumerate(sg):
            if not s.get("name") or not s.get("role"):
                r.w.append(f"signers[{i}]: thiếu name hoặc role")
        if len(sg) > 3:
            r.i.append(f"{len(sg)} người ký - quá 3 chữ ký làm chân giấy chật")
        if not spec.get("serial"):
            r.i.append("chưa có serial (số hiệu/ số vào sổ) - cần để tra cứu và cấp lại")
        ttl = nfc(str(spec.get("title") or "")).lower()
        if re.search(r"văn bằng|bằng tốt nghiệp|bằng cử nhân|bằng thạc sĩ|bằng tiến sĩ|chứng chỉ quốc gia", ttl):
            r.w.append("tên giấy dùng từ của văn bằng thuộc hệ thống giáo dục quốc dân - chỉ cơ sở có thẩm quyền mới được cấp; khoá học/ sự kiện nên dùng 'Giấy chứng nhận hoàn thành' (thông tin chung, không phải tư vấn pháp lý)")
        if len(nfc(str(spec.get("body") or ""))) > 260:
            r.i.append("body dài hơn ~260 ký tự - nội dung chứng nhận nên 1-2 câu")
    if typ == "voucher":
        if not spec.get("terms"):
            r.w.append("chưa có terms - điều kiện dùng (áp dụng cho gì, không quy đổi tiền mặt, dùng một lần…)")
        elif len(spec["terms"]) > 6:
            r.i.append(f"{len(spec['terms'])} điều kiện - quá 5-6 dòng thì chữ sẽ rất nhỏ; đưa phần dài sang trang web/ mặt sau")
        d1, d2 = parse_date(spec.get("valid_from", "")), parse_date(spec.get("valid_to", ""))
        if spec.get("valid_to") and "{" not in str(spec["valid_to"]):
            if not d2:
                r.w.append(f"valid_to \"{spec['valid_to']}\" không phải ngày dd/mm/yyyy - ghi ngày cụ thể, không ghi 'đến hết tháng'")
            elif d2 < dt.date.today():
                r.w.append(f"valid_to {spec['valid_to']} đã qua")
            if d1 and d2 and d2 < d1:
                r.e.append("valid_to trước valid_from")
    if typ == "ticket":
        if not spec.get("price") and not spec.get("note"):
            r.i.append("chưa ghi price/ note - vé mời nên ghi 'Vé mời - không bán'")
        if "{" not in str(spec.get("serial") or ""):
            r.w.append("serial của vé không có trường thay thế - mọi vé sẽ cùng một số; dùng {serial} và cột CSV")
    b = spec.get("bleed", 3)
    if not isinstance(b, (int, float)) or b < 0:
        r.e.append("bleed phải là số mm >= 0")
    elif b == 0:
        r.i.append("bleed 0 - chỉ hợp in văn phòng có lề trắng; in xén cần tràn lề 2-3 mm")


# ---------- dựng ----------
def esc(s):
    return html.escape(nfc(s))


def fill(t, row):
    return PH.sub(lambda m: row.get(m.group(1), m.group(0)), str(t or ""))


def data_uri(p):
    mime = {".png": "image/png", ".svg": "image/svg+xml", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp"}.get(p.suffix.lower(), "image/png")
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()


def qr_for(spec, row):
    d = spec.get("qr_dir")
    if not d:
        return ""
    key = row.get("qr") or fill(spec.get("serial") or spec.get("code") or "", row)
    for ext in (".png", ".svg", ".jpg"):
        p = Path(spec["_dir"]) / d / (key + ext)
        if key and p.exists():
            return f'<img class="qr" src="{data_uri(p)}" alt="">'
    return '<div class="qr miss">QR</div>'


def page_html(spec, row, logo):
    typ = spec["type"]
    g = lambda k: esc(fill(spec.get(k), row))
    lg = f'<img class="logo" src="{logo}" alt="">' if logo else ""
    qr = qr_for(spec, row)
    if typ == "certificate":
        sg = "".join(f'<div class="sg"><div class="role">{esc(s.get("role", ""))}</div><div class="space"></div><div class="who">{esc(s.get("name", ""))}</div></div>'
                     for s in spec.get("signers") or [])
        foot = "".join(f"<span>{x}</span>" for x in [("Số: " + g("serial")) if spec.get("serial") else "", ("Tra cứu: " + g("verify")) if spec.get("verify") else ""] if x)
        return (f'<div class="frame"></div><div class="in cert">{lg}<div class="org">{g("org")}</div><h1>{g("title")}</h1>'
                f'<div class="pre">{g("preline")}</div><div class="name fit">{g("name")}</div><div class="rule"></div><p class="body">{g("body")}</p>'
                f'<div class="bottom"><div class="left">{qr}</div><div class="right"><div class="date">{g("date_place")}</div><div class="sgs">{sg}</div></div></div>'
                f'<div class="foot">{foot}</div></div>')
    if typ == "voucher":
        terms = "".join(f"<li>{esc(fill(t, row))}</li>" for t in spec.get("terms") or [])
        val = " - ".join(x for x in [g("valid_from"), g("valid_to")] if x)
        to = ('<div class="to">Tặng: ' + g("name") + "</div>") if spec.get("name") else ""
        return (f'<div class="band"><div class="vlabel">{g("headline") or "PHIẾU QUÀ TẶNG"}</div><div class="value fit">{g("value")}</div>'
                f'{to}</div>'
                f'<div class="in vou">{lg}<div class="org">{g("org")}</div><ul>{terms}</ul>'
                f'<div class="meta"><div><span>Hạn dùng</span><b>{val}</b></div><div><span>Mã phiếu</span><b class="code">{g("code")}</b></div>{qr}</div>'
                f'<div class="foot"><span>{g("contact")}</span></div></div>')
    stubw = spec.get("stub", 38)
    info = "".join(f"<div><span>{lb}</span><b>{g(k)}</b></div>" for k, lb in (("datetime", "Thời gian"), ("venue", "Địa điểm"), ("seat", "Chỗ"), ("price", "Giá vé")) if spec.get(k))
    seat = ('<div class="sv2">' + g("seat") + "</div>") if spec.get("seat") else ""
    stub = (f'<div class="stub" style="width:{stubw}mm"><div class="sv">{g("event")}</div><div class="sv2">{g("datetime")}</div>'
            f'{seat}<div class="code">{g("serial")}</div></div>') if stubw else ""
    return (f'<div class="in tic"><div class="main">{lg}<div class="org">{g("org")}</div><h1 class="fit">{g("event")}</h1><div class="info">{info}</div>'
            f'<div class="foot"><span>{g("note")}</span><span class="code">Số vé: {g("serial")}</span></div>{qr}</div>{stub}</div>')


def css(spec, w, h, b):
    c = spec.get("colors") or {}
    paper, ink, acc = c.get("paper", "#FFFFFF"), c.get("ink", "#1F2430"), c.get("accent", "#8A6A2F")
    modern = spec.get("style") == "modern"
    disp = "'Be Vietnam Pro'" if modern else "'Playfair Display'"
    u = min(w, h) / 210          # hệ số theo khổ
    fonts = (ROOT / "assets" / "fonts" / "fonts.css").resolve().as_uri()
    return f"""@import url("{fonts}");
@page{{size:{w + 2 * b}mm {h + 2 * b}mm;margin:0}}*{{box-sizing:border-box}}
html,body{{margin:0;background:#888}}body{{font-family:'Be Vietnam Pro',Arial,sans-serif;color:{ink}}}
.pg{{position:relative;width:{w + 2 * b}mm;height:{h + 2 * b}mm;background:{paper};overflow:hidden;page-break-after:always;break-after:page}}
.in{{position:absolute;left:{b}mm;top:{b}mm;width:{w}mm;height:{h}mm}}
.fit{{white-space:nowrap;overflow:hidden;max-width:100%}}
.logo{{height:{14 * u:.1f}mm;max-width:{50 * u:.1f}mm;object-fit:contain}}
.qr{{width:{24 * u:.1f}mm;height:{24 * u:.1f}mm}}.qr.miss{{border:.3mm dashed {acc};display:flex;align-items:center;justify-content:center;font-size:7pt;color:{acc}}}
.code{{font-family:Consolas,'Courier New',monospace;letter-spacing:.06em}}
.foot{{position:absolute;display:flex;justify-content:space-between;font-size:{7.5 * max(u, .87):.1f}pt;opacity:.75}}
/* chứng nhận */
.frame{{position:absolute;inset:{b + 9 * u:.1f}mm;border:{'0' if modern else f'.5mm solid {acc}'};outline:{'0' if modern else f'.2mm solid {acc}'};outline-offset:1.4mm}}
{f'.pg::before{{content:"";position:absolute;left:0;top:0;bottom:0;width:{b + 16 * u:.1f}mm;background:{acc}}}' if modern and spec.get('type') == 'certificate' else ''}
.cert{{padding:{22 * u:.1f}mm {(38 if modern else 30) * u:.1f}mm {16 * u:.1f}mm;text-align:{'left' if modern else 'center'};display:flex;flex-direction:column;align-items:{'flex-start' if modern else 'center'}}}
.cert .org{{font-size:{11 * u:.1f}pt;letter-spacing:.12em;text-transform:uppercase;font-weight:500;margin-top:{3 * u:.1f}mm}}
.cert h1{{font-family:{disp},serif;font-weight:500;font-size:{34 * u:.1f}pt;letter-spacing:.06em;margin:{7 * u:.1f}mm 0 {5 * u:.1f}mm;color:{acc};line-height:1.25}}
.cert .pre{{font-size:{11 * u:.1f}pt}}
.cert .name{{font-family:{disp},serif;font-weight:500;font-size:{40 * u:.1f}pt;line-height:1.5;width:100%;padding-top:.1em}}
.cert .rule{{width:{70 * u:.1f}mm;height:.3mm;background:{acc};margin:{1 * u:.1f}mm 0 {5 * u:.1f}mm}}
.cert .body{{font-size:{12 * u:.1f}pt;line-height:1.6;max-width:{190 * u:.1f}mm;margin:0}}
.cert .bottom{{position:absolute;left:{(38 if modern else 30) * u:.1f}mm;right:{30 * u:.1f}mm;bottom:{24 * u:.1f}mm;display:flex;justify-content:space-between;align-items:flex-end;text-align:center}}
.cert .date{{font-style:italic;font-size:{10.5 * u:.1f}pt;margin-bottom:{2 * u:.1f}mm;text-align:right}}
.sgs{{display:flex;gap:{14 * u:.1f}mm;justify-content:flex-end}}.sg{{min-width:{52 * u:.1f}mm}}
.sg .role{{font-size:{10 * u:.1f}pt;font-weight:500;text-transform:uppercase;letter-spacing:.04em}}.sg .space{{height:{22 * u:.1f}mm}}.sg .who{{font-size:{11 * u:.1f}pt;font-weight:500}}
.cert .foot{{left:{(38 if modern else 30) * u:.1f}mm;right:{30 * u:.1f}mm;bottom:{14 * u:.1f}mm}}
/* voucher */
.band{{position:absolute;left:0;top:0;bottom:0;width:{b + w * .36:.1f}mm;background:{acc};color:{paper};padding:{b + h * .14:.1f}mm {w * .03:.1f}mm {b + h * .1:.1f}mm {b + w * .035:.1f}mm;display:flex;flex-direction:column;justify-content:center}}
.vlabel{{font-size:{h * .085:.1f}pt;letter-spacing:.14em;text-transform:uppercase;font-weight:500}}
.value{{font-family:{disp},serif;font-weight:500;font-size:{h * .33:.1f}pt;line-height:1.3}}.to{{font-size:{h * .09:.1f}pt;margin-top:1mm}}
.vou{{padding:{h * .1:.1f}mm {w * .035:.1f}mm {h * .1:.1f}mm {w * .36 + w * .035:.1f}mm}}
.vou .logo{{height:{h * .14:.1f}mm}}.vou .org{{font-weight:500;font-size:{h * .11:.1f}pt;margin:.6mm 0 1.2mm}}
.vou ul{{margin:0;padding-left:1.1em;font-size:{h * .075:.1f}pt;line-height:1.45}}
.vou .meta{{position:absolute;left:{w * .395:.1f}mm;right:{w * .035:.1f}mm;bottom:{h * .17:.1f}mm;display:flex;gap:{w * .04:.1f}mm;align-items:flex-end}}
.vou .meta span,.tic .info span{{display:block;font-size:{max(5.5, h * .065):.1f}pt;text-transform:uppercase;letter-spacing:.08em;opacity:.7}}
.vou .meta b{{font-size:{h * .1:.1f}pt;font-weight:500}}.vou .qr{{margin-left:auto;width:{h * .26:.1f}mm;height:{h * .26:.1f}mm}}
.vou .foot{{left:{w * .395:.1f}mm;right:{w * .035:.1f}mm;bottom:{h * .07:.1f}mm}}
/* vé */
.tic{{display:flex}}.tic .main{{position:relative;flex:1;min-width:0;padding:{h * .1:.1f}mm {h * .12:.1f}mm;border-top:{h * .05:.1f}mm solid {acc}}}
.tic .logo{{height:{h * .15:.1f}mm}}.tic .org{{font-size:{h * .11:.1f}pt;text-transform:uppercase;letter-spacing:.1em}}
.tic h1{{font-family:{disp},serif;font-weight:500;font-size:{h * .36:.1f}pt;margin:{h * .02:.1f}mm 0 {h * .04:.1f}mm;color:{acc};line-height:1.35}}
.tic .info{{display:flex;gap:{h * .12:.1f}mm;flex-wrap:wrap}}.tic .info b{{font-size:{h * .14:.1f}pt;font-weight:500}}
.tic .foot{{left:{h * .12:.1f}mm;right:{h * .12:.1f}mm;bottom:{h * .07:.1f}mm}}.tic .qr{{position:absolute;right:{h * .1:.1f}mm;top:{h * .14:.1f}mm;width:{h * .3:.1f}mm;height:{h * .3:.1f}mm}}
.stub{{border-left:.3mm dashed {ink};border-top:{h * .05:.1f}mm solid {acc};padding:{h * .1:.1f}mm {h * .07:.1f}mm;display:flex;flex-direction:column;gap:1mm;font-size:{h * .11:.1f}pt}}
.stub .sv{{font-weight:500;line-height:1.3}}.stub .sv2{{opacity:.8}}.stub .code{{margin-top:auto;font-size:{h * .12:.1f}pt}}
"""


JS_FIT = """() => { const out = [];
 document.querySelectorAll('.pg').forEach((pg, i) => { pg.querySelectorAll('.fit').forEach(el => {
   const f0 = parseFloat(getComputedStyle(el).fontSize); let f = f0;
   while (el.scrollWidth > el.clientWidth + 1 && f > f0 * 0.4) { f -= 0.5; el.style.fontSize = f + 'px'; }
   if (f < f0) out.push([i, el.textContent, Math.round(f / f0 * 100), el.scrollWidth > el.clientWidth + 1]); });
   const inn = pg.querySelector('.in'), R = inn.getBoundingClientRect();
   const bot = pg.querySelector('.bottom, .meta, .foot'); const body = pg.querySelector('.body, ul, .info');
   if (bot && body && body.getBoundingClientRect().bottom > bot.getBoundingClientRect().top + 1) out.push([i, '__overlap__', 0, true]);
   inn.querySelectorAll('*').forEach(el => { const q = el.getBoundingClientRect(); if (q.width && (q.right > R.right + 2 || q.bottom > R.bottom + 2)) out.push([i, '__out__', 0, true]); });
 }); return out; }"""


def cmd_check(a):
    spec = load(a.spec)
    spec["_dir"] = str(Path(a.spec).resolve().parent)
    r = Rep()
    cols, rows = read_csv(a.data) if a.data else (None, [])
    lint(spec, cols, rows, r)
    if spec.get("type") in TYPES_VI:
        print(f"{TYPES_VI[spec['type']]}: {len(rows) if cols is not None else 1} bản" + (f", khổ {vn(size_of(spec)[0])} x {vn(size_of(spec)[1])} mm" if size_of(spec) else ""))
    return r.show()


def cmd_build(a):
    spec = load(a.spec)
    spec["_dir"] = str(Path(a.spec).resolve().parent)
    r = Rep()
    cols, rows = read_csv(a.data) if a.data else (None, [{}])
    lint(spec, cols, rows, r)
    if r.e:
        return r.show()
    if a.limit:
        rows = rows[:a.limit]
    w, h = size_of(spec)
    b = spec.get("bleed", 3)
    logo = data_uri(Path(spec["_dir"]) / spec["logo"]) if spec.get("logo") else ""
    pages = "".join(f'<div class="pg">{page_html(spec, row, logo)}</div>' for row in rows)
    doc = f'<!doctype html><html lang="vi"><meta charset="utf-8"><title>{esc(spec.get("title") or spec.get("event") or spec.get("org") or "")}</title><style>{css(spec, w, h, b)}</style>{pages}</html>'
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "all.html").write_text(doc, encoding="utf-8")
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("LỖI cần Playwright: py -m pip install playwright (và Microsoft Edge)")
    mm = 96 / 25.4
    with sync_playwright() as p:
        br = _launch_browser(p, args=["--allow-file-access-from-files"])
        pg = br.new_page(viewport={"width": int((w + 2 * b) * mm) + 2, "height": int((h + 2 * b) * mm) + 2})
        pg.goto((out / "all.html").resolve().as_uri())
        pg.evaluate("document.fonts.ready")
        pg.wait_for_timeout(300)
        for i, text, pct, bad in pg.evaluate(JS_FIT):
            n = i + 2 if cols is not None else 1
            where = f"dòng {n}" if cols is not None else "mẫu"
            if text == "__overlap__":
                r.w.append(f"{where}: nội dung chạm phần chân (chữ ký/ hạn dùng) - rút gọn nội dung hoặc tăng khổ")
            elif text == "__out__":
                r.w.append(f"{where}: có phần tử tràn ra ngoài khổ thành phẩm")
            elif bad:
                r.w.append(f"{where}: \"{text}\" vẫn tràn dù đã co còn {pct}% - rút gọn hoặc đổi bố cục")
            elif pct < 75:
                r.w.append(f"{where}: \"{text}\" phải co còn {pct}% cỡ chữ - trang này trông khác các trang khác; xem lại")
            else:
                r.i.append(f"{where}: \"{text}\" co còn {pct}% cỡ chữ để vừa dòng")
        pg.emulate_media(media="print")
        pg.pdf(path=str(out / "all.pdf"), width=f"{w + 2 * b}mm", height=f"{h + 2 * b}mm", print_background=True, prefer_css_page_size=True)
        pg.emulate_media(media="screen")
        pg.locator(".pg").first.screenshot(path=str(out / "preview.png"))
        if a.split:
            d = out / "rieng"
            d.mkdir(exist_ok=True)
            for i, row in enumerate(rows):
                key = fill(spec.get("serial") or spec.get("code") or "", row) or f"{i + 1:03d}"
                key = re.sub(r"[^A-Za-z0-9_-]+", "-", key).strip("-") or f"{i + 1:03d}"
                pg.pdf(path=str(d / f"{key}.pdf"), width=f"{w + 2 * b}mm", height=f"{h + 2 * b}mm", print_background=True, page_ranges=str(i + 1))
        br.close()
    print(f"-> {out}: all.pdf ({len(rows)} trang, {vn(w + 2 * b)} x {vn(h + 2 * b)} mm gồm tràn lề {vn(b)} mm), all.html, preview.png" + (f", rieng/ ({len(rows)} PDF)" if a.split else ""))
    if spec["type"] == "certificate":
        r.i.append("Chỗ ký và đóng dấu để trống - ký/ đóng dấu thật sau khi in; script không tạo chữ ký hay con dấu")
    if spec.get("qr_dir") is None and spec.get("verify"):
        r.i.append("Chưa có mã QR: tạo ảnh QR cho từng đường dẫn tra cứu bằng công cụ tin cậy, đặt vào qr_dir với tên <số hiệu>.png, rồi quét thử bản in")
    return r.show()


def cmd_names(a):
    cols, rows = read_csv(a.data)
    if a.col not in cols:
        sys.exit(f"LỖI không có cột '{a.col}' (cột: {', '.join(cols)})")
    n = 0
    for i, row in enumerate(rows, 2):
        old = row[a.col]
        new = fix_name(old)
        if new != old:
            n += 1
            print(f"dòng {i}: \"{old}\" -> \"{new}\"")
            row[a.col] = new
        for iss in name_issues(new):
            if iss in ("có chữ số", "chỉ có một từ - thiếu họ?"):
                print(f"CẢNH BÁO dòng {i}: \"{new}\" - {iss}")
    print(f"{n}/{len(rows)} tên được chuẩn hoá (NFC, khoảng trắng, viết hoa chữ đầu mỗi từ)")
    if a.out:
        write_csv(a.out, cols, rows)
        print(f"-> {a.out}")
    elif n:
        print("THÔNG TIN thêm --out ten-tep.csv để ghi kết quả")
    print("THÔNG TIN Script không biết tên đúng: tên có chữ lót viết thường, tên dân tộc thiểu số, tên nước ngoài (McDonald, van der…) phải soát tay; luôn cho người nhận xác nhận tên.")
    return 0


def cmd_serial(a):
    cols, rows = read_csv(a.data) if a.data else ([], [])
    count = len(rows) if a.data else a.count
    if not count or count < 1:
        sys.exit("LỖI cần --count N hoặc --data danh-sach.csv")
    if a.random:
        if a.random < 6:
            print("CẢNH BÁO mã ngẫu nhiên dưới 6 ký tự dễ đoán với phiếu có giá trị")
        seen = set()
        while len(seen) < count:
            seen.add(a.prefix + "".join(secrets.choice(SAFE_ALPHA) for _ in range(a.random)))
        vals = sorted(seen, key=lambda _: secrets.randbelow(10 ** 9))
    else:
        width = max(a.width, len(str(a.start + count - 1)))
        vals = [f"{a.prefix}{i:0{width}d}" for i in range(a.start, a.start + count)]
    if a.data:
        if a.col in cols and any(r.get(a.col, "").strip() for r in rows) and not a.force:
            sys.exit(f"LỖI cột '{a.col}' đã có dữ liệu - thêm --force để ghi đè (số đã cấp không nên đổi)")
        if a.col not in cols:
            cols.append(a.col)
        for r_, v in zip(rows, vals):
            r_[a.col] = v
    else:
        cols, rows = [a.col], [{a.col: v} for v in vals]
    if a.out:
        write_csv(a.out, cols, rows)
        print(f"-> {a.out}: {count} mã ở cột '{a.col}' ({vals[0]} … {vals[-1]})")
    else:
        print("\n".join(vals))
    if a.random:
        print(f"THÔNG TIN Bảng chữ {len(SAFE_ALPHA)} ký tự (bỏ 0 O 1 I L); lưu tệp mã ở nơi an toàn - đây là sổ đối chiếu khi khách dùng phiếu.")
    return 0


def main():
    ap = argparse.ArgumentParser(description="Giấy chứng nhận, voucher, vé - soát và in theo danh sách")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("check"); p.add_argument("spec"); p.add_argument("--data")
    p = sub.add_parser("build"); p.add_argument("spec"); p.add_argument("--data"); p.add_argument("--out", default="out")
    p.add_argument("--split", action="store_true"); p.add_argument("--limit", type=int)
    p = sub.add_parser("names"); p.add_argument("data"); p.add_argument("--col", default="name"); p.add_argument("--out")
    p = sub.add_parser("serial"); p.add_argument("--prefix", default=""); p.add_argument("--count", type=int); p.add_argument("--start", type=int, default=1)
    p.add_argument("--width", type=int, default=4); p.add_argument("--random", type=int); p.add_argument("--data"); p.add_argument("--col", default="serial")
    p.add_argument("--out"); p.add_argument("--force", action="store_true")
    a = ap.parse_args()
    return {"check": cmd_check, "build": cmd_build, "names": cmd_names, "serial": cmd_serial}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
