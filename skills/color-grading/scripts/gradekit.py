#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""gradekit.py - đo và chỉnh màu video/ ảnh quanh ffmpeg: phân tích phơi sáng - cân trắng - bão hoà - màu da,
so khớp các cảnh, vẽ scope, sinh LUT .cube từ thông số hoặc look có sẵn, khớp màu theo ảnh mẫu, áp LUT.
Thư viện chuẩn Python; cần ffmpeg + ffprobe trong PATH.

  py gradekit.py analyze a.mp4 [b.mp4 c.jpg ...] [--frames 5] [--json]   # nhiều tệp -> bảng so khớp cảnh
  py gradekit.py scopes a.mp4 --at 3.5 --out scopes.png                   # khung hình + waveform + vectorscope
  py gradekit.py looks                                                    # liệt kê look có sẵn
  py gradekit.py lut --look teal-orange --intensity 0.7 --out look.cube   # hoặc: lut grade.json --out x.cube
  py gradekit.py match nguon.mp4 --ref mau.jpg --out match.cube           # LUT đưa nguồn về gần ảnh mẫu (điểm khởi đầu)
  py gradekit.py apply a.mp4 --lut look.cube --out a-graded.mp4 [--split] [--frame 3.5]
        # --frame: chỉ xuất 1 ảnh xem trước; --split: nửa trái gốc, nửa phải đã chỉnh

