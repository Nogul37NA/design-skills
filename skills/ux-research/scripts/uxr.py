"""uxr.py - công cụ nghiên cứu người dùng: chấm điểm, cỡ mẫu, soát câu hỏi, dựng bảng tổng hợp.
Chỉ thư viện chuẩn; --png cần Microsoft Edge + `py -m pip install playwright`.

  py uxr.py questions guide.txt            # soát câu hỏi phỏng vấn/ khảo sát: dẫn dắt, hai ý, đóng, giả định tương lai, thuật ngữ
  py uxr.py sus sus.csv                    # điểm SUS từng người, trung bình, khoảng tin cậy 95%, xếp hạng
  py uxr.py tasks tasks.csv                # tỉ lệ hoàn thành từng nhiệm vụ (khoảng tin cậy Wald hiệu chỉnh), thời gian, lỗi
  py uxr.py sample --population 5000 --moe 5        # cỡ mẫu khảo sát
  py uxr.py sample --problem-p 0.31 --users 5       # xác suất phát hiện vấn đề với n người thử
  py uxr.py affinity notes.csv --out out [--png]    # bảng nhóm ghi chú theo chủ đề + đếm số người nhắc
  py uxr.py journey journey.json --out out [--png]  # bản đồ hành trình (giai đoạn, cảm xúc, điểm đau, cơ hội)
  py uxr.py persona persona.json --out out [--png]  # thẻ chân dung người dùng

Mã thoát: 1 nếu có LỖI. Con số từ mẫu nhỏ là ước lượng - luôn đọc kèm khoảng tin cậy.
"""
import argparse
import csv
import html
import json
import math
import pathlib
import re
import shutil
import statistics
import sys
import unicodedata

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

HERE = pathlib.Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets"
esc = html.escape
T95 = [12.706, 4.303, 3.182, 2.776, 2.571, 2.447, 2.365, 2.306, 2.262, 2.228, 2.201, 2.179, 2.160, 2.145, 2.131,
       2.120, 2.110, 2.101, 2.093, 2.086, 2.080, 2.074, 2.069, 2.064, 2.060, 2.056, 2.052, 2.048, 2.045, 2.042]
Z = {90: 1.645, 95: 1.96, 99: 2.576}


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


def t95(df):
    if df < 1:
        return float("nan")
    return T95[df - 1] if df <= 30 else (2.0 if df <= 60 else 1.98 if df <= 120 else 1.96)


def mean_ci(xs):
    m = statistics.mean(xs)
    if len(xs) < 2:
        return m, None, None
    h = t95(len(xs) - 1) * statistics.stdev(xs) / math.sqrt(len(xs))
    return m, m - h, m + h


def wald(x, n, z=1.96):
    """Khoảng tin cậy Wald hiệu chỉnh (Agresti-Coull) cho tỉ lệ - dùng được với mẫu nhỏ."""
    pa = (x + z * z / 2) / (n + z * z)
    h = z * math.sqrt(pa * (1 - pa) / (n + z * z))
    return max(0.0, pa - h), min(1.0, pa + h)


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        sample = f.read(2048)
        f.seek(0)
        delim = ";" if sample.count(";") > sample.count(",") else ","
        rows = list(csv.DictReader(f, delimiter=delim))
    return [{(k or "").strip().lower(): (v or "").strip() for k, v in r.items()} for r in rows]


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


