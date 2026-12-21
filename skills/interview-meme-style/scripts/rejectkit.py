#!/usr/bin/env python3
"""rejectkit.py - dựng video "phỏng vấn - bị REJECTED" dọc 9:16 từ một spec.

Mỗi vòng: câu hỏi chữ vàng (từ khoá đỏ) trên khung bo góc -> khoảng lặng ngượng
-> cắt zoom vào người trả lời -> chữ bật nghiêng ở câu chốt -> khung thu nhỏ lên trên
-> dấu REJECTED đóng xuống + nhạc -> chữ chạy (credit) từ dưới lên. Hết vòng cắt thẳng sang vòng sau.

    python rejectkit.py check spec.json
    python rejectkit.py sheet spec.json --out xem.jpg
    python rejectkit.py build spec.json --out video.mp4 [--draft]
    python rejectkit.py capcut spec.json --dir capcut --name "Ten du an"   # clip từng vòng + spec cho capkit
    python rejectkit.py words clip.mp4 [clip2.mp4 ...]     # mốc từng từ (cần faster-whisper)

Cần: Python 3.9+, Pillow, numpy, ffmpeg/ffprobe trong PATH.
Số đo bố cục lấy từ clip mẫu, xem ../references/style.md.
"""
import argparse
import json
import math
import os
import pathlib
import random
import shutil
import subprocess
import sys
import tempfile
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

HERE = pathlib.Path(__file__).resolve().parent
FONT_DIR = HERE.parent / "assets" / "fonts"

W, H = 1080, 1920
# Số đo từ clip mẫu (1080x1920): khung lớn và khung sau khi thu nhỏ.
CARD_BIG = (50, 313, 980, 960)      # x, y, w, h
CARD_SMALL = (182, 237, 716, 720)
RADIUS = 0.22                        # bán kính bo góc / chiều rộng khung
SHRINK_BEFORE = 0.6                  # khung bắt đầu thu nhỏ trước khi hết lời (giây)
SHRINK_AFTER = 0.27                  # ... và thu xong sau khi hết lời
STAMP_AFTER = 0.33                   # dấu đóng xuống sau khi hết lời
TAIL = 2.4                           # thời gian chữ chạy sau dấu
POP_HOLD = 0.6                       # chữ bật hiện ít nhất chừng này rồi khung mới thu nhỏ (chữ tắt lúc thu)
STAMP_SCALE = [(0, 2.8), (0.16, 1.0), (0.51, 0.93)]   # dấu: to gấp 2,8, đập xuống, lún nhẹ
CREDIT_START_Y = 1454
CREDIT_SPEED = 300                   # px/giây
CREDIT_FADE = (1060, 1160)           # chữ chạy mờ dần khi lên gần khung

# Font gần nhất với clip mẫu (so từng chữ, xem references/style.md). Đều là OFL, đủ dấu tiếng Việt.
DEFAULT_FONTS = {
    "question": ["ShantellSans[BNCE,INFM,SPAC,wght].ttf", "Itim-Regular.ttf", "Mali-SemiBold.ttf"],
    "pop": ["ShantellSans[BNCE,INFM,SPAC,wght].ttf", "Mali-Bold.ttf"],
    "credits": ["Texturina[opsz,wght].ttf", "OldStandard-Regular.ttf", "Lora-Regular.ttf"],
    "stamp": ["AlfaSlabOne-Regular.ttf", "BlackOpsOne-Regular.ttf", "Anton-Regular.ttf"],
}
# Trục của font biến thiên (chỉ áp nếu font có trục đó). Ghi đè bằng "font_axes" trong spec.
DEFAULT_AXES = {
    "question": {"wght": 620, "INFM": 100, "BNCE": 40, "SPAC": 0},
    "pop": {"wght": 760, "INFM": 100, "BNCE": 30, "SPAC": 0},
    "credits": {"opsz": 12, "wght": 340},
    "stamp": {},
}
AXIS_TAGS = {"weight": "wght", "informality": "INFM", "bounce": "BNCE", "spacing": "SPAC",
             "optical size": "opsz", "optical_size": "opsz", "width": "wdth", "slant": "slnt"}
SYSTEM_FALLBACK = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                   "C:/Windows/Fonts/arialbd.ttf", "/Library/Fonts/Arial Bold.ttf"]

YELLOW = (255, 238, 0)
RED = (230, 20, 28)
STAMP_RED = (200, 16, 36)
CREDIT_COLOR = (222, 222, 222)


# ---------------------------------------------------------------- spec

def load_spec(path):
    path = pathlib.Path(path).resolve()
    spec = json.loads(path.read_text(encoding="utf-8"))
    spec["_dir"] = path.parent
    return spec


def rel(spec, p):
    if p is None:
        return None
    q = pathlib.Path(p)
    return q if q.is_absolute() else (spec["_dir"] / q)


def find_font(spec, role, warn=None):
    want = (spec.get("fonts") or {}).get(role)
    cands = []
    if want:
        cands.append(rel(spec, want))
    for name in DEFAULT_FONTS[role]:
        cands += [FONT_DIR / name, spec["_dir"] / name, spec["_dir"] / "fonts" / name]
    for c in cands:
        if c and pathlib.Path(c).exists():
            return str(c)
    if warn is not None:
        warn.append(f"font '{role}': không thấy {DEFAULT_FONTS[role][0]} (xem assets/fonts/DOC-TOI.txt), dùng font hệ thống")
    for c in SYSTEM_FALLBACK:
        if os.path.exists(c):
            return c
    return None


