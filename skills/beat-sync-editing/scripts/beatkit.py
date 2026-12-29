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

import beatlook as look  # noqa: E402

WORD = "C:/Windows/Fonts/seguibli.ttf"  # chữ nghiêng đậm cho "word"
SERIF = "C:/Windows/Fonts/times.ttf"  # chữ có chân của slide, swing
HEAVY = "C:/Windows/Fonts/impact.ttf"  # chữ đóng dấu của grid
STYLES = {
    "slow": "chạy chậm, phóng nhẹ: đoạn dẫn trước khi nhạc bùng",
    "hold": "giữ 3-5 phách; nhân vật của cảnh sau trượt vào trước chỗ cắt, xen kẽ phải trái",
    "ramp": "clip nhanh trước chậm sau, khung co rồi giãn: kéo giật",
    "rewind": "clip tua tới nhanh rồi gần như dừng, tua ngược lại, vụt nhoè và tối hẳn đúng chỗ nối; neg: khung âm bản",
    "neg": "cảnh âm bản: phóng nhoè, khung âm bản, lật đen trắng, rung ngang; mỗi cảnh một chiêu",
    "hit": "mỗi phách một hình, phóng vào rồi dừng, rung ngắn",
    "slide": "chữ to và nhân vật cảnh sau trượt vào cảnh đang chiếu, chữ kẹp giữa; từ dưới, phải, trái thay phiên",
    "swing": "khung giật nhoè dọc, chữ to sau lưng nhân vật nghiêng 20 độ rồi về thẳng, mỗi cảnh đổi chiều",
    "grid": "bốn ảnh mở từng khe thành lưới 2x2, bóng trắng ở giữa tô màu từng phần, rồi cả nền hoá đen trắng, chữ đóng dấu; một cảnh dài 14 phách",
    "dissolve": "mỗi ảnh vụt nhoè hoà từ ảnh trước rồi nét lại",
    "hole": "nắp tròn (mâm xe, ống kính) trượt ra lộ cảnh sau trong lỗ, rồi máy chui qua; exit slide: khung quanh lỗ trượt đi",
    "end": "cảnh kết đứng yên, phóng rất nhẹ",
    "columns": "cả phần là một cảnh: máy quay lia qua dãy cột nhân vật, mỗi mục bung ra một cột, cuối cùng lùi ra thấy cả dãy",
    "halves": "cả phần là một cảnh: nửa khung là ảnh chính, máy quay nhảy tới từng chi tiết; nửa kia mỗi mục một ảnh",
    "mono": "cảnh ngả đỏ, ô âm bản xanh kèm con trỏ chuột nhảy chỗ mỗi phách",
    "trio": "một chữ xếp ba lần, mỗi phần ba cảnh sáng một chữ; ảnh màu, đen trắng, màu gắt",
    "bands": "cả phần là một cảnh: ba dải phim lặp hình, mỗi mục một clip, cuối cùng tiến vào đầy khung",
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
    "roi": "cuối cảnh: vật tách nền của cảnh sau rơi từ trên xuống, chạm chỗ thì cắt sang",
    "bat": "cuối cảnh: vật tách nền của cảnh sau bật ra giữa khung rồi biến mất, cảnh sau sáng dần từ đen",
    "song": "end: cuối cảnh cả khung lượn sóng rồi tắt",
    "nhip": "neg: nửa đầu màu, vụt nhoè, nửa sau đen trắng",
}
ITEM = {"src", "in", "subject", "focus", "fx", "word", "hole", "exit", "at", "tag", "boxes"}
WHOLE = {"grid", "columns", "halves", "bands"}  # cả phần dựng thành một cảnh
SECTION = {"style", "beats", "items", "speed", "neg", "dust", "word", "stamp", "hero", "rise", "bg", "bg_in", "wide", "lead", "main", "focus", "tail"}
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
        if set(sec) - SECTION: die(f"phần {i}: khoá lạ {', '.join(sorted(set(sec) - SECTION))}")
        grid = {}
        if sec["style"] in ("columns", "halves", "bands"):
            grid, n = whole(sec, i, n, here)
        if sec["style"] == "grid":  # cả phần là một cảnh: bốn ảnh nền, hero và rise là ảnh tách nền
            cells = [here / (v["src"] if isinstance(v, dict) else v) for v in sec["items"]]
            if len(cells) != 4: die(f"phần {i}: grid cần đúng 4 items (trên trái, trên phải, dưới trái, dưới phải)")
            grid = {"cells": cells, "stamp": sec.get("stamp", ""), "big": sec.get("word", "")}
            for k in ("hero", "rise"):
                if sec.get(k): grid[k] = here / sec[k]
            if "hero" not in grid: die(f"phần {i}: grid cần hero (ảnh tách nền đặt giữa lưới)")
            for f in cells + [grid[k] for k in ("hero", "rise") if k in grid]:
                if not f.is_file(): die(f"phần {i}: thiếu tệp {f}")
        for it in sec["items"][:1] if grid else sec["items"]:
            it = dict(it) if isinstance(it, dict) else {"src": it}
            if sec["style"] in ("columns", "halves", "bands"): it = {"src": it["src"], **({"fx": it["fx"]} if it.get("fx") else {})}
            if set(it) - ITEM: die(f"phần {i}: khoá lạ {', '.join(sorted(set(it) - ITEM))}")
            if it.get("fx") and it["fx"] not in FX: die(f"phần {i}: fx phải là {', '.join(FX)}")
            fit_ = {"manh": "rewind", "dentrang": "rewind", "loe": "end", "song": "end", **{k: "neg" for k in NEG}}.get(it.get("fx"))
            if fit_ and sec["style"] != fit_: die(f"phần {i}: fx {it['fx']} chỉ dùng với style {fit_}")
            for k in ("src", "subject"):
                if it.get(k):
                    it[k] = here / it[k]
                    if not it[k].is_file(): die(f"phần {i}: thiếu tệp {it[k]}")
            if sec["style"] == "neg" and not it.get("fx"): it["fx"] = NEG[sum(x["style"] == "neg" for x in cuts) % len(NEG)]
            if it.get("fx") == "trang" and cuts: die("fx trang chỉ dùng cho cảnh đầu tiên")
            if it.get("boxes") and not (sec["style"] == "mono" and all(isinstance(b, list) and len(b) == 3 for b in it["boxes"])):
                die(f"phần {i}: boxes chỉ dùng với mono, dạng [[trái, trên, cạnh], ...] tính theo 0-1")
            if sec["style"] in ("slide", "swing", "trio"): it.setdefault("word", sec.get("word", ""))
            if sec["style"] == "hole":
                h = it.get("hole")
                if not (isinstance(h, list) and len(h) == 3 and all(isinstance(v, (int, float)) for v in h) and 0.03 <= h[2] <= 0.6):
                    die(f"phần {i}: style hole cần \"hole\": [x, y, r] cho từng mục; x, y là tâm lỗ 0-1, r là bán kính theo bề ngang khung 0.03-0.6")
                if it.get("exit", "zoom") not in ("zoom", "slide"): die(f"phần {i}: exit phải là zoom hoặc slide")
            cuts.append({**it, **grid, "dust": sec.get("dust", True), "side": sum(x["style"] == sec["style"] for x in cuts), "style": sec["style"], "sec": i, "b0": beat, "n": n, "speed": sec.get("speed", 0.5),
                         "neg": bool(sec.get("neg")), "turn": sum(x["style"] == "rewind" for x in cuts) % 2})
            beat += n
    return s, here, cuts


