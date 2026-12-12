"""bookcover.py - tính khổ, dựng và soát bìa sách (bìa mềm, bìa có tai, bìa cứng bọc).
Thư viện chuẩn Python; `build` cần Microsoft Edge + `py -m pip install playwright`.

  py bookcover.py spec --trim 140x205 --pages 240 --gsm 80 [--bulk 1.25] [--flap 80] [--bleed 3] [--binding paperback|hardcover] [--out khuon.svg]
        # tính gáy và khổ trải bìa (bìa 4 - gáy - bìa 1, tai nếu có), xuất khuôn SVG có đường cắt, gấp, vùng an toàn, ô mã vạch
  py bookcover.py check cover.json          # soát thông số và nội dung (không dựng)
  py bookcover.py build cover.json --out out
        # -> cover-spread.pdf (có tràn lề, không đường dẫn), spread-guides.png (xem có đường dẫn), front.png, thumb.png (bìa 1 rộng 160 px)
        # đo trong trình duyệt: tràn chữ, cỡ tên sách ở ảnh thu nhỏ, chữ gáy; kiểm tương phản, ISBN, độ phân giải ảnh

Độ dày gáy là ƯỚC LƯỢNG từ định lượng và độ xốp giấy - luôn xin số gáy chính thức từ nhà in trước khi chốt tệp.
Mã thoát: 1 nếu có LỖI.
"""
import argparse
import html
import json
import pathlib
import re
import struct
import sys

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

esc = html.escape
ROOT = pathlib.Path(__file__).resolve().parent.parent
MM = 96 / 25.4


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


def vn(x, d=1):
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


# ---------- hình học ----------
def geometry(trim_w, trim_h, pages, gsm, bulk=1.25, flap=0, bleed=3, binding="paperback", spine=None, cover_gsm=250):
    """Trả dict kích thước (mm). Bìa cứng: bìa bọc carton, mép gấp vào trong."""
    block = pages / 2 * gsm * bulk / 1000
    g = {"trim_w": trim_w, "trim_h": trim_h, "pages": pages, "block": block, "binding": binding, "flap": flap, "spine_given": spine is not None}
    if binding == "hardcover":
        board, over, hinge, turn = 2.5, 3, 8, 16
        g.update(spine=spine if spine is not None else block + 2 * board, panel_w=trim_w + over + hinge, panel_h=trim_h + 2 * over,
                 bleed=turn, board=board, over=over, hinge=hinge, flap=0)
    else:
        g.update(spine=spine if spine is not None else block + 2 * cover_gsm * 1.0 / 1000 * 0.5, panel_w=trim_w, panel_h=trim_h, bleed=bleed)
    f = g["flap"]
    g["width"] = 2 * g["panel_w"] + g["spine"] + 2 * f            # không tràn lề
    g["full_w"] = g["width"] + 2 * g["bleed"]
    g["full_h"] = g["panel_h"] + 2 * g["bleed"]
    x = g["bleed"]
    g["x"] = {"flap_back": x, "back": x + f, "spine": x + f + g["panel_w"], "front": x + f + g["panel_w"] + g["spine"],
              "flap_front": x + f + 2 * g["panel_w"] + g["spine"]}
    return g


def geo_report(g):
    b = "bìa cứng bọc carton" if g["binding"] == "hardcover" else ("bìa mềm có tai" if g["flap"] else "bìa mềm")
    src = "theo số đã cho" if g["spine_given"] else "ước lượng"
    print(f"{b}: khổ thành phẩm {vn(g['trim_w'])} x {vn(g['trim_h'])} mm, {g['pages']} trang")
    print(f"  ruột dày {vn(g['block'], 2)} mm; gáy {vn(g['spine'], 2)} mm ({src})")
    if g["binding"] == "hardcover":
        print(f"  mỗi mặt bìa {vn(g['panel_w'])} x {vn(g['panel_h'])} mm (carton {vn(g['board'])} mm, phủ mép {vn(g['over'])} mm, rãnh bản lề {vn(g['hinge'])} mm), mép gấp vào {vn(g['bleed'])} mm")
    elif g["flap"]:
        print(f"  tai bìa {vn(g['flap'])} mm mỗi bên")
    print(f"  trải bìa (cắt xong) {vn(g['width'], 2)} x {vn(g['panel_h'])} mm; tệp có tràn lề {vn(g['full_w'], 2)} x {vn(g['full_h'])} mm")


