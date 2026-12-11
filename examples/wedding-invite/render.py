"""Xuất thiệp cưới từ thiep-cuoi.html.

    python render.py            # xuất tất cả
    python render.py --debug    # thêm khung vùng an toàn (đỏ = mép cắt, xanh = vùng an toàn) vào ảnh _debug

Đầu ra:
    thiep-cuoi_in_5x7_mat-truoc_300dpi.png   1571 x 2173 px (133 x 184 mm, đã gồm tràn lề 3 mm)
    thiep-cuoi_in_5x7_mat-sau_300dpi.png
    thiep-cuoi_in_5x7.pdf                    2 trang, vector, 133 x 184 mm
    thiep-cuoi_dien-thoai_1080x1920.png
"""
import pathlib
import shutil
import subprocess
import sys

from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
SRC = (HERE / "thiep-cuoi.html").as_uri()
DPI_SCALE = 300 / 96  # 1 CSS px = 1/96 inch
debug = "--debug" in sys.argv
FFMPEG = shutil.which("ffmpeg") or (
    r"C:\Users\admin\AppData\Local\Microsoft\WinGet\Packages"
    r"\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.1-full_build\bin\ffmpeg.exe"
)


def crop_300dpi(tmp, out):
    """Cắt đúng 1571 x 2173 px (133 x 184 mm) và ghi 300 dpi vào file PNG."""
    subprocess.run([FFMPEG, "-loglevel", "error", "-y", "-i", str(tmp),
                    "-vf", "crop=1571:2173:0:0", "-dpi", "300", str(out)], check=True)
    tmp.unlink()


def load(page, view, extra=""):
    page.goto(f"{SRC}?view={view}{extra}")
    page.evaluate("document.fonts.ready")
    page.wait_for_timeout(400)
    bad = page.evaluate(
        """() => ['Great Vibes','Playfair Display'].filter(f => !document.fonts.check(`16px "${f}"`, 'Ắ Ệ Ữ'))"""
    )
    if bad:
        print("CẢNH BÁO: font chưa tải:", bad)


with sync_playwright() as p:
    b = p.chromium.launch(channel="msedge")
    suffix = "_debug" if debug else ""
    extra = "&debug" if debug else ""

    pg = b.new_page(viewport={"width": 504, "height": 696}, device_scale_factor=DPI_SCALE)
    for view, name in (("front", "mat-truoc"), ("back", "mat-sau")):
        load(pg, view, extra)
        out = HERE / f"thiep-cuoi_in_5x7_{name}_300dpi{suffix}.png"
        tmp = out.with_name(out.stem + "_tmp.png")
        pg.screenshot(path=str(tmp))  # 504 x 696 CSS px x 3.125 = 1575 x 2175, thẻ ở góc trên trái
        crop_300dpi(tmp, out)
        print("OK", out.name)

    if not debug:
        load(pg, "print")
        out = HERE / "thiep-cuoi_in_5x7.pdf"
        pg.pdf(path=str(out), width="133mm", height="184mm", print_background=True, prefer_css_page_size=True)
        print("OK", out.name)

    pm = b.new_page(viewport={"width": 1080, "height": 1920})
    load(pm, "mobile", extra)
    out = HERE / f"thiep-cuoi_dien-thoai_1080x1920{suffix}.png"
    pm.screenshot(path=str(out), clip={"x": 0, "y": 0, "width": 1080, "height": 1920})
    print("OK", out.name)
    b.close()
