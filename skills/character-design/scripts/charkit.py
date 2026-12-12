# -*- coding: utf-8 -*-
"""charkit.py - dựng nhân vật tham số từ một tệp JSON ra hồ sơ nhân vật SVG, SVG tách lớp cho hoạt hình,
soát màu/ tỉ lệ/ độ đọc ở cỡ nhỏ, và dựng mascot 3D trong Blender. Chỉ dùng thư viện chuẩn
(sheet.png cần Playwright; render3d cần Blender >= 4.2, GIF cần ffmpeg).

  py charkit.py check    character.json
  py charkit.py sheet    character.json --out out          -> sheet.svg (+ sheet.png)
  py charkit.py parts    character.json --out out          -> parts.svg (nhóm có id + data-pivot), pivots.json, expr/*.svg, pose/*.svg
  py charkit.py render3d character.json --out out3d [--blender PATH] [--turntable 36] [--stl] [--preview]

Đơn vị trong JSON: 1 = chiều cao đầu. Nhân vật nhìn về phía người xem; "trái/ phải" của bộ phận là của NHÂN VẬT
(tay trái nhân vật nằm bên phải người xem ở mặt trước).
"""
import argparse
import itertools
import json
import math
import os
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path
from xml.sax.saxutils import escape

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

HERE = Path(__file__).resolve().parent
EARS = ("none", "round", "bear", "cat", "rabbit", "leaf", "human")
GLASSES = ("none", "rect", "round", "halfrim")
TAILS = ("none", "round", "long")
HATS = ("none", "non-la", "cap", "beanie", "bow")
EYES = ("dot", "oval", "round")
HAIRS = ("none", "short", "crop", "undercut", "spiky", "bob", "long", "buns", "ponytail")
TOPS = ("none", "tee", "polo", "hoodie", "apron", "dress")
BOTTOMS = ("none", "shorts", "pants", "skirt")
PRINTS = ("none", "stripes", "dots")
EMBLEMS = ("none", "heart", "star", "cup")
MARKS = ("stripes", "spots", "socks", "mask", "tail_tip")
DEF_COLORS = {"body": "#F2C4A8", "belly": "#FFF4E6", "line": "#3B2A22", "eye": "#2B1E18", "cheek": "#F28C8C",
              "accent": "#5C8F4E", "hat": "#D9B26A", "mouth": "#7A2E2E", "tongue": "#F07C7C", "heart": "#E5484D",
              "hair": "#3B2A22", "top": "#E8574A", "bottom": "#3E5C8A", "shoes": "#4A3426", "scarf": "#E5484D", "emblem": "#FFFFFF",
              "nose": "#E88A8A", "glasses": "#33333A"}
COLOR_VI = {"body": "thân", "belly": "bụng/ tai trong", "line": "nét viền", "eye": "mắt", "cheek": "má",
            "accent": "màu nhấn", "hat": "nón/ phụ kiện", "mouth": "trong miệng", "tongue": "lưỡi", "heart": "tim",
            "hair": "tóc", "top": "áo", "bottom": "quần/ váy", "shoes": "giày", "scarf": "khăn", "emblem": "hình trên áo",
            "marking": "vằn/ đốm", "nose": "mũi", "glasses": "gọng kính"}
# biểu cảm: mắt (trái người xem, phải người xem), lông mày, miệng, độ hồng má, phụ
EXPR = {
    "neutral": (("open", "open"), "neutral", "smile", .45, None),
    "calm": (("open", "open"), "neutral", "calm", .3, None),
    "happy": (("happy", "happy"), "up", "big_smile", .7, None),
    "laugh": (("happy", "happy"), "up", "open", .8, None),
    "surprised": (("wide", "wide"), "high", "o", .3, None),
    "sad": (("sad", "sad"), "sad", "frown", .2, "tear"),
    "angry": (("angry", "angry"), "angry", "grit", 0, "anger"),
    "wink": (("open", "happy"), "neutral", "big_smile", .6, None),
    "sleepy": (("closed", "closed"), "neutral", "small_o", .4, "zzz"),
    "love": (("heart", "heart"), "up", "open", .9, None),
    "shy": (("happy", "happy"), "sad", "wavy", 1.0, "sweat"),
    "thinking": (("open", "open"), "think", "flat", .3, "dots"),
}
EXPR_VI = {"neutral": "bình thường", "happy": "vui", "laugh": "cười to", "surprised": "ngạc nhiên", "sad": "buồn",
           "angry": "giận", "wink": "nháy mắt", "sleepy": "buồn ngủ", "love": "yêu thích", "shy": "ngại", "thinking": "suy nghĩ"}
# dáng: tay (góc so với hướng xuống, dương = ra ngoài; gập khuỷu), chân (góc, hệ số dài), nhảy (đơn vị đầu), nghiêng đầu, biểu cảm
# "R" = tay/ chân phải NHÂN VẬT = bên trái người xem
POSES = {
    "idle": dict(armR=(18, 0), armL=(18, 0), legR=(4, 1), legL=(4, 1), dy=0, tilt=0, expr="neutral"),
    "wave": dict(armR=(16, 0), armL=(105, 55), legR=(4, 1), legL=(4, 1), dy=0, tilt=-7, expr="happy"),
    "cheer": dict(armR=(135, 10), armL=(135, 10), legR=(14, 1), legL=(14, 1), dy=.18, tilt=0, expr="laugh"),
    "point": dict(armR=(16, 0), armL=(92, 0), legR=(6, 1), legL=(3, 1), dy=0, tilt=5, expr="happy"),
    "run": dict(armR=(55, -75), armL=(35, -95), legR=(-4, 1), legL=(28, .7), dy=.08, tilt=0, expr="happy"),
    "sit": dict(armR=(30, -20), armL=(30, -20), legR=(38, .45), legL=(38, .45), dy="sit", tilt=4, expr="happy"),
    "shrug": dict(armR=(80, 75), armL=(80, 75), legR=(5, 1), legL=(5, 1), dy=0, tilt=-9, expr="thinking"),
    "sad": dict(armR=(6, 0), armL=(6, 0), legR=(2, 1), legL=(2, 1), dy=0, tilt=10, expr="sad"),
}
POSE_VI = {"idle": "đứng chờ", "wave": "vẫy chào", "cheer": "mừng", "point": "chỉ hướng", "run": "chạy", "sit": "ngồi",
           "shrug": "nhún vai", "sad": "buồn"}
EXPR_VI["calm"] = "điềm tĩnh"
VIEWS = ((0, "TRƯỚC"), (45, "3/4"), (90, "NGHIÊNG"), (180, "SAU"))


def _launch_browser(pw, **kw):
    """Mở Chromium qua Playwright: Edge -> Chrome -> Chromium của Playwright.
    Đặt biến DESIGN_BROWSER=<đường dẫn tới chrome/msedge/chromium> để chỉ định trình duyệt."""
    import os
    exe = os.environ.get("DESIGN_BROWSER")
    tries = ([{"executable_path": exe}] if exe else []) + [{"channel": "msedge"}, {"channel": "chrome"}, {}]
    err = None
    for t in tries:
        try:
            return pw.chromium.launch(**t, **kw)
        except Exception as e:  # thử trình duyệt kế tiếp
            err = e
    raise RuntimeError("Không mở được trình duyệt (Edge/Chrome/Chromium). Cài Edge hoặc Chrome, "
                       "hoặc chạy: python -m playwright install chromium, hoặc đặt DESIGN_BROWSER.\n" + str(err))


def vn(x, nd=1):
    s = f"{x:,.{nd}f}".replace(",", "\x00").replace(".", ",").replace("\x00", ".")
    if "," in s:
        s = s.rstrip("0").rstrip(",")
    return s


def nfc(s):
    return unicodedata.normalize("NFC", str(s))


def hex_rgb(h):
    h = str(h).strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6 or any(c not in "0123456789abcdefABCDEF" for c in h):
        raise ValueError(h)
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def lum(h):
    f = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (f(c) for c in hex_rgb(h))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = lum(a), lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def hue(h):
    r, g, b = hex_rgb(h)
    mx, mn = max(r, g, b), min(r, g, b)
    if mx - mn < 1e-6:
        return None, 0
    d = mx - mn
    if mx == r:
        hh = ((g - b) / d) % 6
    elif mx == g:
        hh = (b - r) / d + 2
    else:
        hh = (r - g) / d + 4
    return hh * 60, d / mx


def gray_hex(h):
    l = lum(h)
    v = (l * 12.92 if l <= 0.0031308 else 1.055 * l ** (1 / 2.4) - 0.055)
    n = max(0, min(255, round(v * 255)))
    return f"#{n:02X}{n:02X}{n:02X}"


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


def clamp(x, a, b):
    return max(a, min(b, x))


