#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""subkit.py - soát, sửa, đổi định dạng, dời giờ và đốt phụ đề (SRT / VTT / ASS), có luật cho tiếng Việt.
Thư viện chuẩn Python. `burn` cần ffmpeg (có libass) trong PATH.

  py subkit.py lint  sub.srt [--profile tv|social|burst] [--json] [--fail-on error|warn]
  py subkit.py fix   sub.srt --out sub.fixed.srt [--profile ...] [--no-extend]
        # chuẩn hoá dấu - khoảng trắng, ngắt dòng theo ngữ nghĩa Việt, tách cue quá dài, giãn cue quá ngắn
  py subkit.py stats sub.srt
  py subkit.py convert sub.srt --out sub.vtt|sub.ass|sub.txt [--preset youtube|box|reels|burst] [--res 1920x1080] [--karaoke] [--bom]
  py subkit.py retime sub.srt --out out.srt [--offset -1.5 | --fps 23.976:25 | --sync 0:01:10=0:01:12.4 --sync 1:20:00=1:20:03]
  py subkit.py draft kich-ban.txt --out draft.srt [--start 0] [--cps 15]
        # chia kịch bản chữ thành cue đúng chuẩn, giờ ước lượng theo tốc độ đọc (CHỈ là bản nháp để căn giờ lại)
  py subkit.py burn video.mp4 sub.srt --out out.mp4 [--preset reels] [--karaoke] [--preview 5.0]
        # đốt phụ đề vào video bằng libass; --preview chỉ xuất 1 khung PNG để xem trước

