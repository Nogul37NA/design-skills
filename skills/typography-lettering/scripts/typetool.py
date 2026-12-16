"""typetool.py - công cụ chữ: kiểm font có đủ dấu tiếng Việt, trang mẫu chữ (specimen), thử cặp font, thang cỡ chữ.
Chỉ dùng thư viện chuẩn (đọc trực tiếp bảng cmap/name của file TTF/OTF/TTC). WOFF/WOFF2 phải giải nén trước (không đọc được).

Lệnh:
    py typetool.py vncheck  font.ttf [font2.otf ...]       kiểm 186 ký tự chữ cái tiếng Việt (93 thường + 93 hoa), liệt kê chữ thiếu
    py typetool.py vncheck  --system [--filter segoe]      quét thư mục font hệ thống, in font ĐỦ dấu tiếng Việt
    py typetool.py specimen font.ttf [font2.ttf] --out mau.html [--png]    trang mẫu: dấu chồng, cỡ chữ, kerning bật/tắt
    py typetool.py pair --heading "Playfair Display" --body "Be Vietnam Pro" --out cap.html [--png]
                                                           xem thử cặp font với đoạn văn tiếng Việt (tên họ font hoặc đường dẫn file)
    py typetool.py scale --base 16 --ratio 1.25 --steps 8  in thang cỡ chữ (px, rem) và biến CSS

vncheck báo: tên họ/ kiểu, đủ chữ hay thiếu (n/186), font biến thiên (fvar), có GPOS/kern (canh khoảng cách), bản quyền/giấy phép (đoạn đầu).
"đủ dấu" nghĩa là mọi ký tự trong bảng chữ cái tiếng Việt có glyph; chưa bảo đảm dấu đặt ĐẸP (cần xem trang specimen).
"""
import argparse
import math
import os
import pathlib
import struct
import sys

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

LOWER = "aàáảãạăằắẳẵặâầấẩẫậbcdđeèéẻẽẹêềếểễệfghiìíỉĩịjklmnoòóỏõọôồốổỗộơờớởỡợpqrstuùúủũụưừứửữựvwxyỳýỷỹỵz"
UPPER = LOWER.upper()
VN_ALL = LOWER + UPPER
PANGRAM = "Tôi yêu tiếng Việt: Ắ Ằ Ẳ Ẵ Ặ Ế Ệ Ổ Ộ Ợ Ữ Ự Ỵ Ỹ ắ ằ ẳ ẵ ặ ế ệ ổ ộ ợ ữ ự ỵ ỹ"
SAMPLE = "Nguyễn Thị Thuỷ Tiên chế biến thuỷ sản ở Quảng Ngãi, đường Lê Hồng Phong."
STACK = "Ể Ặ Ỗ Ữ Ự Ộ Ầ Ẩ Ẫ Ậ Ế Ệ Ổ Ợ"


# ---------------------------------------------------------------- đọc font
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


def _tables(data):
    off = 0
    if data[:4] == b"ttcf":
        off = struct.unpack(">I", data[12:16])[0]
    n = struct.unpack(">H", data[off + 4:off + 6])[0]
    t = {}
    for i in range(n):
        tag, _cs, o, ln = struct.unpack(">4sIII", data[off + 12 + 16 * i: off + 28 + 16 * i])
        t[tag.decode("latin-1")] = (o, ln)
    return t


def _cmap_lookup(data, tables):
    if "cmap" not in tables:
        return None
    base = tables["cmap"][0]
    n = struct.unpack(">H", data[base + 2:base + 4])[0]
    subs = []
    for i in range(n):
        pid, eid, off = struct.unpack(">HHI", data[base + 4 + 8 * i: base + 12 + 8 * i])
        fmt = struct.unpack(">H", data[base + off:base + off + 2])[0]
        subs.append((pid, eid, fmt, base + off))
    pref = [s for s in subs if (s[0], s[1]) == (3, 10) and s[2] == 12] + \
           [s for s in subs if (s[0], s[1]) == (3, 1) and s[2] == 4] + \
           [s for s in subs if s[2] in (4, 12)]
    if not pref:
        return None
    pid, eid, fmt, o = pref[0]
    if fmt == 12:
        ng = struct.unpack(">I", data[o + 12:o + 16])[0]
        groups = [struct.unpack(">III", data[o + 16 + 12 * i: o + 28 + 12 * i]) for i in range(ng)]

        def look12(c):
            for s, e, g in groups:
                if s <= c <= e:
                    return (g + c - s) != 0
            return False
        return look12
    segx2 = struct.unpack(">H", data[o + 6:o + 8])[0]
    sc = segx2 // 2
    ends = struct.unpack(f">{sc}H", data[o + 14:o + 14 + segx2])
    st = o + 16 + segx2
    starts = struct.unpack(f">{sc}H", data[st:st + segx2])
    dl = st + segx2
    deltas = struct.unpack(f">{sc}h", data[dl:dl + segx2])
    ro = dl + segx2
    ranges = struct.unpack(f">{sc}H", data[ro:ro + segx2])

    def look4(c):
        for i in range(sc):
            if starts[i] <= c <= ends[i]:
                if ranges[i] == 0:
                    return ((c + deltas[i]) & 0xFFFF) != 0
                addr = ro + 2 * i + ranges[i] + 2 * (c - starts[i])
                g = struct.unpack(">H", data[addr:addr + 2])[0]
                return g != 0 and ((g + deltas[i]) & 0xFFFF) != 0
        return False
    return look4