def norm(c, r):
    c["name"] = nfc(c.get("name", "Nhân vật"))
    c["role"] = nfc(c.get("role", ""))
    c["traits"] = [nfc(t) for t in c.get("traits") or []]
    c["signature"] = nfc(c.get("signature", ""))
    try:
        T = float(c.get("heads_tall", 2.5))
    except (TypeError, ValueError):
        r.e.append("heads_tall phải là số")
        T = 2.5
    if T < 1.5 or T > 8.5:
        r.e.append(f"heads_tall {vn(T)} ngoài khoảng 1,5-8,5 - script chỉ dựng trong khoảng này")
        T = clamp(T, 1.5, 8.5)
    c["T"] = T
    b = c.get("build") or {}
    k = clamp((T - 2) / 5, 0, 1)
    c["head_w"] = float(b.get("head_w", 1.12 - .17 * k))
    c["body_w"] = float(b.get("body_w", .85 + .1 * k))
    c["limb"] = float(b.get("limb", .2 - .06 * k))
    c["belly"] = bool(b.get("belly", True))
    c["line_w"] = float(b.get("line", .035))
    for key, opts, dflt in (("ears", EARS, "round"), ("tail", TAILS, "none"), ("hat", HATS, "none"), ("eyes", EYES, "oval")):
        v = c.get(key, dflt)
        if v not in opts:
            r.e.append(f"{key} '{v}' không hợp lệ - chọn một trong: {', '.join(opts)}")
            v = dflt
        c[key] = v
    cols = dict(DEF_COLORS)
    for kk, v in (c.get("colors") or {}).items():
        try:
            cols[kk] = "#" + "".join(f"{round(x * 255):02X}" for x in hex_rgb(v))
        except ValueError:
            r.e.append(f"colors.{kk} không hợp lệ: {v}")
    c["_given_colors"] = [kk for kk in (c.get("colors") or {})]
    if "marking" not in cols:
        cols["marking"] = "#" + "".join(f"{round(x * 255 * .68):02X}" for x in hex_rgb(cols["body"]))
    c["C"] = cols
    fc = c.get("face") or {}
    shp = fc.get("shape", "round")
    if shp not in ("round", "oval"):
        r.e.append(f"face.shape '{shp}' không hợp lệ - chọn round hoặc oval")
        shp = "round"
    try:
        c["face"] = {"shape": shp, "brows": fc.get("brows") if fc.get("brows") in ("thick", "straight") else "thin", "nose": bool(fc.get("nose")),
                     "eye_scale": clamp(float(fc.get("eye_scale", 1)), .5, 1.5), "blush": clamp(float(fc.get("blush", 1)), 0, 1.5),
                     "eye_shape": "narrow" if fc.get("eye_shape") == "narrow" else "default", "jaw": clamp(float(fc.get("jaw", .2)), 0, .4)}
    except (TypeError, ValueError):
        r.e.append("face.eye_scale và face.blush phải là số")
        c["face"] = {"shape": shp, "brows": "thin", "nose": False, "eye_scale": 1.0, "blush": 1.0, "eye_shape": "default", "jaw": .2}
    de = c.get("default_expression")
    if de and de not in EXPR:
        r.e.append(f"default_expression '{de}' không có - có: {', '.join(EXPR)}")
        c["default_expression"] = None
    try:
        c["shoulder"] = clamp(float(b.get("shoulder", 1)), .7, 1.6)
    except (TypeError, ValueError):
        r.e.append("build.shoulder phải là số")
        c["shoulder"] = 1.0
    if "hair_side" not in cols:
        ha, bo = hex_rgb(cols["hair"]), hex_rgb(cols["body"])
        cols["hair_side"] = "#" + "".join(f"{round((x * .58 + y * .42) * 255):02X}" for x, y in zip(ha, bo))
    v = c.get("glasses", "none")
    if v not in GLASSES:
        r.e.append(f"glasses '{v}' không hợp lệ - chọn một trong: {', '.join(GLASSES)}")
        v = "none"
    c["glasses"] = v
    v = c.get("hair", "none")
    if v not in HAIRS:
        r.e.append(f"hair '{v}' không hợp lệ - chọn một trong: {', '.join(HAIRS)}")
        v = "none"
    c["hair"] = v
    of = c.get("outfit") or {}
    if not isinstance(of, dict):
        r.e.append("outfit phải là đối tượng, ví dụ {\"top\": \"tee\", \"bottom\": \"shorts\"}")
        of = {}
    o2 = {}
    for key, opts in (("top", TOPS), ("bottom", BOTTOMS), ("print", PRINTS), ("emblem", EMBLEMS)):
        v = of.get(key, "none")
        if v not in opts:
            r.e.append(f"outfit.{key} '{v}' không hợp lệ - chọn một trong: {', '.join(opts)}")
            v = "none"
        o2[key] = v
    o2["scarf"], o2["shoes"] = bool(of.get("scarf")), bool(of.get("shoes"))
    if o2["top"] == "dress" and o2["bottom"] == "skirt":
        o2["bottom"] = "none"
    c["outfit"] = o2
    mk = c.get("markings") or []
    if isinstance(mk, str):
        mk = [mk]
    bad = [m for m in mk if m not in MARKS]
    if bad:
        r.e.append(f"markings không có: {', '.join(bad)} - có: {', '.join(MARKS)}")
    c["markings"] = [m for m in mk if m in MARKS]
    ex = c.get("expressions") or list(EXPR)[:9]
    bad = [e for e in ex if e not in EXPR]
    if bad:
        r.e.append(f"expressions không có: {', '.join(bad)} - có: {', '.join(EXPR)}")
    c["expressions"] = [e for e in ex if e in EXPR]
    ps = c.get("poses") or ["idle", "wave", "cheer", "point", "run", "sit"]
    bad = [p for p in ps if p not in POSES]
    if bad:
        r.e.append(f"poses không có: {', '.join(bad)} - có: {', '.join(POSES)}")
    c["poses"] = [p for p in ps if p in POSES]
    try:
        c["min_px"] = int(c.get("min_size_px", 48))
    except (TypeError, ValueError):
        c["min_px"] = 48
    return c


# ---------------- hình học (đơn vị đầu, y hướng lên, gốc giữa hai bàn chân) ----------------
def geo(c):
    T = c["T"]
    k = clamp((T - 2) / 5, 0, 1)
    f = .28 + .32 * k
    legs = (T - 1) * f
    g = {"T": T, "k": k, "legs": legs}
    g["rx"], g["ry"] = c["head_w"] / 2, .5
    g["hcy"] = T - .5
    g["chin"] = T - 1
    g["yt"] = T - 1 + .06 - .28 * k          # đỉnh thân (vai)
    g["yb"] = legs - .04                      # đáy thân
    g["a2"] = c["body_w"] / 2
    g["a1"] = g["a2"] * (.78 + .32 * k) * c.get("shoulder", 1)
    g["r"] = c["limb"] / 2
    th = g["yt"] - g["yb"]
    g["arm"] = th * (.72 + .5 * k)
    g["sh_y"] = g["yt"] - g["r"] * 1.1
    g["hip_y"] = legs + .02
    g["hip_x"] = g["a2"] * .45
    g["foot_rx"], g["foot_ry"] = g["r"] * 1.55, g["r"] * .95
    g["eye_y"] = g["hcy"] - .08 + .1 * k
    g["eye_phi"] = 24
    g["extra_top"] = {"none": 0, "round": .12, "bear": .1, "cat": .2, "rabbit": .45, "leaf": .45, "human": 0}[c["ears"]]
    if c["hat"] == "non-la":
        g["extra_top"] = max(g["extra_top"] - .15, .38)
    elif c["hat"] in ("beanie", "cap"):
        g["extra_top"] = max(g["extra_top"] * .4, .18)
    g["extra_top"] = max(g["extra_top"], {"buns": .2, "ponytail": .26, "spiky": .1, "undercut": .14}.get(c.get("hair", "none"), .05 if c.get("hair", "none") != "none" else 0))
    return g


class Pen:
    """Chuyển toạ độ đơn vị đầu -> px; giữ màu (thường / đen một màu / xám)."""

    def __init__(self, c, ox, oy, H, mode=None):
        self.c, self.ox, self.oy, self.H, self.mode = c, ox, oy, H, mode
        self.lw = max(.6, c["line_w"] * H)

    def X(self, x):
        return self.ox + x * self.H

    def Y(self, y):
        return self.oy - y * self.H

    def P(self, x, y):
        return f"{self.X(x):.1f},{self.Y(y):.1f}"

    def col(self, key):
        if self.mode == "mono":
            return "#111111"
        h = self.c["C"].get(key, key if str(key).startswith("#") else "#888888")
        return gray_hex(h) if self.mode == "gray" else h

    def st(self, fill, stroke=True, extra=""):
        s = f' fill="{self.col(fill) if fill != "none" else "none"}"'
        if stroke:
            s += f' stroke="{self.col("line")}" stroke-width="{self.lw:.2f}" stroke-linejoin="round" stroke-linecap="round"'
        return s + extra


def capsule(p, a, b, r, fill):
    """Đoạn tròn đầu từ a tới b, bán kính r: nét viền rồi màu."""
    d = f"M{p.P(*a)} L{p.P(*b)}"
    out = []
    if p.mode != "mono":
        out.append(f'<path d="{d}" stroke="{p.col("line")}" stroke-width="{(2 * r) * p.H + 2 * p.lw:.2f}" stroke-linecap="round" fill="none"/>')
    out.append(f'<path d="{d}" stroke="{p.col(fill)}" stroke-width="{2 * r * p.H:.2f}" stroke-linecap="round" fill="none"/>')
    return out


def ell(p, x, y, rx, ry, fill, stroke=True, rot=0, extra=""):
    t = f' transform="rotate({rot:.1f} {p.X(x):.1f} {p.Y(y):.1f})"' if rot else ""
    return f'<ellipse cx="{p.X(x):.1f}" cy="{p.Y(y):.1f}" rx="{max(.1, rx * p.H):.1f}" ry="{max(.1, ry * p.H):.1f}"{p.st(fill, stroke, extra)}{t}/>'


def torso_path(p, cx, yt, yb, a1, a2):
    h = yt - yb
    rt, rb = min(a1 * .55, h * .35), min(a2 * .6, h * .4)
    P = p.P
    return (f"M{P(cx - a1 + rt, yt)} L{P(cx + a1 - rt, yt)} Q{P(cx + a1, yt)} {P(cx + a1, yt - rt)} "
            f"C{P(cx + a1 + (a2 - a1) * .3, yt - h * .55)} {P(cx + a2, yb + rb * 1.6)} {P(cx + a2, yb + rb)} "
            f"Q{P(cx + a2, yb)} {P(cx + a2 - rb, yb)} L{P(cx - a2 + rb, yb)} Q{P(cx - a2, yb)} {P(cx - a2, yb + rb)} "
            f"C{P(cx - a2, yb + rb * 1.6)} {P(cx - a1 - (a2 - a1) * .3, yt - h * .55)} {P(cx - a1, yt - rt)} "
            f"Q{P(cx - a1, yt)} {P(cx - a1 + rt, yt)} Z")


def proj(theta, phi):
    a = math.radians(phi + theta)
    return math.sin(a), math.cos(a)


def wfac(theta, depth=.9):
    s, co = abs(math.sin(math.radians(theta))), abs(math.cos(math.radians(theta)))
    return (co + depth * s) / max(co + s, 1e-6)


# ---------------- mặt ----------------
def eye(p, kind, x, y, xs, side, g):
    c = p.c
    H = p.H
    out = []
    st = c["eyes"]
    base = {"dot": (.06, .06), "oval": (.055, .085), "round": (.075, .085)}[st]
    es = c["face"]["eye_scale"]
    narrow = c["face"]["eye_shape"] == "narrow"
    if narrow:
        base, st = (.068, .046), "oval"
    rx, ry = base[0] * xs * es, base[1] * es
    ecol = p.col("eye")
    hl = "#FFFFFF" if p.mode != "mono" else "#111111"
    lwE = max(.8, p.lw * 1.15)
    if kind in ("open", "sad", "angry", "wide"):
        if kind == "wide":
            rx, ry = rx * 1.3, ry * 1.25
        if kind == "sad":
            ry *= .85
        if st == "round" or kind == "wide":
            out.append(ell(p, x, y, rx * 1.35, ry * 1.25, "#FFFFFF" if p.mode != "mono" else "line", True))
            out.append(f'<ellipse cx="{p.X(x):.1f}" cy="{p.Y(y - ry * .1):.1f}" rx="{rx * .75 * H:.1f}" ry="{ry * .8 * H:.1f}" fill="{ecol}"/>')
        else:
            out.append(f'<ellipse cx="{p.X(x):.1f}" cy="{p.Y(y):.1f}" rx="{rx * H:.1f}" ry="{ry * H:.1f}" fill="{ecol}"/>')
        if p.mode != "mono":
            out.append(f'<circle cx="{p.X(x + rx * .35 * (1 if side > 0 else 1)):.1f}" cy="{p.Y(y + ry * .35):.1f}" r="{max(.5, rx * .38 * H):.1f}" fill="{hl}"/>')
        if narrow and p.mode != "mono":
            out.append(f'<path d="M{p.P(x - rx * 1.4, y + ry * .3)} Q{p.P(x, y + ry * 1.85)} {p.P(x + rx * 1.4, y + ry * .45)}" fill="none" stroke="{ecol}" stroke-width="{lwE * .85:.2f}" stroke-linecap="round"/>')
        if kind == "angry":
            # mí trên cắt chéo, phía trong thấp
            ix = x - side * rx * 1.6
            ox_ = x + side * rx * 1.6
            out.append(f'<path d="M{p.P(ix, y + ry * .15)} L{p.P(ox_, y + ry * 1.0)} L{p.P(ox_, y + ry * 1.8)} L{p.P(ix, y + ry * 1.8)} Z" fill="{p.col("body")}"/>')
            out.append(f'<path d="M{p.P(ix, y + ry * .15)} L{p.P(ox_, y + ry * 1.0)}" stroke="{ecol}" stroke-width="{lwE:.2f}" stroke-linecap="round"/>')
        if kind == "sad":
            ix = x - side * rx * 1.5
            ox_ = x + side * rx * 1.5
            out.append(f'<path d="M{p.P(ox_, y + ry * .2)} L{p.P(ix, y + ry * 1.05)} L{p.P(ix, y + ry * 1.8)} L{p.P(ox_, y + ry * 1.8)} Z" fill="{p.col("body")}"/>')
    elif kind == "happy":
        w, h = .07 * xs, .06
        out.append(f'<path d="M{p.P(x - w, y - h * .4)} Q{p.P(x, y + h * 1.3)} {p.P(x + w, y - h * .4)}" fill="none" stroke="{ecol}" stroke-width="{lwE * 1.2:.2f}" stroke-linecap="round"/>')
    elif kind == "closed":
        w, h = .07 * xs, .05
        out.append(f'<path d="M{p.P(x - w, y)} Q{p.P(x, y - h)} {p.P(x + w, y)}" fill="none" stroke="{ecol}" stroke-width="{lwE * 1.2:.2f}" stroke-linecap="round"/>')
    elif kind == "heart":
        s = .085
        hc = p.col("heart")
        d = (f"M{p.P(x, y - s * .9)} C{p.P(x - s * 1.4 * xs, y + s * .1)} {p.P(x - s * .6 * xs, y + s * 1.1)} {p.P(x, y + s * .45)} "
             f"C{p.P(x + s * .6 * xs, y + s * 1.1)} {p.P(x + s * 1.4 * xs, y + s * .1)} {p.P(x, y - s * .9)} Z")
        out.append(f'<path d="{d}" fill="{hc}" stroke="{p.col("line")}" stroke-width="{p.lw * .6:.2f}"/>')
    return out