# ---------- questions ----------
Q_RULES = [
    ("w", "dẫn dắt", r"(đúng không|phải không|có phải|chứ\s*\?|nhỉ\s*\?|don't you|isn't it|wouldn't you)",
     "câu hỏi gợi sẵn câu trả lời - hỏi trung tính ('Bạn thấy … thế nào?')"),
    ("w", "dẫn dắt", r"(dễ dàng|tuyệt vời|tiện lợi|thuận tiện|hữu ích|tốt hơn|khó chịu|phiền|rắc rối|how easy|how useful|how much do you (like|love))",
     "từ mang đánh giá nằm trong câu hỏi - đổi thành mô tả trung tính, hoặc dùng thang hai chiều (rất khó - rất dễ)"),
    ("w", "giả định tương lai", r"(bạn (có )?sẽ|anh/chị (có )?sẽ|nếu (có|chúng tôi)|sẵn sàng trả|sẵn lòng trả|bạn có (muốn|thích|cần) (có )?(một |thêm )?(tính năng|chức năng)|would you|will you)",
     "người ta đoán sai hành vi tương lai của mình - hỏi về lần gần nhất đã làm ('Lần gần nhất bạn … là khi nào? Kể lại giúp tôi')"),
    ("w", "hai ý", r"(?<!\d)\s(và|cũng như|hay là|đồng thời|and)\s.*\?", "có thể hỏi hai việc trong một câu - tách thành hai câu"),
    ("i", "câu đóng", r"^(bạn|anh|chị|anh/chị|ông|bà|em|quý khách)?\s*(đã |có |từng |hay )+.*(không|chưa)\s*\?$",
     "câu có/ không - dùng để sàng lọc thì được; để khám phá, mở ra ('Kể cho tôi về…', 'Bạn làm thế nào…')"),
    ("i", "câu đóng", r"^(do|did|are|is|have|has|can|could) you\b", "yes/no question - open it up for discovery"),
    ("i", "tại sao", r"(tại sao|vì sao|why)\b", "'tại sao' dễ khiến người trả lời phòng thủ/ hợp lý hoá - thử 'Điều gì khiến bạn…?'"),
    ("w", "tuyệt đối", r"(luôn luôn|lúc nào cũng|không bao giờ|mọi người đều|ai cũng|always|never)\b", "từ tuyệt đối ép câu trả lời - hỏi tần suất cụ thể"),
    ("w", "thuật ngữ", r"\b(ux|ui|onboarding|flow|feature|dashboard|cta|wireframe|persona|touchpoint|funnel|conversion|user journey|pain point|landing page)\b",
     "thuật ngữ nghề - người tham gia có thể không hiểu; dùng lời của họ"),
    ("w", "hỏi giải pháp", r"(bạn muốn (chúng tôi|app|ứng dụng|trang web)|nên thêm|cần thêm (tính năng|chức năng)|bạn nghĩ (chúng tôi|app) nên)",
     "hỏi người dùng thiết kế hộ - hỏi về vấn đề và cách họ đang xoay xở"),
]


def cmd_questions(a):
    r = Rep()
    text = pathlib.Path(a.file).read_text(encoding="utf-8-sig")
    if text != unicodedata.normalize("NFC", text):
        r.w.append("Tệp chưa ở dạng NFC")
    qs = []
    for n, line in enumerate(text.splitlines(), 1):
        s = re.sub(r"^\s*([-*•]|\d+[.)]|[a-z][.)])\s*", "", line.strip())
        if s.endswith("?"):
            qs.append((n, s))
    if not qs:
        r.e.append("Không tìm thấy câu hỏi nào (dòng kết thúc bằng '?')")
        return r.done()
    kinds = {}
    for n, q in qs:
        low = q.lower()
        hit = set()
        for lv, kind, pat, tip in Q_RULES:
            if kind in hit:
                continue
            m = re.search(pat, low)
            if m:
                hit.add(kind)
                kinds[kind] = kinds.get(kind, 0) + 1
                (r.w if lv == "w" else r.i).append(f"dòng {n} [{kind}]: \"{q[:70]}\" - {tip}")
        if len(q.split()) > 32:
            r.w.append(f"dòng {n} [dài]: câu {len(q.split())} tiếng - người nghe không nhớ hết; chia nhỏ")
        if q.count("?") > 1:
            r.w.append(f"dòng {n} [dồn câu]: {q.count('?')} câu hỏi trên một dòng - hỏi từng câu, chờ trả lời")
    closed = kinds.get("câu đóng", 0)
    print(f"{len(qs)} câu hỏi; " + (", ".join(f"{k}: {v}" for k, v in sorted(kinds.items())) or "không vướng mẫu nào"))
    if len(qs) >= 5 and closed / len(qs) > 0.4:
        r.w.append(f"{closed}/{len(qs)} câu là có/ không - phỏng vấn khám phá cần phần lớn câu mở")
    if a.minutes:
        per = a.minutes / len(qs)
        if per < 2:
            r.w.append(f"{len(qs)} câu cho {vn(a.minutes)} phút (~{vn(per)} phút/ câu) - quá nhiều; phỏng vấn sâu cần 3-5 phút mỗi câu chính")
    if not re.search(r"(ghi âm|ghi hình|đồng ý|record|consent)", text.lower()):
        r.w.append("Kịch bản chưa có phần xin đồng ý (mục đích, ghi âm/ ghi hình, quyền dừng, bảo mật)")
    if not re.search(r"(kể|mô tả|lần gần nhất|lần cuối|tell me|last time|walk me)", text.lower()):
        r.i.append("Chưa có câu hỏi về trải nghiệm cụ thể gần đây ('Kể về lần gần nhất bạn…')")
    return r.done("Không vướng mẫu câu hỏi yếu. Vẫn thử kịch bản với một người trước khi phỏng vấn thật.")


# ---------- sus ----------
def sus_grade(s):
    if s >= 80.3:
        return "A - rất tốt"
    if s >= 68:
        return "B/C - từ mức trung bình trở lên"
    if s >= 51:
        return "D - dưới trung bình"
    return "F - kém"


