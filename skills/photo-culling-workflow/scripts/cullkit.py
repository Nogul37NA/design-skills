#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""cullkit.py - chọn lọc và xử lý ảnh hàng loạt sau buổi chụp: quét độ nét/ phơi sáng/ ảnh gần trùng, bảng chọn,
đổi tên theo mẫu, chép ảnh đã chọn (kèm RAW và sidecar), xuất nhiều cỡ theo mục đích.
Cần Pillow: py -m pip install pillow. KHÔNG bao giờ xoá ảnh; đổi tên có nhật ký để hoàn tác.

  py cullkit.py scan ANH/ --out cull.csv [--sheet sheet.html] [--dup 10]
        # mỗi ảnh: độ nét, sáng, cháy/ bệt, EXIF, nhóm ảnh gần trùng, gợi ý keep / alt / review
  py cullkit.py pick cull.csv --to chon/ [--min-rating 3 | --suggest keep] [--move]
        # chép ảnh được chọn (cột rating do người điền, hoặc theo gợi ý) kèm RAW/ XMP cùng tên
  py cullkit.py rename ANH/ --pattern "{date}_{shoot}_{seq:04d}" --shoot cuoi-an-binh [--apply]
        # mặc định chỉ xem trước; --apply mới đổi, ghi rename-log.csv. Hoàn tác: rename --undo rename-log.csv
  py cullkit.py export chon/ --preset web --out giao/web [--watermark "© Ten"] [--copyright "© 2026 Ten"] [--fit crop|pad]
        # preset: web, social-45, social-11, story, print, thumb. Luôn bỏ toạ độ GPS.
  py cullkit.py meta ANH/                                  # thống kê máy, ống kính, ISO, ảnh có GPS

