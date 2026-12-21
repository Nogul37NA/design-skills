#!/usr/bin/env python
"""capkit - tạo dự án CapCut (máy tính, Windows) từ một tệp JSON mô tả cảnh.

  python capkit.py list                      các dự án CapCut đang có
  python capkit.py check  spec.json          soát tệp mô tả, không ghi gì
  python capkit.py preview spec.json         vẽ gần đúng các cảnh thành một ảnh; --video: video nháp có tiếng
  python capkit.py build  spec.json          soát rồi tạo dự án MỚI trong CapCut
  python capkit.py verify "Tên dự án"        kiểm một dự án đã có (tệp thiếu, đoạn chồng nhau)
  python capkit.py pack   "Tên dự án"        nén bản sạch để gửi người khác: đường dẫn tương đối, bỏ mã máy

Không bao giờ ghi đè: trùng tên thì dừng (hoặc --rename để thêm số).
Cần: Python 3.9+, ffprobe. Thời gian trong spec tính bằng giây.
"""
import argparse
import copy
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import uuid
import zipfile
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
IMAGE = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
US = 1_000_000
FONT_UNIT = 6.7 / 1080  # 1 đơn vị cỡ chữ CapCut = 6,7px trên khung rộng 1080 (đo ở bản 10.0.0, font Segoe UI)
FONT_UNITS = {"aeonik": 5.36, "bricolage": 5.25}  # px mỗi đơn vị của font khác, đo từ ảnh chụp CapCut; spec "font_unit" đè lên bảng này
PLACEHOLDER = "##_draftpath_placeholder_0E685133-18CE-45ED-8CB8-2904A212EC80_##"  # thư mục dự án, theo cách CapCut tự ghi
MACHINE_IDS = {"device_id", "mac_address", "hard_disk_id"}
PHOTO_US = 10_800_000_000
DEFAULT_TEXT = {"size": 12, "color": "#FFFFFF", "stroke": "#000000", "stroke_width": 0.06,
                "y": 0.5, "x": 0.5, "align": "center", "width": 0.82, "fade": 0}
CAPTION_TEXT = {"size": 10, "y": 0.72}
TEXT_KEYS = set(DEFAULT_TEXT) | {"text", "start", "duration", "font", "bg", "bg_alpha", "anim", "highlight", "scale",
                                "rotation", "alpha"}
SCENE_KEYS = {"src", "duration", "in", "fit", "zoom", "volume", "text"}
OVER_KEYS = {"src", "start", "duration", "in", "x", "y", "scale", "rotation", "alpha", "anim", "volume", "layer"}
BASE = {"x": 0.5, "y": 0.5, "scale": 1.0, "rotation": 0.0, "alpha": 1.0}
EASE = {
    "linear": lambda p: p,
    "in": lambda p: p ** 3,
    "out": lambda p: 1 - (1 - p) ** 3,
    "inout": lambda p: 4 * p ** 3 if p < 0.5 else 1 - (2 - 2 * p) ** 3 / 2,
    "back": lambda p: 1 + 2.70158 * (p - 1) ** 3 + 1.70158 * (p - 1) ** 2,  # vượt quá rồi về
}
AUDIO_KEYS = {"src", "start", "duration", "in", "volume", "fade_in", "fade_out"}
SPEC_KEYS = {"overlays", "name", "size", "fps", "font", "text_style", "caption_style", "scenes", "texts",
             "audio", "captions", "copy_media", "font_unit"}


def font_unit(font, override=None):
    """Cỡ chữ thật của một đơn vị, tính theo bề ngang khung. Mỗi font một khác."""
    px = override or next((v for k, v in FONT_UNITS.items() if k in Path(font).name.lower()), None)
    return px / 1080 if px else FONT_UNIT


def die(msg):
    sys.exit("LỖI: " + msg)


def uid():
    return str(uuid.uuid4()).upper()


def drafts_root(override=None):
    if override:
        root = Path(override)
    else:
        base = Path(os.environ.get("LOCALAPPDATA", "")) / "CapCut/User Data"
        root = base / "Projects/com.lveditor.draft"
        conf = base / "Config/globalSetting"
        if conf.is_file():  # người dùng có thể đã đổi nơi lưu dự án
            m = re.search(r"^currentCustomDraftPath=(.+)$",
                          conf.read_text("utf-8", errors="replace"), re.M)
            if m and Path(m[1].strip().replace("\\\\", "\\")).is_dir():
                root = Path(m[1].strip().replace("\\\\", "\\"))
    if not root.is_dir():
        die(f"không thấy thư mục dự án CapCut: {root} (chỉ ra bằng --root)")
    return root


def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json",
                        str(path)], capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        raise ValueError(f"ffprobe không đọc được {path}")
    d = json.loads(r.stdout)
    out = {"w": 0, "h": 0, "audio": False, "video": False,
           "dur": float(d.get("format", {}).get("duration") or 0)}
    for s in d.get("streams", []):
        if s["codec_type"] == "audio":
            out["audio"] = True
        elif s["codec_type"] == "video" and not s.get("disposition", {}).get("attached_pic"):
            out["video"] = True
            out["w"], out["h"] = s["width"], s["height"]
            out["dur"] = float(s.get("duration") or out["dur"])
            rot = next((x["rotation"] for x in s.get("side_data_list", []) if "rotation" in x), 0)
            if abs(int(rot)) % 180 == 90:  # video quay dọc bằng điện thoại
                out["w"], out["h"] = out["h"], out["w"]
    return out


def read_srt(path):
    txt = Path(path).read_text("utf-8-sig").replace("\r\n", "\n")
    cues = []
    for block in re.split(r"\n\s*\n", txt.strip()):
        m = re.search(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)[^\n]*\n(.+)",
                      block, re.S)
        if m:
            g = [int(x) for x in m.groups()[:8]]
            a = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000
            b = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000
            cues.append({"text": re.sub(r"<[^>]+>", "", m[9]).strip(), "start": a, "duration": b - a})
    return cues


def wrap(text, font, size, max_px, unit, stars=False):
    """Ngắt dòng theo tiếng, các dòng dài gần bằng nhau. CapCut tự ngắt thì có thể cắt
    giữa một tiếng ("hô|n"), nên luôn ngắt sẵn. Trả (chữ, vừa khung hay không)."""
    try:
        from PIL import ImageFont
        f = ImageFont.truetype(font, 1000)

        def width(t):
            return f.getlength(t) / 1000 * size * unit
    except ImportError:  # không có Pillow: ước lượng dư
        def width(t):
            return len(t) * 0.62 * size * unit
    out, fits = [], True
    for para in text.split("\n"):
        words = para.split()
        best = [(0, 0.0, [])]  # (số dòng, tổng bình phương phần trống, các dòng)
        for j in range(1, len(words) + 1):
            cand = []
            for i in range(j):
                line = " ".join(words[i:j])
                w = width(line.replace("*", "") if stars else line)
                if w <= max_px or i == j - 1:
                    n, cost, ls = best[i]
                    cand.append((n + 1, cost + (max_px - w) ** 2, ls + [line]))
                    if w > max_px:
                        fits = False
            best.append(min(cand, key=lambda x: x[:2]))
        out += best[-1][2] or [""]
    return "\n".join(out), fits