def cmd_sus(a):
    r = Rep()
    rows = read_csv(a.file)
    scores = []
    for n, row in enumerate(rows, 2):
        pid = row.get("participant") or row.get("id") or f"dòng {n}"
        try:
            q = [float(row[f"q{i}"].replace(",", ".")) for i in range(1, 11)]
        except (KeyError, ValueError):
            r.e.append(f"{pid}: thiếu hoặc sai một trong các cột q1..q10 - bỏ qua người này")
            continue
        if any(v < 1 or v > 5 for v in q):
            r.e.append(f"{pid}: có câu trả lời ngoài thang 1-5 - bỏ qua người này")
            continue
        if len(set(q)) == 1:
            r.w.append(f"{pid}: trả lời cùng một mức cho cả 10 câu - có thể không đọc câu hỏi (câu chẵn đảo chiều)")
        s = (sum(q[i] - 1 for i in range(0, 10, 2)) + sum(5 - q[i] for i in range(1, 10, 2))) * 2.5
        scores.append((pid, s))
    if not scores:
        r.e.append("Không có bản trả lời hợp lệ (cần cột participant, q1..q10 thang 1-5)")
        return r.done()
    for pid, s in scores:
        print(f"  {pid:<14}{vn(s):>6}")
    xs = [s for _, s in scores]
    m, lo, hi = mean_ci(xs)
    line = f"SUS trung bình {vn(m)} (n = {len(xs)}"
    if lo is not None:
        line += f", khoảng tin cậy 95%: {vn(max(0, lo))} - {vn(min(100, hi))}, độ lệch chuẩn {vn(statistics.stdev(xs))}"
    print(line + f") -> {sus_grade(m)}")
    print("Mốc tham khảo: 68 là trung bình của nhiều nghiên cứu; SUS không phải phần trăm.")
    if len(xs) < 5:
        r.w.append(f"n = {len(xs)}: khoảng tin cậy rất rộng - chỉ dùng để tham khảo, không so sánh hai phiên bản")
    elif lo is not None and lo < 68 < hi:
        r.i.append("Khoảng tin cậy chứa mốc 68 - chưa kết luận được là trên hay dưới trung bình")
    return r.done("")


# ---------- tasks ----------
def cmd_tasks(a):
    r = Rep()
    rows = read_csv(a.file)
    tasks = {}
    for n, row in enumerate(rows, 2):
        t = row.get("task")
        if not t:
            r.e.append(f"dòng {n}: thiếu cột task")
            continue
        try:
            s = float((row.get("success") or "").replace(",", "."))
        except ValueError:
            r.e.append(f"dòng {n}: success phải là 1 (hoàn thành), 0 (không), hoặc 0.5 (cần trợ giúp)")
            continue
        d = tasks.setdefault(t, {"s": [], "t": [], "e": [], "p": set()})
        d["s"].append(s)
        d["p"].add(row.get("participant", ""))
        if row.get("time_s") and s >= 1:
            try:
                d["t"].append(float(row["time_s"].replace(",", ".")))
            except ValueError:
                r.w.append(f"dòng {n}: time_s không phải số")
        if row.get("errors"):
            try:
                d["e"].append(float(row["errors"]))
            except ValueError:
                pass
    if not tasks:
        r.e.append("Không có dữ liệu (cần cột participant, task, success; tuỳ chọn time_s, errors)")
        return r.done()
    print(f"{'Nhiệm vụ':<34}{'n':>3}{'Hoàn thành':>12}{'KTC 95%':>14}{'T.gian (s)':>12}{'Lỗi TB':>8}")
    for t, d in tasks.items():
        n = len(d["s"])
        full = sum(1 for s in d["s"] if s >= 1)
        part = sum(1 for s in d["s"] if 0 < s < 1)
        lo, hi = wald(full, n)
        tm = "-"
        if d["t"]:
            gm = math.exp(statistics.mean(math.log(x) for x in d["t"] if x > 0))
            tm = vn(gm, 0)
        er = vn(statistics.mean(d["e"])) if d["e"] else "-"
        print(f"{t[:32]:<34}{n:>3}{full:>6}/{n:<2}{vn(full / n * 100, 0):>3}%{vn(lo * 100, 0) + '-' + vn(hi * 100, 0) + '%':>14}{tm:>12}{er:>8}"
              + (f"   (+{part} cần trợ giúp)" if part else ""))
        if n < 5:
            r.w.append(f"'{t}': chỉ {n} người - tỉ lệ chỉ mang tính gợi ý")
        if hi < 0.78:
            r.i.append(f"'{t}': cận trên {vn(hi * 100, 0)}% vẫn dưới mốc tham khảo 78% - nhiệm vụ có vấn đề rõ")
    print("Thời gian: trung bình nhân của các lượt hoàn thành (ít bị kéo lệch bởi lượt rất dài). KTC: Wald hiệu chỉnh.")
    return r.done("")


