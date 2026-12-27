"""Video ảnh kỷ niệm từ ảnh tĩnh. Ra MP4, hoặc từng lớp + spec.json cho CapCut.

    python memkit.py wall  anh/*.jpg --sheet xem.jpg --draft      # bức tường ảnh thu nhỏ dần
    python memkit.py spin  anh/*.jpg --music nhac.mp3 --out v.mp4 # vòng xoay ký ức theo phách
    python memkit.py grid  anh/*.jpg --out v.mp4                  # lưới 9 ô bậc thang
    python memkit.py reel  anh/*.jpg --lyrics loi.srt --out v.mp4 # dải ảnh trôi lên, lời bên cạnh
    python memkit.py stack anh/*.jpg --size 1920x1080 --out v.mp4 # thẻ ảnh xếp hàng, ảnh nửa khung, nhân vật trồi lên
    python memkit.py tunnel anh/*.jpg --subject nguoi.mov --out v.mp4 # đường hầm ảnh, một người đi vào giữa
    python memkit.py post  bo-1/ bo-2/ bo-3/ --who "Minh Anh" --say "câu 1" --say "câu 2" --out v.mp4  # thẻ bài đăng, người trồi khỏi lưới ảnh
    thêm --cover bia.jpg vào lệnh bất kỳ: mở màn bằng khe nghiêng
    thêm --capcut thu-muc --name "Tên dự án": xuất cho capkit.py
"""
import argparse
import glob
import math
import random
import re
import sys
import tempfile
from pathlib import Path

KIT = Path(__file__).resolve().parents[2] / "capcut-draft" / "scripts"
if not (KIT / "layerkit.py").is_file():
    sys.exit(f"LỖI: cần skill capcut-draft cạnh skill này ({KIT / 'layerkit.py'})")
sys.path.insert(0, str(KIT))
import numpy as np  # noqa: E402
from layerkit import cv2  # noqa: E402  (báo cách cài nếu thiếu)
from layerkit import (IMG, Clip, Layer, blank, blur_time, clamp, common, cover, cover_rot, deliver, detect_beats, die, e_expo,  # noqa: E402
                      e_io, e_out, fade, glow, load, media_dur, mix, over, place, rgb, run, seg, show_from)


