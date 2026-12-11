"""boothkit.py - mặt bằng, mặt đứng và thông số in cho gian hàng triển lãm/ hội chợ.
Chỉ thư viện chuẩn Python; xuất SVG đúng tỉ lệ (1 m = 100 đơn vị).

  py boothkit.py check booth.json
  py boothkit.py build booth.json --out out
        # -> floor-plan.svg (mặt bằng), elevation-<vách>.svg (mặt đứng từng vách + đồ hoạ), iso.svg (phối cảnh trục đo),
        #    graphics-spec.csv (kích thước in, độ phân giải cần, số điểm ảnh từng tấm)
  py boothkit.py ppi --width 3.0 --height 2.5 --view 1.5 [--scale 10]
        # độ phân giải cần cho một tấm in khổ lớn theo khoảng cách xem

Toạ độ (mét): x từ trái sang phải khi đứng ở lối đi nhìn vào; y từ vách sau ra lối đi; cao độ tính từ sàn.
Số liệu sức chứa, nhân sự, cỡ chữ là quy tắc kinh nghiệm - quy định của ban tổ chức và nhà thầu mới là căn cứ cuối.
Mã thoát: 1 nếu có LỖI.
"""
import argparse
import csv
import html
import json
import math
import pathlib
import sys

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

esc = html.escape
S = 100                       # đơn vị SVG cho 1 m
OPEN = {"row": ["front"], "corner": ["front", "right"], "peninsula": ["front", "left", "right"], "island": ["front", "left", "right", "back"]}
TYPE_VI = {"row": "gian trong dãy (1 mặt mở)", "corner": "gian góc (2 mặt mở)", "peninsula": "gian bán đảo (3 mặt mở)", "island": "gian đảo (4 mặt mở)"}
EDGE_VI = {"front": "mép trước", "left": "mép trái", "right": "mép phải", "back": "mép sau"}
WALL_VI = {"back": "vách sau", "left": "vách trái", "right": "vách phải", "front": "mặt trước"}
KIND_COL = {"counter": "#C9A24B", "table": "#D9C7A3", "chair": "#B9B4A7", "display": "#8FB8A0", "screen": "#3B4A54", "storage": "#9A9A9A",
            "plant": "#6FA36B", "podium": "#C98F6B", "shelf": "#A8B7C4"}
KIND_VI = {"counter": "quầy", "table": "bàn", "chair": "ghế", "display": "kệ trưng bày", "screen": "màn hình", "storage": "kho", "plant": "cây",
           "podium": "bục", "shelf": "kệ"}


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


def need_ppi(view_m):
    """Mắt thường phân giải ~1 phút cung: ppi cần ~ 87 / khoảng cách (m); kẹp 30-150."""
    return max(30, min(150, 87.3 / max(view_m, 0.3)))


def cmd_ppi(a):
    ppi = need_ppi(a.view)
    wpx, hpx = a.width / 0.0254 * ppi, a.height / 0.0254 * ppi
    print(f"Tấm {vn(a.width)} x {vn(a.height)} m, xem từ {vn(a.view)} m: cần khoảng {vn(ppi, 0)} ppi ở cỡ thật")
    print(f"  = {vn(wpx, 0)} x {vn(hpx, 0)} điểm ảnh ({vn(wpx * hpx / 1e6, 0)} triệu điểm ảnh)")
    print(f"  dựng tệp tỉ lệ 1:{a.scale}: {vn(a.width * 1000 / a.scale, 0)} x {vn(a.height * 1000 / a.scale, 0)} mm ở {vn(ppi * a.scale, 0)} ppi")
    print("THÔNG TIN Chữ, logo, hình phẳng nên là vector (không phụ thuộc độ phân giải); con số trên áp cho ảnh điểm. Hỏi nhà in ppi tối thiểu của máy.")
    return 0


# ---------- đọc và soát ----------
def rect(it):
    w, d = (it["d"], it["w"]) if it.get("rot") in (90, 270) else (it["w"], it["d"])
    return it["x"], it["y"], it["x"] + w, it["y"] + d