def whole(sec, i, n, here):
    """Đọc phần columns, halves, bands. Trả (dữ liệu cảnh, tổng số phách)."""
    st, items = sec["style"], [v if isinstance(v, dict) else {"src": v} for v in sec["items"]]
    few, many = {"columns": (2, 8), "halves": (1, 40), "bands": (1, 20)}[st]
    if not few <= len(items) <= many: die(f"phần {i}: {st} cần {few}-{many} items")
    legal = {"src", "fx", *{"halves": ("in", "focus", "at", "tag", "word"), "bands": ("in", "focus")}.get(st, ())}
    for v in items:
        if "src" not in v or set(v) - legal: die(f"phần {i}: mỗi mục của {st} cần src, chỉ nhận thêm {', '.join(sorted(legal - {'src'}))}")

    def file(p):
        if not (here / p).is_file(): die(f"phần {i}: thiếu tệp {here / p}")
        return here / p
    extra = {"columns": sec.get("wide", max(1, 0.75 * n)), "halves": sec.get("lead", 2), "bands": sec.get("tail", 1)}[st]
    if not isinstance(extra, (int, float)) or extra <= 0: die(f"phần {i}: wide, lead, tail là số phách lớn hơn 0")
    if st == "columns":
        out = {"cells": [file(v["src"]) for v in items], "bg_in": sec.get("bg_in", 0)}
        if sec.get("bg"): out["bg"] = file(sec["bg"])
        return {**out, "ticks": [k * n for k in range(len(items) + 1)]}, n * len(items) + extra
    cells = [(file(v["src"]), v.get("in", 0), v.get("focus", 0.4)) for v in items]
    if st == "bands": return {"cells": cells, "ticks": [k * n for k in range(len(items))], "full": n * len(items)}, n * len(items) + extra
    if not sec.get("main"): die(f"phần {i}: halves cần main (ảnh chính)")
    if Path(sec["main"]).suffix.lower() not in IMG: die(f"phần {i}: main của halves phải là ảnh")
    for v in items:
        at, tag = v.get("at"), v.get("tag")
        if at is not None and not (isinstance(at, list) and len(at) == 3 and all(isinstance(q, (int, float)) for q in at) and 1 <= at[2] <= 12):
            die(f"phần {i}: at là [x, y, phóng], x và y 0-1 trên ảnh chính, phóng 1-12")
        if tag is not None and not (isinstance(tag, list) and len(tag) == 2 and all(isinstance(q, (int, float)) for q in tag)): die(f"phần {i}: tag là [x, y] 0-1 trong nửa khung")
    if not items[0].get("at"): die(f"phần {i}: mục đầu của halves cần at: [x, y, phóng], chỗ máy quay nhảy tới")
    return {"main": file(sec["main"]), "cells": cells, "spots": [(v.get("at"), v.get("word"), v.get("tag")) for v in items], "main_focus": sec.get("focus", 0.3),
            "ticks": [0] + [extra + k * n for k in range(len(items))]}, extra + n * len(items)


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