def brow(p, kind, x, y, xs, side):
    if kind == "none":
        return []
    thick = p.c["face"]["brows"] in ("thick", "straight")
    straight = p.c["face"]["brows"] == "straight"
    w = (.085 if thick else .065) * xs
    yb = y + .135
    di = {"neutral": (0, 0), "up": (.03, .03), "high": (.07, .06), "sad": (.06, -.01), "angry": (-.04, .03), "think": (0, 0)}[kind]
    if kind == "think" and side > 0:
        di = (.07, .05)
    if straight and kind == "neutral":
        di = (0, .014)
    ix, ox_ = x - side * w, x + side * w
    return [f'<path d="M{p.P(ix, yb + di[0])} Q{p.P(x, yb + (di[0] + di[1]) / 2 + (.004 if straight else .02))} {p.P(ox_, yb + di[1])}" fill="none" '
            f'stroke="{p.col("eye")}" stroke-width="{max(.8, p.lw * (2.1 if thick else 1.05)):.2f}" stroke-linecap="round"/>']


def mouth(p, kind, x, y, xs):
    w = .075 * xs
    lc = p.col("eye")
    lw = max(.8, p.lw * 1.05)
    P = p.P
    if kind == "smile":
        return [f'<path d="M{P(x - w * .8, y + .01)} Q{P(x, y - w * .65)} {P(x + w * .8, y + .01)}" fill="none" stroke="{lc}" stroke-width="{lw:.2f}" stroke-linecap="round"/>']
    if kind == "big_smile":
        return [f'<path d="M{P(x - w * 1.2, y + .02)} Q{P(x, y - w * 1.2)} {P(x + w * 1.2, y + .02)}" fill="none" stroke="{lc}" stroke-width="{lw:.2f}" stroke-linecap="round"/>']
    if kind == "open":
        d = f"M{P(x - w * 1.15, y + .015)} L{P(x + w * 1.15, y + .015)} Q{P(x + w * 1.1, y - w * 1.5)} {P(x, y - w * 1.45)} Q{P(x - w * 1.1, y - w * 1.5)} {P(x - w * 1.15, y + .015)} Z"
        out = [f'<path d="{d}" fill="{p.col("mouth")}" stroke="{lc}" stroke-width="{lw:.2f}" stroke-linejoin="round"/>']
        if p.mode != "mono":
            out.append(f'<ellipse cx="{p.X(x):.1f}" cy="{p.Y(y - w * .95):.1f}" rx="{w * .6 * p.H:.1f}" ry="{w * .35 * p.H:.1f}" fill="{p.col("tongue")}"/>')
        return out
    if kind in ("o", "small_o"):
        f = 1 if kind == "o" else .55
        return [f'<ellipse cx="{p.X(x):.1f}" cy="{p.Y(y - .02):.1f}" rx="{w * .45 * f * p.H:.1f}" ry="{w * .6 * f * p.H:.1f}" fill="{p.col("mouth")}" stroke="{lc}" stroke-width="{lw:.2f}"/>']
    if kind == "frown":
        return [f'<path d="M{P(x - w * .8, y - .03)} Q{P(x, y + w * .5)} {P(x + w * .8, y - .03)}" fill="none" stroke="{lc}" stroke-width="{lw:.2f}" stroke-linecap="round"/>']
    if kind == "calm":
        out = [f'<path d="M{P(x - w * .75, y - .002)} Q{P(x, y - .016)} {P(x + w * .75, y - .002)}" fill="none" stroke="{lc}" stroke-width="{lw:.2f}" stroke-linecap="round"/>']
        if p.mode != "mono":
            out.append(f'<path d="M{P(x - w * .3, y - .045)} Q{P(x, y - .055)} {P(x + w * .3, y - .045)}" fill="none" stroke="{lc}" stroke-width="{lw * .7:.2f}" stroke-linecap="round" stroke-opacity=".4"/>')
        return out
    if kind == "flat":
        return [f'<path d="M{P(x - w * .6, y)} L{P(x + w * .6, y + .008)}" stroke="{lc}" stroke-width="{lw:.2f}" stroke-linecap="round"/>']
    if kind == "grit":
        d = f"M{P(x - w, y)} Q{P(x, y + w * .35)} {P(x + w, y)} L{P(x + w * .8, y - w * .5)} Q{P(x, y - w * .25)} {P(x - w * .8, y - w * .5)} Z"
        return [f'<path d="{d}" fill="#FFFFFF" stroke="{lc}" stroke-width="{lw:.2f}" stroke-linejoin="round"/>',
                f'<path d="M{P(x - w * .9, y - w * .22)} L{P(x + w * .9, y - w * .22)}" stroke="{lc}" stroke-width="{lw * .6:.2f}"/>']
    if kind == "wavy":
        return [f'<path d="M{P(x - w, y)} q{w * .25 * p.H:.1f},{-w * .4 * p.H:.1f} {w * .5 * p.H:.1f},0 t{w * .5 * p.H:.1f},0 t{w * .5 * p.H:.1f},0 t{w * .5 * p.H:.1f},0" fill="none" stroke="{lc}" stroke-width="{lw:.2f}" stroke-linecap="round"/>']
    return []


def face(p, g, theta, expr):
    """Phần mặt (mắt, mày, má, miệng, phụ) - toạ độ tâm đầu (0, hcy)."""
    eyes_k, brow_k, mouth_k, blush, extra = EXPR[expr]
    out = []
    rx = g["rx"] * wfac(theta, .95)
    for side, kind in ((-1, eyes_k[0]), (1, eyes_k[1])):
        s, co = proj(theta, side * g["eye_phi"])
        if co > .12:
            x = rx * s * .97
            xs = max(.3, co)
            out += eye(p, kind, x, g["eye_y"], xs, side, g)
            out += brow(p, brow_k, x, g["eye_y"], xs, side)
    gl = p.c.get("glasses", "none")
    if gl != "none" and p.mode != "mono":
        gc, gw, gx = p.col("glasses"), max(.8, p.lw * .85), []
        for side in (-1, 1):
            s, co = proj(theta, side * g["eye_phi"])
            if co > .12:
                x, xs = rx * s * .97, max(.3, co)
                w, h = .155 * xs, .11
                gx.append((x, w))
                if gl == "halfrim":
                    ey_ = g["eye_y"]
                    out.append(f'<rect x="{p.X(x - w):.1f}" y="{p.Y(ey_ + h):.1f}" width="{2 * w * p.H:.1f}" height="{2 * h * p.H:.1f}" rx="{.03 * p.H:.1f}" fill="#FFFFFF" fill-opacity=".14" stroke="{gc}" stroke-width="{gw * .45:.2f}" stroke-opacity=".7"/>')
                    out.append(f'<path d="M{p.P(x - w, ey_ + h * .25)} L{p.P(x - w, ey_ + h)} L{p.P(x + w, ey_ + h)} L{p.P(x + w, ey_ + h * .25)}" fill="none" stroke="{gc}" stroke-width="{gw * 1.5:.2f}" stroke-linejoin="round" stroke-linecap="round"/>')
                    continue
                out.append(f'<rect x="{p.X(x - w):.1f}" y="{p.Y(g["eye_y"] + h):.1f}" width="{2 * w * p.H:.1f}" height="{2 * h * p.H:.1f}" rx="{(min(w, h) if gl == "round" else .03) * p.H:.1f}" fill="#FFFFFF" fill-opacity=".16" stroke="{gc}" stroke-width="{gw:.2f}"/>')
        if len(gx) == 2:
            out.append(f'<path d="M{p.P(gx[0][0] + gx[0][1], g["eye_y"] + .03)} L{p.P(gx[1][0] - gx[1][1], g["eye_y"] + .03)}" stroke="{gc}" stroke-width="{gw:.2f}" fill="none"/>')
        if gx and 0 < theta < 135:
            out.append(f'<path d="M{p.P(gx[0][0] - gx[0][1], g["eye_y"] + .04)} L{p.P(rx * math.sin(math.radians(theta - 88)), g["eye_y"] + .05)}" stroke="{gc}" stroke-width="{gw:.2f}" fill="none"/>')
    blush *= p.c["face"]["blush"]
    if p.c["face"]["nose"] and p.mode != "mono":
        s, co = proj(theta, 0)
        if co > -.02:
            nx, ny, k_ = rx * s * .98, g["eye_y"] - .12, max(.4, co)
            out.append(f'<path d="M{p.P(nx - .012 * k_, ny + .05)} Q{p.P(nx + .04 * k_ + .03 * abs(s), ny)} {p.P(nx - .008 * k_, ny - .025)}" fill="none" stroke="{p.col("line")}" stroke-width="{max(.7, p.lw * .75):.2f}" stroke-linecap="round" stroke-opacity=".75"/>')
    if blush > 0 and p.mode != "mono":
        for side in (-1, 1):
            s, co = proj(theta, side * 44)
            if co > .15:
                out.append(f'<ellipse cx="{p.X(rx * s * .93):.1f}" cy="{p.Y(g["eye_y"] - .12):.1f}" rx="{.075 * max(.3, co) * p.H:.1f}" ry="{.042 * p.H:.1f}" fill="{p.col("cheek")}" fill-opacity="{.25 + .55 * blush:.2f}"/>')
    s, co = proj(theta, 0)
    if co > -.02:
        my = g["hcy"] - .24 + .06 * g["k"]
        out += mouth(p, mouth_k, rx * s * .96, my, max(.35, co))
    if extra and p.mode != "mono":
        hx, hy = g["rx"], g["hcy"]
        if extra == "tear":
            s, co = proj(theta, -g["eye_phi"])
            if co > .12:
                x = rx * s * .97
                y = g["eye_y"] - .1
                out.append(f'<path d="M{p.P(x, y)} q{-.03 * p.H:.1f},{.06 * p.H:.1f} 0,{.08 * p.H:.1f} q{.03 * p.H:.1f},{-.02 * p.H:.1f} 0,{-.08 * p.H:.1f} Z" fill="#7CC4F2" stroke="{p.col("line")}" stroke-width="{p.lw * .5:.2f}"/>')
        elif extra == "zzz":
            for i, (dx, dy, fs) in enumerate(((.62, .28, .16), (.78, .45, .2), (.95, .66, .25))):
                out.append(f'<text x="{p.X(hx * 0 + dx):.1f}" y="{p.Y(hy + dy):.1f}" font-size="{fs * p.H:.1f}" font-weight="700" fill="{p.col("line")}" font-family="Segoe UI, Arial">z</text>')
        elif extra == "anger":
            x, y, s = hx * .7, hy + .38, .09
            out.append(f'<path d="M{p.P(x - s, y + s * .3)} L{p.P(x - s * .3, y + s * .3)} L{p.P(x - s * .3, y + s)} M{p.P(x + s, y + s * .3)} L{p.P(x + s * .3, y + s * .3)} L{p.P(x + s * .3, y + s)} '
                       f'M{p.P(x - s, y - s * .3)} L{p.P(x - s * .3, y - s * .3)} L{p.P(x - s * .3, y - s)} M{p.P(x + s, y - s * .3)} L{p.P(x + s * .3, y - s * .3)} L{p.P(x + s * .3, y - s)}" '
                       f'fill="none" stroke="{p.col("heart")}" stroke-width="{max(1, p.lw * 1.2):.2f}" stroke-linecap="round"/>')
        elif extra == "sweat":
            x, y = hx * .95, hy + .15
            out.append(f'<path d="M{p.P(x, y)} q{-.045 * p.H:.1f},{.08 * p.H:.1f} 0,{.11 * p.H:.1f} q{.045 * p.H:.1f},{-.03 * p.H:.1f} 0,{-.11 * p.H:.1f} Z" fill="#9AD3F5" stroke="{p.col("line")}" stroke-width="{p.lw * .5:.2f}"/>')
        elif extra == "dots":
            for i in range(3):
                out.append(f'<circle cx="{p.X(hx * .75 + i * .11):.1f}" cy="{p.Y(hy + .45 + i * .08):.1f}" r="{(.025 + i * .01) * p.H:.1f}" fill="{p.col("line")}"/>')
    return out