# ---------- sample ----------
def cmd_sample(a):
    r = Rep()
    if a.problem_p is not None:
        p = a.problem_p
        if not 0 < p < 1:
            r.e.append("--problem-p là xác suất một người gặp vấn đề, trong khoảng 0-1 (ví dụ 0.31)")
            return r.done()
        for n in sorted({3, 5, 8, 10, 12, 15, a.users or 5}):
            mark = "  <-" if n == (a.users or 5) else ""
            print(f"  {n:>2} người: {vn((1 - (1 - p) ** n) * 100, 0):>3}% khả năng thấy vấn đề ít nhất một lần{mark}")
        need = math.ceil(math.log(1 - 0.85) / math.log(1 - p))
        print(f"Cần ~{need} người để có 85% khả năng thấy một vấn đề mà {vn(p * 100, 0)}% người dùng gặp.")
        print("Vấn đề hiếm (p nhỏ) cần nhiều người hơn hẳn; thử nhiều vòng nhỏ và sửa giữa các vòng hiệu quả hơn một vòng lớn.")
        return r.done("")
    z = Z.get(a.conf)
    if not z:
        r.e.append("--conf chỉ nhận 90, 95 hoặc 99")
        return r.done()
    e = a.moe / 100
    if not 0 < e < 0.5:
        r.e.append("--moe là biên sai số tính bằng %, ví dụ 5")
        return r.done()
    n0 = z * z * 0.25 / (e * e)
    n = n0 / (1 + (n0 - 1) / a.population) if a.population else n0
    n = math.ceil(n)
    print(f"Cỡ mẫu cần: {n} bản trả lời hợp lệ (tin cậy {a.conf}%, biên sai số ±{vn(a.moe)}%"
          + (f", tổng thể {vn(a.population, 0)}" if a.population else ", tổng thể lớn") + ", giả định tỉ lệ 50%).")
    if a.response_rate:
        print(f"Với tỉ lệ phản hồi {vn(a.response_rate)}%: cần gửi tới ~{vn(math.ceil(n / (a.response_rate / 100)), 0)} người.")
    print("Áp dụng cho mẫu ngẫu nhiên. Mẫu tự chọn (đăng link lên mạng) lệch theo người chịu trả lời - cỡ mẫu lớn không sửa được độ lệch.")
    if a.population and n > a.population * 0.5:
        r.i.append("Cỡ mẫu hơn nửa tổng thể - cân nhắc hỏi toàn bộ")
    return r.done("")


# ---------- render chung ----------
PAGE_CSS = """
* { box-sizing: border-box; }
body { margin: 0; padding: 36px 40px 28px; font-family: 'Be Vietnam Pro', Arial, sans-serif; color: #1F2328; background: #fff;
  font-size: 14px; line-height: 1.45; }
h1 { font-size: 26px; font-weight: 500; margin: 0 0 4px; }
.sub { color: #5B6470; margin: 0 0 22px; }
p { margin: 0; }
.foot { margin-top: 20px; font-size: 11.5px; color: #5B6470; border-top: 1px solid #DDE1E6; padding-top: 10px; }
.assume { display: inline-block; font-size: 10.5px; border: 1px dashed #9A6700; color: #7A5200; border-radius: 4px; padding: 0 5px; margin-left: 6px; white-space: nowrap; }
.src { font-size: 10.5px; color: #5B6470; white-space: nowrap; }
"""


def write_page(out, name, title, css, body, width, png):
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    fd = out / "fonts"
    if not fd.exists() and (ASSETS / "fonts").exists():
        shutil.copytree(ASSETS / "fonts", fd)
    hp = out / (name + ".html")
    hp.write_text(f"<!doctype html><html lang='vi'><head><meta charset='utf-8'><title>{esc(title)}</title>"
                  f"<link rel='stylesheet' href='fonts/fonts.css'><style>{PAGE_CSS}{css}</style></head><body>{body}</body></html>",
                  encoding="utf-8")
    print(f"HTML -> {hp}")
    over = []
    if png:
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            print("CẢNH BÁO chưa cài playwright - bỏ qua PNG")
            return over
        with sync_playwright() as p:
            br = _launch_browser(p, args=["--allow-file-access-from-files"])
            pg = br.new_page(viewport={"width": width, "height": 900})
            pg.goto(hp.resolve().as_uri())
            pg.wait_for_load_state("networkidle")
            pg.evaluate("() => document.fonts.ready.then(() => true)")
            if pg.evaluate("() => document.documentElement.scrollWidth > window.innerWidth + 1"):
                over.append("Nội dung tràn bề ngang trang")
            pp = out / (name + ".png")
            pg.screenshot(path=str(pp), full_page=True)
            print(f"PNG -> {pp}")
            br.close()
    return over


def src_tag(x):
    if isinstance(x, dict) and x.get("source"):
        return f" <span class='src'>({esc(str(x['source']))})</span>"
    if isinstance(x, dict) and x.get("text"):
        return "<span class='assume'>giả định</span>"
    return ""


