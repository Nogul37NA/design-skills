"""photo.py - công cụ chỉ đạo hình ảnh (chỉ thư viện chuẩn; PDF/PNG cần Edge + `pip install playwright`).

  py photo.py callsheet shoot.json --out out [--pdf]     # call sheet + shot list (HTML A4 ngang -> PDF) + lint
  py photo.py diagram   light.json --out light.svg       # sơ đồ đèn nhìn từ trên (máy ảnh, đèn, tản sáng, hắt, cờ)
  py photo.py check     anh/*.jpg [--ratio 4:5] [--min-long 2000] [--max-kb 800] [--srgb] [--print 210x297]
                                                          # kiểm ảnh giao: kích thước, tỉ lệ, hồ sơ màu, EXIF, GPS
  py photo.py strip     anh/*.jpg --out sach/             # gỡ EXIF/XMP (vị trí GPS, máy, phần mềm), GIỮ hồ sơ màu ICC
  py photo.py contact   thu_muc --out out [--ratios 1:1,4:5,9:16] [--cols 4] [--png]
                                                          # contact sheet có khung cắt theo tỉ lệ kênh

Đọc JPEG và PNG. Mã thoát: 1 nếu callsheet/ check có LỖI.
"""
import argparse
import glob
import html
import json
import math
import os
import pathlib
import struct
import sys
import zlib

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

HERE = pathlib.Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets"
esc = html.escape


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


def vn(x, d=0):
    s = f"{x:,.{d}f}"
    return s.replace(",", "§").replace(".", ",").replace("§", ".")


def ratio_val(r):
    if isinstance(r, (int, float)):
        return float(r)
    a, b = str(r).replace("x", ":").split(":")
    return float(a) / float(b)


# =============================================================== đọc metadata ảnh
TAGS0 = {0x010F: "make", 0x0110: "model", 0x0112: "orientation", 0x0131: "software", 0x013B: "artist",
         0x8298: "copyright", 0x0132: "datetime", 0x8769: "_exif", 0x8825: "_gps"}
TAGSX = {0x829A: "exposure", 0x829D: "fnumber", 0x8827: "iso", 0x9003: "date", 0x920A: "focal",
         0xA405: "focal35", 0xA434: "lens", 0xA002: "pxw", 0xA003: "pxh", 0xA001: "colorspace"}


def parse_tiff(b):
    if len(b) < 8:
        return {}
    e = "<" if b[:2] == b"II" else ">"
    sizes = {1: 1, 2: 1, 3: 2, 4: 4, 5: 8, 7: 1, 9: 4, 10: 8}

    def ifd(off, names):
        out = {}
        try:
            n = struct.unpack(e + "H", b[off:off + 2])[0]
        except struct.error:
            return out
        for k in range(n):
            p = off + 2 + 12 * k
            if p + 12 > len(b):
                break
            tag, typ, cnt = struct.unpack(e + "HHI", b[p:p + 8])
            if tag not in names:
                continue
            sz = sizes.get(typ, 1) * cnt
            vo = p + 8 if sz <= 4 else struct.unpack(e + "I", b[p + 8:p + 12])[0]
            raw = b[vo:vo + sz]
            try:
                if typ == 2:
                    v = raw.split(b"\0")[0].decode("utf-8", "replace").strip()
                elif typ == 3:
                    v = struct.unpack(e + "H", raw[:2])[0]
                elif typ in (4, 9):
                    v = struct.unpack(e + ("I" if typ == 4 else "i"), raw[:4])[0]
                elif typ in (5, 10):
                    nu, de = struct.unpack(e + ("II" if typ == 5 else "ii"), raw[:8])
                    v = nu / de if de else 0
                else:
                    v = raw
            except struct.error:
                continue
            out[names[tag]] = v
        return out

    off0 = struct.unpack(e + "I", b[4:8])[0]
    d = ifd(off0, TAGS0)
    if "_exif" in d:
        d.update(ifd(d.pop("_exif"), TAGSX))
    if "_gps" in d:
        g = d.pop("_gps")
        try:
            d["gps"] = struct.unpack(e + "H", b[g:g + 2])[0] > 0
        except struct.error:
            d["gps"] = True
    return d


def icc_desc(p):
    try:
        n = struct.unpack(">I", p[128:132])[0]
        for k in range(n):
            sig, off, size = struct.unpack(">4sII", p[132 + 12 * k:144 + 12 * k])
            if sig != b"desc":
                continue
            t = p[off:off + size]
            if t[:4] == b"desc":
                ln = struct.unpack(">I", t[8:12])[0]
                return t[12:12 + ln].split(b"\0")[0].decode("latin-1")
            if t[:4] == b"mluc":
                rs = struct.unpack(">I", t[12:16])[0]
                ln, ro = struct.unpack(">II", t[20:28])
                return t[ro:ro + ln].decode("utf-16-be", "replace").strip("\0")
    except (struct.error, IndexError):
        pass
    return "(hồ sơ ICC không đọc được tên)"