# ---------------- tai, nón, đuôi ----------------
def ear(p, g, theta, side):
    c = p.c
    kind = c["ears"]
    rx = g["rx"] * wfac(theta, .95)
    if kind == "leaf":
        if side > 0:
            return [], 1
        s, co = proj(theta, 0)
        x0, y0 = rx * s * .2, g["hcy"] + .48
        lx, ly = x0 + .12, y0 + .3
        rot = -35
        out = [f'<path d="M{p.P(x0, y0 - .05)} Q{p.P(x0 + .02, y0 + .12)} {p.P(x0 + .06, y0 + .17)}" fill="none" stroke="{p.col("line")}" stroke-width="{p.lw * 1.6:.2f}" stroke-linecap="round"/>']
        L = .27
        d = f"M{p.P(lx - L * .55, ly - L * .45)} Q{p.P(lx - L * .55, ly + L * .55)} {p.P(lx + L * .55, ly + L * .45)} Q{p.P(lx + L * .55, ly - L * .55)} {p.P(lx - L * .55, ly - L * .45)} Z"
        out.append(f'<path d="{d}"{p.st("accent")}/>')
        if p.mode != "mono":
            out.append(f'<path d="M{p.P(lx - L * .45, ly - L * .35)} L{p.P(lx + L * .4, ly + L * .35)}" stroke="{p.col("line")}" stroke-width="{p.lw * .7:.2f}" stroke-opacity=".6"/>')
        return out, 1
    if kind == "human":
        s, co = proj(theta, side * 90)
        return [ell(p, rx * s * .99, g["eye_y"] - .03, .08 * max(.55, abs(co)), .115, "body")], co - .2
    phi = side * {"round": 52, "bear": 50, "cat": 40, "rabbit": 22}[kind]
    s, co = proj(theta, phi)
    xs = max(.42, abs(co))
    x = rx * s * {"round": .86, "bear": .86, "cat": .78, "rabbit": .55}[kind]
    out = []
    if kind in ("round", "bear"):
        y = g["hcy"] + .37
        R = .2 if kind == "round" else .17
        out.append(ell(p, x, y, R * xs, R, "body"))
        if co > .1 and p.mode != "mono":
            out.append(ell(p, x, y - .015, R * .55 * xs, R * .55, "belly", False))
    elif kind == "cat":
        yb = g["hcy"] + .3
        w, h = .19 * xs, .3
        out_s = 1 if s >= 0 else -1
        d = f"M{p.P(x - w, yb)} L{p.P(x + out_s * w * .55, yb + h)} L{p.P(x + w, yb)} Z"
        out.append(f'<path d="{d}"{p.st("body")}/>')
        if co > .1 and p.mode != "mono":
            d2 = f"M{p.P(x - w * .5, yb + .03)} L{p.P(x + out_s * w * .45, yb + h * .7)} L{p.P(x + w * .5, yb + .03)} Z"
            out.append(f'<path d="{d2}" fill="{p.col("belly")}"/>')
    elif kind == "rabbit":
        y = g["hcy"] + .62
        rot = -side * 8 if abs(theta) < 100 else side * 8
        out.append(ell(p, x, y, .1 * xs, .34, "body", True, rot))
        if co > .1 and p.mode != "mono":
            out.append(ell(p, x, y - .02, .05 * xs, .24, "belly", False, rot))
    return out, co


def hat(p, g, theta, back_part=False):
    c = p.c
    kind = c["hat"]
    rx = g["rx"] * wfac(theta, .95)
    out = []
    if kind == "non-la":
        if back_part:
            return []
        yb = g["hcy"] + .2
        R = c["head_w"] * .9
        apex = yb + .58
        out.append(f'<path d="M{p.P(-R, yb)} L{p.P(0, apex)} L{p.P(R, yb)} Q{p.P(0, yb - .14)} {p.P(-R, yb)} Z"{p.st("hat")}/>')
        if p.mode != "mono":
            for t in (-.55, -.2, .2, .55):
                out.append(f'<path d="M{p.P(0, apex - .04)} L{p.P(R * t, yb - .06 * (1 - abs(t)))}" stroke="{p.col("line")}" stroke-width="{p.lw * .5:.2f}" stroke-opacity=".45"/>')
            out.append(f'<path d="M{p.P(-R * .82, yb + .1)} Q{p.P(0, yb + .02)} {p.P(R * .82, yb + .1)}" fill="none" stroke="{p.col("accent")}" stroke-width="{p.lw * 1.8:.2f}"/>')
        return out
    if kind == "cap":
        s, co = proj(theta, 0)
        bill_x = rx * s * .9
        bill = ell(p, bill_x + s * .12, g["hcy"] + .24, .28 * max(.35, abs(co)) + .14 * abs(s), .055, "hat")
        if back_part:
            return [bill] if co < 0 else []
        y0 = g["hcy"] + .22
        out.append(f'<path d="M{p.P(-rx * 1.03, y0)} C{p.P(-rx * 1.03, g["hcy"] + .62)} {p.P(rx * 1.03, g["hcy"] + .62)} {p.P(rx * 1.03, y0)} Z"{p.st("hat")}/>')
        out.append(ell(p, 0, g["hcy"] + .54, .045, .025, "accent"))
        if co >= 0:
            out.append(bill)
        return out
    if kind == "beanie":
        if back_part:
            return []
        y0 = g["hcy"] + .14
        out.append(f'<path d="M{p.P(-rx * 1.02, y0)} C{p.P(-rx * 1.02, g["hcy"] + .66)} {p.P(rx * 1.02, g["hcy"] + .66)} {p.P(rx * 1.02, y0)} Z"{p.st("hat")}/>')
        out.append(f'<rect x="{p.X(-rx * 1.06):.1f}" y="{p.Y(y0 + .09):.1f}" width="{rx * 2.12 * p.H:.1f}" height="{.12 * p.H:.1f}" rx="{.05 * p.H:.1f}"{p.st("accent")}/>')
        out.append(ell(p, 0, g["hcy"] + .6, .1, .1, "accent"))
        return out
    if kind == "bow":
        low = c["ears"] in ("cat", "round", "bear")
        s, co = proj(theta, 60 if low else 38)
        if back_part != (co < 0):
            return []
        x, y = (rx * s * .97, g["hcy"] + .3) if low else (rx * s * .7, g["hcy"] + .42)
        w = .17 * max(.45, abs(co))
        out.append(f'<path d="M{p.P(x, y)} L{p.P(x - w, y + .1)} L{p.P(x - w, y - .1)} Z M{p.P(x, y)} L{p.P(x + w, y + .1)} L{p.P(x + w, y - .1)} Z"{p.st("accent")}/>')
        out.append(ell(p, x, y, .045, .045, "accent"))
        return out
    return out


def tail(p, g, theta, cx):
    kind = p.c["tail"]
    if kind == "none":
        return [], 0
    s, co = proj(theta, 180)
    a = g["a2"] * wfac(theta, .88)
    x = cx + a * s * .95
    y = g["yb"] + .14
    if kind == "round":
        return [ell(p, x, y, .13, .13, "belly" if "tail_tip" in p.c["markings"] else "body")], co
    dirx = 1 if s >= 0 else -1
    if abs(s) < .2:
        dirx = .6
    d = f"M{p.P(x, y)} C{p.P(x + dirx * .35, y - .05)} {p.P(x + dirx * .45, y + .4)} {p.P(x + dirx * .25, y + .55)}"
    out = capsule(p, (x, y), (x, y), g["r"] * .8, "body")
    out = []
    if p.mode != "mono":
        out.append(f'<path d="{d}" fill="none" stroke="{p.col("line")}" stroke-width="{g["r"] * 1.5 * p.H + 2 * p.lw:.2f}" stroke-linecap="round"/>')
    out.append(f'<path d="{d}" fill="none" stroke="{p.col("body")}" stroke-width="{g["r"] * 1.5 * p.H:.2f}" stroke-linecap="round"/>')
    if "tail_tip" in p.c["markings"]:
        out.append(ell(p, x + dirx * .25, y + .55, g["r"] * .75, g["r"] * .75, "belly", False))
    return out, co


# ---------------- tóc, trang phục, hoạ tiết ----------------
_CID = itertools.count(1)


