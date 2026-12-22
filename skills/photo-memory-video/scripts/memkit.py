"""Video ảnh kỷ niệm từ ảnh tĩnh. Ra MP4, hoặc từng lớp + spec.json cho CapCut.

    python memkit.py wall  anh/*.jpg --sheet xem.jpg --draft      # bức tường ảnh thu nhỏ dần
    python memkit.py spin  anh/*.jpg --music nhac.mp3 --out v.mp4 # vòng xoay ký ức theo phách
    python memkit.py grid  anh/*.jpg --out v.mp4                  # lưới 9 ô bậc thang
    python memkit.py reel  anh/*.jpg --lyrics loi.srt --out v.mp4 # dải ảnh trôi lên, lời bên cạnh
    python memkit.py stack anh/*.jpg --size 1920x1080 --out v.mp4 # thẻ ảnh giật vào xếp hàng, rồi ảnh vuốt theo nhịp
    thêm --cover bia.jpg vào lệnh bất kỳ: mở màn bằng khe nghiêng
    thêm --capcut thu-muc --name "Tên dự án": xuất cho capkit.py
"""
import argparse
import glob
import math
import random
import re
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parents[2] / "capcut-draft" / "scripts"
if not (KIT / "layerkit.py").is_file():
    sys.exit(f"LỖI: cần skill capcut-draft cạnh skill này ({KIT / 'layerkit.py'})")
sys.path.insert(0, str(KIT))
import numpy as np  # noqa: E402
from layerkit import cv2  # noqa: E402  (báo cách cài nếu thiếu)
from layerkit import (Clip, Layer, blank, blur_time, clamp, common, cover, cover_rot, deliver, detect_beats, die, e_expo,  # noqa: E402
                      e_io, e_out, fade, glow, load, media_dur, mix, over, place, rgb, seg, show_from)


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
    """Nền giấy xám: trên sáng dưới tối, tối bốn góc, lấm tấm hạt bụi."""
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    v = 222 - 70 * (y / H) ** 1.3
    v -= 38 * (((x / W - 0.5) * 1.6) ** 2 + ((y / H - 0.45) * 1.4) ** 2)
    rng = np.random.default_rng(seed)
    v += rng.normal(0, 2.2, (H, W))
    for _ in range(int(W * H / 9000)):  # hạt bụi, sợi giấy
        cx, cy, r = rng.uniform(0, W), rng.uniform(0, H), rng.uniform(0.6, 2.2) * max(1, W / 1280)
        cv2.circle(v, (int(cx), int(cy)), max(1, int(r)), float(rng.uniform(40, 110)), -1, cv2.LINE_AA)
    v = cv2.GaussianBlur(np.clip(v, 0, 255), (0, 0), 0.6)
    out = np.dstack([v, v, v * 0.985, np.full_like(v, 255)])
    return out.round().astype(np.uint8)


