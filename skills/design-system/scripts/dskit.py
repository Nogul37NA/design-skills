"""dskit.py - công cụ cho hệ thống thiết kế (design system): token, thang, kiểm kê mức dùng.
Chỉ thư viện chuẩn Python.

  py dskit.py ramp "#1F5E3F" [--name green]         # thang màu 50-900 (OKLCH) từ một màu gốc, kèm tương phản với trắng/ đen
  py dskit.py scale --base 16 --ratio 1.25 [--up 6 --down 2]   # thang cỡ chữ theo tỉ lệ, kèm giãn dòng gợi ý
  py dskit.py lint tokens.json                      # tham chiếu hỏng/ vòng, đặt tên, giá trị trùng, tầng ngữ nghĩa viết cứng,
                                                    # thang khoảng cách, cặp tương phản ($pairs) ở sáng và tối
  py dskit.py build tokens.json --out dist [--prefix lt]
        # -> tokens.css (biến CSS + chế độ tối), tokens.scss, tokens.flat.json, tokens.js, tokens.html (trang tài liệu)
  py dskit.py audit src/ --tokens tokens.json [--prefix lt]
        # quét CSS/HTML/JSX: màu và số đo viết cứng, token gần nhất, var() không tồn tại, tỉ lệ dùng token

Định dạng token: kiểu DTCG - nhóm lồng nhau, lá có "$value" (và "$type", "$description");
tham chiếu "{color.green.700}"; giá trị chế độ tối đặt ở "$dark" (mở rộng riêng của công cụ này).
Mã thoát: 1 nếu có LỖI.
"""
import argparse
import html
import json
import math
import pathlib
import re
import sys

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

esc = html.escape
REF = re.compile(r"\{([^{}]+)\}")
HEX = re.compile(r"#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})\b")


def vn(x, d=2):
    s = f"{x:,.{d}f}".replace(",", "§").replace(".", ",").replace("§", ".")
    if d and "," in s:
        s = s.rstrip("0").rstrip(",")
    return s


class Rep:
    def __init__(self):
        self.e, self.w, self.i = [], [], []

    def done(self, ok="Không phát hiện lỗi."):
        seen = set()
        for tag, arr in (("THÔNG TIN", self.i), ("CẢNH BÁO", self.w), ("LỖI", self.e)):
            for m in arr:
                if (tag, m) not in seen:
                    seen.add((tag, m))
                    print(f"{tag} {m}")
        if not self.e and not self.w and ok:
            print(ok)
        return 1 if self.e else 0


# ---------- màu ----------
def hex_rgb(h):
    h = h.strip().lstrip("#")
    if len(h) in (3, 4):
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rgb_hex(rgb):
    return "#" + "".join(f"{max(0, min(255, round(v))):02X}" for v in rgb)


def lin(v):
    v /= 255
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def unlin(v):
    v = v * 12.92 if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055
    return v * 255