def load(spec_path):
    """Đọc spec, điền mặc định, trả (spec, lỗi, cảnh báo)."""
    path = Path(spec_path).resolve()
    try:
        s = json.loads(path.read_text("utf-8-sig"))
    except (OSError, ValueError) as e:
        die(f"không đọc được {path}: {e}")
    err, warn = [], []

    def unknown(d, keys, where):
        for k in sorted(set(d) - keys):
            err.append(f"{where}: khoá lạ '{k}'")

    unknown(s, SPEC_KEYS, "spec")
    s.setdefault("size", [1080, 1920])
    s.setdefault("fps", 30)
    s.setdefault("font", "C:/Windows/Fonts/segoeuib.ttf")
    if not s.get("name") or re.search(r'[<>:"/\\|?*]', s["name"]) or s["name"] != s["name"].strip(" ."):
        err.append("name: cần tên dự án hợp lệ để làm tên thư mục")
    if not s.get("scenes"):
        err.append("scenes: cần ít nhất một cảnh")
    W, H = s["size"]

    def snap(t):  # về đúng mép khung hình
        return int(round(round(t * s["fps"]) * US / s["fps"]))

    def media(item, where, want):
        p = Path(item.get("src", ""))
        p = p if p.is_absolute() else path.parent / p
        item["path"] = p.resolve()
        if not p.is_file():
            err.append(f"{where}: thiếu tệp {p}")
            return False
        try:
            item["info"] = probe(p)
        except ValueError as e:
            err.append(f"{where}: {e}")
            return False
        if not item["info"][want]:
            err.append(f"{where}: {p.name} không có {'hình' if want == 'video' else 'tiếng'}")
            return False
        return True

    # cỡ chữ tính theo bề ngang khung: khung ngang dùng số nhỏ hơn cho cùng cảm giác
    k = 0.55 if W > H else 1
    base_text = {**DEFAULT_TEXT, "size": round(DEFAULT_TEXT["size"] * k, 1)}
    cap_text = {**CAPTION_TEXT, "size": round(CAPTION_TEXT["size"] * k, 1), "y": 0.85 if W > H else CAPTION_TEXT["y"]}

    texts, t = [], 0.0
    for i, sc in enumerate(s.get("scenes", []), 1):
        where = f"cảnh {i}"
        unknown(sc, SCENE_KEYS, where)
        ok = media(sc, where, "video")
        sc["photo"] = sc["path"].suffix.lower() in IMAGE
        left = sc["info"]["dur"] - sc.get("in", 0) if ok and not sc["photo"] else None
        if "duration" not in sc:
            sc["duration"] = 3 if left is None else left
        if sc["duration"] <= 0:
            err.append(f"{where}: thời lượng phải lớn hơn 0")
        elif left is not None and sc["duration"] > left + 0.5 / s["fps"]:
            err.append(f"{where}: cần {sc['duration']:.2f}s nhưng clip chỉ còn {left:.2f}s")
        if sc.get("fit", "cover") not in ("cover", "contain"):
            err.append(f"{where}: fit phải là cover hoặc contain")
        if ok and sc.get("fit", "cover") == "cover":
            z = max(W / sc["info"]["w"], H / sc["info"]["h"])
            if z > 1.5:
                warn.append(f"{where}: nguồn nhỏ, phải phóng {z:.1f} lần - hình sẽ mờ")
        sc["t0"], sc["t1"] = snap(t), snap(t + sc["duration"])
        if sc.get("text"):
            tx = sc["text"] if isinstance(sc["text"], dict) else {"text": sc["text"]}
            texts.append({"start": t, "duration": sc["duration"], **tx, "_w": where})
        t += sc["duration"]
    s["end"] = snap(t)

    for i, tx in enumerate(s.get("texts", []), 1):
        texts.append({**tx, "_w": f"chữ {i}"})
    if s.get("captions"):
        c = path.parent / s["captions"]
        if not c.is_file():
            err.append(f"captions: thiếu tệp {c}")
        else:
            cues = read_srt(c)
            if not cues:
                err.append(f"captions: {c.name} không có câu nào")
            for i, cue in enumerate(cues, 1):
                texts.append({**cap_text, **s.get("caption_style", {}), **cue,
                              "_w": f"phụ đề {i}", "_cap": True})
    s["all_texts"], blink = [], []
    for tx in texts:
        where, cap = tx.pop("_w"), tx.pop("_cap", False)
        unknown(tx, TEXT_KEYS, where)
        tx = {**base_text, "font": s["font"], **({} if cap else s.get("text_style", {})), **tx, "cap": cap}
        if not str(tx.get("text", "")).strip() or "start" not in tx or tx.get("duration", 0) <= 0:
            err.append(f"{where}: cần text, start và duration > 0")
            continue
        for k in ("color", "stroke", "bg", "highlight"):
            if tx.get(k) and not re.fullmatch(r"#[0-9a-fA-F]{6}", tx[k]):
                err.append(f"{where}: {k} phải có dạng #RRGGBB")
        if not Path(tx["font"]).is_file():
            err.append(f"{where}: không thấy font {tx['font']}")
        else:
            tx["unit"] = font_unit(tx["font"], s.get("font_unit"))
            tx["text"], fits = wrap(tx["text"], tx["font"], tx["size"], tx["width"] * W, tx["unit"] * W,
                                    bool(tx.get("highlight")))
            if not fits:
                warn.append(f"{where}: có tiếng rộng hơn khung chữ, giảm size")
            if tx["cap"] and tx["text"].count("\n") > 1:
                warn.append(f"{where}: phụ đề dài quá 2 dòng")
        if H > W and not 0.10 <= tx["y"] <= 0.80:
            warn.append(f"{where}: y={tx['y']} nằm ngoài vùng an toàn dọc (0.10-0.80), dễ bị giao diện app che")
        if len(tx["text"]) / tx["duration"] > 20:
            warn.append(f"{where}: {len(tx['text']) / tx['duration']:.0f} ký tự/giây, khó đọc kịp")
        tx.update(where=where, t0=snap(tx["start"]), t1=snap(tx["start"] + tx["duration"]))
        if tx["t1"] <= tx["t0"]:
            err.append(f"{where}: ngắn hơn một khung hình")
        if tx["t1"] > s["end"]:
            warn.append(f"{where}: kéo dài quá hết hình")
        tx["base"], tx["kf"] = motion(tx, tx["t1"] - tx["t0"], where, err, s["fps"])
        if "alpha" in tx["kf"] or tx["fade"]:
            blink.append(where)
        f = min(round(tx["fade"] * US), (tx["t1"] - tx["t0"]) // 2)
        if f and "alpha" not in tx["kf"]:
            d, a = tx["t1"] - tx["t0"], tx["base"]["alpha"]
            tx["kf"]["alpha"] = [(0, 0.0, "linear"), (f, a, "linear"), (d - f, a, "linear"), (d, 0.0, "linear")]
        s["all_texts"].append(tx)

    for i, o in enumerate(s.get("overlays", []), 1):
        where = f"lớp {i} ({Path(o.get('src', '')).name})"
        unknown(o, OVER_KEYS, where)
        if not media(o, where, "video"):
            continue
        o["photo"] = o["path"].suffix.lower() in IMAGE
        if "start" not in o or o.get("duration", 0) <= 0:
            err.append(f"{where}: cần start và duration > 0")
            continue
        if not o["photo"] and o["duration"] > o["info"]["dur"] - o.get("in", 0) + 0.5 / s["fps"]:
            err.append(f"{where}: dài hơn clip nguồn")
        o["t0"], o["t1"] = snap(o["start"]), snap(o["start"] + o["duration"])
        if o["start"] < 0 or o["t1"] > s["end"]:
            err.append(f"{where}: nằm ngoài thời lượng video")
        o["base"], o["kf"] = motion(o, o["t1"] - o["t0"], where, err, s["fps"])
        big = max([o["base"]["scale"]] + [p[1] for p in o["kf"].get("scale", [])])
        z = big * min(W / o["info"]["w"], H / o["info"]["h"])
        if z > 1.5:
            warn.append(f"{where}: phóng {z:.1f} lần - hình sẽ mờ")

    if blink:
        warn.append(f"{len(blink)} chữ có mốc mờ dần ({blink[0]}...): đã thấy nhấp nháy trong CapCut - nên để chữ đứng yên, bỏ fade và alpha")
    moving = [o for o in s.get("overlays", []) if o.get("kf")]
    if moving:
        warn.append(f"{len(moving)} lớp dùng anim ({moving[0]['path'].name}...): đã thấy CapCut đặt sai chỗ - nên dựng sẵn chuyển động vào clip .mov trong suốt")

    placed = [o for o in s.get("overlays", []) if "t0" in o]
    if 0 < sum("layer" in o for o in placed) < len(placed):
        err.append("overlays: đặt layer cho tất cả các lớp hoặc không lớp nào")
    else:
        for lane in layers(placed):
            lane = sorted(lane, key=lambda o: o["t0"])
            for a, b in zip(lane, lane[1:]):
                if b["t0"] < a["t1"]:
                    err.append(f"layer {a['layer']}: {a['path'].name} và {b['path'].name} trùng giờ tại {b['t0'] / US:.2f}s")
        if len(layers(placed)) > 15:
            warn.append(f"overlays: tới {len(layers(placed))} track, khó chỉnh trong CapCut - nên gom bằng layer")

    def box(tx):  # khung chữ ước lượng, px
        n = marked(tx)[0].split("\n")
        u = tx.get("unit", FONT_UNIT)
        h = len(n) * tx["size"] * u * W * 1.3
        w = max(map(len, n)) * tx["size"] * u * W * 0.55
        return tx["x"] * W - w / 2, tx["y"] * H - h / 2, tx["x"] * W + w / 2, tx["y"] * H + h / 2

    for i, a in enumerate(s["all_texts"]):
        for b in s["all_texts"][i + 1:]:
            p, q = box(a), box(b)
            if (a["t0"] < b["t1"] and b["t0"] < a["t1"] and p[0] < q[2] and q[0] < p[2]
                    and min(p[3], q[3]) - max(p[1], q[1]) > 0.2 * min(p[3] - p[1], q[3] - q[1])):
                warn.append(f"{a['where']} và {b['where']}: chữ đè lên nhau")

    for i, a in enumerate(s.get("audio", []), 1):
        where = f"âm thanh {i}"
        unknown(a, AUDIO_KEYS, where)
        if not media(a, where, "audio"):
            continue
        a.setdefault("start", 0)
        left = a["info"]["dur"] - a.get("in", 0)
        a.setdefault("duration", min(left, t - a["start"]))
        if a["duration"] <= 0 or a["duration"] > left + 0.5 / s["fps"]:
            err.append(f"{where}: thời lượng {a['duration']:.2f}s không hợp lệ (tệp còn {left:.2f}s)")
        a["t0"], a["t1"] = snap(a["start"]), snap(a["start"] + a["duration"])
        if a["t1"] > s["end"]:
            warn.append(f"{where}: kéo dài quá hết hình, cuối video sẽ đen")
    return s, err, warn


def motion(item, dur, where, err, fps):
    """anim -> {thuộc tính: [(micro giây, giá trị, easing)]}, giá trị tuyệt đối."""
    base = {k: item.get(k, v) for k, v in BASE.items()}
    anim = item.get("anim") or []
    if isinstance(anim, str):
        b, sc = base, base["scale"]
        presets = {"pop": [[0, {"scale": sc * 0.3, "alpha": 0}], [0.1, {"alpha": b["alpha"]}], [0.3, {"scale": sc}, "back"]],
                   "up": [[0, {"y": b["y"] + 0.04, "alpha": 0}], [0.3, {"y": b["y"], "alpha": b["alpha"]}, "out"]]}
        if anim not in presets:
            err.append(f"{where}: anim phải là {', '.join(presets)} hoặc danh sách mốc")
            return base, {}
        anim = presets[anim]
    out, last = {}, -1
    for k in anim:
        t, props, ease = k[0], k[1], (k[2] if len(k) > 2 else "linear")
        if set(props) - set(BASE) or ease not in EASE:
            err.append(f"{where}: mốc {t}s có thuộc tính hoặc easing lạ")
            continue
        if t < last or t > dur / US + 1 / fps:
            err.append(f"{where}: mốc {t}s sai thứ tự hoặc quá thời lượng")
        last = t
        u = min(dur, round(round(t * fps) * US / fps))
        for p, v in props.items():
            pts = out.setdefault(p, [])
            if not pts and u > 0:
                pts.append((0, base[p], "linear"))
            pts.append((u, v, ease))
    return base, out


def value(item, prop, u):
    """Giá trị thuộc tính tại u micro giây tính từ đầu đoạn."""
    pts = item["kf"].get(prop)
    if not pts:
        return item["base"][prop]
    for (t0, a, _), (t1, b, e) in zip(pts, pts[1:]):
        if u < t1:
            return a if u <= t0 else a + (b - a) * EASE[e]((u - t0) / (t1 - t0))
    return pts[-1][1]


def sampled(item, prop, fps):
    """CapCut chỉ nhận nội suy thẳng: easing cong được chia thành các mốc cách 2 khung hình."""
    pts = item["kf"][prop]
    out = [(pts[0][0], pts[0][1])]
    for (t0, a, _), (t1, b, e) in zip(pts, pts[1:]):
        n = 1 if e == "linear" or a == b else max(1, min(14, round((t1 - t0) / US * fps / 2)))
        for k in range(1, n + 1):
            t = t0 + (t1 - t0) * k // n
            if t > out[-1][0]:
                out.append((t, a + (b - a) * EASE[e](k / n)))
    return out


def layers(items):
    """Xếp lớp: mục viết sau nằm trên mục viết trước nếu trùng giờ.
    Có "layer" thì theo số đó (số lớn nằm trên) - gọn track hơn khi có nhiều lớp."""
    if items and all("layer" in x for x in items):
        return [[x for x in items if x["layer"] == n] for n in sorted({x["layer"] for x in items})]
    lane = []
    for i, a in enumerate(items):
        lane.append(1 + max((lane[j] for j in range(i) if items[j]["t0"] < a["t1"] and a["t0"] < items[j]["t1"]), default=-1))
    return [[it for it, l in zip(items, lane) if l == n] for n in range(max(lane, default=-1) + 1)]


def marked(tx):
    """Tách *từ khoá* -> (chữ trơn, [(đoạn, có nhấn)])."""
    if not tx.get("highlight"):
        return tx["text"], [(tx["text"], False)]
    parts = [(p, i % 2 == 1) for i, p in enumerate(tx["text"].split("*")) if p]
    return "".join(p for p, _ in parts), parts


def rgb(h):
    return [round(int(h[i:i + 2], 16) / 255, 4) for i in (1, 3, 5)]


def keyframes(prop, points):
    return {"id": uid(), "material_id": "", "property_type": prop, "keyframe_list": [
        {"id": uid(), "curveType": "Line", "graphID": "", "time_offset": int(t), "values": [v],
         "left_control": {"x": 0.0, "y": 0.0}, "right_control": {"x": 0.0, "y": 0.0}}
        for t, v in points]}


def text_material(tx):
    plain, parts = marked(tx)
    style = {"fill": {"alpha": 1.0, "content": {"render_type": "solid",
                                                "solid": {"alpha": 1.0, "color": rgb(tx["color"])}}},
             "font": {"id": "", "path": Path(tx["font"]).as_posix()},
             # CapCut đếm theo đơn vị UTF-16 (emoji tính 2)
             "range": [0, len(plain.encode("utf-16-le")) // 2],
             "size": float(tx["size"]), "bold": False, "italic": False, "underline": False, "strokes": []}
    flag = 7
    if tx.get("stroke") and tx["stroke_width"] > 0:
        flag |= 8
        style["strokes"] = [{"content": {"render_type": "solid", "solid": {"alpha": 1.0, "color": rgb(tx["stroke"])}},
                             "width": tx["stroke_width"]}]
    styles, at = [], 0
    for p, hot in parts:
        st, n = copy.deepcopy(style), len(p.encode("utf-16-le")) // 2
        st["range"] = [at, at + n]
        if hot:
            st["fill"]["content"]["solid"]["color"] = rgb(tx["highlight"])
        styles.append(st)
        at += n
    m = {"id": uid(), "type": "subtitle" if tx["cap"] else "text",
         "content": json.dumps({"styles": styles, "text": plain}, ensure_ascii=False),
         "alignment": {"left": 0, "center": 1, "right": 2}[tx["align"]], "typesetting": 0,
         "letter_spacing": 0.0, "line_spacing": 0.02, "line_feed": 1, "line_max_width": 0.98,  # đã ngắt dòng sẵn trong wrap()
         "force_apply_line_max_width": False, "global_alpha": 1.0, "font_path": Path(tx["font"]).as_posix(),
         "font_size": float(tx["size"]), "text_color": tx["color"], "check_flag": flag}
    if tx.get("bg"):
        m.update(check_flag=flag | 16, background_style=1, background_color=tx["bg"],
                 background_alpha=tx.get("bg_alpha", 0.8), background_round_radius=0.2,
                 background_height=0.14, background_width=0.14,
                 background_horizontal_offset=0.0, background_vertical_offset=0.0)
    return m


def assemble(s, folder, root, copy_media):
    sk = json.loads((ASSETS / "skeleton.json").read_text("utf-8"))
    c, meta = sk["content"], sk["meta"]
    mats = c["materials"]
    W, H = s["size"]
    now = int(time.time() * US)
    c.update(id=uid(), duration=s["end"], fps=float(s["fps"]))
    c["canvas_config"].update(width=W, height=H, ratio="original")
    pool = {}

    def stored(path):
        """Đường dẫn ghi vào dự án; --copy thì chép tư liệu vào thư mục dự án."""
        if path not in pool:
            pool[path] = path.as_posix()
            if copy_media:
                d = folder / "media"
                d.mkdir(exist_ok=True)
                dst = d / f"{len(pool):02d}_{path.name}"
                shutil.copy2(path, dst)
                pool[path] = (root / s["name"] / "media" / dst.name).as_posix()
        return pool[path]

    def stored_font(font):
        """--copy thì font cũng đi theo dự án (media/fonts)."""
        if not copy_media or Path(font).parent.as_posix().lower() == "c:/windows/fonts":
            return Path(font).as_posix()                  # font Windows: máy nào cũng có, không chép (bản quyền)
        d = folder / "media" / "fonts"
        d.mkdir(parents=True, exist_ok=True)
        if not (d / Path(font).name).exists():
            shutil.copy2(font, d / Path(font).name)
        return (root / s["name"] / "media" / "fonts" / Path(font).name).as_posix()

    def helper(*kinds):
        refs = []
        for k in kinds:
            h = {**copy.deepcopy(sk["helpers"][k]), "id": uid()}
            mats[k].append(h)
            refs.append(h["id"])
        return refs

    def segment(mat_id, t0, t1, src, refs, **kw):
        g = copy.deepcopy(sk["segment"])
        g.update(id=uid(), material_id=mat_id, extra_material_refs=refs,
                 target_timerange={"start": t0, "duration": t1 - t0},
                 source_timerange=None if src is None else {"start": int(src * US), "duration": t1 - t0})
        g.update(kw)
        return g

    def track(kind, segs):
        n = len(c["tracks"])
        for g in segs:
            g["track_render_index"] = n
        c["tracks"].append({**copy.deepcopy(sk["track"]), "id": uid(), "type": kind, "segments": segs})

    def into_meta(path, kind, dur, w=0, h=0):
        item = {**copy.deepcopy(sk["meta_item"]), "id": str(uuid.uuid4()), "file_Path": stored(path),
                "extra_info": path.name, "metetype": kind, "duration": dur, "width": w, "height": h,
                "create_time": now // US, "import_time": now // US, "import_time_ms": now,
                "roughcut_time_range": {"start": 0, "duration": dur}}
        meta["draft_materials"][0]["value"].append(item)
        return item["id"]

    known = {}

    def visual(sc):
        i = sc["info"]
        total = PHOTO_US if sc["photo"] else int(i["dur"] * US)
        if sc["path"] not in known:
            kind = "photo" if sc["photo"] else "video"
            known[sc["path"]] = into_meta(sc["path"], kind, 5 * US if sc["photo"] else total, i["w"], i["h"])
        v = copy.deepcopy(sk["video"])
        v.update(id=uid(), type="photo" if sc["photo"] else "video", duration=total, path=stored(sc["path"]),
                 material_name=sc["path"].name, width=i["w"], height=i["h"], has_audio=i["audio"],
                 local_material_id=known[sc["path"]])
        mats["videos"].append(v)
        return v, total

    def curves(it, alpha):
        """Keyframe của lớp hình và chữ."""
        out = []
        for prop, kind, f in (("x", "KFTypePositionX", lambda v: v * 2 - 1), ("y", "KFTypePositionY", lambda v: 1 - v * 2),
                              ("scale", "KFTypeScaleX", float), ("rotation", "KFTypeRotation", float),
                              ("alpha", alpha, float)):
            if prop in it["kf"]:
                out.append(keyframes(kind, [(t, f(v)) for t, v in sampled(it, prop, s["fps"])]))
                if kind == "KFTypeScaleX" and alpha == "KFTypeGlobalAlpha":
                    # chữ không có uniform_scale: CapCut ghi cả X lẫn Y khi phóng to/thu nhỏ chữ
                    out.append(keyframes("KFTypeScaleY", [(t, f(v)) for t, v in sampled(it, prop, s["fps"])]))
        return out

    def placed(it):
        v = {k: value(it, k, 0) for k in BASE}
        return {"scale": {"x": v["scale"], "y": v["scale"]}, "rotation": v["rotation"], "alpha": v["alpha"],
                "transform": {"x": v["x"] * 2 - 1, "y": 1 - v["y"] * 2},
                "flip": {"vertical": False, "horizontal": False}}

    full = ("speeds", "placeholder_infos", "canvases", "sound_channel_mappings", "material_colors", "vocal_separations")
    segs = []
    for sc in s["scenes"]:
        i, dur = sc["info"], sc["t1"] - sc["t0"]
        v, total = visual(sc)
        # CapCut: scale 1.0 = vừa khít trong khung (contain)
        rx, ry = W / i["w"], H / i["h"]
        base = max(rx, ry) / min(rx, ry) if sc.get("fit", "cover") == "cover" else 1.0
        z0, z1 = sc.get("zoom", [1, 1])
        src = 0 if sc["photo"] else sc.get("in", 0)
        src = min(src, max(0, (total - dur) / US))  # làm tròn khung không được vượt cuối clip
        vol = float(sc.get("volume", 1))
        g = segment(v["id"], sc["t0"], sc["t1"], src,
                    helper(*full), volume=vol, last_nonzero_volume=vol or 1.0)
        g["clip"]["scale"] = {"x": base * z0, "y": base * z0}
        g["uniform_scale"] = {"on": True, "value": 1.0}
        if z0 != z1:
            g["common_keyframes"] = [keyframes("KFTypeScaleX", [(0, base * z0), (dur, base * z1)])]
        segs.append(g)
    track("video", segs)

    for n, lane in enumerate(layers(s.get("overlays", [])), 1):
        segs = []
        for o in lane:
            v, total = visual(o)
            src = 0 if o["photo"] else min(o.get("in", 0), max(0, (total - o["t1"] + o["t0"]) / US))
            vol = float(o.get("volume", 0))
            g = segment(v["id"], o["t0"], o["t1"], src, helper(*full), clip=placed(o), render_index=n,
                        volume=vol, last_nonzero_volume=vol or 1.0, common_keyframes=curves(o, "KFTypeAlpha"))
            segs.append(g)
        track("video", segs)

    def lanes(items):
        """Chia đoạn chồng giờ nhau ra các track khác nhau."""
        out = []
        for it in sorted(items, key=lambda x: x["t0"]):
            lane = next((l for l in out if l[-1]["t1"] <= it["t0"]), None)
            if lane is None:
                out.append([it])
            else:
                lane.append(it)
        return out

    for lane in lanes(s.get("audio", [])):
        segs = []
        for a in lane:
            dur_file = int(a["info"]["dur"] * US)
            m = {"id": uid(), "type": "extract_music", "name": a["path"].name, "path": stored(a["path"]),
                 "duration": dur_file, "app_id": 0, "category_id": "", "category_name": "local",
                 "check_flag": 1, "copyright_limit_type": "none", "effect_id": "", "formula_id": "",
                 "intensifies_path": "", "music_id": "", "source_platform": 0, "wave_points": [],
                 "local_material_id": into_meta(a["path"], "music", dur_file)}
            mats["audios"].append(m)
            refs = helper("speeds", "placeholder_infos", "sound_channel_mappings", "vocal_separations")
            if a.get("fade_in") or a.get("fade_out"):
                f = {"id": uid(), "type": "audio_fade", "fade_type": 0,
                     "fade_in_duration": int(a.get("fade_in", 0) * US),
                     "fade_out_duration": int(a.get("fade_out", 0) * US)}
                mats["audio_fades"].append(f)
                refs.append(f["id"])
            vol = float(a.get("volume", 1))
            src = min(a.get("in", 0), max(0, (dur_file - a["t1"] + a["t0"]) / US))
            segs.append(segment(m["id"], a["t0"], a["t1"], src, refs, clip=None, hdr_settings=None,
                                uniform_scale=None, volume=vol, last_nonzero_volume=vol or 1.0))
        track("audio", segs)

    n = 0
    for cap in (True, False):  # phụ đề một track riêng để sửa kiểu hàng loạt trong CapCut
        for lane in lanes([x for x in s["all_texts"] if x["cap"] == cap]):
            segs = []
            for tx in lane:
                m = text_material({**tx, "font": stored_font(tx["font"])})
                mats["texts"].append(m)
                # y trong spec: 0 = mép trên, 1 = mép dưới; CapCut: +1 trên, -1 dưới
                g = segment(m["id"], tx["t0"], tx["t1"], None, [], clip=placed(tx), hdr_settings=None,
                            render_index=14000 + n, common_keyframes=curves(tx, "KFTypeGlobalAlpha"))
                segs.append(g)
                n += 1
            track("text", segs)

    meta.update(draft_id=uid(), draft_name=s["name"], draft_fold_path=(root / s["name"]).as_posix(),
                draft_root_path=str(root), tm_draft_create=now, tm_draft_modified=now, tm_duration=s["end"])
    return c, meta


def report(err, warn):
    for w in warn:
        print("  cảnh báo:", w)
    for e in err:
        print("  LỖI:", e)


def straight_alpha(path, dur):
    """Lớp .mov trong suốt có màu chưa nhân alpha: CapCut hiện viền sáng quanh mép mờ."""
    from PIL import Image, ImageChops
    w = h = 240
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vf", f"fps={max(1, 8 / max(dur, 0.1)):.3f},scale={w}:{h}:flags=neighbor",
                        "-frames:v", "8", "-f", "rawvideo", "-pix_fmt", "rgba", "-"], capture_output=True).stdout
    bad = 0
    for i in range(0, len(r) - w * h * 4 + 1, w * h * 4):
        c = Image.frombytes("RGBA", (w, h), r[i:i + w * h * 4]).split()
        over = ImageChops.subtract(ImageChops.lighter(ImageChops.lighter(c[0], c[1]), c[2]), c[3])
        bad = max(bad, sum(over.histogram()[32:]))
    return bad > 30


