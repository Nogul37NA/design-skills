"""calkit.py - dữ liệu lịch Việt (dương + âm, ngày lễ), dựng lịch in và trang ruột sổ.
Thư viện chuẩn Python; `build` cần Microsoft Edge + `py -m pip install playwright`.

  py calkit.py lunar 2027-02-06                 # đổi một ngày dương sang âm lịch (múi giờ Việt Nam, UTC+7)
  py calkit.py data --year 2027 [--out cal.json]  # Tết, tháng nhuận, ngày lễ, các ngày 1 và rằm; xuất JSON đủ 365/366 ngày
  py calkit.py check calendar.json              # soát spec lịch
  py calkit.py build calendar.json --out out    # -> calendar.pdf (mỗi tháng một trang hoặc poster cả năm), ảnh xem thử
        # type: wall (lịch treo tường), desk (lịch để bàn), poster (lịch cả năm một tờ)
  py calkit.py paper --type dot --size A5 [--step 5 --margin 10 --out page.svg]
        # trang ruột sổ: lined (kẻ ngang), grid (ô vuông), dot (chấm), weekly (tuần)

Âm lịch tính bằng thuật toán thiên văn (sóc và trung khí theo giờ Việt Nam); ngày nghỉ lễ chính thức và nghỉ bù
theo thông báo hằng năm của cơ quan nhà nước - đối chiếu trước khi in.
Mã thoát: 1 nếu có LỖI.
"""
import argparse
import calendar as pycal
import datetime as dt
import html
import json
import math
import pathlib
import re
import struct
import sys

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

esc = html.escape
ROOT = pathlib.Path(__file__).resolve().parent.parent
MM = 96 / 25.4
TZ = 7
CAN = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"]
CHI = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]
MONTH_VI = ["Một", "Hai", "Ba", "Tư", "Năm", "Sáu", "Bảy", "Tám", "Chín", "Mười", "Mười một", "Mười hai"]
LUNAR_MONTH = ["Giêng", "Hai", "Ba", "Tư", "Năm", "Sáu", "Bảy", "Tám", "Chín", "Mười", "Một", "Chạp"]
WD = ["T2", "T3", "T4", "T5", "T6", "T7", "CN"]
WD_FULL = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ nhật"]
SIZES = {"A6": (105, 148), "A5": (148, 210), "B5": (176, 250), "A4": (210, 297), "A3": (297, 420), "A2": (420, 594)}
# (ngày, tháng, tên, nghỉ lễ theo Bộ luật Lao động?)
SOLAR = [(1, 1, "Tết Dương lịch", True), (14, 2, "Valentine", False), (8, 3, "Quốc tế Phụ nữ", False), (30, 4, "Giải phóng miền Nam", True),
         (1, 5, "Quốc tế Lao động", True), (1, 6, "Quốc tế Thiếu nhi", False), (2, 9, "Quốc khánh", True), (20, 10, "Phụ nữ Việt Nam", False),
         (20, 11, "Nhà giáo Việt Nam", False), (24, 12, "Đêm Giáng sinh", False), (25, 12, "Giáng sinh", False)]
LUNAR = [(1, 1, "Mùng 1 Tết", True), (2, 1, "Mùng 2 Tết", True), (3, 1, "Mùng 3 Tết", True), (15, 1, "Rằm tháng Giêng", False),
         (10, 3, "Giỗ Tổ Hùng Vương", True), (15, 4, "Phật đản", False), (5, 5, "Tết Đoan Ngọ", False), (15, 7, "Vu Lan", False),
         (15, 8, "Tết Trung thu", False), (23, 12, "Ông Công Ông Táo", False)]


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


class Rep:
    def __init__(self):
        self.e, self.w, self.i = [], [], []

    def done(self, ok="Không phát hiện lỗi."):
        seen = set()
        for tag, arr in (("THÔNG TIN", self.i), ("CẢNH BÁO", self.w), ("LỖI", self.e)):
            for m in arr:
                if (tag, m) not in seen:
                    seen.add((tag, m))
                    print(f"{tag} {m}")
        if not self.e and not self.w and ok:
            print(ok)
        return 1 if self.e else 0


# ---------- âm lịch (thuật toán Hồ Ngọc Đức, theo Jean Meeus) ----------
def jd_from_date(d, m, y):
    a = (14 - m) // 12
    yy = y + 4800 - a
    mm = m + 12 * a - 3
    return d + (153 * mm + 2) // 5 + 365 * yy + yy // 4 - yy // 100 + yy // 400 - 32045


def _new_moon(k):
    T = k / 1236.85
    T2, T3, dr = T * T, T * T * T, math.pi / 180
    jd1 = 2415020.75933 + 29.53058868 * k + 0.0001178 * T2 - 0.000000155 * T3
    jd1 += 0.00033 * math.sin((166.56 + 132.87 * T - 0.009173 * T2) * dr)
    M = 359.2242 + 29.10535608 * k - 0.0000333 * T2 - 0.00000347 * T3
    Mpr = 306.0253 + 385.81691806 * k + 0.0107306 * T2 + 0.00001236 * T3
    F = 21.2964 + 390.67050646 * k - 0.0016528 * T2 - 0.00000239 * T3
    c = (0.1734 - 0.000393 * T) * math.sin(M * dr) + 0.0021 * math.sin(2 * dr * M)
    c = c - 0.4068 * math.sin(Mpr * dr) + 0.0161 * math.sin(dr * 2 * Mpr)
    c = c - 0.0004 * math.sin(dr * 3 * Mpr)
    c = c + 0.0104 * math.sin(dr * 2 * F) - 0.0051 * math.sin(dr * (M + Mpr))
    c = c - 0.0074 * math.sin(dr * (M - Mpr)) + 0.0004 * math.sin(dr * (2 * F + M))
    c = c - 0.0004 * math.sin(dr * (2 * F - M)) - 0.0006 * math.sin(dr * (2 * F + Mpr))
    c = c + 0.0010 * math.sin(dr * (2 * F - Mpr)) + 0.0005 * math.sin(dr * (2 * Mpr + M))
    if T < -11:
        delta = 0.001 + 0.000839 * T + 0.0002261 * T2 - 0.00000845 * T3 - 0.000000081 * T * T3
    else:
        delta = -0.000278 + 0.000265 * T + 0.000262 * T2
    return jd1 + c - delta