def font(path, size):
    """path là đường dẫn, hoặc (đường dẫn, {trục: giá trị}) cho font biến thiên."""
    axes = {}
    if isinstance(path, tuple):
        path, axes = path
    if path is None:
        return ImageFont.load_default()
    f = ImageFont.truetype(path, size)
    if axes:
        try:
            vals = []
            for a in f.get_variation_axes():
                name = a.get("name", b"")
                name = name.decode() if isinstance(name, bytes) else str(name)
                tag = AXIS_TAGS.get(name.lower(), name)
                v = axes.get(tag, a.get("default"))
                vals.append(min(max(v, a["minimum"]), a["maximum"]))
            f.set_variation_by_axes(vals)
        except (OSError, AttributeError):
            pass                      # font tĩnh
    return f


def probe(src):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height:format=duration", "-of", "json", str(src)],
                         capture_output=True, text=True)
    d = json.loads(out.stdout or "{}")
    st = (d.get("streams") or [{}])[0]
    return st.get("width"), st.get("height"), float((d.get("format") or {}).get("duration", 0))


def timing(r):
    """Mốc của một vòng, tính theo giây kể từ đầu vòng."""
    t_in = float(r.get("in", 0))
    end = float(r["end"]) - t_in
    shrink0 = end - float(r.get("shrink_before", SHRINK_BEFORE))
    if r.get("pop") and r["pop"].get("at") is not None:
        # clip mẫu: chữ bật tắt đúng lúc khung bắt đầu thu nhỏ; chữ chốt rơi vào từ cuối thì lùi thu nhỏ lại
        shrink0 = max(shrink0, float(r["pop"]["at"]) - t_in + float(r.get("pop_hold", POP_HOLD)))
    shrink1 = shrink0 + SHRINK_BEFORE + SHRINK_AFTER
    stamp = shrink0 + SHRINK_BEFORE + STAMP_AFTER
    total = stamp + float(r.get("tail", TAIL))
    punch = float(r["punch"]) - t_in if r.get("punch") is not None else None
    q_until = float(r.get("q_until", r.get("punch", r["end"]))) - t_in
    return dict(t_in=t_in, end=end, shrink0=shrink0, shrink1=shrink1, stamp=stamp,
                total=total, punch=punch, q_until=q_until)


def check(spec, quiet=False):
    errs, warns = [], []
    for role in DEFAULT_FONTS:
        find_font(spec, role, warns)
    if not spec.get("credits"):
        warns.append("không có 'credits' (đoạn chữ chạy)")
    if spec.get("sting") and not rel(spec, spec["sting"]).exists():
        errs.append(f"không thấy tệp nhạc sting: {spec['sting']}")
    if spec.get("intro") and not rel(spec, spec["intro"]).exists():
        errs.append(f"không thấy tệp nhạc intro: {spec['intro']}")
    if not spec.get("sting"):
        warns.append("chưa có 'sting' (nhạc lúc đóng dấu): dùng tiếng tổng hợp tạm, thay bằng âm thanh thịnh hành trước khi đăng")
    rounds = spec.get("rounds") or []
    if not rounds:
        errs.append("spec không có 'rounds'")
    total = 0
    for i, r in enumerate(rounds, 1):
        tag = f"vòng {i}"
        src = rel(spec, r.get("src"))
        if not src or not src.exists():
            errs.append(f"{tag}: không thấy src {r.get('src')}")
            continue
        w, h, dur = probe(src)
        if w and h and abs(w / h - 9 / 16) > 0.02:
            warns.append(f"{tag}: nguồn {w}x{h} không phải dọc 9:16, khung vuông sẽ cắt theo 'frame_y'")
        if "end" not in r:
            errs.append(f"{tag}: thiếu 'end' (giây hết lời trả lời, theo giờ của clip gốc)")
            continue
        tm = timing(r)
        if tm["end"] <= 0 or tm["t_in"] + tm["end"] > dur + 0.05:
            errs.append(f"{tag}: 'end' {r['end']} ngoài clip (dài {dur:.2f}s)")
        if tm["punch"] is not None and not (0 < tm["punch"] < tm["end"]):
            errs.append(f"{tag}: 'punch' phải nằm giữa 'in' và 'end'")
        if tm["q_until"] < 1.0:
            warns.append(f"{tag}: câu hỏi hiện {tm['q_until']:.1f}s, dưới 1 giây khó đọc")
        q = r.get("question", "")
        if not q:
            warns.append(f"{tag}: không có 'question'")
        elif "*" not in q:
            warns.append(f"{tag}: câu hỏi chưa đánh dấu *từ khoá* đỏ")
        elif q.count("*") % 2:
            errs.append(f"{tag}: dấu * trong câu hỏi bị lẻ")
        if len(q.replace("*", "").split()) > 16:
            warns.append(f"{tag}: câu hỏi dài hơn 16 tiếng, nên rút gọn (tối đa 2-3 dòng)")
        pop = r.get("pop")
        if pop:
            at = float(pop["at"]) - tm["t_in"]
            if not (0 <= at < tm["stamp"]):
                errs.append(f"{tag}: chữ bật ({pop['text']}) lúc {pop['at']} nằm ngoài vòng")
            elif tm["shrink0"] > tm["end"] - float(r.get("shrink_before", SHRINK_BEFORE)) + 0.01:
                late = tm["shrink0"] - (tm["end"] - float(r.get("shrink_before", SHRINK_BEFORE)))
                warns.append(f"{tag}: chữ bật ({pop['text']}) rơi vào từ cuối, khung thu nhỏ lùi {late:.2f}s để chữ hiện đủ {POP_HOLD}s")
            if len(pop["text"]) > 18:
                warns.append(f"{tag}: chữ bật '{pop['text']}' dài, nên 1-3 tiếng")
        else:
            warns.append(f"{tag}: không có chữ bật 'pop' ở câu chốt")
        src_left = dur - (tm["t_in"] + tm["end"])
        if src_left < tm["stamp"] - tm["end"]:
            warns.append(f"{tag}: clip hết trước lúc đóng dấu, tiếng nói bị cắt sớm")
        if src_left < tm["total"] - tm["end"]:
            warns.append(f"{tag}: clip chỉ còn {src_left:.1f}s sau câu trả lời, đoạn cuối sẽ đứng hình")
        total += tm["total"]
    if not quiet:
        for e in errs:
            print("❌", e)
        for w_ in warns:
            print("⚠️ ", w_)
        print(f"Tổng {len(rounds)} vòng, khoảng {total:.1f} giây." + (" OK." if not errs else ""))
    return errs, warns, total