def cmd_check(args):
    s, err, warn = load(args.spec)
    if not err:
        bad = []
        for p, d in {o["path"]: (o["t1"] - o["t0"]) / US for o in s.get("overlays", []) if o["path"].suffix.lower() == ".mov"}.items():
            if straight_alpha(p, d):
                bad.append(p.name)
        if bad:
            warn.append(f"{', '.join(bad)}: màu chưa nhân alpha, CapCut sẽ hiện viền sáng. Sửa: ffmpeg -i vao.mov -vf "
                        '"format=gbrap12le,premultiply=inplace=1" -c:v prores_ks -profile:v 4444 -pix_fmt yuva444p10le ra.mov')
    report(err, warn)
    if err:
        sys.exit(1)
    print(f"Ổn: {len(s['scenes'])} cảnh, {len(s.get('overlays', []))} lớp, {s['end'] / US:.2f}s, {len(s['all_texts'])} chữ/phụ đề, "
          f"{len(s.get('audio', []))} âm thanh")
    return s


def job_gate(start, video=None, skip=None):
    """Có job.md ở thư mục này hoặc trên nó (tối đa 4 cấp) thì phải qua cổng soat.py của skill video-editing."""
    import subprocess
    here = Path(start).resolve()
    job = next((d / "job.md" for d in [here, *here.parents][:5] if (d / "job.md").is_file()), None)
    tool = Path(__file__).resolve().parents[2] / "video-editing" / "scripts" / "soat.py"
    if not job or "```soat" not in job.read_text("utf-8", "replace"):
        return print("  lưu ý: không có job.md, không qua cổng soát")
    if skip:
        return print(f"  BỎ QUA CỔNG SOÁT, lý do: {skip}")
    if not tool.is_file():
        sys.exit(f"LỖI: có {job} nhưng thiếu skill video-editing (soat.py)")
    if video == "":
        sys.exit("LỖI: thêm --duyet VIDEO.mp4 (bản đã soát và đã nghe) để qua cổng gửi")
    sys.stdout.flush()
    cmd = ["gui", str(job), str(video)] if video else ["truoc", str(job)]
    if subprocess.run([sys.executable, str(tool), *cmd]).returncode:
        sys.exit("DỪNG: chưa qua cổng soát. Sửa LỖI ở trên; chỉ dùng --bo-cong \"lý do\" khi người dùng đồng ý.")