def framed(path, side, border, color):
    """Ảnh thu về cạnh dài = side px, viền đều."""
    a = load(path)
    h, w = a.shape[:2]
    k = side / max(h, w)
    a = cv2.resize(a, (max(1, round(w * k)), max(1, round(h * k))), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
    return cv2.copyMakeBorder(a, border, border, border, border, cv2.BORDER_CONSTANT, value=(*rgb(color), 255))


def beats(a, need):
    """Giây của phách, đủ dùng cho need phách."""
    if a.bpm: return [i * 60 / a.bpm for i in range(need + 1)]
    if not a.music: return None
    bpm, b, _, _ = detect_beats(a.music, a.music_in)
    print(f"  nhạc {bpm:.1f} BPM, phách đầu ở {b[0]:.2f}s (sai nhịp thì thêm --bpm)")
    step = 60 / bpm
    while b[0] > step * 0.5: b.insert(0, b[0] - step)
    b[0] = max(0.0, b[0])
    while len(b) <= need: b.append(b[-1] + step)
    return b


def wall(a, sh, t0):
    """Ảnh hiện lớn, viền trắng, thu nhỏ dần về một điểm rồi biến mất; ảnh sau đè ảnh trước."""
    W, H, n = sh.W, sh.H, len(a.photos)
    rnd, life, gap = random.Random(a.seed), a.life, a.gap
    dur = sh.snap(gap * (n - 1) + life * 0.62)  # hết khi khung còn ảnh, không để trống
    spots, used = [], []
    for i in range(n):  # chỗ xuất phát rải đều quanh tâm, ảnh cạnh nhau về thời gian thì xa nhau
        best = max(((rnd.uniform(0.2, 0.8), rnd.uniform(0.17, 0.83)) for _ in range(20)),
                   key=lambda p: min([math.dist(p, q) for q in used[-4:]] or [1]))
        used.append(best)
        spots.append((best, rnd.uniform(-7, 7)))
    sh.scenes.append(Layer("nen", 0, t0 + dur, lambda t, bg=blank(W, H, a.bg): bg, still=True))
    for i, p in enumerate(a.photos):
        im = glow(cv2.copyMakeBorder(framed(p, int(W * 0.86), max(4, W // 90), "#FFFFFF"), W // 18, W // 18, W // 18, W // 18,
                                     cv2.BORDER_CONSTANT, value=(0, 0, 0, 0)), a.accent, W / 70, 0.9)
        (x, y), r = spots[i]

        def fn(t, im=im, x=x, y=y, r=r):
            def one(u):
                q = clamp(u / life)
                s = 1.25 * (1 - q) ** 1.35
                k = e_out(clamp(q * 1.5))  # từ giữa khung trôi ra chỗ của nó
                return fade(place(im, W, H, mix(0.5, x, k) * W, mix(0.5, y, k) * H, s, r * (1 - q)), seg(u, 0, 0.12))
            return blur_time(one, t, 0.5 / sh.fps, a.blur)
        sh.overlays.append(Layer(Path(p).stem, sh.snap(t0 + i * gap), sh.snap(life), fn))
    if n > 12: sh.notes.append(f"{n} ảnh là {n} track; bản CapCut nên dùng tối đa 12 ảnh mỗi lượt")
    if a.subject:
        s = load(a.subject, keep=True)
        ys, xs = np.nonzero(s[..., 3] > 8)
        s = s[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        k = min(0.62 * H / s.shape[0], 0.9 * W / s.shape[1])
        s = cv2.resize(s, (round(s.shape[1] * k), round(s.shape[0] * k)), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
        pad = round(W * 0.05)
        s = glow(cv2.copyMakeBorder(s, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0)), "#FFFFFF", W / 90, 1.3)
        full = place(s, W, H, W / 2, H - (s.shape[0] - 2 * pad) / 2)
        sh.overlays.append(Layer("chu-the", sh.snap(t0), sh.snap(dur), lambda t, im=fade(full, a.subject_alpha): im, still=True))


def spin(a, sh, t0):
    """Mỗi ảnh xoay về thẳng, hiện rồi tan; hai track lệch nhau nửa ảnh."""
    W, H, n = sh.W, sh.H, len(a.photos)
    b = beats(a, n + 1)
    if b: starts = [sh.snap(t0 + b[i]) for i in range(n + 1)]
    else: starts = [sh.snap(t0 + i * a.each / 2) for i in range(n + 1)]
    steps = min(y - x for x, y in zip(starts, starts[1:]))
    if steps < 1 / 3: print(f"  cảnh báo: đổi ảnh {1 / steps:.1f} lần/giây, dễ gây khó chịu; nên để --each từ 0.7 hoặc dùng --bpm chậm hơn")
    ends = [starts[min(i + 2, n)] if i + 2 <= n else starts[n] + (starts[n] - starts[n - 1]) for i in range(n)]
    tail = 1.2
    ends[-1] += tail
    sh.scenes.append(Layer("nen", 0, sh.snap(ends[-1]), lambda t, bg=blank(W, H, a.bg): bg, still=True))
    z0 = cover_rot(W, H, a.angle) * 1.04
    for i, p in enumerate(a.photos):
        im = Clip(p, W, H, sh.fps, focus=a.focus).at(0)
        d, last, sg = ends[i] - starts[i], i == n - 1, -1 if i % 2 else 1

        def fn(t, im=im, d=d, last=last, sg=sg):
            q = clamp(t / (d - tail if last else d))
            k = e_out(q)
            al = math.sin(math.pi * q) ** 0.8 if not last else math.sin(math.pi / 2 * clamp(q * 2)) ** 0.8
            if last and t > d - 0.4: al *= 1 - seg(t, d - 0.4, d)
            f = lambda u: place(im, W, H, W / 2, H / 2, mix(z0, 1.0, e_out(clamp(u / (d - tail if last else d)))),  # noqa: E731
                                sg * a.angle * (1 - e_out(clamp(u / (d - tail if last else d)))), edge=True)
            return fade(blur_time(f, t, 0.6 / sh.fps, a.blur if k < 0.9 else 1), al)
        sh.overlays.append(Layer(Path(p).stem, starts[i], sh.snap(d), fn))


def grid(a, sh, t0):
    """Mỗi ảnh bung ra theo 9 ô, ảnh sau bắt đầu sau ảnh trước đúng 15 khung hình (hoặc một phách)."""
    W, H, n = sh.W, sh.H, len(a.photos)
    b = beats(a, n)
    starts = [sh.snap(t0 + (b[i] if b else i * a.step / sh.fps)) for i in range(n)]
    end = sh.snap(starts[-1] + 2.2)
    sh.scenes.append(Layer("nen", 0, end, lambda t, bg=blank(W, H, a.bg): bg, still=True))
    order = [4, 1, 3, 5, 7, 0, 2, 6, 8]  # từ tâm ra cạnh, rồi ra góc
    for i, p in enumerate(a.photos):
        im = Clip(p, W, H, sh.fps, focus=a.focus).at(0)
        nxt = starts[i + 1] + 0.5 if i + 1 < n else end

        def fn(t, im=im, turn=i % 4):
            out = blank(W, H)
            for k, c in enumerate(order):
                q = e_expo(seg(t, k * 0.028, k * 0.028 + 0.24))
                if q <= 0: continue
                r, col = divmod(c, 3)
                for _ in range(turn): r, col = col, 2 - r  # đổi hướng giữa các ảnh
                x0, x1, y0, y1 = W * col // 3, W * (col + 1) // 3, H * r // 3, H * (r + 1) // 3
                w, h = max(1, round((x1 - x0) * q / 2)), max(1, round((y1 - y0) * q / 2))
                cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
                if q > 0.995: ya, yb, xa, xb = y0, y1, x0, x1
                else: ya, yb, xa, xb = max(y0, cy - h), min(y1, cy + h), max(x0, cx - w), min(x1, cx + w)
                out[ya:yb, xa:xb] = im[ya:yb, xa:xb]
            return out
        sh.overlays.append(Layer(Path(p).stem, starts[i], sh.snap(min(nxt, end) - starts[i]), fn))
    sh.notes.append("tiếng: mỗi ảnh một tiếng bánh răng/ dây xích nhỏ ở các mốc " + ", ".join(f"{s:.2f}" for s in starts))


def lyrics(path):
    t, out = Path(path).read_text("utf-8-sig"), []
    for m in re.finditer(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)[^\n]*\n((?:(?!\s*\n).+\n?)+)", t.replace("\r", "")):
        g = [int(x) for x in m.groups()[:8]]
        s, e = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000, g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000
        out.append((s, e, m[9].strip()))
    if not out: die(f"{path}: không đọc được câu nào (cần tệp .srt)")
    return out


def reel(a, sh, t0):
    """Dải ảnh khung phim trôi lên chậm ở nửa phải, nền là ảnh đang xem làm mờ, lời ở nửa trái."""
    W, H, n = sh.W, sh.H, len(a.photos)
    side, gap = round(W * 0.56), round(H * 0.03)
    tiles = []
    for p in a.photos:
        im = cover(load(p), side, round(side * 0.75), a.focus)
        im[..., 3] = 255
        im = cv2.copyMakeBorder(im, side // 11, side // 11, side // 60, side // 60, cv2.BORDER_CONSTANT, value=(14, 13, 12, 255))
        hh, k = im.shape[0], side // 34
        for x in range(k, im.shape[1] - k, k * 3):  # lỗ phim
            for y in (side // 34, hh - side // 11 + side // 34):
                cv2.rectangle(im, (x, y), (x + k, y + k), (235, 230, 220, 255), -1)
        tiles.append(im)
    th = tiles[0].shape[0]
    strip = blank(tiles[0].shape[1], n * (th + gap))
    for i, im in enumerate(tiles): strip[i * (th + gap):i * (th + gap) + th] = im
    dur = sh.snap(a.each * n if not a.music else min(media_dur(a.music) - a.music_in, a.each * n))
    y0, y1 = H * 0.55, H * 0.5 - (n - 1) * (th + gap) - th / 2  # ảnh cuối dừng ở giữa
    small = []
    for p in a.photos:
        s = Clip(p, W // 8, H // 8, sh.fps, focus=a.focus).at(0)
        s = cv2.GaussianBlur(s, (0, 0), W / 130)
        small.append(cv2.convertScaleAbs(s, alpha=0.42))
        small[-1][..., 3] = 255

    def top(t): return mix(y0, y1, clamp((t - t0) / max(0.1, dur - 0.8)))

    def back(t):
        i = clamp((H / 2 - top(t) - th / 2) / (th + gap), 0, n - 1)
        k = int(i)
        s = cv2.addWeighted(small[k], 1 - (i - k), small[min(n - 1, k + 1)], i - k, 0)
        return cv2.resize(s, (W, H), interpolation=cv2.INTER_CUBIC)
    sh.scenes.append(Layer("nen-mo", 0, t0 + dur, back))

    def film(t):
        y = top(t + t0)
        M = np.float32([[1, 0, W * 0.97 - strip.shape[1]], [0, 1, y]])
        return cv2.warpAffine(strip, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    sh.overlays.append(Layer("dai-phim", t0, dur, film))
    for s, e, tx in lyrics(a.lyrics) if a.lyrics else []:
        if t0 + s >= t0 + dur: break
        words, lines = tx.replace("\n", " ").split(), [""]
        for w in words:  # cột chữ hẹp: khoảng 11 ký tự một dòng
            if lines[-1] and len(lines[-1]) + len(w) > 11: lines.append("")
            lines[-1] = (lines[-1] + " " + w).strip()
        sh.texts.append({"text": "\n".join(lines), "start": sh.snap(t0 + s), "duration": sh.snap(min(e, dur) - s), "x": 0.2, "y": 0.45,
                         "size": 8, "width": 0.36, "stroke": None, "fade": 0})


def slit(a, sh, t_open):
    """Mở màn: ảnh bìa tách đôi theo khe nghiêng, khe vừa rộng vừa xoay về ngang."""
    W, H = sh.W, sh.H
    im = Clip(a.cover, W, H, sh.fps, focus=a.focus).at(0)
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    X, Y = X - W / 2, Y - H / 2
    hold, dur = 0.5, sh.snap(t_open + 1.3)

    def fn(t):
        turn, wide = e_io(seg(t, hold, t_open)), seg(t, hold, t_open)
        r = math.radians(a.tilt * (1 - turn))
        half = 0.10 * H * e_out(wide) + 0.62 * H * e_io(seg(t, t_open - 0.15, dur))
        if half <= 0: return im
        d = np.abs(Y * math.cos(r) - X * math.sin(r)) - half
        feather = max(2.0, H * 0.012)
        al = np.clip(d / 2 + 0.5, 0, 1)                      # ngoài khe: ảnh bìa
        lit = np.clip(d / feather, 0, 1) * 0.85 + 0.15       # mép khe tối dần, tạo bề dày
        out = im.astype(np.float32)
        out[..., :3] *= (al * lit)[..., None]
        out[..., 3] *= al
        return out.astype(np.uint8)
    sh.overlays.append(Layer("khe-mo-man", 0, dur, fn))


def paper(W, H, seed):
    """Giấy xám trên sáng dưới tối và 8 tờ bụi thay nhau: fn(độ sáng 0..1, giây)."""
    y = np.mgrid[0:H, 0:W][0].astype(np.float32) / H
    s = np.clip((y - 0.25) / 0.8, 0, 1)
    base = 255 * (1 - 0.68 * s * s * (3 - 2 * s))
    rng, dust = np.random.default_rng(seed), []
    u = min(W, H) / 1080
    for _ in range(8):
        m = np.zeros((H, W), np.uint8)
        for _ in range(int(rng.integers(5, 10))):  # hạt bụi
            c = (int(rng.uniform(0, W)), int(rng.uniform(0, H * 0.85)))
            cv2.ellipse(m, c, (max(1, round(rng.uniform(2, 7) * u)), max(1, round(rng.uniform(1, 4) * u))), float(rng.uniform(0, 180)), 0, 360, int(rng.uniform(110, 230)), -1, cv2.LINE_AA)
        for _ in range(int(rng.integers(1, 3))):  # sợi xước cong
            p, th, pts = np.array([rng.uniform(0, W), rng.uniform(0, H * 0.6)]), rng.uniform(0, 6.3), []
            bend = 0.0
            for _ in range(26):
                bend = 0.8 * bend + rng.normal(0, 0.09)
                pts.append(p.copy())
                th += bend
                p = p + np.array([math.cos(th), math.sin(th)]) * 9 * u
            cv2.polylines(m, [np.int32(pts)], False, 45, max(1, round(1.5 * u)), cv2.LINE_AA)
        dust.append(1 - cv2.GaussianBlur(m, (0, 0), max(0.5, 0.9 * u)).astype(np.float32) / 255 * 0.8)

    def fn(light, t):
        v = np.clip(base * light * dust[int(t * 12) % 8], 0, 255).astype(np.uint8)
        return np.dstack([v, v, v, np.full_like(v, 255)])
    return fn


def cut_subject(a, path, W, H, fps, most=0.85):
    """Mặt nạ nhân vật của một ảnh, khớp đúng khung đã cắt. Có sẵn <tên>-tach.png (cùng cỡ ảnh gốc) thì dùng; không tách được thì None."""
    own = Path(path).with_name(Path(path).stem + "-tach.png")
    if own.is_file(): return cover(load(own, keep=True), W, H, a.focus)[..., 3].copy()
    f = Path(__file__).resolve().parents[2] / "subject-text-video" / "scripts"
    try:
        if not (f / "subjectkit.py").is_file(): raise RuntimeError("thiếu skill subject-text-video")
        sys.path.insert(0, str(f))
        from subjectkit import Matte
        ns = argparse.Namespace(**{**vars(a), "clip": str(path), "start": 0.0, "model": "u2net", "key": None, "key_range": 28})
        m = Matte(ns, Clip(path, W, H, fps, focus=a.focus), W, H, 1).at(0)
    except (Exception, SystemExit) as e:  # noqa: BLE001
        print(f"  cảnh báo: không tách được nhân vật trong {Path(path).name} ({e}); bỏ phần trồi lên. Có thể tự đặt {own.name} cạnh ảnh")
        return None
    if not 0.03 < (m > 127).mean() < most:
        print(f"  cảnh báo: {Path(path).name} không có nhân vật rõ, bỏ phần trồi lên; nên đổi ảnh khác")
        return None
    return m


def stack(a, sh, t0):
    """Thẻ ảnh trượt vào xếp hàng trên giấy xám; tối đen; ảnh vào xen kẽ nửa trái, nửa phải; nhân vật tách nền trồi lên trên giấy;
    nền hiện ra rồi cắt theo nhịp. Mọi mốc tính theo g, giây một nhịp (clip gốc 0,47)."""
    W, H, n, fps = sh.W, sh.H, len(a.photos), sh.fps
    b = beats(a, 8)
    g, t1 = a.gap, t0 - 0.07  # clip gốc: thẻ đầu đã trượt được một đoạn ở khung đầu
    if b:
        g, t1 = b[1] - b[0], t0 + b[0]
        while g > 0.75: g /= 2
        while g < 0.35: g *= 2
    k = min(n, a.cards or (4 if W >= H else 3))
    cw = min(0.91 * W / (1 + 1.29 * (k - 1)), 0.45 * 0.76 * H)
    ch, step = cw / 0.45, 0.91 * W / (1 + 1.29 * (k - 1)) * 1.29
    xs = [W * 0.51 + step * ((k - 1) / 2 - i) for i in range(k)]  # xếp từ phải sang trái
    off = sh.snap(t1 + k * g)  # tắt thẻ, đúng khung hình để nền tối cùng lúc
    t2 = off + g          # ảnh nửa khung bắt đầu
    more = [a.photos[(k + i) % n] for i in range(max(n, 8) + 4)]
    m = max(4, min(8, n // 2 * 2)) if a.panels is None else a.panels
    pan = more[:m]
    each = 0.3 * g
    t3 = t2 + (math.ceil((m + 1) * 0.3) * g if b else (m + 1) * each)  # có nhạc: ảnh cuối giữ tới phách kế
    tail = [p for p in a.photos[k + m:]]
    i = m
    while len(tail) < 3 and i < len(more):
        if more[i] not in tail: tail.append(more[i])
        i += 1
    if a.pop: tail = [a.pop] + [p for p in tail if Path(p) != Path(a.pop)]
    mask = None if a.no_pop else cut_subject(a, tail[0], W, H, fps)
    t4 = sh.snap(t3 + g if mask is not None else t3)
    pap = paper(W, H, a.seed)

    def light(t):
        if t < off - 1e-4:
            j = max(0, math.floor((t - t1) / g))
            if j == 0: return float(np.interp(t - t1, [0, 0.14, 0.22, 0.3, 0.47], [0.62, 0.65, 0.78, 0.68, 0.72]))
            return float(np.interp((t - t1) / g - j, [0, 0.12, 0.28, 0.55, 0.8, 1], [0.74, 1, 0.95, 0.72, 0.66, 0.72]))
        if t < off + 0.9 * g: return float(np.interp((t - off) / g, [0, 0.22, 0.43, 0.6, 0.76, 0.82, 0.9], [0.2, 0.7, 0.92, 0.7, 0.25, 0, 0]))
        return 1.0
    sh.scenes.append(Layer("nen-giay", 0, t4, lambda t: pap(light(t), t)))

    slide, dx, dy = 0.36, round(-0.016 * W), round(0.04 * min(H, ch / 0.76))
    for i in range(k):
        im = cover(load(a.photos[i]), round(cw), round(ch), a.focus)
        im[..., 3] = 255
        s0 = max(0.0, t1 + i * g)
        lag, frm = s0 - (t1 + i * g) + (0.08 if i == 0 and not b and t0 == 0 else 0), 1 if i % 2 else -1  # thẻ 2, 4 từ dưới; 1, 3 từ trên

        def fn(t, im=im, x=xs[i], lag=lag, frm=frm):
            def one(u):
                u += lag
                y = H * 0.52 + frm * 0.5 * H * (1 - clamp(u / slide)) ** 1.6
                card = place(im, W, H, x, y, 1.0, -6.7)
                sha = np.zeros_like(card)
                sha[..., 3] = cv2.warpAffine(card[..., 3], np.float32([[1, 0, dx], [0, 1, dy]]), (W, H)) * 0.36  # bóng cứng lệch trái, xuống dưới
                return fade(over(sha, card), clamp(0.3 + u / 0.09))
            return blur_time(one, t, 0.5 / fps, a.blur if t < slide else 1)
        sh.overlays.append(Layer(f"the-{i + 1}", sh.snap(s0), sh.snap(off) - sh.snap(s0), fn))

    pw, fe, X = 0.62 * W, 0.2 * W, np.arange(W, dtype=np.float32)
    for j, p in enumerate(pan):
        last, sd = j == m - 1, 1 if j % 2 else -1  # chẵn: nửa trái, lẻ: nửa phải
        full = Clip(p, W, H, fps, focus=a.focus).at(0)
        s0 = sh.snap(t2 + j * each)
        d = sh.snap(t3) - s0 if j >= m - 2 else sh.snap(t2 + (j + 2) * each + 0.14) - s0  # còn tới khi ảnh cùng nửa đè kín

        def fn(t, full=full, sd=sd, last=last, d=d):
            q = e_out(clamp(t / 0.14))
            wide = e_io(seg(t, 0.09, 0.2)) if last else 0  # ảnh cuối tràn ra cả khung
            z = 1 + 0.04 * t / d
            x = W / 2 + sd * W * (0.25 * (1 - wide) + 0.18 * (1 - q))
            im = place(full, W, H, x, H / 2, z * mix(1.0, 1.04, wide), edge=False)
            reach = mix(0.12 * W, pw, q) + wide * (W + fe - pw)
            pos = X if sd < 0 else W - 1 - X
            al = np.clip((reach + fe / 2 - pos) / fe, 0, 1)
            side = np.clip(((x + W * z / 2) - X if sd < 0 else X - (x - W * z / 2)) / fe, 0, 1)  # mép trong của ảnh luôn mờ, không lộ cạnh
            al = np.minimum(al, np.maximum(side, seg(wide, 0.85, 1)))
            al = al * al * (3 - 2 * al) * clamp(0.45 + t / 0.08)
            return (im.astype(np.float32) * al[None, :, None]).astype(np.uint8)
        sh.overlays.append(Layer(f"nua-{j + 1}", s0, d, fn))

    if mask is not None:
        full = Clip(tail[0], W, H, fps, focus=a.focus).at(0)
        sub = cv2.multiply(full, cv2.merge([mask] * 4), scale=1 / 255)
        sub[..., 3] = mask

        def rise(t):
            def one(u):
                y = np.interp(u / g, [0, 0.13, 0.28, 0.43, 0.6, 0.75, 0.9, 1], [1, 0.6, 0.15, 0.115, 0.075, 0.04, 0.015, 0])
                return place(sub, W, H, W / 2, H / 2 + float(y) * H)
            return blur_time(one, t, 0.5 / fps, a.blur if t < 0.3 * g else 1)
        sh.overlays.append(Layer("troi-len", sh.snap(t3), t4 - sh.snap(t3), rise))
    at = [sh.snap(t4 + i * g) for i in range(len(tail))]
    at.append(at[-1] + sh.snap(g + 0.8))
    for i, p in enumerate(tail):
        c, d = Clip(p, W, H, fps, focus=a.focus), at[i + 1] - at[i]
        sh.scenes.append(Layer(Path(p).stem, 0, d, lambda t, im=c.at(0), d=d: place(im, W, H, W / 2, H / 2, 1 + 0.04 * t / d, edge=True),
                               src=p if a.capcut else None, zoom=[1.0, 1.04]))


class Walker:
    """Người đi vào đường hầm: PNG tách nền (tự nhún theo bước) hoặc clip có nền trong suốt (.mov, .webm)."""

    def __init__(self, path, top, fps, dur):
        self.fps, self.still, self.tmp = fps, Path(path).suffix.lower() in IMG, None
        if self.still: ims = [load(path, keep=True)]
        else:
            self.tmp = tempfile.TemporaryDirectory()
            dec = ["-c:v", "libvpx-vp9"] if Path(path).suffix.lower() == ".webm" else []
            run(["ffmpeg", "-v", "error", "-t", dur + 0.1, *dec, "-i", path, "-vf", f"fps={fps},scale=-2:'min(ih,{round(top * 1.3)})',format=rgba",
                 "-compression_level", "1", Path(self.tmp.name) / "%05d.png"])
            self.files = sorted(Path(self.tmp.name).iterdir())
            if not self.files: die(f"{Path(path).name}: không đọc được khung hình nào")
            if len(self.files) < dur * fps - 2: print(f"  cảnh báo: {Path(path).name} chỉ dài {len(self.files) / fps:.1f}s, đoạn sau đứng ở khung cuối")
            ims = [load(f, keep=True) for f in self.files[::max(1, len(self.files) // 12)]]
        if all(im[..., 3].min() > 250 for im in ims): die(f"{Path(path).name} chưa tách nền: cần PNG hoặc .mov/.webm có nền trong suốt")
        m = np.max([im[..., 3] for im in ims], axis=0) > 20     # khung chung cho cả clip, người không giật
        ys, xs = np.nonzero(m)
        if not len(ys): die(f"{Path(path).name} trống")
        pad = 0 if self.still else 6
        self.box = max(0, ys.min() - pad), min(m.shape[0], ys.max() + 1 + pad), max(0, xs.min() - pad), min(m.shape[1], xs.max() + 1 + pad)
        self.im = self.cut(ims[0])

    def cut(self, im): return im[self.box[0]:self.box[1], self.box[2]:self.box[3]]

    def at(self, t):
        if self.still: return self.im
        return self.cut(load(self.files[min(round(t * self.fps), len(self.files) - 1)], keep=True))


# Đo trên khung hình clip gốc, đã trải phẳng thành ống: độ sáng và độ ngả xám theo góc quanh ống (0 là đỉnh, 180 là đáy)
FLOOR = ((0, 105, 115, 125, 135, 145, 155, 165, 180), (1, 1, .97, .90, .76, .62, .48, .40, .36), (0, 0, .04, .08, .15, .38, .45, .5, .5))


def tunnel(a, sh, t0):
    """Đường hầm ảnh: ảnh dán kín thành ống, lao về phía người xem; một người đi vào vầng sáng cuối ống."""
    W, H, P = sh.W, sh.H, len(a.photos)
    N, L, LOW = a.around, 0.80, 0.916      # số ảnh một vòng, bề dài một vòng, máy quay thấp hơn trục ống 0,916 bán kính
    if a.bpm or a.music:
        b = beats(a, 8)
        rate, first = (len(b) - 1) / (b[-1] - b[0]), b[0]
        while rate > 1.6: rate /= 2
        while rate < 0.8: rate *= 2
        print(f"  {rate:.2f} vòng ảnh mỗi giây, khớp phách")
    else: rate, first = 1.11, 0.0
    rate *= a.rush
    dur = sh.snap(a.sec)
    wide_ = W >= H
    F, tilt = (0.99 * W, 0.224) if wide_ else (1.15 * H, 0.325)     # tiêu cự, góc máy ngửa lên (13 độ)
    # --- mỗi điểm ảnh nằm ở đâu trên thành ống
    X, Y = np.meshgrid((np.arange(W, dtype=np.float32) + .5 - W / 2) / F, (H * 0.508 - np.arange(H, dtype=np.float32) - .5) / F)
    up, ahead = Y * math.cos(tilt) + math.sin(tilt), math.cos(tilt) - Y * math.sin(tilt)
    q = X * X + up * up
    s = (LOW * up + np.sqrt(LOW * LOW * up * up + q * (1 - LOW * LOW))) / np.maximum(q, 1e-7)
    z = np.clip(s * ahead, 0.02, 400).astype(np.float32)           # xa máy quay bao nhiêu bán kính ống
    ang = np.arctan2(X * s, up * s - LOW) / (2 * math.pi)          # 0 ở đỉnh ống
    # --- tập ảnh, nhiều cỡ để phần xa không răng cưa
    tw, th = (240, 320) if a.draft else (384, 512)
    cols = max(1, min(P, 32000 // tw))
    rows = math.ceil(P / cols)
    base = np.zeros((rows * th, cols * tw, 3), np.uint8)
    for i, f in enumerate(a.photos):
        y, x = i // cols * th, i % cols * tw
        im = cover(load(f), tw, th, a.focus, Path(f).name)[..., :3].copy()
        im[:th // 85] = im[:th // 85] * 0.5                        # khe tối mảnh giữa hai vòng
        base[y:y + th, x:x + tw] = im
    lod = [(base, tw, th)]
    while lod[-1][1] > 6:
        w, h = lod[-1][1] // 2, lod[-1][2] // 2
        lod.append((np.concatenate([np.concatenate([cv2.resize(lod[-1][0][r * lod[-1][2]:(r + 1) * lod[-1][2], c * lod[-1][1]:(c + 1) * lod[-1][1]], (w, h), interpolation=cv2.INTER_AREA)
                                                    for c in range(cols)], 1) for r in range(rows)], 0), w, h))
    gy, gx = np.gradient(z)
    wide, long = F * 2 * math.pi / N / np.maximum(s, 1e-3), L / np.maximum(np.hypot(gx, gy), 1e-6) * tw / th   # cỡ một ô trên khung, tính bằng điểm ảnh
    size = np.minimum(np.minimum(wide, long) * 1.8, np.sqrt(wide * long))        # ô bị ép dẹt ở đáy ống: giữ nét chiều dài
    want = np.clip(np.log2(tw / np.maximum(size, 1)), 0, len(lod) - 1.001)
    pick = np.floor(want + 0.35).astype(np.int32)
    bands = []
    for k, (img, w, h) in enumerate(lod):
        px = np.flatnonzero(pick == k)
        if not len(px): continue
        px = np.concatenate([px, np.repeat(px[-1:], -len(px) % 1024)]).reshape(-1, 1024)   # xếp thành bảng cho cv2.remap
        bands.append((img, w, h, px))
    # --- sáng tối: đáy ống tối dần và ngả xám, cuối ống là đĩa trắng rõ viền, chân đĩa ngả xám
    ease = lambda x, lo, hi: (lambda k: k * k * (3 - 2 * k))(np.clip((x - lo) / (hi - lo), 0, 1))
    deg = np.abs(ang) * 360
    shade, grey = np.interp(deg, FLOOR[0], FLOOR[1]), np.interp(deg, FLOOR[0], FLOOR[2])
    end = ease(z, 12.8, 17.5)
    veil = np.maximum(ease(z, 6.0, 14.0) * 0.55 * shade ** 1.5, end)
    ys = np.nonzero(end > 0.5)[0]
    y0, y1 = (ys.min(), ys.max()) if len(ys) else (0, H)
    k = np.clip(((np.arange(H) - y0) / max(1, y1 - y0) - 0.35) / 0.65, 0, 1) ** 1.5
    plate = (240 - 100 * k)[:, None]
    mul = (shade * (1 - veil))[..., None]
    white = np.repeat((veil * plate)[..., None], 3, 2).astype(np.float32)
    keep, pale = (np.repeat(x, 3, 2).astype(np.float32) for x in (mul * (1 - grey[..., None]), mul * grey[..., None] * 0.3))
    # --- phần không đổi theo giờ: cột ảnh và chỗ trong ảnh theo chiều ngang
    u = ang * N + 0.5
    col = np.floor(u).astype(np.int32)
    u, col, deep = (u - col).astype(np.float32), col % N, (z / L).astype(np.float32)
    bands = [(img, w, h, px, deep.take(px), col.take(px), np.clip(u.take(px) * w, .5, w - .5) - .5) for img, w, h, px in bands]

    K = min(a.strip or N, P, N)

    def ring(n):
        """Vòng thứ n: một dải K ảnh lặp lại quanh ống như clip gốc; các vòng lần lượt lấy hết bộ ảnh rồi mới xáo lại."""
        out, i = [], (n + 1000) * K
        while len(out) < K:
            v = int(np.random.default_rng([a.seed, i // P]).permutation(P)[i % P])
            if v not in out: out.append(v)
            i += 1
        out = [out[j % K] for j in range(N)]
        if out[-1] == out[0] and K > 2: out[-1] = out[1]          # chỗ giáp vòng: hai ô cạnh nhau không trùng
        return np.array(out, np.int32)
    memo = {}

    def room(t):
        go = (t - first) * rate + 40
        out = np.empty((H * W, 3), np.uint8)
        for img, w, h, px, z, c, ux in bands:
            v = z + np.float32(go)
            n = v.astype(np.int32)                           # vòng thứ mấy
            v -= n                                           # 0 ở mép gần (đầu ảnh), 1 ở mép xa (chân ảnh)
            lo, hi = int(n.min()), int(n.max())
            for i in range(lo, hi + 1):
                if i not in memo: memo[i] = ring(i)
            tab = np.concatenate([memo[i] for i in range(lo, hi + 1)])
            at = (n - lo) * N + c
            mx = (tab % cols * w).astype(np.float32).take(at) + ux
            my = (tab // cols * h - 0.5).astype(np.float32).take(at) + cv2.min(cv2.max(v * h, 0.5), h - 0.5)
            out[px] = cv2.remap(img, mx, my, cv2.INTER_LINEAR)
        f = out.reshape(H, W, 3).astype(np.float32)
        ash = cv2.transform(f, np.ones((3, 3), np.float32))  # tổng ba màu, để phần đáy ngả xám
        f = cv2.add(cv2.add(cv2.multiply(f, keep), cv2.multiply(ash, pale)), white)
        return cv2.cvtColor(cv2.convertScaleAbs(f), cv2.COLOR_RGB2RGBA)

    sh.scenes.append(Layer("duong-ham", 0, t0 + dur, room))
    if a.subject:
        who = Walker(a.subject, H * 0.75, sh.fps, t0 + dur)

        def walk(t):
            h = 1 / mix(1.54, 3.6, clamp(t / max(dur, 0.1)))             # đi xa dần: chiều cao giảm theo 1/khoảng cách
            foot = H * (0.945 + 0.115 * clamp((h - 0.33) / 0.32))
            h *= H * (1 if wide_ else 0.82)
            im = who.at(t)
            x, rot = W / 2, 0.0
            if who.still:
                w = t * 2 * math.pi * 0.95
                foot += -abs(math.sin(w)) * h * 0.014
                x, rot = W / 2 + math.sin(w) * h * 0.010, math.sin(w) * 0.7
            z = h / im.shape[0]
            if z < 0.5: im, z = cv2.resize(im, None, fx=z * 1.5, fy=z * 1.5, interpolation=cv2.INTER_AREA), 1 / 1.5
            return place(im, W, H, x, foot - h / 2, z, rot)
        sh.overlays.append(Layer("nguoi", 0, t0 + dur, walk))


# Đo trên clip gốc, tính theo bề ngang thẻ: đỉnh lưới, ô ảnh, khe; kéo ngang của hai nửa thẻ theo giây khi bị cắt chéo
GRID, CELL, GAP = 0.570, 0.221, 0.0205
CUBE, SLASH, FADE = 0.53, 0.87, 0.45
TURN = ((0, .03, .10, .19, .29, .38, .45, .52), (0, 9, 27, 42, 57, 69, 79, 90), (0, .22, .76, 1.02, .95, .60, .20, 0))   # khối xoay: giây, góc, độ lùi ra xa
SPLIT = ((0, .05, .066, .10, .17, .24, .40, .57, .64, .67, .70, .735, .77, .80, .835, .87),
         (.003, .004, .08, .262, .31, .34, .362, .40, .49, .535, .60, .68, .79, .91, 1.02, 1.12))
SERIF = [f"C:/Windows/Fonts/{n}" for n in ("cambria.ttc", "georgia.ttf", "times.ttf")] + ["/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"]
BOLD = [f"C:/Windows/Fonts/{n}" for n in ("cambriab.ttf", "georgiab.ttf", "timesbd.ttf")] + ["/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"]
SANS = [f"C:/Windows/Fonts/{n}" for n in ("seguisb.ttf", "segoeui.ttf", "arial.ttf")] + ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
EMOJI = "C:/Windows/Fonts/seguiemj.ttf"
EMO = re.compile("([\U0001F000-\U0001FAFF\u2600-\u27BF\u2B50\u2B55\u2190-\u21FF][\uFE0F\u200D\U0001F3FB-\U0001F3FF\u2640\u2642\u2764\U0001F000-\U0001FAFF]*)")


def face(paths, px):
    from PIL import ImageFont
    for p in paths:
        if Path(p).is_file(): return ImageFont.truetype(p, max(8, round(px)))
    die("không tìm thấy phông chữ, ghi --font tệp.ttf")


def caption(d, x, y, text, font, px, color):
    """Một dòng chữ có emoji màu, y là giữa dòng."""
    emo = face([EMOJI], px * 0.92) if Path(EMOJI).is_file() else None
    for part in EMO.split(text):
        if not part: continue
        if EMO.fullmatch(part):
            if emo is None: continue
            d.text((x, y), part, font=emo, embedded_color=True, anchor="lm")
            x += d.textlength(part, font=emo) + px * 0.12
        else:
            d.text((x, y), part, font=font, fill=color, anchor="lm")
            x += d.textlength(part, font=font)


def rows_of(d, text, font, px, wide):
    """Ngắt dòng theo từ cho vừa bề ngang."""
    out, cur = [], ""
    size = lambda s: sum(px * 1.25 if EMO.fullmatch(p) else d.textlength(p, font=font) for p in EMO.split(s) if p)  # noqa: E731
    for w in text.split():
        if cur and size(cur + " " + w) > wide: out, cur = out + [cur], w
        else: cur = (cur + " " + w).strip()
    return out + [cur] if cur else out, max([size(s) for s in out + [cur]] or [0])


def album(a):
    """Gom ảnh thành từng thẻ. Thư mục: chinh.*, bia.*, dai-dien.* và các ảnh còn lại; ảnh rời: cứ 7 ảnh một thẻ (chính, năm ô, bìa)."""
    cards, loose = [], []

    def deal(name, fs):
        own = {k: next((f for f in fs if f.stem.lower() == k), None) for k in ("chinh", "bia", "dai-dien")}
        rest = [f for f in fs if f not in own.values()]
        hero = own["chinh"] or rest.pop(0)
        top = own["bia"] or (rest.pop() if len(rest) > 5 else hero)
        cards.append((name, hero, rest or [hero], top, own["dai-dien"]))
    for p in map(Path, a.photos):
        if not p.is_dir(): loose.append(p); continue
        fs = sorted(f for f in p.iterdir() if f.suffix.lower() in IMG and not f.stem.endswith("-tach"))
        if len(fs) < 2: die(f"thư mục {p}: cần ít nhất 2 ảnh, đẹp nhất là 7 (chinh, bia và 5 ảnh ô)")
        deal(p.name, fs)
    loose = [f for f in loose if not f.stem.endswith("-tach")]
    for i in range(0, len(loose), 7):
        if len(loose) - i < 3 and cards: print(f"  bỏ {len(loose) - i} ảnh cuối, không đủ một thẻ"); break
        deal(loose[i].stem, loose[i:i + 7])
    for name, _, rest, _, _ in cards:
        if len(rest) < 5: print(f"  thẻ {name}: có {len(rest)} ảnh cho 5 ô nhỏ, ảnh sẽ lặp lại")
        if len(rest) > 5: print(f"  thẻ {name}: chỉ dùng 5 ảnh đầu cho ô nhỏ, bỏ {len(rest) - 5} ảnh")
    return cards


def leaf(a, card, say, cw, ch, fps):
    """Một thẻ bài đăng: ảnh bìa, hai ảnh đại diện, tên, câu nói, lưới 9 ô, người ở ảnh chính trồi lên khỏi lưới."""
    from PIL import Image, ImageDraw
    name, hero, rest, top, me = card
    S = 2                                                         # vẽ gấp đôi rồi thu lại cho mịn
    U, W, H = cw * S, cw * S, ch * S
    more = max(0.0, H / U - 4 / 3) * U                             # khung cao hơn 3:4: chia phần dư cho bìa, khoảng trên lưới và chân
    y_top, y_grid = round(0.2346 * U + 0.5 * more), round(GRID * U + 0.65 * more)
    page = Image.new("RGB", (W, H), rgb(a.paper))
    pic = lambda p, w, h, f=None: Image.fromarray(cover(load(p), w, h, a.focus if f is None else f)[..., :3])  # noqa: E731
    page.paste(pic(top, W, y_top, 0.35), (0, 0))
    d = ImageDraw.Draw(page)
    serif, sans = [a.font] if a.font else SERIF, SANS
    c, g = round(CELL * U), round(GAP * U)
    x0 = round((W - 3 * c - 2 * g) / 2)
    xs, ys = [x0 + i * (c + g) for i in range(3)], [y_grid + i * (c + g) for i in range(3)]
    box, bx, by = 2 * c + g, xs[1], ys[0]
    full = load(hero)
    h, w = full.shape[:2]
    k = min(1.0, 1400 / max(h, w))
    if k < 1: full = cv2.resize(full, (round(w * k), round(h * k)), interpolation=cv2.INTER_AREA)
    h, w = full.shape[:2]
    mask = None if a.no_pop else cut_subject(a, hero, w, h, fps, 0.92)
    ytop, xmid = 0, w / 2
    if mask is not None:
        yy, xx = np.nonzero(mask > 127)
        ytop, xmid = int(yy.min()), float(np.median(xx))
        if ytop < 0.012 * h:
            print(f"  cảnh báo: {Path(hero).name} cắt sát đầu người, không cho trồi khỏi lưới được; chọn ảnh còn khoảng trống trên đầu")
            mask, ytop = None, 0
    # phóng ảnh sao cho kín bốn ô, đầu người cao hơn mép lưới từ 0,07 tới 0,15 bề ngang thẻ
    rise = (0.07 * U, 0.15 * U + 0.1 * more) if mask is not None else (0, 0)
    z = max(box / w, (box + rise[0]) / (h - ytop))
    up = clamp((h - ytop) * z - box, *rise)                        # người nhô lên bao nhiêu
    ox, oy = clamp(bx + box / 2 - xmid * z, bx + box - w * z, bx), by - up - ytop * z
    # hai ảnh đại diện bo góc
    side, r = round(0.164 * U), round(0.011 * U)
    ava = pic(me or rest[3 % len(rest)], side, side, 0.25)
    m = Image.new("L", (side, side), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, side - 1, side - 1), r, fill=255)
    page.paste(ava, (round(0.768 * U), y_top - round(0.112 * U)), m)
    y_me = y_top + round(0.0755 * U)
    page.paste(ava, (round(0.036 * U), y_me), m)
    if a.who:
        px = 0.046 * U
        while d.textlength(a.who, font=face(serif, px)) > 0.5 * U and px > 0.02 * U: px *= 0.95
        f = face(serif, px)
        dark = Image.new("L", page.size, 0)                        # bóng rất nhẹ để tên trắng đọc được trên bìa sáng
        ImageDraw.Draw(dark).text((0.753 * U, y_top - 0.022 * U), a.who, font=f, fill=255, anchor="rs")
        dark = cv2.convertScaleAbs(cv2.GaussianBlur(np.array(dark)[:y_top], (0, 0), 0.009 * U), alpha=0.75)
        page.paste((0, 0, 0), (0, 0), Image.fromarray(dark))
        d.text((0.753 * U, y_top - 0.022 * U), a.who, font=f, fill="#FFFFFF", anchor="rs")
        at, f = (0.223 * U, y_me + 0.023 * U), f if a.font else face(BOLD, px)      # chữ đậm xanh nhạt, viền xanh mảnh
        d.text(at, a.who, font=f, fill="#6CAEDB", anchor="ls", stroke_width=max(1, round(0.0024 * U)), stroke_fill="#6CAEDB")
        d.text(at, a.who, font=f, fill="#A9DBFB", anchor="ls")
    if say:
        px = 0.0365 * U
        while True:                                              # chữ co lại cho vừa một dòng, dài quá thì hai dòng
            f = face(sans, px)
            ls, wide = rows_of(d, say, f, px, (0.93 - 0.215) * U)
            if (len(ls) == 1 or (px < 0.0325 * U and len(ls) == 2)) and wide <= 0.72 * U: break
            px *= 0.96
            if px < 0.024 * U: die(f"câu của thẻ {name} dài quá, để dưới 60 ký tự: {say}")
        y = y_me + 0.1175 * U
        if up: y -= clamp(y + 0.035 * U - (y_grid - up), 0, 0.05 * U)          # người vươn cao thì câu nói nhường lên
        for i, s in enumerate(ls): caption(d, 0.215 * U, y + (i - (len(ls) - 1) / 2) * px * 1.3, s, f, px, rgb(a.ink))
    # lưới 9 ô: ảnh chính chiếm bốn ô trên bên phải
    for i, (gx, gy) in enumerate(((0, 0), (0, 1), (0, 2), (1, 2), (2, 2))):
        page.paste(pic(rest[i % len(rest)], c, c), (xs[gx], ys[gy]))
    M = np.float32([[z, 0, ox + (z - 1) / 2], [0, z, oy + (z - 1) / 2]])
    if z < 0.6: full, mask = cv2.GaussianBlur(full, (0, 0), 0.4 / z), None if mask is None else cv2.GaussianBlur(mask, (0, 0), 0.4 / z)
    big = cv2.warpAffine(full, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)[..., :3]
    out = np.array(page)
    for gx in (1, 2):
        for gy in (0, 1): out[ys[gy]:ys[gy] + c, xs[gx]:xs[gx] + c] = big[ys[gy]:ys[gy] + c, xs[gx]:xs[gx] + c]
    if mask is not None:
        al = np.clip((mask.astype(np.float32) - 70) * 1.7, 0, 255).astype(np.uint8)
        al = cv2.warpAffine(al, M, (W, H), flags=cv2.INTER_LINEAR)
        al[by + box:] = 0
        v = al[..., None].astype(np.float32) / 255
        out = (out * (1 - v) + big * v).astype(np.uint8)
    out = cv2.resize(out, (cw, ch), interpolation=cv2.INTER_AREA)
    return cv2.cvtColor(out, cv2.COLOR_RGB2RGBA)


def cube(A, B, t, bg, cx, cy):
    """Thẻ A xoay sang phải, thẻ B theo vào từ bên trái như hai mặt khối vuông, chân có bóng phản chiếu."""
    ch, cw = A.shape[:2]
    H, W = bg.shape[:2]
    q, mid = math.radians(np.interp(t, TURN[0], TURN[1])), float(np.interp(t, TURN[0], TURN[2]))
    s, c = math.sin(q), math.cos(q)
    far, sq = 6.33 + 1.75 * mid, 1 - 0.143 * mid
    def at(x, z):  # noqa: E306
        k = 5.33 / (far - z)
        return cx + x * k * cw / 2 * sq, ch / 2 * k
    left, edge, right = at(-c - s, s - c), at(s - c, s + c), at(c + s, c - s)
    out = bg
    for im, (xa, ha), (xb, hb) in ((B, left, edge), (A, edge, right)):
        if xb - xa < 1: continue
        im = cv2.resize(im, (max(2, min(cw, round((xb - xa) * 1.3))), ch), interpolation=cv2.INTER_AREA)   # thu ngang trước, mặt nghiêng không răng cưa
        w = im.shape[1]
        deep = (ch - np.arange(ch, dtype=np.float32)) / ch
        ramp = 0.36 * np.clip(1 - deep / 0.5, 0, 1) * np.clip((deep - 0.006) / 0.01, 0, 1)
        low = (im.astype(np.float32) * ramp[:, None, None]).astype(np.uint8)       # chân thẻ lật xuống sàn bóng, xám và rõ, sát mép có vạch tối
        src = np.float32([[0, 0], [w, 0], [w, ch], [0, ch]])
        for pic, quad in ((low, [(xa, cy + 3 * ha), (xb, cy + 3 * hb), (xb, cy + hb), (xa, cy + ha)]),
                          (im, [(xa, cy - ha), (xb, cy - hb), (xb, cy + hb), (xa, cy + ha)])):
            out = over(out, cv2.warpPerspective(pic, cv2.getPerspectiveTransform(src, np.float32(quad)), (W, H), flags=cv2.INTER_LINEAR))
    return out


def slash(a, A, B, t, fps):
    """Thẻ A bị cắt chéo từ góc phải trên xuống góc trái dưới, hai nửa kéo ngang ra hai bên, khựng lại rồi văng đi; thẻ B nằm dưới."""
    ch, cw = A.shape[:2]
    y, x = np.mgrid[0:ch, 0:cw].astype(np.float32)
    side = (1 - y / ch) * cw - x                                   # dương là nửa trên bên trái
    n = math.hypot(1, cw / ch)
    parts = [(-1, np.clip(side / n + 0.5, 0, 1)), (1, np.clip(-side / n + 0.5, 0, 1))]
    parts = [(sg, (A.astype(np.float32) * m[..., None]).astype(np.uint8)) for sg, m in parts]

    off, soon = (float(np.interp(u, *SPLIT)) * cw for u in (t, t + 1 / fps))
    top = blank(cw, ch)
    for sg, im in parts: top = over(top, cv2.warpAffine(im, np.float32([[1, 0, sg * off], [0, 1, 0]]), (cw, ch)))
    k = round(min(0.028 * cw, (soon - off) * 0.32)) if off > 0.02 * cw else 0   # nhoè ngang theo tốc độ sắp tới; lúc mới cắt chỉ là một vạch mảnh
    if a.blur > 1 and k > 1: top = cv2.blur(cv2.blur(top, (k, 1)), (k, 1))
    sha = cv2.GaussianBlur(top[..., 3], (0, 0), cw * 0.011)
    under = cv2.multiply(B, cv2.merge([255 - cv2.convertScaleAbs(sha, alpha=0.75)] * 3 + [np.full_like(sha, 255)]), scale=1 / 255)
    return over(under, top)


def post(a, sh, t0):
    """Thẻ bài đăng: mỗi bộ ảnh một thẻ, người ở ảnh chính trồi khỏi lưới 9 ô; đổi thẻ bằng khối xoay rồi cắt chéo."""
    W, H = sh.W, sh.H
    cards, n = album(a), 0
    wide = W / H > 0.78
    ch = round(H * 0.94) // 2 * 2 if wide else H                    # khung ngang, vuông: thẻ 3:4 đứng giữa
    cw = round(ch * 0.75) // 2 * 2 if wide else W
    x0, y0 = (W - cw) // 2, (H - ch) // 2
    said = a.say or []
    if len(said) > len(cards): print(f"  có {len(said)} câu cho {len(cards)} thẻ, bỏ câu thừa")
    pages, backs = [], []
    for i, c in enumerate(cards):
        pages.append(leaf(a, c, said[i] if i < len(said) else "", cw, ch, sh.fps))
        if wide:
            b = cv2.GaussianBlur(cover(load(c[3]), W // 4, H // 4), (0, 0), W / 130)
            b = cv2.convertScaleAbs(cv2.resize(b, (W, H), interpolation=cv2.INTER_CUBIC), alpha=0.55)
        else: b = blank(W, H, "#000000")
        b[..., 3] = 255
        backs.append(b)

    dim = np.zeros((H, W), np.uint8)
    dim[y0:y0 + ch, x0:x0 + cw] = 150
    dim = cv2.merge([255 - cv2.GaussianBlur(dim, (0, 0), W / 90)] * 3 + [np.full_like(dim, 255)])     # bóng quanh thẻ trên khung ngang

    def on(b, p):
        if not wide: return p
        o = cv2.multiply(b, dim, scale=1 / 255)
        o[y0:y0 + ch, x0:x0 + cw] = p
        return o
    each = a.each
    if a.bpm or a.music:
        b = beats(a, 4)
        step = (b[-1] - b[0]) / (len(b) - 1)
        each = step * max(1, round(each / step))
        while each < 1.3: each += step
        t0 += b[0]
        print(f"  mỗi thẻ {round(each / step)} phách ({each:.2f}s)")
    turns = {"xoay": ["cube"], "cat": ["slash"], "xen": ["cube", "slash"]}[a.turn]
    marks = [0.0] + [sh.snap(t0 + each * (i + 1)) for i in range(len(cards) - 1)]
    end = sh.snap(marks[-1] + max(each, 1.2) + 0.8 + (t0 if len(cards) == 1 else 0))
    now = 0.0
    for i, p in enumerate(pages):
        start = marks[i]
        if i:
            kind = turns[(i - 1) % len(turns)]
            d = sh.snap(CUBE if kind == "cube" else SLASH)
            A, B, ba, bb = pages[i - 1], p, backs[i - 1], backs[i]

            def turn(t, kind=kind, A=A, B=B, ba=ba, bb=bb, d=d):
                bg = ba if ba is bb else cv2.addWeighted(ba, 1 - clamp(t / d), bb, clamp(t / d), 0)
                if kind == "cube": return cube(A, B, t + 0.5 / sh.fps, bg, x0 + cw / 2, y0 + ch / 2)
                return on(bg, slash(a, A, B, t, sh.fps))
            sh.scenes.append(Layer(f"{'xoay' if kind == 'cube' else 'cat-cheo'}-{i}", 0, d, turn))
            now = start + d
            print(f"  {'xoay khối' if kind == 'cube' else 'cắt chéo'} ở {start:.2f}s: đặt tiếng {'whoosh' if kind == 'cube' else 'chém rồi whoosh'}")
        stop = marks[i + 1] if i + 1 < len(pages) else end - FADE
        still = on(backs[i], p)
        sh.scenes.append(Layer(f"the-{i + 1}", 0, sh.snap(stop) - sh.snap(now), lambda t, im=still: im, still=True))
        now = stop
    last = on(backs[-1], pages[-1])

    def out(t):
        o = cv2.convertScaleAbs(last, alpha=1 - clamp((t + 0.5 / sh.fps) / FADE))
        o[..., 3] = 255
        return o
    sh.scenes.append(Layer("mo-den", 0, sh.snap(FADE), out))


MODES = {"wall": wall, "spin": spin, "grid": grid, "reel": reel, "stack": stack, "tunnel": tunnel, "post": post}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("mode", choices=MODES)
    p.add_argument("photos", nargs="+")
    common(p)
    p.add_argument("--music")
    p.add_argument("--music-in", type=float, default=0)
    p.add_argument("--bpm", type=float)
    p.add_argument("--cover", help="ảnh bìa cho khe mở màn")
    p.add_argument("--open", type=float, default=3.0, help="giây mở xong khe")
    p.add_argument("--tilt", type=float, default=-30, help="độ nghiêng ban đầu của khe")
    p.add_argument("--bg", default="#0B0B0E")
    p.add_argument("--accent", default="#FFD9A0", help="màu quầng sáng quanh ảnh (wall)")
    p.add_argument("--focus", type=float, default=0.4, help="0 giữ phần trên của ảnh, 1 phần dưới")
    p.add_argument("--blur", type=int, default=4, help="số khung con nhoè chuyển động, 1 = tắt")
    p.add_argument("--gap", type=float, help="wall: giây giữa hai ảnh (0.45); stack: giây một nhịp (0.47)")
    p.add_argument("--life", type=float, default=2.6, help="wall: giây một ảnh thu nhỏ tới hết")
    p.add_argument("--subject", help="wall: PNG tách nền đứng trước tường ảnh; tunnel: PNG, .mov hoặc .webm nền trong suốt, người quay lưng")
    p.add_argument("--subject-alpha", type=float, default=1.0)
    p.add_argument("--seed", type=int, default=7)
    p.add_argument("--each", type=float, help="spin: giây mỗi ảnh (0.8); reel: giây mỗi ảnh (2); post: giây mỗi thẻ (1.72)")
    p.add_argument("--angle", type=float, default=15, help="spin: độ xoay ban đầu")
    p.add_argument("--step", type=int, default=15, help="grid: số khung hình giữa hai ảnh")
    p.add_argument("--lyrics", help="reel: lời .srt")
    p.add_argument("--cards", type=int, help="stack: số thẻ xếp hàng ở đầu (mặc định 4 khung ngang, 3 khung dọc)")
    p.add_argument("--panels", type=int, help="stack: số ảnh vào xen kẽ nửa khung (mặc định theo số ảnh, 4-8)")
    p.add_argument("--pop", help="stack: ảnh có nhân vật trồi lên trên giấy")
    p.add_argument("--no-pop", action="store_true", help="stack: bỏ đoạn nhân vật trồi lên; post: người nằm gọn trong lưới")
    p.add_argument("--sec", type=float, default=8.0, help="tunnel: độ dài đoạn đường hầm")
    p.add_argument("--around", type=int, default=25, help="tunnel: số ảnh một vòng ống")
    p.add_argument("--strip", type=int, default=5, help="tunnel: mỗi vòng là dải mấy ảnh lặp lại, 0 là mỗi ô một ảnh")
    p.add_argument("--rush", type=float, default=1.0, help="tunnel: nhanh chậm, 1 là như clip gốc")
    p.add_argument("--who", default="", help="post: tên hiện trên thẻ")
    p.add_argument("--say", action="append", help="post: câu của một thẻ, ghi nhiều lần theo thứ tự thẻ")
    p.add_argument("--turn", choices=("xen", "xoay", "cat"), default="xen", help="post: đổi thẻ bằng khối xoay, cắt chéo, hay xen kẽ")
    p.add_argument("--paper", default="#FFFFFF", help="post: màu giấy của thẻ")
    p.add_argument("--ink", default="#333333", help="post: màu câu nói")
    p.add_argument("--font", help="post: phông của tên")
    a = p.parse_args()
    a.photos = [f for x in a.photos for f in (sorted(glob.glob(x)) if any(c in x for c in "*?") else [x])]
    if not a.photos: die("không thấy ảnh nào")
    if a.mode == "post" and not any(x.split("=")[0] == "--size" for x in sys.argv): a.size = "1080x1440"  # như clip gốc
    if a.mode != "post" and any(Path(f).is_dir() for f in a.photos): die("kiểu này nhận tệp ảnh, không nhận thư mục (chỉ post nhận thư mục)")
    if a.mode != "post" and len(a.photos) < 2: die("cần ít nhất 2 ảnh")
    a.each = a.each or {"reel": 2.0, "post": 1.72}.get(a.mode, 0.8)
    if a.gap is not None and a.gap < 0.2: die("--gap từ 0.2 trở lên")
    a.gap = a.gap or (0.47 if a.mode == "stack" else 0.45)
    if a.panels is not None and not 2 <= a.panels <= 10: die("--panels từ 2 đến 10")
    if a.pop and not Path(a.pop).is_file(): die(f"không thấy ảnh {a.pop}")
    if a.cards is not None and not 2 <= a.cards <= 6: die("--cards từ 2 đến 6")
    if not 1 <= a.sec <= 120: die("--sec từ 1 đến 120")
    if not 8 <= a.around <= 80: die("--around từ 8 đến 80")
    if not 0.2 <= a.rush <= 3: die("--rush từ 0.2 đến 3")
    if a.mode == "post" and a.each < 1.2: die("--each của post từ 1.2 trở lên, ngắn hơn thì chưa kịp đọc đã đổi thẻ")
    if not re.fullmatch(r"\d+x\d+", a.size.lower()): die(f"--size phải có dạng 1080x1440, nhận '{a.size}'")
    if a.strip < 0: die("--strip từ 0 trở lên")
    if a.subject and not Path(a.subject).is_file(): die(f"không thấy tệp {a.subject}")
    a.blur = 1 if a.draft else max(1, a.blur)
    sh = show_from(a, f"ky niem {a.mode}")
    # phần chính chạy sẵn phía sau khe; lưới 9 ô thì chờ khe mở xong mới bung
    t0 = (sh.snap(a.open) if a.mode == "grid" else 0.5) if a.cover else 0.0
    MODES[a.mode](a, sh, t0)
    if a.cover: slit(a, sh, a.open)
    if a.music:
        total = sum(s.dur for s in sh.scenes)
        # nhạc vào cùng lúc với phần chính để phách khớp
        sh.audio.append({"src": a.music, "start": t0, "in": a.music_in, "duration": min(total - t0, media_dur(a.music) - a.music_in), "fade_out": 0.8})
    deliver(sh, a)


if __name__ == "__main__":
    main()
