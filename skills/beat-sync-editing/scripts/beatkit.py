"""Dựng cả video theo nhịp nhạc từ spec.json. Ra MP4, hoặc dự án nhiều lớp cho CapCut.

    python beatkit.py nhip nhac.mp3                          # BPM, phách, chỗ nhạc bùng lên
    python beatkit.py ke-hoach spec.json                     # bảng cắt: giây, số phách, tư liệu
    python beatkit.py dung spec.json --sheet xem.jpg --draft
    python beatkit.py dung spec.json --out video.mp4
    python beatkit.py dung spec.json --capcut thu-muc --name "Tên dự án"
    python beatkit.py tach anh.jpg --out anh-tach.png --box 0.2,0.15,0.8,1   # tách nền nháp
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
from layerkit import (FONT, IMG, Clip, Layer, blank, blur_time, clamp, common, cover, damped, deliver, detect_beats, die, e_expo, e_in,  # noqa: E402
                      e_io, e_out, fade, from_pil, load, media_dur, mix, over, place, seg, show_from, unmul)

WORD = "C:/Windows/Fonts/seguibli.ttf"  # chữ nghiêng đậm cho "word"
SERIF = "C:/Windows/Fonts/times.ttf"  # chữ có chân của slide, swing
STYLES = {
    "slow": "chạy chậm, phóng nhẹ: đoạn dẫn trước khi nhạc bùng",
    "hold": "giữ 3-5 phách; nhân vật của cảnh sau trượt vào trước chỗ cắt, xen kẽ phải trái",
    "ramp": "clip nhanh trước chậm sau, khung co rồi giãn: kéo giật",
    "rewind": "clip tua tới nhanh rồi gần như dừng, tua ngược lại, vụt nhoè và tối hẳn đúng chỗ nối; neg: khung âm bản",
    "neg": "cảnh âm bản: phóng nhoè, khung âm bản, lật đen trắng, rung ngang; mỗi cảnh một chiêu",
    "hit": "mỗi phách một hình, phóng vào rồi dừng, rung ngắn",
    "slide": "chữ to và nhân vật cảnh sau trượt vào cảnh đang chiếu, chữ kẹp giữa; từ dưới, phải, trái thay phiên",
    "swing": "khung giật nhoè dọc, chữ to sau lưng nhân vật nghiêng 20 độ rồi về thẳng, mỗi cảnh đổi chiều",
    "end": "cảnh kết đứng yên, phóng rất nhẹ",
}
FX = {
    "trang": "đầu video: màn đen mở ra hai bên, trắng loá rồi tan vào cảnh",
    "manh": "rewind: mảng âm bản cam nhảy ba chỗ lúc vào cảnh",
    "dentrang": "rewind: giữa cảnh chuyển đen trắng, chớp trắng rồi về màu",
    "loe": "end: cuối cảnh loé trắng rồi co thành vệt sáng ngang",
    "phong": "neg: phóng nhoè vào, hai ô âm bản rồi cả khung âm bản",
    "lat": "neg: lật gương, lúc màu lúc đen trắng",
    "rung": "neg: vụt nhoè ngang hai lần, tắt đen chớp nhoáng ở cuối",
    "mat": "neg: ô âm bản ngang mặt rồi phóng tới",
    "nhip": "neg: nửa đầu màu, vụt nhoè, nửa sau đen trắng",
}
ITEM = {"src", "in", "subject", "focus", "fx", "word"}
NEG = ["phong", "lat", "rung", "mat", "nhip"]
KEYS = {"name", "music", "music_in", "bpm", "offset", "size", "fps", "sections", "texts", "word_font", "word_y"}


def grid_of(s, here):
    """Trả (độ dài phách, giây của phách đầu tính theo timeline)."""
    if s.get("bpm"): return 60 / s["bpm"], s.get("offset", 0.0)
    if not s.get("music"): die("spec cần music hoặc bpm")
    bpm, b, _, _ = detect_beats(here / s["music"], s.get("music_in", 0))
    print(f"  nhạc {bpm:.1f} BPM, phách đầu ở {b[0]:.2f}s (sai thì ghi bpm và offset vào spec)")
    return 60 / bpm, s.get("offset", b[0])


def read(path):
    here = Path(path).resolve().parent
    try: s = json.loads(Path(path).read_text("utf-8-sig"))
    except (OSError, ValueError) as e: die(f"không đọc được {path}: {e}")
    if set(s) - KEYS: die(f"spec có khoá lạ: {', '.join(sorted(set(s) - KEYS))}")
    cuts, beat = [], 0
    for i, sec in enumerate(s.get("sections") or die("spec cần sections"), 1):
        if sec.get("style") not in STYLES: die(f"phần {i}: style phải là {', '.join(STYLES)}")
        n = sec.get("beats", 0)
        if n <= 0 or not sec.get("items"): die(f"phần {i}: cần beats > 0 và items")
        for it in sec["items"]:
            it = dict(it) if isinstance(it, dict) else {"src": it}
            if set(it) - ITEM: die(f"phần {i}: khoá lạ {', '.join(sorted(set(it) - ITEM))}")
            if it.get("fx") and it["fx"] not in FX: die(f"phần {i}: fx phải là {', '.join(FX)}")
            fit_ = {"manh": "rewind", "dentrang": "rewind", "loe": "end", **{k: "neg" for k in NEG}}.get(it.get("fx"))
            if fit_ and sec["style"] != fit_: die(f"phần {i}: fx {it['fx']} chỉ dùng với style {fit_}")
            for k in ("src", "subject"):
                if it.get(k):
                    it[k] = here / it[k]
                    if not it[k].is_file(): die(f"phần {i}: thiếu tệp {it[k]}")
            if sec["style"] == "neg" and not it.get("fx"): it["fx"] = NEG[sum(x["style"] == "neg" for x in cuts) % len(NEG)]
            if it.get("fx") == "trang" and cuts: die("fx trang chỉ dùng cho cảnh đầu tiên")
            if sec["style"] in ("slide", "swing"): it.setdefault("word", sec.get("word", ""))
            cuts.append({**it, "dust": sec.get("dust", True), "side": sum(x["style"] == sec["style"] for x in cuts), "style": sec["style"], "sec": i, "b0": beat, "n": n, "speed": sec.get("speed", 0.5),
                         "neg": bool(sec.get("neg")), "turn": sum(x["style"] == "rewind" for x in cuts) % 2})
            beat += n
    return s, here, cuts


def ramp_curve(q):
    """Phần clip đã chạy ở tiến độ q: nhanh gấp khoảng 2,2 lần lúc đầu, 0,4 lần lúc cuối."""
    return 0.4 * q + 0.6 * e_out(q)


def there_back(q):
    """Vị trí trong đoạn clip của kiểu rewind: 0 -> 1 ở giữa cảnh rồi về 0, giữa cảnh gần như đứng yên."""
    x = 1 - abs(2 * q - 1)
    return 1 - (1 - x) ** 3


def gray(im):
    g = cv2.cvtColor(im[..., :3], cv2.COLOR_RGB2GRAY)
    return cv2.merge([g, g, g, im[..., 3]])


def negative(im, box=None):
    """Âm bản đen trắng cả khung, hoặc chỉ trong ô (trái, trên, phải, dưới) 0-1."""
    H, W = im.shape[:2]
    x0, y0, x1, y1 = box or (0, 0, 1, 1)
    out, c = im.copy(), (slice(round(H * y0), round(H * y1)), slice(round(W * x0), round(W * x1)))
    g = cv2.convertScaleAbs(cv2.cvtColor(im[c][..., :3], cv2.COLOR_RGB2GRAY), alpha=-1.15, beta=0)
    out[c][..., :3] = np.clip(255 - g.astype(np.int16) + 12, 0, 255).astype(np.uint8)[..., None]
    return out


def smear(im, px):
    """Vụt nhoè ngang."""
    n = int(px) | 1
    return im if n < 3 else cv2.blur(cv2.blur(im, (n, 1)), (max(1, n // 2) | 1, 1))


def burst(im, k):
    """Phóng nhoè từ tâm: k 0..1."""
    if k < 0.02: return im
    H, W = im.shape[:2]
    acc = np.zeros(im.shape, np.float32)
    for i in range(14): cv2.accumulate(place(im, W, H, W / 2, H / 2, 1 + k * 1.6 * (i / 13) ** 1.3, edge=True), acc)
    return cv2.convertScaleAbs(acc, alpha=1 / 14)


def dimmed(im, k):
    im = cv2.convertScaleAbs(im, alpha=k)
    im[..., 3] = 255
    return im


def neg_scene(im, fx, t, d, fps, u):
    """Một cảnh âm bản. im: khung đã phóng; t giây trong cảnh dài d; u: cạnh ngang khung."""
    q, one = t / d, 1.4 / fps  # one: độ dài một chớp, 1-2 khung hình
    if fx == "phong":
        im = burst(im, (1 - clamp(t / 0.2)) ** 2)
        if 0 <= t - d * 0.7 < 2 * one: return negative(negative(im, (0.1, 0.42, 0.42, 0.76)), (0.62, 0.2, 0.95, 0.42))
        if 0 <= t - d * 0.7 - 2 * one < 2 * one: return negative(im)
        return im
    if fx == "lat":
        im = smear(im, u * 0.12 * (1 - clamp(t / 0.09)))
        k = int(max(0.0, q - 0.4) / 0.15) if q > 0.4 else -1  # từ 0,4 cảnh: lật liên tiếp
        return gray(im[:, ::-1]) if k in (0, 2) else im
    if fx == "rung":
        im = smear(im, u * 0.22 * max(1 - clamp(t / 0.12), 1 - abs(q - 0.55) / 0.09, 1 - (1 - q) / 0.06, 0))
        return dimmed(im, 0.0) if 0 <= t - d * 0.8 < 1.5 * one else im
    if fx == "mat":
        im = burst(im, (1 - clamp(t / 0.16)) ** 2 * 0.6)
        if 0 <= t - d * 0.55 < 2 * one: return negative(im, (0.13, 0.25, 0.87, 0.54))
        return smear(im, u * 0.2 * clamp((q - 0.88) / 0.12))
    im = smear(im, u * 0.14 * max(1 - clamp(t / 0.09), 1 - abs(t - d / 2) / 0.09, 0))  # nhip
    return gray(im) if q >= 0.5 else im


def flare(im, k):
    """Kết: loé trắng rồi co thành vệt sáng ngang trên nền đen. k 0..1."""
    H, W = im.shape[:2]
    if k < 0.12: return cv2.addWeighted(im, 1 - k / 0.12, np.full_like(im, 255), k / 0.12, 0)
    p = e_out((k - 0.12) / 0.88)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    x, y, z = np.abs(xx - W / 2) / W, np.abs(yy - H / 2) / W, 1 - p
    v = 1.6 * np.exp(-(np.hypot(x * 0.7, y) / (0.004 + 0.42 * z ** 2.2)) ** 1.2) + 0.9 * z * np.exp(-(y / (0.0025 + 0.05 * z ** 3)) - x / (0.03 + 0.5 * z))
    v = np.clip(v * clamp(z / 0.08), 0, 1)[..., None]
    return np.concatenate([v * np.array([[[225, 240, 255]]], np.float32) + v ** 3 * np.array([[[30, 15, 0]]], np.float32), np.full((H, W, 1), 255, np.float32)], 2).astype(np.uint8)


def curtain(im, t):
    """Mở đầu: màn đen mở ra hai bên trong 0,35 giây, trắng loá rồi tan."""
    H, W = im.shape[:2]
    im = cv2.addWeighted(im, 1 - 0.97 * (1 - e_io(clamp((t - 0.25) / 0.9))), np.full_like(im, 255), 0.97 * (1 - e_io(clamp((t - 0.25) / 0.9))), 0)
    half = e_out(clamp(t / 0.35)) * W / 2
    xx = np.abs(np.arange(W) + 0.5 - W / 2)
    k = np.clip((half - xx) / (W * 0.04) + (1 if t > 0.35 else 0), 0, 1).astype(np.float32)
    im = (im * k[None, :, None]).astype(np.uint8)
    im[..., 3] = 255
    return im


def big_word(W, H, tx, font):
    """Chữ in hoa giãn cách, rộng gần kín khung, đặt giữa."""
    im, z, tx = Image.new("RGBA", (W, H), (0, 0, 0, 0)), min(W * 0.3, H * 0.265), tx.upper()
    while True:
        f = ImageFont.truetype(font, max(8, round(z)))
        n = sum(f.getlength(c) + z * 0.17 for c in tx) - z * 0.17
        if n <= W * 0.83 or z <= 8: break
        z *= 0.97
    x = (W - n) / 2
    for c in tx:
        ImageDraw.Draw(im).text((x, H / 2 + z * 0.34), c, font=f, fill="#FFFFFF", anchor="ls", stroke_width=max(0, round(z / 110)), stroke_fill="#FFFFFF")
        x += f.getlength(c) + z * 0.17
    return from_pil(im)


def specks(W, H, k):
    """Vài vết xước, hạt bụi phim; k là số thứ tự, đổi k thì đổi vết."""
    m, rnd, u = np.zeros((H, W), np.uint8), random.Random(k * 7 + 3), min(W, H)
    for _ in range(rnd.randint(4, 8)):
        x, y, an, n = rnd.random() * W, rnd.random() * H, rnd.random() * 6.3, rnd.uniform(0.004, 0.03) * u
        bend = rnd.uniform(-1.4, 1.4)
        pts = [(x + n * i / 5 * math.cos(an + bend * i / 5), y + n * i / 5 * math.sin(an + bend * i / 5)) for i in range(6)]
        cv2.polylines(m, [np.int32(np.array(pts) * 8)], False, rnd.randint(70, 150), max(1, round(u / 700)), cv2.LINE_AA, 3)
    return cv2.merge([m] * 4)


def slid(im, W, H, way, k, cy=0.5):
    """Lớp trượt vào: way 0 từ dưới, 1 từ phải, 2 từ trái; k 0..1 là quãng đã đi."""
    x, y = ((0, 1), (1, 0), (-1, 0))[way]
    return place(im, W, H, W / 2 + x * W * (1 - k), H * cy + y * H * (1 - k))


def punch(style, q, t):
    if style in ("slide", "swing"): return 1.0
    if style == "hit": return 1.16 - 0.16 * e_expo(clamp(q * 1.8))
    if style == "ramp": return (mix(1.16, 1.0, e_out(q / 0.45)) if q < 0.45 else mix(1.0, 1.1, e_io((q - 0.45) / 0.55)))
    if style == "slow": return 1.0 + 0.08 * q
    if style == "end": return 1.0 + 0.04 * q
    return 1.0 + 0.05 * q


def build(a, s, here, cuts):
    if s.get("size") and a.size == "1080x1920": a.size = "x".join(map(str, s["size"]))
    a.fps = s.get("fps", a.fps)
    sh = show_from(a, s.get("name", "bat beat"))
    W, H = sh.W, sh.H
    step, off = grid_of(s, here)
    at = lambda b: 0.0 if b == 0 else sh.snap(off + b * step)  # noqa: E731  cảnh đầu phủ cả phần trước phách một
    sub = 1 if a.draft else a.blur
    rnd = random.Random(5)
    font = str(here / s["word_font"]) if s.get("word_font") else SERIF if Path(SERIF).is_file() else FONT
    if not Path(font).is_file(): die(f"không thấy font {font}")
    words, wy = {}, s.get("word_y", 0.49 if W >= H else 0.2)  # khung dọc: chữ ngang đầu, thân người che ít hơn
    if not isinstance(wy, (int, float)) or not 0.05 <= wy <= 0.95: die("word_y từ 0.05 đến 0.95")
    for i, c in enumerate(cuts):
        t0, t1 = at(c["b0"]), at(c["b0"] + c["n"])
        d, st, src = t1 - t0, c["style"], Path(c["src"])
        video = src.suffix.lower() not in IMG
        need = {"slow": d * c["speed"], "ramp": d, "rewind": d * 0.7}.get(st, d)
        left = media_dur(src) - c.get("in", 0) if video else 0
        if video and left < need - 1 / sh.fps:
            print(f"  cảnh báo: {src.name} chỉ còn {left:.1f}s, cảnh {i + 1} cần {need:.1f}s - sẽ đứng hình ở cuối")
        shot = Clip(src, W, H, sh.fps, c.get("in", 0), need, c.get("focus", 0.4))
        word = None
        if st in ("slide", "swing") and c["word"].strip():
            word = words[c["word"]] = words[c["word"]] if c["word"] in words else big_word(W, H, c["word"].strip(), font)
        own = cover(load(c["subject"], keep=True), W, H, c.get("focus", 0.4)) if st == "swing" and c.get("subject") else None
        if st == "swing" and own is None and word is not None: print(f"  cảnh {i + 1}: chưa có subject, chữ nằm đè trước nhân vật")
        dirs = (rnd.choice((-1, 1)), rnd.choice((-1, 1)))

        def fn(t, shot=shot, d=d, st=st, dirs=dirs, sp=c["speed"], neg=c["neg"], turn=c["turn"], fx=c.get("fx"),
               word=word, own=own, side=c["side"], dust=c["dust"]):
            def one(u):
                u = max(0.0, u)
                q = clamp(u / d)
                if st == "rewind":
                    x = there_back(q)
                    return place(shot.at(d * 0.7 * x), W, H, W / 2, H / 2, 1 + 0.3 * (1 - x if turn else x), edge=True)
                tt = u * sp if st == "slow" else d * ramp_curve(q) if st == "ramp" else u
                k = damped(u, 7.5, 13) * W * 0.011 if st == "hit" else 0  # rung tắt dần ngay sau chỗ cắt
                z = punch(st, q, u) + (0.025 if st == "hit" else 0)      # phóng dư để rung không hở mép
                return place(shot.at(tt), W, H, W / 2 + k * dirs[0], H / 2 + k * dirs[1], z, edge=True)
            if st == "swing":
                f = min(1.6, d / 0.467)  # nhịp gốc 0,467 giây một cảnh
                p = clamp(t / (0.13 * f))
                y, n = H * (0.11 * (1 - p) ** 2 * math.cos(p * 7)), int(H * 0.105 * (1 - p) ** 1.3) | 1

                def shake(im):
                    if p >= 1: return im
                    im = cv2.warpAffine(im, np.float32([[1, 0, 0], [0, 1, y]]), (W, H), borderMode=cv2.BORDER_CONSTANT if im is own else cv2.BORDER_REFLECT_101)
                    return cv2.blur(cv2.blur(im, (max(1, n // 7) | 1, n)), (1, n // 2 | 1))
                im = shake(shot.at(t))
                if word is not None:
                    tilt = (4 + 16.5 * e_out(clamp(t / (0.17 * f)))) * (1 - 0.95 * e_io(seg(t, d - 0.25 * f, d + 0.03)))
                    im = over(im, place(word, W, H, W / 2, H * wy, 1, tilt * (-1 if side % 2 else 1)))
                if own is not None: im = over(im, shake(own))
                return over(im, specks(W, H, int(t * sh.fps / 3) + side * 50)) if dust else im
            if st == "rewind":
                q = clamp(t / d)
                cut = max(1 - t / 0.13, 1 - (d - t) / 0.1, 0)  # chỉ sát chỗ cắt mới tối và nhoè
                im = blur_time(one, t, 0.8 / sh.fps, sub if cut else 1)
                if neg and t < 1.5 / sh.fps: return negative(im, (0.13, 0.52, 0.87, 0.81) if turn else (0.13, 0.25, 0.87, 0.54))
                if fx == "dentrang" and 0.3 <= q < 0.7:
                    im = smear(gray(im), W * 0.14 * (1 - clamp((q - 0.3) * d / 0.1)))
                    if (0.7 - q) * d < 2 / sh.fps: im = np.full_like(im, 250); im[..., 3] = 255
                if fx == "manh":
                    k = int((t - 0.12) / 0.08) if t >= 0.12 else 9
                    for x, y, w, h in {0: [(0.78, 0.26, 0.1, 0.2), (0.92, 0.84, 0.08, 0.05)], 1: [(0.57, 0.44, 0.07, 0.24)], 2: [(0.72, 0.24, 0.13, 0.16)]}.get(k, []):
                        c = (slice(round(H * y), round(H * (y + h))), slice(round(W * x), round(W * (x + w))))
                        g = 255 - cv2.cvtColor(im[c][..., :3], cv2.COLOR_RGB2GRAY).astype(np.float32)
                        im[c][..., :3] = (g[..., None] / 255 * 0.55 + 0.45) * np.array([250, 140, 25], np.float32)
                return dimmed(smear(im, W * 0.16 * cut ** 1.5), 1 - 0.9 * min(1, cut * 1.15) ** 1.6)
            if st == "neg":
                z = {"mat": mix(1.0, 1.25, e_io(seg(t, d * 0.65, d))), "phong": mix(1.12, 1.0, e_out(clamp(t / 0.25)))}.get(fx, 1.0 + 0.04 * t / d)
                return neg_scene(place(shot.at(t), W, H, W / 2, H / 2, z, edge=True), fx, t, d, sh.fps, W)
            fast = st in ("hit", "ramp") and t < 0.14
            im = blur_time(one, t, 0.8 / sh.fps, sub if fast else 1)
            if fx == "trang": im = curtain(im, t)
            if fx == "loe" and t > d - 0.75: im = flare(im, (t - d + 0.75) / 0.75)
            return im
        # cảnh không phải nướng hiệu ứng thì đưa tệp gốc vào CapCut để đổi đoạn, chỉnh màu được
        raw = st in ("hold", "end", "slide") and not c.get("fx") and (not video or left >= d)
        sh.scenes.append(Layer(st, 0, d, fn, src=src if raw and a.capcut else None,
                               zoom=[1.0, round(punch(st, 1, 0), 3)], src_in=c.get("in", 0)))
        if st == "slide":
            nxt = cuts[i + 1] if i + 1 < len(cuts) else {}
            f, way = min(1.6, d / 0.467), c["side"] % 3
            (w0, w1), (p0, p1) = ((0.15, 0.31), (0.04, 0.25)) if way == 0 else ((0.02, 0.31), (0.1, 0.33))  # từ dưới: người trước, chữ sau; hai bên: ngược lại
            if word is not None:
                # lớp chữ nằm dưới, nhân vật đè lên
                sh.overlays.append(Layer("chu", t0, d, lambda t, w=word, a0=w0 * f, a1=w1 * f, way=way: blank(W, H) if t < a0 else fade(slid(w, W, H, way, mix(0.55, 1, e_out(seg(t, a0, a1))), wy), clamp(0.25 + 0.85 * seg(t, a0, a1)))))
            if nxt.get("subject"):
                im = cover(load(nxt["subject"], keep=True), W, H, nxt.get("focus", 0.4))
                g = lambda u, im=im, a0=p0 * f, a1=p1 * f, way=way: slid(im, W, H, way, e_io(0.22 + 0.78 * seg(u, a0, a1)) if u > a0 else 0)  # noqa: E731
                sh.overlays.append(Layer("truot-" + Path(nxt["src"]).stem, t0, d, lambda t, g=g, a0=p0 * f: fade(g(t), clamp(0.4 + (t - a0) / 0.09))))
            else: print(f"  cảnh {i + 1}: cảnh sau không có subject nên chỉ có chữ trượt vào")
        if c.get("subject") and st != "swing" and not (i and cuts[i - 1]["style"] == "slide") and not (i == 0 and st == "slide"):
            if i == 0: die("cảnh đầu không dùng subject: subject trượt vào trên cảnh đứng trước nó")
            im = cover(load(c["subject"], keep=True), W, H, c.get("focus", 0.4))
            side = -1 if sum(1 for x in cuts[:i] if x.get("subject")) % 2 else 1
            ln = sh.snap(min(a.slide, 0.8 * (t0 - at(cuts[i - 1]["b0"]))))

            def move(t, im=im, ln=ln, side=side):
                # đáp đúng phách: khung cuối của lớp gần trùng khung đầu cảnh sau
                f = lambda u: place(im, W, H, W / 2 + side * W * 1.05 * (1 - e_out(clamp(u / ln))), H / 2)  # noqa: E731
                return blur_time(f, t, 0.9 / sh.fps, sub)
            sh.overlays.append(Layer("truot-" + src.stem, sh.snap(t0 - ln), ln, move))
        if c.get("word") and st not in ("slide", "swing"):  # một chữ to giữa khung mỗi cảnh, chỉ hiện khi cảnh đã sáng
            a0 = sh.snap(min(0.12, d * 0.15)) if st in ("rewind", "neg") else 0
            sh.texts.append({"text": c["word"], "start": t0 + a0, "duration": max(0.2, d - a0 * 2), "x": 0.5, "y": 0.5, "size": 18,
                             "font": WORD if Path(WORD).is_file() else FONT, "color": "#FF4A1C", "stroke": None})
    for tx in s.get("texts", []):
        tx = dict(tx)
        k = tx.pop("section", None)
        if k:
            mine = [c for c in cuts if c["sec"] == k]
            if not mine: die(f"texts: không có phần {k}")
            tx.setdefault("start", at(mine[0]["b0"]))
            tx.setdefault("duration", at(mine[-1]["b0"] + mine[-1]["n"]) - tx["start"])
        if "start" not in tx or "duration" not in tx: die("texts: cần section, hoặc start và duration")
        sh.texts.append(tx)
    total = sum(x.dur for x in sh.scenes)
    if s.get("music"):
        m = here / s["music"]
        have = media_dur(m) - s.get("music_in", 0)
        if have < total - 0.05: print(f"  cảnh báo: nhạc còn {have:.1f}s, video dài {total:.1f}s")
        sh.audio.append({"src": m, "start": 0, "in": s.get("music_in", 0), "duration": min(total, have), "fade_out": 0.6})
    hits = [at(c["b0"]) for c in cuts if c["style"] == "hit"]
    sh.notes += ["nhạc là một đoạn riêng, đổi bài thì phải dựng lại vì nhịp đổi",
                 "thêm ánh sáng/ hạt nhiễu trong kho hiệu ứng cho cả video nếu muốn"]
    if any(c["neg"] and c["n"] * step < 1 / 3 for c in cuts): print("  cảnh báo: khung âm bản chớp quá 3 lần/giây; tăng beats hoặc bỏ neg")
    fast = [c for c in cuts if c["style"] == "neg"]
    if fast: print("  lưu ý: cảnh neg chớp âm bản, đen trắng và tắt đen liên tục; ghi cảnh báo nhấp nháy khi đăng, đừng dùng cho màn hình lớn")
    if any(c["n"] * step < 0.45 for c in fast): print("  cảnh báo: cảnh neg ngắn dưới 0,45 giây nhìn không kịp; tăng beats")
    if any(c["style"] == "rewind" and Path(c["src"]).suffix.lower() in IMG for c in cuts): print("  cảnh báo: rewind cần clip; ảnh tĩnh chỉ thấy phóng ra vào")
    if len(hits) > 1 and step < 1 / 3: print("  cảnh báo: nhạc trên 180 BPM, style hit đổi hình quá 3 lần/giây; dùng beats 2")
    return sh


def cmd_nhip(a):
    bpm, b, on, r = detect_beats(a.music, a.music_in)
    print(f"{bpm:.1f} BPM, một phách {60 / bpm:.3f}s, {len(b)} phách, phách đầu {b[0]:.2f}s")
    print("8 phách đầu:", ", ".join(f"{x:.2f}" for x in b[:8]))
    import subprocess
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a.music_in), "-t", "180", "-i", a.music, "-ac", "1", "-ar", "8000",
                                      "-f", "s16le", "-"], capture_output=True).stdout, "<i2").astype(float)
    e = np.array([np.sqrt(np.mean(x[int(p * 8000):int(q * 8000)] ** 2) + 1) for p, q in zip(b, b[1:])])
    jump = [(20 * math.log10(e[i:i + 4].mean() / e[i - 4:i].mean()), i) for i in range(4, len(e) - 3)]
    pick = []
    for g, i in sorted(jump, reverse=True):
        if g > 2 and all(abs(i - j) >= 8 for _, j in pick) and len(pick) < 3: pick.append((g, i))
    for g, i in sorted(pick, key=lambda v: v[1]): print(f"bùng lên ở {b[i]:.2f}s (phách {i}, to thêm {g:.0f} dB): đặt chỗ hết slow ở đây")
    if not pick: print("không thấy chỗ bùng rõ; nghe và tự chọn")


def cmd_plan(a):
    s, here, cuts = read(a.spec)
    step, off = grid_of(s, here)
    for i, c in enumerate(cuts, 1):
        t0 = 0 if c["b0"] == 0 else off + c["b0"] * step
        print(f"{i:>3}  {t0:6.2f} - {off + (c['b0'] + c['n']) * step:6.2f}s  {c['n']:>2} phách  {c['style']:<5} {Path(c['src']).name}"
              + ("  + nhân vật trượt vào" if c.get("subject") else ""))


def cmd_cut(a):
    """GrabCut: đủ cho ảnh nền gọn; nền rối thì tách trong CapCut/ Canva/ Photoshop."""
    im = Clip(a.image, *(Image.open(a.image).size), 30).at(0)
    h, w = im.shape[:2]
    k = min(1, 900 / max(h, w))
    sm = cv2.resize(im[..., 2::-1].copy(), None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    x0, y0, x1, y1 = (float(v) for v in a.box.split(","))
    hh, ww = sm.shape[:2]
    m = np.zeros((hh, ww), np.uint8)
    X, Y = max(1, int(x0 * ww)), max(1, int(y0 * hh))
    r = (X, Y, min(ww, round(x1 * ww)) - X, min(hh, round(y1 * hh)) - Y)  # chủ thể chạm mép ảnh thì hộp phải chạm mép
    cv2.grabCut(sm, m, r, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_RECT)
    al = np.where((m == 1) | (m == 3), 255, 0).astype(np.uint8)
    cnt, lab, stat, _ = cv2.connectedComponentsWithStats(al)
    if cnt < 2: die("không tách được gì, đổi --box cho ôm sát chủ thể")
    area = stat[1:, 4]
    al = np.where(np.isin(lab, 1 + np.flatnonzero(area > area.max() * 0.08)), 255, 0).astype(np.uint8)
    al = cv2.GaussianBlur(cv2.resize(cv2.erode(al, np.ones((3, 3), np.uint8)), (w, h), interpolation=cv2.INTER_LINEAR), (0, 0), 1.5)
    out = im.copy()
    out[..., 3] = al
    out[..., :3] = im[..., :3]
    Image.fromarray(out).save(a.out)
    print(f"Xong: {a.out} - mở ra xem mép tóc, tay trước khi dùng")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q = p.add_subparsers(dest="cmd", required=True)
    x = q.add_parser("nhip"); x.add_argument("music"); x.add_argument("--music-in", type=float, default=0); x.set_defaults(f=cmd_nhip)
    x = q.add_parser("ke-hoach"); x.add_argument("spec"); x.set_defaults(f=cmd_plan)
    x = q.add_parser("tach"); x.add_argument("image"); x.add_argument("--out", required=True); x.add_argument("--box", default="0.1,0.1,0.9,1"); x.set_defaults(f=cmd_cut)
    x = q.add_parser("dung"); x.add_argument("spec"); common(x)
    x.add_argument("--slide", type=float, default=0.33, help="giây nhân vật trượt vào")
    x.add_argument("--blur", type=int, default=4, help="số khung con nhoè chuyển động, 1 = tắt")
    x.set_defaults(f=lambda a: deliver(build(a, *read(a.spec)), a))
    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
