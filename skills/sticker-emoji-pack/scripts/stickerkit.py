# -*- coding: utf-8 -*-
"""stickerkit.py - lên kế hoạch, soát, xem thử, xuất và xếp tờ in cho bộ sticker/ emoji.

  py stickerkit.py specs [--platform telegram]              thông số nền tảng (tham khảo)
  py stickerkit.py plan pack.json                           soát kế hoạch bộ sticker
  py stickerkit.py check <thư mục|tệp…> --platform telegram soát tệp PNG/ WebP
  py stickerkit.py preview <thư mục> --out out              xem thử trên nền sáng/ tối, cỡ nhỏ (cần Playwright + Edge)
  py stickerkit.py export <thư mục> --platform whatsapp --out out   đổi cỡ, thêm lề, xuất PNG/ WebP (cần Playwright + Edge)
  py stickerkit.py layout --size 50x50 --paper A4 --gap 3 --margin 8 [--out sheet.svg]   xếp sticker in lên tờ

Thông số nền tảng thay đổi theo thời gian - kiểm trang hướng dẫn chính thức trước khi nộp.
"""
import argparse
import base64
import json
import math
import re
import struct
import sys
import unicodedata
import zlib
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

# w, h: khung; fit: exact | one-side (một cạnh đúng bằng, cạnh kia <=) | within (không vượt)
PLAT = {
    "telegram": dict(vi="Telegram - sticker tĩnh", w=512, h=512, fit="one-side", fmt=["png", "webp"], max_kb=512, pad=8, count=(1, 120),
                     note="một cạnh đúng 512 px, cạnh kia <= 512; nền trong suốt; nên có viền trắng + bóng nhẹ"),
    "telegram-emoji": dict(vi="Telegram - emoji tuỳ biến", w=100, h=100, fit="exact", fmt=["png", "webp"], max_kb=256, pad=0, count=(1, 200),
                           note="100 x 100 px; hiện rất nhỏ trong dòng chữ"),
    "whatsapp": dict(vi="WhatsApp", w=512, h=512, fit="exact", fmt=["webp"], max_kb=100, pad=16, count=(3, 30),
                     note="512 x 512 WebP <= 100 KB, lề 16 px; ảnh khay (tray) 96 x 96 PNG <= 50 KB; mỗi gói 3-30 sticker"),
    "line": dict(vi="LINE", w=370, h=320, fit="within", fmt=["png"], max_kb=1024, pad=10, count=(8, 40), even=True, sets=[8, 16, 24, 32, 40],
                 note="tối đa 370 x 320 px, cạnh là số chẵn, lề ~10 px; ảnh chính 240 x 240, ảnh tab 96 x 74; bộ 8/16/24/32/40 sticker"),
    "imessage": dict(vi="iMessage", w=408, h=408, fit="exact", fmt=["png"], max_kb=500, pad=8, count=(1, 200),
                     note="cỡ vừa 408 x 408 (nhỏ 300, lớn 618); PNG/ APNG/ GIF <= 500 KB"),
    "discord-sticker": dict(vi="Discord - sticker", w=320, h=320, fit="exact", fmt=["png"], max_kb=512, pad=8, count=(1, 60),
                            note="320 x 320 PNG/ APNG <= 512 KB"),
    "discord-emoji": dict(vi="Discord - emoji", w=128, h=128, fit="exact", fmt=["png", "webp"], max_kb=256, pad=0, count=(1, 250),
                          note="128 x 128 <= 256 KB; hiện ở ~32 px trong dòng chat (lớn hơn khi đứng riêng)"),
    "slack-emoji": dict(vi="Slack - emoji", w=128, h=128, fit="exact", fmt=["png"], max_kb=128, pad=0, count=(1, 999),
                        note="vuông, 128 x 128, <= 128 KB; hiện ở ~22-32 px"),
    "twitch-emote": dict(vi="Twitch - emote", w=112, h=112, fit="exact", fmt=["png"], max_kb=1024, pad=0, count=(1, 999),
                         note="112 x 112 (kèm 56 và 28); hiện ở 28 px trong chat"),
}
SMALL_VIEW = {"telegram-emoji": 20, "discord-emoji": 32, "slack-emoji": 22, "twitch-emote": 28}
USES = {"greet": "chào", "thanks": "cảm ơn", "ok": "đồng ý/ ok", "no": "từ chối", "laugh": "cười", "love": "yêu thích", "sad": "buồn/ khóc",
        "angry": "giận", "sorry": "xin lỗi", "surprise": "ngạc nhiên", "tired": "mệt/ buồn ngủ", "celebrate": "chúc mừng", "bye": "tạm biệt/ ngủ ngon",
        "think": "suy nghĩ", "cheer": "cổ vũ", "eat": "ăn uống", "work": "làm việc/ bận", "wait": "chờ/ đang tới", "shy": "ngại", "other": "khác"}