def new_moon_day(k):
    return math.floor(_new_moon(k) + 0.5 + TZ / 24)


def sun_longitude(day_number):
    jdn = day_number - 0.5 - TZ / 24
    T = (jdn - 2451545.0) / 36525
    T2, dr = T * T, math.pi / 180
    M = 357.52910 + 35999.05030 * T - 0.0001559 * T2 - 0.00000048 * T * T2
    L0 = 280.46645 + 36000.76983 * T + 0.0003032 * T2
    DL = (1.914600 - 0.004817 * T - 0.000014 * T2) * math.sin(dr * M) + (0.019993 - 0.000101 * T) * math.sin(dr * 2 * M) + 0.000290 * math.sin(dr * 3 * M)
    L = (L0 + DL) * dr
    L -= math.pi * 2 * math.floor(L / (math.pi * 2))
    return math.floor(L / math.pi * 6)


def lunar_month11(y):
    off = jd_from_date(31, 12, y) - 2415021
    k = math.floor(off / 29.530588853)
    nm = new_moon_day(k)
    if sun_longitude(nm) >= 9:
        nm = new_moon_day(k - 1)
    return nm


def leap_month_offset(a11):
    k = math.floor((a11 - 2415021.076998695) / 29.530588853 + 0.5)
    i = 1
    arc = sun_longitude(new_moon_day(k + i))
    while True:
        last = arc
        i += 1
        arc = sun_longitude(new_moon_day(k + i))
        if not (arc != last and i < 14):
            break
    return i - 1


def solar2lunar(d, m, y):
    """-> (ngày, tháng, năm âm, nhuận 0/1)"""
    day = jd_from_date(d, m, y)
    k = math.floor((day - 2415021.076998695) / 29.530588853)
    kk = k + 1
    start = new_moon_day(kk)
    while start > day:                 # sóc thật có thể lệch sóc trung bình gần một ngày: lùi tới khi sóc <= ngày
        kk -= 1
        start = new_moon_day(kk)
    a11 = lunar_month11(y)
    b11 = a11
    if a11 >= start:
        ly = y
        a11 = lunar_month11(y - 1)
    else:
        ly = y + 1
        b11 = lunar_month11(y + 1)
    ld = day - start + 1
    diff = math.floor((start - a11) / 29)
    leap = 0
    lm = diff + 11
    if b11 - a11 > 365:
        lmo = leap_month_offset(a11)
        if diff >= lmo:
            lm = diff + 10
            if diff == lmo:
                leap = 1
    if lm > 12:
        lm -= 12
    if lm >= 11 and diff < 4:
        ly -= 1
    return ld, lm, ly, leap


def can_chi(y):
    return f"{CAN[(y + 6) % 10]} {CHI[(y + 8) % 12]}"


def year_data(year, events=None):
    """Danh sách ngày: {date, wd(0=T2), lunar:[d,m,y,leap], holiday, off, event}"""
    days, d = [], dt.date(year, 1, 1)
    ev = {}
    for e in events or []:
        ev.setdefault(e["date"], []).append(e["label"])
    while d.year == year:
        ld, lm, ly, leap = solar2lunar(d.day, d.month, d.year)
        names, off = [], False
        for dd, mm, name, o in SOLAR:
            if (d.day, d.month) == (dd, mm):
                names.append(name)
                off = off or o
        if not leap:
            for dd, mm, name, o in LUNAR:
                if (ld, lm) == (dd, mm):
                    names.append(name)
                    off = off or o
        days.append({"date": d.isoformat(), "wd": d.weekday(), "lunar": [ld, lm, ly, leap], "holiday": " · ".join(names), "off": off,
                     "event": " · ".join(ev.get(d.isoformat(), []))})
        d += dt.timedelta(days=1)
    # giao thừa: ngày cuối tháng Chạp (hôm trước mùng 1 Tết)
    for i, x in enumerate(days):
        if x["lunar"][:2] == [1, 1] and not x["lunar"][3] and i > 0:
            days[i - 1]["holiday"] = (days[i - 1]["holiday"] + " · " if days[i - 1]["holiday"] else "") + "Giao thừa"
    return days


def cmd_lunar(a):
    try:
        d = dt.date.fromisoformat(a.date)
    except ValueError:
        print("LỖI Ngày dạng YYYY-MM-DD")
        return 1
    ld, lm, ly, leap = solar2lunar(d.day, d.month, d.year)
    print(f"{WD_FULL[d.weekday()]} {d.day:02d}/{d.month:02d}/{d.year} = ngày {ld} tháng {LUNAR_MONTH[lm - 1]}{' nhuận' if leap else ''} năm {can_chi(ly)} ({ld}/{lm}{'n' if leap else ''}/{ly} âm lịch)")
    return 0


