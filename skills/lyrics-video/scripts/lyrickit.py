"""Video lời bài hát từ một ảnh/ clip + tệp lời có mốc giờ. Ra MP4, hoặc từng lớp + spec.json cho CapCut.

    python lyrickit.py disc   anh.jpg --lyrics loi.srt --music nhac.mp3 --title "Tên bài" --artist "Ca sĩ" --sheet xem.jpg --draft
    python lyrickit.py card   anh.jpg --lyrics loi.lrc --music nhac.mp3 --music-in 42 --out video.mp4
    python lyrickit.py scroll anh.jpg --lyrics loi.srt --music nhac.mp3 --tilt 24 --out video.mp4
    python lyrickit.py cd     anh.jpg --lyrics loi.srt --music nhac.mp3 --title "Tên bài" --out video.mp4       # đĩa CD mở màn
    python lyrickit.py caro   nguoi.png --lyrics loi.srt --people nguoi2.png --sticker dan1.png,dan2.png --out video.mp4   # "mê x6" trong lời là chồng chữ
    python lyrickit.py card   anh.jpg --lyrics loi.srt --karaoke --out video.mp4     # tô màu từng chữ theo giờ
    python lyrickit.py disc   anh.jpg --lyrics loi.srt --capcut thu-muc --name "Tên dự án"

Lời: .srt, hoặc .lrc (đọc cả mốc từng chữ <phút:giây>). Mốc giờ tính theo bài gốc; --music-in tự trừ đi.
"""
import argparse
import math
import random
import re
import subprocess
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parents[2] / "capcut-draft" / "scripts"
if not (KIT / "layerkit.py").is_file():
    sys.exit(f"LỖI: cần skill capcut-draft cạnh skill này ({KIT / 'layerkit.py'})")
sys.path.insert(0, str(KIT))
import capkit  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
from layerkit import cv2  # noqa: E402  (báo cách cài nếu thiếu)
from layerkit import (FONT, Clip, Layer, blank, blur_time, clamp, common, cover, deliver, die, e_io, e_out, fade, from_pil, glow, load,  # noqa: E402
                      media_dur, mix, over, place, rgb, seg, show_from)


# ------------------------------------------------------------------ lời
def read_lyrics(path, shift, short=0.7):
    """[(bắt đầu, kết thúc, câu, [giây từng chữ])], đã trừ shift giây."""
    p = Path(path)
    if not p.is_file(): die(f"không thấy tệp lời {path}")
    s = p.read_text("utf-8-sig").replace("\r", "")
    rows = []
    if p.suffix.lower() == ".lrc":
        def sec(m, x): return int(m) * 60 + float(x)
        for ln in s.split("\n"):
            tags = re.findall(r"\[(\d+):(\d+(?:\.\d+)?)\]", ln)
            body = re.sub(r"\[[^\]]*\]", "", ln).strip()
            for m, x in tags:
                t, words, at = sec(m, x), [], []
                parts = re.split(r"<(\d+):(\d+(?:\.\d+)?)>", body)
                if len(parts) > 1:  # mốc từng chữ
                    for w in parts[0].split(): words.append(w); at.append(t)
                    for i in range(1, len(parts), 3):
                        for w in parts[i + 2].split(): words.append(w); at.append(sec(parts[i], parts[i + 1]))
                rows.append([t, None, " ".join(words) if len(parts) > 1 else body, at or None])
        rows.sort(key=lambda r: r[0])
        for i, r in enumerate(rows):  # hết câu khi câu sau (hoặc dòng trống) bắt đầu
            r[1] = min(rows[i + 1][0] if i + 1 < len(rows) else r[0] + 5, r[0] + 8)
    elif p.suffix.lower() == ".srt":
        t = r"(\d+):(\d+):(\d+)[,.](\d+)"
        for b in re.split(r"\n\s*\n", s):
            m = re.search(t + r"\s*-->\s*" + t + r"[^\n]*\n(.+)", b, re.S)
            if m:
                v = [int(x) for x in m.groups()[:8]]
                a, e = (v[k] * 3600 + v[k + 1] * 60 + v[k + 2] + v[k + 3] / 1000 for k in (0, 4))
                rows.append([a, e, " ".join(m[9].split()), None])
    else: die("tệp lời phải là .srt hoặc .lrc")
    out = []
    for a, e, tx, at in rows:
        a, e = a - shift, e - shift
        if not tx or e < 0 or e == 0 < shift: continue
        n = len(tx.split())
        at = [x - shift for x in at] if at else [a + (e - a) * 0.88 * i / n for i in range(n)]  # chia đều: mỗi chữ tiếng Việt một âm tiết
        out.append((max(0.0, a), e, tx, at))
    if not out: die(f"{path}: không có câu nào sau giây {shift:g} (cần mốc giờ)")
    out.sort(key=lambda r: r[0])
    for i, (a, e, tx, at) in enumerate(out[:-1]):
        nx = out[i + 1][0]
        if e > nx:  # hai câu không được hiện cùng lúc
            if e - nx > 0.05: print(f"  cảnh báo: câu '{tx[:24]}' đè giờ câu sau {e - nx:.1f}s, đã cho tắt sớm")
            out[i] = (a, nx, tx, at)
    for r in out:
        if r[1] - r[0] <= 0.02: print(f"  cảnh báo: bỏ câu '{r[2][:24]}' vì trùng giờ với câu sau")
    out = [r for r in out if r[1] - r[0] > 0.02]
    for a, e, tx, _ in out:
        if e - a < short: print(f"  cảnh báo: câu '{tx[:24]}' chỉ hiện {e - a:.1f}s, khó đọc kịp")
    return out


def wrap(tx, font, maxw):
    lines = [[]]
    for w in tx.split():
        if lines[-1] and font.getlength(" ".join(lines[-1] + [w])) > maxw: lines.append([])
        lines[-1].append(w)
    if len(lines) == 2 and len(lines[1]) == 1 and len(lines[0]) > 2: lines[1].insert(0, lines[0].pop())  # không để một chữ lẻ dòng
    return lines


def shrink(tx, lines, fits, most=3):
    """Câu dài hơn `most` dòng, hoặc có chữ rộng quá khung, thì thu nhỏ dần; dưới 60% thì báo tách câu."""
    k = 1.0
    while k > 0.6:
        ls = lines(k)
        if len(ls) <= most and all(fits(k, ln) for ln in ls): return k
        k -= 0.05
    print(f"  cảnh báo: câu '{tx[:24]}...' quá dài, chữ còn 60% cỡ; nên tách thành hai câu trong tệp lời")
    return 0.6


# ------------------------------------------------------------------ hình
def rounded(w, h, r):
    m = Image.new("L", (w * 4, h * 4), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w * 4 - 1, h * 4 - 1], r * 4, fill=255)
    return np.array(m.resize((w, h), Image.LANCZOS))


def masked(a, m): return cv2.multiply(a, cv2.merge([m] * 4), scale=1 / 255)


def paste(W, H, a, x, y):
    """Đặt ảnh nhỏ (góc trên trái x, y) vào khung trống."""
    out, x, y = blank(W, H), round(x), round(y)
    h, w = a.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 > x0 and y1 > y0: out[y0:y1, x0:x1] = a[y0 - y:y1 - y, x0 - x:x1 - x]
    return out


def shadow(m, pad, r, k):
    """Bóng đổ của mặt nạ m, nới thêm pad px mỗi bên."""
    m = cv2.GaussianBlur(cv2.copyMakeBorder(m, pad, pad, pad, pad, cv2.BORDER_CONSTANT), (0, 0), r)
    s = np.zeros((*m.shape, 4), np.uint8)
    s[..., 3] = (m * k).astype(np.uint8)
    return s


def vinyl(d):
    """Đĩa than đường kính d px; ảnh tròn đặt đè lên giữa."""
    S = d * 2
    y, x = np.mgrid[0:S, 0:S].astype(np.float32)
    x, y = x - S / 2 + 0.5, y - S / 2 + 0.5
    r = np.hypot(x, y) / (S / 2)
    groove = 20 + 7 * np.sin(r * 260) + 70 * np.maximum(0, np.cos(2 * (np.arctan2(y, x) - 0.9))) ** 10  # rãnh + hai vệt bóng đèn
    a = np.repeat(np.clip(groove, 8, 110).astype(np.uint8)[..., None], 4, 2)
    a[..., 3] = 255
    a = masked(a, (np.clip((1 - r) * S / 2, 0, 1) * 255).astype(np.uint8))
    return cv2.resize(a, (d, d), interpolation=cv2.INTER_AREA)


def round_pic(im, rim=0):
    """Ảnh vuông thành ảnh tròn, viền sáng mảnh rộng rim px."""
    d = im.shape[0]
    y, x = np.mgrid[0:d, 0:d].astype(np.float32)
    k = d / 2 - np.hypot(x - d / 2 + 0.5, y - d / 2 + 0.5)
    im = im.astype(np.float32)
    if rim: im += (np.array([205, 214, 226, 255], np.float32) - im) * (np.clip(rim - k + 0.5, 0, 1) * 0.85)[..., None]
    return masked(im.astype(np.uint8), (np.clip(k, 0, 1) * 255).astype(np.uint8))


def dim(a, k):
    b = cv2.convertScaleAbs(a, alpha=k)
    b[..., 3] = 255
    return b


def clock(s): return f"{int(s) // 60}:{int(s) % 60:02d}"


def one_line(im, x, y, s, size, color, maxw, font, anchor="lm"):
    while size > 8 and ImageFont.truetype(font, round(size)).getlength(s) > maxw: size *= 0.95
    ImageDraw.Draw(im).text((x, y), s, font=ImageFont.truetype(font, round(size)), fill=color, anchor=anchor)


def pill(d, x0, y0, x1, y1, r, c):
    if min(x1 - x0, y1 - y0) < 2 * r + 3: d.rectangle([x0, y0, x1, y1], fill=c)  # quá nhỏ để bo góc
    else: d.rounded_rectangle([x0, y0, x1, y1], r, fill=c)


def spectrum(a, sh, n):
    """Độ cao n cột sóng 0..1 theo từng khung hình, lấy từ nhạc; không có nhạc thì cho nhấp nhô."""
    f = max(1, round(sh.total * sh.fps)) + 1
    if not a.music:
        t, k = np.arange(f)[:, None] / sh.fps, np.arange(n)[None]
        return np.abs(np.sin(t * (3 + k % 4) + k * 1.7)) * (0.35 + 0.65 * np.abs(np.sin(k * 0.9 + 1)))
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a.music_in), "-t", str(sh.total + 0.2), "-i", a.music, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
    w, out = np.frombuffer(raw, np.int16).astype(np.float32) / 32768, np.zeros((f, n))
    if len(w) < 1024: return out
    edges = np.geomspace(3, 300, n + 1)
    for i in range(f):
        c = w[int(i / sh.fps * 16000):][:1024]
        if len(c) < 1024: break
        m = np.abs(np.fft.rfft(c * np.hanning(1024)))
        out[i] = [m[int(edges[j]):max(int(edges[j]) + 1, int(edges[j + 1]))].mean() * math.sqrt(edges[j]) for j in range(n)]
    out = np.sqrt(out / (0.7 * np.percentile(out, 97, axis=0) + 0.3 * np.percentile(out, 97) + 1e-6)).clip(0, 1)
    for i in range(1, f): out[i] = np.maximum(out[i], out[i - 1] - 0.09)  # rơi chậm
    return out


