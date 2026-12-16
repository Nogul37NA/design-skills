# -*- coding: utf-8 -*-
"""gameui.py - soát và vẽ khung giao diện game (HUD, luồng màn hình). Chỉ dùng thư viện chuẩn.

  py gameui.py check hud.json                 soát HUD trên từng thiết bị
  py gameui.py build hud.json --out out       vẽ khung HUD từng thiết bị (SVG) + sizes.csv
  py gameui.py flow flow.json [--out out]     soát luồng màn hình, xuất flow.svg + flow.md (Mermaid)
  py gameui.py size --device tv-1080p-55 --px 28      cỡ chữ/ nút: mm và góc nhìn
  py gameui.py devices                        liệt kê thiết bị mẫu

Các ngưỡng là quy tắc kinh nghiệm; thông số thiết bị mẫu là gần đúng - thử trên máy thật.
"""
import argparse
import csv
import json
import math
import sys
from collections import deque
from pathlib import Path
from xml.sax.saxutils import escape

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

# name: (w, h, đường chéo inch, khoảng cách xem mm, lề an toàn (trái, trên, phải, dưới) theo tỉ lệ, cảm ứng)
DEVICES = {
    "phone-16x9-5.5": (1920, 1080, 5.5, 300, (0, 0, 0, 0), True),
    "phone-19.5x9-6.1": (2340, 1080, 6.1, 300, (0.047, 0, 0.047, 0.058), True),
    "phone-20x9-6.7": (2400, 1080, 6.7, 300, (0.04, 0, 0.04, 0.05), True),
    "tablet-4x3-9.7": (2048, 1536, 9.7, 400, (0, 0, 0, 0.02), True),
    "pc-1366-14": (1366, 768, 14, 500, (0, 0, 0, 0), False),
    "pc-1080p-24": (1920, 1080, 24, 600, (0, 0, 0, 0), False),
    "pc-ultrawide-34": (3440, 1440, 34, 650, (0, 0, 0, 0), False),
    "tv-720p-32": (1280, 720, 32, 2500, (0.05, 0.05, 0.05, 0.05), False),
    "tv-1080p-55": (1920, 1080, 55, 3000, (0.05, 0.05, 0.05, 0.05), False),
    "tv-4k-65": (3840, 2160, 65, 3000, (0.05, 0.05, 0.05, 0.05), False),
    "handheld-800p-7": (1280, 800, 7, 350, (0, 0, 0, 0), False),
    "handheld-720p-6.2": (1280, 720, 6.2, 350, (0, 0, 0, 0), False),
}
PLATFORM = {
    "mobile": ["phone-16x9-5.5", "phone-19.5x9-6.1", "phone-20x9-6.7", "tablet-4x3-9.7"],
    "pc": ["pc-1366-14", "pc-1080p-24", "pc-ultrawide-34"],
    "console": ["tv-720p-32", "tv-1080p-55", "tv-4k-65"],
    "handheld": ["handheld-800p-7", "handheld-720p-6.2"],
}
ANCHORS = ["top-left", "top", "top-right", "left", "center", "right", "bottom-left", "bottom", "bottom-right"]
KINDS = ["bar", "button", "joystick", "text", "icon", "minimap", "panel", "counter", "crosshair"]
KIND_COL = {"bar": "#E5484D", "button": "#F2A33A", "joystick": "#F2A33A", "text": "#6CB6FF", "icon": "#B592F0",
            "minimap": "#4CC38A", "panel": "#6CB6FF", "counter": "#F5D90A", "crosshair": "#FFFFFF"}
TEXT_WARN, TEXT_ERR = 20.0, 15.0        # phút góc của cỡ chữ (em)
TOUCH_MIN, TOUCH_ACTION, TOUCH_GAP = 6.8, 9.0, 1.3   # mm
THUMB_R = 60.0                          # mm, tầm ngón cái từ góc dưới (điện thoại cầm ngang)


def vn(x, nd=1):
    s = f"{x:,.{nd}f}".replace(",", "\x00").replace(".", ",").replace("\x00", ".")
    if "," in s:
        s = s.rstrip("0").rstrip(",")
    return s


class Rep:
    def __init__(self):
        self.i, self.w, self.e = [], [], []

    def show(self):
        for tag, lst in (("THÔNG TIN", self.i), ("CẢNH BÁO", self.w), ("LỖI", self.e)):
            seen = set()
            for m in lst:
                if m not in seen:
                    seen.add(m)
                    print(f"{tag} {m}")
        if not self.w and not self.e:
            print("Không có cảnh báo theo các quy tắc đã kiểm.")
        return 1 if self.e else 0