def txt(x):
    return esc(str(x.get("text", "") if isinstance(x, dict) else x))


# ---------- affinity ----------
TYPES = {"pain": ("Điểm đau", "#FFE1DC"), "need": ("Nhu cầu", "#DDEBFF"), "behavior": ("Hành vi", "#FFF3C4"),
         "quote": ("Trích lời", "#E6F4E1"), "idea": ("Ý tưởng", "#EEE3FA"), "": ("Ghi chú", "#F1F2F4")}


def cmd_affinity(a):
    r = Rep()
    rows = read_csv(a.file)
    notes = [x for x in rows if x.get("note")]
    if not notes:
        r.e.append("Không có ghi chú (cần cột participant, note, theme; tuỳ chọn type: pain/need/behavior/quote/idea)")
        return r.done()
    people = sorted({x.get("participant", "") for x in notes if x.get("participant")})
    if not people:
        r.e.append("Thiếu cột participant - không đếm được bao nhiêu người nhắc một chủ đề")
    themes = {}
    for x in notes:
        if x["note"] != unicodedata.normalize("NFC", x["note"]):
            r.w.append("Có ghi chú chưa ở dạng NFC")
        if x.get("type", "") not in TYPES:
            r.w.append(f"type '{x.get('type')}' không có (dùng: pain, need, behavior, quote, idea)")
            x["type"] = ""
        if len(x["note"].split()) > 45:
            r.i.append(f"Ghi chú dài {len(x['note'].split())} tiếng ({x.get('participant', '')}) - mỗi thẻ một quan sát")
        themes.setdefault(x.get("theme") or "(chưa nhóm)", []).append(x)
    order = sorted(themes, key=lambda t: (t == "(chưa nhóm)", -len({x.get("participant") for x in themes[t]}), -len(themes[t])))
    N = max(1, len(people))
    print(f"{len(notes)} ghi chú, {len(people)} người tham gia, {len(themes)} chủ đề")
    print(f"{'Chủ đề':<44}{'Số người':>10}{'Ghi chú':>9}")
    cols = ""
    for t in order:
        ps = sorted({x.get("participant", "") for x in themes[t] if x.get("participant")})
        print(f"{t[:42]:<44}{str(len(ps)) + '/' + str(N):>10}{len(themes[t]):>9}")
        if t == "(chưa nhóm)":
            r.w.append(f"{len(themes[t])} ghi chú chưa gán chủ đề")
        elif len(ps) == 1 and N >= 4:
            r.i.append(f"Chủ đề '{t}' chỉ dựa trên 1 người ({ps[0]}) - ghi là tín hiệu cần kiểm thêm, chưa phải phát hiện")
        cards = ""
        for x in sorted(themes[t], key=lambda x: x.get("type", "")):
            lab, col = TYPES[x.get("type", "")]
            q = "“" + esc(x["note"]) + "”" if x.get("type") == "quote" else esc(x["note"])
            cards += f"<div class='card' style='background:{col}'><p>{q}</p><p class='who'>{esc(x.get('participant', ''))} · {lab}</p></div>"
        cols += f"<section class='col'><h2>{esc(t)}</h2><p class='cnt'>{len(ps)}/{N} người · {len(themes[t])} ghi chú</p>{cards}</section>"
    if len(notes) / max(1, len(themes)) > 12:
        r.i.append("Trung bình > 12 ghi chú mỗi chủ đề - chủ đề có thể quá rộng, tách nhỏ")
    for t in order:
        if t != "(chưa nhóm)" and len(t.split()) <= 2:
            r.i.append(f"Tên chủ đề '{t}' là nhãn chung - đặt tên thành một nhận định ('Người mua sợ sai tên trên thiệp')")
    legend = "".join(f"<span class='lg' style='background:{c}'>{l}</span>" for k, (l, c) in TYPES.items() if k)
    css = """
.board { display: flex; gap: 16px; align-items: flex-start; }
.col { flex: 1 1 0; min-width: 0; background: #F6F7F9; border-radius: 10px; padding: 12px; }
.col h2 { font-size: 15px; font-weight: 500; margin: 0 0 2px; line-height: 1.3; }
.cnt { font-size: 11.5px; color: #5B6470; margin-bottom: 10px; }
.card { border-radius: 4px; padding: 9px 10px; margin-bottom: 8px; font-size: 12.5px; box-shadow: 0 1px 2px rgba(0,0,0,.12); }
.who { font-size: 10.5px; color: #4A5360; margin-top: 5px; }
.lg { display: inline-block; font-size: 11px; padding: 1px 8px; border-radius: 3px; margin-right: 6px; }
"""
    title = a.title or "Bảng nhóm ghi chú nghiên cứu"
    body = (f"<h1>{esc(title)}</h1><p class='sub'>{len(notes)} ghi chú từ {len(people)} người tham gia · {legend}</p>"
            f"<div class='board'>{cols}</div><p class='foot'>Số người nhắc tới một chủ đề cho biết độ phổ biến trong mẫu này, "
            f"không suy ra tỉ lệ trong toàn bộ người dùng.</p>")
    if a.out:
        for m in write_page(a.out, "affinity", title, css, body, max(1100, 300 * len(themes) + 80), a.png):
            r.e.append(m)
    return r.done("")