def players(a, sh, x0, x1, y, color, heart=True, base=0.0):
    """Trình phát dưới đĩa/ thẻ: sóng nhạc, vạch thời gian mảnh có chấm chạy, dãy nút. y là vị trí vạch."""
    W, H, total, w = sh.W, sh.H, sh.total, x1 - x0
    u, c, q = w / 100, (x0 + x1) / 2, 3
    big = Image.new("RGBA", (round(w * 1.2) * q, round(w * 0.62) * q), (0, 0, 0, 0))  # vẽ to gấp ba rồi thu lại cho nét mịn
    ox, oy, d = x0 - w * 0.1, y - w * 0.22, ImageDraw.Draw(big)
    def P(px, py): return ((px - ox) * q, (py - oy) * q)
    def poly(pts): d.polygon([P(*v) for v in pts], fill=color)
    def box(ax, ay, bx, by): d.rectangle([*P(ax, ay), *P(bx, by)], fill=color)
    def pen(k): return max(1, round(u * k * q))
    box(x0, y - max(0.5, u * 0.35), x1, y + max(0.5, u * 0.35))
    if heart:
        hx, hy = x0 + u * 5, y - u * 14
        pts = [(16 * math.sin(v) ** 3, -(13 * math.cos(v) - 5 * math.cos(2 * v) - 2 * math.cos(3 * v) - math.cos(4 * v))) for v in np.linspace(0, 6.29, 60)]
        d.line([P(hx + m * u * 0.19, hy + n * u * 0.19) for m, n in pts], fill=color, width=pen(0.7), joint="curve")
        for k in (-1, 0, 1): d.ellipse([*P(x1 - u * 5 + k * u * 2.2 - u * 0.5, hy - u * 0.5), *P(x1 - u * 5 + k * u * 2.2 + u * 0.5, hy + u * 0.5)], fill=color)
    yy, s = y + u * 20, u * 3
    d.ellipse([*P(c - u * 10.5, yy - u * 10.5), *P(c + u * 10.5, yy + u * 10.5)], outline=(*rgb(color), 150), width=pen(1))
    for k in (-1, 1):
        box(c + k * u * 2.6 - u * 1.2, yy - u * 5, c + k * u * 2.6 + u * 1.2, yy + u * 5)
        m = c + k * u * 22
        poly([(m - k * s, yy - s), (m - k * s, yy + s), (m + k * s * 0.5, yy)])
        box(m + k * s * 0.75 - u * 0.5, yy - s, m + k * s * 0.75 + u * 0.5, yy + s)
    e, m = u * 2.4, x0 + u * 9  # trộn bài: hai đường chéo có mũi tên
    for k in (-1, 1):
        d.line([P(m - e * 1.2, yy + k * e), P(m - e * 0.4, yy + k * e), P(m + e * 0.4, yy - k * e), P(m + e, yy - k * e)], fill=color, width=pen(0.7), joint="curve")
        poly([(m + e * 0.9, yy - k * e - e * 0.5), (m + e * 0.9, yy - k * e + e * 0.5), (m + e * 1.7, yy - k * e)])
    m, g = x1 - u * 9, e * 0.8  # lặp lại: hai nửa khung vuông có mũi tên
    for k in (-1, 1):
        d.line([P(m - k * e * 1.4, yy + k * e * 0.1), P(m - k * e * 1.4, yy - k * g), P(m + k * e * 0.8, yy - k * g)], fill=color, width=pen(0.7), joint="curve")
        poly([(m + k * e * 0.7, yy - k * g - e * 0.5), (m + k * e * 0.7, yy - k * g + e * 0.5), (m + k * e * 1.5, yy - k * g)])
    one_line(big, P(x1, 0)[0], P(0, y + u * 4.4)[1], clock(total), u * 4 * q, color, w * q, a.font, "rm")
    still = paste(W, H, cv2.resize(from_pil(big), (big.width // q, big.height // q), interpolation=cv2.INTER_AREA), ox, oy)
    n = 14 if heart else 44
    bars, bw = spectrum(a, sh, n), (w * 0.24 if heart else w * 0.94) / n
    bx, top, hh = (c - n * bw / 2 if heart else x0), y - (u * 2.5 if heart else u * 5), u * (11 if heart else 10)

    def run(t):
        im = np.zeros((H, W), np.uint8)
        for i, v in enumerate(bars[min(len(bars) - 1, round(t * sh.fps))]):
            X = bx + i * bw
            cv2.rectangle(im, (round(X * 8), round((top - hh * (0.06 + 0.94 * v)) * 8)), (round((X + bw * 0.4) * 8), round(top * 8)), 255, -1, cv2.LINE_AA, 3)
        X = mix(x0, x1, clamp(t / total))
        cv2.circle(im, (round(X * 8), round(y * 8)), round(u * 1.5 * 8), 255, -1, cv2.LINE_AA, 3)
        o = (im[..., None] * (np.array([*rgb(color), 255], np.float32) / 255)).astype(np.uint8)
        tx = Image.new("RGBA", (round(u * 24), round(u * 7)), (0, 0, 0, 0))
        one_line(tx, 0, tx.height / 2, clock(t), u * 4, color, w, a.font)
        return over(o, paste(W, H, from_pil(tx), x0, y + u * 4.4 - tx.height / 2))
    sh.overlays.append(Layer("trinh-phat", 0, total, lambda t: still, still=True))
    sh.overlays.append(Layer("thanh-chay", 0, total, run))


def rain(W, H, n, seed):
    rnd = random.Random(seed)
    drops = [(rnd.random(), rnd.random(), rnd.uniform(0.5, 1)) for _ in range(n)]

    def fn(t):
        im = np.zeros((H, W), np.uint8)
        for x, y, z in drops:
            yy = ((y + t * (1.0 if z > 0.75 else 0.5)) % 1) * H * 1.1 - H * 0.05  # số vòng nguyên mỗi 2 giây: lặp liền mạch
            L = H * 0.035 * z
            cv2.line(im, (round((x * W - L * 0.12) * 8), round((yy - L) * 8)), (round(x * W * 8), round(yy * 8)),
                     int(95 * z), max(1, round(W / 360 * z)), cv2.LINE_AA, 3)
        return cv2.merge([im] * 4)
    return fn


# ------------------------------------------------------------------ chữ
def put_lyrics(a, sh, ly, x, y, width, size):
    """Mặc định là chữ CapCut sửa được. --karaoke: dựng thành hình, tô màu từng chữ theo giờ."""
    W, H = sh.W, sh.H
    base = size * (1 if W >= H else min(1, H * 0.5625 / W))  # khung 4:5: chữ theo chiều cao
    if not a.karaoke:
        unit = capkit.font_unit(a.font) * W
        for s, e, tx, _ in ly:
            if s >= sh.total: break
            size = shrink(tx, lambda k: capkit.wrap(tx, a.font, base * k, width * W, unit)[0].split("\n"),
                          lambda k, ln: ImageFont.truetype(a.font, max(8, round(base * k * unit))).getlength(ln) <= W * 0.94) * base
            sh.texts.append({"text": tx, "start": sh.snap(s), "duration": max(0.1, sh.snap(min(e, sh.total)) - sh.snap(s)), "x": x, "y": y,
                             "size": size, "width": width, "color": a.color, "stroke": None, "font": a.font})
        return
    px, built = W * (0.036 if W >= H else 0.0058 * base), []
    for s, e, tx, at in ly:
        def font(k): return ImageFont.truetype(a.font, max(8, round(px * k)))
        f = font(shrink(tx, lambda k: [" ".join(v) for v in wrap(tx, font(k), W * width)], lambda k, ln: font(k).getlength(ln) <= W * 0.94))
        lh = f.size * 1.35
        lines, spans, k = wrap(tx, f, W * width), [], 0
        lay = [Image.new("RGBA", (W, H), (0, 0, 0, 0)) for _ in range(2)]
        for i, ws in enumerate(lines):
            ln = " ".join(ws)
            x0, yy = W * x - f.getlength(ln) / 2, H * y + (i - (len(lines) - 1) / 2) * lh
            for im, c in zip(lay, (a.color, a.accent)): ImageDraw.Draw(im).text((x0, yy), ln, font=f, fill=c, anchor="lm")
            for j, w in enumerate(ws):
                left = x0 + f.getlength(" ".join(ws[:j]) + (" " if j else ""))
                spans.append((at[k], round(yy - lh / 2), round(yy + lh / 2), left, left + f.getlength(w)))
                k += 1
        built.append((s, e, *(from_pil(im) for im in lay), spans))

    def fn(t):
        for s, e, plain, lit, spans in built:
            if s <= t < e:
                m = np.zeros((H, W), np.uint8)
                for i, (w0, ya, yb, xa, xb) in enumerate(spans):
                    w1 = spans[i + 1][0] if i + 1 < len(spans) else e
                    q = seg(t, w0, max(w0 + 0.08, min(w1, w0 + 0.6)))
                    if q > 0: m[max(0, ya):yb, max(0, round(xa - 2)):round(mix(xa, xb, q)) + (3 if q >= 1 else 0)] = 255
                return fade(cv2.add(masked(plain, 255 - m), masked(lit, m)), min(1, seg(t, s, s + 0.12), 1 - seg(t, e - 0.1, e)))
        return blank(W, H)
    sh.overlays.append(Layer("loi-karaoke", 0, sh.total, fn))


def reveal(a, sh, ly, x, y, width, px):
    """Lời hiện từ trái sang phải, đầu chữ có đốm sáng chạy theo."""
    W, H, built = sh.W, sh.H, []
    for s, e, tx, _ in ly:
        def font(k): return ImageFont.truetype(a.font_lyric, max(8, round(px * k)))
        f = font(shrink(tx, lambda k: [" ".join(v) for v in wrap(tx, font(k), W * width)], lambda k, ln: font(k).getlength(ln) <= W * width, 2))
        lines, im, lh = [" ".join(v) for v in wrap(tx, f, W * width)], Image.new("RGBA", (W, H), (0, 0, 0, 0)), f.size * 1.4
        spans, run_ = [], 0.0
        for i, ln in enumerate(lines):
            n, yy = f.getlength(ln), H * y + (i - (len(lines) - 1) / 2) * lh
            ImageDraw.Draw(im).text((W * x - n / 2, yy), ln, font=f, fill=a.color, anchor="lm")
            spans.append((run_, n, W * x - n / 2, yy))
            run_ += n
        built.append((s, e, glow(from_pil(im), a.accent, f.size * 0.22, 0.8), spans, run_, lh))
    xs, ys = np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32)

    def fn(t):
        for s, e, im, spans, full, lh in built:
            if not s <= t < e: continue
            head, soft = full * seg(t, s, s + min(1.1, (e - s) * 0.6)), px * 0.7
            m, spot = np.zeros((H, W), np.float32), None
            for a0, n, x0, yy in spans:
                p = head - a0
                if p <= 0: break
                row = np.clip((x0 + p - xs) / soft + 0.5, 0, 1) if p < n else np.ones(W, np.float32)
                m[max(0, round(yy - lh / 2)):round(yy + lh / 2)] = row
                if p < n: spot = (x0 + p, yy)
            out = masked(im, (m * 255).astype(np.uint8))
            if spot:
                g = np.exp(-((ys - spot[1]) / (px * 0.75)) ** 2)[:, None] * np.exp(-((xs - spot[0]) / (px * 0.6)) ** 2)[None]
                out = over((g[..., None] * 215 * np.array([0.86, 0.9, 1, 1], np.float32)).astype(np.uint8), out)
            return fade(out, 1 - seg(t, e - 0.15, e))
        return blank(W, H)
    sh.overlays.append(Layer("loi-hien-dan", 0, sh.total, fn))


def dust(W, H, n, seed):
    """Đốm sáng li ti trôi chậm."""
    rnd = random.Random(seed)
    ps = [(rnd.random(), rnd.random(), rnd.uniform(0.3, 1) ** 2, rnd.uniform(0, 6.3), rnd.choice((-1, 1))) for _ in range(n)]

    def fn(t):
        im = np.zeros((H, W), np.uint8)
        for x, y, z, ph, k in ps:
            X, Y = (x + k * t * 0.012 * z + 0.01 * math.sin(t + ph)) % 1, (y + t * 0.03 * z) % 1
            cv2.circle(im, (round(X * W * 8), round(Y * H * 8)), round(min(W, H) * (0.0012 + 0.003 * z) * 8), int(190 * (0.45 + 0.55 * math.sin(t * 1.6 + ph) ** 2)), -1, cv2.LINE_AA, 3)
        return cv2.merge([cv2.GaussianBlur(im, (0, 0), max(0.6, W / 1500))] * 4)
    return fn


# ------------------------------------------------------------------ bố cục
def disc(a, sh, ly):
    """Nền trắng, ảnh lớn bên phải tan sang trái, dải xám ngang, đĩa than có ảnh tròn xoay, cụm chữ lớn, trình phát màu đen."""
    W, H, T = sh.W, sh.H, sh.total
    wide = W >= H
    src = Clip(a.photo, W, H, sh.fps, a.start, T, a.focus)
    xx, yy = np.arange(W) / W, np.arange(H) / H
    def ease(v): return v * v * (3 - 2 * v)
    gx = ease(np.clip((xx - 0.34) / 0.26, 0, 1) if wide else np.clip((xx - 0.2) / 0.42, 0, 1))
    gy = np.ones(H) if wide else 1 - ease(np.clip((yy - 0.42) / 0.2, 0, 1))
    g = np.outer(gy, gx).astype(np.float32)[..., None]
    M = np.float32([[1, 0, round(W * a.shift)], [0, 1, 0]])  # dời chủ thể sang phải, nhường chỗ cho đĩa
    y0, y1 = (0.335, 0.665) if wide else (0.25, 0.39)
    base, fog, c = np.full((H, W, 4), (*rgb(a.bg), 255), np.float32), None, None
    base[round(H * y0):round(H * y1)] = (*rgb(a.band), 255)

    def back(t):
        im = cv2.warpAffine(src.at(t), M, (W, H), borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
        im = im * g + base * (1 - g)
        return (im if fog is None else im * (1 - fog) + c * fog).astype(np.uint8)
    still = back(0)
    lx, ly_, lw, size = (0.765, 0.82, 0.44, 5.4 * min(1, H * 4 / 3 / W)) if wide else (0.5, 0.6, 0.86, 10)
    q = still[round(H * (ly_ - 0.025)):round(H * (ly_ + 0.025)), round(W * max(0, lx - lw / 2)):round(W * min(1, lx + lw / 2)), :3].mean(2)
    if a.color == "auto": a.color = a.ink if q.mean() > 118 else "#FFFFFF"  # chữ đen trên vùng sáng, trắng trên vùng tối
    if q.std() > 32:  # chỗ đặt lời quá rối: phủ một màng mềm ngược màu chữ
        fog = np.outer(np.exp(-((yy - ly_) / 0.05) ** 4), np.exp(-((xx - lx) / (lw * 0.52)) ** 6)).astype(np.float32)[..., None] * 0.62
        c = np.array((*(rgb(a.bg) if sum(rgb(a.color)) < 380 else rgb(a.ink)), 255), np.float32)
        still = back(0)
    sh.scenes.append(Layer("nen", 0, T, (lambda t: still) if src.photo else back, still=src.photo))
    cx, cy, D = (W * 0.32, H * 0.505, round(min(H * 0.465, W * 0.35))) if wide else (W * 0.33, H * 0.32, round(min(W * 0.5, H * 0.28)))
    dsk, k = vinyl(D), round(D * 0.79)
    pic = round_pic(Clip(a.cover or a.photo, k, k, sh.fps, a.start, 0.1, a.focus).at(0))
    plate = paste(W, H, dsk, cx - D / 2, cy - D / 2)
    sh.overlays.append(Layer("dia", 0, T, lambda t: plate, still=True))
    sh.overlays.append(Layer("anh-xoay", 0, T, lambda t: place(pic, W, H, cx, cy, 1, t / a.turn * 360)))
    if a.title or a.artist:
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d, ws = ImageDraw.Draw(im), a.title.upper().split()
        z, ink, x, top = (H * 0.068, a.ink, W * 0.023, H * 0.058) if wide else (W * 0.085, a.ink, W * 0.06, H * 0.055)
        room = W * (0.4 if wide else 0.62)
        cut = min(range(1, len(ws)), key=lambda i: abs(len(" ".join(ws[:i])) - len(" ".join(ws[i:])))) if len(ws) > 1 else len(ws)
        l1, l2 = " ".join(ws[:cut]), " ".join(ws[cut:])
        while True:
            f = ImageFont.truetype(a.font_title, round(z))
            n1, n2 = f.getlength(l1), f.getlength(l2)
            if z < 10 or max(n1, n2 + z * 1.2) <= room: break
            z *= 0.95
        x2 = x + max(z * 1.2, n1 + z * 1.2 - n2) if l2 else x
        d.text((x, top), l1, font=f, fill=ink, anchor="lm")
        right = x + n1
        if l2:
            d.text((x2, top + z * 1.12), l2, font=f, fill=ink, anchor="lm")
            right = max(right, x2 + n2)
        for i, ln in enumerate(a.note.split("|")[:4] if a.note else []):  # mấy dòng chữ nhỏ cạnh dòng đầu
            ImageDraw.Draw(im).text((x + n1 + z * 0.15, top + z * (i - 1.4) * 0.25), ln.strip().upper(), font=ImageFont.truetype(a.font_title, max(7, round(z * 0.21))), fill=ink, anchor="lm")
        if a.artist:
            f3 = ImageFont.truetype(a.font_title, max(8, round(z * 0.44)))
            n3, y3 = f3.getlength(a.artist.upper()), top + z * (2.15 if l2 else 1.05)
            x3 = max(x + z * 0.3, right - n3 - z * 0.25)
            d.rectangle([x3 - z * 0.3, y3 - z * 0.27, x3 + n3 + z * 0.25, y3 + z * 0.27], fill=ink)
            d.text((x3, y3), a.artist.upper(), font=f3, fill=a.bg, anchor="lm")
        tag = from_pil(im)
        sh.overlays.append(Layer("cum-chu", 0, T, lambda t: tag, still=True))
    players(a, sh, *((W * 0.17, W * 0.465, H * 0.828) if wide else (W * 0.17, W * 0.83, H * 0.725)), a.ink)
    put_lyrics(a, sh, ly, lx, ly_, lw, size)


def card(a, sh, ly):
    """Nền là chính ảnh làm tối và đung đưa nhẹ, thẻ ảnh bo góc, ảnh tròn trượt ra sau thẻ và xoay, vạch thời gian lớn chạy ngang đáy."""
    W, H, T = sh.W, sh.H, sh.total
    wide = W >= H
    src = Clip(a.photo, W, H, sh.fps, a.start, T, a.focus)

    def back(t):
        z = 1 + 2.4 * a.sway
        sx = W * a.sway * math.sin(t * 2 * math.pi / 5)
        return dim(cv2.warpAffine(src.at(t), np.float32([[z, 0, (1 - z) * W / 2 + sx], [0, z, (1 - z) * H / 2]]), (W, H), borderMode=cv2.BORDER_REPLICATE), a.dim)
    quiet = src.photo and not a.sway
    still = back(0) if quiet else None
    sh.scenes.append(Layer("nen-toi", 0, T, (lambda t: still) if quiet else back, still=quiet))
    if a.dust: sh.overlays.append(Layer("dom-sang", 0, T, dust(W, H, a.dust, a.seed)))
    if a.rain: sh.overlays.append(Layer("mua", 0, T, rain(W, H, a.rain, a.seed)))
    S = round(min(H * 0.38, W * 0.25) if wide else min(W * 0.5, H * 0.3))
    x, y = (W * 0.087, H * 0.265) if wide else (W * 0.1, H * 0.17)
    pic = Clip(a.cover or a.photo, S, S, sh.fps, a.start, T, a.focus)
    ball = round_pic(pic.at(0), max(1.2, S * 0.012))

    def spin(t):  # nằm sau thẻ, trượt sang phải trong giây đầu; hết video tròn vòng xoay
        return place(ball, W, H, x + S * mix(0.5, 1.3, e_io(seg(t, 0, 1.2))), y + S / 2, 1, t / a.turn * 360)
    sh.overlays.append(Layer("anh-xoay", 0, T, spin))
    m, pad = rounded(S, S, S * 0.09), S // 6
    sd = paste(W, H, shadow(m, pad, S / 34, 0.85), x - pad, y - pad)

    def face(t): return over(sd, paste(W, H, masked(pic.at(t), m), x, y))
    one = face(0) if pic.photo else None
    sh.overlays.append(Layer("the-anh", 0, T, (lambda t: one) if pic.photo else face, still=pic.photo))
    players(a, sh, x + S * 0.05, x + S * 0.93, y + S * 1.17, a.color, heart=False)
    if a.title:
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        f = ImageFont.truetype(a.font_lyric, round(S * 0.105))
        n = min(f.getlength(a.title), W * 0.8)
        one_line(im, x + S * 0.09, y - S * 0.14, a.title, S * 0.105, a.color, W * 0.8, a.font_lyric)
        if a.artist: one_line(im, x + S * 0.09, y + S * 1.53, a.artist, S * 0.075, (*rgb(a.color), 190), S * 1.6, a.font_light)
        tag, xs = from_pil(im), np.arange(W)

        def typed(t):  # tên bài hiện dần từ trái sang
            k = seg(t, 0.1, 1.1)
            if k >= 1: return tag
            row = (np.clip((x + S * 0.09 + n * 1.05 * k - xs) / (S * 0.05), 0, 1) * 255).astype(np.uint8)
            return masked(tag, np.repeat(row[None], H, 0))
        sh.overlays.append(Layer("ten-bai", 0, T, typed))
    if a.karaoke or a.plain: put_lyrics(a, sh, ly, *((0.62, 0.78, 0.5, 9) if wide else (0.5, 0.68, 0.84, 11)))
    else: reveal(a, sh, ly, *((0.62, 0.78, 0.5, H * 0.056) if wide else (0.5, 0.68, 0.84, W * 0.064)))
    line, th, R = H * (0.953 if wide else 0.8), max(2, round(min(W, H) * 0.008)), min(W, H) * 0.032
    bar = blank(W, H)
    bar[round(line - th / 2):round(line - th / 2) + th] = (*rgb(a.color), 255)
    sh.overlays.append(Layer("vach-duoi", 0, T, lambda t: bar, still=True))
    knob = round_pic(np.full((round(R * 2), round(R * 2), 4), (*rgb(a.color), 255), np.uint8))
    sh.overlays.append(Layer("cham-duoi", 0, T, lambda t: place(knob, W, H, W * clamp(t / T), line)))


def scroll(a, sh, ly):
    """Cột lời nghiêng 3D nằm SAU LƯNG nhân vật ở mép trái: câu đang hát to, đậm, tô màu theo tiếng hát, các câu sau nhỏ và mờ."""
    W, H, T = sh.W, sh.H, sh.total
    wide = W >= H
    src = Clip(a.photo, W, H, sh.fps, a.start, T, a.focus)
    MX = np.float32([[1, 0, round(W * a.shift)], [0, 1, 0]])  # dời nhân vật sang phải cho lộ cột lời
    def move(im):
        if not a.shift: return im
        if im.ndim == 2: return cv2.warpAffine(im, MX, (W, H))
        k, o = round(W * a.shift), cv2.warpAffine(im, MX, (W, H), borderMode=cv2.BORDER_REPLICATE)
        o[:, :k] = cv2.GaussianBlur(o, (0, 0), W / 30)[:, :k]  # phần lộ ra: kéo màu mép ảnh rồi làm mờ
        return o
    if a.no_cut: man = None
    else:
        f = Path(__file__).resolve().parents[2] / "subject-text-video" / "scripts"
        if not (f / "subjectkit.py").is_file(): die(f"scroll cần skill subject-text-video để tách nhân vật ({f}); hoặc thêm --no-cut")
        sys.path.insert(0, str(f))
        from subjectkit import Matte
        mt = Matte(argparse.Namespace(**{**vars(a), "clip": a.photo}), src, W, H, 1 if src.photo else T)
        def man(t): return move(cv2.convertScaleAbs(cv2.subtract(mt.at(t), 45), alpha=255 / 150))

    def back(t):  # chỉ làm tối phần nền sau lưng
        im = move(src.at(t))
        d = dim(im, a.dim)
        return d if man is None else over(d, masked(im, man(t)))
    m0 = man(0) if man and src.photo else None
    if m0 is not None and not 0.03 < (m0 > 127).mean() < 0.95: print("  cảnh báo: không tách được nhân vật rõ; lời có thể bị che lạ, thử --no-cut")
    m1 = man(0) if man else None
    if m1 is not None and (m1[round(H * 0.18):round(H * 0.45), round(W * 0.03):round(W * 0.3)] > 127).mean() > 0.35:
        print("  cảnh báo: nhân vật che cột lời bên trái; chọn ảnh có người lệch phải, hoặc --shift 0.12, hoặc --no-cut")
    still = back(0) if src.photo else None
    sh.scenes.append(Layer("nen", 0, T, (lambda t: still) if src.photo else back, still=src.photo))
    px, maxw, x0 = W * (0.03 if wide else 0.05), W * a.column, W * 0.035
    def font(k, bold): return ImageFont.truetype(a.font if bold else a.font_light, max(8, round(px * k)))
    items, y = [], 0.0
    for s, e, tx, at in ly:
        if s >= T: break
        z = 1.18 * shrink(tx, lambda k: [" ".join(v) for v in wrap(tx, font(1.18 * k, True), maxw)], lambda k, ln: font(1.18 * k, True).getlength(ln) <= maxw * 1.05, 3)
        f = font(z, True)
        lines, lh = wrap(tx, f, maxw), f.size * 1.3
        hh, ims, spans, k = round(lh * len(lines) + f.size * 0.3), [], [], 0
        for c, ft in ((a.color, font(z / 1.18, False)), (a.color, f), (a.accent, f)):  # câu chờ, câu đang hát, phần đã hát
            im = Image.new("RGBA", (round(maxw * 1.12), hh), (0, 0, 0, 0))
            for i, ws in enumerate(lines): ImageDraw.Draw(im).text((f.size * 0.1, lh * (i + 0.6)), " ".join(ws), font=ft, fill=c, anchor="lm")
            ims.append(from_pil(im))
        for i, ws in enumerate(lines):
            for j, w in enumerate(ws):
                left = f.size * 0.1 + f.getlength(" ".join(ws[:j]) + (" " if j else ""))
                spans.append((at[k], round(lh * i), round(lh * (i + 1.1)), left, left + f.getlength(w)))
                k += 1
        items.append((s, e, y, hh, ims, spans))
        y += hh + px * 0.55
    M = None
    if a.tilt:  # xoay quanh trục đứng ở mép trái cột chữ: phía phải lùi xa
        r, far, q = math.radians(a.tilt), W * 1.15, []
        for qx, qy in ((0, 0), (W, 0), (W, H), (0, H)):
            X, Y = qx - x0, qy - H * 0.42
            z = far / (far + X * math.sin(r))
            q.append((x0 + X * math.cos(r) * z, H * 0.42 + Y * z))
        M = cv2.getPerspectiveTransform(np.float32([(0, 0), (W, 0), (W, H), (0, H)]), np.float32(q))
    yy = np.arange(H) / H
    edge = np.repeat((np.clip((yy - 0.1) / 0.06, 0, 1) * np.clip((0.96 - yy) / 0.2, 0, 1) * 255).astype(np.uint8)[:, None], W, 1)
    head = None
    if a.title:
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        one_line(im, x0, H * 0.045, a.title, px * 1.1, a.color, W * 0.9, a.font)
        if a.artist: one_line(im, x0, H * 0.085, a.artist, px * 0.75, (*rgb(a.color), 190), W * 0.8, a.font_light)
        head = from_pil(im)

    def pos(t):  # tâm câu đang hát; trượt sang câu mới trong 0,45 giây
        v = items[0][2] + items[0][3] / 2
        for it in items[1:]: v = mix(v, it[2] + it[3] / 2, e_out(seg(t, it[0] - 0.12, it[0] + 0.33)))
        return v

    def fn(t):
        c, out = pos(t), blank(W, H)
        for i, (s, e, y1, hh, ims, spans) in enumerate(items):
            top = H * 0.27 + y1 - c
            if top > H or top + hh < 0: continue
            nx = items[i + 1][0] if i + 1 < len(items) else T + 1
            on, gone = seg(t, s - 0.12, s + 0.18) * (1 - seg(t, nx - 0.12, nx + 0.18)), seg(t, nx - 0.12, nx + 0.4)
            row = fade(ims[0], mix(0.72, 0.3, gone) * (1 - on))
            if on > 0:
                m = np.zeros(ims[0].shape[:2], np.uint8)
                for j, (w0, ya, yb, xa, xb) in enumerate(spans):
                    w1 = spans[j + 1][0] if j + 1 < len(spans) else e
                    k = seg(t, w0, max(w0 + 0.08, min(w1, w0 + 0.6)))
                    if k > 0: m[ya:yb, round(max(0, xa - 2)):round(mix(xa, xb, k)) + (3 if k >= 1 else 0)] = 255
                row = cv2.add(row, fade(cv2.add(masked(ims[1], 255 - m), masked(ims[2], m)), on))
            out = cv2.add(out, paste(W, H, row, x0, top))
        out = masked(out, edge)
        if head is not None: out = cv2.add(out, head)
        out = glow(out, a.glow, W / 110, 0.75)
        if M is not None: out = cv2.warpPerspective(out, M, (W, H), flags=cv2.INTER_LINEAR)
        return out if man is None else masked(out, 255 - (m0 if m0 is not None else man(t)))
    sh.overlays.append(Layer("loi-cuon", 0, T, fn))


def cd_disc(d):
    """Đĩa CD bạc ánh cam, xanh, lõi tối; đường kính d px."""
    S = d * 2
    y, x = np.mgrid[0:S, 0:S].astype(np.float32)
    x, y = x - S / 2 + 0.5, y - S / 2 + 0.5
    r, an = np.hypot(x, y) / (S / 2), np.arctan2(y, x)
    im = np.full((S, S, 3), 236, np.float32)
    for deg, wide, c in ((-122, 11, (252, 214, 184)), (-100, 9, (204, 222, 233)), (-60, 10, (208, 226, 238)), (-20, 24, (252, 252, 255)), (24, 8, (214, 228, 236)), (-160, 14, (250, 250, 252))):
        q = np.angle(np.exp(1j * (2 * (an - math.radians(deg))))) / 2  # hai cánh đối xứng qua tâm
        im += (np.array(c, np.float32) - im) * (np.exp(-(q / math.radians(wide)) ** 2) * 0.9)[..., None]
    im *= (1 - 0.1 * np.clip((r - 0.95) / 0.05, 0, 1))[..., None]
    hub = np.clip((0.33 - r) * S / 4, 0, 1)[..., None]
    im = im * (1 - hub) + 150 * hub
    hub = np.clip((0.3 - r) * S / 4, 0, 1)[..., None]
    im = im * (1 - hub) + np.array([24, 24, 27], np.float32) * hub
    a = np.dstack([im, np.full((S, S), 255, np.float32)]).clip(0, 255).astype(np.uint8)
    return cv2.resize(masked(a, (np.clip((1 - r) * S / 2, 0, 1) * 255).astype(np.uint8)), (d, d), interpolation=cv2.INTER_AREA)


def opening(a, sh):
    """Màn mở 2,1 giây: đĩa CD trồi lên trên nền đen, xoay qua lại giữa hai chữ, ánh sáng xanh loé trắng rồi tan ra bố cục."""
    W, H = sh.W, sh.H
    u = min(W, H)
    D = round(u * 0.337)
    pad, base = round(D * 0.2), cd_disc(D)
    halo = cv2.GaussianBlur(cv2.copyMakeBorder(base[..., 3], pad, pad, pad, pad, cv2.BORDER_CONSTANT), (0, 0), D * 0.055)
    halo = cv2.merge([cv2.convertScaleAbs(halo, alpha=0.62)] * 4)
    words = []
    for w in (a.words.split("|") + ["", ""])[:2]:
        im = Image.new("RGBA", (D, D), (0, 0, 0, 0))
        f, z = None, D * 0.17
        while w.strip():
            f = ImageFont.truetype(a.font_title, max(8, round(z)))
            if z <= 8 or f.getlength(w.strip()) <= D * 0.28: break
            z *= 0.95
        if f: ImageDraw.Draw(im).text((D / 2, D / 2), w.strip(), font=f, fill="#FFFFFF", anchor="mm", stroke_width=max(0, round(z / 40)), stroke_fill="#FFFFFF")
        words.append(from_pil(im))
    h2, w2 = 180, round(180 * W / H)
    yy, xx = np.mgrid[0:h2, 0:w2].astype(np.float32)
    xx, yy = xx / w2, yy / h2
    beats = ((0.86, 1.28, 0, 1), (1.46, 1.88, 1, -1))  # lúc hiện chữ, chiều mũi tên

    def light(k):
        def ball(x, y, rx, ry): return np.exp(-((xx - x) / rx) ** 2 - ((yy - y) / ry) ** 2)[..., None]
        im = np.array([34, 50, 92], np.float32) * clamp(k * 2.2) * (0.55 + 0.45 * (1 - xx[..., None] * 0.6))
        im = im + np.array([120, 158, 186], np.float32) * ball(0.36 - 0.06 * k, 0.95 - 0.35 * k, 0.1 + 0.26 * k, 0.15 + 0.75 * k) * clamp(k * 1.8)
        im = im + 235 * ball(0.43, 1.06 - 0.1 * k, 0.06 + 0.3 * k ** 1.5, 0.05 + 0.5 * k ** 2) * clamp(k * 2) + 90 * ball(0, 0.3, 0.05, 0.4) * clamp(k * 2)
        im += (np.array([250, 250, 255], np.float32) - im) * clamp((k - 0.8) / 0.2) ** 1.3
        return cv2.resize(im.clip(0, 255), (W, H), interpolation=cv2.INTER_CUBIC).clip(0, 255)

    def raw(t):
        k = clamp((t - 1.85) / 0.25)
        im = blank(W, H, "#000000")
        if k: im[..., :3] = light(k).astype(np.uint8)
        p = clamp((t - 0.2) / 0.8)
        if p <= 0: return im
        cy = H * 0.5 + (H * 0.5 + D * 0.72) * (1 - p) ** 3
        rot = 62 * (e_io(seg(t, 0.94, 1.2)) - e_io(seg(t, 1.48, 1.74)))
        im = over(im, place(halo, W, H, W / 2, cy))
        im = over(im, place(base, W, H, W / 2, cy, 1, rot))
        if k:  # lõi đĩa trong dần, thấy ánh sáng phía sau
            m = np.zeros((H, W), np.uint8)
            cv2.circle(m, (round(W * 4), round(cy * 8)), round(D * 0.15 * 8), 255, -1, cv2.LINE_AA, 3)
            im[..., :3] = (im[..., :3] + (light(k) - im[..., :3]) * (m[..., None] / 255 * 0.8 * clamp(k * 1.6))).clip(0, 255).astype(np.uint8)
        for (s, e, i, way) in beats:
            v = min(seg(t, s, s + 0.1), 1 - seg(t, e - 0.12, e))
            if v <= 0 or not words[i].any(): continue
            im = over(im, fade(place(words[i], W, H, W / 2, cy), v))
            q = clamp((t - s) / (e - s - 0.04))
            head = mix(18, 168, q) if way > 0 else mix(150, -4, q)
            m, R = np.zeros((H, W), np.uint8), D * 0.6
            an = np.radians(head - way * np.linspace(0, 42, 22))
            pts = np.stack([W / 2 + R * np.cos(an), cy + R * np.sin(an)], 1)
            for n in range(21): cv2.line(m, tuple(int(c * 8) for c in pts[n]), tuple(int(c * 8) for c in pts[n + 1]), int(225 * (1 - n / 21)), max(1, round(D * 0.009)), cv2.LINE_AA, 3)
            for g in (150, -150):
                b = an[0] + way * math.pi / 2 + math.radians(g)
                tip = pts[0] + D * 0.05 * np.array([math.cos(b), math.sin(b)])
                cv2.line(m, tuple(int(c * 8) for c in pts[0]), tuple(int(c * 8) for c in tip), 225, max(1, round(D * 0.009)), cv2.LINE_AA, 3)
            im = over(im, fade(cv2.merge([m] * 4), v))
        if k > 0.84: im[..., :3] = (im[..., :3] + (252.0 - im[..., :3]) * clamp((k - 0.84) / 0.18)).clip(0, 255).astype(np.uint8)
        return im

    def fn(t):
        if t >= OPEN:
            return fade(blank(W, H, "#FCFCFF"), (1 - seg(t, OPEN + 0.03, OPEN + 0.45)) ** 1.5)
        return blur_time(raw, t, 0.5 / sh.fps, 5) if 0.2 < t < 0.6 else raw(t)
    sh.overlays.append(Layer("mo-dau", 0, sh.snap(OPEN + 0.5), fn))


def deck(a, sh, x0, x1, y):
    """Trình phát mảnh: tên bài, tim, khung lời, vạch thời gian, năm nút không viền. y là vị trí vạch."""
    W, H, T, w = sh.W, sh.H, sh.total, x1 - x0
    u, q = w / 100, 3
    big = Image.new("RGBA", (round(w * 1.1) * q, round(w * 0.6) * q), (0, 0, 0, 0))
    ox, oy, d, ink = x0 - w * 0.05, y - w * 0.28, ImageDraw.Draw(big), a.ink
    def P(px, py): return ((px - ox) * q, (py - oy) * q)
    def ln(pts, k=0.9): d.line([P(*v) for v in pts], fill=ink, width=max(1, round(u * k * q)), joint="curve")
    def text(px, py, s, z, anchor, f=a.font, room=50): one_line(big, *P(px, py), s, u * z * q, ink, u * room * q, f, anchor)
    if a.title: text(x0, y - u * 16.5, a.title, 6, "lm", room=66)
    if a.artist: text(x0, y - u * 9.5, a.artist, 4.4, "lm", room=66)
    hx, hy = x0 + u * 74, y - u * 14
    ln([(hx + 16 * math.sin(v) ** 3 * u * 0.2, hy - (13 * math.cos(v) - 5 * math.cos(2 * v) - 2 * math.cos(3 * v) - math.cos(4 * v)) * u * 0.2) for v in np.linspace(0, 6.29, 60)])
    bx, r = x1 - u * 4, u * 3
    ln([(bx + r * math.cos(v), hy + r * math.sin(v)) for v in np.linspace(0.75 * math.pi, 2.6 * math.pi, 40)] + [(bx - r * 1.05, hy + r * 1.05), (bx + r * math.cos(0.75 * math.pi), hy + r * math.sin(0.75 * math.pi))])
    for k in (-0.35, 0.35): ln([(bx - r * 0.5, hy + r * k), (bx + r * 0.5, hy + r * k)], 0.7)
    ln([(x0, y), (x1, y)], 0.8)
    text(x1, y + u * 5, clock(T), 3.8, "rm")
    yy, s = y + u * 23, u * 2.8
    for k in (-1, 1): d.rectangle([*P((x0 + x1) / 2 + k * u * 2.3 - u * 1.3, yy - u * 4.2), *P((x0 + x1) / 2 + k * u * 2.3 + u * 1.3, yy + u * 4.2)], fill=ink)
    for k in (-1, 1):
        m = (x0 + x1) / 2 + k * u * 24
        d.polygon([P(m - k * s, yy - s), P(m - k * s, yy + s), P(m + k * s * 0.7, yy)], fill=ink)
        d.rectangle([*P(m + k * s * 0.85 - u * 0.5, yy - s), *P(m + k * s * 0.85 + u * 0.5, yy + s)], fill=ink)
    m = x0 + u * 3.5
    ln([(m + s * 0.9 * math.cos(v), yy + s * 0.9 * math.sin(v)) for v in np.linspace(0.2, 5.4, 30)])
    d.polygon([P(m + s * 0.2, yy - s * 1.1), P(m + s * 1.2, yy - s * 1.1), P(m + s * 0.95, yy - s * 0.1)], fill=ink)
    m = x1 - u * 3.5
    for k in (-0.8, 0, 0.8): ln([(m - s * (0.1 if k == 0 else 1), yy + s * k), (m + s, yy + s * k)])
    d.polygon([P(m - s, yy - s * 0.4), P(m - s, yy + s * 0.4), P(m - s * 0.4, yy)], fill=ink)
    still = paste(W, H, cv2.resize(from_pil(big), (big.width // q, big.height // q), interpolation=cv2.INTER_AREA), ox, oy)

    def run(t):
        im = np.zeros((H, W), np.uint8)
        cv2.circle(im, (round(mix(x0, x1, clamp(t / T)) * 8), round(y * 8)), round(u * 1.2 * 8), 255, -1, cv2.LINE_AA, 3)
        tx = Image.new("RGBA", (round(u * 24), round(u * 7)), (0, 0, 0, 0))
        one_line(tx, 0, tx.height / 2, clock(t), u * 3.8, ink, w, a.font)
        return over((im[..., None] * (np.array([*rgb(ink), 255], np.float32) / 255)).astype(np.uint8), paste(W, H, from_pil(tx), x0, y + u * 5 - tx.height / 2))
    sh.overlays.append(Layer("trinh-phat", 0, T, lambda t: still, still=True))
    sh.overlays.append(Layer("thanh-chay", 0, T, run))


def column(a, sh, ly, x, y, width, step, rows=8, keep=2):
    """Cột lời nhỏ: câu đang hát in đậm; hát tới câu thứ ba thì cả cột trượt lên từng dòng."""
    W, H, px, items = sh.W, sh.H, step * 0.56, []
    f = ImageFont.truetype(a.font, max(8, round(px)))
    k = clamp(W * width * 0.98 / max(f.getlength(v[2]) for v in ly), 0.75, 1)  # cả cột một cỡ chữ; câu quá dài xuống hai dòng
    for s, _, tx, _ in ly:
        pair = []
        for fn_, c in ((a.font_light, (*rgb(a.ink), 215)), (a.font, (*rgb(a.ink), 255))):
            f = ImageFont.truetype(fn_, max(8, int(px * k) if k < 1 else round(px)))
            ls = [" ".join(v) for v in wrap(tx, f, W * width)]
            while len(ls) > 1 and (len(ls) > 2 or max(f.getlength(v) for v in ls) > W * width) and f.size > 8:
                f = ImageFont.truetype(fn_, f.size - 1)
                ls = [" ".join(v) for v in wrap(tx, f, W * width)]
            if len(ls) > 1: f = ImageFont.truetype(fn_, min(f.size, max(8, round(step * 0.4))))
            im = Image.new("RGBA", (round(W * width * 1.1), round(step * 1.1)), (0, 0, 0, 0))
            for i, v in enumerate(ls): ImageDraw.Draw(im).text((im.width / 2, im.height / 2 + (i - (len(ls) - 1) / 2) * f.size * 1.12), v, font=f, fill=c, anchor="mm")
            pair.append(from_pil(im))
        items.append((s, *pair))

    def fn(t):
        i = max([0] + [n for n, v in enumerate(items) if v[0] - 0.1 <= t])
        pos = i - 1 + e_io(seg(t, items[i][0] - 0.1, items[i][0] + 0.32)) if i else 0.0
        top, out = clamp(pos - keep, 0, max(0, len(items) - rows)), blank(W, H)
        for n, (_, thin, bold) in enumerate(items):
            slot = n - top
            v = min(clamp(1 + slot), clamp(rows - slot))
            if v <= 0: continue
            b = clamp(1 - abs(n - pos))
            pic = cv2.addWeighted(thin, (1 - b) * v, bold, b * v, 0)
            out = over(out, place(pic, W, H, W * x, y + slot * step))
        return out
    sh.overlays.append(Layer("cot-loi", 0, sh.total, fn))


def cd(a, sh, ly):
    """Đĩa CD mở màn, loé trắng, rồi trang nhạc: tên bài chuyển màu, cột lời nhỏ, đĩa than có ảnh xoay, trình phát, ảnh lớn bên phải."""
    W, H, T = sh.W, sh.H, sh.total
    wide = W >= H
    src = Clip(a.photo, W, H if wide else round(H * 0.46), sh.fps, a.start, T, a.focus)
    ph = src.at(0).shape[0]
    xx, yy = np.arange(W) / W, np.arange(H) / H
    def ease(v): return v * v * (3 - 2 * v)
    g = np.outer(np.ones(H), ease(np.clip((xx - 0.27) / 0.29, 0, 1))) if wide else np.outer(1 - ease(np.clip((yy - 0.25) / 0.15, 0, 1)), np.ones(W))
    g = g.astype(np.float32)[..., None]
    lit = 0.88 + 0.12 * np.exp(-((xx[None] - 0.27) / 0.24) ** 2 - ((yy[:, None] - 0.5) / 0.55) ** 2)
    base = np.dstack([np.array(rgb(a.bg), np.float32) * lit[..., None], np.full((H, W, 1), 255)]).astype(np.float32)
    M = np.float32([[1, 0, round(W * a.shift) if wide else 0], [0, 1, 0]])

    def back(t):
        im = cv2.warpAffine(src.at(t), M, (W, ph), borderMode=cv2.BORDER_REPLICATE)
        if ph < H: im = cv2.copyMakeBorder(im, 0, H - ph, 0, 0, cv2.BORDER_REPLICATE)
        return (im * g + base * (1 - g)).astype(np.uint8)
    still = back(0)
    sh.scenes.append(Layer("nen", 0, T, (lambda t: still) if src.photo else back, still=src.photo))
    cx, cy, D = (W * 0.348, H * 0.498, round(H * 0.45)) if wide else (W * 0.29, H * 0.592, round(min(W * 0.44, H * 0.235)))
    k = round(D * 0.52)
    pic, plate = round_pic(Clip(a.cover or a.photo, k, k, sh.fps, a.start, 0.1, a.focus).at(0)), paste(W, H, vinyl(D), cx - D / 2, cy - D / 2)
    sh.overlays.append(Layer("dia", 0, T, lambda t: plate, still=True))
    sh.overlays.append(Layer("anh-xoay", 0, T, lambda t: place(pic, W, H, cx, cy, 1, (t - OPEN * a.opening) / a.turn * 360)))
    x0, x1, ys, zs = (W * 0.036, W * 0.374, (H * 0.088, H * 0.178, H * 0.241), (H * 0.098, H * 0.062)) if wide else (W * 0.06, W * 0.94, (H * 0.392, H * 0.437, H * 0.466), (W * 0.105, W * 0.062))
    m, right = Image.new("L", (W, H), 0), x1

    def spaced(s, y, z, gap, end=None):  # chữ giãn cách, vừa bề ngang; trả về mép phải
        while True:
            f = ImageFont.truetype(a.font_title, max(8, round(z)))
            n = sum(f.getlength(c) + z * gap for c in s) - z * gap
            if n <= x1 - x0 or z <= 8: break
            z *= 0.96
        x = max(x0, end - n) if end else x0
        for c in s:
            ImageDraw.Draw(m).text((x, y), c, font=f, fill=255, anchor="lm")
            x += f.getlength(c) + z * gap
        return x - z * gap
    if a.title: right = spaced(a.title.upper(), ys[0], zs[0], 0.13)
    if a.artist: right = spaced(a.artist.upper(), ys[1], zs[1], 0.08, x0 + max(W * 0.22, (right - x0) * 0.8))
    if a.title or a.artist:
        q = np.clip((np.arange(W) - x0) / (x1 - x0), 0, 1)[:, None] ** 0.8
        c = np.array(rgb(a.accent), np.float32)
        row = np.concatenate([(c + (255 - c) * 0.62) * (1 - q) + c * q, np.full((W, 1), 255)], 1)  # nhạt bên trái, đậm dần sang phải
        tag = masked(np.repeat(row[None], H, 0).astype(np.uint8), np.array(m))
        lab = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        hh, f = (H * 0.0115 if wide else W * 0.014), None
        f = ImageFont.truetype(a.font_light, max(7, round(hh * 1.25)))
        s = " ".join((a.note.split("|")[0].strip() or "LYRIC VIDEO").upper())
        n = f.getlength(s) + hh * 3
        xr = max(x0 + n, right - W * 0.02)
        ImageDraw.Draw(lab).rectangle([xr - n, ys[2] - hh, xr, ys[2] + hh], fill=a.ink)
        ImageDraw.Draw(lab).text((xr - n / 2, ys[2]), s, font=f, fill="#FFFFFF", anchor="mm")
        tag = over(tag, from_pil(lab))
        sh.overlays.append(Layer("cum-chu", 0, T, lambda t: tag, still=True))
    column(a, sh, ly, *((0.129, H * 0.33, 0.175, H * 0.0415) if wide else (0.755, H * 0.5, 0.4, H * 0.0265)))
    deck(a, sh, *((W * 0.231, W * 0.466, H * 0.846) if wide else (W * 0.2, W * 0.8, H * 0.792)))
    if a.opening: opening(a, sh)


# ------------------------------------------------------------------ caro: từ lặp xếp chồng trên nền ô bàn cờ
HITS = (0, 0.375, 0.625)  # ba lần gõ trong một khuông, đo từ clip gốc: phách 1, giữa phách 2 và 3, giữa phách 3 và 4
ROWS = 6                  # số hàng chữ vừa một màn
SKEW = 0.2                # độ ngả của chữ giữa màn


def sections(ly, T):
    """Tệp lời -> [(bắt đầu, kết thúc, chữ, [giây từng lần gõ] hoặc None)]. "mê x6" hoặc cùng một chữ ở nhiều dòng liền nhau là chồng chữ."""
    out = []
    for s, e, tx, _ in ly:
        m = re.fullmatch(r"(.+?)\s*[x×]\s*(\d+)", tx, re.I)
        if m and int(m[2]) > 1:
            n, tx = int(m[2]), m[1]
            if n > 48: die(f"'{tx} x{n}': nhiều nhất x48")
            bars = n // 3
            at = [(i // 3 + HITS[i % 3]) / bars for i in range(n)] if n % 3 == 0 else [i / n for i in range(n)]
            at = [s + (e - s) * v for v in at]
            for i in range(0, n, ROWS):  # quá sáu lần: xoá màn, xếp lại từ trên
                k = at[i:i + ROWS]
                out.append([k[0], at[i + ROWS] if i + ROWS < n else e, tx, k])
        elif out and out[-1][2].casefold() == tx.casefold() and s - out[-1][1] < 0.6 and len(out[-1][3] or [0]) < ROWS:
            r = out[-1]
            r[1], r[3] = e, (r[3] or [r[0]]) + [s]
        else: out.append([s, e, tx, None])
    for i, r in enumerate(out):  # khe nhỏ thì giữ màn cũ, đừng chớp nền trống
        nx = out[i + 1][0] if i + 1 < len(out) else T
        if nx - r[1] < 0.35 or i + 1 == len(out): r[1] = nx
    if out and out[0][0] < 0.2 and not out[0][3]: out[0][0] = 0.0
    out = [r for r in out if r[0] < T - 0.05]
    for r in out:
        if r[3] and min((b - a for a, b in zip(r[3], r[3][1:])), default=1) < 0.2:
            print(f"  cảnh báo: '{r[2]}' gõ dồn hơn 5 lần mỗi giây, chữ chưa kịp đứng yên")
    return out


def figure(a, path):
    """Nhân vật đã tách nền, cắt sát viền. PNG trong suốt thì dùng luôn, ảnh thường thì tách bằng rembg."""
    im = load(path)
    if (im[..., 3] < 20).mean() < 0.03:
        f = Path(__file__).resolve().parents[2] / "subject-text-video" / "scripts"
        if not (f / "subjectkit.py").is_file(): die(f"{Path(path).name} chưa tách nền: đưa PNG trong suốt, hoặc cài skill subject-text-video ({f})")
        sys.path.insert(0, str(f))
        from subjectkit import Matte
        k = min(1, 1800 / max(im.shape[:2]))
        w, h = (round(v * k) // 2 * 2 for v in im.shape[1::-1])
        ns = argparse.Namespace(**{**vars(a), "clip": str(path), "start": 0.0})
        m = Matte(ns, Clip(path, w, h, a.fps), w, h, 1).at(0)
        im = masked(cover(im, w, h), cv2.convertScaleAbs(cv2.subtract(m, 30), alpha=255 / 190))
    ys, xs = np.where(im[..., 3] > 40)
    if len(xs) < 400 or len(xs) > 0.97 * im.shape[0] * im.shape[1]: die(f"{Path(path).name}: không tách được nhân vật; đưa PNG đã xoá nền")
    return im[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def sticker(im, w, h, line):
    """Nhãn dán: thu vừa ô w x h, viền trắng đều quanh hình."""
    k = min(w / im.shape[1], h / im.shape[0])
    im = cv2.resize(im, (max(2, round(im.shape[1] * k)), max(2, round(im.shape[0] * k))), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
    p = line * 2 + 2
    im = cv2.copyMakeBorder(im, p, p, p, p, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
    m = cv2.dilate((im[..., 3] > 110).astype(np.uint8) * 255, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (line * 2 + 1,) * 2))
    m = cv2.GaussianBlur(m, (0, 0), max(0.8, line / 5))
    m = np.clip((m.astype(np.float32) - 88) * 3, 0, 255).astype(np.uint8)
    return over(cv2.merge([m] * 4), im)


def head(im):
    """Phần đầu và vai của nhân vật, đáy bo góc: dùng khi không có ảnh nhãn dán riêng."""
    h, w, on = im.shape[0], im.shape[1], im[..., 3] > 40
    cx = round(np.where(on[:max(4, round(h * 0.12))])[1].mean())
    runs = []
    for y in range(round(h * 0.04), round(h * 0.2)):  # bề rộng cái đầu: đoạn liền quanh trục đầu, bỏ qua kiếm, tay giơ
        off = np.where(~on[y])[0]
        if on[y, cx]: runs.append(min(off[off > cx], default=w) - max(off[off < cx], default=-1))
    wide = clamp(np.percentile(runs, 60) if runs else w, h * 0.12, h * 0.8)
    top = im[:round(clamp(wide * 1.5, h * 0.2, h * 0.75)), max(0, round(cx - wide * 0.85)):round(cx + wide * 0.85)]
    h, w = top.shape[:2]
    r = max(2, round(min(w, h) * 0.12))
    return masked(top, np.vstack([np.full((r, w), 255, np.uint8), rounded(w, h, r)[r:]]) if h > 2 * r else np.full((h, w), 255, np.uint8))


def lean(im, path, kx, x, y):
    """Font đậm đứng (Segoe UI Black): kéo ngang kx lần quanh x và ngả phải quanh đường chân chữ y. Font khác để nguyên dáng."""
    if Path(path).name.lower() != "seguibl.ttf": return im
    return cv2.warpAffine(im, np.float32([[kx, -SKEW, x * (1 - kx) + SKEW * y], [0, 1, 0]]), im.shape[1::-1])


def tofu(path, tx):
    """Các chữ font không có (sẽ hiện ô vuông)."""
    f = ImageFont.truetype(path, 48)
    none = bytes(f.getmask("\uffff"))
    return "".join(sorted({c for c in tx if not c.isspace() and bytes(f.getmask(c)) == none}))


def caro(a, sh, ly):
    """Nền chuyển hồng tím, ô bàn cờ trôi chéo. Mỗi lần gõ: thêm một hàng chữ trượt xuống, nhân vật và bóng mờ của họ nhích lên, nhãn dán giật."""
    W, H, T = sh.W, sh.H, sh.total
    wide = W >= 1.25 * H
    secs = sections(ly, T)
    if not any(r[3] for r in secs): die('caro cần ít nhất một chồng chữ: trong tệp lời ghi "chữ x6", hoặc lặp cùng một chữ ở nhiều dòng liền nhau')
    for f, tx in ((a.font, "".join(r[2] for r in secs if r[3])), (a.font_title, "".join(r[2].upper() for r in secs if not r[3]))):
        if x := tofu(f, tx): die(f"font {Path(f).name} không có chữ {x}: chọn font khác bằng --font, --font-title")
    names = [a.photo] + [p.strip() for p in a.people.split(",") if p.strip()]
    marks = [p.strip() for p in a.sticker.split(",") if p.strip()]
    nst = sum(bool(r[3]) for r in secs)
    ppl = [figure(a, p) for p in names[:nst]]
    stk = [figure(a, p) for p in marks[:nst]] or ppl
    stk = [head(p) if p.shape[0] > 1.3 * p.shape[1] or not marks else p for p in stk]  # ảnh cả người: chỉ lấy đầu và vai cho to
    # nền: vệt sáng chéo, hai bên đậm dần
    cs = [np.array(rgb(c.strip()), np.float32) for c in a.bg.split(",")]
    if len(cs) != 3: die("caro: --bg cần ba màu cách nhau bằng dấu phẩy: sáng,vừa,đậm")
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = xx / W - (0.15 + 0.3 * yy / H)
    rnd = np.random.default_rng(a.seed)
    v = cv2.resize(rnd.normal(0, 1, (1, 44)).astype(np.float32), (1024, 1), interpolation=cv2.INTER_CUBIC)[0]
    line = np.interp((d + 0.5) / 1.6 * 1023, np.arange(1024), v).astype(np.float32)[..., None]
    g = np.dstack([np.interp(d, (-0.55, 0, 0.09, 0.33, 0.68), [c[i] for c in (cs[1], cs[0], cs[0], cs[1], cs[2])]) for i in range(3)])
    g = np.clip(g + line * 1.3, 0, 255)
    ck = [np.array(rgb(c.strip()), np.float32) for c in a.check.split(",")]
    if len(ck) != 2: die("caro: --check cần hai màu cách nhau bằng dấu phẩy")
    n = xx * 0.79 + yy * 0.61
    N, soft = W * 0.79 + H * 0.61, 0.062 * W  # dải nền trống chạy chéo giữa hai mảng ô, đứng yên
    hole = np.clip((n - (0.165 if wide else 0.09) * N) / soft + 0.5, 0, 1) * np.clip(((0.396 if wide else 0.47) * N - n) / soft + 0.5, 0, 1)
    plain = np.dstack([g.astype(np.uint8), np.full((H, W), 255, np.uint8)])
    cell = W * (0.0814 if wide else 0.16)
    k8 = (hole * 255).astype(np.uint8)
    under = masked(plain, k8)
    lit = cv2.merge([255 - k8] * 4)
    big, c4 = np.zeros((round(H + 4 * cell), round(W + 4 * cell), 4), np.uint8), round(cell * 4)  # tấm ô lớn, mỗi khung hình chỉ trượt đi
    tile = np.zeros((c4 * 2, c4 * 2, 4), np.uint8)
    tile[...] = (*ck[1], 255)
    tile[:c4, c4:] = tile[c4:, :c4] = (*ck[0], 255)
    tile = np.tile(tile, (math.ceil(big.shape[0] / cell / 2), math.ceil(big.shape[1] / cell / 2), 1))
    big = cv2.resize(tile, None, fx=cell / c4, fy=cell / c4, interpolation=cv2.INTER_AREA)

    def board(t):  # ô trôi sang phải và lên trên
        ox, oy = cell * ((1.234 + 0.467 * t) % 2 - 2), cell * (-0.248 * t % 2 - 2)
        f = cv2.warpAffine(big, np.float32([[1, 0, ox], [0, 1, oy]]), (W, H))
        return cv2.add(cv2.multiply(f, lit, scale=1 / 255), under)

    # số đo theo khung gốc 16:9; khung dọc xếp lại
    tx0, ty0, pitch, size, most = (0.052, 0.134, 0.16, 0.115 * H, 0.31) if wide else (0.07, 0.15, 0.068, 0.052 * H, 0.6)
    fx, fy, up, fw = (0.77, 0.442, 0.368, 0.56) if wide else (0.62, 0.64, 0.11, 0.95)
    sx, sy, sw, shh = (0.186, 0.742, 0.185, 0.375) if wide else (0.21, 0.64, 0.32, 0.16)
    size = min(size, W * 0.15)

    kw, kt = (1.1 if Path(a.font).name.lower() == "seguibl.ttf" else 1), (0.76 if Path(a.font_title).name.lower() == "seguibl.ttf" else 1)

    def word(tx):  # chữ thường, bè ngang như clip gốc
        z = min(1, W * most / (ImageFont.truetype(a.font, round(size)).getlength(tx) * kw))
        if z < 0.45: die(f"'{tx}' quá dài cho một hàng; caro hợp với một hai chữ ngắn")
        f = ImageFont.truetype(a.font, max(8, round(size * z)))
        im = Image.new("RGBA", (round(W * (most + 0.06)), round(H * pitch * 1.5)), (0, 0, 0, 0))
        y = H * pitch * 0.75 - f.getbbox("x", anchor="ls")[1] * 0.5
        ImageDraw.Draw(im).text((W * 0.01, y), tx, font=f, fill=a.color, anchor="ls", stroke_width=round(f.size * 0.01), stroke_fill=a.color)
        return lean(from_pil(im), a.font, kw, W * 0.01, y)

    def middle(tx):  # chữ giữa màn: in hoa, đậm, hẹp, ngả phải
        room, px = W * (0.62 if wide else 0.84) / kt, (H * 0.147 if wide else W * 0.135)
        tx = tx.upper().replace("…", "...")
        def ft(k): return ImageFont.truetype(a.font_title, max(8, round(px * k)))
        k = shrink(tx, lambda k: [" ".join(v) for v in wrap(tx, ft(k), room)], lambda k, ln: ft(k).getlength(ln) <= room, 3)
        f = ft(k)
        ls, lh, out = wrap(tx, f, room), f.size * 1.18, blank(W, H)
        for i, ws in enumerate(ls):
            im = Image.new("RGBA", (round(W / kt), H), (0, 0, 0, 0))
            y = H / 2 + lh * (i - (len(ls) - 1) / 2) - f.getbbox("H", anchor="ls")[1] * 0.5
            ImageDraw.Draw(im).text((im.width / 2, y), " ".join(ws).replace("...", ".\xa0.\xa0."), font=f, fill=a.color, anchor="ms", stroke_width=round(f.size * 0.014), stroke_fill=a.color)
            g = lean(from_pil(im), a.font_title, kt, 0, y)
            out = over(out, g[:, :W] if g.shape[1] >= W else paste(W, H, g, 0, 0))
        return out

    def centre(im, D):
        def fn(t):
            i, o = seg(t, 0.09, 0.44), seg(t, D - 0.13, D - 0.005) if D > 0.7 else 0
            y = 0.3 * (1 - e_out(i)) + 0.2 * o * o
            return fade(place(im, W, H, (W - 1) / 2, (H - 1) / 2 + H * y), min(1, i / 0.55) * (1 - 0.5 * o))
        return fn

    def pile(im, hits):
        h, done = im.shape[0], {0: blank(W, H)}
        def fn(t):
            n = sum(t >= b + 0.3 for b in hits)
            if n not in done:  # các hàng đã đứng yên: vẽ một lần
                done[n] = blank(W, H)
                for i in range(n): done[n] = over(done[n], paste(W, H, im, W * (tx0 - 0.01), H * (ty0 + pitch * i) - h / 2))
            out = done[n]
            for i, b in list(enumerate(hits))[n:]:
                k = e_out(seg(t, b + 0.055, b + 0.3))
                if t < b + 0.055: break
                cy, r = H * (ty0 + pitch * i), blank(W, H)
                r = paste(W, H, im, W * (tx0 - 0.01), cy - h / 2 - H * pitch * (1 - k))
                r[:max(0, round(cy - H * pitch * 0.56))] = 0  # trượt ra từ sau mép trên của hàng mình
                out = over(out, r)
            return out
        return fn

    def crowd(im, hits, z, dx, dy, op):
        w = im.shape[1] / im.shape[0]
        hh = min(max(fw * W / w, 1.15 * H if wide else 0.5 * H), (1.7 if wide else 0.95) * H) * a.figure * z
        s = hh / im.shape[0]
        im = cv2.resize(im, (max(2, round(im.shape[1] * s)), max(2, round(hh))), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
        top = im[:max(4, round(hh * 0.2)), :, 3] > 90
        cx = np.where(top)[1].mean()  # canh theo đầu, không theo cả người: tay dang rộng không kéo lệch
        im = fade(im, op)
        def y(t):
            v = fy + dy
            for b0, b in zip(hits, hits[1:]): v -= up * (b - b0) / max(0.01, hits[-1] - hits[0]) * min(1, (len(hits) - 1) / 5) * e_out(seg(t, b + 0.01, b + 0.15))
            return v + (0.92 if wide else 0.7) * (1 - e_out(seg(t, 0.07, 0.35)))
        def fn(t): return paste(W, H, im, W * (fx + dx) - cx, H * y(t))
        return fn

    def jolt(im, hits):  # nhãn dán: mỗi lần gõ nhoè dọc, méo gợn rồi đứng lại
        h, w = im.shape[:2]
        pad = round(H * 0.08)
        im = cv2.copyMakeBorder(im, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
        gy, gx = np.mgrid[0:im.shape[0], 0:im.shape[1]].astype(np.float32)
        def fn(t):
            b = max((x for x in hits if x <= t + 1e-6), default=-9)
            k, f = (1 - seg(t - b, 0, 0.15)) ** 1.4, im
            if k > 0.01:
                f = cv2.remap(f, gx + np.sin(gy / (0.018 * H) + 40 * (t - b)) * 0.0035 * W * k, gy, cv2.INTER_LINEAR)
                L = max(1, round(H * 0.1 * k))
                f = cv2.blur(f, (max(1, round(L * 0.12)), L))
            return paste(W, H, f, W * sx - w / 2 - pad, H * sy - h / 2 - pad + H * 0.055 * k)
        return fn

    t0 = i = 0
    for s, e, tx, hits in secs:
        s, e = sh.snap(s), sh.snap(min(e, T))
        if s > t0: sh.scenes.append(Layer("nen", t0, s - t0, lambda t: plain, still=True))
        D, t0 = e - s, e
        if D <= 0: continue
        if not hits:
            sh.scenes.append(Layer("nen", s, D, lambda t: plain, still=True))
            sh.overlays.append(Layer("chu-giua", s, D, centre(middle(tx), D)))
            continue
        hits = [sh.snap(b - s) for b in hits if b < e - 0.02]
        p, m = ppl[i % len(ppl)], stk[i % len(stk)]
        i += 1
        if (h0 := p.shape[0]) < 0.6 * H: print(f"  cảnh báo: ảnh nhân vật chỉ cao {h0}px, phóng lên sẽ mờ")
        sh.scenes.append(Layer("ban-co", s, D, board))
        sh.overlays += [Layer("chong-chu", s, D, pile(word(tx), hits)),
                        Layer("bong-mo", s, D, crowd(p, hits, 1.13, -0.136 if wide else -0.2, -0.155 if wide else -0.07, 0.66)),
                        Layer("nhan-vat", s, D, crowd(p, hits, 1, 0, 0, 1)),
                        Layer("nhan-dan", s, D, jolt(sticker(m, W * sw, H * shh, max(2, round(min(W, H) * 0.0095))), hits))]
    if t0 < T - 0.5 / sh.fps: sh.scenes.append(Layer("nen", t0, T - t0, lambda t: plain, still=True))


OPEN = 2.1  # giây đĩa CD mở màn, theo clip gốc
MODES = {"disc": disc, "card": card, "scroll": scroll, "cd": cd, "caro": caro}
SIZE = {"disc": "1440x1080", "card": "1920x1080", "scroll": "1080x1440", "cd": "1920x1080", "caro": "1920x1080"}  # khung của clip gốc


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("mode", choices=MODES)
    p.add_argument("photo", help="ảnh hoặc clip nền")
    common(p, None)
    p.add_argument("--lyrics", required=True, help="lời có mốc giờ: .srt hoặc .lrc")
    p.add_argument("--music", help="bài hát")
    p.add_argument("--music-in", type=float, default=0, help="lấy nhạc từ giây thứ mấy của bài gốc")
    p.add_argument("--dur", type=float, help="độ dài video; bỏ trống là hết câu cuối + 1,5 giây")
    p.add_argument("--title", default="")
    p.add_argument("--artist", default="")
    p.add_argument("--cover", help="ảnh trên đĩa, trên thẻ; bỏ trống dùng ảnh nền")
    p.add_argument("--start", type=float, default=0, help="clip nền: lấy từ giây thứ mấy")
    p.add_argument("--karaoke", action="store_true", help="disc, card: tô màu từng chữ (thành hình, không sửa chữ trong CapCut được)")
    p.add_argument("--plain", action="store_true", help="card: lời là chữ CapCut sửa được, bỏ kiểu hiện dần có đốm sáng")
    p.add_argument("--note", default="", help="disc: tối đa 4 dòng chữ nhỏ cạnh tên bài, cách nhau bằng |")
    p.add_argument("--color", help="màu lời; bỏ trống: trắng, riêng disc tự chọn đen hoặc trắng theo ảnh")
    p.add_argument("--accent", help="phần đang hát, quầng sáng của lời")
    p.add_argument("--glow", default="#8C86E0", help="scroll: quầng sáng quanh chữ")
    p.add_argument("--ink", default="#141414", help="disc: màu chữ và trình phát")
    p.add_argument("--bg", help="màu nền: disc trắng, cd xám nhạt")
    p.add_argument("--words", default="CÓ|KHÔNG", help="cd: hai chữ lần lượt hiện giữa đĩa lúc mở màn, cách nhau bằng |; \"\" là không chữ")
    p.add_argument("--no-opening", dest="opening", action="store_false", help="cd: bỏ màn đĩa CD, vào thẳng trang nhạc")
    p.add_argument("--band", default="#808080", help="disc: màu dải ngang sau đĩa")
    p.add_argument("--shift", type=float, help="disc, scroll: dời ảnh sang phải, phần bề ngang; mặc định disc 0.12, scroll 0")
    p.add_argument("--font", default=FONT)
    p.add_argument("--font-light", help="chữ phụ; bỏ trống dùng Segoe UI")
    p.add_argument("--font-title", default=str(Path(FONT).with_name("pala.ttf")), help="disc: chữ tên bài")
    p.add_argument("--font-lyric", default=str(Path(FONT).with_name("cambriaz.ttf")), help="card: chữ lời và tên bài")
    p.add_argument("--focus", type=float, default=0.4, help="0 giữ phần trên của ảnh, 1 giữ phần dưới")
    p.add_argument("--turn", type=float, help="giây cho một vòng ảnh tròn; bỏ trống: card một vòng cả video (tối đa 12), disc 20")
    p.add_argument("--dust", type=int, default=34, help="card: số đốm sáng trôi")
    p.add_argument("--rain", type=int, default=0, help="card: số vệt mưa, 80-160")
    p.add_argument("--sway", type=float, default=0.008, help="card: nền đung đưa, phần bề ngang; 0 = đứng yên")
    p.add_argument("--tilt", type=float, default=26, help="scroll: độ nghiêng 3D, 0-40")
    p.add_argument("--column", type=float, default=0.56, help="scroll: bề rộng cột lời trước khi nghiêng")
    p.add_argument("--no-cut", action="store_true", help="scroll: không tách nhân vật, lời nằm trước ảnh")
    p.add_argument("--dim", type=float, help="độ sáng còn lại của nền: card 0.62, scroll 0.5 (chỉ phần sau nhân vật)")
    p.add_argument("--model", default="u2net", help="scroll: mô hình rembg")
    p.add_argument("--key", help="scroll: màu phông để tách, ví dụ #00FF00")
    p.add_argument("--key-range", type=float, default=28)
    p.add_argument("--people", default="", help="caro: nhân vật cho các chồng chữ sau, cách nhau bằng dấu phẩy; bỏ trống dùng lại ảnh chính")
    p.add_argument("--sticker", default="", help="caro: nhãn dán dưới trái, cách nhau bằng dấu phẩy; bỏ trống lấy phần đầu của nhân vật")
    p.add_argument("--check", default="#B61DA0,#F9F9F9", help="caro: hai màu ô bàn cờ")
    p.add_argument("--figure", type=float, default=1, help="caro: cỡ nhân vật, 0.6-1.6")
    p.add_argument("--seed", type=int, default=7)
    a = p.parse_args()
    if a.mode == "caro":  # chữ thật đậm, script tự ngả phải
        for k, was, f in (("font", FONT, "seguibl.ttf"), ("font_title", p.get_default("font_title"), "seguibl.ttf")):
            if getattr(a, k) == was and (g := Path(FONT).with_name(f)).is_file(): setattr(a, k, str(g))
        if not 0.6 <= a.figure <= 1.6: die("--figure từ 0.6 đến 1.6")
    a.font_light = a.font_light or (FONT.replace("segoeuib", "segoeui") if a.font == FONT else a.font)
    a.size = a.size or SIZE[a.mode]
    a.color = a.color or {"disc": "auto", "caro": "#0A0A0A"}.get(a.mode, "#FFFFFF")
    a.accent = a.accent or {"disc": "#E0803A", "card": "#8FA8FF", "scroll": "#35C9A8", "cd": "#2B86C5", "caro": "#B61DA0"}[a.mode]
    a.bg = a.bg or {"cd": "#E6E7EB", "caro": "#F1D0E3,#D09BE0,#946BD7"}.get(a.mode, "#FFFFFF")
    a.shift = a.shift if a.shift is not None else {"disc": 0.12, "cd": 0.2}.get(a.mode, 0)
    a.dim = a.dim if a.dim is not None else {"card": 0.62}.get(a.mode, 0.5)
    if not 0 <= a.dim <= 1 or not 0 <= a.sway <= 0.05 or not 0.2 <= a.column <= 1 or not 0 <= a.shift <= 0.4: die("--shift từ 0 đến 0.4, --dim từ 0 đến 1, --sway từ 0 đến 0.05, --column từ 0.2 đến 1")
    if a.turn is not None and a.turn <= 0: die("--turn phải lớn hơn 0")
    for f in (a.font, a.font_light, a.font_title, a.font_lyric):
        if not Path(f).is_file(): die(f"không thấy font {f}")
    if not 0 <= a.tilt <= 40: die("--tilt từ 0 đến 40")
    if a.karaoke and a.mode in ("scroll", "cd"): die(f"{a.mode} đã tự tô câu đang hát; --karaoke dùng cho disc, card")
    if a.music and not Path(a.music).is_file(): die(f"không thấy nhạc {a.music}")
    ly = read_lyrics(a.lyrics, a.music_in, 0 if a.mode == "caro" else 0.7)
    sh = show_from(a, f"loi {a.mode}")
    want = a.dur or ly[-1][1] + (0 if a.mode == "caro" else 1.5)
    if a.music:
        left = media_dur(a.music) - a.music_in
        if want > left + 0.05:
            print(f"  nhạc chỉ còn {left:.1f}s, video cắt theo nhạc")
            want = left
    else: print("  chưa có --music: video im lặng")
    if want <= 0.5: die("video ngắn hơn nửa giây: xem lại --music-in, --dur")
    sh.total = sh.snap(want)
    a.turn = a.turn or (min(12, sh.total) if a.mode == "card" else 10 if a.mode == "cd" else 20)
    if a.mode == "cd" and a.opening and sh.total < 4: die("cd cần ít nhất 4 giây (màn mở 2,1 giây); ngắn hơn thì thêm --no-opening")
    n = sum(r[0] < sh.total for r in ly)
    if not n: die("không câu nào rơi vào đoạn này: xem lại --music-in, --dur")
    print(f"{n} câu trong {sh.total:.1f}s" + (f", bỏ {len(ly) - n} câu nằm ngoài" if len(ly) > n else ""))
    MODES[a.mode](a, sh, ly if a.mode == "cd" else ly[:n])
    if a.music: sh.audio.append({"src": a.music, "in": a.music_in, "duration": sh.total, "volume": 1, "fade_out": min(1.2, sh.total / 4)})
    deliver(sh, a)


if __name__ == "__main__":
    main()
