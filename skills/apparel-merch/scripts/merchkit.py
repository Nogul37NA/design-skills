# -*- coding: utf-8 -*-
"""merchkit.py - soát và vẽ phiếu kỹ thuật in/ thêu áo, quần, túi (tech pack) từ một tệp JSON. Chỉ dùng thư viện chuẩn.

  py merchkit.py check order.json                (product: tee | polo | hoodie | tote | jogger | shorts | leggings)
  py merchkit.py build order.json --out out      -> techpack.svg, spec.csv
  py merchkit.py run --qty 120 --ratio "S:1,M:3,L:3,XL:2,2XL:1"     chia số lượng theo tỉ lệ size
  py merchkit.py dpi --px 3600x4800 --cm 30x40                      độ phân giải tệp ở cỡ in thật

Đơn vị cm. Bảng size, vùng in tối đa và ngưỡng theo phương pháp là thông lệ phổ biến - xưởng in của bạn mới là căn cứ.
"""
import argparse
import csv
import json
import math
import struct
import sys
import unicodedata
from pathlib import Path
from xml.sax.saxutils import escape

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

PRODUCTS = {"tee": "áo thun cổ tròn", "polo": "áo polo", "hoodie": "áo hoodie", "tote": "túi tote",
            "jogger": "quần dài thun/ jogger", "shorts": "quần short", "leggings": "quần legging"}
PANTS = ("jogger", "shorts", "leggings")
# bảng size quần mẫu: cạp đo phẳng (waist, chun ở trạng thái nghỉ), dài quần (length, cả cạp), ngang đùi đo phẳng (thigh),
# dài đũng trong (inseam), ngang gấu đo phẳng (opening) - cm
PSIZES = {
    "jogger": {"S": (33, 96, 29, 70, 12), "M": (35, 98, 30, 71, 12.5), "L": (37, 100, 31.5, 72, 13), "XL": (39, 102, 33, 73, 13.5), "2XL": (41, 104, 34.5, 74, 14)},
    "shorts": {"S": (33, 44, 29, 16, 27), "M": (35, 46, 30, 17, 28), "L": (37, 48, 31.5, 18, 29.5), "XL": (39, 50, 33, 19, 31), "2XL": (41, 52, 34.5, 20, 32.5)},
    "leggings": {"S": (30, 88, 22, 66, 10), "M": (32, 90, 23.5, 67, 10.5), "L": (34, 92, 25, 68, 11), "XL": (36, 94, 26.5, 69, 11.5)},
}
PKEYS = ("waist", "length", "thigh", "inseam", "opening")
# bảng size mẫu: nửa vòng ngực đo phẳng (chest) x dài áo (length), cm
SIZES = {
    "tee": {"XS": (46, 64), "S": (48, 66), "M": (50, 68), "L": (52, 70), "XL": (54, 72), "2XL": (56, 74), "3XL": (58, 76)},
    "polo": {"XS": (46, 64), "S": (48, 66), "M": (50, 68), "L": (52, 70), "XL": (54, 72), "2XL": (56, 74), "3XL": (58, 76)},
    "hoodie": {"XS": (52, 62), "S": (54, 64), "M": (56, 66), "L": (58, 68), "XL": (60, 70), "2XL": (62, 72), "3XL": (64, 74)},
    "tote": {"one": (35, 40)},
}
METHODS = {"screen": "in lụa", "dtf": "in chuyển nhiệt DTF", "dtg": "in trực tiếp DTG", "embroidery": "thêu vi tính",
           "heat-vinyl": "decal ép nhiệt", "sublimation": "in thăng hoa"}
# vị trí: (mặt, rộng tối đa, cao tối đa, khoảng cách mặc định từ cổ)
POS = {
    "left-chest": ("front", 12, 12, 7), "right-chest": ("front", 12, 12, 7), "center-chest": ("front", 30, 20, 7),
    "full-front": ("front", 32, 42, 7), "hem": ("front", 10, 6, None),
    "nape": ("back", 10, 6, 2), "upper-back": ("back", 32, 15, 8), "full-back": ("back", 32, 42, 8),
    "sleeve-left": ("front", 9, 9, None), "sleeve-right": ("front", 9, 9, None),
    "center": ("front", 28, 32, None), "center-back": ("back", 28, 32, None),
    # quần: khoảng cách mặc định tính từ MÉP TRÊN CẠP
    "thigh-left": ("front", 14, 18, 13), "thigh-right": ("front", 14, 18, 13),
    "side-left": ("front", 8, 60, 16), "side-right": ("front", 8, 60, 16),
    "shin-left": ("front", 12, 25, None), "shin-right": ("front", 12, 25, None),
    "hem-left": ("front", 8, 5, None), "hem-right": ("front", 8, 5, None),
    "back-pocket-left": ("back", 11, 10, 9), "back-pocket-right": ("back", 11, 10, 9),
    "waistband-front": ("front", 12, 3.5, None), "waistband-back": ("back", 12, 3.5, None),
    "allover": ("front", 999, 999, None),
}
PANTS_POS = ("thigh-left", "thigh-right", "side-left", "side-right", "shin-left", "shin-right", "hem-left", "hem-right",
             "back-pocket-left", "back-pocket-right", "waistband-front", "waistband-back", "allover")
POS_VI = {"left-chest": "ngực trái", "right-chest": "ngực phải", "center-chest": "giữa ngực", "full-front": "toàn thân trước", "hem": "lai áo",
          "nape": "gáy", "upper-back": "lưng trên", "full-back": "toàn lưng", "sleeve-left": "tay trái", "sleeve-right": "tay phải",
          "center": "giữa mặt trước", "center-back": "giữa mặt sau",
          "thigh-left": "đùi trái", "thigh-right": "đùi phải", "side-left": "dọc ống trái", "side-right": "dọc ống phải",
          "shin-left": "ống dưới trái", "shin-right": "ống dưới phải", "hem-left": "gấu trái", "hem-right": "gấu phải",
          "back-pocket-left": "mông/ túi sau trái", "back-pocket-right": "mông/ túi sau phải",
          "waistband-front": "cạp trước", "waistband-back": "cạp sau", "allover": "in tràn toàn quần"}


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


def nfc(s):
    return unicodedata.normalize("NFC", str(s))


def hex_rgb(h):
    h = str(h).strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6:
        raise ValueError(h)
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def lum(h):
    f = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (f(c) for c in hex_rgb(h))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = lum(a), lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def img_size(p):
    """(rộng, cao) px của PNG/ JPEG, hoặc None."""
    try:
        with open(p, "rb") as f:
            head = f.read(26)
            if head[:8] == b"\x89PNG\r\n\x1a\n":
                return struct.unpack(">II", head[16:24])
            if head[:2] == b"\xff\xd8":
                f.seek(2)
                while True:
                    b = f.read(4)
                    if len(b) < 4 or b[0] != 0xFF:
                        return None
                    mk, ln = b[1], struct.unpack(">H", b[2:4])[0]
                    if 0xC0 <= mk <= 0xCF and mk not in (0xC4, 0xC8, 0xCC):
                        d = f.read(5)
                        h, w = struct.unpack(">HH", d[1:5])
                        return w, h
                    f.seek(ln - 2, 1)
    except OSError:
        return None
    return None