def cmd_build(args):
    s = cmd_check(args)
    job_gate(Path(args.spec).resolve().parent, skip=args.bo_cong)
    root = drafts_root(args.root)
    name, k = s["name"], 2
    while (root / s["name"]).exists():
        if not args.rename:
            die(f"đã có dự án '{s['name']}' - đổi name hoặc thêm --rename")
        s["name"] = f"{name} ({k})"
        k += 1
    # Dựng xong ở chỗ tạm rồi mới chuyển vào, để CapCut không thấy dự án dở dang
    tmp = Path(tempfile.mkdtemp(prefix="capkit_"))
    try:
        c, meta = assemble(s, tmp, root, args.copy or s.get("copy_media", False))
        for fn, data in (("draft_content.json", c), ("draft_meta_info.json", meta)):
            (tmp / fn).write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), "utf-8")
        shutil.copytree(tmp, root / s["name"])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"Đã tạo: {root / s['name']}")
    check_draft(root / s["name"])


class Painter:
    """Vẽ gần đúng từng khung hình của spec, không cần CapCut."""

    def __init__(self, s, width, tmp):
        self.s, self.W = s, width
        self.H = round(width * s["size"][1] / s["size"][0] / 2) * 2
        self.tmp, self.src, self.text = Path(tmp), {}, {}

    def frame(self, it, u):
        from PIL import Image
        if it["photo"]:
            if it["path"] not in self.src:
                im = Image.open(it["path"]).convert("RGBA")
                im.thumbnail((self.W * 2, self.H * 2))
                self.src[it["path"]] = im
            return self.src[it["path"]]
        d = self.tmp / str(id(it))
        ext = "png" if it["path"].suffix.lower() == ".mov" and "base" in it else "jpg"  # lớp .mov: giữ nền trong suốt
        if not d.is_dir():
            d.mkdir()
            subprocess.run(["ffmpeg", "-v", "error", "-ss", str(it.get("in", 0)), "-t", str((it["t1"] - it["t0"]) / US),
                            "-i", str(it["path"]), "-vf", f"fps={self.s['fps']},scale={self.W}:-2" + (":out_color_matrix=bt601:out_range=pc" if ext == "jpg" else ""),  # JPG đọc theo BT.601
                            *(["-pix_fmt", "rgba"] if ext == "png" else []), str(d / f"%05d.{ext}")], check=True)
        fs = len(list(d.iterdir()))
        im = Image.open(d / f"{min(fs, int(u / US * self.s['fps']) + 1):05d}.{ext}").convert("RGBA")
        if ext == "png":  # CapCut coi màu trong .mov là đã nhân alpha
            im = Image.frombytes("RGBa", im.size, im.tobytes()).convert("RGBA")
        return im

    def words(self, i, tx):
        from PIL import Image, ImageDraw, ImageFont
        if i not in self.text:
            px = tx["size"] * tx["unit"] * self.W * 2  # vẽ gấp đôi cho nét
            font = ImageFont.truetype(tx["font"], round(px))
            plain, parts = marked(tx)
            lines, gap = plain.split("\n"), px * 1.36
            w = max(font.getlength(x) for x in lines)
            pad = px * 0.6
            im = Image.new("RGBA", (round(w + pad * 2), round(gap * len(lines) + pad * 2)), (0, 0, 0, 0))
            d, m = ImageDraw.Draw(im), px * 0.25
            if tx.get("bg"):
                d.rounded_rectangle((pad - m, pad, pad + w + m, im.height - pad), m, fill=tx["bg"])
            row = 0
            free = {"left": 0, "center": 0.5, "right": 1}[tx["align"]]
            x = pad + (w - font.getlength(lines[0])) * free
            for p, hot in parts:
                for k, piece in enumerate(p.split("\n")):
                    if k:
                        row += 1
                        x = pad + (w - font.getlength(lines[row])) * free
                    d.text((x, pad + gap * (row + 0.5)), piece, tx["highlight"] if hot else tx["color"], font, "lm",
                           stroke_width=round(px * 0.05) if tx.get("stroke") else 0, stroke_fill=tx.get("stroke"))
                    x += font.getlength(piece)
            self.text[i] = im
        return self.text[i]

    def stick(self, bg, im, it, u, fit):
        from PIL import Image
        v = {k: value(it, k, u) for k in BASE}
        w, h = round(im.width * fit * v["scale"]), round(im.height * fit * v["scale"])
        if w < 1 or h < 1 or v["alpha"] <= 0:
            return
        im = im.resize((w, h), Image.BILINEAR)
        if v["rotation"]:
            im = im.rotate(-v["rotation"], Image.BICUBIC, expand=True)  # CapCut: dương là thuận kim đồng hồ
        if v["alpha"] < 1:
            im.putalpha(im.getchannel("A").point(lambda a: int(a * min(1, v["alpha"]))))
        x, y = round(v["x"] * self.W - im.width / 2), round(v["y"] * self.H - im.height / 2)
        if x < self.W and y < self.H and x + im.width > 0 and y + im.height > 0:
            bg.alpha_composite(im, (max(x, 0), max(y, 0)), (max(-x, 0), max(-y, 0)))

    def at(self, t):
        from PIL import Image
        s, W, H, u = self.s, self.W, self.H, t * US
        c = next((c for c in s["scenes"] if c["t0"] <= u < c["t1"]), s["scenes"][-1])
        im = self.frame(c, u - c["t0"])
        z0, z1 = c.get("zoom", [1, 1])
        pick = max if c.get("fit", "cover") == "cover" else min
        z = (z0 + (z1 - z0) * (u - c["t0"]) / (c["t1"] - c["t0"])) * pick(W / im.width, H / im.height)
        bg = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        self.stick(bg, im, {"base": {**BASE, "scale": 1.0}, "kf": {}}, 0, z)
        for lane in layers(s.get("overlays", [])):
            for o in lane:
                if o["t0"] <= u < o["t1"]:
                    im = self.frame(o, u - o["t0"])
                    self.stick(bg, im, o, u - o["t0"], min(W / im.width, H / im.height))
        for i, tx in enumerate(s["all_texts"]):
            if tx["t0"] <= u < tx["t1"]:
                self.stick(bg, self.words(i, tx), tx, u - tx["t0"], 0.5)
        return bg.convert("RGB")


