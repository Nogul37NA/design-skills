"""Phần dùng chung: ghép nhiều lớp chuyển động thành MP4, hoặc xuất từng lớp + spec.json cho capkit.py.

Không chạy trực tiếp. Được dùng bởi memkit.py (photo-memory-video), beatkit.py (beat-sync-editing),
shapekit.py (shape-motion-graphics), puppetkit.py (photo-puppet-animation).

Mỗi lớp là một hàm thời gian -> ảnh RGBA cỡ khung. Chuyển động được dựng sẵn vào clip .mov trong suốt
vì keyframe trên lớp hình của CapCut 10 từng đặt sai chỗ (references/loi-da-gap.md).
"""
import json
import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

try:
    import cv2
except ImportError:
    class _NoCv2:  # --help vẫn chạy; chỉ báo khi thật sự cần dựng hình
        def __getattr__(self, name):
            if name.startswith("__"):
                raise AttributeError(name)
            sys.exit("LỖI: cần OpenCV. Cài: python -m pip install opencv-python")
    cv2 = _NoCv2()

sys.path.insert(0, str(Path(__file__).resolve().parent))
import capkit  # noqa: E402

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

IMG = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
FONT = "C:/Windows/Fonts/segoeuib.ttf"
SR = 22050


def die(m): sys.exit("LỖI: " + m)
def clamp(v, a=0.0, b=1.0): return max(a, min(b, v))
def seg(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= a)
def mix(a, b, p): return a + (b - a) * p
def e_in(p): return p ** 3
def e_out(p): return 1 - (1 - p) ** 3
def e_io(p): return 4 * p ** 3 if p < 0.5 else 1 - (2 - 2 * p) ** 3 / 2
def e_expo(p): return 1 - 2 ** (-10 * p) if p < 1 else 1.0
def e_back(p): return 1 + 2.70158 * (p - 1) ** 3 + 1.70158 * (p - 1) ** 2


def damped(t, freq=5.0, decay=6.0):
    """Rung tắt dần sau va chạm, t tính từ lúc chạm (giây). freq 5 = đổi chiều mỗi 3 khung hình ở 30 hình/giây."""
    return math.exp(-decay * t) * math.cos(2 * math.pi * freq * t) if t >= 0 else 0.0


def rgb(h):
    h = h.strip().lstrip("#")
    if len(h) != 6: die(f"màu phải có dạng #RRGGBB, nhận '{h}'")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def run(cmd):
    r = subprocess.run([str(c) for c in cmd], capture_output=True)
    if r.returncode: die("ffmpeg: " + r.stderr.decode("utf8", "replace")[-400:])
    return r.stdout


def media_dur(path):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]).decode().strip() or 0)


# ------------------------------------------------------------------ ảnh: mảng RGBA uint8, màu đã nhân alpha
def premul(a):
    al = a[..., 3]
    if al.min() == 255: return a
    return cv2.multiply(a, cv2.merge([al, al, al, np.full_like(al, 255)]), scale=1 / 255)


def unmul(a):
    al = a[..., 3]
    return cv2.divide(a, cv2.merge([al, al, al, np.full_like(al, 255)]), scale=255)  # chia cho 0 ra 0


def from_pil(im): return premul(np.array(im.convert("RGBA")))


def load(path, keep=False):
    p = Path(path)
    if not p.is_file(): die(f"không thấy tệp {path}")
    if p.suffix.lower() not in IMG: die(f"{p.name}: cần ảnh, không phải clip")
    im = ImageOps.exif_transpose(Image.open(p))
    if keep and im.mode not in ("RGBA", "LA", "P"):
        die(f"{p.name}: cần PNG đã tách nền (có kênh trong suốt)")
    return from_pil(im)


def blank(W, H, color=None):
    a = np.zeros((H, W, 4), np.uint8)
    if color: a[:] = (*rgb(color), 255)
    return a


def over(bg, fg):
    """Đặt fg lên bg (cả hai đã nhân alpha)."""
    if not fg[..., 3].any(): return bg
    inv = 255 - fg[..., 3]
    return cv2.add(fg, cv2.multiply(bg, cv2.merge([inv] * 4), scale=1 / 255))