def read_image(path):
    with open(path, "rb") as f:
        b = f.read()
    info = dict(path=path, kb=len(b) / 1024, w=0, h=0, icc=None, dpi=None, exif={}, xmp=False, fmt="?")
    if b[:2] == b"\xff\xd8":
        info["fmt"] = "JPEG"
        i, icc_parts = 2, {}
        while i + 4 <= len(b):
            if b[i] != 0xFF:
                i += 1
                continue
            m = b[i + 1]
            if m in (0xD8, 0x01) or 0xD0 <= m <= 0xD7:
                i += 2
                continue
            if m == 0xDA or m == 0xD9:
                break
            ln = struct.unpack(">H", b[i + 2:i + 4])[0]
            seg = b[i + 4:i + 2 + ln]
            if m == 0xE0 and seg[:5] == b"JFIF\0" and len(seg) >= 12:
                unit, xd = seg[7], struct.unpack(">H", seg[8:10])[0]
                if unit == 1 and xd > 1:
                    info["dpi"] = xd
                elif unit == 2 and xd > 1:
                    info["dpi"] = round(xd * 2.54)
            elif m == 0xE1 and seg[:6] == b"Exif\0\0":
                info["exif"] = parse_tiff(seg[6:])
            elif m == 0xE1 and seg[:4] == b"http":
                info["xmp"] = True
            elif m == 0xE2 and seg[:12] == b"ICC_PROFILE\0":
                icc_parts[seg[12]] = seg[14:]
            elif m in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                info["h"], info["w"] = struct.unpack(">HH", seg[1:5])
            i += 2 + ln
        if icc_parts:
            info["icc"] = icc_desc(b"".join(icc_parts[k] for k in sorted(icc_parts)))
    elif b[:8] == b"\x89PNG\r\n\x1a\n":
        info["fmt"] = "PNG"
        i = 8
        while i + 8 <= len(b):
            ln, typ = struct.unpack(">I4s", b[i:i + 8])
            d = b[i + 8:i + 8 + ln]
            if typ == b"IHDR":
                info["w"], info["h"] = struct.unpack(">II", d[:8])
                info["alpha"] = d[9] in (4, 6)
            elif typ == b"iCCP":
                name, rest = d.split(b"\0", 1)
                try:
                    info["icc"] = icc_desc(zlib.decompress(rest[1:]))
                except zlib.error:
                    info["icc"] = name.decode("latin-1")
            elif typ == b"sRGB":
                info["icc"] = info["icc"] or "sRGB (chunk sRGB)"
            elif typ == b"pHYs" and d[8] == 1:
                info["dpi"] = round(struct.unpack(">I", d[:4])[0] * 0.0254)
            elif typ == b"eXIf":
                info["exif"] = parse_tiff(d)
            elif typ == b"iTXt" and d.startswith(b"XML:com.adobe.xmp"):
                info["xmp"] = True
            elif typ == b"IEND":
                break
            i += 12 + ln
    else:
        raise ValueError("chỉ đọc JPEG/ PNG")
    if info["exif"].get("orientation") in (5, 6, 7, 8):  # ảnh xoay 90°: kích thước hiển thị đảo
        info["w"], info["h"] = info["h"], info["w"]
        info["rotated"] = True
    return info


def shot_line(ex):
    parts = []
    if ex.get("focal"):
        parts.append(f"{vn(ex['focal'])} mm" + (f" ({ex['focal35']} mm FF)" if ex.get("focal35") else ""))
    if ex.get("fnumber"):
        parts.append(f"f/{vn(ex['fnumber'], 1).rstrip('0').rstrip(',')}")
    if ex.get("exposure"):
        t = ex["exposure"]
        parts.append(f"1/{round(1 / t)} s" if 0 < t < 1 else f"{vn(t, 1)} s")
    if ex.get("iso"):
        parts.append(f"ISO {ex['iso']}")
    return " · ".join(parts)


def expand(paths):
    out = []
    for p in paths:
        if os.path.isdir(p):
            out += sorted(q for q in glob.glob(os.path.join(p, "*")) if q.lower().endswith((".jpg", ".jpeg", ".png")))
        else:
            out += sorted(glob.glob(p)) or [p]
    return out


# =============================================================== check
def cmd_check(a):
    files = expand(a.images)
    if not files:
        raise SystemExit("Không có ảnh")
    nerr = 0
    for f in files:
        try:
            im = read_image(f)
        except (ValueError, OSError) as e:
            print(f"{f}: LỖI {e}")
            nerr += 1
            continue
        w, h, ex = im["w"], im["h"], im["exif"]
        r = w / h if h else 0
        print(f"{os.path.basename(f)}  {im['fmt']} {w} x {h} px ({vn(w * h / 1e6, 1)} MP, tỉ lệ {vn(r, 3)}), {vn(im['kb'])} KB"
              + (", đã xoay theo EXIF" if im.get("rotated") else ""))
        cam = " ".join(x for x in (ex.get("make"), ex.get("model")) if x)
        if cam or ex.get("lens"):
            print(f"  Máy: {cam or '?'}" + (f" · ống {ex['lens']}" if ex.get("lens") else "") + (f" · {shot_line(ex)}" if shot_line(ex) else ""))
        if ex.get("date"):
            print(f"  Chụp: {ex['date']}")
        print(f"  Hồ sơ màu: {im['icc'] or 'KHÔNG CÓ (trình duyệt hiểu là sRGB)'}" + (f" · {im['dpi']} ppi ghi trong file" if im["dpi"] else ""))
        errs, warns = [], []
        if a.ratio:
            t = ratio_val(a.ratio)
            if abs(r - t) / t > 0.01:
                errs.append(f"tỉ lệ {vn(r, 3)} khác yêu cầu {a.ratio} ({vn(t, 3)})")
        if a.min_long and max(w, h) < a.min_long:
            errs.append(f"cạnh dài {max(w, h)} px < {a.min_long} px")
        if a.max_kb and im["kb"] > a.max_kb:
            warns.append(f"{vn(im['kb'])} KB > {a.max_kb:g} KB: nén lại (JPEG chất lượng 75-85, hoặc WebP/ AVIF cho web)")
        icc = (im["icc"] or "").lower()
        if a.srgb and icc and "srgb" not in icc:
            errs.append(f"hồ sơ màu '{im['icc']}' - web/ mạng xã hội cần chuyển sang sRGB (không chỉ gán), nếu không màu sẽ nhạt/ lệch")
        if a.srgb and not icc:
            warns.append("không nhúng hồ sơ màu: nên nhúng sRGB để màu ổn định giữa các trình xem")
        if a.print:
            mw, mh = [float(x) for x in a.print.lower().split("x")]
            if mw > mh and w < h or mw < mh and w > h:
                mw, mh = mh, mw
            ppi = min(w / (mw / 25.4), h / (mh / 25.4))
            msg = f"in {vn(mw)} x {vn(mh)} mm: {vn(ppi)} ppi"
            (errs if ppi < 200 else warns if ppi < 300 else []).append(msg + (" (< 200 ppi: vỡ hạt)" if ppi < 200 else " (< 300 ppi: xem thử bản in)" if ppi < 300 else ""))
            if ppi >= 300:
                print(f"  {msg} - đủ")
            if abs((w / h) - (mw / mh)) / (mw / mh) > 0.01:
                warns.append(f"tỉ lệ ảnh khác khổ in {vn(mw)} x {vn(mh)} mm: sẽ bị cắt; nhớ thêm tràn lề 3 mm (print-production)")
        if ex.get("gps"):
            warns.append("có toạ độ GPS: lộ vị trí chụp (nhà riêng, trường học) - gỡ bằng `photo.py strip` trước khi đăng/ gửi")
        if ex.get("artist") or ex.get("copyright"):
            print(f"  Tác giả/ bản quyền trong file: {ex.get('artist', '')} {ex.get('copyright', '')}".rstrip())
        elif a.credit:
            warns.append("không có tác giả/ bản quyền trong metadata (Artist/ Copyright)")
        for e_ in errs:
            print("  LỖI:", e_)
        for w_ in warns:
            print("  CẢNH BÁO:", w_)
        nerr += bool(errs)
    print(f"\n{len(files)} ảnh, {nerr} ảnh có LỖI")
    return 1 if nerr else 0