CORE = ["greet", "thanks", "ok", "laugh", "love", "sad", "sorry"]
NEG = {"no", "sad", "angry", "sorry", "tired"}
PAPER = {"A5": (148, 210), "A4": (210, 297), "A3": (297, 420), "SRA3": (320, 450)}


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


def nfc(s):
    return unicodedata.normalize("NFC", str(s))


# ---------- đọc ảnh ----------
def png_alpha(data):
    """Giải nén PNG, trả về (w, h, alpha) với alpha là bytes w*h, hoặc (w, h, None) nếu không có kênh alpha/ không giải được."""
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("không phải PNG")
    pos, idat, plte, trns = 8, [], None, None
    w = h = depth = ctype = inter = None
    while pos + 8 <= len(data):
        ln, typ = struct.unpack(">I4s", data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + ln]
        pos += 12 + ln
        if typ == b"IHDR":
            w, h, depth, ctype, _, _, inter = struct.unpack(">IIBBBBB", body)
        elif typ == b"IDAT":
            idat.append(body)
        elif typ == b"PLTE":
            plte = body
        elif typ == b"tRNS":
            trns = body
        elif typ == b"IEND":
            break
    if w is None:
        raise ValueError("PNG thiếu IHDR")
    if ctype in (0, 2) and trns is None:
        return w, h, None
    if ctype == 3 and trns is None:
        return w, h, None
    if inter or depth not in (8, 16) and ctype != 3 or w * h > 4_500_000 or ctype in (0, 2):
        return w, h, b""          # có thể có alpha nhưng không phân tích điểm ảnh
    ch = {3: 1, 4: 2, 6: 4}[ctype]
    bps = max(1, depth // 8) if ctype != 3 else 1
    if ctype == 3 and depth != 8:
        return w, h, b""
    bpp = ch * bps
    stride = w * bpp
    raw = zlib.decompress(b"".join(idat))
    prev = bytearray(stride)
    alpha = bytearray(w * h)
    p = 0
    aoff = (ch - 1) * bps
    for y in range(h):
        ft = raw[p]
        line = bytearray(raw[p + 1:p + 1 + stride])
        p += 1 + stride
        if ft == 1:
            for i in range(bpp, stride):
                line[i] = (line[i] + line[i - bpp]) & 255
        elif ft == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 255
        elif ft == 3:
            for i in range(stride):
                a = line[i - bpp] if i >= bpp else 0
                line[i] = (line[i] + ((a + prev[i]) >> 1)) & 255
        elif ft == 4:
            for i in range(stride):
                a = line[i - bpp] if i >= bpp else 0
                b = prev[i]
                c = prev[i - bpp] if i >= bpp else 0
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                pr = a if pa <= pb and pa <= pc else b if pb <= pc else c
                line[i] = (line[i] + pr) & 255
        if ctype == 3:
            tl = len(trns)
            alpha[y * w:(y + 1) * w] = bytes(trns[v] if v < tl else 255 for v in line)
        else:
            alpha[y * w:(y + 1) * w] = line[aoff::bpp]
        prev = line
    return w, h, bytes(alpha)


def webp_size(data):
    if data[:4] != b"RIFF" or data[8:12] != b"WEBP":
        raise ValueError("không phải WebP")
    fmt = data[12:16]
    if fmt == b"VP8X":
        return 1 + int.from_bytes(data[24:27], "little"), 1 + int.from_bytes(data[27:30], "little")
    if fmt == b"VP8L":
        b = int.from_bytes(data[21:25], "little")
        return (b & 0x3FFF) + 1, ((b >> 14) & 0x3FFF) + 1
    if fmt == b"VP8 ":
        return struct.unpack("<H", data[26:28])[0] & 0x3FFF, struct.unpack("<H", data[28:30])[0] & 0x3FFF
    raise ValueError("WebP lạ")


def files_of(paths, exts):
    out = []
    for p in paths:
        p = Path(p)
        if p.is_dir():
            out += sorted(f for f in p.iterdir() if f.suffix.lower() in exts)
        elif p.exists():
            out.append(p)
        else:
            sys.exit(f"LỖI không thấy: {p}")
    return out


# ---------- specs ----------
def cmd_specs(a):
    for k, s in PLAT.items():
        if a.platform and k != a.platform:
            continue
        fit = {"exact": "đúng", "one-side": "một cạnh đúng, cạnh kia <=", "within": "tối đa"}[s["fit"]]
        print(f"{k:16} {s['vi']}: {fit} {s['w']} x {s['h']} px, {'/'.join(s['fmt']).upper()}, <= {s['max_kb']} KB")
        print(f"{'':16} {s['note']}")
    print("THÔNG TIN Zalo, Messenger, Kakao…: không có cổng tự đăng công khai giống các nền tảng trên hoặc theo chương trình riêng - làm theo hướng dẫn nhà sáng tạo của nền tảng tại thời điểm nộp.")
    print("THÔNG TIN Sticker in: tệp 300 dpi ở cỡ thật, tràn lề 2-3 mm, đường cắt bế là nét vector riêng - xem lệnh layout.")
    print("THÔNG TIN Thông số trên là tham khảo, có thể đã đổi - kiểm trang hướng dẫn chính thức trước khi nộp.")
    return 0


# ---------- plan ----------
def cmd_plan(a):
    r = Rep()
    try:
        pk = json.loads(Path(a.spec).read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        sys.exit(f"LỖI không thấy tệp: {a.spec}")
    except json.JSONDecodeError as ex:
        sys.exit(f"LỖI JSON hỏng: {ex}")
    st = pk.get("stickers") or []
    plat = pk.get("platform")
    if plat and plat not in PLAT:
        r.e.append(f"platform lạ '{plat}' (có: {', '.join(PLAT)})")
        plat = None
    if not pk.get("character"):
        r.w.append("thiếu character - mô tả nhân vật/ chủ đề chung (hình dáng, tính cách, 2-3 nét nhận diện) để cả bộ nhất quán")
    if not pk.get("audience"):
        r.i.append("chưa ghi audience - ai sẽ gửi sticker này cho ai, trong cuộc trò chuyện nào")
    n = len(st)
    if not n:
        r.e.append("chưa có sticker nào trong stickers")
    if plat:
        lo, hi = PLAT[plat]["count"]
        if n < lo or n > hi:
            r.e.append(f"{PLAT[plat]['vi']} nhận {lo}-{hi} sticker mỗi gói; đang có {n}")
        if PLAT[plat].get("sets") and n not in PLAT[plat]["sets"]:
            r.w.append(f"{PLAT[plat]['vi']}: số sticker mỗi bộ thường là {', '.join(map(str, PLAT[plat]['sets']))}; đang có {n}")
    elif 0 < n < 8:
        r.i.append(f"bộ {n} sticker - bộ đầu tay thường 8-16 để đủ dùng trong trò chuyện hằng ngày")
    ids, uses, texts = set(), {}, 0
    for i, s in enumerate(st):
        sid = str(s.get("id") or f"#{i + 1}")
        if sid in ids:
            r.e.append(f"trùng id: {sid}")
        ids.add(sid)
        u = s.get("use", "other")
        if u not in USES:
            r.w.append(f"{sid}: use lạ '{u}' (dùng: {', '.join(USES)})")
            u = "other"
        uses.setdefault(u, []).append(sid)
        if not s.get("desc"):
            r.i.append(f"{sid}: chưa có desc - tư thế, biểu cảm, đạo cụ")
        t = nfc(s.get("text", "") or "").strip()
        if t:
            texts += 1
            if len(t.split()) > 3 or len(t) > 14:
                r.w.append(f"{sid}: chữ \"{t}\" dài ({len(t.split())} từ, {len(t)} ký tự) - sticker đọc trong 1 giây ở cỡ nhỏ; giữ 1-3 từ")
            if re.search(r"[.;:]$", t):
                r.i.append(f"{sid}: chữ \"{t}\" có dấu câu cuối không cần thiết")
    miss = [USES[c] for c in CORE if c not in uses]
    if n >= 8 and miss:
        r.w.append(f"thiếu tình huống cơ bản: {', '.join(miss)} - đây là những thứ người ta gửi nhiều nhất")
    elif n and miss:
        r.i.append(f"chưa có: {', '.join(miss)}")
    for u, lst in uses.items():
        if u != "other" and len(lst) > max(2, n // 5):
            r.i.append(f"{len(lst)} sticker cùng tình huống '{USES[u]}' ({', '.join(lst)}) - bảo đảm mỗi cái một sắc thái khác rõ")
    if len(uses.get("other", [])) > n / 2 and n >= 6:
        r.i.append("hơn nửa bộ là 'other' - gắn mỗi sticker với một tình huống trò chuyện cụ thể")
    if n >= 8 and not (set(uses) & NEG):
        r.i.append("cả bộ chỉ có cảm xúc tích cực - người dùng cũng cần buồn, mệt, xin lỗi, từ chối")
    if n >= 6 and texts / n > 0.7:
        r.i.append(f"{texts}/{n} sticker có chữ - bộ phụ thuộc chữ khó dùng qua ngôn ngữ khác và dễ cũ; để biểu cảm tự nói ở một phần bộ")
    print(f"{nfc(pk.get('name', 'Bộ sticker'))}: {n} sticker, {len([u for u in uses if u != 'other'])} tình huống, {texts} cái có chữ"
          + (f", nền tảng {PLAT[plat]['vi']}" if plat else ""))
    if uses:
        print("  " + " · ".join(f"{USES[u]} {len(v)}" for u, v in uses.items()))
    return r.show()


# ---------- check ----------
def analyse(alpha, w, h):
    """bbox của điểm có alpha > 16, tỉ lệ điểm trong suốt, số điểm bán trong suốt."""
    x0, y0, x1, y1 = w, h, -1, -1
    clear = 0
    for y in range(h):
        row = alpha[y * w:(y + 1) * w]
        clear += row.count(0)
        if max(row) > 16:
            if y < y0:
                y0 = y
            y1 = y
            l = next(i for i, v in enumerate(row) if v > 16)
            rr = w - 1 - next(i for i, v in enumerate(reversed(row)) if v > 16)
            x0, x1 = min(x0, l), max(x1, rr)
    return (x0, y0, x1, y1), clear / (w * h)


def cmd_check(a):
    r = Rep()
    sp = PLAT[a.platform]
    fs = files_of(a.paths, {".png", ".webp"})
    if not fs:
        r.e.append("không có tệp PNG/ WebP nào")
    lo, hi = sp["count"]
    if fs and not lo <= len(fs) <= hi:
        r.w.append(f"{sp['vi']} nhận {lo}-{hi} sticker mỗi gói; đang có {len(fs)} tệp")
    fills = {}
    for f in fs:
        data = f.read_bytes()
        nm = f.name
        ext = f.suffix.lower().lstrip(".")
        try:
            if ext == "png":
                w, h, alpha = png_alpha(data)
            else:
                w, h = webp_size(data)
                alpha = b""
        except (ValueError, zlib.error, struct.error, KeyError, IndexError) as ex:
            r.e.append(f"{nm}: không đọc được ({ex})")
            continue
        if ext not in sp["fmt"]:
            r.e.append(f"{nm}: định dạng {ext.upper()} - {sp['vi']} cần {'/'.join(sp['fmt']).upper()}")
        ok = (sp["fit"] == "exact" and (w, h) == (sp["w"], sp["h"])) or \
             (sp["fit"] == "one-side" and max(w, h) == sp["w"] and min(w, h) <= sp["w"]) or \
             (sp["fit"] == "within" and w <= sp["w"] and h <= sp["h"])
        if not ok:
            want = {"exact": f"đúng {sp['w']} x {sp['h']}", "one-side": f"một cạnh đúng {sp['w']}, cạnh kia <= {sp['w']}", "within": f"tối đa {sp['w']} x {sp['h']}"}[sp["fit"]]
            r.e.append(f"{nm}: {w} x {h} px - cần {want}")
        if sp.get("even") and (w % 2 or h % 2):
            r.e.append(f"{nm}: {w} x {h} px - cạnh phải là số chẵn")
        kb = len(data) / 1024
        if kb > sp["max_kb"]:
            r.e.append(f"{nm}: {vn(kb, 0)} KB - vượt {sp['max_kb']} KB")
        if re.search(r"[^\x21-\x7e]", nm):
            r.i.append(f"{nm}: tên tệp có dấu/ khoảng trắng - đổi sang không dấu, gạch nối (01-chao.png)")
        if alpha is None:
            r.w.append(f"{nm}: không có kênh trong suốt - sticker cần nền trong suốt")
            continue
        if alpha == b"":
            if ext == "png":
                r.i.append(f"{nm}: không phân tích được điểm ảnh (PNG xen kẽ/ quá lớn/ kiểu màu ít gặp)")
            continue
        (x0, y0, x1, y1), clear = analyse(alpha, w, h)
        if x1 < 0:
            r.e.append(f"{nm}: ảnh trống hoàn toàn")
            continue
        if clear < 0.02:
            r.w.append(f"{nm}: gần như không có vùng trong suốt ({vn(clear * 100, 0)}%) - nền chưa xoá?")
        m = min(x0, y0, w - 1 - x1, h - 1 - y1)
        fill = max((x1 - x0 + 1) / w, (y1 - y0 + 1) / h)
        fills[nm] = fill
        if m == 0 and clear >= 0.02 and a.platform not in SMALL_VIEW:
            r.w.append(f"{nm}: hình chạm mép khung - viền/ bóng có thể bị cắt; chừa lề" + (f" ~{sp['pad']} px" if sp["pad"] else " vài px"))
        elif sp["pad"] and m < sp["pad"] * 0.6:
            r.w.append(f"{nm}: lề nhỏ nhất {m} px (< {sp['pad']} px khuyến nghị)")
        if fill < 0.6:
            r.w.append(f"{nm}: hình chỉ chiếm {vn(fill * 100, 0)}% cạnh khung - sticker sẽ trông bé; phóng cho gần đầy khung")
    if len(fills) >= 3:
        avg = sum(fills.values()) / len(fills)
        for nm, v in fills.items():
            if v < avg - 0.18:
                r.i.append(f"{nm}: nhỏ hơn hẳn các sticker khác trong bộ ({vn(v * 100, 0)}% so với trung bình {vn(avg * 100, 0)}%)")
    if a.platform in SMALL_VIEW:
        r.i.append(f"{sp['vi']} hiện ở khoảng {SMALL_VIEW[a.platform]} px - xem thử ở đúng cỡ đó (lệnh preview); chi tiết nhỏ và chữ sẽ mất")
    print(f"{sp['vi']}: {len(fs)} tệp")
    r.i.append("Thông số nền tảng có thể đã đổi - kiểm trang hướng dẫn chính thức trước khi nộp")
    return r.show()


# ---------- preview / export (trình duyệt) ----------
def browser():
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("LỖI cần Playwright: py -m pip install playwright (và Microsoft Edge)")
    return sync_playwright


def data_uri(f):
    mime = {".png": "image/png", ".webp": "image/webp", ".svg": "image/svg+xml", ".jpg": "image/jpeg", ".jpeg": "image/jpeg"}[f.suffix.lower()]
    return f"data:{mime};base64," + base64.b64encode(f.read_bytes()).decode()


def cmd_preview(a):
    fs = files_of(a.paths, {".png", ".webp", ".svg"})
    if not fs:
        sys.exit("LỖI không có tệp PNG/ WebP/ SVG nào")
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    bgs = [("#FFFFFF", "#222", "nền sáng"), ("#17212B", "#DDD", "nền tối"), ("#CFE3C8", "#222", "nền ảnh/ màu")]
    imgs = [(f.stem, data_uri(f)) for f in fs]
    rows = []
    for bg, fg, lb in bgs:
        cells = "".join(f'<figure><img src="{u}" style="width:150px;height:150px"><figcaption>{n}</figcaption></figure>' for n, u in imgs)
        rows.append(f'<section style="background:{bg};color:{fg}"><h2>{lb} · 150 px</h2><div class="g">{cells}</div></section>')
    for size in (64, 32, 20):
        cells = "".join(f'<img src="{u}" style="width:{size}px;height:{size}px">' for _, u in imgs)
        rows.append(f'<section style="background:#FFFFFF;color:#222"><h2>{size} px (cỡ emoji/ danh sách)</h2><div class="g s">{cells}</div>'
                    f'<div class="g s" style="background:#17212B;padding:8px;border-radius:6px;margin-top:8px">{cells}</div></section>')
    html = ('<!doctype html><html lang="vi"><meta charset="utf-8"><title>Xem thử sticker</title><style>body{margin:0;font-family:Segoe UI,Arial,sans-serif}'
            'section{padding:14px 20px}h2{font-size:12px;font-weight:600;margin:0 0 10px;opacity:.75}.g{display:flex;flex-wrap:wrap;gap:14px}.g.s{gap:10px}'
            'figure{margin:0;text-align:center}figcaption{font-size:10px;opacity:.7;margin-top:2px}img{object-fit:contain}</style>' + "".join(rows) + "</html>")
    (out / "preview.html").write_text(html, encoding="utf-8")
    with browser()() as p:
        br = _launch_browser(p, args=["--allow-file-access-from-files"])
        pg = br.new_page(viewport={"width": min(1400, max(520, 40 + len(fs) * 164)), "height": 800})
        pg.goto((out / "preview.html").resolve().as_uri())
        pg.wait_for_timeout(200)
        pg.screenshot(path=str(out / "preview.png"), full_page=True)
        br.close()
    print(f"-> {out}: preview.html, preview.png ({len(fs)} sticker trên 3 nền, cỡ 150/ 64/ 32/ 20 px)")
    print("THÔNG TIN Nhìn ở cỡ nhỏ nhất: còn nhận ra cảm xúc không? Trên nền tối: viền có giữ được hình không?")
    return 0


JS_EXPORT = """async ([src, W, H, pad, trim, mime, q, fit, even]) => {
  const img = new Image(); img.src = src; await img.decode();
  let iw = img.naturalWidth || 512, ih = img.naturalHeight || 512;
  const big = Math.max(1, Math.ceil(1024 / Math.max(iw, ih)));
  const c0 = document.createElement('canvas'); c0.width = iw * big; c0.height = ih * big;
  const x0 = c0.getContext('2d'); x0.drawImage(img, 0, 0, c0.width, c0.height);
  let bx = 0, by = 0, bw = c0.width, bh = c0.height;
  if (trim) {
    const d = x0.getImageData(0, 0, c0.width, c0.height).data;
    let l = c0.width, t = c0.height, r = -1, b = -1;
    for (let y = 0; y < c0.height; y++) for (let x = 0; x < c0.width; x++)
      if (d[(y * c0.width + x) * 4 + 3] > 8) { if (x < l) l = x; if (x > r) r = x; if (y < t) t = y; if (y > b) b = y; }
    if (r >= 0) { bx = l; by = t; bw = r - l + 1; bh = b - t + 1; }
  }
  const s = Math.min((W - 2 * pad) / bw, (H - 2 * pad) / bh);
  let dw = Math.round(bw * s), dh = Math.round(bh * s);
  let cw = W, ch = H;
  if (fit === 'within') { cw = dw + 2 * pad; ch = dh + 2 * pad; if (even) { cw += cw % 2; ch += ch % 2; } }
  const c = document.createElement('canvas'); c.width = cw; c.height = ch;
  const x = c.getContext('2d'); x.imageSmoothingQuality = 'high';
  x.drawImage(c0, bx, by, bw, bh, Math.round((cw - dw) / 2), Math.round((ch - dh) / 2), dw, dh);
  return [c.toDataURL(mime, q), cw, ch];
}"""


def cmd_export(a):
    r = Rep()
    sp = PLAT[a.platform]
    fs = files_of(a.paths, {".png", ".webp", ".svg"})
    if not fs:
        sys.exit("LỖI không có tệp PNG/ WebP/ SVG nào")
    fmt = a.format or sp["fmt"][0]
    if fmt not in sp["fmt"]:
        r.e.append(f"{sp['vi']} không nhận {fmt.upper()} (nhận {'/'.join(sp['fmt']).upper()})")
        return r.show()
    pad = sp["pad"] if a.pad is None else a.pad
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    n = 0
    with browser()() as p:
        br = _launch_browser(p)
        pg = br.new_page()
        pg.set_content("<html><body></body></html>")
        for f in fs:
            src = data_uri(f)
            q = 0.92
            while True:
                try:
                    uri, cw, ch = pg.evaluate(JS_EXPORT, [src, sp["w"], sp["h"], pad, not a.no_trim, f"image/{fmt}", q, sp["fit"], bool(sp.get("even"))])
                except Exception as ex:
                    r.e.append(f"{f.name}: không dựng được ({str(ex)[:80]})")
                    uri = None
                    break
                blob = base64.b64decode(uri.split(",", 1)[1])
                if len(blob) / 1024 <= sp["max_kb"] or fmt != "webp" or q <= 0.35:
                    break
                q -= 0.1
            if not uri:
                continue
            if not uri.startswith(f"data:image/{fmt}"):
                r.e.append(f"{f.name}: trình duyệt không xuất được {fmt.upper()}")
                continue
            name = re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFD", f.stem.lower()).encode("ascii", "ignore").decode()).strip("-") or f"sticker-{n + 1}"
            (out / f"{name}.{fmt}").write_bytes(blob)
            n += 1
            kb = len(blob) / 1024
            if kb > sp["max_kb"]:
                r.w.append(f"{name}.{fmt}: {vn(kb, 0)} KB vẫn vượt {sp['max_kb']} KB - giảm chi tiết/ số màu/ chuyển sắc trong hình gốc")
            elif fmt == "webp" and q < 0.9:
                r.i.append(f"{name}.{fmt}: nén ở chất lượng {vn(q * 100, 0)}% để đạt <= {sp['max_kb']} KB - xem lại viền và chuyển sắc")
            nat_small = f.suffix.lower() != ".svg"
            if nat_small:
                try:
                    w0, h0 = (png_alpha(f.read_bytes())[:2] if f.suffix.lower() == ".png" else webp_size(f.read_bytes()))
                    if max(w0, h0) < max(cw, ch) * 0.9:
                        r.w.append(f"{f.name}: nguồn {w0} x {h0} px nhỏ hơn cỡ xuất {cw} x {ch} - bị phóng to, sẽ nhoè; xuất lại từ tệp gốc lớn hơn/ vector")
                except Exception:
                    pass
        br.close()
    print(f"-> {out}: {n} tệp {fmt.upper()} cho {sp['vi']} (khung {sp['w']} x {sp['h']}, lề {pad} px{', không cắt nền thừa' if a.no_trim else ''})")
    r.i.append("Chạy lệnh check trên thư mục vừa xuất và xem thử bằng preview trước khi nộp")
    return r.show()


# ---------- layout (in) ----------
def cmd_layout(a):
    try:
        sw, sh = (float(x) for x in a.size.lower().split("x"))
        if a.paper.upper() in PAPER:
            pw, ph = PAPER[a.paper.upper()]
        else:
            pw, ph = (float(x) for x in a.paper.lower().split("x"))
        if min(sw, sh, pw, ph) <= 0 or a.gap < 0 or a.margin < 0 or a.bleed < 0:
            raise ValueError
    except ValueError:
        sys.exit('LỖI dùng --size 50x50 (mm) --paper A4|A3|SRA3|A5|210x297')
    best = None
    for rot in (False, True):
        w, h = (sh, sw) if rot else (sw, sh)
        cols = int((pw - 2 * a.margin + a.gap) // (w + a.gap))
        rows = int((ph - 2 * a.margin + a.gap) // (h + a.gap))
        if best is None or cols * rows > best[0]:
            best = (cols * rows, cols, rows, w, h, rot)
    n, cols, rows, w, h, rot = best
    if n <= 0:
        print(f"LỖI sticker {vn(sw)} x {vn(sh)} mm không vừa tờ {vn(pw)} x {vn(ph)} mm với lề {vn(a.margin)} mm")
        return 1
    used = n * sw * sh / (pw * ph) * 100
    print(f"Tờ {a.paper.upper()} ({vn(pw)} x {vn(ph)} mm): {cols} cột x {rows} hàng = {n} sticker {vn(sw)} x {vn(sh)} mm"
          + (" (xoay 90°)" if rot else "") + f"; khe {vn(a.gap)} mm, lề {vn(a.margin)} mm; dùng {vn(used, 0)}% diện tích tờ")
    if a.qty:
        print(f"  cần {math.ceil(a.qty / n)} tờ cho {a.qty} sticker")
    if a.gap < 2:
        print("CẢNH BÁO khe < 2 mm - dao bế lệch nhẹ sẽ cắt vào sticker bên cạnh; thường 2-3 mm trở lên")
    if a.gap < 2 * a.bleed:
        print(f"CẢNH BÁO khe {vn(a.gap)} mm nhỏ hơn 2 lần tràn lề ({vn(a.bleed)} mm) - vùng tràn của hai sticker kề nhau chồng lên nhau")
    if min(sw, sh) < 20:
        print("THÔNG TIN sticker < 20 mm: chữ và chi tiết phải rất đơn giản; hỏi xưởng cỡ bế nhỏ nhất")
    if a.out:
        tw, th = cols * w + (cols - 1) * a.gap, rows * h + (rows - 1) * a.gap
        ox, oy = (pw - tw) / 2, (ph - th) / 2
        rad = min(w, h) * (0.5 if a.shape == "circle" else 0.08 if a.shape == "rounded" else 0)
        o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{pw}mm" height="{ph}mm" viewBox="0 0 {pw} {ph}">',
             '<rect width="100%" height="100%" fill="#FFFFFF"/>', '<g id="bleed" fill="#E8F0FA" stroke="none">']
        cut = ['<g id="cut" fill="none" stroke="#E0218A" stroke-width="0.25">']
        for rr in range(rows):
            for cc in range(cols):
                x, y = ox + cc * (w + a.gap), oy + rr * (h + a.gap)
                o.append(f'<rect x="{x - a.bleed:.2f}" y="{y - a.bleed:.2f}" width="{w + 2 * a.bleed:.2f}" height="{h + 2 * a.bleed:.2f}" rx="{rad + a.bleed if rad else 0:.2f}"/>')
                cut.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{rad:.2f}"/>')
        o.append("</g>")
        o += cut + ["</g>",
                    f'<text x="{a.margin}" y="{ph - 2.5}" font-size="2.6" font-family="Arial" fill="#777">{n} x {vn(sw)}x{vn(sh)} mm - hong: duong cat be (lop cut); xanh: vung tran le {vn(a.bleed)} mm</text>', "</svg>"]
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text("\n".join(o), encoding="utf-8")
        print(f"-> {a.out}")
    print("THÔNG TIN Khổ in được, lề kẹp giấy, khe tối thiểu và dấu định vị dao bế tuỳ máy - xin khuôn của xưởng in.")
    return 0


def main():
    ap = argparse.ArgumentParser(description="Bộ công cụ sticker/ emoji")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("specs"); p.add_argument("--platform", choices=list(PLAT))
    p = sub.add_parser("plan"); p.add_argument("spec")
    p = sub.add_parser("check"); p.add_argument("paths", nargs="+"); p.add_argument("--platform", choices=list(PLAT), required=True)
    p = sub.add_parser("preview"); p.add_argument("paths", nargs="+"); p.add_argument("--out", default="out")
    p = sub.add_parser("export"); p.add_argument("paths", nargs="+"); p.add_argument("--platform", choices=list(PLAT), required=True)
    p.add_argument("--out", default="out"); p.add_argument("--format", choices=["png", "webp"]); p.add_argument("--pad", type=int)
    p.add_argument("--no-trim", action="store_true")
    p = sub.add_parser("layout"); p.add_argument("--size", required=True); p.add_argument("--paper", default="A4")
    p.add_argument("--gap", type=float, default=3); p.add_argument("--margin", type=float, default=8); p.add_argument("--bleed", type=float, default=1.5)
    p.add_argument("--shape", choices=["rect", "rounded", "circle"], default="rounded"); p.add_argument("--qty", type=int); p.add_argument("--out")
    a = ap.parse_args()
    return {"specs": cmd_specs, "plan": cmd_plan, "check": cmd_check, "preview": cmd_preview, "export": cmd_export, "layout": cmd_layout}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