def lum(rgb):
    r, g, b = (lin(v) for v in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = lum(a), lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def rgb_oklch(rgb):
    r, g, b = (lin(v) for v in rgb)
    l = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    L = 0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s
    A = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s
    B = 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s
    return L, math.hypot(A, B), math.degrees(math.atan2(B, A)) % 360


def oklch_rgb(L, C, H):
    A, B = C * math.cos(math.radians(H)), C * math.sin(math.radians(H))
    l = (L + 0.3963377774 * A + 0.2158037573 * B) ** 3
    m = (L - 0.1055613458 * A - 0.0638541728 * B) ** 3
    s = (L - 0.0894841775 * A - 1.2914855480 * B) ** 3
    r = 4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s
    g = -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s
    b = -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s
    return r, g, b


def oklch_hex(L, C, H):
    """Giảm sắc độ tới khi nằm trong sRGB."""
    for _ in range(40):
        r, g, b = oklch_rgb(L, C, H)
        if all(-0.0005 <= v <= 1.0005 for v in (r, g, b)):
            break
        C *= 0.94
    return rgb_hex(tuple(unlin(max(0, min(1, v))) for v in (r, g, b)))


STEPS = [(50, 0.975, 0.18), (100, 0.94, 0.32), (200, 0.88, 0.55), (300, 0.80, 0.8), (400, 0.71, 0.95),
         (500, 0.62, 1.0), (600, 0.53, 1.0), (700, 0.44, 0.92), (800, 0.35, 0.8), (900, 0.27, 0.65)]


def make_ramp(hexv):
    L, C, H = rgb_oklch(hex_rgb(hexv))
    cmax = max(C, 0.02)
    near = min(STEPS, key=lambda s: abs(s[1] - L))[0]
    out = []
    for step, l, k in STEPS:
        kk = [x for x in STEPS if x[0] == near][0][2]
        out.append((step, hexv.upper() if step == near else oklch_hex(l, cmax * k / kk if kk else cmax, H)))
    return out, near


def cmd_ramp(a):
    if not re.fullmatch(r"#?[0-9a-fA-F]{6}", a.color):
        print("LỖI Màu phải dạng #RRGGBB")
        return 1
    hexv = "#" + a.color.lstrip("#")
    ramp, near = make_ramp(hexv)
    print(f"Thang màu '{a.name}' từ {hexv.upper()} (màu gốc đặt ở bậc {near}); TP = tương phản")
    print(f"{'bậc':>5}  {'mã':8} {'TP với trắng':>13} {'TP với đen':>11}  dùng cho chữ")
    tok = {}
    for step, hx in ramp:
        cw, cb = contrast(hex_rgb(hx), (255, 255, 255)), contrast(hex_rgb(hx), (0, 0, 0))
        use = "chữ trên nền trắng" if cw >= 4.5 else ("chữ đen đặt lên" if cb >= 4.5 else "-")
        print(f"{step:>5}  {hx:8} {vn(cw):>12}:1 {vn(cb):>10}:1  {use}")
        tok[str(step)] = {"$value": hx}
    print(json.dumps({"color": {a.name: {"$type": "color", **tok}}}, ensure_ascii=False))
    print("THÔNG TIN Thang sinh bằng công thức là điểm xuất phát - xem bằng mắt và chỉnh tay các bậc đầu/ cuối.")
    return 0


def cmd_scale(a):
    if a.ratio <= 1 or a.base <= 0:
        print("LỖI base > 0 và ratio > 1")
        return 1
    print(f"Thang chữ: gốc {vn(a.base)} px, tỉ lệ {vn(a.ratio, 3)}")
    print(f"{'bậc':>4} {'chính xác':>10} {'làm tròn':>9} {'rem':>7} {'giãn dòng':>10}")
    seen = set()
    for i in range(-a.down, a.up + 1):
        px = a.base * a.ratio ** i
        rd = round(px) if px < 24 else round(px / 2) * 2
        lh = 1.6 if rd <= 14 else 1.5 if rd <= 20 else 1.35 if rd <= 28 else 1.25 if rd <= 40 else 1.15
        lhpx = round(rd * lh / 4) * 4
        note = "  (trùng bậc trước)" if rd in seen else ""
        seen.add(rd)
        print(f"{i:>4} {vn(px):>10} {rd:>9} {vn(rd / 16, 3):>7} {lhpx:>6} px{note}")
    print("THÔNG TIN Giãn dòng làm tròn về bội số 4; chữ Việt nhiều dấu chồng nên không dưới 1,15 cho tiêu đề và 1,5 cho thân bài.")
    return 0


# ---------- token ----------
def flatten(node, path=(), typ=None, out=None, bad=None):
    out = {} if out is None else out
    bad = [] if bad is None else bad
    if not isinstance(node, dict):
        bad.append(".".join(path))
        return out, bad
    typ = node.get("$type", typ)
    if "$value" in node:
        out[".".join(path)] = {"value": node["$value"], "dark": node.get("$dark"), "type": typ, "desc": node.get("$description", "")}
        return out, bad
    for k, v in node.items():
        if k.startswith("$"):
            continue
        flatten(v, path + (k,), typ, out, bad)
    return out, bad


def resolve(name, toks, mode, stack=()):
    """Trả (giá trị, lỗi). mode = 'value' | 'dark'."""
    if name not in toks:
        return None, f"tham chiếu tới token không tồn tại: {{{name}}}"
    if name in stack:
        return None, "tham chiếu vòng: " + " -> ".join(stack + (name,))
    t = toks[name]
    raw = t["dark"] if mode == "dark" and t["dark"] is not None else t["value"]
    if not isinstance(raw, str):
        return raw, None
    err = []

    def sub(m):
        v, e = resolve(m.group(1).strip(), toks, mode, stack + (name,))
        if e:
            err.append(e)
            return m.group(0)
        return str(v)
    val = REF.sub(sub, raw)
    return val, (err[0] if err else None)


def load_tokens(path, r):
    try:
        data = json.loads(pathlib.Path(path).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as ex:
        r.e.append(f"Không đọc được {path}: {ex}")
        return None, None
    toks, bad = flatten(data)
    for b in bad:
        r.e.append(f"{b}: phải là nhóm hoặc token có $value")
    return data, toks


def px_num(v):
    m = re.fullmatch(r"(-?\d+(?:\.\d+)?)(px|rem)?", str(v).strip())
    if not m:
        return None
    return float(m.group(1)) * (16 if m.group(2) == "rem" else 1)


def cmd_lint(a, quiet=False):
    r = Rep()
    data, toks = load_tokens(a.tokens, r)
    if toks is None:
        return r.done()
    if not toks:
        r.e.append("Không có token nào (lá phải có $value)")
        return r.done()
    res = {}
    for name, t in toks.items():
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*(?:\.[a-z0-9]+(?:-[a-z0-9]+)*)*", name):
            r.w.append(f"{name}: tên nên là chữ thường, số, gạch ngang, phân cấp bằng dấu chấm")
        if not t["type"]:
            r.w.append(f"{name}: thiếu $type (color, dimension, fontFamily, fontWeight, number, duration, shadow…)")
        for mode in ("value", "dark"):
            if mode == "dark" and t["dark"] is None:
                continue
            v, e = resolve(name, toks, mode)
            if e:
                r.e.append(f"{name}{' ($dark)' if mode == 'dark' else ''}: {e}")
            res[(name, mode)] = v
        v = res.get((name, "value"))
        if t["type"] == "color" and isinstance(v, str) and not REF.search(v):
            if not (HEX.fullmatch(v) or re.match(r"(rgb|hsl|oklch|color)\(", v) or v in ("transparent", "currentColor")):
                r.e.append(f"{name}: '{v}' không phải màu hợp lệ")
        if t["type"] == "dimension" and px_num(v) is None and not REF.search(str(v)):
            r.e.append(f"{name}: '{v}' không phải kích thước (px hoặc rem)")
    groups = {n.split(".")[0] for n in toks}
    # tầng: token không tham chiếu = gốc (primitive)
    prim = {n: t for n, t in toks.items() if not (isinstance(t["value"], str) and REF.search(t["value"]))}
    alias = {n: t for n, t in toks.items() if n not in prim}
    by_val = {}
    for n, t in prim.items():
        if t["type"] == "color" and isinstance(t["value"], str) and HEX.fullmatch(t["value"]):
            by_val.setdefault(rgb_hex(hex_rgb(t["value"])), []).append(n)
    for v, names in by_val.items():
        if len(names) > 1:
            r.w.append(f"Cùng giá trị {v} ở {len(names)} token gốc: {', '.join(names)} - giữ một, cái còn lại tham chiếu")
    cols = sorted(by_val.items())
    for i, (va, na) in enumerate(cols):
        for vb, nb in cols[i + 1:]:
            d = sum((x - y) ** 2 for x, y in zip(hex_rgb(va), hex_rgb(vb))) ** 0.5
            if 0 < d < 6:
                r.w.append(f"Hai màu gần như trùng: {na[0]} {va} và {nb[0]} {vb} - gộp lại")
    if alias:
        sem_groups = {n.split(".")[0] + "." + n.split(".")[1] for n in alias if n.count(".") >= 1}
        for n, t in prim.items():
            parts = n.split(".")
            if len(parts) >= 2 and parts[0] + "." + parts[1] in sem_groups and t["type"] == "color":
                r.w.append(f"{n}: token ngữ nghĩa viết cứng {t['value']} - nên tham chiếu token gốc ({{color.…}})")
        dark_any = any(t["dark"] is not None for t in toks.values())
        if dark_any:
            for n, t in prim.items():
                if t["dark"] is not None and n.split(".")[0] == "color" and len(n.split(".")) == 3 and n.split(".")[2].isdigit():
                    r.w.append(f"{n}: token gốc không nên có $dark - đổi theo chế độ ở tầng ngữ nghĩa")
    else:
        r.i.append("Chưa có tầng ngữ nghĩa (token tham chiếu token gốc, ví dụ color.text.primary = {color.gray.900}) - khó đổi chủ đề")
    # thang khoảng cách
    sp = sorted({px_num(res.get((n, "value"))) for n in toks if n.split(".")[0] in ("space", "spacing") and px_num(res.get((n, "value"))) is not None})
    if sp:
        off = [v for v in sp if v % 4 and v not in (1, 2, 6)]
        if off:
            r.w.append(f"Thang khoảng cách có giá trị không theo bội số 4: {', '.join(vn(v) for v in off)} px")
        if len(sp) > 12:
            r.i.append(f"Thang khoảng cách {len(sp)} bậc - 8-10 bậc thường đủ")
    fs = sorted({px_num(res.get((n, "value"))) for n in toks if re.match(r"(font|text|type)\.?(size)", n.replace("-", "")) and px_num(res.get((n, "value"))) is not None})
    if fs:
        if fs[0] < 12:
            r.w.append(f"Cỡ chữ nhỏ nhất {vn(fs[0])} px < 12 px")
        if len(fs) > 9:
            r.i.append(f"Thang chữ {len(fs)} cỡ - 6-8 cỡ thường đủ")
        close = [(x, y) for x, y in zip(fs, fs[1:]) if y / x < 1.08]
        for x, y in close:
            r.w.append(f"Hai cỡ chữ quá gần nhau: {vn(x)} và {vn(y)} px - mắt khó phân biệt thứ bậc")
    # cặp tương phản
    pairs = data.get("$pairs", [])
    if not pairs and any(t["type"] == "color" for t in toks.values()):
        r.i.append('Chưa khai $pairs (cặp chữ/ nền cần kiểm tương phản), ví dụ ["color.text.primary", "color.bg.page", 4.5]')
    checked = 0
    for p in pairs:
        if not (isinstance(p, list) and len(p) >= 2):
            r.e.append(f"$pairs: mỗi cặp là [chữ, nền, mức] - sai: {p}")
            continue
        fg, bg, need = p[0], p[1], float(p[2]) if len(p) > 2 else 4.5
        for mode, lab in (("value", "sáng"), ("dark", "tối")):
            if mode == "dark" and not any(t["dark"] is not None for t in toks.values()):
                continue
            vf, ef = resolve(fg, toks, mode)
            vb, eb = resolve(bg, toks, mode)
            if ef or eb:
                r.e.append(f"$pairs: {ef or eb}")
                break
            if not (isinstance(vf, str) and isinstance(vb, str) and HEX.fullmatch(vf) and HEX.fullmatch(vb)):
                r.i.append(f"$pairs: {fg} / {bg} không phải mã hex - không tính được tương phản")
                break
            c = contrast(hex_rgb(vf), hex_rgb(vb))
            checked += 1
            if c < need:
                r.e.append(f"Tương phản {fg} trên {bg} (chế độ {lab}): {vn(c)}:1 < {vn(need)}:1 ({vf} trên {vb})")
    if any(t["dark"] is not None for t in toks.values()):
        miss = [n for n, t in alias.items() if t["type"] == "color" and t["dark"] is None and n.split(".")[1] in ("text", "bg", "background", "border", "surface")]
        if miss:
            r.w.append(f"{len(miss)} token màu ngữ nghĩa chưa có $dark: {', '.join(miss[:6])}{'…' if len(miss) > 6 else ''}")
    nodesc = [n for n, t in alias.items() if not t["desc"]]
    if alias and len(nodesc) > len(alias) / 2:
        r.i.append(f"{len(nodesc)}/{len(alias)} token ngữ nghĩa chưa có $description (dùng khi nào)")
    if not quiet:
        print(f"{len(toks)} token ({len(prim)} gốc, {len(alias)} tham chiếu) trong {len(groups)} nhóm: {', '.join(sorted(groups))}; "
              f"{checked} phép kiểm tương phản")
    a._toks, a._res, a._rep = toks, res, r
    return r.done("Token hợp lệ.") if not quiet else (1 if r.e else 0)


def var_name(name, prefix):
    return "--" + (prefix + "-" if prefix else "") + name.replace(".", "-")


def css_value(raw, prefix):
    """Giữ tham chiếu dưới dạng var() để chuỗi phụ thuộc còn nguyên trong CSS."""
    if isinstance(raw, str):
        return REF.sub(lambda m: f"var({var_name(m.group(1).strip(), prefix)})", raw)
    return str(raw)


def cmd_build(a):
    rc = cmd_lint(a, quiet=True)
    r, toks, res = a._rep if hasattr(a, "_rep") else Rep(), getattr(a, "_toks", None), getattr(a, "_res", None)
    if rc or not toks:
        print("Không dựng vì token còn LỖI:")
        return r.done()
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    pre = a.prefix
    light = [f"  {var_name(n, pre)}: {css_value(t['value'], pre)};" for n, t in toks.items()]
    dark = [f"  {var_name(n, pre)}: {css_value(t['dark'], pre)};" for n, t in toks.items() if t["dark"] is not None]
    css = "/* Sinh tự động bằng dskit.py build - không sửa tay, sửa tokens.json */\n:root {\n" + "\n".join(light) + "\n}\n"
    if dark:
        d = "\n".join(dark)
        css += ("\n@media (prefers-color-scheme: dark) {\n  :root:not([data-theme=\"light\"]) {\n" + d.replace("  --", "    --") + "\n  }\n}\n"
                "\n[data-theme=\"dark\"] {\n" + d + "\n}\n")
    (out / "tokens.css").write_text(css, encoding="utf-8")
    scss = "// Sinh tự động bằng dskit.py build\n" + "\n".join(
        f"${(pre + '-' if pre else '') + n.replace('.', '-')}: var({var_name(n, pre)});" for n in toks) + "\n"
    (out / "tokens.scss").write_text(scss, encoding="utf-8")
    flat = {n: {"value": res[(n, "value")], **({"dark": res[(n, "dark")]} if (n, "dark") in res else {}), "type": t["type"],
                "var": var_name(n, pre)} for n, t in toks.items()}
    (out / "tokens.flat.json").write_text(json.dumps(flat, ensure_ascii=False, indent=2), encoding="utf-8")
    js = "// Sinh tự động bằng dskit.py build\nexport const tokens = " + json.dumps(
        {n: f"var({var_name(n, pre)})" for n in toks}, ensure_ascii=False, indent=2) + ";\n"
    (out / "tokens.js").write_text(js, encoding="utf-8")
    # trang tài liệu
    by = {}
    for n, t in toks.items():
        by.setdefault(n.split(".")[0], []).append(n)
    sec = ""
    for g in by:
        rows = ""
        for n in by[g]:
            t, v = toks[n], res[(n, "value")]
            dv = res.get((n, "dark"))
            ref = t["value"] if isinstance(t["value"], str) and REF.search(t["value"]) else ""
            if t["type"] == "color":
                demo = f"<i class='sw' style='background:{esc(str(v))}'></i>" + (f"<i class='sw' style='background:{esc(str(dv))}'></i>" if dv else "")
            elif t["type"] == "dimension" and px_num(v) is not None and g in ("space", "spacing", "size"):
                demo = f"<i class='bar' style='width:{min(px_num(v), 320)}px'></i>"
            elif t["type"] == "dimension" and "radius" in n:
                demo = f"<i class='rad' style='border-radius:{esc(str(v))}'></i>"
            elif t["type"] == "dimension" and px_num(v) is not None and "size" in n:
                demo = f"<span style='font-size:{min(px_num(v), 56)}px;line-height:1.1'>Lộc Trà</span>"
            elif t["type"] == "shadow":
                demo = f"<i class='rad' style='box-shadow:{esc(str(v))};border:0'></i>"
            elif t["type"] == "fontFamily":
                demo = f"<span style='font-family:{esc(str(v))};font-size:18px'>Hệ thống thiết kế Ấ Ỗ Ự</span>"
            else:
                demo = ""
            rows += (f"<tr><td><code>{esc(n)}</code><br><span class='m'>{esc(var_name(n, pre))}</span></td><td>{demo}</td>"
                     f"<td><code>{esc(str(v))}</code>" + (f"<br><span class='m'>tối: {esc(str(dv))}</span>" if dv else "")
                     + (f"<br><span class='m'>= {esc(ref)}</span>" if ref else "") + f"</td><td>{esc(t['desc'])}</td></tr>")
        sec += f"<h2>{esc(g)}</h2><table><tr><th>Token</th><th>Mẫu</th><th>Giá trị</th><th>Dùng khi</th></tr>{rows}</table>"
    title = esc(str(json.loads(pathlib.Path(a.tokens).read_text(encoding="utf-8-sig")).get("$name", "Design tokens")))
    page = f"""<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>{title}</title><style>
body{{margin:0 auto;max-width:1040px;padding:40px 32px;font:15px/1.5 'Segoe UI',Arial,sans-serif;color:#1F2328}}
h1{{font-size:28px;margin:0 0 4px}}h2{{font-size:18px;margin:36px 0 8px;text-transform:capitalize}}.m{{color:#5B6470;font-size:12px}}
table{{border-collapse:collapse;width:100%}}th,td{{text-align:left;padding:8px 10px;border-bottom:1px solid #E3E6EA;vertical-align:middle}}
th{{font-size:11px;text-transform:uppercase;letter-spacing:.05em;color:#5B6470}}code{{font:13px Consolas,monospace}}
.sw{{display:inline-block;width:40px;height:28px;border-radius:6px;border:1px solid #D0D5DD;margin-right:4px}}
.bar{{display:block;height:12px;background:#4B6BFB;border-radius:2px}}.rad{{display:inline-block;width:48px;height:32px;border:2px solid #4B6BFB;background:#fff}}
</style></head><body><h1>{title}</h1><p class="m">{len(toks)} token · sinh từ {esc(pathlib.Path(a.tokens).name)} · mẫu màu thứ hai là chế độ tối</p>{sec}</body></html>"""
    (out / "tokens.html").write_text(page, encoding="utf-8")
    print(f"{len(toks)} token -> {out}: tokens.css ({len(dark)} giá trị chế độ tối), tokens.scss, tokens.flat.json, tokens.js, tokens.html")
    return r.done("")


# ---------- audit ----------
EXT = (".css", ".scss", ".less", ".html", ".htm", ".jsx", ".tsx", ".vue", ".svelte")
SPACE_PROP = re.compile(r"(?<![\w-])(margin|padding|gap|row-gap|column-gap|font-size|border-radius|top|left|right|bottom|inset)(?:-[a-z]+)*\s*:\s*([^;{}]+)")


def cmd_audit(a):
    r = Rep()
    data, toks = load_tokens(a.tokens, r)
    if toks is None:
        return r.done()
    res = {n: resolve(n, toks, "value")[0] for n in toks}
    pre = a.prefix
    colors = {}
    for n, v in res.items():
        if toks[n]["type"] == "color" and isinstance(v, str) and HEX.fullmatch(v):
            colors.setdefault(rgb_hex(hex_rgb(v)), []).append(n)
    dims = {}
    for n, v in res.items():
        if toks[n]["type"] == "dimension" and px_num(v) is not None:
            dims.setdefault((n.split(".")[0], px_num(v)), n)
    known = {var_name(n, pre) for n in toks}
    root = pathlib.Path(a.src)
    files = [root] if root.is_file() else [f for f in sorted(root.rglob("*")) if f.suffix.lower() in EXT
                                           and not any(p in f.parts for p in ("node_modules", "dist", "build", ".git"))
                                           and not f.name.startswith("tokens.")]
    if not files:
        r.e.append(f"Không thấy tệp nguồn trong {root} ({', '.join(EXT)})")
        return r.done()
    hard_col, hard_dim, unknown, n_var = {}, {}, {}, 0
    for f in files:
        rel = f.name if root.is_file() else f.relative_to(root).as_posix()
        txt = f.read_text(encoding="utf-8", errors="replace")
        txt = re.sub(r"/\*.*?\*/", lambda m: "\n" * m.group(0).count("\n"), txt, flags=re.S)
        for ln, line in enumerate(txt.split("\n"), 1):
            if re.match(r"\s*--[\w-]+\s*:", line):
                continue                                   # dòng định nghĩa biến
            for m in re.finditer(r"var\(\s*(--[\w-]+)", line):
                n_var += 1
                if m.group(1) not in known and (not pre or m.group(1).startswith("--" + pre + "-")):
                    unknown.setdefault(m.group(1), []).append(f"{rel}:{ln}")
            for m in HEX.finditer(line):
                if re.search(r"(href|url|id)\s*[=(]\s*[\"']?[^\"' ]*$", line[:m.start()]) or len(m.group(0)) in (5, 9):
                    continue
                hard_col.setdefault(rgb_hex(hex_rgb(m.group(0))), []).append(f"{rel}:{ln}")
            for m in SPACE_PROP.finditer(line):
                kind = "font" if m.group(1) == "font-size" else "radius" if m.group(1) == "border-radius" else "space"
                for num in re.finditer(r"(?<![\w.#-])(\d+(?:\.\d+)?)px", m.group(2).split("var(")[0] if "var(" in m.group(2) and m.group(2).strip().startswith("var(") else m.group(2)):
                    v = float(num.group(1))
                    if v > 1:
                        hard_dim.setdefault((kind, v), []).append(f"{rel}:{ln}")
    n_hard = sum(len(v) for v in hard_col.values()) + sum(len(v) for v in hard_dim.values())
    for c, locs in sorted(hard_col.items(), key=lambda kv: -len(kv[1])):
        if c in colors:
            sem = [n for n in colors[c] if isinstance(toks[n]["value"], str) and REF.search(toks[n]["value"])] or colors[c]
            r.w.append(f"Màu viết cứng {c} x{len(locs)} ({locs[0]}) - đã có token: " + " hoặc ".join(f"var({var_name(n, pre)})" for n in sem[:3]) + (" (chọn theo vai trò)" if len(sem) > 1 else ""))
        elif colors:
            best = min(colors, key=lambda k: sum((x - y) ** 2 for x, y in zip(hex_rgb(k), hex_rgb(c))))
            d = sum((x - y) ** 2 for x, y in zip(hex_rgb(best), hex_rgb(c))) ** 0.5
            tip = f"gần nhất {colors[best][0]} {best} (lệch {vn(d, 0)})" if d < 40 else "không có token nào gần - màu mới hay lỗi?"
            r.w.append(f"Màu viết cứng {c} x{len(locs)} ({locs[0]}) - không khớp token; {tip}")
    grp = {"space": ("space", "spacing"), "font": ("font", "text", "type"), "radius": ("radius", "border")}
    lab = {"space": "Khoảng cách", "font": "Cỡ chữ", "radius": "Bo góc"}
    for (kind, v), locs in sorted(hard_dim.items(), key=lambda kv: -len(kv[1])):
        hit = next((dims[(g, v)] for g in grp[kind] if (g, v) in dims), None)
        if hit:
            r.i.append(f"{lab[kind]} {vn(v)} px viết cứng x{len(locs)} ({locs[0]}) - có token: var({var_name(hit, pre)})")
        else:
            cand = sorted((abs(dv - v), n) for (g, dv), n in dims.items() if g in grp[kind])
            tip = f"gần nhất {cand[0][1]}" if cand else "chưa có thang token cho loại này"
            r.w.append(f"{lab[kind]} {vn(v)} px x{len(locs)} ({locs[0]}) không nằm trong thang token; {tip}")
    for v, locs in unknown.items():
        r.e.append(f"var({v}) x{len(locs)} ({locs[0]}) - token không tồn tại (gõ sai hoặc đã bị xoá)")
    used = set()
    for f in files:
        used.update(re.findall(r"var\(\s*(--[\w-]+)", f.read_text(encoding="utf-8", errors="replace")))
    refd = set()
    for t in toks.values():
        for field in (t["value"], t["dark"]):
            if isinstance(field, str):
                refd.update(var_name(x.strip(), pre) for x in REF.findall(field))
    unused = sorted(k for k in known if k not in used and k not in refd)
    if unused and len(files) >= 3:
        r.i.append(f"{len(unused)}/{len(known)} token chưa được dùng trong {len(files)} tệp đã quét (ví dụ {', '.join(unused[:4])}) - có thể dùng ở nơi khác")
    tot = n_var + n_hard
    rate = 100 * n_var / tot if tot else 0
    print(f"{len(files)} tệp: {n_var} lần dùng var(), {n_hard} giá trị viết cứng ({len(hard_col)} màu, {len(hard_dim)} số đo khác nhau) "
          f"-> tỉ lệ dùng token {vn(rate, 0)}%")
    return r.done("Không có giá trị viết cứng.")


def main():
    ap = argparse.ArgumentParser(description="Công cụ hệ thống thiết kế")
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("ramp")
    p.add_argument("color")
    p.add_argument("--name", default="brand")
    p.set_defaults(fn=cmd_ramp)
    p = sp.add_parser("scale")
    p.add_argument("--base", type=float, default=16)
    p.add_argument("--ratio", type=float, default=1.25)
    p.add_argument("--up", type=int, default=6)
    p.add_argument("--down", type=int, default=2)
    p.set_defaults(fn=cmd_scale)
    p = sp.add_parser("lint")
    p.add_argument("tokens")
    p.set_defaults(fn=cmd_lint)
    p = sp.add_parser("build")
    p.add_argument("tokens")
    p.add_argument("--out", default="dist")
    p.add_argument("--prefix", default="")
    p.set_defaults(fn=cmd_build)
    p = sp.add_parser("audit")
    p.add_argument("src")
    p.add_argument("--tokens", required=True)
    p.add_argument("--prefix", default="")
    p.set_defaults(fn=cmd_audit)
    a = ap.parse_args()
    sys.exit(a.fn(a))


if __name__ == "__main__":
    main()