def cmd_preview(args):
    """Ảnh tổng hợp vài mốc, hoặc video nháp có tiếng (--video)."""
    from PIL import Image
    s = cmd_check(args)
    W, H = s["size"]
    with tempfile.TemporaryDirectory() as tmp:
        if args.video:
            p = Painter(s, 540 if H >= W else 960, tmp)
            cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{p.W}x{p.H}",
                   "-r", str(s["fps"]), "-i", "-"]
            mix = []
            for n, a in enumerate(s.get("audio", []), 1):
                cmd += ["-ss", str(a.get("in", 0)), "-t", str(a["duration"]), "-i", str(a["path"])]
                f = f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,volume={a.get('volume', 1)}"
                if a.get("fade_in"):
                    f += f",afade=in:d={a['fade_in']}"
                if a.get("fade_out"):
                    f += f",afade=out:st={max(0, a['duration'] - a['fade_out'])}:d={a['fade_out']}"
                mix.append(f + f",adelay={round(a['start'] * 1000)}:all=1[a{n}]")
            if mix:
                tags = "".join(f"[a{n}]" for n in range(1, len(mix) + 1))
                cmd += ["-filter_complex", ";".join(mix) + f";{tags}amix={len(mix)}:normalize=0[a]", "-map", "0:v", "-map", "[a]"]
            cmd += ["-t", str(s["end"] / US), "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", args.video]
            ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
            for k in range(round(s["end"] * s["fps"] / US)):
                ff.stdin.write(p.at((k + 0.01) / s["fps"]).tobytes())
            ff.stdin.close()
            if ff.wait():
                die("ffmpeg không tạo được video nháp")
            print(f"Video nháp: {args.video}")
            return
        p = Painter(s, 270 if H >= W else 480, tmp)
        times = [float(x) for x in args.at.split(",")] if args.at else [(c["t0"] + c["t1"]) / 2 / US for c in s["scenes"]]
        cols = 7 if H >= W else 4
        sheet = Image.new("RGB", (min(cols, len(times)) * (p.W + 6), -(-len(times) // cols) * (p.H + 6)), "#777")
        for i, t in enumerate(times):
            sheet.paste(p.at(t), (i % cols * (p.W + 6) + 3, i // cols * (p.H + 6) + 3))
        sheet.save(args.out)
        print(f"Ảnh xem thử: {args.out}")


def check_draft(d):
    f = d / "draft_content.json"
    if not f.is_file():
        die(f"không có {f}")
    try:
        c = json.loads(f.read_text("utf-8"))
    except ValueError:
        die("draft_content.json không phải JSON thường (bản CapCut này có thể đã mã hoá tệp dự án)")
    bad, ids = [], {}
    for kind, items in c["materials"].items():
        for m in items or []:
            ids[m["id"]] = m
            p = m.get("path") if kind in ("videos", "audios") else None
            if p and not p.startswith("##") and not Path(p).is_file():
                bad.append(f"thiếu tệp {p}")
            if kind == "texts" and m.get("font_path") and not m["font_path"].startswith("##") and not Path(m["font_path"]).is_file():
                bad.append(f"thiếu font {m['font_path']}")
    for n, t in enumerate(c["tracks"], 1):
        end = 0
        for g in sorted(t["segments"], key=lambda g: g["target_timerange"]["start"]):
            r, m = g["target_timerange"], ids.get(g["material_id"])
            if m is None:
                bad.append(f"track {n}: đoạn trỏ tới tư liệu không có")
            if any(x not in ids for x in g["extra_material_refs"]):
                bad.append(f"track {n}: thiếu tư liệu phụ")
            if r["start"] < end:
                bad.append(f"track {n}: hai đoạn chồng nhau tại {r['start'] / US:.2f}s")
            end = r["start"] + r["duration"]
    for b in bad:
        print("  LỖI:", b)
    kinds = ", ".join(f"{t['type']}×{len(t['segments'])}" for t in c["tracks"])
    print(f"{'CÓ LỖI' if bad else 'Kiểm đạt'}: {c['duration'] / US:.2f}s, {kinds}")
    if bad:
        sys.exit(1)


def cmd_pack(args):
    """Nén bản sạch để gửi người khác. Chỉ đọc dự án, không sửa."""
    b = drafts_root(args.root) / args.name
    out = Path(args.out or f"{args.name} - CapCut.zip").resolve()
    if not (b / "draft_content.json").is_file():
        die(f"không có dự án {b}")
    if out.exists():
        die(f"đã có {out}")
    job_gate(out.parent, args.duyet or "", args.bo_cong)

    def clean(o, here):
        if isinstance(o, dict):
            return {k: "" if k in MACHINE_IDS else clean(v, here) for k, v in o.items()}
        if isinstance(o, list):
            return [clean(v, here) for v in o]
        if isinstance(o, str):
            if o[:1] in ("{", "[") and len(o) > 2:
                try:
                    return json.dumps(clean(json.loads(o), here), ensure_ascii=False, separators=(",", ":"))
                except ValueError:
                    pass
            return o.replace(b.as_posix(), here).replace(str(b), here)
        return o

    c = clean(json.loads((b / "draft_content.json").read_text("utf-8")), PLACEHOLDER)
    meta = clean(json.loads((b / "draft_meta_info.json").read_text("utf-8")), ".")
    meta.update({k: "" for k in ("draft_fold_path", "draft_root_path", "draft_removable_storage_device") if k in meta})
    files = [f for f in (b / "media").rglob("*") if f.is_file()] if (b / "media").is_dir() else []
    names = {f"{PLACEHOLDER}/{f.relative_to(b).as_posix()}" for f in files}
    m = c["materials"]
    used = {x["path"] for k in ("videos", "audios") for x in m.get(k) or [] if x.get("path")}
    used |= {x["font_path"] for x in m.get("texts") or [] if x.get("font_path")
             and not x["font_path"].lower().startswith("c:/windows/fonts/")}   # font Windows: máy nhận có sẵn
    if used - names:
        die("tư liệu nằm ngoài dự án, tạo lại bằng build --copy: " + ", ".join(sorted(used - names)[:5]))
    text = [json.dumps(x, ensure_ascii=False, separators=(",", ":")) for x in (c, meta)]
    left = sorted({x for t in text for x in re.findall(r"[A-Za-z]:[\\\\/]+Users[^\"]{0,60}", t)})
    with zipfile.ZipFile(out, "w", zipfile.ZIP_STORED) as z:
        z.writestr(f"{args.name}/draft_content.json", text[0])
        z.writestr(f"{args.name}/draft_meta_info.json", text[1])
        for f in files + [x for x in [b / "draft_cover.jpg"] if x.is_file()]:
            z.write(f, f"{args.name}/{f.relative_to(b).as_posix()}")
    with zipfile.ZipFile(out) as z:
        broken = z.testzip()
    print(f"Đã nén: {out} ({out.stat().st_size / 1e6:.0f} MB, {len(used)} tư liệu và font)")
    if broken:
        die(f"tệp nén hỏng: {broken}")
    if left:
        print("  cảnh báo: còn đường dẫn máy:", "; ".join(left[:3]))


def cmd_list(args):
    root = drafts_root(args.root)
    print(root)
    for d in sorted(root.iterdir(), key=lambda p: -p.stat().st_mtime):
        if (d / "draft_content.json").is_file():
            print(f"  {time.strftime('%d/%m/%Y %H:%M', time.localtime(d.stat().st_mtime))}  {d.name}")


def main():
    for st in (sys.stdout, sys.stderr):
        st.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("check")
    p.add_argument("spec")
    p.set_defaults(fn=cmd_check)
    p = sub.add_parser("preview")
    p.add_argument("spec")
    p.add_argument("--out", default="xem-thu.jpg")
    p.add_argument("--video", metavar="TEP.mp4", help="dựng video nháp có chuyển động và tiếng")
    p.add_argument("--at", help="các mốc giây, cách nhau bằng dấu phẩy (mặc định: giữa mỗi cảnh)")
    p.set_defaults(fn=cmd_preview)
    p = sub.add_parser("build")
    p.add_argument("spec")
    p.add_argument("--root", help="thư mục dự án CapCut")
    p.add_argument("--copy", action="store_true", help="chép tư liệu vào thư mục dự án")
    p.add_argument("--rename", action="store_true", help="trùng tên thì thêm số thay vì dừng")
    p.add_argument("--bo-cong", metavar="LY_DO", help="bỏ qua cổng soát job.md, chỉ khi người dùng đồng ý")
    p.set_defaults(fn=cmd_build)
    p = sub.add_parser("verify")
    p.add_argument("name")
    p.add_argument("--root")
    p.set_defaults(fn=lambda a: check_draft(drafts_root(a.root) / a.name))
    p = sub.add_parser("pack")
    p.add_argument("name")
    p.add_argument("--out", help="tệp .zip (mặc định: tên dự án, ở thư mục đang đứng)")
    p.add_argument("--root")
    p.add_argument("--duyet", metavar="VIDEO.mp4", help="bản MP4 đã soát và đã nghe, bắt buộc khi job có job.md")
    p.add_argument("--bo-cong", metavar="LY_DO", help="bỏ qua cổng soát job.md, chỉ khi người dùng đồng ý")
    p.set_defaults(fn=cmd_pack)
    p = sub.add_parser("list")
    p.add_argument("--root")
    p.set_defaults(fn=cmd_list)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