# ---------- journey ----------
def cmd_journey(a):
    r = Rep()
    spec = json.loads(pathlib.Path(a.spec).read_text(encoding="utf-8"))
    stages = spec.get("stages", [])
    if not stages:
        r.e.append("journey cần stages (mỗi giai đoạn: name, actions, touchpoints, thoughts, emotion -2..2, pains, opportunities)")
        return r.done()
    for k in ("title", "persona", "scenario"):
        if not spec.get(k):
            r.w.append(f"Thiếu {k} - bản đồ hành trình phải nói rõ của ai, trong tình huống nào")
    if not spec.get("evidence"):
        r.w.append("Thiếu evidence (dựa trên dữ liệu nào: số phỏng vấn, thời gian) - nếu là giả định, ghi rõ 'bản giả định'")
    if not 3 <= len(stages) <= 7:
        r.w.append(f"{len(stages)} giai đoạn - 4-6 giai đoạn là dễ đọc nhất")
    emos, assumed, total = [], 0, 0
    for i, s in enumerate(stages):
        nm = s.get("name") or f"giai đoạn {i + 1}"
        e = s.get("emotion")
        if not isinstance(e, (int, float)) or not -2 <= e <= 2:
            r.e.append(f"'{nm}': emotion phải là số từ -2 (rất tệ) đến 2 (rất tốt)")
            e = 0
        emos.append(e)
        if not s.get("actions"):
            r.w.append(f"'{nm}': thiếu actions (người dùng làm gì)")
        if e <= -1 and not s.get("pains"):
            r.w.append(f"'{nm}': cảm xúc thấp ({e}) nhưng không ghi điểm đau nào")
        if s.get("pains") and not s.get("opportunities"):
            r.i.append(f"'{nm}': có điểm đau nhưng chưa có cơ hội tương ứng")
        for p in s.get("pains", []):
            total += 1
            if not (isinstance(p, dict) and p.get("source")):
                assumed += 1
    if total and assumed:
        r.w.append(f"{assumed}/{total} điểm đau không có nguồn (source: 'P2, P5') - sẽ được đánh dấu 'giả định' trên bản đồ")
    if len(set(emos)) == 1:
        r.w.append("Đường cảm xúc phẳng - xem lại dữ liệu; hành trình thật luôn có lên xuống")
    n = len(stages)
    W, H, pad = 1000, 150, 100 / n
    pts = [((i + 0.5) * W / n, 20 + (2 - e) / 4 * (H - 40)) for i, e in enumerate(emos)]
    path = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    dots = ""
    for (x, y), e in zip(pts, emos):
        col = "#B3261E" if e < 0 else "#1A7F37" if e > 0 else "#6B7280"
        lab = ("+" if e > 0 else "") + vn(e)
        dots += (f"<circle cx='{x:.1f}' cy='{y:.1f}' r='7' fill='{col}'/>"
                 f"<text x='{x:.1f}' y='{y - 13:.1f}' text-anchor='middle' font-size='13' fill='{col}'>{lab}</text>")
    mid = 20 + (H - 40) / 2
    svg = (f"<svg viewBox='0 0 {W} {H}' preserveAspectRatio='none' class='emo' role='img' aria-label='Đường cảm xúc: "
           + ", ".join(f"{esc(s.get('name', ''))} {e}" for s, e in zip(stages, emos)) + "'>"
           f"<line x1='0' x2='{W}' y1='{mid}' y2='{mid}' stroke='#C9CED6' stroke-dasharray='4 4'/>"
           f"<path d='{path}' fill='none' stroke='#3B4252' stroke-width='2.5'/>{dots}</svg>")

    def cells(key, cls="", bullet=True):
        out = ""
        for s in stages:
            items = s.get(key, [])
            if isinstance(items, str):
                items = [items]
            if key == "thoughts":
                inner = "".join(f"<p class='q'>“{txt(x)}”{src_tag(x) if isinstance(x, dict) else ''}</p>" for x in items)
            else:
                inner = "".join(f"<p class='li'>{txt(x)}{src_tag(x) if key == 'pains' else ''}</p>" for x in items)
            out += f"<div class='cell {cls}'>{inner}</div>"
        return out

    head = "".join(f"<div class='cell st'><span>{i + 1}</span>{esc(s.get('name', ''))}</div>" for i, s in enumerate(stages))
    rows = [("Giai đoạn", head), ("Làm gì", cells("actions")), ("Điểm chạm", cells("touchpoints", "tp")),
            ("Nghĩ gì", cells("thoughts")), ("Cảm xúc", f"<div class='emowrap' style='grid-column: span {n}'>{svg}</div>"),
            ("Điểm đau", cells("pains", "pain")), ("Cơ hội", cells("opportunities", "opp"))]
    grid = "".join(f"<div class='rl'>{l}</div>{c}" for l, c in rows)
    css = f"""
.grid {{ display: grid; grid-template-columns: 96px repeat({n}, minmax(0, 1fr)); gap: 6px; }}
.rl {{ font-size: 11px; text-transform: uppercase; letter-spacing: .06em; color: #5B6470; padding: 10px 6px 0 0; }}
.cell {{ background: #F6F7F9; border-radius: 6px; padding: 9px 10px; font-size: 12.5px; }}
.cell p + p {{ margin-top: 5px; }}
.st {{ background: #2F3A4A; color: #fff; font-weight: 500; font-size: 14px; display: flex; gap: 8px; align-items: center; }}
.st span {{ flex: none; width: 22px; height: 22px; border-radius: 50%; background: #fff; color: #2F3A4A; font-size: 12px;
  display: flex; align-items: center; justify-content: center; }}
.tp {{ color: #3B4252; }} .q {{ font-style: italic; }}
.pain {{ background: #FFE9E5; }} .opp {{ background: #E3F3E0; }}
.emowrap {{ background: #fff; border: 1px solid #E3E6EA; border-radius: 6px; }}
.emo {{ width: 100%; height: 150px; display: block; }}
.who {{ display: flex; gap: 28px; margin-bottom: 18px; font-size: 13px; }}
.who b {{ display: block; font-weight: 500; font-size: 11px; text-transform: uppercase; letter-spacing: .06em; color: #5B6470; }}
"""
    who = "".join(f"<div><b>{l}</b>{esc(str(spec.get(k, '')))}</div>" for l, k in
                  (("Người dùng", "persona"), ("Tình huống", "scenario"), ("Mục tiêu", "goal")) if spec.get(k))
    ev = esc(str(spec.get("evidence") or "Bản giả định - chưa có dữ liệu nghiên cứu."))
    body = (f"<h1>{esc(spec.get('title', 'Bản đồ hành trình'))}</h1><p class='sub'>{esc(spec.get('subtitle', ''))}</p>"
            f"<div class='who'>{who}</div><div class='grid'>{grid}</div>"
            f"<p class='foot'>Nguồn: {ev} Cảm xúc: -2 rất tệ … +2 rất tốt. Mục có nhãn “giả định” chưa có dữ liệu xác nhận.</p>")
    if a.out:
        for m in write_page(a.out, spec.get("name", "journey"), spec.get("title", "journey"), css, body,
                            max(1200, 250 * n + 180), a.png):
            r.e.append(m)
    low = min(range(n), key=lambda i: emos[i])
    print(f"{n} giai đoạn; điểm thấp nhất: '{stages[low].get('name', '')}' ({emos[low]}) - nơi nên ưu tiên cải thiện")
    return r.done("")


