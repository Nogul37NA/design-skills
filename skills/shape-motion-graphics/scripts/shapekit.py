"""Đồ hoạ chuyển động từ hình cơ bản. Nền trong suốt (.mov cho CapCut) hoặc có nền (MP4).

    python shapekit.py list
    python shapekit.py dots   --out cham.mp4 --bg "#FFFFFF" --color "#111111"
    python shapekit.py ecg    --out tim.mov --color "#2FB4FF"
    python shapekit.py bounce --out nay.mp4 --text "Nảy lên nào"
    python shapekit.py fill   --to 72 --text "ĐÃ SẠC" --out day.mov
    python shapekit.py drop   --text "SALE" --out roi.mov          # hoặc --logo logo.png
    python shapekit.py bars   --values "Nệm 1:42,Nệm 2:68" --out cot.mov
"""
import argparse
import math
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parents[2] / "capcut-draft" / "scripts"
if not (KIT / "layerkit.py").is_file():
    sys.exit(f"LỖI: cần skill capcut-draft cạnh skill này ({KIT / 'layerkit.py'})")
sys.path.insert(0, str(KIT))
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
from layerkit import (FONT, Layer, blank, blur_time, clamp, common, damped, deliver, die, e_back, e_in, e_io, e_out, e_expo,  # noqa: E402
                      fade, from_pil, glow, load, mix, over, place, rgb, seg, show_from)

SS = 2  # vẽ gấp đôi rồi thu nhỏ cho mép mịn


class Pen:
    """Khung vẽ: toạ độ tính theo khung thật, gốc trên trái."""

    def __init__(self, W, H):
        self.W, self.H = W, H
        self.im = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def circle(self, x, y, r, c, rx=None):
        rx = r if rx is None else rx
        if r > 0.3 and rx > 0.3: self.d.ellipse([(x - rx) * SS, (y - r) * SS, (x + rx) * SS, (y + r) * SS], fill=c)

    def line(self, pts, w, c):
        if len(pts) < 2: return
        p = [(x * SS, y * SS) for x, y in pts]
        self.d.line(p, fill=c, width=max(1, round(w * SS)), joint="curve")
        for x, y in (p[0], p[-1]): self.d.ellipse([x - w * SS / 2, y - w * SS / 2, x + w * SS / 2, y + w * SS / 2], fill=c)

    def box(self, x0, y0, x1, y1, r, c, outline=None, w=0):
        if x1 - x0 < 1 or y1 - y0 < 1: return
        self.d.rounded_rectangle([x0 * SS, y0 * SS, x1 * SS, y1 * SS], min(r, (x1 - x0) / 2, (y1 - y0) / 2) * SS, fill=c, outline=outline, width=round(w * SS))

    def text(self, x, y, s, size, c, anchor="mm", font=FONT):
        self.d.text((x * SS, y * SS), s, font=ImageFont.truetype(font, max(6, round(size * SS))), fill=c, anchor=anchor)

    def done(self): return from_pil(self.im.resize((self.W, self.H), Image.BOX))


def fit(txt, maxw, size, font):
    while size > 8 and ImageFont.truetype(font, round(size)).getlength(txt) > maxw: size *= 0.95
    return size


