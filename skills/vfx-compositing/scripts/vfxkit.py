#!/usr/bin/env python3
"""vfxkit.py - bộ 14 hiệu ứng kỹ xảo VFX (.mov trong suốt, nền đen ghép Screen trong CapCut hoặc trộn thẳng lên ảnh/ clip).

    python vfxkit.py list
    python vfxkit.py slash canh.jpg --accent "#00F0FF" --out kiemkhi.mp4
    python vfxkit.py lightning --accent "#B388FF" --sheet xem.jpg --draft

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
TMP = None
BL = Image.BILINEAR


def die(m): sys.exit("LỖI: " + m)
def clamp(v, a=0.0, b=1.0): return max(a, min(b, v))
def seg(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= a)
def mix(a, b, p): return a + (b - a) * p
def e_out(p): return 1 - (1 - p) ** 3
def e_io(p): return 4 * p ** 3 if p < .5 else 1 - (2 - 2 * p) ** 3 / 2


def run(cmd):
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode: die("ffmpeg: " + r.stderr.decode("utf8", "replace")[-400:])
    return r.stdout


class Src:
    def __init__(self, path, w, h, a):
        p = Path(path)
        if not p.exists(): die(f"không thấy tệp {path}")
        self.w, self.h, self.video, self.fps = w, h, p.suffix.lower() not in IMG, a.fps
        if not self.video:
            im = ImageOps.exif_transpose(Image.open(p)).convert("RGB")
            s = max(w / im.width, h / im.height); cw, ch = w / s, h / s
            x0, y0 = max(0.0, (im.width - cw) / 2), max(0.0, (im.height - ch) * a.focus)
            self.im = im.resize((w, h), Image.LANCZOS, box=(x0, y0, min(im.width, x0 + cw), min(im.height, y0 + ch)))
        else:
            d = Path(tempfile.mkdtemp(dir=TMP))
            vf = f"fps={a.fps},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}:(iw-{w})/2:(ih-{h})*{a.focus}"
            run(["ffmpeg", "-v", "error", "-i", str(p), "-t", "20", "-an", "-vf", vf, "-q:v", "2", str(d / "%06d.jpg")])
            self.files = sorted(d.iterdir())
            if not self.files: die(f"{p.name}: không đọc được khung hình")

    def get(self, t=0):
        if not self.video: return self.im.copy()
        i = max(0, min(len(self.files) - 1, int(t * self.fps)))
        return Image.open(self.files[i]).convert("RGB")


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


def base_frame(src, W, H, t, dark=1.0):
    if src is None: return Image.new("RGB", (W, H), back("#000000"))
    im = src.get(t)
    return ImageEnhance.Brightness(im).enhance(dark) if dark < .999 else im


def load_subject(a, W, H):
    if not getattr(a, "subject", None): return None
    p = Path(a.subject)
    if not p.exists(): die(f"không thấy {a.subject}")
    s = Image.open(p).convert("RGBA")
    k = max(W / s.width, H / s.height); cw, ch = W / k, H / k
    x, y = max(0.0, (s.width - cw) / 2), max(0.0, (s.height - ch) * a.focus)
    return s.resize((W, H), Image.LANCZOS, box=(x, y, min(s.width, x + cw), min(s.height, y + ch)))


VFX = {}


def vfx(name, lo, hi, desc, use, dur, extra=None):
    def deco(f): VFX[name] = dict(fn=f, lo=lo, hi=hi, desc=desc, use=use, dur=dur, extra=extra or []); return f
    return deco


@vfx("slash", 0, 1, "Kiếm khí / dư ảnh kiếm cong vuốt nhọn phát sáng kèm tia lửa", "cảnh hành động, kiếm hiệp, VFX tu tiên, ghép Screen", 2.0,
     [("--angle", dict(type=float, default=-30.0)), ("--cx", dict(type=float, default=.5)), ("--cy", dict(type=float, default=.62)), ("--count", dict(type=int, default=2))])
def vfx_slash(a):
    W, H = a.w, a.h; s = Src(a.src[0], W, H, a) if a.src else None; D = a.dur; n = max(1, min(3, a.count))
    rng = np.random.default_rng(a.seed); sparks = [(rng.uniform(-1, 1), rng.uniform(-.5, .5), rng.uniform(W * .18, W * .48)) for _ in range(36)]

    def f(t):
        im = base_frame(s, W, H, t, .75 if s else 1.0); m_glow = Image.new("L", (W // 2, H // 2), 0); m_core = Image.new("L", (W // 2, H // 2), 0)
        dg, dc = ImageDraw.Draw(m_glow), ImageDraw.Draw(m_core)
        for k in range(n):
            t0 = .15 + k * (D * .48 / max(1, n)); p = seg(t, t0, t0 + .30); fade = 1 - seg(t, t0 + .22, t0 + .72)
            if p <= 0 or fade <= 0: continue
            ang = math.radians(a.angle + (k % 2 * 2 - 1) * k * 24); cx, cy = a.cx * W / 2, a.cy * H / 2
            R = W * .44; outer, inner = [], []
            for j in range(28):
                u = j / 27.0
                if u > p: break
                th = mix(-1.2, 1.2, u); taper = math.sin(u / max(p, .05) * math.pi) ** 1.3
                xo = R * math.sin(th); yo = -R * .28 * math.cos(th)
                xi = xo; yi = yo + W * .036 * taper * fade
                for lst, (px0, py0) in ((outer, (xo, yo)), (inner, (xi, yi))):
                    lst.append((cx + px0 * math.cos(ang) - py0 * math.sin(ang), cy + px0 * math.sin(ang) + py0 * math.cos(ang)))
            if len(outer) >= 3:
                poly = outer + inner[::-1]
                dg.polygon(poly, fill=int(245 * fade))
                dc.line(outer, fill=int(255 * fade), width=max(2, round(W * .007 * fade)), joint="curve")
            u_sp = t - (t0 + .10)
            if 0 < u_sp < .55:
                for sx, sy, spd in sparks:
                    px = cx + sx * W * .15 + sx * spd * u_sp; py = cy + sy * H * .12 + sy * spd * u_sp
                    dg.ellipse((px - 2, py - 2, px + 2, py + 2), fill=int(230 * (1 - u_sp / .55)))
        m_glow = m_glow.filter(ImageFilter.GaussianBlur(W * .016))
        out = glow(im, m_glow, a.accent); return glow(out, m_core, "#ffffff")
    return D, f


@vfx("lightning", 0, 1, "Lôi độn nâng cao: chuỗi tia sét phân nhánh, 2 vầng sáng tâm, vệt đuôi và đường hầm xoáy lam - vàng", "VFX sấm sét, bùng năng lượng, ghép Screen", 2.4,
     [("--bolts", dict(type=int, default=3)), ("--cx", dict(type=float, default=.5)), ("--cy", dict(type=float, default=.55)),
      ("--accent2", dict(default="#F5C451", help="màu xoáy phụ (vàng kim)"))])
def vfx_lightning(a):
    W, H = a.w, a.h; s = Src(a.src[0], W, H, a) if a.src else None; D = a.dur; nb = max(1, min(4, a.bolts))
    strikes = [.18, .75, 1.35, 1.90][:nb]
    w4, h4 = max(2, W // 4), max(2, H // 4); yy, xx = np.mgrid[0:h4, 0:w4]; cx, cy = a.cx * W, a.cy * H
    dx, dy = xx * 4 - cx, yy * 4 - cy; dm = np.hypot(dx, dy) + 1e-3; ang = np.arctan2(dy, dx)

    def bolt(dr, x0, y0, x1, y1, rng, val, w, depth=0):
        pts = [(x0, y0)]; steps = 11
        for i in range(1, steps):
            u = i / steps; j = (1 - abs(2 * u - 1)) * W * .09 / (depth + 1)
            pts.append((mix(x0, x1, u) + rng.uniform(-j, j), mix(y0, y1, u) + rng.uniform(-j * .4, j * .4)))
        pts.append((x1, y1)); dr.line(pts, fill=val, width=max(1, w))
        if depth == 0:
            for idx in (3, 6, 8):
                bx, by = pts[idx]
                bolt(dr, bx, by, bx + rng.uniform(-W * .16, W * .16), by + rng.uniform(H * .08, H * .22), rng, int(val * .72), max(1, w // 2), 1)

    def f(t):
        im = base_frame(s, W, H, t, .48 if s else 1.0); m_g = Image.new("L", (W // 2, H // 2), 0); m_c = Image.new("L", (W // 2, H // 2), 0)
        dg, dc = ImageDraw.Draw(m_g), ImageDraw.Draw(m_c); peak = 0.0
        for idx, ts in enumerate(strikes):
            u = t - ts
            if 0 <= u <= .46:
                vis = math.exp(-u * 5.2); peak = max(peak, vis); rng = np.random.default_rng(a.seed + idx * 19 + int(u * 16))
                x0 = W / 4 + (idx - (nb - 1) / 2) * W * .15; tx, ty = a.cx * W / 2, a.cy * H / 2
                bolt(dg, x0, 0, tx, ty, rng, int(255 * vis), max(6, W // 70))
                bolt(dc, x0, 0, tx, ty, rng, int(255 * vis), max(2, W // 180))
        # Swirling dual-color tunnel (blue + gold) + 2 concentric core halos at impact center
        swirl_b = np.clip((.5 + .5 * np.sin(ang * 4 - np.log1p(dm * .02) * 5 + t * 9)) * np.exp(-dm / (W * .42)) * (.35 + .65 * peak), 0, 1)
        swirl_g = np.clip((.5 + .5 * np.cos(ang * 3 - np.log1p(dm * .02) * 4 + t * 7)) * np.exp(-dm / (W * .32)) * (.25 + .55 * peak), 0, 1)
        halo_big = np.exp(-(dm / (W * .18)) ** 2) * (.35 + .65 * peak)
        halo_sm = np.exp(-(dm / (W * .045)) ** 2) * (.45 + .55 * peak)
        out = glow(im, Image.fromarray((np.clip(swirl_b + halo_big, 0, 1) * 255).astype("uint8")), a.accent)
        out = glow(out, Image.fromarray((np.clip(swirl_g, 0, 1) * 255).astype("uint8")), a.accent2)
        m_g1 = m_g.filter(ImageFilter.GaussianBlur(W * .014)); m_g2 = m_g.filter(ImageFilter.GaussianBlur(W * .038))
        out = glow(out, m_g2, a.accent); out = glow(out, m_g1, a.accent); out = glow(out, m_c, "#ffffff")
        out = glow(out, Image.fromarray((np.clip(halo_sm, 0, 1) * 255).astype("uint8")), "#ffffff")
        return Image.blend(out, Image.new("RGB", (W, H), "#ffffff"), clamp(peak * .14)) if peak > .1 else out
    return D, f


@vfx("aura", 0, 1, "Uy áp / dị hỏa: luồng khí năng lượng ôm viền và đốm lửa bốc quanh chủ thể", "VFX tu tiên, bộc phát sức mạnh, nhân vật chính", 3.5,
     [("--cx", dict(type=float, default=.5)), ("--cy", dict(type=float, default=.56)), ("--power", dict(type=float, default=1.0)),
      ("--subject", dict(default=None, help="PNG tách nền để đặt hào quang sau lưng chủ thể"))])
def vfx_aura(a):
    W, H = a.w, a.h; s = Src(a.src[0], W, H, a) if a.src else None; sub = load_subject(a, W, H); D = a.dur; w4, h4 = max(2, W // 4), max(2, H // 4)
    yy, xx = np.mgrid[0:h4, 0:w4]; cx, cy = a.cx * W, a.cy * H; dx, dy = (xx * 4 - cx) / (W * .20), (yy * 4 - cy) / (H * .24)
    rng = np.random.default_rng(a.seed); embers = [(rng.uniform(-.24, .24), rng.uniform(0, 1), rng.uniform(.35, .85), rng.uniform(1.8, 4.2)) for _ in range(44)]

    def f(t):
        im = base_frame(s, W, H, t, .72 if s else 1.0); inn = e_out(seg(t, 0, .55)) * a.power
        r = np.hypot(dx, dy); wave = np.sin(dx * 5 + t * 5) * .18 + np.cos(dy * 6 + t * 7.5) * .18
        # Hollow rim aura: keeps center face clear while glowing strongly around body silhouette
        rim = np.exp(-((r - (.95 + wave * .22)) / .26) ** 2) * np.clip((r - .42) / .35, 0, 1)
        m = np.clip(rim * .95 * inn, 0, 1)
        out = glow(im, Image.fromarray((m * 255).astype("uint8")), a.accent)
        if sub: out.paste(sub, (0, 0), sub)
        ov = Image.new("L", (W // 2, H // 2), 0); dr = ImageDraw.Draw(ov)
        for ex, ph, spd, rad in embers:
            p = (t * spd + ph) % 1.0; px = cx / 2 + (ex + .05 * math.sin(t * 5 + ph * 9)) * W / 2; py = cy / 2 + H * .22 - p * H * .48
            al = int(240 * math.sin(p * math.pi) * clamp(inn))
            dr.ellipse((px - rad, py - rad, px + rad, py + rad), fill=al)
        return glow(out, ov.filter(ImageFilter.GaussianBlur(1.8)), "#FFF3B0")
    return D, f


@vfx("vortex", 0, 1, "Kiếm trận tu tiên nghiêng phối cảnh 3D: vòng trận pháp cổ phong + phi kiếm xoay rực sáng", "kiếm trận tu tiên, mở cổng sức mạnh, intro game", 3.2,
     [("--cx", dict(type=float, default=.5)), ("--cy", dict(type=float, default=.72)), ("--blades", dict(type=int, default=8)),
      ("--tilt", dict(type=float, default=.34, help="độ dẹt phối cảnh 3D (0.2-0.55)")), ("--subject", dict(default=None, help="PNG tách nền đặt giữa trận pháp"))])
def vfx_vortex(a):
    W, H = a.w, a.h; s = Src(a.src[0], W, H, a) if a.src else None; sub = load_subject(a, W, H); D = a.dur; nb = max(4, min(14, a.blades))
    w4, h4 = max(2, W // 4), max(2, H // 4); yy, xx = np.mgrid[0:h4, 0:w4]; cx, cy = a.cx * W, a.cy * H
    dx, dy = xx * 4 - cx, (yy * 4 - cy) / max(.18, a.tilt); dm = np.hypot(dx, dy); ang = np.arctan2(dy, dx); R = W * .44
    col = "#F5C451" if a.accent == "#00F0FF" else a.accent

    def f(t):
        im = base_frame(s, W, H, t, .70 if s else 1.0); p = e_out(seg(t, 0, .65))
        # Ancient cultivation formation rings (tilted 3D ellipse) + segmented rune ring
        r_out = np.exp(-((dm - R * p) / (W * .014)) ** 2) * 1.15
        r_mid = np.exp(-((dm - R * p * .74) / (W * .010)) ** 2) * (.55 + .45 * np.sign(np.sin(ang * 12 - t * 3)))
        r_in = np.exp(-((dm - R * p * .46) / (W * .009)) ** 2) * .85
        m_ring = np.clip((r_out + np.maximum(0, r_mid) + r_in) * p, 0, 1)
        out = glow(im, Image.fromarray((m_ring * 255).astype("uint8")), col)
        # Tapered flying sword silhouettes orbiting on the 3D tilted circle
        def draw_blades(img, front):
            ov = Image.new("L", (W // 2, H // 2), 0); oc = Image.new("L", (W // 2, H // 2), 0)
            dg, dc = ImageDraw.Draw(ov), ImageDraw.Draw(oc)
            for k in range(nb):
                th = k * 2 * math.pi / nb + t * 1.9
                if (math.sin(th) > 0) != front: continue
                # Spiral helix orbit: sin vertical bob + cos horizontal sway around tilted ring
                spiral_y = math.sin(th * 2 + t * 4.5) * H * .045 * p
                spiral_x = math.cos(th * 2 + t * 3.5) * W * .025 * p
                bx = cx / 2 + (R * p * .92 / 2) * math.cos(th) + spiral_x
                by = cy / 2 + (R * p * .92 * a.tilt / 2) * math.sin(th) + spiral_y
                bl = H * .14 * p * (1.05 if front else .78); bw = W * .012 * (1.0 if front else .75)
                al = int((245 if front else 155) * p)
                poly = [(bx, by - bl), (bx + bw, by - bl * .2), (bx, by + bl * .15), (bx - bw, by - bl * .2)]
                dg.polygon(poly, fill=al); dc.line([(bx, by - bl), (bx, by + bl * .1)], fill=al, width=max(1, W // 360))
            return glow(glow(img, ov.filter(ImageFilter.GaussianBlur(3)), col), oc, "#FFFBEB")
        out = draw_blades(out, False)
        if sub: out.paste(sub, (0, 0), sub)
        return draw_blades(out, True)
    return D, f


@vfx("dissolve", 1, 1, "Tan biến thành hạt phát sáng bay đi theo hướng gió", "chuyển cảnh cảm xúc, kỹ xảo tan biến kiểu AE", 3.0,
     [("--dir", dict(choices=["right", "left", "up"], default="right")), ("--at", dict(type=float, default=.18))])
def vfx_dissolve(a):
    W, H = a.w, a.h; s = Src(a.src[0], W, H, a); D = a.dur; t1 = D * a.at; w4, h4 = max(2, W // 4), max(2, H // 4)
    rng = np.random.default_rng(a.seed)
    # Smooth organic noise (blurred) so there are zero dirty black speckles
    raw_n = Image.fromarray((rng.uniform(0, 255, (h4 // 3, w4 // 3))).astype("uint8")).resize((w4, h4), BL).filter(ImageFilter.GaussianBlur(2))
    noise = np.asarray(raw_n, np.float32) / 255.0
    yy, xx = np.mgrid[0:h4, 0:w4]; coord = (xx / w4 if a.dir == "right" else 1 - xx / w4 if a.dir == "left" else 1 - yy / h4).astype(np.float32)
    field = coord * .78 + noise * .22
    pts = [(rng.uniform(0, 1), rng.uniform(0, 1), rng.uniform(.18, .55), rng.uniform(1.8, 4.5)) for _ in range(180)]

    def f(t):
        im = s.get(t); p = e_io(seg(t, t1, D * .95))
        if p <= 0: return im
        thr = p * 1.15; keep = np.clip((field - thr + .12) / .12, 0, 1)
        edge = np.exp(-((field - thr) / .055) ** 2) * (1 - p * .3)
        out = Image.composite(im, Image.new("RGB", (W, H), back("#080A10")), Image.fromarray((keep * 255).astype("uint8")).resize((W, H), BL))
        ov = Image.new("L", (W // 2, H // 2), 0); dr = ImageDraw.Draw(ov)
        for fx0, fy0, spd, rad in pts:
            c0 = fx0 if a.dir == "right" else (1 - fx0 if a.dir == "left" else 1 - fy0)
            u = thr - c0 * .75
            if 0 < u < .65:
                vx = (spd if a.dir == "right" else -spd if a.dir == "left" else math.sin(fx0 * 12) * .12)
                vy = (-spd if a.dir == "up" else math.sin(fy0 * 14) * .08 - .08)
                px, py = (fx0 + vx * u) * W / 2, (fy0 + vy * u) * H / 2
                al = int(255 * clamp(1 - u / .65))
                dr.ellipse((px - rad, py - rad, px + rad, py + rad), fill=al)
        out = glow(out, Image.fromarray((np.clip(edge, 0, 1) * 255).astype("uint8")), a.accent)
        return glow(out, ov.filter(ImageFilter.GaussianBlur(1.5)), a.accent)
    return D, f


@vfx("ink", 1, 2, "Thủy mực loang hữu cơ mở cảnh (1 ảnh) hoặc chuyển cảnh (2 ảnh)", "cổ phong, nghệ thuật, chuyển cảnh thủy mực", 2.6,
     [("--cx", dict(type=float, default=.5)), ("--cy", dict(type=float, default=.5))])
def vfx_ink(a):
    W, H = a.w, a.h; A = Src(a.src[0], W, H, a); B = Src(a.src[1], W, H, a) if len(a.src) > 1 else None; D = a.dur
    w4, h4 = max(2, W // 4), max(2, H // 4); yy, xx = np.mgrid[0:h4, 0:w4]; cx, cy = a.cx * W, a.cy * H
    dx, dy = xx * 4 - cx, yy * 4 - cy; dm = np.hypot(dx, dy); ang = np.arctan2(dy, dx); far = max(math.hypot(x - cx, y - cy) for x in (0, W) for y in (0, H))
    rng = np.random.default_rng(a.seed)
    wob = sum(rng.uniform(.04, .12) * np.sin(ang * k + rng.uniform(0, 6.28)) for k in (3, 5, 7, 11))

    def f(t):
        paper = Image.new("RGB", (W, H), back("#F4EFE6"))
        p = e_io(seg(t, D * .10, D * .92))
        if p <= 0: return A.get(t) if B else paper
        if p >= 1: return B.get(t) if B else A.get(t)
        rad = far * 1.25 * (p ** 1.15) * (1 + wob)
        m = np.clip((rad - dm) / max(4, W * .035), 0, 1)
        ink_rim = np.exp(-((dm - rad) / max(3, W * .022)) ** 2) * .65
        mask = Image.fromarray((m * 255).astype("uint8")).resize((W, H), BL)
        out = Image.composite(B.get(t) if B else A.get(t), A.get(t) if B else paper, mask)
        dark = Image.fromarray((np.clip(1 - ink_rim, .25, 1) * 255).astype("uint8")).resize((W, H), BL)
        return ImageChops.multiply(out, Image.merge("RGB", (dark,) * 3))
    return D, f


def _font(size):
    from PIL import ImageFont
    for p in ("C:/Windows/Fonts/segoeuib.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        if os.path.exists(p): return ImageFont.truetype(p, max(10, round(size)))
    return ImageFont.load_default()


@vfx("talisman", 0, 1, "Dải bùa tu tiên: hoa văn phát sáng cuộn chạy phủ cầu vồng, gợn sóng, kéo vệt đuôi theo quỹ đạo xoắn ốc", "VFX phù chú, dải linh khí, ghép Screen", 3.0,
     [("--cx", dict(type=float, default=.5)), ("--cy", dict(type=float, default=.48))])
def vfx_talisman(a):
    W, H = a.w, a.h; s = Src(a.src[0], W, H, a) if a.src else None; D = a.dur; w4, h4 = max(2, W // 4), max(2, H // 4)
    yy, xx = np.mgrid[0:h4, 0:w4]; cx, cy = a.cx * W, a.cy * H
    dx, dy = xx * 4 - cx, yy * 4 - cy; dm = np.hypot(dx, dy) + 1e-3; ang = np.arctan2(dy, dx)

    def f(t):
        im = base_frame(s, W, H, t, .68 if s else 1.0); p = e_out(seg(t, 0, .55))
        # Spiral ribbon wave + iridescent rainbow sheen
        sw = np.sin(dm / (W * .045) - ang * 2 - t * 7.0) * .5 + .5
        sp = np.exp(-((dm - W * (.12 + .26 * p) - W * .04 * np.sin(ang * 3 + t * 5)) / (W * .065)) ** 2) * sw * p
        h_ang = ang + dm / (W * .12) - t * 4.0
        rb = np.stack([.5 + .5 * np.cos(h_ang), .5 + .5 * np.cos(h_ang - 2.094), .5 + .5 * np.cos(h_ang + 2.094)], -1) * 255
        ov = Image.fromarray(np.clip(sp[..., None] * rb * 1.15, 0, 255).astype("uint8")).resize((W, H), BL)
        out = ImageChops.screen(im, ov)
        # Orbiting talisman ribbon trail with noise wobble
        m_tr = Image.new("L", (W // 2, H // 2), 0); dr = ImageDraw.Draw(m_tr); pts = []
        for k in range(28):
            u = k / 27.0; th = t * 4.5 - u * 4.2; rad = W * (.08 + .32 * (1 - u)) * .5 * p
            px = cx / 2 + rad * math.cos(th) + math.sin(th * 5) * W * .015
            py = cy / 2 + rad * math.sin(th) * .72 + math.cos(th * 4) * H * .012
            pts.append((px, py))
        if len(pts) > 2: dr.line(pts, fill=245, width=max(3, W // 180), joint="curve")
        # Top glowing rune circle
        r0 = W * .08 * p; dr.ellipse((cx / 2 - r0, cy / 2 - r0, cx / 2 + r0, cy / 2 + r0), outline=255, width=max(2, W // 260))
        return glow(glow(out, m_tr.filter(ImageFilter.GaussianBlur(4)), a.accent), m_tr, "#FFFBEB")
    return D, f


@vfx("tunnel", 0, 1, "Vòng đấu thánh: nhiều vòng hoa văn nối thành ống sâu sáng dần về tâm, hạt 2 lớp + rung camera", "đột phá cảnh giới, đường hầm năng lượng, VFX tu tiên", 3.2,
     [("--cx", dict(type=float, default=.5)), ("--cy", dict(type=float, default=.48)), ("--rings", dict(type=int, default=7))])
def vfx_tunnel(a):
    W, H = a.w, a.h; s = Src(a.src[0], W, H, a) if a.src else None; D = a.dur; nr = max(4, min(12, a.rings))
    w4, h4 = max(2, W // 4), max(2, H // 4); yy, xx = np.mgrid[0:h4, 0:w4]; cx, cy = a.cx * W, a.cy * H
    dx, dy = xx * 4 - cx, yy * 4 - cy; dm = np.hypot(dx, dy) + 1e-3; ang = np.arctan2(dy, dx)
    rng = np.random.default_rng(a.seed)
    pts_in = [(rng.uniform(0, 6.28), rng.uniform(0, 1), rng.uniform(1.5, 3.5)) for _ in range(36)]
    pts_out = [(rng.uniform(0, 6.28), rng.uniform(.25, .48), rng.uniform(2, 4.5)) for _ in range(36)]

    def f(t):
        prog = clamp(t / D); im = base_frame(s, W, H, t, .55 if s else 1.0)
        acc = np.zeros((h4, w4), np.float32)
        for i in range(nr):
            z = ((i / nr - t * .55) % 1.0) + .05
            rad = W * .55 * (z ** 1.35); bright = (1.15 - z) ** 1.4
            pat = .6 + .4 * np.sin(ang * 10 + i * 1.1 + t * 3.0)
            acc += np.exp(-((dm - rad) / max(3, W * .014 * z + 2)) ** 2) * bright * pat
        core = np.exp(-(dm / (W * .09)) ** 2) * (.6 + .5 * prog)
        out = glow(im, Image.fromarray((np.clip(acc, 0, 1) * 255).astype("uint8")), a.accent)
        out = glow(out, Image.fromarray((np.clip(core, 0, 1) * 255).astype("uint8")), "#FFFBEB")
        # Two-layer particles: inner radiating burst + outer swirling orbit
        ov = Image.new("L", (W // 2, H // 2), 0); dr = ImageDraw.Draw(ov)
        for th0, ph, rad_s in pts_in:
            u = (t * .8 + ph) % 1.0; r = u * W * .24
            px, py = cx / 2 + r * math.cos(th0), cy / 2 + r * math.sin(th0)
            dr.ellipse((px - rad_s, py - rad_s, px + rad_s, py + rad_s), fill=int(240 * (1 - u)))
        for th0, rf, rad_s in pts_out:
            th = th0 + t * 2.6; r = rf * W * .5
            px, py = cx / 2 + r * math.cos(th), cy / 2 + r * math.sin(th)
            dr.ellipse((px - rad_s, py - rad_s, px + rad_s, py + rad_s), fill=210)
        out = glow(out, ov.filter(ImageFilter.GaussianBlur(1.5)), a.accent)
        # Camera shake grows stronger approaching the core
        sh = prog * W * .010; ox, oy = round(sh * math.sin(t * 55)), round(sh * math.cos(t * 48))
        return ImageChops.offset(out, ox, oy) if sh > 1 else out
    return D, f


@vfx("pressure", 0, 1, "Uy áp: vân chảy quấn trụ đứng + đĩa ngang, sóng xung kích dọc xuống và ngang toả ra, hạt điểm", "uy áp cường giả, bộc phát nội lực, VFX tu tiên", 3.0,
     [("--cx", dict(type=float, default=.5)), ("--cy", dict(type=float, default=.65))])
def vfx_pressure(a):
    W, H = a.w, a.h; s = Src(a.src[0], W, H, a) if a.src else None; D = a.dur; w4, h4 = max(2, W // 4), max(2, H // 4)
    yy, xx = np.mgrid[0:h4, 0:w4]; cx, cy = a.cx * W, a.cy * H
    dx, dy = xx * 4 - cx, yy * 4 - cy; rng = np.random.default_rng(a.seed)
    pts = [(rng.uniform(0, 6.28), rng.uniform(0, 1), rng.uniform(1.5, 4.0)) for _ in range(48)]

    def f(t):
        im = base_frame(s, W, H, t, .62 if s else 1.0); p = e_out(seg(t, 0, .5))
        # Vertical energy pillar with flowing noise streaks
        pillar = np.exp(-(dx / (W * .16)) ** 2) * (.55 + .45 * np.sin(yy * .22 - t * 14 + dx * .05)) * p
        # Horizontal tilted shockwave disc expanding outward
        r_disc = np.hypot(dx, dy / .28)
        wave_r = W * .52 * ((t * .75) % 1.0)
        disc = np.exp(-((r_disc - wave_r) / (W * .035)) ** 2) * (1 - ((t * .75) % 1.0) * .7) * p
        # Downward vertical compression shockwave
        y_wave = (t * .9 % 1.0) * H
        vshock = np.exp(-((yy * 4 - y_wave) / (H * .022)) ** 2) * np.exp(-(dx / (W * .26)) ** 2) * .75 * p
        out = glow(im, Image.fromarray((np.clip(pillar * .75 + disc + vshock, 0, 1) * 255).astype("uint8")), a.accent)
        ov = Image.new("L", (W // 2, H // 2), 0); dr = ImageDraw.Draw(ov)
        for th, ph, rad in pts:
            u = (t * .9 + ph) % 1.0; px = cx / 2 + u * W * .35 * math.cos(th); py = cy / 2 + u * W * .12 * math.sin(th) - u * H * .10
            dr.ellipse((px - rad, py - rad, px + rad, py + rad), fill=int(240 * (1 - u)))
        return glow(out, ov.filter(ImageFilter.GaussianBlur(1.5)), "#FFFBEB")
    return D, f


@vfx("rift", 0, 1, "Vết nứt không gian có chiều sâu: vân nứt viền sáng, nền vũ trụ bên trong trôi lệch tạo chiều sâu thật", "xé rách không gian, VFX tu tiên, chuyển cảnh kỳ ảo", 3.0,
     [("--angle", dict(type=float, default=16.0))])
def vfx_rift(a):
    W, H = a.w, a.h; s = Src(a.src[0], W, H, a) if a.src else None; D = a.dur; w4, h4 = max(2, W // 4), max(2, H // 4)
    yy, xx = np.mgrid[0:h4, 0:w4]; th = math.radians(a.angle); c, sn = math.cos(th), math.sin(th)
    dx, dy = xx * 4 - W / 2, yy * 4 - H / 2; u = dx * c + dy * sn; v = -dx * sn + dy * c
    jag = W * .022 * np.sin(v / (H * .042)) + W * .011 * np.cos(v / (H * .018))
    # Starfield nebula inside the rift for deep parallax
    rng = np.random.default_rng(a.seed)
    neb = Image.new("RGB", (W, H), "#070514"); nd = ImageDraw.Draw(neb)
    for _ in range(180):
        sx, sy = rng.uniform(0, W), rng.uniform(0, H); sr = rng.uniform(1, 3.2)
        nd.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=(220, 210, 255))

    def f(t):
        im = base_frame(s, W, H, t, .75 if s else 1.0); p = e_io(seg(t, .15, D * .85))
        if p <= 0: return im
        lh = H * (.12 + .42 * p); shape = np.maximum(0, 1 - (v / max(1, lh)) ** 2)
        wid = W * .18 * (p ** 1.3) * (shape ** .7)
        dist = np.abs(u + jag) - wid
        inside = np.clip(-dist / max(3, W * .012), 0, 1)
        edge = np.exp(-(dist / max(3, W * .020)) ** 2) * shape * (1 - p * .15)
        core = np.exp(-(dist / max(2, W * .006)) ** 2) * shape
        # Parallax drifting space nebula inside the crack
        inner = ImageChops.offset(neb, round(t * W * .10), round(t * H * .05))
        out = Image.composite(inner, im, Image.fromarray((inside * 255).astype("uint8")).resize((W, H), BL))
        out = glow(out, Image.fromarray((np.clip(edge * 1.4, 0, 1) * 255).astype("uint8")), a.accent)
        return glow(out, Image.fromarray((np.clip(core * 1.2, 0, 1) * 255).astype("uint8")), "#ffffff")
    return D, f


@vfx("polarportal", 0, 1, "Cổng không gian 3 tầng (toạ độ cực): ngoài nứt, giữa tinh thể, tâm vũ trụ + vành khuyên sóng xung kích", "cổng truyền tống, mở không gian 3 tầng, VFX tu tiên", 3.2,
     [("--cx", dict(type=float, default=.5)), ("--cy", dict(type=float, default=.48)), ("--accent2", dict(default="#F5C451"))])
def vfx_polarportal(a):
    W, H = a.w, a.h; s = Src(a.src[0], W, H, a) if a.src else None; D = a.dur; w4, h4 = max(2, W // 4), max(2, H // 4)
    yy, xx = np.mgrid[0:h4, 0:w4]; cx, cy = a.cx * W, a.cy * H; dx, dy = xx * 4 - cx, yy * 4 - cy
    dm = np.hypot(dx, dy) + 1e-3; ang = np.arctan2(dy, dx); R = min(W, H) * .36
    rng = np.random.default_rng(a.seed)
    stars = [(rng.uniform(0, 6.28), rng.uniform(0, .55), rng.uniform(1, 3)) for _ in range(70)]

    def f(t):
        im = base_frame(s, W, H, t, .68 if s else 1.0); p = e_out(seg(t, 0, .65))
        wob = 1.0 + .09 * np.sin(ang * 7 - t * 4) + .05 * np.cos(ang * 13 + t * 6)
        r_eff = dm / wob
        # Tier 3 (core): deep cosmic void; Tier 2 (mid): faceted crystal ring; Tier 1 (outer): cracked glow edge + shockwave
        core_m = np.clip((R * .58 * p - r_eff) / (W * .03), 0, 1)
        out = Image.composite(Image.new("RGB", (W, H), "#060818"), im, Image.fromarray((core_m * 255).astype("uint8")).resize((W, H), BL))
        crystal = np.exp(-((r_eff - R * .74 * p) / (W * .045)) ** 2) * (.55 + .45 * np.abs(np.cos(ang * 9 + t * 3))) * p
        outer_cr = np.exp(-((r_eff - R * p) / (W * .018)) ** 2) * (.6 + .4 * np.sin(ang * 17 - t * 5)) * p
        sw_r = R * (.8 + 1.1 * ((t * .7) % 1.0))
        shock = np.exp(-((dm - sw_r) / (W * .015)) ** 2) * (1 - ((t * .7) % 1.0)) * p
        out = glow(out, Image.fromarray((np.clip(crystal, 0, 1) * 255).astype("uint8")), a.accent)
        out = glow(out, Image.fromarray((np.clip(outer_cr + shock, 0, 1) * 255).astype("uint8")), a.accent2)
        # Twinkling stars inside cosmic core
        ov = Image.new("L", (W // 2, H // 2), 0); dr = ImageDraw.Draw(ov)
        for th0, rf, rad in stars:
            th = th0 + t * .8; r = rf * R * .5 * p; px, py = cx / 2 + r * math.cos(th), cy / 2 + r * math.sin(th)
            dr.ellipse((px - rad, py - rad, px + rad, py + rad), fill=int(255 * (.5 + .5 * math.sin(t * 9 + th0 * 5))))
        return glow(out, ov, "#E0F2FE")
    return D, f


@vfx("lotus", 0, 1, "Phật nộ hoả liên: 4 lớp trận pháp chồng nhau, lửa cuộn từ tâm, 12 hạt xoắn ốc bắn ra rồi nổ bùng", "tuyệt chiêu phật nộ, bùng nổ trận pháp, VFX tu tiên", 3.4,
     [("--cx", dict(type=float, default=.5)), ("--cy", dict(type=float, default=.50)), ("--accent2", dict(default="#F5C451"))])
def vfx_lotus(a):
    W, H = a.w, a.h; s = Src(a.src[0], W, H, a) if a.src else None; D = a.dur; w4, h4 = max(2, W // 4), max(2, H // 4)
    yy, xx = np.mgrid[0:h4, 0:w4]; cx, cy = a.cx * W, a.cy * H; dx, dy = xx * 4 - cx, yy * 4 - cy
    dm = np.hypot(dx, dy) + 1e-3; ang = np.arctan2(dy, dx); R = min(W, H) * .40; t_boom = D * .68

    def f(t):
        im = base_frame(s, W, H, t, .62 if s else 1.0); p = e_out(seg(t, 0, .55))
        # 4 stacked rotating formation layers + swirling fire from center
        layers = sum(np.exp(-((dm - R * rk * p) / (W * .012)) ** 2) * (.55 + .45 * np.sin(ang * k + ((-1) ** i) * t * (2.5 + i)))
                     for i, (rk, k) in enumerate(((.32, 6), (.54, 8), (.76, 12), (.98, 16))))
        fire = np.exp(-(dm / (W * .26)) ** 2) * (.5 + .5 * np.sin(dm / (W * .03) - ang * 3 - t * 8)) * p
        out = glow(im, Image.fromarray((np.clip(fire * .9, 0, 1) * 255).astype("uint8")), a.accent)
        out = glow(out, Image.fromarray((np.clip(layers * .95, 0, 1) * 255).astype("uint8")), a.accent2)
        # 12 evenly spaced spiral orbs shooting out and detonating together at t_boom
        ov = Image.new("L", (W // 2, H // 2), 0); dr = ImageDraw.Draw(ov)
        if t < t_boom:
            q = seg(t, .15, t_boom)
            for k in range(12):
                th = k * 2 * math.pi / 12 + q * 3.8; r = (q ** .85) * R * .52
                px, py = cx / 2 + r * math.cos(th), cy / 2 + r * math.sin(th); rad = W * .012 * (1 + .5 * q)
                dr.ellipse((px - rad, py - rad, px + rad, py + rad), fill=255)
            out = glow(out, ov.filter(ImageFilter.GaussianBlur(3)), a.accent2)
        else:
            u = seg(t, t_boom, D); sw = np.exp(-((dm - R * 1.45 * u) / (W * .04)) ** 2) * (1 - u)
            out = glow(out, Image.fromarray((np.clip(sw * 1.3, 0, 1) * 255).astype("uint8")), a.accent)
            out = Image.blend(out, Image.new("RGB", (W, H), "#FFF7ED"), clamp(.55 * math.exp(-((t - t_boom) / .12) ** 2)))
        return out
    return D, f


@vfx("inkglyph", 0, 1, "Mực hoá chữ: chữ thư pháp bay lao về máy quay, bóng mờ, vết mực nổ và giọt văng", "intro cổ phong, tên chiêu thức tu tiên, tiêu đề mực tàu", 2.6,
     [("--text", dict(default="KIẾM QUYẾT", help="chữ ngắn 1-3 từ")), ("--bg", dict(default="#F4EFE6", help="màu giấy nền khi không truyền ảnh"))])
def vfx_inkglyph(a):
    W, H = a.w, a.h; s = Src(a.src[0], W, H, a) if a.src else None; D = a.dur; rng = np.random.default_rng(a.seed)
    drops = [(rng.uniform(0, 6.28), rng.uniform(W * .10, W * .42), rng.uniform(W * .005, W * .022)) for _ in range(42)]
    fo = _font(W * .16)
    while fo.getlength(a.text) > W * .82 and fo.size > 16: fo = _font(fo.size * .88)
    glyph = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(glyph)
    gd.text((W / 2, H / 2), a.text, font=fo, fill=(16, 16, 20, 255), anchor="mm", stroke_width=max(2, W // 260), stroke_fill=(16, 16, 20, 255))

    def f(t):
        im = s.get(t) if s else Image.new("RGB", (W, H), back(a.bg)); p = e_out(seg(t, 0, .55))
        sc = mix(2.2, 1.0, p); nw, nh = max(4, round(W * sc)), max(4, round(H * sc))
        g_cur = glyph.resize((nw, nh), BL)
        if p < .85: g_cur = g_cur.filter(ImageFilter.GaussianBlur((1 - p) * 6))
        # Ink splash burst & flying droplets on impact (~0.45s)
        u = seg(t, .40, D)
        if u > 0:
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(ov)
            for th, dist, rad in drops:
                r = e_out(clamp(u * 2.2)) * dist; px, py = W / 2 + r * math.cos(th), H / 2 + r * math.sin(th)
                dr.ellipse((px - rad, py - rad, px + rad, py + rad), fill=(18, 18, 22, int(235 * (1 - u * .4))))
            im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
        # Soft drop shadow + main ink glyph
        sh = g_cur.filter(ImageFilter.GaussianBlur(8)); sh.putalpha(sh.getchannel("A").point(lambda v: int(v * .45)))
        im_a = im.convert("RGBA")
        im_a.paste(sh, (round((W - nw) / 2 + 8), round((H - nh) / 2 + 10)), sh)
        im_a.paste(g_cur, (round((W - nw) / 2), round((H - nh) / 2)), g_cur)
        return im_a.convert("RGB")
    return D, f


@vfx("orb", 0, 1, "Thuỷ cầu / Thái dương: khối cầu 3D vân cuộn chạy, viền sáng Fresnel (tâm tối hơn) và sóng xung kích ngang", "thuỷ cầu, thái dương, linh châu tụ khí, VFX tu tiên", 3.2,
     [("--cx", dict(type=float, default=.5)), ("--cy", dict(type=float, default=.46)), ("--r", dict(type=float, default=.24, help="bán kính khối cầu (tỉ lệ bề ngang)"))])
def vfx_orb(a):
    W, H = a.w, a.h; s = Src(a.src[0], W, H, a) if a.src else None; D = a.dur; w4, h4 = max(2, W // 4), max(2, H // 4)
    yy, xx = np.mgrid[0:h4, 0:w4]; cx, cy = a.cx * W, a.cy * H; dx, dy = xx * 4 - cx, yy * 4 - cy
    dm = np.hypot(dx, dy); R = W * a.r

    def f(t):
        im = base_frame(s, W, H, t, .62 if s else 1.0); p = e_out(seg(t, 0, .6))
        r_now = max(4.0, R * p); rn = dm / r_now; inside = rn <= 1.0
        # 3D sphere normal Z + Fresnel bright rim + darker deep core + flowing surface noise
        nz = np.sqrt(np.maximum(0.0, 1.0 - np.minimum(1.0, rn) ** 2))
        fresnel = np.where(inside, (1.0 - nz) ** 1.85, 0.0)
        flow = np.where(inside, (.5 + .5 * np.sin(dx / (W * .04) + t * 5 + np.cos(dy / (W * .05) - t * 4) * 2.2)) * (.35 + .65 * fresnel), 0.0)
        halo = np.exp(-((dm - r_now) / (W * .04)) ** 2) * .85 * p
        # Horizontal shockwave ring
        sw_r = R * (1.0 + 1.5 * ((t * .75) % 1.0))
        h_disc = np.hypot(dx, dy / .24)
        shock = np.exp(-((h_disc - sw_r) / (W * .018)) ** 2) * (1 - ((t * .75) % 1.0)) * p
        # Darken sphere interior slightly so Fresnel rim pops
        core_dk = Image.fromarray((np.clip(1.0 - np.where(inside, nz * .55, 0.0), .35, 1.0) * 255).astype("uint8")).resize((W, H), BL)
        out = ImageChops.multiply(im, Image.merge("RGB", (core_dk,) * 3))
        out = glow(out, Image.fromarray((np.clip(fresnel * 1.15 + flow * .7 + halo + shock, 0, 1) * 255).astype("uint8")), a.accent)
        return glow(out, Image.fromarray((np.clip(fresnel ** 2.5 * .9, 0, 1) * 255).astype("uint8")), "#ffffff")
    return D, f


def render(a):
    global TMP
    spec = VFX[a.fx]; a.w, a.h = (int(v) for v in a.size.lower().split("x")); a.w -= a.w % 2; a.h -= a.h % 2
    if a.draft: a.w, a.h = a.w // 4 * 2, a.h // 4 * 2
    if len(a.src) < spec["lo"] or len(a.src) > spec["hi"]:
        die(f"{a.fx}: cần {spec['lo']}-{spec['hi']} tệp nguồn, đang có {len(a.src)}")
    if not a.out and not a.sheet: die("thêm --out tep.mp4 hoặc --sheet xem.jpg")
    if a.dur is None: a.dur = spec["dur"]
    TMP = tempfile.mkdtemp(prefix="vfxkit-")
    try:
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
                # ProRes 4444 nền trong suốt (yuva444p10le) đặt trực tiếp lên track Overlay của CapCut, không cần bật Screen thủ công
                p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{a.w}x{a.h}", "-r", str(a.fps), "-i", "-",
                                      *BT709, "-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", str(a.out)], stdin=subprocess.PIPE, stderr=subprocess.PIPE)
                solid = bool(a.src) or a.fx in ("rift", "polarportal", "inkglyph")  # có vật thể tối: phải đo độ trong thật
                for i in range(n): p.stdin.write(rgba(f, i / a.fps, solid).tobytes())
            else:
                p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{a.w}x{a.h}", "-r", str(a.fps), "-i", "-",
                                      *BT709, "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(a.out)], stdin=subprocess.PIPE, stderr=subprocess.PIPE)
                for i in range(n): p.stdin.write(f(i / a.fps).convert("RGB").tobytes())
            p.stdin.close()
            if p.wait(): die("ffmpeg: " + p.stderr.read().decode("utf8", "replace")[-400:])
            print(f"Đã dựng: {a.out} ({a.w}x{a.h}, {dur:.2f}s{', nền trong suốt ProRes 4444' if is_mov else ''})")
    finally:
        shutil.rmtree(TMP, ignore_errors=True)


def main():
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"): s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Bộ 14 hiệu ứng VFX")
    sub = ap.add_subparsers(dest="fx", required=True)
    sub.add_parser("list", help="liệt kê hiệu ứng VFX")
    for k, v in VFX.items():
        p = sub.add_parser(k, help=v["desc"], description=f"{v['desc']}. Dùng cho: {v['use']}.")
        p.add_argument("src", nargs="*" if v["lo"] == 0 else "+", help="ảnh hoặc clip (bỏ trống để xuất nền đen ghép Screen)")
        for n, kw in v["extra"]: p.add_argument(n, **kw)
        p.add_argument("--out", help="tệp MP4"); p.add_argument("--sheet", help="xuất bảng khung hình JPG"); p.add_argument("--frames", type=int, default=8)
        p.add_argument("--dur", type=float, default=None); p.add_argument("--size", default="1080x1920"); p.add_argument("--fps", type=int, default=30)
        p.add_argument("--draft", action="store_true"); p.add_argument("--accent", default="#00F0FF"); p.add_argument("--focus", type=float, default=.5); p.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    if a.fx == "list":
        for k, v in VFX.items(): print(f"{k:10} {v['desc']}\n{'':10} dùng cho: {v['use']}\n")
    else:
        render(a)


if __name__ == "__main__": main()