def cmd_data(a):
    r = Rep()
    if not 1900 <= a.year <= 2199:
        r.e.append("Năm trong khoảng 1900-2199")
        return r.done()
    days = year_data(a.year)
    tet = next(x for x in days if x["lunar"][:2] == [1, 1] and not x["lunar"][3])
    td = dt.date.fromisoformat(tet["date"])
    print(f"Năm {a.year}: {len(days)} ngày; Tết {can_chi(tet['lunar'][2])} rơi vào {WD_FULL[td.weekday()]} {td.day:02d}/{td.month:02d}/{a.year}")
    leaps = sorted({(x["lunar"][1], x["lunar"][2]) for x in days if x["lunar"][3]})
    for lm, ly in leaps:
        print(f"  năm âm lịch {can_chi(ly)} có tháng {LUNAR_MONTH[lm - 1]} nhuận")
    print("  Ngày lễ, kỷ niệm (* = nghỉ lễ theo Bộ luật Lao động; chưa gồm nghỉ bù, hoán đổi):")
    for x in days:
        if x["holiday"]:
            d = dt.date.fromisoformat(x["date"])
            print(f"   {'*' if x['off'] else ' '} {WD[d.weekday()]:>2} {d.day:02d}/{d.month:02d}  {x['holiday']}  (âm {x['lunar'][0]}/{x['lunar'][1]})")
    if a.out:
        p = pathlib.Path(a.out)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps({"year": a.year, "can_chi": can_chi(tet["lunar"][2]), "days": days}, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"-> {p}")
    r.i.append("Số ngày nghỉ Tết Âm lịch, Quốc khánh (2 ngày) và lịch nghỉ bù do cơ quan nhà nước thông báo từng năm - đối chiếu trước khi in")
    return r.done("")


# ---------- spec lịch ----------
DEF_SIZE = {"wall": (297, 420), "desk": (210, 148), "poster": (420, 594)}