def geo_lint(g, r, spine_text=True):
    if g["pages"] % 2:
        r.e.append(f"Số trang {g['pages']} lẻ - ruột sách luôn chẵn trang")
    elif g["pages"] % 4:
        r.i.append(f"Số trang {g['pages']} không chia hết cho 4 - nhà in thường thêm trang trắng cho đủ tay sách (bội số 4, 8 hoặc 16)")
    if not g["spine_given"]:
        r.i.append("Gáy là ước lượng từ định lượng x độ xốp giấy - xin số gáy chính thức của nhà in rồi ghi vào spine_mm")
    if g["spine"] < 3:
        (r.e if spine_text else r.i).append(f"Gáy {vn(g['spine'], 2)} mm < 3 mm - không đặt chữ trên gáy được" + (" (đặt spine_text: false)" if spine_text else ""))
    elif g["spine"] < 6 and spine_text:
        r.w.append(f"Gáy {vn(g['spine'], 2)} mm hẹp - chữ gáy chỉ cao khoảng {vn(g['spine'] * 0.5, 1)} mm, lệch gấp 1 mm là chữ trèo sang bìa; cân nhắc bỏ chữ gáy")
    if g["flap"] and g["flap"] < 60:
        r.w.append(f"Tai bìa {vn(g['flap'])} mm ngắn - thường 70-100 mm để giữ được và đủ chỗ cho chữ")
    if g["flap"] and g["flap"] > g["trim_w"] - 10:
        r.e.append(f"Tai bìa {vn(g['flap'])} mm phải hẹp hơn bìa ít nhất 10 mm")
    if g["binding"] != "hardcover" and g["bleed"] < 3:
        r.w.append(f"Tràn lề {vn(g['bleed'])} mm < 3 mm")


def template_svg(g, title="Khuôn bìa"):
    W, H, bl, x = g["full_w"], g["full_h"], g["bleed"], g["x"]
    safe = 5
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.2f}mm" height="{H:.2f}mm" viewBox="0 0 {W:.2f} {H:.2f}" font-family="Arial" font-size="3.2">',
         f'<rect width="{W:.2f}" height="{H:.2f}" fill="#FDECEC"/>',
         f'<rect x="{bl}" y="{bl}" width="{g["width"]:.2f}" height="{g["panel_h"]}" fill="#fff" stroke="#000" stroke-width="0.25"/>']
    folds = [x["spine"], x["front"]] + ([x["back"], x["flap_front"]] if g["flap"] else [])
    for fx in folds:
        o.append(f'<line x1="{fx:.2f}" y1="0" x2="{fx:.2f}" y2="{H:.2f}" stroke="#0A7" stroke-width="0.25" stroke-dasharray="2 1.5"/>')
    panels = [("BÌA 4 (sau)", x["back"], g["panel_w"]), ("BÌA 1 (trước)", x["front"], g["panel_w"])]
    if g["flap"]:
        panels += [("TAI SAU", x["flap_back"], g["flap"]), ("TAI TRƯỚC", x["flap_front"], g["flap"])]
    for name, px, pw in panels:
        o.append(f'<rect x="{px + safe:.2f}" y="{bl + safe}" width="{pw - 2 * safe:.2f}" height="{g["panel_h"] - 2 * safe}" fill="none" stroke="#28C" stroke-width="0.2" stroke-dasharray="1 1"/>')
        o.append(f'<text x="{px + pw / 2:.2f}" y="{bl + 14}" text-anchor="middle" fill="#555">{name} {vn(pw)} x {vn(g["panel_h"])}</text>')
    sx, sw = x["spine"], g["spine"]
    if sw >= 3:
        m = min(1.5, sw * 0.2)
        o.append(f'<rect x="{sx + m:.2f}" y="{bl + 10}" width="{sw - 2 * m:.2f}" height="{g["panel_h"] - 20}" fill="none" stroke="#28C" stroke-width="0.2" stroke-dasharray="1 1"/>')
    o.append(f'<text transform="translate({sx + sw / 2 + 1:.2f} {H / 2:.2f}) rotate(90)" text-anchor="middle" fill="#555">GÁY {vn(sw, 2)}</text>')
    bx, by = x["back"] + g["panel_w"] - safe - 8 - 38, bl + g["panel_h"] - safe - 8 - 26
    o.append(f'<rect x="{bx:.2f}" y="{by:.2f}" width="38" height="26" fill="#fff" stroke="#C60" stroke-width="0.25"/>'
             f'<text x="{bx + 19:.2f}" y="{by + 14:.2f}" text-anchor="middle" fill="#C60">mã vạch 38 x 26</text>')
    o.append(f'<text x="{bl + 2}" y="{H - 0.8:.2f}" fill="#B33" font-size="2.6">{esc(title)} · đỏ nhạt = tràn lề {vn(bl)} mm · nét liền = cắt · gạch xanh lá = gấp · chấm xanh = vùng an toàn {safe} mm · tệp {vn(W, 2)} x {vn(H)} mm</text>')
    o.append("</svg>")
    return "\n".join(o)