Độ nét là số đo tương đối trong cùng một buổi chụp; máy không biết biểu cảm, nhắm mắt hay khoảnh khắc.
"""
import argparse
import base64
import csv
import datetime as dt
import html
import io
import os
import pathlib
import shutil
import statistics
import sys

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

try:
    from PIL import Image, ImageCms, ImageDraw, ImageFilter, ImageFont, ImageOps, ImageStat
except ImportError:
    print("Cần Pillow: py -m pip install pillow")
    sys.exit(1)

IMG = {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".webp"}
RAW = {".cr2", ".cr3", ".nef", ".arw", ".dng", ".raf", ".orf", ".rw2", ".pef", ".srw"}
SIDE = {".xmp", ".dop", ".pp3"}
PRESETS = {
    "web": dict(long=2048, q=85, box=None, desc="web/ gửi khách xem: cạnh dài 2048 px, sRGB"),
    "social-45": dict(long=None, q=88, box=(1080, 1350), desc="bảng tin dọc 4:5, 1080x1350"),
    "social-11": dict(long=None, q=88, box=(1080, 1080), desc="vuông 1:1, 1080x1080"),
    "story": dict(long=None, q=88, box=(1080, 1920), desc="story/ reels 9:16, 1080x1920"),
    "print": dict(long=None, q=95, box=None, desc="in: giữ nguyên cỡ và hồ sơ màu, JPEG chất lượng 95"),
    "thumb": dict(long=400, q=75, box=None, desc="ảnh thu nhỏ 400 px"),
}


def images_in(folder):
    p = pathlib.Path(folder)
    if not p.is_dir():
        raise OSError(f"không có thư mục: {folder}")
    return sorted(f for f in p.iterdir() if f.is_file() and f.suffix.lower() in IMG)


def num(x):
    """EXIF rational: IFDRational, số, hoặc cặp (tử, mẫu)."""
    if isinstance(x, tuple) and len(x) == 2:
        return x[0] / x[1] if x[1] else 0.0
    return float(x)


def exif_of(im):
    out = dict(datetime="", camera="", lens="", iso="", shutter="", fnumber="", focal="", gps=False)
    try:
        ex = im.getexif()
    except Exception:
        return out
    if not ex:
        return out
    sub = ex.get_ifd(0x8769) or {}
    out["datetime"] = str(sub.get(0x9003) or ex.get(0x0132) or "")
    out["camera"] = " ".join(str(x).strip() for x in (ex.get(0x010F, ""), ex.get(0x0110, "")) if x).strip()
    out["lens"] = str(sub.get(0xA434, "") or "")
    out["iso"] = str(sub.get(0x8827, "") or "")
    t = sub.get(0x829A)
    if t:
        t = num(t)
        out["shutter"] = f"1/{round(1 / t)}" if 0 < t < 1 else f"{t:g}s"
    f = sub.get(0x829D)
    out["fnumber"] = f"f/{num(f):g}" if f else ""
    fl = sub.get(0x920A)
    out["focal"] = f"{num(fl):g}mm" if fl else ""
    try:
        out["gps"] = bool(ex.get_ifd(0x8825))
    except Exception:
        out["gps"] = False
    return out


def parse_dt(s):
    for fmt in ("%Y:%m:%d %H:%M:%S", "%Y-%m-%d %H:%M:%S"):
        try:
            return dt.datetime.strptime(s[:19], fmt)
        except ValueError:
            pass
    return None


def measure(path):
    with Image.open(path) as im0:
        ex = exif_of(im0)
        im = ImageOps.exif_transpose(im0).convert("RGB")
    w, h = im.size
    g = im.convert("L")
    g.thumbnail((1024, 1024), Image.LANCZOS)
    lap = g.filter(ImageFilter.Kernel((3, 3), (0, 1, 0, 1, -4, 1, 0, 1, 0), scale=1, offset=128))
    sharp = ImageStat.Stat(lap).var[0]
    hist = g.histogram()
    n = sum(hist)
    bright = sum(i * c for i, c in enumerate(hist)) / n
    hi, lo = sum(hist[250:]) / n * 100, sum(hist[:6]) / n * 100
    d = g.resize((9, 8), Image.LANCZOS)
    px = list(d.getdata())
    bits = 0
    for r in range(8):
        for c in range(8):
            bits = (bits << 1) | (px[r * 9 + c] > px[r * 9 + c + 1])
    thumb = im.copy()
    thumb.thumbnail((260, 260), Image.LANCZOS)
    return dict(w=w, h=h, sharp=sharp, bright=bright, clip_hi=hi, clip_lo=lo, hash=bits, thumb=thumb, **ex)


def cmd_scan(a):
    files = images_in(a.folder)
    raws = [f for f in pathlib.Path(a.folder).iterdir() if f.suffix.lower() in RAW]
    if not files:
        print(f"Không có ảnh JPEG/ PNG/ TIFF/ WebP trong {a.folder}." + (f" Có {len(raws)} tệp RAW: Pillow không đọc RAW - xuất JPEG xem trước từ phần mềm RAW rồi quét." if raws else ""))
        return 1
    rows = []
    for f in files:
        try:
            m = measure(f)
        except Exception as e:
            print(f"  bỏ qua {f.name}: {e}")
            continue
        m["file"] = f.name
        m["t"] = parse_dt(m["datetime"])
        rows.append(m)
    if not rows:
        print("Không đọc được ảnh nào.")
        return 1
    rows.sort(key=lambda r: (r["t"] or dt.datetime.min, r["file"]))
    gid, prev = 0, None
    for r in rows:
        near = prev is not None and bin(r["hash"] ^ prev["hash"]).count("1") <= a.dup
        if near and r["t"] and prev["t"] and abs((r["t"] - prev["t"]).total_seconds()) > a.window:
            near = False
        if not near:
            gid += 1
        r["group"] = gid
        prev = r
    med = statistics.median(r["sharp"] for r in rows)
    groups = {}
    for r in rows:
        groups.setdefault(r["group"], []).append(r)
    for g in groups.values():
        best = max(g, key=lambda r: r["sharp"])
        for r in g:
            flags = []
            if r["sharp"] < med * a.blur:
                flags.append("mềm/ nhoè")
            if r["bright"] < 55:
                flags.append("tối")
            elif r["bright"] > 200:
                flags.append("sáng gắt")
            if r["clip_hi"] > 5:
                flags.append(f"cháy {r['clip_hi']:.0f}%")
            if r["clip_lo"] > 15:
                flags.append(f"bệt {r['clip_lo']:.0f}%")
            r["flags"] = ", ".join(flags)
            if len(g) > 1 and r is not best:
                r["suggest"] = "alt"
            elif flags:
                r["suggest"] = "review"
            else:
                r["suggest"] = "keep"
    cols = ["file", "group", "suggest", "rating", "flags", "sharp", "bright", "clip_hi", "clip_lo", "datetime", "camera",
            "lens", "iso", "shutter", "fnumber", "focal", "w", "h", "gps", "note"]
    with open(a.out, "w", newline="", encoding="utf-8-sig") as fh:
        wr = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        wr.writeheader()
        for r in rows:
            wr.writerow({**r, "rating": "", "note": "", "sharp": f"{r['sharp']:.0f}", "bright": f"{r['bright']:.0f}",
                         "clip_hi": f"{r['clip_hi']:.1f}", "clip_lo": f"{r['clip_lo']:.1f}", "gps": "có" if r["gps"] else ""})
    n = {k: sum(r["suggest"] == k for r in rows) for k in ("keep", "alt", "review")}
    multi = sum(1 for g in groups.values() if len(g) > 1)
    print(f"{len(rows)} ảnh, {len(groups)} nhóm ({multi} nhóm có ảnh gần trùng). Gợi ý: giữ {n['keep']}, bản phụ {n['alt']}, cần xem {n['review']}.")
    print(f"Độ nét trung vị {med:.0f}; dưới {a.blur:.0%} trung vị bị đánh dấu mềm/ nhoè.")
    gps = sum(r["gps"] for r in rows)
    if gps:
        print(f"LƯU Ý: {gps} ảnh có toạ độ GPS trong EXIF - lệnh export tự bỏ; đừng gửi tệp gốc ra ngoài nếu vị trí là riêng tư.")
    if raws:
        print(f"Có {len(raws)} tệp RAW cùng thư mục: pick và rename sẽ mang theo RAW/ sidecar cùng tên.")
    print(f"Ghi {a.out}. Điền cột rating (1-5) cho ảnh chọn, rồi: pick {a.out} --to chon --min-rating 3")
    if a.sheet:
        write_sheet(a.sheet, rows, groups)
        print(f"Bảng chọn -> {a.sheet}")
    return 0


def write_sheet(path, rows, groups):
    def b64(im):
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=70)
        return base64.b64encode(buf.getvalue()).decode()
    color = {"keep": "#1f7a4d", "alt": "#8a8a8a", "review": "#b4541e"}
    label = {"keep": "GIỮ", "alt": "BẢN PHỤ", "review": "XEM LẠI"}
    parts = []
    for gid, g in groups.items():
        cards = "".join(
            f'<figure class="{r["suggest"]}"><img src="data:image/jpeg;base64,{b64(r["thumb"])}" alt="{html.escape(r["file"])}">'
            f'<figcaption><b>{html.escape(r["file"])}</b><span style="color:{color[r["suggest"]]}">{label[r["suggest"]]}</span>'
            f'<small>nét {r["sharp"]:.0f} · sáng {r["bright"]:.0f}{" · " + html.escape(r["flags"]) if r["flags"] else ""}</small>'
            f'<small>{html.escape(" ".join(x for x in (r["shutter"], r["fnumber"], "ISO " + r["iso"] if r["iso"] else "", r["focal"]) if x))}</small>'
            f'</figcaption></figure>' for r in g)
        parts.append(f'<section><h2>Nhóm {gid}{" · " + str(len(g)) + " ảnh gần trùng" if len(g) > 1 else ""}</h2><div class="g">{cards}</div></section>')
    doc = f"""<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Bảng chọn ảnh</title><style>