def hex_rgb(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def contrast(a, b):
    def lum(c):
        f = [v / 255 for v in hex_rgb(c)]
        f = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in f]
        return 0.2126 * f[0] + 0.7152 * f[1] + 0.0722 * f[2]
    la, lb = lum(a), lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def img_size(p):
    try:
        b = p.read_bytes()
    except OSError:
        return None
    if b[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", b[16:24])
    if b[:2] == b"\xff\xd8":
        i = 2
        while i < len(b) - 9:
            if b[i] != 0xFF:
                i += 1
                continue
            m = b[i + 1]
            if 0xC0 <= m <= 0xCF and m not in (0xC4, 0xC8, 0xCC):
                h, w = struct.unpack(">HH", b[i + 5:i + 9])
                return w, h
            i += 2 + struct.unpack(">H", b[i + 2:i + 4])[0]
    return None


def load(path, r):
    try:
        s = json.loads(pathlib.Path(path).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as ex:
        r.e.append(f"Không đọc được {path}: {ex}")
        return None
    y = s.get("year")
    if not isinstance(y, int) or not 1900 <= y <= 2199:
        r.e.append("year phải là số nguyên 1900-2199")
    typ = s.get("type", "wall")
    if typ not in DEF_SIZE:
        r.e.append("type phải là wall, desk hoặc poster")
        typ = "wall"
    s["type"] = typ
    size = s.get("size") or list(DEF_SIZE[typ])
    if isinstance(size, str):
        size = list(SIZES.get(size.upper(), ())) or None
    if not (isinstance(size, list) and len(size) == 2 and all(isinstance(v, (int, float)) and v >= 60 for v in size)):
        r.e.append("size phải là [rộng, cao] mm hoặc tên khổ (A5, A4, A3, A2)")
        size = list(DEF_SIZE[typ])
    s["size"] = size
    if s.get("week_start", "mon") not in ("mon", "sun"):
        r.e.append("week_start phải là mon hoặc sun")
    if s.get("lunar", "all") not in ("all", "key", "none"):
        r.e.append("lunar phải là all (mọi ngày), key (mùng 1 và rằm) hoặc none")
    c = {"bg": "#FBF8F1", "ink": "#1E2A26", "accent": "#B4321E", "muted": "#7A7F78", "panel": "#1F5E3F", **s.get("colors", {})}
    for k, v in c.items():
        if not re.fullmatch(r"#[0-9a-fA-F]{6}|#[0-9a-fA-F]{3}", str(v)):
            r.e.append(f"colors.{k} phải là mã hex")
            return None
    s["colors"] = c
    return None if r.e else s


def lint(s, r, base):
    c, typ, (W, H) = s["colors"], s["type"], s["size"]
    if contrast(c["ink"], c["bg"]) < 4.5:
        r.e.append(f"Tương phản số ngày/ nền {vn(contrast(c['ink'], c['bg']), 2)}:1 < 4,5:1")
    if contrast(c["accent"], c["bg"]) < 3:
        r.w.append(f"Màu nhấn (Chủ nhật, ngày lễ) trên nền chỉ {vn(contrast(c['accent'], c['bg']), 2)}:1 - số ngày lễ khó đọc (nên >= 3:1)")
    if contrast(c["muted"], c["bg"]) < 3:
        r.w.append(f"Màu phụ (ngày âm, thứ) trên nền chỉ {vn(contrast(c['muted'], c['bg']), 2)}:1 - chữ nhỏ sẽ mất (nên >= 3:1, tốt nhất 4,5:1)")
    if typ == "wall" and W > H:
        r.i.append("Lịch treo tường thường là khổ đứng; khổ ngang cần 2 lỗ treo hoặc nẹp")
    if typ == "desk" and (W < 150 or H < 100):
        r.w.append(f"Lịch để bàn {vn(W)} x {vn(H)} mm nhỏ - số ngày và ngày âm sẽ khó đọc từ 50-60 cm")
    if typ == "poster" and s.get("lunar", "all") == "all":
        r.i.append("Poster cả năm: ô ngày nhỏ nên chỉ đánh dấu mùng 1 và rằm (lunar: key) hoặc bỏ ngày âm")
    imgs = s.get("images", [])
    if typ != "poster":
        if imgs and len(imgs) != 12:
            r.w.append(f"images có {len(imgs)} ảnh - cần 12 (mỗi tháng một ảnh); tháng thiếu sẽ dùng mảng màu")
        for i, im in enumerate(imgs[:12]):
            p = pathlib.Path(im) if pathlib.Path(im).is_absolute() else base / im
            if not p.exists():
                r.e.append(f"Không thấy ảnh tháng {i + 1}: {im}")
                continue
            dim = img_size(p)
            if dim:
                need = (W + 6) * (1 if typ == "wall" else 0.42)
                ppi = dim[0] / (need / 25.4)
                if ppi < 150:
                    r.e.append(f"Ảnh tháng {i + 1} {dim[0]}x{dim[1]} px chỉ {vn(ppi, 0)} ppi ở cỡ in - sẽ vỡ (cần >= 300; lịch khổ lớn xem xa chấp nhận 200)")
                elif ppi < 250:
                    r.w.append(f"Ảnh tháng {i + 1} đạt {vn(ppi, 0)} ppi ở cỡ in - nên >= 300")
        if imgs:
            r.i.append("Kiểm quyền sử dụng 12 ảnh cho in và phát hành (số bản, thời hạn)")
    for e in s.get("events", []):
        try:
            d = dt.date.fromisoformat(str(e.get("date")))
            if d.year != s["year"]:
                r.w.append(f"Sự kiện {e.get('date')} không thuộc năm {s['year']} - sẽ không hiện")
        except ValueError:
            r.e.append(f"Sự kiện có ngày sai dạng YYYY-MM-DD: {e.get('date')}")
        if not str(e.get("label", "")).strip():
            r.e.append(f"Sự kiện {e.get('date')} thiếu label")
        elif len(str(e["label"])) > 28:
            r.w.append(f"Nhãn sự kiện dài {len(str(e['label']))} ký tự (\"{str(e['label'])[:28]}…\") - ô ngày chỉ chứa được khoảng 20-28 ký tự")
    if s.get("bleed", 3) < 3:
        r.w.append("Tràn lề < 3 mm")
    if not s.get("title"):
        r.i.append("Chưa có title (tên thương hiệu/ tên lịch trên bìa và chân trang)")
    yr = dt.date.today().year
    if s["year"] < yr:
        r.w.append(f"Năm {s['year']} đã qua")
    r.i.append("Ngày nghỉ lễ chính thức và nghỉ bù theo thông báo hằng năm - đối chiếu trước khi in; ngày âm tính theo giờ Việt Nam")


def cmd_check(a):
    r = Rep()
    s = load(a.spec, r)
    if s:
        lint(s, r, pathlib.Path(a.spec).resolve().parent)
        print(f"Lịch {s['type']} {s['year']} ({can_chi(s['year'])}), khổ {vn(s['size'][0])} x {vn(s['size'][1])} mm")
    return r.done("Spec hợp lệ.")


CSS = """
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:%(body)s;color:%(ink)s;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.page{position:relative;width:%(FW)smm;height:%(FH)smm;background:%(bg)s;overflow:hidden;break-after:page}
.in{position:absolute;left:%(bl)smm;top:%(bl)smm;width:%(W)smm;height:%(H)smm}
.hero{position:absolute;background:%(panel)s center/cover no-repeat}
.serif{font-family:%(tf)s;font-weight:500}
.wd{display:grid;grid-template-columns:repeat(7,1fr);text-transform:uppercase;letter-spacing:.12em;color:%(muted)s}
.wd span.sun,.d.sun .n,.d.hol .n{color:%(accent)s}
.grid{display:grid;grid-template-columns:repeat(7,1fr);grid-auto-rows:1fr}
.d{position:relative;border-top:.2mm solid %(line)s;overflow:hidden;min-height:0}
.d.x{border-top-color:transparent}
.d .n{font-weight:500;line-height:1}
.d .l{color:%(muted)s;line-height:1}
.d .l.k{color:%(accent)s}
.d .t{color:%(accent)s;line-height:1.2;overflow:hidden}
.d .t.ev{color:%(ink)s}
.foot{position:absolute;color:%(muted)s;letter-spacing:.1em;text-transform:uppercase}
.cover{background:%(panel)s;color:%(onpanel)s}
.hole{position:absolute;border:.2mm dashed #E5484D;border-radius:50%%;display:none}
.g{position:absolute;pointer-events:none;display:none;border:.2mm solid #E5484D}
body.guides .g,body.guides .hole{display:block}
/* poster */
.mini{display:grid;grid-template-columns:repeat(7,1fr);text-align:center}
.mini span{line-height:1.9}
.mini .h{color:%(muted)s;font-size:.72em;letter-spacing:.05em}
.mini .sun,.mini .hol{color:%(accent)s}
.mini .hol{font-weight:500}
.mini .k{text-decoration:underline;text-decoration-color:%(muted)s;text-underline-offset:.25em}
"""

OVER_JS = r"""() => { const out = []; document.querySelectorAll('.d').forEach(el => { if (el.scrollHeight > el.clientHeight + 1 || el.scrollWidth > el.clientWidth + 1) out.push(el.dataset.d); }); return out; }"""


def lunar_label(x, mode):
    ld, lm, _, leap = x["lunar"]
    key = ld in (1, 15)
    if mode == "none" or (mode == "key" and not key):
        return "", key
    return (f"{ld}/{lm}{'n' if leap else ''}" if ld == 1 else str(ld)), key


def month_cells(days, year, month, start, mode, u, labels=True):
    """u: hệ số cỡ (mm) cho số ngày."""
    first = dt.date(year, month, 1)
    lead = (first.weekday() - (0 if start == "mon" else 6)) % 7
    cells = ["<div class='d x'></div>"] * lead
    for x in [d for d in days if int(d["date"][5:7]) == month]:
        d = dt.date.fromisoformat(x["date"])
        lab, key = lunar_label(x, mode)
        cls = "d" + (" sun" if d.weekday() == 6 else "") + (" hol" if x["off"] else "")
        txt = ""
        if labels and x["holiday"]:
            txt += f"<div class='t' style='font-size:{u * 0.26:.2f}mm'>{esc(x['holiday'])}</div>"
        if labels and x["event"]:
            txt += f"<div class='t ev' style='font-size:{u * 0.26:.2f}mm'>{esc(x['event'])}</div>"
        cells.append(f"<div class='{cls}' data-d='{d.day}/{d.month}' style='padding:{u * 0.22:.2f}mm {u * 0.12:.2f}mm 0 {u * 0.12:.2f}mm'>"
                     f"<div style='display:flex;gap:{u * 0.18:.2f}mm;align-items:baseline'><span class='n' style='font-size:{u:.2f}mm'>{d.day}</span>"
                     f"<span class='l{' k' if key else ''}' style='font-size:{u * 0.36:.2f}mm'>{lab}</span></div>{txt}</div>")
    return "".join(cells)


def wd_head(start, size):
    order = list(range(7)) if start == "mon" else [6, 0, 1, 2, 3, 4, 5]
    return f"<div class='wd' style='font-size:{size:.2f}mm'>" + "".join(f"<span{' class=sun' if i == 6 else ''}>{WD[i]}</span>" for i in order) + "</div>"


def build_html(s, base):
    c, typ, (W, H), y = s["colors"], s["type"], s["size"], s["year"]
    bl = s.get("bleed", 3)
    start, mode = s.get("week_start", "mon"), s.get("lunar", "all")
    days = year_data(y, s.get("events"))
    fonts = s.get("fonts", {})
    onpanel = "#FFFFFF" if contrast("#FFFFFF", c["panel"]) >= contrast("#111111", c["panel"]) else "#111111"
    lr, lg, lb = hex_rgb(c["ink"])
    css = CSS % {"FW": f"{W + 2 * bl:.2f}", "FH": f"{H + 2 * bl:.2f}", "W": W, "H": H, "bl": bl, "bg": c["bg"], "ink": c["ink"], "accent": c["accent"],
                 "muted": c["muted"], "panel": c["panel"], "onpanel": onpanel, "line": f"rgba({lr},{lg},{lb},.22)",
                 "body": f"'{fonts.get('body', 'Be Vietnam Pro')}', 'Segoe UI', Arial, sans-serif",
                 "tf": f"'{fonts.get('title', 'Playfair Display')}', Georgia, serif"}
    title, tag = esc(str(s.get("title", ""))), esc(str(s.get("tagline", "")))
    imgs = s.get("images", [])

    def img_css(i):
        if i < len(imgs):
            p = pathlib.Path(imgs[i]) if pathlib.Path(imgs[i]).is_absolute() else base / imgs[i]
            return f"background-image:url('{p.resolve().as_uri()}');"
        return ""
    guide = f"<div class='g' style='left:{bl}mm;top:{bl}mm;width:{W}mm;height:{H}mm'></div>"
    pages = []
    if typ == "poster":
        m = W * 0.06
        cw = (W - 2 * m - 2 * m * 0.6) / 3
        fs = cw / 7 * 0.36
        blocks = ""
        for mo in range(1, 13):
            first = dt.date(y, mo, 1)
            lead = (first.weekday() - (0 if start == "mon" else 6)) % 7
            order = list(range(7)) if start == "mon" else [6, 0, 1, 2, 3, 4, 5]
            cells = "".join(f"<span class='h{' sun' if i == 6 else ''}'>{WD[i]}</span>" for i in order) + "<span></span>" * lead
            for x in [d for d in days if int(d["date"][5:7]) == mo]:
                d = dt.date.fromisoformat(x["date"])
                cls = " ".join(k for k, on in (("sun", d.weekday() == 6), ("hol", x["off"]), ("k", mode != "none" and x["lunar"][0] in (1, 15))) if on)
                cells += f"<span class='{cls}'>{d.day}</span>"
            blocks += (f"<div><div style='display:flex;align-items:baseline;gap:{fs * 0.6:.2f}mm;margin-bottom:{fs * 0.5:.2f}mm;border-bottom:.25mm solid {c['ink']};padding-bottom:{fs * 0.4:.2f}mm'>"
                       f"<span class='serif' style='font-size:{fs * 2.4:.2f}mm;line-height:1'>{mo:02d}</span><span style='font-size:{fs * 0.9:.2f}mm;letter-spacing:.12em;text-transform:uppercase'>Tháng {MONTH_VI[mo - 1]}</span></div>"
                       f"<div class='mini' style='font-size:{fs:.2f}mm'>{cells}</div></div>")
        hol = " · ".join(f"{int(x['date'][8:10])}/{int(x['date'][5:7])} {x['holiday'].split(' · ')[0]}" for x in days if x["off"] and x["holiday"])
        key = "Gạch chân: mùng 1 và rằm âm lịch. " if mode != "none" else ""
        pages.append(f"<div class='page'><div class='in' style='padding:{m:.2f}mm;display:flex;flex-direction:column'>"
                     f"<div style='display:flex;justify-content:space-between;align-items:flex-end;margin-bottom:{m * 0.7:.2f}mm'>"
                     f"<div><div class='serif' style='font-size:{W * 0.15:.2f}mm;line-height:.9'>{y}</div><div style='font-size:{fs * 1.2:.2f}mm;letter-spacing:.16em;text-transform:uppercase;margin-top:{fs:.2f}mm;color:{c['accent']}'>Năm {can_chi(y)}</div></div>"
                     f"<div style='text-align:right'><div class='serif' style='font-size:{fs * 2.2:.2f}mm'>{title}</div><div style='font-size:{fs * 0.95:.2f}mm;color:{c['muted']}'>{tag}</div></div></div>"
                     f"<div style='flex:1;display:grid;grid-template-columns:repeat(3,1fr);gap:{m * 0.55:.2f}mm {m * 0.6:.2f}mm;align-content:space-between'>{blocks}</div>"
                     f"<div style='font-size:{fs * 0.78:.2f}mm;color:{c['muted']};margin-top:{m * 0.5:.2f}mm;line-height:1.5'>{key}Màu nhấn: Chủ nhật và ngày lễ - {esc(hol)}.</div></div>{guide}</div>")
    else:
        wall = typ == "wall"
        if s.get("cover", True):
            pages.append(f"<div class='page cover'><div class='in' style='display:flex;flex-direction:column;justify-content:center;padding:{W * 0.1:.2f}mm'>"
                         f"<div style='font-size:{W * 0.022:.2f}mm;letter-spacing:.2em;text-transform:uppercase;opacity:.85'>Lịch {'treo tường' if wall else 'để bàn'} · Năm {can_chi(y)}</div>"
                         f"<div class='serif' style='font-size:{W * 0.26:.2f}mm;line-height:1'>{y}</div>"
                         f"<div class='serif' style='font-size:{W * 0.05:.2f}mm;margin-top:{W * 0.03:.2f}mm'>{title}</div><div style='font-size:{W * 0.024:.2f}mm;margin-top:{W * 0.012:.2f}mm;opacity:.85'>{tag}</div></div>{guide}</div>")
        for mo in range(1, 13):
            lmo = [x for x in days if int(x["date"][5:7]) == mo]
            l0, l1 = lmo[0]["lunar"], lmo[-1]["lunar"]
            lrange = f"Âm lịch: {l0[0]}/{l0[1]}{'n' if l0[3] else ''} - {l1[0]}/{l1[1]}{'n' if l1[3] else ''} năm {can_chi(l1[2])}" if mode != "none" else ""
            if wall:
                m = W * 0.055
                top = 16 if s.get("binding", "wire-top") != "none" else 0     # chừa lò xo/ lỗ treo
                hero_h = H * 0.5
                u = (W - 2 * m) / 7 * 0.24
                body = (f"<div class='hero' style='left:{-bl}mm;top:{-bl}mm;width:{W + 2 * bl}mm;height:{hero_h + bl:.2f}mm;{img_css(mo - 1)}'></div>"
                        f"<div style='position:absolute;left:{m:.2f}mm;right:{m:.2f}mm;top:{hero_h + m * 0.6:.2f}mm;bottom:{m * 1.1:.2f}mm;display:flex;flex-direction:column'>"
                        f"<div style='display:flex;align-items:flex-end;justify-content:space-between;margin-bottom:{m * 0.4:.2f}mm'>"
                        f"<div style='display:flex;align-items:baseline;gap:{u * 0.5:.2f}mm'><span class='serif' style='font-size:{u * 3:.2f}mm;line-height:.9'>{mo:02d}</span>"
                        f"<span style='font-size:{u * 0.62:.2f}mm;letter-spacing:.16em;text-transform:uppercase'>Tháng {MONTH_VI[mo - 1]} · {y}</span></div>"
                        f"<span style='font-size:{u * 0.42:.2f}mm;color:{c['muted']}'>{lrange}</span></div>"
                        f"{wd_head(start, u * 0.42)}<div class='grid' style='flex:1;margin-top:{u * 0.25:.2f}mm'>{month_cells(days, y, mo, start, mode, u)}</div></div>"
                        f"<div class='foot' style='left:{m:.2f}mm;right:{m:.2f}mm;bottom:{m * 0.4:.2f}mm;font-size:{u * 0.34:.2f}mm;display:flex;justify-content:space-between'><span>{title}</span><span>{tag}</span></div>")
                if top:
                    body += f"<div class='hole' style='left:{W / 2 - 3}mm;top:5mm;width:6mm;height:6mm'></div>"
            else:
                m = H * 0.07
                pw = W * 0.36
                u = (W - pw - 2 * m) / 7 * 0.3
                notes = [x for x in lmo if x["holiday"] or x["event"]]
                note = " · ".join(f"{int(x['date'][8:10])}/{mo} {(x['holiday'] or x['event']).split(' · ')[0]}" for x in notes[:6])
                body = (f"<div class='hero' style='left:{-bl}mm;top:{-bl}mm;width:{pw + bl:.2f}mm;height:{H + 2 * bl}mm;{img_css(mo - 1)}'></div>"
                        f"<div style='position:absolute;left:{m:.2f}mm;top:{m:.2f}mm;color:{onpanel}'><div class='serif' style='font-size:{H * 0.3:.2f}mm;line-height:.9'>{mo:02d}</div>"
                        f"<div style='font-size:{H * 0.03:.2f}mm;letter-spacing:.16em;text-transform:uppercase;margin-top:{H * 0.02:.2f}mm'>Tháng {MONTH_VI[mo - 1]}<br>{y}</div></div>"
                        f"<div style='position:absolute;left:{m:.2f}mm;bottom:{m:.2f}mm;color:{onpanel};font-size:{H * 0.024:.2f}mm;letter-spacing:.1em;text-transform:uppercase'>{title}</div>"
                        f"<div style='position:absolute;left:{pw + m:.2f}mm;right:{m:.2f}mm;top:{m:.2f}mm;bottom:{m:.2f}mm;display:flex;flex-direction:column'>"
                        f"{wd_head(start, u * 0.44)}<div class='grid' style='flex:1;margin-top:{u * 0.3:.2f}mm'>{month_cells(days, y, mo, start, mode, u, labels=False)}</div>"
                        f"<div style='font-size:{u * 0.42:.2f}mm;color:{c['muted']};margin-top:{u * 0.3:.2f}mm;line-height:1.4;min-height:{u * 1.2:.2f}mm'><span style='color:{c['accent']}'>{esc(note)}</span>{' · ' if note and lrange else ''}{lrange}</div></div>")
            pages.append(f"<div class='page'><div class='in'>{body}</div>{guide}</div>")
    fonts_css = (ROOT / "assets" / "fonts" / "fonts.css").resolve().as_uri()
    return (f"<!doctype html><html lang='vi'><head><meta charset='utf-8'><title>Lịch {y}</title><link rel='stylesheet' href='{fonts_css}'>"
            f"<style>@page{{size:{W + 2 * bl:.2f}mm {H + 2 * bl:.2f}mm;margin:0}}{css}</style></head><body>{''.join(pages)}</body></html>"), len(pages)


def cmd_build(a):
    r = Rep()
    s = load(a.spec, r)
    if not s:
        return r.done()
    base = pathlib.Path(a.spec).resolve().parent
    lint(s, r, base)
    if r.e:
        print("Không dựng vì còn LỖI:")
        return r.done()
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        r.e.append("build cần playwright: py -m pip install playwright")
        return r.done()
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    page_html, n = build_html(s, base)
    hp = out / "calendar.html"
    hp.write_text(page_html, encoding="utf-8")
    (W, H), bl = s["size"], s.get("bleed", 3)
    fw, fh = (W + 2 * bl) * MM, (H + 2 * bl) * MM
    scale = min(1.5, 1000 / fw)
    with sync_playwright() as p:
        br = _launch_browser(p, args=["--allow-file-access-from-files"])
        pg = br.new_page(viewport={"width": int(fw) + 1, "height": int(fh) + 1}, device_scale_factor=scale)
        pg.goto(hp.resolve().as_uri())
        pg.wait_for_load_state("networkidle")
        pg.evaluate("() => document.fonts.ready.then(() => true)")
        over = pg.evaluate(OVER_JS)
        pg.pdf(path=str(out / "calendar.pdf"), width=f"{W + 2 * bl:.2f}mm", height=f"{H + 2 * bl:.2f}mm", print_background=True)
        pg.evaluate("() => document.body.classList.add('guides')")
        shots = []
        if s["type"] == "poster":
            want = [(0, "poster")]
        else:
            off = 1 if s.get("cover", True) else 0
            tet = next(int(x["date"][5:7]) for x in year_data(s["year"]) if x["lunar"][:2] == [1, 1] and not x["lunar"][3])
            want = ([(0, "cover")] if off else []) + [(off + tet - 1, f"month-{tet:02d}")]
        for idx, name in want:
            pg.locator(".page").nth(idx).screenshot(path=str(out / f"preview-{name}.png"))
            shots.append(f"preview-{name}.png")
        br.close()
    for d in over[:8]:
        r.w.append(f"Chữ tràn ô ngày {d} - rút nhãn sự kiện/ ngày lễ hoặc tăng khổ" if "/" in d else f"Nội dung tràn {d}")
    print(f"Lịch {s['type']} {s['year']} ({can_chi(s['year'])}): {n} trang {vn(W + 2 * bl)} x {vn(H + 2 * bl)} mm (gồm tràn lề {vn(bl)} mm)")
    print(f"-> {out}: calendar.pdf, {', '.join(shots)}, calendar.html")
    r.i.append("PDF là RGB từ trình duyệt, chưa có dấu cắt - hỏi nhà in quy cách (CMYK, dấu cắt, vị trí lò xo/ lỗ treo); xem skill print-production")
    return r.done("")


# ---------- trang ruột sổ ----------
def cmd_paper(a):
    r = Rep()
    size = SIZES.get(a.size.upper())
    if not size:
        m = re.fullmatch(r"(\d+(?:\.\d+)?)x(\d+(?:\.\d+)?)", a.size)
        size = (float(m.group(1)), float(m.group(2))) if m else None
    if not size:
        r.e.append("--size là tên khổ (A6, A5, B5, A4) hoặc RỘNGxCAO mm")
        return r.done()
    W, H = size
    mg, st = a.margin, a.step
    if st < 3:
        r.w.append(f"Bước {vn(st)} mm quá hẹp để viết tay (thường 5-8 mm)")
    col = a.color
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}">', f'<rect width="{W}" height="{H}" fill="#fff"/>']
    x0, x1, y0, y1 = mg + a.gutter, W - mg, mg, H - mg
    nx, ny = int((x1 - x0) / st), int((y1 - y0) / st)
    x1, y1 = x0 + nx * st, y0 + ny * st
    if a.type == "lined":
        for i in range(ny + 1):
            o.append(f'<line x1="{x0}" y1="{y0 + i * st:.2f}" x2="{x1:.2f}" y2="{y0 + i * st:.2f}" stroke="{col}" stroke-width="0.15"/>')
        desc = f"{ny} dòng cách {vn(st)} mm"
    elif a.type == "grid":
        for i in range(ny + 1):
            o.append(f'<line x1="{x0}" y1="{y0 + i * st:.2f}" x2="{x1:.2f}" y2="{y0 + i * st:.2f}" stroke="{col}" stroke-width="0.12"/>')
        for i in range(nx + 1):
            o.append(f'<line x1="{x0 + i * st:.2f}" y1="{y0}" x2="{x0 + i * st:.2f}" y2="{y1:.2f}" stroke="{col}" stroke-width="0.12"/>')
        desc = f"lưới {nx} x {ny} ô {vn(st)} mm"
    elif a.type == "dot":
        for j in range(ny + 1):
            for i in range(nx + 1):
                o.append(f'<circle cx="{x0 + i * st:.2f}" cy="{y0 + j * st:.2f}" r="0.25" fill="{col}"/>')
        desc = f"{(nx + 1) * (ny + 1)} chấm cách {vn(st)} mm"
    elif a.type == "weekly":
        hh = (H - 2 * mg - 8) / 4
        cw = (x1 - x0 - 4) / 2
        o.append(f'<text x="{x0}" y="{mg + 4}" font-family="Arial" font-size="3" fill="#555">Tuần ____ · từ ____/____ đến ____/____</text>')
        labels = WD_FULL + ["Ghi chú"]
        for k, lab in enumerate(labels):
            cx, cy = x0 + (k % 2) * (cw + 4), mg + 8 + (k // 2) * hh
            o.append(f'<line x1="{cx:.2f}" y1="{cy:.2f}" x2="{cx + cw:.2f}" y2="{cy:.2f}" stroke="#333" stroke-width="0.3"/>'
                     f'<text x="{cx:.2f}" y="{cy + 4.2:.2f}" font-family="Arial" font-size="2.8" fill="{"#B4321E" if k == 6 else "#333"}">{lab}</text>')
            n = int((hh - 9) / st)
            for i in range(1, n + 1):
                o.append(f'<line x1="{cx:.2f}" y1="{cy + 6 + i * st:.2f}" x2="{cx + cw:.2f}" y2="{cy + 6 + i * st:.2f}" stroke="{col}" stroke-width="0.12"/>')
        desc = "7 ngày + ghi chú, 2 cột"
    else:
        r.e.append("--type: lined, grid, dot, weekly")
        return r.done()
    o.append("</svg>")
    out = pathlib.Path(a.out or f"{a.type}-{a.size}.svg")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(o), encoding="utf-8")
    print(f"Trang {a.type} {vn(W)} x {vn(H)} mm, lề {vn(mg)} mm" + (f" (+{vn(a.gutter)} mm phía gáy)" if a.gutter else "") + f": {desc} -> {out}")
    r.i.append("Trang phải/ trái của sổ đóng gáy cần lề gáy đối xứng (--gutter cho trang phải; lật ngang cho trang trái); nét kẻ in xám 20-40% hoặc màu pha nhạt")
    return r.done("")


def main():
    ap = argparse.ArgumentParser(description="Lịch Việt và văn phòng phẩm")
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("lunar")
    p.add_argument("date")
    p.set_defaults(fn=cmd_lunar)
    p = sp.add_parser("data")
    p.add_argument("--year", type=int, required=True)
    p.add_argument("--out")
    p.set_defaults(fn=cmd_data)
    p = sp.add_parser("check")
    p.add_argument("spec")
    p.set_defaults(fn=cmd_check)
    p = sp.add_parser("build")
    p.add_argument("spec")
    p.add_argument("--out", default="out")
    p.set_defaults(fn=cmd_build)
    p = sp.add_parser("paper")
    p.add_argument("--type", default="dot")
    p.add_argument("--size", default="A5")
    p.add_argument("--step", type=float, default=5)
    p.add_argument("--margin", type=float, default=10)
    p.add_argument("--gutter", type=float, default=0)
    p.add_argument("--color", default="#9AA0A6")
    p.add_argument("--out")
    p.set_defaults(fn=cmd_paper)
    a = ap.parse_args()
    sys.exit(a.fn(a))


if __name__ == "__main__":
    main()
