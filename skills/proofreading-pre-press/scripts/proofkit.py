#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""proofkit - soát bông bản dàn trang (PDF) trước khi in/ phát hành.

Lệnh:
  extract  rút chữ theo trang từ PDF (cần pdftotext của Poppler hoặc Xpdf)
  check    soát bản dàn: ký tự hỏng, ngắt dòng xấu, dòng goá/ mồ côi, đề mục cuối trang, dòng cụt,
           số trang, mục lục, số Hình/ Bảng, tham chiếu trang -> danh sách lỗi theo trang (+ CSV)
  compare  đối chiếu bản thảo đã duyệt với bản dàn: câu bị rơi, bị lặp, số liệu lệch
  sheet    dựng phiếu soát bông (Markdown) từ CSV lỗi: bảng lỗi + ô ký duyệt

Đầu vào check/compare: .pdf (tự rút chữ) hoặc .txt đã rút (các trang cách nhau bằng ký tự xuống trang \\f).
Chỉ dùng thư viện chuẩn. Kết quả là gợi ý cho người đọc bông, không thay việc đọc.
"""
import argparse
import csv
import difflib
import os
import re
import shutil
import subprocess
import sys
import unicodedata

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

END_PUNCT = '.!?…:;"”’)»]'
UNITS = ("kg", "g", "mg", "km", "m", "cm", "mm", "ml", "l", "ha", "%", "đ", "đồng", "nghìn", "ngàn", "triệu", "tỷ", "tỉ",
         "USD", "VND", "VNĐ", "°C", "giờ", "phút", "giây", "ngày", "tháng", "năm", "tuổi", "người", "m2", "m²", "kWh", "GB", "MB")
TITLES = ("ông", "bà", "anh", "chị", "cô", "chú", "TS.", "PGS.", "GS.", "ThS.", "BS.", "KS.", "Mr.", "Ms.", "Mrs.", "Dr.", "TS", "GS", "PGS")
CAPTION = re.compile(r"^\s*(Hình|Bảng|Biểu đồ|Sơ đồ|Ảnh|Figure|Table)\s+(\d+)(?:\.(\d+))?\s*[.:\-–]", re.I)
REF = re.compile(r"\b(Hình|Bảng|Biểu đồ|Sơ đồ|hình|bảng|biểu đồ|sơ đồ)\s+(\d+)(?:\.(\d+))?")
PAGE_REF = re.compile(r"\b(?:xem\s+)?(?:trang|tr\.)\s+(\d{1,4})\b", re.I)
TOC = re.compile(r"^\s*(.{3,90}?)\s*(?:[.·…]\s*){3,}\s*(\d{1,4})\s*$|^\s*(.{3,90}?)\s{4,}(\d{1,4})\s*$")


def die(msg):
    print("LỖI: " + msg, file=sys.stderr)
    sys.exit(2)


def extract_text(pdf):
    exe = shutil.which("pdftotext")
    if not exe:
        die("Không thấy pdftotext. Cài Poppler (hoặc Xpdf) rồi thêm vào PATH; hoặc tự rút chữ ra .txt và đưa tệp .txt vào.")
    try:
        r = subprocess.run([exe, "-layout", "-enc", "UTF-8", pdf, "-"], capture_output=True, timeout=600)
    except Exception as e:
        die("pdftotext lỗi: %s" % e)
    if r.returncode != 0:
        die("pdftotext không đọc được %s: %s" % (pdf, r.stderr.decode("utf-8", "replace")[:300]))
    return r.stdout.decode("utf-8", "replace")


def read_source(path):
    if not os.path.isfile(path):
        die("Không thấy tệp: " + path)
    if path.lower().endswith(".pdf"):
        return extract_text(path)
    return open(path, encoding="utf-8-sig", errors="replace").read()


class Page:
    def __init__(self, idx, raw):
        self.idx = idx                    # số thứ tự trong tệp, từ 1
        self.raw = [l.rstrip() for l in raw.replace("\r", "").split("\n")]
        self.number = None                # số trang in trên trang
        self.lines = []                   # [(văn bản, thụt lề, dòng trước trống?)]


def build_pages(text, keep_headers=False):
    chunks = text.split("\f")
    if chunks and not chunks[-1].strip():
        chunks = chunks[:-1]
    pages = [Page(i + 1, c) for i, c in enumerate(chunks)]
    # đầu trang/ chân trang lặp lại: dòng đầu hoặc cuối (bỏ số) xuất hiện ở nhiều trang
    def norm(s):
        return re.sub(r"\d+", "#", re.sub(r"\s+", " ", s.strip()))
    tops, bots = {}, {}
    for p in pages:
        ne = [l for l in p.raw if l.strip()]
        if len(ne) >= 3:
            tops[norm(ne[0])] = tops.get(norm(ne[0]), 0) + 1
            bots[norm(ne[-1])] = bots.get(norm(ne[-1]), 0) + 1
    need = max(3, int(len(pages) * 0.3))
    rep_top = {k for k, v in tops.items() if v >= need}
    rep_bot = {k for k, v in bots.items() if v >= need}
    for p in pages:
        body = list(p.raw)
        while body and not body[0].strip():
            body.pop(0)
        while body and not body[-1].strip():
            body.pop()
        for _ in range(2):   # tối đa hai dòng mỗi đầu
            if body and not keep_headers:
                last = body[-1].strip()
                m = re.fullmatch(r"[-–—\s]*(\d{1,4})[-–—\s]*|(?:Trang|trang)\s+(\d{1,4})(?:\s*/\s*\d+)?|.{0,60}?\s{3,}(\d{1,4})|(\d{1,4})\s{3,}.{0,60}", last)
                if m and p.number is None:
                    p.number = int(next(g for g in m.groups() if g))
                    body.pop()
                elif norm(last) in rep_bot:
                    body.pop()
                while body and not body[-1].strip():
                    body.pop()
            if body and not keep_headers:
                first = body[0].strip()
                m = re.fullmatch(r"[-–—\s]*(\d{1,4})[-–—\s]*|.{0,60}?\s{3,}(\d{1,4})|(\d{1,4})\s{3,}.{0,60}", first)
                if m and p.number is None and len(body) > 2:
                    p.number = int(next(g for g in m.groups() if g))
                    body.pop(0)
                elif norm(first) in rep_top:
                    body.pop(0)
                while body and not body[0].strip():
                    body.pop(0)
        prev_blank = True
        for l in body:
            if not l.strip():
                prev_blank = True
                continue
            p.lines.append((l.strip(), len(l) - len(l.lstrip()), prev_blank))
            prev_blank = False
    return pages


def base_indent(page):
    ind = sorted(i for _, i, _ in page.lines)
    return ind[len(ind) // 4] if ind else 0


def is_para_start(page, k):
    """Đoạn mới: sau dòng trống, hoặc thụt đầu dòng, hoặc dòng trước kết câu và ngắn hẳn so với bề rộng cột."""
    t, ind, blank = page.lines[k]
    if blank or ind >= base_indent(page) + 2:
        return True
    if k > 0:
        prev, pind, _ = page.lines[k - 1]
        width = max(len(x) + i for x, i, _ in page.lines)
        if ends_sentence(prev) and len(prev) + pind < width * 0.85:
            return True
        if CAPTION.match(prev) or CAPTION.match(t):
            return True
    return False


def ends_sentence(t):
    return bool(t) and t[-1] in END_PUNCT


def first_alpha_lower(t):
    for ch in t:
        if ch.isalpha():
            return ch.islower()
    return False


def words(t):
    return re.findall(r"[^\W\d_]+(?:[-'’][^\W\d_]+)*", t, re.U)


def label(p):
    return "tr. %s" % p.number if p.number is not None else "tr. tệp %d" % p.idx


def check_pages(pages, args):
    out = []

    def add(level, code, p, line, msg, ctx=""):
        out.append({"muc": level, "ma": code, "trang_tep": p.idx, "trang_in": p.number if p.number is not None else "",
                    "dong": line, "mo_ta": msg, "ngu_canh": ctx[:110]})

    body_pages = [p for p in pages if p.lines]
    # ----- chữ -----
    for p in pages:
        for k, (t, ind, blank) in enumerate(p.lines):
            n = k + 1
            if "�" in t or re.search(r"\w\?\w", t) or "□" in t:
                add("LỖI", "T01", p, n, "ký tự hỏng/ thiếu chữ trong phông (dấu tiếng Việt vỡ?)", t)
            elif unicodedata.normalize("NFC", t) != t or re.search(r"[̀-ͯ]", unicodedata.normalize("NFC", t)):
                add("CẢNH", "T01", p, n, "dấu thanh rời (chưa chuẩn hoá NFC) - dễ vỡ dấu khi in/ tìm kiếm", t)
            if re.search(r"[^\s.…]\s+[,;:!?](?:\s|$)", t) or re.search(r"\w\s+\.(?:\s|$)", t):
                add("CẢNH", "T02", p, n, "khoảng trắng trước dấu câu", t)
            if re.search(r"[(\[“]\s+\w|\w\s+[)\]”]", t):
                add("CẢNH", "T02", p, n, "khoảng trắng thừa trong ngoặc/ nháy", t)
            ws = words(t)
            for a, b in zip(ws, ws[1:]):
                if a.lower() == b.lower() and len(a) > 1 and not a[0].isupper() and re.search(r"\b%s\s+%s\b" % (re.escape(a), re.escape(b)), t):
                    add("CẢNH", "T03", p, n, "lặp từ “%s %s” (có thể là từ láy - xem lại)" % (a, b), t)
                    break
            nxt = p.lines[k + 1][0] if k + 1 < len(p.lines) else None
            if nxt:
                if ws and words(nxt) and ws[-1].lower() == words(nxt)[0].lower() and len(ws[-1]) > 1 and t.rstrip().endswith(ws[-1]) and nxt.startswith(words(nxt)[0]):
                    add("CẢNH", "T03", p, n, "lặp từ “%s” qua chỗ xuống dòng" % ws[-1], t[-40:] + " ⏎ " + nxt[:40])
                if re.search(r"[^\W\d_]-$", t) and first_alpha_lower(nxt):
                    add("CẢNH", "T04", p, n, "ngắt từ bằng gạch nối cuối dòng (tiếng Việt không ngắt giữa từ; từ nước ngoài thì kiểm chỗ ngắt)", t[-40:] + " ⏎ " + nxt[:30])
                if re.search(r"\d$", t) and nxt.split() and nxt.split()[0].strip(".,;") in UNITS:
                    add("CẢNH", "T05", p, n, "số và đơn vị bị tách hai dòng", t[-30:] + " ⏎ " + nxt[:30])
                last_tok = t.split()[-1] if t.split() else ""
                if last_tok in TITLES and nxt[:1].isupper():
                    add("GHI", "T05", p, n, "danh xưng “%s” tách khỏi tên ở dòng sau" % last_tok, t[-30:] + " ⏎ " + nxt[:30])
    # ----- dàn trang -----
    for i, p in enumerate(body_pages):
        nxt = body_pages[i + 1] if i + 1 < len(body_pages) else None
        prv = body_pages[i - 1] if i > 0 else None
        L = p.lines
        if len(L) <= args.min_lines and nxt is not None and i > 0:
            add("GHI", "L05", p, 1, "trang chỉ có %d dòng - trang hụt (cuối chương thì bỏ qua)" % len(L), L[0][0])
        # goá: trang mở bằng dòng cuối của đoạn từ trang trước
        if prv and len(L) >= 2:
            prev_last = prv.lines[-1][0]
            cont = (not ends_sentence(prev_last)) or first_alpha_lower(L[0][0])
            ends_here = is_para_start(p, 1)
            if cont and ends_here and not CAPTION.match(L[0][0]) and len(prev_last) > 30:
                add("CẢNH", "L01", p, 1, "dòng goá: dòng cuối của đoạn nằm lẻ ở đầu trang", L[0][0])
        if nxt and len(L) >= 2:
            last = L[-1][0]
            starts = is_para_start(p, len(L) - 1)
            if starts and len(last) < 70 and not ends_sentence(last) and not first_alpha_lower(nxt.lines[0][0]) and not first_alpha_lower(last):
                add("LỖI", "L03", p, len(L), "đề mục nằm cuối trang, tách khỏi nội dung", last)
            elif starts and (not ends_sentence(last) or len(last) > 50) and not CAPTION.match(last) and not is_para_start(nxt, 0) or (starts and first_alpha_lower(nxt.lines[0][0]) and not CAPTION.match(last)):
                add("CẢNH", "L02", p, len(L), "dòng mồ côi: dòng đầu của đoạn nằm lẻ ở cuối trang", last)
        # dòng cụt
        k = 0
        while k < len(L):
            j = k
            while j + 1 < len(L) and not is_para_start(p, j + 1):
                j += 1
            if j - k >= 2:
                tail = L[j][0]
                core = re.sub(r"[\W_]+", "", tail)
                if len(core) <= args.runt and len(tail.split()) <= 1:
                    add("GHI", "L04", p, j + 1, "dòng cụt: đoạn kết thúc bằng một chữ ngắn (“%s”)" % tail, L[j - 1][0][-50:] + " ⏎ " + tail)
            k = j + 1
    # ----- số trang -----
    numbered = [p for p in pages if p.number is not None]
    if not numbered:
        add("GHI", "N01", pages[0], 0, "không đọc được số trang in (không có, hoặc nằm trong đầu/ chân trang phức tạp) - kiểm bằng mắt")
    else:
        for a, b in zip(numbered, numbered[1:]):
            exp = a.number + (b.idx - a.idx)
            if b.number != exp:
                add("LỖI", "N01", b, 0, "số trang in %d, lẽ ra %d (trang trước in %d ở trang tệp %d)" % (b.number, exp, a.number, a.idx))
        first, last = numbered[0].idx, numbered[-1].idx
        miss = [p for p in pages if first < p.idx < last and p.number is None and len(p.lines) > 3]
        if miss:
            add("GHI", "N01", miss[0], 0, "%d trang có nội dung nhưng không thấy số trang (trang mở chương/ trang ảnh thì bình thường): trang tệp %s" % (len(miss), ", ".join(str(p.idx) for p in miss[:12])))
    by_num = {p.number: p for p in numbered}
    max_num = max(by_num) if by_num else len(pages)

    def flat(s):
        s = unicodedata.normalize("NFC", s).lower()
        return re.sub(r"[\W_]+", " ", s).strip()

    page_text = {p.idx: flat(" ".join(t for t, _, _ in p.lines)) for p in pages}
    # ----- mục lục -----
    toc_n = 0
    for p in pages[:max(6, len(pages) // 8)]:
        for k, (t, ind, blank) in enumerate(p.lines):
            m = TOC.match(t)
            if not m:
                continue
            title, num = (m.group(1), m.group(2)) if m.group(1) else (m.group(3), m.group(4))
            num = int(num)
            key = flat(title)
            key = re.sub(r"^(chương|phần|bài|mục)\s+\S+\s+", "", key) if len(key.split()) > 4 else key
            if len(key) < 4:
                continue
            toc_n += 1
            target = by_num.get(num) or (pages[num - 1 + args.offset] if not by_num and 0 < num + args.offset <= len(pages) else None)
            where = [q for q in pages if q.idx != p.idx and key[:40] in page_text[q.idx]]
            hint = "; tiêu đề thấy ở %s" % ", ".join(label(q) for q in where[:3]) if where else "; không tìm thấy tiêu đề này trong thân sách (đã đổi chữ?)"
            if target is None:
                add("LỖI", "N02", p, k + 1, "mục lục ghi trang %d nhưng không có trang in số đó%s" % (num, hint), t)
                continue
            if key[:40] not in page_text[target.idx]:
                add("LỖI", "N02", p, k + 1, "mục lục: “%s” ghi trang %d nhưng trang đó không có tiêu đề này%s" % (title.strip()[:50], num, hint), t)
    # ----- hình, bảng -----
    caps = {}
    for p in pages:
        for k, (t, ind, blank) in enumerate(p.lines):
            m = CAPTION.match(t)
            if m:
                kind = m.group(1).capitalize()
                key = (int(m.group(2)), int(m.group(3)) if m.group(3) else None)
                caps.setdefault(kind, []).append((key, p, k + 1, t))
    for kind, items in caps.items():
        seen = {}
        for key, p, n, t in items:
            if key in seen:
                add("LỖI", "N03", p, n, "%s %s trùng số (đã có ở %s)" % (kind, ".".join(str(x) for x in key if x is not None), label(seen[key])), t)
            seen[key] = p
        if all(k[1] is None for k, *_ in items):
            nums = [k[0] for k, *_ in items]
            for a, b in zip(nums, nums[1:]):
                if b != a + 1 and b != a:
                    add("LỖI", "N03", [it for it in items if it[0][0] == b][0][1], 0, "%s nhảy số: %d rồi %d" % (kind, a, b))
            if nums and nums[0] != 1:
                add("CẢNH", "N03", items[0][1], items[0][2], "%s đầu tiên mang số %d" % (kind, nums[0]))
    for p in pages:
        for k, (t, ind, blank) in enumerate(p.lines):
            if CAPTION.match(t):
                continue
            for m in REF.finditer(t):
                kind = m.group(1).capitalize()
                key = (int(m.group(2)), int(m.group(3)) if m.group(3) else None)
                if kind in caps and key not in {c[0] for c in caps[kind]}:
                    add("LỖI", "N04", p, k + 1, "nhắc tới %s %s nhưng không có chú thích mang số đó" % (kind, ".".join(str(x) for x in key if x is not None)), t)
            for m in PAGE_REF.finditer(t):
                if int(m.group(1)) > max_num:
                    add("LỖI", "N04", p, k + 1, "tham chiếu trang %s vượt số trang lớn nhất (%d)" % (m.group(1), max_num), t)
    return out, {"pages": len(pages), "numbered": len(numbered), "toc": toc_n, "captions": sum(len(v) for v in caps.values())}


def cmd_extract(args):
    text = extract_text(args.pdf)
    out = args.out or os.path.splitext(args.pdf)[0] + ".txt"
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(text)
    n = text.count("\f")
    chars = len(re.sub(r"\s", "", text))
    print("Đã rút %d trang, %d ký tự -> %s" % (n, chars, out))
    if n and chars / n < 40:
        print("[CẢNH] rất ít chữ mỗi trang: PDF có thể là ảnh quét hoặc chữ đã chuyển thành đường nét (outline) - không soát bằng máy được")


def cmd_check(args):
    pages = build_pages(read_source(args.input))
    if not pages:
        die("Không có trang nào")
    if sum(len(p.lines) for p in pages) < 3:
        die("Không rút được chữ (PDF ảnh quét/ chữ đã outline?) - cần bản PDF còn chữ, hoặc đọc bằng mắt")
    issues, st = check_pages(pages, args)
    if args.only:
        keep = {c.strip().upper() for c in args.only.split(",")}
        issues = [i for i in issues if i["ma"] in keep or i["ma"][0] in keep]
    order = {"LỖI": 0, "CẢNH": 1, "GHI": 2}
    issues.sort(key=lambda i: (i["trang_tep"], i["dong"], order[i["muc"]]))
    for i in issues:
        where = "tr.%s" % i["trang_in"] if i["trang_in"] != "" else "tệp %d" % i["trang_tep"]
        print("[%-4s] %-8s d.%-3s %s %s%s" % (i["muc"], where, i["dong"] or "-", i["ma"], i["mo_ta"], ("\n         » " + i["ngu_canh"]) if i["ngu_canh"] else ""))
    ne = sum(1 for i in issues if i["muc"] == "LỖI")
    nw = sum(1 for i in issues if i["muc"] == "CẢNH")
    print("\n%d trang (%d có số trang đọc được), %d dòng mục lục, %d chú thích hình/ bảng." % (st["pages"], st["numbered"], st["toc"], st["captions"]))
    print("%d lỗi, %d cảnh báo, %d ghi chú. Số dòng tính trong thân trang (không kể đầu/ chân trang)." % (ne, nw, len(issues) - ne - nw))
    if args.csv:
        with open(args.csv, "w", encoding="utf-8-sig", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=["trang_tep", "trang_in", "dong", "muc", "ma", "mo_ta", "ngu_canh", "xu_ly", "nguoi_sua", "da_kiem"])
            w.writeheader()
            for i in issues:
                w.writerow(dict(i, xu_ly="", nguoi_sua="", da_kiem=""))
        print("Đã ghi " + args.csv)
    sys.exit(1 if ne else 0)


def sentences(text):
    text = unicodedata.normalize("NFC", text)
    text = re.sub(r"-\n(?=[a-zà-ỹ])", "", text)
    text = re.sub(r"\s+", " ", text)
    parts = re.split(r"(?<=[.!?…])\s+(?=[\"“(]?[A-ZÀ-ỸĐ0-9])", text)
    return [s.strip() for s in parts if len(s.strip()) > 1]


def skey(s):
    return re.sub(r"[\W_]+", "", s.lower())


def paged_body(text):
    """Chữ thân trang: bỏ số trang, đầu/ chân trang lặp và các dòng mục lục."""
    pages = build_pages(text)
    return "\n".join(" ".join(t for t, _, _ in p.lines if not TOC.match(t)) for p in pages)


def cmd_compare(args):
    src = read_source(args.manuscript)
    if args.manuscript.lower().endswith((".md", ".markdown")):
        src = re.sub(r"^#{1,6}\s*", "", src, flags=re.M)
        src = re.sub(r"[*_`]{1,3}", "", src)
        src = re.sub(r"^\s*[-*+]\s+", "", src, flags=re.M)
    if args.manuscript.lower().endswith(".pdf") or "\f" in src:
        src = paged_body(src)
    proof = paged_body(read_source(args.proof))
    a, b = sentences(src.replace("\f", "\n")), sentences(proof)
    ka, kb = [skey(s) for s in a], [skey(s) for s in b]
    sm = difflib.SequenceMatcher(None, ka, kb, autojunk=False)
    dropped, added, changed = [], [], []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "delete":
            dropped += a[i1:i2]
        elif tag == "insert":
            added += b[j1:j2]
        elif tag == "replace":
            sa, sb = " ".join(a[i1:i2]), " ".join(b[j1:j2])
            if skey(sa) == skey(sb):
                continue
            r = difflib.SequenceMatcher(None, skey(sa), skey(sb), autojunk=False).ratio()
            if r > 0.6:
                changed.append((sa, sb))
            else:
                dropped += a[i1:i2]
                added += b[j1:j2]
    set_b = set(kb)
    dropped = [s for s in dropped if skey(s) not in set_b and len(skey(s)) >= 12]
    set_a = set(ka)
    added = [s for s in added if skey(s) not in set_a and len(skey(s)) >= 12]
    dups = []
    seen = {}
    for s, k in zip(b, kb):
        if len(k) > 40:
            seen[k] = seen.get(k, 0) + 1
            if seen[k] == 2 and ka.count(k) < 2:
                dups.append(s)
    num = lambda t: re.findall(r"\d[\d.,]*\d|\d", t)
    na, nb = {}, {}
    for x in num(src):
        na[x] = na.get(x, 0) + 1
    for x in num(proof):
        nb[x] = nb.get(x, 0) + 1
    lost_num = sorted((x for x in na if na[x] > nb.get(x, 0)), key=lambda x: -len(x))
    new_num = sorted((x for x in nb if nb[x] > na.get(x, 0)), key=lambda x: -len(x))
    print("Bản thảo: %d câu | Bản dàn: %d câu | khớp %.1f%%" % (len(a), len(b), sm.ratio() * 100))
    for title, items, lv in (("CÂU CÓ TRONG BẢN THẢO, KHÔNG THẤY TRONG BẢN DÀN (rơi chữ?)", dropped, "LỖI"),
                             ("CÂU LẶP TRONG BẢN DÀN (dán hai lần?)", dups, "LỖI"),
                             ("CÂU CHỈ CÓ TRONG BẢN DÀN (thêm sau duyệt, chú thích ảnh, hoặc đầu trang lọt vào)", added, "CẢNH")):
        if items:
            print("\n[%s] %s: %d" % (lv, title, len(items)))
            for s in items[:args.max]:
                print("   - " + s[:160])
            if len(items) > args.max:
                print("   … còn %d" % (len(items) - args.max))
    if changed:
        print("\n[CẢNH] CÂU KHÁC NHAU: %d" % len(changed))
        for sa, sb in changed[:args.max]:
            wa, wb = sa.split(), sb.split()
            d = difflib.SequenceMatcher(None, wa, wb, autojunk=False)
            bits = []
            for tag, i1, i2, j1, j2 in d.get_opcodes():
                if tag != "equal":
                    bits.append("“%s” → “%s”" % (" ".join(wa[i1:i2]) or "∅", " ".join(wb[j1:j2]) or "∅"))
            print("   - %s | %s" % (sa[:70], "; ".join(bits[:4])))
    if lost_num or new_num:
        print("\n[CẢNH] SỐ LIỆU LỆCH (đã bỏ số trang đọc được): thiếu trong bản dàn: %s | thừa trong bản dàn: %s" % (
            ", ".join(lost_num[:15]) or "-", ", ".join(new_num[:15]) or "-"))
    bad = len(dropped) + len(dups)
    print("\n%d câu rơi, %d câu lặp, %d câu thêm, %d câu đổi chữ. Bảng, chú thích, chữ trong hình có thể bị xếp lệch thứ tự - xem lại bằng mắt." % (len(dropped), len(dups), len(added), len(changed)))
    sys.exit(1 if bad else 0)


def cmd_sheet(args):
    rows = list(csv.DictReader(open(args.csv, encoding="utf-8-sig")))
    out = args.out or os.path.splitext(args.csv)[0] + ".md"
    L = ["# Phiếu soát bông - %s" % args.title, "",
         "- Tệp soát: `%s`" % (args.file or "…"), "- Vòng bông: %s" % args.round, "- Người đọc: %s" % (args.reader or "…"), "- Ngày: …", "",
         "## Danh sách sửa (%d mục)" % len(rows), "",
         "| # | Trang | Dòng | Mức | Mã | Vấn đề | Ngữ cảnh | Xử lý | Đã kiểm lại |", "|---|---|---|---|---|---|---|---|---|"]
    for n, r in enumerate(rows, 1):
        esc = lambda s: (s or "").replace("|", "\\|")
        L.append("| %d | %s | %s | %s | %s | %s | %s | %s | ☐ |" % (n, r.get("trang_in") or "tệp " + r.get("trang_tep", ""), r.get("dong", ""), r.get("muc", ""), r.get("ma", ""), esc(r.get("mo_ta")), esc(r.get("ngu_canh")), esc(r.get("xu_ly"))))
    L += ["", "## Kiểm bằng mắt (máy không soát được)", "",
          "- [ ] Bìa 1, gáy, bìa 4, tai bìa: đọc từng chữ; tên tác giả, tên sách, giá, ISBN, mã vạch",
          "- [ ] Trang tên sách, trang bản quyền, lời đề tặng",
          "- [ ] Hình đúng chỗ, đúng chiều, đủ nét; chú thích đúng hình",
          "- [ ] Bảng: tiêu đề cột lặp khi sang trang, số canh đúng",
          "- [ ] Đầu trang/ chân trang đúng chương; trang mở chương đúng kiểu",
          "- [ ] Kiểu chữ các cấp đề mục nhất quán; khoảng cách đều",
          "- [ ] Chú thích cuối trang: số khớp, nằm đúng trang",
          "- [ ] Tràn lề, vùng an toàn, màu, ảnh 300 ppi (xem `print-production`)", "",
          "## Duyệt", "",
          "| Vai trò | Họ tên | Kết luận | Chữ ký | Ngày |", "|---|---|---|---|---|",
          "| Người đọc bông | | ☐ Sạch  ☐ Còn sửa (xem danh sách) | | |",
          "| Biên tập viên | | ☐ Duyệt in  ☐ Duyệt in sau khi sửa  ☐ Cần bông mới | | |",
          "| Tác giả/ khách hàng | | ☐ Duyệt in  ☐ Duyệt in sau khi sửa  ☐ Cần bông mới | | |",
          "| Thiết kế/ dàn trang | | Đã sửa hết các mục: ☐ | | |", "",
          "\"Duyệt in sau khi sửa\" chỉ dùng khi các sửa không làm xô dòng, xô trang; ngược lại phải ra bông mới và soát lại các trang bị ảnh hưởng."]
    with open(out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    print("Phiếu soát bông -> %s (%d mục)" % (out, len(rows)))


def main():
    ap = argparse.ArgumentParser(description="Soát bông bản dàn trang PDF trước khi in")
    sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("extract", help="rút chữ theo trang")
    p.add_argument("pdf")
    p.add_argument("--out")
    p.set_defaults(fn=cmd_extract)
    p = sub.add_parser("check", help="soát bản dàn")
    p.add_argument("input", help=".pdf hoặc .txt đã rút")
    p.add_argument("--csv", help="ghi danh sách lỗi để chia việc")
    p.add_argument("--only", help="chỉ các mã/ nhóm, vd L,N02")
    p.add_argument("--runt", type=int, default=5, help="dòng cụt: số ký tự tối đa (mặc định 5)")
    p.add_argument("--min-lines", type=int, default=4, help="trang hụt: số dòng tối đa (mặc định 4)")
    p.add_argument("--offset", type=int, default=0, help="khi không đọc được số trang in: trang in 1 = trang tệp 1 + offset")
    p.set_defaults(fn=cmd_check)
    p = sub.add_parser("compare", help="đối chiếu bản thảo với bản dàn")
    p.add_argument("manuscript", help=".txt/.md/.pdf bản đã duyệt")
    p.add_argument("proof", help=".pdf/.txt bản dàn")
    p.add_argument("--max", type=int, default=15)
    p.set_defaults(fn=cmd_compare)
    p = sub.add_parser("sheet", help="phiếu soát bông từ CSV")
    p.add_argument("csv")
    p.add_argument("--out")
    p.add_argument("--title", default="…")
    p.add_argument("--file")
    p.add_argument("--round", default="1")
    p.add_argument("--reader")
    p.set_defaults(fn=cmd_sheet)
    args = ap.parse_args()
    if not args.cmd:
        ap.print_help()
        sys.exit(2)
    args.fn(args)


if __name__ == "__main__":
    main()