# ---------- persona ----------
def cmd_persona(a):
    r = Rep()
    s = json.loads(pathlib.Path(a.spec).read_text(encoding="utf-8"))
    for k in ("name", "role", "goals", "frustrations", "behaviors"):
        if not s.get(k):
            r.e.append(f"persona thiếu {k}")
    if not s.get("evidence"):
        r.w.append("Thiếu evidence - chân dung không dựa trên dữ liệu là 'proto-persona'; thẻ sẽ ghi 'Bản giả định'")
    demo = [k for k in ("age", "gender", "income", "marital", "education") if s.get(k)]
    if len(demo) >= 3:
        r.w.append(f"Nhiều chi tiết nhân khẩu ({', '.join(demo)}) - chỉ giữ chi tiết ảnh hưởng tới hành vi; tránh khuôn mẫu")
    if s.get("photo"):
        r.i.append("Dùng ảnh người thật cần sự đồng ý; ảnh kho/ ảnh minh hoạ dễ gây thiên kiến - cân nhắc chữ cái đầu")
    for k in ("goals", "frustrations", "behaviors"):
        if len(s.get(k, [])) > 5:
            r.w.append(f"{k}: {len(s[k])} mục - giữ 3-5 mục quan trọng nhất")
    if r.e:
        return r.done()

    def ul(k):
        return "".join(f"<li>{txt(x)}{src_tag(x) if isinstance(x, dict) and x.get('source') else ''}</li>" for x in s.get(k, []))

    scales = ""
    for sc in s.get("scales", []):
        v = max(0, min(100, float(sc.get("value", 50))))
        scales += (f"<div class='sc'><span>{esc(sc.get('left', ''))}</span><i><b style='left:{v}%'></b></i>"
                   f"<span>{esc(sc.get('right', ''))}</span></div>")
    initials = "".join(w[0] for w in str(s["name"]).split()[-2:]).upper()
    tag = "" if s.get("evidence") else "<span class='assume'>Bản giả định</span>"
    quote = f"<p class='quote'>“{esc(s['quote'])}”</p>" if s.get("quote") else ""
    ctx = "".join(f"<div><b>{esc(str(k))}</b>{esc(str(v))}</div>" for k, v in s.get("context", []))
    css = """
.top { display: flex; gap: 20px; align-items: center; margin-bottom: 18px; }
.av { width: 84px; height: 84px; border-radius: 50%; background: #2F3A4A; color: #fff; font-size: 30px; font-weight: 500;
  display: flex; align-items: center; justify-content: center; flex: none; }
.role { color: #5B6470; font-size: 15px; }
.quote { font-size: 18px; font-style: italic; line-height: 1.4; border-left: 3px solid #2F3A4A; padding-left: 14px; margin: 0 0 20px; }
.ctx { display: flex; gap: 28px; flex-wrap: wrap; margin-bottom: 20px; font-size: 13px; }
.ctx b, h2 { display: block; font-weight: 500; font-size: 11px; text-transform: uppercase; letter-spacing: .06em; color: #5B6470; }
.cols { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 14px; }
.box { background: #F6F7F9; border-radius: 8px; padding: 14px 16px; }
.box.pain { background: #FFE9E5; } .box.goal { background: #E3F3E0; }
h2 { margin: 0 0 8px; } ul { margin: 0; padding-left: 18px; } li { margin-bottom: 5px; font-size: 13px; }
.scales { margin-top: 18px; }
.sc { display: grid; grid-template-columns: 180px 1fr 180px; gap: 12px; align-items: center; font-size: 12.5px; margin-bottom: 8px; }
.sc span:last-child { text-align: right; }
.sc i { display: block; height: 4px; background: #DDE1E6; border-radius: 2px; position: relative; }
.sc b { position: absolute; top: -5px; width: 14px; height: 14px; margin-left: -7px; border-radius: 50%; background: #2F3A4A; }
"""
    body = (f"<div class='top'><div class='av'>{esc(initials)}</div><div><h1>{esc(s['name'])}{tag}</h1>"
            f"<p class='role'>{esc(s['role'])}</p></div></div>{quote}<div class='ctx'>{ctx}</div>"
            f"<div class='cols'><div class='box goal'><h2>Mục tiêu</h2><ul>{ul('goals')}</ul></div>"
            f"<div class='box pain'><h2>Trở ngại</h2><ul>{ul('frustrations')}</ul></div>"
            f"<div class='box'><h2>Hành vi</h2><ul>{ul('behaviors')}</ul></div></div>"
            + (f"<div class='scales'><h2>Đặc điểm</h2>{scales}</div>" if scales else "")
            + f"<p class='foot'>Nguồn: {esc(str(s.get('evidence') or 'chưa có dữ liệu - bản giả định để kiểm chứng.'))} "
              f"Tên và chi tiết cá nhân là hư cấu, tổng hợp từ nhiều người.</p>")
    if a.out:
        for m in write_page(a.out, s.get("slug", "persona"), s["name"], css, body, 1000, a.png):
            r.e.append(m)
    return r.done("")