# ---------------------------------------------------------------- vẽ

def rich_tokens(text):
    """'Theo anh *6 múi* không' -> [(từ, đỏ?)]"""
    out, red = [], False
    for part_i, part in enumerate(text.split("*")):
        red = part_i % 2 == 1
        for w in part.split():
            out.append((w, red))
    return out


def text_w(f, s):
    return f.getlength(s)


def render_question(text, fpath, card_w, card_h, size=60):
    toks = rich_tokens(text)
    max_w = card_w - 2 * 60
    while True:
        f = font(fpath, size)
        lines, cur, cw = [], [], 0
        space = text_w(f, " ")
        for w, red in toks:
            ww = text_w(f, w)
            if cur and cw + space + ww > max_w:
                lines.append(cur)
                cur, cw = [], 0
            cw = cw + (space if cur else 0) + ww
            cur.append((w, red, ww))
        if cur:
            lines.append(cur)
        if len(lines) <= 2 or size <= 46:      # clip mẫu luôn 2 dòng; thu chữ trước khi để 3 dòng
            break
        size -= 4
    lh = int(size * 1.22)
    layer = Image.new("RGBA", (card_w, card_h), (0, 0, 0, 0))
    shadow = Image.new("RGBA", (card_w, card_h), (0, 0, 0, 0))
    d, ds = ImageDraw.Draw(layer), ImageDraw.Draw(shadow)
    block_h = lh * len(lines)
    y0 = int(card_h * 0.80) - block_h // 2       # khối chữ ở 1/5 dưới của khung
    space = text_w(f, " ")
    block_w = max(sum(ww for _, _, ww in ln) + space * (len(ln) - 1) for ln in lines)
    x0 = int((card_w - block_w) / 2)             # dòng căn trái, cả khối nằm giữa khung (như clip mẫu)
    for li, line in enumerate(lines):
        x, y = x0, y0 + li * lh
        for w, red, ww in line:
            col = RED if red else YELLOW
            ds.text((x + 3, y + 5), w, font=f, fill=(0, 0, 0, 200), stroke_width=3, stroke_fill=(0, 0, 0, 200))
            d.text((x, y), w, font=f, fill=col + (255,), stroke_width=2, stroke_fill=(40, 20, 0, 230))
            x += ww + text_w(f, " ")
    shadow = shadow.filter(ImageFilter.GaussianBlur(5))
    return Image.alpha_composite(shadow, layer)


def render_pop(text, fpath, size=104, angle=-20):
    f = font(fpath, size)
    tw = int(text_w(f, text)) + 40
    th = int(size * 1.6)
    img = Image.new("RGBA", (tw + 20, th + 20), (0, 0, 0, 0))
    sh = img.copy()
    ImageDraw.Draw(sh).text((24, 22), text, font=f, fill=(0, 0, 0, 170))
    sh = sh.filter(ImageFilter.GaussianBlur(4))
    ImageDraw.Draw(img).text((20, 14), text, font=f, fill=YELLOW + (255,))   # clip mẫu: không viền, chỉ bóng
    img = Image.alpha_composite(sh, img)
    return img.rotate(angle, resample=Image.BICUBIC, expand=True)   # dương = nghiêng lên bên phải


def stamp_text_px(text, fpath, width):
    """Cỡ chữ (px) của chữ trong dấu rộng `width` px, để đặt chữ CapCut khớp viền."""
    f = font(fpath, 160)
    bw = text_w(f, text) + 2 * 44 + 2 * 16
    return 160 * width / bw


