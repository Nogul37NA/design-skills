"""Thiệp sinh nhật động khoảng 60 giây, khung dọc: tên người nhận, ảnh, hình dán, 17 cảnh, mỗi cảnh một kiểu chữ và chuyển cảnh.

    python bdaykit.py --mau thiep.json                    # ghi tệp mẫu để sửa tên, lời chúc, ảnh
    python bdaykit.py thiep.json --sheet xem.jpg --draft  # xem nhanh
    python bdaykit.py thiep.json --canh 3-5 --out thu.mp4 --draft   # chỉ dựng vài cảnh
    python bdaykit.py thiep.json --out thiep.mp4 --music nhac.mp3
    python bdaykit.py thiep.json --capcut du-an/ --name "Thiep sinh nhat"

Khoá trong tệp .json và tên các hình dán: references/canh.md
"""
import argparse
import functools
import json
import math
import os
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bdaylib as L  # noqa: E402
from bdaylib import (BLUE, GREEN, ORANGE, PINK, RED, WIN, Image, ImageDraw, blank, clamp, cv2, e_back, e_expo, e_io, e_out, fade, from_pil,  # noqa: E402
                     lerp, mix, nfc, np, over, put, seg, show)
from layerkit import IMG, Layer, common, deliver, die, load, run, show_from  # noqa: E402

FONTS = {"chu": [WIN + "seguibli.ttf"], "tieu_de": [WIN + "COOPBL.TTF", WIN + "seguibl.ttf"], "ten": [WIN + "comicbd.ttf"],
         "viet_tay": [WIN + "comicz.ttf"], "nho": [WIN + "seguibl.ttf"]}
# tên hình dán -> emoji thay thế khi thư mục hình chưa có tệp cùng tên
EMOJI = {"banh-tang": "🎂", "banh-lat": "🍰", "banh-nho": "🧁", "banh-vong": "🍩", "qua": "🎁", "dau": "🍓", "nam": "🍄", "dan": "🎸", "trong": "🥁",
         "tim": "💕", "tim-do": "❤️", "meo": "🐱", "tho": "🐰", "nai": "🦊", "gau": "🧸", "cun": "🐶", "not": "🎵", "bong": "🎈", "co-gai": "👧", "buom": "🦋",
         "keo": "🍭", "tiec": "🎉", "mat-cuoi": "😊", "hoa": "🌷"}
SAMPLE = {
    "ten": "Minh Anh", "ngay": "12.03.2004", "tuoi": "HAPPY 23", "cau": "MỌI ĐIỀU TỐT ĐẸP SẼ ĐẾN",
    "anh": ["anh-1.png", "anh-2.png", "anh-3.png", "luc-be.jpg", "anh-4.png"], "hinh": "hinh",
    "canh": [
        {"kieu": "ten"},
        {"kieu": "khung-anh", "loi": ["Happy", "Birthday", "to you"]},
        {"kieu": "vong-tron", "loi": ["CHÀO TUỔI MỚI", "luôn tươi như nắng đầu ngày", "BÌNH AN", "NHƯ", "MÂY TRỜI"]},
        {"kieu": "ban-nho", "loi": ["Happy", "Birthday", "to you"]},
        {"kieu": "hai-banh", "loi": ["GỬI THẬT NHIỀU", "YÊU THƯƠNG", "VÀO MỘT", "CHIẾC BÁNH"], "loi2": ["THẮP NẾN LÊN", "NHẮM MẮT LẠI", "ƯỚC", "ĐIỀU GÌ"]},
        {"kieu": "reo", "loi": ["YEE"]},
        {"kieu": "the-xien", "loi": ["BỐN MÙA", "ĐỀU CÓ", "BẠN BÈ", "KỀ BÊN"]},
        {"kieu": "the-xien", "loi": ["BỮA TIỆC", "NHIỀU QUÀ", "VÀ THẬT", "NHIỀU CƯỜI"], "chuyen": "chay"},
        {"kieu": "trong", "loi": ["CẢ NHÀ CÙNG", "VỖ TAY", "HÁT VANG"]},
        {"kieu": "banh-to", "loi": ["CẮT BÁNH", "THÔI NÀO", "THƠM NỨC", "CẢ NHÀ"]},
        {"kieu": "luc-be", "loi": ["NGÀY ẤY", "CÒN BÉ XÍU", "BÂY GIỜ", "LỚN THẬT RỒI"]},
        {"kieu": "bang-cheo", "loi": ["MỖI NĂM QUA", "LẠI THÊM", "MỘT ĐIỀU ĐÁNG NHỚ"]},
        {"kieu": "cuon-so", "loi": ["RỒI NĂM NAY", "MÌNH SẼ", "THẬT GIỎI"], "nhan": "CỐ LÊN", "trang": ["TRANG CŨ", "KHÉP LẠI", "TRANG MỚI", "MỞ RA"]},
        {"kieu": "trai-tim", "loi": ["LÒNG LUÔN ẤM", "VỮNG VÀNG"]},
        {"kieu": "vom-kinh", "loi": ["VÀ NHỚ", "CỨ MÃI LÀ", "CHÍNH MÌNH"], "nhan": "THƯƠNG"},
        {"kieu": "to-lich", "so": "10", "loi": ["NĂM", "NỮA", "VẪN CƯỜI", "THẾ NHÉ"]},
        {"kieu": "ket", "loi": ["BÌNH YÊN", "VÀ", "LUÔN", "RẠNG RỠ"]}],
}


def peel(im):
    """Bỏ viền đen dày bao ngoài emoji của Windows 10, giữ nét đen bên trong."""
    dark = ((im[..., :3].max(2) < 46) | (im[..., 3] < 128)).astype(np.uint8)
    n, lab = cv2.connectedComponents(np.pad(dark, 1, constant_values=1), connectivity=4)
    core = (lab[1:-1, 1:-1] != lab[0, 0]).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(core, connectivity=8)
    if n < 2: return im
    core = np.isin(lab, [i for i in range(1, n) if st[i, 4] > 60]).astype(np.uint8)
    if core.sum() < 0.3 * (im[..., 3] > 127).sum(): return im     # hình vốn đã đen
    m = cv2.GaussianBlur(cv2.erode(core, np.ones((3, 3), np.uint8)) * 255, (0, 0), 1.0)
    return L.masked(im, m)


