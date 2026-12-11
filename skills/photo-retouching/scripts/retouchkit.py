#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""retouchkit - trợ lý chỉnh ảnh: đo, sửa cơ bản hàng loạt, tách tần số, kiểm chỉnh quá tay.

Lệnh:
  analyze  đo phơi sáng, cháy/ bệt, ám màu, bão hoà, độ nét, nhiễu, da -> gợi ý chỉnh
  fix      cân trắng, phơi sáng, tương phản, vùng tối/ sáng, bão hoà, làm nét; ghi công thức JSON;
           áp cùng công thức cho cả thư mục (--ref / --recipe)
  freqsep  tách tần số: lớp thấp (màu, khối) + lớp cao (kết cấu) để retouch trong phần mềm ảnh
  compare  ghép trước - sau (cạnh nhau hoặc chia đôi)
  check    so trước - sau: mất kết cấu da, bão hoà tăng vọt, cháy thêm, viền sáng do làm nét, lệch khung

Cần: Python 3.8+, Pillow, numpy. Làm việc trên ảnh 8 bit (JPEG/PNG/TIFF 8 bit) - không thay bộ xử lý RAW.
"""
import argparse
import json
import os
import sys

try:
    import numpy as np
    from PIL import Image, ImageFilter, ImageOps, ImageDraw
except ImportError:
    sys.exit("Thiếu thư viện: pip install pillow numpy")

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

EXT = (".jpg", ".jpeg", ".png", ".tif", ".tiff", ".webp")


def die(msg):
    print("LỖI: " + msg, file=sys.stderr)
    sys.exit(2)


def list_images(path):
    if os.path.isdir(path):
        fs = sorted(os.path.join(path, f) for f in os.listdir(path) if f.lower().endswith(EXT))
        if not fs:
            die("Thư mục không có ảnh: " + path)
        return fs
    if not os.path.isfile(path):
        die("Không thấy tệp: " + path)
    return [path]


def load(path, max_side=None):
    try:
        im = Image.open(path)
        im = ImageOps.exif_transpose(im).convert("RGB")
    except Exception as e:
        die("Không mở được %s: %s" % (path, e))
    if max_side and max(im.size) > max_side:
        im.thumbnail((max_side, max_side), Image.LANCZOS)
    return im


def arr(im):
    return np.asarray(im, dtype=np.float32) / 255.0


def to_img(a):
    return Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB")


def to_lin(a):
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


def to_srgb(a):
    a = np.clip(a, 0, None)
    return np.where(a <= 0.0031308, a * 12.92, 1.055 * np.power(a, 1 / 2.4) - 0.055)


def luma(a):
    return a[..., 0] * 0.2126 + a[..., 1] * 0.7152 + a[..., 2] * 0.0722


def blur(a, radius):
    """Làm mờ Gauss từng kênh (qua Pillow)."""
    im = to_img(a) if a.ndim == 3 else Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8), "L")
    out = np.asarray(im.filter(ImageFilter.GaussianBlur(radius)), dtype=np.float32) / 255.0
    return out


def skin_mask(a):
    """Vùng da theo khoảng YCbCr kinh điển - ước lượng, sai với ánh sáng màu và vật màu da."""
    r, g, b = a[..., 0] * 255, a[..., 1] * 255, a[..., 2] * 255
    y = 0.299 * r + 0.587 * g + 0.114 * b
    cb = 128 - 0.168736 * r - 0.331264 * g + 0.5 * b
    cr = 128 + 0.5 * r - 0.418688 * g - 0.081312 * b
    return (cb > 77) & (cb < 127) & (cr > 135) & (cr < 173) & (y > 50) & (y < 240)


def saturation(a):
    mx, mn = a.max(-1), a.min(-1)
    return np.where(mx > 0.02, (mx - mn) / np.maximum(mx, 1e-6), 0)


def hf_energy(a, radius=2.0):
    """Năng lượng tần số cao của kênh sáng (kết cấu, hạt, lỗ chân lông)."""
    y = luma(a)
    return np.abs(y - blur(y, radius))


def measure(a):
    y = luma(a)
    p = np.percentile(y, [1, 50, 99])
    hi = float(((a.max(-1) >= 0.985) & (y > 0.78)).mean() * 100)
    lo = float((a.max(-1) <= 0.015).mean() * 100)
    sat = saturation(a)
    # ám màu: trung bình các điểm gần trung tính ở vùng giữa
    neutral = (sat < 0.18) & (y > 0.2) & (y < 0.85)
    if neutral.mean() > 0.01:
        m = a[neutral].mean(0)
        base = "điểm gần trung tính"
    else:
        m = a.reshape(-1, 3).mean(0)
        base = "toàn ảnh (ít vùng trung tính - kém tin cậy)"
    g = float(m.mean())
    temp = float((m[0] - m[2]) / max(g, 1e-6) * 100)        # + ấm, - lạnh
    tint = float((m[1] - (m[0] + m[2]) / 2) / max(g, 1e-6) * 100)  # + xanh lục, - tím
    hf = hf_energy(a, 1.2)
    sharp = float(np.percentile(hf, 99) * 100)
    flat = hf[blur(hf, 6) < np.percentile(blur(hf, 6), 20)]
    noise = float(np.median(flat) * 100 * 1.4826) if flat.size else 0.0
    out = {"p1": float(p[0]), "p50": float(p[1]), "p99": float(p[2]), "clip_hi": hi, "clip_lo": lo,
           "sat": float(sat.mean()), "temp": temp, "tint": tint, "cast_base": base,
           "sharp": sharp, "noise": noise}
    sk = skin_mask(a)
    out["skin_pct"] = float(sk.mean() * 100)
    if sk.mean() > 0.02:
        s = a[sk]
        out["skin_luma"] = float(luma(s).mean())
        out["skin_sat"] = float(saturation(s).mean())
        out["skin_rg"] = float((s[:, 0] / np.maximum(s[:, 1], 1e-3)).mean())
        out["skin_gb"] = float((s[:, 1] / np.maximum(s[:, 2], 1e-3)).mean())
    return out


def advice(m):
    tips = []
    if m["clip_hi"] > 1.0:
        tips.append(("CẢNH", "cháy sáng %.1f%% điểm ảnh - kéo highlights xuống; nếu là JPEG thì chi tiết đã mất" % m["clip_hi"]))
    if m["clip_lo"] > 3.0:
        tips.append(("CẢNH", "bệt tối %.1f%% - nâng shadows/ blacks, coi chừng nhiễu" % m["clip_lo"]))
    if m["p50"] < 0.28:
        tips.append(("CẢNH", "ảnh tối (trung vị %.2f) - thử +%.1f EV" % (m["p50"], min(2.0, np.log2(0.42 / max(m["p50"], 0.02))))))
    elif m["p50"] > 0.68:
        tips.append(("GHI", "ảnh sáng (trung vị %.2f) - đúng ý high-key thì giữ, không thì giảm phơi sáng" % m["p50"]))
    if m["p99"] - m["p1"] < 0.55:
        tips.append(("CẢNH", "tương phản thấp (dải %.2f) - đặt lại điểm đen/ trắng" % (m["p99"] - m["p1"])))
    if abs(m["temp"]) > 6:
        tips.append(("CẢNH", "ám %s (%+.0f) theo %s - cân trắng lại" % ("ấm/ vàng cam" if m["temp"] > 0 else "lạnh/ xanh dương", m["temp"], m["cast_base"])))
    if abs(m["tint"]) > 4:
        tips.append(("CẢNH", "ám %s (%+.0f) - chỉnh tint" % ("xanh lục" if m["tint"] > 0 else "tím hồng", m["tint"])))
    if m["sat"] > 0.55:
        tips.append(("CẢNH", "bão hoà cao (%.2f) - kiểm màu da và vùng màu bệt" % m["sat"]))
    if m["sharp"] < 3.0:
        tips.append(("CẢNH", "mềm/ thiếu nét (%.1f) - kiểm ở 100%%; làm nét không cứu được ảnh mất nét" % m["sharp"]))
    if m["noise"] > 1.2:
        tips.append(("GHI", "nhiễu thấy rõ (%.1f) - khử nhiễu trước khi làm nét" % m["noise"]))
    if "skin_rg" in m:
        if m["skin_rg"] > 1.75:
            tips.append(("CẢNH", "da ngả đỏ/ cam (R/G %.2f) - giảm bão hoà đỏ cam hoặc cân trắng" % m["skin_rg"]))
        elif m["skin_rg"] < 1.12:
            tips.append(("CẢNH", "da xám/ xanh (R/G %.2f) - thiếu ấm" % m["skin_rg"]))
        if m["skin_luma"] > 0.82:
            tips.append(("CẢNH", "da quá sáng (%.2f) - dễ mất khối" % m["skin_luma"]))
    if not tips:
        tips.append(("ĐẠT", "không thấy vấn đề kỹ thuật rõ - phần còn lại là thẩm mỹ"))
    return tips


def cmd_analyze(args):
    files = list_images(args.input)
    rows = []
    for f in files:
        m = measure(arr(load(f, 1600)))
        m["file"] = os.path.basename(f)
        rows.append(m)
        print("\n%s" % m["file"])
        print("  sáng: p1 %.2f | trung vị %.2f | p99 %.2f   cháy %.1f%%  bệt %.1f%%" % (m["p1"], m["p50"], m["p99"], m["clip_hi"], m["clip_lo"]))
        print("  màu: nhiệt %+.0f  tint %+.0f  bão hoà %.2f   nét %.1f  nhiễu %.1f" % (m["temp"], m["tint"], m["sat"], m["sharp"], m["noise"]))
        if "skin_rg" in m:
            print("  da (~%.0f%% ảnh): sáng %.2f  bão hoà %.2f  R/G %.2f  G/B %.2f" % (m["skin_pct"], m["skin_luma"], m["skin_sat"], m["skin_rg"], m["skin_gb"]))
        for lv, t in advice(m):
            print("  [%-4s] %s" % (lv, t))
    if len(rows) > 1:
        ev = [np.log2(max(r["p50"], 0.02)) for r in rows]
        tp = [r["temp"] for r in rows]
        print("\nĐộ đồng đều cả bộ (%d ảnh): sáng lệch tối đa %.1f EV, nhiệt màu lệch tối đa %.0f" % (len(rows), max(ev) - min(ev), max(tp) - min(tp)))
        if max(ev) - min(ev) > 0.7 or max(tp) - min(tp) > 10:
            print("  [CẢNH] bộ ảnh chưa đều - chỉnh một tấm chuẩn rồi đồng bộ (fix --ref)")
    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump(rows, fh, ensure_ascii=False, indent=1)
        print("\nĐã ghi " + args.json)


# ---------- fix ----------

RECIPE_KEYS = ("wb", "exposure", "black", "white", "contrast", "shadows", "highlights", "saturation", "vibrance", "sharpen")


def auto_recipe(a):
    m = measure(a)
    rec = {}
    lin = to_lin(a)
    y = luma(a)
    sat = saturation(a)
    neutral = (sat < 0.18) & (y > 0.2) & (y < 0.85)
    if neutral.mean() > 0.01:
        mean = lin[neutral].mean(0)
        gains = mean.mean() / np.maximum(mean, 1e-4)
        gains = 1 + (gains - 1) * 0.8          # không khử sạch: giữ chút không khí
        rec["wb"] = [round(float(np.clip(g, 0.6, 1.6)), 4) for g in gains]
    elif abs(m["temp"]) > 12 or abs(m["tint"]) > 8:
        # không có vùng trung tính: giả định "thế giới xám", chỉ khử một nửa vì dễ sai với ảnh có màu chủ đạo
        mean = lin.reshape(-1, 3).mean(0)
        gains = 1 + (mean.mean() / np.maximum(mean, 1e-4) - 1) * 0.5
        rec["wb"] = [round(float(np.clip(g, 0.7, 1.4)), 4) for g in gains]
        rec["_ghi_chu"] = "cân trắng theo trung bình toàn ảnh (không có vùng trung tính) - nên dùng --wb-point"
    ev = float(np.clip(np.log2(0.45 / max(m["p50"], 0.03)) * 0.6, -1.0, 1.5))
    if abs(ev) > 0.1:
        rec["exposure"] = round(ev, 2)
    rec["black"] = round(float(min(m["p1"], 0.08)) * 0.8, 3)
    rec["white"] = round(float(max(m["p99"], 0.9)), 3)
    return rec


def apply_recipe(a, rec):
    lin = to_lin(a)
    if rec.get("wb"):
        lin = lin * np.array(rec["wb"], dtype=np.float32)
    if rec.get("exposure"):
        lin = lin * (2.0 ** float(rec["exposure"]))
        # nén vùng sáng mềm thay vì cắt cụt
        lin = np.where(lin > 0.8, 0.8 + (1 - np.exp(-(lin - 0.8) / 0.2)) * 0.2, lin)
    a = to_srgb(lin)
    b, w = float(rec.get("black", 0)), float(rec.get("white", 1))
    if b > 0 or w < 1:
        a = (a - b) / max(w - b, 0.05)
    a = np.clip(a, 0, 1)
    sh, hl = float(rec.get("shadows", 0)), float(rec.get("highlights", 0))
    if sh or hl:
        y = luma(a)
        base = blur(y, max(a.shape[0], a.shape[1]) / 60.0)
        delta = sh * 0.35 * np.clip(1 - base * 2.2, 0, 1) - hl * 0.35 * np.clip(base * 2.2 - 1.2, 0, 1)
        a = np.clip(a + delta[..., None] * (0.4 + a), 0, 1)
    c = float(rec.get("contrast", 0))
    if c:
        k = 1 + c
        a = np.clip(0.5 + (a - 0.5) * k * (1 - 0.25 * np.abs(a - 0.5) * abs(c)), 0, 1)
    s, v = float(rec.get("saturation", 0)), float(rec.get("vibrance", 0))
    if s or v:
        y = luma(a)[..., None]
        cur = saturation(a)[..., None]
        skin = skin_mask(a)[..., None].astype(np.float32)
        amt = s + v * (1 - cur) * (1 - 0.6 * skin)   # vibrance: ưu tiên màu nhạt, nương màu da
        a = np.clip(y + (a - y) * (1 + amt), 0, 1)
    sp = float(rec.get("sharpen", 0))
    if sp:
        det = a - blur(a, 1.0)
        edge = np.clip(np.abs(luma(det)) * 40, 0, 1)[..., None]   # bỏ qua vùng phẳng (nhiễu, da)
        a = np.clip(a + det * sp * edge, 0, 1)
    return a


def cmd_fix(args):
    files = list_images(args.input)
    rec = {}
    if args.recipe:
        try:
            rec = json.load(open(args.recipe, encoding="utf-8"))
        except Exception as e:
            die("Không đọc được công thức: %s" % e)
        bad = [k for k in rec if k not in RECIPE_KEYS and not k.startswith("_")]
        if bad:
            die("Khoá lạ trong công thức: " + ", ".join(bad))
    ref = None
    if args.ref:
        ref = arr(load(args.ref, 1600))
    for k in ("exposure", "contrast", "shadows", "highlights", "saturation", "vibrance", "sharpen"):
        v = getattr(args, k)
        if v is not None:
            rec[k] = v
    if args.wb_point:
        try:
            x, y, src = args.wb_point.split(",") + [None] * (3 - len(args.wb_point.split(",")))
            pim = arr(load(src or args.ref or files[0]))
            h, w = pim.shape[:2]
            px, py = int(float(x) * w), int(float(y) * h)
            patch = to_lin(pim[max(0, py - 8):py + 9, max(0, px - 8):px + 9]).reshape(-1, 3).mean(0)
            rec["wb"] = [round(float(patch.mean() / max(c, 1e-4)), 4) for c in patch]
        except Exception as e:
            die("--wb-point cần dạng x,y theo tỉ lệ 0-1 (vd 0.5,0.4): %s" % e)
    out = args.out
    many = len(files) > 1
    if many:
        os.makedirs(out, exist_ok=True)
    elif os.path.dirname(out):
        os.makedirs(os.path.dirname(out), exist_ok=True)
    shared = None
    if args.auto and (ref is not None or args.sync):
        shared = auto_recipe(ref if ref is not None else arr(load(files[0], 1600)))
    for f in files:
        im = load(f)
        a = arr(im)
        r = dict(rec)
        if args.auto:
            base = shared if shared is not None else auto_recipe(arr(load(f, 1600)))
            r = dict(base, **rec)
        if not r:
            die("Chưa có gì để làm: thêm --auto, --recipe hoặc một tham số chỉnh")
        res = to_img(apply_recipe(a, r))
        dst = os.path.join(out, os.path.splitext(os.path.basename(f))[0] + ".jpg") if many else out
        if os.path.abspath(dst) == os.path.abspath(f):
            die("Không ghi đè ảnh gốc: chọn --out khác")
        kw = {"quality": args.quality, "subsampling": 0} if dst.lower().endswith((".jpg", ".jpeg")) else {}
        icc = Image.open(f).info.get("icc_profile")
        if icc:
            kw["icc_profile"] = icc
        res.save(dst, **kw)
        r["_nguon"] = os.path.basename(f)
        with open(os.path.splitext(dst)[0] + ".recipe.json", "w", encoding="utf-8") as fh:
            json.dump(r, fh, ensure_ascii=False, indent=1)
        show = ", ".join("%s=%s" % (k, r[k]) for k in RECIPE_KEYS if k in r)
        print("%s -> %s  (%s)" % (os.path.basename(f), dst, show))
    print("Xong %d ảnh. Công thức ghi cạnh từng ảnh (.recipe.json) - ảnh gốc không đổi." % len(files))


# ---------- freqsep ----------

def cmd_freqsep(args):
    im = load(args.input)
    a = arr(im)
    low = blur(a, args.radius)
    high = a - low + 0.5
    os.makedirs(args.out_dir, exist_ok=True)
    stem = os.path.splitext(os.path.basename(args.input))[0]
    p_low = os.path.join(args.out_dir, stem + "_low.png")
    p_high = os.path.join(args.out_dir, stem + "_high.png")
    to_img(low).save(p_low)
    to_img(high).save(p_high)
    err = float(np.abs((np.asarray(Image.open(p_low), dtype=np.float32) + np.asarray(Image.open(p_high), dtype=np.float32) - 127.5) / 255.0 - a).max())
    lost = float(((high < 0) | (high > 1)).mean() * 100)
    print("Lớp thấp (màu, khối): " + p_low)
    print("Lớp cao (kết cấu):   " + p_high)
    print("Ghép lại: đặt lớp cao lên trên lớp thấp, chế độ hoà trộn Linear Light, độ mờ 100%.")
    print("Bán kính %.1f px | sai số ghép lại tối đa %.3f | %.2f%% điểm lớp cao bị cắt (8 bit)" % (args.radius, err, lost))
    if lost > 0.5:
        print("[CẢNH] bán kính lớn làm lớp cao vượt dải 8 bit - giảm bán kính hoặc tách trong phần mềm ở 16 bit")
    print("Chọn bán kính: vừa đủ để lỗ chân lông biến mất trên lớp thấp (thường 4-10 px với chân dung ~4000 px cạnh dài).")


# ---------- compare ----------

def cmd_compare(args):
    a, b = load(args.before, 2400), load(args.after, 2400)
    if b.size != a.size:
        b = b.resize(a.size, Image.LANCZOS)
    w, h = a.size
    if args.mode == "split":
        out = a.copy()
        out.paste(b.crop((w // 2, 0, w, h)), (w // 2, 0))
        d = ImageDraw.Draw(out)
        d.line([(w // 2, 0), (w // 2, h)], fill=(255, 255, 255), width=max(2, w // 600))
    else:
        gap = max(8, w // 150)
        out = Image.new("RGB", (w * 2 + gap, h), (24, 24, 24))
        out.paste(a, (0, 0))
        out.paste(b, (w + gap, 0))
    out.save(args.out, quality=92)
    print("Trước | Sau -> %s (%dx%d)" % (args.out, out.size[0], out.size[1]))


# ---------- check ----------

def cmd_check(args):
    A, B = load(args.before, 2000), load(args.after, 2000)
    issues = []
    ra, rb = A.size[0] / A.size[1], B.size[0] / B.size[1]
    cropped = abs(ra - rb) > 0.01
    if cropped:
        issues.append(("GHI", "K01", "tỉ lệ khung khác nhau (%.2f -> %.2f): ảnh đã cắt, các phép so theo vùng kém chính xác" % (ra, rb)))
    if B.size != A.size:
        B = B.resize(A.size, Image.LANCZOS)
    a, b = arr(A), arr(B)
    ma, mb = measure(a), measure(b)
    sk = skin_mask(a) & skin_mask(b)
    if sk.mean() > 0.02 and not cropped:
        ha, hb = hf_energy(a, 2.0), hf_energy(b, 2.0)
        keep = float(hb[sk].mean() / max(ha[sk].mean(), 1e-6))
        lv = "LỖI" if keep < 0.35 else "CẢNH" if keep < 0.6 else "ĐẠT"
        issues.append((lv, "R01", "kết cấu da còn %.0f%% so với gốc%s" % (keep * 100, " - da nhựa/ sáp: giảm làm mịn, trả lại lỗ chân lông" if lv != "ĐẠT" else "")))
        ya, yb = luma(a)[sk], luma(b)[sk]
        flat = float(yb.std() / max(ya.std(), 1e-6))
        if flat < 0.6:
            issues.append(("CẢNH", "R02", "khối sáng tối trên da còn %.0f%% - mặt bị phẳng: bớt dodge & burn san bằng" % (flat * 100)))
        dsk = mb.get("skin_luma", 0) - ma.get("skin_luma", 0)
        if dsk > 0.12:
            issues.append(("CẢNH", "R03", "da sáng lên %.2f - kiểm có bị \"trắng hoá\" quá mức không" % dsk))
        if "skin_rg" in mb and "skin_rg" in ma and abs(mb["skin_rg"] - ma["skin_rg"]) > 0.25:
            issues.append(("CẢNH", "R04", "tông da đổi nhiều (R/G %.2f -> %.2f) - so với ảnh tham chiếu/ người thật" % (ma["skin_rg"], mb["skin_rg"])))
    elif not cropped:
        issues.append(("GHI", "R00", "không đủ vùng da để kiểm kết cấu (hoặc không phải ảnh người)"))
    if mb["sat"] > ma["sat"] * 1.35 and mb["sat"] - ma["sat"] > 0.06:
        issues.append(("CẢNH", "C01", "bão hoà tăng %.0f%% (%.2f -> %.2f)" % ((mb["sat"] / max(ma["sat"], 1e-6) - 1) * 100, ma["sat"], mb["sat"])))
    if mb["clip_hi"] > ma["clip_hi"] + 0.5:
        issues.append(("LỖI", "C02", "cháy sáng tăng %.1f%% -> %.1f%% - chỉnh làm mất chi tiết vùng sáng" % (ma["clip_hi"], mb["clip_hi"])))
    if mb["clip_lo"] > ma["clip_lo"] + 2.0:
        issues.append(("CẢNH", "C03", "bệt tối tăng %.1f%% -> %.1f%%" % (ma["clip_lo"], mb["clip_lo"])))
    if not cropped:
        # viền sáng: tại cạnh mạnh, bản sau vượt quá khoảng sáng cục bộ của bản trước
        ya, yb = luma(a), luma(b)
        ima = Image.fromarray((ya * 255).astype(np.uint8))
        mx = np.asarray(ima.filter(ImageFilter.MaxFilter(7)), dtype=np.float32) / 255
        mn = np.asarray(ima.filter(ImageFilter.MinFilter(7)), dtype=np.float32) / 255
        edges = (mx - mn) > 0.25
        if edges.mean() > 0.002:
            gain = float(np.median(yb[edges] / np.maximum(ya[edges], 0.05)))
            over = np.clip(yb - mx * max(gain, 1.0) - 0.04, 0, 1) + np.clip(mn * min(gain, 1.0) - yb - 0.04, 0, 1)
            halo = float((over[edges] > 0).mean() * 100)
            if halo > 8:
                issues.append(("CẢNH", "S01", "viền sáng/ tối quanh %.0f%% cạnh tương phản - làm nét hoặc clarity quá tay" % halo))
        if mb["noise"] > ma["noise"] * 1.8 and mb["noise"] > 1.0:
            issues.append(("CẢNH", "S02", "nhiễu tăng (%.1f -> %.1f) - nâng vùng tối hoặc làm nét đã kéo nhiễu lên" % (ma["noise"], mb["noise"])))
        diff = np.abs(blur(a, 3) - blur(b, 3)).max(-1)
        big = float((diff > 0.25).mean() * 100)
        if big > 3:
            issues.append(("GHI", "G01", "%.1f%% diện tích đổi lớn (xoá vật, ghép, đổi nền hoặc bóp hình) - cần nêu rõ nếu là ảnh báo chí/ sản phẩm/ bất động sản" % big))
    order = {"LỖI": 0, "CẢNH": 1, "GHI": 2, "ĐẠT": 3}
    issues.sort(key=lambda t: order[t[0]])
    for lv, code, msg in issues:
        print("[%-4s] %s %s" % (lv, code, msg))
    ne = sum(1 for i in issues if i[0] == "LỖI")
    nw = sum(1 for i in issues if i[0] == "CẢNH")
    print("%d lỗi, %d cảnh báo. Đây là phép đo thô - quyết định cuối là mắt người ở 100%% và ở cỡ xem thật." % (ne, nw))
    sys.exit(1 if ne else 0)


def main():
    ap = argparse.ArgumentParser(description="Trợ lý chỉnh ảnh: đo, sửa cơ bản, tách tần số, kiểm chỉnh quá tay")
    sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("analyze", help="đo và gợi ý")
    p.add_argument("input")
    p.add_argument("--json")
    p.set_defaults(fn=cmd_analyze)
    p = sub.add_parser("fix", help="sửa cơ bản, áp công thức cho một ảnh hoặc thư mục")
    p.add_argument("input")
    p.add_argument("--out", required=True, help="tệp ra (một ảnh) hoặc thư mục ra (nhiều ảnh)")
    p.add_argument("--auto", action="store_true", help="tự cân trắng + phơi sáng + điểm đen/ trắng (dè dặt)")
    p.add_argument("--sync", action="store_true", help="với --auto: tính trên ảnh đầu, áp chung cho cả thư mục")
    p.add_argument("--ref", help="với --auto: tính trên ảnh chuẩn này, áp chung")
    p.add_argument("--recipe", help="công thức JSON đã lưu")
    p.add_argument("--wb-point", help="x,y[,tệp] theo tỉ lệ 0-1: điểm lẽ ra trung tính (thẻ xám, áo trắng)")
    p.add_argument("--exposure", type=float, help="EV, vd 0.5")
    p.add_argument("--contrast", type=float, help="-0.5..0.5")
    p.add_argument("--shadows", type=float, help="-1..1 (dương = nâng)")
    p.add_argument("--highlights", type=float, help="-1..1 (dương = kéo xuống)")
    p.add_argument("--saturation", type=float, help="-1..1")
    p.add_argument("--vibrance", type=float, help="-1..1, nương màu da")
    p.add_argument("--sharpen", type=float, help="0..2, chỉ ở cạnh")
    p.add_argument("--quality", type=int, default=92)
    p.set_defaults(fn=cmd_fix)
    p = sub.add_parser("freqsep", help="tách tần số thành hai lớp PNG")
    p.add_argument("input")
    p.add_argument("--radius", type=float, default=6.0)
    p.add_argument("--out-dir", default="freqsep")
    p.set_defaults(fn=cmd_freqsep)
    p = sub.add_parser("compare", help="ghép trước - sau")
    p.add_argument("before")
    p.add_argument("after")
    p.add_argument("--out", default="truoc-sau.jpg")
    p.add_argument("--mode", choices=("side", "split"), default="side")
    p.set_defaults(fn=cmd_compare)
    p = sub.add_parser("check", help="so trước - sau tìm dấu hiệu chỉnh quá tay")
    p.add_argument("before")
    p.add_argument("after")
    p.set_defaults(fn=cmd_check)
    args = ap.parse_args()
    if not args.cmd:
        ap.print_help()
        sys.exit(2)
    args.fn(args)


if __name__ == "__main__":
    main()