def main():
    ap = argparse.ArgumentParser(description="Công cụ nghiên cứu người dùng")
    sp = ap.add_subparsers(dest="cmd", required=True)
    q = sp.add_parser("questions"); q.add_argument("file"); q.add_argument("--minutes", type=float); q.set_defaults(fn=cmd_questions)
    s = sp.add_parser("sus"); s.add_argument("file"); s.set_defaults(fn=cmd_sus)
    t = sp.add_parser("tasks"); t.add_argument("file"); t.set_defaults(fn=cmd_tasks)
    m = sp.add_parser("sample")
    m.add_argument("--population", type=float); m.add_argument("--moe", type=float, default=5)
    m.add_argument("--conf", type=int, default=95); m.add_argument("--response-rate", type=float)
    m.add_argument("--problem-p", type=float); m.add_argument("--users", type=int)
    m.set_defaults(fn=cmd_sample)
    f = sp.add_parser("affinity"); f.add_argument("file"); f.add_argument("--out"); f.add_argument("--png", action="store_true")
    f.add_argument("--title"); f.set_defaults(fn=cmd_affinity)
    j = sp.add_parser("journey"); j.add_argument("spec"); j.add_argument("--out"); j.add_argument("--png", action="store_true")
    j.set_defaults(fn=cmd_journey)
    p = sp.add_parser("persona"); p.add_argument("spec"); p.add_argument("--out"); p.add_argument("--png", action="store_true")
    p.set_defaults(fn=cmd_persona)
    a = ap.parse_args()
    sys.exit(a.fn(a))


if __name__ == "__main__":
    main()