def cmd_spec(a):
    r = Rep()
    m = re.fullmatch(r"(\d+(?:\.\d+)?)x(\d+(?:\.\d+)?)", a.trim)
    if not m:
        r.e.append("--trim dạng RỘNGxCAO (mm), ví dụ 140x205")
        return r.done()
    g = geometry(float(m.group(1)), float(m.group(2)), a.pages, a.gsm, a.bulk, a.flap, a.bleed, a.binding, a.spine)
    geo_report(g)
    geo_lint(g, r, spine_text=False)
    if a.out:
        p = pathlib.Path(a.out)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(template_svg(g), encoding="utf-8")
        print(f"Khuôn -> {p}")
    return r.done("")


# ---------- ISBN / EAN-13 ----------
EAN_L = ["0001101", "0011001", "0010011", "0111101", "0100011", "0110001", "0101111", "0111011", "0110111", "0001011"]
EAN_G = ["0100111", "0110011", "0011011", "0100001", "0011101", "0111001", "0000101", "0010001", "0001001", "0010111"]
EAN_R = ["1110010", "1100110", "1101100", "1000010", "1011100", "1001110", "1010000", "1000100", "1001000", "1110100"]
EAN_P = ["LLLLLL", "LLGLGG", "LLGGLG", "LLGGGL", "LGLLGG", "LGGLLG", "LGGGLL", "LGLGLG", "LGLGGL", "LGGLGL"]


def isbn_check(isbn):
    d = re.sub(r"[^0-9]", "", str(isbn))
    if len(d) != 13:
        return None, f"ISBN cần 13 chữ số (đang có {len(d)})"
    c = (10 - sum(int(ch) * (1 if i % 2 == 0 else 3) for i, ch in enumerate(d[:12])) % 10) % 10
    if c != int(d[12]):
        return None, f"ISBN sai số kiểm tra: chữ số cuối phải là {c}"
    return d, None


def ean_svg(d, isbn_text):
    bits = "101" + "".join((EAN_L if p == "L" else EAN_G)[int(ch)] for p, ch in zip(EAN_P[int(d[0])], d[1:7])) + "01010" + \
           "".join(EAN_R[int(ch)] for ch in d[7:]) + "101"
    mod, qz, h = 0.33, 11, 20
    w = (95 + 2 * qz) * mod
    bars, i = [], 0
    while i < 95:
        if bits[i] == "1":
            j = i
            while j < 95 and bits[j] == "1":
                j += 1
            guard = i < 3 or 45 <= i < 50 or i >= 92
            bars.append(f'<rect x="{(qz + i) * mod:.3f}" y="3.6" width="{(j - i) * mod:.3f}" height="{h + (1.6 if guard else 0)}"/>')
            i = j
        else:
            i += 1
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.2f} 28" width="{w:.2f}mm" height="28mm">'
            f'<rect width="{w:.2f}" height="28" fill="#fff"/><text x="{w / 2:.2f}" y="2.8" font-family="Arial" font-size="2.7" text-anchor="middle">ISBN {esc(isbn_text)}</text>'
            f'<g fill="#000">{"".join(bars)}</g>'
            f'<text font-family="Arial" font-size="3" y="27.4"><tspan x="0.6">{d[0]}</tspan><tspan x="{(qz + 5) * mod:.2f}" textLength="{38 * mod:.2f}">{d[1:7]}</tspan>'
            f'<tspan x="{(qz + 52) * mod:.2f}" textLength="{38 * mod:.2f}">{d[7:]}</tspan></text></svg>')