# =============================================================== strip
def cmd_strip(a):
    os.makedirs(a.out, exist_ok=True)
    for f in expand(a.images):
        with open(f, "rb") as fh:
            b = fh.read()
        name = os.path.join(a.out, os.path.basename(f))
        removed = []
        if b[:2] == b"\xff\xd8":
            out, i = bytearray(b[:2]), 2
            try:
                orient = read_image(f)["exif"].get("orientation", 1)
            except ValueError:
                orient = 1
            while i + 4 <= len(b):
                m = b[i + 1]
                if m == 0xDA:
                    out += b[i:]
                    break
                ln = struct.unpack(">H", b[i + 2:i + 4])[0]
                seg = b[i:i + 2 + ln]
                body = seg[4:]
                drop = (m == 0xE1) or (m == 0xED) or (m == 0xFE) or (0xE3 <= m <= 0xEF and m != 0xEE)
                if drop:
                    removed.append({0xE1: "EXIF/XMP", 0xED: "IPTC", 0xFE: "ghi chú"}.get(m, f"APP{m - 0xE0}"))
                else:
                    out += seg
                i += 2 + ln
            with open(name, "wb") as fh:
                fh.write(out)
            note = f" (CẢNH BÁO: ảnh có cờ xoay EXIF = {orient}, sau khi gỡ sẽ hiển thị nằm ngang - xoay thật trong phần mềm rồi xuất lại)" if orient not in (1, None) else ""
        elif b[:8] == b"\x89PNG\r\n\x1a\n":
            out, i = bytearray(b[:8]), 8
            while i + 8 <= len(b):
                ln, typ = struct.unpack(">I4s", b[i:i + 8])
                ch = b[i:i + 12 + ln]
                if typ in (b"eXIf", b"tEXt", b"iTXt", b"zTXt", b"tIME"):
                    removed.append(typ.decode())
                else:
                    out += ch
                i += 12 + ln
            with open(name, "wb") as fh:
                fh.write(out)
            note = ""
        else:
            print(f"{f}: bỏ qua (không phải JPEG/ PNG)")
            continue
        print(f"{os.path.basename(f)} -> {name}: gỡ {', '.join(sorted(set(removed))) or 'không có gì'}; giữ ICC{note}")
    return 0


# =============================================================== diagram
MODS = {  # tên hiển thị, hình vẽ, bề rộng (m)
    "softbox": ("Softbox", "rect", 0.9), "octa": ("Octabox", "oct", 1.2), "stripbox": ("Stripbox", "rect", 1.2),
    "umbrella": ("Dù", "arc", 1.0), "beauty_dish": ("Beauty dish", "arc", 0.55), "bare": ("Đèn trần", "dot", 0.2),
    "grid": ("Tổ ong/ grid", "rect", 0.35), "fresnel": ("Fresnel/ spot", "dot", 0.3), "window": ("Cửa sổ", "window", 1.4),
    "sun": ("Mặt trời", "sun", 0.5), "reflector": ("Tấm hắt", "panel", 1.0), "flag": ("Cờ đen/ chặn sáng", "panel", 1.0),
    "scrim": ("Tấm tản sáng", "panel", 1.2), "led": ("Đèn LED tấm", "rect", 0.6),
}