def dots(a, W, H):
    """Một chấm hiện ra, tách thành hàng, sóng nhảy lệch nhịp, xếp vòng rồi xoay, gom lại thành một."""
    n, R, r = a.count, W * 0.23, W * 0.034
    gap = min(W * 0.14, W * 0.8 / n)

    def fn(t):
        p = Pen(W, H)
        born, row, ring, back = e_back(seg(t, 0, 0.35)), e_io(seg(t, 0.45, 0.95)), e_io(seg(t, 2.3, 2.9)), e_io(seg(t, 4.1, 4.6))
        spin = 360 * e_io(seg(t, 2.6, 4.4))
        bye = 1 + 0.35 * math.sin(math.pi * seg(t, 4.55, 4.8)) - e_in(seg(t, 4.8, 5.0)) * 1.0
        for i in range(n):
            x, y = W / 2 + (i - (n - 1) / 2) * gap * row, H / 2
            u = t - 1.05 - i * 0.07  # lệch nhịp 2 khung hình
            hop = sum(math.sin(math.pi * seg(u, k * 0.55, k * 0.55 + 0.42)) for k in range(2))
            y -= hop * H * 0.07
            g = math.radians(-90 + 360 * i / n + spin)
            x, y = mix(x, W / 2 + R * math.cos(g), ring), mix(y, H / 2 + R * math.sin(g), ring)
            x, y = mix(x, W / 2, back), mix(y, H / 2, back)
            s = born * max(0, bye) * (1 + 0.5 * back)
            p.circle(x, y, r * s * (1 + 0.18 * hop), a.accent if i == 0 and n > 1 and back < 1 else a.color, r * s * (1 - 0.12 * hop))
        return p.done()
    return 5.0, fn