def load(path, r):
    try:
        b = json.loads(pathlib.Path(path).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as ex:
        r.e.append(f"Không đọc được {path}: {ex}")
        return None
    for k in ("width", "depth"):
        if not isinstance(b.get(k), (int, float)) or b[k] <= 0:
            r.e.append(f"{k} phải là số mét > 0")
    if b.get("type", "row") not in OPEN:
        r.e.append("type phải là row, corner, peninsula hoặc island")
    if r.e:
        return None
    b.setdefault("type", "row")
    b.setdefault("height", 2.5)
    b["open"] = b.get("open") or OPEN[b["type"]]
    b["walls"] = [w for w in ("back", "left", "right") if w not in b["open"]]
    b.setdefault("items", [])
    b.setdefault("graphics", [])
    for i, it in enumerate(b["items"]):
        for k in ("x", "y", "w", "d"):
            if not isinstance(it.get(k), (int, float)):
                r.e.append(f"Vật dụng thứ {i + 1} ({it.get('name', '?')}): thiếu {k}")
        it.setdefault("h", 1.0)
        it.setdefault("kind", "display")
        it.setdefault("name", KIND_VI.get(it["kind"], it["kind"]))
    for i, g in enumerate(b["graphics"]):
        for k in ("x", "y", "w", "h"):
            if not isinstance(g.get(k), (int, float)):
                r.e.append(f"Đồ hoạ thứ {i + 1} ({g.get('name', '?')}): thiếu {k}")
        g.setdefault("name", f"Đồ hoạ {i + 1}")
        g.setdefault("kind", "image")
    return None if r.e else b


def wall_len(b, wall):
    return b["width"] if wall == "back" else b["depth"]


def lint(b, r):
    W, D, H = b["width"], b["depth"], b["height"]
    area = W * D
    mx = b.get("max_height")
    if mx and H > mx:
        r.e.append(f"Vách cao {vn(H)} m vượt giới hạn {vn(mx)} m của ban tổ chức")
    if not mx:
        r.i.append("Chưa ghi max_height (giới hạn chiều cao của ban tổ chức) - gian tiêu chuẩn thường 2,5 m; gian tự dựng 4-6 m tuỳ hội chợ")
    if set(b["open"]) - {"front", "left", "right", "back"}:
        r.e.append("open chỉ gồm front, left, right, back")
    its = b["items"]
    foot = 0
    for it in its:
        x0, y0, x1, y1 = rect(it)
        foot += (x1 - x0) * (y1 - y0)
        if x0 < -0.001 or y0 < -0.001 or x1 > W + 0.001 or y1 > D + 0.001:
            r.e.append(f"{it['name']}: vượt ra ngoài diện tích gian ({vn(x0)}-{vn(x1)} x {vn(y0)}-{vn(y1)} m trong {vn(W)} x {vn(D)} m) - không được lấn lối đi")
        if mx and it["h"] > mx:
            r.e.append(f"{it['name']}: cao {vn(it['h'])} m vượt giới hạn {vn(mx)} m")
        for edge, gap, wl in (("front", D - y1, "front"), ("left", x0, "left"), ("right", W - x1, "right"), ("back", y0, "back")):
            if edge in b["open"] and gap < 0.3 and it["kind"] not in ("plant",):
                if it["kind"] == "counter":
                    r.i.append(f"{it['name']}: quầy sát mép lối đi ({EDGE_VI[edge]}) - khách sẽ đứng ngoài lối đi; lùi vào 0,5-1 m nếu muốn kéo khách vào gian")
                elif it["h"] > 1.2:
                    r.w.append(f"{it['name']}: vật cao {vn(it['h'])} m đặt sát mép mở ({EDGE_VI[edge]}) - chắn tầm nhìn vào gian")
            if edge not in b["open"] and 0.05 < gap < 0.6 and it["kind"] != "chair":
                r.i.append(f"{it['name']}: cách {WALL_VI[edge]} {vn(gap)} m - khe chết; áp sát vách hoặc để >= 0,9 m")
        if it["kind"] == "screen":
            c = it.get("center_h", it["h"] - 0.4)
            if not 1.3 <= c <= 1.8:
                r.i.append(f"{it['name']}: tâm màn hình cao {vn(c)} m - tầm mắt người đứng 1,5-1,65 m (ghi center_h nếu khác)")
    for i, a in enumerate(its):
        ax0, ay0, ax1, ay1 = rect(a)
        for c in its[i + 1:]:
            bx0, by0, bx1, by1 = rect(c)
            ox, oy = min(ax1, bx1) - max(ax0, bx0), min(ay1, by1) - max(ay0, by0)
            if ox > 0.01 and oy > 0.01:
                r.e.append(f"{a['name']} và {c['name']} chồng lên nhau")
                continue
            if {a["kind"], c["kind"]} & {"chair", "plant"}:
                continue
            gap = None
            if oy > 0.01 and ox <= 0.01:
                gap = -ox
            elif ox > 0.01 and oy <= 0.01:
                gap = -oy
            if gap is not None and 0.05 < gap < 0.9:
                r.w.append(f"Lối giữa {a['name']} và {c['name']} chỉ {vn(gap)} m - cần >= 0,9 m (1,2 m để hai người tránh nhau, xe lăn quay đầu cần 1,5 m)")
    occ = foot / area
    free = area - foot
    cap = int(free / 1.4)
    if occ > 0.5:
        r.w.append(f"Vật dụng chiếm {vn(occ * 100, 0)}% sàn - gian chật, khách ngại bước vào (nên <= 30-40%)")
    elif occ > 0.4:
        r.i.append(f"Vật dụng chiếm {vn(occ * 100, 0)}% sàn - hơi kín (nên <= 30-40%)")
    kinds = {it["kind"] for it in its}
    if "storage" not in kinds:
        r.i.append("Chưa có chỗ cất đồ (kho, tủ khoá trong quầy) cho túi xách, ấn phẩm, quà tặng dự trữ")
    if "counter" not in kinds and "table" not in kinds:
        r.i.append("Chưa có quầy/ bàn - cần một điểm tiếp đón và đặt tài liệu")
    staff = b.get("staff")
    rec = max(2, round(area / 5))
    if staff:
        if staff > max(1, cap // 2):
            r.w.append(f"{staff} nhân sự trong gian chỉ đứng thoải mái khoảng {cap} người - khách không còn chỗ; chia ca")
        elif staff < max(2, round(area / 9)):
            r.i.append(f"{staff} nhân sự cho {vn(area)} m² - mỏng; kinh nghiệm chung khoảng 1 người/ 4-6 m² (~{rec} người), có người thay ca")
    # đồ hoạ
    byw = {}
    for g in b["graphics"]:
        wall = g.get("wall")
        if wall not in ("back", "left", "right"):
            r.e.append(f"{g['name']}: wall phải là back, left hoặc right")
            continue
        if wall in b["open"]:
            r.e.append(f"{g['name']}: {WALL_VI[wall]} là mặt mở với gian kiểu {b['type']} - không có vách để gắn")
            continue
        L = wall_len(b, wall)
        if g["x"] < -0.001 or g["x"] + g["w"] > L + 0.001:
            r.e.append(f"{g['name']}: rộng vượt {WALL_VI[wall]} dài {vn(L)} m")
        if g["y"] < 0 or g["y"] + g["h"] > H + 0.001:
            r.e.append(f"{g['name']}: cao tới {vn(g['y'] + g['h'])} m, vách chỉ {vn(H)} m")
        for o in byw.get(wall, []):
            if min(g["x"] + g["w"], o["x"] + o["w"]) - max(g["x"], o["x"]) > 0.01 and min(g["y"] + g["h"], o["y"] + o["h"]) - max(g["y"], o["y"]) > 0.01 \
                    and not (g.get("layer") or o.get("layer")):
                r.w.append(f"{g['name']} và {o['name']} chồng nhau trên {WALL_VI[wall]} (đặt \"layer\": true nếu cố ý đặt chồng lên nền)")
        byw.setdefault(wall, []).append(g)
        th, dist = g.get("text_h"), g.get("distance")
        if g["kind"] in ("logo", "headline", "body") and not th:
            r.i.append(f"{g['name']}: chưa ghi text_h (chiều cao chữ, m) và distance (khoảng cách cần đọc, m) nên chưa kiểm được cỡ chữ")
        if th and dist:
            if th < dist / 200:
                r.w.append(f"{g['name']}: chữ cao {vn(th * 100, 1)} cm khó đọc từ {vn(dist)} m - cần >= {vn(dist / 200 * 100, 1)} cm, dễ đọc ở {vn(dist / 120 * 100, 1)} cm (chữ Việt có dấu nên cộng thêm ~20%)")
            elif th < dist / 120:
                r.i.append(f"{g['name']}: chữ cao {vn(th * 100, 1)} cm đọc được từ {vn(dist)} m nhưng chưa thoải mái (nên ~{vn(dist / 120 * 100, 1)} cm)")
        if g["kind"] in ("headline", "body", "logo") and g["y"] < 0.9:
            r.w.append(f"{g['name']}: chữ bắt đầu từ cao độ {vn(g['y'])} m - dưới 0,9 m dễ bị người và bàn ghế che; đưa thông tin lên 1,2-2,2 m")
        if dist and dist >= 8 and g["y"] + g["h"] < 2.0 and g["kind"] in ("logo", "headline"):
            r.w.append(f"{g['name']}: cần thấy từ {vn(dist)} m nhưng đỉnh chỉ cao {vn(g['y'] + g['h'])} m - nhận diện từ xa đặt trên 2 m (trên đầu đám đông)")
        if g["kind"] == "body" and g["y"] + g["h"] > 2.1:
            r.i.append(f"{g['name']}: chữ thân bài cao trên 2,1 m phải ngửa cổ đọc - giữ trong 1,2-1,9 m")
        # bị vật dụng che
        for it in its:
            x0, y0, x1, y1 = rect(it)
            if wall == "back":
                near, a0, a1 = y0 < 0.4, x0, x1
            elif wall == "left":
                near, a0, a1 = x0 < 0.4, y0, y1
            else:
                near, a0, a1 = W - x1 < 0.4, y0, y1
            ov = min(g["x"] + g["w"], a1) - max(g["x"], a0)
            if near and ov > 0.05 and it["h"] > g["y"] + 0.05 and g["kind"] != "image":
                r.w.append(f"{g['name']} bị {it['name']} (cao {vn(it['h'])} m) che phần dưới trên {WALL_VI[wall]}")
    if not b["graphics"] and b["walls"]:
        r.i.append("Chưa khai graphics (đồ hoạ trên vách)")
    kinds_g = {g["kind"] for g in b["graphics"]}
    if b["graphics"] and "logo" not in kinds_g:
        r.i.append("Chưa có đồ hoạ kind=logo - khách cần thấy tên thương hiệu từ đầu lối đi")
    if b["graphics"] and "headline" not in kinds_g:
        r.i.append("Chưa có kind=headline - một câu nói rõ bạn bán gì/ giúp gì, đọc trong 3 giây")
    return {"area": area, "occ": occ, "cap": cap, "staff_rec": rec}


# ---------- SVG ----------
def svg_open(w, h, pad=60):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-pad} {-pad} {w + 2 * pad:.1f} {h + 2 * pad:.1f}" font-family="Arial, sans-serif" font-size="12">',
            f'<rect x="{-pad}" y="{-pad}" width="{w + 2 * pad:.1f}" height="{h + 2 * pad:.1f}" fill="#fff"/>']