def cmd_diagram(a):
    with open(a.spec, encoding="utf-8") as f:
        s = json.load(f)
    W = s.get("width", 900)
    lights = s.get("lights", [])
    cam = s.get("camera", {})
    bg = s.get("backdrop")
    # khung nội dung tính bằng mét quanh chủ thể (x phải, y về phía máy ảnh), rồi co vừa khổ
    def M(ang, dist):
        t = math.radians(ang)
        return dist * math.sin(t), dist * math.cos(t)
    pts = [(-0.6, -0.4), (0.9, 0.4)]
    for L in lights:
        for dd in (L.get("dist", 1.5) - 0.3, L.get("dist", 1.5) + 0.6):
            pts.append(M(L.get("angle", -45), dd))
    kx_, ky_ = M(cam.get("angle", 0), cam.get("dist", 3))
    pts += [(kx_ - 1.0, ky_ - 0.3), (kx_ + 1.0, ky_ + 0.75)]
    if bg:
        pts += [(-bg.get("width", 2.7) / 2, -bg.get("dist", 1.5) - 0.35), (bg.get("width", 2.7) / 2, -bg.get("dist", 1.5))]
    x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts)
    y0m, y1m = min(p[1] for p in pts), max(p[1] for p in pts)
    top = 84
    sc = min(s.get("scale", 120), (W - 80) / (x1 - x0), s.get("max_plot_height", 620) / (y1m - y0m))
    cx = W / 2 - (x0 + x1) / 2 * sc
    cy = top - y0m * sc
    plot_bottom = top + (y1m - y0m) * sc
    H = round(plot_bottom + 24 + 22 * len(lights) + (24 if s.get("notes") else 0) + 20)
    ink, muted, paper = "#1F2328", "#5B636E", s.get("background", "#FBF8F2")
    accent = s.get("accent", "#C2662D")

    def P(ang, dist):  # ang: 0 = phía máy ảnh, âm = trái máy ảnh, dương = phải máy ảnh, 180 = sau chủ thể
        t = math.radians(ang)
        return cx + dist * sc * math.sin(t), cy + dist * sc * math.cos(t)

    desc = "; ".join(f"{L.get('name', L.get('type', 'đèn'))}: {L.get('angle', -45)}°, {L.get('dist', 1.5)} m" for L in s.get("lights", []))
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="\'Be Vietnam Pro\',\'Segoe UI\',Arial,sans-serif">',
         f"<title>{esc(s.get('title', 'Sơ đồ ánh sáng'))}</title>",
         f"<desc>{esc(desc)}</desc>",
         f'<rect width="100%" height="100%" fill="{paper}"/>',
         '<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
         f'<path d="M0 0L10 5L0 10Z" fill="{accent}"/></marker></defs>']
    # lưới mét
    o.append(f'<clipPath id="plot"><rect x="0" y="{top - 10}" width="{W}" height="{plot_bottom - top + 10}"/></clipPath><g clip-path="url(#plot)">')
    for k in range(1, 7):
        o.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{k * sc:.1f}" fill="none" stroke="#E4DDD0" stroke-dasharray="3 5"/>')
        o.append(f'<text x="{cx + k * sc * 0.707 + 4:.1f}" y="{cy - k * sc * 0.707 - 4:.1f}" font-size="11" fill="#A39A8C">{k} m</text>')
    o.append("</g>")
    o.append(f'<text x="24" y="36" font-size="22" font-weight="700" fill="{ink}">{esc(s.get("title", "Sơ đồ ánh sáng"))}</text>')
    if s.get("subtitle"):
        o.append(f'<text x="24" y="60" font-size="14" fill="{muted}">{esc(s["subtitle"])}</text>')
    # phông nền
    if bg:
        bd, bw = bg.get("dist", 1.5), bg.get("width", 2.7)
        y = cy - bd * sc
        o.append(f'<rect x="{cx - bw * sc / 2}" y="{y - 8}" width="{bw * sc}" height="10" rx="3" fill="{bg.get("color", "#C9C0B1")}" stroke="{ink}"/>')
        o.append(f'<text x="{cx}" y="{y - 16}" font-size="13" text-anchor="middle" fill="{muted}">{esc(bg.get("label", "Phông nền"))}</text>')
    # chủ thể
    subj = s.get("subject", {"type": "person", "label": "Người mẫu"})
    if subj.get("type") == "product":
        o.append(f'<rect x="{cx - 0.45 * sc}" y="{cy - 0.3 * sc}" width="{0.9 * sc}" height="{0.6 * sc}" rx="4" fill="#E9E1D3" stroke="{ink}"/>')
        o.append(f'<circle cx="{cx}" cy="{cy}" r="9" fill="{ink}"/>')
    else:
        o.append(f'<ellipse cx="{cx}" cy="{cy}" rx="24" ry="14" fill="#E9E1D3" stroke="{ink}" stroke-width="1.5"/>'
                 f'<circle cx="{cx}" cy="{cy}" r="10" fill="{ink}"/><path d="M{cx - 5} {cy + 9}L{cx} {cy + 17}L{cx + 5} {cy + 9}" fill="{ink}"/>')
    o.append(f'<text x="{cx + 32}" y="{cy + 5}" font-size="14" font-weight="600" fill="{ink}">{esc(subj.get("label", ""))}</text>')
    # máy ảnh
    kx, ky = P(cam.get("angle", 0), cam.get("dist", 3))
    t = math.atan2(cy - ky, cx - kx)
    o.append(f'<g transform="translate({kx:.1f},{ky:.1f}) rotate({math.degrees(t) + 90:.1f})">'
             f'<rect x="-20" y="-6" width="40" height="26" rx="4" fill="{ink}"/><rect x="-9" y="-18" width="18" height="14" fill="{ink}"/></g>')
    o.append(f'<text x="{kx}" y="{ky + 46}" font-size="13" text-anchor="middle" fill="{ink}" font-weight="600">Máy ảnh</text>')
    camtxt = " · ".join(x for x in (cam.get("lens"), cam.get("settings"), cam.get("height")) if x)
    if camtxt:
        o.append(f'<text x="{kx}" y="{ky + 64}" font-size="12" text-anchor="middle" fill="{muted}">{esc(camtxt)}</text>')
    # đèn
    legend = []
    for n, L in enumerate(lights, 1):
        ang, dist = L.get("angle", -45), L.get("dist", 1.5)
        x, y = P(ang, dist)
        name, shape, wid = MODS.get(L.get("type", "softbox"), MODS["softbox"])
        rot = math.degrees(math.atan2(cy - y, cx - x))
        wpx = L.get("size", wid) * sc
        col = L.get("color", accent if shape not in ("panel",) else ("#1F2328" if L.get("type") == "flag" else "#D8D2C6" if L.get("type") == "scrim" else "#E8E2D3"))
        g = f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot - 90:.1f})">'
        if shape == "rect":
            g += f'<path d="M{-wpx / 2} -4L-8 -24H8L{wpx / 2} -4" fill="{col}" opacity=".55" stroke="{ink}"/><rect x="{-wpx / 2}" y="-4" width="{wpx}" height="8" rx="2" fill="{col}" stroke="{ink}"/>'
        elif shape == "oct":
            r = wpx / 2
            opts = " ".join(f"{r * math.cos(math.pi / 8 + k * math.pi / 4):.1f},{r * 0.28 * math.sin(math.pi / 8 + k * math.pi / 4):.1f}" for k in range(8))
            g += f'<path d="M{-r * .7} -2L-8 -26H8L{r * .7} -2" fill="{col}" opacity=".55" stroke="{ink}"/><polygon points="{opts}" fill="{col}" stroke="{ink}"/>'
        elif shape == "arc":
            g += f'<path d="M{-wpx / 2} 4Q0 -26 {wpx / 2} 4" fill="none" stroke="{col}" stroke-width="7"/><circle cx="0" cy="-8" r="6" fill="{ink}"/>'
        elif shape == "dot":
            g += f'<path d="M-6 -9L-10 -24H10L6 -9" fill="{ink}"/><circle r="11" fill="{col}" stroke="{ink}"/>'
        elif shape == "window":
            g += f'<rect x="{-wpx / 2}" y="-5" width="{wpx}" height="10" fill="#CFE3F0" stroke="{ink}"/><line x1="0" y1="-5" x2="0" y2="5" stroke="{ink}"/>'
        elif shape == "sun":
            g += f'<circle r="14" fill="#F2C14E" stroke="{ink}"/>' + "".join(
                f'<line x1="{18 * math.cos(k * math.pi / 4):.1f}" y1="{18 * math.sin(k * math.pi / 4):.1f}" x2="{26 * math.cos(k * math.pi / 4):.1f}" y2="{26 * math.sin(k * math.pi / 4):.1f}" stroke="{ink}"/>' for k in range(8))
        else:  # panel
            g += f'<rect x="{-wpx / 2}" y="-4" width="{wpx}" height="8" rx="2" fill="{col}" stroke="{ink}"/>'
        g += "</g>"
        o.append(g)
        if shape not in ("panel",) and L.get("beam", True):
            ex, ey = cx + (x - cx) * 0.25, cy + (y - cy) * 0.25
            sx, sy = x + (cx - x) * 18 / max(math.hypot(cx - x, cy - y), 1) * 2.2, y + (cy - y) * 18 / max(math.hypot(cx - x, cy - y), 1) * 2.2
            o.append(f'<line x1="{sx:.1f}" y1="{sy:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{accent}" stroke-width="1.6" stroke-dasharray="6 5" marker-end="url(#ar)"/>')
        # nhãn số
        lx, ly = P(ang, dist + 0.42)
        o.append(f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="12" fill="{ink}"/><text x="{lx:.1f}" y="{ly + 4.5:.1f}" font-size="13" font-weight="700" text-anchor="middle" fill="#fff">{n}</text>')
        side = "trái máy" if ang < 0 else "phải máy" if ang > 0 else "trục máy"
        pos = f"{abs(ang)}° {side}" if abs(ang) not in (0, 180) else ("sau chủ thể" if abs(ang) == 180 else "trục máy")
        legend.append((n, L.get("name", name), f"{L.get('role', '')} · {name} · {pos}, {vn(dist, 1)} m" + (f", {L['height']}" if L.get("height") else "") + (f" · {L['power']}" if L.get("power") else "")))
    # chú giải
    y0 = plot_bottom + 34
    for n, nm, d in legend:
        o.append(f'<circle cx="34" cy="{y0 - 5}" r="10" fill="{ink}"/><text x="34" y="{y0 - 1}" font-size="12" font-weight="700" text-anchor="middle" fill="#fff">{n}</text>'
                 f'<text x="52" y="{y0}" font-size="14" fill="{ink}"><tspan font-weight="700">{esc(nm)}</tspan>  <tspan fill="{muted}">{esc(d.strip(" ·"))}</tspan></text>')
        y0 += 22
    if s.get("notes"):
        o.append(f'<text x="24" y="{y0 + 4}" font-size="13" fill="{muted}">{esc(s["notes"])}</text>')
    o.append("</svg>")
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    pathlib.Path(a.out).write_text("\n".join(o), encoding="utf-8")
    print(f"Đã ghi {a.out} ({len(legend)} nguồn sáng/ tấm)")
    if a.png:  # bọc SVG trong HTML có font rồi chụp
        wrap = pathlib.Path(a.out).with_suffix(".preview.html")
        wrap.write_text(f'<!DOCTYPE html><html><head><meta charset="utf-8"><link rel="stylesheet" href="{(ASSETS / "fonts" / "fonts.css").resolve().as_uri()}">'
                        f'<style>body{{margin:0}}svg{{display:block}}</style></head><body>{"".join(o)}</body></html>', encoding="utf-8")
        to_png(wrap, pathlib.Path(a.out).with_suffix(".png"), W, H, selector="svg", scale=a.scale)
        wrap.unlink()


# =============================================================== playwright
def browser(p):
    return _launch_browser(p, args=["--allow-file-access-from-files"])


def to_png(src, out, w, h, selector=None, scale=1):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        raise SystemExit("Cần: py -m pip install playwright (dùng Microsoft Edge có sẵn)")
    with sync_playwright() as p:
        b = browser(p)
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=scale)
        pg.goto(src.resolve().as_uri())
        pg.wait_for_timeout(500)
        if selector:
            pg.locator(selector).first.screenshot(path=str(out))
        else:
            pg.screenshot(path=str(out), full_page=True)
        b.close()
    print("PNG:", out)