def norm(o, r, base):
    o["name"] = nfc(o.get("name", "Đơn hàng"))
    prod = o.get("product", "tee")
    if prod not in PRODUCTS:
        r.e.append(f"product phải là một trong: {', '.join(PRODUCTS)}")
        prod = "tee"
    o["product"] = prod
    chart = o.get("size_chart")
    pants = prod in PANTS
    if not chart:
        if pants:
            chart = {k: dict(zip(PKEYS, v)) for k, v in PSIZES[prod].items()}
        else:
            chart = {k: {"chest": v[0], "length": v[1]} for k, v in SIZES[prod].items()}
        r.i.append("chưa có size_chart - đang dùng bảng size mẫu; xin bảng size thật của xưởng/ phôi (mỗi nơi một khác)")
    ch = {}
    o["_p"] = {}
    for k, v in (chart.items() if pants else []):
        try:
            w_, l_ = float(v["waist"]), float(v["length"])
            short = prod == "shorts"
            th = float(v.get("thigh") or w_ * (0.74 if prod == "leggings" else 0.86))
            ins = float(v.get("inseam") or l_ * (0.37 if short else 0.73))
            op = float(v.get("opening") or th * (0.93 if short else 0.42))
            if min(w_, l_, th, ins, op) <= 0 or ins >= l_ - 8:
                raise ValueError
            ch[str(k)] = (w_, l_)
            o["_p"][str(k)] = {"waist": w_, "length": l_, "thigh": th, "inseam": ins, "opening": op}
            miss = [x for x in ("thigh", "inseam", "opening") if not v.get(x)]
            if miss:
                r.i.append(f"size_chart[{k}] thiếu {', '.join(miss)} - đang ước lượng từ cạp và dài quần; xin số đo thật")
        except (TypeError, ValueError, KeyError, AttributeError):
            r.e.append(f"size_chart[{k}]: quần cần waist (cạp đo phẳng), length (dài quần) là số cm > 0; nên có thigh, inseam, opening (inseam phải ngắn hơn length ít nhất 8 cm)")
    for k, v in (chart.items() if not pants else []):
        try:
            a = float(v.get("chest", v.get("width")))
            b = float(v.get("length", v.get("height")))
            if a <= 0 or b <= 0:
                raise ValueError
            ch[str(k)] = (a, b)
        except (TypeError, ValueError, AttributeError):
            r.e.append(f"size_chart[{k}]: cần chest và length (túi: width và height) là số cm > 0")
    if not ch:
        if pants:
            ch = {k: (v[0], v[1]) for k, v in PSIZES[prod].items()}
            o["_p"] = {k: dict(zip(PKEYS, v)) for k, v in PSIZES[prod].items()}
        else:
            ch = dict(SIZES[prod])
    o["_chart"] = ch
    q = o.get("quantities") or {}
    qq = {}
    for k, v in q.items():
        try:
            n = int(v)
            if n < 0:
                raise ValueError
        except (TypeError, ValueError):
            r.e.append(f"quantities[{k}] phải là số nguyên >= 0")
            continue
        if str(k) not in ch:
            r.e.append(f"quantities có size '{k}' không nằm trong bảng size")
            continue
        if n:
            qq[str(k)] = n
    o["_qty"] = qq
    ref = str(o.get("ref_size") or "")
    if ref not in ch:
        keys = list(ch)
        ref2 = "L" if "L" in ch else keys[len(keys) // 2]
        if ref:
            r.e.append(f"ref_size '{ref}' không có trong bảng size - dùng {ref2}")
        ref = ref2
    o["_ref"] = ref
    col = o.get("color") or {}
    if isinstance(col, str):
        col = {"hex": col}
    try:
        hex_rgb(col.get("hex", "#FFFFFF"))
        o["_hex"] = "#" + str(col.get("hex", "#FFFFFF")).lstrip("#")
    except ValueError:
        r.e.append(f"color.hex không hợp lệ: {col.get('hex')}")
        o["_hex"] = "#FFFFFF"
    o["_colname"] = nfc(col.get("name", ""))
    o["fabric"] = nfc(o.get("fabric", ""))
    ok = []
    for i, p in enumerate(o.get("prints") or []):
        p["name"] = nfc(p.get("name") or f"hình {i + 1}")
        pos = p.get("position")
        if pos not in POS:
            r.e.append(f"{p['name']}: position phải là một trong: {', '.join(POS)}")
            continue
        if pants != (pos in PANTS_POS):
            r.e.append(f"{p['name']}: vị trí '{pos}' không dùng cho {PRODUCTS[prod]}" + (f" - quần dùng: {', '.join(PANTS_POS)}" if pants else ""))
            continue
        if pos == "allover":
            d0 = o["_p"][next(iter(o["_p"]))]
            p.setdefault("w", d0["thigh"] * 2)
            p.setdefault("h", d0["length"])
        if (prod == "tote") != (pos in ("center", "center-back")):
            r.e.append(f"{p['name']}: vị trí '{pos}' không dùng cho {PRODUCTS[prod]}")
            continue
        try:
            p["w"], p["h"] = float(p["w"]), float(p["h"])
            if p["w"] <= 0 or p["h"] <= 0:
                raise ValueError
        except (KeyError, TypeError, ValueError):
            r.e.append(f"{p['name']}: cần w, h (cm) > 0")
            continue
        m = p.get("method", "")
        if m not in METHODS:
            r.e.append(f"{p['name']}: method phải là một trong: {', '.join(METHODS)}")
            continue
        cs = []
        for c in p.get("colors") or []:
            try:
                hex_rgb(c)
                cs.append("#" + str(c).lstrip("#"))
            except ValueError:
                r.e.append(f"{p['name']}: màu không hợp lệ '{c}'")
        p["colors"] = cs
        p["_side"] = POS[pos][0]
        if p.get("file"):
            fp = Path(p["file"])
            p["_file"] = fp if fp.is_absolute() else Path(base) / fp
        ok.append(p)
    o["prints"] = ok
    return o


def geom(o, size):
    chest, length = o["_chart"][size]
    prod = o["product"]
    g = {"chest": chest, "length": length, "nw": 18 if prod != "tote" else 0, "fdrop": 9, "bdrop": 2.5,
         "sh": chest * 0.9, "sl": 58 if prod == "hoodie" else 20, "ang": 62 if prod == "hoodie" else 38, "sw": 12 if prod == "hoodie" else 17}
    if prod == "polo":
        g["fdrop"] = 8
    if prod == "hoodie":
        g["fdrop"] = 10
        g["pocket_top"] = length * 0.6
    return g


def pgeom(o, size):
    d = dict(o["_p"][size])
    d["wb"] = float(o.get("waistband_cm") or (3 if o["product"] == "leggings" else 4))
    d["rise"] = d["length"] - d["inseam"]
    d["knee"] = d["rise"] + d["inseam"] * 0.45 if d["inseam"] > 40 else None
    return d


def leg_edges(d, y):
    """(mép trong, mép ngoài) của ống bên phải người nhìn ở độ cao y (cm từ mép trên cạp)."""
    W, T, O, rise, L, wb = d["waist"], d["thigh"], d["opening"], d["rise"], d["length"], d["wb"]
    if y <= wb:
        return 0.0, W / 2
    if y <= rise:
        s_ = (y - wb) / max(rise - wb, 1e-6)
        return 0.0, W / 2 + (T - W / 2) * s_ ** 0.85
    t = min(1.0, (y - rise) / max(L - rise, 1e-6))
    w = T + (O - T) * t ** 0.8
    c = T / 2 + 1.0 * t
    return c - w / 2, c + w / 2


def place_pants(o, p, size):
    """(x trái, y trên) cm; gốc: giữa mép trên cạp; mặt trước: trái người mặc = bên phải người nhìn; mặt sau ngược lại."""
    d = pgeom(o, size)
    pos, w, h = p["position"], p["w"], p["h"]
    xo = float(p.get("x_offset") or 0)
    sgn = 1 if pos.endswith("left") else -1
    if p["_side"] == "back":
        sgn = -sgn
    if pos == "allover":
        return -d["thigh"] - 1, 0.0
    if pos.startswith("waistband"):
        return -w / 2 + xo, (d["wb"] - h) / 2
    fh = p.get("from_hem")
    if pos.startswith(("shin", "hem")) or (fh is not None and p.get("from_waist") is None):
        fh = float(fh) if fh is not None else (3 if pos.startswith("hem") else 10)
        y = d["length"] - fh - h
    else:
        fw = p.get("from_waist")
        y = float(fw) if fw is not None else POS[pos][3]
    a, b = leg_edges(d, y + h / 2)
    if pos.startswith("side"):
        cx = min(leg_edges(d, y)[1], leg_edges(d, min(y + h, d["length"]))[1]) - 1.5 - w / 2
    elif pos.startswith("back-pocket"):
        cx = (a + b) / 2
    else:
        cx = (a + b) / 2
    return sgn * cx - w / 2 + xo, y


def place(o, p, size):
    """Trả về (x trái, y trên) theo cm; gốc: giữa cổ, đỉnh vai; x dương về bên phải người nhìn."""
    if o["product"] in PANTS:
        return place_pants(o, p, size)
    g = geom(o, size)
    pos = p["position"]
    w, h = p["w"], p["h"]
    xo = float(p.get("x_offset") or 0)
    fc = p.get("from_collar")
    dfc = POS[pos][3]
    if o["product"] == "hoodie" and pos in ("upper-back", "full-back"):
        dfc = 12
    fc = float(fc) if fc is not None else dfc
    if o["product"] == "tote":
        top = float(p.get("from_top") if p.get("from_top") is not None else (g["length"] - h) / 2)
        return -w / 2 + xo, top
    if pos in ("left-chest", "right-chest"):
        cx = g["chest"] * 0.19 * (1 if pos == "left-chest" else -1)
        return cx - w / 2 + xo, g["fdrop"] + fc
    if pos in ("center-chest", "full-front"):
        return -w / 2 + xo, g["fdrop"] + fc
    if pos in ("nape", "upper-back", "full-back"):
        return -w / 2 + xo, g["bdrop"] + fc
    if pos == "hem":
        return g["chest"] * 0.3 - w / 2 + xo, g["length"] - 5 - h
    # tay: tay trái người mặc nằm bên phải người nhìn ở mặt trước
    sgn = 1 if pos == "sleeve-left" else -1
    a = math.radians(g["ang"])
    # tâm phần tay nhô ra khỏi thân (tứ giác vai - đầu tay - cửa tay - nách), đẩy ra ngoài một chút
    bx, by = g["sh"] / 2 + g["sl"] * math.cos(a), 3 + g["sl"] * math.sin(a)
    qx, qy = bx - g["sw"] * math.sin(a), by + g["sw"] * math.cos(a)
    arm = 3 + g["chest"] * 0.44
    cx = (g["sh"] / 2 + bx + qx + g["chest"] / 2) / 4 + 3
    cy = (3 + by + qy + arm) / 4 - 0.5
    return sgn * cx - w / 2 + xo, cy - h / 2


def check(o, r):
    prod = o["product"]
    ch, qty = o["_chart"], o["_qty"]
    keys = list(ch)
    for a, b in zip(keys, keys[1:]):
        if ch[b][0] < ch[a][0]:
            r.w.append(f"bảng size: {b} hẹp hơn {a} - kiểm lại thứ tự hoặc số đo")
    total = sum(qty.values())
    if not qty:
        r.i.append("chưa có quantities - số lượng theo size quyết định phương pháp in và giá")
    sizes = [k for k in keys if k in qty] or keys
    small = min(sizes, key=lambda k: ch[k][0])
    if not o["fabric"]:
        r.w.append("thiếu fabric (chất liệu, định lượng) - quyết định phương pháp in dùng được")
    fab = o["fabric"].lower()
    poly = "poly" in fab or "pe " in fab + " " or "thun lạnh" in fab or "mè" in fab
    cotton = "cotton" in fab or "cô tông" in fab
    gsm = None
    for tok in fab.replace("gsm", " gsm").split():
        if tok.replace(".", "").isdigit():
            gsm = float(tok)
    if not o["prints"]:
        r.w.append("chưa có hình in/ thêu nào trong prints")
    dark = lum(o["_hex"]) < 0.18
    stretch = prod == "leggings" or any(t in fab for t in ("spandex", "elastane", "lycra", "co giãn", "4 chiều", "thun lạnh"))
    for p in o["prints"]:
        nm, pos, m = p["name"], p["position"], p["method"]
        w, h = p["w"], p["h"]
        _, mw, mh, _ = POS[pos]
        if pos != "allover" and (w > mw or h > mh):
            r.w.append(f"{nm}: {vn(w)} x {vn(h)} cm lớn hơn cỡ thường gặp ở {POS_VI[pos]} ({mw} x {mh} cm) - hỏi xưởng khổ in/ khung thêu tối đa")
        if prod == "polo" and pos in ("center-chest", "full-front"):
            r.w.append(f"{nm}: áo polo có nẹp cúc giữa ngực - hình sẽ bị cắt đôi; chuyển sang ngực trái hoặc lưng")
        if prod in PANTS:
            check_pants(o, r, p, small, stretch)
        # vừa trên size nhỏ nhất
        elif pos not in ("sleeve-left", "sleeve-right"):
            cs, ls = ch[small]
            if w > cs - 6:
                r.e.append(f"{nm}: rộng {vn(w)} cm không vừa size {small} (ngang áo {vn(cs)} cm) - cần hình riêng cho size nhỏ")
            elif w > cs * 0.7 and pos not in ("left-chest", "right-chest", "nape", "hem"):
                r.w.append(f"{nm}: rộng {vn(w)} cm chiếm {vn(w / cs * 100, 0)}% bề ngang size {small} - hình chỉnh cho size {o['_ref']} sẽ quá to trên size nhỏ; cân nhắc 2 cỡ hình")
            x, y = place(o, p, small)
            if y + h > ls - 6 and pos != "hem":
                r.w.append(f"{nm}: đáy hình cách lai {vn(ls - y - h)} cm trên size {small} - quá sát hoặc tràn")
            if prod == "hoodie" and p["_side"] == "front" and pos in ("center-chest", "full-front"):
                pt = geom(o, small)["pocket_top"]
                if y + h > pt:
                    r.w.append(f"{nm}: chạm túi kangaroo trên size {small} (túi bắt đầu ~{vn(pt)} cm từ vai) - thu nhỏ hoặc nâng lên")
        fc = p.get("from_collar")
        if fc is not None and pos in ("left-chest", "right-chest", "center-chest", "full-front"):
            if float(fc) < 4:
                r.w.append(f"{nm}: cách cổ {vn(float(fc))} cm - quá sát cổ, khó in và trông kéo lên")
            elif float(fc) > 12:
                r.w.append(f"{nm}: cách cổ {vn(float(fc))} cm - hình tụt xuống bụng; thường 6-9 cm")
        nc = len(p["colors"])
        area = w * h
        ml, mt = p.get("min_line_mm"), p.get("min_text_mm")
        if m == "screen":
            if nc > 6:
                r.w.append(f"{nm}: in lụa {nc} màu - mỗi màu một khuôn, giá và sai lệch chồng màu tăng; giảm màu hoặc chuyển DTF/ DTG")
            if total and total < 30:
                r.i.append(f"{nm}: in lụa cho {total} sản phẩm - phí khuôn chia cho ít sản phẩm; số ít thường hợp DTF/ DTG hơn")
            if p.get("gradient"):
                r.w.append(f"{nm}: in lụa với hình chuyển sắc cần tách tram (halftone) - hỏi xưởng, hoặc đổi sang màu phẳng")
            if ml is not None and float(ml) < 0.3:
                r.w.append(f"{nm}: nét {vn(float(ml), 2)} mm (< 0,3 mm) dễ mất khi in lụa")
            if dark and nc:
                r.i.append(f"{nm}: in lụa trên vải tối thường cần lớp lót trắng (tính thêm một màu)")
        elif m == "embroidery":
            if mt is not None and float(mt) < 5:
                r.w.append(f"{nm}: chữ cao {vn(float(mt))} mm (< 5 mm) thêu sẽ dính nét - tăng cỡ hoặc bỏ chữ nhỏ")
            if ml is not None and float(ml) < 1:
                r.w.append(f"{nm}: nét {vn(float(ml), 2)} mm (< 1 mm) không thêu được rõ")
            if area > 150:
                r.w.append(f"{nm}: mảng thêu {vn(area, 0)} cm² - nặng, cứng, dễ nhăn vải; giảm diện tích, thêu viền thay vì thêu kín, hoặc đổi sang in")
            if gsm and gsm < 160:
                r.w.append(f"{nm}: thêu trên vải {vn(gsm, 0)} gsm - vải mỏng dễ nhăn rút quanh hình")
            if p.get("gradient"):
                r.w.append(f"{nm}: thêu không làm được chuyển sắc mượt - đổi sang các mảng màu phẳng")
            if nc > 12:
                r.i.append(f"{nm}: {nc} màu chỉ - nhiều máy giới hạn 12-15 kim; hỏi xưởng")
        elif m == "dtf":
            if area > 600:
                r.w.append(f"{nm}: mảng DTF {vn(area, 0)} cm² - lớp màng lớn bí và cứng; khoét rỗng nền, dùng nét/ mảng rời")
            if ml is not None and float(ml) < 0.5:
                r.w.append(f"{nm}: nét {vn(float(ml), 2)} mm (< 0,5 mm) - chi tiết rời quá mảnh dễ bong khi giặt")
        elif m == "dtg":
            if o["fabric"] and poly and not cotton:
                r.w.append(f"{nm}: DTG bám tốt trên vải nhiều cotton; vải '{o['fabric']}' - hỏi xưởng hoặc đổi DTF/ thăng hoa")
            if dark:
                r.i.append(f"{nm}: DTG trên vải tối cần lót trắng - màu kém tươi hơn bản thiết kế; in thử")
        elif m == "sublimation":
            if o["fabric"] and not poly:
                r.e.append(f"{nm}: in thăng hoa cần vải polyester (hoặc tỉ lệ poly cao); '{o['fabric']}' không dùng được")
            if lum(o["_hex"]) < 0.6 and pos != "allover":
                r.e.append(f"{nm}: in thăng hoa không có mực trắng - chỉ in trên vải trắng/ rất nhạt")
        elif m == "heat-vinyl":
            if nc > 3:
                r.w.append(f"{nm}: decal ép nhiệt {nc} màu - mỗi màu cắt và ép riêng, dày cộm; hợp 1-2 màu")
            if ml is not None and float(ml) < 1:
                r.w.append(f"{nm}: nét {vn(float(ml), 2)} mm (< 1 mm) khó cắt và bóc decal")
            if p.get("gradient"):
                r.w.append(f"{nm}: decal ép nhiệt là màu phẳng - không làm được chuyển sắc")
        for c in p["colors"]:
            cr = contrast(c, o["_hex"])
            if cr < 1.25:
                r.w.append(f"{nm}: màu {c} gần trùng màu vải {o['_hex']} ({vn(cr, 2)}:1) - hình sẽ chìm")
            elif cr < 1.8:
                r.i.append(f"{nm}: màu {c} trên vải {o['_hex']} tương phản thấp ({vn(cr, 2)}:1) - ổn nếu cố ý làm chìm tông, không ổn cho chữ cần đọc")
        if not p["colors"] and m in ("screen", "embroidery", "heat-vinyl"):
            r.w.append(f"{nm}: thiếu colors - {METHODS[m]} cần danh sách màu (kèm mã Pantone/ mã chỉ khi gửi xưởng)")
        fp = p.get("_file")
        if fp:
            if not fp.exists():
                r.w.append(f"{nm}: không thấy tệp {fp.name}")
            else:
                ext = fp.suffix.lower()
                sz = img_size(fp)
                if sz:
                    dpi = min(sz[0] / (w / 2.54), sz[1] / (h / 2.54))
                    if m in ("screen", "embroidery", "heat-vinyl"):
                        r.i.append(f"{nm}: tệp ảnh điểm ({fp.name}) - {METHODS[m]} nên nhận tệp vector (AI, PDF, SVG)")
                    if dpi < 100:
                        r.e.append(f"{nm}: {fp.name} {sz[0]} x {sz[1]} px chỉ đạt {vn(dpi, 0)} dpi ở cỡ {vn(w)} x {vn(h)} cm - sẽ vỡ hạt")
                    elif dpi < 200:
                        r.w.append(f"{nm}: {fp.name} đạt {vn(dpi, 0)} dpi ở cỡ in (nên 300, tối thiểu ~200)")
                    if abs(sz[0] / sz[1] - w / h) / (w / h) > 0.03:
                        r.w.append(f"{nm}: tỉ lệ tệp {sz[0]}:{sz[1]} khác tỉ lệ khung in {vn(w)}:{vn(h)} - hình sẽ bị méo hoặc cắt")
                elif ext not in (".svg", ".pdf", ".ai", ".eps"):
                    r.i.append(f"{nm}: không đọc được kích thước {fp.name}")
    # chồng nhau
    ps = [p for p in o["prints"] if p["position"] not in ("sleeve-left", "sleeve-right", "allover")]
    for i in range(len(ps)):
        for j in range(i + 1, len(ps)):
            a, b = ps[i], ps[j]
            if a["_side"] != b["_side"]:
                continue
            ax, ay = place(o, a, o["_ref"])
            bx, by = place(o, b, o["_ref"])
            if min(ax + a["w"], bx + b["w"]) - max(ax, bx) > 0.2 and min(ay + a["h"], by + b["h"]) - max(ay, by) > 0.2:
                r.w.append(f"{a['name']} và {b['name']} chồng lên nhau ở mặt {'trước' if a['_side'] == 'front' else 'sau'}")
    if len({p["method"] for p in o["prints"]}) > 2:
        r.i.append("hơn 2 phương pháp trên một sản phẩm - mỗi phương pháp một công đoạn, có thể một xưởng khác; thời gian và giá tăng")
    if prod != "tote" and not o.get("care_label"):
        r.i.append("chưa ghi care_label - nhãn thành phần vải, hướng dẫn giặt, xuất xứ, tên đơn vị; hàng bán ra cần ghi nhãn theo quy định (thông tin chung, không phải tư vấn pháp lý)")
    if not o.get("mockup_approved"):
        r.i.append("trước khi sản xuất loạt: duyệt mẫu thật (hoặc ảnh mẫu từ xưởng) một chiếc size nhỏ nhất và một chiếc size lớn nhất")
    return total


def check_pants(o, r, p, small, stretch):
    prod, nm, pos, m = o["product"], p["name"], p["position"], p["method"]
    w, h = p["w"], p["h"]
    d = pgeom(o, small)
    L, wb, rise = d["length"], d["wb"], d["rise"]
    thick = m in ("dtf", "heat-vinyl", "screen")
    if pos == "allover":
        if m != "sublimation":
            r.e.append(f"{nm}: in tràn toàn quần chỉ làm bằng in thăng hoa (in rập trước khi may) hoặc vải in sẵn - '{METHODS[m]}' không làm được")
        r.i.append(f"{nm}: in tràn = in lên từng mảnh rập rồi mới may - cần rập (pattern) của xưởng cho TỪNG size, chừa lề may 1-1,5 cm; hoạ tiết sẽ không khớp qua đường may sườn/ đũng trừ khi thiết kế theo rập")
        if stretch:
            r.w.append(f"{nm}: vải co giãn in thăng hoa dễ 'lộ trắng' khi kéo căng (gối, mông, đùi) - chọn vải dệt dày, màu nền trung bình, tránh mảng đen/ đậm lớn; duyệt mẫu mặc thật")
        return
    x, y = place_pants(o, p, small)
    if pos.startswith("waistband"):
        if h > wb - 0.8:
            r.e.append(f"{nm}: cao {vn(h)} cm không vừa cạp {vn(wb)} cm (cần chừa mỗi mép ≥ 0,4 cm)")
        if w > d["waist"] - 6:
            r.w.append(f"{nm}: rộng {vn(w)} cm gần hết bề ngang cạp size {small} ({vn(d['waist'])} cm đo phẳng)")
        if prod != "leggings" or True:
            if m == "embroidery":
                r.w.append(f"{nm}: thêu trên cạp chun - chun co lại làm hình nhăn, chỉ đứt khi kéo; dùng dây chun dệt chữ (jacquard), nhãn dệt may kèm, hoặc in silicon/ chuyển nhiệt co giãn")
            elif thick:
                r.w.append(f"{nm}: {METHODS[m]} trên cạp chun - cạp giãn 30-60% khi mặc, mực/ màng thường sẽ nứt; dùng dây chun dệt chữ (jacquard) hoặc mực/ màng loại co giãn, in khi chun ở trạng thái nghỉ")
        return
    a0, b0 = leg_edges(d, y)
    a1, b1 = leg_edges(d, min(y + h, L))
    lw = min(b0 - a0, b1 - a1)
    if y + h > L - (1.5 if pos.startswith("hem") else 3):
        r.w.append(f"{nm}: đáy hình cách gấu {vn(L - y - h)} cm trên size {small} - quá sát gấu/ bo ống hoặc tràn")
    if y < wb + 1:
        r.w.append(f"{nm}: đỉnh hình cách mép trên cạp {vn(y)} cm - chạm cạp ({vn(wb)} cm); hạ xuống")
    if pos.startswith("side"):
        if w > 6:
            r.w.append(f"{nm}: hình dọc ống rộng {vn(w)} cm đặt sát sườn - dễ vắt qua đường may sườn (in bị gãy, lệch); thu ≤ 6 cm, dời vào trong, hoặc in trên mảnh rập trước khi may")
        if h > d["inseam"] * 0.5 + (rise - y) and d["knee"]:
            r.i.append(f"{nm}: hình dọc dài {vn(h)} cm đi qua gối - chữ sẽ gãy khi gập chân; tách thành hai đoạn trên/ dưới gối nếu là chữ cần đọc")
        if not p.get("reads"):
            r.i.append(f"{nm}: chữ dọc ống - ghi rõ hướng đọc cho xưởng (reads: 'down' từ cạp xuống gấu, hay 'up'); thông lệ: đọc từ trên xuống, chân chữ quay vào trong")
    else:
        if w > lw - 4:
            r.e.append(f"{nm}: rộng {vn(w)} cm không vừa mặt ống size {small} (ống đo phẳng {vn(lw)} cm ở vị trí này) - hình sẽ vắt qua đường may; thu nhỏ hoặc làm hình riêng cho size nhỏ")
        elif w > lw * 0.62:
            r.w.append(f"{nm}: rộng {vn(w)} cm chiếm {vn(w / lw * 100, 0)}% mặt ống size {small} - phần ngoài sẽ cong theo ống chân, nhìn thẳng không thấy hết; thường ≤ 60%")
    if d["knee"] and not pos.startswith(("side", "hem")) and y < d["knee"] + 6 and y + h > d["knee"] - 6:
        if thick:
            r.w.append(f"{nm}: hình nằm ngang vùng gối (gối ~{vn(d['knee'], 0)} cm từ cạp trên size {small}) - chỗ gập và cọ nhiều nhất, {METHODS[m]} dễ nứt/ bong; dời lên đùi hoặc xuống ống dưới")
        else:
            r.i.append(f"{nm}: hình nằm ngang vùng gối - hình bị gập và giãn khi ngồi; cân nhắc dời")
    if pos.startswith("thigh"):
        if o.get("side_pockets", prod != "leggings") and y < wb + 17:
            edge = (x + w) if x + w / 2 > 0 else -x
            ob = leg_edges(d, max(y, wb + 1))[1]
            if edge > ob - 5:
                r.w.append(f"{nm}: mép ngoài hình cách sườn {vn(ob - edge)} cm ở vùng miệng túi sườn (tới ~{vn(wb + 17, 0)} cm từ cạp) - bàn ép/ khung in vướng túi, hình méo; dời vào trong hoặc hạ xuống dưới túi")
        if y < wb + 6:
            r.w.append(f"{nm}: đỉnh hình chỉ cách mép cạp {vn(y)} cm - vùng nếp gấp hông và lót túi, hình nhăn khi ngồi; hình đùi thường đặt đỉnh cách mép cạp 12-16 cm")
    if pos.startswith("back-pocket"):
        if m == "embroidery" and h * w > 40:
            r.w.append(f"{nm}: mảng thêu {vn(w * h, 0)} cm² ở mông - cộm khi ngồi, mặt trái chỉ cọ da; giữ nhỏ, có lót mềm mặt trong")
        elif thick and w * h > 60:
            r.i.append(f"{nm}: vùng mông chịu ma sát và giãn khi ngồi - mảng in dày nhanh nứt/ mòn; dùng hình nhỏ, nét rời")
        if o.get("back_pocket"):
            r.i.append(f"{nm}: quần có túi sau - in/ thêu LÊN túi phải làm trước khi may túi vào quần; báo xưởng ngay từ đầu")
    if stretch:
        sp = p.get("stretch_pct", o.get("stretch_pct", 25 if prod == "leggings" else 10))
        try:
            sp = float(sp)
        except (TypeError, ValueError):
            sp = 0
        if thick:
            r.w.append(f"{nm}: vải co giãn + {METHODS[m]} - mực/ màng thường nứt khi vải giãn; yêu cầu mực/ màng loại co giãn (stretch), hình nét rời thay vì mảng kín, hoặc đổi in thăng hoa (vải poly sáng màu)")
        elif m == "embroidery":
            r.w.append(f"{nm}: thêu trên vải co giãn dễ nhăn rút quanh hình - cần giấy lót (stabilizer), mật độ mũi thấp; hình nhỏ")
        if sp > 0:
            r.i.append(f"{nm}: khi mặc vải giãn ngang ~{vn(sp, 0)}% - hình {vn(w)} cm sẽ thành ~{vn(w * (1 + sp / 100))} cm, vòng tròn thành bầu dục; nếu cần đúng tỉ lệ khi mặc, thiết kế hẹp còn ~{vn(w / (1 + sp / 100))} cm (thử trên người mẫu)")
    if m in ("screen", "dtf", "dtg", "heat-vinyl") and not pos.startswith("back-pocket") and not o.get("print_before_sew"):
        if pos.startswith(("shin", "hem")) or (pos.startswith("side") and h > 25):
            r.i.append(f"{nm}: ống quần may sẵn khó lồng vào bàn in/ bàn ép (ống hẹp, hai lớp vải, đường may) - hỏi xưởng có bàn ép ống quần không, hoặc in trên mảnh rập trước khi may (print_before_sew: true)")


# ---------- vẽ ----------
K = 6.0  # px mỗi cm


def flat(o, side, size, ox, oy):
    g = geom(o, size)
    P = lambda x, y: f"{ox + x * K:.1f},{oy + y * K:.1f}"
    fill = o["_hex"]
    stroke = "#FFFFFF" if lum(fill) < 0.12 else "#333333"
    out = []
    if o["product"] == "tote":
        w, h = g["chest"], g["length"]
        out.append(f'<path d="M{P(-w * .22, 0)} C{P(-w * .22, -24)} {P(w * .22, -24)} {P(w * .22, 0)}" fill="none" stroke="{fill}" stroke-width="{2.5 * K:.0f}"/>')
        out.append(f'<path d="M{P(-w * .22, 0)} C{P(-w * .22, -24)} {P(w * .22, -24)} {P(w * .22, 0)}" fill="none" stroke="#333" stroke-width="1" stroke-dasharray="3 3"/>')
        out.append(f'<rect x="{ox - w / 2 * K:.1f}" y="{oy:.1f}" width="{w * K:.1f}" height="{h * K:.1f}" fill="{fill}" stroke="#333" stroke-width="1.2"/>')
        return out, g
    half, L, nw, sh = g["chest"] / 2, g["length"], g["nw"], g["sh"]
    a = math.radians(g["ang"])
    drop = g["fdrop"] if side == "front" else g["bdrop"]
    bx, by = sh / 2 + g["sl"] * math.cos(a), 3 + g["sl"] * math.sin(a)
    cx, cy = bx - g["sw"] * math.sin(a), by + g["sw"] * math.cos(a)
    arm = 3 + g["chest"] * 0.44
    pts = [(-nw / 2, 0), (-sh / 2, 3), (-bx, by), (-cx, cy), (-half, arm), (-half, L), (half, L), (half, arm), (cx, cy), (bx, by), (sh / 2, 3), (nw / 2, 0)]
    d = "M" + " L".join(P(x, y) for x, y in pts) + f" Q{P(0, drop * 2)} {P(-nw / 2, 0)} Z"
    if o["product"] == "hoodie":
        out.append(f'<ellipse cx="{ox:.1f}" cy="{oy + 1 * K:.1f}" rx="{nw * .85 * K:.1f}" ry="{13 * K:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="1.2"/>')
    out.append(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="1.3" stroke-linejoin="round"/>')
    out.append(f'<path d="M{P(-nw / 2 - 1.2, .4)} Q{P(0, drop * 2 + 2.6)} {P(nw / 2 + 1.2, .4)}" fill="none" stroke="{stroke}" stroke-width=".8" stroke-opacity=".7"/>')
    if o["product"] == "polo" and side == "front":
        out.append(f'<path d="M{P(-1.6, drop)} L{P(-1.6, drop + 14)} L{P(1.6, drop + 14)} L{P(1.6, drop)}" fill="none" stroke="{stroke}" stroke-width=".9"/>')
        out.append(f'<path d="M{P(-nw / 2, 0)} L{P(-nw / 2 - 3, 7)} L{P(-1, drop + 1)} M{P(nw / 2, 0)} L{P(nw / 2 + 3, 7)} L{P(1, drop + 1)}" fill="none" stroke="{stroke}" stroke-width=".9"/>')
    if o["product"] == "hoodie" and side == "front":
        pt = g["pocket_top"]
        out.append(f'<path d="M{P(-half * .55, pt)} L{P(half * .55, pt)} L{P(half * .72, L - 7)} L{P(-half * .72, L - 7)} Z" fill="none" stroke="{stroke}" stroke-width=".9" stroke-opacity=".8"/>')
    return out, g


def flat_pants(o, side, size, ox, oy):
    d = pgeom(o, size)
    prod = o["product"]
    P = lambda x, y: f"{ox + x * K:.1f},{oy + y * K:.1f}"
    fill = o["_hex"]
    stroke = "#FFFFFF" if lum(fill) < 0.12 else "#333333"
    L, wb, rise, W = d["length"], d["wb"], d["rise"], d["waist"]
    ys = [wb + (rise - wb) * i / 8 for i in range(9)] + [rise + (L - rise) * i / 10 for i in range(1, 11)]
    outer = [(leg_edges(d, y)[1], y) for y in ys]
    inner = [(leg_edges(d, y)[0], y) for y in ys if y >= rise]
    right = [(W / 2, 0)] + outer + list(reversed(inner))
    pts = right + [(-x, y) for x, y in reversed(right)]
    out = [f'<path d="M{" L".join(P(x, y) for x, y in pts)} Z" fill="{fill}" stroke="{stroke}" stroke-width="1.3" stroke-linejoin="round"/>']
    ln = lambda dd, sw=.9, dash="": f'<path d="{dd}" fill="none" stroke="{stroke}" stroke-width="{sw}" stroke-opacity=".8"{dash}/>'
    out.append(ln(f"M{P(-W / 2, wb)} L{P(W / 2, wb)}"))
    out.append(ln(f"M{P(0, wb)} L{P(0, rise)}", .8, ' stroke-dasharray="3 3"'))
    cuff = 5 if prod == "jogger" else (0 if prod == "leggings" else 2)
    if cuff:
        for sg in (1, -1):
            a, b = leg_edges(d, L - cuff)
            out.append(ln(f"M{P(sg * a, L - cuff)} L{P(sg * b, L - cuff)}", .8, ' stroke-dasharray="3 3"' if prod == "shorts" else ""))
    if side == "front":
        if prod != "leggings":
            out.append(ln(f"M{P(-1.2, wb * .5)} L{P(-2.2, wb + 7)} M{P(1.2, wb * .5)} L{P(2.2, wb + 7)}", 1.1))
        if o.get("side_pockets", prod != "leggings"):
            for sg in (1, -1):
                b0, b1 = leg_edges(d, wb + 1)[1], leg_edges(d, wb + 17)[1]
                out.append(ln(f"M{P(sg * (b0 - 5.5), wb + 1)} Q{P(sg * (b0 - 4.5), wb + 12)} {P(sg * b1, wb + 17)}"))
    elif o.get("back_pocket"):
        b = leg_edges(d, wb + 8)[1]
        x0 = b * .5 - 6.5  # túi sau bên phải người mặc = bên phải người nhìn ở mặt sau
        out.append(f'<rect x="{ox + x0 * K:.1f}" y="{oy + (wb + 5) * K:.1f}" width="{13 * K:.1f}" height="{14 * K:.1f}" rx="6" fill="none" stroke="{stroke}" stroke-width=".9" stroke-opacity=".8"/>')
    if d["knee"]:
        for sg in (1, -1):
            a, b = leg_edges(d, d["knee"])
            out.append(f'<path d="M{P(sg * (a + 1.5), d["knee"])} L{P(sg * (b - 1.5), d["knee"])}" stroke="#888" stroke-width=".7" stroke-dasharray="1 4" fill="none"/>')
    return out, d


def draw(o):
    size = o["_ref"]
    tote = o["product"] == "tote"
    pants = o["product"] in PANTS
    if pants:
        g = pgeom(o, size)
        ext = max(g["thigh"] + 1, g["waist"] / 2) + 3
    else:
        g = geom(o, size)
        ext = g["chest"] / 2 if tote else g["sh"] / 2 + g["sl"] * math.cos(math.radians(g["ang"])) + 2
    vw = ext * 2 * K + 70
    top = 150 if tote else (128 if pants else 120)
    vh = g["length"] * K + 60
    W = max(vw * 2 + 40, 900)
    o_ = [f'<text x="20" y="28" font-size="17" font-weight="600" fill="#111">{escape(o["name"])}</text>']
    sub = f'{PRODUCTS[o["product"]]} · {escape(o["fabric"] or "chất liệu: chưa ghi")} · màu {escape(o["_colname"] or o["_hex"])} {o["_hex"]} · vẽ theo size {size}'
    if pants:
        o_.append(f'<text x="20" y="48" font-size="11.5" fill="#444">{sub}: cạp {vn(g["waist"])} · dài {vn(g["length"])} · đùi {vn(g["thigh"])} · đũng trong {vn(g["inseam"])} · gấu {vn(g["opening"])} cm (đo phẳng)</text>')
    else:
        o_.append(f'<text x="20" y="48" font-size="11.5" fill="#444">{sub}: ngang {vn(g["chest"])} cm, dài {vn(g["length"])} cm</text>')
    idx = {id(p): n + 1 for n, p in enumerate(o["prints"])}
    for si, side in enumerate(("front", "back")):
        ox = 20 + vw / 2 + si * (vw + 0)
        oy = top
        o_.append(f'<text x="{ox:.0f}" y="{top - 46 if not tote else 80}" font-size="12.5" font-weight="600" fill="#222" text-anchor="middle">{"MẶT TRƯỚC" if side == "front" else "MẶT SAU"}</text>')
        shape, _ = flat_pants(o, side, size, ox, oy) if pants else flat(o, side, size, ox, oy)
        o_ += shape
        o_.append(f'<line x1="{ox:.1f}" y1="{oy - 6:.1f}" x2="{ox:.1f}" y2="{oy + g["length"] * K + 6:.1f}" stroke="#888" stroke-width=".6" stroke-dasharray="2 4"/>')
        for p in o["prints"]:
            pos = p["position"]
            is_sleeve = pos in ("sleeve-left", "sleeve-right")
            if p["_side"] != side and not is_sleeve:
                continue
            if is_sleeve and side == "back":
                continue
            x, y = place(o, p, size)
            px, py, pw, ph = ox + x * K, oy + y * K, p["w"] * K, p["h"] * K
            fc = p["colors"][0] if p["colors"] else "#888888"
            if pos == "allover":
                o_.append(f'<text x="{ox:.1f}" y="{oy + g["length"] * K * .5:.1f}" font-size="11" fill="#E0218A" text-anchor="middle" stroke="#FFFFFF" stroke-width="2.5" paint-order="stroke">[{idx[id(p)]}] in tràn toàn quần - theo rập</text>')
                continue
            o_.append(f'<rect x="{px:.1f}" y="{py:.1f}" width="{pw:.1f}" height="{ph:.1f}" fill="{fc}" fill-opacity=".35" stroke="#E0218A" stroke-width="1.2" stroke-dasharray="4 2"/>')
            o_.append(f'<circle cx="{px + pw / 2:.1f}" cy="{py + ph / 2:.1f}" r="9" fill="#E0218A"/><text x="{px + pw / 2:.1f}" y="{py + ph / 2 + 4:.1f}" font-size="11" font-weight="600" fill="#FFF" text-anchor="middle">{idx[id(p)]}</text>')
            o_.append(f'<text x="{px + pw / 2:.1f}" y="{py + ph + 12:.1f}" font-size="9.5" fill="#E0218A" text-anchor="middle" stroke="#FFFFFF" stroke-width="2.5" paint-order="stroke">{vn(p["w"])} x {vn(p["h"])} cm</text>')
            if pants:
                lx = px + pw + 7 if px + pw / 2 >= ox else px - 7
                if pos.startswith(("shin", "hem")):
                    yb_ = oy + g["length"] * K
                    o_.append(f'<line x1="{lx:.1f}" y1="{py + ph:.1f}" x2="{lx:.1f}" y2="{yb_:.1f}" stroke="#E0218A" stroke-width=".9"/>')
                    o_.append(f'<text x="{lx + 3:.1f}" y="{(yb_ + py + ph) / 2 + 3:.1f}" font-size="9" fill="#E0218A" stroke="#FFFFFF" stroke-width="2.5" paint-order="stroke">{vn(g["length"] - y - p["h"])}</text>')
                elif not pos.startswith("waistband"):
                    o_.append(f'<line x1="{lx:.1f}" y1="{oy:.1f}" x2="{lx:.1f}" y2="{py:.1f}" stroke="#E0218A" stroke-width=".9"/>')
                    o_.append(f'<text x="{lx + 3:.1f}" y="{(oy + py) / 2 + 3:.1f}" font-size="9" fill="#E0218A" stroke="#FFFFFF" stroke-width="2.5" paint-order="stroke">{vn(y)}</text>')
            elif not is_sleeve and not tote and pos != "hem":
                drop = g["fdrop"] if side == "front" else g["bdrop"]
                yc = oy + drop * K
                lx = px + pw + 7
                o_.append(f'<line x1="{lx:.1f}" y1="{yc:.1f}" x2="{lx:.1f}" y2="{py:.1f}" stroke="#E0218A" stroke-width=".9"/>')
                o_.append(f'<text x="{lx + 3:.1f}" y="{(yc + py) / 2 + 3:.1f}" font-size="9" fill="#E0218A" stroke="#FFFFFF" stroke-width="2.5" paint-order="stroke">{vn(y - drop)}</text>')
    y = top + vh
    moc = "từ mép trên cạp tới đỉnh hình, hoặc từ đáy hình tới gấu" if pants else "từ mép cổ tới đỉnh hình"
    o_.append(f'<text x="20" y="{y:.0f}" font-size="12.5" font-weight="600" fill="#222">Hình in/ thêu (cm; số đỏ dọc là khoảng cách {moc})</text>')
    y += 8
    cols = [(20, "#"), (44, "Tên"), (230, "Vị trí"), (340, "Cỡ (cm)"), (420, "Phương pháp"), (570, "Màu")]
    y += 16
    for x, t in cols:
        o_.append(f'<text x="{x}" y="{y:.0f}" font-size="10.5" font-weight="600" fill="#555">{t}</text>')
    for p in o["prints"]:
        y += 19
        row = [str(idx[id(p)]), p["name"][:30], POS_VI[p["position"]], f'{vn(p["w"])} x {vn(p["h"])}', METHODS[p["method"]]]
        for (x, _), t in zip(cols, row):
            o_.append(f'<text x="{x}" y="{y:.0f}" font-size="11" fill="#222">{escape(t)}</text>')
        for ci, c in enumerate(p["colors"][:10]):
            o_.append(f'<rect x="{570 + ci * 62}" y="{y - 10:.0f}" width="11" height="11" fill="{c}" stroke="#999" stroke-width=".6"/><text x="{585 + ci * 62}" y="{y:.0f}" font-size="9.5" fill="#444">{c.upper()}</text>')
    if o["_qty"]:
        y += 30
        tot = sum(o["_qty"].values())
        o_.append(f'<text x="20" y="{y:.0f}" font-size="12.5" font-weight="600" fill="#222">Số lượng: {tot}</text>')
        o_.append(f'<text x="130" y="{y:.0f}" font-size="11" fill="#222">{escape("   ".join(f"{k}: {v}" for k, v in o["_qty"].items()))}</text>')
    y += 26
    dang = "dáng quần ước lượng từ cạp, đùi, đũng, gấu (đo phẳng); đường chấm ngang ống = vị trí gối ước lượng" if pants else "dáng áo ước lượng từ ngang áo và dài áo"
    o_.append(f'<text x="20" y="{y:.0f}" font-size="10" fill="#777">Sơ đồ vị trí theo tỉ lệ 1 cm = {vn(K, 0)} px, {dang} - không phải rập may. Trái/ phải tính theo người mặc. Duyệt mẫu thật trước khi sản xuất.</text>')
    H = y + 18
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}" width="{W:.0f}" font-family="Segoe UI, Arial, sans-serif">'
            f'<rect width="100%" height="100%" fill="#F4F2EE"/>' + "\n".join(o_) + "</svg>")