def ecg(a, W, H):
    """Nét điện tâm đồ: đầu nét chạy nhanh rồi chậm lại, đuôi tan dần."""
    beat = [(0, 0), (.18, 0), (.24, -.10), (.30, 0), (.38, 0), (.42, .10), (.48, -.95), (.55, .55), (.60, 0), (.70, 0), (.78, -.22), (.86, 0), (1, 0)]
    n, A = max(1, a.count // 2), H * (0.11 if H > W else 0.28)
    xs = np.array([(k + x) / n * W for k in range(n) for x, _ in beat])
    ys = np.array([y for _ in range(n) for _, y in beat]) * A + H / 2
    full = np.linspace(0, W, W // 2)
    yy = np.interp(full, xs, ys)
    w = W / 150
    p = Pen(W, H)
    p.line(list(zip(full, yy)), w, a.color)
    art = glow(p.done(), a.color, W / 60, 1.6)
    X = np.arange(W, dtype=np.float32)

    def fn(t):
        run = seg(t, 0.1, 1.7)
        head = W * 1.08 * (0.55 * e_out(run) + 0.45 * run)
        tail = W * 1.5 * e_in(seg(t, 1.5, 2.9)) - W * 0.45
        m = np.clip((head - X) / 3, 0, 1) * np.clip((X - tail) / (W * 0.4), 0, 1)
        out = (art * m[None, :, None]).astype(np.uint8)
        if 0 < head < W:
            q = Pen(W, H)
            q.circle(head, float(np.interp(head, full, yy)), w * 1.9, "#FFFFFF")
            out = over(out, glow(q.done(), a.color, W / 45, 2.5))
        return out
    return 3.0, fn


def bounce(a, W, H):
    """Bóng rơi lên dây căng: dây võng theo bóng, bật lên, dây rung tắt dần. Cú nảy cuối bóng nằm yên trên dây."""
    y0, r, x0, x1 = H * 0.56, W * 0.055, W * 0.14, W * 0.86
    sag, hops = H * 0.055, [(0.0, 0.55, 0.36), (0.79, 1.49, 0.17), (1.71, 2.17, 0.07)]  # (bắt đầu, chạm dây, độ cao)
    press = [(0.55, 0.79, 1.0), (1.49, 1.71, 0.55), (2.17, 2.35, 0.28)]
    rest = 0.12

    def ball(t):
        for i, (s, e, h) in enumerate(hops):
            if s <= t < e:
                q = (t - s) / (e - s)
                return -h * H * (1 - q * q) if i == 0 else -h * H * (1 - (2 * q - 1) ** 2), 0.0
        for s, e, k in press:
            if s <= t < e:
                if s > 2: break
                v = k * math.sin(math.pi * (t - s) / (e - s))
                return v * sag, v
        u = t - 2.17
        v = rest + (0.28 * damped(u, 2.2, 4) * math.sin(min(1, u * 6) * math.pi / 2) if u > 0 else 0)
        return v * sag, v

    def fn(t):
        y, push = ball(t)
        off = next((t - e for s, e, k in reversed(press[:2]) if t >= e), None)
        free = 0.30 * damped(off, 5, 7) if off is not None and push == 0 else 0  # dây rung sau khi bóng rời
        bend = (push - free) * sag
        p = Pen(W, H)
        xs = np.linspace(x0, x1, 60)
        u = np.abs((xs - W / 2) / (x1 - W / 2))
        k = np.clip(abs(push) * 1.4, 0, 1)
        shape = (1 - u ** 2) * (1 - k) + (1 - u ** 1.25) * k  # bị đè thì nhọn hơn, rung tự do thì tròn
        p.line(list(zip(xs, y0 + r * 0.05 + bend * shape)), W / 110, a.color)
        for x in (x0, x1): p.circle(x, y0, W / 70, a.color)
        sq = 1 - 0.22 * max(0.0, push)
        p.circle(W / 2, y0 - r * sq + min(y, bend if push else y), r * sq, a.accent, r / sq ** 0.6)
        out = p.done()
        if a.text:
            k2 = e_back(seg(t, 2.35, 2.75))
            if k2 > 0:
                q = Pen(W, H)
                q.text(W / 2, H / 2, a.text, fit(a.text, W * 0.72, W * 0.085, a.font), a.color, font=a.font)
                out = over(out, place(q.done(), W, H, W / 2, y0 + H * 0.09, k2))
        return out
    return 4.2, fn


def fill(a, W, H):
    """Bình đầy dần: hai lớp sóng ngược pha, bọt khí, số phần trăm chạy."""
    bw, bh = (W * 0.42, H * 0.42) if H > W else (H * 0.36, H * 0.7)
    x0, y0, x1, y1 = W / 2 - bw / 2, H / 2 - bh / 2, W / 2 + bw / 2, H / 2 + bh / 2
    rad, wall = bw * 0.24, bw * 0.028
    m = Pen(W, H); m.box(x0 + wall * 2, y0 + wall * 2, x1 - wall * 2, y1 - wall * 2, rad - wall * 2, "#FFFFFF")
    mask = m.done()[..., 3:4].astype(np.float32) / 255
    frame = Pen(W, H)
    frame.box(x0, y0, x1, y1, rad, None, a.color, wall)
    frame.box(W / 2 - bw * 0.17, y0 - bh * 0.055, W / 2 + bw * 0.17, y0 - bh * 0.018, wall, a.color)
    frame = frame.done()
    X = np.linspace(x0, x1, 80)
    c = rgb(a.accent)
    light = "#%02X%02X%02X" % tuple(round(v + (255 - v) * 0.45) for v in c)
    size = fit(a.text, W * 0.8, W * 0.06, a.font) if a.text else 0

    def fn(t):
        q = e_io(seg(t, 0.4, 2.6))
        lv = y1 - (bh * q * a.to / 100) if q > 0 else y1 + 50
        amp = bh * 0.018 * (0.5 + math.sin(math.pi * q)) * (1 if q > 0 else 0)
        p = Pen(W, H)
        for sg, col, sp in ((1, light, 2.1), (-1, a.accent, 2.9)):
            ys = lv + amp * np.sin(X / bw * 2 * math.pi * 1.2 * sg + t * sp * 2) + (amp * 0.5 if sg < 0 else -amp * 0.6)
            p.d.polygon([(x * SS, y * SS) for x, y in zip(X, ys)] + [(x1 * SS, y1 * SS), (x0 * SS, y1 * SS)], fill=col)
        for i in range(9):
            f = (t * (0.28 + 0.05 * (i % 4)) + i * 0.137) % 1
            by = y1 - f * (y1 - lv)
            if by > lv + bw * 0.06 and q > 0.05:
                p.circle(x0 + bw * (0.16 + 0.68 * ((i * 0.618) % 1)) + math.sin(t * 3 + i) * bw * 0.015, by, bw * (0.010 + 0.006 * (i % 3)), light)
        out = over((p.done() * mask).astype(np.uint8), frame)
        s = Pen(W, H)
        s.text(W / 2, H / 2, f"{round(a.to * q)}%", bw * 0.27, "#FFFFFF" if lv < H / 2 else a.color, font=a.font)
        if a.text: s.text(W / 2, y1 + H * 0.06, a.text, size, a.color, font=a.font)
        return over(out, s.done())
    return 4.0, fn


def drop(a, W, H):
    """Logo/ chữ rơi xuống có bóng đuôi mờ, chạm thì rung tắt dần mỗi 3 khung hình, vòng xung kích toả ra."""
    if a.logo:
        im = load(a.logo, keep=True)
        k = min(W * 0.55 / im.shape[1], H * 0.4 / im.shape[0])
        art = place(im, W, H, W / 2, H / 2, k)
    else:
        txt = a.text or "SALE"
        p = Pen(W, H); p.text(W / 2, H / 2, txt, fit(txt, W * 0.78, W * 0.22, a.font), a.color, font=a.font); art = p.done()
    hit = 0.42
    ys, xs = np.nonzero(art[..., 3] > 8)
    half, low = (xs.max() - xs.min()) / 2, ys.max()

    def pos(t):
        if t < hit: return -H * 0.75 * (1 - (t / hit) ** 2)
        return H * 0.032 * damped(t - hit, 5, 7) if t > hit else 0.0

    def fn(t):
        out = blank(W, H)
        p = Pen(W, H)
        u = seg(t, hit, hit + 0.5)
        if 0 < u < 1:
            rr, al = half * (0.6 + 0.8 * e_out(u)), round(230 * (1 - u))
            p.d.ellipse([(W / 2 - rr) * SS, (low - rr * 0.10) * SS, (W / 2 + rr) * SS, (low + rr * 0.10) * SS],
                        outline=(*rgb(a.accent), al), width=max(1, round(W / 90 * (1 - u) * SS)))
            for i in range(10):
                g = math.radians(-165 + i * 150 / 9)
                d0, d1 = half * (1.0 + 0.5 * e_out(u)), half * (1.0 + 0.5 * e_out(u) + 0.16 * (1 - u))
                p.line([(W / 2 + d0 * math.cos(g), low + d0 * math.sin(g) * 0.55), (W / 2 + d1 * math.cos(g), low + d1 * math.sin(g) * 0.55)], W / 150, a.accent)
            out = p.done()
        for k in range(4, 0, -1):  # 4 bóng đuôi, mỗi bóng lùi một khung hình và mờ thêm 20%
            tk = t - k / 30
            if 0 <= tk < hit and t < hit + 0.1: out = over(out, fade(place(art, W, H, W / 2, H / 2 + pos(tk)), 0.8 - 0.2 * k + 0.1))
        sq = 1 - 0.10 * math.exp(-10 * (t - hit)) if t >= hit else 1
        return over(out, place(art, W, H, W / 2, H / 2 + pos(t) + (1 - sq) * half * 0.3, sq))
    return 2.2, fn


def bars(a, W, H):
    """Cột số liệu mọc lệch nhịp, nảy nhẹ, số chạy theo."""
    try: rows = [(k.strip(), float(v)) for k, v in (x.rsplit(":", 1) for x in a.values.split(","))]
    except ValueError: die('--values có dạng "Tên:42,Tên khác:68"')
    if not 2 <= len(rows) <= 6 or min(v for _, v in rows) < 0: die("cần 2-6 cột, số không âm")
    n, top, x0, x1 = len(rows), max(v for _, v in rows) or 1, W * 0.12, W * 0.88
    cw, base, h = (x1 - x0) / n, H * 0.68, H * 0.36
    best = max(range(n), key=lambda i: rows[i][1])
    num, lab = min(cw * 0.3, W * 0.06), min(fit(k, cw * 0.94, W * 0.045, a.font) for k, _ in rows)
    dec = 0 if all(v == int(v) for _, v in rows) else 1

    def fn(t):
        p = Pen(W, H)
        for i, (k, v) in enumerate(rows):
            u = seg(t, 0.15 + i * 0.12, 0.85 + i * 0.12)
            q, cx = max(0.0, e_back(u)) if u else 0, x0 + cw * (i + 0.5)
            bh = h * v / top * q
            p.box(cx - cw * 0.32, base - bh, cx + cw * 0.32, base, cw * 0.09, a.accent if i == best else a.color)
            if u > 0:
                p.text(cx, base - bh - num * 0.8, f"{v * min(1, q):.{dec}f}".replace(".", ",") + a.unit, num, a.color, font=a.font)
            p.text(cx, base + lab * 1.1, k, lab, a.color, font=a.font)
        p.line([(x0, base), (mix(x0, x1, e_expo(seg(t, 0, 0.5))), base)], W / 250, a.color)
        if a.text: p.text(W / 2, H * 0.2, a.text, fit(a.text, W * 0.8, W * 0.07, a.font), a.color, font=a.font)
        return p.done()
    return 3.5, fn


MODES = {"dots": dots, "ecg": ecg, "bounce": bounce, "fill": fill, "drop": drop, "bars": bars}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("mode", choices=[*MODES, "list"])
    common(p)
    p.add_argument("--bg", help="màu nền; bỏ trống là nền trong suốt")
    p.add_argument("--color", default="#FFFFFF")
    p.add_argument("--accent", default="#FF5A36")
    p.add_argument("--text", default="")
    p.add_argument("--font", default=FONT)
    p.add_argument("--logo", help="drop: PNG nền trong suốt")
    p.add_argument("--count", type=int, default=5, help="dots: số chấm; ecg: cứ 2 là một nhịp tim")
    p.add_argument("--to", type=float, default=100, help="fill: phần trăm")
    p.add_argument("--values", default="", help='bars: "Tên:42,Tên:68"')
    p.add_argument("--unit", default="", help="bars: đơn vị sau số")
    p.add_argument("--dur", type=float, help="kéo dài thêm: đứng yên ở khung cuối")
    p.add_argument("--speed", type=float, default=1.0, help="nhanh chậm toàn bộ")
    p.add_argument("--blur", type=int, default=1, help="số khung con nhoè chuyển động")
    a = p.parse_args()
    if a.mode == "list":
        for k, f in MODES.items(): print(f"{k:<8}{f.__doc__.splitlines()[0]}")
        return
    if a.mode == "dots" and not 2 <= a.count <= 10: die("--count từ 2 đến 10")
    if not 0 < a.to <= 100: die("--to từ 1 đến 100")
    if not Path(a.font).is_file(): die(f"không thấy font {a.font}")
    if a.out and Path(a.out).suffix.lower() == ".mp4" and not a.bg: die("MP4 không có nền trong suốt: thêm --bg, hoặc xuất .mov")
    clear = a.out if a.out and Path(a.out).suffix.lower() == ".mov" else None
    sh = show_from(a, f"hinh {a.mode}")
    W, H = sh.W, sh.H
    dur, fn = MODES[a.mode](a, W, H)
    draw = lambda t: blur_time(lambda u: fn(max(0.0, min(dur, u * a.speed))), t, 0.6 / sh.fps, a.blur)  # noqa: E731
    total = sh.snap(max(a.dur or 0, dur / a.speed))
    sh.scenes.append(Layer("nen", 0, total, lambda t, bg=blank(W, H, a.bg or "#1B1B1F"): bg, still=True))
    sh.overlays.append(Layer(a.mode, 0, total, draw))
    if clear:
        if a.bg: die(".mov là nền trong suốt, bỏ --bg")
        sh.pipe(clear, round(total * sh.fps), draw, True)
        print(f"Xong: {clear} ({total:.2f}s, nền trong suốt). Đưa vào overlays[] của capkit.py")
        a.out = None
    deliver(sh, a)


if __name__ == "__main__":
    main()