def render_stamp(text, fpath, width=600, angle=24, seed=7, with_text=True):
    """Dấu cao su đỏ: viền đôi bo góc + chữ, ăn mòn ngẫu nhiên."""
    size = 160
    f = font(fpath, size)
    tw = text_w(f, text)
    bb = f.getbbox(text)
    th = bb[3] - bb[1]
    pad_x, pad_y = 44, 30
    bw, bh = int(tw + 2 * pad_x), int(th + 2 * pad_y)
    m = 16
    img = Image.new("L", (bw + 2 * m, bh + 2 * m), 0)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((m, m, m + bw, m + bh), radius=10, outline=255, width=16)   # một viền dày như clip mẫu
    if with_text:
        d.text((m + pad_x, m + pad_y - bb[1]), text, font=f, fill=255)
    # ăn mòn kiểu mực dấu
    rng = np.random.default_rng(seed)
    a = np.asarray(img, np.float32) / 255
    noise = rng.random((img.height // 6 + 1, img.width // 6 + 1)).astype(np.float32)
    noise = np.asarray(Image.fromarray((noise * 255).astype(np.uint8)).resize(img.size, Image.BICUBIC), np.float32) / 255
    fine = rng.random(a.shape).astype(np.float32)
    keep = (noise > 0.28).astype(np.float32) * (fine > 0.12)
    a = a * (0.55 + 0.45 * keep)
    a[(noise < 0.18)] *= 0.25
    alpha = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
    out = Image.new("RGBA", img.size, STAMP_RED + (0,))
    out.putalpha(alpha)
    scale = width / out.width
    out = out.resize((width, int(out.height * scale)), Image.LANCZOS)
    return out.rotate(angle, resample=Image.BICUBIC, expand=True)


def credit_rows(lines, fpath):
    """Các dòng credit đã ngắt: (chữ hoặc None, font, bước dòng px, chỉ số dòng gốc)."""
    title_f, body_f = font(fpath, 40), font(fpath, 36)
    rows = []
    for i, ln in enumerate(lines):
        f = title_f if i == 0 else body_f
        if ln.strip() == "":
            rows.append((None, f, 30, i))
            continue
        words, cur = ln.split(), ""
        for w in words:
            t = (cur + " " + w).strip()
            if text_w(f, t) > 1000 and cur:
                rows.append((cur, f, int(f.size * 1.45), i))
                cur = w
            else:
                cur = t
        rows.append((cur, f, int(f.size * 1.45), i))
    return rows


def render_credits(lines, fpath):
    """Chữ chạy kiểu credit cuối phim: căn giữa, chữ có chân, xám sáng."""
    title_f, body_f = font(fpath, 40), font(fpath, 36)
    rows = []
    for i, ln in enumerate(lines):
        f = title_f if i == 0 else body_f
        if ln.strip() == "":
            rows.append((None, f, 30))
            continue
        # tự xuống dòng nếu quá rộng
        words, cur = ln.split(), ""
        for w in words:
            t = (cur + " " + w).strip()
            if text_w(f, t) > 1000 and cur:
                rows.append((cur, f, int(f.size * 1.45)))
                cur = w
            else:
                cur = t
        rows.append((cur, f, int(f.size * 1.45)))
    hgt = sum(r[2] for r in rows) + 20
    img = Image.new("RGBA", (W, hgt), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    y = 0
    for t, f, step in rows:
        if t:
            d.text((W / 2, y), t, font=f, fill=CREDIT_COLOR + (255,), anchor="ma")
        y += step
    return img


_mask_cache = {}


def round_mask(w, h):
    key = (w, h)
    if key not in _mask_cache:
        s = 3
        m = Image.new("L", (w * s, h * s), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, w * s - 1, h * s - 1), radius=int(RADIUS * w * s), fill=255)
        _mask_cache[key] = m.resize((w, h), Image.LANCZOS)
    return _mask_cache[key]


def ease_out(x):
    x = min(max(x, 0), 1)
    return 1 - (1 - x) ** 3


def lerp(a, b, t):
    return a + (b - a) * t


# ---------------------------------------------------------------- dựng khung

class Round:
    def __init__(self, spec, r, fonts, fps, draft=False):
        self.r, self.fps, self.draft = r, fps, draft
        self.src = rel(spec, r["src"])
        self.tm = timing(r)
        self.sw, self.sh, self.dur = probe(self.src)
        bx, by, bw, bh = CARD_BIG
        self.q_img = render_question(r.get("question", ""), fonts["question"], bw, bh) if r.get("question") else None
        pop = r.get("pop")
        self.pop = None
        if pop:
            size = int(pop.get("size", 104))
            img = render_pop(pop["text"], fonts["pop"], size, float(pop.get("angle", 26)))
            while img.width > 0.86 * bw and size > 60:      # chữ dài: thu lại cho khỏi tràn khung
                size -= 6
                img = render_pop(pop["text"], fonts["pop"], size, float(pop.get("angle", 26)))
            pop["_size"] = size
            self.pop = (img, float(pop["at"]) - self.tm["t_in"], float(pop.get("x", 0.5)), float(pop.get("y", 0.72)))
        self.stamp = render_stamp(spec.get("stamp_text", "REJECTED"), fonts["stamp"],
                                  width=int(r.get("stamp_width", 500)), angle=float(r.get("stamp_angle", 27)),
                                  seed=len(str(r.get("src"))))
        self.stamp_frame = render_stamp(spec.get("stamp_text", "REJECTED"), fonts["stamp"],
                                        width=int(r.get("stamp_width", 500)), angle=float(r.get("stamp_angle", 27)),
                                        seed=len(str(r.get("src"))), with_text=False)
        self.stamp_pos = r.get("stamp_pos", [0.47, 0.74])   # tâm dấu, theo khung nhỏ

    # vùng cắt nguồn cho khung (tỉ lệ khung lớn)
    def crop_box(self, t):
        sw, sh = self.sw, self.sh
        aspect = CARD_BIG[2] / CARD_BIG[3]
        cw = sw
        ch = cw / aspect
        top = float(self.r.get("frame_y", 0.30)) * sh
        top = min(max(0, top), sh - ch)
        box = [0, top, cw, top + ch]
        if self.tm["punch"] is not None and t >= self.tm["punch"]:
            z = float(self.r.get("zoom", 1.4))
            fx, fy = self.r.get("face", [0.65, 0.42])
            pw, ph = cw / z, ch / z
            cx = fx * sw
            cy = fy * sh + ph * 0.12          # mặt nằm hơi trên giữa khung
            x0 = min(max(0, cx - pw / 2), sw - pw)
            y0 = min(max(0, cy - ph / 2), sh - ph)
            box = [x0, y0, x0 + pw, y0 + ph]
        return tuple(int(round(v)) for v in box)

    def card_rect(self, t):
        tm = self.tm
        k = (t - tm["shrink0"]) / (tm["shrink1"] - tm["shrink0"])
        k = min(max(k, 0), 1)                 # clip mẫu thu nhỏ đều, không ease
        return tuple(int(round(lerp(a, b, k))) for a, b in zip(CARD_BIG, CARD_SMALL))

    def frame(self, src_img, t, credits, text=True, stamp="full"):
        """stamp: "full" vẽ cả dấu, "frame" chỉ vẽ viền dấu (chữ REJECTED là chữ CapCut), None không vẽ."""
        tm = self.tm
        canvas = Image.new("RGB", (W, H), (0, 0, 0))
        bw, bh = CARD_BIG[2], CARD_BIG[3]
        card = src_img.crop(self.crop_box(t)).resize((bw, bh), Image.BILINEAR if self.draft else Image.LANCZOS)
        card = card.convert("RGBA")
        if text and self.q_img is not None and t < tm["q_until"]:
            card.alpha_composite(self.q_img)
        # chữ bật tắt khi khung bắt đầu thu nhỏ (timing() đã lùi lúc thu nhỏ cho chữ hiện đủ lâu)
        pop_end = tm["shrink0"]
        if text and self.pop and self.pop[1] <= t < pop_end:
            img, at, px, py = self.pop
            k = ease_out((t - at) / 0.13)
            s = lerp(1.35, 1.0, k)
            im = img if abs(s - 1) < 0.01 else img.resize((int(img.width * s), int(img.height * s)), Image.BILINEAR)
            card.alpha_composite(im, (int(px * bw - im.width / 2), int(py * bh - im.height / 2)))
        x, y, w, h = self.card_rect(t)
        # rung nhẹ khi dấu đập xuống
        ds = t - tm["stamp"]
        if 0.05 <= ds < 0.20:
            amp = 10 * (1 - (ds - 0.05) / 0.15)
            x += int(amp * (1 if int(ds * self.fps) % 2 else -1))
            y += int(amp * 0.6)
        if (w, h) != (bw, bh):
            card = card.resize((w, h), Image.BILINEAR if self.draft else Image.LANCZOS)
        canvas.paste(card.convert("RGB"), (x, y), round_mask(w, h))
        if ds >= 0:
            # chữ chạy
            cy = int(CREDIT_START_Y - CREDIT_SPEED * ds)
            top = CREDIT_FADE[0]                       # chỉ hiện chữ chạy bên dưới khung
            win = Image.new("RGBA", (W, H - top), (0, 0, 0, 0))
            src_y0 = top - cy                          # dòng của ảnh credit nằm ở mép trên cửa sổ
            if credits is not None and src_y0 < credits.height and cy < H:
                part = credits.crop((0, max(0, src_y0), W, min(credits.height, src_y0 + H - top)))
                win.paste(part, (0, max(0, -src_y0)))
                a = np.asarray(win.getchannel("A"), np.float32)
                ramp = np.clip(np.arange(H - top, dtype=np.float32) / (CREDIT_FADE[1] - CREDIT_FADE[0]), 0, 1)
                win.putalpha(Image.fromarray((a * ramp[:, None]).astype(np.uint8)))
                canvas.paste(win, (0, top), win)
            if stamp is None:
                return canvas
            # dấu: to gấp 2,8 rồi đập xuống, lún nhẹ
            k1 = ease_out(ds / 0.16)
            s = lerp(2.8, 1.0, k1) if ds < 0.16 else lerp(1.0, 0.93, ease_out((ds - 0.16) / 0.35))
            st = (self.stamp if stamp == "full" else self.stamp_frame).resize((max(1, int(self.stamp.width * s)), max(1, int(self.stamp.height * s))), Image.BILINEAR)
            sx = x + self.stamp_pos[0] * w - st.width / 2
            sy = y + self.stamp_pos[1] * h - st.height / 2
            if ds < 0.16:
                st.putalpha(st.getchannel("A").point(lambda v: int(v * min(1, 0.6 + ds / 0.4))))
            canvas.paste(st, (int(sx), int(sy)), st)
        return canvas


def read_frames(src, t_in, dur, fps, sw, sh, grade):
    vf = f"fps={fps}"
    if grade:
        vf += ",eq=saturation=1.12:contrast=1.04"
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{t_in:.3f}", "-i", str(src), "-t", f"{dur:.3f}",
           "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    size = sw * sh * 3
    last = None
    while True:
        buf = p.stdout.read(size)
        if len(buf) < size:
            break
        last = Image.frombuffer("RGB", (sw, sh), buf, "raw", "RGB", 0, 1)
        yield last
    p.wait()
    while True:              # hết clip: đứng hình khung cuối
        yield last


def load_fonts(spec):
    out = {}
    for k in DEFAULT_FONTS:
        axes = dict(DEFAULT_AXES[k])
        axes.update((spec.get("font_axes") or {}).get(k, {}))
        out[k] = (find_font(spec, k), axes)
    return out


# ---------------------------------------------------------------- âm thanh

def synth_sting(path, dur=2.8, sr=44100):
    """Nhạc tạm: trống + bass + hợp âm kèn ngắn, 120 bpm. Thay bằng âm thanh thịnh hành khi đăng."""
    t = np.arange(int(dur * sr)) / sr
    out = np.zeros_like(t)
    beat = 0.25
    notes = [55.0, 55.0, 65.41, 73.42, 55.0, 55.0, 82.41, 73.42, 55.0, 55.0, 65.41]
    for i in range(int(dur / beat)):
        t0 = i * beat
        idx = (t >= t0) & (t < t0 + beat)
        tt = t[idx] - t0
        if i % 2 == 0:   # trống
            out[idx] += 0.9 * np.sin(2 * np.pi * (50 + 90 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 9)
        else:            # hi-hat
            out[idx] += 0.12 * np.random.default_rng(i).standard_normal(idx.sum()) * np.exp(-tt * 40)
        f0 = notes[i % len(notes)]
        out[idx] += 0.45 * np.sign(np.sin(2 * np.pi * f0 * tt)) * np.exp(-tt * 5) * 0.6
    for t0 in (0.0, 1.0, 2.0):   # kèn đập ở phách mạnh
        idx = (t >= t0) & (t < t0 + 0.35)
        tt = t[idx] - t0
        for f in (220.0, 277.18, 329.63):
            out[idx] += 0.18 * np.sign(np.sin(2 * np.pi * f * tt)) * np.exp(-tt * 6)
    out = np.tanh(out * 1.2) * 0.8
    fade = np.clip((dur - t) / 0.25, 0, 1)
    pcm = (out * fade * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())


def intro_len(spec, tm):
    """Nhạc intro chạy từ đầu vòng tới lúc cắt zoom (hết câu hỏi), hoặc số giây khai ở 'intro_duration'."""
    return float(spec["intro_duration"]) if spec.get("intro_duration") else tm["q_until"]


def build_audio(spec, rounds, tmp):
    sting = rel(spec, spec.get("sting")) if spec.get("sting") else None
    if sting is None:
        sting = pathlib.Path(tmp) / "sting.wav"
        synth_sting(sting)
    inputs, filters, labels = [], [], []
    offset = 0.0
    sv = float(spec.get("sting_volume", 0.9))
    vv = float(spec.get("voice_volume", 1.0))
    sting_in = float(spec.get("sting_in", 0.0))
    n = 0
    for rd in rounds:
        tm = rd.tm
        voice_end = tm["stamp"] - 0.05
        inputs += ["-i", str(rd.src)]
        filters.append(f"[{n}:a]atrim={tm['t_in']:.3f}:{tm['t_in'] + voice_end:.3f},asetpts=PTS-STARTPTS,"
                       f"aresample=44100,aformat=channel_layouts=stereo,volume={vv},"
                       f"afade=t=out:st={max(0, voice_end - 0.12):.3f}:d=0.12,apad=whole_dur={tm['total']:.3f},"
                       f"atrim=0:{tm['total']:.3f}[v{n}]")
        labels.append(f"[v{n}]")
        n += 1
    filters.append("".join(labels) + f"concat=n={len(labels)}:v=0:a=1[voice]")
    mix = ["[voice]"]
    for i, rd in enumerate(rounds):
        tm = rd.tm
        start = offset + tm["stamp"] - 0.08
        length = tm["total"] - tm["stamp"] + 0.08
        inputs += ["-i", str(sting)]
        filters.append(f"[{n}:a]atrim={sting_in:.3f}:{sting_in + length:.3f},asetpts=PTS-STARTPTS,aresample=44100,"
                       f"aformat=channel_layouts=stereo,volume={sv},afade=t=out:st={max(0, length - 0.15):.3f}:d=0.15,"
                       f"adelay={int(start * 1000)}|{int(start * 1000)}[s{i}]")
        mix.append(f"[s{i}]")
        n += 1
        offset += tm["total"]
    if spec.get("intro"):
        intro = rel(spec, spec["intro"])
        iv = float(spec.get("intro_volume", 0.4))
        ilen = probe(intro)[2]
        offset = 0.0
        for i, rd in enumerate(rounds):
            length = min(intro_len(spec, rd.tm), ilen)
            inputs += ["-i", str(intro)]
            filters.append(f"[{n}:a]atrim=0:{length:.3f},asetpts=PTS-STARTPTS,aresample=44100,"
                           f"aformat=channel_layouts=stereo,volume={iv},afade=t=out:st={max(0, length - 0.12):.3f}:d=0.12,"
                           f"adelay={int(offset * 1000)}|{int(offset * 1000)}[i{i}]")
            mix.append(f"[i{i}]")
            n += 1
            offset += rd.tm["total"]
    filters.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=first,alimiter=limit=0.95[aout]")
    out = pathlib.Path(tmp) / "audio.m4a"
    cmd = ["ffmpeg", "-v", "error", "-y"] + inputs + ["-filter_complex", ";".join(filters),
                                                    "-map", "[aout]", "-c:a", "aac", "-b:a", "192k", str(out)]
    subprocess.run(cmd, check=True)
    return out


# ---------------------------------------------------------------- lệnh

def cmd_build(spec, out, draft=False):
    errs, warns, total = check(spec)
    if errs:
        sys.exit(1)
    fps = int(spec.get("fps", 30))
    fonts = load_fonts(spec)
    credits = render_credits(spec.get("credits", []), fonts["credits"])
    rounds = [Round(spec, r, fonts, fps, draft) for r in spec["rounds"]]
    tmp = tempfile.mkdtemp(prefix="rejectkit_")
    try:
        audio = build_audio(spec, rounds, tmp)
        crf = "26" if draft else "17"
        enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                                "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-i", str(audio),
                                "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast" if draft else "medium",
                                "-crf", crf, "-pix_fmt", "yuv420p", "-c:a", "copy", "-shortest",
                                "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
        done = 0
        for i, rd in enumerate(rounds, 1):
            nfr = int(round(rd.tm["total"] * fps))
            gen = read_frames(rd.src, rd.tm["t_in"], rd.tm["total"], fps, rd.sw, rd.sh, spec.get("grade", True))
            for k in range(nfr):
                img = next(gen)
                enc.stdin.write(rd.frame(img, k / fps, credits).tobytes())
            gen.close()
            done += nfr
            print(f"  vòng {i}/{len(rounds)} xong ({done / fps:.1f}s)", flush=True)
        enc.stdin.close()
        enc.wait()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("Xong:", out)


def grab(src, t, sw, sh, grade=True):
    vf = "eq=saturation=1.12:contrast=1.04" if grade else "null"
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", str(src), "-frames:v", "1", "-vf", vf,
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return Image.frombuffer("RGB", (sw, sh), b, "raw", "RGB", 0, 1)


def cmd_sheet(spec, out):
    errs, _, _ = check(spec, quiet=True)
    if errs:
        for e in errs:
            print("❌", e)
        sys.exit(1)
    fonts = load_fonts(spec)
    credits = render_credits(spec.get("credits", []), fonts["credits"])
    rows = []
    for r in spec["rounds"]:
        rd = Round(spec, r, fonts, 30, draft=True)
        tm = rd.tm
        moments = [0.3, (tm["punch"] or tm["end"] - 1) + 0.2,
                   (rd.pop[1] + 0.3) if rd.pop else tm["end"] - 0.7, tm["stamp"] + 0.02, tm["stamp"] + 0.6, tm["total"] - 0.1]
        tiles = []
        for t in moments:
            st = min(tm["t_in"] + t, rd.dur - 0.05)
            img = rd.frame(grab(rd.src, st, rd.sw, rd.sh, spec.get("grade", True)), t, credits)
            tiles.append(img.resize((270, 480)))
        row = Image.new("RGB", (270 * len(tiles) + 10 * (len(tiles) - 1), 480), (40, 40, 40))
        for i, tl in enumerate(tiles):
            row.paste(tl, (i * 280, 0))
        rows.append(row)
    sheet = Image.new("RGB", (rows[0].width, 490 * len(rows) - 10), (40, 40, 40))
    for i, row in enumerate(rows):
        sheet.paste(row, (0, i * 490))
    sheet.save(out, quality=88)
    print("Đã lưu", out, "- mỗi hàng một vòng: câu hỏi | zoom | chữ bật | dấu đập | chữ chạy | cuối vòng")


def render_round_clip(spec, rd, out, fps):
    """Một vòng thành MP4: khung, zoom, thu nhỏ, viền dấu, tiếng nói. Không chữ, không nhạc (để CapCut lo)."""
    tm = rd.tm
    voice_end = tm["stamp"] - 0.05
    af = (f"atrim={tm['t_in']:.3f}:{tm['t_in'] + voice_end:.3f},asetpts=PTS-STARTPTS,aresample=44100,"
          f"aformat=channel_layouts=stereo,volume={float(spec.get('voice_volume', 1.0))},"
          f"afade=t=out:st={max(0, voice_end - 0.12):.3f}:d=0.12,apad=whole_dur={tm['total']:.3f},atrim=0:{tm['total']:.3f}")
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(fps), "-i", "-", "-i", str(rd.src), "-map", "0:v", "-map", "1:a", "-af", af,
                            "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p",
                            "-c:a", "aac", "-b:a", "192k", "-t", f"{tm['total']:.3f}", str(out)], stdin=subprocess.PIPE)
    gen = read_frames(rd.src, tm["t_in"], tm["total"], fps, rd.sw, rd.sh, spec.get("grade", True))
    for k in range(int(round(tm["total"] * fps))):
        enc.stdin.write(rd.frame(next(gen), k / fps, None, text=False, stamp="frame").tobytes())
    gen.close()
    enc.stdin.close()
    enc.wait()


def hexcol(c):
    return "#%02X%02X%02X" % c


def cmd_capcut(spec, outdir, name, unit=6.7, credit_speed=CREDIT_SPEED):
    """Clip từng vòng (không chữ) + spec cho capcut-draft/capkit.py, chữ là chữ CapCut sửa được.
    Credit: mỗi khối "tiêu đề / nội dung" một chữ CapCut, chạy lên đúng tốc độ clip mẫu và tắt ở giữa
    vùng mờ của clip mẫu. CapCut 10 luôn vẽ chữ trên lớp hình nên không che chữ bằng dải đen được."""
    errs, _, _ = check(spec)
    if errs:
        sys.exit(1)
    outdir = pathlib.Path(outdir).resolve()
    (outdir / "clips").mkdir(parents=True, exist_ok=True)
    (outdir / "fonts").mkdir(exist_ok=True)
    fps = int(spec.get("fps", 30))
    fonts = load_fonts(spec)
    def system_font(p):
        return p and str(p) in SYSTEM_FALLBACK            # font của hệ điều hành: trỏ tới, không chép (bản quyền)
    for role in ("question", "credits", "stamp"):
        if fonts[role][0] and not system_font(fonts[role][0]):
            shutil.copy(fonts[role][0], outdir / "fonts" / pathlib.Path(fonts[role][0]).name)
    sting = rel(spec, spec.get("sting")) if spec.get("sting") else None
    if sting is None:
        sting = outdir / "NHAC_TAM_thay_bang_nhac_that.wav"
        synth_sting(sting)
    else:
        shutil.copy(sting, outdir / sting.name)
        sting = outdir / sting.name
    qfont = "fonts/" + pathlib.Path(fonts["question"][0]).name if fonts["question"][0] else None
    cfont = "fonts/" + pathlib.Path(fonts["credits"][0]).name if fonts["credits"][0] else None
    sfont = None
    if fonts["stamp"][0]:
        sfont = str(fonts["stamp"][0]) if system_font(fonts["stamp"][0]) else "fonts/" + pathlib.Path(fonts["stamp"][0]).name
    intro = None
    if spec.get("intro"):
        intro = outdir / rel(spec, spec["intro"]).name
        shutil.copy(rel(spec, spec["intro"]), intro)
    stamp_word = spec.get("stamp_text", "REJECTED")
    bx, by, bw, bh = CARD_BIG
    lines = spec.get("credits", [])
    blocks, cur = [], []
    y = 0
    for t_, f_, step, idx in credit_rows(lines, fonts["credits"][0]) if lines else []:
        if t_ is None:
            if cur:
                blocks.append(cur)
            cur = []
        else:
            cur.append((t_, f_.size, y, step))
        y += step
    if cur:
        blocks.append(cur)
    cap = {"name": name, "size": [W, H], "fps": fps, "scenes": [], "texts": [], "audio": []}
    if qfont:
        cap["font"] = qfont
    offset = 0.0
    for i, r in enumerate(spec["rounds"], 1):
        rd = Round(spec, r, fonts, fps)
        tm = rd.tm
        clip = outdir / "clips" / f"vong_{i}.mp4"
        render_round_clip(spec, rd, clip, fps)
        print(f"  vòng {i}/{len(spec['rounds'])}: {clip.name}", flush=True)
        cap["scenes"].append({"src": f"clips/{clip.name}", "duration": round(tm["total"], 3), "volume": 1.0})
        if r.get("question"):
            cap["texts"].append({"text": r["question"], "start": round(offset, 3), "duration": round(tm["q_until"], 3),
                                 "x": 0.5, "y": round((by + 0.80 * bh) / H, 4), "size": round(60 / unit, 1),
                                 "width": 0.80, "color": hexcol(YELLOW), "highlight": hexcol(RED),
                                 "stroke": "#000000", "stroke_width": 0.04})
        if rd.pop:
            _, at, px, py = rd.pop
            pop_end = tm["shrink0"]
            pop = r["pop"]
            t = {"text": pop["text"], "start": round(offset + at, 3), "duration": round(pop_end - at, 3),
                 "x": round((bx + px * bw) / W, 4), "y": round((by + py * bh) / H, 4),
                 "size": round(float(pop.get("_size", pop.get("size", 104))) / unit, 1), "color": hexcol(YELLOW), "stroke": None,
                 "rotation": -float(pop.get("angle", 26))}        # CapCut: dương là thuận kim đồng hồ
            cap["texts"].append(t)
        tail = tm["total"] - tm["stamp"]
        # chữ REJECTED: chữ CapCut đè lên viền dấu đã vẽ trong clip, cùng nhịp đập
        sx, sy, sw_, sh_ = CARD_SMALL
        spos = r.get("stamp_pos", [0.47, 0.74])
        swidth = int(r.get("stamp_width", 500))
        st = {"text": stamp_word, "start": round(offset + tm["stamp"], 3), "duration": round(tail, 3),
              "x": round((sx + spos[0] * sw_) / W, 4), "y": round((sy + spos[1] * sh_) / H, 4),
              "size": round(stamp_text_px(stamp_word, fonts["stamp"][0], swidth) / unit, 1), "width": 0.95,
              "color": hexcol(STAMP_RED), "stroke": None, "rotation": -float(r.get("stamp_angle", 27)),
              "anim": [[t_, {"scale": v}, "out"] if t_ else [t_, {"scale": v}] for t_, v in STAMP_SCALE]}
        if sfont:
            st["font"] = sfont
        cap["texts"].append(st)
        if intro:
            cap["audio"].append({"src": intro.name, "start": round(offset, 3),
                                 "duration": round(min(intro_len(spec, tm), probe(intro)[2]), 3),
                                 "volume": float(spec.get("intro_volume", 0.4)), "fade_out": 0.12})
        for b in blocks:
            top = CREDIT_START_Y + b[0][2]                         # mép trên khối lúc đóng dấu (px)
            h = b[-1][2] + b[-1][3] - b[0][2]
            t0 = max(0.0, (top - H) / credit_speed)                # lúc khối ló lên mép dưới
            t1 = min(tail, (top + h - sum(CREDIT_FADE) / 2) / credit_speed)   # đáy khối tới giữa vùng mờ
            if t1 - t0 < 0.1:
                continue
            yc = lambda t: round((top + h / 2 - credit_speed * t) / H, 4)
            t = {"text": "\n".join(r[0] for r in b), "start": round(offset + tm["stamp"] + t0, 3),
                 "duration": round(t1 - t0, 3), "x": 0.5, "y": yc(t0), "size": round(b[-1][1] / unit, 1),
                 "width": 0.95, "color": hexcol(CREDIT_COLOR), "stroke": None,
                 "anim": [[0, {"y": yc(t0)}], [round(t1 - t0, 3), {"y": yc(t1)}, "linear"]]}
            if b[0][1] > b[-1][1]:
                t["size"] = round(b[0][1] / unit, 1)              # khối đầu: tiêu đề to hơn
            if cfont:
                t["font"] = cfont
            cap["texts"].append(t)
        cap["audio"].append({"src": sting.name, "start": round(offset + tm["stamp"] - 0.08, 3),
                             "duration": round(tail + 0.08, 3), "volume": float(spec.get("sting_volume", 0.9)),
                             "fade_out": 0.15, "in": float(spec.get("sting_in", 0.0))})
        offset += tm["total"]
    (outdir / "capcut.json").write_text(json.dumps(cap, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Xong: {outdir / 'capcut.json'} ({offset:.1f}s). Tiếp: capkit.py build capcut.json --copy")


def cmd_words(files, model="large-v3"):
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        print("Cần: pip install faster-whisper (tải mô hình lần đầu)")
        sys.exit(1)
    m = WhisperModel(model, device="cpu", compute_type="int8")
    for f in files:
        a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                                         capture_output=True).stdout, np.float32)
        segs, _ = m.transcribe(a, language="vi", word_timestamps=True)
        print("==", f)
        for s in segs:
            print(f"  {s.start:6.2f}-{s.end:6.2f} {s.text.strip()}")
            print("        " + " ".join(f"{w.word.strip()}@{w.start:.2f}-{w.end:.2f}" for w in s.words))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("check"); p.add_argument("spec")
    p = sub.add_parser("sheet"); p.add_argument("spec"); p.add_argument("--out", default="xem.jpg")
    p = sub.add_parser("build"); p.add_argument("spec"); p.add_argument("--out", default="video.mp4"); p.add_argument("--draft", action="store_true")
    p = sub.add_parser("capcut"); p.add_argument("spec"); p.add_argument("--dir", default="capcut"); p.add_argument("--name", default="Phong van REJECTED")
    p = sub.add_parser("words"); p.add_argument("files", nargs="+"); p.add_argument("--model", default="large-v3")
    a = ap.parse_args()
    if a.cmd == "check":
        errs, _, _ = check(load_spec(a.spec))
        sys.exit(1 if errs else 0)
    if a.cmd == "sheet":
        cmd_sheet(load_spec(a.spec), a.out)
    if a.cmd == "build":
        cmd_build(load_spec(a.spec), a.out, a.draft)
    if a.cmd == "capcut":
        cmd_capcut(load_spec(a.spec), a.dir, a.name)
    if a.cmd == "words":
        cmd_words(a.files, a.model)


if __name__ == "__main__":
    main()