def cmd_order(a):
    r = Rep()
    raw = load(a.spec)
    o = norm(raw, r, Path(a.spec).resolve().parent)
    total = check(o, r)
    ms = sorted({METHODS[p["method"]] for p in o["prints"]})
    print(f"{o['name']}: {PRODUCTS[o['product']]}, {len(o['prints'])} hình ({', '.join(ms) or 'chưa có'}), {total} sản phẩm"
          + (f" ({', '.join(f'{k} {v}' for k, v in o['_qty'].items())})" if o["_qty"] else ""))
    if a.cmd == "build":
        out = Path(a.out)
        out.mkdir(parents=True, exist_ok=True)
        (out / "techpack.svg").write_text(draw(o), encoding="utf-8")
        with open(out / "spec.csv", "w", newline="", encoding="utf-8-sig") as fh:
            w = csv.writer(fh)
            pants = o["product"] in PANTS
            w.writerow(["stt", "ten", "mat", "vi_tri", "rong_cm", "cao_cm", "cach_cap_cm" if pants else "cach_co_cm", "lech_ngang_cm", "phuong_phap", "so_mau", "mau", "tep"])
            for n, p in enumerate(o["prints"], 1):
                x, y = place(o, p, o["_ref"])
                g = geom(o, o["_ref"]) if not pants else {"fdrop": 0, "bdrop": 0}
                fc = ("" if p["position"] == "allover" else vn(y)) if pants else "" if p["position"] in ("sleeve-left", "sleeve-right", "hem", "center", "center-back") else vn(y - (g["fdrop"] if p["_side"] == "front" else g["bdrop"]))
                w.writerow([n, p["name"], "trước" if p["_side"] == "front" else "sau", POS_VI[p["position"]], vn(p["w"]), vn(p["h"]), fc,
                            vn(float(p.get("x_offset") or 0)), METHODS[p["method"]], len(p["colors"]), " ".join(p["colors"]), p.get("file", "")])
        print(f"-> {out}: techpack.svg, spec.csv")
    return r.show()


