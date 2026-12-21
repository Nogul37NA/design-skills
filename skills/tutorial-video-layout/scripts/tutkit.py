#!/usr/bin/env python3
"""tutkit.py - dựng video hướng dẫn dọc 9:16 bố cục 2 tầng / 3 tầng từ spec.json.

    python tutkit.py check spec.json
    python tutkit.py sheet spec.json --out xem.jpg --draft
    python tutkit.py build spec.json --out tutorial.mp4

Cần: Python 3.9+, Pillow, numpy, ffmpeg.
"""
import argparse, json, math, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
try:
    from PIL import Image, ImageDraw, ImageFont, ImageOps
except ImportError:
    sys.exit("Thiếu thư viện: pip install pillow")

IMG = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
TMP = None


def die(m): sys.exit("LỖI: " + m)
def run(cmd):
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode: die("ffmpeg: " + r.stderr.decode("utf8", "replace")[-400:])
    return r.stdout


def font(size, path=None):
    for p in (path, "C:/Windows/Fonts/segoeuib.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        if p and os.path.exists(p): return ImageFont.truetype(p, max(8, round(size)))
    die("không thấy font chữ tiếng Việt")


def parse_srt(path):
    s = Path(path).read_text("utf-8-sig").replace("\r", "")
    out = []
    for blk in re.split(r"\n\s*\n", s):
        m = re.search(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)", blk)
        if not m: continue
        t0 = int(m[1]) * 3600 + int(m[2]) * 60 + int(m[3]) + int(m[4]) / 1000
        t1 = int(m[5]) * 3600 + int(m[6]) * 60 + int(m[7]) + int(m[8]) / 1000
        txt = " ".join(blk[blk.index("-->"):].split("\n")[1:]).strip()
        if txt: out.append({"start": t0, "end": t1, "text": txt})
    return out


class Clip:
    def __init__(self, item, base_dir, w, h, fps, dur):
        if isinstance(item, dict):
            p = base_dir / item["src"]; tin = float(item.get("in", 0))
        else:
            p = base_dir / str(item); tin = 0.0
        if not p.exists(): die(f"không thấy tệp {p}")
        self.w, self.h, self.fps = w, h, fps
        self.video = p.suffix.lower() not in IMG
        if not self.video:
            im = ImageOps.exif_transpose(Image.open(p)).convert("RGB")
            s = max(w / im.width, h / im.height); cw, ch = w / s, h / s
            x0, y0 = max(0.0, (im.width - cw) / 2), max(0.0, (im.height - ch) * 0.16)
            self.im = im.resize((w, h), Image.LANCZOS, box=(x0, y0, min(im.width, x0 + cw), min(im.height, y0 + ch)))
        else:
            d = Path(tempfile.mkdtemp(dir=TMP))
            vf = f"fps={fps},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}:(iw-{w})/2:(ih-{h})*0.18"
            run(["ffmpeg", "-v", "error", "-ss", str(tin), "-t", str(dur + 0.5), "-i", str(p), "-an", "-vf", vf, "-q:v", "2", str(d / "%06d.jpg")])
            self.files = sorted(d.iterdir())
            if not self.files: die(f"{p.name}: không đọc được khung hình")

    def get(self, t):
        if not self.video: return self.im
        i = max(0, min(len(self.files) - 1, int(t * self.fps)))
        return Image.open(self.files[i]).convert("RGB")


def load_spec(path):
    p = Path(path).resolve()
    if not p.exists(): die(f"không thấy {path}")
    return json.loads(p.read_text("utf-8")), p.parent


def cmd_check(a):
    spec, base = load_spec(a.spec); errs = []
    if spec.get("layout", "3tier") not in ("2tier", "3tier"): errs.append("layout phải là 2tier hoặc 3tier")
    for k in ("top", "screen"):
        v = spec.get(k)
        if not v: errs.append(f"thiếu trường {k}")
        else:
            fp = base / (v["src"] if isinstance(v, dict) else v)
            if not fp.exists(): errs.append(f"không thấy tệp {k}: {fp}")
    if spec.get("srt") and not (base / spec["srt"]).exists(): errs.append(f"không thấy srt: {spec['srt']}")
    if spec.get("audio") and not (base / spec["audio"]).exists(): errs.append(f"không thấy audio: {spec['audio']}")
    if errs:
        for e in errs: print("❌", e)
        sys.exit(1)
    print("OK: spec hợp lệ")


def build_frames(spec, base, draft=False):
    W, H = (int(x) for x in spec.get("size", "1080x1920").lower().split("x"))
    if draft: W, H = W // 4 * 2, H // 4 * 2
    fps = int(spec.get("fps", 30)); dur = float(spec.get("duration", 6.0)); lay = spec.get("layout", "3tier")
    if lay == "2tier":
        h_top, h_bar, h_brand, h_safe = round(H * .38), round(H * .08), 0, round(H * .12)
        h_scr = H - h_top - h_bar - h_safe
    else:
        # 3tier TikTok/Reels-safe: brand strip sits right below caption bar (safe zone), bottom toolbar stays 100% visible above safe margin
        h_top, h_bar, h_brand, h_safe = round(H * .27), round(H * .07), round(H * .105), round(H * .135)
        h_scr = H - h_top - h_bar - h_brand - h_safe
    c_top = Clip(spec["top"], base, W, h_top, fps, dur)
    c_scr = Clip(spec["screen"], base, W, h_scr, fps, dur)
    caps = parse_srt(base / spec["srt"]) if spec.get("srt") else spec.get("captions", [])
    ptrs = spec.get("pointers", []); br = spec.get("brand", {}); accent = br.get("accent", "#F5C451")
    av = None
    if h_brand and br.get("avatar") and (base / br["avatar"]).exists():
        av_s = round(h_brand * .74); av = ImageOps.fit(Image.open(base / br["avatar"]).convert("RGB"), (av_s, av_s))
        mk = Image.new("L", (av_s * 2, av_s * 2), 0); ImageDraw.Draw(mk).ellipse((0, 0, av_s * 2 - 1, av_s * 2 - 1), fill=255)
        av.putalpha(mk.resize((av_s, av_s), Image.LANCZOS))
    f_cap = font(W * .044); f_br = font(W * .048); f_role = font(W * .032); f_cta = font(W * .034); f_ptr = font(W * .040)

    def frame(t):
        im = Image.new("RGB", (W, H), "#0B0E15")
        im.paste(c_top.get(t), (0, 0))
        y_scr = h_top + h_bar + h_brand
        im.paste(c_scr.get(t), (0, y_scr))
        dr = ImageDraw.Draw(im)
        # Clean dark caption bar (no neon divider lines; subtle surface contrast)
        dr.rectangle((0, h_top, W, h_top + h_bar), fill="#0B0E15")
        txt = next((c["text"] for c in caps if c["start"] <= t <= c["end"]), "")
        if txt:
            fc = f_cap
            if fc.getlength(txt) > W * .92: fc = font(W * .044 * (W * .92) / fc.getlength(txt))
            dr.text((W / 2, h_top + h_bar / 2), txt, font=fc, fill="#F8FAFC", anchor="mm")
        # 3tier compact brand strip in safe middle zone (never obscured by TikTok/Reels bottom 20% UI)
        if h_brand:
            yb = h_top + h_bar
            dr.rectangle((0, yb, W, yb + h_brand), fill="#131926")
            tx = W * .08
            if av:
                im.paste(av, (round(W * .06), yb + (h_brand - av.height) // 2), av); tx = W * .06 + av.width + W * .035
            dr.text((tx, yb + h_brand * .32), br.get("name", "EDIT & DESIGN"), font=f_br, fill=accent, anchor="lm")
            sub_txt = br.get("cta") or br.get("role") or ""
            if sub_txt: dr.text((tx, yb + h_brand * .70), sub_txt, font=f_cta, fill="#CBD5E1", anchor="lm")
        # Animated pointer callouts (feed-legible >= 40px at 1080p, 12px+ clearance)
        for pt in ptrs:
            if pt["start"] <= t <= pt["end"]:
                u = t - pt["start"]; bob = math.sin(u * 9) * W * .009
                px, py = pt["x"] * W, pt["y"] * H; r = W * .020 * (1 + .20 * abs(math.sin(u * 6)))
                dr.ellipse((px - r * 1.5, py - r * 1.5, px + r * 1.5, py + r * 1.5), outline=accent, width=max(3, W // 220))
                dr.ellipse((px - r * .45, py - r * .45, px + r * .45, py + r * .45), fill=accent)
                ay = py + r * 2.1 + bob
                dr.polygon([(px, ay), (px - W * .028, ay + W * .045), (px + W * .028, ay + W * .045)], fill=accent, outline="#0B0E15")
                if pt.get("label"):
                    lb = pt["label"]; bw = f_ptr.getlength(lb) + W * .06; bh = W * .068
                    py0 = ay + W * .058
                    dr.rounded_rectangle((px - bw / 2, py0, px + bw / 2, py0 + bh), radius=10, fill="#0F172A", outline=accent, width=2)
                    dr.text((px, py0 + bh / 2), lb, font=f_ptr, fill="#F8FAFC", anchor="mm")
        return im
    return W, H, fps, dur, frame


def cmd_render(a, is_sheet=False):
    global TMP
    spec, base = load_spec(a.spec); TMP = tempfile.mkdtemp(prefix="tutkit-")
    try:
        W, H, fps, dur, frame = build_frames(spec, base, a.draft); n = round(dur * fps)
        if is_sheet:
            k = a.frames; cw = round(1500 / min(k, 8)); ch = round(cw * H / W); rows = math.ceil(k / 8)
            S = Image.new("RGB", (cw * min(k, 8), ch * rows), "#555555")
            for i in range(k):
                t = (n - 1) / fps * i / max(1, k - 1)
                S.paste(frame(t).resize((cw - 4, ch - 4), Image.LANCZOS), (i % 8 * cw + 2, i // 8 * ch + 2))
            Path(a.out).parent.mkdir(parents=True, exist_ok=True); S.save(a.out, quality=90); print(f"Bảng xem: {a.out} ({dur:.2f}s)")
        else:
            Path(a.out).parent.mkdir(parents=True, exist_ok=True)
            au = ["-i", str(base / spec["audio"])] if spec.get("audio") else []
            am = ["-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "192k", "-shortest"] if au else []
            p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", *au, *am,
                                  "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(a.out)], stdin=subprocess.PIPE, stderr=subprocess.PIPE)
            for i in range(n): p.stdin.write(frame(i / fps).tobytes())
            p.stdin.close()
            if p.wait(): die("ffmpeg: " + p.stderr.read().decode("utf8", "replace")[-400:])
            print(f"Đã dựng: {a.out} ({W}x{H}, {dur:.2f}s)")
    finally:
        shutil.rmtree(TMP, ignore_errors=True)


def main():
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"): s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Dựng video hướng dẫn dọc 9:16 bố cục 2 tầng / 3 tầng")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check", help="kiểm tra spec.json"); c.add_argument("spec")
    s = sub.add_parser("sheet", help="xuất bảng khung hình xem nhanh"); s.add_argument("spec"); s.add_argument("--out", required=True); s.add_argument("--frames", type=int, default=8); s.add_argument("--draft", action="store_true")
    b = sub.add_parser("build", help="dựng MP4 hoàn chỉnh"); b.add_argument("spec"); b.add_argument("--out", required=True); b.add_argument("--draft", action="store_true")
    a = ap.parse_args()
    if a.cmd == "check": cmd_check(a)
    elif a.cmd == "sheet": cmd_render(a, is_sheet=True)
    else: cmd_render(a, is_sheet=False)


if __name__ == "__main__": main()
