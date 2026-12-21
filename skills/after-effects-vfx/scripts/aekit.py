#!/usr/bin/env python3
"""aekit.py - tạo nhanh 3 kỹ xảo kiểu After Effects (lửa, logo cát chảy, biến hình morph). Tan biến: vfxkit.py dissolve.

    python aekit.py list
    python aekit.py fire canh.jpg --out lua.mp4
    python aekit.py fire --out lua.mov                   # ProRes 4444 nền trong suốt cho CapCut
    python aekit.py sand logo.png --mode form --out cat.mp4
    python aekit.py morph a.jpg b.jpg --out morph.mp4

Cần: Python 3.9+, Pillow, numpy, ffmpeg.
"""
import argparse, math, os, shutil, subprocess, sys, tempfile
from pathlib import Path
try:
    import numpy as np
    from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageOps
except ImportError:
    sys.exit("Thiếu thư viện: pip install pillow numpy")

IMG = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
BL = Image.BILINEAR


def die(m): sys.exit("LỖI: " + m)
def clamp(v, a=0.0, b=1.0): return max(a, min(b, v))
def seg(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= a)
def mix(a, b, p): return a + (b - a) * p
def e_out(p): return 1 - (1 - p) ** 3
def e_io(p): return 4 * p ** 3 if p < .5 else 1 - (2 - 2 * p) ** 3 / 2


def load_img(path, w, h, focus=.35):
    p = Path(path)
    if not p.exists(): die(f"không thấy tệp {path}")
    im = ImageOps.exif_transpose(Image.open(p)).convert("RGB")
    s = max(w / im.width, h / im.height); cw, ch = w / s, h / s
    x0, y0 = max(0.0, (im.width - cw) / 2), max(0.0, (im.height - ch) * focus)
    return im.resize((w, h), Image.LANCZOS, box=(x0, y0, min(im.width, x0 + cw), min(im.height, y0 + ch)))


def glow(bg, mask, color):
    if mask.size != bg.size: mask = mask.resize(bg.size, BL)
    return ImageChops.screen(bg, Image.composite(Image.new("RGB", bg.size, color), Image.new("RGB", bg.size), mask))


KEY = None  # nền tạm khi đo độ trong; None = nền của từng hiệu ứng


def back(color): return KEY or color


def rgba(f, t, solid):
    """Khung RGBA màu nhân sẵn alpha (CapCut đọc .mov kiểu này).

    solid: khung có vật thể (mực, logo, ảnh), kể cả màu tối. Dựng hai lần trên nền đen và nền trắng,
    chỗ nào hai lần giống nhau là đặc. Hiệu ứng thuần phát sáng chỉ cần độ sáng làm độ trong."""
    global KEY
    if not solid:
        c = np.asarray(f(t).convert("RGB"), np.uint8)
        return np.dstack([c, c.max(axis=2)])
    try:
        KEY = "#000000"; c = np.asarray(f(t).convert("RGB"), np.int16)
        KEY = "#ffffff"; w = np.asarray(f(t).convert("RGB"), np.int16)
    finally:
        KEY = None
    al = np.clip(255 - (w - c), 0, 255).max(axis=2)
    return np.dstack([c, np.maximum(al, c.max(axis=2))]).astype(np.uint8)


