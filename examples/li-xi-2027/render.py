"""Xuất bộ bao lì xì Tết Đinh Mùi 2027 từ li-xi-2027.html.

    python render.py            # xuất tất cả
    python render.py --debug    # thêm ảnh _debug có khung vùng an toàn (xanh lá)

Đầu ra (mỗi mẫu <id> = 1-son-kim, 2-hong-dao, 3-ngoc-luc):
    li-xi-2027_<id>_in.pdf               2 trang 198 x 246 mm: trang 1 hình in, trang 2 khuôn cắt/gấp (vector)
    li-xi-2027_<id>_in_300dpi.png        2339 x 2906 px, hình in trải phẳng (đã gồm tràn lề 3 mm)
    li-xi-2027_<id>_kiem-tra.png         hình in + khuôn + vùng an toàn, 150 dpi, để soát
    li-xi-2027_<id>_mat-truoc.png        1063 x 2008 px, mặt trước thành phẩm 9 x 17 cm, 300 dpi
    li-xi-2027_khuon-cat_300dpi.png      khuôn cắt/gấp nền trong suốt, chồng khít lên file _in_300dpi
    li-xi-2027_khuon-cat.svg             khuôn vector 198 x 246 mm, lớp CUT / FOLD / NOTE cho nhà in
    li-xi-2027_bo-3-mau_1080x1080.png    ảnh ghép cả bộ cho mạng xã hội
"""
import json
import io
import pathlib
import shutil
import subprocess
import sys

from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
SRC = (HERE / "li-xi-2027.html").as_uri()
OUT = HERE
IDS = ["1-son-kim", "2-hong-dao", "3-ngoc-luc"]
MM = 96 / 25.4
debug = "--debug" in sys.argv
sys.stdout.reconfigure(encoding="utf-8")
FFMPEG = shutil.which("ffmpeg") or (
    r"C:\Users\admin\AppData\Local\Microsoft\WinGet\Packages"
    r"\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.1-full_build\bin\ffmpeg.exe"
)


def px(mm, dpi):
    return round(mm / 25.4 * dpi)


def crop(tmp, out, w, h, dpi):
    subprocess.run([FFMPEG, "-loglevel", "error", "-y", "-i", str(tmp),
                    "-vf", f"crop={w}:{h}:0:0", "-dpi", str(dpi), str(out)], check=True)
    tmp.unlink()


def load(page, query):
    page.goto(f"{SRC}?{query}")
    page.evaluate("document.fonts.ready.then(() => 1)")
    page.wait_for_timeout(300)
    bad = page.evaluate(
        """() => [...document.fonts].filter(f => f.status === 'error').map(f => f.family + ' ' + f.weight + ' ' + f.style)"""
    )
    if bad:
        print("CẢNH BÁO: font chưa tải:", bad)


def shot(browser, query, w_mm, h_mm, dpi, out, transparent=False):
    pg = browser.new_page(viewport={"width": int(w_mm * MM) + 4, "height": int(h_mm * MM) + 4},
                          device_scale_factor=dpi / 96)
    load(pg, query)
    tmp = out.with_name(out.stem + "_tmp.png")
    pg.screenshot(path=str(tmp), omit_background=transparent)
    crop(tmp, out, px(w_mm, dpi), px(h_mm, dpi), dpi)
    pg.close()
    print("OK", out.name)


with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge")
    report = {}
    for i, tid in enumerate(IDS):
        base = OUT / f"li-xi-2027_{tid}"
        if debug:
            shot(b, f"view=sheet&t={i}&debug", 198, 246, 150, base.with_name(base.name + "_debug.png"))
            continue
        shot(b, f"view=sheet&t={i}", 198, 246, 300, base.with_name(base.name + "_in_300dpi.png"))
        shot(b, f"view=check&t={i}", 198, 246, 150, base.with_name(base.name + "_kiem-tra.png"))
        shot(b, f"view=front&t={i}", 90, 170, 300, base.with_name(base.name + "_mat-truoc.png"))

        pg = b.new_page()
        load(pg, f"view=print&t={i}")
        pg.pdf(path=str(base.with_name(base.name + "_in.pdf")), width="198mm", height="246mm",
               print_background=True, prefer_css_page_size=True)
        print("OK", base.name + "_in.pdf")
        load(pg, f"view=sheet&t={i}")
        report[tid] = pg.evaluate("measureSafe()")
        pg.close()

    if not debug:
        shot(b, "view=dieline", 198, 246, 300, OUT / "li-xi-2027_khuon-cat_300dpi.png", transparent=True)
        pg = b.new_page()
        load(pg, "view=dieline")
        svg = pg.evaluate("document.querySelector('svg.dieline').outerHTML")
        (OUT / "li-xi-2027_khuon-cat.svg").write_text('<?xml version="1.0" encoding="UTF-8"?>\n' + svg, encoding="utf-8")
        print("OK li-xi-2027_khuon-cat.svg")
        pg.close()
        pg = b.new_page(viewport={"width": 1080, "height": 1080})
        load(pg, "view=social")
        pg.screenshot(path=str(OUT / "li-xi-2027_bo-3-mau_1080x1080.png"), clip={"x": 0, "y": 0, "width": 1080, "height": 1080})
        print("OK li-xi-2027_bo-3-mau_1080x1080.png")
        pg.close()

        print("\nVùng an toàn (mm tới mép vùng an toàn; âm = lấn ra ngoài):")
        for tid, rows in report.items():
            worst = min(r["margin"] for r in rows if r["margin"] is not None)
            outs = [r for r in rows if not r["inside"]]
            print(f"  {tid}: {len(rows)} khối chữ, lề nhỏ nhất {worst} mm, ngoài vùng: {len(outs)}")
            for r in outs:
                print("    !", json.dumps(r, ensure_ascii=False))
    b.close()
