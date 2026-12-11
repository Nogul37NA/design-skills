"""Xuất index.html -> christmas-2026.mp4 (1080x1920, 30fps, 8s), từng frame tất định qua window.seek(t).

Cần (cài một lần):
    py -m pip install playwright      # chỉ thư viện; dùng Microsoft Edge có sẵn, không tải Chromium
    winget install Gyan.FFmpeg        # rồi mở terminal mới để PATH có ffmpeg
Chạy:
    py export_mp4.py              # mặc định xanh hoàng gia -> christmas-2026.mp4
    py export_mp4.py red          # theme: red | pine | snow -> christmas-2026-<theme>.mp4
"""
import pathlib
import shutil
import subprocess
import sys

from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
THEME = sys.argv[1] if len(sys.argv) > 1 else ""
SRC = (HERE / "index.html").as_uri() + "?export" + (f"&theme={THEME}" if THEME else "")
OUT = HERE / (f"christmas-2026-{THEME}.mp4" if THEME else "christmas-2026.mp4")
W, H = 1080, 1920

ffmpeg = shutil.which("ffmpeg")
if not ffmpeg:
    sys.exit("Không thấy ffmpeg trong PATH. Cài: winget install Gyan.FFmpeg rồi mở terminal mới.")

with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge")
    page = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
    page.goto(SRC, wait_until="networkidle")
    page.evaluate("document.fonts.ready.then(() => true)")
    fps = page.evaluate("window.fps")
    duration = page.evaluate("window.duration")
    frames = round(fps * duration)

    enc = subprocess.Popen(
        [ffmpeg, "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(fps), "-i", "-",
         "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p",
         "-movflags", "+faststart", str(OUT)],
        stdin=subprocess.PIPE,
    )
    for i in range(frames):
        page.evaluate(f"window.seek({i / fps})")
        enc.stdin.write(page.screenshot(type="png", clip={"x": 0, "y": 0, "width": W, "height": H}))
        if i % 30 == 0:
            print(f"frame {i}/{frames}")
    enc.stdin.close()
    code = enc.wait()
    # Ảnh bìa = khung đã đủ nội dung (trước đoạn mờ dần), để ảnh xem trước không bị trống
    cover = OUT.with_suffix(".jpg")
    page.evaluate(f"window.seek({duration - 0.8})")
    page.screenshot(path=str(cover), type="jpeg", quality=92, clip={"x": 0, "y": 0, "width": W, "height": H})
    browser.close()

if code != 0:
    sys.exit(f"ffmpeg lỗi (mã {code})")

# Gắn ảnh bìa vào MP4 (thumbnail cho trình xem hỗ trợ attached_pic)
tmp = OUT.with_name(OUT.stem + ".tmp.mp4")
subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-i", str(OUT), "-i", str(cover),
                "-map", "0", "-map", "1", "-c", "copy", "-disposition:v:1", "attached_pic",
                "-movflags", "+faststart", str(tmp)], check=True)
tmp.replace(OUT)
print("Xong:", OUT, "+", cover.name)