body{{font:14px/1.45 system-ui,Segoe UI,Arial,sans-serif;margin:24px;background:#f4f3ef;color:#1d1d1b}}
h1{{font-size:20px;margin:0 0 4px}}p{{margin:0 0 20px;color:#555}}h2{{font-size:13px;font-weight:600;margin:18px 0 8px;color:#444}}
.g{{display:flex;flex-wrap:wrap;gap:12px}}figure{{margin:0;background:#fff;border:1px solid #dcd9d0;border-radius:6px;padding:8px;width:276px}}
figure.alt{{opacity:.6}}img{{display:block;margin:0 auto;max-width:260px;max-height:260px}}
figcaption{{display:grid;gap:2px;margin-top:6px}}figcaption span{{font-weight:700;font-size:12px;letter-spacing:.04em}}small{{color:#666}}
</style><h1>Bảng chọn ảnh · {len(rows)} ảnh · {len(groups)} nhóm</h1>
<p>Gợi ý của máy dựa trên độ nét và phơi sáng. Biểu cảm, nhắm mắt, khoảnh khắc: người quyết định.</p>{''.join(parts)}</html>"""
    pathlib.Path(path).write_text(doc, encoding="utf-8")


_DIR_CACHE = {}


def companions(f):
    """Tệp RAW và sidecar cùng tên với ảnh f (so tên không phân biệt hoa thường)."""
    key = str(f.parent)
    if key not in _DIR_CACHE:
        _DIR_CACHE[key] = [p for p in f.parent.iterdir() if p.is_file()]
    out = []
    for p in _DIR_CACHE[key]:
        if p.name == f.name:
            continue
        if p.stem.lower() == f.stem.lower() and p.suffix.lower() in RAW | SIDE:
            out.append(p)
        elif p.name.lower() == f.name.lower() + ".xmp":
            out.append(p)
    return out


def cmd_pick(a):
    base = pathlib.Path(a.csv).resolve().parent
    src = pathlib.Path(a.source) if a.source else base
    with open(a.csv, encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.DictReader(fh))
    if a.suggest:
        chosen = [r for r in rows if r.get("suggest") == a.suggest]
    else:
        chosen = []
        for r in rows:
            try:
                if int(r.get("rating") or 0) >= a.min_rating:
                    chosen.append(r)
            except ValueError:
                pass
    if not chosen:
        print("Không có ảnh nào được chọn. Điền cột rating trong CSV (1-5) hoặc dùng --suggest keep.")
        return 1
    dest = pathlib.Path(a.to)
    dest.mkdir(parents=True, exist_ok=True)
    n = extra = miss = 0
    for r in chosen:
        f = src / r["file"]
        if not f.is_file():
            miss += 1
            continue
        for p in [f] + companions(f):
            target = dest / p.name
            if target.exists():
                continue
            (shutil.move if a.move else shutil.copy2)(str(p), str(target))
            extra += p != f
        n += 1
    print(f"{'Chuyển' if a.move else 'Chép'} {n} ảnh (+{extra} tệp RAW/ sidecar) vào {dest}" + (f"; {miss} tệp không tìm thấy trong {src}" if miss else ""))
    return 0


def cmd_rename(a):
    if a.undo:
        with open(a.undo, encoding="utf-8-sig", newline="") as fh:
            rows = list(csv.DictReader(fh))
        done = 0
        for r in reversed(rows):
            new, old = pathlib.Path(r["new"]), pathlib.Path(r["old"])
            if new.is_file() and not old.exists():
                new.rename(old)
                done += 1
        print(f"Hoàn tác {done}/{len(rows)} tệp.")
        return 0
    files = images_in(a.folder)
    items = []
    for f in files:
        try:
            with Image.open(f) as im:
                t = parse_dt(exif_of(im)["datetime"])
        except Exception:
            t = None
        items.append((t or dt.datetime.fromtimestamp(f.stat().st_mtime), t is not None, f))
    items.sort(key=lambda x: (x[0], x[2].name))
    plan, seen = [], set()
    for seq, (t, has, f) in enumerate(items, a.start):
        stem = a.pattern.format(date=t.strftime("%Y%m%d"), time=t.strftime("%H%M%S"), shoot=a.shoot, seq=seq, name=f.stem)
        if any(c in stem for c in '<>:"/\\|?*'):
            raise ValueError(f"tên chứa ký tự không hợp lệ: {stem}")
        if stem.lower() in seen:
            raise ValueError(f"mẫu sinh tên trùng: {stem} - thêm {{seq}} vào --pattern")
        seen.add(stem.lower())
        for p in [f] + companions(f):
            suffix = p.name[len(f.stem):] if p.name.startswith(f.stem) else p.suffix
            plan.append((p, p.with_name(stem + suffix.lower() if p == f else stem + suffix)))
    no_exif = sum(1 for _, has, _ in items if not has)
    for old, new in plan[:8]:
        print(f"  {old.name}  ->  {new.name}")
    if len(plan) > 8:
        print(f"  … và {len(plan) - 8} tệp nữa")
    if no_exif:
        print(f"LƯU Ý: {no_exif} ảnh không có ngày chụp trong EXIF - dùng ngày sửa tệp.")
    clash = [new for old, new in plan if new.exists() and new != old]
    if clash:
        print(f"LỖI: {len(clash)} tên đích đã tồn tại (ví dụ {clash[0].name}) - không đổi gì.")
        return 1
    if not a.apply:
        print(f"Xem trước {len(plan)} tệp. Thêm --apply để đổi tên thật.")
        return 0
    log = pathlib.Path(a.folder) / "rename-log.csv"
    with open(log, "w", newline="", encoding="utf-8-sig") as fh:
        wr = csv.writer(fh)
        wr.writerow(["old", "new"])
        for old, new in plan:
            if old != new:
                old.rename(new)
                wr.writerow([str(old), str(new)])
    print(f"Đã đổi tên {len(plan)} tệp. Hoàn tác: rename --undo \"{log}\"")
    return 0


def to_srgb(im):
    icc = im.info.get("icc_profile")
    if icc:
        try:
            im = ImageCms.profileToProfile(im, ImageCms.ImageCmsProfile(io.BytesIO(icc)), ImageCms.createProfile("sRGB"),
                                           outputMode="RGB")
        except Exception:
            im = im.convert("RGB")
    else:
        im = im.convert("RGB")
    return im, ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()


def find_font(size):
    for p in (r"C:\Windows\Fonts\arial.ttf", "/System/Library/Fonts/Supplemental/Arial.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if os.path.isfile(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def cmd_export(a):
    P = PRESETS[a.preset]
    src = pathlib.Path(a.source)
    files = images_in(src) if src.is_dir() else [src]
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    total, upscaled, cropped = 0, 0, 0
    for f in files:
        with Image.open(f) as im0:
            icc0 = im0.info.get("icc_profile")
            im = ImageOps.exif_transpose(im0)
            im.load()
        if a.preset == "print":
            im, icc = im.convert("RGB"), icc0
        else:
            im, icc = to_srgb(im)
        w, h = im.size
        if P["box"]:
            bw, bh = P["box"]
            if w < bw or h < bh:
                upscaled += 1
            if a.fit == "crop":
                if abs(w / h - bw / bh) > 0.01:
                    cropped += 1
                im = ImageOps.fit(im, (bw, bh), Image.LANCZOS, centering=(a.focus_x, a.focus_y))
            else:
                fg = ImageOps.contain(im, (bw, bh), Image.LANCZOS)
                bg = Image.new("RGB", (bw, bh), a.pad_color)
                bg.paste(fg, ((bw - fg.width) // 2, (bh - fg.height) // 2))
                im = bg
        elif P["long"] and max(w, h) > P["long"]:
            im.thumbnail((P["long"], P["long"]), Image.LANCZOS)
        if im.size != (w, h):
            im = im.filter(ImageFilter.UnsharpMask(radius=0.6, percent=60, threshold=2))
        if a.watermark:
            fs = max(14, round(min(im.size) * 0.028))
            font = find_font(fs)
            layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
            d = ImageDraw.Draw(layer)
            box = d.textbbox((0, 0), a.watermark, font=font)
            x, y = im.width - (box[2] - box[0]) - fs, im.height - (box[3] - box[1]) - fs * 1.2
            d.text((x + 1, y + 1), a.watermark, font=font, fill=(0, 0, 0, 110))
            d.text((x, y), a.watermark, font=font, fill=(255, 255, 255, 190))
            im = Image.alpha_composite(im.convert("RGBA"), layer).convert("RGB")
        ex = Image.Exif()
        if a.copyright:
            ex[0x8298] = a.copyright.encode("utf-8")      # ASCII thuần sẽ mất ký tự ©
        kw = dict(quality=P["q"], optimize=True, progressive=a.preset != "print", exif=ex.tobytes())
        if icc:
            kw["icc_profile"] = icc
        if a.preset != "print":
            kw["subsampling"] = 0 if P["q"] >= 88 else 2
        name = f.stem + (a.suffix or "") + ".jpg"
        im.save(out / name, "JPEG", **kw)
        total += (out / name).stat().st_size
    print(f"{len(files)} ảnh -> {out} ({P['desc']}), tổng {total / 1e6:.1f} MB, trung bình {total / len(files) / 1024:.0f} KB/ ảnh")
    print("Đã bỏ EXIF (gồm GPS, số máy)" + (f", ghi bản quyền “{a.copyright}”" if a.copyright else "") + ("; giữ hồ sơ màu gốc." if a.preset == "print" else "; chuyển về sRGB có nhúng hồ sơ."))
    if cropped:
        print(f"LƯU Ý: {cropped} ảnh bị cắt để vừa tỉ lệ {P['box'][0]}x{P['box'][1]} (tâm {a.focus_x:g}, {a.focus_y:g}) - xem lại ảnh có người/ chữ sát mép; dùng --fit pad nếu không được cắt.")
    if upscaled:
        print(f"LƯU Ý: {upscaled} ảnh nhỏ hơn cỡ đích, đã bị phóng lên - sẽ mềm.")
    return 0


def cmd_meta(a):
    files = images_in(a.folder)
    cams, lenses, isos, gps, nodate, small = {}, {}, [], 0, 0, 0
    first = last = None
    for f in files:
        try:
            with Image.open(f) as im:
                e = exif_of(im)
                if max(im.size) < 2000:
                    small += 1
        except Exception:
            continue
        cams[e["camera"] or "(không rõ)"] = cams.get(e["camera"] or "(không rõ)", 0) + 1
        if e["lens"]:
            lenses[e["lens"]] = lenses.get(e["lens"], 0) + 1
        if e["iso"].isdigit():
            isos.append(int(e["iso"]))
        gps += e["gps"]
        t = parse_dt(e["datetime"])
        if t:
            first, last = min(first or t, t), max(last or t, t)
        else:
            nodate += 1
    print(f"{len(files)} ảnh trong {a.folder}")
    if first:
        print(f"Chụp từ {first:%d/%m/%Y %H:%M} đến {last:%d/%m/%Y %H:%M}")
    for title, d in (("Máy", cams), ("Ống kính", lenses)):
        for k, v in sorted(d.items(), key=lambda x: -x[1])[:6]:
            print(f"  {title}: {k}  ({v})")
    if isos:
        print(f"  ISO: thấp nhất {min(isos)}, trung vị {statistics.median(isos):.0f}, cao nhất {max(isos)}")
    if gps:
        print(f"LƯU Ý: {gps} ảnh có toạ độ GPS.")
    if nodate:
        print(f"LƯU Ý: {nodate} ảnh không có ngày chụp trong EXIF.")
    if small:
        print(f"LƯU Ý: {small} ảnh có cạnh dài dưới 2000 px - không đủ cho in khổ lớn.")
    if len(cams) > 1:
        print("Nhiều máy trong một buổi: kiểm tra đồng hồ các máy trước khi sắp theo thời gian.")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("scan"); p.add_argument("folder"); p.add_argument("--out", required=True); p.add_argument("--sheet")
    p.add_argument("--dup", type=int, default=10, help="ngưỡng khác biệt (0-64) coi là gần trùng")
    p.add_argument("--window", type=float, default=20.0, help="chỉ gộp nhóm khi chụp cách nhau <= giây này")
    p.add_argument("--blur", type=float, default=0.35, help="đánh dấu nhoè khi độ nét < tỉ lệ này của trung vị")
    p.set_defaults(fn=cmd_scan)
    p = sub.add_parser("pick"); p.add_argument("csv"); p.add_argument("--to", required=True); p.add_argument("--source")
    p.add_argument("--min-rating", dest="min_rating", type=int, default=3); p.add_argument("--suggest", choices=("keep", "alt", "review"))
    p.add_argument("--move", action="store_true"); p.set_defaults(fn=cmd_pick)
    p = sub.add_parser("rename"); p.add_argument("folder", nargs="?"); p.add_argument("--pattern", default="{date}_{shoot}_{seq:04d}")
    p.add_argument("--shoot", default="buoi-chup"); p.add_argument("--start", type=int, default=1)
    p.add_argument("--apply", action="store_true"); p.add_argument("--undo"); p.set_defaults(fn=cmd_rename)
    p = sub.add_parser("export"); p.add_argument("source"); p.add_argument("--preset", choices=list(PRESETS), required=True)
    p.add_argument("--out", required=True); p.add_argument("--fit", choices=("crop", "pad"), default="crop")
    p.add_argument("--focus-x", dest="focus_x", type=float, default=0.5); p.add_argument("--focus-y", dest="focus_y", type=float, default=0.4)
    p.add_argument("--pad-color", dest="pad_color", default="#ffffff"); p.add_argument("--watermark"); p.add_argument("--copyright")
    p.add_argument("--suffix"); p.set_defaults(fn=cmd_export)
    p = sub.add_parser("meta"); p.add_argument("folder"); p.set_defaults(fn=cmd_meta)
    a = ap.parse_args()
    try:
        if a.cmd == "rename" and not a.undo and not a.folder:
            raise ValueError("rename cần thư mục ảnh (hoặc --undo rename-log.csv)")
        sys.exit(a.fn(a))
    except (OSError, ValueError, KeyError) as e:
        print(f"Lỗi: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