def stack(a, sh, t0):
    """Nền giấy xám, thẻ ảnh viền trắng giật vào lần lượt, xen kẽ từ dưới lên và từ trên xuống, xếp thành hàng từ phải sang trái;
    tắt thẻ, nền tối hẳn; rồi các ảnh vuốt vào từ trái, mép mờ rộng, đổi theo nhịp."""
    W, H, n = sh.W, sh.H, len(a.photos)
    rnd = random.Random(a.seed)
    k = min(n, a.cards or (4 if W >= H else 3))
    ch = min(0.8 * H, 0.86 * W / (0.6 * (1 + 0.86 * (k - 1))))  # cao thẻ: hàng k thẻ vừa khung
    cw = 0.6 * ch
    gap, move = a.gap if a.gap != 0.45 else 0.47, 0.14  # giây giữa hai thẻ; giây một thẻ giật vào
    xs = [W - 0.06 * W - cw / 2 - i * cw * 0.86 for i in range(k)]
    off = (W - (xs[0] + cw / 2 + xs[-1] - cw / 2)) / 2
    xs = [x + off for x in xs]
    starts = [t0 + i * gap for i in range(k)]
    stop = sh.snap(starts[-1] + move + 0.33)  # thẻ cuối đứng một chút rồi tắt
    dark = 0.4
    bg = paper(W, H, a.seed)
    sh.scenes.append(Layer("nen-giay", 0, sh.snap(stop + dark + 0.07), lambda t, im=bg: im, still=True))
    bw = max(2, round(ch * 0.018))
    for i in range(k):
        im = cover(load(a.photos[i]), round(cw) - 2 * bw, round(ch) - 2 * bw, a.focus)
        im[..., 3] = 255
        im = cv2.copyMakeBorder(im, bw, bw, bw, bw, cv2.BORDER_CONSTANT, value=(250, 250, 248, 255))
        pad = round(ch * 0.08)
        im = cv2.copyMakeBorder(im, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
        sha = np.zeros_like(im)
        sha[..., 3] = cv2.GaussianBlur(im[..., 3], (0, 0), ch * 0.02)
        sha = np.roll(np.roll((sha * 0.55).astype(np.uint8), round(ch * 0.012), 0), round(ch * 0.008), 1)
        card = over(sha, im)
        rot = (5 if i % 2 == 0 else -4) + rnd.uniform(-1.5, 1.5)
        frm = 1 if i % 2 else -1  # thẻ lẻ từ dưới lên, thẻ chẵn (trừ thẻ đầu) từ trên xuống
        x, y = xs[i], H * 0.52

        def fn(t, card=card, x=x, y=y, rot=rot, frm=frm, first=i == 0):
            def one(u):
                q = 1.0 if first and t0 == 0 else e_out(clamp(u / move))
                yy = mix(y + frm * H * 0.75, y, q)
                return fade(place(card, W, H, x, yy, 1.0, rot * mix(1.6, 1, q)), mix(0.35, 1, q))
            return blur_time(one, t, 0.7 / sh.fps, a.blur if t < move else 1)
        sh.overlays.append(Layer(f"the-{i + 1}", sh.snap(starts[i]), sh.snap(stop - starts[i]), fn))
    blk = blank(W, H, "#000000")
    sh.overlays.append(Layer("toi-dan", stop, sh.snap(dark + 0.07), lambda t: fade(blk, e_io(clamp(t / dark)))))
    # phần sau: ảnh vuốt vào từ trái, mép mờ rộng, mỗi ảnh một nhịp
    t1 = sh.snap(stop + dark + 0.07)
    rest = a.photos[k:] or a.photos
    b = beats(a, len(rest) + 1)
    each = (b[1] - b[0]) if b else a.each
    wipe = min(0.3, each * 0.75)
    X = np.arange(W, dtype=np.float32)[None, :]
    fe = 0.35 * W
    total = sh.snap(t1 + each * (len(rest) - 1) + each + 1.0)
    sh.scenes.append(Layer("nen-den", 0, total - sh.scenes[-1].dur, lambda t, im=blank(W, H, "#000000"): im, still=True))
    white = blank(W, H, "#FFFFFF")
    for j, p in enumerate(rest):
        im = Clip(p, W, H, sh.fps, focus=a.focus).at(0)
        last = j == len(rest) - 1
        d = sh.snap(each + wipe if not last else each + 1.0)

        def fn(t, im=im, d=d, first=j == 0):
            q = e_out(clamp(t / wipe))
            edge = mix(-fe, W + fe, q)
            al = np.clip((edge - X) / fe + 0.5, 0, 1) if q < 1 else None
            z = 1 + 0.05 * clamp(t / d) + 0.25 * (1 - q)  # trượt sang phải nên phóng thêm cho kín khung
            out = place(im, W, H, W / 2 - (1 - q) * W * 0.12, H / 2, z, edge=True)
            if al is not None:
                out = (out.astype(np.float32) * np.repeat(al[..., None], H, 0)).astype(np.uint8)
                if first: out = over(white, out)  # ảnh đầu vuốt vào trên nền trắng
            return out
        sh.overlays.append(Layer(f"anh-{j + 1}", sh.snap(t1 + j * each), d, fn))


MODES = {"wall": wall, "spin": spin, "grid": grid, "reel": reel, "stack": stack}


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
    p.add_argument("--gap", type=float, default=0.45, help="wall: giây giữa hai ảnh")
    p.add_argument("--life", type=float, default=2.6, help="wall: giây một ảnh thu nhỏ tới hết")
    p.add_argument("--subject", help="wall: PNG tách nền đứng trước tường ảnh")
    p.add_argument("--subject-alpha", type=float, default=1.0)
    p.add_argument("--seed", type=int, default=7)
    p.add_argument("--each", type=float, help="spin: giây mỗi ảnh (0.8); reel: giây mỗi ảnh (2)")
    p.add_argument("--angle", type=float, default=15, help="spin: độ xoay ban đầu")
    p.add_argument("--step", type=int, default=15, help="grid: số khung hình giữa hai ảnh")
    p.add_argument("--lyrics", help="reel: lời .srt")
    p.add_argument("--cards", type=int, help="stack: số thẻ xếp hàng ở đầu (mặc định 4 khung ngang, 3 khung dọc)")
    a = p.parse_args()
    a.photos = [f for x in a.photos for f in (sorted(glob.glob(x)) if any(c in x for c in "*?") else [x])]
    if len(a.photos) < 2: die("cần ít nhất 2 ảnh")
    a.each = a.each or {"reel": 2.0, "stack": 0.4}.get(a.mode, 0.8)
    if a.cards is not None and not 2 <= a.cards <= 6: die("--cards từ 2 đến 6")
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
