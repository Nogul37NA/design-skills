"""Nối nhiều clip/ ảnh bằng chuyển cảnh mặt nạ. Ra MP4, hoặc dự án CapCut (clip gốc + lớp chuyển cảnh trong suốt).

    python maskkit.py list
    python maskkit.py a.mp4 b.mp4@2.5 c.jpg --style jump --sheet xem.jpg --draft     # @2.5 = lấy từ giây 2,5
    python maskkit.py *.mp4 --style jump,wipe,panels --music nhac.mp3 --beats 4 --out noi.mp4
    python maskkit.py *.mp4 --style corners --music nhac.mp3 --beats 8 --capcut thu-muc --name "Tên"

Nhiều kiểu cách nhau bằng dấu phẩy: dùng lần lượt cho từng chỗ nối, hết thì quay lại từ đầu.
"""
import argparse
import math
import re
import sys
import unicodedata
from pathlib import Path

KIT = Path(__file__).resolve().parents[2] / "capcut-draft" / "scripts"
if not (KIT / "layerkit.py").is_file():
    sys.exit(f"LỖI: cần skill capcut-draft cạnh skill này ({KIT / 'layerkit.py'})")
sys.path.insert(0, str(KIT))
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402
from layerkit import cv2  # noqa: E402  (báo cách cài nếu thiếu)
from layerkit import (FONT, IMG, Clip, Layer, blank, blur_time, clamp, common, cover, cover_rot, deliver, detect_beats, die, e_expo, from_pil,  # noqa: E402
                      e_io, e_out, fade, load, media_dur, mix, over, place, rgb, seg, show_from)

CUTS = ("doc", "xien", "thoi", "goc")


class Stage:
    """Lưới toạ độ và cách biến khoảng cách có dấu (px, dương là bên trong) thành ảnh có viền."""

    def __init__(self, a, W, H):
        self.a, self.W, self.H = a, W, H
        self.bw = a.width * min(W, H)
        self.col = np.array(rgb(a.border), np.float32)
        self.y, self.x = np.mgrid[0:H, 0:W].astype(np.float32) + 0.5

    def cut(self, im, d, white=0.0):
        """im đục, d dương thì hiện; viền nằm ngay ngoài mép; white: pha trắng vào hình."""
        bw = self.bw
        inside = np.clip(d + 0.5, 0, 1)[..., None]
        al = np.clip(d + bw + 0.5, 0, 1)[..., None] if bw >= 0.5 else inside
        c = im[..., :3].astype(np.float32)
        if white > 0: c += (255 - c) * white
        c = (self.col + (c - self.col) * inside) if bw >= 0.5 else c
        return np.concatenate([c * al, al * 255], axis=2).round().astype(np.uint8)


