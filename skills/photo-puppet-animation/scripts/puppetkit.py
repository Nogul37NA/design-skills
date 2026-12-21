"""Làm ảnh tĩnh cử động: tóc, tay áo, váy đung đưa lặp liền mạch; nhịp thở; máy quay trôi; hạt bay.

    python puppetkit.py ve   spec.json --out khung.jpg          # vẽ vùng, gốc, ngọn lên ảnh để soát
    python puppetkit.py tach spec.json --dir lop                # cắt từng phần + đắp nền, sửa tay được
    python puppetkit.py dung spec.json --sheet xem.jpg --draft
    python puppetkit.py dung spec.json --out video.mp4
    python puppetkit.py dung spec.json --capcut thu-muc
"""
import argparse
import json
import math
import random
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parents[2] / "capcut-draft" / "scripts"
if not (KIT / "layerkit.py").is_file():
    sys.exit(f"LỖI: cần skill capcut-draft cạnh skill này ({KIT / 'layerkit.py'})")
sys.path.insert(0, str(KIT))
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
from layerkit import cv2  # noqa: E402  (báo cách cài nếu thiếu)
from layerkit import FONT, Layer, common, cover, deliver, die, load, mix, place, rgb, show_from, unmul  # noqa: E402

KEYS = {"name", "image", "background", "duration", "size", "fps", "focus", "camera", "parts", "breath", "particles"}
PART = {"name", "src", "polygon", "feather", "root", "tip", "amp", "cycle", "soft", "delay", "phase", "fill"}


def read(path):
    here = Path(path).resolve().parent
    try: s = json.loads(Path(path).read_text("utf-8-sig"))
    except (OSError, ValueError) as e: die(f"không đọc được {path}: {e}")
    if set(s) - KEYS: die(f"spec có khoá lạ: {', '.join(sorted(set(s) - KEYS))}")
    if not s.get("image"): die("spec cần image")
    for i, p in enumerate(s.get("parts", []), 1):
        w = f"phần {i} ({p.get('name', '?')})"
        if set(p) - PART: die(f"{w}: khoá lạ {', '.join(sorted(set(p) - PART))}")
        if not p.get("root") or not p.get("tip"): die(f"{w}: cần root và tip")
        if math.dist(p["root"], p["tip"]) < 0.02: die(f"{w}: root và tip trùng nhau")
        if not p.get("src") and len(p.get("polygon", [])) < 3: die(f"{w}: cần src (PNG cùng khung) hoặc polygon từ 3 điểm")
        p.setdefault("name", f"phan-{i}")
    return s, here


def canvas(s, here, W, H):
    im = cover(load(here / s["image"]), W, H, s.get("focus", 0.5), Path(s["image"]).name)
    im[..., 3] = 255
    return im


def weight(p, W, H):
    """0 ở gốc, 1 ở ngọn: gốc đứng yên, càng ra ngọn càng lắc."""
    r, t = np.float32(p["root"]) * (W, H), np.float32(p["tip"]) * (W, H)
    ax, L = (t - r) / np.linalg.norm(t - r), float(np.linalg.norm(t - r))
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    return np.clip(((X - r[0]) * ax[0] + (Y - r[1]) * ax[1]) / L, 0, 1.15), ax, L