def _names(data, tables):
    out = {}
    if "name" not in tables:
        return out
    base = tables["name"][0]
    cnt, so = struct.unpack(">HH", data[base + 2:base + 6])
    for i in range(cnt):
        pid, eid, lid, nid, ln, off = struct.unpack(">6H", data[base + 6 + 12 * i: base + 18 + 12 * i])
        raw = data[base + so + off: base + so + off + ln]
        try:
            s = raw.decode("utf-16-be") if pid in (0, 3) else raw.decode("mac_roman")
        except Exception:
            continue
        if nid not in out or (pid == 3 and lid == 0x409):
            out[nid] = s
    return out


def inspect(path):
    data = pathlib.Path(path).read_bytes()
    if data[:4] in (b"wOFF", b"wOF2"):
        raise ValueError("WOFF/WOFF2: giải nén sang TTF/OTF trước")
    t = _tables(data)
    look = _cmap_lookup(data, t)
    if not look:
        raise ValueError("không đọc được cmap")
    nm = _names(data, t)
    miss = [c for c in VN_ALL if not look(ord(c))]
    return {
        "family": nm.get(16) or nm.get(1, "?"), "style": nm.get(17) or nm.get(2, ""),
        "missing": miss, "total": len(VN_ALL), "variable": "fvar" in t,
        "kerning": "GPOS" in t or "kern" in t, "copyright": nm.get(0, ""), "license": nm.get(13, ""),
        "color": any(x in t for x in ("COLR", "SVG ", "CBDT", "sbix")),
    }


def cmd_vncheck(a):
    files = []
    if a.system:
        d = pathlib.Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
        files = [p for p in sorted(d.iterdir()) if p.suffix.lower() in (".ttf", ".otf", ".ttc") and (not a.filter or a.filter.lower() in p.name.lower())]
        good = 0
        for p in files:
            try:
                r = inspect(p)
            except Exception:
                continue
            if not r["missing"]:
                good += 1
                print(f"ĐỦ  {r['family']:<30} {r['style']:<16} {p.name}")
        print(f"\n{good} font hệ thống đủ dấu tiếng Việt (đã quét {len(files)} tệp; chưa bảo đảm dấu đặt đẹp)")
        return 0
    if not a.fonts:
        raise SystemExit("cần đường dẫn font hoặc --system")
    bad = 0
    for p in a.fonts:
        try:
            r = inspect(p)
        except Exception as e:
            print(f"{p}: LỖI {e}")
            bad += 1
            continue
        ok = not r["missing"]
        bad += 0 if ok else 1
        print(f"{'ĐỦ ' if ok else 'THIẾU'} {r['family']} {r['style']}  ({r['total'] - len(r['missing'])}/{r['total']})  [{pathlib.Path(p).name}]")
        if r["missing"]:
            print("   thiếu: " + " ".join(r["missing"][:40]) + (" ..." if len(r["missing"]) > 40 else ""))
        flags = []
        if r["variable"]:
            flags.append("biến thiên (fvar)")
        flags.append("có canh khoảng cách (GPOS/kern)" if r["kerning"] else "KHÔNG có GPOS/kern: tự canh kerning")
        if r["color"]:
            flags.append("chữ màu")
        print("   " + "; ".join(flags))
        if r["license"] or r["copyright"]:
            print("   bản quyền: " + (r["copyright"] or r["license"])[:110].replace("\n", " "))
            print("   -> đọc giấy phép trước khi dùng thương mại (OFL cho phép; font thương mại cần giấy phép riêng)")
    return 1 if bad else 0