def cmd_run(a):
    try:
        parts = [x.split(":") for x in a.ratio.split(",") if x.strip()]
        ratio = [(k.strip(), float(v)) for k, v in parts]
        if not ratio or any(v < 0 for _, v in ratio) or sum(v for _, v in ratio) <= 0 or a.qty <= 0:
            raise ValueError
    except ValueError:
        sys.exit('LỖI --ratio dạng "S:1,M:3,L:3,XL:2" và --qty > 0')
    tot = sum(v for _, v in ratio)
    exact = [(k, a.qty * v / tot) for k, v in ratio]
    base = {k: int(x) for k, x in exact}
    rem = a.qty - sum(base.values())
    for k, x in sorted(exact, key=lambda t: -(t[1] - int(t[1])))[:rem]:
        base[k] += 1
    print(f"{a.qty} sản phẩm theo tỉ lệ {a.ratio}:")
    print("  " + "   ".join(f"{k}: {v}" for k, v in base.items()))
    print("THÔNG TIN Tỉ lệ size tuỳ nhóm người mặc - với đồng phục, thu số đo/ cho thử áo mẫu rồi đếm thật; đặt dư 3-5% cho đổi size và hàng lỗi.")
    return 0


def cmd_dpi(a):
    try:
        pw, ph = (int(x) for x in a.px.lower().split("x"))
        cw, chh = (float(x) for x in a.cm.lower().split("x"))
        if min(pw, ph, cw, chh) <= 0:
            raise ValueError
    except ValueError:
        sys.exit("LỖI dùng --px 3600x4800 --cm 30x40")
    dpi = min(pw / (cw / 2.54), ph / (chh / 2.54))
    print(f"{pw} x {ph} px in ở {vn(cw)} x {vn(chh)} cm: {vn(dpi, 0)} dpi")
    print(f"  để đạt 300 dpi cần {math.ceil(cw / 2.54 * 300)} x {math.ceil(chh / 2.54 * 300)} px; tệp này in đẹp tới khoảng {vn(pw / 300 * 2.54)} x {vn(ph / 300 * 2.54)} cm")
    if dpi < 100:
        print("LỖI dưới 100 dpi - sẽ vỡ hạt; cần tệp lớn hơn hoặc vẽ lại vector")
        return 1
    if dpi < 200:
        print("CẢNH BÁO dưới 200 dpi - chấp nhận được với hình ít chi tiết, nhìn xa; chữ nhỏ sẽ nhoè")
    return 0


def main():
    ap = argparse.ArgumentParser(description="Phiếu kỹ thuật in/ thêu áo, túi")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("check"); p.add_argument("spec")
    p = sub.add_parser("build"); p.add_argument("spec"); p.add_argument("--out", default="out")
    p = sub.add_parser("run"); p.add_argument("--qty", type=int, required=True); p.add_argument("--ratio", required=True)
    p = sub.add_parser("dpi"); p.add_argument("--px", required=True); p.add_argument("--cm", required=True)
    a = ap.parse_args()
    if a.cmd in ("check", "build"):
        return cmd_order(a)
    return cmd_run(a) if a.cmd == "run" else cmd_dpi(a)


if __name__ == "__main__":
    sys.exit(main())