def dim(o, x0, y0, x1, y1, label, off=28):
    """Đường kích thước ngang hoặc dọc."""
    if abs(y1 - y0) < 0.01:
        y = y0 + off
        o.append(f'<path d="M{x0:.1f} {y:.1f}H{x1:.1f}M{x0:.1f} {y - 5:.1f}v10M{x1:.1f} {y - 5:.1f}v10" stroke="#666" fill="none"/>'
                 f'<text x="{(x0 + x1) / 2:.1f}" y="{y - 5 if off < 0 else y + 15:.1f}" text-anchor="middle" fill="#444">{label}</text>')
    else:
        x = x0 + off
        o.append(f'<path d="M{x:.1f} {y0:.1f}V{y1:.1f}M{x - 5:.1f} {y0:.1f}h10M{x - 5:.1f} {y1:.1f}h10" stroke="#666" fill="none"/>'
                 f'<text transform="translate({x - 6 if off < 0 else x + 15:.1f} {(y0 + y1) / 2:.1f}) rotate(-90)" text-anchor="middle" fill="#444">{label}</text>')


def floor_svg(b, st):
    W, D = b["width"] * S, b["depth"] * S
    o = svg_open(W, D + 50)
    o.append(f'<rect width="{W}" height="{D}" fill="#F4F1EA" stroke="#BBB" stroke-dasharray="6 4"/>')
    for i in range(1, int(b["width"]) + 1):
        o.append(f'<line x1="{i * S}" y1="0" x2="{i * S}" y2="{D}" stroke="#E2DED4"/>')
    for i in range(1, int(b["depth"]) + 1):
        o.append(f'<line x1="0" y1="{i * S}" x2="{W}" y2="{i * S}" stroke="#E2DED4"/>')
    wl = {"back": f"M0 0H{W}", "left": f"M0 0V{D}", "right": f"M{W} 0V{D}"}
    for w in b["walls"]:
        o.append(f'<path d="{wl[w]}" stroke="#222" stroke-width="8" stroke-linecap="square"/>')
    for it in b["items"]:
        x0, y0, x1, y1 = (v * S for v in rect(it))
        col = KIND_COL.get(it["kind"], "#CCC")
        if it["kind"] in ("plant",):
            o.append(f'<circle cx="{(x0 + x1) / 2:.1f}" cy="{(y0 + y1) / 2:.1f}" r="{(x1 - x0) / 2:.1f}" fill="{col}" stroke="#333"/>')
        else:
            o.append(f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{x1 - x0:.1f}" height="{y1 - y0:.1f}" fill="{col}" stroke="#333"/>')
        if (x1 - x0) >= 55:
            o.append(f'<text x="{(x0 + x1) / 2:.1f}" y="{(y0 + y1) / 2 + 4:.1f}" text-anchor="middle" font-size="11" fill="#111">{esc(it["name"])}</text>')
        else:
            o.append(f'<text x="{(x0 + x1) / 2:.1f}" y="{y1 + 12:.1f}" text-anchor="middle" font-size="10" fill="#333">{esc(it["name"])}</text>')
    o.append(f'<text x="{W / 2}" y="{D + 44}" text-anchor="middle" fill="#888" letter-spacing="2">LỐI ĐI</text>'
             f'<path d="M{W / 2 - 14} {D + 26}l14 -14l14 14" fill="none" stroke="#888" stroke-width="2"/>')
    dim(o, 0, 0, W, 0, f"{vn(b['width'])} m", off=-28)
    dim(o, 0, 0, 0, D, f"{vn(b['depth'])} m", off=-28)
    title = f"{esc(str(b.get('name', 'Gian hàng')))} · mặt bằng · {TYPE_VI[b['type']]} · {vn(st['area'])} m² · tỉ lệ 1 ô = 1 m"
    o.append(f'<text x="0" y="-44" font-size="13" fill="#111">{title}</text></svg>')
    return "\n".join(o)


def person(o, x, base, h=1.7):
    """Bóng người cao h (m) để so tỉ lệ; base = toạ độ y của sàn."""
    hh = h * S
    o.append(f'<g fill="#C9C5BC"><circle cx="{x}" cy="{base - hh + 11}" r="11"/><path d="M{x - 17} {base}V{base - hh + 42}q0 -16 17 -16q17 0 17 16V{base}z"/></g>')


def elevation_svg(b, wall):
    L, H = wall_len(b, wall) * S, b["height"] * S
    o = svg_open(L, H, pad=70)
    o.append(f'<rect width="{L}" height="{H}" fill="#F7F5F0" stroke="#222" stroke-width="2"/>')
    for z, lab in ((0.9, "0,9 m - dưới mức này dễ bị che"), (1.6, "1,6 m - tầm mắt"), (2.2, "2,2 m - trên đầu đám đông")):
        if z < b["height"]:
            o.append(f'<line x1="0" y1="{H - z * S}" x2="{L}" y2="{H - z * S}" stroke="#D08A3C" stroke-dasharray="5 5"/>'
                     f'<text x="{L + 6}" y="{H - z * S + 4}" font-size="10" fill="#B36B1E">{lab.split(" - ")[0]}</text>')
    for g in sorted([g for g in b["graphics"] if g.get("wall") == wall], key=lambda g: not g.get("layer")):
        x, y, w, h = g["x"] * S, H - (g["y"] + g["h"]) * S, g["w"] * S, g["h"] * S
        col = {"logo": "#1F5E3F", "headline": "#B4532A", "body": "#3B6EA5", "image": "#9AA7A0"}.get(g["kind"], "#888")
        if g.get("layer"):                       # lớp nền: nhãn nhỏ ở góc trên trái, không tranh chỗ với đồ hoạ phía trên
            o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{col}" fill-opacity=".18" stroke="{col}" stroke-dasharray="3 3"/>'
                     f'<text x="{x + 6:.1f}" y="{y + 14:.1f}" font-size="10" fill="#444">{esc(g["name"])} (nền) {vn(g["w"])} x {vn(g["h"])} m</text>')
            continue
        o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{col}" fill-opacity=".22" stroke="{col}" stroke-width="1.5"/>'
                 f'<text x="{x + w / 2:.1f}" y="{y + h / 2:.1f}" text-anchor="middle" font-size="12" fill="#111">{esc(g["name"])}</text>'
                 f'<text x="{x + w / 2:.1f}" y="{y + h / 2 + 15:.1f}" text-anchor="middle" font-size="10" fill="#444">{vn(g["w"])} x {vn(g["h"])} m'
                 + (f' · chữ {vn(g["text_h"] * 100, 1)} cm' if g.get("text_h") else "") + "</text>")
    W = b["width"]
    for it in b["items"]:
        x0, y0, x1, y1 = rect(it)
        if wall == "back":
            near, a0, a1 = y0 < 0.4, x0, x1
        elif wall == "left":
            near, a0, a1 = x0 < 0.4, y0, y1
        else:
            near, a0, a1 = W - x1 < 0.4, y0, y1
        if near:
            o.append(f'<rect x="{a0 * S:.1f}" y="{H - it["h"] * S:.1f}" width="{(a1 - a0) * S:.1f}" height="{it["h"] * S:.1f}" fill="#fff" fill-opacity=".55" stroke="#555" stroke-dasharray="4 3"/>'
                     f'<text x="{(a0 + a1) / 2 * S:.1f}" y="{H - 6}" text-anchor="middle" font-size="10" fill="#333">{esc(it["name"])}</text>')
    person(o, L + 40, H)
    dim(o, 0, H, L, H, f"{vn(wall_len(b, wall))} m", off=24)
    dim(o, 0, 0, 0, H, f"{vn(b['height'])} m", off=-28)
    side = {"back": "trái -> phải khi đứng ở lối đi", "left": "từ vách sau ra lối đi", "right": "từ vách sau ra lối đi"}[wall]
    o.append(f'<text x="0" y="-50" font-size="13" fill="#111">{esc(str(b.get("name", "Gian hàng")))} · mặt đứng {WALL_VI[wall]} ({side}) · người cao 1,7 m để so tỉ lệ</text></svg>')
    return "\n".join(o)


