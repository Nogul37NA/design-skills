"""render_print.py - xuất file in từ trang HTML khổ mm: PNG 300 dpi đúng pixel + PDF vector + đo vùng an toàn.

Trang HTML cần: phần tử `.sheet` (canvas = thành phẩm + 2 x bleed) ở góc trên trái, đọc `?view=<tên>` và `?debug`
(xem mẫu ở references/specs.md, mục "Khai khổ trong HTML").

Ví dụ:
    py render_print.py thiep.html --trim 127x178 --views front,back --name thiep
    py render_print.py lixi.html  --trim 90x170  --views front --pdf-view print --safe 5 --debug

Đầu ra (cạnh file HTML, hoặc --out-dir):
    <name>_<view>_300dpi.png   đúng (trim+2*bleed) mm x 300/25.4 px, ghi 300 dpi
    <name>_in.pdf              khổ trim+2*bleed, mỗi .sheet một trang (từ ?view=print)
    log đo: khoảng cách ngắn nhất từ khối chữ tới mép cắt (mm) cho từng view

Cần: py -m pip install playwright (dùng Microsoft Edge có sẵn) và ffmpeg trong PATH để cắt đúng pixel + ghi dpi.
"""
import argparse
import pathlib
import shutil
import subprocess
import sys

MM = 96 / 25.4  # CSS px trên 1 mm

# Console Windows hay là cp1252: ép UTF-8 để in được tiếng Việt
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")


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


def mm_to_px300(mm: float) -> int:
    return round(mm * 300 / 25.4)


def find_ffmpeg():
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    base = pathlib.Path.home() / "AppData/Local/Microsoft/WinGet/Packages"
    for p in base.glob("Gyan.FFmpeg*/**/bin/ffmpeg.exe"):
        return str(p)
    return None


MEASURE_JS = """
([bleed, safe]) => {
  const mm = 96 / 25.4;
  const sheet = [...document.querySelectorAll('.sheet')].find(s => !s.hidden);
  if (!sheet) return {error: 'khong thay .sheet'};
  const sr = sheet.getBoundingClientRect();
  const W = sr.width / mm, H = sr.height / mm;
  const rows = [];
  const walker = document.createTreeWalker(sheet, NodeFilter.SHOW_TEXT);
  const seen = new Set();
  while (walker.nextNode()) {
    const t = walker.currentNode;
    if (!t.textContent.trim()) continue;
    const el = t.parentElement;
    if (seen.has(el) || el.closest('[data-print-ignore]')) continue;
    const cs = getComputedStyle(el);
    if (cs.visibility === 'hidden' || cs.display === 'none') continue;
    seen.add(el);
    const range = document.createRange(); range.selectNodeContents(t);
    const r = range.getBoundingClientRect();
    if (!r.width || !r.height) continue;
    const l = (r.left - sr.left) / mm - bleed, tp = (r.top - sr.top) / mm - bleed;
    const rt = W - bleed - (r.right - sr.left) / mm, bt = H - bleed - (r.bottom - sr.top) / mm;
    const d = Math.min(l, tp, rt, bt);
    rows.push({text: t.textContent.trim().slice(0, 28), d: Math.round(d * 10) / 10});
  }
  rows.sort((a, b) => a.d - b.d);
  return {W, H, rows};
}
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("html")
    ap.add_argument("--trim", required=True, help="thành phẩm WxH mm, ví dụ 127x178")
    ap.add_argument("--bleed", type=float, default=3.0)
    ap.add_argument("--safe", type=float, default=5.0, help="ngưỡng cảnh báo vùng an toàn (mm)")
    ap.add_argument("--views", default="", help="danh sách view PNG, cách nhau dấu phẩy (front,back). Rỗng = bỏ PNG")
    ap.add_argument("--pdf-view", default="print", help="view dùng cho PDF; '' = bỏ PDF")
    ap.add_argument("--name", default=None, help="tiền tố tên file đầu ra")
    ap.add_argument("--out-dir", default=None)
    ap.add_argument("--debug", action="store_true", help="thêm &debug (khung cắt/an toàn) và hậu tố _debug")
    a = ap.parse_args()

    src = pathlib.Path(a.html).resolve()
    out_dir = pathlib.Path(a.out_dir).resolve() if a.out_dir else src.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    name = a.name or src.stem
    tw, th = (float(x) for x in a.trim.lower().split("x"))
    cw, ch = tw + 2 * a.bleed, th + 2 * a.bleed
    pw, ph = mm_to_px300(cw), mm_to_px300(ch)
    suffix = "_debug" if a.debug else ""
    extra = "&debug" if a.debug else ""
    ffmpeg = find_ffmpeg()
    scale = 300 / 96

    views = [v for v in a.views.split(",") if v]
    if views and not ffmpeg:
        print("CẢNH BÁO: không có ffmpeg: PNG sẽ không được cắt chính xác và không ghi 300 dpi.")

    warn = 0
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("Thiếu Playwright. Cài: python -m pip install playwright (Windows: py -m pip install playwright)")
    with sync_playwright() as p:
        b = _launch_browser(p)
        # viewport lớn hơn canvas một chút để không bị cắt do làm tròn
        vw, vh = int(cw * MM) + 8, int(ch * MM) + 8
        pg = b.new_page(viewport={"width": vw, "height": vh}, device_scale_factor=scale)

        def load(view):
            pg.goto(f"{src.as_uri()}?view={view}{extra}")
            pg.evaluate("document.fonts.ready")
            pg.wait_for_timeout(400)

        for v in views:
            load(v)
            out = out_dir / f"{name}_{v}_300dpi{suffix}.png"
            tmp = out.with_name(out.stem + "_tmp.png")
            pg.screenshot(path=str(tmp))
            if ffmpeg:
                subprocess.run([ffmpeg, "-loglevel", "error", "-y", "-i", str(tmp),
                                "-vf", f"crop={pw}:{ph}:0:0", "-dpi", "300", str(out)], check=True)
                tmp.unlink()
            else:
                tmp.replace(out)
            m = pg.evaluate(MEASURE_JS, [a.bleed, a.safe])
            if "error" in m:
                print(f"[{v}] {m['error']}")
            else:
                low = [r for r in m["rows"] if r["d"] < a.safe]
                closest = m["rows"][0] if m["rows"] else None
                print(f"OK {out.name}  {pw}x{ph}px  canvas {m['W']:.1f}x{m['H']:.1f}mm")
                if closest:
                    print(f"   gần mép nhất: {closest['d']} mm ({closest['text']!r})")
                for r in low:
                    warn += 1
                    print(f"   ⚠ {r['d']} mm < {a.safe} mm: {r['text']!r}")

        if a.pdf_view and not a.debug:
            load(a.pdf_view)
            out = out_dir / f"{name}_in.pdf"
            pg.pdf(path=str(out), width=f"{cw}mm", height=f"{ch}mm",
                   print_background=True, prefer_css_page_size=True)
            print(f"OK {out.name}  {cw:.1f}x{ch:.1f}mm (Chrome làm tròn ~0,1 mm, nằm trong bleed)")
        b.close()
    if warn:
        print(f"\n{warn} khối chữ nằm trong vùng {a.safe} mm sát mép: kiểm tra lại.")
    return 1 if warn else 0


if __name__ == "__main__":
    sys.exit(main())