class Kit:
    def __init__(self, sp, base, W, H, model="u2net"):
        self.sp, self.base, self.W, self.H, self.model = sp, base, W, H, model
        self.name = nfc(sp.get("ten", "")).strip()
        if not self.name: die("tệp mô tả thiếu 'ten' (tên người nhận)")
        self.dir = base / sp.get("hinh", "hinh")
        own = {k: str(base / v) for k, v in sp.get("font", {}).items()}
        fs = {**FONTS, **{k: [v] for k, v in own.items()}}
        for k, v in own.items():
            if k not in FONTS: die(f"font: khoá '{k}' lạ, chỉ có {', '.join(FONTS)}")
            if not Path(v).is_file(): die(f"không thấy font {v}")
        self.f = {k: next((p for p in v if Path(p).is_file()), "") for k, v in fs.items()}
        self.photos = [base / p for p in sp.get("anh", []) if p]
        for p in self.photos:
            if not p.is_file(): die(f"không thấy ảnh {p}. Chưa có ảnh thì để 'anh': []")
        self.wp = L.Warp(W, H)

    def font(self, key, text):
        """Font theo vai; thiếu chữ có dấu thì lùi về font đậm có đủ dấu."""
        p = self.f[key]
        bad = L.missing(p, nfc(text)) if p else []
        if bad and key in self.sp.get("font", {}): die(f"font {Path(p).name} không có chữ: {' '.join(bad)}")
        return p if p and not bad else FONTS["nho"][0]

    def text(self, tx, size, color, maxw=0.9, key="chu", **kw):
        return L.Line(tx, self.font(key, tx), size * self.W, color, maxw * self.W, **kw)

    @functools.lru_cache(None)
    def raw(self, name):
        """Hình dán theo tên: tệp trong thư mục hình, không có thì emoji."""
        for d in (self.dir, self.base):
            for e in ("", ".png", ".webp"):
                p = d / (name + e)
                if p.is_file() and p.suffix.lower() in IMG: return L.crop(load(p, keep=True))
        if name not in EMOJI: die(f"không thấy hình '{name}' trong {self.dir}")
        f = Path(WIN + "seguiemj.ttf")
        if not f.is_file(): die(f"chưa có hình '{name}': đặt {name}.png (nền trong suốt) vào {self.dir}")
        ft = L.ImageFont.truetype(str(f), 420)
        im = Image.new("RGBA", (760, 700), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((380, 330), EMOJI[name], font=ft, anchor="mm", embedded_color=True)
        return L.crop(peel(from_pil(im)))

    @functools.lru_cache(None)
    def pic(self, name, w=0, h=0, line=0.0, soft=0.008):
        """Hình dán rộng w hoặc cao h (phần của bề ngang), kèm viền trắng và bóng."""
        im = self.raw(name)
        if w and h: w, h = (w, 0) if im.shape[1] / im.shape[0] > w / h else (0, h)
        return L.sticker(L.resize(im, w * self.W if w else None, h * self.W if h else None), line * self.W, soft=soft * self.W)

    @functools.lru_cache(None)
    def person(self, i, h, w=0.0, line=0.0, spare="gau"):
        """Ảnh thứ i tách nền, cao h (phần của bề ngang). Chưa có ảnh thì dùng hình dán spare."""
        if not self.photos: return self.pic(spare, w or 0.6, h, line or 0.006)
        a = L.resize(self.cut(i), h=h * self.W)
        if w and a.shape[1] > w * self.W: a = L.resize(a, w * self.W)
        return L.sticker(a, line * self.W, soft=0.012 * self.W)

    @functools.lru_cache(None)
    def cut(self, i):
        """Ảnh thứ i đã tách nền ở cỡ gốc; chưa có ảnh thì None."""
        if not self.photos: return None
        p = self.photos[i % len(self.photos)]
        im = Image.open(p)
        if im.mode in ("RGBA", "LA", "P") and np.array(im.convert("RGBA"))[..., 3].min() < 40: a = load(p)
        else:
            own = p.with_name(p.stem + "-tach.png")
            if not own.is_file():
                try: from rembg import new_session, remove
                except ImportError: die(f"{p.name} chưa tách nền. Đưa PNG tách nền, hoặc cài: python -m pip install rembg onnxruntime")
                print(f"  tách nền {p.name}...")
                remove(L.Image.open(p).convert("RGB"), session=new_session(self.model)).save(own)
            a = load(own)
        return L.crop(a)

    def square(self, i, w, h):
        """Ảnh chữ nhật có nền gốc, cắt vừa khung (cho khung ảnh in)."""
        from layerkit import cover
        if not self.photos:
            bg = L.grad(round(w * self.W), round(h * self.W), [(0, "#FFE1EA"), (1, "#FFC7D9")])
            g = self.pic("gau", w * 0.7, h * 0.8)
            return put(bg, g, bg.shape[1] / 2, bg.shape[0] * 0.55)
        a = load(self.photos[i % len(self.photos)])
        if a[..., 3].min() < 40:
            bg = L.grad(round(w * self.W), round(h * self.W), [(0, "#FDEFF3"), (1, "#FFD3E2")])
            g = L.resize(L.crop(a), h=h * self.W * 0.94)
            return put(bg, g, bg.shape[1] / 2, bg.shape[0] - g.shape[0] / 2)
        return cover(a, round(w * self.W), round(h * self.W), 0.3)

    def item(self, out, im, x, y, t=0.0, t0=None, how="bat", d=0.32, sway=0.0, hz=0.8, bob=0.0, pulse=0.0, rot=0.0, z=1.0, k=1.0, foot=True, ph=0.0):
        """Đặt hình dán có tâm (x, y) phần khung. how: cách vào khung từ giây t0. sway: lắc quanh chân; bob: nhấp nhô; pulse: phồng nhẹ."""
        W, H = self.W, self.H
        dx = dy = 0.0
        if t0 is not None:
            p = seg(t, t0, t0 + d)
            if t < t0: return out
            if how == "bat": z *= max(0.02, e_back(p))
            elif how == "len": dy = (1 - e_back(p)) * (H * (1 - y) + im.shape[0] * 0.6)
            elif how == "roi": dy = -(1 - e_out(p)) * (H * y + im.shape[0])
            elif how == "trai": dx = -(1 - e_out(p)) * (W * x + im.shape[1] * 0.6)
            elif how == "phai": dx = (1 - e_out(p)) * (W * (1 - x) + im.shape[1] * 0.6)
            elif how == "mo": k *= p
            elif how == "lao":   # lao từ gần ra xa, lắc rồi đứng
                z *= mix(2.2, 1, e_out(p)); k *= min(1, p * 2); rot += 26 * L.damped(t - t0, 2.2, 5)
        g = rot + sway * math.sin(2 * math.pi * (hz * t + ph))
        if foot and sway:
            h = im.shape[0] * z / 2
            dx += math.sin(math.radians(g)) * h
            dy += (1 - math.cos(math.radians(g))) * h
        dy += bob * W * math.sin(2 * math.pi * (hz * t + ph + 0.25))
        z *= 1 + pulse * math.sin(2 * math.pi * (hz * t + ph))
        return put(out, im, x * W + dx, y * H + dy, z, None, g, k)

    # các mảnh dùng ở nhiều cảnh
    @functools.lru_cache(None)
    def card(self, w, h, edge="#F3EFD2", fill="#FFC3DA"):
        """Khung ảnh bo góc viền kem, bên trong hồng, có bề dày ở mép phải."""
        W = self.W
        n = round(0.03 * W)
        out = blank(round(w * W) + 2 * n, round(h * W) + 2 * n)
        cx, cy = out.shape[1] / 2, out.shape[0] / 2
        put(out, L.rounded(w * W, h * W, 0.07 * W, "#6E6A62"), cx + 0.012 * W, cy)
        put(out, L.rounded(w * W, h * W, 0.07 * W, edge), cx, cy)
        a = L.rounded((w - 0.07) * W, (h - 0.07) * W, 0.05 * W, "#FFFFFF")
        s = L.masked(L.silk(a.shape[1], a.shape[0], fill, "#FFEAF2", 9), a[..., 3])
        return put(out, s, cx, cy)

    @functools.lru_cache(None)
    def side_text(self, color, k, word="HAPPY BIRTHDAY "):
        """Cột chữ dọc chạy hai bên khung, cao gấp đôi để cuộn."""
        f = L.face(self.font("nho", word), 0.24 * self.W)
        w = round(f.getlength(word))
        n = math.ceil(self.H / w) + 2
        im = Image.new("RGBA", (w * n, round(0.24 * self.W)), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((0, 0.12 * self.W), word * n, font=f, fill=color, anchor="lm")
        return fade(from_pil(im.rotate(90, expand=True)), k), w

    def sides(self, out, t, color="#8ED38A", k=0.6, v=0.10):
        im, w = self.side_text(color, k)
        for x, s in ((0.075, 1), (0.925, -1)):
            off = (t * v * self.W * s) % w
            put(out, im if s > 0 else im[::-1, ::-1], x * self.W, self.H / 2 - w / 2 + off, 1)
        return out

    @functools.lru_cache(None)
    def bg(self, kind):
        W, H = self.W, self.H
        if self.sp.get("nen", {}).get(kind):
            from layerkit import cover
            a = cover(load(self.base / self.sp["nen"][kind]), W, H)
            a[..., 3] = 255
            return a
        if kind == "troi": return over(L.grad(W, H, [(0, "#2F8DE8"), (0.35, "#56ACF3"), (0.62, "#A9D8FA"), (1, "#E9F6FF")]), L.sun(W, H, 0.12, 0.0, 0.72))
        if kind == "lua-hong": return L.silk(W, H)
        if kind == "ca-ro": return L.gingham(W, H)
        if kind == "dau":
            out = blank(W, H, "#FFFFFF")
            for i in range(12):
                p = round((i + 0.4) * W * 0.19)
                if p < W: cv2.line(out, (p, 0), (p, H), (255, 214, 224, 255), max(1, round(W * 0.004)), cv2.LINE_AA)
                if p < H: cv2.line(out, (0, p), (W, p), (255, 214, 224, 255), max(1, round(W * 0.004)), cv2.LINE_AA)
            d = self.pic("dau", 0.21, 0.21, 0, 0)
            for i, (x, y) in enumerate(((.1, .04), (.47, .02), (.88, .07), (.28, .15), (.68, .17), (.02, .24), (.92, .30), (.25, .34), (.6, .38), (.04, .52), (.95, .56), (.08, .78), (.93, .80), (.5, .7))):
                put(out, d, x * W, y * H, 1, None, (i * 37) % 50 - 25, 0.72)
            return out
        if kind == "no-xanh": return L.plaid(W, H)
        if kind == "hong": return L.grad(W, H, [(0, "#FFA9C6"), (0.5, "#FFB6CC"), (1, "#FFC9D6")])
        if kind == "net-banh":
            out = L.grad(W, H, [(0, "#FFB3CB"), (1, "#FFC4D3")])
            for i, (n, x, y, w, r) in enumerate((("banh-nho", .60, .17, .34, 0), ("banh-lat", .13, .19, .32, -8), ("banh-tang", .90, .38, .32, 4), ("banh-lat", .90, .68, .30, 8),
                                                 ("dau", .06, .56, .20, -14), ("banh-tang", .20, .88, .32, -4), ("banh-nho", .82, .90, .28, 6), ("banh-nho", .28, .02, .24, 10))):
                put(out, L.outline_of(self.pic(n, w, w, 0, 0), "#E2405C", max(1, round(W * 0.0016))), x * W, y * H, 1, None, r, 0.8)
            return out
        if kind == "xanh": return L.facets(W, H)
        die(f"nền '{kind}' không có")

    def deco(self, key, fn):
        """Nhớ hình đã vẽ."""
        if not hasattr(self, "_deco"): self._deco = {}
        if key not in self._deco: self._deco[key] = fn()
        return self._deco[key]


def need(s, n):
    v = [nfc(x) for x in s.get("loi", [])]
    if len(v) < n: die(f"cảnh '{s['kieu']}' cần {n} dòng trong 'loi', mới có {len(v)}")
    return v


# ------------------------------------------------------------------ 17 cảnh. Mỗi hàm trả draw(t) ra khung hình kín
def sc_name(k, s):
    W, H = k.W, k.H
    parts = k.name.split()
    f = k.font("ten", k.name)
    wide = L.face(f, 100).getlength
    cuts = [[" ".join(parts[:i]), " ".join(parts[i:])] for i in range(1, len(parts))]
    rows = min(cuts, key=lambda r: max(map(wide, r))) if cuts else parts       # hai dòng dài gần bằng nhau
    size = [min(0.25, 0.64 * 100 / wide(r)) for r in rows]
    ims = [L.balloon(r, f, min(z, min(size) * 1.25) * W, c, 0.64 * W) for r, z, c in zip(rows, size, ("#FF86C2", "#B26BF2"))]
    gap = 0.105 * H * max(0.62, min(1, min(size) / 0.2))
    hb = k.text("Happy Birthday", 0.066, "#FFFFFF", 0.6, "nho", soft=0.05)
    info = [k.text(x, z, "#FFFFFF", 0.55, "nho", soft=0.06) for x, z in ((nfc(k.sp.get("ngay", "")), .034), (nfc(k.sp.get("tuoi", "")), .034), (nfc(k.sp.get("cau", "")), .032))]
    def span(ln): return ln.whole().shape[1] / 2 - 0.01 * W
    sky = k.bg("troi")
    cl = L.clouds(W, H, 0.40, 0.72)
    ground = L.grass(W, H, 0.84)
    front = L.grass(W, H, 0.90, 7, 0.85, False)
    rb, pl, fl = L.rainbow(0.62 * W), L.plane(0.25 * W), L.flourish(0.16 * W)
    bb, bb2 = L.bubble(0.135 * W), L.bubble(0.09 * W)
    PATH = [(0.0, .64, 1.06, -10), (.4, .60, .93, -8), (.7, .47, .80, -2), (1.0, .39, .725, 5), (1.3, .42, .70, 3), (1.6, .55, .655, 0), (1.9, .74, .595, 0), (2.2, .87, .55, 0),
            (2.42, .87, .50, 0), (2.62, .60, .36, 0), (2.85, .5, .285, 0), (3.1, .5, .29, 0)]

    def draw(t):
        cam = e_io(seg(t, 2.36, 2.80))
        out = L.camera(sky, mix(1.75, 1, cam), 0, mix(0.32, 0, cam), mix(0.34, 0, cam))
        lo = (1 - cam) * 0.95            # cả cảnh trồi lên theo máy quay
        I = functools.partial(k.item, out)
        if cam > 0:
            put(out, cl, W / 2 + W * 0.01 * math.sin(t * 0.5), (0.5 + lo * 0.8) * H)
            put(out, ground, W / 2, (0.5 + lo) * H)
            p = e_io(seg(t, 3.35, 4.3))
            if p > 0: put(out, L.masked(rb, np.repeat((np.clip((p * 1.15 - np.linspace(0, 1, rb.shape[1])[None]) / 0.15, 0, 1) * 255).astype(np.uint8), rb.shape[0], 0)), 0.58 * W, 0.58 * H)
            I(k.pic("dan", 0, 0.92), 0.86, 0.66 + lo, t, sway=7, hz=0.42, rot=2)
            I(k.pic("nam", 0.31), 0.35, 0.70 + lo, t, sway=2, hz=0.5)
            I(k.pic("nam", 0.19), 0.09, 0.84 + lo, t, sway=4, hz=0.9)
            I(k.pic("nam", 0.13), 0.27, 0.86 + lo, t, sway=4, hz=0.9, ph=0.4)
            I(k.person(0, 0.72, 0.62), 0.66, 0.72 + lo, t, sway=0.8, hz=0.4)
            put(out, front, W / 2, (0.5 + lo) * H)
            I(k.pic("trong", 0.24), 0.31, 0.90 + lo, t, pulse=0.03, hz=1.7)
            for i, (x, y, h) in enumerate(((.83, .53, 0), (.95, .46, .5))):
                I(L.tint(k.pic("not", 0.055, 0, 0, 0), ("#F7E51E", "#FF4B2E")[i]), x + 0.03 * math.sin(t * 2 + i), y + 0.025 * math.sin(t * 1.5 + i * 2) + lo, t, rot=12 * math.sin(t * 2.4 + i))
            I(bb, 0.93, 0.10 + lo * 0.6, t, bob=0.008, hz=0.4)
            I(k.pic("banh-lat", 0.17, 0.17), 0.95, 0.10 + lo * 0.6, t, sway=5, hz=0.5)
            I(bb2, 0.20, 0.565 + lo, t, bob=0.008, hz=0.5)
            I(k.pic("banh-nho", 0.11, 0.11), 0.20, 0.565 + lo, t, sway=8, hz=0.5, foot=False)
            I(pl, 0.15 + 0.012 * math.sin(t * 1.3), 0.385 + lo * 0.8, t, bob=0.008, hz=0.5)
            I(fl, 0.50, 0.42 + lo * 0.6, t, pulse=0.05, hz=0.7)
            for i in range(5):
                q = (t * 0.22 + i * 0.2) % 1
                put(out, k.deco("hz", lambda: L.heart(0.035 * W, "#FFFFFF")), (0.62 + 0.07 * (i % 3)) * W, (0.52 - 0.10 * q + lo) * H, 0.6 + (i % 2) * 0.5, None, 0, 0.45 * math.sin(math.pi * q))
        x, y, g = lerp(t, PATH)
        z = mix(1.25, 1.0, cam)
        tot = gap * (len(ims) - 1)
        for i, im in enumerate(ims):
            wob = 2.2 * math.sin(t * 2.1 + i)
            put(out, im, (x + (0.02 if i else 0)) * W, y * H + (i * gap - tot / 2) * z, z, None, g + wob * 0.5)
        if t > 2.7:
            q = (t - 2.7) % 1.25
            put(out, L.brush_heart(0.095 * W, e_io(seg(q, 0, 0.45)), seed=int(t * 12)), 0.885 * W, 0.375 * H, 1, None, 0, 1 - seg(q, 0.9, 1.2))
            L.twinkle(out, t, (0.72 * W, 0.28 * H, 0.95 * W, 0.42 * H), 7, 4, 0.06 * W)
            L.twinkle(out, t, (0.24 * W, 0.62 * H, 0.46 * W, 0.70 * H), 6, 9, 0.03 * W)
        show(out, hb, 0.5 * W, 0.142 * H, t - 4.15, "soc")
        if info[0].text: show(out, info[0], (0.40 * W - span(info[0]) if info[1].text else 0.5 * W), 0.425 * H, t - 4.6, "mo")
        if info[1].text: show(out, info[1], 0.60 * W + span(info[1]), 0.425 * H, t - 4.75, "mo")
        if info[2].text: show(out, info[2], 0.5 * W, 0.462 * H, t - 4.9, "quet")
        return out
    return draw


def title2(k, s, sub):
    """Hai dòng tiêu đề to và dòng nhỏ, dùng ở khung-anh và ban-nho."""
    v = need(s, 3)
    kw = dict(key="tieu_de", shear=0.2, hard=(0.030, 0.022, "#FFFFFF"), soft=0.02)
    a, b = (k.text(x, 0.205, "#E8191F", 0.80, track=0.02, **kw) for x in v[:2])
    size = min(a.size, b.size * 1.12) / k.W
    a = k.text(v[0], size, "#E8191F", 0.80, track=0.02, **kw)
    kw["hard"] = (0.05, 0.03, sub[1])
    return a, b, k.text(v[2], 0.105, sub[0], 0.6, track=0.04, **kw)


def sc_frame(k, s):
    W, H = k.W, k.H
    a, b, c = title2(k, s, ("#FFFFFF", "#F46A8E"))
    bg = over(k.bg("lua-hong"), L.rays(W, H, 0.5 * W, 0.62 * H, 6, 26, 0.55, 0.55))
    im, d = L.sketch(W, 0.34 * H)
    for x, y, r in ((-.02, .02, .19), (.16, -.02, .22), (.42, -.10, .22), (.62, -.12, .2)): d.ellipse([(x - r) * 2 * W, (y - r) * 2 * W, (x + r) * 2 * W, (y + r) * 2 * W], fill="#F6F4F2")
    put(bg, L.done(im), W / 2, 0.17 * H)
    plate = L.rounded(0.60 * W, 0.12 * W, 0.02 * W, "#F3EFD2")
    nm = k.text(k.name, 0.074, "#E0248C", 0.35, "viet_tay")
    wing = k.deco("tim-canh", lambda: L.outline_of(k.pic("tim", 0.16, 0, 0, 0), "#F08BA4", 1))
    dur = s["giay"]

    def draw(t):
        out = bg.copy()
        I = functools.partial(k.item, out)
        I(k.card(0.84, 0.96), 0.55, 0.735, t, 0.10, "len", 0.35)
        I(wing, 0.17, 0.27, t, bob=0.01)
        I(k.pic("tho", 0.24, 0, 0.01), 0.32, 0.42, t, 0.05, "bat", sway=5, hz=0.9)
        I(L.tint(k.pic("not", 0.16, 0, 0, 0), "#E3B5FF"), 0.93, 0.60, t, 0.75, "mo", sway=8, hz=0.6)
        I(k.person(1, 0.90, 0.78), 0.50, 0.665, t, 0.0, "len", 0.01, sway=0.7, hz=0.4)
        I(k.pic("nai", 0.25, 0, 0.008), 0.89, 0.79, t, 0.15, "phai", sway=6, hz=1.0)
        I(plate, 0.48, 0.905, t, 0.28, "len", 0.4, rot=2)
        nmy = 0.905 * H + (1 - e_out(seg(t, 0.28, 0.68))) * 0.12 * H
        if t > 0.28: put(out, nm.whole(), 0.48 * W, nmy, 1, None, 2)
        for i, (x, y, w) in enumerate(((.17, .865, .13), (.27, .885, .085), (.71, .895, .085), (.81, .885, .13))):
            I(k.pic("tim-do", w, 0, 0.006), x, y, t, 0.85 + i * 0.06, "bat", sway=9, hz=1.1, ph=i * 0.3)
        I(k.pic("qua", 0.28), 0.09, 0.95, t, 0.0, "len", 0.3, rot=-8)
        I(k.pic("qua", 0.26), 0.94, 0.955, t, 0.0, "len", 0.3, rot=8)
        I(k.pic("tim", 0.22, 0, 0.012), 0.86, 0.265, t, pulse=0.07, hz=1.4, rot=8)
        I(k.pic("tim", 0.20), 0.13, 0.56, t, 0.80, "lao", 0.3, pulse=0.05, hz=1.4)
        for i in range(6):
            q = (t * 0.35 + i / 6) % 1
            put(out, k.deco("hp", lambda: L.heart(0.02 * W, "#FF9FBC")), (0.22 + 0.05 * i) * W, (0.44 - 0.12 * q) * H, 1, None, 0, 0.8 * math.sin(math.pi * q))
        again = min(2.28, dur * 0.5)
        for ln, x, y in ((a, .5, .132), (b, .5, .222)):
            show(out, ln, x * W, y * H, t + 0.05 if t < again else t - again, "khep" if t < again else "bung")
        q = seg(t, dur - 1.15, dur - 0.75)
        if 0 < q < 1: over_to(out, k.wp.dust(show(blank(W, H), c, 0.53 * W, 0.312 * H, 9), 0.55 * math.sin(math.pi * q), 0.02, -0.06, 0.05))
        else: show(out, c, 0.53 * W, 0.312 * H, t - 1.2, "dan")
        return out
    return draw


def over_to(out, lay):
    out[:] = over(out, lay)
    return out


def sc_circle(k, s):
    W, H = k.W, k.H
    v = need(s, 5)
    a = k.text(v[0], 0.105, "#FFFFFF", 0.78, stroke=0.13, sc="#0B0B0B", soft=0.03)
    ar = k.text(v[1], 0.058, BLUE, 0.80, "viet_tay")
    c1, c2, c3 = k.text(v[2], 0.125, PINK, 0.72, soft=0.02), k.text(v[3], 0.095, PINK, 0.5, soft=0.02), k.text(v[4], 0.10, BLUE, 0.6, soft=0.02)
    bg = k.bg("ca-ro").copy()
    ground = L.grass(W, H, 0.885, 3, 0.0)
    n = round(0.80 * W)
    sky = L.resize(over(L.grad(W, H, [(0, "#2E86E4"), (0.6, "#68B6F5"), (1, "#D6EDFF")]), over(L.clouds(W, H, 0.35, 0.75, 4), L.sun(W, H, 0.22, 0.22, 0.9))), n)[round(n * 0.38):round(n * 0.38) + n]
    m = np.array(Image.fromarray(L.cv2.circle(np.zeros((n * 2, n * 2), np.uint8), (n, n), n - 2, 255, -1)).resize((n, n), Image.LANCZOS))
    disc = L.masked(sky, m)
    fz = L.heart(0.115 * W, "#FF5C8A", 0.018 * W)
    chum = k.person(2, 0.60, 0.62, 0.008) if s.get("dung_anh") else k.pic(s.get("ban", "meo"), 0.50, 0.55, 0.008)
    sw = min(2.62, s["giay"] * 0.57)      # lúc đổi sang ba dòng sau

    def draw(t):
        out = bg.copy()
        I = functools.partial(k.item, out)
        x = lerp(t, [(0.12, -0.45), (0.38, 0.02), (0.62, 0.03), (0.98, 0.50), (1.3, 0.47), (9, 0.47)])[0]
        g = lerp(t, [(0, -30), (0.6, -16), (1.0, -9), (1.35, 4), (2.6, 0), (9, 0)])[0]
        I(disc, x, 0.695, t, rot=g * 0.4)
        put(out, ground, W / 2, H / 2)
        L.twinkle(out, t, (0.05 * W, 0.6 * H, 0.95 * W, 0.95 * H), 14, 2, 0.016 * W)
        lean = 13 * math.sin(math.pi * seg(t, sw + 0.75, sw + 1.55)) * -1
        I(chum, x, 0.735, t, rot=g + lean, sway=3, hz=0.55)
        if t > 0.18: I(fz, 0.18, 0.515, t, 0.18, "bat", pulse=0.10, hz=1.3)
        I(k.pic("banh-lat", 0.32, 0.30), 0.90, 0.925, t, 0.1, "len", 0.3, rot=-6)
        for i in range(3): I(k.pic("buom", 0.055, 0, 0, 0), (0.12 + i * 0.13 + 0.03 * math.sin(t * 2 + i)), 0.90 + 0.02 * math.sin(t * 3 + i * 2), t, rot=20 * math.sin(t * 7 + i))
        q = seg(t, sw - 0.18, sw + 0.26)
        if q < 1:
            lay = out if q <= 0 else blank(W, H)
            show(lay, a, 0.5 * W, 0.135 * H, t - 0.10, "cuon")
            k.item(lay, k.pic(s.get("ban2", "gau"), 0.34, 0.30, 0.004), 0.56, 0.345, t, 0.78, "bat", sway=4, hz=0.7)
            if t > 0.82: L.arc(lay, ar, 0.54 * W, 0.40 * H, 0.33 * W, t=t - 0.82)
            if q > 0: over_to(out, k.wp.wisp(lay, q))
        show(out, c1, 0.49 * W, 0.135 * H, t - sw - 0.18, "mo")
        show(out, c2, 0.56 * W, 0.190 * H, t - sw - 0.62, "go")
        show(out, c3, 0.55 * W, 0.262 * H, t - sw - 1.05, "bay")
        return out
    return draw


def sc_buddy(k, s):
    W, H = k.W, k.H
    a, b, c = title2(k, s, (GREEN, "#FFFFFF"))
    bg = k.bg("dau").copy()
    put(bg, L.heart(0.08 * W, "#FFC1D4"), 0.92 * W, 0.86 * H)
    halo = k.deco("vong", lambda: _halo(W))
    dur = s["giay"]
    big = k.person(3, 1.05, 0.80, 0.008) if s.get("dung_anh") else k.pic(s.get("ban", "meo"), 0.66, 0.80, 0.0)
    fog = L.smoke(W, H, 0.86, 3, 0.9)

    def draw(t):
        out = bg.copy()
        I = functools.partial(k.item, out)
        I(k.card(0.84, 0.86), 0.55, 0.735, t, rot=0)
        for i, (x, y, w) in enumerate(((.14, .90, .12), (.25, .915, .08), (.78, .90, .12))): I(k.deco("he", lambda: L.heart(0.06 * W, "#FFA9C2")), x, y, t, z=w * 8, pulse=0.05, ph=i * 0.3)
        g = lerp(t, [(0, 0), (0.7, 0), (1.05, -7), (1.6, -8), (2.4, 0), (3.0, 3), (dur, 0)])[0]
        I(big, 0.46, 0.655, t, rot=g * 0.7, sway=1.5, hz=0.5)
        put(out, halo, (0.46 + g * 0.006) * W, (0.655 - big.shape[0] / H * 0.54 + 0.004 * math.sin(t * 4)) * H, 1, None, g + 4 * math.sin(t * 3))
        put(out, fog, W / 2, H / 2)
        I(k.pic(s.get("mon", "banh-vong"), 0.44, 0.40, 0.006), 0.42, 0.895, t, rot=-10, pulse=0.02, hz=0.9)
        I(k.pic("qua", 0.17), 0.47, 0.035, t, sway=9, hz=0.8, foot=False)
        again = min(2.42, dur * 0.5)
        for ln, x, y in ((a, .5, .132), (b, .5, .222)):
            show(out, ln, x * W, y * H, t + 0.02 if t < again else t - again, "khep" if t < again else "bung")
        show(out, c, 0.50 * W, 0.312 * H, t - 1.25, "dan")
        return out
    return draw


def _halo(W):
    im, d = L.sketch(0.36 * W, 0.12 * W, 3)
    d.ellipse([20, 20, im.width - 20, im.height - 20], outline="#FFE58A", width=round(0.05 * W))
    d.ellipse([20, 20, im.width - 20, im.height - 20], outline="#FFFBE0", width=round(0.02 * W))
    return L.sticker(L.done(im, 3), 0, soft=0.012 * W, k=0.25)


def sc_cakes(k, s):
    W, H = k.W, k.H
    v, v2 = need(s, 4), [nfc(x) for x in s.get("loi2", [])]
    if len(v2) < 4: die("cảnh 'hai-banh' cần 4 dòng trong 'loi2'")
    A = [k.text(v[0], 0.072, ORANGE, .6), k.text(v[1], 0.115, ORANGE, .78), k.text(v[2], 0.072, GREEN, .5), k.text(v[3], 0.125, GREEN, .74)]
    B = [k.text(v2[0], 0.098, GREEN, .7), k.text(v2[1], 0.105, GREEN, .8), k.text(v2[2], 0.13, ORANGE, .46), k.text(v2[3], 0.13, ORANGE, .5)]
    bg, fog = k.bg("no-xanh"), L.smoke(W, H, 0.80, 5, 1.0)
    gar, flag = L.garland(W), L.bunting(W, ["HAPPY", "BIRTHDAY"], k.font("nho", "HAPPY"))
    ball = L.sticker(over_center(L.bubble(0.085 * W), L.tint(L.heart(0.045 * W, "#FFFFFF"), "#FFFFFF"), "#FFA6C8"), 0)
    cut = min(2.78, s["giay"] * 0.43)

    def draw(t):
        out = bg.copy()
        I = functools.partial(k.item, out)
        I(L.tint(k.pic("not", 0.15, 0, 0, 0), "#E7BDF7"), 0.94, 0.08, t, 0.3, "mo", sway=10, hz=0.6)
        if t < cut:
            up = e_out(seg(t, 0.1, 0.6))
            for i, (x, im) in enumerate(gar): put(out, im, x + 0.02 * W * math.sin(t * 1.8 + i), im.shape[0] * (up - 0.5), 1, None, 5 * math.sin(t * 1.8 + i))
        else:
            q = seg(t, cut, cut + 0.3)
            put(out, flag, W / 2, flag.shape[0] * (e_out(q) - 0.5), 1, None, 1.6 * math.sin(t * 2.2))
        off = e_io(seg(t, cut - 0.05, cut + 0.30)) * 0.9
        if off < 0.9: I(k.pic(s.get("banh1", "banh-lat"), 0.70, 0.62), 0.46 + off, 0.77, t, 0.0, "len", 0.28, pulse=0.015, hz=0.8, rot=3 * math.sin(t * 1.6))
        if t > cut: I(k.pic(s.get("banh2", "banh-tang"), 0.62, 0.66), 0.49, 0.755, t, cut + 0.06, "len", 0.34, pulse=0.015, hz=0.8)
        put(out, fog, W / 2 + 0.01 * W * math.sin(t), H / 2)
        I(ball, 0.13, 0.835, t, bob=0.012, hz=0.5)
        for i in range(4):
            q = (t * 0.5 + i / 4) % 1
            put(out, k.deco("hp2", lambda: L.heart(0.014 * W, "#FF9FC4")), (0.10 + 0.03 * i) * W, (0.80 - 0.08 * q) * H, 1, None, 0, math.sin(math.pi * q))
        if t < cut + 0.02:
            show(out, A[0], .46 * W, .185 * H, t - 0.20, "dan"); show(out, A[1], .5 * W, .258 * H, t - 0.95, "go")
            show(out, A[2], .53 * W, .330 * H, t - 1.70, "bat"); show(out, A[3], .5 * W, .398 * H, t - 2.18, "ma")
        else:
            show(out, B[0], .5 * W, .188 * H, t - cut, "dan"); show(out, B[1], .5 * W, .264 * H, t - cut - 0.60, "go")
            show(out, B[2], .30 * W, .355 * H, t - cut - 1.95, "truot"); show(out, B[3], .64 * W, .438 * H, t - cut - 2.15, "truot")
        return out
    return draw


def over_center(base, im, color):
    """Quả bóng trong màu hồng có trái tim trắng ở giữa."""
    g = over(L.tint(cv2.GaussianBlur(base[..., 3] // 2 + (base[..., 3] > 6).astype(np.uint8) * 110, (0, 0), 1.2), color), base)
    return put(g, im, g.shape[1] / 2, g.shape[0] / 2)


def sc_shout(k, s):
    W, H = k.W, k.H
    ln = k.text(need(s, 1)[0], 0.34, "#FFFFFF", 0.70, "ten", stroke=0.10, sc="#4F565E", stroke2=0.06, sc2="#FFFFFF", track=0.03)
    bg, ry = k.bg("hong"), L.rays(W, H, W / 2, 0.55 * H, 4, 44, 0.50, 0.7)
    egg = L.tint(L.rounded(0.62 * W, 0.80 * W, 0.31 * W, "#FFFFFF"), "#FFE3EC", 0.45)
    im, d = L.sketch(0.16 * W, 0.16 * W, 3)
    for i in range(4):
        g, n = math.radians(200 + i * 24), im.width
        d.line([(n + n * .55 * math.cos(g), n + n * .55 * math.sin(g)), (n + n * .92 * math.cos(g), n + n * .92 * math.sin(g))], fill="#FFFFFF", width=round(n * 0.12))
        d.line([(n + n * .55 * math.cos(g), n + n * .55 * math.sin(g)), (n + n * .92 * math.cos(g), n + n * .92 * math.sin(g))], fill="#111111", width=round(n * 0.05))
    pop = L.done(im, 3)

    def draw(t):
        out = bg.copy()
        put(out, egg, 0.5 * W, 0.66 * H)
        if int(t * 12) % 2 == 0 or t > 0.4: put(out, ry, W / 2, H / 2, 1 + 0.03 * math.sin(t * 20))
        x, y, z, g = lerp(t, [(0.0, 1.15, .62, .55, -14), (0.12, .84, .64, .75, -10), (0.28, .68, .78, 1.0, -4), (0.45, .52, .82, 1.08, 3), (0.9, .55, .82, 1.08, -4)])
        k.item(out, k.pic(s.get("ban", "nai"), 0.80, 0.80, 0.008), x, y, t, rot=g, z=z, sway=3, hz=1.6)

        def st(i, n):
            p = seg(t, 0.02 + i * 0.07, 0.24 + i * 0.07)
            return (1 - p) * 0.1 * W, (1 - e_back(p)) * 0.12 * H, max(0.02, e_back(p)), (1 - p) * 40 + 7 * math.sin(t * 9 + i), min(1, p * 2) if p > 0 else 0
        ln.draw(out, 0.5 * W, 0.315 * H, 0, st)
        if t > 0.32:
            for x, y, g in ((.13, .175, 0), (.88, .43, 180)): put(out, pop, x * W, y * H, 1 + 0.15 * math.sin(t * 22), None, g)
        return out
    return draw


def sc_tilt(k, s):
    """Tấm thẻ nghiêng bốn dòng. Lần chẵn thì lật trái phải."""
    W, H = k.W, k.H
    v = need(s, 4)
    m = -1 if s.get("trai", s["_lan"] % 2 == 0) else 1
    ls = [k.text(x, 0.092, c, 0.47) for x, c in zip(v, (GREEN, GREEN, ORANGE, ORANGE))]
    z = min(x.size for x in ls) / W
    ls = [k.text(x, max(z, min(z * 1.12, 0.092)), c, 0.47) for x, c in zip(v, (GREEN, GREEN, ORANGE, ORANGE))]
    bg = k.bg("hong").copy()
    c = L.corner(0.42 * W)
    if m > 0: put(bg, c, 0.21 * W, 0.21 * W)
    else: put(bg, c[:, ::-1], 0.79 * W, 0.21 * W)
    card = L.sticker(put(L.rounded(0.62 * W, 0.80 * W, 0.004 * W, "#F4E4FA"), L.rounded(0.56 * W, 0.74 * W, 0.002 * W, "#F0BEDF"), 0.31 * W, 0.40 * W), 0, soft=0.01 * W)
    rng = np.random.default_rng(4)
    im, d = L.sketch(1.3 * W, 0.34 * W, 2)
    d.rounded_rectangle([0, 0, im.width, im.height * 1.5], 0.05 * im.width, fill="#7A3A2B")
    d.rounded_rectangle([0, 0, im.width, im.height * 0.16], 0.03 * im.width, fill="#A5553A")
    for _ in range(60):
        x, y, r = rng.uniform(0, im.width), rng.uniform(im.height * .2, im.height), rng.uniform(.004, .011) * im.width
        d.ellipse([x - r, y - r, x + r, y + r], fill=["#5A2519", "#B8624A", "#F3C9A5"][rng.integers(3)])
    log = L.done(im)
    bun = L.tint_layer(k.pic("tho", 0.19, 0, 0.008), "#FFB6CC", 0.25)
    G = 9.0 * m
    cx, cy = 0.5 + 0.20 * m, 0.53

    def draw(t):
        out = bg.copy()
        I = functools.partial(k.item, out)
        I(k.deco("egg", lambda: L.tint(L.rounded(0.62 * W, 0.80 * W, 0.31 * W, "#FFFFFF"), "#FFE3EC", 0.45)), 0.5, 0.66, t)
        for i in range(5):
            q = (t * 0.4 + i / 5) % 1
            put(out, k.deco("hh", lambda: L.heart(0.018 * W, "#FF86AF")), (0.5 + m * (0.10 + 0.09 * i)) * W, (0.24 - 0.10 * q) * H, 1, None, 0, 0.8 * math.sin(math.pi * q))
        I(bun, 0.5 + 0.31 * m, 0.28, t, 0.04, "len", 0.25, sway=6, hz=1.1)
        I(k.pic(s.get("mon", "banh-nho" if m > 0 else "banh-vong"), 0.28, 0.24, 0.008), 0.5 - 0.19 * m if m > 0 else 0.66, 0.19, t, 0.06, "roi", 0.35, rot=-14 * m, sway=6, hz=0.7)
        I(card, cx, cy, t, 0.05, "mo", 0.25, rot=G)
        if t < 1.55: L.fireworks(out, t, cx * W, cy * H, 0.62 * W, 3)
        cs, sn = math.cos(math.radians(G)), math.sin(math.radians(G))
        for i, ln in enumerate(ls):
            dy = (i - 1.5) * 0.146 * W
            show(out, ln, cx * W - dy * sn, cy * H + dy * cs, t - 0.12 - i * 0.30, "quet", G)
        put(out, log, 0.5 * W + (1 - e_out(seg(t, 0, 0.35))) * W * m, 0.975 * H, 1, None, 7 * m)
        I(k.pic(s.get("ban", "cun" if m < 0 else "nai"), 0.50, 0.46, 0.008), 0.5 - 0.17 * m, 0.80, t, 0.0, "trai" if m > 0 else "phai", 0.38, sway=5, hz=0.75)
        return out
    return draw


def sc_drum(k, s):
    W, H = k.W, k.H
    v = need(s, 3)
    ls = [k.text(v[0], 0.088, RED, .80), k.text(v[1], 0.115, GREEN, .56), k.text(v[2], 0.115, GREEN, .74)]
    bg = k.bg("hong").copy()
    put(bg, L.tint(L.rounded(0.62 * W, 0.80 * W, 0.31 * W, "#FFFFFF"), "#FFE3EC", 0.55), 0.55 * W, 0.62 * H)
    tile = k.pic("hoa", 0.16, 0, 0, 0)
    pan = L.rounded(0.66 * W, 0.70 * W, 0.004 * W, "#FFFFFF")
    q = L.silk(round(0.58 * W), round(0.62 * W), "#F29AB4", "#FFD9E2", 3)
    for i in range(16): put(q, tile, (i % 4 + 0.5 * (i // 4 % 2)) * 0.17 * W, (i // 4 + 0.4) * 0.17 * W, 1, None, i * 40, 0.75)
    pan = L.sticker(put(pan, q, pan.shape[1] / 2, pan.shape[0] / 2), 0, soft=0.012 * W)
    sp = [L.tint(x, c) for x, c in ((_spike(0.16 * W, 9), "#5FD0CF"), (_spike(0.12 * W, 8), "#D08BE8"))]
    st, d = L.sketch(0.46 * W, 0.022 * W, 3)
    d.rounded_rectangle([0, st.height * .15, st.width, st.height * .85], st.height * .35, fill="#C4641E")
    st = L.done(st, 3)

    def draw(t):
        out = bg.copy()
        I = functools.partial(k.item, out)
        for i in range(12):
            q = (t * 0.3 + i / 12) % 1
            put(out, k.deco("hh2", lambda: L.heart(0.016 * W, "#F0508A")), (0.66 + 0.30 * ((i * 0.37) % 1)) * W, (0.62 - 0.22 * q) * H, 0.6 + (i % 3) * 0.3, None, 15, 0.8 * math.sin(math.pi * q))
        I(pan, 0.56, 0.75, t, 0.12, "mo", 0.3, rot=4)
        I(k.pic("tho", 0.18, 0, 0.01), 0.24, 0.55, t, 0.1, "bat", sway=8, hz=1.2)
        I(k.person(2, 0.84, 0.70), 0.60, 0.655, t, 0.14, "len", 0.34, sway=0.8, hz=0.5)
        for i in range(6):
            g, p = math.radians(-150 + i * 24), seg(t, 0.28, 0.6)
            if 0 < p < 1:
                a, b = (0.33 + 0.16 * e_out(p)) * W, (0.33 + 0.24 * math.sin(math.pi * p)) * W
                cv2.line(out, *[(round(0.6 * W + r * math.cos(g)), round(0.55 * H + r * math.sin(g))) for r in (a, max(a, b))], (255, 255, 255, 255), max(2, round(0.016 * W)), cv2.LINE_AA)
        hit = abs(math.sin(t * 2 * math.pi * 1.15))
        I(k.pic("trong", 0.50, 0.44), 0.30, 0.90, t, 0.0, "len", 0.25, pulse=0.0, z=1 + 0.03 * (hit < 0.25))
        if t > 0.1:
            for x, y, g0, sg in ((.20, .70, 16, 1), (.62, .73, -20, -1)): put(out, st, x * W, y * H + (1 - hit) * 0.03 * H, 1, None, g0 + sg * 20 * (1 - hit))
        for i in range(4):
            q = (t * 0.7 + i / 4) % 1
            I(L.tint(k.pic("not", 0.05, 0, 0, 0), ("#FFE21E", "#FF5A2E")[i % 2]), 0.42 + 0.12 * i + 0.03 * math.sin(t * 3 + i), 0.86 - 0.12 * q, t, k=math.sin(math.pi * q), rot=14 * math.sin(t * 3 + i))
        for i in range(7):
            q = (t * 0.28 + i / 7) % 1
            put(out, k.deco("bb%d" % (i % 2), lambda i=i: L.bubble((0.03 + 0.02 * (i % 2)) * W)), (0.15 + 0.12 * i) * W, (0.55 - 0.5 * q) * H, 1, None, 0, math.sin(math.pi * q))
        if t > 0.72: I(sp[0], 0.10, 0.345, t, 0.72, "bat", rot=t * 40, foot=False); I(sp[1], 0.24, 0.26, t, 0.9, "bat", rot=-t * 50, foot=False)
        show(out, ls[0], .5 * W, .180 * H, t - 0.22, "quet", -4)
        show(out, ls[1], .49 * W, .262 * H, t - 0.95, "mo", -4)
        if t > 1.1: I(L.tint(k.pic("not", 0.13, 0, 0, 0), "#7FA8F0"), 0.87, 0.25, t, 1.1, "bat", sway=10, hz=1)
        show(out, ls[2], .5 * W, .344 * H, t - 1.42, "mo", -4)
        return out
    return draw


def _spike(w, n):
    im, d = L.sketch(w, w, 3)
    c = im.width / 2
    d.polygon([(c + c * (1 if i % 2 == 0 else 0.45) * math.cos(i * math.pi / n), c + c * (1 if i % 2 == 0 else 0.45) * math.sin(i * math.pi / n)) for i in range(2 * n)], fill="#FFFFFF")
    return L.done(im, 3)


def sc_bigcake(k, s):
    W, H = k.W, k.H
    v = need(s, 4)
    a, b = k.text(v[0], 0.115, PINK, .62), k.text(v[1], 0.13, PINK, .78)
    c, d = k.text(v[2], 0.10, GREEN, .6), k.text(v[3], 0.10, GREEN, .66)
    bg = k.bg("net-banh")
    bb = [L.bubble(r * W) for r in (0.21, 0.25, 0.09, 0.06, 0.05)]

    def draw(t):
        out = bg.copy()
        k.item(out, k.pic(s.get("banh", "banh-tang"), 0.80, 0.74, 0.006), 0.5, 0.545, t, z=1.0 + 0.07 * math.cos(t * 2 * math.pi * 0.72), rot=1.2 * math.sin(t * 2.5))
        show(out, a, .55 * W, .125 * H, t - 0.12, "bay", -9)
        show(out, b, .5 * W, .218 * H, t - 0.42, "bay", -9)
        show(out, c, .5 * W, .800 * H, t - 1.10, "mo")
        show(out, d, .5 * W, .870 * H, t - 1.22, "mo")
        for i, (im, x, y, v0) in enumerate(zip(bb, (.23, .78, .62, .90, .74), (.93, .86, .78, .72, .92), (.16, .20, .10, .12, .09))):
            p = e_out(seg(t, 0.05 + i * 0.1, 1.5 + i * 0.1))
            put(out, im, (x + 0.015 * math.sin(t * 1.5 + i)) * W, (mix(1.2, y, p) - 0.010 * t) * H, 1 + 0.02 * math.sin(t * 3 + i), 1 - 0.02 * math.sin(t * 3 + i))
        return out
    return draw


def sc_child(k, s):
    W, H = k.W, k.H
    v = need(s, 4)
    ls = [k.text(v[0], .075, RED, .42), k.text(v[1], .075, RED, .5), k.text(v[2], .092, GREEN, .5), k.text(v[3], .092, GREEN, .8)]
    bg = k.bg("lua-hong")
    pol = L.rounded(0.88 * W, 1.10 * W, 0.004 * W, "#F7F5F2")
    n = round(0.80 * W)
    kid = k.cut(3) if s.get("tach", True) else None
    if kid is None: pol = L.sticker(put(pol, k.square(3, 0.80, 0.80), pol.shape[1] / 2, 0.45 * W), 0, soft=0.014 * W)
    else:       # người đứng trong khung, đầu nhô qua mép trên
        pol = L.sticker(put(pol, L.silk(n, n, "#FFB9CF", "#FFEDF3", 5), pol.shape[1] / 2, 0.45 * W), 0, soft=0.014 * W)
        kid = L.resize(kid, h=1.02 * W)
        if kid.shape[1] > 0.76 * W: kid = L.resize(kid, 0.76 * W)
        up = max(0, round(kid.shape[0] - 0.85 * W))
        tall = blank(pol.shape[1], pol.shape[0] + up * 2)
        put(tall, pol, tall.shape[1] / 2, tall.shape[0] / 2)
        pol = put(tall, kid, tall.shape[1] / 2, up + (pol.shape[0] - 1.10 * W) / 2 + 0.85 * W - kid.shape[0] / 2)
    bun = L.tint_layer(k.pic("tho", 0.23, 0, 0.008), "#FFA9C4", 0.25)
    wing = k.deco("tim-canh", lambda: L.outline_of(k.pic("tim", 0.16, 0, 0, 0), "#F08BA4", 1))

    def draw(t):
        out = bg.copy()
        k.sides(out, t)
        for x, y in ((.80, .17), (.92, .30), (.12, .30)): k.item(out, wing, x, y, t, bob=0.01, ph=x, k=0.6)
        I = functools.partial(k.item, out)
        I(pol, 0.5, 0.685, t, 0.0, "len", 0.34)
        if t > 0.2:
            I(bun, 0.16, 0.80, t, 0.2, "len", 0.25, sway=6, hz=1.1)
            I(bun[:, ::-1].copy(), 0.84, 0.80, t, 0.25, "len", 0.25, sway=6, hz=1.1, ph=0.5)
        # nhịp tim chạy trên mép dưới tấm ảnh
        u = np.linspace(0.12, 0.88, 220)
        q = (t * 0.75) % 1.25
        y = np.zeros_like(u)
        for c, a in ((0.24, 1), (0.76, 1)): y += -np.exp(-((u - c) / 0.008) ** 2) * 0.05 * a + np.exp(-((u - c - 0.022) / 0.008) ** 2) * 0.025
        pts = np.stack([u * W, 0.915 * H + y * W], 1)[: max(2, int(220 * min(1, q)))]
        if t > 0.35:
            cv2.polylines(out, [np.round(pts * 8).astype(np.int32)], False, (226, 64, 92, 255), max(2, round(W * 0.004)), cv2.LINE_AA, 3)
            if q > 0.55: put(out, k.deco("hl", lambda: L.brush_heart(0.085 * W, 1.0, "#E2405C", 0.04)), 0.5 * W, 0.905 * H, 1 + 0.08 * math.sin(t * 9))
        for i in range(4):
            q2 = (t * 0.5 + i / 4) % 1
            put(out, k.deco("hp3", lambda: L.heart(0.022 * W, "#FFA6C2")), (0.24 + 0.17 * i) * W, (0.76 - 0.10 * q2) * H, 1, None, 0, math.sin(math.pi * q2))
        for ln, x, y1, t0, kd in ((ls[0], .30, .100, .16, "quet"), (ls[1], .35, .152, .30, "quet"), (ls[2], .52, .212, 1.05, "quet"), (ls[3], .52, .276, 1.22, "quet")):
            show(out, ln, x * W, y1 * H, t - t0, kd)
        return out
    return draw


def sc_ribbons(k, s):
    W, H = k.W, k.H
    v = need(s, 3)
    kw = dict(maxw=.72)
    ls = [k.text(v[0], .092, "#0B8F1C", **kw), k.text(v[1], .085, RED, **kw), k.text(v[2], .088, GREEN, .80)]
    bg = k.bg("lua-hong")
    rb = L.ribbon(1.5 * W, 0.17 * W)
    R = ((.62, .200, 25, .20, "khep"), (.50, .325, 0, .60, "dat"), (.46, .425, 14, 1.0, "quet"))
    wing = k.deco("tim-canh", lambda: L.outline_of(k.pic("tim", 0.16, 0, 0, 0), "#F08BA4", 1))

    def draw(t):
        out = bg.copy()
        k.sides(out, t)
        for x, y in ((.55, .07), (.86, .55), (.14, .58), (.80, .93), (.25, .93)): k.item(out, wing, x, y, t, bob=0.01, ph=x, k=0.7)
        for ln, (x, y, g, t0, kd) in zip(ls, R):
            p = e_out(seg(t, t0 - 0.08, t0 + 0.25))
            if p > 0: put(out, rb, x * W + (1 - p) * W * (1 if g else -1), y * H + (1 - p) * W * math.tan(math.radians(g)), 1, None, g)
            show(out, ln, x * W, y * H, t - t0, kd, g)
        k.item(out, k.pic("dan", 0, 0.50), 0.92, 0.055, t, 0.38, "roi", 0.4, rot=150, sway=8, hz=0.7, foot=False)
        k.item(out, k.pic("nam", 0.29), 0.14, 0.855, t, 0.40, "len", 0.3, sway=3, hz=0.8)
        k.item(out, k.pic(s.get("banh", "banh-lat"), 0.66, 0.60), 0.58, 0.745, t, 0.30, "phai", 0.34, rot=4 * math.sin(t * 1.9), foot=False)
        return out
    return draw


def sc_book(k, s):
    W, H = k.W, k.H
    v = need(s, 3)
    pg = [nfc(x) for x in s.get("trang", [])]
    a = k.text(v[0], .078, RED, .70)
    b, c = k.text(v[1], .118, BLUE, .56), k.text(v[2], .118, BLUE, .78)
    tag = L.arc_word(k.text(s.get("nhan", "CỐ LÊN"), .105, "#3FA9F5", .8, "ten", stroke=.09, sc="#0C3C66"), 0.24 * W)
    bg = k.bg("xanh")
    fr = _postage(0.70 * W, 0.70 * W)
    dur = s["giay"]
    t1 = min(2.42, dur * 0.45) if len(pg) >= 4 else 1e9     # sổ hiện ra
    t2 = t1 + 1.22                                          # lật sang trang mới
    ry = L.rays(W, H, W / 2, H / 2, 8, 60, 0.30, 0.6)
    if len(pg) >= 4:
        bk = L.sticker(L.book(0.80 * W, 0.98 * W, "", None), 0, soft=0.012 * W)
        P = [k.text(x, .115, col, .60, key="tieu_de", shear=0.2) for x, col in zip(pg, (RED, RED, GREEN, GREEN))]

    def draw(t):
        out = bg.copy()
        k.sides(out, t, "#FFFFFF", 0.75, -0.10)
        I = functools.partial(k.item, out)
        I(k.pic("dan", 0, 0.50), 0.92, 0.055, t, rot=150, sway=8, hz=0.7, foot=False)
        I(k.pic("nam", 0.27), 0.14, 0.855, t, 0.30, "len", 0.3, sway=3, hz=0.8)
        if t < t1 + 0.6:
            I(fr, 0.52, 0.71, t, 0)
            I(k.pic("nam", 0.27), 0.82, 0.455, t, sway=6, hz=0.9)
            I(k.pic(s.get("ban", "gau"), 0.54, 0.56, 0.008), 0.44, 0.71, t, sway=7, hz=0.9)
            I(tag, 0.63, 0.545, t, 0.1, "bat", rot=16, sway=3, hz=1.1, foot=False)
            show(out, a, .5 * W, .165 * H, t - 0.28, "roi")
            show(out, b, .5 * W, .258 * H, t - 1.12, "roi")
            show(out, c, .5 * W, .350 * H, t - 1.18, "roi")
        if t >= t1:
            put(out, ry, W / 2, H / 2, 1 + 0.04 * math.sin(t * 11), None, 0, 0.9)
            p, q = e_back(seg(t, t1, t1 + 0.26)), e_io(seg(t, t2, t2 + 0.30))
            wave = seg(t, dur - 0.6, dur) ** 2
            x, y = mix(0.72, 0.15, q) * W, (mix(0.56, 0.50, q) + (1 - p) * 0.8) * H
            if wave > 0:
                lay = put(blank(W, H), bk, x, y, 1, None, -9)
                Y = k.wp.y + np.sin(k.wp.x / W * 13 + t * 9) * 0.022 * W * wave
                over_to(out, cv2.remap(lay, k.wp.x, Y.astype(np.float32), cv2.INTER_LINEAR))
            else: put(out, bk, x, y, 1, None, -9)
            r = math.radians(-9)

            def on(px, py): return x + px * W * math.cos(r) - py * W * math.sin(r), y + px * W * math.sin(r) + py * W * math.cos(r)
            if q < 1:
                show(out, P[0], *on(-0.38, 0.0), t - t1 - 0.02, "go", -9)
                show(out, P[1], *on(-0.38, 0.17), t - t1 - 0.24, "go", -9)
                put(out, k.pic(s.get("mon", "banh-vong"), 0.44, 0.40, 0.006), *on(-0.45, -0.34), 1, None, -14)
            if q > 0:
                show(out, P[2], *on(0.38, -0.03), t - t2 - 0.12, "go", -9)
                show(out, P[3], *on(0.38, 0.14), t - t2 - 0.38, "go", -9)
        return out
    return draw


def _postage(w, h):
    """Khung răng cưa trắng rỗng ruột."""
    im, d = L.sketch(w, h, 2)
    a, b, n = im.width, im.height, 10
    d.rectangle([0, 0, a - 1, b - 1], outline="#FFFFFF", width=round(a * 0.02))
    z = a / n
    for i in range(n):
        for p in ([(0, i * z), (z * 1.1, (i + .5) * z), (0, (i + 1) * z)], [(a, i * z), (a - z * 1.1, (i + .5) * z), (a, (i + 1) * z)]): d.polygon(p, fill="#FFFFFF")
    return fade(L.done(im), 0.9)


def sc_hearts(k, s):
    W, H = k.W, k.H
    v = need(s, 2)
    a, b = k.text(v[0], .088, RED, .82), k.text(v[1], .12, BLUE, .66)
    bg = L.tint_layer(k.bg("xanh"), "#BFE58A", 0.25)
    big = []
    for r in (0.47, 0.27):
        n = round(r * W * 2.7)
        m = np.zeros((n, n), np.uint8)
        cv2.polylines(m, [np.round(L.heart_pts(n / 2, n / 2, r * W, 200) * 8).astype(np.int32)], True, 255, round(0.022 * W), cv2.LINE_AA, 3)
        g = cv2.addWeighted(cv2.GaussianBlur(m, (0, 0), 0.006 * W), 0.75, cv2.GaussianBlur(m, (0, 0), 0.03 * W), 1.5, 0)
        big.append(L.tint(g, "#FFFFFF"))
    fog = L.smoke(W, H, 0.84, 6, 1.0)

    def draw(t):
        out = bg.copy()
        for i, im in enumerate(big): put(out, im, W / 2, (0.35 if i == 0 else 0.40) * H, 1 + 0.03 * math.sin(t * 4 - i), None, 0, 0.95)
        k.item(out, k.person(4, 1.06, 0.80, 0.0, "co-gai"), 0.55, 0.70, t, 0.10, "phai", 0.42, sway=0.6, hz=0.4)
        put(out, fog, W / 2, H / 2)
        for i in range(8):
            q = (t * 0.4 + i / 8) % 1
            put(out, k.deco("hw", lambda: L.heart(0.03 * W, "#FFFFFF")), (0.08 + 0.12 * i) * W, (0.96 - 0.12 * q) * H, 0.6 + 0.3 * (i % 3), None, 12 * (-1) ** i, 0.9 * math.sin(math.pi * q))
        show(out, a, .5 * W, .148 * H, t - 0.06, "truot", -5)
        show(out, b, .5 * W, .226 * H, t - 0.85, "quet", -5)
        return out
    return draw


def dome(k):
    """Vòm kính trong ở nửa dưới khung."""
    W = k.W
    n = round(1.16 * W)
    yy, xx = np.mgrid[-1:1:n * 1j, -1:1:n * 1j]
    d = np.hypot(xx, yy)
    a = np.clip((1 - d) * n / 3, 0, 1) * (0.14 + 0.60 * np.clip((d - 0.80) / 0.2, 0, 1) ** 3 + 0.12 * np.clip(-yy, 0, 1))
    return L.tint((a * 255).astype(np.uint8), "#D9FFF0")


def fuzzy(k, r, blur, color="#FFB5CF"): return k.deco(("fz", r, blur), lambda: L.heart(r * k.W, color, blur * k.W))


def sc_dome(k, s):
    W, H = k.W, k.H
    v = need(s, 3)
    a, b, c = k.text(v[0], .072, RED, .4), k.text(v[1], .082, RED, .62), k.text(v[2], .115, ORANGE, .82)
    tag = L.arc_word(k.text(s.get("nhan", "THƯƠNG"), .165, "#F25CB0", .92, "ten", stroke=.075, sc="#C0126C", stroke2=.05, sc2="#F9A6D2"), 0.95 * W)
    bg = over(k.bg("xanh"), put(blank(W, H), fuzzy(k, 0.52, 0.06), W / 2, 0.23 * H))
    dm = k.deco("dome", lambda: dome(k))

    def draw(t):
        out = bg.copy()
        put(out, dm, W / 2, 0.90 * H)
        L.twinkle(out, t, (0.1 * W, 0.6 * H, 0.9 * W, 0.95 * H), 10, 3, 0.02 * W)
        k.item(out, k.pic(s.get("ban", "cun"), 0.80, 0.76, 0.006), 0.5, 0.855 + 0.022 * abs(math.sin(t * 2 * math.pi * 0.78)), t, 0.18, "len", 0.5, sway=2, hz=0.78)
        y = lerp(t, [(0.05, 1.05), (0.22, .84), (0.42, .62), (0.6, .555), (0.8, .565), (9, .565)])[0]
        put(out, tag, W / 2, y * H, 1 + 0.06 * math.sin(t * 2 * math.pi * 0.78), None, 2 * math.sin(t * 5))
        show(out, a, .60 * W, .172 * H, t - 0.10, "dat")
        show(out, b, .50 * W, .238 * H, t - 0.58, "quet", -4)
        show(out, c, .50 * W, .330 * H, t - 1.25, "quet", -4)
        return out
    return draw


def sc_calendar(k, s):
    W, H = k.W, k.H
    v = need(s, 4)
    cal, clk = L.calendar(0.70 * W, "", "")
    num = k.text(str(s.get("so", "10")), .34, "#EC1C24", .42)
    a, b = k.text(v[0], .072, RED, .2), k.text(v[1], .072, RED, .2)
    c, d = k.text(v[2], .115, ORANGE, .66), k.text(v[3], .115, ORANGE, .66)
    bg = over(k.bg("xanh"), put(blank(W, H), fuzzy(k, 0.52, 0.06), W / 2, 0.23 * H))
    dm = k.deco("dome", lambda: dome(k))

    def draw(t):
        out = bg.copy()
        put(out, dm, W / 2, 0.90 * H)
        L.twinkle(out, t, (0.1 * W, 0.6 * H, 0.9 * W, 0.95 * H), 10, 5, 0.02 * W)
        k.item(out, k.pic(s.get("ban", "co-gai"), 0.82, 0.86, 0.004), 0.5, 0.80, t, 0.10, "trai", 0.34, sway=2.5, hz=0.8)
        x, y, z, g = lerp(t, [(0, .62, .17, 2.6, 0), (0.24, .5, .275, 1.06, 0), (0.4, .5, .29, 1.0, 0), (0.7, .5, .285, .98, 0), (1.15, .46, .19, .72, -4), (1.4, .45, .175, .70, -6), (9, .45, .175, .70, -6)])
        r = math.radians(g)

        def at(px, py): return x * W + (px * math.cos(r) - py * math.sin(r)) * z * W, y * H + (px * math.sin(r) + py * math.cos(r)) * z * W
        put(out, cal, *at(0, 0), z, None, g)

        def st(i, n):
            p = seg(t, 0.06 + i * 0.09, 0.26 + i * 0.09)
            return 0, -(1 - p) * 0.25 * W, 1, (1 - p) * 20, min(1, p * 2)
        num.draw(out, *at(-0.12, 0.11), g, st, z)
        if t > 0.1:
            show(out, a, *at(0.18, -0.06), t - 0.1, "quet", g, z)
            show(out, b, *at(0.18, 0.06), t - 0.2, "quet", g, z)
        put(out, clk, *at(0.33, 0.27), z * (1 + 0.03 * math.sin(t * 6)), None, g)
        show(out, c, .52 * W, .395 * H, t - 1.12, "tia", -5)
        show(out, d, .53 * W, .482 * H, t - 1.35, "tia", -5)
        return out
    return draw


def sc_end(k, s):
    W, H = k.W, k.H
    v = need(s, 4)
    ls = [k.text(v[0], .112, ORANGE, .66), k.text(v[1], .10, RED, .4), k.text(v[2], .112, ORANGE, .66), k.text(v[3], .112, ORANGE, .74)]
    bg, dm, env = k.bg("xanh"), k.deco("dome", lambda: dome(k)), L.envelope(0.23 * W)
    big = fuzzy(k, 0.47, 0.012, "#FFC4EA")
    n = big.shape[0]
    yy, xx = np.mgrid[-1:1:n * 1j, -1:1:n * 1j]
    ang = (np.arctan2(xx, -yy - 0.35) / (2 * math.pi)) % 1.0       # 0 ở khe tim, quay theo kim đồng hồ
    ang = (ang + 0.5) % 1.0

    def draw(t):
        out = bg.copy()
        p, q = e_io(seg(t, 0.10, 0.78)), e_io(seg(t, 0.95, 1.95))
        m = np.clip((p * 1.06 - ang) / 0.05, 0, 1) * np.clip((ang - q * 1.06 + 0.05) / 0.05, 0, 1)
        if m.any(): put(out, L.masked(big, (m * 255).astype(np.uint8)), W / 2, 0.30 * H)
        put(out, dm, W / 2, 0.90 * H)
        L.twinkle(out, t, (0.1 * W, 0.6 * H, 0.9 * W, 0.95 * H), 10, 8, 0.02 * W)
        k.item(out, env, 0.84, 0.265, t, 0.02, "bat", rot=8, sway=6, hz=0.8, foot=False)
        k.item(out, env, 0.06, 0.585, t, 0.10, "trai", rot=24, sway=6, hz=0.8, foot=False, ph=0.4)
        im = k.person(0, 0.86, 0.80, 0.006, "co-gai") if s.get("dung_anh", True) else k.pic(s.get("ban", "co-gai"), 0.74, 0.76, 0.004)
        k.item(out, im, 0.56, 0.80, t, 0.12, "phai", 0.42, sway=2.2, hz=0.7)
        show(out, ls[0], .49 * W, .192 * H, t - 0.12, "tia")
        show(out, ls[1], .49 * W, .276 * H, t - 0.46, "tia")
        show(out, ls[2], .49 * W, .358 * H, t - 0.84, "tia")
        show(out, ls[3], .49 * W, .430 * H, t - 1.00, "tia")
        return out
    return draw


# kiểu cảnh: (hàm, số giây, chuyển từ cảnh trước vào)
SCENES = {"ten": (sc_name, 9.05, "cat"), "khung-anh": (sc_frame, 4.85, "chop"), "vong-tron": (sc_circle, 4.70, "cuon"), "ban-nho": (sc_buddy, 4.95, "hut"), "hai-banh": (sc_cakes, 6.50, "lac"),
          "reo": (sc_shout, 0.80, "vut"), "the-xien": (sc_tilt, 2.30, "phong"), "trong": (sc_drum, 2.45, "phong"), "banh-to": (sc_bigcake, 2.50, "xoan"), "luc-be": (sc_child, 2.05, "gon"),
          "bang-cheo": (sc_ribbons, 2.50, "toa"), "cuon-so": (sc_book, 5.55, "xoay-trang"), "trai-tim": (sc_hearts, 1.75, "cat"), "vom-kinh": (sc_dome, 3.05, "xoay-trang"),
          "to-lich": (sc_calendar, 2.10, "cat"), "ket": (sc_end, 3.0, "tia")}


def build(sp, base, sh, model, only=None):
    """Dựng danh sách cảnh. only: (từ, đến) để chỉ dựng vài cảnh."""
    k = Kit(sp, base, sh.W, sh.H, model)
    cs, count = sp["canh"], {}
    for i, s in enumerate(cs, 1):
        if s.get("kieu") not in SCENES: die(f"cảnh {i}: 'kieu' phải là một trong {', '.join(SCENES)}")
        count[s["kieu"]] = s["_lan"] = count.get(s["kieu"], 0) + 1
        s["giay"] = sh.snap(float(s.get("giay", SCENES[s["kieu"]][1])))
        s["_vao"] = s.get("chuyen", SCENES[s["kieu"]][2]) if i > 1 else "cat"
        if s["_vao"] not in L.CUTS: die(f"cảnh {i}: 'chuyen' phải là một trong {', '.join(L.CUTS)}")
        if s["giay"] < 0.7: die(f"cảnh {i}: 'giay' tối thiểu 0,7")
    a, b = only or (1, len(cs))
    if not 1 <= a <= b <= len(cs): die(f"--canh phải nằm trong 1-{len(cs)}")
    made = {}

    def raw(i):
        if i not in made: made[i] = SCENES[cs[i]["kieu"]][0](k, cs[i])
        return made[i]

    def last(i):
        return k.deco(("cuoi", i), lambda: raw(i)(cs[i]["giay"] - 1 / sh.fps))

    def scene(i):
        s = cs[i]
        d0, d1 = L.CUTS[s["_vao"]][1], L.CUTS[cs[i + 1]["_vao"]][0] if i + 1 < len(cs) else 0

        def fn(t):
            f = raw(i)(t + 1e-4)
            if i and d0 and t < d0: f = L.head(k.wp, f, s["_vao"], (t + 1e-4) / d0, lambda: last(i - 1))
            if d1 and t > s["giay"] - d1: f = L.tail(k.wp, f, cs[i + 1]["_vao"], clamp((t - s["giay"] + d1) / d1))
            return f
        return fn
    for i in range(a - 1, b): sh.scenes.append(Layer(cs[i]["kieu"], 0, cs[i]["giay"], scene(i)))


def split_render(a, sh, jobs):
    """Chia cảnh cho nhiều tiến trình rồi nối lại: video 60 giây dựng nhanh hơn vài lần."""
    ds, first = [s.dur for s in sh.scenes], a.only[0] if a.only else 1
    lots = [[0.0, []] for _ in range(jobs)]
    for i in sorted(range(len(ds)), key=lambda i: -ds[i]):
        q = min(lots)
        q[0] += ds[i]
        q[1].append(i)
    with tempfile.TemporaryDirectory() as tmp:
        ps = [subprocess.Popen([sys.executable, __file__, a.spec, "--size", a.size, "--fps", str(a.fps), "--model", a.model, *(["--draft"] if a.draft else []),
                                "--phan", ",".join(str(first + i) for i in q[1]), "--out", str(Path(tmp) / "x.mp4")], stdout=subprocess.PIPE, stderr=subprocess.STDOUT) for q in lots if q[1]]
        logs = [p.communicate()[0].decode("utf8", "replace") for p in ps]
        for p, g in zip(ps, logs):
            if p.returncode: die("một phần dựng hỏng: " + g[-500:])
        lst = Path(tmp) / "ds.txt"
        lst.write_text("".join(f"file 'c{first + i:02d}.mp4'\n" for i in range(len(ds))), "utf-8")
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst]
        T = sum(ds)
        if a.music: cmd += ["-i", a.music, "-af", f"volume=0.9,afade=t=out:st={max(0, T - 1.2):.2f}:d=1.2,apad", "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "192k", "-t", f"{T:.3f}"]
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        run(cmd + ["-c:v", "copy", "-movflags", "+faststart", a.out])
    print(f"Xong: {a.out} ({T:.2f}s, {sh.W}x{sh.H}, {len(ds)} cảnh)")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    common(p)
    p.add_argument("spec", nargs="?", help="tệp mô tả .json")
    p.add_argument("--mau", metavar="TEP", help="ghi tệp mô tả mẫu rồi dừng")
    p.add_argument("--canh", help="chỉ dựng cảnh số mấy, ví dụ 4 hoặc 3-6")
    p.add_argument("--music", help="nhạc nền")
    p.add_argument("--model", default="u2net", help="mô hình rembg để tách nền ảnh")
    p.add_argument("--may", type=int, default=0, help="số tiến trình dựng cùng lúc (mặc định tự chọn, tối đa 6)")
    p.add_argument("--phan", help=argparse.SUPPRESS)
    a = p.parse_args()
    if a.mau:
        if Path(a.mau).exists(): die(f"{a.mau} đã có, chọn tên khác")
        Path(a.mau).write_text(json.dumps({**SAMPLE, "canh": [{"giay": SCENES[c["kieu"]][1], **c} for c in SAMPLE["canh"]]}, ensure_ascii=False, indent=1), "utf-8")
        print(f"Đã ghi {a.mau}. Sửa tên, lời chúc, danh sách ảnh ('anh': [] nếu chưa có) rồi chạy lại với --sheet")
        return
    if not a.spec or not Path(a.spec).is_file(): die("cần tệp mô tả .json (tạo mẫu: --mau thiep.json)")
    if a.music and not Path(a.music).is_file(): die(f"không thấy nhạc {a.music}")
    try: sp = json.loads(Path(a.spec).read_text("utf-8-sig"))
    except ValueError as e: die(f"{a.spec} sai cú pháp JSON: {e}")
    if not sp.get("canh"): die("tệp mô tả chưa có 'canh'")
    a.only = None
    if a.canh:
        try: q = [int(x) for x in a.canh.split("-")]
        except ValueError: die("--canh viết kiểu 4 hoặc 3-6")
        a.only = (q[0], q[-1])
    sh = show_from(a, "thiep sinh nhat")
    if not 1.55 <= sh.H / sh.W <= 2.3: die("thiệp này xếp cho khung dọc, dùng --size 1080x1920")
    base = Path(a.spec).resolve().parent
    if a.phan:      # tiến trình con: dựng các cảnh được giao, mỗi cảnh một tệp
        cv2.setNumThreads(1)      # nhiều tiến trình cùng chạy, mỗi cái một luồng thì nhanh nhất
        build(sp, base, sh, a.model)
        sh.check()
        for n in (int(x) for x in a.phan.split(",")):
            s = sh.scenes[n - 1]
            sh.pipe(Path(a.out).with_name(f"c{n:02d}.mp4"), round(s.dur * sh.fps), s.fn, False)
        return
    build(sp, base, sh, a.model, a.only)
    k = a.may or min(6, max(1, (os.cpu_count() or 2) // 2))
    out = a.out
    if out and k > 1 and len(sh.scenes) > 1:
        a.out = None
        if a.sheet or a.capcut: deliver(sh, a)
        a.out = out
        return split_render(a, sh, min(k, len(sh.scenes)))
    if a.music: sh.audio.append({"src": a.music, "start": 0, "duration": sum(s.dur for s in sh.scenes), "volume": 0.9, "fade_out": 1.2})
    deliver(sh, a)


if __name__ == "__main__":
    main()