def load(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        sys.exit(f"LỖI không thấy tệp: {path}")
    except json.JSONDecodeError as ex:
        sys.exit(f"LỖI JSON hỏng ở {path}: {ex}")


# ---------- màu ----------
def hex_rgb(h):
    h = str(h).strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6:
        raise ValueError(h)
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def unlin(c):
    c = min(1.0, max(0.0, c))
    return c * 12.92 if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def lum(rgb):
    r, g, b = (lin(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = lum(hex_rgb(a)), lum(hex_rgb(b))
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


CVD = {  # Machado, Oliveira & Fernandes 2009, mức 1.0, trên RGB tuyến tính
    "mù đỏ (protan)": [[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216], [-0.003882, -0.048116, 1.051998]],
    "mù lục (deutan)": [[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.011820, 0.042940, 0.968881]],
}


def simulate(rgb, m):
    l = [lin(c) for c in rgb]
    return tuple(unlin(sum(m[r][k] * l[k] for k in range(3))) for r in range(3))


def lab(rgb):
    r, g, b = (lin(c) for c in rgb)
    x = (0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047
    y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    z = (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883

    def f(t):
        return t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116
    return 116 * f(y) - 16, 500 * (f(x) - f(y)), 200 * (f(y) - f(z))


def de(a, b):
    return math.sqrt(sum((p - q) ** 2 for p, q in zip(lab(a), lab(b))))


# ---------- hình học ----------
def arcmin(mm, dist):
    return math.degrees(2 * math.atan(mm / (2 * dist))) * 60


class Dev:
    def __init__(self, name, portrait=False):
        w, h, diag, dist, ins, touch = DEVICES[name]
        self.name, self.dist, self.touch, self.diag = name, dist, touch, diag
        self.mm = diag * 25.4 / math.hypot(w, h)
        l, t, r, b = ins
        if portrait:
            w, h = h, w
            # tai thỏ lên trên, thanh điều hướng xuống dưới
            l, t, r, b = 0, max(l, r), 0, b
        self.w, self.h = w, h
        self.safe = (w * l, h * t, w * (1 - r), h * (1 - b))
        self.phone = touch and diag < 7.5


def norm(spec, r):
    spec.setdefault("name", "HUD")
    spec.setdefault("platform", "mobile")
    spec.setdefault("ref", [1920, 1080])
    spec.setdefault("scale_mode", "min")
    spec.setdefault("screen", "hud")
    spec.setdefault("elements", [])
    if spec["platform"] not in PLATFORM:
        r.e.append(f"platform phải là một trong: {', '.join(PLATFORM)}")
        spec["platform"] = "mobile"
    devs = spec.get("devices") or PLATFORM[spec["platform"]]
    bad = [d for d in devs if d not in DEVICES]
    if bad:
        r.e.append(f"thiết bị không có trong danh sách mẫu: {', '.join(bad)} (xem lệnh devices)")
    spec["devices"] = [d for d in devs if d in DEVICES]
    if spec["scale_mode"] not in ("min", "height", "width"):
        r.e.append("scale_mode phải là min, height hoặc width")
        spec["scale_mode"] = "min"
    ok = []
    names = set()
    for i, e in enumerate(spec["elements"]):
        nm = e.get("name") or f"phần tử {i + 1}"
        e["name"] = nm
        if nm in names:
            r.w.append(f"{nm}: trùng tên phần tử")
        names.add(nm)
        e.setdefault("kind", "panel")
        e.setdefault("anchor", "top-left")
        e.setdefault("x", 0)
        e.setdefault("y", 0)
        e.setdefault("priority", 2)
        e.setdefault("interactive", e["kind"] in ("button", "joystick"))
        if e["kind"] not in KINDS:
            r.w.append(f"{nm}: kind lạ '{e['kind']}' (dùng: {', '.join(KINDS)})")
        if e["anchor"] not in ANCHORS:
            r.e.append(f"{nm}: anchor phải là một trong: {', '.join(ANCHORS)}")
            continue
        try:
            for k in ("x", "y", "w", "h"):
                e[k] = float(e[k])
            if e["w"] <= 0 or e["h"] <= 0:
                raise ValueError
        except (KeyError, TypeError, ValueError):
            r.e.append(f"{nm}: cần w, h > 0 và x, y là số (điểm ảnh ở khung tham chiếu)")
            continue
        for k in ("fg", "bg"):
            if e.get(k):
                try:
                    hex_rgb(e[k])
                except ValueError:
                    r.e.append(f"{nm}: màu {k} không hợp lệ '{e[k]}'")
                    e[k] = None
        ok.append(e)
    spec["elements"] = ok
    return spec


def layout(spec, dev):
    rw, rh = spec["ref"]
    sm = spec["scale_mode"]
    s = dev.h / rh if sm == "height" else dev.w / rw if sm == "width" else min(dev.w / rw, dev.h / rh)
    out = []
    for e in spec["elements"]:
        x0, y0, x1, y1 = dev.safe if e.get("safe", True) else (0, 0, dev.w, dev.h)
        w, h, ox, oy = e["w"] * s, e["h"] * s, e["x"] * s, e["y"] * s
        a = e["anchor"]
        if "left" in a:
            x = x0 + ox
        elif "right" in a:
            x = x1 - ox - w
        else:
            x = (x0 + x1) / 2 - w / 2 + ox
        if a.startswith("top"):
            y = y0 + oy
        elif a.startswith("bottom"):
            y = y1 - oy - h
        else:
            y = (y0 + y1) / 2 - h / 2 + oy
        out.append((e, x, y, w, h))
    return s, out


def inter(a, b):
    return max(0, min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1])), max(0, min(a[2] + a[4], b[2] + b[4]) - max(a[2], b[2]))


def gap(a, b):
    dx = max(a[1] - (b[1] + b[3]), b[1] - (a[1] + a[3]), 0)
    dy = max(a[2] - (b[2] + b[4]), b[2] - (a[2] + a[4]), 0)
    return math.hypot(dx, dy)


def check_hud(spec, r):
    portrait = spec["ref"][1] > spec["ref"][0]
    hud = spec["screen"] == "hud"
    rows = []
    for dn in spec["devices"]:
        dev = Dev(dn, portrait)
        s, lay = layout(spec, dev)
        sx0, sy0, sx1, sy1 = dev.safe
        area = 0
        for item in lay:
            e, x, y, w, h = item
            nm = f"[{dn}] {e['name']}"
            area += w * h
            if x < -0.5 or y < -0.5 or x + w > dev.w + 0.5 or y + h > dev.h + 0.5:
                r.e.append(f"{nm}: tràn ra ngoài màn hình")
            elif e.get("safe", True) is False and (x < sx0 - 0.5 or y < sy0 - 0.5 or x + w > sx1 + 0.5 or y + h > sy1 + 0.5):
                if e["interactive"] or e["kind"] in ("text", "counter", "bar"):
                    r.w.append(f"{nm}: nằm ngoài vùng an toàn (tai thỏ/ bo góc/ mép TV) - neo theo vùng an toàn")
            wmm, hmm = w * dev.mm, h * dev.mm
            tpx = e.get("text_px")
            am = None
            if tpx:
                tdev = float(tpx) * s
                am = arcmin(tdev * dev.mm, dev.dist)
                need = math.ceil(TEXT_WARN / am * float(tpx))
                if am < TEXT_ERR:
                    r.e.append(f"{nm}: chữ {vn(tdev, 0)} px = {vn(tdev * dev.mm, 2)} mm, góc nhìn {vn(am)}' ở {vn(dev.dist / 10, 0)} cm - quá nhỏ; tăng text_px lên >= {need}")
                elif am < TEXT_WARN:
                    r.w.append(f"{nm}: chữ {vn(tdev, 0)} px, góc nhìn {vn(am)}' (< {vn(TEXT_WARN, 0)}') ở {vn(dev.dist / 10, 0)} cm - khó đọc khi đang chơi; tăng text_px lên >= {need}")
            if dev.touch and e["interactive"]:
                m = min(wmm, hmm)
                if m < TOUCH_MIN:
                    r.w.append(f"{nm}: vùng chạm {vn(wmm)} x {vn(hmm)} mm (< {vn(TOUCH_MIN)} mm) - nới vùng chạm, kể cả khi hình vẽ nhỏ")
                elif e["priority"] == 1 and m < TOUCH_ACTION:
                    r.i.append(f"{nm}: nút hành động chính {vn(m)} mm - nên >= {vn(TOUCH_ACTION, 0)} mm vì bấm không nhìn")
                if dev.phone and e["priority"] == 1:
                    cx, cy = x + w / 2, y + h / 2
                    if portrait:
                        if cy < dev.h * 0.35:
                            r.w.append(f"{nm}: điều khiển chính nằm ở 1/3 trên màn hình dọc - ngoài tầm ngón cái khi cầm một tay")
                    else:
                        d = min(math.hypot(cx, dev.h - cy), math.hypot(dev.w - cx, dev.h - cy)) * dev.mm
                        if d > THUMB_R:
                            r.w.append(f"{nm}: tâm cách góc dưới gần nhất {vn(d, 0)} mm (> {vn(THUMB_R, 0)} mm) - ngoài tầm ngón cái khi cầm ngang")
            if hud and e["kind"] != "crosshair" and not e.get("allow_center"):
                cz = (None, dev.w * 0.3, dev.h * 0.3, dev.w * 0.4, dev.h * 0.4)
                ix, iy = inter(item, cz)
                if ix * iy > 0.15 * w * h:
                    r.w.append(f"{nm}: che vùng giữa màn hình (nơi diễn ra hành động) - dời ra mép hoặc đặt allow_center nếu cố ý")
            rows.append([dn, e["name"], round(x), round(y), round(w), round(h), round(wmm, 1), round(hmm, 1),
                         round(float(tpx) * s) if tpx else "", round(float(tpx) * s * dev.mm, 2) if tpx else "", round(am, 1) if am else ""])
        for i in range(len(lay)):
            for j in range(i + 1, len(lay)):
                a, b = lay[i], lay[j]
                if a[0].get("layer") or b[0].get("layer"):
                    continue
                ix, iy = inter(a, b)
                both = a[0]["interactive"] and b[0]["interactive"]
                if ix > 1 and iy > 1:
                    msg = f"[{dn}] {a[0]['name']} chồng lên {b[0]['name']} ({vn(ix, 0)} x {vn(iy, 0)} px)"
                    (r.e if both else r.w).append(msg + (" - hai vùng chạm đè nhau" if both else ""))
                elif both and dev.touch and gap(a, b) * dev.mm < TOUCH_GAP:
                    r.w.append(f"[{dn}] {a[0]['name']} và {b[0]['name']} cách nhau {vn(gap(a, b) * dev.mm)} mm (< {vn(TOUCH_GAP)} mm) - dễ bấm nhầm")
        if hud:
            pct = area / (dev.w * dev.h) * 100
            if pct > 25:
                r.w.append(f"[{dn}] HUD phủ {vn(pct, 0)}% màn hình (> 25%) - bớt, thu nhỏ hoặc cho ẩn theo ngữ cảnh")
    # không phụ thuộc thiết bị
    for e in spec["elements"]:
        nm = e["name"]
        if e.get("fg") and e.get("bg"):
            c = contrast(e["fg"], e["bg"])
            if e.get("text_px"):
                need = 3.0 if float(e["text_px"]) >= 36 else 4.5
                if c < need:
                    r.w.append(f"{nm}: tương phản chữ/ nền {vn(c, 2)}:1 (< {vn(need)}:1)")
            elif c < 3.0:
                r.w.append(f"{nm}: tương phản hình/ nền {vn(c, 2)}:1 (< 3:1)")
        elif e.get("text_px") and not e.get("bg") and not e.get("outline") and spec["screen"] == "hud":
            r.i.append(f"{nm}: chữ nằm trực tiếp trên hình game - cần viền, bóng hoặc tấm nền (khai bg hoặc outline: true)")
    n = len([e for e in spec["elements"] if not e.get("layer")])
    if hud and n > 12:
        r.w.append(f"HUD có {n} phần tử (> 12) - gom nhóm, ẩn phần ít dùng, hiện theo ngữ cảnh")
    if hud and spec["platform"] in ("mobile",) and not any(e["kind"] == "button" and "dừng" in e["name"].lower() or e.get("role") == "pause" for e in spec["elements"]):
        r.i.append("Chưa thấy nút tạm dừng (đặt role: \"pause\" cho nút đó) - game di động cần dừng được ngay")
    sc = spec.get("state_colors") or {}
    try:
        cols = {k: hex_rgb(v) for k, v in sc.items()}
    except ValueError as ex:
        r.e.append(f"state_colors: màu không hợp lệ '{ex}'")
        cols = {}
    ks = list(cols)
    for i in range(len(ks)):
        for j in range(i + 1, len(ks)):
            a, b = cols[ks[i]], cols[ks[j]]
            if de(a, b) < 15:
                r.w.append(f"state_colors: '{ks[i]}' và '{ks[j]}' gần như trùng màu (ΔE {vn(de(a, b), 0)})")
                continue
            for cn, m in CVD.items():
                d = de(simulate(a, m), simulate(b, m))
                if d < 15:
                    r.w.append(f"state_colors: '{ks[i]}' và '{ks[j]}' khó phân biệt với người {cn} (ΔE {vn(d, 0)}) - thêm hình dạng, biểu tượng hoặc chữ")
    if ks:
        r.i.append("Màu trạng thái: đừng để màu là tín hiệu duy nhất - kèm hình dạng/ biểu tượng; mô phỏng mù màu chỉ là xấp xỉ")
    return rows


# ---------- vẽ ----------
def svg_hud(spec, dn, portrait):
    dev = Dev(dn, portrait)
    s, lay = layout(spec, dev)
    k = 960 / dev.w if not portrait else 420 / dev.w
    W, H = dev.w * k, dev.h * k
    top = 34
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H + top + 26:.0f}" width="{W:.0f}" font-family="Segoe UI, Arial, sans-serif">',
         f'<rect width="100%" height="100%" fill="#FFFFFF"/>',
         f'<text x="0" y="20" font-size="14" font-weight="600" fill="#111">{escape(spec["name"])} - {dn}</text>',
         f'<text x="{W:.0f}" y="20" font-size="11" fill="#555" text-anchor="end">{dev.w} x {dev.h} px, {vn(dev.diag)}", xem từ {vn(dev.dist / 10, 0)} cm, hệ số {vn(s, 2)}</text>',
         f'<g transform="translate(0,{top})"><clipPath id="scr"><rect width="{W:.1f}" height="{H:.1f}" rx="6"/></clipPath>',
         f'<rect width="{W:.1f}" height="{H:.1f}" rx="6" fill="#20242C"/>', '<g clip-path="url(#scr)">']
    if spec["screen"] == "hud":
        o.append(f'<rect x="{W * .3:.1f}" y="{H * .3:.1f}" width="{W * .4:.1f}" height="{H * .4:.1f}" fill="none" stroke="#FFFFFF" stroke-opacity=".35" stroke-dasharray="2 5"/>')
        o.append(f'<text x="{W / 2:.1f}" y="{H / 2 + 4:.1f}" font-size="10" fill="#FFFFFF" fill-opacity=".45" text-anchor="middle">vùng hành động</text>')
    if dev.phone and not portrait:
        rr = THUMB_R / dev.mm * k
        for cx in (0, W):
            o.append(f'<circle cx="{cx:.1f}" cy="{H:.1f}" r="{rr:.1f}" fill="#4CC38A" fill-opacity=".10" stroke="#4CC38A" stroke-opacity=".6" stroke-dasharray="4 4"/>')
    x0, y0, x1, y1 = (v * k for v in dev.safe)
    if (x0, y0, x1, y1) != (0, 0, W, H):
        o.append(f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{x1 - x0:.1f}" height="{y1 - y0:.1f}" fill="none" stroke="#F5D90A" stroke-dasharray="6 4"/>')
    for e, x, y, w, h in lay:
        col = KIND_COL.get(e["kind"], "#AAAAAA")
        rx = min(w, h) * k / 2 if e["kind"] in ("joystick", "minimap") or (e["kind"] == "button" and abs(w - h) < 1) else 4
        dash = "" if e["interactive"] else ' stroke-dasharray="3 2"'
        o.append(f'<rect x="{x * k:.1f}" y="{y * k:.1f}" width="{w * k:.1f}" height="{h * k:.1f}" rx="{rx:.1f}" fill="{col}" fill-opacity=".28" stroke="{col}" stroke-width="1.5"{dash}/>')
        fs = 10
        ty = y * k + h * k / 2 + 3.5 if h * k >= 16 else y * k + h * k + 11
        o.append(f'<text x="{x * k + w * k / 2:.1f}" y="{ty:.1f}" font-size="{fs}" fill="#FFFFFF" text-anchor="middle">{escape(e["name"])}</text>')
    o.append("</g></g>")
    leg = "nét liền: chạm được · nét đứt: chỉ hiển thị · khung vàng: vùng an toàn · khung chấm: vùng hành động"
    if dev.phone and not portrait:
        leg += " · cung xanh: tầm ngón cái"
    o.append(f'<text x="0" y="{H + top + 18:.0f}" font-size="10.5" fill="#555">{leg}</text></svg>')
    return "\n".join(o)


def cmd_check(a):
    r = Rep()
    spec = norm(load(a.spec), r)
    if not spec["elements"]:
        r.e.append("chưa có phần tử nào trong elements")
    rows = check_hud(spec, r)
    print(f"{spec['name']}: {len(spec['elements'])} phần tử, khung tham chiếu {spec['ref'][0]} x {spec['ref'][1]}, {len(spec['devices'])} thiết bị ({', '.join(spec['devices'])})")
    return r, spec, rows


def cmd_build(a):
    r, spec, rows = cmd_check(a)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    portrait = spec["ref"][1] > spec["ref"][0]
    files = []
    for dn in spec["devices"]:
        f = out / f"hud-{dn}.svg"
        f.write_text(svg_hud(spec, dn, portrait), encoding="utf-8")
        files.append(f.name)
    with open(out / "sizes.csv", "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(["thiet_bi", "phan_tu", "x_px", "y_px", "rong_px", "cao_px", "rong_mm", "cao_mm", "chu_px", "chu_mm", "goc_nhin_phut"])
        w.writerows(rows)
    print(f"-> {out}: {', '.join(files)}, sizes.csv")
    return r


# ---------- luồng màn hình ----------
TYPES = ["title", "menu", "gameplay", "pause", "settings", "modal", "result", "shop", "loading", "other"]


def flow_check(fl, r):
    scr = fl.get("screens") or []
    ids = {}
    for s in scr:
        sid = s.get("id")
        if not sid:
            r.e.append("có màn hình thiếu id")
            continue
        if sid in ids:
            r.e.append(f"trùng id màn hình: {sid}")
        ids[sid] = s
        s.setdefault("name", sid)
        s.setdefault("type", "other")
        s.setdefault("to", [])
        if s["type"] not in TYPES:
            r.w.append(f"{sid}: type lạ '{s['type']}' (dùng: {', '.join(TYPES)})")
        s["to"] = [t if isinstance(t, dict) else {"id": t} for t in s["to"]]
    start = fl.get("start")
    if start not in ids:
        r.e.append(f"start '{start}' không phải id màn hình nào")
        return ids, {}
    adj = {k: [] for k in ids}
    for sid, s in ids.items():
        for t in s["to"]:
            if t.get("id") not in ids:
                r.e.append(f"{sid}: dẫn tới màn hình không tồn tại '{t.get('id')}'")
            else:
                adj[sid].append(t["id"])
    par = {}
    for sid in ids:
        for t in adj[sid]:
            par.setdefault(t, []).append(sid)
    depth = {start: 0}
    q = deque([start])
    while q:
        u = q.popleft()
        for v in adj[u]:
            if v not in depth:
                depth[v] = depth[u] + 1
                q.append(v)
    for sid, s in ids.items():
        if sid not in depth:
            r.w.append(f"{s['name']} ({sid}): không tới được từ màn hình bắt đầu")
        if not adj[sid] and not s.get("back") and not s.get("exit"):
            r.e.append(f"{s['name']} ({sid}): ngõ cụt - không có lối đi tiếp, không có quay lại (thêm to, back: true hoặc exit: true)")
        if len(adj[sid]) > 7:
            r.i.append(f"{s['name']} ({sid}): {len(adj[sid])} lối rẽ từ một màn hình - gom nhóm, xếp thứ bậc")
        if s["type"] in ("modal", "settings", "shop", "pause") and not s.get("back") and sid in depth:
            r.w.append(f"{s['name']} ({sid}): {s['type']} cần lối quay lại/ đóng rõ ràng (back: true)")
        if s["type"] == "modal":
            for t in adj[sid]:
                if ids[t]["type"] == "modal":
                    r.i.append(f"{s['name']} -> {ids[t]['name']}: hộp thoại mở tiếp hộp thoại - cân nhắc gộp hoặc thay bằng một màn hình")
        if s["type"] == "result":
            tt = {ids[t]["type"] for t in adj[sid]}
            if "gameplay" not in tt and "loading" not in tt:
                r.i.append(f"{s['name']} ({sid}): màn kết quả nên có lối chơi lại/ chơi tiếp ngay")
            if not tt & {"menu", "title"}:
                r.i.append(f"{s['name']} ({sid}): màn kết quả nên có lối về menu")
    plays = [k for k, s in ids.items() if s["type"] == "gameplay"]
    if not plays:
        r.w.append("chưa có màn hình type gameplay")
    for p in plays:
        if p in depth:
            n = depth[p]
            (r.w if n > 3 else r.i).append(f"Từ {ids[start]['name']} tới {ids[p]['name']}: {n} bước" + (" (> 3) - rút ngắn đường vào chơi, thêm nút chơi tiếp" if n > 3 else ""))
        if not any(ids[t]["type"] == "pause" for t in adj[p]):
            r.w.append(f"{ids[p]['name']} ({p}): chưa có lối sang màn tạm dừng (type pause)")
    reach = lambda t: [k for k in depth if ids[k]["type"] == t]
    if not reach("settings"):
        r.w.append("chưa có màn cài đặt (type settings) tới được - âm lượng, điều khiển, phụ đề, trợ năng")
    else:
        for p in reach("pause"):
            seen, q2 = {p}, deque([p])
            okk = False
            while q2 and not okk:
                u = q2.popleft()
                for v in adj[u]:
                    if ids[v]["type"] == "settings":
                        okk = True
                    if v not in seen and ids[v]["type"] in ("modal", "settings", "other"):
                        seen.add(v)
                        q2.append(v)
            if not okk:
                r.i.append(f"{ids[p]['name']} ({p}): nên mở được cài đặt ngay từ màn tạm dừng")
    for sid in reach("shop"):
        if not ids[sid].get("confirm"):
            r.i.append(f"{ids[sid]['name']} ({sid}): giao dịch bằng tiền thật/ tiền trong game cần bước xác nhận và giá rõ ràng (confirm: true)")
    return ids, depth


def flow_svg(fl, ids, depth):
    cols = {}
    for sid in ids:
        cols.setdefault(depth.get(sid, max(depth.values(), default=0) + 1), []).append(sid)
    bw, bh, gx, gy = 170, 52, 70, 22
    pos = {}
    rows = max(len(v) for v in cols.values())
    H = rows * (bh + gy) + 60
    for c in sorted(cols):
        n = len(cols[c])
        y0 = 44 + (H - 60 - n * (bh + gy)) / 2
        for i, sid in enumerate(cols[c]):
            pos[sid] = (20 + c * (bw + gx), y0 + i * (bh + gy))
    W = 40 + len(cols) * (bw + gx) - gx
    tc = {"title": "#DDE7FF", "menu": "#DDE7FF", "gameplay": "#D5F2E3", "pause": "#FFF1C7", "settings": "#EDE4FF", "modal": "#F1F1F1",
          "result": "#FFE1DC", "shop": "#FFE9CC", "loading": "#F1F1F1", "other": "#F1F1F1"}
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}" width="{W:.0f}" font-family="Segoe UI, Arial, sans-serif">',
         '<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="#555"/></marker></defs>',
         '<rect width="100%" height="100%" fill="#FFFFFF"/>',
         f'<text x="20" y="24" font-size="14" font-weight="600" fill="#111">{escape(fl.get("name", "Luồng màn hình"))}</text>']
    for sid, s in ids.items():
        for t in s["to"]:
            if t.get("id") not in pos:
                continue
            x, y = pos[sid]
            tx, ty = pos[t["id"]]
            fwd = tx > x
            if fwd:
                p = f"M{x + bw:.0f} {y + bh / 2:.0f} C{x + bw + gx / 2:.0f} {y + bh / 2:.0f} {tx - gx / 2:.0f} {ty + bh / 2:.0f} {tx:.0f} {ty + bh / 2:.0f}"
            elif tx == x:
                sgn = 1 if ty > y else -1
                p = f"M{x + bw * .75:.0f} {y + (bh if sgn > 0 else 0):.0f} L{tx + bw * .75:.0f} {ty + (0 if sgn > 0 else bh):.0f}"
            else:
                yy = max(y, ty) + bh + 14
                p = f"M{x + bw * .3:.0f} {y + bh:.0f} C{x + bw * .3:.0f} {yy:.0f} {tx + bw * .7:.0f} {yy:.0f} {tx + bw * .7:.0f} {ty + bh:.0f}"
            dash = "" if fwd else ' stroke-dasharray="4 3"'  # để ngoài f-string: Python < 3.12 không cho dấu \ bên trong
            o.append(f'<path d="{p}" fill="none" stroke="#555" stroke-width="1.2"{dash} marker-end="url(#ar)"/>')
    for sid, s in ids.items():
        x, y = pos[sid]
        st = "#C0392B" if sid not in depth else "#333"
        o.append(f'<rect x="{x:.0f}" y="{y:.0f}" width="{bw}" height="{bh}" rx="8" fill="{tc.get(s["type"], "#F1F1F1")}" stroke="{st}" stroke-width="{2.4 if sid == fl.get("start") else 1.2}"/>')
        o.append(f'<text x="{x + bw / 2:.0f}" y="{y + 23:.0f}" font-size="12.5" font-weight="600" fill="#111" text-anchor="middle">{escape(s["name"])}</text>')
        o.append(f'<text x="{x + bw / 2:.0f}" y="{y + 40:.0f}" font-size="10" fill="#555" text-anchor="middle">{escape(s["type"])}{" · ↩" if s.get("back") else ""}</text>')
    o.append("</svg>")
    return "\n".join(o)


def cmd_flow(a):
    r = Rep()
    fl = load(a.spec)
    ids, depth = flow_check(fl, r)
    print(f"{fl.get('name', 'Luồng màn hình')}: {len(ids)} màn hình, {sum(len(s['to']) for s in ids.values())} lối chuyển")
    if a.out and depth:
        out = Path(a.out)
        out.mkdir(parents=True, exist_ok=True)
        (out / "flow.svg").write_text(flow_svg(fl, ids, depth), encoding="utf-8")
        md = ["```mermaid", "flowchart LR"]
        for sid, s in ids.items():
            md.append(f'  {sid}["{s["name"]}"]')
        for sid, s in ids.items():
            for t in s["to"]:
                if t.get("id") in ids:
                    lb = f'|{t["label"]}|' if t.get("label") else ""
                    md.append(f"  {sid} -->{lb} {t['id']}")
        md.append("```")
        (out / "flow.md").write_text("\n".join(md) + "\n", encoding="utf-8")
        print(f"-> {out}: flow.svg, flow.md")
    return r


def cmd_size(a):
    if a.device not in DEVICES:
        sys.exit(f"LỖI không có thiết bị '{a.device}' - xem lệnh devices")
    dev = Dev(a.device)
    print(f"{a.device}: {dev.w} x {dev.h} px, {vn(dev.diag)}\", 1 px = {vn(dev.mm, 3)} mm, xem từ {vn(dev.dist / 10, 0)} cm")
    if a.px:
        mm = a.px * dev.mm
        print(f"  {vn(a.px, 0)} px = {vn(mm, 2)} mm = góc nhìn {vn(arcmin(mm, dev.dist))}'")
    t20 = 2 * dev.dist * math.tan(math.radians(TEXT_WARN / 60) / 2) / dev.mm
    t15 = 2 * dev.dist * math.tan(math.radians(TEXT_ERR / 60) / 2) / dev.mm
    print(f"  chữ: tối thiểu ~{math.ceil(t15)} px ({vn(TEXT_ERR, 0)}'), nên >= {math.ceil(t20)} px ({vn(TEXT_WARN, 0)}')")
    if dev.touch:
        print(f"  vùng chạm: tối thiểu {math.ceil(TOUCH_MIN / dev.mm)} px ({vn(TOUCH_MIN)} mm), nút hành động >= {math.ceil(TOUCH_ACTION / dev.mm)} px ({vn(TOUCH_ACTION, 0)} mm)")
    print("THÔNG TIN Thiết bị mẫu và ngưỡng là gần đúng - thử trên máy thật, ở khoảng cách chơi thật.")
    return Rep()


def cmd_devices(a):
    for p, lst in PLATFORM.items():
        print(p + ":")
        for d in lst:
            w, h, diag, dist, ins, touch = DEVICES[d]
            print(f"  {d:20} {w} x {h} px, {vn(diag)}\", xem {vn(dist / 10, 0)} cm, lề an toàn {'/'.join(vn(v * 100, 1) + '%' for v in ins)}{', cảm ứng' if touch else ''}")
    return Rep()


def main():
    ap = argparse.ArgumentParser(description="Soát và vẽ khung giao diện game")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("check"); p.add_argument("spec")
    p = sub.add_parser("build"); p.add_argument("spec"); p.add_argument("--out", default="out")
    p = sub.add_parser("flow"); p.add_argument("spec"); p.add_argument("--out")
    p = sub.add_parser("size"); p.add_argument("--device", required=True); p.add_argument("--px", type=float)
    sub.add_parser("devices")
    a = ap.parse_args()
    if a.cmd == "check":
        r = cmd_check(a)[0]
    elif a.cmd == "build":
        r = cmd_build(a)
    elif a.cmd == "flow":
        r = cmd_flow(a)
    elif a.cmd == "size":
        r = cmd_size(a)
        return 0
    else:
        cmd_devices(a)
        return 0
    return r.show()


if __name__ == "__main__":
    sys.exit(main())