Mã thoát: 1 nếu có LỖI (hoặc có CẢNH BÁO khi --fail-on warn).
Ngưỡng là quy ước phổ biến (kiểu Netflix/BBC); quy định riêng của nền tảng giao hàng luôn thắng.
"""
import argparse
import html
import json
import math
import os
import pathlib
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import unicodedata

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

ROOT = pathlib.Path(__file__).resolve().parent.parent

# ----------------------------------------------------------------------------- hồ sơ ngưỡng
PROFILES = {
    # 16:9 xem trên TV / YouTube / web
    "tv": dict(max_chars=42, max_lines=2, cps=17.0, min_dur=0.83, max_dur=7.0, gap=0.08),
    # 9:16 dọc (Reels, TikTok, Shorts): dòng ngắn vì khung hẹp, người xem lướt nhanh
    "social": dict(max_chars=26, max_lines=2, cps=20.0, min_dur=0.7, max_dur=5.0, gap=0.04),
    # chữ nhảy từng cụm 1-3 từ (kiểu clip ngắn)
    "burst": dict(max_chars=16, max_lines=1, cps=24.0, min_dur=0.35, max_dur=2.5, gap=0.0),
}

# Từ không nên đứng CUỐI dòng (đòi từ sau để trọn nghĩa)
NO_END = set("""và của là để với những các một cho trong như nhưng mà thì vì nếu khi từ ở tại trên dưới về theo bằng
đã đang sẽ rất không chưa cũng vẫn còn hay hoặc rồi sau trước bởi do nên mỗi mọi cả đều chỉ mới vừa sắp phải được bị
tôi anh chị em ông bà cô chú bạn họ nó chúng mình ta
and or the a an of to in on at for with but""".split())
# Từ không nên đứng ĐẦU dòng (hư từ cuối câu, bổ nghĩa cho từ trước)
NO_START = set("nhé nhỉ nha nhá ạ à ư hả đấy đâu này kia ấy thôi luôn lắm quá nữa cơ vậy thế".split())
# Ngắt TRƯỚC các liên từ này là chỗ tự nhiên
CONJ = set("và nhưng mà để nếu khi vì thì hoặc nên rồi sau and but or".split())

# Từ ghép/ cụm hay gặp không nên bị ngắt dòng ở giữa. Tiếng Việt viết cách từng âm tiết nên máy không tự biết
# "chia sẻ" là một từ - danh sách này chỉ là phần phổ biến; thêm tên riêng, thương hiệu, thuật ngữ bằng --keep.
KEEP_BUILTIN = """chia sẻ|phụ đề|sản phẩm|thương hiệu|công ty|khách hàng|thiết kế|kinh nghiệm|nguyên tắc|chuyên gia|người dùng|
doanh nghiệp|thông tin|hình ảnh|âm thanh|bài hát|đất nước|thành phố|việt nam|hà nội|hồ chí minh|thị trường|cuộc sống|
gia đình|công việc|học sinh|sinh viên|giáo viên|bác sĩ|quốc gia|quốc tế|xã hội|phát triển|hoạt động|chương trình|dự án|
kết quả|vấn đề|câu hỏi|cảm ơn|xin chào|tạm biệt|hy vọng|bắt đầu|kết thúc|tiếp tục|quan trọng|đơn giản|cần thiết|
chính xác|thành công|thất bại|hạnh phúc|tình yêu|thời gian|không gian|màu sắc|chất lượng|giá trị|tiêu chuẩn|hệ thống|
ứng dụng|điện thoại|máy tính|mạng xã hội|trí tuệ nhân tạo|tốc độ|dung lượng|tài khoản|mật khẩu|thanh toán|đặt hàng|
giao hàng|khuyến mãi|giảm giá|miễn phí|hướng dẫn|bài học|kiến thức|kỹ năng|mục tiêu|kế hoạch|hợp đồng|đối tác""".replace("\n", "")
KEEP = set()


def load_keep(path=None):
    items = KEEP_BUILTIN.split("|")
    if path:
        items += [l.strip() for l in read_text(path).splitlines() if l.strip() and not l.startswith("#")]
    KEEP.clear()
    for it in items:
        toks = tuple(t for t in re.split(r"\s+", it.strip().lower()) if t)
        if len(toks) >= 2:
            KEEP.add(toks)


def splits_keep(words, k):
    """Ngắt tại k có cắt ngang một cụm trong KEEP không."""
    for phrase in KEEP:
        n = len(phrase)
        for j in range(1, n):
            if k - j < 0 or k + n - j > len(words):
                continue
            if tuple(bare(w) for w in words[k - j:k + n - j]) == phrase:
                return True
    return False


TAG_RE = re.compile(r"<[^>]+>|\{\\[^}]*\}")


# ----------------------------------------------------------------------------- thời gian
def parse_time(s):
    """'00:01:02,500' | '01:02.5' | '1:02:03' | '75.5' -> ms"""
    s = s.strip().replace(",", ".")
    parts = s.split(":")
    try:
        nums = [float(p) for p in parts]
    except ValueError:
        raise ValueError(f"giờ không hợp lệ: {s!r}")
    sec = 0.0
    for n in nums:
        sec = sec * 60 + n
    return int(round(sec * 1000))


def fmt_time(ms, sep=","):
    ms = max(0, int(round(ms)))
    h, r = divmod(ms, 3600000)
    m, r = divmod(r, 60000)
    s, r = divmod(r, 1000)
    return f"{h:02d}:{m:02d}:{s:02d}{sep}{r:03d}"


def fmt_ass_time(ms):
    cs = max(0, int(round(ms / 10)))
    h, r = divmod(cs, 360000)
    m, r = divmod(r, 6000)
    s, c = divmod(r, 100)
    return f"{h}:{m:02d}:{s:02d}.{c:02d}"


# ----------------------------------------------------------------------------- cue
class Cue:
    __slots__ = ("start", "end", "text")

    def __init__(self, start, end, text):
        self.start, self.end, self.text = start, end, text

    @property
    def dur(self):
        return (self.end - self.start) / 1000.0


def vis(text):
    """Chữ nhìn thấy: bỏ thẻ, chuẩn NFC."""
    return unicodedata.normalize("NFC", TAG_RE.sub("", text))


def clen(text):
    return len(vis(text).replace("\n", ""))


def wlen(w):
    return len(vis(w))


def line_len(words):
    return sum(wlen(w) for w in words) + max(0, len(words) - 1)


# ----------------------------------------------------------------------------- đọc
TIME_RE = re.compile(r"((?:\d+:)?\d{1,2}:\d{2}[,.]\d{1,3})\s*-->\s*((?:\d+:)?\d{1,2}:\d{2}[,.]\d{1,3})")


def read_text(path):
    raw = pathlib.Path(path).read_bytes()
    for enc in ("utf-8-sig", "utf-16"):
        try:
            return raw.decode(enc)
        except UnicodeError:
            continue
    return raw.decode("cp1258", errors="replace")


def parse_srt_vtt(text, vtt=False):
    text = text.replace("\r\n", "\n").replace("\r", "\n").lstrip("\ufeff")
    cues = []
    for block in re.split(r"\n\s*\n", text):
        lines = block.split("\n")
        if vtt and lines and re.match(r"^(WEBVTT|NOTE|STYLE|REGION)", lines[0].strip()):
            continue
        ti = next((i for i, l in enumerate(lines) if TIME_RE.search(l)), None)
        if ti is None:
            continue
        m = TIME_RE.search(lines[ti])
        body = "\n".join(lines[ti + 1:]).strip("\n")
        if vtt:
            body = re.sub(r"<\d{1,2}:\d{2}[:.\d]*>", "", body)                  # mốc giờ trong chữ
            body = re.sub(r"</?(?:c|v|lang|ruby|rt)[^>]*>", "", body)
            body = html.unescape(body)
        cues.append(Cue(parse_time(m.group(1)), parse_time(m.group(2)), body))
    return cues


def parse_ass(text):
    cues, fields = [], None
    for ln in text.replace("\r\n", "\n").split("\n"):
        if ln.startswith("Format:") and "Text" in ln and fields is None:
            fields = [f.strip() for f in ln[7:].split(",")]
        elif ln.startswith("Dialogue:"):
            f = fields or ["Layer", "Start", "End", "Style", "Name", "MarginL", "MarginR", "MarginV", "Effect", "Text"]
            parts = ln[9:].lstrip().split(",", len(f) - 1)
            if len(parts) < len(f):
                continue
            d = dict(zip(f, parts))
            t = re.sub(r"\{[^}]*\}", "", d["Text"]).replace("\\N", "\n").replace("\\n", "\n").replace("\\h", " ")
            cues.append(Cue(parse_time(d["Start"]), parse_time(d["End"]), t))
    cues.sort(key=lambda c: c.start)
    return cues


def read_cues(path):
    ext = pathlib.Path(path).suffix.lower()
    text = read_text(path)
    if ext == ".vtt":
        return parse_srt_vtt(text, vtt=True)
    if ext in (".ass", ".ssa"):
        return parse_ass(text)
    return parse_srt_vtt(text)


# ----------------------------------------------------------------------------- ghi
def write_out(path, text, bom=False, crlf=False):
    if crlf:
        text = text.replace("\n", "\r\n")
    with open(path, "w", encoding="utf-8-sig" if bom else "utf-8", newline="") as f:
        f.write(text)


def to_srt(cues):
    return "".join(f"{i}\n{fmt_time(c.start)} --> {fmt_time(c.end)}\n{c.text}\n\n" for i, c in enumerate(cues, 1))


def to_vtt(cues):
    return "WEBVTT\n\n" + "".join(
        f"{i}\n{fmt_time(c.start, '.')} --> {fmt_time(c.end, '.')}\n{c.text}\n\n" for i, c in enumerate(cues, 1))


def to_txt(cues):
    return "\n".join(vis(c.text).replace("\n", " ") for c in cues) + "\n"


STYLE_PRESETS = {
    "youtube": dict(font="Arial", size_pct=4.6, bold=True, color="#FFFFFF", highlight="#FFD400",
                    outline_color="#000000", outline_pct=7, shadow=0, box=False, box_color="#000000",
                    box_opacity=0.65, position="bottom", margin_v_pct=6, max_width_pct=88, uppercase=False),
    "box": dict(font="Arial", size_pct=4.2, bold=True, color="#FFFFFF", highlight="#FFD400",
                outline_color="#000000", outline_pct=0, shadow=0, box=True, box_color="#000000",
                box_opacity=0.65, position="bottom", margin_v_pct=7, max_width_pct=86, uppercase=False),
    "reels": dict(font="Arial", size_pct=3.4, bold=True, color="#FFFFFF", highlight="#FFD400",
                  outline_color="#000000", outline_pct=10, shadow=0, box=False, box_color="#000000",
                  box_opacity=0.65, position="bottom", margin_v_pct=21, max_width_pct=84, uppercase=False),
    "burst": dict(font="Arial", size_pct=5.2, bold=True, color="#FFFFFF", highlight="#FFD400",
                  outline_color="#000000", outline_pct=12, shadow=0, box=False, box_color="#000000",
                  box_opacity=0.65, position="middle", margin_v_pct=0, max_width_pct=86, uppercase=False),
}
GLYPH_W = 0.50      # bề ngang trung bình một ký tự / cỡ chữ (Arial đậm, chữ Việt thường; đo thực tế ~0,46) - chỉ ước lượng


def ass_color(hexcolor, opacity=1.0):
    h = hexcolor.lstrip("#")
    r, g, b = h[0:2], h[2:4], h[4:6]
    a = 255 - round(max(0.0, min(1.0, opacity)) * 255)
    return f"&H{a:02X}{b}{g}{r}".upper()


def load_style(preset, style_file=None):
    st = dict(STYLE_PRESETS[preset])
    if style_file:
        data = json.loads(read_text(style_file))
        if data.get("preset") in STYLE_PRESETS:
            st = dict(STYLE_PRESETS[data["preset"]])
        st.update({k: v for k, v in data.items() if k != "preset"})
    return st


def ass_text(c, style, karaoke):
    t = c.text
    if style.get("uppercase"):
        t = t.upper()
    if karaoke:
        lines = vis(t).split("\n")
        dur_cs = max(1, int(round((c.end - c.start) / 10)))
        words = [(li, w) for li, l in enumerate(lines) for w in l.split(" ") if w]
        wts = [len(w) + 1 for _, w in words]
        tot, out, used, cur_line = sum(wts), [], 0, 0
        for i, ((li, w), wt) in enumerate(zip(words, wts)):
            k = dur_cs - used if i == len(words) - 1 else int(round(dur_cs * wt / tot))
            used += k
            if li != cur_line:
                out.append("\\N")
                cur_line = li
            out.append("{\\k%d}%s%s" % (k, w, " " if i < len(words) - 1 and words[i + 1][0] == li else ""))
        return "".join(out)
    t = t.replace("{", "(").replace("}", ")")
    t = re.sub(r"<i>", r"{\\i1}", t)
    t = re.sub(r"</i>", r"{\\i0}", t)
    t = re.sub(r"<b>", r"{\\b1}", t)
    t = re.sub(r"</b>", r"{\\b0}", t)
    t = re.sub(r"<u>", r"{\\u1}", t)
    t = re.sub(r"</u>", r"{\\u0}", t)
    t = re.sub(r"<[^>]+>", "", t)
    return t.replace("\n", "\\N")


def to_ass(cues, style, W, H, karaoke=False):
    fs = round(H * style["size_pct"] / 100)
    align = {"bottom": 2, "middle": 5, "top": 8}[style["position"]]
    mv = round(H * style["margin_v_pct"] / 100)
    mlr = round(W * (100 - style["max_width_pct"]) / 200)
    if style["box"]:
        border, outline = 3, round(fs * 0.22, 1)
        o_col = ass_color(style["box_color"], style["box_opacity"])
    else:
        border, outline = 1, round(fs * style["outline_pct"] / 100, 1)
        o_col = ass_color(style["outline_color"])
    p_col, s_col = ass_color(style["color"]), ass_color(style["highlight"])
    if karaoke:      # \k: chữ chưa đọc = SecondaryColour, đã đọc = PrimaryColour
        p_col, s_col = s_col, p_col
    bold = -1 if style["bold"] else 0
    head = (
        "[Script Info]\nScriptType: v4.00+\nWrapStyle: 2\nScaledBorderAndShadow: yes\n"
        f"PlayResX: {W}\nPlayResY: {H}\n\n[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
        "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, "
        "MarginR, MarginV, Encoding\n"
        f"Style: Default,{style['font']},{fs},{p_col},{s_col},{o_col},&H80000000,{bold},0,0,0,100,100,0,0,"
        f"{border},{outline},{style['shadow']},{align},{mlr},{mlr},{mv},163\n\n"
        "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    ev = "".join(f"Dialogue: 0,{fmt_ass_time(c.start)},{fmt_ass_time(c.end)},Default,,0,0,0,,{ass_text(c, style, karaoke)}\n"
                 for c in cues)
    return head + ev


# ----------------------------------------------------------------------------- chuẩn hoá chữ
def tidy(flat):
    t = unicodedata.normalize("NFC", flat).replace("\u00a0", " ")
    t = re.sub(r"[ \t]+", " ", t).strip()
    t = re.sub(r"\s+([,;:!?])", r"\1", t)                 # bỏ cách trước , ; : ! ?
    t = re.sub(r"([,;!?])(?=[^\W\d_])", r"\1 ", t)         # thêm cách sau dấu khi liền chữ
    return t


def bare(w):
    return vis(w).strip(".,;:!?…\"'“”‘’()[]").lower()


def break_penalty(words, k):
    """Điểm phạt khi ngắt giữa words[k-1] và words[k]; thấp = ngắt tốt."""
    l, r = words[:k], words[k:]
    pen = abs(line_len(l) - line_len(r)) * 1.0
    lw, rw = vis(l[-1]), vis(r[0])
    if lw[-1:] in ",;:":
        pen -= 10
    elif lw[-1:] in ".!?…" or lw.endswith("..."):
        pen -= 16
    punct_end = lw[-1:] in ",;:.!?…"
    if not punct_end and bare(lw) in NO_END:
        pen += 30
    if bare(rw) in NO_START:
        pen += 30
    if re.search(r"\d$", lw) and not punct_end:
        pen += 14                       # số + đơn vị: "5 | triệu"
    if lw[:1].isupper() and rw[:1].isupper() and not punct_end and len(l) > 1:
        pen += 12                       # tên riêng nhiều chữ: "Nguyễn | Văn"
    if bare(rw) in CONJ:
        pen -= 6
    if not punct_end and splits_keep(words, k):
        pen += 40                       # từ ghép/ tên riêng: "chia | sẻ"
    return pen


def fit(words, mc, ml):
    """Xếp words vào <= ml dòng, mỗi dòng <= mc; trả list dòng hoặc None."""
    if line_len(words) <= mc:
        return [" ".join(words)]
    if ml < 2:
        return None
    best = None
    for k in range(1, len(words)):
        if line_len(words[:k]) <= mc and line_len(words[k:]) <= mc:
            p = break_penalty(words, k)
            if best is None or p < best[0]:
                best = (p, k)
    return None if best is None else [" ".join(words[:best[1]]), " ".join(words[best[1]:])]


def split_words(words, mc, ml):
    """Chia words thành các nhóm, mỗi nhóm vừa trong 1 cue."""
    if fit(words, mc, ml) is not None or len(words) < 2:
        return [words]
    cap, best = mc * ml, None
    for k in range(1, len(words)):
        l, r = words[:k], words[k:]
        over = max(0, line_len(l) - cap) + max(0, line_len(r) - cap)
        score = break_penalty(words, k) + over * 3
        if best is None or score < best[0]:
            best = (score, k)
    k = best[1]
    return split_words(words[:k], mc, ml) + split_words(words[k:], mc, ml)


def is_dialogue(lines):
    return len(lines) >= 2 and all(re.match(r"^\s*[-–—]\s?", l) for l in lines)


def has_speaker_dash(lines):
    """Cue 2 dòng mà có dòng bắt đầu bằng gạch: là lượt thoại, không được gộp dòng."""
    return len(lines) >= 2 and any(re.match(r"^\s*[-–—]\s?", l) for l in lines)


def reflow(cues, P):
    mc, ml, gap = P["max_chars"], P["max_lines"], int(P["gap"] * 1000)
    out = []
    for c in cues:
        lines = [l for l in c.text.split("\n") if l.strip()]
        if not lines:
            continue
        if has_speaker_dash(lines):                                 # đối thoại 2 người: giữ nguyên dòng
            out.append(Cue(c.start, c.end, "\n".join(tidy(l) for l in lines)))
            continue
        words = tidy(" ".join(lines)).split(" ")
        groups = split_words(words, mc, ml)
        weights = [max(1, line_len(g)) for g in groups]
        total, cum, d = sum(weights), 0, c.end - c.start
        for gi, (g, w) in enumerate(zip(groups, weights)):
            s = c.start + round(d * cum / total)
            e = c.start + round(d * (cum + w) / total)
            if gi < len(groups) - 1 and e - s > gap * 3:
                e -= gap
            cum += w
            text = "\n".join(fit(g, mc, ml) or [" ".join(g)])
            out.append(Cue(s, e, text))
    return out


def fix_timing(cues, P, extend=True):
    cues.sort(key=lambda c: c.start)
    gap = int(P["gap"] * 1000)
    for i, c in enumerate(cues):
        nxt = cues[i + 1] if i + 1 < len(cues) else None
        if nxt and c.end > nxt.start - gap and nxt.start - gap > c.start:
            c.end = nxt.start - gap                                  # hết chồng, đủ khe
        if extend:
            need = max(P["min_dur"], clen(c.text) / P["cps"]) * 1000
            if c.end - c.start < need:
                limit = (nxt.start - gap) if nxt else c.start + need
                c.end = max(c.end, min(c.start + need, limit))
    return cues


# ----------------------------------------------------------------------------- soát
def lint(cues, P):
    mc, ml = P["max_chars"], P["max_lines"]
    issues = []

    def add(i, level, code, msg):
        issues.append(dict(cue=i + 1, time=fmt_time(cues[i].start), level=level, code=code, msg=msg))

    ellipsis_forms = set()
    for i, c in enumerate(cues):
        raw, plain = c.text, vis(c.text)
        lines = plain.split("\n")
        flat = " ".join(lines)
        if c.end <= c.start:
            add(i, "ERROR", "E01", f"giờ kết thúc ({fmt_time(c.end)}) không sau giờ bắt đầu")
        if not plain.strip():
            add(i, "ERROR", "E03", "cue rỗng")
            continue
        if i + 1 < len(cues):
            n = cues[i + 1]
            if c.end > n.start:
                add(i, "ERROR", "E02", f"chồng lên cue kế tiếp {(c.end - n.start)} ms")
            elif 0 <= n.start - c.end < P["gap"] * 1000 - 1:
                add(i, "WARN", "W05", f"khe tới cue kế chỉ {n.start - c.end} ms (cần >= {int(P['gap'] * 1000)} ms)")
        if len(lines) > ml:
            add(i, "ERROR", "E04", f"{len(lines)} dòng, tối đa {ml}")
        for ln in lines:
            if len(ln) > mc:
                add(i, "WARN", "W01", f"dòng dài {len(ln)} > {mc} ký tự: “{ln[:30]}…”")
        if c.end > c.start:
            cps = clen(c.text) / c.dur
            need = clen(c.text) / P["cps"]
            if cps > P["cps"] + 6:
                add(i, "ERROR", "E05", f"tốc độ đọc {cps:.1f} ký tự/giây (giới hạn {P['cps']:g}) - không kịp đọc; "
                                       f"cần >= {need:.1f}s, đang {c.dur:.1f}s, hoặc rút còn <= {int(P['cps'] * c.dur)} ký tự")
            elif cps > P["cps"]:
                add(i, "WARN", "W02", f"tốc độ đọc {cps:.1f} ký tự/giây (giới hạn {P['cps']:g}); cần >= {need:.1f}s")
            if c.dur < P["min_dur"]:
                add(i, "WARN", "W03", f"hiện {c.dur:.2f}s, ngắn hơn tối thiểu {P['min_dur']:g}s")
            if c.dur > P["max_dur"]:
                add(i, "WARN", "W04", f"hiện {c.dur:.2f}s, dài hơn tối đa {P['max_dur']:g}s - cân nhắc tách")
        if len(lines) == 2 and not is_dialogue(lines):
            w1, w2 = lines[0].split(), lines[1].split()
            if w1 and w2:
                if bare(w1[-1]) in NO_END and w1[-1][-1:] not in ",;:.!?…":
                    add(i, "WARN", "W06", f"dòng 1 kết thúc bằng “{w1[-1]}” (từ đòi từ sau) - ngắt chỗ khác")
                if bare(w2[0]) in NO_START:
                    add(i, "WARN", "W06", f"dòng 2 bắt đầu bằng “{w2[0]}” (hư từ cuối câu) - ngắt chỗ khác")
            if w1 and w2 and splits_keep(w1 + w2, len(w1)):
                add(i, "WARN", "W11", f"ngắt dòng giữa từ ghép/ cụm giữ liền “{w1[-1]} | {w2[0]}”")
            if len(flat) <= mc:
                add(i, "WARN", "W07", f"2 dòng nhưng gộp lại chỉ {len(flat)} ký tự, vừa 1 dòng")
        if is_dialogue(lines) is False and len(lines) >= 2 and sum(bool(re.match(r"^\s*[-–—]", l)) for l in lines) == 1:
            add(i, "WARN", "W10", "chỉ một dòng có gạch đối thoại")
        if raw != unicodedata.normalize("NFC", raw):
            add(i, "WARN", "W08", "dấu tiếng Việt ở dạng tổ hợp (không phải NFC) - dễ vỡ dấu/ đo sai độ dài; chạy fix")
        if re.search(r"[ \t]{2,}|^[ \t]|[ \t]$|[ \t]\n|\n[ \t]", raw):
            add(i, "WARN", "W09", "thừa khoảng trắng (đôi/ đầu/ cuối dòng)")
        if re.search(r"\s[,;:!?]", flat) or re.search(r"[,;!?][^\W\d_]", flat):
            add(i, "WARN", "W09", "khoảng trắng quanh dấu câu: không cách trước , ; : ! ? và có cách sau")
        if re.search(r"\b\d{1,3}(,\d{3})+\b", flat):
            add(i, "INFO", "I01", "số kiểu Anh (1,250,000)? Việt dùng 1.250.000 và 3,5")
        letters = re.sub(r"[^A-Za-zÀ-ỹ]", "", flat)
        if len(letters) >= 12 and letters == letters.upper():
            add(i, "INFO", "I02", "cả cue viết hoa - khó đọc, chỉ dùng khi chủ ý")
        if "…" in flat:
            ellipsis_forms.add("…")
        if "..." in flat:
            ellipsis_forms.add("...")
    if len(ellipsis_forms) == 2:
        issues.append(dict(cue=0, time="", level="INFO", code="I03", msg="trộn “…” và “...” - chọn một kiểu"))
    issues.sort(key=lambda d: (d["cue"], d["code"]))
    return issues


def cmd_lint(a):
    P = profile_from(a)
    cues = read_cues(a.file)
    if not cues:
        print("Không đọc được cue nào - kiểm tra định dạng/ mã hoá tệp.")
        return 1
    iss = lint(cues, P)
    if a.json:
        print(json.dumps(iss, ensure_ascii=False, indent=2))
    else:
        for d in iss:
            tag = {"ERROR": "LỖI ", "WARN": "CẢNH", "INFO": "GHI "}[d["level"]]
            where = f"#{d['cue']:<4} {d['time']}" if d["cue"] else "toàn tệp         "
            print(f"[{tag}] {where} {d['code']} {d['msg']}")
        n = {k: sum(d["level"] == k for d in iss) for k in ("ERROR", "WARN", "INFO")}
        print(f"\n{len(cues)} cue | hồ sơ {a.profile} ({P['max_chars']} ký tự x {P['max_lines']} dòng, "
              f"{P['cps']:g} cps) | {n['ERROR']} lỗi, {n['WARN']} cảnh báo, {n['INFO']} ghi chú")
    bad = any(d["level"] == "ERROR" for d in iss) or (a.fail_on == "warn" and any(d["level"] == "WARN" for d in iss))
    return 1 if bad else 0


def cmd_fix(a):
    P = profile_from(a)
    cues = read_cues(a.file)
    before = len(cues)
    cues = fix_timing(reflow(cues, P), P, extend=not a.no_extend)
    out = a.out or str(pathlib.Path(a.file).with_suffix("")) + ".fixed" + pathlib.Path(a.file).suffix
    write_cues(out, cues, a)
    left = [d for d in lint(cues, P) if d["level"] != "INFO"]
    print(f"{before} cue -> {len(cues)} cue, ghi {out}")
    if left:
        print(f"Còn {len(left)} mục cần người xem (thường là thiếu thời gian hiển thị - phải căn lại giờ hoặc rút chữ):")
        for d in left[:25]:
            print(f"  #{d['cue']:<4} {d['time']} {d['code']} {d['msg']}")
    else:
        print("Không còn cảnh báo.")
    return 0


def cmd_stats(a):
    P = profile_from(a)
    cues = read_cues(a.file)
    if not cues:
        print("Không đọc được cue nào.")
        return 1
    cps = [clen(c.text) / c.dur for c in cues if c.dur > 0]
    chars = [clen(c.text) for c in cues]
    longest = max((len(l) for c in cues for l in vis(c.text).split("\n")), default=0)
    span = (cues[-1].end - cues[0].start) / 1000
    shown = sum(c.dur for c in cues)
    q = sorted(cps)
    p90 = q[min(len(q) - 1, int(len(q) * 0.9))]
    over = sum(x > P["cps"] for x in cps)
    print(f"Số cue: {len(cues)}   Khoảng: {fmt_time(cues[0].start)} -> {fmt_time(cues[-1].end)} ({span / 60:.1f} phút)")
    print(f"Thời gian có chữ: {shown / span * 100:.0f}% khoảng phủ   Tổng ký tự: {sum(chars)}")
    print(f"Tốc độ đọc (ký tự/giây): trung bình {statistics.mean(cps):.1f}, trung vị {statistics.median(cps):.1f}, "
          f"P90 {p90:.1f}, lớn nhất {max(cps):.1f}   Quá {P['cps']:g}: {over} cue ({over / len(cues) * 100:.0f}%)")
    print(f"Thời lượng cue: ngắn nhất {min(c.dur for c in cues):.2f}s, dài nhất {max(c.dur for c in cues):.2f}s")
    nl = [c.text.count("\n") for c in cues]
    print(f"Dòng dài nhất: {longest} ký tự   1 dòng: {nl.count(0)}   2 dòng: {nl.count(1)}   "
          f"từ 3 dòng: {sum(n >= 2 for n in nl)}")
    return 0


# ----------------------------------------------------------------------------- convert / retime / draft
def write_cues(path, cues, a):
    ext = pathlib.Path(path).suffix.lower()
    bom = getattr(a, "bom", False)
    if ext == ".vtt":
        write_out(path, to_vtt(cues), bom)
    elif ext in (".ass", ".ssa"):
        W, H = (int(x) for x in getattr(a, "res", "1920x1080").lower().split("x"))
        st = load_style(getattr(a, "preset", "youtube"), getattr(a, "style", None))
        write_out(path, to_ass(cues, st, W, H, getattr(a, "karaoke", False)), bom)
    elif ext == ".txt":
        write_out(path, to_txt(cues), bom)
    else:
        write_out(path, to_srt(cues), bom, crlf=True)


def cmd_convert(a):
    cues = read_cues(a.file)
    if not cues:
        print("Không đọc được cue nào.")
        return 1
    write_cues(a.out, cues, a)
    print(f"{len(cues)} cue -> {a.out}")
    return 0


def cmd_retime(a):
    if a.sync:
        if len(a.sync) != 2:
            print("--sync cần đúng 2 điểm: --sync cũ=mới --sync cũ=mới")
            return 1
        (o1, n1), (o2, n2) = [tuple(parse_time(x) for x in s.split("=")) for s in a.sync]
        if o1 == o2:
            print("Hai điểm --sync trùng giờ cũ")
            return 1
        k = (n2 - n1) / (o2 - o1)
        b = n1 - k * o1
    elif a.fps:
        f_from, f_to = (float(x) for x in a.fps.split(":"))
        k, b = f_from / f_to, 0.0
    else:
        k, b = 1.0, a.offset * 1000
        if a.offset == 0:
            print("Cần --offset, --fps hoặc --sync")
            return 1
    if a.offset and (a.sync or a.fps):
        b += a.offset * 1000
    cues = read_cues(a.file)
    for c in cues:
        c.start, c.end = max(0, round(c.start * k + b)), max(0, round(c.end * k + b))
    write_cues(a.out, cues, a)
    print(f"{len(cues)} cue, t' = {k:.6f}·t {b / 1000:+.3f}s -> {a.out}")
    return 0


def cmd_draft(a):
    P = profile_from(a)
    raw = read_text(a.file).replace("\r\n", "\n")
    paras = [p for p in re.split(r"\n\s*\n|\n", raw) if p.strip()]
    cues, t = [], int(a.start * 1000)
    cps = P["cps"] if a.cps else min(P["cps"], 15.0)
    for p in paras:
        for g in split_words(tidy(p).split(" "), P["max_chars"], P["max_lines"]):
            text = "\n".join(fit(g, P["max_chars"], P["max_lines"]) or [" ".join(g)])
            d = max(P["min_dur"], clen(text) / cps)
            cues.append(Cue(t, t + int(d * 1000), text))
            t += int(d * 1000) + max(int(P["gap"] * 1000), int(a.pause * 1000))
    write_cues(a.out, cues, a)
    print(f"{len(cues)} cue, tổng {fmt_time(t)} -> {a.out}\nGIỜ CHỈ LÀ ƯỚC LƯỢNG theo tốc độ đọc {cps:g} cps - "
          "phải căn lại theo tiếng thật (retime --sync, hoặc căn tay trong phần mềm dựng).")
    return 0


# ----------------------------------------------------------------------------- burn
def probe_size(video):
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        return None
    r = subprocess.run([ffprobe, "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                        "-of", "csv=p=0", video], capture_output=True, text=True)
    try:
        w, h = r.stdout.strip().split(",")[:2]
        return int(w), int(h)
    except ValueError:
        return None


def cmd_burn(a):
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        print("Không tìm thấy ffmpeg trong PATH")
        return 1
    size = probe_size(a.video) or (1920, 1080)
    W, H = size
    cues = read_cues(a.subs)
    if not cues:
        print("Không đọc được cue nào.")
        return 1
    style = load_style(a.preset, a.style)
    fs = H * style["size_pct"] / 100
    avail = W * style["max_width_pct"] / 100
    wide = [(i + 1, l) for i, c in enumerate(cues) for l in vis(c.text).split("\n")
            if len(l) * fs * GLYPH_W > avail]
    if wide:
        print(f"CẢNH BÁO: {len(wide)} dòng có thể tràn bề ngang khung {W}x{H} (ước lượng); ví dụ cue #{wide[0][0]}: "
              f"“{wide[0][1][:36]}”. Giảm size_pct hoặc ngắt dòng ngắn hơn (--profile social).")
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        write_out(tmp / "sub.ass", to_ass(cues, style, W, H, a.karaoke))
        vf = "subtitles=sub.ass"
        if a.fontsdir:
            (tmp / "fonts").mkdir()
            for f in pathlib.Path(a.fontsdir).glob("*"):
                if f.suffix.lower() in (".ttf", ".otf"):
                    shutil.copy(f, tmp / "fonts" / f.name)
            vf += ":fontsdir=fonts"
        out = os.path.abspath(a.out)
        cmd = [ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-i", os.path.abspath(a.video), "-vf", vf]
        if a.preview is not None:
            cmd += ["-ss", str(a.preview), "-frames:v", "1", out]
        else:
            cmd += ["-c:v", "libx264", "-crf", str(a.crf), "-preset", "medium", "-pix_fmt", "yuv420p",
                    "-c:a", "copy", out]
        r = subprocess.run(cmd, cwd=tmp, capture_output=True, text=True)
        if r.returncode:
            print("ffmpeg lỗi:\n" + r.stderr.strip())
            return 1
    print(f"Đã ghi {a.out} ({W}x{H}, preset {a.preset}{', karaoke' if a.karaoke else ''})")
    return 0


# ----------------------------------------------------------------------------- CLI
def profile_from(a):
    P = dict(PROFILES[getattr(a, "profile", "tv")])
    for k in ("max_chars", "max_lines", "cps", "min_dur", "max_dur", "gap"):
        v = getattr(a, k, None)
        if v is not None:
            P[k] = v
    return P


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def prof(p):
        p.add_argument("--profile", choices=list(PROFILES), default="tv")
        p.add_argument("--max-chars", dest="max_chars", type=int)
        p.add_argument("--max-lines", dest="max_lines", type=int, choices=(1, 2))
        p.add_argument("--cps", type=float)
        p.add_argument("--min-dur", dest="min_dur", type=float)
        p.add_argument("--max-dur", dest="max_dur", type=float)
        p.add_argument("--gap", type=float)
        p.add_argument("--keep", help="tệp .txt, mỗi dòng một từ ghép/ tên riêng không được ngắt giữa chừng")

    def fmtopts(p):
        p.add_argument("--preset", choices=list(STYLE_PRESETS), default="youtube")
        p.add_argument("--style", help="JSON ghi đè kiểu chữ (xem assets/style.example.json)")
        p.add_argument("--res", default="1920x1080", help="PlayRes cho .ass, ví dụ 1080x1920")
        p.add_argument("--karaoke", action="store_true", help="ASS: tô sáng từng từ (thời điểm từng từ là ước lượng)")
        p.add_argument("--bom", action="store_true", help="ghi UTF-8 có BOM (một số phần mềm cũ cần)")

    p = sub.add_parser("lint"); p.add_argument("file"); prof(p)
    p.add_argument("--json", action="store_true"); p.add_argument("--fail-on", choices=("error", "warn"), default="error")
    p.set_defaults(fn=cmd_lint)
    p = sub.add_parser("fix"); p.add_argument("file"); p.add_argument("--out"); prof(p); fmtopts(p)
    p.add_argument("--no-extend", action="store_true", help="không kéo dài cue ngắn/ nhanh"); p.set_defaults(fn=cmd_fix)
    p = sub.add_parser("stats"); p.add_argument("file"); prof(p); p.set_defaults(fn=cmd_stats)
    p = sub.add_parser("convert"); p.add_argument("file"); p.add_argument("--out", required=True); fmtopts(p)
    p.set_defaults(fn=cmd_convert)
    p = sub.add_parser("retime"); p.add_argument("file"); p.add_argument("--out", required=True)
    p.add_argument("--offset", type=float, default=0.0, help="giây, âm = sớm hơn")
    p.add_argument("--fps", help="A:B - phụ đề làm cho video A fps, đang dùng cho video B fps (vd 23.976:25)")
    p.add_argument("--sync", action="append", help="cũ=mới, đúng 2 lần: kéo giãn tuyến tính qua 2 điểm")
    fmtopts(p); p.set_defaults(fn=cmd_retime)
    p = sub.add_parser("draft"); p.add_argument("file"); p.add_argument("--out", required=True); prof(p); fmtopts(p)
    p.add_argument("--start", type=float, default=0.0)
    p.add_argument("--pause", type=float, default=0.15, help="khe giữa các cue (giây)"); p.set_defaults(fn=cmd_draft)
    p = sub.add_parser("burn"); p.add_argument("video"); p.add_argument("subs"); p.add_argument("--out", required=True)
    p.add_argument("--preset", choices=list(STYLE_PRESETS), default="youtube"); p.add_argument("--style")
    p.add_argument("--karaoke", action="store_true"); p.add_argument("--fontsdir")
    p.add_argument("--preview", type=float, help="chỉ xuất 1 khung PNG tại giây này"); p.add_argument("--crf", type=int, default=18)
    p.set_defaults(fn=cmd_burn)

    a = ap.parse_args()
    try:
        load_keep(getattr(a, "keep", None))
        sys.exit(a.fn(a))
    except (OSError, ValueError, KeyError) as e:
        print(f"Lỗi: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