def iso_svg(b):
    W, D, H = b["width"], b["depth"], b["height"]
    c, s = math.cos(math.radians(30)) * S * 0.8, math.sin(math.radians(30)) * S * 0.8

    def P(x, y, z):
        return (x - y) * c, (x + y) * s - z * S * 0.8

    pts = [P(x, y, z) for x in (0, W) for y in (0, D) for z in (0, H)]
    minx, maxx = min(p[0] for p in pts), max(p[0] for p in pts)
    miny, maxy = min(p[1] for p in pts), max(p[1] for p in pts)
    pad = 40
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{minx - pad:.1f} {miny - pad - 20:.1f} {maxx - minx + 2 * pad:.1f} {maxy - miny + 2 * pad + 20:.1f}" font-family="Arial, sans-serif" font-size="12">',
         f'<rect x="{minx - pad:.1f}" y="{miny - pad - 20:.1f}" width="{maxx - minx + 2 * pad:.1f}" height="{maxy - miny + 2 * pad + 20:.1f}" fill="#fff"/>']

    def poly(points, fill, stroke="#333", extra=""):
        o.append(f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in points)}" fill="{fill}" stroke="{stroke}" {extra}/>')

    poly([P(0, 0, 0), P(W, 0, 0), P(W, D, 0), P(0, D, 0)], "#EFEBE2", "#999")
    gcol = {"logo": "#1F5E3F", "headline": "#B4532A", "body": "#3B6EA5", "image": "#9AA7A0"}
    if "back" in b["walls"]:
        poly([P(0, 0, 0), P(W, 0, 0), P(W, 0, H), P(0, 0, H)], "#FAF9F5")
        for g in [g for g in b["graphics"] if g.get("wall") == "back"]:
            poly([P(g["x"], 0, g["y"]), P(g["x"] + g["w"], 0, g["y"]), P(g["x"] + g["w"], 0, g["y"] + g["h"]), P(g["x"], 0, g["y"] + g["h"])],
                 gcol.get(g["kind"], "#888"), "none", 'fill-opacity=".8"')
    if "left" in b["walls"]:
        poly([P(0, 0, 0), P(0, D, 0), P(0, D, H), P(0, 0, H)], "#F0EEE8")
        for g in [g for g in b["graphics"] if g.get("wall") == "left"]:
            poly([P(0, g["x"], g["y"]), P(0, g["x"] + g["w"], g["y"]), P(0, g["x"] + g["w"], g["y"] + g["h"]), P(0, g["x"], g["y"] + g["h"])],
                 gcol.get(g["kind"], "#888"), "none", 'fill-opacity=".8"')
    for it in sorted(b["items"], key=lambda it: rect(it)[0] + rect(it)[1]):
        x0, y0, x1, y1 = rect(it)
        h, col = it["h"], KIND_COL.get(it["kind"], "#CCC")
        poly([P(x0, y0, h), P(x1, y0, h), P(x1, y1, h), P(x0, y1, h)], col)                       # mặt trên
        poly([P(x0, y1, 0), P(x1, y1, 0), P(x1, y1, h), P(x0, y1, h)], col, "#333", 'fill-opacity=".8"')   # mặt trước
        poly([P(x1, y0, 0), P(x1, y1, 0), P(x1, y1, h), P(x1, y0, h)], col, "#333", 'fill-opacity=".6"')   # mặt phải
    if "right" in b["walls"]:
        poly([P(W, 0, 0), P(W, D, 0), P(W, D, H), P(W, 0, H)], "none", "#333", 'stroke-dasharray="6 4"')
    o.append(f'<text x="{minx - pad + 10:.1f}" y="{miny - pad - 2:.1f}" font-size="13" fill="#111">{esc(str(b.get("name", "Gian hàng")))} · phối cảnh trục đo (nhìn từ lối đi, phía phải)'
             + (" · vách phải vẽ nét đứt" if "right" in b["walls"] else "") + "</text></svg>")
    return "\n".join(o)