def fit(path, w, h):
    """Ảnh tách nền, cắt sát người/ vật, thu vừa ô w x h."""
    a = load(path, keep=True)
    ys, xs = np.where(a[..., 3] > 12)
    if not len(ys) or a[..., 3].min() > 250: die(f"{Path(path).name}: cần PNG nền trong suốt")
    a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    k = min(w / a.shape[1], h / a.shape[0])
    return cv2.resize(a, (max(1, round(a.shape[1] * k)), max(1, round(a.shape[0] * k))), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)


def tint(m, c, k=1.0):
    """Mặt nạ thành lớp một màu."""
    return (m[..., None].astype(np.float32) / 255 * k * np.array([*c, 255], np.float32)).round().astype(np.uint8)


def sticker(a, edge, soft, line=None):
    """Quầng đen quanh vật; line: thêm viền dày màu trắng. Trả (lớp sau lưng, lề nới thêm)."""
    pad = round(edge * 2 + soft * 3)
    m = cv2.copyMakeBorder(a[..., 3], pad, pad, pad, pad, cv2.BORDER_CONSTANT)
    if line:
        n = round(edge) * 2 + 1
        ring = cv2.GaussianBlur(cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))), (0, 0), edge * 0.45)
        m = np.clip((ring.astype(np.float32) - 110) * 6, 0, 255).astype(np.uint8)
    k = round(soft) * 2 + 1
    back = tint(cv2.GaussianBlur(cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))), (0, 0), soft * 0.6), (0, 0, 0), 0.92)
    return (over(back, tint(m, line)) if line else back), pad


