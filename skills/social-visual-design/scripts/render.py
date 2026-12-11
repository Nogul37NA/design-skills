#!/usr/bin/env python3
"""Chup mot file HTML thanh PNG/JPG dung kich thuoc bang Playwright (Chromium).

Cai dat (nguoi dung tu chay mot lan, skill khong tu cai):
    pip install playwright
    playwright install chromium

Dung:
    python render.py input.html out.png --width 1080 --height 1350
    python render.py input.html out.jpg --width 1200 --height 630 --quality 90
    python render.py input.html out.png --width 1080 --height 1920 --scale 2   # file 2160x3840

Ghi chu:
- Dinh dang theo duoi file out: .png | .jpg/.jpeg
- Canvas phai co kich thuoc co dinh (px) trong HTML; script dat viewport = width x height.
- Doi document.fonts.ready + anh load xong truoc khi chup (them --wait ms neu can).
- Neu duong dan file la URL (http/https/file) se dung nguyen; neu la duong dan may thi doi sang file://.
- Co --debug de them class "debug" len <body> (hien safe zone trong template).
"""
import argparse
import pathlib
import struct
import sys


def png_size(path):
    with open(path, "rb") as f:
        head = f.read(24)
    return struct.unpack(">II", head[16:24])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("html", help="file HTML hoac URL")
    ap.add_argument("output", help="file dau ra .png/.jpg")
    ap.add_argument("--width", type=int, required=True, help="rong CSS px cua canvas")
    ap.add_argument("--height", type=int, required=True, help="cao CSS px cua canvas")
    ap.add_argument("--scale", type=float, default=1.0, help="device scale factor (mac dinh 1)")
    ap.add_argument("--quality", type=int, default=90, help="chat luong JPG 1-100")
    ap.add_argument("--wait", type=int, default=300, help="ms cho them sau khi load (mac dinh 300)")
    ap.add_argument("--transparent", action="store_true", help="PNG nen trong suot (can html nen trong suot)")
    ap.add_argument("--debug", action="store_true", help="them class 'debug' vao <body>")
    args = ap.parse_args()

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("Thieu playwright. Chay: pip install playwright && playwright install chromium")

    out = pathlib.Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    ext = out.suffix.lower()
    if ext not in (".png", ".jpg", ".jpeg"):
        sys.exit("Duoi file dau ra phai la .png, .jpg hoac .jpeg")

    src = args.html
    if not src.lower().startswith(("http://", "https://", "file://")):
        p = pathlib.Path(src).resolve()
        if not p.exists():
            sys.exit(f"Khong thay file: {p}")
        src = p.as_uri()

    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        ctx = browser.new_context(
            viewport={"width": args.width, "height": args.height},
            device_scale_factor=args.scale,
        )
        page = ctx.new_page()
        page.goto(src, wait_until="networkidle")
        page.evaluate("document.fonts.ready.then(() => true)")
        page.evaluate(
            "Promise.all([...document.images].map(i => i.complete ? 0 : new Promise(r => {i.onload = i.onerror = r;})))"
        )
        if args.debug:
            page.evaluate("document.body.classList.add('debug')")
        page.wait_for_timeout(args.wait)

        # canh bao neu noi dung tran canvas hoac font roi ve mac dinh
        info = page.evaluate(
            "({sw: document.documentElement.scrollWidth, sh: document.documentElement.scrollHeight})"
        )
        if info["sw"] > args.width or info["sh"] > args.height:
            print(f"CANH BAO: noi dung {info['sw']}x{info['sh']} lon hon canvas {args.width}x{args.height}", file=sys.stderr)

        opts = {"path": str(out), "clip": {"x": 0, "y": 0, "width": args.width, "height": args.height}}
        if ext == ".png":
            opts["type"] = "png"
            opts["omit_background"] = args.transparent
        else:
            opts["type"] = "jpeg"
            opts["quality"] = max(1, min(100, args.quality))
        page.screenshot(**opts)
        browser.close()

    size_kb = out.stat().st_size / 1024
    dim = ""
    if ext == ".png":
        w, h = png_size(out)
        dim = f"{w}x{h}px, "
        exp = (round(args.width * args.scale), round(args.height * args.scale))
        if (w, h) != exp:
            print(f"CANH BAO: kich thuoc {w}x{h} khac mong doi {exp[0]}x{exp[1]}", file=sys.stderr)
    print(f"OK {out} ({dim}{size_kb:.0f} KB)")


if __name__ == "__main__":
    main()