BT709 = ["-vf", "scale=out_color_matrix=bt709:out_range=tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]


AE = {}


def ae(name, lo, hi, desc, dur, extra=None):
    def deco(f): AE[name] = dict(fn=f, lo=lo, hi=hi, desc=desc, dur=dur, extra=extra or []); return f
    return deco


@ae("fire", 0, 1, "Lửa cuộn hữu cơ bốc lên kèm tàn lửa (nền đen/.mov hoặc trộn lên ảnh)", 3.0,
    [("--power", dict(type=float, default=1.0)), ("--height", dict(type=float, default=.55, help="chiều cao ngọn lửa 0.3-0.9"))])
def ae_fire(a):
    W, H = a.w, a.h; base = load_img(a.src[0], W, H) if a.src else None; D = a.dur; w4, h4 = max(2, W // 4), max(2, H // 4)
    yy, xx = np.mgrid[0:h4, 0:w4]; xn = xx / w4; yn = yy / h4; rng = np.random.default_rng(a.seed)
    embers = [(rng.uniform(.08, .92), rng.uniform(0, 1), rng.uniform(.35, .85), rng.uniform(1.5, 4.0)) for _ in range(48)]

    def f(t):
        im = ImageEnhance.Brightness(base).enhance(.65) if base else Image.new("RGB", (W, H), back("#000000"))
        y_up = yn + t * 1.35
        turb = (.5 + .5 * np.sin(xn * 11 + np.cos(y_up * 9) * 1.8 + t * 4)) * (.5 + .5 * np.cos(xn * 19 - y_up * 15))
        shape = np.clip((yn - (1.0 - a.height)) / max(.1, a.height), 0, 1) ** 1.1
        heat = np.clip((shape * (0.45 + 0.95 * turb)) * a.power, 0, 1)
        # Colorama fire ramp: black -> deep red -> orange -> gold -> white core
        r = np.clip(heat * 2.6, 0, 1) * 255
        g = np.clip((heat - .28) * 2.1, 0, 1) * 255
        b = np.clip((heat - .68) * 3.0, 0, 1) * 255
        fire_im = Image.fromarray(np.stack([r, g, b], -1).astype("uint8")).resize((W, H), BL)
        out = ImageChops.screen(im, fire_im)
        ov = Image.new("L", (W // 2, H // 2), 0); dr = ImageDraw.Draw(ov)
        for ex, ph, spd, rad in embers:
            u = (t * spd + ph) % 1.0; px = (ex + .04 * math.sin(t * 6 + ph * 9)) * W / 2; py = (1.0 - u * a.height * 1.35) * H / 2
            dr.ellipse((px - rad, py - rad, px + rad, py + rad), fill=int(245 * math.sin(u * math.pi)))
        return glow(out, ov.filter(ImageFilter.GaussianBlur(1.5)), "#FFE082")
    return D, f


@ae("sand", 1, 1, "Logo cát chảy: hàng nghìn hạt cát vàng bay theo gió tụ thành logo (hoặc tan thành cát)", 3.0,
    [("--mode", dict(choices=["form", "scatter"], default="form", help="form = tụ thành logo, scatter = tan thành cát")),
     ("--accent", dict(default="#F5C451"))])
def ae_sand(a):
    W, H = a.w, a.h; D = a.dur; p = Path(a.src[0])
    if not p.exists(): die(f"không thấy {a.src[0]}")
    raw = ImageOps.exif_transpose(Image.open(p)).convert("RGBA")
    sc = min(W * .66 / raw.width, H * .48 / raw.height)
    nw, nh = max(8, round(raw.width * sc)), max(8, round(raw.height * sc))
    logo = raw.resize((nw, nh), Image.LANCZOS)
    ox, oy = (W - nw) // 2, (H - nh) // 2
    # Sample opaque pixels of logo into glowing sand particles
    arr = np.asarray(logo); ys, xs = np.nonzero(arr[:, :, 3] > 60)
    rng = np.random.default_rng(a.seed)
    idx = rng.choice(len(xs), size=min(2800, len(xs)), replace=False) if len(xs) else np.array([], int)
    px0, py0 = xs[idx] + ox, ys[idx] + oy; cols = arr[ys[idx], xs[idx], :3]
    vx = rng.uniform(W * .25, W * .75, len(idx)); vy = rng.uniform(-H * .22, H * .14, len(idx))
    delay = rng.uniform(0, .35, len(idx))

    def f(t):
        prog = clamp(t / D)
        u_raw = (1.0 - prog) if a.mode == "form" else prog
        im = Image.new("RGB", (W, H), back("#090B12"))
        if u_raw < .18:
            base_im = im.convert("RGBA"); al = logo.getchannel("A").point(lambda v: int(v * clamp(1 - u_raw / .18)))
            lg = logo.copy(); lg.putalpha(al); base_im.paste(lg, (ox, oy), lg); im = base_im.convert("RGB")
        if len(idx) and u_raw > .02:
            arr_out = np.asarray(im, np.uint8).copy()
            u = np.clip((u_raw - delay) / .65, 0.0, 1.0) ** 1.4
            cx = np.clip((px0 + vx * u).astype(int), 0, W - 2)
            cy = np.clip((py0 + vy * u + np.sin(u * 6 + px0 * .02) * H * .03).astype(int), 0, H - 2)
            vis = u > .01
            cx, cy, c_vis = cx[vis], cy[vis], cols[vis]
            arr_out[cy, cx] = c_vis; arr_out[cy, cx + 1] = c_vis; arr_out[cy + 1, cx] = c_vis
            im = Image.fromarray(arr_out)
        # Light sweep flash when logo finishes forming
        if a.mode == "form" and prog > .78:
            q = seg(prog, .78, .98); sw_x = mix(ox - nw * .2, ox + nw * 1.2, q)
            ov = Image.new("L", (W // 4, H // 4), 0); ImageDraw.Draw(ov).line([(sw_x / 4 - 20, 0), (sw_x / 4 + 20, H / 4)], fill=220, width=10)
            im = glow(im, ov.filter(ImageFilter.GaussianBlur(4)), a.accent)
        return im
    return D, f


@ae("morph", 2, 2, "Biến hình (Morph): xoáy méo mượt kèm bừng sáng chuyển từ ảnh/ logo A sang B", 2.4,
    [("--accent", dict(default="#38BDF8"))])
def ae_morph(a):
    W, H = a.w, a.h; A, B = load_img(a.src[0], W, H), load_img(a.src[1], W, H); D = a.dur
    w4, h4 = max(2, W // 4), max(2, H // 4); yy, xx = np.mgrid[0:h4, 0:w4]
    cx, cy = W / 2, H / 2; dx, dy = xx * 4 - cx, yy * 4 - cy; dm = np.hypot(dx, dy) + 1e-3; ang = np.arctan2(dy, dx)

    def warp(im, strength):
        if abs(strength) < .01: return im
        arr = np.asarray(im)
        r_fac = np.exp(-(dm / (W * .48)) ** 2) * strength
        th2 = ang + r_fac * 2.4; sc = 1.0 - r_fac * .28
        sx = np.clip(cx + dm * sc * np.cos(th2), 0, W - 1); sy = np.clip(cy + dm * sc * np.sin(th2), 0, H - 1)
        sx_f = np.asarray(Image.fromarray(sx.astype(np.float32)).resize((W, H), BL), int)
        sy_f = np.asarray(Image.fromarray(sy.astype(np.float32)).resize((W, H), BL), int)
        return Image.fromarray(arr[np.clip(sy_f, 0, H - 1), np.clip(sx_f, 0, W - 1)])

    def f(t):
        p = e_io(seg(t, D * .12, D * .88)); peak = math.sin(p * math.pi)
        wa = warp(A, peak * 1.15); wb = warp(B, -peak * 1.15)
        out = Image.blend(wa, wb, p)
        if peak > .05:
            m = Image.fromarray((np.clip(np.exp(-(dm / (W * .35)) ** 2) * peak * .65, 0, 1) * 255).astype("uint8"))
            out = glow(out, m, a.accent)
        return out
    return D, f


def render(a):
    spec = AE[a.fx]; a.w, a.h = (int(v) for v in a.size.lower().split("x")); a.w -= a.w % 2; a.h -= a.h % 2
    if a.draft: a.w, a.h = a.w // 4 * 2, a.h // 4 * 2
    if len(a.src) < spec["lo"] or len(a.src) > spec["hi"]: die(f"{a.fx}: cần {spec['lo']}-{spec['hi']} tệp nguồn")
    if not a.out and not a.sheet: die("thêm --out tep.mp4/.mov hoặc --sheet xem.jpg")
    if a.dur is None: a.dur = spec["dur"]
    dur, f = spec["fn"](a); n = round(dur * a.fps)
    if a.sheet:
        k = a.frames; cw = round(1500 / min(k, 8)); ch = round(cw * a.h / a.w); rows = math.ceil(k / 8)
        S = Image.new("RGB", (cw * min(k, 8), ch * rows), "#555555")
        for i in range(k):
            t = (n - 1) / a.fps * i / max(1, k - 1)
            S.paste(f(t).resize((cw - 4, ch - 4), Image.LANCZOS), (i % 8 * cw + 2, i // 8 * ch + 2))
        Path(a.sheet).parent.mkdir(parents=True, exist_ok=True); S.save(a.sheet, quality=90); print(f"Bảng xem: {a.sheet} ({dur:.2f}s)")
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        is_mov = str(a.out).lower().endswith(".mov")
        if is_mov:
            p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{a.w}x{a.h}", "-r", str(a.fps), "-i", "-",
                                  *BT709, "-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", str(a.out)], stdin=subprocess.PIPE, stderr=subprocess.PIPE)
            for i in range(n): p.stdin.write(rgba(f, i / a.fps, bool(a.src)).tobytes())
        else:
            p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{a.w}x{a.h}", "-r", str(a.fps), "-i", "-",
                                  *BT709, "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(a.out)], stdin=subprocess.PIPE, stderr=subprocess.PIPE)
            for i in range(n): p.stdin.write(f(i / a.fps).convert("RGB").tobytes())
        p.stdin.close()
        if p.wait(): die("ffmpeg: " + p.stderr.read().decode("utf8", "replace")[-400:])
        print(f"Đã dựng: {a.out} ({a.w}x{a.h}, {dur:.2f}s)")


def main():
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"): s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Bộ 3 kỹ xảo kiểu After Effects (lửa, logo cát chảy, biến hình). Tan biến: vfxkit.py dissolve")
    sub = ap.add_subparsers(dest="fx", required=True)
    sub.add_parser("list", help="liệt kê hiệu ứng")
    for k, v in AE.items():
        p = sub.add_parser(k, help=v["desc"])
        p.add_argument("src", nargs="*" if v["lo"] == 0 else "+", help="ảnh/ logo nguồn")
        for n, kw in v["extra"]: p.add_argument(n, **kw)
        p.add_argument("--out"); p.add_argument("--sheet"); p.add_argument("--frames", type=int, default=8)
        p.add_argument("--dur", type=float, default=None); p.add_argument("--size", default="1080x1920")
        p.add_argument("--fps", type=int, default=30); p.add_argument("--draft", action="store_true"); p.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    if a.fx == "list":
        for k, v in AE.items(): print(f"{k:10} {v['desc']}")
    else:
        render(a)


if __name__ == "__main__": main()