Số đo tính trên giá trị đã mã hoá gamma (0-255) của khung hình thu nhỏ - đủ để phát hiện lệch, không thay scope
chuẩn và màn hình đã cân chỉnh. Mã thoát: 1 nếu lỗi.
"""
import argparse
import json
import math
import os
import pathlib
import shutil
import statistics
import subprocess
import sys
import tempfile

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

FFMPEG = shutil.which("ffmpeg")
FFPROBE = shutil.which("ffprobe")
IMG_EXT = {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".bmp", ".webp"}
S = 128                     # cạnh khung lấy mẫu
SKIN_ANGLE = 123.0          # "đường màu da" trên vectorscope (độ, tính từ trục Cb)

IDENTITY = dict(exposure=0.0, temperature=0.0, tint=0.0, lift=[0, 0, 0], gamma=[1, 1, 1], gain=[1, 1, 1],
                contrast=1.0, pivot=0.435, curve=0.0, saturation=1.0, fade=0.0,
                split=dict(shadows="#000000", highlights="#000000", amount=0.0))
LOOKS = {
    "neutral": (dict(), "trung tính - chỉ để kiểm đường ống, không đổi màu"),
    "clean-pop": (dict(contrast=1.10, curve=0.25, saturation=1.12), "sạch, tươi: tăng nhẹ tương phản và bão hoà - sản phẩm, hướng dẫn"),
    "warm-film": (dict(temperature=14, tint=2, contrast=1.06, curve=0.35, saturation=0.94, fade=0.025,
                       split=dict(shadows="#10202a", highlights="#ffd9a8", amount=0.10)), "ấm, mềm kiểu phim: gia đình, ẩm thực, cưới"),
    "teal-orange": (dict(contrast=1.10, curve=0.30, saturation=1.05,
                         split=dict(shadows="#0a4250", highlights="#ffb070", amount=0.16)), "tối ngả xanh ngọc, sáng ngả cam: du lịch, hành động"),
    "cool-clean": (dict(temperature=-10, contrast=1.05, curve=0.2, saturation=0.95,
                        split=dict(shadows="#0c1e38", highlights="#e6f0ff", amount=0.08)), "mát, sạch: công nghệ, y tế, doanh nghiệp"),
    "vintage-fade": (dict(temperature=8, contrast=0.94, curve=0.15, saturation=0.80, fade=0.07,
                          split=dict(shadows="#2a2038", highlights="#ffe2a8", amount=0.12)), "bạc màu hoài cổ: đen nâng, bão hoà thấp"),
    "bw-contrast": (dict(saturation=0.0, contrast=1.18, curve=0.4), "đen trắng tương phản cao"),
    "moody-dark": (dict(exposure=-0.25, contrast=1.14, curve=0.35, saturation=0.88,
                        split=dict(shadows="#0b1a22", highlights="#f2d2b0", amount=0.10)), "trầm, tối: chân dung, kể chuyện"),
}


def need_ff():
    if not FFMPEG or not FFPROBE:
        raise OSError("không tìm thấy ffmpeg/ ffprobe trong PATH")


def is_image(path):
    return pathlib.Path(path).suffix.lower() in IMG_EXT


def duration(path):
    if is_image(path):
        return 0.0
    r = subprocess.run([FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                       capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return 0.0


def grab(path, t=None):
    """Một khung S x S dạng bytes RGB."""
    need_ff()
    if not os.path.isfile(path):
        raise OSError(f"không có tệp: {path}")
    cmd = [FFMPEG, "-hide_banner", "-nostdin", "-loglevel", "error"]
    if t is not None and not is_image(path):
        cmd += ["-ss", f"{t:.3f}"]
    cmd += ["-i", path, "-frames:v", "1", "-vf", f"scale={S}:{S}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode or len(r.stdout) < S * S * 3:
        raise OSError(f"không lấy được khung hình từ {path}: {r.stderr.decode('utf-8', 'replace')[-200:]}")
    return r.stdout[:S * S * 3]


def sample_times(path, n):
    d = duration(path)
    if d <= 0:
        return [None]
    return [d * (k + 0.5) / n for k in range(n)]


# ----------------------------------------------------------------------------- phân tích
def stats(buf):
    n = len(buf) // 3
    hist = [0] * 256
    sr = sg = sb = 0
    sat_sum = over_sat = 0
    neu_n = neu_rb = neu_g = 0
    skin_n = 0
    skin_x = skin_y = 0.0
    hi = lo = 0
    for k in range(0, n * 3, 3):
        r, g, b = buf[k], buf[k + 1], buf[k + 2]
        y = 0.2126 * r + 0.7152 * g + 0.0722 * b
        hist[int(y + 0.5)] += 1
        sr += r; sg += g; sb += b
        mx, mn = max(r, g, b), min(r, g, b)
        if mx >= 254 and y > 200:          # kênh chạm trần ở vùng sáng (màu thuần bão hoà không tính là cháy)
            hi += 1
        if mx <= 3:
            lo += 1
        s = (mx - mn) / mx if mx else 0.0
        sat_sum += s
        if s > 0.9 and mx > 128:
            over_sat += 1
        if mx - mn < 28 and 50 < y < 210:
            neu_n += 1
            neu_rb += r - b
            neu_g += g - (r + b) / 2
        if r > 95 and g > 40 and b > 20 and r > g > b and (r - b) > 20 and (r - g) > 12 and s < 0.68:
            cb = -0.1146 * r - 0.3854 * g + 0.5 * b
            cr = 0.5 * r - 0.4542 * g - 0.0458 * b
            m = math.hypot(cb, cr)
            if m > 6:
                skin_n += 1
                skin_x += cb / m
                skin_y += cr / m

    def pct(p):
        acc, target = 0, n * p
        for v in range(256):
            acc += hist[v]
            if acc >= target:
                return v
        return 255

    out = dict(mean=sum(v * c for v, c in enumerate(hist)) / n, p1=pct(0.01), p50=pct(0.5), p99=pct(0.99),
               clip_hi=hi / n * 100, clip_lo=lo / n * 100, r=sr / n, g=sg / n, b=sb / n, sat=sat_sum / n * 100,
               over_sat=over_sat / n * 100, neutral=neu_n / n * 100,
               wb_rb=(neu_rb / neu_n) if neu_n else None, wb_g=(neu_g / neu_n) if neu_n else None,
               skin=skin_n / n * 100, skin_angle=None)
    if skin_n > n * 0.02:
        out["skin_angle"] = math.degrees(math.atan2(skin_y, skin_x)) % 360
    return out


def analyze_file(path, frames):
    rows = [stats(grab(path, t)) for t in sample_times(path, frames)]
    out = {}
    for k in rows[0]:
        vals = [r[k] for r in rows if r[k] is not None]
        out[k] = statistics.mean(vals) if vals else None
    out["clip_hi_max"] = max(r["clip_hi"] for r in rows)
    out["clip_lo_max"] = max(r["clip_lo"] for r in rows)
    return out


def verdicts(s):
    v = []
    if s["mean"] < 70:
        v.append(("CẢNH", f"tối: độ sáng trung bình {s['mean']:.0f}/255 - nâng phơi sáng hoặc vùng trung (gamma), nếu không phải chủ ý"))
    elif s["mean"] > 175:
        v.append(("CẢNH", f"sáng gắt: độ sáng trung bình {s['mean']:.0f}/255"))
    if s["clip_hi_max"] > 1.0:
        v.append(("CẢNH", f"cháy sáng {s['clip_hi_max']:.1f}% điểm ảnh (chạm 255) - chi tiết đã mất, chỉ hạ được mức chứ không cứu được"))
    if s["clip_lo_max"] > 3.0:
        v.append(("CẢNH", f"bệt đen {s['clip_lo_max']:.1f}% điểm ảnh"))
    rng = s["p99"] - s["p1"]
    if rng < 140:
        hint = " - có thể là tư liệu log/ flat: áp LUT chuyển đổi của hãng máy trước khi chỉnh" if s["sat"] < 22 else ""
        v.append(("CẢNH", f"tương phản thấp: dải 1%-99% chỉ {s['p1']:.0f}-{s['p99']:.0f}{hint}"))
    else:
        if s["p1"] > 28:
            v.append(("GHI", f"điểm đen bị nâng (1% tối nhất ở {s['p1']:.0f}) - hình hơi bạc; hạ lift nếu không chủ ý"))
        if s["p99"] < 205:
            v.append(("GHI", f"điểm trắng thấp (99% ở {s['p99']:.0f}) - hình thiếu sáng chói; nâng gain nếu không chủ ý"))
    if s["wb_rb"] is None or s["neutral"] < 2:
        v.append(("GHI", "không đủ vùng trung tính để đoán cân trắng - dùng thẻ xám/ vùng trắng trong cảnh"))
    else:
        if s["wb_rb"] > 7:
            v.append(("CẢNH", f"ám ấm: vùng trung tính có đỏ hơn lam {s['wb_rb']:+.0f} - hạ nhiệt độ màu"))
        elif s["wb_rb"] < -7:
            v.append(("CẢNH", f"ám lạnh: vùng trung tính có lam hơn đỏ {-s['wb_rb']:+.0f} - tăng nhiệt độ màu"))
        if s["wb_g"] > 5:
            v.append(("CẢNH", f"ám lục {s['wb_g']:+.0f} (đèn huỳnh quang/ LED?) - kéo tint về phía đỏ tím"))
        elif s["wb_g"] < -5:
            v.append(("CẢNH", f"ám đỏ tím {s['wb_g']:+.0f} - kéo tint về phía lục"))
    if s["over_sat"] > 4:
        v.append(("CẢNH", f"{s['over_sat']:.1f}% điểm ảnh bão hoà cực đại - dễ bệt màu sau khi nền tảng nén"))
    if s["sat"] < 8 and rng >= 140:
        v.append(("GHI", f"bão hoà rất thấp ({s['sat']:.0f}%) - gần đen trắng"))
    if s["skin_angle"] is not None:
        dev = s["skin_angle"] - SKIN_ANGLE
        if abs(dev) > 12:
            side = "vàng/ lục" if dev > 0 else "đỏ/ tím"
            v.append(("CẢNH", f"vùng giống da lệch {dev:+.0f}° khỏi đường màu da, ngả {side} - kiểm cân trắng và tint"))
        else:
            v.append(("ĐẠT", f"vùng giống da nằm gần đường màu da (lệch {dev:+.0f}°)"))
    return v


def cmd_analyze(a):
    res = {f: analyze_file(f, a.frames) for f in a.files}
    if a.json:
        print(json.dumps(res, ensure_ascii=False, indent=1))
        return 0
    for f, s in res.items():
        print(f"\n{os.path.basename(f)}")
        print(f"  Sáng: trung bình {s['mean']:.0f}  (1% {s['p1']:.0f} | giữa {s['p50']:.0f} | 99% {s['p99']:.0f})   cháy {s['clip_hi_max']:.1f}%  bệt {s['clip_lo_max']:.1f}%")
        wb = "?" if s["wb_rb"] is None else f"đỏ-lam {s['wb_rb']:+.0f}, lục {s['wb_g']:+.0f}"
        skin = "không thấy" if s["skin_angle"] is None else f"{s['skin_angle']:.0f}° (chuẩn ~{SKIN_ANGLE:.0f}°)"
        print(f"  Màu: RGB trung bình {s['r']:.0f}/{s['g']:.0f}/{s['b']:.0f}   bão hoà {s['sat']:.0f}%   cân trắng (vùng trung tính): {wb}   da: {skin}")
        for lv, msg in verdicts(s):
            print(f"  [{lv:<4}] {msg}")
    if len(res) >= 2:
        print("\nSo khớp giữa các cảnh (lệch so với trung vị cả nhóm):")
        keys = [("mean", "sáng", 12), ("p99", "điểm trắng", 18), ("p1", "điểm đen", 12), ("sat", "bão hoà", 7), ("wb_rb", "ấm/lạnh", 7)]
        med = {k: statistics.median([s[k] for s in res.values() if s[k] is not None] or [0]) for k, _, _ in keys}
        print("  " + "tệp".ljust(28) + "".join(n.rjust(12) for _, n, _ in keys))
        flagged = 0
        for f, s in res.items():
            cells, bad = "", []
            for k, n, tol in keys:
                if s[k] is None:
                    cells += "?".rjust(12)
                    continue
                d = s[k] - med[k]
                mark = "!" if abs(d) > tol else " "
                if mark == "!":
                    bad.append(n)
                cells += f"{d:+.0f}{mark}".rjust(12)
            flagged += bool(bad)
            print("  " + os.path.basename(f)[:27].ljust(28) + cells + ("   <- lệch: " + ", ".join(bad) if bad else ""))
        print(f"  {flagged}/{len(res)} cảnh lệch khỏi nhóm. Cảnh cùng một phân đoạn nên khớp nhau; khác phân đoạn/ khác bối cảnh thì lệch là bình thường.")
    return 0


# ----------------------------------------------------------------------------- scope
def cmd_scopes(a):
    need_ff()
    pre = [] if a.at is None or is_image(a.file) else ["-ss", f"{a.at:.3f}"]
    graph = ("[0:v]scale=640:360:force_original_aspect_ratio=decrease,pad=640:360:(ow-iw)/2:(oh-ih)/2,format=yuv444p,"
             "split=3[f][a][b];"
             "[a]waveform=mode=column:components=1:display=overlay:graticule=green:flags=numbers+dots,scale=640:360[w];"
             "[b]vectorscope=mode=color3:graticule=color:flags=name,scale=360:360,format=yuv444p[v];"
             "[w]format=yuv444p[w2];[f][w2]vstack[l];[v]pad=360:720:0:180:black[v2];[l][v2]hstack")
    r = subprocess.run([FFMPEG, "-hide_banner", "-nostdin", "-loglevel", "error", *pre, "-i", a.file, "-filter_complex", graph,
                        "-frames:v", "1", "-y", a.out], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        raise OSError("ffmpeg lỗi khi vẽ scope: " + r.stderr.strip()[-300:])
    print(f"Ghi {a.out}: khung hình (trên trái), waveform độ sáng (dưới trái; vạch 16 = đen, 235 = trắng chuẩn video), vectorscope (phải).")
    print("Đọc: waveform chạm đỉnh = cháy, chạm đáy = bệt; vectorscope càng xa tâm càng bão hoà, màu da nằm trên đường chéo giữa R và Yl.")
    return 0


# ----------------------------------------------------------------------------- LUT
def hex_rgb(h):
    h = h.lstrip("#")
    return [int(h[k:k + 2], 16) / 255 for k in (0, 2, 4)]


def merge(params):
    g = json.loads(json.dumps(IDENTITY))
    for k, v in params.items():
        if k == "split":
            g["split"].update(v)
        elif k in g:
            g[k] = v
        elif k not in ("look", "intensity", "title"):
            raise ValueError(f"tham số lạ: {k}")
    return g


def grade_fn(g):
    ex = 2.0 ** g["exposure"]
    tr = 1 + 0.002 * g["temperature"]
    tb = 1 - 0.002 * g["temperature"]
    tg = 1 - 0.002 * g["tint"]              # tint dương = ngả đỏ tím (bớt lục)
    sh, hl, amt = hex_rgb(g["split"]["shadows"]), hex_rgb(g["split"]["highlights"]), g["split"]["amount"]
    sh_m, hl_m = sum(sh) / 3, sum(hl) / 3

    def f(r, gg, b):
        c = [r * tr, gg * tg, b * tb]
        if ex != 1.0:
            c = [(max(0.0, x) ** 2.2 * ex) ** (1 / 2.2) for x in c]
        out = []
        for i, x in enumerate(c):
            x = g["gain"][i] * (x + g["lift"][i] * (1 - x))
            x = max(0.0, x) ** (1.0 / max(0.05, g["gamma"][i]))
            x = (x - g["pivot"]) * g["contrast"] + g["pivot"]
            if g["curve"]:
                xc = min(1.0, max(0.0, x))
                x = x + g["curve"] * ((xc * xc * (3 - 2 * xc)) - xc)
            out.append(x)
        y = 0.2126 * out[0] + 0.7152 * out[1] + 0.0722 * out[2]
        out = [y + (x - y) * g["saturation"] for x in out]
        if amt:
            yc = min(1.0, max(0.0, y))
            ws, wh = (1 - yc) ** 2 * amt, yc ** 2 * amt
            out = [x + ws * (sh[i] - sh_m) * 2 + wh * (hl[i] - hl_m) * 2 for i, x in enumerate(out)]
        if g["fade"]:
            out = [g["fade"] + x * (1 - g["fade"]) for x in out]
        return [min(1.0, max(0.0, x)) for x in out]
    return f


def write_cube(path, fn, title, size=33, intensity=1.0):
    lines = [f'TITLE "{title}"', f"LUT_3D_SIZE {size}", "DOMAIN_MIN 0.0 0.0 0.0", "DOMAIN_MAX 1.0 1.0 1.0", ""]
    n = size - 1
    for bi in range(size):
        for gi in range(size):
            for ri in range(size):
                src = (ri / n, gi / n, bi / n)
                o = fn(*src)
                if intensity != 1.0:
                    o = [s + (x - s) * intensity for s, x in zip(src, o)]
                lines.append(f"{o[0]:.6f} {o[1]:.6f} {o[2]:.6f}")
    pathlib.Path(path).write_text("\n".join(lines) + "\n", encoding="ascii")


def cmd_looks(a):
    for k, (_, d) in LOOKS.items():
        print(f"  {k:<14} {d}")
    print("\nLook là lớp thẩm mỹ đặt SAU khi đã cân phơi sáng và cân trắng. Dùng --intensity 0.5-0.8 trước, hiếm khi cần 1.0.")
    return 0


def cmd_lut(a):
    if a.look:
        params, title = LOOKS[a.look][0], a.look
    elif a.grade:
        params = json.loads(pathlib.Path(a.grade).read_text(encoding="utf-8-sig"))
        title = params.get("title") or pathlib.Path(a.grade).stem
        if params.get("look"):
            base = dict(LOOKS[params["look"]][0])
            base.update({k: v for k, v in params.items() if k not in ("look",)})
            params = base
    else:
        raise ValueError("cần --look TÊN hoặc tệp grade.json")
    intensity = a.intensity if a.intensity is not None else float(params.get("intensity", 1.0))
    write_cube(a.out, grade_fn(merge(params)), title, a.size, intensity)
    print(f"LUT {a.size}x{a.size}x{a.size} “{title}” cường độ {intensity:g} -> {a.out}")
    print("LUT này giả định hình đầu vào đã ở Rec.709/ sRGB (không phải log). Áp sau bước cân phơi sáng và cân trắng.")
    return 0


def ch_stats(buf):
    n = len(buf) // 3
    out = []
    for c in range(3):
        vals = buf[c::3]
        m = sum(vals) / n
        sd = math.sqrt(sum((v - m) ** 2 for v in vals) / n)
        out.append((m / 255, max(1e-4, sd / 255)))
    return out


def cmd_match(a):
    def pooled(path, frames):
        return b"".join(grab(path, t) for t in sample_times(path, frames))
    src, ref = ch_stats(pooled(a.file, a.frames)), ch_stats(pooled(a.ref, a.frames))
    gains = [min(1.6, max(0.6, r[1] / s[1])) for s, r in zip(src, ref)]
    offs = [r[0] - gn * s[0] for s, r, gn in zip(src, ref, gains)]

    def f(r, g, b):
        return [min(1.0, max(0.0, x * gn + o)) for x, gn, o in zip((r, g, b), gains, offs)]
    write_cube(a.out, f, "match " + pathlib.Path(a.ref).stem, a.size, a.intensity if a.intensity is not None else 1.0)
    names = "RGB"
    print("Khớp trung bình và độ tản từng kênh của nguồn theo ảnh mẫu:")
    for i in range(3):
        print(f"  {names[i]}: nguồn {src[i][0] * 255:.0f}±{src[i][1] * 255:.0f} -> mẫu {ref[i][0] * 255:.0f}±{ref[i][1] * 255:.0f}   "
              f"hệ số {gains[i]:.2f}, dời {offs[i] * 255:+.0f}")
    print(f"LUT -> {a.out}. Đây là điểm KHỞI ĐẦU: hai cảnh khác nội dung (nhiều trời vs nhiều cây) sẽ khớp sai - "
          "xem lại bằng mắt và scope, ưu tiên khớp màu da và vùng trung tính.")
    return 0


def cmd_apply(a):
    need_ff()
    if not os.path.isfile(a.lut):
        raise OSError(f"không có LUT: {a.lut}")
    still = a.frame is not None or is_image(a.file)
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copy(a.lut, os.path.join(tmp, "l.cube"))
        if a.split:
            vf = ("split[o][g0];[g0]lut3d=l.cube[g];[o]crop=iw/2:ih:0:0[l];[g]crop=iw/2:ih:iw/2:0[r];"
                  "[l][r]hstack,drawbox=x=iw/2-1:y=0:w=2:h=ih:color=white@0.9:t=fill")
        else:
            vf = "lut3d=l.cube"
        cmd = [FFMPEG, "-hide_banner", "-nostdin", "-loglevel", "error"]
        if a.frame is not None and not is_image(a.file):
            cmd += ["-ss", f"{a.frame:.3f}"]
        cmd += ["-i", os.path.abspath(a.file), "-filter_complex", f"[0:v]{vf}[v]", "-map", "[v]"]
        if still:
            cmd += ["-frames:v", "1"]
        else:
            cmd += ["-map", "0:a?", "-c:a", "copy", "-c:v", "libx264", "-crf", str(a.crf), "-preset", "medium",
                    "-pix_fmt", "yuv420p", "-movflags", "+faststart"]
        cmd += ["-y", os.path.abspath(a.out)]
        r = subprocess.run(cmd, cwd=tmp, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode:
            raise OSError("ffmpeg lỗi khi áp LUT: " + r.stderr.strip()[-300:])
    print(f"Áp {os.path.basename(a.lut)} -> {a.out}" + (" (nửa trái: gốc, nửa phải: đã chỉnh)" if a.split else ""))
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("analyze"); p.add_argument("files", nargs="+"); p.add_argument("--frames", type=int, default=5)
    p.add_argument("--json", action="store_true"); p.set_defaults(fn=cmd_analyze)
    p = sub.add_parser("scopes"); p.add_argument("file"); p.add_argument("--at", type=float); p.add_argument("--out", required=True)
    p.set_defaults(fn=cmd_scopes)
    p = sub.add_parser("looks"); p.set_defaults(fn=cmd_looks)
    p = sub.add_parser("lut"); p.add_argument("grade", nargs="?"); p.add_argument("--look", choices=list(LOOKS))
    p.add_argument("--intensity", type=float); p.add_argument("--size", type=int, default=33, choices=(17, 33, 65))
    p.add_argument("--out", required=True); p.set_defaults(fn=cmd_lut)
    p = sub.add_parser("match"); p.add_argument("file"); p.add_argument("--ref", required=True); p.add_argument("--out", required=True)
    p.add_argument("--frames", type=int, default=5); p.add_argument("--intensity", type=float)
    p.add_argument("--size", type=int, default=33, choices=(17, 33, 65)); p.set_defaults(fn=cmd_match)
    p = sub.add_parser("apply"); p.add_argument("file"); p.add_argument("--lut", required=True); p.add_argument("--out", required=True)
    p.add_argument("--split", action="store_true"); p.add_argument("--frame", type=float); p.add_argument("--crf", type=int, default=18)
    p.set_defaults(fn=cmd_apply)
    a = ap.parse_args()
    try:
        sys.exit(a.fn(a))
    except (OSError, ValueError, KeyError) as e:
        print(f"Lỗi: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