def to_pdf(src, out):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        raise SystemExit("Cần: py -m pip install playwright")
    with sync_playwright() as p:
        b = browser(p)
        pg = b.new_page()
        pg.goto(src.resolve().as_uri())
        pg.wait_for_timeout(500)
        pg.pdf(path=str(out), prefer_css_page_size=True, print_background=True)
        b.close()
    print("PDF:", out)


# =============================================================== callsheet
def lint_shoot(s):
    errs, warns = [], []
    shots = s.get("shots", [])
    if not s.get("purpose"):
        warns.append("thiếu 'purpose' (ảnh dùng để làm gì, kênh nào)")
    if not shots:
        errs.append("không có shot nào")
    ids = set()
    for k, sh in enumerate(shots, 1):
        sid = sh.get("id", f"#{k}")
        if sid in ids:
            errs.append(f"trùng id shot {sid}")
        ids.add(sid)
        if not sh.get("desc"):
            errs.append(f"{sid}: thiếu mô tả")
        if not sh.get("ratio"):
            warns.append(f"{sid}: thiếu tỉ lệ khung (1:1, 4:5, 9:16, 3:2…) - chụp rộng hơn để cắt nhiều kênh")
        if not sh.get("use"):
            warns.append(f"{sid}: thiếu nơi dùng (web, Shopee, Instagram, in…)")
    must = [x for x in shots if x.get("priority", "must") == "must"]
    mins = sum(x.get("minutes", 15) for x in shots)
    win = 0
    for it in s.get("schedule", []):
        if it.get("shoot"):
            win += it.get("minutes", 0)
    if win and mins > win:
        warns.append(f"tổng thời gian ước {mins} phút > thời gian chụp trong lịch {win} phút: cắt bớt shot 'nice' hoặc thêm giờ")
    people = any(x.get("people") for x in shots) or any("mẫu" in m.get("role", "").lower() or "model" in m.get("role", "").lower() for m in s.get("team", []))
    if people and not s.get("releases"):
        warns.append("có người trong ảnh: cần giấy đồng ý sử dụng hình ảnh (model release) - ghi 'releases' trong spec")
    if any(x.get("minor") for x in shots):
        warns.append("có trẻ em: cần đồng ý của cha mẹ/ người giám hộ, có người giám hộ tại buổi chụp")
    if s.get("location", {}).get("permit") is False:
        warns.append("địa điểm chưa có phép chụp")
    for m in s.get("team", []):
        if m.get("phone"):
            warns.append("call sheet có số điện thoại cá nhân: chỉ gửi cho người trong đoàn, không đăng công khai")
            break
    return errs, warns, len(must), mins