def slab(tx, font, w, h, color, slant=0.0, edge=None):
    """Chữ nén đậm vừa ô w x h, nghiêng kiểu đóng dấu."""
    probe = ImageFont.truetype(font, 40)
    none = bytes(probe.getmask("\uffff"))
    if any(c != " " and bytes(probe.getmask(c)) == none for c in tx): font = FONT  # Impact thiếu nhiều chữ có dấu
    z = h
    while z > 8 and ImageFont.truetype(font, round(z)).getlength(tx) > w: z *= 0.96
    f, g = ImageFont.truetype(font, max(8, round(z))), round(z * 0.16)
    im = Image.new("RGBA", (round(f.getlength(tx) + z * slant * 1.6) + 2 * g, round(z * 1.7)), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((im.width / 2, im.height / 2), tx, font=f, fill=color, anchor="mm", stroke_width=max(1, round(z * 0.05)) if edge else 0, stroke_fill=edge or color)
    if slant: im = im.transform(im.size, Image.AFFINE, (1, slant, -slant * im.height / 2, 0, 1, 0), Image.BICUBIC)
    return from_pil(im)


def grid_scene(c, W, H, fps, d, font):
    """Cả đoạn lưới bốn ô. Chia 28 nhịp nhỏ h (nửa phách khi phần dài 14 phách)."""
    h, cw, ch = d / 28, W // 2, H // 2
    f = min(1.4, h / 0.317)  # nhịp gốc 0,317 giây
    shots = [Clip(p, cw, ch, fps, 0, d, c.get("focus", 0.5)) for p in c["cells"]]
    opens = ((0, 3), (3.25, 5), (5.2, 7), (7.15, 9))  # (hé khe, mở hết) từng ô, tính bằng h
    wide = W > H  # khung ngang: vật ở giữa và chữ phải to hơn mới đọc được
    hero = fit(c["hero"], W * 0.84, H * (0.58 if wide else 0.36))
    unit = min(W, H)
    back, pad = sticker(hero, unit * 0.01, unit * 0.022)
    hw, hh, hy = hero.shape[1], hero.shape[0], 0.49
    white = tint(hero[..., 3], (253, 253, 253))
    rise = fit(c["rise"], W * 0.8, H * (0.52 if wide else 0.34)) if c.get("rise") else None
    if rise is not None:
        rback, rpad = sticker(rise, unit * 0.017, unit * 0.012, (255, 255, 255))
        rise = over(rback, cv2.copyMakeBorder(rise, rpad, rpad, rpad, rpad, cv2.BORDER_CONSTANT))
    mark = slab(c["stamp"], font, cw * (0.5 if wide else 0.68), H * (0.11 if wide else 0.05), "#8F1E1E", 0.2) if c["stamp"].strip() else None
    big = slab(c["big"], font, min(W * 0.48, hw * 0.8), H * (0.1 if wide else 0.066), "#23409F", 0, None) if c["big"].strip() else None

    def cells(t):
        im = blank(W, H, "#000000")
        for i, ((a0, a1), sh_) in enumerate(zip(opens, shots)):
            u = t - a0 * h
            if u < 0: continue
            k = 0.5 * clamp((u + 0.7 / fps) / (0.1 * f)) + 0.5 * e_in(seg(t, (a1 - 0.8) * h, a1 * h))
            w = min(cw, max(2, round(cw * k)))
            x0 = min(cw - w, round(cw * 0.1))  # khe hé lộ nửa trái ảnh
            y, pic = (i // 2) * ch, sh_.at(t)[:, x0:x0 + w]
            if i % 2: im[y:y + ch, 2 * cw - w:2 * cw] = pic
            else: im[y:y + ch, :w] = pic
        jolt = sum(math.sin(-31 * (t - e * h)) * math.exp(-11 * (t - e * h)) for e in (1, 3, 5, 7, 9) if 0 <= t - e * h < 0.5) * H * 0.034
        return cv2.warpAffine(im, np.float32([[1, 0, 0], [0, 1, jolt]]), (W, H), borderMode=cv2.BORDER_REFLECT_101) if abs(jolt) > 0.4 else im

    def fn(t):
        im, drop = cells(t), 18 * h
        if t >= drop:  # nền hoá đen trắng, tối dần tới khi chỉ còn mảng sáng
            k, g = seg(t, drop, d), cv2.cvtColor(im[..., :3], cv2.COLOR_RGB2GRAY).astype(np.float32)
            lo = 66 + 52 * e_out(k)
            g = np.clip((g - lo) * (255 / (228 - lo)), 0, 255)[..., None]
            im[..., :3] = np.clip(g + np.array([4, 6, 34], np.float32) * (1 - clamp((t - drop) / 0.12)), 0, 255).astype(np.uint8)
            if mark is not None:
                for i in range(4): im = over(im, place(mark, W, H, cw * (((0.3, 1.7) if wide else (0.5, 1.5))[i % 2]), ch * (0.49 if i < 2 else 1.54), 1 + 0.25 * (1 - e_out(clamp((t - drop) / 0.12)))))
        side = (2 if t >= 15.5 * h else 1 if t >= 11 * h else 0, 2 if t >= 16.7 * h else 1 if t >= 12.5 * h else 0)
        state = (side[0], 1 if t >= 14.5 * h else 0, side[1]) if t < drop else (2, 2, 2)  # trái, giữa, phải: 0 chưa có, 1 bóng trắng, 2 màu thật
        hop = e_out(clamp((t - 26 * h) / (0.12 * f)))
        if any(state) and (rise is None or hop < 1):
            lay = back.copy()
            col = np.zeros_like(hero)
            for i, v in enumerate(state):
                a0, a1 = round(hw * i / 3), round(hw * (i + 1) / 3)
                if v: col[:, a0:a1] = (white if v == 1 else hero)[:, a0:a1]
                else: lay[:, (0 if i == 0 else pad + a0):(lay.shape[1] if i == 2 else pad + a1)] = 0
            lay[pad:pad + hh, pad:pad + hw] = over(lay[pad:pad + hh, pad:pad + hw], col)
            z = 1 + 0.07 * math.exp(-(t - drop) * 9) if t >= drop else 1
            im = over(im, place(lay, W, H, W / 2, H * hy, z))
            if t >= drop and big is not None: im = over(im, place(big, W, H, W / 2, H * hy, mix(0.45, 1, e_out(clamp((t - drop) / 0.16)))))
        if rise is not None and t >= 22 * h:
            q = seg(t, 22 * h, 25 * h)
            y = mix(1.02 + rise.shape[0] / H / 2, 0.72 if wide else 0.76, 1 - (1 - q) ** 1.6)
            y = mix(y, hy, hop) - 0.03 * math.sin(math.pi * clamp((t - 26 * h - 0.09 * f) / (0.16 * f)))
            im = over(im, place(rise, W, H, W / 2, H * y))
        return im
    return fn


def soft_mix(a, b, k, px):
    """Hoà ảnh a sang b (k 0..1), cả hai nhoè px điểm ảnh."""
    H, W = a.shape[:2]
    im = cv2.addWeighted(a, 1 - k, b, k, 0)
    if px < 1: return im
    small = cv2.GaussianBlur(cv2.resize(im, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), max(0.3, px / 4))
    return cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR)


def through(im, inner, hole, q, way=1, leave="zoom"):
    """Chui qua lỗ tròn, q 0..1 của cảnh: tới 0,33 phóng nhẹ; 0,34-0,48 nắp lỗ trượt ra theo hướng way; giữ;
    zoom: 0,75 bật tới rồi qua hẳn lỗ; slide: 0,87 vòng viền quanh lỗ trượt đi."""
    H, W = im.shape[:2]
    x, y, r = hole[0] * W, hole[1] * H, hole[2] * W
    slide = leave == "slide"
    z, cx, cy = 1.0, x, y
    if q < 0.34: z = 1 + (0.06 if slide else 0.18) * e_io(q / 0.33)
    p = 0 if slide or q < 0.75 else 0.2 + 0.8 * clamp((q - 0.75) / 0.22)
    if p:
        z = (math.hypot(W, H) / 2 * 1.06 / r) ** p
        cx, cy = mix(x, W / 2, p), mix(y, H / 2, p)
    if z != 1: im = cv2.warpAffine(im, np.float32([[z, 0, cx - x * z], [0, z, cy - y * z]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    if q < 0.34: return im
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    R, far = r * z, clamp((q - 0.87) / 0.12) ** 1.6 * way * W * 1.3 if slide else 0.0
    dist = R - np.hypot(xx - cx - far, yy - cy)
    m = np.clip(dist + 0.5, 0, 1)[..., None]
    if slide: pic = inner
    elif p: pic = place(inner, W, H, W / 2, H / 2, mix(1.12, 1.0, e_out(p)), edge=True)
    else:
        k = max(2 * r / W, 2 * r / H) * mix(1.4, 1.04, e_out(clamp((q - 0.34) / 0.38)))
        pic = place(inner, W, H, x, y, k, edge=True)
    rim = (1 - 0.5 * np.exp(-np.maximum(dist, 0) / max(2.0, r * 0.07)) * (1 - p))[..., None]  # mép lỗ đổ bóng vào trong
    frame = im
    if far:
        frame = cv2.warpAffine(im, np.float32([[1, 0, far], [0, 1, 0]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
        out_ = np.clip(-dist - r * 0.3 + 0.5, 0, 1)[..., None]
        m = np.maximum(m, out_.astype(np.float32))  # chỉ còn vòng viền quanh lỗ trượt đi, ngoài vòng đã là cảnh sau
        rim = np.maximum(rim, out_)
    out = frame * (1 - m) + pic * m * np.concatenate([np.repeat(rim, 3, 2), np.ones_like(rim)], 2)
    lid = clamp((q - 0.34) / 0.14)
    if lid < 1:  # nắp: đúng phần ảnh trong lỗ, trượt qua cả viền rồi ra khỏi khung
        go = way * lid ** 1.25 * ((W - x if way > 0 else x) + r)
        top = cv2.warpAffine(im, np.float32([[1, 0, go], [0, 1, 0]]), (W, H), borderMode=cv2.BORDER_CONSTANT)
        k = np.clip(r - np.hypot(xx - x - go, yy - y) + 0.5, 0, 1)[..., None]
        out = out * (1 - k) + top * k
    return out.astype(np.uint8)


def wavy(im, p):
    """Cả khung lượn sóng dọc rồi tối dần."""
    H, W = im.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    a = p ** 1.4 * H * 0.032
    im = cv2.remap(im, xx, yy + a * np.sin(xx / W * 2 * math.pi * 1.15 + 0.6 + p), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    return dimmed(im, 1 - 0.85 * clamp((p - 0.25) / 0.75))


def punch(style, q, t):
    if style in ("slide", "swing", "mono", "trio") or style in WHOLE: return 1.0
    if style == "hole": return 1.0
    if style == "dissolve": return 1.0 + 0.04 * q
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
    heavy = HEAVY if Path(HEAVY).is_file() else FONT
    if s.get("word_font"): heavy = font
    before = None  # hình cuối của cảnh trước, cho dissolve
    words, wy = {}, s.get("word_y", 0.49 if W >= H else 0.2)  # khung dọc: chữ ngang đầu, thân người che ít hơn
    if not isinstance(wy, (int, float)) or not 0.05 <= wy <= 0.95: die("word_y từ 0.05 đến 0.95")
    for i, c in enumerate(cuts):
        t0, t1 = at(c["b0"]), at(c["b0"] + c["n"])
        d, st, src = t1 - t0, c["style"], Path(c["src"])
        own_clips = st in ("columns", "halves", "bands")  # các kiểu này tự mở từng tệp
        video = src.suffix.lower() not in IMG and not own_clips
        need = {"slow": d * c["speed"], "ramp": d, "rewind": d * 0.7}.get(st, d)
        left = media_dur(src) - c.get("in", 0) if video else 0
        if video and left < need - 1 / sh.fps:
            print(f"  cảnh báo: {src.name} chỉ còn {left:.1f}s, cảnh {i + 1} cần {need:.1f}s - sẽ đứng hình ở cuối")
        shot = None if own_clips else Clip(src, W, H, sh.fps, c.get("in", 0), need, c.get("focus", 0.4))
        word = None
        if st in ("slide", "swing") and c["word"].strip():
            word = words[c["word"]] = words[c["word"]] if c["word"] in words else big_word(W, H, c["word"].strip(), font)
        own = cover(load(c["subject"], keep=True), W, H, c.get("focus", 0.4)) if st == "swing" and c.get("subject") else None
        if st == "swing" and own is None and word is not None: print(f"  cảnh {i + 1}: chưa có subject, chữ nằm đè trước nhân vật")
        if st == "hole" and i + 1 == len(cuts): die("hole cần một cảnh nữa ở sau để chui sang")
        nxt = cuts[i + 1] if i + 1 < len(cuts) else {}
        peek = None
        if st == "hole" and nxt["style"] not in WHOLE:  # cảnh sau chạy sẵn trong lỗ, tới chỗ cắt thì đúng khung đầu của nó
            lead = min(nxt.get("in", 0), d)
            clip = Clip(nxt["src"], W, H, sh.fps, nxt.get("in", 0) - lead, lead + 0.1, nxt.get("focus", 0.4))
            peek = lambda t, clip=clip, d=d, lead=lead: clip.at(max(0.0, lead - (d - t)))  # noqa: E731
        toy = None
        if c.get("fx") in ("roi", "bat"):
            if not nxt.get("subject"): die(f"cảnh {i + 1}: fx {c['fx']} cần cảnh sau có subject (ảnh tách nền)")
            toy = load(nxt["subject"], keep=True)
            if c["fx"] == "roi": toy = cover(toy, W, H, nxt.get("focus", 0.4))  # rơi đúng chỗ nó đứng ở cảnh sau; bat thì lấy trọn vật
            ys, xs = np.where(toy[..., 3] > 12)
            if not len(ys): die(f"cảnh {i + 1}: subject của cảnh sau nằm ngoài khung, đổi focus")
            spot = ((xs.min() + xs.max() + 1) / 2, (ys.min() + ys.max() + 1) / 2)
            toy = toy[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        dawn = bool(i) and cuts[i - 1].get("fx") == "bat"
        lattice = grid_scene(c, W, H, sh.fps, d, heavy) if st == "grid" else None
        if st in ("columns", "halves", "bands", "mono", "trio"):
            ticks = c.get("ticks") or ([k for k in range(math.ceil(c["n"]))] if st == "mono" else [c["n"] * k / 3 for k in range(3)])
            c["marks"] = [at(c["b0"] + k) - t0 for k in ticks]
            if c["marks"][0]: c["marks"][0] = 0.0
            if st == "halves": c["focus"] = c["main_focus"]
            if st == "mono" and nxt and nxt["style"] == "trio": c["next_word"] = nxt.get("word")
            if st == "bands": c["full"] = at(c["b0"] + c["full"]) - t0
            if st in ("halves", "bands"):
                for (f, f0, _), m, e in zip(c["cells"], c["marks"][st == "halves":], [*c["marks"][1 + (st == "halves"):], d]):
                    if f.suffix.lower() not in IMG and media_dur(f) - f0 < e - m - 1 / sh.fps: print(f"  cảnh báo: {f.name} chỉ còn {media_dur(f) - f0:.1f}s, cần {e - m:.1f}s - sẽ đứng hình ở cuối")
            fat = str(here / s["word_font"]) if s.get("word_font") else WORD if Path(WORD).is_file() else FONT
            lattice = getattr(look, st)(c, W, H, sh.fps, d, *([shot] if st in ("mono", "trio") else []), fat)
        came = before if st == "dissolve" and i and cuts[i - 1]["style"] != "hole" else None
        dirs = (rnd.choice((-1, 1)), rnd.choice((-1, 1)))

        def fn(t, shot=shot, d=d, st=st, dirs=dirs, sp=c["speed"], neg=c["neg"], turn=c["turn"], fx=c.get("fx"),
               word=word, own=own, side=c["side"], dust=c["dust"], lattice=lattice, peek=peek, came=came, hole=c.get("hole"), leave=c.get("exit", "zoom")):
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
            if lattice:
                im = lattice(t)
                return curtain(im, t) if fx == "trang" else flare(im, (t - d + 0.75) / 0.75) if fx == "loe" and t > d - 0.75 else im
            if st == "hole":
                im = one(t)
                return through(im, peek(t), hole, t / d, -1 if side % 2 else 1, leave) if peek is not None else im
            if st == "dissolve":
                im, f = one(t), min(1.4, d / 0.633)
                p = clamp((t + 0.5 / sh.fps) / (0.17 * f))
                return im if came is None or p >= 1 else soft_mix(came(), im, 0.35 + 0.65 * e_out(p), W * 0.024 * (1 - p ** 3))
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
        if toy is not None or dawn or c.get("fx") == "song":
            def fn(t, core=fn, d=d, fx=c.get("fx"), toy=toy, spot=spot if toy is not None else None, dawn=dawn):
                im = core(t)
                if fx == "roi" and t > d - 0.15:
                    p = clamp((t - d + 0.15) / 0.15)
                    im = over(im, place(toy, W, H, spot[0], mix(-0.02 * H, spot[1] - 0.1 * H, p), 1, -16 * (1 - 0.5 * p)))
                a0, a1 = d - min(0.5, d * 0.7), d - min(0.1, d * 0.14)
                if fx == "bat" and a0 <= t < a1:
                    p = clamp((t - a0 + 0.02) / 0.16)
                    im = over(im, place(toy, W, H, W / 2, H * 0.47, (1 + 1.9 * (p - 1) ** 3 + 0.9 * (p - 1) ** 2) * min(W * 0.43 / toy.shape[1], H * 0.4 / toy.shape[0])))
                if fx == "song" and t > d - 0.32: im = wavy(im, clamp((t - d + 0.32) / 0.32))
                return dimmed(im, 0.08 + 0.92 * clamp(t / 0.42) ** 0.8) if dawn and t < 0.42 else im
        last = []

        def before(fn=fn, d=d, last=last):
            if not last: last.append(fn(max(0.0, d - 0.5 / sh.fps)))
            return last[0]
        # cảnh không phải nướng hiệu ứng thì đưa tệp gốc vào CapCut để đổi đoạn, chỉnh màu được
        raw = st in ("hold", "end", "slide") and not c.get("fx") and not dawn and (not video or left >= d)
        sh.scenes.append(Layer(st, 0, d, fn, src=src if raw and a.capcut else None,
                               zoom=[1.0, round(punch(st, 1, 0), 3)], src_in=c.get("in", 0)))
        if st == "slide":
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
        if c.get("subject") and st != "swing" and not (i and (cuts[i - 1]["style"] == "slide" or cuts[i - 1].get("fx") in ("roi", "bat"))) and not (i == 0 and st == "slide"):
            if i == 0: die("cảnh đầu không dùng subject: subject trượt vào trên cảnh đứng trước nó")
            im = cover(load(c["subject"], keep=True), W, H, c.get("focus", 0.4))
            side = -1 if sum(1 for x in cuts[:i] if x.get("subject")) % 2 else 1
            ln = sh.snap(min(a.slide, 0.8 * (t0 - at(cuts[i - 1]["b0"]))))

            def move(t, im=im, ln=ln, side=side):
                # đáp đúng phách: khung cuối của lớp gần trùng khung đầu cảnh sau
                f = lambda u: place(im, W, H, W / 2 + side * W * 1.05 * (1 - e_out(clamp(u / ln))), H / 2)  # noqa: E731
                return blur_time(f, t, 0.9 / sh.fps, sub)
            sh.overlays.append(Layer("truot-" + src.stem, sh.snap(t0 - ln), ln, move))
        if c.get("word") and st not in ("slide", "swing", "trio"):  # một chữ to giữa khung mỗi cảnh, chỉ hiện khi cảnh đã sáng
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