# ---------------------------------------------------------------- HTML
def font_face(files):
    css, fam = [], []
    for i, p in enumerate(files):
        pth = pathlib.Path(p).resolve()
        try:
            r = inspect(pth)
            name = f"{r['family']} {r['style']}".strip()
        except Exception:
            name = pth.stem
        fid = f"F{i}"
        css.append(f'@font-face{{font-family:"{fid}";src:url("{pth.as_uri()}")}}')
        fam.append((fid, name))
    return "\n".join(css), fam


def screenshot(html, png, w=1200):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = _launch_browser(p, args=["--allow-file-access-from-files"])
        pg = b.new_page(viewport={"width": w, "height": 900})
        pg.goto(pathlib.Path(html).resolve().as_uri())
        pg.evaluate("document.fonts.ready")
        pg.wait_for_timeout(400)
        pg.screenshot(path=str(png), full_page=True)
        b.close()


def cmd_specimen(a):
    css, fams = font_face(a.fonts)
    blocks = []
    for fid, name in fams:
        sizes = "".join(f'<div class="row"><small>{s}px</small><div style="font-size:{s}px;line-height:1.3">{SAMPLE}</div></div>' for s in (14, 20, 32))
        blocks.append(f"""<section class="font" style="font-family:'{fid}'">
<h2 style="font-family:system-ui;font-size:14px;color:#666">{name}</h2>
<div class="big" style="font-size:64px">Tôi yêu tiếng Việt</div>
<div class="stack-label">Dấu chồng, line-height 1.0 / 1.15 / 1.3</div>
<div class="stackrow"><div style="line-height:1.0">{STACK}<br>{STACK}</div><div style="line-height:1.15">{STACK}<br>{STACK}</div><div style="line-height:1.3">{STACK}<br>{STACK}</div></div>
<div class="stack-label">Chữ hoa + giãn</div><div style="font-size:18px;letter-spacing:.14em;text-transform:uppercase">Trân trọng kính mời · Quảng Ngãi · Đường Hoa</div>
<div class="stack-label">Kerning tắt / bật</div>
<div class="kern"><div style="font-kerning:none">AVA To Yo Vi Ty Lê Tả Ơ Việt Wa</div><div style="font-kerning:normal">AVA To Yo Vi Ty Lê Tả Ơ Việt Wa</div></div>
<div class="stack-label">Cỡ chữ</div>{sizes}
<div class="stack-label">Số, tiền, ngày</div><div style="font-size:24px">0123456789 · 1.250.000đ · 20/12/2026 · 90 000 0000</div>
<div class="stack-label">Đoạn văn</div><p style="font-size:16px;line-height:1.6;max-width:62ch">Trà hoa cúc sấy nhẹ, thơm như buổi chiều không vội. Mỗi gói đều ghi rõ ngày thu hái, vùng trồng ở Hưng Yên, và hướng dẫn pha: 2 gam với 200 ml nước 90°C, hãm 3 phút.</p>
</section>""")
    html = f"""<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>Specimen</title><style>{css}
body{{margin:0;padding:32px;background:#fff;color:#111;font-family:system-ui}}
.font{{border-bottom:2px solid #ddd;padding:24px 0}} .big{{margin:8px 0}}
.stack-label{{font:12px system-ui;color:#888;margin:16px 0 4px;text-transform:none;letter-spacing:0}}
.stackrow{{display:flex;gap:40px;font-size:40px}} .stackrow>div{{outline:1px dashed #ccc;padding:2px 8px}}
.kern{{display:flex;gap:32px;font-size:40px}} .row{{display:flex;gap:12px;align-items:baseline}} .row small{{width:44px;color:#999;font:11px system-ui}}
</style></head><body>{''.join(blocks)}</body></html>"""
    out = pathlib.Path(a.out)
    out.write_text(html, encoding="utf-8")
    print(f"-> {out}")
    if a.png:
        screenshot(out, out.with_suffix(".png"))
        print(f"-> {out.with_suffix('.png')}")
    return 0


def family_css(spec, tag):
    p = pathlib.Path(spec)
    if p.exists():
        return f'@font-face{{font-family:"{tag}";src:url("{p.resolve().as_uri()}")}}', f'"{tag}"'
    return "", f'"{spec}"'