def cmd_check(a, build=False):
    r = Rep()
    b = load(a.spec, r)
    if not b:
        return r.done()
    st = lint(b, r)
    print(f"{b.get('name', 'Gian hàng')}: {TYPE_VI[b['type']]}, {vn(b['width'])} x {vn(b['depth'])} m = {vn(st['area'])} m², vách cao {vn(b['height'])} m "
          f"({', '.join(WALL_VI[w] for w in b['walls']) or 'không vách'})")
    print(f"  vật dụng chiếm {vn(st['occ'] * 100, 0)}% sàn; chỗ đứng thoải mái ~{st['cap']} người (1,4 m²/ người); nhân sự gợi ý ~{st['staff_rec']}")
    if build and not r.e:
        out = pathlib.Path(a.out)
        out.mkdir(parents=True, exist_ok=True)
        files = ["floor-plan.svg", "iso.svg"]
        (out / "floor-plan.svg").write_text(floor_svg(b, st), encoding="utf-8")
        (out / "iso.svg").write_text(iso_svg(b), encoding="utf-8")
        for w in b["walls"]:
            (out / f"elevation-{w}.svg").write_text(elevation_svg(b, w), encoding="utf-8")
            files.append(f"elevation-{w}.svg")
        if b["graphics"]:
            view = b.get("view_distance", 1.5)
            with open(out / "graphics-spec.csv", "w", newline="", encoding="utf-8-sig") as f:
                wr = csv.writer(f)
                wr.writerow(["ten", "vach", "rong_mm", "cao_mm", "tran_le_mm", "ppi_co_that", "rong_px", "cao_px", "tep_1_10_mm", "ppi_tep_1_10", "loai"])
                for g in b["graphics"]:
                    v = g.get("view", view)
                    ppi = need_ppi(v)
                    wpx, hpx = g["w"] / 0.0254 * ppi, g["h"] / 0.0254 * ppi
                    wr.writerow([g["name"], WALL_VI.get(g.get("wall"), ""), round(g["w"] * 1000), round(g["h"] * 1000), 20, round(ppi), round(wpx), round(hpx),
                                 f"{round(g['w'] * 100)} x {round(g['h'] * 100)}", round(ppi * 10), g["kind"]])
                    if max(wpx, hpx) > 30000:
                        r.i.append(f"{g['name']}: {vn(wpx, 0)} x {vn(hpx, 0)} điểm ảnh - tệp rất nặng; dùng vector cho chữ/ hình phẳng, ảnh nền giảm ppi theo khoảng cách xem thật")
            files.append("graphics-spec.csv")
            r.i.append(f"graphics-spec.csv tính ppi theo khoảng cách xem {vn(view)} m (đổi bằng view_distance hoặc view từng tấm); tràn lề 20 mm là giá trị thường gặp - theo khuôn nhà thầu")
        print(f"-> {out}: {', '.join(files)}")
    r.i.append("Chiều cao, lùi vào từ lối đi, tải điện, vật liệu chống cháy, treo trần theo sổ tay nhà triển lãm của ban tổ chức - gửi bản vẽ xin duyệt trước khi thi công")
    return r.done("Bố trí hợp lý theo các quy tắc đã kiểm.")


def main():
    ap = argparse.ArgumentParser(description="Mặt bằng và đồ hoạ gian hàng triển lãm")
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("check")
    p.add_argument("spec")
    p.set_defaults(fn=lambda a: cmd_check(a))
    p = sp.add_parser("build")
    p.add_argument("spec")
    p.add_argument("--out", default="out")
    p.set_defaults(fn=lambda a: cmd_check(a, build=True))
    p = sp.add_parser("ppi")
    p.add_argument("--width", type=float, required=True)
    p.add_argument("--height", type=float, required=True)
    p.add_argument("--view", type=float, default=1.5)
    p.add_argument("--scale", type=int, default=10)
    p.set_defaults(fn=cmd_ppi)
    a = ap.parse_args()
    sys.exit(a.fn(a))


if __name__ == "__main__":
    main()