CSS = """
@page{size:A4 landscape;margin:12mm}
*{box-sizing:border-box}body{margin:0;font-family:'Be Vietnam Pro',sans-serif;color:#1F2328;font-size:9.5pt;line-height:1.4;background:#fff}
.sheet{max-width:273mm;margin:0 auto}
h1{font-family:'Playfair Display',serif;font-weight:500;font-size:22pt;margin:0}
h2{font-size:10pt;letter-spacing:.12em;text-transform:uppercase;color:#8A4B22;margin:14px 0 6px;border-bottom:1.5px solid #1F2328;padding-bottom:3px}
.top{display:flex;justify-content:space-between;align-items:flex-end;gap:20px;border-bottom:3px solid #1F2328;padding-bottom:8px}
.meta{text-align:right;color:#4A5059}.meta b{color:#1F2328}
.grid{display:grid;grid-template-columns:1.1fr 1fr 1fr;gap:16px}
.kv div{display:flex;gap:8px;padding:2px 0;border-bottom:1px dotted #CFC7B8}.kv span{color:#5B636E;min-width:78px}
table{width:100%;border-collapse:collapse}th{text-align:left;font-size:8pt;text-transform:uppercase;letter-spacing:.06em;color:#5B636E;border-bottom:1.5px solid #1F2328;padding:4px 5px}
td{border-bottom:1px solid #E1DACD;padding:5px;vertical-align:top}tr{break-inside:avoid}
.id{font-weight:700;white-space:nowrap}.pri{font-size:8pt;font-weight:700;padding:1px 6px;border-radius:9px;white-space:nowrap}
.must{background:#1F2328;color:#fff}.nice{background:#E9E1D3;color:#1F2328}
.box{width:12px;height:12px;border:1.5px solid #1F2328;display:inline-block;border-radius:2px}
.sw{display:flex;gap:6px;flex-wrap:wrap}.sw div{width:46px}.sw i{display:block;height:30px;border-radius:3px;border:1px solid #0002}.sw small{font-size:7pt;color:#5B636E}
.refs{display:flex;gap:6px}.refs img{height:70px;border-radius:3px;object-fit:cover}
.note{background:#F6F1E7;border-left:3px solid #8A4B22;padding:6px 10px;margin-top:8px}
.foot{margin-top:12px;font-size:8pt;color:#5B636E;display:flex;justify-content:space-between}
.shots{break-before:page}
"""


