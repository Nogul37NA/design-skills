#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""copykit.py - công cụ biên tập bản thảo tiếng Việt: soát lỗi cơ học và tính nhất quán, tự sửa phần an toàn,
so sánh hai bản có đánh dấu thay đổi, dựng bảng quy ước biên tập và thống kê.
Thư viện chuẩn Python. Đọc .txt, .md, .docx (chỉ lấy chữ); ghi .txt/ .md.

  py copykit.py check ban-thao.md [--glossary thuat-ngu.txt] [--json] [--fail-on error|warn]
  py copykit.py fix ban-thao.md --out ban-sua.md [--tone new|old] [--quotes curly|straight] [--ellipsis char|dots]
                [--spelling] [--glossary thuat-ngu.txt]
  py copykit.py diff ban-goc.md ban-sua.md --out thay-doi.html      # đánh dấu thêm/ bớt kiểu "track changes"
  py copykit.py stylesheet ban-thao.md --out quy-uoc.md             # bảng quy ước rút từ chính bản thảo
  py copykit.py stats ban-thao.md

Tệp thuật ngữ: mỗi dòng `dạng đúng <= dạng sai 1 | dạng sai 2` (dòng bắt đầu bằng # là ghi chú).
Máy bắt lỗi cơ học và chỗ không nhất quán; nghĩa, giọng văn, sự thật vẫn cần người đọc.
"""
import argparse
import collections
import difflib
import html
import json
import pathlib
import re
import sys
import unicodedata
import zipfile

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

# ----------------------------------------------------------------------------- dữ liệu
# cặp chính tả hay sai: sai -> đúng (chỉ những cặp mà dạng "sai" gần như không bao giờ đúng)
SPELLING = dict(x.split("=") for x in """sử lý=xử lý|xử dụng=sử dụng|sáng lạng=xán lạn|sáng lạn=xán lạn|chỉnh chu=chỉn chu|
vô hình chung=vô hình trung|thăm quan=tham quan|sát nhập=sáp nhập|tựu chung=tựu trung|chuẩn đoán=chẩn đoán|bổ xung=bổ sung|
xúc tích=súc tích|sơ xuất=sơ suất|dành giật=giành giật|cọ sát=cọ xát|trân thành=chân thành|chân trọng=trân trọng|
dấu diếm=giấu giếm|che dấu=che giấu|suất sắc=xuất sắc|xoay sở=xoay xở|vãn cảnh=vãng cảnh|
nổ lực=nỗ lực|giúp đở=giúp đỡ|suy nghỉ=suy nghĩ|nghĩ ngơi=nghỉ ngơi|kỷ thuật=kỹ thuật|mạnh dạng=mạnh dạn|đọc giả=độc giả|
lãng mạng=lãng mạn|ý chang=y chang|rãnh rỗi=rảnh rỗi|trãi nghiệm=trải nghiệm|sữa chữa=sửa chữa|chửa bệnh=chữa bệnh|
vẩn còn=vẫn còn|củng như=cũng như|một lần nửa=một lần nữa|chia sẽ=chia sẻ|xem sét=xem xét|sản suất=sản xuất|
xuất sứ=xuất xứ|súc tiến=xúc tiến|xắp xếp=sắp xếp|sắp sỉ=xấp xỉ|xâu sắc=sâu sắc|trao chuốt=trau chuốt|trao dồi=trau dồi|
câu truyện=câu chuyện|truyện trò=chuyện trò|chở nên=trở nên|giòng sông=dòng sông|dữ gìn=giữ gìn|
tham khão=tham khảo|bão hành=bảo hành|bão đảm=bảo đảm|hổ trợ=hỗ trợ|mâu thuẩn=mâu thuẫn|kiễm tra=kiểm tra|đỗi mới=đổi mới|
miển phí=miễn phí|bửa ăn=bữa ăn|ngả ba=ngã ba|sỡ hữu=sở hữu|cỗ vũ=cổ vũ|cổ máy=cỗ máy|lẩn nhau=lẫn nhau|nhửng=những|
củ kỹ=cũ kỹ|kỷ lưỡng=kỹ lưỡng|kỷ năng=kỹ năng|bác sỉ=bác sĩ|nghệ sỉ=nghệ sĩ|sỉ diện=sĩ diện|khẳng địng=khẳng định|
thân thuơng=thân thương|chãi chuốt=chải chuốt|xầm uất=sầm uất|xa xỉ phẫm=xa xỉ phẩm|
sản phẫm=sản phẩm|tác phẫm=tác phẩm|thực phẫm=thực phẩm|đường xá=đường sá|chua sót=chua xót|
khắc khe=khắt khe|khoãng=khoảng|ngoãn mục=ngoạn mục|
bắt chướt=bắt chước|tất nhiêng=tất nhiên|đề suất=đề xuất|suất hiện=xuất hiện|xuất ăn=suất ăn|năng xuất=năng suất|
công xuất=công suất|lãi xuất=lãi suất|xác xuất=xác suất|áp xuất=áp suất|hiệu xuất=hiệu suất|sác xuất=xác suất|
thẳng thắng=thẳng thắn|tham quang=tham quan|
khuyến mải=khuyến mãi|dể dàng=dễ dàng|dể hiểu=dễ hiểu|
rỏ ràng=rõ ràng|rỏ rệt=rõ rệt|sạch sẻ=sạch sẽ|vui vẽ=vui vẻ|mạnh mẻ=mạnh mẽ|mới mẽ=mới mẻ|đẹp đẻ=đẹp đẽ|
lặng lẻ=lặng lẽ|chặc chẽ=chặt chẽ|chặt chẻ=chặt chẽ|giử=giữ""".replace("\n", "").split("|"))
TONE_NEW = ["oà", "oá", "oả", "oã", "oạ", "oè", "oé", "oẻ", "oẽ", "oẹ", "uỳ", "uý", "uỷ", "uỹ", "uỵ"]
TONE_OLD = ["òa", "óa", "ỏa", "õa", "ọa", "òe", "óe", "ỏe", "õe", "ọe", "ùy", "úy", "ủy", "ũy", "ụy"]
IY_PAIRS = [("kỹ", "kĩ"), ("mỹ", "mĩ"), ("lý", "lí"), ("quý", "quí"), ("hy", "hi"), ("tỷ", "tỉ"), ("kỷ", "kỉ"), ("ký", "kí"),
            ("sỹ", "sĩ"), ("vỹ", "vĩ"), ("ly", "li"), ("ty", "ti")]
IY_SKIP = {"hi", "ti", "li", "ly", "ty", "tỉ", "kí"}          # dạng hay là từ khác/ tiếng nước ngoài: chỉ so khi đi trong cụm
FUNC = set("là của và các những có được cho với trong đã sẽ không một này đó thì mà để ở từ về như khi nếu vì do bị rất cũng "
           "the a an of to in is and".split())
ABBR_END = ("TS.", "ThS.", "PGS.", "GS.", "BS.", "KS.", "TP.", "Tp.", "Q.", "P.", "tr.", "vd.", "v.v.", "St.", "Mr.", "Mrs.",
            "Dr.", "No.", "vs.", "etc.", "tp.", "q.", "p.")
WORD = r"[^\W\d_]+"


# ----------------------------------------------------------------------------- đọc
def read_doc(path):
    p = pathlib.Path(path)
    if not p.is_file():
        raise OSError(f"không có tệp: {path}")
    if p.suffix.lower() == ".docx":
        with zipfile.ZipFile(p) as z:
            xml = z.read("word/document.xml").decode("utf-8")
        paras = []
        for para in re.findall(r"<w:p[ >].*?</w:p>", xml, re.S):
            para = re.sub(r"<w:tab/>", "\t", para)
            para = re.sub(r"<w:br/>", "\n", para)
            paras.append(html.unescape("".join(re.findall(r"<w:t[^>]*>(.*?)</w:t>", para, re.S))))
        return "\n".join(paras)
    raw = p.read_bytes()
    for enc in ("utf-8-sig", "utf-16"):
        try:
            return raw.decode(enc).replace("\r\n", "\n").replace("\r", "\n")
        except UnicodeError:
            continue
    return raw.decode("cp1258", errors="replace").replace("\r\n", "\n")


def mask(line):
    """Che mã, URL, email bằng ký tự giữ chỗ để không soát nhầm (giữ nguyên độ dài)."""
    for pat in (r"`[^`]*`", r"https?://\S+", r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b", r"\b[\w-]+\.(?:com|vn|net|org|io|edu|gov)(?:\.\w+)?\b",
                r"\]\([^)]*\)"):
        line = re.sub(pat, lambda m: "§" * len(m.group(0)), line)
    return line


def body_lines(text):
    """(số dòng, dòng gốc, dòng đã che); bỏ khối mã và front matter."""
    out, code = [], False
    lines = text.split("\n")
    fm = lines and lines[0].strip() == "---"
    for n, ln in enumerate(lines, 1):
        if fm:
            if n > 1 and ln.strip() == "---":
                fm = False
            continue
        if ln.lstrip().startswith("```"):
            code = not code
            continue
        if code:
            continue
        out.append((n, ln, mask(ln)))
    return out


def load_glossary(path):
    g = {}
    if not path:
        return g
    for ln in read_doc(path).split("\n"):
        ln = ln.strip()
        if not ln or ln.startswith("#") or "<=" not in ln:
            continue
        right, wrongs = ln.split("<=", 1)
        for w in wrongs.split("|"):
            if w.strip():
                g[w.strip()] = right.strip()
    return g


def tone_words(masked):
    """(vị trí, từ, kiểu, chỉ số) cho âm tiết mở oa/ oe/ uy có dấu: 'new' (hoà, thuỷ) hoặc 'old' (hòa, thủy)."""
    res = []
    for m in re.finditer(WORD, masked):
        w = m.group(0)
        lw = unicodedata.normalize("NFC", w.lower())
        if len(lw) != len(w):
            continue
        for style, table in (("new", TONE_NEW), ("old", TONE_OLD)):
            hit = next((k for k, pair in enumerate(table) if lw.endswith(pair)), None)
            if hit is not None:
                if not (hit >= 10 and lw[:-2].endswith("q")):       # "quý": u thuộc phụ âm qu, không tính
                    res.append((m.start(), w, style, hit))
                break
    return res


def swap_tone(word, k, to):
    src, dst = (TONE_OLD, TONE_NEW) if to == "new" else (TONE_NEW, TONE_OLD)
    tail = word[-2:]
    rep = "".join(d.upper() if c.isupper() else d for c, d in zip(tail, dst[k]))
    return word[:-2] + rep


# ----------------------------------------------------------------------------- soát
def check(text, glossary=None):
    issues = []

    def add(n, col, level, code, msg, ctx=""):
        issues.append(dict(line=n, col=col + 1, level=level, code=code, msg=msg, ctx=ctx.strip()[:70]))

    lines = body_lines(text)
    tone = collections.Counter()
    tone_ex = {}
    iy = collections.defaultdict(collections.Counter)
    quotes = collections.Counter()
    dashes = collections.Counter()
    ellip = collections.Counter()
    thou = collections.Counter()
    pct = collections.Counter()
    caps = collections.defaultdict(collections.Counter)
    for n, raw, ln in lines:
        if raw != unicodedata.normalize("NFC", raw):
            add(n, 0, "LỖI", "U01", "dấu tiếng Việt dạng tổ hợp (không phải NFC) - tìm kiếm, sắp xếp, đếm ký tự sẽ sai", raw)
        if re.search(r"[​‌‍﻿­]", raw):
            add(n, 0, "LỖI", "U02", "có ký tự vô hình (zero-width/ soft hyphen) - thường do dán từ web/ PDF", raw)
        if " " in raw:
            add(n, raw.index(" "), "GHI", "U03", "có dấu cách không ngắt (NBSP) - giữ nếu chủ ý (số + đơn vị), bỏ nếu do dán", raw)
        for m in re.finditer(r"(?<=\S) +([,;:!?…]|\.(?!\d))", ln):
            if ln[m.start() - 1] != "§":
                add(n, m.start(), "LỖI", "P01", f"thừa dấu cách trước “{m.group(1)}”", ln[max(0, m.start() - 20):m.end() + 10])
        for m in re.finditer(r"[,;!?](?=[^\W\d_])|(?<=[^\W\d_])[.:](?=[^\W\d_a-z])(?<!\b[A-ZĐ]\.)", ln):
            seg = ln[max(0, m.start() - 6):m.end() + 1]
            if not any(seg.rstrip().endswith(a) or a in seg for a in ABBR_END):
                add(n, m.start(), "LỖI", "P02", f"thiếu dấu cách sau “{m.group(0)}”", ln[max(0, m.start() - 20):m.end() + 12])
        for m in re.finditer(r"(?<=\S) {2,}(?=\S)", ln):
            add(n, m.start(), "LỖI", "P03", "hai dấu cách liền nhau", ln[max(0, m.start() - 15):m.end() + 15])
        if raw != raw.rstrip() and raw.strip() and not raw.endswith("  "):
            add(n, len(raw.rstrip()), "GHI", "P04", "dấu cách thừa cuối dòng")
        for m in re.finditer(r"\( | \)|\[ | \]|“ | ”", ln):
            add(n, m.start(), "LỖI", "P05", "dấu cách thừa bên trong ngoặc/ nháy", ln[max(0, m.start() - 15):m.end() + 15])
        for m in re.finditer(r"([!?,;:])\1+|\.{4,}|,\.|\.,|;\.", ln):
            add(n, m.start(), "CẢNH", "P06", f"dấu câu lặp/ chồng “{m.group(0)}”", ln[max(0, m.start() - 15):m.end() + 15])
        for o, c in (("(", ")"), ("[", "]"), ("“", "”"), ("«", "»")):
            if ln.count(o) != ln.count(c) and not re.match(r"^\s*(\d+|[a-zđ])\)", ln):
                add(n, 0, "CẢNH", "P07", f"ngoặc/ nháy {o}{c} không đủ cặp trong đoạn", ln)
        if ln.count('"') % 2:
            add(n, ln.index('"'), "CẢNH", "P07", 'dấu nháy thẳng " lẻ trong đoạn', ln)
        quotes["thẳng \" \""] += ln.count('"') // 2
        quotes["cong “ ”"] += ln.count("“")
        dashes["gạch nối có cách ( - )"] += len(re.findall(r"(?<=\S) - (?=\S)", ln))
        dashes["gạch ngang ( – )"] += len(re.findall(r"(?<=\S) – (?=\S)", ln))
        dashes["gạch dài ( — )"] += ln.count("—")
        ellip["…"] += ln.count("…")
        ellip["..."] += len(re.findall(r"(?<!\.)\.\.\.(?!\.)", ln))
        for m in re.finditer(r"(?<![\d.,])\d{1,3}([.,])\d{3}(?:\1\d{3})*(?![\d])", ln):
            thou["chấm 1.000" if m.group(1) == "." else "phẩy 1,000"] += 1
        pct["liền 10%"] += len(re.findall(r"\d%", ln))
        pct["cách 10 %"] += len(re.findall(r"\d %", ln))
        low = ln.lower()
        for wrong, right in SPELLING.items():
            for m in re.finditer(r"(?<![^\W\d_])" + re.escape(wrong) + r"(?![^\W\d_])", low):
                add(n, m.start(), "CẢNH", "S01", f"nghi sai chính tả: “{ln[m.start():m.end()]}” → “{right}”", ln[max(0, m.start() - 20):m.end() + 20])
        for wrong, right in (glossary or {}).items():
            for m in re.finditer(r"(?<![^\W\d_])" + re.escape(wrong) + r"(?![^\W\d_])", ln):
                add(n, m.start(), "LỖI", "G01", f"sai bảng thuật ngữ: “{wrong}” → “{right}”", ln[max(0, m.start() - 20):m.end() + 20])
        for m in re.finditer(r"(?<![^\W\d_])(" + WORD + r") \1(?![^\W\d_])", low):
            if m.group(1) in FUNC:
                add(n, m.start(), "LỖI", "D01", f"lặp từ “{m.group(1)} {m.group(1)}”", ln[max(0, m.start() - 20):m.end() + 20])
        for pos, w, style, k in tone_words(ln):
            tone[style] += 1
            tone_ex.setdefault(style, []).append((n, pos, w, k))
        for m in re.finditer(WORD, low):
            w = m.group(0)
            for y, i in IY_PAIRS:
                if w in (y, i) and w not in IY_SKIP:
                    iy[(y, i)][w] += 1
        ws = [(m.start(), m.group(0)) for m in re.finditer(WORD, ln)]
        for (p1, w1), (p2, w2) in zip(ws, ws[1:]):
            if w1[0].isupper() and p2 == p1 + len(w1) + 1 and not w1.isupper() and len(w2) > 1:
                caps[(w1 + " " + w2).lower()][w1 + " " + w2] += 1
        stripped = ln.strip()
        if len(re.findall(WORD, stripped)) > 0 and not stripped.startswith(("#", "|", ">", "-", "*", "+")):
            for sent in re.split(r"(?<=[.!?…])\s+(?=[A-ZÀ-ỸĐ“\"(])", stripped):
                nw = len(re.findall(WORD + r"|\d+", sent))
                if nw > 45:
                    add(n, ln.find(sent[:20]), "GHI", "L01", f"câu dài {nw} chữ - cân nhắc tách", sent)
            for m in re.finditer(r"[.!?] +([^\W\d_])", ln):
                if not m.group(1).islower():
                    continue
                before = ln[max(0, m.start() - 8):m.start() + 1]
                if not any(before.endswith(a) for a in ABBR_END) and not re.search(r"\d\.$|\.\.\.$", before):
                    add(n, m.start(1), "CẢNH", "C01", "chữ đầu câu chưa viết hoa", ln[max(0, m.start() - 15):m.end() + 15])
            letters = re.sub(r"[^A-Za-zÀ-ỹĐđ]", "", stripped)
            if len(letters) > 30 and letters == letters.upper():
                add(n, 0, "GHI", "C02", "cả dòng viết hoa - khó đọc trong thân bài", stripped)

    def mixed(counter, code, what, level="CẢNH"):
        used = {k: v for k, v in counter.items() if v}
        if len(used) >= 2:
            desc = ", ".join(f"{k}: {v}" for k, v in sorted(used.items(), key=lambda x: -x[1]))
            issues.append(dict(line=0, col=0, level=level, code=code, msg=f"không nhất quán {what} ({desc}) - chọn một kiểu", ctx=""))
    mixed(quotes, "K01", "dấu nháy")
    mixed(dashes, "K02", "gạch ngang", "GHI")
    mixed(ellip, "K03", "dấu ba chấm")
    mixed(thou, "K04", "dấu ngăn hàng nghìn (Việt: 1.000; Anh: 1,000)")
    mixed(pct, "K05", "khoảng cách trước %")
    if tone["new"] and tone["old"]:
        minor = "new" if tone["new"] < tone["old"] else "old"
        names = {"new": "kiểu mới (hoà, thuỷ)", "old": "kiểu cũ (hòa, thủy)"}
        issues.append(dict(line=0, col=0, level="CẢNH", code="K06",
                           msg=f"trộn hai kiểu đặt dấu thanh: {names['new']} {tone['new']} lần, {names['old']} {tone['old']} lần - chọn một (fix --tone new|old)", ctx=""))
        for n, pos, w, k in tone_ex[minor][:12]:
            add(n, pos, "CẢNH", "K06", f"“{w}” theo {names[minor]}, khác phần lớn bản thảo")
    for (y, i), c in iy.items():
        if c[y] and c[i]:
            issues.append(dict(line=0, col=0, level="CẢNH", code="K07", msg=f"trộn i/ y: “{y}” {c[y]} lần, “{i}” {c[i]} lần - chọn một", ctx=""))
    for low, forms in caps.items():
        if len(forms) >= 2 and sum(forms.values()) >= 2:
            desc = ", ".join(f"“{k}” {v}" for k, v in forms.most_common(4))
            issues.append(dict(line=0, col=0, level="GHI", code="K08", msg=f"viết hoa không thống nhất: {desc}", ctx=""))
    issues.sort(key=lambda d: (d["line"] == 0, d["line"], d["col"]))
    return issues


def cmd_check(a):
    text = read_doc(a.file)
    iss = check(text, load_glossary(a.glossary))
    if a.json:
        print(json.dumps(iss, ensure_ascii=False, indent=1))
    else:
        for d in iss:
            where = f"{d['line']}:{d['col']}" if d["line"] else "toàn văn"
            print(f"[{d['level']:<4}] {where:<9} {d['code']} {d['msg']}" + (f"\n             … {d['ctx']} …" if d["ctx"] else ""))
        n = collections.Counter(d["level"] for d in iss)
        print(f"\n{n['LỖI']} lỗi, {n['CẢNH']} cảnh báo, {n['GHI']} ghi chú. Lỗi cơ học sửa được bằng lệnh fix; "
              "cảnh báo chính tả và nhất quán cần người quyết.")
    bad = any(d["level"] == "LỖI" for d in iss) or (a.fail_on == "warn" and any(d["level"] == "CẢNH" for d in iss))
    return 1 if bad else 0


# ----------------------------------------------------------------------------- sửa
def curly(s):
    out, open_ = [], True
    for i, ch in enumerate(s):
        if ch == '"':
            prev = s[i - 1] if i else " "
            open_ = prev.isspace() or prev in "([{-–—"
            out.append("“" if open_ else "”")
        else:
            out.append(ch)
    return "".join(out)


def fix_line(raw, a, glossary, counts):
    def sub(pat, rep, s, key, flags=0):
        s2, k = re.subn(pat, rep, s, flags=flags)
        counts[key] += k
        return s2
    s = unicodedata.normalize("NFC", raw)
    counts["chuẩn NFC"] += s != raw
    s = sub(r"[​‌‍﻿­]", "", s, "ký tự vô hình")
    hold = []

    def keep(m):
        hold.append(m.group(0))
        return f"\u0000{len(hold) - 1}\u0000"
    for pat in (r"`[^`]*`", r"https?://\S+", r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b", r"\]\([^)]*\)"):
        s = re.sub(pat, keep, s)
    lead = re.match(r"^\s*", s).group(0)
    body = s[len(lead):]
    trail2 = body.endswith("  ") and bool(body.strip())           # ngắt dòng kiểu Markdown
    body = body.rstrip()
    body = sub(r"(?<=\S) +([,;:!?…])", r"\1", body, "cách trước dấu câu")
    body = sub(r"(?<=[^\W\d_]) +\.(?=\s|$)", ".", body, "cách trước dấu câu")
    body = sub(r"([,;!?])(?=[^\W\d_])", r"\1 ", body, "cách sau dấu câu")
    # "hàng.Mỗi" -> "hàng. Mỗi": chỉ khi chữ thường + chấm + chữ hoa (không đụng số, viết tắt, tên miền)
    n0 = len(body)
    body = re.sub(r"([^\W\d_]{2})\.([^\W\d_])(?=[^\W\d_])",
                  lambda m: m.group(1) + ". " + m.group(2) if m.group(1).islower() and m.group(2).isupper() else m.group(0), body)
    counts["cách sau dấu câu"] += len(body) - n0
    body = sub(r"(?<=\S) {2,}(?=\S)", " ", body, "dấu cách đôi")
    body = sub(r"\( +", "(", body, "cách trong ngoặc")
    body = sub(r" +\)", ")", body, "cách trong ngoặc")
    if a.ellipsis == "char":
        body = sub(r"(?<!\.)\.\.\.(?!\.)", "…", body, "dấu ba chấm")
    elif a.ellipsis == "dots":
        body = sub("…", "...", body, "dấu ba chấm")
    if a.quotes == "curly" and '"' in body:
        counts["dấu nháy"] += body.count('"')
        body = curly(body)
    elif a.quotes == "straight":
        body = sub("[“”]", '"', body, "dấu nháy")
    if a.tone:
        for pos, w, style, k in sorted(tone_words(body), reverse=True):
            if style != a.tone:
                body = body[:pos] + swap_tone(w, k, a.tone) + body[pos + len(w):]
                counts["kiểu đặt dấu thanh"] += 1
    for wrong, right in glossary.items():
        body = sub(r"(?<![^\W\d_])" + re.escape(wrong) + r"(?![^\W\d_])", right, body, "thuật ngữ")
    if a.spelling:
        for wrong, right in SPELLING.items():
            def rep(m, right=right):
                return right[0].upper() + right[1:] if m.group(0)[0].isupper() else right
            body = sub(r"(?<![^\W\d_])" + re.escape(wrong) + r"(?![^\W\d_])", rep, body, "chính tả", re.I)
    s = lead + body + ("  " if trail2 else "")
    return re.sub(r"\u0000(\d+)\u0000", lambda m: hold[int(m.group(1))], s)


def cmd_fix(a):
    text = read_doc(a.file)
    glossary = load_glossary(a.glossary)
    counts = collections.Counter()
    out, code, lines = [], False, text.split("\n")
    fm = lines and lines[0].strip() == "---"
    for n, ln in enumerate(lines):
        if fm:
            out.append(ln)
            if n > 0 and ln.strip() == "---":
                fm = False
            continue
        if ln.lstrip().startswith("```"):
            code = not code
            out.append(ln)
            continue
        out.append(ln if code else fix_line(ln, a, glossary, counts))
    pathlib.Path(a.out).write_text("\n".join(out), encoding="utf-8")
    total = sum(counts.values())
    print(f"Sửa {total} chỗ -> {a.out}")
    for k, v in counts.most_common():
        if v:
            print(f"  {k}: {v}")
    left = [d for d in check("\n".join(out), glossary) if d["level"] != "GHI"]
    print(f"Còn {len(left)} mục cần người xem (chạy check trên tệp mới). So sánh hai bản: diff {a.file} {a.out} --out thay-doi.html")
    if pathlib.Path(a.file).suffix.lower() == ".docx":
        print("LƯU Ý: nguồn .docx - tệp ra chỉ có chữ, mất định dạng. Dùng kết quả để sửa lại trong Word (Track Changes).")
    return 0


# ----------------------------------------------------------------------------- so sánh
def toks(s):
    return re.findall(r"\s+|[^\W_]+|[^\w\s]|_", s)


def word_diff(a, b):
    ta, tb = toks(a), toks(b)
    out, nd, ni = [], 0, 0
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, ta, tb, autojunk=False).get_opcodes():
        x, y = html.escape("".join(ta[i1:i2])), html.escape("".join(tb[j1:j2]))
        if op == "equal":
            out.append(x)
        else:
            if x:
                out.append(f"<del>{x}</del>")
                nd += sum(1 for t in ta[i1:i2] if t.strip())
            if y:
                out.append(f"<ins>{y}</ins>")
                ni += sum(1 for t in tb[j1:j2] if t.strip())
    return "".join(out), nd, ni


def cmd_diff(a):
    A, B = read_doc(a.old).split("\n"), read_doc(a.new).split("\n")
    rows, nd, ni, changed = [], 0, 0, 0
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes():
        if op == "equal":
            rows += [f"<p>{html.escape(x) or '&nbsp;'}</p>" for x in A[i1:i2]]
            continue
        changed += max(i2 - i1, j2 - j1)
        if op == "replace" and i2 - i1 == j2 - j1:
            for x, y in zip(A[i1:i2], B[j1:j2]):
                h, d, i = word_diff(x, y)
                nd, ni = nd + d, ni + i
                rows.append(f'<p class="chg">{h}</p>')
        else:
            for x in A[i1:i2]:
                nd += len(re.findall(r"\S+", x))
                rows.append(f'<p class="chg"><del>{html.escape(x) or "¶"}</del></p>')
            for y in B[j1:j2]:
                ni += len(re.findall(r"\S+", y))
                rows.append(f'<p class="chg"><ins>{html.escape(y) or "¶"}</ins></p>')
    words = sum(len(re.findall(r"\S+", x)) for x in A) or 1
    doc = f"""<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Thay đổi biên tập</title><style>
body{{font:17px/1.65 Georgia,"Times New Roman",serif;max-width:760px;margin:40px auto;padding:0 20px;color:#1c1c1a;background:#fbfaf6}}
header{{font:14px/1.5 system-ui,Segoe UI,Arial,sans-serif;border-bottom:1px solid #d8d4c8;padding-bottom:12px;margin-bottom:24px;color:#555}}
p{{margin:0 0 .7em;white-space:pre-wrap}}p.chg{{border-left:3px solid #c9a227;padding-left:12px;margin-left:-15px}}
del{{color:#a52a1a;background:#fbe4df;text-decoration:line-through}}ins{{color:#11603a;background:#dff3e6;text-decoration:none}}
</style><header><b>{html.escape(pathlib.Path(a.old).name)} → {html.escape(pathlib.Path(a.new).name)}</b><br>
{changed} đoạn thay đổi · bỏ {nd} từ/ dấu · thêm {ni} từ/ dấu · khoảng {min(100, (nd + ni) / 2 / words * 100):.1f}% số từ</header>
{''.join(rows)}</html>"""
    pathlib.Path(a.out).write_text(doc, encoding="utf-8")
    print(f"{changed} đoạn thay đổi, bỏ {nd}, thêm {ni} (từ/ dấu), ~{min(100, (nd + ni) / 2 / words * 100):.1f}% số từ -> {a.out}")
    return 0


# ----------------------------------------------------------------------------- quy ước, thống kê
def cmd_stylesheet(a):
    text = read_doc(a.file)
    iss = check(text)
    lines = body_lines(text)
    body = "\n".join(m for _, _, m in lines)
    q = "cong “ ”" if body.count("“") >= body.count('"') // 2 and body.count("“") else 'thẳng " "' if '"' in body else "(chưa dùng)"
    el = "…" if body.count("…") >= len(re.findall(r"\.\.\.", body)) and "…" in body else "..." if "..." in body else "(chưa dùng)"
    tones = collections.Counter(s for _, _, s, _ in tone_words(body))
    tone = "(chưa gặp)" if not tones else ("kiểu mới: hoà, thuỷ" if tones["new"] >= tones["old"] else "kiểu cũ: hòa, thủy")
    thou = "chấm (1.000)" if len(re.findall(r"\d\.\d{3}\b", body)) >= len(re.findall(r"\d,\d{3}\b", body)) else "phẩy (1,000)"
    names = collections.Counter()
    for ln in body.splitlines():
        run, prev_end, at_start = [], None, False

        def flush():
            # một chữ viết hoa đứng đầu câu không tính là tên riêng; từ hai chữ trở lên thì tính
            if len(run) >= 2 or (len(run) == 1 and len(run[0]) > 2 and not at_start):
                names[" ".join(run)] += 1

        for m in list(re.finditer(WORD, ln)) + [None]:
            w = m.group(0) if m else ""
            adjacent = m is not None and prev_end is not None and ln[prev_end:m.start()] == " "
            cap = m is not None and w[0].isupper() and not w.isupper()
            if cap and run and adjacent:
                run.append(w)
            else:
                flush()
                run = []
                if cap:
                    before = ln[:m.start()].rstrip()
                    at_start = not before or before[-1] in ".!?…:#>-*“\"("
                    run = [w]
            prev_end = m.end() if m else None
    abbr = collections.Counter(re.findall(r"\b[A-ZĐ]{2,6}\b", body))
    foreign = collections.Counter(w.lower() for w in re.findall(r"\b[a-z]{4,}\b", body)
                                  if re.search(r"[fjwz]|tion$|ing$|ment$|[^aeiouy]{4}", w))
    out = [f"# Bảng quy ước biên tập - {pathlib.Path(a.file).name}", "",
           "Rút tự động từ bản thảo: là **hiện trạng**, người biên tập xem và chốt từng dòng rồi áp cho cả bản thảo.", "",
           "## Quy ước chung", "", "| Mục | Hiện trạng trong bản thảo | Chốt |", "|---|---|---|",
           f"| Dấu nháy | {q} | |", f"| Dấu ba chấm | {el} | |", f"| Đặt dấu thanh (oa, oe, uy) | {tone} | |",
           f"| Ngăn hàng nghìn | {thou} | |", "| i/ y (kỹ - kĩ, lý - lí) | xem mục không nhất quán | |",
           "| Viết hoa tên tổ chức, chức danh | | |", "| Ngày tháng, giờ | | |", "| Đơn vị, tiền tệ | | |", "| Xưng hô, ngôi kể | | |", "",
           "## Chỗ đang không nhất quán", ""]
    k = [d for d in iss if d["code"].startswith("K") and d["line"] == 0]
    out += [f"- {d['msg']}" for d in k] or ["- (không phát hiện)"]
    out += ["", "## Tên riêng và cụm viết hoa (kiểm chính tả từng tên với nguồn gốc)", "", "| Tên | Số lần | Ghi chú |", "|---|---|---|"]
    out += [f"| {n} | {c} | |" for n, c in names.most_common(40) if c >= 1]
    out += ["", "## Chữ viết tắt (lần đầu xuất hiện phải viết đủ)", "", "| Viết tắt | Số lần | Viết đủ |", "|---|---|---|"]
    out += [f"| {n} | {c} | |" for n, c in abbr.most_common(30)]
    out += ["", "## Từ nước ngoài (giữ nguyên, dịch, hay phiên âm?)", "", "| Từ | Số lần | Cách xử lý |", "|---|---|---|"]
    out += [f"| {n} | {c} | |" for n, c in foreign.most_common(30)]
    pathlib.Path(a.out).write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"Bảng quy ước -> {a.out}: {len(names)} tên/ cụm viết hoa, {len(abbr)} chữ viết tắt, {len(foreign)} từ nước ngoài, {len(k)} chỗ không nhất quán")
    return 0


def cmd_stats(a):
    text = read_doc(a.file)
    body = "\n".join(m for _, _, m in body_lines(text))
    words = re.findall(WORD + r"|\d+", body)
    paras = [p for p in re.split(r"\n\s*\n", body) if re.search(WORD, p)]
    sents = [s for s in re.split(r"(?<=[.!?…])\s+", re.sub(r"\s+", " ", body)) if re.search(WORD, s)]
    lens = sorted((len(re.findall(WORD + r"|\d+", s)), s) for s in sents)
    n = len(words)
    print(f"{n} chữ (âm tiết) · {len(sents)} câu · {len(paras)} đoạn · {len(body)} ký tự")
    print(f"Thời gian đọc thầm ~{max(1, round(n / 250))} phút (250 chữ/ phút); đọc thành tiếng ~{max(1, round(n / 160))} phút (160 chữ/ phút)")
    if lens:
        avg = sum(l for l, _ in lens) / len(lens)
        print(f"Độ dài câu: trung bình {avg:.0f} chữ, trung vị {lens[len(lens) // 2][0]}, dài nhất {lens[-1][0]}; "
              f"{sum(l > 35 for l, _ in lens)} câu trên 35 chữ")
        for l, s in lens[-3:][::-1]:
            if l > 35:
                print(f"  {l} chữ: {s[:90]}…")
    common = collections.Counter(w.lower() for w in words if len(w) > 1)
    print("Chữ dùng nhiều nhất: " + ", ".join(f"{w} ({c})" for w, c in common.most_common(12)))
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("check"); p.add_argument("file"); p.add_argument("--glossary"); p.add_argument("--json", action="store_true")
    p.add_argument("--fail-on", choices=("error", "warn"), default="error"); p.set_defaults(fn=cmd_check)
    p = sub.add_parser("fix"); p.add_argument("file"); p.add_argument("--out", required=True); p.add_argument("--glossary")
    p.add_argument("--tone", choices=("new", "old")); p.add_argument("--quotes", choices=("curly", "straight"))
    p.add_argument("--ellipsis", choices=("char", "dots")); p.add_argument("--spelling", action="store_true",
                                                                          help="sửa luôn các cặp chính tả trong danh sách (xem lại bằng diff)")
    p.set_defaults(fn=cmd_fix)
    p = sub.add_parser("diff"); p.add_argument("old"); p.add_argument("new"); p.add_argument("--out", required=True); p.set_defaults(fn=cmd_diff)
    p = sub.add_parser("stylesheet"); p.add_argument("file"); p.add_argument("--out", required=True); p.set_defaults(fn=cmd_stylesheet)
    p = sub.add_parser("stats"); p.add_argument("file"); p.set_defaults(fn=cmd_stats)
    a = ap.parse_args()
    try:
        sys.exit(a.fn(a))
    except (OSError, ValueError, KeyError, zipfile.BadZipFile) as e:
        print(f"Lỗi: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