def cmd_pair(a):
    c1, f1 = family_css(a.heading, "HEAD")
    c2, f2 = family_css(a.body, "BODY")
    gl = "" if (c1 or c2) else (
        f'<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family={a.heading.replace(" ", "+")}:wght@400;600;800&family={a.body.replace(" ", "+")}:wght@400;500;700&subset=vietnamese&display=swap">')
    html = f"""<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>Cặp font</title>{gl}<style>{c1}{c2}
body{{margin:0;background:#fbf6ec;color:#2f3b2c;font-family:{f2},sans-serif}}
.page{{max-width:760px;margin:0 auto;padding:56px 32px}}
h1{{font-family:{f1},serif;font-weight:600;font-size:56px;line-height:1.15;margin:0 0 12px;padding-top:4px}}
h2{{font-family:{f1},serif;font-weight:600;font-size:30px;line-height:1.25;margin:36px 0 8px}}
.eyebrow{{font-size:12px;letter-spacing:.2em;text-transform:uppercase;color:#9c4f1e;font-weight:500}}
p{{font-size:17px;line-height:1.65;margin:0 0 14px}} small{{font-size:13px;opacity:.75}}
.cap{{font-size:14px;letter-spacing:.14em;text-transform:uppercase}}
</style></head><body><div class="page">
<div class="eyebrow">Tiêu đề: {a.heading} · Thân: {a.body}</div>
<h1>Chậm lại một chút, uống trà thật tử tế</h1>
<p style="font-size:20px">Nhà Trà Mẫu làm trà nhỏ lô cho người bận rộn: mỗi gói ghi rõ ngày thu hái.</p>
<h2>Vì sao hoa cúc, vì sao Hưng Yên?</h2>
<p>Hoa cúc được hái lúc sáng sớm, sấy nhẹ để giữ hương. Ở Quảng Ngãi hay Đà Nẵng, bạn đều có thể đặt trước ngày 20/12/2026 với giá từ 1.250.000đ cho hộp quà. Nếu cần tư vấn, xin gọi 090 000 0000.</p>
<h2>Ắ Ằ Ẳ Ẵ Ặ · Ế Ệ · Ổ Ộ · Ợ · Ữ Ự</h2>
<p>Dấu chồng trong tiêu đề: Nguyễn Thị Thuỷ Tiên, Trần Hưng Đạo, Lê Hồng Phong, Điện Biên Phủ.</p>
<p class="cap">Trân trọng kính mời · nhãn chữ hoa giãn</p>
<small>Chú thích nhỏ 13px: Bảo quản nơi khô ráo, thoáng mát, tránh ánh nắng trực tiếp.</small>
</div></body></html>"""
    out = pathlib.Path(a.out)
    out.write_text(html, encoding="utf-8")
    print(f"-> {out}")
    if a.png:
        screenshot(out, out.with_suffix(".png"), 900)
        print(f"-> {out.with_suffix('.png')}")
    return 0


def cmd_scale(a):
    names = ["xs", "sm", "base", "md", "lg", "xl", "2xl", "3xl", "4xl", "5xl", "6xl"]
    start = 2 if a.steps >= 3 else 0
    print(f"Thang {a.ratio} từ cơ sở {a.base}px (--fs-base)\n")
    print(":root{")
    for i in range(a.steps):
        k = i - 2
        px = a.base * (a.ratio ** k)
        lh = 1.65 if px <= 18 else 1.5 if px <= 24 else 1.25 if px <= 40 else 1.12
        n = names[i] if i < len(names) else f"s{i}"
        print(f"  --fs-{n}: {px:.1f}px;  /* {px / 16:.3f}rem, line-height ~{lh} */")
    print("}")
    print("\nlàm tròn gợi ý: ", " / ".join(f"{round(a.base * (a.ratio ** (i - 2)))}" for i in range(a.steps)))
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("vncheck"); v.add_argument("fonts", nargs="*"); v.add_argument("--system", action="store_true"); v.add_argument("--filter", default=None)
    s = sub.add_parser("specimen"); s.add_argument("fonts", nargs="+"); s.add_argument("--out", default="specimen.html"); s.add_argument("--png", action="store_true")
    p = sub.add_parser("pair"); p.add_argument("--heading", required=True); p.add_argument("--body", required=True); p.add_argument("--out", default="pair.html"); p.add_argument("--png", action="store_true")
    c = sub.add_parser("scale"); c.add_argument("--base", type=float, default=16); c.add_argument("--ratio", type=float, default=1.25); c.add_argument("--steps", type=int, default=8)
    a = ap.parse_args()
    return {"vncheck": cmd_vncheck, "specimen": cmd_specimen, "pair": cmd_pair, "scale": cmd_scale}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