# ---------- màu, ảnh ----------
def hex_rgb(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def contrast(a, b):
    def lum(c):
        f = [v / 255 for v in hex_rgb(c)]
        f = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in f]
        return 0.2126 * f[0] + 0.7152 * f[1] + 0.0722 * f[2]
    la, lb = lum(a), lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def img_size(p):
    try:
        b = p.read_bytes()
    except OSError:
        return None
    if b[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", b[16:24])
    if b[:2] == b"\xff\xd8":
        i = 2
        while i < len(b) - 9:
            if b[i] != 0xFF:
                i += 1
                continue
            m = b[i + 1]
            if 0xC0 <= m <= 0xCF and m not in (0xC4, 0xC8, 0xCC):
                h, w = struct.unpack(">HH", b[i + 5:i + 9])
                return w, h
            i += 2 + struct.unpack(">H", b[i + 2:i + 4])[0]
    return None


# ---------- spec bìa ----------
STYLES = ("type", "band", "frame", "split")


def load(path, r):
    try:
        s = json.loads(pathlib.Path(path).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as ex:
        r.e.append(f"Không đọc được {path}: {ex}")
        return None, None
    for k in ("title", "author"):
        if not str(s.get(k, "")).strip():
            r.e.append(f"Thiếu {k}")
    t = s.get("trim")
    if not (isinstance(t, list) and len(t) == 2 and all(isinstance(v, (int, float)) and v > 0 for v in t)):
        r.e.append("trim phải là [rộng, cao] tính bằng mm, ví dụ [140, 205]")
        return s, None
    if not isinstance(s.get("pages"), int) or s["pages"] < 8:
        r.e.append("pages phải là số nguyên >= 8")
        return s, None
    g = geometry(t[0], t[1], s["pages"], s.get("paper_gsm", 80), s.get("bulk", 1.25), s.get("flap", 0), s.get("bleed", 3),
                 s.get("binding", "paperback"), s.get("spine_mm"))
    return s, g


def content_lint(s, g, r, base):
    geo_lint(g, r, s.get("spine_text", True))
    if s.get("style", "type") not in STYLES:
        r.e.append(f"style phải là một trong {', '.join(STYLES)}")
    c = {"bg": "#F4EFE6", "ink": "#1E2A26", "accent": "#B4532A", **s.get("colors", {})}
    for k, v in c.items():
        if not re.fullmatch(r"#[0-9a-fA-F]{6}|#[0-9a-fA-F]{3}", str(v)):
            r.e.append(f"colors.{k} phải là mã hex")
            return c
    cr = contrast(c["ink"], c["bg"])
    if cr < 4.5:
        (r.e if cr < 3 else r.w).append(f"Tương phản chữ/ nền {vn(cr, 2)}:1 - tên sách và chữ bìa 4 khó đọc (nên >= 4,5:1)")
    if contrast(c["accent"], c["bg"]) < 1.6:
        r.w.append("Màu nhấn gần trùng màu nền - dải/ khung nhấn sẽ chìm")
    title = str(s.get("title", ""))
    if len(title) > 60:
        r.w.append(f"Tên sách {len(title)} ký tự - dài; ở ảnh thu nhỏ sẽ khó đọc, cân nhắc tách tên phụ")
    letters = [ch for ch in title if ch.isalpha()]
    if len(letters) > 12 and all(ch.isupper() for ch in letters) and re.search(r"[ẤẦẨẪẬẮẰẲẴẶẾỀỂỄỆỐỒỔỖỘỚỜỞỠỢỨỪỬỮỰ]", title):
        r.i.append("Tên sách in hoa có dấu chồng (Ấ, Ễ, Ộ…) - cần giãn dòng rộng hơn để dấu không chạm dòng trên")
    blurb = str(s.get("blurb", ""))
    n = len(blurb.split())
    if not blurb:
        r.w.append("Chưa có blurb (lời giới thiệu bìa 4)")
    elif n > 220:
        r.w.append(f"Lời giới thiệu bìa 4 dài {n} tiếng - người đọc lướt 10-15 giây; gọn còn 100-180 tiếng")
    elif n < 40:
        r.i.append(f"Lời giới thiệu bìa 4 chỉ {n} tiếng - có thể thêm câu móc hoặc trích nhận xét")
    if re.search(r"lorem ipsum|\bTODO\b|x{4,}", " ".join(str(s.get(k, "")) for k in ("title", "subtitle", "author", "blurb", "quote", "bio")), re.I):
        r.e.append("Còn chữ giữ chỗ (lorem ipsum, TODO)")
    if s.get("isbn"):
        d, err = isbn_check(s["isbn"])
        if err:
            r.e.append(err)
        elif not d.startswith(("978", "979")):
            r.w.append("ISBN-13 của sách bắt đầu bằng 978 hoặc 979")
    else:
        r.i.append("Chưa có ISBN - sách phát hành thương mại cần mã ISBN và mã vạch ở bìa 4 (do nhà xuất bản cấp)")
    if not s.get("price"):
        r.i.append("Chưa có giá bìa - sách bán lẻ thường in giá ở bìa 4")
    if not s.get("publisher"):
        r.i.append("Chưa có publisher (tên/ logo nhà xuất bản, đơn vị liên kết) cho gáy và bìa")
    if s.get("image"):
        p = (base / s["image"]) if not pathlib.Path(s["image"]).is_absolute() else pathlib.Path(s["image"])
        dim = img_size(p)
        if not p.exists():
            r.e.append(f"Không thấy ảnh {s['image']}")
        elif dim:
            need_w = g["panel_w"] + g["bleed"]
            ppi = dim[0] / (need_w / 25.4)
            if ppi < 150:
                r.e.append(f"Ảnh bìa {dim[0]}x{dim[1]} px chỉ đạt {vn(ppi, 0)} ppi ở bề rộng bìa {vn(need_w)} mm - in sẽ vỡ (cần >= 300)")
            elif ppi < 290:
                r.w.append(f"Ảnh bìa đạt {vn(ppi, 0)} ppi ở cỡ in - nên >= 300 ppi")
        r.i.append("Kiểm quyền sử dụng ảnh bìa (giấy phép in thương mại, số bản in) trước khi in")
    return c


def cmd_check(a):
    r = Rep()
    s, g = load(a.spec, r)
    if g:
        geo_report(g)
        content_lint(s, g, r, pathlib.Path(a.spec).resolve().parent)
    return r.done("Thông số và nội dung hợp lệ. Chạy build để đo tràn chữ và xem ảnh thu nhỏ.")


CSS = """
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:%(W)smm;height:%(H)smm}
body{position:relative;background:%(bg)s;color:%(ink)s;font-family:%(body)s;-webkit-print-color-adjust:exact;print-color-adjust:exact;overflow:hidden}
.panel{position:absolute;top:%(bl)smm;height:%(ph)smm;overflow:hidden;z-index:1}
.pad{position:absolute;inset:%(safe)smm;display:flex;flex-direction:column}
.bgfill{position:absolute;top:0;height:%(H)smm}
.front .pad{inset:%(fpad)smm}
.title{font-family:%(tf)s;font-weight:500;line-height:1.12;letter-spacing:-.01em;text-wrap:balance;overflow-wrap:break-word}
.sub{font-size:4.4mm;line-height:1.35;margin-top:4mm;max-width:92%%}
.author{font-size:5mm;font-weight:500;letter-spacing:.04em}
.pub{font-size:3.2mm;letter-spacing:.14em;text-transform:uppercase}
.series{font-size:3mm;letter-spacing:.16em;text-transform:uppercase;color:%(accent)s}
.grow{flex:1}
.back{font-size:3.5mm;line-height:1.55}
.back .quote{font-family:%(tf)s;font-size:5.2mm;line-height:1.35;margin-bottom:6mm}
.back .blurb{overflow:hidden}
.back .blurb p+p{margin-top:2.6mm}
.back .bio{font-size:3mm;line-height:1.5;margin-top:5mm;padding-top:4mm;border-top:.25mm solid currentColor}
.back .foot{display:flex;justify-content:space-between;align-items:flex-end;margin-top:6mm;gap:6mm}
.back .meta{font-size:3mm;line-height:1.5}
.barcode{background:#fff;padding:1.5mm;line-height:0}
.barcode svg{width:34mm;height:auto}
.barcode.empty{width:38mm;height:26mm;border:.25mm dashed #999;color:#777;font-size:2.6mm;line-height:1.3;display:flex;align-items:center;justify-content:center;text-align:center}
.spine{z-index:1;position:absolute;top:%(bl)smm;height:%(ph)smm;display:flex;align-items:center;justify-content:space-between;writing-mode:vertical-rl;padding:10mm 0;white-space:nowrap;overflow:hidden}
.spine .st{font-family:%(tf)s;font-weight:500}
.flap{font-size:3.2mm;line-height:1.55}
.flap h4{font-size:3mm;letter-spacing:.14em;text-transform:uppercase;margin-bottom:3mm;color:%(accent)s}
.img{position:absolute;background-size:cover;background-position:center}
/* kiểu */
.s-type .front .title{margin-top:8mm}
.s-type .front .series+.author{margin-top:4mm}
.s-type .rule{width:18mm;height:1.2mm;background:%(accent)s;margin-top:7mm}
.s-band .front .pad{justify-content:flex-start}
.s-band .front .tbox{position:absolute;left:0;right:0;top:%(bandin)smm;height:%(bandh)smm;display:flex;flex-direction:column;justify-content:center;color:%(onaccent)s}
.s-frame .front .pad{border:.5mm solid %(accent)s;padding:9mm;align-items:center;text-align:center}
.s-frame .front .sub{margin-left:auto;margin-right:auto}
.s-split .front .pad{top:calc(56%% + 8mm)}
/* đường dẫn xem thử */
.g{position:absolute;pointer-events:none;display:none}
body.guides .g{display:block}
.g.trim{border:.2mm solid #E5484D}.g.fold{border-left:.2mm dashed #0A7;top:0;height:100%%}.g.safe{border:.2mm dotted #28C}
"""

MEASURE_JS = r"""() => {
  const out = {over: [], title: null, spine: null};
  const fit = (el, min) => { if (!el) return; let fs = parseFloat(getComputedStyle(el).fontSize); const box = el.parentElement;
    const tooBig = () => el.scrollWidth > el.clientWidth + 1 || box.scrollHeight > box.clientHeight + 1 || [...el.querySelectorAll('span')].some(s => s.offsetWidth > el.clientWidth);
    let n = 0; while (tooBig() && fs > min && n++ < 80) { fs *= 0.96; el.style.fontSize = fs + 'px'; } };
  const mm = 96 / 25.4;
  const t = document.querySelector('.front .title'); fit(t, 5 * mm);
  const st = document.querySelector('.spine'); if (st) { let fs = parseFloat(getComputedStyle(st).fontSize), n = 0;
    while (st.scrollHeight > st.clientHeight + 1 && fs > 1.6 * mm && n++ < 60) { fs *= 0.95; st.style.fontSize = fs + 'px'; }
    out.spine = {fs: fs / mm, over: st.scrollHeight > st.clientHeight + 1}; }
  for (const sel of ['.front .pad', '.front .tbox', '.back .pad', '.flap-front .pad', '.flap-back .pad', '.back .blurb']) {
    const el = document.querySelector(sel); if (el && (el.scrollHeight > el.clientHeight + 2 || el.scrollWidth > el.clientWidth + 2)) out.over.push(sel); }
  if (t) { const fr = document.querySelector('.front').getBoundingClientRect(); out.title = {fs: parseFloat(getComputedStyle(t).fontSize), front_w: fr.width}; }
  return out;
}"""


def paras(text):
    return "".join(f"<p>{esc(p.strip())}</p>" for p in re.split(r"\n\s*\n|\n", str(text)) if p.strip())


def build_html(s, g, c, base):
    bl, x, pw, ph, sw = g["bleed"], g["x"], g["panel_w"], g["panel_h"], g["spine"]
    style = s.get("style", "type")
    fonts = s.get("fonts", {})
    tf = f"'{fonts.get('title', 'Playfair Display')}', Georgia, serif"
    bf = f"'{fonts.get('body', 'Be Vietnam Pro')}', 'Segoe UI', Arial, sans-serif"
    onacc = "#FFFFFF" if contrast("#FFFFFF", c["accent"]) >= contrast("#111111", c["accent"]) else "#111111"
    bandh = ph * 0.42
    css = CSS % {"W": f"{g['full_w']:.3f}", "H": f"{g['full_h']:.3f}", "bg": c["bg"], "ink": c["ink"], "accent": c["accent"], "onaccent": onacc,
                 "body": bf, "tf": tf, "bl": bl, "ph": ph, "safe": 10, "fpad": 12, "bandtop": f"{ph * 0.2:.2f}", "bandin": f"{ph * 0.2 - 12:.2f}",
                 "bandh": f"{bandh:.2f}"}
    fonts_css = (ROOT / "assets" / "fonts" / "fonts.css").resolve().as_uri()
    img = ""
    if s.get("image"):
        p = (base / s["image"]) if not pathlib.Path(s["image"]).is_absolute() else pathlib.Path(s["image"])
        img = p.resolve().as_uri()
    tsize = {"type": 15, "band": 13, "frame": 12.5, "split": 12}[style]
    title = f"<div class='title' style='font-size:{tsize}mm'>" + " ".join(f"<span>{esc(w)}</span>" for w in str(s['title']).split()) + "</div>"
    sub = f"<div class='sub'>{esc(str(s['subtitle']))}</div>" if s.get("subtitle") else ""
    series = f"<div class='series'>{esc(str(s['series']))}</div>" if s.get("series") else ""
    author = f"<div class='author'>{esc(str(s['author']))}</div>"
    pub = f"<div class='pub'>{esc(str(s.get('publisher', '')))}</div>"
    if style == "type":
        front = f"<div class='pad'>{series}{author}{title}{sub}<div class='rule'></div><div class='grow'></div>{pub}</div>"
    elif style == "band":
        front = (f"<div class='pad'>{series}<div class='tbox'>{title}{sub}</div><div class='grow'></div>"
                 f"<div style='display:flex;justify-content:space-between;align-items:flex-end'>{author}{pub}</div></div>")
    elif style == "frame":
        front = f"<div class='pad'>{series}<div class='grow'></div>{title}{sub}<div class='grow'></div>{author}<div style='height:5mm'></div>{pub}</div>"
    else:
        front = f"<div class='pad'>{series}{title}{sub}<div class='grow'></div><div style='display:flex;justify-content:space-between;align-items:flex-end'>{author}{pub}</div></div>"
    if img and style != "split":
        front = f"<div class='img' style=\"inset:0;background-image:url('{img}');opacity:{s.get('image_opacity', 0.25)}\"></div>" + front
    code = ""
    if s.get("isbn"):
        d, err = isbn_check(s["isbn"])
        code = f"<div class='barcode'>{ean_svg(d, str(s['isbn']))}</div>" if d else "<div class='barcode empty'>ISBN sai</div>"
    else:
        code = "<div class='barcode empty'>Chừa chỗ mã vạch<br>38 x 26 mm</div>"
    meta = "<br>".join(esc(str(v)) for v in (s.get("category"), s.get("publisher"), (f"Giá: {s['price']}" if s.get("price") else None)) if v)
    quote = f"<div class='quote'>{esc(str(s['quote']))}</div>" if s.get("quote") else ""
    bio_back = f"<div class='bio'>{esc(str(s['bio']))}</div>" if s.get("bio") and not g["flap"] else ""
    back = (f"<div class='pad'>{quote}<div class='blurb grow'>{paras(s.get('blurb', ''))}</div>{bio_back}"
            f"<div class='foot'><div class='meta'>{meta}</div>{code}</div></div>")
    spine = ""
    if s.get("spine_text", True) and sw >= 3:
        fs = min(sw * 0.5, 4.2)
        spine = (f"<div class='spine' style='left:{x['spine']:.3f}mm;width:{sw:.3f}mm;font-size:{fs:.2f}mm'>"
                 f"<span>{esc(str(s['author']))}</span><span class='st'>{esc(str(s['title']))}</span><span style='font-size:.8em;letter-spacing:.1em'>{esc(str(s.get('publisher', '')))}</span></div>")
    flaps = ""
    if g["flap"]:
        ff = s.get("flap_front") or s.get("blurb_long") or ""
        fb = s.get("bio") or ""
        flaps = (f"<div class='panel flap flap-front' style='left:{x['flap_front']:.3f}mm;width:{g['flap']}mm'><div class='pad' style='inset:10mm 8mm'><h4>Về cuốn sách</h4>{paras(ff)}</div></div>"
                 f"<div class='panel flap flap-back' style='left:{x['flap_back']:.3f}mm;width:{g['flap']}mm'><div class='pad' style='inset:10mm 8mm'><h4>Về tác giả</h4>{paras(fb)}</div></div>")
    # nền màu nhấn cho gáy (kiểu band, split) kéo hết tràn lề
    spine_bg = ""
    fw = pw + (0 if g["flap"] else bl)                       # khối màu bìa 1 kéo hết tràn lề phải
    if style == "band":
        spine_bg += f"<div class='bgfill' style='left:{x['front']:.3f}mm;width:{fw:.3f}mm;top:{bl + ph * 0.2:.2f}mm;height:{bandh:.2f}mm;background:{c['accent']}'></div>"
    if style == "split":
        bgimg = f";background-image:url(\"{img}\");background-size:cover;background-position:center" if img else ""
        spine_bg += f"<div class='bgfill' style='left:{x['front']:.3f}mm;width:{fw:.3f}mm;top:0;height:{bl + ph * 0.56:.2f}mm;background-color:{c['accent']}{bgimg}'></div>"
    if style in ("band", "split"):
        spine_bg += f"<div class='bgfill' style='left:{x['spine']:.3f}mm;width:{sw:.3f}mm;background:{c['accent']}'></div>"
        spine = spine.replace("class='spine' style='", f"class='spine' style='color:{onacc};")
    guides = f"<div class='g trim' style='left:{bl}mm;top:{bl}mm;width:{g['width']:.3f}mm;height:{ph}mm'></div>"
    for fx in [x["spine"], x["front"]] + ([x["back"], x["flap_front"]] if g["flap"] else []):
        guides += f"<div class='g fold' style='left:{fx:.3f}mm'></div>"
    for px, w in [(x["back"], pw), (x["front"], pw)]:
        guides += f"<div class='g safe' style='left:{px + 5:.3f}mm;top:{bl + 5}mm;width:{w - 10:.3f}mm;height:{ph - 10}mm'></div>"
    return (f"<!doctype html><html lang='vi'><head><meta charset='utf-8'><title>{esc(str(s['title']))}</title><link rel='stylesheet' href='{fonts_css}'>"
            f"<style>@page{{size:{g['full_w']:.3f}mm {g['full_h']:.3f}mm;margin:0}}{css}</style></head><body class='s-{style}'>"
            f"{spine_bg}<div class='panel back' style='left:{x['back']:.3f}mm;width:{pw}mm'>{back}</div>"
            f"<div class='panel front' style='left:{x['front']:.3f}mm;width:{pw}mm'>{front}</div>{spine}{flaps}{guides}</body></html>")


def cmd_build(a):
    r = Rep()
    s, g = load(a.spec, r)
    if not g:
        return r.done()
    base = pathlib.Path(a.spec).resolve().parent
    geo_report(g)
    c = content_lint(s, g, r, base)
    if r.e:
        print("Không dựng vì còn LỖI:")
        return r.done()
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        r.e.append("build cần playwright: py -m pip install playwright")
        return r.done()
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    hp = out / "cover.html"
    hp.write_text(build_html(s, g, c, base), encoding="utf-8")
    W, H = g["full_w"] * MM, g["full_h"] * MM
    with sync_playwright() as p:
        br = _launch_browser(p, args=["--allow-file-access-from-files"])
        pg = br.new_page(viewport={"width": int(W) + 1, "height": int(H) + 1}, device_scale_factor=2)
        pg.goto(hp.resolve().as_uri())
        pg.wait_for_load_state("networkidle")
        pg.evaluate("() => document.fonts.ready.then(() => true)")
        m = pg.evaluate(MEASURE_JS)
        hp.write_text("<!doctype html>" + pg.evaluate("() => document.documentElement.outerHTML"), encoding="utf-8")
        pg.pdf(path=str(out / "cover-spread.pdf"), width=f"{g['full_w']:.3f}mm", height=f"{g['full_h']:.3f}mm", print_background=True)
        fx = g["x"]["front"] * MM
        clip = {"x": fx, "y": g["bleed"] * MM, "width": g["panel_w"] * MM, "height": g["panel_h"] * MM}
        pg.screenshot(path=str(out / "front.png"), clip=clip)
        pg.evaluate("() => document.body.classList.add('guides')")
        pg.screenshot(path=str(out / "spread-guides.png"), clip={"x": 0, "y": 0, "width": W, "height": H})
        pg.evaluate("() => document.body.classList.remove('guides')")
        k = 160 / (g["panel_w"] * MM)
        th = br.new_page(viewport={"width": int(W * k) + 2, "height": int(H * k) + 2}, device_scale_factor=1)
        th.goto(hp.resolve().as_uri())
        th.wait_for_load_state("networkidle")
        th.evaluate("(k) => { document.documentElement.style.zoom = k; }", k)
        th.evaluate("() => document.fonts.ready.then(() => true)")
        th.screenshot(path=str(out / "thumb.png"), clip={"x": fx * k, "y": g["bleed"] * MM * k, "width": 160, "height": g["panel_h"] * MM * k})
        br.close()
    names = {".front .pad": "bìa 1", ".front .tbox": "khối tên sách trên bìa 1", ".back .pad": "bìa 4", ".back .blurb": "lời giới thiệu bìa 4",
             ".flap-front .pad": "tai trước", ".flap-back .pad": "tai sau"}
    for sel in m["over"]:
        r.e.append(f"Chữ tràn khỏi {names.get(sel, sel)} - rút nội dung")
    if m["title"]:
        fs_mm = m["title"]["fs"] / MM
        thumb_px = m["title"]["fs"] * 160 / m["title"]["front_w"]
        print(f"  tên sách {vn(fs_mm)} mm (~{vn(fs_mm / 0.3528, 0)} pt); ở ảnh thu nhỏ rộng 160 px chữ cao ~{vn(thumb_px, 1)} px")
        if thumb_px < 9:
            r.w.append(f"Tên sách chỉ ~{vn(thumb_px, 1)} px ở ảnh thu nhỏ 160 px - khó đọc trên sàn sách trực tuyến; rút tên hoặc tách tên phụ")
    if m["spine"]:
        if m["spine"]["over"]:
            r.e.append("Chữ gáy không vừa chiều cao gáy - rút tên trên gáy")
        elif m["spine"]["fs"] < 2.1:
            r.w.append(f"Chữ gáy {vn(m['spine']['fs'], 2)} mm (~{vn(m['spine']['fs'] / 0.3528, 1)} pt) - quá nhỏ để đọc trên kệ")
    print(f"-> {out}: cover-spread.pdf ({vn(g['full_w'], 2)} x {vn(g['full_h'])} mm, có tràn lề), spread-guides.png, front.png, thumb.png")
    r.i.append("PDF là RGB từ trình duyệt, chưa có dấu cắt/ hồ sơ màu in - hỏi nhà in quy cách tệp (CMYK, hồ sơ màu, dấu cắt); xem skill print-production")
    return r.done("")


def main():
    ap = argparse.ArgumentParser(description="Tính khổ, dựng và soát bìa sách")
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("spec")
    p.add_argument("--trim", required=True)
    p.add_argument("--pages", type=int, required=True)
    p.add_argument("--gsm", type=float, default=80)
    p.add_argument("--bulk", type=float, default=1.25)
    p.add_argument("--flap", type=float, default=0)
    p.add_argument("--bleed", type=float, default=3)
    p.add_argument("--binding", choices=("paperback", "hardcover"), default="paperback")
    p.add_argument("--spine", type=float)
    p.add_argument("--out")
    p.set_defaults(fn=cmd_spec)
    p = sp.add_parser("check")
    p.add_argument("spec")
    p.set_defaults(fn=cmd_check)
    p = sp.add_parser("build")
    p.add_argument("spec")
    p.add_argument("--out", default="out")
    p.set_defaults(fn=cmd_build)
    a = ap.parse_args()
    sys.exit(a.fn(a))


if __name__ == "__main__":
    main()