def lerp2(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def sline(p, x0, y0, x1, y1, key, w, op=1.0):
    return (f'<path d="M{p.P(x0, y0)} L{p.P(x1, y1)}" fill="none" stroke="{p.col(key)}" stroke-width="{max(.5, w * p.H):.2f}" '
            f'stroke-linecap="round"' + (f' stroke-opacity="{op}"' if op < 1 else "") + "/>")


def emblem(p, kind, x, y, e, xs):
    def P(dx, dy):
        return f"{p.X(x + dx * e * xs):.1f},{p.Y(y + dy * e):.1f}"
    if kind == "heart":
        d = f"M{P(0, -.9)} C{P(-1.7, .1)} {P(-.7, 1.4)} {P(0, .45)} C{P(.7, 1.4)} {P(1.7, .1)} {P(0, -.9)} Z"
    elif kind == "star":
        pts = [P(math.sin(math.radians(i * 36)) * (1 if i % 2 == 0 else .45), math.cos(math.radians(i * 36)) * (1 if i % 2 == 0 else .45)) for i in range(10)]
        d = "M" + " L".join(pts) + " Z"
    else:  # cup: ly trà sữa có ống hút
        d = f"M{P(-.75, .7)} L{P(.75, .7)} L{P(.5, -1)} L{P(-.5, -1)} Z M{P(.1, .7)} L{P(.5, 1.6)}"
    return f'<path d="{d}" fill="{p.col("emblem")}" stroke="{p.col("line")}" stroke-width="{p.lw * .6:.2f}" stroke-linejoin="round" stroke-linecap="round"/>'


def torso_marks(p, g, theta, a2, cid):
    """Vằn, đốm trên thân (kẹp trong hình thân)."""
    mk = p.c["markings"]
    if p.mode == "mono" or not ({"stripes", "spots"} & set(mk)):
        return []
    yt, yb = g["yt"], g["yb"]
    h = yt - yb
    inner = []
    if "stripes" in mk:
        xs = [a2 * math.sin(math.radians(theta + f)) for f in range(95, 266, 5) if math.cos(math.radians(theta + f)) > -.05]
        if xs:
            x0, x1 = min(xs) - .1, max(xs) + .1
            for t in (.28, .48, .68):
                inner.append(sline(p, x0, yb + h * t, x1, yb + h * t, "marking", .045))
    if "spots" in mk:
        for f, t, rr in ((160, .62, .16), (-72, .3, .12)):
            s, co = proj(theta, f)
            if co > .05:
                inner.append(ell(p, a2 * s * .9, yb + h * t, rr * max(.3, co), rr, "marking", False))
    return [f'<g clip-path="url(#{cid})">{"".join(inner)}</g>'] if inner else []


def torso_wear(p, g, theta, a1, a2, tp, cid):
    """Áo, quần (phần trên thân), váy, hình in - vẽ sau thân và bụng."""
    c = p.c
    of = c["outfit"]
    yt, yb = g["yt"], g["yb"]
    h = yt - yb
    s, co = proj(theta, 0)
    W = max(a1, a2) * 1.7
    out, inner = [], []

    def band(y0, y1, key):
        return f'<rect x="{p.X(-W):.1f}" y="{p.Y(y1):.1f}" width="{2 * W * p.H:.1f}" height="{(y1 - y0) * p.H:.1f}" fill="{p.col(key)}"/>'

    if of["bottom"] in ("shorts", "pants"):
        inner.append(band(yb - .1, yb + h * .3, "bottom"))
        inner.append(sline(p, -W, yb + h * .3, W, yb + h * .3, "line", c["line_w"]))
    top = of["top"]
    hem = {"tee": .34, "polo": .34, "hoodie": .2, "dress": -.05}.get(top)
    if hem and of["bottom"] in ("shorts", "pants"):
        hem = min(hem, .27)
    if hem is not None:
        y0 = yb + h * hem
        inner.append(band(y0, yt + .1, "top"))
        if p.mode != "mono":
            if of["print"] == "stripes":
                y = y0 + .08
                while y < yt - .03:
                    inner.append(sline(p, -W, y, W, y, "emblem", .04))
                    y += .11
            elif of["print"] == "dots":
                y, row = y0 + .07, 0
                while y < yt - .03:
                    x = -W + (.06 if row % 2 else 0)
                    while x < W:
                        inner.append(f'<circle cx="{p.X(x):.1f}" cy="{p.Y(y):.1f}" r="{max(.6, .022 * p.H):.1f}" fill="{p.col("emblem")}"/>')
                        x += .12
                    y += .1
                    row += 1
        if hem > 0:
            inner.append(sline(p, -W, y0, W, y0, "line", c["line_w"]))
        if top == "hoodie" and co > .3 and p.mode != "mono":
            px, pw = a2 * s * .55, a2 * .5 * co
            inner.append(f'<path d="M{p.P(px - pw, y0 + .03)} L{p.P(px - pw * .75, y0 + .2)} L{p.P(px + pw * .75, y0 + .2)} L{p.P(px + pw, y0 + .03)}" fill="none" stroke="{p.col("line")}" stroke-width="{p.lw * .8:.2f}" stroke-linejoin="round"/>')
    if top == "apron" and co > .1:
        ax, aw = a2 * s * .55, a2 * .78 * max(.35, co)
        ya, yz = yt - h * .2, yb + h * .08
        inner.append(sline(p, ax - aw * .7, ya, -a1 * .55 + ax * .3, yt + .05, "top", .05))
        inner.append(sline(p, ax + aw * .7, ya, a1 * .55 + ax * .3, yt + .05, "top", .05))
        inner.append(f'<rect x="{p.X(ax - aw):.1f}" y="{p.Y(ya):.1f}" width="{2 * aw * p.H:.1f}" height="{(ya - yz) * p.H:.1f}" rx="{.07 * p.H:.1f}"{p.st("top")}/>')
        if p.mode != "mono":
            inner.append(sline(p, ax - aw * .5, yz + (ya - yz) * .38, ax + aw * .5, yz + (ya - yz) * .38, "line", c["line_w"] * .7, .6))
    if inner:
        out.append(f'<g clip-path="url(#{cid})">{"".join(inner)}</g>')
        out.append(f'<path d="{tp}" fill="none" stroke="{p.col("line")}" stroke-width="{p.lw:.2f}" stroke-linejoin="round"/>')
    if top == "polo" and co > .3 and p.mode != "mono":
        cx, k_ = a1 * s * .5, max(.4, co)
        out.append(sline(p, cx, yt - .02, cx, yt - h * .3, "line", c["line_w"] * .7))
        for t in (.1, .22):
            out.append(f'<circle cx="{p.X(cx):.1f}" cy="{p.Y(yt - h * t):.1f}" r="{max(.6, .016 * p.H):.1f}" fill="{p.col("emblem")}"/>')
        for sd in (-1, 1):
            out.append(f'<path d="M{p.P(cx, yt - .03)} L{p.P(cx + sd * .16 * k_, yt + .03)} L{p.P(cx + sd * .13 * k_, yt - .13)} Z"{p.st("top")}/>')
    if of["emblem"] != "none" and top != "none" and co > .3 and p.mode != "mono":
        out.append(emblem(p, of["emblem"], a2 * s * .55, yb + h * (.5 if top == "apron" else .68), .1, max(.35, co)))
    if top == "dress" or of["bottom"] == "skirt":
        key = "top" if top == "dress" else "bottom"
        y1 = yb + h * (.42 if top == "dress" else .3)
        y0 = max(yb - .14, .2)
        wf = a2 / max(g["a2"], 1e-6)
        wt, wb = a2 * .98, a2 + g["a2"] * .36 * wf
        out.append(f'<path d="M{p.P(-wt, y1)} L{p.P(wt, y1)} L{p.P(wb, y0)} Q{p.P(0, y0 - .06)} {p.P(-wb, y0)} Z"{p.st(key)}/>')
    return out


def head_el(p, g, hrx, fill, stroke=True):
    """Hình đầu: tròn (ellipse) hoặc oval thon cằm."""
    if p.c["face"]["shape"] == "round":
        return ell(p, 0, g["hcy"], hrx, g["ry"], fill, stroke)
    pts = []
    for i in range(72):
        a = math.radians(i * 5)
        f = 1 - p.c["face"]["jaw"] * max(0, -math.sin(a)) ** 1.6
        pts.append(p.P(hrx * math.cos(a) * f, g["hcy"] + g["ry"] * math.sin(a)))
    return f'<path d="M{" L".join(pts)} Z"{p.st(fill, stroke)}/>'


def hair(p, g, theta, ov=None):
    """Trả (sau đầu, trước mặt, trên cùng). Mảng tóc = vành đầu trừ ô mặt; mái theo kiểu."""
    kind = p.c["hair"]
    if kind == "none":
        return [], [], []
    if kind == "undercut" and ov is None:
        f1 = hair(p, g, theta, {"Lf": .0, "Lb": -.2, "Ry": .53, "Rx": 1.04, "key": "hair_side"})[1]
        f2 = hair(p, g, theta, {"Lf": .24, "Lb": .2, "Ry": .66, "Rx": 1.07, "key": "hair"})[1]
        if p.mode != "mono" and theta < 135:
            hr_, cy_ = g["rx"] * wfac(theta, .95), g["hcy"]
            sh_ = math.sin(math.radians(theta)) * .25
            for dx in (-.32, -.02, .28):
                f2.append(f'<path d="M{p.P(hr_ * (dx + sh_), cy_ + .37)} Q{p.P(hr_ * (dx + sh_ + .1), cy_ + .5)} {p.P(hr_ * (dx + sh_ + .3) * .9, cy_ + .55)}" fill="none" stroke="{p.col("hair_side")}" stroke-width="{max(.6, .02 * p.H):.2f}" stroke-linecap="round" stroke-opacity=".55"/>')
        return [], f1 + f2, []
    ov = ov or {}
    hrx = g["rx"] * wfac(theta, .95)
    cy = g["hcy"]
    Rx, Ry, cyo = hrx * ov.get("Rx", 1.05), ov.get("Ry", .53), cy + .015
    Lf = {"bob": -.34, "long": -.34, "spiky": -.02, "crop": .12}.get(kind, .02)
    Lb = {"bob": -.42, "long": -.42, "spiky": -.18, "crop": -.1}.get(kind, -.24)
    Lf, Lb = ov.get("Lf", Lf), ov.get("Lb", Lb)
    fy = cy + .2

    def vv(y):
        return clamp((y - cyo) / Ry, -1, 1)

    def xo(y):
        return Rx * math.sqrt(max(0, 1 - vv(y) ** 2))

    def arc(a0, a1):
        n = max(2, int((a0 - a1) / 4))
        return [(Rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cyo + Ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]

    def aL(y):
        return 180 - math.degrees(math.asin(vv(y)))

    def aR(y):
        return math.degrees(math.asin(vv(y)))

    def fringe(xa, xb):
        pts = []
        n = 6
        for i in range(n + 1):
            t = i / n
            x = xa + (xb - xa) * t
            if kind == "spiky":
                y = fy + (.08 if i % 2 == 0 else -.1)
            elif kind in ("crop", "undercut"):
                y = fy + .12 + .05 * (1 - t)
            elif kind == "bob":
                y = fy - .02 - .03 * math.sin(math.pi * t)
            elif kind == "long":  # mái lệch một bên, cong mềm
                y = fy + .1 - .2 * t + .06 * math.sin(math.pi * t)
            else:
                y = fy + .09 - .17 * t + .03 * math.sin(math.pi * t)
            pts.append((x, y))
        return pts

    half = 46 if kind in ("bob", "long") else 58
    lo, hi = theta - half, theta + half
    if lo >= 88:
        yL = cy + Lb
        pts = arc(aL(yL), aR(yL))
    else:
        yL = cy + Lf
        lw_ = max(hrx * math.sin(math.radians(lo)), -(xo(yL) - .06))
        if hi <= 90:
            rw = min(hrx * math.sin(math.radians(hi)), xo(yL) - .06)
            pts = arc(aL(yL), aR(yL)) + [(rw, yL)] + fringe(rw, lw_) + [(lw_, yL)]
        else:
            yB = cy + Lb
            f = fringe(xo(fy + .02), lw_)
            pts = arc(aL(yB), aR(f[0][1])) + f + [(lw_, yL)]
    front = [f'<path d="M{" L".join(p.P(x, y) for x, y in pts)} Z"{p.st(ov.get("key", "hair"))}/>']
    back, topl = [], []
    if kind == "bob":
        back.append(ell(p, 0, cy - .08, hrx * 1.09, .55, "hair"))
    elif kind == "long":
        y1 = max(g["yt"] - .32, cy - 1.1)
        # tóc dài buông mềm: hai bên phồng nhẹ rồi thon, đuôi tóc chia lọn tròn (không phải khối chữ nhật)
        top, h = cy + .2, cy + .2 - y1
        L, Lw = hrx * 1.08, hrx * 1.2
        d = [f"M{p.P(-L, top)}",
             f"C{p.P(-L * 1.12, top - .35 * h)} {p.P(-Lw * 1.04, y1 + .3 * h)} {p.P(-Lw * .95, y1 + .05)}"]
        xs = [-Lw * .95, -Lw * .48, 0, Lw * .48, Lw * .95]
        for a, b in zip(xs, xs[1:]):
            m = (a + b) / 2
            d.append(f"Q{p.P(m, y1 - .1)} {p.P(b, y1 + .08 if abs(b) < Lw * .9 else y1 + .05)}")
        d.append(f"C{p.P(Lw * 1.04, y1 + .3 * h)} {p.P(L * 1.12, top - .35 * h)} {p.P(L, top)} Z")
        hair_long = f'<path d="{" ".join(d)}"{p.st("hair")}/>'
        if p.mode != "mono":
            for sx in (-.55, .55):
                hair_long += (f'<path d="M{p.P(sx * Lw, top - .25 * h)} Q{p.P(sx * Lw * 1.08, y1 + .45 * h)} {p.P(sx * Lw * .9, y1 + .18)}"'
                              f' fill="none" stroke="{p.col("hair_side")}" stroke-width="{max(.6, .02 * p.H):.2f}" stroke-linecap="round" stroke-opacity=".5"/>')
        (front if lo >= 88 else back).insert(0, hair_long)
    elif kind == "buns":
        for side in (-1, 1):
            s, co = proj(theta, side * 48)
            (topl if co > 0 else back).append(ell(p, hrx * s * .82, cy + .5, .17 * max(.5, abs(co)), .17, "hair"))
    elif kind == "ponytail":
        s, co = proj(theta, 180)
        (topl if co > 0 else back).append(ell(p, hrx * s * .98, cy + .4 - .18 * abs(s), .15, .32, "hair", True, -s * 35))
    return back, front, topl


# ---------------- cả nhân vật ----------------
def limb_pts(sx, sy, ang, bend, L1, L2, side):
    """side: -1 bên trái người xem, +1 bên phải người xem; góc dương = ra ngoài."""
    a = math.radians(ang)
    ex, ey = sx + side * math.sin(a) * L1, sy - math.cos(a) * L1
    a2 = math.radians(ang + bend)
    hx, hy = ex + side * math.sin(a2) * L2, ey - math.cos(a2) * L2
    return (ex, ey), (hx, hy)


def character(c, ox, oy, H, theta=0, pose="idle", expr=None, mode=None, parts=False, head_only=False):
    """Trả về (chuỗi SVG, danh sách pivot). Gốc (ox, oy) = giữa hai bàn chân trên mặt đất."""
    g = geo(c)
    p = Pen(c, ox, oy, H, mode)
    pz = POSES[pose]
    expr = expr or (c.get("default_expression") if pose == "idle" else None) or pz["expr"]
    dy = pz["dy"]
    legf = 1.0
    if dy == "sit":
        dy = -g["legs"] * .62
    pivots = {}
    layers = []  # (tên, pivot (x,y) đơn vị đầu, [svg])

    def add(name, piv, els):
        if els:
            layers.append((name, piv, els))
            if piv is not None:
                pivots[name] = [round(p.X(piv[0]), 1), round(p.Y(piv[1] + dy), 1)]

    wf = wfac(theta, .88)
    a1, a2 = g["a1"] * wf, g["a2"] * wf
    of = c["outfit"]
    socks = "socks" in c["markings"]
    cid = f"wr{next(_CID)}"
    # cánh tay, chân: kinh độ ±90 trên thân
    limbs = []
    for nm, phi, key in (("arm_R", -90, "armR"), ("arm_L", 90, "armL")):
        s, co = proj(theta, phi)
        side = -1 if nm == "arm_R" else 1
        ang, bend = pz[key] if theta == 0 else (18 * abs(s), 0)
        sx = a1 * s * .96 - math.copysign(g["r"] * .35, s) if abs(s) > .05 else 0
        L1 = g["arm"] * .5
        if theta != 0:
            side = 1 if s > 0 else -1
            if abs(s) < .05:
                ang = 0
        E, Hd = limb_pts(sx, g["sh_y"], ang, bend, L1, L1, side)
        sh = (sx, g["sh_y"])
        els = capsule(p, sh, E, g["r"], "body") + capsule(p, E, Hd, g["r"] * .95, "body") + [ell(p, Hd[0], Hd[1], g["r"] * 1.25, g["r"] * 1.25, "belly" if socks else "body")]
        if of["top"] in ("tee", "polo", "dress"):
            els += capsule(p, sh, lerp2(sh, E, .6), g["r"] * 1.22, "top")
        elif of["top"] == "hoodie":
            els += capsule(p, sh, E, g["r"] * 1.18, "top") + capsule(p, E, lerp2(E, Hd, .82), g["r"] * 1.15, "top")
        limbs.append((co, nm, (sx, g["sh_y"]), els, theta == 0 and ang > 110))
    legs_ = []
    for nm, phi, key in (("leg_R", -90, "legR"), ("leg_L", 90, "legL")):
        s, co = proj(theta, phi)
        side = -1 if nm == "leg_R" else 1
        ang, lf = pz[key] if theta == 0 else (2, 1)
        hx = g["hip_x"] * wf * s
        L = (g["hip_y"] - g["foot_ry"]) * lf
        a = math.radians(ang)
        ax_, ay_ = hx + side * math.sin(a) * L, g["hip_y"] - math.cos(a) * L
        fs, fco = proj(theta, 0)
        frx = g["foot_rx"] * (max(.75, abs(fco)) + .45 * abs(fs))
        fx = ax_ + fs * g["foot_rx"] * .45 + (side * .02 if theta == 0 else 0)
        if pose == "sit" and theta == 0:
            frx, fry = g["foot_rx"] * 1.05, g["foot_ry"] * 1.3
        else:
            fry = g["foot_ry"]
        els = capsule(p, (hx, g["hip_y"]), (ax_, ay_), g["r"] * 1.08, "body")
        if of["bottom"] in ("shorts", "pants"):
            els += capsule(p, (hx, g["hip_y"]), lerp2((hx, g["hip_y"]), (ax_, ay_), .45 if of["bottom"] == "shorts" else .9), g["r"] * 1.26, "bottom")
        els += [ell(p, fx, ay_ - g["foot_ry"] * .1, frx, fry, "shoes" if of["shoes"] else ("belly" if socks else "body"))]
        legs_.append((co, nm, (hx, g["hip_y"]), els))
    tl, tco = tail(p, g, theta, 0)
    # thứ tự vẽ
    if not head_only:
        if tco < 0:
            add("tail", None, tl)
        for co, nm, piv, els, up in sorted(limbs, key=lambda t: t[0]):
            if co < -.05 and not up:
                add(nm, piv, els)
        for co, nm, piv, els in sorted(legs_, key=lambda t: t[0]):
            add(nm, piv, els)
        if g["k"] > .05:
            add("neck", None, capsule(p, (0, g["chin"] + .1), (0, g["yt"] - .05), g["rx"] * .3, "body"))
        tp = torso_path(p, 0, g["yt"], g["yb"], a1, a2)
        add("body", (0, g["yb"]), [f'<clipPath id="{cid}"><path d="{tp}"/></clipPath><path d="{tp}"{p.st("body")}/>'] + torso_marks(p, g, theta, a2, cid))
        if c["belly"] and p.mode != "mono" and of["top"] in ("none", "apron"):
            s, co = proj(theta, 0)
            if co > .1:
                bh = (g["yt"] - g["yb"]) * .62
                add("belly", None, [ell(p, a2 * s * .55, g["yb"] + bh * .62, a2 * .62 * max(.35, co), bh / 2, "belly", False)])
        add("outfit", None, torso_wear(p, g, theta, a1, a2, tp, cid))
        if tco >= 0:
            add("tail", None, tl)
        for co, nm, piv, els, up in sorted(limbs, key=lambda t: t[0]):
            if co >= -.05 and not up:
                add(nm, piv, els)
        if of["scarf"]:
            sc = [ell(p, 0, g["yt"] + .03, a1 * 1.02, .09, "scarf")]
            if theta < 135:
                x = a1 * .55 * math.sin(math.radians(theta + 28))
                sc = capsule(p, (x, g["yt"]), (x + .03, g["yt"] - .26), .065, "scarf") + sc
            add("scarf", None, sc)
    # đầu
    head_layers = []
    ears_back, ears_front = [], []
    if c["ears"] != "none":
        for side in (-1, 1):
            els, co = ear(p, g, theta, side)
            (ears_front if co > 0 and c["ears"] != "leaf" else ears_back).append((f"ear_{'R' if side < 0 else 'L'}", els))
    for nm, els in ears_back:
        head_layers.append((nm, els))
    hb = hat(p, g, theta, back_part=True)
    if hb:
        head_layers.append(("hat_back", hb))
    hrx = g["rx"] * wfac(theta, .95)
    hair_b, hair_f, hair_t = hair(p, g, theta)
    if hair_b:
        head_layers.insert(0, ("hair_back", hair_b))
    if of["top"] == "hoodie" and theta < 135:
        head_layers.insert(0, ("hood", [ell(p, 0, g["hcy"] - .1, hrx * 1.1, .56, "top")]))
    hd = [head_el(p, g, hrx, "body")]
    if p.mode != "mono":
        hm = []
        if "stripes" in c["markings"]:
            for f0, lo_ in ((-19, .3), (0, .22), (19, .3), (161, .12), (180, .02), (199, .12)):
                s, co = proj(theta, f0)
                if co > .15:
                    hm.append(sline(p, hrx * s * .8, g["hcy"] + .5, hrx * s, g["hcy"] + lo_, "marking", .05 * max(.45, co)))
        if "spots" in c["markings"]:
            s, co = proj(theta, -48)
            if co > .1:
                hm.append(ell(p, hrx * s * .9, g["hcy"] + .26, .17 * max(.3, co), .17, "marking", False))
        if "mask" in c["markings"]:
            s, co = proj(theta, g["eye_phi"])
            if co > .12:
                hm.append(ell(p, hrx * s * .97, g["eye_y"], .16 * max(.3, co), .17, "marking", False))
        if hm:
            hc = f"wr{next(_CID)}"
            hd.append(f'<clipPath id="{hc}">{head_el(p, g, hrx, "body", False)}</clipPath><g clip-path="url(#{hc})">{"".join(hm)}</g>')
            hd.append(head_el(p, g, hrx, "none"))
    head_layers.append(("head", hd))
    if abs(theta) < 135:
        head_layers.append(("face", face(p, g, theta, expr)))
    if hair_f:
        head_layers.append(("hair", hair_f))
    if of["top"] == "hoodie" and theta >= 135:
        head_layers.append(("hood", [ell(p, 0, g["chin"] + .16, hrx * .72, .3, "top")]))
    if hair_t:
        head_layers.append(("hair_top", hair_t))
    for nm, els in ears_front:
        head_layers.append((nm, els))
    hf = hat(p, g, theta)
    if hf:
        head_layers.append(("hat", hf))
    tilt = pz["tilt"] if theta == 0 else 0
    neck = (0, g["chin"])
    hpx, hpy = p.X(neck[0]), p.Y(neck[1])
    body_svg = []
    for nm, piv, els in layers:
        inner = "".join(els)
        if parts:
            pv = f' data-pivot="{p.X(piv[0]):.1f},{p.Y(piv[1]):.1f}"' if piv else ""
            body_svg.append(f'<g id="{nm}" inkscape:label="{nm}"{pv}>{inner}</g>')
        else:
            body_svg.append(inner)
    hs = []
    for nm, els in head_layers:
        inner = "".join(els)
        hs.append(f'<g id="{nm}">{inner}</g>' if parts else inner)
    head_svg = (f'<g id="head_group" data-pivot="{hpx:.1f},{hpy:.1f}" transform="rotate({tilt} {hpx:.1f} {hpy:.1f})">' if parts else
                f'<g transform="rotate({tilt} {hpx:.1f} {hpy:.1f})">') + "".join(hs) + "</g>"
    pivots["head_group"] = [round(hpx, 1), round(hpy - dy * H, 1)]
    raised = []
    if not head_only:
        for co, nm, piv, els, up in limbs:
            if up:
                pv = f' data-pivot="{p.X(piv[0]):.1f},{p.Y(piv[1]):.1f}"' if parts else ""
                raised.append(f'<g id="{nm}"{pv}>' + "".join(els) + "</g>" if parts else "".join(els))
                pivots[nm] = [round(p.X(piv[0]), 1), round(p.Y(piv[1] + dy), 1)]
    svg = "".join(body_svg) + head_svg + "".join(raised)
    if dy:
        svg = f'<g transform="translate(0 {-dy * H:.1f})">{svg}</g>'
    return svg, pivots


def bbox_h(c):
    g = geo(c)
    return g["T"] + g["extra_top"]


# ---------------- hồ sơ ----------------
def sheet(c):
    g = geo(c)
    T = c["T"]
    Ht = bbox_h(c)
    W = 1280
    out = []
    y = 34
    out.append(f'<text x="40" y="{y}" font-size="26" font-weight="700" fill="#1D1D1F">{escape(c["name"])}</text>')
    sub = " · ".join(x for x in [c["role"], ", ".join(c["traits"]), f"{vn(T)} đầu"] if x)
    out.append(f'<text x="40" y="{y + 24}" font-size="13" fill="#555">{escape(sub)}</text>')
    if c["signature"]:
        out.append(f'<text x="40" y="{y + 43}" font-size="12.5" fill="#555">Chi tiết đặc trưng: {escape(c["signature"])}</text>')
    # bảng xoay
    y0 = 110
    H = 300 / Ht
    gy = y0 + 40 + Ht * H
    out.append(sec(40, y0 + 10, "BẢNG XOAY", "vạch ngang = 1 chiều cao đầu; mắt - vai - hông giữ cùng độ cao ở mọi góc"))
    x_first, step = 230, 255
    for i in range(int(math.floor(T)) + 1):
        yy = gy - i * H
        out.append(f'<line x1="90" y1="{yy:.1f}" x2="{W - 40}" y2="{yy:.1f}" stroke="#C9C3B8" stroke-width=".8" stroke-dasharray="{"none" if i == 0 else "4 4"}"/>')
        out.append(f'<text x="70" y="{yy + 4:.1f}" font-size="11" fill="#8A8276" text-anchor="end">{i}</text>')
    yy = gy - T * H
    out.append(f'<line x1="90" y1="{yy:.1f}" x2="{W - 40}" y2="{yy:.1f}" stroke="#E0218A" stroke-width=".8"/><text x="70" y="{yy + 4:.1f}" font-size="11" fill="#E0218A" text-anchor="end">{vn(T)}</text>')
    for lab, val in (("mắt", g["eye_y"]), ("vai", g["sh_y"]), ("hông", g["hip_y"])):
        yy = gy - val * H
        out.append(f'<line x1="96" y1="{yy:.1f}" x2="{W - 40}" y2="{yy:.1f}" stroke="#5B8DEF" stroke-width=".6" stroke-opacity=".7"/><text x="{W - 42}" y="{yy - 3:.1f}" font-size="10" fill="#5B8DEF" text-anchor="end">{lab}</text>')
    for i, (th, lab) in enumerate(VIEWS):
        cx = x_first + i * step
        s, _ = character(c, cx, gy, H, th)
        out.append(s)
        out.append(f'<text x="{cx}" y="{gy + 24:.0f}" font-size="12.5" font-weight="600" fill="#333" text-anchor="middle">{lab}</text>')
    # biểu cảm
    y1 = gy + 60
    ex = c["expressions"]
    out.append(sec(40, y1, "BIỂU CẢM", "lông mày + mắt + miệng đổi cùng lúc"))
    Hh = 140 / (1.08 + g["extra_top"])
    per = 6
    cellw = (W - 80) / per
    rows = math.ceil(len(ex) / per)
    for i, e in enumerate(ex):
        r_, k_ = divmod(i, per)
        cx = 40 + cellw * (k_ + .5)
        top = y1 + 30 + r_ * 175
        gy2 = top + (g["extra_top"] + 1.0) * Hh + 6 + (g["hcy"] - .5) * 0
        # đặt tâm đầu vào ô: dời gốc sao cho đỉnh đầu ở top
        oy = top + (g["extra_top"] + g["T"]) * Hh
        s, _ = character(c, cx, oy, Hh, 0, "idle", e, head_only=True)
        out.append(f'<g clip-path="url(#cl{i})">{s}</g>')
        out.append(f'<clipPath id="cl{i}"><rect x="{cx - cellw / 2 + 4:.0f}" y="{top - 4:.0f}" width="{cellw - 8:.0f}" height="152"/></clipPath>')
        out.append(f'<text x="{cx:.0f}" y="{top + 162:.0f}" font-size="12" fill="#333" text-anchor="middle">{EXPR_VI[e]}</text>')
    # dáng
    y2 = y1 + 40 + rows * 175
    ps = c["poses"]
    out.append(sec(40, y2, "DÁNG", "tay tách khỏi thân, có đường hành động"))
    Hp = 210 / Ht
    cw = (W - 80) / max(len(ps), 1)
    gy3 = y2 + 50 + Ht * Hp
    for i, po in enumerate(ps):
        cx = 40 + cw * (i + .5)
        s, _ = character(c, cx, gy3, Hp, 0, po)
        out.append(f'<line x1="{cx - cw / 2 + 12:.0f}" y1="{gy3:.1f}" x2="{cx + cw / 2 - 12:.0f}" y2="{gy3:.1f}" stroke="#C9C3B8" stroke-width=".8"/>')
        out.append(s)
        out.append(f'<text x="{cx:.0f}" y="{gy3 + 22:.0f}" font-size="12" fill="#333" text-anchor="middle">{POSE_VI[po]}</text>')
    # kiểm: bóng đen, giá trị, cỡ nhỏ, màu
    y3 = gy3 + 60
    out.append(sec(40, y3, "KIỂM", "bóng đen - đen trắng - cỡ nhỏ - bảng màu"))
    Hs = 170 / Ht
    gy4 = y3 + 40 + Ht * Hs
    s, _ = character(c, 110, gy4, Hs, 0, "idle", mode="mono")
    out.append(s)
    pz = "wave" if "wave" in ps else (ps[1] if len(ps) > 1 else "idle")
    s, _ = character(c, 230, gy4, Hs, 0, pz, mode="mono")
    out.append(s)
    out.append(f'<text x="170" y="{gy4 + 22:.0f}" font-size="11.5" fill="#555" text-anchor="middle">bóng đen: nhận ra được?</text>')
    s, _ = character(c, 350, gy4, Hs, 0, "idle", mode="gray")
    out.append(s)
    out.append(f'<text x="350" y="{gy4 + 22:.0f}" font-size="11.5" fill="#555" text-anchor="middle">đen trắng: mảng tách?</text>')
    xx = 440
    for px_ in sorted({c["min_px"], 32, 64}):
        Hx = px_ / Ht
        s, _ = character(c, xx + 20, gy4, Hx, 0, "idle")
        out.append(s)
        out.append(f'<text x="{xx + 20}" y="{gy4 + 22:.0f}" font-size="11" fill="#555" text-anchor="middle">{px_} px</text>')
        xx += max(60, px_ * c["head_w"] + 30)
    out.append(f'<text x="{(440 + xx) / 2 - 10:.0f}" y="{gy4 + 40:.0f}" font-size="11.5" fill="#555" text-anchor="middle">thử cỡ nhỏ (xem ở 100%)</text>')
    px0 = max(xx + 30, 700)
    used = [k for k in ("body", "belly", "accent", "hat", "cheek", "line", "eye") if k in c["_given_colors"] or k in ("body", "line", "eye")]
    if c["hat"] == "none" and "hat" in used and c["ears"] != "leaf":
        used.remove("hat")
    of = c["outfit"]
    for k, on in (("hair", c["hair"] != "none"), ("top", of["top"] != "none"), ("bottom", of["bottom"] != "none"), ("shoes", of["shoes"]),
                  ("scarf", of["scarf"]), ("glasses", c["glasses"] != "none"), ("marking", bool(set(c["markings"]) & {"stripes", "spots", "mask"}))):
        if on and k not in used:
            used.append(k)
    names = c.get("palette_names") or {}
    for i, k in enumerate(used):
        r_, k_ = divmod(i, 2)
        sx, sy = px0 + k_ * 270, y3 + 34 + r_ * 50
        h = c["C"][k]
        out.append(f'<rect x="{sx}" y="{sy}" width="40" height="40" rx="6" fill="{h}" stroke="#00000022"/>')
        out.append(f'<rect x="{sx + 44}" y="{sy}" width="12" height="40" rx="3" fill="{gray_hex(h)}" stroke="#00000022"/>')
        nm = names.get(k, COLOR_VI.get(k, k))
        out.append(f'<text x="{sx + 64}" y="{sy + 16}" font-size="12.5" fill="#222">{escape(nfc(nm))}</text>')
        out.append(f'<text x="{sx + 64}" y="{sy + 33}" font-size="11.5" fill="#666">{h} · sáng {round(lum(h) * 100)}%</text>')
    yend = max(gy4 + 70, y3 + 34 + math.ceil(len(used) / 2) * 50 + 20)
    out.append(f'<text x="40" y="{yend:.0f}" font-size="11" fill="#8A8276">Khung tham số dựng bằng charkit.py - dùng để chốt tỉ lệ, màu, biểu cảm, dáng; bản vẽ hoàn thiện do hoạ sĩ vẽ theo khung này. Trái/ phải theo nhân vật.</text>')
    Hsv = yend + 24
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {Hsv:.0f}" width="{W}" height="{Hsv:.0f}" font-family="Segoe UI, Arial, sans-serif">'
            f'<rect width="100%" height="100%" fill="#F6F3EE"/>' + "\n".join(out) + "</svg>")


def sec(x, y, title, note):
    return (f'<text x="{x}" y="{y:.0f}" font-size="14" font-weight="700" fill="#1D1D1F" letter-spacing="1">{title}</text>'
            f'<text x="{x + 12 + len(title) * 10.5:.0f}" y="{y:.0f}" font-size="11.5" fill="#8A8276">{escape(note)}</text>')


def check(c, r):
    g = geo(c)
    C = c["C"]
    T = c["T"]
    if not c["traits"]:
        r.i.append("chưa có traits (3 tính từ tính cách) - hình khối, dáng, biểu cảm mặc định phải nói được tính cách")
    if not c["signature"]:
        r.i.append("chưa ghi signature (chi tiết đặc trưng) - thứ còn lại khi thu nhỏ/ in một màu: tai, nón, đuôi, vết bớt…")
    main = [k for k in ("body", "belly", "accent", "hat", "cheek") if k in c["_given_colors"]]
    extra = [k for k in c["_given_colors"] if k not in DEF_COLORS]
    n = len({C[k] for k in main + extra})
    if n > 6:
        r.w.append(f"{n} màu chính - khó nhớ, tốn màu khi in/ thêu; gom về 3-5 màu")
    cr = contrast(C["line"], C["body"])
    if cr < 3:
        r.w.append(f"nét viền {C['line']} trên thân {C['body']} chỉ {vn(cr, 2)}:1 - viền chìm, bóng dáng mờ ở cỡ nhỏ (nên ≥ 3:1)")
    cr = contrast(C["eye"], C["body"])
    if cr < 3:
        r.w.append(f"mắt {C['eye']} trên mặt {C['body']} chỉ {vn(cr, 2)}:1 - biểu cảm khó đọc (nên ≥ 3:1)")
    pairs = [("body", "belly", c["belly"] or c["ears"] in ("round", "bear", "cat", "rabbit")), ("body", "accent", c["ears"] == "leaf" or c["hat"] in ("non-la", "beanie", "bow") or c["hat"] == "cap"),
             ("body", "hat", c["hat"] in ("non-la", "cap", "beanie")), ("body", "hair", c["hair"] != "none"),
             ("body", "top", c["outfit"]["top"] != "none"), ("top", "bottom", c["outfit"]["top"] != "none" and c["outfit"]["bottom"] != "none"),
             ("body", "marking", bool(set(c["markings"]) & {"stripes", "spots", "mask"}))]
    for a, b, used in pairs:
        if not used:
            continue
        cr = contrast(C[a], C[b])
        if cr < 1.2:
            r.w.append(f"{COLOR_VI[a]} {C[a]} và {COLOR_VI[b]} {C[b]} gần cùng độ sáng ({vn(cr, 2)}:1) - in đen trắng/ nhìn xa sẽ dính thành một mảng")
        elif cr < 1.45:
            r.i.append(f"{COLOR_VI[a]} và {COLOR_VI[b]} chênh sáng ít ({vn(cr, 2)}:1) - kiểm ô đen trắng trong hồ sơ")
    ha, sa = hue(C["accent"])
    hb, sb = hue(C["body"])
    if ha is not None and hb is not None and min(abs(ha - hb), 360 - abs(ha - hb)) < 25 and contrast(C["accent"], C["body"]) < 1.6:
        r.w.append("màu nhấn cùng tông và cùng độ sáng với thân - chi tiết đặc trưng không nổi; đổi tông hoặc độ sáng")
    if T < 1.8:
        r.i.append(f"{vn(T)} đầu - rất chibi: tay chân gần như chỉ là chấm, ít cử động; hợp sticker/ icon")
    if T > 5 and c["head_w"] > 1:
        r.w.append(f"đầu rộng {vn(c['head_w'])} cho nhân vật {vn(T)} đầu - mất tỉ lệ; giảm build.head_w")
    if g["arm"] < .62:
        r.i.append(f"tay dài ~{vn(g['arm'], 2)} đầu - không chạm tới đỉnh đầu: tránh dáng gãi đầu, chào kiểu quân đội, đội nón bằng tay")
    # cỡ nhỏ
    Ht = bbox_h(c)
    pxh = c["min_px"] / Ht
    eye_px = {"dot": .12, "oval": .17, "round": .17}[c["eyes"]] * pxh
    limb_px = c["limb"] * pxh
    line_px = c["line_w"] * pxh
    if eye_px < 1.5:
        r.w.append(f"ở {c['min_px']} px mắt chỉ ~{vn(eye_px)} px - mất biểu cảm; làm bản rút gọn cho cỡ nhỏ (mắt to hơn, bỏ chi tiết) hoặc tăng min_size_px")
    elif eye_px < 3:
        r.i.append(f"ở {c['min_px']} px mắt ~{vn(eye_px)} px - đọc được nhưng biểu cảm tinh tế (mày, má) sẽ mất")
    if limb_px < 2:
        r.w.append(f"ở {c['min_px']} px tay chân chỉ ~{vn(limb_px)} px - dáng khó đọc; dày tay chân (build.limb) hoặc dùng bản cỡ nhỏ")
    if line_px < .6:
        r.i.append(f"ở {c['min_px']} px nét viền ~{vn(line_px, 2)} px - sẽ mờ; bản icon nên nét dày hơn tỉ lệ")
    basic = [e for e in ("happy", "sad", "surprised", "angry") if e not in c["expressions"]]
    if basic:
        r.i.append(f"thiếu biểu cảm cơ bản: {', '.join(EXPR_VI[e] for e in basic)}")
    if c["ears"] == "rabbit" and c["hat"] in ("non-la", "cap", "beanie"):
        r.w.append("tai thỏ + nón - nón đè tai; chọn một làm chi tiết đặc trưng")
    if c["ears"] != "none" and c["hat"] == "non-la":
        r.i.append("nón lá che phần lớn tai - bóng dáng chủ yếu do nón; kiểm ô bóng đen")
    return r


def write_png(svg_path, png_path, width):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return False
    try:
        with sync_playwright() as pw:
            try:
                b = _launch_browser(pw)
            except Exception:
                b = pw.chromium.launch()
            pg = b.new_page(viewport={"width": width, "height": 800}, device_scale_factor=1)
            pg.goto(Path(svg_path).resolve().as_uri())
            pg.locator("svg").screenshot(path=str(png_path))
            b.close()
        return True
    except Exception as ex:
        print(f"THÔNG TIN không xuất được PNG ({ex.__class__.__name__}) - mở sheet.svg bằng trình duyệt")
        return False


def cmd_check(a):
    r = Rep()
    c = norm(load(a.spec), r)
    print(f"{c['name']}: {vn(c['T'])} đầu, tai {c['ears']}, nón {c['hat']}, đuôi {c['tail']}, {len(c['expressions'])} biểu cảm, {len(c['poses'])} dáng")
    check(c, r)
    return r.show()


def cmd_sheet(a):
    r = Rep()
    c = norm(load(a.spec), r)
    check(c, r)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    sv = out / "sheet.svg"
    sv.write_text(sheet(c), encoding="utf-8")
    msg = f"-> {sv}"
    if not a.no_png and write_png(sv, out / "sheet.png", 1280):
        msg += ", sheet.png"
    print(msg)
    return r.show()


def cmd_parts(a):
    r = Rep()
    c = norm(load(a.spec), r)
    out = Path(a.out)
    (out / "expr").mkdir(parents=True, exist_ok=True)
    (out / "pose").mkdir(parents=True, exist_ok=True)
    Ht = bbox_h(c)
    H = 900 / Ht
    W = int(H * max(2.6, c["head_w"] * 2.4))
    Hsv = int(Ht * H + 80)
    s, piv = character(c, W / 2, Hsv - 40, H, 0, "idle", parts=True)
    head = ('<svg xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
            f'viewBox="0 0 {W} {Hsv}" width="{W}" height="{Hsv}">')
    note = "<!-- Mỗi nhóm <g id> là một bộ phận; data-pivot = điểm xoay (px). _R/_L = phải/ trái của NHÂN VẬT. -->"
    (out / "parts.svg").write_text(head + note + s + "</svg>", encoding="utf-8")
    (out / "pivots.json").write_text(json.dumps({"canvas": [W, Hsv], "pivots": piv,
                                                 "note": "toạ độ px trong parts.svg; _R/_L theo nhân vật"}, ensure_ascii=False, indent=2), encoding="utf-8")
    n = 0
    for e in c["expressions"]:
        s, _ = character(c, W / 2, Hsv - 40, H, 0, "idle", e)
        (out / "expr" / f"{e}.svg").write_text(head.replace(' xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape"', "") + s + "</svg>", encoding="utf-8")
        n += 1
    for po in c["poses"]:
        Wp = int(W * 1.5)
        s, _ = character(c, Wp / 2, Hsv - 40, H, 0, po)
        (out / "pose" / f"{po}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {Wp} {Hsv}" width="{Wp}" height="{Hsv}">' + s + "</svg>", encoding="utf-8")
        n += 1
    print(f"-> {out}: parts.svg ({len(piv)} điểm xoay), pivots.json, {len(c['expressions'])} biểu cảm, {len(c['poses'])} dáng (SVG nền trong)")
    return r.show()


def find_blender(arg):
    import glob
    cands = [arg, os.environ.get("BLENDER"), shutil.which("blender"), shutil.which("blender.exe")]
    pats = [r"C:\Program Files\Blender Foundation\Blender*\blender.exe",
            os.path.expanduser(r"~\AppData\Local\Programs\Blender Foundation\Blender*\blender.exe"),
            r"C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe",
            "/Applications/Blender.app/Contents/MacOS/Blender", "/usr/bin/blender", "/snap/bin/blender"]
    for pt in pats:
        cands += sorted(glob.glob(pt), reverse=True)
    for cnd in cands:
        if cnd and os.path.isfile(cnd):
            return cnd
    raise SystemExit("Không tìm thấy Blender. Cài Blender (blender.org) hoặc chỉ đường dẫn: --blender PATH / biến BLENDER.")


def cmd_render3d(a):
    r = Rep()
    raw = load(a.spec)
    c = norm(dict(raw), r)
    if r.e:
        return r.show()
    out = Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    g = geo(c)
    spec = {"name": c["name"], "T": c["T"], "head_w": c["head_w"], "body_w": c["body_w"], "limb": c["limb"], "belly": c["belly"],
            "ears": c["ears"], "tail": c["tail"], "hat": c["hat"], "eyes": c["eyes"], "colors": c["C"], "geo": g,
            "hair": c["hair"], "outfit": c["outfit"], "markings": c["markings"], "glasses": c["glasses"], "face": c["face"],
            "poses": {k: POSES[k] for k in c["poses"]}, "expr": raw.get("expression_3d", "happy"),
            "material": raw.get("material_3d", "clay"), "height_m": float(raw.get("height_m", 1.0)),
            "print_mm": float(raw.get("print_height_mm", 100)), "stl": bool(a.stl),
            "turntable": int(a.turntable or 0), "preview": bool(a.preview), "background": raw.get("background_3d", "#EFE9E1")}
    tmp = out / "_char3d.json"
    tmp.write_text(json.dumps(spec, ensure_ascii=False), encoding="utf-8")
    bl = find_blender(a.blender)
    print("Blender:", bl)
    cmd = [bl, "-b", "--factory-startup", "-noaudio", "-P", str(HERE / "blender_character.py"), "--", str(tmp), str(out)]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    log = p.stdout + p.stderr
    (out / "blender.log").write_text(log, encoding="utf-8")
    try:
        tmp.unlink()
    except OSError:
        pass
    for line in log.splitlines():
        if line.startswith("[char]") or "Error" in line or "Traceback" in line:
            print(" ", line)
    if p.returncode != 0 or "Traceback" in log:
        print("Render lỗi, xem", out / "blender.log")
        return 1
    ff = shutil.which("ffmpeg")
    vs = [out / f"view_{n}.png" for n in ("front", "three_quarter", "side", "back")]
    if ff and all(v.exists() for v in vs):
        cmdm = [ff, "-y", "-loglevel", "error"]
        for v in vs:
            cmdm += ["-i", str(v)]
        subprocess.run(cmdm + ["-filter_complex", "hstack=inputs=4", "-frames:v", "1", "-update", "1", str(out / "turnaround.png")], check=False)
        print("Bảng xoay 3D:", out / "turnaround.png")
    if a.turntable:
        if ff:
            subprocess.run([ff, "-y", "-loglevel", "error", "-framerate", "12", "-i", str(out / "turn_%03d.png"), "-vf",
                            "scale=540:-1:flags=lanczos,split[a][b];[a]palettegen[p];[b][p]paletteuse", "-loop", "0", str(out / "turntable.gif")], check=False)
            print("GIF:", out / "turntable.gif")
        else:
            print("Không có ffmpeg: bỏ qua GIF (ảnh turn_###.png vẫn có)")
    return r.show()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("check"); p.add_argument("spec")
    p = sub.add_parser("sheet"); p.add_argument("spec"); p.add_argument("--out", default="out"); p.add_argument("--no-png", action="store_true")
    p = sub.add_parser("parts"); p.add_argument("spec"); p.add_argument("--out", default="out")
    p = sub.add_parser("render3d"); p.add_argument("spec"); p.add_argument("--out", default="out3d"); p.add_argument("--blender")
    p.add_argument("--turntable", type=int, default=0); p.add_argument("--stl", action="store_true"); p.add_argument("--preview", action="store_true")
    a = ap.parse_args()
    return {"check": cmd_check, "sheet": cmd_sheet, "parts": cmd_parts, "render3d": cmd_render3d}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