def pick(m, W, H):
    """Giữ chủ thể chính: mép dứt khoát, lấp lỗ thủng nhỏ, bỏ mảng rời nhỏ."""
    m = cv2.convertScaleAbs(cv2.subtract(m, 60), alpha=255 / 110)
    k = cv2.resize(m, (max(8, W // 4), max(8, H // 4)), interpolation=cv2.INTER_AREA)
    n, lab, stt, _ = cv2.connectedComponentsWithStats((k > 90).astype(np.uint8))
    if n < 2: return np.zeros_like(m)
    ar = stt[1:, cv2.CC_STAT_AREA]
    ok = cv2.dilate(np.isin(lab, 1 + np.nonzero(ar >= ar.max() * 0.3)[0]).astype(np.uint8) * 255, np.ones((5, 5)))
    n, lab, stt, _ = cv2.connectedComponentsWithStats((k <= 90).astype(np.uint8), connectivity=4)
    hole = [i for i in range(1, n) if stt[i, cv2.CC_STAT_AREA] < k.size * 0.01 and stt[i, 0] > 0 and stt[i, 1] > 0
            and stt[i, 0] + stt[i, 2] < k.shape[1] and stt[i, 1] + stt[i, 3] < k.shape[0]]
    m = cv2.multiply(m, cv2.resize(ok, (W, H)), scale=1 / 255)
    if hole: m = np.maximum(m, cv2.resize(cv2.dilate(np.isin(lab, hole).astype(np.uint8) * 255, np.ones((3, 3))), (W, H)))
    return m


def cutout(im, m):
    o = cv2.multiply(im, cv2.merge([m] * 4), scale=1 / 255)
    o[..., 3] = m
    return o


def flat(shape, k, color):
    """Một màu theo mặt nạ k 0..1."""
    return (k[..., None] * np.array([*color, 255], np.float32)).round().astype(np.uint8).reshape(*shape, 4)


# Mỗi kiểu: hàm(st, J) -> fn(t). t chạy 0..J.ln và KẾT THÚC đúng chỗ cắt, lúc đó cảnh mới phải kín khung (trừ settle).
# J.k số thứ tự chỗ nối; J.shot(t) cảnh mới; J.prev(t) cảnh cũ; J.new(t), J.old(t) mặt nạ chủ thể 0..255; J.pool(i) khung của clip bất kỳ.
SIDES = ((0, 1), (1, 0), (-1, 0), (0, 1), (0, -1), (-1, 0), (1, 0), (1, -1))


def jump(st, J):
    """Vật chính của cảnh sau được cắt rời, bay từ ngoài vào đè lên cảnh trước, đáp đúng chỗ rồi nền mới hiện ra."""
    W, H, ln = st.W, st.H, J.ln
    im, m = J.shot(ln), J.new(ln)
    ys, xs = np.nonzero(m > 127)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    ob, cx, cy = cutout(im, m), (x0 + x1) / 2, (y0 + y1) / 2
    sx, sy = SIDES[J.k % len(SIDES)]
    s0 = 0.4
    # chỗ bắt đầu: vật nhỏ, ló một phần ở mép khung
    bx = cx if not sx else (W - (x1 - x0) * s0 * 0.3 if sx > 0 else (x1 - x0) * s0 * 0.3)
    by = cy if not sy else (H - (y1 - y0) * s0 * 0.3 if sy > 0 else (y1 - y0) * s0 * 0.3)
    fly = max(ln * 0.74, 2 / st.a.fps)

    def one(t):
        p = e_out(clamp(t / fly))
        z = mix(s0, 1, p)
        X, Y = mix(bx, cx, p), mix(by, cy, p)
        return place(ob, W, H, X + (W / 2 - 0.5 - cx) * z, Y + (H / 2 - 0.5 - cy) * z, z)
    return lambda t: blur_time(one, t, 0.5 / st.a.fps, st.a.blur if t < fly else 1)


def wipe(st, J):
    """Đường viền mảnh xoay quanh góc dưới phải như kim đồng hồ, quét nhanh trong một phần tư giây."""
    W, H, m, ln = st.W, st.H, st.bw + 2, J.ln
    X, Y = W - st.x + m, H - st.y + m

    def fn(t):
        if J.k % 2 == 0:  # cảnh mới lên từ góc dưới trái, vạch dựng dần sang phải
            th = math.pi / 2 * e_out(clamp(t / ln))
            return st.cut(J.shot(t), math.sin(th) * X - math.cos(th) * Y)
        th = math.pi / 2 * clamp(t / ln) ** 1.6  # cảnh mới vào từ mép phải, vạch ngả dần xuống
        return st.cut(J.shot(t), math.sin(th) * Y - math.cos(th) * X)
    return fn


def mirror(st, J):
    """Khe gương xoay một vòng SAU LƯNG nhân vật, trong khe nháy nhanh các cảnh khác, rồi nhân vật mới trồi lên thay."""
    W, H, ln, fps = st.W, st.H, J.ln, st.a.fps
    x, y = st.x - W / 2, st.y - H / 2
    turn = math.radians(st.a.turn) * (-1 if J.k % 2 == 0 else 1)
    t1, rise = ln * 0.72, min(0.27, ln * 0.14)  # hết vòng xoay; thời gian trồi lên
    band = H * 0.36
    ref, mr = J.shot(ln), J.new(ln)

    def fn(t):
        p = clamp(t / t1)
        w = turn * (1 - p) if t < t1 else 0
        h = mix(-st.bw - 1, min(W, H) * 0.045, e_out(seg(t, 0, 0.15))) + (band - min(W, H) * 0.045) * p ** 2.2
        h += (H / 2 + st.bw + 2 - h) * e_io(seg(t, ln - 0.2, ln - 0.5 / fps))
        d = h - np.abs(x * math.sin(w) + y * math.cos(w))
        inner = J.pool(int(t * fps / 3 + 1e-6)) if t < t1 - 0.1 else J.shot(t)  # đổi cảnh mỗi 3 khung hình
        out = st.cut(inner, d)
        keep = 1 - seg(t, t1 + rise, ln - 0.12)
        if keep > 0:
            o = cutout(J.prev(t), J.old(t))
            out = over(out, cv2.convertScaleAbs(o, alpha=keep))
        if t >= t1 - 1e-6 and mr.any():
            q = e_out(seg(t, t1, t1 + rise))
            o, z = cutout(J.shot(t), J.new(t)), mix(0.35, 1, q)
            out = over(out, place(o, W, H, W / 2 - 0.5, mix(H * 1.05, H / 2 - 0.5, q), z) if q < 1 else o)
        return out
    return fn


def panels(st, J):
    """Chủ thể mới đứng ra trước, nền mới bật lên từng mảnh: mỗi mảnh loé xám trắng một khung hình, đường nối đen mảnh."""
    W, H, ln, k, fps = st.W, st.H, J.ln, J.k, st.a.fps
    kind, n = st.a.cut if st.a.cut != "xen" else CUTS[k % len(CUTS)], st.a.parts
    big, ds = np.full((H, W), 1e4, np.float32), []
    if kind in ("doc", "ngang", "xien"):
        v, size = {"doc": (st.x, W), "ngang": (st.y, H), "xien": (st.x + (st.y - H / 2) * min(0.36, 0.42 * W / H) * (1 if k % 2 else -1), W)}[kind]
        for i in range(n): ds.append(np.minimum(v - i * size / n if i else big, (i + 1) * size / n - v if i < n - 1 else big))
    elif kind == "goc":
        for qx, qy in ((1, 1), (1, 0), (0, 0), (0, 1)):
            ds.append(np.minimum(st.x - W / 2 if qx else W / 2 - st.x, st.y - H / 2 if qy else H / 2 - st.y))
    else:  # thoi: bốn tam giác ghép hình thoi, rồi bốn góc
        dm = (1 - np.abs(st.x - W / 2) / (W / 2) - np.abs(st.y - H / 2) / (H / 2)) * (W * H / 2 / math.hypot(W, H))
        q = [np.minimum(W / 2 - st.x if i in (0, 3) else st.x - W / 2, H / 2 - st.y if i < 2 else st.y - H / 2) for i in range(4)]
        ds = [np.minimum(v, dm) for v in q] + [np.maximum(-dm, -1e4)]
    if k % 2 and kind != "thoi": ds = ds[::-1]
    step, seam = (ln - 0.1) / len(ds), max(1.0, min(W, H) * 0.0014)

    def fn(t):
        if t > ln - 0.9 / fps: return J.shot(t)
        im, out = J.shot(t), blank(W, H)
        for j, d in enumerate(ds):
            u = t - j * step - 0.05
            if u < -1e-6: break
            a = np.clip(d + 0.5, 0, 1)
            if u < 0.9 / fps and st.a.flash > 0:
                out = over(out, flat((H, W), a * min(1, st.a.flash * 1.4), (205, 208, 212)))
                continue
            f = cutout(im, (a * 255).astype(np.uint8))
            out = over(out, over(f, flat((H, W), a * np.clip(seam - d + 0.5, 0, 1) * 0.9, (8, 8, 10))))
        m = J.new(t)
        if m.any(): out = over(out, cutout(im, m))
        return out
    return fn


def drop(st, J):
    """Cả cảnh mới là khung nhỏ có viền bay từ góc vào rồi lớn lên kín màn hình (không có trong clip gốc)."""
    W, H, ln = st.W, st.H, J.ln
    sx, sy = ((-1, -1), (1, 1), (1, -1), (-1, 1))[J.k % 4]

    def one(t):
        p = e_out(clamp(t / ln))
        s, r = mix(0.22, 1, p), 16 * sx * (1 - p)
        cx, cy = W / 2 + sx * W * 0.72 * (1 - p), H / 2 + sy * H * 0.66 * (1 - p)
        a = math.radians(r)
        x, y = st.x - cx, st.y - cy
        u, v = x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)
        d = np.minimum(W * s / 2 - np.abs(u), H * s / 2 - np.abs(v))
        return st.cut(place(J.shot(t), W, H, cx, cy, s, r, edge=True), d)
    return lambda t: blur_time(one, t, 0.7 / st.a.fps, st.a.blur)


def corners(st, J):
    """Bốn góc bật bốn cảnh theo phách sau lưng nhân vật đang đứng hình, đủ bốn thì phóng vào góc của cảnh kế."""
    W, H, ln, fps = st.W, st.H, J.ln, st.a.fps
    slots = [(J.k + i) % 4 for i in (1, 2, 3, 0)]
    shows, step = [*J.others, J.shot], ln / 4
    man = cutout(J.prev(0), J.old(0))

    def fn(t):
        out = blank(W, H)
        z = 1 + e_io(seg(t, ln - min(step * 0.6, 0.3), ln - 0.5 / fps))
        tx, ty = slots[3] % 2, slots[3] // 2
        for j, (q, f) in enumerate(zip(slots, shows)):
            u = t - j * step
            if u < -1e-6: break
            cx, cy = W / 2 + (q % 2 - 0.5) * W / 2 * z - (tx - 0.5) * W * (z - 1), H / 2 + (q // 2 - 0.5) * H / 2 * z - (ty - 0.5) * H * (z - 1)
            d = np.minimum(W / 4 * z - np.abs(st.x - cx), H / 4 * z - np.abs(st.y - cy))
            im = place(f(t), W, H, cx, cy, 0.5 * z, edge=True)
            w = st.a.flash * (1 - seg(u, 0.02, 0.12))
            if w > 0: im[..., :3] = cv2.addWeighted(im[..., :3], 1 - w, np.full_like(im[..., :3], 255), w, 0)
            out = over(out, cutout(im, (np.clip(d + 0.5, 0, 1) * 255).astype(np.uint8)))
        return over(out, cv2.convertScaleAbs(place(man, W, H, W / 2 - 0.5, H / 2 - 0.5, z) if z > 1 else man, alpha=1 - (z - 1)))
    return fn


def settle(st, J):
    """Cắt thẳng đúng phách: ảnh loá sáng, nghiêng, phóng to rồi về thăng bằng; cuối cảnh tối dần về đen. Chạy SAU chỗ cắt."""
    W, H, ln, side = st.W, st.H, J.ln, -1 if J.k % 2 else 1

    def one(t):
        p = e_expo(clamp(t / ln)) if t < ln - 1e-6 else 1
        r = st.a.angle * side * (1 - p)
        im = place(J.shot(t), W, H, W / 2, H / 2, cover_rot(W, H, r) * mix(1.3, 1, p), r, edge=True)
        g = 1 - seg(t, 0, ln * 0.85)
        if g > 0:  # sáng, tương phản, phơi sáng cùng tăng: vùng sáng cháy trắng, màu gắt
            c = im[..., :3].astype(np.float32) / 255
            c = (c - 0.5) * (1 + 0.35 * g) + 0.5 + 0.2 * g
            gray = c.mean(2, keepdims=True)
            c = (gray + (c - gray) * (1 + 0.45 * g)) * (1 + 0.45 * g)
            im = np.dstack([(np.clip(c, 0, 1) * 255).astype(np.uint8), im[..., 3]])
        im[..., 3] = 255
        return im
    return lambda t: blur_time(one, t, 1 / st.a.fps, st.a.blur * 2 if t < ln * 0.5 and st.a.blur > 1 else 1)


def ink(st, J):
    """Vệt mực loang từ giữa ra: cảnh mới hiện trong vết mực có ngón tua, mép có nét cọ tối, loang chậm dần tới kín khung."""
    W, H, ln = st.W, st.H, J.ln
    rng = np.random.default_rng(7 + J.k)
    cx, cy = W * (0.5 + rng.uniform(-0.04, 0.04)), H * (0.46 + rng.uniform(-0.03, 0.03))
    dx, dy = st.x - cx, st.y - cy
    r = np.hypot(dx, dy)
    th = (np.arctan2(dy, dx) + math.pi) / (2 * math.pi)

    def tex(na, nr, oct_):  # nhiễu trong toạ độ cực: dày theo góc, thưa theo bán kính -> tua mực toả ra
        t = np.zeros((nr, na), np.float32)
        for k, (fa, fr, w) in enumerate(oct_):
            g = rng.random((fr, fa + 1)).astype(np.float32)
            g[:, -1] = g[:, 0]  # nối liền chỗ góc 0 và 360 độ
            t += w * cv2.resize(g, (na + na // fa, nr), interpolation=cv2.INTER_CUBIC)[:, :na]
        return (t - t.min()) / max(1e-6, t.max() - t.min())
    rmax = math.hypot(max(cx, W - cx), max(cy, H - cy))
    fing = tex(720, 64, [(9, 3, 1.0), (31, 5, 0.7), (97, 7, 0.45)])
    fine = tex(720, 160, [(55, 16, 1.0), (110, 26, 0.6)])
    mx = (th * 719).astype(np.float32)
    my = np.clip(r / rmax * 63, 0, 63).astype(np.float32)
    nf = cv2.remap(fing, mx, my, cv2.INTER_LINEAR)
    nn = cv2.remap(fine, mx, np.clip(r / rmax * 159, 0, 159).astype(np.float32), cv2.INTER_LINEAR)
    # mảng cọ xiên rải khắp: mực thấm nhiều chỗ cùng lúc chứ không chỉ một mép tròn
    q = np.zeros((H, W), np.float32)
    for n_, w_ in ((5, 1.0), (11, 0.6), (23, 0.35)):
        g = cv2.resize(rng.random((n_, n_)).astype(np.float32), (W * 2, H * 2), interpolation=cv2.INTER_CUBIC)
        M = cv2.getRotationMatrix2D((W, H), -35, 1)
        M[0, 1] *= 2.6; M[1, 1] *= 2.6  # kéo dài theo một hướng như nét cọ
        q += w_ * cv2.warpAffine(g, M, (W * 2, H * 2))[H // 2:H // 2 + H, W // 2:W // 2 + W]
    q = (q - q.min()) / max(1e-6, q.max() - q.min())
    shape = r * (0.62 + 0.4 * (nf - 0.5) + 0.14 * (nn - 0.5)) + rmax * 0.55 * q  # khoảng cách "méo" tới tâm vết mực
    soft, band = 0.18 * min(W, H), 0.2 * min(W, H)  # mép mực xám rộng: cảnh mới hiện mờ dần qua vệt
    end = shape.max() + soft

    def fn(t):
        p = clamp(t / ln)
        R = end * (0.14 + 0.86 * p) if p < 1 else end * 2  # loang nhanh lúc đầu, chậm dần
        d = R - shape
        al = np.clip(d / soft, 0, 1) ** 1.4
        im = J.shot(t)[..., :3].astype(np.float32)
        e = np.clip(d / soft * 4, 0, 1) * np.clip(1 - (d - soft * 0.4) / band, 0, 1)  # dải mép mực
        dark = np.clip((nn - 0.55) * 4, 0, 1) * e * (1 - p) ** 0.6
        im *= (1 - 0.85 * dark)[..., None]
        al = np.maximum(al, dark * 0.9)  # nét cọ tối nằm đè lên cảnh cũ
        return np.concatenate([im * al[..., None], al[..., None] * 255], axis=2).round().astype(np.uint8)
    return fn


class Pendulum:
    """Đồng hồ quả quýt treo xích, trục ở trên khung, đung đưa qua lại. a(t): góc độ, dương là lệch phải."""

    def __init__(self, W, H, amp):
        from PIL import Image, ImageDraw, ImageFont
        self.W, self.H = W, H
        u = min(W, H)
        self.L = 1.15 * H if W >= H else 0.95 * H
        self.px, self.py = W * 0.5, 0.8 * H - self.L  # trục ở trên khung, đồng hồ nằm ở khoảng 4/5 chiều cao
        self.amp = amp or min(28.0, math.degrees(math.asin(min(0.9, 0.3 * W / self.L))))  # mỗi bên với tới khoảng 0,3 bề ngang
        R, k = 0.12 * u, 3
        lw, top = round(self.L), round(0.06 * u)
        cw = round(2 * R + 0.1 * u)
        ch = lw + round(R + 0.05 * u)
        im = Image.new("RGBA", (cw * k, 2 * ch * k), (0, 0, 0, 0))  # trục ở giữa ảnh: xoay quanh tâm ảnh
        d = ImageDraw.Draw(im)
        cx, py = cw * k / 2, ch * k
        cy = py + lw * k
        gold, dark, face = (214, 172, 74, 255), (120, 84, 28, 255), (246, 236, 210, 255)
        n = int(lw / (0.022 * u))
        for i in range(n):  # mắt xích vàng, xen dọc ngang
            y = py + (i + 0.5) * (lw - R - top) * k / n
            a_, b_ = (0.007 * u * k, 0.012 * u * k) if i % 2 else (0.004 * u * k, 0.012 * u * k)
            d.ellipse((cx - a_, y - b_, cx + a_, y + b_), outline=gold, width=max(2, round(0.003 * u * k)))
        d.ellipse((cx - 0.035 * u * k, cy - R * k - top * k, cx + 0.035 * u * k, cy - R * k - top * k + 0.07 * u * k), outline=gold, width=round(0.008 * u * k))
        d.rectangle((cx - 0.016 * u * k, cy - R * k - top * k * 0.45, cx + 0.016 * u * k, cy - R * k + 2), fill=gold, outline=dark)
        d.ellipse((cx - R * k, cy - R * k, cx + R * k, cy + R * k), fill=dark)
        d.ellipse((cx - R * k * 0.96, cy - R * k * 0.96, cx + R * k * 0.96, cy + R * k * 0.96), fill=gold)
        d.ellipse((cx - R * k * 0.84, cy - R * k * 0.84, cx + R * k * 0.84, cy + R * k * 0.84), fill=dark)
        d.ellipse((cx - R * k * 0.81, cy - R * k * 0.81, cx + R * k * 0.81, cy + R * k * 0.81), fill=face)
        try:
            f = ImageFont.truetype("cambriab.ttf", round(R * k * 0.2))
        except OSError:
            f = ImageFont.load_default()
        for h in range(12):
            th = math.radians(h * 30)
            r1, r2 = R * k * 0.78, R * k * (0.72 if h % 3 else 0.68)
            d.line((cx + r1 * math.sin(th), cy - r1 * math.cos(th), cx + r2 * math.sin(th), cy - r2 * math.cos(th)), fill=(40, 30, 20, 255), width=round(R * k * 0.025))
            rn = ("XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI")[h]
            r3 = R * k * 0.56
            d.text((cx + r3 * math.sin(th), cy - r3 * math.cos(th)), rn, font=f, fill=(40, 30, 20, 255), anchor="mm")
        for ang, ln_, w_ in ((305, 0.36, 0.05), (60, 0.55, 0.035)):  # kim giờ, kim phút
            th = math.radians(ang)
            d.line((cx, cy, cx + R * k * ln_ * math.sin(th), cy - R * k * ln_ * math.cos(th)), fill=(25, 20, 15, 255), width=round(R * k * w_))
        d.ellipse((cx - R * k * 0.05, cy - R * k * 0.05, cx + R * k * 0.05, cy + R * k * 0.05), fill=(25, 20, 15, 255))
        im = im.resize((cw, 2 * ch), Image.LANCZOS)
        self.img = from_pil(im)
        self.img = over(cv2.GaussianBlur(np.dstack([np.zeros((2 * ch, cw, 3), np.uint8), (self.img[..., 3] * 0.45).astype(np.uint8)]), (0, 0), 0.012 * u), self.img)  # bóng mờ
        self.keys = []  # (bắt đầu, dài, hướng): hướng 1 là từ phải sang trái

    def angle(self, t):
        A, side = self.amp, 1.0
        for t0, ln, s in self.keys:
            if t < t0: break
            if t < t0 + ln: return A * s * math.cos(math.pi * (t - t0) / ln)
            side = -s
        sway = 0.12 * A * (1 - math.cos(2 * math.pi * t / 1.3)) / 2  # rung nhẹ khi đứng ở đầu cung
        return side * (A - sway)

    def frame(self, t):
        return place(self.img, self.W, self.H, self.px, self.py, 1.0, -self.angle(t))  # ảnh có trục ở tâm


def watch(st, J):
    """Đồng hồ quả quýt đung đưa: dây xích quét qua khung, phía dây đã đi qua là cảnh mới, chỗ mới mở loé sáng."""
    W, H, ln, pd = st.W, st.H, J.ln, st.pend
    s = J.side
    ph = np.degrees(np.arctan2(st.x - pd.px, st.y - pd.py))  # góc của từng điểm nhìn từ trục, dương là bên phải
    big = max(abs(float(ph.min())), abs(float(ph.max()))) + 1
    soft = 0.6

    def fn(t):
        p = clamp(t / ln)
        a = s * pd.amp * math.cos(math.pi * p)  # góc dây xích lúc này
        # mép cảnh mới trùng dây xích; nửa sau giãn dần để kịp phủ góc khung phía dây đi tới
        w = a * mix(1, big / pd.amp, clamp((p - 0.5) / 0.5) ** 2)
        d = (ph - w) * s if p < 1 else np.full_like(ph, 99)
        al = np.clip(d / soft + 0.5, 0, 1)
        im = J.shot(t)[..., :3].astype(np.float32)
        g = min(0.9, st.a.flash * 1.6 * (1 - seg(t, 0, ln * 0.35)))  # vừa mở: loé trắng như clip gốc
        if g > 0: im += (255 - im) * g
        return np.concatenate([im * al[..., None], al[..., None] * 255], axis=2).round().astype(np.uint8)
    return fn


def blinds(st, J):
    """Rèm sọc ngang: cảnh mới hiện từ các vạch mảnh cách đều, mép dưới đứng yên, mép trên dâng đều tới khi kín khung."""
    W, H, ln = st.W, st.H, J.ln
    n = st.a.slats or round(H / (min(W, H) / 12))
    pitch = H / n
    low = pitch - (st.y[:, :1] - 0.5) % pitch  # khoảng cách tới mép dưới của sọc, px

    def fn(t):
        p = clamp(t / ln)
        h = pitch * p + (1 - p)  # vạch đầu tiên dày ít nhất 1 điểm ảnh
        al = np.clip(h - low + 1, 0, 1) if p < 1 else np.ones_like(low)
        im = J.shot(t)[..., :3].astype(np.float32)
        return np.dstack([im * al[..., None], np.broadcast_to(al * 255, (H, W))]).round().astype(np.uint8)
    return fn


def rail(im, W, H):
    """Hai hàng gạch đứt dọc hai mép, đen trên cảnh sáng, trắng trên cảnh tối."""
    u = min(W, H)
    x0, w, step = round(0.035 * u), max(2, round(0.013 * u)), 0.075 * u
    o = np.zeros((H, W, 4), np.uint8)
    on = ((np.arange(H) + 0.3 * step) % step) < 0.76 * step
    for x in (x0, W - x0 - w):
        v = 0 if cv2.cvtColor(im[:, x:x + w, :3], cv2.COLOR_RGB2GRAY).mean() > 120 else 245
        o[on, x:x + w] = (v, v, v, 255)
    return o


def zoom_blur(im, k):
    """Nhoè toả từ tâm; k: phần phóng to lớn nhất."""
    H, W = im.shape[:2]
    for q in (1, 2, 4, 8):
        z = 1 + k * q / 15
        M = np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z)]])
        im = cv2.addWeighted(im, 0.5, cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), 0.5, 0)
    return im


def curve(u, pts):
    return float(np.interp(u, [p[0] for p in pts], [p[1] for p in pts]))


EYE_OPEN = ((0, 0.003), (0.13, 0.008), (0.22, 0.035), (0.35, 0.09), (0.48, 0.16), (0.55, 0.26), (0.68, 0.43), (0.75, 0.6), (0.82, 0.77), (0.9, 0.88),
            (0.95, 0.8), (1.02, 0.66), (1.15, 0.38), (1.28, 0.22), (1.35, 0.15), (1.48, 0.06), (1.55, 0.034), (1.65, 0.014), (1.75, 0.004), (2, 0.003))


def eye(st, J):
    """Chớp mắt: khe mắt mở ra ảnh đen trắng, loé sang màu, nhân vật đứng hẳn ra ngoài mí, nền khép thành một vạch, vệt sáng ống kính. Chạy CẢ cảnh."""
    W, H, T = st.W, st.H, J.ln
    q = 4  # vệt sáng mờ sẵn nên vẽ nhỏ rồi phóng
    gy, gx = np.mgrid[0:H // q, 0:W // q].astype(np.float32)
    gx, gy = gx * q / W, gy * q / H
    asp = W / H
    tall = min(H, W)  # khung dọc: mắt không cao quá bề ngang
    X = (st.x - W / 2) / (0.53 * W)
    Y = st.y - H / 2 if H <= W else st.y - H * 0.45

    def warp(t):  # giờ của cảnh -> giờ trong nhịp gốc 2 giây; cảnh dài thì chỉ kéo đoạn mí khép
        if T <= 2: return t * 2 / T
        return t if t < 0.95 else 2 - (T - t) if t > T - 0.4 else 0.95 + (t - 0.95) * 0.65 / (T - 1.35)

    def blob(o, cx, cy, rx, ry, col, k, ang=0.0, soft=1.0):
        if k <= 0.004: return
        dx, dy = (gx - cx) * (asp if asp > 1 else 1), (gy - cy) * (1 if asp > 1 else 1 / asp)
        c, s = math.cos(ang), math.sin(ang)
        r = np.sqrt(((dx * c + dy * s) / rx) ** 2 + ((dy * c - dx * s) / ry) ** 2)
        o += (np.clip((1 - r) / soft, 0, 1) ** 1.3 * k)[..., None] * np.float32(col)

    def big(o):
        return cv2.resize(cv2.GaussianBlur(o, (0, 0), H / q * 0.012), (W, H), interpolation=cv2.INTER_LINEAR)

    def leak(u, lit):  # vệt sáng phủ cả khung quanh lúc đổi cảnh; u tính từ đầu cảnh cũ
        o = np.full((H // q, W // q, 3), (15, 14, 17), np.float32)
        g = seg(u, 1.72, 2.1)
        if lit % 2 == 0:
            blob(o, 0.05 + 0.03 * g, 0.42, 0.44, 0.66, (46, 45, 84), 1.0, 0.2, 0.7)
            blob(o, 0.2, 0.5, 0.19, 0.32, (30, 30, 62), 0.8, 0.3, 0.6)
            blob(o, 0.98, 0.9, 0.56, 0.44, (44, 54, 74), 1.0, -0.5, 0.7)
            blob(o, 0.82, 0.62, 0.1, 0.16, (34, 34, 66), 1 - g, 0.4, 0.8)
            a = 1 - seg(u, 1.8, 1.9)
            blob(o, 0.13, 0.67, 0.08, 0.035, (190, 200, 130), a, 0.25)
            blob(o, 0.11, 0.7, 0.06, 0.04, (90, 160, 210), a, 0.25)
            b = seg(u, 1.8, 1.96)
            blob(o, 0.2 + 0.01 * g, 0.55, 0.14, 0.21, (80, 120, 200), b, -0.5)
            blob(o, 0.19 + 0.01 * g, 0.53, 0.095, 0.15, (195, 235, 215), b * 1.3, -0.5)
            blob(o, 0.175, 0.46, 0.13, 0.07, (200, 185, 70), b * 1.2, 0.4)
        else:
            b = seg(u, 1.86, 2.0)
            blob(o, 0.86, 0.55, 0.16, 0.3, (22, 44, 72), b, 0.5, 0.7)
            blob(o, 0.8, 0.5, 0.05, 0.17, (30, 62, 66), b, 0.25, 0.8)
            blob(o, 0.89, 0.57, 0.035, 0.035, (90, 130, 110), b, 0)
            blob(o, 0.99, 0.3, 0.1, 0.4, (16, 20, 48), b, 0.2, 0.8)
        return big(o)

    def glint(u):  # đốm sáng trôi trên nền trong mắt
        o = np.zeros((H // q, W // q, 3), np.float32)
        a = curve(u, ((0.78, 0), (0.88, 0.7), (0.95, 1), (1.05, 1), (1.2, 0.35), (1.3, 0)))
        if a > 0:
            m = seg(u, 0.85, 1.25)
            cx, cy = mix(0.76, 0.83, m), mix(0.53, 0.42, m)
            blob(o, cx, cy, 0.14, 0.2, (90, 140, 235), a, -0.5)
            blob(o, cx, cy, 0.11, 0.15, (215, 245, 235), a * 1.1, -0.5)
        blob(o, 0.93, 0.5, 0.3, 0.4, (60, 62, 120), curve(u, ((0.2, 0), (0.5, 0.8), (1.0, 0.8), (1.4, 0.3))), 0, 0.9)
        b = curve(u, ((0.95, 0), (1.1, 0.7), (1.35, 0.7), (1.5, 0)))
        blob(o, mix(0.16, 0.3, seg(u, 0.95, 1.5)), 0.5, 0.09, 0.2, (110, 170, 190), b, 0.4)
        return big(o)

    def one(t):
        u = clamp(warp(t), 0, 2)
        src = J.raw(t)[..., :3]
        out = np.zeros((H, W, 3), np.float32)
        B = curve(u, EYE_OPEN) * tall / 2
        color = u >= 0.9
        r = np.sqrt(X * X + (Y / max(B, 0.9)) ** 2)
        al = np.clip((1.04 - r) / 0.42, 0, 1)
        al = al * al * (3 - 2 * al) * np.clip(1.25 - np.abs(X) ** 2.2, 0, 1)  # hai khoé mắt tối dần
        al = np.maximum(al, 0.12 * np.clip(1.35 - r, 0, 1) * min(1, B / (0.05 * H)))  # quầng mờ quanh mí
        if u < 1.76 or u < 0.2:
            if color:
                bg = src.astype(np.float32)
            else:  # đen trắng gắt, ánh tím lạnh
                g = cv2.cvtColor(src, cv2.COLOR_RGB2GRAY).astype(np.float32) / 255
                lo, hi = J.tone
                g = np.clip((g - lo) / (hi - lo), 0, 1)
                g = g * g * (3 - 2 * g)
                bg = np.stack([curve_lut(g, 160, 246), curve_lut(g, 150, 234), curve_lut(g, 232, 255)], axis=2)
            f = 1 - seg(u, 0.9, 1.03)
            if color and f > 0:
                bg = zoom_blur(bg, 0.16 * f) * (1 + 1.1 * f * st.a.flash)
            gl = glint(u)
            bg = bg + (255 - np.minimum(bg, 255)) * gl / 255
            out = np.minimum(bg, 255) * al[..., None]
        if color:  # nhân vật đủ màu, đứng ngoài mí mắt
            fade = 1 if J.last else 1 - seg(u, 1.79, 1.94)
            if fade > 0:
                m = J.new(t)
                c = np.dstack([src, m]).astype(np.float32)
                c[..., :3] *= (c[..., 3:] / 255)
                k = 0.22 * (1 - seg(u, 0.9, 1.03)) + 0.35 * (1 - fade)
                if k > 0.004: c = zoom_blur(c, k)
                c[..., :3] *= 1 + 0.7 * (1 - seg(u, 0.9, 1.0)) * st.a.flash
                a = c[..., 3:] / 255 * fade
                out = out * (1 - a) + np.minimum(c[..., :3], 255) * fade
        lk = leak(u, J.k) if u >= 1.72 and not J.last else leak(2 + u, J.k - 1) if u < 0.1 and J.lit else None
        if lk is not None: out = out + (255 - np.minimum(out, 255)) * lk / 255
        return np.dstack([np.clip(out, 0, 255).astype(np.uint8), np.full((H, W), 255, np.uint8)])
    return one


def noise(rng, W, H, nx, ny, octaves=4):
    """Nhiễu mềm 0..1; nx, ny: số gợn theo bề ngang, bề cao ở lớp to nhất."""
    o = np.zeros((H, W), np.float32)
    for k in range(octaves):
        o += cv2.resize(rng.random((ny * 2 ** k + 2, nx * 2 ** k + 2)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * 0.55 ** k
    return (o - o.min()) / max(1e-6, float(o.max() - o.min()))


def comic(rng, W, H):
    """Một trang truyện đen trắng vẽ bằng máy: khung lệch, vạch tốc độ, mảng mực, bong bóng có cột chữ. Chỉ để làm nền nhoè."""
    im = np.full((H, W), 236, np.uint8)
    xs = [0, *sorted(rng.uniform(0.2, 0.8, int(rng.integers(1, 4))) * W), W]
    for a, b in zip(xs[:-1], xs[1:]):
        ys = [0, rng.uniform(0.35, 0.65) * H, H] if rng.random() < 0.55 else [0, H]
        for c, d in zip(ys[:-1], ys[1:]):
            g, sk = 0.008 * W, rng.uniform(-0.03, 0.03) * W
            box = np.int32([[a + g + sk, c + g], [b - g + sk, c + g], [b - g - sk, d - g], [a + g - sk, d - g]])
            pane = np.full((H, W), int(rng.choice([18, 90, 170, 225], p=[0.3, 0.2, 0.2, 0.3])), np.uint8)
            ink_ = 245 if pane[0, 0] < 100 else 15
            if rng.random() < 0.6:  # vạch tốc độ toả từ một điểm
                px, py = rng.uniform(a, b), rng.uniform(c, d)
                for q in rng.uniform(0, 2 * math.pi, 60):
                    r0 = rng.uniform(0.12, 0.3) * W
                    cv2.line(pane, (int(px + r0 * math.cos(q)), int(py + r0 * math.sin(q))), (int(px + W * math.cos(q)), int(py + W * math.sin(q))), ink_, int(rng.integers(1, max(2, W // 160) + 1)))
            n_ = noise(rng, W, H, 5, 4, 5)
            pane[n_ > rng.uniform(0.58, 0.7)] = ink_
            m = np.zeros((H, W), np.uint8)
            cv2.fillConvexPoly(m, box, 1)
            im[m > 0] = pane[m > 0]
            cv2.polylines(im, [box], True, 0, max(2, W // 240))
    for _ in range(int(rng.integers(1, 4))):  # bong bóng thoại
        x, y, w, h = rng.uniform(0.02, 0.86) * W, rng.uniform(0.05, 0.4) * H, rng.uniform(0.09, 0.15) * W, rng.uniform(0.4, 0.62) * H
        if rng.random() < 0.6: cv2.rectangle(im, (int(x), int(y)), (int(x + w), int(y + h)), 250, -1)
        else: cv2.ellipse(im, (int(x + w / 2), int(y + h / 2)), (int(w * 0.75), int(h / 2)), 0, 0, 360, 250, -1)
        k = w / 5
        for cx in (x + w * 0.3, x + w * 0.62):
            yy = y + h * 0.12
            while yy < y + h * rng.uniform(0.7, 0.9):  # nét giả chữ, không phải chữ thật
                for _ in range(4):
                    p0 = (int(cx + rng.uniform(-0.5, 0.5) * k), int(yy + rng.uniform(0, 0.8) * k))
                    cv2.line(im, p0, (int(p0[0] + rng.uniform(-0.6, 0.6) * k), int(p0[1] + rng.uniform(-0.1, 0.5) * k)), 20, max(1, W // 320))
                yy += k * 1.25
    return im


def ember(st, J):
    """Bóng người một màu trồi lên trên nền đen, lửa cháy từ trên xuống lộ nhân vật đỏ sẫm, loé sáng, nền trang truyện đen trắng nháy sau lưng. Chạy CẢ cảnh."""
    import colorsys
    W, H, T, a = st.W, st.H, J.ln, st.a
    rng = np.random.default_rng(11 + J.k)
    hue, sat, _ = colorsys.rgb_to_hsv(*(c / 255 for c in rgb(a.tint)))

    turn = -1 if 0.42 < hue < 0.8 else 1  # màu lạnh: vùng tối ngả tím chứ không ngả lục

    def ton(dh, s_, v):
        return np.float32([c * 255 for c in colorsys.hsv_to_rgb((hue + turn * dh / 360) % 1, min(1, sat * s_), v)])
    yy = np.linspace(0, 1, H, dtype=np.float32)
    keys = np.stack([ton(-6, 0.9, 0.95), ton(1, 1, 0.98), ton(5, 0.73, 0.99)])
    grad = np.stack([np.interp(yy, (0, 0.55, 1), keys[:, c]) for c in range(3)], axis=1)[:, None].astype(np.float32)  # sẫm trên, nhạt dưới
    ramp_d = np.stack([ton(-20, 1, 0), ton(-30, 1.05, 0.42), ton(-22, 1.05, 0.8), ton(-8, 0.98, 0.98)])  # đỏ sẫm lúc vừa cháy xong
    ramp_b = np.stack([ton(-20, 1, 0), ton(-20, 1, 0.66), ton(-5, 0.97, 1.0), ton(12, 0.6, 1.0)])  # cam rực lúc sau
    pal = {k: np.stack([np.interp(np.arange(256) / 255, (0, 0.3, 0.7, 1), v[:, c]) for c in range(3)], axis=1).astype(np.float32) for k, v in (("d", ramp_d), ("b", ramp_b))}
    lick = noise(rng, W, H, 7, 2, 5)  # lưỡi lửa: gợn dọc
    grain = cv2.resize(rng.random((max(2, H * 540 // min(W, H)), max(2, W * 540 // min(W, H)))).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
    smoke = noise(rng, W, H * 2, 6, 5, 6)
    f = st.y / H + (lick - 0.5) * 0.34
    wx, wy = noise(rng, W, H, 14, 9, 3) - 0.5, noise(rng, W, H, 14, 9, 3) - 0.5
    ex = np.maximum(np.abs(st.x - W / 2) / (W / 2), np.abs(st.y - H / 2) / (H / 2))
    vig = np.clip(1.32 - 1.15 * ex ** 3.2, 0.05, 1)[..., None]
    edge = np.clip((ex - 0.35) / 0.6, 0, 1)[..., None]
    memo = {}

    def page(i):  # trang nền: xám, giữa còn nét, ra mép thì nhoè và tối
        i %= len(J.pages) if J.pages else 24
        if i not in memo:
            if len(memo) > 30: memo.pop(next(iter(memo)))
            if J.pages:
                g = cv2.cvtColor(cover(load(J.pages[i]), W, H, a.focus)[..., :3], cv2.COLOR_RGB2GRAY)
            else:
                g = cv2.resize(comic(np.random.default_rng(100 + i), W // 2, H // 2), (W, H), interpolation=cv2.INTER_LINEAR)
            g = np.dstack([g] * 3)
            lo, hi = cv2.GaussianBlur(g, (0, 0), min(W, H) * 0.009), cv2.GaussianBlur(zoom_blur(g, 0.12), (0, 0), min(W, H) * 0.016)
            memo[i] = np.clip((18 + (lo * (1 - edge) + hi * edge) * 0.82) * vig * (0.72 + 0.5 * smoke[i % 7 * H // 8:i % 7 * H // 8 + H, :, None]), 0, 255).astype(np.uint8)
        return memo[i]

    def tone(im, k, m):
        g = cv2.cvtColor(im, cv2.COLOR_RGB2GRAY).astype(np.float32)
        lo, hi = J.tone
        g = np.clip((g / 255 - lo) / (hi - lo), 0, 1) ** 1.1
        return pal[k][(g * 255).astype(np.uint8)]

    def one(t):
        u = t if T >= 2.8 else t * 2.8 / T
        im, m = J.raw(t)[..., :3], J.new(t)
        if u < 1.8:
            p = clamp((u + 0.08) / 1.36)
            dy = round(H * (1 - p))
            fm = m.astype(np.float32) / 255
            inner = np.clip(cv2.GaussianBlur(fm, (0, 0), min(W, H) * 0.006) * 2 - 1, 0, 1)[..., None]  # viền trong sẫm
            flat_ = (0.35 + 0.65 * inner) * fm[..., None]  # dải màu đứng yên theo khung, bóng người trồi qua
            if dy > 0:
                out = np.zeros((H, W, 3), np.float32)
                out[dy:] = flat_[:H - dy] * grad[dy:]
                return pack(out)
            flat_ = flat_ * grad
            q = seg(u, 1.24, 1.76)
            if q <= 0: return pack(flat_)
            d = mix(-0.2, 1.42, q) - f  # dương: đã cháy qua
            dark = tone(im, "d", m) * fm[..., None]
            keep = np.clip((0.02 - d + (grain - 0.5) * 0.1) * 40, 0, 1)[..., None]  # mép dưới lởm chởm như tro
            out = dark * (1 - keep) + flat_ * keep
            z = np.clip(np.where(d > 0.12, 1 - (d - 0.12) / 0.42, 1 - (0.12 - d) / 0.26), 0, 1)  # vùng đang cháy
            cx = J.cx
            bx = cx + (st.x - cx) / (1 + 0.75 * z)  # bóng bị kéo xoè sang hai bên
            sw = cv2.remap(fm, bx + wx * 0.05 * W * z, st.y + wy * 0.08 * H * z, cv2.INTER_LINEAR)
            sw = cv2.GaussianBlur(sw, (0, 0), min(W, H) * 0.006)
            oy = int((q * 0.8) * H)
            s_ = smoke[oy:oy + H]
            side = np.clip((st.x - cx) / (0.3 * W) * 0.5 + 0.5, 0, 1)
            heat = np.clip(0.92 - side * 0.85 + (s_ - 0.5) * 1.5, 0, 1)[..., None]  # trái vàng cam, phải đỏ
            fire = np.where(heat > 0.5, mix(ton(-20, 1.05, 0.98), ton(-1, 1, 1), (heat - 0.5) * 2), mix(ton(-38, 1.1, 0.38), ton(-20, 1.05, 0.98), heat * 2))
            fa = np.clip(sw * z ** 0.7 * (0.45 + 0.9 * s_) * 1.35, 0, 1)[..., None] * (1 - 0.85 * keep) * min(1, q * 8)
            out = out * (1 - fa) + fire * fa
            sm = cv2.resize(fire * fa, (W // 8, H // 8), interpolation=cv2.INTER_AREA)
            out += cv2.resize(cv2.GaussianBlur(sm, (0, 0), H / 8 * 0.05), (W, H)) * 0.28  # hơi nóng quanh mép
            return pack(out)
        w = 1 - seg(u, 1.8, 1.99)
        sway = 1 + 0.012 * math.sin((u - 1.9) * 2.1)
        c = np.dstack([mix(np.clip((im.astype(np.float32) - 128) * 1.12 + 132, 0, 255), tone(im, "b", m), a.tone), m.astype(np.float32)])
        fm = c[..., 3] / 255
        rim = np.clip(fm - cv2.GaussianBlur(fm, (0, 0), min(W, H) * 0.007), 0, 1)
        c[..., :3] += rim[..., None] * ton(6, 0.7, 1) * 0.9  # mép người sáng rực
        c[..., :3] *= fm[..., None] * (1 + 0.9 * w * a.flash)
        c = np.minimum(c, 255)
        if w > 0.02:  # hình bị sóng nhiệt bẻ méo rồi lành lại
            k = 0.13 * w ** 1.6 * min(W, H)
            c = cv2.remap(c, st.x + wx * k, st.y + wy * k, cv2.INTER_LINEAR)
        elif sway != 1:
            c = cv2.warpAffine(c, np.float32([[sway, 0, J.cx * (1 - sway)], [0, sway, H * (1 - sway)]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
        v = max(0.0, u - 1.8) / a.page_time
        i, x = int(v), v - int(v)
        bg = page(i).astype(np.float32)
        if x < 0.35 and i: bg = mix(page(i - 1).astype(np.float32), bg, 0.5 + x / 0.7)  # trang cũ còn vương một khung
        bg *= mix(0.22, 1, seg(u, 1.84, 1.88))
        al = c[..., 3:] / 255
        sh_ = cv2.GaussianBlur(al[..., 0], (0, 0), min(W, H) * 0.018)[..., None]
        out = bg * (1 - 0.75 * sh_) * (1 - al) + c[..., :3]
        return pack(out)

    def pack(o):
        return np.dstack([np.clip(o, 0, 255).astype(np.uint8), np.full((H, W), 255, np.uint8)])
    return one


def skyline(im):
    """Đoán đường chân trời: hàng có bước nhảy sáng, màu rõ nhất trải suốt bề ngang. Trả về 0..1."""
    k = cv2.GaussianBlur(cv2.resize(im[..., :3], (96, 160), interpolation=cv2.INTER_AREA), (0, 0), 1.5).astype(np.float32)
    n, best = 6, (0.0, 0.5)
    for y in range(40, 121):  # chỉ tìm trong khoảng 1/4 tới 3/4 chiều cao
        d = k[y:y + n].mean(0) - k[y - n:y].mean(0)
        v = float(np.abs(np.median(d, axis=0)).sum()) * (1 - 0.6 * abs(y / 160 - 0.52))
        if v > best[0]: best = (v, y / 160)
    return best[1] if best[0] > 12 else 0.5


def scan(st, J):
    """Ảnh đen trắng lên màu: bầu trời loé sáng trước, rồi dải chấm vuông phát sáng quét từ đường chân trời xuống đáy khung. Chạy CẢ cảnh."""
    W, H, T, a = st.W, st.H, J.ln, st.a
    rng = np.random.default_rng(23 + J.k)
    first = J.shot(0)[..., :3]
    hz = a.horizon if a.horizon is not None else skyline(first)
    y = st.y / H
    g0 = cv2.GaussianBlur(cv2.cvtColor(first, cv2.COLOR_RGB2GRAY), (0, 0), min(W, H) * 0.004).astype(np.float32) / 255
    up = np.clip((hz - y) / 0.02 + 0.5, 0, 1)  # 1 là bầu trời
    sky_l = float(np.median(g0[y < hz])) if hz > 0.02 else 1.0
    thing = np.clip((sky_l * 0.62 - g0) / 0.08, 0, 1) * np.clip(1 - (hz - y) / max(0.05, hz * 0.62), 0, 1)  # cây, nhà sẫm sát chân trời: sáng cùng mặt đất
    fr = np.clip((y - hz) / max(0.02, 1 - hz), 0, 1)
    ground = np.interp(fr, (0, 0.1, 0.3, 0.5, 0.8, 1), (0.6, 0.95, 1.18, 1.33, 1.53, 1.7)).astype(np.float32)
    wave = noise(rng, W, H, 3, 2, 3)
    sky_o = 0.16 + 0.22 * st.x / W + 0.14 * (wave - 0.5)
    o = sky_o * up + ground * (1 - up)
    o = o * (1 - thing * up) + 0.66 * thing * up + (wave - 0.5) * 0.12 * (1 - up)
    # chấm: mỗi ô một ngưỡng riêng nên chấm tắt dần lẻ tẻ
    c = max(4, round(max(W, H) / 112))
    f = max(3, round(max(W, H) / 260))

    def cells(p_, lo):
        n = rng.random((H // p_ + 1, W // p_ + 1)).astype(np.float32)
        t_ = cv2.resize(n, ((W // p_ + 1) * p_, (H // p_ + 1) * p_), interpolation=cv2.INTER_NEAREST)[:H, :W]
        dx, dy = np.abs((st.x % p_) / p_ - 0.5), np.abs((st.y % p_) / p_ - 0.5)
        return t_, np.clip((lo - np.maximum(dx, dy)) * p_ + 0.5, 0, 1)
    tc, dot = cells(c, 0.32)
    tj, _ = cells(c, 0.32)
    tf, mesh = cells(f, 0.3)

    def ss(x, lo, hi):
        x = np.clip((x - lo) / (hi - lo), 0, 1)
        return x * x * (3 - 2 * x)

    def one(t):
        u = t if T >= 2.4 else t * 2.4 / T
        im = J.shot(t)[..., :3]
        if u >= 2.4: return np.dstack([vivid(im, 1.0), np.full((H, W), 255, np.uint8)])
        x = im.astype(np.float32)
        g = cv2.cvtColor(im, cv2.COLOR_RGB2GRAY).astype(np.float32)[..., None]
        bw = g * np.float32((0.86, 0.85, 0.9))
        s_ = u - o
        sat = ss(s_, -0.05, 0.25) * (0.45 + 0.55 * ss(s_, 0.2, 1.1))
        sat = np.maximum(sat, 0.28 * ss(np.float32(u), 0.5, 1.2))[..., None]  # phần chưa quét cũng hơi ửng màu
        out = bw * (1 - sat) + vivid(im, 1.0).astype(np.float32) * sat
        body = ss(s_, -0.12, 0.05) * (1 - ss(s_, 0.05, 0.48 - 0.1 * up))
        hue = x / np.maximum(x.max(2, keepdims=True), 30)
        gray = hue.mean(2, keepdims=True)
        hue = np.clip(gray + (hue - gray) * 2.1, 0, 1.15)  # màu tại chỗ, đẩy rực lên
        lum = (g[..., 0] / 255)
        near = up * (1 - thing)
        amp = body * np.clip(1.75 * lum ** 1.7 + 0.04, 0, 1.25)
        fine = near * body * (0.45 + 0.55 * tf) * mesh
        # chấm to: sáng dày lúc quét qua rồi thưa dần
        live = ss(s_, -0.16, 0.0) * (1 - ss(s_, 0.0, 0.62))
        big = dot * np.clip((live * 0.85 - tc) * 6, 0, 1) * (1 - 0.72 * near)
        add = hue * (amp * (0.95 * near + 0.7 * (1 - near)) + 0.5 * fine + 0.85 * big * np.clip(0.45 + lum * 1.6, 0, 1))[..., None] * 255 * a.flash / 0.45
        add += (big * np.clip((tj - 0.45) * 1.6, 0, 1))[..., None] * 150 * a.flash / 0.45  # một số chấm sáng trắng
        sm = cv2.resize(add, (max(1, W // 4), max(1, H // 4)), interpolation=cv2.INTER_AREA)
        add += cv2.resize(cv2.GaussianBlur(sm, (0, 0), min(W, H) / 4 * 0.012), (W, H)) * 0.45
        if u < 0.16:  # đốm hồng lấm tấm báo trước
            add += (dot * (tc > 0.93) * near * (1 - u / 0.16))[..., None] * np.float32((255, 170, 180)) * 0.8
        return np.dstack([np.clip(out + add, 0, 255).astype(np.uint8), np.full((H, W), 255, np.uint8)])

    def vivid(im, k):
        x = im.astype(np.float32)
        g = x.mean(2, keepdims=True)
        return np.clip(g + (x - g) * (1 + 0.18 * k), 0, 255).astype(np.uint8)
    return one


# rings: (giây, bán kính theo nửa đường chéo khung) của vòng ngoài cùng, đo từ clip gốc; ba vòng cách nhau 0,5 giây
RING = ((0, .087), (1.05, .195), (1.45, .296), (1.95, .42), (2.35, .558), (2.85, .729), (3.6, 1.04))
RING_LAG, RING_ALL = 0.5, 4.6


def rings(st, J):
    """Ba vòng tròn trượt từ góc dưới phải vào giữa rồi lần lượt nở ra, vòng ngoài mờ, vòng trong rõ dần, tới khi ảnh kín khung."""
    W, H = st.W, st.H
    k = min(1.0, max(J.ln - 0.4, J.ln * 0.85) / RING_ALL)       # cảnh ngắn thì chạy nhanh lên cho kịp nở hết
    half, ts, rs = math.hypot(W, H) / 2, [v[0] for v in RING], [v[1] for v in RING]

    ink, when = None, None
    if st.a.caption and J.k == 0:                              # chữ viết tay màu san hô, chỉ nằm trong vòng thứ ba
        ws = st.a.caption.split()
        cut = min(range(1, len(ws) + 1), key=lambda i: max(len(" ".join(ws[:i])), len(" ".join(ws[i:])))) if len(ws) > 1 else 1
        rows = [q for q in (" ".join(ws[:cut]), " ".join(ws[cut:])) if q]
        U = min(H, W * .95)
        ims = [script_text(q, U * .155, (232, 130, 108), .02) for q in rows]
        z = min(1, .62 * W / max(q.shape[1] for q in ims))
        ink, when = blank(W, H), np.full((H, W), 9.0, np.float32)
        for i, q in enumerate(ims):
            cy = H * .52 + (i - (len(ims) - 1) / 2) * U * .165 * z
            wq = q.shape[1] * z
            ink = over(ink, cv2.dilate(place(q, W, H, W * (.5 + .012 * (1 if i else -1)), cy, z, -4), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (max(1, round(U * .007)) | 1,) * 2)))
            row = np.abs(st.y - cy) < U * .0825 * z if len(ims) > 1 else np.ones((H, W), bool)
            when = np.where(row, 1.25 + (i + np.clip((st.x - W / 2) / wq + .5, 0, 1)) * 1.4 / len(ims), when).astype(np.float32)

    def fn(t):
        im, u = J.shot(t), t / k
        if ink is not None:
            im0, im = im, over(im, cv2.multiply(ink, cv2.merge([np.clip((u - when) / .12, 0, 1).astype(np.float32)] * 4), dtype=cv2.CV_8U))
        else: im0 = im
        if u >= RING_ALL: return im
        al = np.zeros((H, W), np.float32)
        for i, a in enumerate((.40, .50, 1.0)):
            v = u - i * RING_LAG
            if v <= 0: continue
            q = clamp(v / 1.05)
            cx, cy, R = W * mix(1.02, .5, q), H * mix(1.10, .5, q), half * float(np.interp(v, ts, rs))
            m = np.clip(R - np.hypot(st.x - cx, st.y - cy) + .5, 0, 1)
            al = 1 - (1 - al) * (1 - a * m)
        o = im0[..., :3] * al[..., None]
        if ink is not None and u > 2 * RING_LAG: o = o + (im[..., :3].astype(np.float32) - im0[..., :3]) * m[..., None]
        if J.k and t < .35: o = o + J.prev(t)[..., :3] * ((1 - al) * (1 - e_out(t / .35)))[..., None]     # cảnh cũ tắt nhanh về đen
        return np.dstack([o, np.full((H, W), 255, np.float32)]).round().clip(0, 255).astype(np.uint8)
    return fn


def _quads(*order):
    """Bốn góc phần tư theo thứ tự a, b, c, d = trên trái, trên phải, dưới phải, dưới trái."""
    q = {"a": (0, 0), "b": (1, 0), "c": (1, 1), "d": (0, 1)}
    return [q[c] for c in order]


def _rects(x0, x1, order):
    return [[(mix(x0, x1, i / 2), j / 2), (mix(x0, x1, (i + 1) / 2), j / 2), (mix(x0, x1, (i + 1) / 2), (j + 1) / 2), (mix(x0, x1, i / 2), (j + 1) / 2)] for i, j in _quads(*order)]


def _rhomb(w, order):
    return [[(.5, .5), (.5, j), (.5 + (w if i else -w), .5)] for i, j in _quads(*order)]


def _corner(order):
    return [[(i, j), (i, .5), (.5, j)] for i, j in _quads(*order)]


_A, _B = (.25, .5), (.75, .5)
# (tên, các mảnh theo thứ tự bật, phủ kín khung?) - toạ độ 0..1, đúng thứ tự trong clip gốc; mảnh không phủ kín thì ảnh trước còn lộ ở phần ngoài
SHARDS = (("cot", [[(i / 4, 0), ((i + 1) / 4, 0), ((i + 1) / 4, 1), (i / 4, 1)] for i in range(4)], True),
          ("hop", _rects(.22, .78, "abcd"), False), ("thoi", _rhomb(.5, "dabc"), False), ("goc", _corner("abcd"), False),
          ("bang", [[(0, i / 4), (1, i / 4), (1, (i + 1) / 4), (0, (i + 1) / 4)] for i in range(4)], True),
          ("phan-tu", _rects(0, 1, "abcd"), True), ("thoi-nho", _rhomb(.25, "abcd"), False), ("cot-nguoc", [[(1 - i / 4, 0), (1 - (i + 1) / 4, 0), (1 - (i + 1) / 4, 1), (1 - i / 4, 1)] for i in range(4)], True),
          ("thoi-2", _rhomb(.5, "adcb"), False), ("goc-2", _corner("bcda"), False))
GEM = ("da-quy", [[(0, 0), (0, 1), _A], [(0, 0), (.5, 0), _A], [(0, 1), (.5, 1), _A], [(.5, 0), (.5, 1), _A],
                  [(.5, 0), (.5, 1), _B], [(.5, 0), (1, 0), _B], [(1, 0), (1, 1), _B], [(.5, 1), (1, 1), _B]], True)
SHARD_STEP = 4 / 30


def shards(st, J):
    """Ảnh mới bật từng mảnh hình học, mỗi mảnh 4 khung hình: mờ trắng, sáng dần tới trắng tinh rồi trong hẳn khi mảnh kế bật."""
    W, H, fps = st.W, st.H, st.a.fps
    full = [v for v in SHARDS if v[2]]

    def plan(k):                                              # cảnh thứ k dùng bộ mảnh nào, mỗi mảnh bao lâu
        ln = J.span(k)
        if ln >= 8 * SHARD_STEP - .01 and (k == J.n - 1 or ln > 1.2): way = GEM if k == J.n - 1 or k % 2 else full[k // 2 % len(full)]
        else: way = SHARDS[(k - 1) % len(SHARDS)]
        return way[1], max(1, round(min(SHARD_STEP, ln / len(way[1])) * fps)) / fps, way[2]

    def piece(pts):
        m = np.zeros((H, W), np.uint8)
        cv2.fillPoly(m, [np.round((np.array(pts, np.float64) * (W, H) - .5) * 256).astype(np.int32)], 255, cv2.LINE_AA if any(a[0] != b[0] and a[1] != b[1] for a, b in zip(pts, pts[1:] + pts[:1])) else cv2.LINE_8, 8)
        return m
    masks = {k: [piece(v) for v in plan(k)[0]] for k in range(max(1, J.k - 4), J.k + 1)}

    def frame(k, t):
        im = J.any(k, t)
        if k < 1 or J.ways[k] != "shards": return im
        _, step, whole = plan(k)
        done = int(t / step + 1e-4)
        ms = masks.get(k)
        if ms is None or (whole and done >= len(ms)): return im
        o = frame(k - 1, J.span(k - 1) + t).copy()
        for i, m in enumerate(ms[:done + 1]):
            f = im
            if i == done:
                w = float(np.interp(t / step - done, (0, .25, .5, .75), (.25, .42, .62, 1))) * min(1, st.a.flash / .45)
                f = cv2.addWeighted(im, 1 - w, np.full_like(im, 255), w, 0)
            if m.any() and ((m > 0) & (m < 255)).any(): o = over(o, cutout(f, m))        # cạnh xiên: mép mịn
            else: cv2.copyTo(f, m, o)
        return o
    out = .94                                                 # cảnh cuối: nhoè toả từ tâm, hình uốn cong rồi tắt đen
    close = J.k == J.n - 1 and st.a.dark > 0 and J.ln >= 2.0

    def fn(t):
        f, q = frame(J.k, t), t - (J.ln - out)
        if not close or q <= 0: return f
        k = .26 * clamp(q / .45) ** .8
        acc = np.zeros(f.shape, np.float32)                    # nhoè đều hai phía: hình không to lên, không trôi
        for i in range(24):
            z = 1 + k * ((i + .5) / 24 - .42)
            acc += cv2.warpAffine(f, np.float32([[z, 0, .5 * W * (1 - z)], [0, z, .55 * H * (1 - z)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        f = cv2.GaussianBlur(cv2.convertScaleAbs(acc, alpha=1 / 24), (0, 0), max(.3, H * .011 * clamp(q / .62)))
        bend = W * .040 * clamp((q - .30) / .45) ** 1.3
        if bend > .5:
            my = np.broadcast_to(st.y.astype(np.float32) - .5, (H, W))
            mx = st.x.astype(np.float32) - .5 + (bend * np.sin(st.y / H * 2 * math.pi * 1.15 - 1.9)).astype(np.float32)
            f = cv2.remap(f, np.ascontiguousarray(np.broadcast_to(mx, (H, W))), np.ascontiguousarray(my), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        g = curve(q, ((0, 1), (.13, .96), (.27, .80), (.4, .62), (.54, .42), (.67, .25), (.8, .11), (.9, 0)))
        g = 1 - (1 - g) * st.a.dark
        lift = 34 * clamp(q / .5) * g                          # bớt tương phản: vùng đen hơi xám lên
        o = f[..., :3].astype(np.float32) * g * (1 - .24 * clamp(q / .5)) + lift
        return np.dstack([o, np.full((H, W), 255, np.float32)]).clip(0, 255).astype(np.uint8)
    return fn


# flip: (giây, nếp gấp đã đi được bao nhiêu phần đường chéo trang), đo từ clip gốc; trang bay hẳn ra ngoài khi trang kế đã gấp được 0,26 giây
FOLD = ((0, 0), (.05, .045), (.12, .082), (.25, .15), (.35, .195), (.55, .288), (.75, .37), (1.15, .57), (1.65, .78), (1.9, .875), (2.27, .99), (2.4, 1.036), (2.53, 1.09))
FLIP = 2.27
# sao chổi: chỗ đầu sao ở từng mốc 0,15 giây, toạ độ theo bề ngang khung, gốc là (0,88; 0)
COMET = ((15, 30), (40, 33), (50, 42), (50, 58), (25, 73), (17, 82), (13, 95), (15, 108), (58, 115), (95, 65), (95, 45), (93, 34), (75, 35), (72, 48), (73, 77), (100, 93))
# bông hồng một nét: từng nét vẽ, đơn vị là một phần 5200 bề ngang khung
ROSE = (((175, -40), (215, -10), (228, 40), (210, 90), (175, 115)), ((160, -35), (110, -45), (75, -10), (68, 40), (72, 80), (100, 75), (150, 55), (170, 30)),
        ((65, 110), (110, 92), (160, 95), (180, 115), (155, 138), (100, 135), (65, 110)), ((95, 20), (120, -10), (150, -5), (160, 25), (130, 45), (100, 45), (95, 20)),
        ((115, 10), (135, 5), (145, 20), (125, 30)), ((180, 20), (200, -5), (195, 50), (178, 80)), ((165, 60), (185, 130), (197, 200), (195, 280), (197, 350), (225, 400), (270, 437)),
        ((197, 232), (245, 220), (270, 180), (258, 135), (250, 165), (215, 200), (197, 232)), ((190, 272), (150, 275), (118, 240), (118, 215), (160, 225), (190, 272)), ((200, 355), (212, 322), (250, 317), (240, 345), (200, 355)))


def smooth(pts, n=10):
    """Đường cong mềm đi qua mọi điểm (Catmull-Rom)."""
    p = np.array(pts, np.float64)
    q = np.vstack([p[:1], p, p[-1:]])
    u = np.linspace(0, 1, n, endpoint=False)[:, None]
    out = [.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3) for a, b, c, d in zip(q, q[1:], q[2:], q[3:])]
    return np.vstack(out + [p[-1:]])


def script_text(s, size, color, gap=0.0):
    """Một dòng chữ kiểu ký tên. Font viết tay thiếu dấu tiếng Việt thì skill hand-drawn-video tự vẽ dấu; không có thì dùng chữ nghiêng."""
    pen = KIT.parents[1] / "hand-drawn-video" / "scripts"
    font = next((q for q in ("C:/Windows/Fonts/RAGE.TTF", "C:/Windows/Fonts/segoesc.ttf") if Path(q).is_file()), None)
    if font and ((pen / "penkit.py").is_file() or s.isascii()):
        n = round(size * 2)                                    # vẽ gấp đôi rồi thu lại cho mép mịn
        if (pen / "penkit.py").is_file():
            if str(pen) not in sys.path: sys.path.insert(0, str(pen))
            from penkit import Hand
            h = Hand(font, n)
            put = h.line
        else:
            f = ImageFont.truetype(font, n)

            def put(d, x, y, c):
                if d: d.text((x, y), c, 255, f, "ls")
                return f.getlength(c)
    else:
        q = "C:/Windows/Fonts/constani.ttf"
        n = round(size * 1.7)
        f = ImageFont.truetype(q if Path(q).is_file() else FONT, n)

        def put(d, x, y, c):
            if d: d.text((x, y), c, 255, f, "ls")
            return f.getlength(c)
    s = unicodedata.normalize("NFC", s)
    wide = sum(put(None, 0, 0, c) + gap * n for c in s)
    im = Image.new("L", (round(wide + n * 2), n * 4))
    d, x = ImageDraw.Draw(im), float(n)
    for c in s: x += put(d, x, n * 2.4, c) + gap * n
    im = im.crop(im.getbbox())
    m = np.array(im.resize((max(1, im.width // 2), max(1, im.height // 2)), Image.LANCZOS)).astype(np.float32) / 255
    return flat(m.shape, m, color)


def flip(st, J):
    """Album lật trang: ảnh viền đen trên nền mờ sáng, trang cũ gấp chéo từ góc dưới phải lên góc trên trái, mặt lật soi gương."""
    W, H, a = st.W, st.H, st.a
    land = W >= H
    w, h = (.76 * W, .77 * H) if land else (.84 * W, .74 * H)
    x0, y0 = (W - w) / 2, (H - h) / 2 + (.003 if land else -.01) * H
    x1, y1, line = x0 + w, y0 + h, max(2.0, .0040 * max(W, H))
    pw, ph = round(w), round(h)
    wide = W > 1.25 * H
    unit = W if wide else 1.5 * W
    comet_at, rose_at = ((.88 * W, 0), (.90 * W, .626 * H)) if wide else ((W - .19 * W, .004 * H), (W - .115 * W, y1 + (H - y1) * .30))
    if not hasattr(st, "bed"):                                # nền chung cho cả video, trang lật còn nền đứng yên
        b = cover(load(J.pages[0]), W, H, .5) if J.pages else J.any(0, 0)
        b = cv2.resize(b[..., :3], (max(8, W // 12), max(8, H // 12)), interpolation=cv2.INTER_AREA).astype(np.float32)
        b = cv2.GaussianBlur(b, (0, 0), sigmaX=b.shape[1] * .16, sigmaY=b.shape[0] * .075)
        b = cv2.resize(b, (W, H), interpolation=cv2.INTER_CUBIC)
        b = b * .5 + b.mean(2, keepdims=True) * .5             # bớt màu, pha sáng, ngả tím nhạt
        rng = np.random.default_rng(8)

        def blot(ny_, nx_, k): return cv2.GaussianBlur(cv2.resize(rng.random((ny_, nx_)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC), (0, 0), H * k)[..., None] - .5
        y = (st.y / H)[..., None]
        base = np.stack([np.interp(st.y[:, 0] / H, (0, .3, .6, 1), v) for v in ((205, 174, 155, 122), (197, 171, 154, 125), (213, 194, 180, 162))], 1)[:, None]
        b = (b - b.mean((0, 1), keepdims=True)) * .30 + base + blot(16, 2, .02) * 40 + blot(7, 8, .05) * 46 + (st.x / W - .5)[..., None] * -14
        b -= 38 * np.exp(-(((st.x / W - .55) / .035) ** 2 + (st.y / H / .13) ** 2))[..., None]      # vệt tối nhoè trên mép như clip gốc
        st.bed = np.dstack([b, np.full((H, W), 255, np.float32)]).clip(0, 255).astype(np.uint8)
        art = np.zeros((H * 2, W * 2), np.uint8)               # bông hồng nét trắng, vẽ gấp đôi rồi thu lại
        for q in ROSE:
            pts = (smooth(q) * unit / 5200 + rose_at if wide else (smooth(q) - (150, 0)) * min(unit / 5200, (H - y1) * .62 / 480) + rose_at) * 2
            cv2.polylines(art, [np.round(pts * 16).astype(np.int32)], False, 255, max(1, round(unit * .0014 * 2)), cv2.LINE_AA, 4)
        art = cv2.GaussianBlur(cv2.resize(art, (W, H), interpolation=cv2.INTER_AREA), (0, 0), max(.4, unit * .0003)).astype(np.float32) / 255
        st.bed = over(st.bed, flat((H, W), art * .68, (255, 255, 255)))
        if a.caption:
            c = script_text(a.caption, min(W, H) * .086, (255, 255, 255), .03)
            k = min(1, .8 * w / c.shape[1], (H - y1) * .72 / c.shape[0])
            st.bed = over(st.bed, fade(place(c, W, H, W / 2, (y1 + H) / 2, k), .9))
        rng = np.random.default_rng(5)
        st.dust = [(rng.random(), rng.random(), float(rng.choice([.0008, .0012, .0017, .0026], p=[.42, .33, .17, .08])), rng.random() * 6.3, rng.uniform(.45, 1)) for _ in range(110)]
        st.path = smooth(COMET, 12) * .00102 * unit + comet_at

    def sparks(f, T):
        """Hạt sáng có quầng bay lượn, nhấp nháy; sao chổi lấp lánh vẽ vòng ở góc trên phải, 3 giây một lượt."""
        v = np.zeros((H, W), np.uint8)
        g = np.zeros((H // 4 + 1, W // 4 + 1), np.uint8)
        for x, y, z, p0, b in st.dust:
            q = b * clamp(.5 + .75 * math.sin(T * (1.1 + p0 * .15) + p0)) ** 1.5
            if q < .06: continue
            X = (x + .012 * math.sin(T * .9 + p0) + T * .003) % 1 * W
            Y = (y + .020 * math.cos(T * .7 + p0 * 2) - T * .008) % 1 * H
            R = z * unit
            cv2.circle(v, (round(X * 16), round(Y * 16)), max(10, round(R * 16)), int(255 * q), -1, cv2.LINE_AA, 4)
            if z > .0011: cv2.circle(g, (round(X * 4), round(Y * 4)), max(16, round(R * 1.6 * 4)), int(230 * q), -1, cv2.LINE_AA, 4)
        u = (T + .1) % 3.0
        n = len(st.path) - 1
        head = u / 2.35 * n
        rng = np.random.default_rng(3)
        jit = rng.normal(0, 1, (n + 1, 5, 2))
        for i in range(int(min(head, n)) + 1):
            age = (head - i) / n * 2.35                        # đuôi tàn dần trong 0,75 giây
            q = clamp(1 - age / .75)
            if q <= 0: continue
            m = 5 if age < .35 else 2
            for e in jit[i][:m]:
                X, Y = st.path[i] + e * unit * .0021 * (.45 + q)
                cv2.circle(v, (round(X * 16), round(Y * 16)), max(8, round(unit * .00075 * (.5 + q) * 16)), int(235 * q ** .8), -1, cv2.LINE_AA, 4)
        if head <= n:
            hx, hy = st.path[int(head)]
            for i in range(8):                                 # ngôi sao nhiều cánh ở đầu
                th_, l = i * math.pi / 4 + T * 2, unit * (.0070 if i % 2 else .0052)
                cv2.line(v, (round(hx * 16), round(hy * 16)), (round((hx + math.cos(th_) * l) * 16), round((hy + math.sin(th_) * l) * 16)), 255, max(1, round(unit * .0009)), cv2.LINE_AA, 4)
        core = cv2.GaussianBlur(v, (0, 0), max(.5, unit * .0006))
        halo = cv2.resize(cv2.GaussianBlur(g, (0, 0), max(.6, unit * .0011)), (W, H), interpolation=cv2.INTER_LINEAR)
        al = cv2.add(core, cv2.convertScaleAbs(halo, alpha=.75))
        return over(f, cv2.merge([al, al, al, al]))

    def page(im):
        """Ảnh đã cắt vừa trang, có viền đen."""
        p = cover(im, pw, ph, .5).copy()
        n = round(line)
        p[:n], p[-n:], p[:, :n], p[:, -n:] = ((8, 8, 12, 255),) * 4
        return p
    th = math.radians(15)
    nx, ny = -math.sin(th), -math.cos(th)                     # hướng nếp gấp đi: lên trên, hơi sang trái
    L = w * math.sin(th) + h * math.cos(th)
    s = (st.x - x1) * nx + (st.y - y1) * ny                   # khoảng cách từ góc dưới phải theo hướng gấp
    inside = np.clip(np.minimum(np.minimum(st.x - x0, x1 - st.x), np.minimum(st.y - y0, y1 - st.y)) + .5, 0, 1)
    soft = max(2.0, min(W, H) * .016)

    def put(im, M): return cv2.warpAffine(im, np.float32(M), (W, H), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))

    flat_ = [[1, 0, x0], [0, 1, y0]]
    R = np.array([[1 - 2 * nx * nx, -2 * nx * ny], [-2 * nx * ny, 1 - 2 * ny * ny]])

    def travel(k, t):                                          # nếp gấp của lần lật vào cảnh k, t giây sau khi cảnh k bắt đầu
        q = t * max(1.0, FLIP / J.span(k))
        return L * float(np.interp(q, [v[0] for v in FOLD], [v[1] for v in FOLD])) if q < FOLD[-1][0] else None

    def lift(f, k, t):
        """Trang cảnh k-1 đang lật để lộ cảnh k."""
        D = travel(k, t)
        if D is None: return f
        old = page(J.any(k - 1, J.span(k - 1) + t))
        up = np.clip(s - D + .5, 0, 1)                         # phần trang cũ chưa gấp tới
        if D < L:
            sh = np.clip(1 - (D - s) / (soft * 1.6), 0, 1) * (s < D) * inside * min(1, D / soft / 3) * .30
            f = over(f, flat((H, W), sh, (0, 0, 0)))           # bóng nếp gấp đổ xuống ảnh mới
            f = over(f, cv2.multiply(put(old, flat_), cv2.merge([up] * 4), dtype=cv2.CV_8U))
        c = 2 * (D + x1 * nx + y1 * ny)                        # mặt lật: điểm q trên màn hình lấy hình ở q - 2(s-D)n
        flap = put(old, np.column_stack([R, R @ [x0, y0] + c * np.array([nx, ny])]))
        flap = cv2.multiply(flap, cv2.merge([up] * 4), dtype=cv2.CV_8U)
        lay = cv2.GaussianBlur(flap[..., 3], (0, 0), soft * .8).astype(np.float32) / 255 * .42 * up
        return over(over(f, flat((H, W), lay, (0, 0, 0))), flap)

    def fn(t):
        f = over(sparks(st.bed, J.t0 + t), put(page(J.any(J.k, t)), flat_))
        if J.k: f = lift(f, J.k, t)
        if J.k > 1 and J.ways[J.k - 1] == "flip": f = lift(f, J.k - 1, J.span(J.k - 1) + t)     # trang trước nữa còn đang bay ra
        return f
    return fn


def curve_lut(g, mid, top):
    """Xám 0..1 -> một kênh màu: khoảng giữa ngả màu, vùng sáng về trắng."""
    return g * (mid + (top - mid) * g * g)


STYLES = {"jump": (jump, 0.27), "wipe": (wipe, 0.27), "mirror": (mirror, 2.4), "panels": (panels, 0.0), "corners": (corners, 1.6), "settle": (settle, 0.27), "ink": (ink, 1.6), "watch": (watch, 0.55), "eye": (eye, 2.0), "ember": (ember, 5.3), "scan": (scan, 3.0), "blinds": (blinds, 1.2), "rings": (rings, 5.2), "shards": (shards, 8 / 15), "flip": (flip, 2.27), "drop": (drop, 0.45)}
CUT = ("jump", "mirror", "panels", "corners", "eye", "ember")  # kiểu cần tách chủ thể

FULL = ("eye", "ember", "scan", "rings", "shards", "flip")  # kiểu chiếm trọn cảnh, cảnh đầu cũng có


class Join:
    pass


class Subjects:
    """Mặt nạ chủ thể của từng clip, mượn bộ tách của subject-text-video."""

    def __init__(self, a, files, clips, W, H):
        self.a, self.files, self.clips, self.W, self.H, self.mt, self.mem = a, files, clips, W, H, {}, {}

    def at(self, i, t):
        c = self.clips[i]
        k = (i, 0 if c.photo else round(max(0, t) * self.a.fps))
        if k not in self.mem and c.photo and (own := self.files[i][0].with_name(self.files[i][0].stem + "-tach.png")).is_file():
            self.mem[k] = cover(load(own, keep=True), self.W, self.H, self.a.focus)[..., 3].copy()  # ảnh tách sẵn của người dùng
        if k not in self.mem:
            if i not in self.mt:
                f = Path(__file__).resolve().parents[2] / "subject-text-video" / "scripts"
                if not (f / "subjectkit.py").is_file(): die(f"kiểu này cần tách chủ thể, thiếu skill subject-text-video ({f})")
                if str(f) not in sys.path: sys.path.insert(0, str(f))
                from subjectkit import Matte
                ns = argparse.Namespace(**{**vars(self.a), "clip": str(self.files[i][0]), "start": self.files[i][1]})
                self.mt[i] = Matte(ns, c, self.W, self.H, 1 if c.photo else len(c.files) / self.a.fps)
            if len(self.mem) > 24: self.mem.pop(next(iter(self.mem)))
            self.mem[k] = pick(self.mt[i].at(k[1] / self.a.fps), self.W, self.H)
        return self.mem[k]


def parse(s):
    m = re.fullmatch(r"(.+?)(?:@(\d+(?:\.\d+)?))?", s)
    p, t = Path(m[1]), float(m[2] or 0)
    if not p.is_file(): p, t = Path(s), 0.0  # tên tệp có sẵn dấu @
    if not p.is_file(): die(f"không thấy tệp {s}")
    return p, t


def build(a, sh, files, styles):
    W, H, n = sh.W, sh.H, len(files)
    beat = first = None
    if a.music:
        bpm, b, _, _ = detect_beats(a.music, a.music_in)
        if a.bpm: bpm = a.bpm
        beat, first = 60 / bpm, a.offset if a.offset is not None else b[0]
        print(f"  nhạc {bpm:.1f} BPM, phách đầu ở {first:.2f}s; mỗi cảnh {a.beats} phách = {beat * a.beats:.2f}s")
    at = [0.0] + [sh.snap(first + beat * a.beats * i if beat else a.hold * i) for i in range(1, n + 1)]
    if styles == ["shards"] and not beat: at[-1] = max(at[-1], at[-2] + 2.27)      # cảnh cuối đủ tám mảnh, đứng lại rồi nhoè tắt đen
    st = Stage(a, W, H)
    st.pend = Pendulum(W, H, a.swing) if "watch" in styles else None

    ways, lens = [styles[0] if styles[0] in FULL else None], [sh.snap(at[1])]
    for i in range(1, n):
        name = styles[(i - 1) % len(styles)]
        want = a.len or (0.15 + 0.1 * (len(CUTS) + 1 if a.cut in ("xen", "thoi", "goc") else a.parts) if name == "panels" else 2 * beat if name == "corners" and beat else STYLES[name][1])
        room = (at[i + 1] - at[i]) if name == "settle" else at[i] - at[i - 1]
        ln = sh.snap(min(want, room * (0.95 if name in ("mirror", "corners") else 0.8)))
        if ln < want * 0.75 and name not in FULL: print(f"  cảnh báo: chỗ nối {i} ({name}) cần {want:.1f}s nhưng cảnh chỉ dài {room:.1f}s, đã rút còn {ln:.1f}s")
        if name in FULL: ln = at[i + 1] - at[i]
        ways.append(name)
        lens.append(ln)

    lead = [0.0 if w in (None, "settle", "jump", *FULL) else v for w, v in zip(ways, lens)]  # phần cảnh mới đã chạy trước chỗ cắt
    clips = []
    for i, (p, t) in enumerate(files):
        need = at[i + 1] - at[i] + lead[i]
        if p.suffix.lower() not in IMG and media_dur(p) - t < need - 1 / sh.fps:
            print(f"  cảnh báo: {p.name} chỉ còn {max(0, media_dur(p) - t):.1f}s, cần {need:.1f}s - sẽ đứng hình ở cuối")
        clips.append(Clip(p, W, H, sh.fps, t, need, a.focus))

    def shot(i, u):
        """Cảnh i ở u giây sau chỗ cắt vào nó (u âm: đang chuyển cảnh). Ảnh tĩnh phóng nhẹ sau chỗ cắt."""
        im = clips[i].at(u + lead[i])
        z = 1 + 0.05 * clamp(u / (at[i + 1] - at[i])) if clips[i].photo and "blinds" not in styles else 1  # rèm sọc: hai ảnh phải trùng khít
        return place(im, W, H, W / 2, H / 2, z, edge=True) if z > 1 else im

    pages = []
    for q in (x.strip() for x in (a.pages or "").split(",") if x.strip()):
        q = Path(q)
        pages += sorted(z for z in q.iterdir() if z.suffix.lower() in IMG) if q.is_dir() else [q]
    rails = {}
    sub = Subjects(a, files, clips, W, H)

    def flick(i, q):
        """Khung thứ q của dải nháy: lần lượt các clip khác, mỗi lần một thời điểm khác."""
        o = [j for j in range(n) if j not in (i, i - 1)] or [i]
        c = clips[o[q % len(o)]]
        return c.at(0 if c.photo else (q * 0.37) % max(0.1, len(c.files) / a.fps))

    for i in range(n):
        d = at[i + 1] - at[i]
        raw = clips[i].photo or media_dur(files[i][0]) - files[i][1] >= d + lead[i] - 1 / sh.fps
        sh.scenes.append(Layer(files[i][0].stem, 0, d, lambda t, i=i: shot(i, t), src=files[i][0] if raw and a.capcut else None,
                               zoom=[1.0, 1.05] if clips[i].photo and "blinds" not in styles else None, src_in=0.0 if clips[i].photo else files[i][1] + lead[i]))
        if a.rail and ways[i] not in FULL:
            rails[i] = rail(shot(i, 0), W, H)
            sh.overlays.append(Layer(f"gach-{i + 1}", at[i], d, lambda t, i=i: rails[i], still=True))
        if ways[i] is None: continue
        ln, name = lens[i], ways[i]
        near = [j % n for j in range(i + 1, i + n) if j % n != i][:3] or [i]
        others = [lambda t, j=near[q % len(near)]: clips[j].at(t) for q in range(3)]
        j, pre, run = Join(), 0.0 if name in ("settle", *FULL) else ln, at[i] - at[i - 1] if i else 0.0
        j.k, j.ln, j.others = i - 1, ln, others
        if name == "watch":  # mỗi lần quét đổi chiều
            j.side = 1 if sum(w == "watch" for w in ways[1:i]) % 2 == 0 else -1
            st.pend.keys.append((at[i] - pre, ln, j.side))
        if name == "jump":  # vật bay vào là khung đầu của cảnh mới, đứng yên tới lúc cắt
            j.shot, j.new = (lambda t, i=i: shot(i, 0)), (lambda t, i=i: sub.at(i, 0))
        else:
            j.shot, j.new = (lambda t, i=i: shot(i, t - lead[i])), (lambda t, i=i: sub.at(i, t))
        if i in rails: j.shot = lambda t, f=j.shot, i=i: over(f(t), rails[i])
        j.prev = lambda t, i=i, r=run - pre: shot(i - 1, r + t)
        j.old = lambda t, i=i, r=run - pre: sub.at(i - 1, r + t + lead[i - 1])
        j.pool = lambda q, i=i: flick(i, q)
        if name in FULL:
            j.any, j.span, j.n, j.t0, j.ways = shot, lambda q: at[q + 1] - at[q], n, at[i], ways
            least = {"eye": 1.5, "ember": 2.8, "scan": 1.8, "rings": 2.2, "shards": 0.26, "flip": 1.1}[name]
            if ln < least - 0.01: print(f"  cảnh báo: cảnh {i + 1} chỉ dài {ln:.1f}s, kiểu {name} nên từ {least}s")
            j.pages = pages
            c0 = clips[i]
            j.k, j.raw, j.last = i, c0.at, i == n - 1 or ways[i + 1] != "eye"
            j.lit = i > 0 and ways[i - 1] == "eye"  # vệt sáng của cảnh trước còn vương lại
            g = cv2.cvtColor(c0.at(min(0.5, ln / 2))[..., :3], cv2.COLOR_RGB2GRAY) / 255
            j.tone = (float(np.percentile(g, 8)), max(float(np.percentile(g, 90)), float(np.percentile(g, 8)) + 0.5))
            mk = np.ones((1, 1), bool) if name not in CUT else sub.at(i, 0 if name == "ember" else ln / 2) > 127
            j.cx = float(np.nonzero(mk)[1].mean()) if mk.any() else W / 2
            if name == "ember" and mk.mean() >= 0.01:  # đo sáng trên người, không tính nền
                g = cv2.cvtColor(c0.at(0)[..., :3], cv2.COLOR_RGB2GRAY)[mk] / 255
                j.tone = (float(np.percentile(g, 3)), max(float(np.percentile(g, 99)), float(np.percentile(g, 3)) + 0.35))
            if mk.mean() < 0.01: print(f"  cảnh báo: {files[i][0].name} không tách được nhân vật, cảnh {i + 1} sẽ không có người")
        if name == "jump":
            cover_ = (sub.at(i, 0) > 127).mean()
            if not 0.01 <= cover_ <= 0.8:
                print(f"  cảnh báo: khung đầu của {files[i][0].name} không có vật nổi bật rõ, chỗ nối {i} đổi sang wipe. Muốn có vật bay vào thì chọn giây khác bằng @")
                name = "wipe"
                j.shot = lambda t, i=i: shot(i, 0)
        fn = STYLES[name][0](st, j)
        sh.overlays.append(Layer(f"{name}-{i}", at[i] - pre, ln, fn))
        if i: print(f"  chỗ nối {i}: {name:<8} cắt ở {at[i]:.2f}s, lớp chuyển {at[i] - pre:.2f}-{at[i] - pre + ln:.2f}s")
    if st.pend:  # đồng hồ nằm trên cùng, chạy suốt video
        sh.overlays.append(Layer("dong-ho", 0, at[-1], st.pend.frame))
    if "settle" in ways and a.dark:  # mỗi cảnh tối dần về đen trước nhịp sau
        k = blank(W, H, "#000000")
        for i in range(n):
            if "settle" not in (ways[i], ways[i + 1] if i + 1 < n else ""): continue
            d = at[i + 1] - at[i]
            f = sh.snap(min(0.35, d * 0.6))
            sh.overlays.append(Layer(f"toi-{i + 1}", at[i + 1] - f, f, lambda t, f=f: cv2.convertScaleAbs(k, alpha=e_out(clamp(t / (f * 0.85))) * a.dark)))
    if a.edge:
        g = np.minimum(np.minimum(st.x, W - st.x), np.minimum(st.y, H - st.y)) / min(W, H)
        w = np.clip(1.25 * np.exp(-(g / 0.009) ** 1.4), 0, 1)
        halo = np.clip(0.5 * np.exp(-(np.minimum(st.x, W - st.x) / min(W, H) / 0.03) ** 1.3), 0, 1)
        im = over(flat((H, W), np.where(st.x > W / 2, halo, 0), (255, 60, 40)), flat((H, W), np.where(st.x <= W / 2, halo, 0), (60, 190, 255)))
        im = over(im, flat((H, W), w, (255, 255, 255)))
        sh.overlays.append(Layer("vien-sang", 0, at[-1], lambda t: im, still=True))
    if a.music:
        have = media_dur(a.music) - a.music_in
        if have < at[-1] - 0.05: print(f"  cảnh báo: nhạc còn {have:.1f}s, video dài {at[-1]:.1f}s")
        sh.audio.append({"src": a.music, "start": 0, "in": a.music_in, "duration": min(at[-1], have), "fade_out": 0.6})
    sh.notes.append("đổi clip của một cảnh thì chạy lại lệnh: lớp chuyển cảnh chứa sẵn hình của cảnh đó")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("files", nargs="+", help="clip/ ảnh theo thứ tự; hoặc: list")
    common(p)
    p.add_argument("--style", default="jump", help=", ".join(STYLES))
    p.add_argument("--hold", type=float, help="giây mỗi cảnh khi không có nhạc; mặc định 2, riêng ember 5,3, scan 3, rings 5,2, shards 0,53, flip 2,27")
    p.add_argument("--music")
    p.add_argument("--music-in", type=float, default=0)
    p.add_argument("--beats", type=int, default=4, help="số phách mỗi cảnh")
    p.add_argument("--bpm", type=float, help="ghi tay khi dò sai")
    p.add_argument("--offset", type=float, help="giây của phách đầu, ghi tay khi dò sai")
    p.add_argument("--len", type=float, help="giây chuyển cảnh; bỏ trống theo từng kiểu")
    p.add_argument("--border", default="#FFFFFF", help="màu viền")
    p.add_argument("--width", type=float, default=0.006, help="độ dày viền theo cạnh ngắn, 0 = không viền")
    p.add_argument("--flash", type=float, default=0.45, help="độ chớp trắng của panels, corners; 0 = tắt")
    p.add_argument("--parts", type=int, default=3, help="panels: số mảnh của doc, ngang, xien, 2-8")
    p.add_argument("--cut", choices=[*CUTS, "ngang", "xen"], default="xen", help="panels: dọc, xiên, hình thoi, bốn góc, ngang, xen kẽ")
    p.add_argument("--slats", type=int, help="blinds: số sọc theo chiều cao, 4-60; bỏ trống tự tính")
    p.add_argument("--rail", action="store_true", help="hai hàng gạch đứt dọc hai mép, tự đổi đen trắng theo cảnh")
    p.add_argument("--turn", type=float, default=360, help="mirror: khe xoay bao nhiêu độ")
    p.add_argument("--angle", type=float, default=15, help="settle: độ nghiêng lúc đầu")
    p.add_argument("--swing", type=float, help="watch: đồng hồ lệch mỗi bên bao nhiêu độ; bỏ trống tự tính theo khung")
    p.add_argument("--tint", default="#FA9912", help="ember: màu bóng người và lửa")
    p.add_argument("--tone", type=float, default=0.6, help="ember: nhuộm nhân vật theo màu lửa, 0 = giữ màu ảnh, 1 = nhuộm hết")
    p.add_argument("--pages", help="ember: thư mục hoặc các ảnh nền nháy sau lưng, cách nhau dấu phẩy; bỏ trống thì vẽ trang truyện. flip: một ảnh làm nền mờ")
    p.add_argument("--page-time", type=float, default=0.1, help="ember: giây mỗi ảnh nền")
    p.add_argument("--horizon", type=float, help="scan: đường chân trời ở đâu, 0 trên cùng, 1 dưới cùng; bỏ trống tự đoán")
    p.add_argument("--caption", default="", help="flip: dòng chữ ký dưới khung ảnh; rings: chữ viết tay hiện dần trong cảnh đầu")
    p.add_argument("--dark", type=float, default=1, help="settle: cuối cảnh tối về đen; shards: cảnh cuối nhoè rồi tắt đen; 0 = tắt")
    p.add_argument("--edge", action="store_true", help="viền sáng trắng ám đỏ lam quanh cả video như clip gốc")
    p.add_argument("--model", default="u2net", help="mô hình rembg để tách chủ thể")
    p.add_argument("--key", help="màu phông để tách, ví dụ #00FF00 (không dùng rembg)")
    p.add_argument("--key-range", type=float, default=28)
    p.add_argument("--focus", type=float, default=0.4, help="cắt khung: 0 giữ phần trên, 1 giữ phần dưới")
    p.add_argument("--blur", type=int, default=4, help="số khung con nhoè chuyển động, 1 = tắt")
    a = p.parse_args()
    if a.files == ["list"]:
        for k, (f, _) in STYLES.items(): print(f"{k:<9}{f.__doc__.splitlines()[0]}")
        return
    styles = [s.strip() for s in a.style.split(",") if s.strip()]
    bad = set(styles) - set(STYLES)
    if bad or not styles: die(f"không có kiểu {', '.join(sorted(bad)) or '(trống)'}; chọn: {', '.join(STYLES)}")
    if a.hold is None: a.hold = {"ember": 5.3, "scan": 3.0, "rings": 5.2, "shards": 8 / 15, "flip": 2.27}.get(styles[0], 2.0) if len(set(styles)) == 1 else 2.0
    files = [parse(s) for s in a.files]
    if len(files) < 2 and not set(styles) <= set(FULL): die("cần ít nhất 2 clip/ ảnh")
    for q in (x.strip() for x in (a.pages or "").split(",") if x.strip()):
        if not Path(q).exists() or (Path(q).is_file() and Path(q).suffix.lower() not in IMG): die(f"--pages: không thấy ảnh {q}")
        if Path(q).is_dir() and not any(z.suffix.lower() in IMG for z in Path(q).iterdir()): die(f"--pages: thư mục {q} không có ảnh")
    if not re.fullmatch(r"#[0-9A-Fa-f]{6}", a.tint) or not 0 <= a.tone <= 1 or a.page_time < 0.03: die("--tint dạng #RRGGBB, --tone từ 0 đến 1, --page-time từ 0.03")
    if not 2 <= a.parts <= 8: die("--parts từ 2 đến 8")
    if a.beats < 1 or a.hold <= 0.2 or (a.len is not None and a.len <= 0): die("--beats, --hold, --len phải lớn hơn 0 (hold trên 0,2 giây)")
    if not 0 < abs(a.angle) <= 45: die("--angle từ 1 đến 45")
    if a.swing is not None and not 5 <= a.swing <= 50: die("--swing từ 5 đến 50")
    if not 0 <= a.width <= 0.05 or not 0 <= a.flash <= 1 or not 0 <= a.dark <= 1: die("--width từ 0 đến 0.05; --flash, --dark từ 0 đến 1")
    if a.music and not Path(a.music).is_file(): die(f"không thấy nhạc {a.music}")
    if a.horizon is not None and not 0 <= a.horizon <= 0.95: die("--horizon từ 0 đến 0.95")
    if a.slats is not None and not 4 <= a.slats <= 60: die("--slats từ 4 đến 60")
    a.angle = abs(a.angle)
    sh = show_from(a, "chuyen canh")
    if a.draft: a.blur = 1
    build(a, sh, files, styles)
    deliver(sh, a)


if __name__ == "__main__":
    main()