def cmd_callsheet(a):
    with open(a.spec, encoding="utf-8") as f:
        s = json.load(f)
    errs, warns, nmust, mins = lint_shoot(s)
    for e in errs:
        print("LỖI:", e)
    for w in warns:
        print("CẢNH BÁO:", w)
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    base = pathlib.Path(a.spec).resolve().parent
    fonts = (ASSETS / "fonts" / "fonts.css").resolve().as_uri()
    loc = s.get("location", {})
    T = lambda k, d="": esc(str(s.get(k, d)))
    kv = lambda rows: '<div class="kv">' + "".join(f"<div><span>{esc(k)}</span><b>{esc(str(v))}</b></div>" for k, v in rows if v) + "</div>"
    sched = "".join(f"<tr><td class='id'>{esc(it.get('time', ''))}</td><td>{esc(it.get('what', ''))}</td><td>{esc(it.get('who', ''))}</td></tr>" for it in s.get("schedule", []))
    team = "".join(f"<tr><td><b>{esc(m.get('role', ''))}</b></td><td>{esc(m.get('name', ''))}</td><td>{esc(m.get('call', ''))}</td><td>{esc(m.get('phone', ''))}</td></tr>" for m in s.get("team", []))
    sw = "".join(f"<div><i style='background:{esc(c)}'></i><small>{esc(c)}</small></div>" for c in s.get("palette", []))
    refs = "".join(f"<img src='{(base / r).resolve().as_uri()}' alt=''>" for r in s.get("refs", []) if (base / r).exists())
    rows = ""
    for k, sh in enumerate(s.get("shots", []), 1):
        pri = sh.get("priority", "must")
        rows += (f"<tr><td class='id'>{esc(sh.get('id', str(k)))}</td><td><b>{esc(sh.get('desc', ''))}</b>"
                 + (f"<br><span style='color:#5B636E'>{esc(sh.get('notes', ''))}</span>" if sh.get("notes") else "")
                 + f"</td><td>{esc(sh.get('ratio', ''))}<br><span style='color:#5B636E'>{esc(sh.get('orientation', ''))}</span></td>"
                 f"<td>{esc(sh.get('lens', ''))}<br>{esc(sh.get('angle', ''))}</td><td>{esc(sh.get('light', ''))}</td><td>{esc(sh.get('props', ''))}</td>"
                 f"<td>{esc(sh.get('use', ''))}</td><td>{sh.get('minutes', 15)}′</td><td><span class='pri {pri}'>{'BẮT BUỘC' if pri == 'must' else 'NẾU KỊP'}</span></td><td><span class='box'></span></td></tr>")
    doc = f"""<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><title>Call sheet - {T('project')}</title>
<link rel="stylesheet" href="{fonts}"><style>{CSS}</style></head><body><div class="sheet">
<div class="top"><div><div style="color:#8A4B22;letter-spacing:.14em;font-size:8.5pt;text-transform:uppercase">Call sheet · lịch chụp</div><h1>{T('project')}</h1>
<div style="color:#4A5059">{T('purpose')}</div></div>
<div class="meta"><b style="font-size:13pt">{T('date')}</b><br>Tập trung: <b>{T('call_time')}</b> · Kết thúc dự kiến: <b>{T('wrap_time')}</b><br>{T('weather')}</div></div>
<div class="grid">
<div><h2>Địa điểm</h2>{kv([("Nơi chụp", loc.get("name")), ("Địa chỉ", loc.get("address")), ("Liên hệ", loc.get("contact")), ("Đỗ xe", loc.get("parking")), ("Điện", loc.get("power")), ("Phép chụp", {True: "đã có", False: "CHƯA CÓ"}.get(loc.get("permit"), loc.get("permit")))])}
<h2>Định hướng</h2><div>{T('direction')}</div><div class="sw" style="margin-top:6px">{sw}</div><div class="refs" style="margin-top:6px">{refs}</div></div>
<div><h2>Lịch trình</h2><table>{sched}</table></div>
<div><h2>Đoàn</h2><table>{team}</table>
<h2>Thiết bị · đạo cụ</h2><div>{esc(', '.join(s.get('gear', [])))}</div>
<div class="note"><b>Giao ảnh:</b> {T('delivery')}</div>
{'<div class="note"><b>Đồng ý hình ảnh:</b> ' + T('releases') + '</div>' if s.get('releases') else ''}</div>
</div>
<div class="foot"><span>{len(s.get('shots', []))} shot · {nmust} bắt buộc · ước {mins} phút chụp</span><span>{T('safety', 'An toàn: dây điện dán sàn, chân đèn có bao cát, lối thoát hiểm thông thoáng.')}</span></div>
<div class="shots"><h2>Shot list</h2><table><thead><tr><th>#</th><th>Mô tả</th><th>Khung</th><th>Ống kính · góc</th><th>Ánh sáng</th><th>Đạo cụ · trang phục</th><th>Dùng cho</th><th>Thời gian</th><th>Ưu tiên</th><th>Xong</th></tr></thead><tbody>{rows}</tbody></table></div>
</div></body></html>"""
    p = out / "callsheet.html"
    p.write_text(doc, encoding="utf-8")
    print("HTML:", p)
    (out / "shotlist.csv").write_text("﻿id,mo_ta,khung,ong_kinh,goc,anh_sang,dao_cu,dung_cho,phut,uu_tien\n" + "\n".join(
        ",".join('"' + str(sh.get(k, "")).replace('"', '""') + '"' for k in ("id", "desc", "ratio", "lens", "angle", "light", "props", "use", "minutes", "priority"))
        for sh in s.get("shots", [])), encoding="utf-8")
    print("CSV:", out / "shotlist.csv")
    if a.pdf:
        to_pdf(p, out / "callsheet.pdf")
    return 1 if errs else 0