def fade(a, k):
    return a if k >= 0.999 else cv2.convertScaleAbs(a, alpha=max(0.0, k))


def cover(a, W, H, focus=0.5, name=""):
    """Cắt ảnh lấp đầy khung W x H. focus 0 = giữ phần trên, 1 = phần dưới."""
    h, w = a.shape[:2]
    s = max(W / w, H / h)
    if s > 1.6 and name: print(f"  cảnh báo: {name} nhỏ ({w}x{h}), phóng {s:.1f} lần sẽ mờ")
    cw, ch = W / s, H / s
    x, y = round((w - cw) / 2), round((h - ch) * focus)
    return cv2.resize(a[y:y + round(ch), x:x + round(cw)], (W, H), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)


def place(a, W, H, cx, cy, scale=1.0, rot=0.0, edge=False):
    """Đặt ảnh lên khung trống: tâm (cx, cy) px, phóng scale lần, xoay rot độ (dương là thuận kim đồng hồ)."""
    if scale <= 0.002: return blank(W, H)
    while scale < 0.5 and min(a.shape[:2]) > 8:  # thu nhỏ nhiều: hạ mẫu trước để không răng cưa
        a = cv2.resize(a, (max(1, a.shape[1] // 2), max(1, a.shape[0] // 2)), interpolation=cv2.INTER_AREA)
        scale *= 2
    h, w = a.shape[:2]
    M = cv2.getRotationMatrix2D(((w - 1) / 2, (h - 1) / 2), -rot, scale)
    M[0, 2] += cx - (w - 1) / 2
    M[1, 2] += cy - (h - 1) / 2
    return cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR,
                          borderMode=cv2.BORDER_REPLICATE if edge else cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))


def cover_rot(W, H, rot):
    """Phải phóng bao nhiêu lần để ảnh xoay rot độ vẫn kín khung."""
    r = abs(math.radians(rot))
    return max((W * math.cos(r) + H * math.sin(r)) / W, (W * math.sin(r) + H * math.cos(r)) / H)


def blur_time(fn, t, dt, n):
    """Nhoè chuyển động: trung bình n khung con trong dt giây."""
    if n <= 1: return fn(t)
    acc = None
    for i in range(n):
        f = fn(t + dt * (i / n - 0.5))
        acc = np.zeros(f.shape, np.float32) if acc is None else acc
        cv2.accumulate(f, acc)
    return cv2.convertScaleAbs(acc, alpha=1 / n)


def glow(a, color, r, gain=1.5):
    """Quầng sáng quanh phần không trong suốt."""
    m = cv2.GaussianBlur(a[..., 3], (0, 0), r).astype(np.float32) / 255 * gain
    m = np.clip(m, 0, 1)[..., None]
    g = np.concatenate([m * np.array(rgb(color), np.float32), m * 255], axis=2).astype(np.uint8)
    return over(g, a)


class Clip:
    """Ảnh hoặc clip lấp đầy khung. at(giây) trả về mảng RGBA; hết clip thì giữ khung cuối."""

    def __init__(self, path, W, H, fps, start=0.0, dur=None, focus=0.5):
        self.path = Path(path)
        if not self.path.is_file(): die(f"không thấy tệp {path}")
        self.photo, self.fps = self.path.suffix.lower() in IMG, fps
        if self.photo:
            self.im = cover(load(path), W, H, focus, self.path.name)
            self.im[..., 3] = 255
            return
        vf = f"fps={fps},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}:(iw-ow)/2:(ih-oh)*{focus},scale=out_color_matrix=bt601:out_range=pc"  # JPG luôn đọc theo BT.601
        self.tmp = tempfile.TemporaryDirectory()
        run(["ffmpeg", "-v", "error", "-ss", start, *(["-t", dur + 1 / fps] if dur else []), "-i", path,
             "-vf", vf, "-q:v", "2", Path(self.tmp.name) / "%05d.jpg"])
        self.files = sorted(Path(self.tmp.name).iterdir())
        if not self.files: die(f"{self.path.name}: không đọc được khung hình nào từ giây {start}")
        self.last = (None, None)

    def at(self, t):
        if self.photo: return self.im
        i = int(clamp(round(t * self.fps), 0, len(self.files) - 1))
        if self.last[0] != i: self.last = (i, np.array(Image.open(self.files[i]).convert("RGBA")))
        return self.last[1]


# ------------------------------------------------------------------ nhịp nhạc
def detect_beats(path, start=0.0, dur=180):
    """Trả (BPM, [giây của phách]). Tự tương quan tìm nhịp, rồi dò pha khớp nhất."""
    if not Path(path).is_file(): die(f"không thấy nhạc {path}")
    x = np.frombuffer(run(["ffmpeg", "-v", "error", "-ss", start, "-t", dur, "-i", path, "-ac", "1", "-ar", SR, "-f", "s16le", "-"]),
                      "<i2").astype(np.float32) / 32768
    hop, n = 256, 1024
    if len(x) < SR * 2: die("nhạc ngắn hơn 2 giây, không dò được nhịp")
    X = np.lib.stride_tricks.sliding_window_view(np.pad(x, (n // 2, n)), n)[::hop] * np.hanning(n)
    S = np.log1p(np.abs(np.fft.rfft(X, axis=1)) * 10)
    on = np.maximum(0, np.diff(S, axis=0, prepend=S[:1])).sum(1)
    on = np.maximum(0, on - np.convolve(on, np.ones(43) / 43, "same"))
    on /= on.std() + 1e-9
    r, idx = SR / hop, np.arange(len(on))
    best, lag = -1.0, 0.0
    for L in np.arange(r * 60 / 185, r * 60 / 65, 0.1):
        s = sum(np.interp(idx + m * L, idx, on, right=0) @ on / m for m in (1, 2, 4, 8))
        s *= math.exp(-0.5 * (math.log2(60 * r / L / 120) / 0.9) ** 2)
        if s > best: best, lag = s, L
    def comb(L, p): return np.interp(np.arange(p, len(on) - 1, L), idx, on).mean()
    score, lag, ph = max((comb(L, p), L, p) for L in np.linspace(lag * 0.992, lag * 1.008, 33) for p in np.arange(0, lag, 0.5))
    return 60 * r / lag, [float(v) for v in np.arange(ph, len(on) - 1, lag) / r], on, r


# ------------------------------------------------------------------ chữ xem thử trong MP4 (trong CapCut là chữ sửa được)
def draw_text(W, H, tx):
    tx = {**capkit.DEFAULT_TEXT, "font": FONT, **tx}
    unit = capkit.font_unit(tx["font"]) * W
    text, _ = capkit.wrap(tx["text"], tx["font"], tx["size"], tx["width"] * W, unit)  # ngắt dòng y như bản CapCut
    f = ImageFont.truetype(tx["font"], max(8, round(tx["size"] * unit)))
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    sw = 0 if tx.get("stroke", "#000000") is None else max(1, round(f.size * 0.05))
    d.multiline_text((tx["x"] * W, tx["y"] * H), text, font=f, fill=tx.get("color", "#FFFFFF"),
                     anchor="mm", align="center", stroke_width=sw, stroke_fill=tx.get("stroke", "#000000") if sw else None)
    return from_pil(im)


# ------------------------------------------------------------------ dự án
class Layer:
    def __init__(self, name, start, dur, fn=None, src=None, zoom=None, src_in=0.0, still=False):
        """fn(t) với t tính từ đầu lớp. still: lớp đứng yên, xuất PNG thay vì clip. src: tệp gốc, dùng thẳng trong CapCut thay vì dựng lại (chỉ cho cảnh nền)."""
        self.name, self.start, self.dur, self.fn, self.src, self.zoom, self.src_in, self.still = name, start, dur, fn, src, zoom, src_in, still


class Show:
    """scenes: lớp nền nối tiếp nhau, kín khung. overlays: lớp trong suốt, viết sau nằm trên."""

    def __init__(self, W, H, fps, name="video"):
        self.W, self.H, self.fps, self.name = W, H, fps, name
        self.scenes, self.overlays, self.texts, self.audio, self.post = [], [], [], [], None
        self.notes = []

    def snap(self, t): return round(t * self.fps) / self.fps

    @property
    def dur(self): return sum(s.dur for s in self.scenes)

    def check(self):
        if not self.scenes: die("chưa có cảnh nền")
        t = 0.0
        for s in self.scenes:
            s.start, t = t, t + s.dur
        for o in self.overlays:
            o.dur = min(o.dur, self.dur - o.start)
        self.overlays = [o for o in self.overlays if o.dur > 0.5 / self.fps]

    def frame(self, t):
        e = 1e-6
        sc = next((s for s in self.scenes if s.start - e <= t < s.start + s.dur - e), self.scenes[-1])
        out = sc.fn(t - sc.start)
        for o in self.overlays:
            if o.start - e <= t < o.start + o.dur - e:
                out = over(out, o.fn(t - o.start))
        if self.post: out = self.post(out, t)
        for tx in self.texts:
            if tx["start"] - e <= t < tx["start"] + tx["duration"] - e:
                if "_im" not in tx: tx["_im"] = draw_text(self.W, self.H, tx)
                out = over(out, tx["_im"])
        return out

    def pipe(self, out, n, get, alpha):
        Path(out).parent.mkdir(parents=True, exist_ok=True)
        codec = (["-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", "-qscale:v", "11", "-vendor", "apl0"] if alpha else
                 ["-c:v", "libx264", "-crf", "17", "-preset", "fast", "-pix_fmt", "yuv420p", "-movflags", "+faststart"])
        # mã hoá và ghi nhãn BT.709 để màu không lệch giữa các trình phát
        color = ["-vf", "scale=out_color_matrix=bt709:out_range=tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]
        log = tempfile.TemporaryFile()
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba" if alpha else "rgb24",
                              "-s", f"{self.W}x{self.H}", "-r", str(self.fps), "-i", "-", *color, *codec, str(out)],
                             stdin=subprocess.PIPE, stderr=log)
        try:
            for i in range(n):
                a = get(i / self.fps)
                p.stdin.write((a if alpha else a[..., :3]).tobytes())  # .mov giữ màu nhân sẵn alpha: CapCut đọc kiểu này
            p.stdin.close()
        except OSError:
            pass
        if p.wait():
            log.seek(0)
            die("ffmpeg: " + log.read().decode("utf8", "replace")[-400:])

    def sheet(self, out, n=12, times=None):
        self.check()
        ts = times or [self.dur * (i + 0.5) / n for i in range(n)]
        cols = min(6, len(ts)) if self.H > self.W else min(4, len(ts))
        w = 300 if self.H > self.W else 440
        h = round(w * self.H / self.W)
        S = Image.new("RGB", (cols * (w + 6), math.ceil(len(ts) / cols) * (h + 6)), "#444444")
        d, f = ImageDraw.Draw(S), ImageFont.truetype(FONT, 22)
        for i, t in enumerate(ts):
            x, y = i % cols * (w + 6), i // cols * (h + 6)
            S.paste(Image.fromarray(self.frame(min(t, self.dur - 1 / self.fps))[..., :3]).resize((w, h), Image.LANCZOS), (x, y))
            d.text((x + 8, y + 4), f"{t:.2f}s", font=f, fill="#FFE14D", stroke_width=3, stroke_fill="#000000")
        Path(out).parent.mkdir(parents=True, exist_ok=True)
        S.save(out, quality=90)
        print(f"Bảng khung hình: {out} ({len(ts)} mốc, video {self.dur:.2f}s)")

    def mp4(self, out):
        self.check()
        n, tmp = round(self.dur * self.fps), None
        dst = Path(out)
        if self.audio:
            tmp = dst.with_suffix(".tmp.mp4")
        self.pipe(tmp or dst, n, self.frame, False)
        if tmp:
            cmd, flt = ["ffmpeg", "-v", "error", "-y", "-i", tmp], []
            for i, a in enumerate(self.audio, 1):
                cmd += ["-ss", a.get("in", 0), "-i", a["src"]]
                d = a.get("duration", self.dur)
                fo = a.get("fade_out", 0)
                flt.append(f"[{i}:a]atrim=0:{d},volume={a.get('volume', 1)}" + (f",afade=t=out:st={max(0, d - fo)}:d={fo}" if fo else "") +
                           f",adelay={round(a.get('start', 0) * 1000)}:all=1[a{i}]")
            k = len(self.audio)
            flt.append("".join(f"[a{i}]" for i in range(1, k + 1)) + f"amix=inputs={k}:normalize=0,apad[a]")
            run(cmd + ["-filter_complex", ";".join(flt), "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                       "-t", f"{self.dur:.3f}", "-movflags", "+faststart", dst])
            tmp.unlink()
        print(f"Xong: {dst} ({self.dur:.2f}s, {self.W}x{self.H})")

    def capcut(self, folder):
        """Ghi từng lớp thành tệp riêng + spec.json. Sau đó: capkit.py build <thư mục>/spec.json --copy"""
        self.check()
        d = Path(folder)
        (d / "lop").mkdir(parents=True, exist_ok=True)
        spec = {"name": self.name, "size": [self.W, self.H], "fps": self.fps, "scenes": [], "overlays": [], "texts": [], "audio": []}
        for i, s in enumerate(self.scenes, 1):
            it = {"duration": s.dur, "volume": 0}
            if s.src:
                it.update(src=str(Path(s.src).resolve()), **({"zoom": s.zoom} if s.zoom else {}), **({"in": s.src_in} if s.src_in else {}))
            else:
                f = d / "lop" / f"nen-{i:02d}-{s.name}.{'png' if s.still else 'mp4'}"
                if s.still: Image.fromarray(s.fn(0)[..., :3]).save(f)
                else: self.pipe(f, round(s.dur * self.fps), s.fn, False)
                it["src"] = f"lop/{f.name}"
            spec["scenes"].append(it)
        for i, o in enumerate(self.overlays, 1):
            f = d / "lop" / f"lop-{i:02d}-{o.name}.{'png' if o.still else 'mov'}"
            if o.still: Image.fromarray(unmul(o.fn(0))).save(f)
            else: self.pipe(f, round(o.dur * self.fps), o.fn, True)
            spec["overlays"].append({"src": f"lop/{f.name}", "start": o.start, "duration": o.dur})
        spec["texts"] = [{k: v for k, v in tx.items() if not k.startswith("_")} for tx in self.texts]
        for a in self.audio:
            spec["audio"].append({**a, "src": str(Path(a["src"]).resolve())})
        (d / "spec.json").write_text(json.dumps(spec, ensure_ascii=False, indent=1), "utf-8")
        mb = sum(f.stat().st_size for f in (d / "lop").iterdir()) / 1e6
        print(f"Xong: {d / 'spec.json'} ({len(self.scenes)} cảnh, {len(self.overlays)} lớp, {mb:.0f} MB)")
        for x in self.notes: print("  làm tay trong CapCut:", x)
        kit = Path(__file__).resolve().parent / "capkit.py"
        print(f'Tiếp: python "{kit}" check "{d / "spec.json"}"  rồi  build ... --copy')


def common(p, size="1080x1920"):
    """Khoá dòng lệnh chung cho các bộ."""
    p.add_argument("--out", help="dựng MP4")
    p.add_argument("--sheet", help="ảnh bảng khung hình để xem nhanh")
    p.add_argument("--capcut", metavar="THU_MUC", help="xuất từng lớp + spec.json cho capkit.py")
    p.add_argument("--name", default="", help="tên dự án CapCut")
    p.add_argument("--size", default=size)
    p.add_argument("--fps", type=int, default=30)
    p.add_argument("--draft", action="store_true", help="nháp: khung nhỏ một nửa")
    p.add_argument("--at", help="các mốc giây cho --sheet, cách nhau bằng dấu phẩy")


def show_from(a, name):
    W, H = (int(v) for v in a.size.lower().split("x"))
    if a.draft:
        if a.capcut: die("--draft không dùng cùng --capcut")
        W, H = W // 4 * 2, H // 4 * 2
    if not (a.out or a.sheet or a.capcut): die("cần --out, --sheet hoặc --capcut")
    return Show(W, H, a.fps, a.name or name)


def deliver(sh, a):
    if a.sheet: sh.sheet(a.sheet, times=[float(x) for x in a.at.split(",")] if a.at else None)
    if a.out: sh.mp4(a.out)
    if a.capcut: sh.capcut(a.capcut)