def split(s, here, W, H):
    """Trả (nền đã đắp, [(phần, mảng RGBA nhân alpha)]). Phần không có PNG riêng thì cắt theo polygon."""
    im = canvas(s, here, W, H)
    base = cover(load(here / s["background"]), W, H, s.get("focus", 0.5)) if s.get("background") else im.copy()
    base[..., 3] = 255
    parts, hole = [], np.zeros((H, W), np.uint8)
    for p in s.get("parts", []):
        if p.get("src"):
            a = cover(load(here / p["src"], keep=True), W, H, s.get("focus", 0.5))
        else:
            m = np.zeros((H, W), np.uint8)
            cv2.fillPoly(m, [np.round(np.float32(p["polygon"]) * (W, H)).astype(np.int32)], 255)
            f = p.get("feather", 0.006) * W
            g = cv2.GaussianBlur(m, (0, 0), max(0.6, f))
            w, _, _ = weight(p, W, H)
            a = im.copy()
            a = (a * (g[..., None] / 255.0)).astype(np.uint8)
            # chỉ đắp nền ở chỗ phần này sẽ rời đi; quanh gốc giữ ảnh gốc để không hở mối nối
            if p.get("fill", not s.get("background")): hole |= np.where((g > 40) & (w > 0.25), 255, 0).astype(np.uint8)
        parts.append((p, a))
    if hole.any():
        k = min(1.0, 640 / max(W, H))  # đắp ở cỡ nhỏ cho nhanh; vùng này phần lớn bị chính phần đó che lại
        sm = cv2.resize(base[..., :3], None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
        hm = cv2.dilate(cv2.resize(hole, (sm.shape[1], sm.shape[0]), interpolation=cv2.INTER_NEAREST), np.ones((3, 3), np.uint8))
        fx = cv2.resize(cv2.inpaint(sm, hm, 4, cv2.INPAINT_TELEA), (W, H), interpolation=cv2.INTER_CUBIC)
        e = (cv2.GaussianBlur(hole, (0, 0), max(1, W / 400)) / 255.0)[..., None]
        base[..., :3] = (base[..., :3] * (1 - e) + fx * e).astype(np.uint8)
    return base, parts


def loops(cycle, dur):
    """Số vòng nguyên để khung cuối nối liền khung đầu."""
    return max(1, round(dur / cycle))


class Sway:
    def __init__(self, p, a, W, H, dur):
        self.p, self.a, self.n, self.dur = p, a, loops(p.get("cycle", 3), dur), dur
        w, ax, L = weight(p, W, H)
        ys, xs = np.nonzero(a[..., 3])
        if not len(xs): die(f"{p['name']}: vùng trống")
        amp = math.radians(p.get("amp", 4))
        pad = int(L * math.tan(min(amp * 1.3, 1.2))) + 4
        self.box = (max(0, ys.min() - pad), min(H, ys.max() + pad), max(0, xs.min() - pad), min(W, xs.max() + pad))
        y0, y1, x0, x1 = self.box
        self.w = w[y0:y1, x0:x1]
        self.Y, self.X = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        self.side, self.reach = np.float32([-ax[1], ax[0]]), L * math.tan(amp)
        self.W, self.H = W, H

    def at(self, t):
        p, y0, x0 = self.p, self.box[0], self.box[2]
        g = 2 * math.pi * (self.n * t / self.dur + p.get("phase", 0))
        late = 2 * math.pi * p.get("delay", 0.2) * self.w  # ngọn trễ hơn gốc: chuyển động mềm
        d = (np.sin(g - late) + 0.22 * np.sin(2 * g - late * 1.6 + 0.7)) * self.reach * self.w ** p.get("soft", 1.5)
        out = np.zeros((self.H, self.W, 4), np.uint8)
        out[y0:self.box[1], x0:self.box[3]] = cv2.remap(self.a, (self.X - d * self.side[0]).astype(np.float32),
                                                         (self.Y - d * self.side[1]).astype(np.float32), cv2.INTER_LINEAR)
        return out


def breather(b, W, H, dur):
    """Phồng nhẹ quanh ngực. Trả hàm biến dạng dùng cho mọi lớp để các phần không rời nhau."""
    if not b: return lambda a, t: a
    cx, cy = b["center"][0] * W, b["center"][1] * H
    rx, ry, n = b["size"][0] * W / 2, b["size"][1] * H / 2, loops(b.get("cycle", 3.5), dur)
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    k = np.exp(-(((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2))

    def warp(a, t):
        if not a[..., 3].any(): return a
        s = b.get("amp", 0.012) * (0.5 - 0.5 * math.cos(2 * math.pi * n * t / dur)) * k
        return cv2.remap(a, X - (X - cx) * s, Y - (Y - cy) * s + s * ry * 0.5, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return warp


def dust(q, W, H, dur):
    kind, n = q.get("kind", "petal"), q.get("count", 16)
    if kind not in ("petal", "dust", "snow"): die("particles.kind: petal, dust hoặc snow")
    R, col = random.Random(q.get("seed", 4)), rgb(q.get("color", "#FFFFFF"))
    base = W * {"petal": 0.020, "dust": 0.006, "snow": 0.008}[kind]
    tiles, seeds = [], []
    for i in range(n):
        z = R.uniform(0.5, 1.5)
        sz = max(3, int(base * z * 2))
        im = Image.new("RGBA", (sz * 8, sz * 8), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        if kind == "petal":
            d.ellipse([sz * 1.5, sz * 2.6, sz * 6.5, sz * 5.4], fill=(*col, 235))
        else:
            d.ellipse([sz * 2, sz * 2, sz * 6, sz * 6], fill=(*col, 220))
        a = np.array(im.resize((sz * 2, sz * 2), Image.LANCZOS))
        a[..., :3] = (a[..., :3].astype(np.uint16) * a[..., 3:4] // 255).astype(np.uint8)
        a = cv2.GaussianBlur(a, (0, 0), max(0.3, abs(z - 1) * base * 0.35))  # mờ sau khi nhân alpha, không thì viền xám
        tiles.append(a)
        seeds.append((R.random(), R.random(), max(1, round(dur * z / 6)), R.uniform(-1, 1), R.choice((-1, 1)) * R.randint(1, 2)))

    def fn(t):
        out = np.zeros((H, W, 4), np.uint8)
        for a, (x, y, laps, sw, rot) in zip(tiles, seeds):
            q1 = (y + laps * t / dur) % 1  # số vòng nguyên nên lặp liền mạch
            px = ((x + 0.12 * q1 + 0.03 * sw * math.sin(2 * math.pi * (2 * t / dur + x))) % 1.0) * W
            ang = math.radians(360 * rot * t / dur + 360 * x)
            py = q1 * 1.1 * H - 0.05 * H
            c, s = math.cos(ang), math.sin(ang)
            r = a.shape[0] / 2
            flat = 0.35 + 0.65 * abs(math.sin(ang * 1.0 + y * 6)) if kind == "petal" else 1  # cánh hoa lật nghiêng
            M = np.float32([[c, -s * flat, px - c * r + s * flat * r], [s, c * flat, py - s * r - c * flat * r]])
            x0, y0 = int(px - r * 1.5), int(py - r * 1.5)
            sz = int(r * 3) + 2
            M[0, 2] -= x0; M[1, 2] -= y0
            im = cv2.warpAffine(a, M, (sz, sz))
            X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + sz), min(H, y0 + sz)
            if X1 <= X0 or Y1 <= Y0: continue
            im, dst = im[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0], out[Y0:Y1, X0:X1]
            inv = 255 - im[..., 3]
            out[Y0:Y1, X0:X1] = cv2.add(im, cv2.multiply(dst, cv2.merge([inv] * 4), scale=1 / 255))
        return out
    return fn


def cmd_dung(a):
    s, here = read(a.spec)
    if s.get("size") and a.size == "1080x1920": a.size = "x".join(map(str, s["size"]))
    a.fps = s.get("fps", a.fps)
    sh = show_from(a, s.get("name", "anh cu dong"))
    W, H, dur = sh.W, sh.H, sh.snap(s.get("duration", 6))
    base, parts = split(s, here, W, H)
    warp, cam = breather(s.get("breath"), W, H, dur), s.get("camera", {})
    z0, z1 = cam.get("zoom", [1.0, 1.0])
    mx, my = cam.get("x", 0), cam.get("y", 0)
    safe = 1 + 2 * max(abs(mx), abs(my))  # phóng dư để máy quay trôi không hở mép

    def view(im, t, deep=1.0):
        """deep > 1: lớp gần máy quay, trôi nhiều hơn nền."""
        g = 2 * math.pi * t / dur
        z = safe * mix(z0, z1, t / dur)
        return place(im, W, H, W / 2 + mx * W * math.sin(g) * deep, H / 2 + my * H * math.sin(g * 2) * deep, z, edge=deep == 1.0)
    sh.scenes.append(Layer("nen", 0, dur, lambda t: view(warp(base, t), t)))
    for p, im in parts:
        sw = Sway(p, im, W, H, dur)
        sh.overlays.append(Layer(p["name"], 0, dur, lambda t, sw=sw: view(warp(sw.at(t), t), t)))
    if s.get("particles"): sh.overlays.append(Layer("hat", 0, dur, dust(s["particles"], W, H, dur)))
    if z0 != z1: print("  máy quay phóng dần nên vòng lặp không khép; cần lặp thì đặt zoom hai đầu bằng nhau")
    deliver(sh, a)


def cmd_ve(a):
    s, here = read(a.spec)
    W, H = s.get("size", [1080, 1920])
    im = Image.fromarray(canvas(s, here, W, H)[..., :3])
    d, f = ImageDraw.Draw(im, "RGBA"), ImageFont.truetype(FONT, W // 36)
    for i in range(1, 10):  # lưới 10% để đọc toạ độ
        d.line([(W * i / 10, 0), (W * i / 10, H)], fill=(255, 255, 255, 70)); d.line([(0, H * i / 10), (W, H * i / 10)], fill=(255, 255, 255, 70))
        d.text((W * i / 10, 4), f".{i}", font=f, fill="#FFFFFF", stroke_width=2, stroke_fill="#000000"); d.text((4, H * i / 10), f".{i}", font=f, fill="#FFFFFF", stroke_width=2, stroke_fill="#000000")
    for p, c in zip(s.get("parts", []), ["#FF3B6B", "#22D3EE", "#FACC15", "#A3E635", "#C084FC", "#FB923C"] * 9):
        if p.get("polygon"): d.polygon([(x * W, y * H) for x, y in p["polygon"]], fill=(*rgb(c), 80), outline=c, width=4)
        (x0, y0), (x1, y1) = p["root"], p["tip"]
        d.line([(x0 * W, y0 * H), (x1 * W, y1 * H)], fill=c, width=6)
        r = W // 70
        d.rectangle([x0 * W - r, y0 * H - r, x0 * W + r, y0 * H + r], fill="#FFFFFF", outline=c, width=4)
        d.ellipse([x1 * W - r, y1 * H - r, x1 * W + r, y1 * H + r], fill=c, outline="#FFFFFF", width=4)
        d.text((x0 * W + r * 1.6, y0 * H - r), p["name"], font=f, fill="#FFFFFF", stroke_width=3, stroke_fill="#000000")
    if s.get("breath"):
        (x, y), (w, h) = s["breath"]["center"], s["breath"]["size"]
        d.ellipse([(x - w / 2) * W, (y - h / 2) * H, (x + w / 2) * W, (y + h / 2) * H], outline="#FFFFFF", width=4)
    im.save(a.out, quality=90)
    print(f"Xong: {a.out} - ô vuông là gốc (đứng yên), chấm tròn là ngọn")


def cmd_tach(a):
    s, here = read(a.spec)
    W, H = s.get("size", [1080, 1920])
    base, parts = split(s, here, W, H)
    d = Path(a.dir); d.mkdir(parents=True, exist_ok=True)
    Image.fromarray(base[..., :3]).save(d / "nen.png")
    for p, im in parts: Image.fromarray(unmul(im)).save(d / f"{p['name']}.png")
    print(f"Xong: {d} (nen.png + {len(parts)} phần, cùng khung {W}x{H}). Tẩy mép, vẽ thêm nền rồi ghi lại vào spec: background, parts[].src")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q = p.add_subparsers(dest="cmd", required=True)
    x = q.add_parser("ve"); x.add_argument("spec"); x.add_argument("--out", required=True); x.set_defaults(f=cmd_ve)
    x = q.add_parser("tach"); x.add_argument("spec"); x.add_argument("--dir", required=True); x.set_defaults(f=cmd_tach)
    x = q.add_parser("dung"); x.add_argument("spec"); common(x); x.set_defaults(f=cmd_dung)
    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