# =============================================================== contact
def cmd_contact(a):
    files = expand([a.folder])
    if not files:
        raise SystemExit("Không có ảnh JPEG/ PNG trong thư mục")
    ratios = [r.strip() for r in a.ratios.split(",") if r.strip()]
    cols = ["#E4572E", "#2E86AB", "#F2C14E", "#6A994E", "#9B5DE5"]
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    cells = []
    for i, f in enumerate(files, 1):
        try:
            im = read_image(f)
        except ValueError:
            continue
        ri = im["w"] / im["h"] if im["h"] else 1
        ov = ""
        for k, r in enumerate(ratios):
            t = ratio_val(r)
            wp, hp = (t / ri * 100, 100) if t < ri else (100, ri / t * 100)
            ov += f'<div class="crop" style="width:{wp:.2f}%;height:{hp:.2f}%;border-color:{cols[k % 5]}"><b style="background:{cols[k % 5]}">{esc(r)}</b></div>'
        cap = shot_line(im["exif"])
        cells.append(f'<figure><div class="ph" style="aspect-ratio:{im["w"]}/{im["h"]}"><img src="{pathlib.Path(f).resolve().as_uri()}" alt="">{ov}</div>'
                     f'<figcaption><b>{i:02d}</b> {esc(os.path.basename(f))}<br><span>{im["w"]}×{im["h"]}{" · " + esc(cap) if cap else ""}</span>'
                     f'<span class="rate">☆☆☆☆☆</span></figcaption></figure>')
    legend = " ".join(f'<span style="border-bottom:3px solid {cols[k % 5]}">{esc(r)}</span>' for k, r in enumerate(ratios))
    doc = f"""<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><title>Contact sheet</title>
<link rel="stylesheet" href="{(ASSETS / 'fonts' / 'fonts.css').resolve().as_uri()}"><style>
body{{margin:0;background:#1E1F22;color:#EDEAE4;font-family:'Be Vietnam Pro',sans-serif}}
.page{{padding:28px;width:{a.width}px;box-sizing:border-box}}
h1{{font-size:22px;margin:0 0 4px}}.sub{{color:#A9A59E;font-size:13px;margin-bottom:18px}}.sub span{{margin-right:10px;padding-bottom:2px}}
.g{{display:grid;grid-template-columns:repeat({a.cols},1fr);gap:18px;align-items:end}}
figure{{margin:0}}.ph{{position:relative;background:#000;display:flex;align-items:center;justify-content:center;overflow:hidden}}
.ph img{{width:100%;height:100%;object-fit:contain;display:block}}
.crop{{position:absolute;border:2px solid;box-sizing:border-box}}.crop b{{position:absolute;left:0;top:0;font-size:10px;color:#111;padding:1px 4px}}
figcaption{{font-size:12px;margin-top:6px;color:#D7D3CC;position:relative}}figcaption span{{color:#9A968F}}.rate{{position:absolute;right:0;top:0;letter-spacing:2px}}
</style></head><body><div class="page"><h1>{esc(a.title or os.path.basename(os.path.abspath(a.folder)))}</h1>
<div class="sub">{len(cells)} ảnh · khung cắt giữa: {legend}</div><div class="g">{''.join(cells)}</div></div></body></html>"""
    p = out / "contact.html"
    p.write_text(doc, encoding="utf-8")
    print("HTML:", p)
    if a.png:
        to_png(p, out / "contact.png", a.width, 800, selector=".page")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("callsheet")
    p.add_argument("spec")
    p.add_argument("--out", default="out")
    p.add_argument("--pdf", action="store_true")
    p = sp.add_parser("diagram")
    p.add_argument("spec")
    p.add_argument("--out", default="light.svg")
    p.add_argument("--png", action="store_true")
    p.add_argument("--scale", type=float, default=1)
    p = sp.add_parser("check")
    p.add_argument("images", nargs="+")
    p.add_argument("--ratio")
    p.add_argument("--min-long", type=int)
    p.add_argument("--max-kb", type=float)
    p.add_argument("--srgb", action="store_true")
    p.add_argument("--print", help="khổ in mm, vd 210x297")
    p.add_argument("--credit", action="store_true", help="cảnh báo nếu thiếu tác giả/ bản quyền trong metadata")
    p = sp.add_parser("strip")
    p.add_argument("images", nargs="+")
    p.add_argument("--out", required=True)
    p = sp.add_parser("contact")
    p.add_argument("folder")
    p.add_argument("--out", default="out")
    p.add_argument("--ratios", default="1:1,4:5,9:16")
    p.add_argument("--cols", type=int, default=4)
    p.add_argument("--width", type=int, default=1600)
    p.add_argument("--title")
    p.add_argument("--png", action="store_true")
    a = ap.parse_args()
    fn = {"callsheet": cmd_callsheet, "diagram": cmd_diagram, "check": cmd_check, "strip": cmd_strip, "contact": cmd_contact}[a.cmd]
    sys.exit(fn(a) or 0)


if __name__ == "__main__":
    main()
