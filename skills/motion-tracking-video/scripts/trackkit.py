"""Bám chuyển động trong clip: dán hình lên mặt phẳng, ghim nhãn vào vật, khoanh vùng, che vùng chạy theo.

    python trackkit.py list
    python trackkit.py grid    clip.mp4 --ref 1.5 --sheet luoi.jpg                    # khung hình có lưới toạ độ để đọc điểm
    python trackkit.py surface clip.mp4 --insert app.png --quad "0.31,0.22 0.68,0.24 0.66,0.81 0.29,0.78" --out dan.mp4
    python trackkit.py neon    clip.mp4 --neon "0.3,0.4|104 PHÍM|0.15" --out neon.mp4
    python trackkit.py label   clip.mp4 --label "0.42,0.55|Vỏ gỗ sồi|chống ẩm" --label "0.7,0.3|Đèn cảm ứng" --out nhan.mp4
    python trackkit.py zone    clip.mp4 --area "0.2,0.6 0.5,0.52 0.7,0.66 0.35,0.8" --text "Lô A12|120 m²" --out lo-dat.mp4
    python trackkit.py cover   clip.mp4 --box "0.4,0.62,0.58,0.7" --style mosaic --out che.mp4

Toạ độ từ 0 đến 1 theo khung hình (trái trên là 0,0), đọc ở giây --ref. Bốn góc của --quad theo thứ tự: trái trên, phải trên, phải dưới, trái dưới.
"""
import argparse
import json
import math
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
from layerkit import (FONT, IMG, Clip, Layer, blank, clamp, common, deliver, die, e_back, e_io, e_out, fade, from_pil,  # noqa: E402
                      load, media_dur, mix, over, rgb, run, seg, show_from)

LONG = 960  # cạnh dài của ảnh dùng để dò


def apply(M, p): return cv2.perspectiveTransform(np.float32(p).reshape(-1, 1, 2), M).reshape(-1, 2)


class Tracker:
    """Bám một vùng phẳng qua cả clip. M[i]: phép biến đổi từ khung mốc sang khung i; ok[i]: có tin được không."""

    def __init__(self, clip, n, fps, ref, poly, W, H, rigid=False, name="vùng"):
        self.LK = dict(winSize=(21, 21), maxLevel=4, criteria=(3, 30, 0.01))
        self.s = LONG / max(W, H)
        self.w, self.h = round(W * self.s), round(H * self.s)
        self.clip, self.fps, self.rigid, self.name = clip, fps, rigid, name
        self.eq = cv2.createCLAHE(2.0, (8, 8))
        self.poly = np.float32(poly) * self.s
        self.M, self.ok, self.like = [None] * n, np.zeros(n, bool), np.ones(n)
        g0 = self.gray(ref)
        size = max(np.ptp(self.poly[:, 0]), np.ptp(self.poly[:, 1]), 24)
        for grow in (0.06, 0.2, 0.45, 0.9):  # vùng trơn quá thì mượn thêm chi tiết xung quanh
            m = np.zeros((self.h, self.w), np.uint8)
            cv2.fillPoly(m, [cv2.convexHull(self.poly).round().astype(np.int32)], 255)
            k = max(3, round(size * grow)) * 2 + 1
            m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
            p = cv2.goodFeaturesToTrack(g0, 500, 0.008, 5, mask=m)
            if p is not None and len(p) >= (30 if rigid else 60): break
        if p is None or len(p) < 10:
            die(f"{name}: chỗ này quá trơn, không có chi tiết để bám. Chọn giây --ref khác rõ nét hơn, hoặc chọn điểm có hoa văn, góc cạnh")
        if grow > 0.2: print(f"  {name}: bề mặt ít chi tiết, phải bám nhờ phần xung quanh; xem kỹ có trôi không")
        cs = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0]
        self.reg = np.float32(cv2.convexHull(np.vstack(cs))).reshape(-1, 2)  # vùng lấy chi tiết, theo khung mốc
        self.root = (g0, np.eye(3), p.reshape(-1, 2))  # khung mốc: (ảnh, từ --ref tới nó, điểm)
        self.orb = cv2.ORB_create(1500)
        self.k0, self.d0 = self.orb.detectAndCompute(g0, m)
        self.M[ref], self.ok[ref] = np.eye(3), True
        for step in (1, -1): self.walk(ref, step, n)
        good = np.nonzero(self.ok)[0]
        self.guess, b = 0, self.box()
        for u, v in zip(good, good[1:]):  # bị che chốc lát (tới 0,6 giây): nối thẳng hai đầu tin được
            if not 1 < v - u <= round(0.6 * fps): continue
            A, B = apply(self.M[u], b), apply(self.M[v], b)
            for i in range(u + 1, v):
                self.M[i], self.ok[i] = cv2.getPerspectiveTransform(b, np.float32(A + (B - A) * (i - u) / (v - u))), True
                self.guess += 1
        good = np.nonzero(self.ok)[0]
        for i in range(n):  # chỗ mất dấu: giữ vị trí gần nhất tin được
            if not self.ok[i]: self.M[i] = self.M[min(good, key=lambda j: abs(j - i))]

    def gray(self, i):
        g = cv2.cvtColor(self.clip.at(i / self.fps)[..., :3], cv2.COLOR_RGB2GRAY)
        return self.eq.apply(cv2.resize(g, (self.w, self.h), interpolation=cv2.INTER_AREA))

    def fit(self, a, b, tol, simple=False):
        """Phép biến đổi a -> b, (M, mặt nạ điểm khớp). Vùng nhỏ, không chắc phẳng: dùng phép 6 bậc cho đỡ méo loạn."""
        if len(a) < 8: return None, None
        M, k = cv2.estimateAffine2D(a, b, ransacReprojThreshold=tol * (1.4 if self.rigid else 1), maxIters=2000, confidence=0.995)
        if M is not None: M = np.vstack([M, [0, 0, 1]])
        if not self.rigid and not simple:  # chỉ dùng phép phối cảnh đủ 8 bậc khi nó khớp hơn hẳn, tránh méo loạn lúc ít điểm
            Q, kq = cv2.findHomography(a, b, cv2.RANSAC, tol, maxIters=2000, confidence=0.995)
            if Q is not None and (M is None or kq.sum() > k.sum() * (0.97 if kq.sum() >= 60 else 1.05)): M, k = Q, kq
        if M is None or k.sum() < 8: return None, None
        return M, k.ravel() > 0

    def smooth_step(self, A, B, gap=1):
        """Từ khung trước sang khung này vùng bám không được nhảy hay phồng bất thường."""
        a, b = apply(A, self.poly), apply(B, self.poly)
        size = max(np.ptp(a[:, 0]), np.ptp(a[:, 1]), 20)
        d = b - a
        return np.hypot(*(d - np.median(d, 0)).T).max() < min(3, gap) * (0.12 * size + 3) and np.hypot(*np.median(d, 0)) < min(2, gap) * 0.2 * LONG

    def box(self):
        x, y, w, h = cv2.boundingRect(self.poly)
        return np.float32([[x, y], [x + w, y], [x + w, y + h], [x, y + h]])

    def sane(self, M):
        b = self.box()
        q = apply(M, b)
        if not np.isfinite(q).all() or not cv2.isContourConvex(q): return False
        return 0.02 < cv2.contourArea(q) / max(1.0, cv2.contourArea(b)) < 50 and np.abs(q).max() < 12 * LONG

    def visible(self, M, p, pad):
        q = apply(M, p)
        return q, (q[:, 0] > pad) & (q[:, 1] > pad) & (q[:, 0] < self.w - pad - 1) & (q[:, 1] < self.h - pad - 1)

    def flow(self, a, b, p, guess=None):
        q, st, _ = cv2.calcOpticalFlowPyrLK(a, b, p, None if guess is None else guess.copy(), flags=0 if guess is None else 4, **self.LK)
        r, st2, _ = cv2.calcOpticalFlowPyrLK(b, a, q, p.copy(), flags=4, **self.LK)
        return q, (st.ravel() > 0) & (st2.ravel() > 0) & (np.hypot(*(r - p).T) < 0.8)

    def seen(self, g, key, D):
        """Điểm nào của khung mốc còn trông giống trong g (không bị tay, vật khác che, không ra khỏi khung). Trả (mặt nạ, tỉ lệ)."""
        gk, _, pk = key
        _, vis = self.visible(D, pk, 2)
        if not vis.any(): return vis, 0.0
        b, a, n = cv2.warpPerspective(g, D, (self.w, self.h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP).astype(np.float32), gk.astype(np.float32), (13, 13)
        a, b = cv2.GaussianBlur(a, (0, 0), 1), cv2.GaussianBlur(b, (0, 0), 1)
        ma, mb = cv2.blur(a, n), cv2.blur(b, n)
        cc = (cv2.blur(a * b, n) - ma * mb) / np.sqrt(np.maximum((cv2.blur(a * a, n) - ma * ma) * (cv2.blur(b * b, n) - mb * mb), 4))
        x, y = np.clip(pk.round().astype(int), 0, (self.w - 1, self.h - 1)).T
        like = vis & (cc[y, x] > 0.6)
        return like, like.sum() / vis.sum()

    def align(self, g, key, D):
        """Căn theo toàn bộ mép, mảng sáng tối trong vùng (ECC): cứu các mặt trơn như màn hình, tờ giấy. Trả (D mới, độ giống)."""
        gk, Mk, _ = key
        c = apply(Mk, self.reg)
        x0, y0 = np.clip(np.floor(c.min(0)) - 2, 0, (self.w, self.h)).astype(int)
        x1, y1 = np.clip(np.ceil(c.max(0)) + 3, 0, (self.w, self.h)).astype(int)
        if x1 - x0 < 16 or y1 - y0 < 16: return None, 0
        T = np.float64([[1, 0, x0], [0, 1, y0], [0, 0, 1]])
        size = (int(x1 - x0), int(y1 - y0))
        fl = cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP
        back = cv2.warpPerspective(g, D @ T, size, flags=fl)
        m = cv2.warpPerspective(np.full_like(g, 255), D @ T, size, flags=fl)
        reg = np.zeros_like(m)
        cv2.fillConvexPoly(reg, (c - (x0, y0)).round().astype(np.int32), 255)
        m = cv2.erode(cv2.bitwise_and(m, reg), np.ones((3, 3), np.uint8))
        if (m > 0).sum() < 0.35 * (reg > 0).sum(): return None, 0
        rigid = self.rigid
        try:
            cc, d = cv2.findTransformECC(gk[y0:y1, x0:x1], back, np.eye(2 if rigid else 3, 3, dtype=np.float32), cv2.MOTION_AFFINE if rigid else cv2.MOTION_HOMOGRAPHY,
                                         (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 25, 1e-5), m, 5)
        except cv2.error: return None, 0
        if rigid: d = np.vstack([d, [0, 0, 1]])
        q = apply(T @ d @ np.linalg.inv(T), c)
        if np.hypot(*(q - c).T).max() > 0.06 * max(size) + 4: return None, 0  # chỉ được chỉnh nhẹ
        N = D @ T @ d @ np.linalg.inv(T)
        return (N, cc) if self.sane(N @ Mk) else (None, 0)

    def refine(self, g, key, D):
        """Khớp với khung mốc bằng điểm, rồi bằng cả vùng nếu vùng không bị che."""
        N = self.by_points(g, key, D)
        B = D if N is None else N
        if self.seen(g, key, B)[1] < 0.8: return None  # đang bị che: căn cả vùng sẽ bị vật che kéo lệch
        E, cc = self.align(g, key, B)
        return E if E is not None and cc > (0.9 if N is not None else 0.94) else N

    def by_points(self, g, key, D):
        """So thẳng với khung mốc key để lỗi không cộng dồn. D: từ khung mốc đó sang g."""
        gk, Mk, pk = key
        back = cv2.warpPerspective(g, D, (self.w, self.h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
        _, vis = self.visible(D, pk, 3)
        if vis.sum() < 10: return None
        p = pk[vis]
        q, good = self.flow(gk, back, p, p)
        good &= np.hypot(*(q - p).T) < 7
        if good.sum() < max(10, 0.3 * vis.sum()): return None
        d, k = self.fit(p[good], q[good], 1.2)
        if d is None or k.sum() < max(10, 0.25 * vis.sum()): return None
        return D @ d if self.sane(D @ d @ Mk) else None

    def new_key(self, g, M):
        """Lấy khung hiện tại làm mốc mới khi góc nhìn đã đổi nhiều hoặc một phần ra khỏi khung."""
        m = np.zeros((self.h, self.w), np.uint8)
        cv2.fillConvexPoly(m, np.clip(apply(M, self.reg), -4000, 4000).round().astype(np.int32), 255)
        p = cv2.goodFeaturesToTrack(g, 400, 0.008, 5, mask=m)
        return (g, M, p.reshape(-1, 2)) if p is not None and len(p) >= 12 else None

    def find(self, g):
        """Tìm lại từ đầu sau khi mất dấu."""
        k, d = self.orb.detectAndCompute(g, None)
        if d is None or self.d0 is None or len(self.d0) < 12 or len(d) < 12: return None
        ms = [m[0] for m in cv2.BFMatcher(cv2.NORM_HAMMING).knnMatch(self.d0, d, k=2) if len(m) == 2 and m[0].distance < 0.75 * m[1].distance]
        if len(ms) < 12: return None
        M, ok = self.fit(np.float32([self.k0[m.queryIdx].pt for m in ms]), np.float32([k[m.trainIdx].pt for m in ms]), 3)
        if M is None or ok.sum() < 12 or not self.sane(M): return None
        return self.refine(g, self.root, M)

    def walk(self, ref, step, n):
        # prev, D, use: khung tin được gần nhất; mất dấu thì vẫn dò tiếp từ khung đó
        prev, key, D, gap, i = self.root[0], self.root, np.eye(3), 1, ref + step
        use = np.ones(len(key[2]), bool)
        part = 1.0
        while 0 <= i < n:
            g, N, R = self.gray(i), None, None
            if gap <= 20 and use.sum() >= 8:
                at = apply(D, key[2])
                q, good = self.flow(prev, g, np.float32(at[use]))
                E, k = self.fit(at[use][good], q[good], 2.0, part < 0.8)  # chuyển động nhỏ so với khung trước; đang bị che thì dùng phép đơn giản cho đỡ méo
                if E is not None and k.sum() >= max(8, 0.35 * use.sum()) and self.sane(E @ D @ key[1]): N = E @ D
            if N is not None:
                R = self.refine(g, key, N)
                if R is not None and self.smooth_step(N @ key[1], R @ key[1]): N = R
                else: R = None
                if not self.smooth_step(D @ key[1], N @ key[1], gap): N = None
            if N is not None:
                like, part = self.seen(g, key, N)
                if like.sum() < 10 or part < 0.45: N = None  # chỗ đó không còn giống mặt đang bám
            if N is None:
                N = self.find(g) if gap == 1 or gap % 3 == 0 else None
                if N is not None:
                    like, part = self.seen(g, self.root, N)
                    if part < 0.4 or like.sum() < 10: N = None
                    else: key = self.root
            elif key is not self.root and i % 6 == 0 or like.sum() < 0.5 * len(like):
                M = N @ key[1]
                back = self.refine(g, self.root, M) if key is not self.root else None  # ưu tiên quay về mốc gốc
                if back is not None and self.smooth_step(M, back) and self.seen(g, self.root, back)[1] > 0.5: key, N = self.root, back
                elif part > 0.85 and like.sum() < 0.5 * len(like):  # góc nhìn đổi nhiều nhưng không bị che: đặt mốc mới
                    k2 = self.new_key(g, M)
                    if k2: key, N = k2, np.eye(3)
                like = self.seen(g, key, N)[0]
            if N is not None and part < 0.93 and i % 4 == 0:  # vừa bị che xong mà còn lệch: tìm lại từ mốc gốc
                M = self.find(g)
                if M is not None and self.seen(g, self.root, M)[1] > max(0.8, part + 0.04):
                    j = i - step
                    while j != ref and self.ok[j] and self.like[j] < 0.93: self.ok[j], j = False, j - step  # đoạn lệch trước đó: nối lại sau
                    key, N = self.root, M
                    like, part = self.seen(g, key, N)
            if N is not None: self.like[i] = part
            if N is None: gap += 1
            else: prev, D, use, gap, self.M[i], self.ok[i] = g, N, like, 1, N @ key[1], True
            i += step

    def path(self, pts, sig=0.9):
        """Vị trí các điểm (px khung thật) theo từng khung, làm mượt rất nhẹ cho đỡ rung hạt."""
        P = np.stack([apply(M, np.float32(pts) * self.s) for M in self.M]) / self.s
        r = 3
        k = np.exp(-0.5 * (np.arange(-r, r + 1) / sig) ** 2)
        out = P.copy()
        for i in np.nonzero(self.ok)[0]:
            m = min(i, len(P) - 1 - i, r)  # cửa sổ đối xứng để không trễ ở hai đầu
            w = k[r - m:r + m + 1] * (self.ok[i - m:i + m + 1] & self.ok[i - m:i + m + 1][::-1])
            out[i] = np.tensordot(w / w.sum(), P[i - m:i + m + 1], 1)
        return out

    def alpha(self):
        """0..1: mờ dần ở đoạn mất dấu."""
        a = cv2.blur(self.ok.astype(np.float32).reshape(1, -1), (7, 1), borderType=cv2.BORDER_REPLICATE)[0]
        return np.clip(a * 2 - 1, 0, 1)

    def report(self, t0):
        bad = np.nonzero(~self.ok)[0]
        if self.guess: print(f"  {self.name}: {self.guess} khung bị che, đã nối theo khung trước và sau")
        if not len(bad):
            print(f"  {self.name}: bám được cả {len(self.ok)} khung")
            return
        runs, s = [], bad[0]
        for a, b in zip(bad, [*bad[1:], 10 ** 9]):
            if b != a + 1:
                runs.append(f"{t0 + s / self.fps:.2f}-{t0 + (a + 1) / self.fps:.2f}")
                s = b
        print(f"  cảnh báo: {self.name} mất dấu {len(bad)}/{len(self.ok)} khung, giây " + ", ".join(runs[:6]) + (" ..." if len(runs) > 6 else ""))


def nums(s, what, n=None):
    try: p = [tuple(float(v) for v in q.split(",")) for q in s.split()]
    except ValueError: die(f"{what}: cần dạng \"x,y x,y ...\", số từ 0 đến 1")
    if any(len(q) != 2 for q in p) or (n and len(p) != n): die(f"{what}: cần {n or 'các'} điểm x,y cách nhau bằng dấu cách")
    if any(not -0.5 <= v <= 1.5 for q in p for v in q): die(f"{what}: toạ độ là tỉ lệ 0-1, không phải điểm ảnh")
    return p


def four(s, what):
    try: x0, y0, x1, y1 = (float(v) for v in s.replace(" ", ",").split(","))
    except ValueError: die(f"{what} cần 4 số x0,y0,x1,y1 từ 0 đến 1")
    if not (0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1): die(f"{what}: x0 < x1, y0 < y1, số từ 0 đến 1")
    return x0, y0, x1, y1


def nfc(s): return unicodedata.normalize("NFC", s or "")


def paste(dst, im, x, y, k=1.0):
    """Đặt im vào dst, góc trái trên (x, y) lẻ điểm ảnh cũng được."""
    if k <= 0: return dst
    return over(dst, fade(cv2.warpAffine(im, np.float32([[1, 0, x], [0, 1, y]]), (dst.shape[1], dst.shape[0]), flags=cv2.INTER_LINEAR), k))


def lines_mask(W, H, draw):
    """Vẽ nét khử răng cưa: draw(ảnh, đổi toạ độ, tỉ lệ) vẽ ở cỡ gấp đôi rồi thu nhỏ; trả mặt nạ 0..255."""
    m = np.zeros((H * 2, W * 2), np.uint8)
    draw(m, lambda v: (int(round(clamp(float(v[0]), -9000, 9000) * 32)), int(round(clamp(float(v[1]), -9000, 9000) * 32))))
    return cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA)


def tint(m, color, k=1.0):
    m = cv2.convertScaleAbs(m, alpha=k)
    return np.dstack([cv2.convertScaleAbs(m, alpha=v / 255) for v in rgb(color)] + [m])


def card(a, W, H, lines):
    """Thẻ chữ nền tối bo góc, dòng đầu lớn. Trả ảnh RGBA vừa khít."""
    u = min(W, H) * a.big
    fs = [ImageFont.truetype(a.font, max(8, round(u * (1 if i == 0 else 0.68)))) for i in range(len(lines))]
    pad = u * 0.55
    w = max(f.getlength(s) for f, s in zip(fs, lines)) + pad * 2
    hs = [f.size * 1.3 for f in fs]
    h = sum(hs) + pad * 1.1
    base = Image.new("RGBA", (math.ceil(w * 2), math.ceil(h * 2)), (*rgb(a.panel), 0))
    ImageDraw.Draw(base).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), u * 0.8, fill=(*rgb(a.panel), 215))
    im = base.resize((math.ceil(w), math.ceil(h)), Image.LANCZOS)
    y, d = pad * 0.55, ImageDraw.Draw(im)
    for i, (s, f, hh) in enumerate(zip(lines, fs, hs)):
        d.text((pad, y + hh / 2), s, font=f, fill=a.color if i == 0 else a.accent, anchor="lm")
        y += hh
    return from_pil(im)


class Ctx:
    def __init__(self, a, sh, clip, n, ref):
        self.a, self.clip, self.n, self.ref, self.W, self.H, self.fps, self.dur = a, clip, n, ref, sh.W, sh.H, sh.fps, n / sh.fps
        self.t0 = a.start + a.from_

    def px(self, p): return np.float32(np.float32(p) * (self.W, self.H))

    def track(self, poly, rigid, name):
        tr = Tracker(self.clip, self.n, self.fps, self.ref, poly, self.W, self.H, rigid, name)
        tr.report(self.t0)
        return tr

    def out(self, t): return 1 - (e_io(seg(t, self.dur - 0.3, self.dur)) if self.a.exit else 0)


def draw_order(im, paper):
    """Thứ tự hiện của từng điểm ảnh, 0..1: từng cụm nét lần lượt từ trái sang phải, trong cụm quét chéo kiểu tay tô."""
    h, w = im.shape[:2]
    k = min(1.0, 700 / max(h, w))
    q = cv2.resize(im, (max(8, round(w * k)), max(8, round(h * k))), interpolation=cv2.INTER_AREA)
    ink = (cv2.subtract(q[..., 3], cv2.cvtColor(q[..., :3], cv2.COLOR_RGB2GRAY)) > 38) if paper else q[..., 3] > 20
    H, W = ink.shape
    d = max(3, round(max(H, W) * 0.012)) | 1
    n, lab, st, ct = cv2.connectedComponentsWithStats(cv2.dilate(ink.astype(np.uint8), np.ones((d, d), np.uint8)))
    ids = [i for i in sorted(range(1, n), key=lambda i: ct[i][0]) if st[i][4] > H * W * 2e-4]
    if not ids: return np.zeros((h, w), np.float32)
    ln = [st[i][4] ** 0.5 for i in ids]
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    hatch = 0.07 * np.abs(((x * 0.55 - y * 0.83) / (d * 1.6)) % 2 - 1)  # mép răng cưa như tay đưa qua đưa lại
    T, t = x / W * sum(ln), 0.0  # vụn nhỏ hiện theo vị trí ngang, không hiện sớm
    for i, v in zip(ids, ln):
        X, Y, ww, hh = st[i][:4]
        u = ((x - X) / max(1, ww) * 0.75 + (y - Y) / max(1, hh) * 0.25) * 0.93 + hatch
        T = np.where(lab == i, t + u * v, T)
        t += v
    return cv2.resize(T / t, (w, h), interpolation=cv2.INTER_LINEAR)


# ---------------------------------------------------------------- các kiểu: hàm(ctx) -> fn(i khung, t giây trong lớp) RGBA
def surface(c):
    """Dán ảnh hoặc clip lên một mặt phẳng trong cảnh: màn hình, trang sổ, biển hiệu, khung tranh."""
    a, W, H = c.a, c.W, c.H
    if not a.insert or not Path(a.insert).is_file(): die(f"surface cần --insert, không thấy {a.insert or '(chưa ghi)'}")
    if not a.quad: die("surface cần --quad. Xem toạ độ bằng lệnh grid")
    Q = c.px(nums(a.quad, "--quad", 4))
    if not cv2.isContourConvex(Q) or cv2.contourArea(Q, True) < 0: die("--quad sai thứ tự: ghi trái trên, phải trên, phải dưới, trái dưới")
    tr = c.track(Q, False, "mặt phẳng")
    P, al = tr.path(Q), tr.alpha()
    if a.key: P = P.mean(1, keepdims=True) + (P - P.mean(1, keepdims=True)) * 1.03  # có phông màu giới hạn nên dán lấn ra chút, khỏi hở viền xanh
    qw = (math.dist(Q[0], Q[1]) + math.dist(Q[3], Q[2])) / 2
    qh = (math.dist(Q[0], Q[3]) + math.dist(Q[1], Q[2])) / 2
    big = max(1.0, max(cv2.contourArea(np.float32(p)) for p in P) / cv2.contourArea(Q)) ** 0.5  # lúc máy quay lại gần nhất
    ins = Path(a.insert)
    if ins.suffix.lower() in IMG:
        still = load(ins)
        ih, iw = still.shape[:2]
        k = max(qw / iw, qh / ih) * big
        if k < 0.8: still = cv2.resize(still, None, fx=k * 1.2, fy=k * 1.2, interpolation=cv2.INTER_AREA)
        elif k > 1.5: print(f"  cảnh báo: {ins.name} nhỏ ({iw}x{ih}) so với chỗ dán, sẽ mờ")
        raw = lambda t: still  # noqa: E731
    else:
        info = json.loads(run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "json", ins]))["streams"][0]
        k = min(1.0, max(qw / info["width"], qh / info["height"]) * big * 1.2)
        cl = Clip(ins, *(max(16, round(info[v] * k / 2) * 2) for v in ("width", "height")), c.fps, 0, c.dur)
        length = max(1 / c.fps, media_dur(ins))
        raw = lambda t: cl.at(t % length)  # noqa: E731  clip ngắn thì lặp lại
    ih, iw = raw(0).shape[:2]
    order = draw_order(raw(0 if ins.suffix.lower() in IMG else length * 0.99), a.blend == "paper") if a.draw else None
    x0 = y0 = 0
    ratio = (qw / qh) / (iw / ih)
    if a.fit == "cover" and abs(math.log(ratio)) > 0.03:  # cắt cho đúng tỉ lệ của chỗ dán
        cw, chh = (iw, round(iw * qh / qw)) if ratio > 1 else (round(ih * qw / qh), ih)
        x0, y0, iw, ih = (iw - cw) // 2, (ih - chh) // 2, cw, chh
        if max(ratio, 1 / ratio) > 1.35: print("  lưu ý: hình dán bị cắt khá nhiều cho vừa chỗ, dùng --fit stretch nếu muốn giữ đủ")
    m = Image.new("L", (iw * 2, ih * 2), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, iw * 2 - 1, ih * 2 - 1), a.round * min(iw, ih) * 2, fill=255)
    rm = cv2.merge([np.array(m.resize((iw, ih), Image.LANCZOS))] * 4) if a.round else None
    src = np.float32([[2, 2], [iw + 2, 2], [iw + 2, ih + 2], [2, ih + 2]]) - 0.5  # mép ngoài của điểm ảnh, có đệm 2 px trong suốt
    m0 = np.zeros((H, W), np.uint8)
    cv2.fillConvexPoly(m0, Q.round().astype(np.int32), 255)
    ref = cv2.cvtColor(c.clip.at(c.ref / c.fps)[..., :3], cv2.COLOR_RGB2GRAY)
    if not (m0 > 0).any(): die("--quad nằm ngoài khung hình ở giây --ref")
    mid = max(20.0, float(np.median(ref[m0 > 0])))
    keyc = cv2.cvtColor(np.uint8([[rgb(a.key)]]), cv2.COLOR_RGB2LAB)[0, 0].astype(np.float32) if a.key else None

    def fn(i, t):
        k = al[i] * a.opacity * (e_out(clamp(t / 0.35)) if a.appear else 1)
        res = blank(W, H)
        x, y, w, h = cv2.boundingRect(np.float32(P[i]))
        X0, Y0, X1, Y1 = max(0, x - 4), max(0, y - 4), min(W, x + w + 4), min(H, y + h + 4)
        if k <= 0 or X1 <= X0 or Y1 <= Y0: return res
        im = raw(t)[y0:y0 + ih, x0:x0 + iw]
        if order is not None and t < a.draw + 0.2:
            v = np.clip((t / a.draw - order[y0:y0 + ih, x0:x0 + iw]) / 0.02, 0, 1)
            im = cv2.multiply(im, cv2.merge([(v * 255).astype(np.uint8)] * 4), scale=1 / 255)
        if rm is not None: im = cv2.multiply(im, rm, scale=1 / 255)
        im = cv2.copyMakeBorder(im, 2, 2, 2, 2, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
        M = cv2.getPerspectiveTransform(src, np.float32(P[i] - (X0 + 0.5, Y0 + 0.5)))
        o = cv2.warpPerspective(im, M.astype(np.float64), (X1 - X0, Y1 - Y0), flags=cv2.INTER_LINEAR).astype(np.float32)
        sc = c.clip.at(i / c.fps)[Y0:Y1, X0:X1, :3]
        f = sc.astype(np.float32)
        if a.blend == "paper": o[..., :3] *= f / 255  # nhân màu: phần trắng của hình biến mất, mực giữ thớ giấy, nếp gấp, bóng đổ
        elif a.blend == "light": o[..., :3] += f * (o[..., 3:] - o[..., :3]) / 255  # máy chiếu: chỉ cộng sáng
        elif a.shade > 0:
            L = cv2.GaussianBlur(cv2.cvtColor(sc, cv2.COLOR_RGB2GRAY).astype(np.float32), (0, 0), max(3, min(w, h) * 0.08))
            o[..., :3] *= np.clip(1 + a.shade * (L / mid - 1), 0.4, 1.2)[..., None]
        if keyc is not None:  # chỉ dán vào chỗ còn màu phông: tay che màn hình vẫn ở trước
            lab = cv2.cvtColor(sc, cv2.COLOR_RGB2LAB).astype(np.float32)
            d = np.hypot(lab[..., 1] - keyc[1], lab[..., 2] - keyc[2])
            o *= cv2.GaussianBlur(np.clip((62 - d) / 24, 0, 1), (0, 0), 0.8)[..., None]
        o[..., :3] = np.minimum(o[..., :3], o[..., 3:])
        res[Y0:Y1, X0:X1] = np.clip(o * k, 0, 255).astype(np.uint8)
        return res
    return fn


def label(c):
    """Nhãn có dây dẫn ghim vào một điểm trên vật, đi theo khi máy quay di chuyển."""
    a, W, H = c.a, c.W, c.H
    if not a.label: die('label cần ít nhất một --label "x,y|Tên|dòng phụ"')
    items, r = [], min(W, H) * 0.085
    for j, s in enumerate(a.label):
        head, *lines = [v.strip() for v in nfc(s).split("|")]
        lines = [v for v in lines if v]
        if not lines: die(f'--label "{s}" thiếu tên. Dạng: "x,y|Tên|dòng phụ"')
        p = c.px(nums(head, "--label", 1))[0]
        tr = c.track([p + (dx * r, dy * r) for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], True, f"nhãn '{lines[0]}'")
        P, im = tr.path([p], sig=1.4)[:, 0], card(a, W, H, lines)
        ch, cw = im.shape[:2]
        if cw > W * 0.7: print(f"  cảnh báo: nhãn '{lines[0]}' quá rộng, rút ngắn hoặc giảm --big")
        mid = np.median(P, axis=0)
        items.append(dict(P=P, al=tr.alpha(), im=im, cw=cw, ch=ch, sx=1 if mid[0] < W / 2 else -1, sy=-1 if mid[1] > H * 0.3 else 1,
                          t0=0.15 + j * a.stagger, mid=mid, name=lines[0], lift=1.0))

    def spot(it, p):
        ex, ey = p[0] + it["sx"] * W * 0.07, p[1] + it["sy"] * H * 0.055 * it["lift"]
        x, mx, my = ex if it["sx"] > 0 else ex - it["cw"], W * 0.035, H * 0.035
        return clamp(x, mx, max(mx, W - mx - it["cw"])), clamp(ey - it["ch"] / 2, my, max(my, H - my - it["ch"])), ey

    def clash(it, o):
        for i in range(0, c.n, 6):  # xét cả đường đi, không chỉ một khung
            if min(it["al"][i], o["al"][i]) <= 0: continue
            (x, y, _), (x2, y2, _) = spot(it, it["P"][i]), spot(o, o["P"][i])
            if x < x2 + o["cw"] + 8 and x2 < x + it["cw"] + 8 and y < y2 + o["ch"] + 10 and y2 < y + it["ch"] + 10: return True
        return False
    for j, it in enumerate(items):  # thẻ đè nhau: đẩy thẻ sau ra xa hơn, hết chỗ thì lật sang phía kia
        for step in range(28):
            if not any(clash(it, o) for o in items[:j]): break
            it["lift"] += 0.35
            if step == 13: it["lift"], it["sy"] = 1.0, -it["sy"]
        else: print(f"  cảnh báo: nhãn '{it['name']}' vẫn đè nhãn khác, dời điểm hoặc bớt nhãn")
    lw, rd = max(2, round(min(W, H) * 0.0035)), min(W, H) * 0.011

    def fn(i, t):
        out, q = blank(W, H), c.out(t)
        for it in items:
            u, p = t - it["t0"], it["P"][i]
            k = it["al"][i] * q * clamp(min(p[0], W - p[0], p[1], H - p[1]) / (min(W, H) * 0.03) + 0.4)  # ra mép khung thì tan dần
            if u <= 0 or k <= 0: continue
            x, y, ey = spot(it, p)
            tx, ty = x if it["sx"] > 0 else x + it["cw"], clamp(ey, y + it["ch"] * 0.25, y + it["ch"] * 0.75)
            pts = [np.float64(p), np.array([p[0] + (tx - p[0]) * 0.55, ty]), np.array([tx, ty])]
            L = [np.linalg.norm(pts[1] - pts[0]), np.linalg.norm(pts[2] - pts[1])]
            go, pop, ring = e_io(clamp((u - 0.12) / 0.35)) * sum(L), max(0.0, e_back(clamp(u / 0.3))), (u * 0.8) % 1.0

            def draw(m, at):
                rest = go
                for s in range(2):
                    if rest <= 0: break
                    cv2.line(m, at(pts[s]), at(pts[s] + (pts[s + 1] - pts[s]) * min(1, rest / max(L[s], 1e-6))), 255, lw * 2, cv2.LINE_AA, 4)
                    rest -= L[s]
                cv2.circle(m, at(p), int(rd * pop * 32), 255, -1, cv2.LINE_AA, 4)
            m = lines_mask(W, H, draw)
            sh = blank(W, H)
            sh[..., 3] = cv2.convertScaleAbs(cv2.GaussianBlur(m, (0, 0), lw * 1.6), alpha=0.7)
            out = over(out, fade(over(sh, tint(m, a.color)), k))
            rr = lines_mask(W, H, lambda m, at: cv2.circle(m, at(p), int(rd * (1 + ring * 2.2) * 32), 255, max(1, round(lw * 1.6)), cv2.LINE_AA, 4))
            out = over(out, tint(rr, a.accent, (1 - ring) * k))
            v = e_out(clamp((u - 0.4) / 0.3))
            out = paste(out, it["im"], x - it["sx"] * (1 - v) * W * 0.02, y, v * k)
        return out
    return fn


def neon(c):
    """Chữ neon đứng trong cảnh: gõ ra từng chữ, phát sáng và hắt sáng xung quanh, to nhỏ theo máy quay."""
    a, W, H = c.a, c.W, c.H
    if not a.neon: die('neon cần ít nhất một --neon "x,y|Chữ|cỡ". x,y là chân chữ')
    u, items = min(W, H), []
    for j, s in enumerate(a.neon):
        head, *v = [q.strip() for q in nfc(s).split("|")]
        if not v or not v[0]: die(f'--neon "{s}" thiếu chữ. Dạng: "x,y|Chữ|cỡ|giây hiện"')
        pts = c.px(nums(head, "--neon"))
        if len(pts) not in (1, 4): die("--neon cần một điểm chân chữ, hoặc 4 góc của mặt phẳng mang chữ")
        try: size, t0 = float(v[1]) if len(v) > 1 and v[1] else 0.12, float(v[2]) if len(v) > 2 and v[2] else 0.1 + j * a.stagger
        except ValueError: die(f'--neon "{s}": cỡ và giây hiện phải là số')
        if not 0.02 <= size <= 0.6: die("--neon: cỡ chữ từ 0.02 đến 0.6 cạnh ngắn")
        f = ImageFont.truetype(a.font, 200)
        b, pad = f.getbbox(v[0]), 24
        im = Image.new("L", (round(f.getlength(v[0])) + pad * 2, b[3] - b[1] + pad * 2), 0)
        ImageDraw.Draw(im).text((pad, pad - b[1]), v[0], font=f, fill=255)
        ends = [pad / 2 + f.getlength(v[0][:k]) for k in range(len(v[0]))] + [im.width]
        if len(pts) == 4: Q, tr = pts, c.track(pts, False, f"chữ '{v[0]}'")
        else:  # đứng thẳng trên điểm chân, quay mặt về máy
            h = size * u
            w = h * im.width / im.height
            x, y = pts[0]
            Q = np.float32([[x - w / 2, y - h], [x + w / 2, y - h], [x + w / 2, y], [x - w / 2, y]])
            rx, ry = max(u * 0.09, min(w * 0.45, u * 0.22)), u * 0.09
            tr = c.track([(x - rx, y - ry), (x + rx, y - ry), (x + rx, y + ry), (x - rx, y + ry)], True, f"chữ '{v[0]}'")
        items.append((np.array(im), ends, tr.path(Q, sig=1.4), tr.alpha(), t0))

    def fn(i, t):
        core, halo = np.zeros((H, W), np.uint8), np.zeros((H // 4, W // 4), np.float32)
        for m, ends, P, al, t0 in items:
            q = (t - t0) / 0.075  # mỗi chữ cái 0,075 giây
            k = al[i] * c.out(t)
            if q <= 0 or k <= 0: continue
            if q < len(ends):
                m = m.copy()
                n = int(q)
                m[:, round(ends[min(n + 1, len(ends) - 1)]):] = 0
                if n < len(ends) - 1: m[:, round(ends[n]):round(ends[n + 1])] = cv2.convertScaleAbs(m[:, round(ends[n]):round(ends[n + 1])], alpha=q - n)
            h, w = m.shape
            p = np.float32(P[i])
            if np.abs(p).max() > 9 * max(W, H): continue
            tall = (math.dist(p[0], p[3]) + math.dist(p[1], p[2])) / 2
            M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), p)
            g = cv2.convertScaleAbs(cv2.warpPerspective(m, M, (W, H), flags=cv2.INTER_AREA if tall < h else cv2.INTER_LINEAR), alpha=k)
            core = cv2.max(core, g)
            lo = cv2.resize(g, (W // 4, H // 4), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
            for sg, gain in ((0.05, 1.5), (0.16, 1.9), (0.5, 1.5), (1.5, 1.1)): halo += cv2.GaussianBlur(lo, (0, 0), max(0.6, tall * sg / 4)) * gain * a.glow
        if not core.any(): return blank(W, H)
        halo = cv2.resize(np.clip(1 - np.exp(-halo), 0, 0.93), (W, H), interpolation=cv2.INTER_LINEAR)
        return over(tint((halo * 255).astype(np.uint8), a.accent), tint(core, mixed(a.accent, 0.92)))
    return fn


def mixed(c, k): return "#%02X%02X%02X" % tuple(round(v + (255 - v) * k) for v in rgb(c))


def zone(c):
    """Khoanh một vùng trên mặt đất, sàn, tường: viền vẽ dần, nền tô mờ, tên và số ở giữa."""
    a, W, H = c.a, c.W, c.H
    if not a.area: die("zone cần --area gồm từ 3 điểm. Xem toạ độ bằng lệnh grid")
    A = c.px(nums(a.area, "--area"))
    if len(A) < 3: die("--area cần từ 3 điểm")
    tr = c.track(A, False, "vùng")
    P, al = tr.path(A), tr.alpha()
    lines = [s.strip() for s in nfc(a.text).split("|") if s.strip()]
    im = card(a, W, H, lines) if lines else None
    lw, n = max(3, round(min(W, H) * 0.0055)), len(A)
    sides = [v.strip() for v in nfc(a.sides).split("|")] if a.sides else []
    if len(sides) > n: die(f"--sides có {len(sides)} số, vùng chỉ có {n} cạnh")
    sp, sq = [], []
    mid0 = A.mean(0)
    for j, s in enumerate(sides):  # đường kích thước song song mép ngoài, có vạch chặn hai đầu
        if not s: continue
        p0, p1 = A[j], A[(j + 1) % n]
        nv = np.array([p1[1] - p0[1], p0[0] - p1[0]]) / max(1e-6, math.dist(p0, p1))
        nv = nv * (1 if nv @ ((p0 + p1) / 2 - mid0) > 0 else -1) * min(W, H) * 0.035
        sp.append(tr.path(np.float32([p0 + nv, p1 + nv, p0 + nv * 0.6, p0 + nv * 1.4, p1 + nv * 0.6, p1 + nv * 1.4, (p0 + p1) / 2 + nv * 2.1])))
        sq.append(card(a, W, H, [s]))
    disc = None
    if a.radar:  # đĩa radar nằm trên cùng mặt đất với vùng khoanh
        o = c.px(nums(a.radar, "--radar", 1))[0]
        th = np.linspace(0, 2 * math.pi, 73)
        if n == 4:
            a0, b0 = math.dist(A[0], A[1]) + math.dist(A[2], A[3]), math.dist(A[1], A[2]) + math.dist(A[3], A[0])
            G = cv2.getPerspectiveTransform(A, np.float32([[0, 0], [a0, 0], [a0, b0], [0, b0]]))
            q = apply(G, [o])[0]
            unit = lambda k: apply(np.linalg.inv(G), np.stack([q[0] + np.cos(th) * k, q[1] + np.sin(th) * k], 1))  # noqa: E731
            R1 = min(a0, b0)
            R1 *= min(W, H) * 0.3 / max(1e-6, float(np.ptp(unit(R1)[:, 0])))
        else: R1, unit = min(W, H) * 0.15, lambda k: np.stack([o[0] + np.cos(th) * k, o[1] + np.sin(th) * k * 0.5], 1)
        disc = tr.path(np.float32(np.concatenate([[o], *[unit(R1 * k / 4) for k in (1, 2, 3, 4)]])))

    def center(p):
        m = cv2.moments(np.float32(p).reshape(-1, 1, 2))
        return np.array([m["m10"], m["m01"]]) / m["m00"] if abs(m["m00"]) > 1 else p.mean(0)

    def fn(i, t):
        p, k = P[i], al[i] * c.out(t)
        if k <= 0: return blank(W, H)
        g = e_io(clamp(t / 0.9)) * n

        def edge(m, at):
            for j in range(n):
                f = clamp(g - j)
                if f <= 0: break
                cv2.line(m, at(p[j]), at(p[j] + (p[(j + 1) % n] - p[j]) * f), 255, lw * 2, cv2.LINE_AA, 4)
                cv2.circle(m, at(p[j]), int(lw * 1.7 * 32), 255, -1, cv2.LINE_AA, 4)
        e = lines_mask(W, H, edge)
        body = lines_mask(W, H, lambda m, at: cv2.fillPoly(m, [np.int32([at(v) for v in p])], 255, cv2.LINE_AA, 4))
        out = tint(body, a.accent, a.fill * e_out(seg(t, 0.75, 1.15)) * (0.88 + 0.12 * math.cos(max(0, t - 1.15) * 3)))
        out = over(out, tint(cv2.GaussianBlur(e, (0, 0), lw * 2.2), a.accent, 0.9))
        out = over(out, tint(e, "#FFFFFF"))
        v = e_io(seg(t, 1.0, 1.5))
        for q, lb in zip(sp, sq):
            if v <= 0: break
            q, mid = q[i], (q[i][0] + q[i][1]) / 2
            out = over(out, tint(lines_mask(W, H, lambda m, at: [cv2.line(m, at(mid + (q[x] - mid) * v), at(mid + (q[y] - mid) * v), 255, max(2, lw), cv2.LINE_AA, 4) for x, y in ((0, 1), (2, 3), (4, 5))]), "#FFFFFF", v))
            out = paste(out, lb, q[6][0] - lb.shape[1] / 2, q[6][1] - lb.shape[0] / 2, e_out(seg(t, 1.35, 1.6)))
        if disc is not None:
            D, v = disc[i], e_out(seg(t, 0.1, 0.5))
            ring = lambda j: D[1 + j * 73:1 + (j + 1) * 73]  # noqa: E731
            net = lines_mask(W, H, lambda m, at: [cv2.polylines(m, [np.int32([at(x) for x in ring(j)])], True, 255, max(2, round(lw * (1.1 if j == 3 else 0.45))), cv2.LINE_AA, 4) for j in range(4)] + [cv2.line(m, at(ring(3)[x]), at(ring(3)[x + 36]), 255, max(2, round(lw * 0.45)), cv2.LINE_AA, 4) for x in range(0, 36, 9)])
            face = lines_mask(W, H, lambda m, at: cv2.fillPoly(m, [np.int32([at(x) for x in ring(3)])], 255, cv2.LINE_AA, 4))
            out = over(out, tint(face, "#04140A", 0.35 * v))
            h0 = t / 3.0 * 72  # một vòng 3 giây, vệt quét xanh mờ dần phía sau
            for x in range(11):
                w = [D[0]] + [mix(ring(3)[int(z) % 72], ring(3)[int(z) % 72 + 1], z % 1) for z in (h0 - x, h0 - x - 1)]
                out = over(out, tint(lines_mask(W, H, lambda m, at: cv2.fillPoly(m, [np.int32([at(y) for y in w])], 255, cv2.LINE_8, 4)), "#22D65A", 0.75 * v * (1 - x / 11) ** 1.4))
            out = over(out, tint(cv2.GaussianBlur(net, (0, 0), lw), "#BFFFD2", 0.7 * v))
            out = over(out, tint(net, "#FFFFFF", 0.85 * v))
        if im is not None:
            v, (x, y), (h, w) = e_out(seg(t, 0.95, 1.25)), center(p), im.shape[:2]
            out = paste(out, im, clamp(x - w / 2, W * 0.03, W * 0.97 - w), clamp(y - h / 2 + (1 - v) * H * 0.012, H * 0.03, H * 0.97 - h), v)
        return fade(out, k)
    return fn


def cover_up(c):
    """Che biển số, mặt, thông tin riêng bằng vùng mờ, ô vuông hoặc màu phủ chạy theo."""
    a, W, H = c.a, c.W, c.H
    if not a.box: die('cover cần --box "x0,y0,x1,y1"')
    x0, y0, x1, y1 = four(a.box, "--box")
    B = c.px([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    tr = c.track(B, True, "vùng che")
    P = tr.path(B)
    lost = 1 - cv2.blur(tr.ok.astype(np.float32).reshape(1, -1), (9, 1), borderType=cv2.BORDER_REPLICATE)[0]
    if (~tr.ok).any(): print("  QUAN TRỌNG: đoạn mất dấu vẫn che ở chỗ cuối cùng và phủ rộng gấp đôi, nhưng có thể lệch. Xem từng khung đoạn đó trước khi đăng")

    def fn(i, t):
        ctr = P[i].mean(0)
        p = np.float32(ctr + (P[i] - ctr) * (1 + a.margin * 2 + lost[i]))
        w, h = math.dist(p[0], p[1]), math.dist(p[1], p[2])
        m, soft = np.zeros((H, W), np.uint8), max(1.0, min(w, h) * 0.03)
        if a.shape == "tron":  # bầu dục bao trọn khung chữ nhật
            cv2.ellipse(m, (tuple(map(float, ctr)), (w * 1.15, h * 1.15), math.degrees(math.atan2(*(p[1] - p[0])[::-1]))), 255, -1, cv2.LINE_AA)
        else: cv2.fillPoly(m, [p.round().astype(np.int32)], 255, cv2.LINE_AA)
        d = max(1, round(soft * 2)) * 2 + 1
        m = cv2.GaussianBlur(cv2.dilate(m, np.ones((d, d), np.uint8)), (0, 0), soft)  # nới ra trước rồi mới làm mềm: bên trong luôn che kín
        if a.style == "color": return tint(m, a.panel)
        sc, cell = c.clip.at(i / c.fps)[..., :3], max(6.0, max(w, h) / 8)
        if a.style == "mosaic":
            b = cv2.resize(sc, (max(2, round(W / cell)), max(2, round(H / cell))), interpolation=cv2.INTER_AREA)
            b = cv2.resize(b, (W, H), interpolation=cv2.INTER_NEAREST)
        else:
            b = cv2.resize(sc, (max(2, round(W / cell * 3)), max(2, round(H / cell * 3))), interpolation=cv2.INTER_AREA)
            b = cv2.resize(cv2.GaussianBlur(b, (0, 0), 3.4), (W, H), interpolation=cv2.INTER_CUBIC)
        return np.dstack([cv2.multiply(b, cv2.merge([m] * 3), scale=1 / 255), m])
    return fn


MODES = {"surface": surface, "neon": neon, "label": label, "zone": zone, "cover": cover_up}


def grid(a, clip):
    """Một khung hình kèm lưới toạ độ 0-1 để đọc điểm; --zoom phóng to một góc."""
    x0, y0, x1, y1 = four(a.zoom, "--zoom") if a.zoom else (0, 0, 1, 1)
    im = Image.fromarray(clip.at(0)[..., :3])
    im = im.crop((round(x0 * im.width), round(y0 * im.height), round(x1 * im.width), round(y1 * im.height)))
    k = 1400 / max(im.size)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    d, f, dg = ImageDraw.Draw(im, "RGBA"), ImageFont.truetype(FONT, 17), 3 if a.zoom else 1
    for i in range(20):
        x, y, big = im.width * i / 20, im.height * i / 20, i % 2 == 0
        d.line((x, 0, x, im.height), fill=(255, 225, 77, 170 if big else 60))
        d.line((0, y, im.width, y), fill=(255, 225, 77, 170 if big else 60))
        if not big: continue
        for yy in (2, im.height / 2 + 2, im.height - 22): d.text((x + 3, yy), f"{x0 + (x1 - x0) * i / 20:.{dg}f}", font=f, fill="#FFE14D", stroke_width=3, stroke_fill="#000000")
        for xx in (3, im.width / 2 + 3, im.width - 46): d.text((xx, y + 22), f"{y0 + (y1 - y0) * i / 20:.{dg}f}", font=f, fill="#7FD4FF", stroke_width=3, stroke_fill="#000000")
    Path(a.sheet).parent.mkdir(parents=True, exist_ok=True)
    im.save(a.sheet, quality=92)
    print(f"Lưới toạ độ: {a.sheet} (số vàng: x ở vạch dọc bên trái số; số xanh: y ở vạch ngang phía trên số). Phóng to: --zoom x0,y0,x1,y1")


def has_audio(p):
    return bool(run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", p]).strip())


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("mode", choices=[*MODES, "grid", "list"])
    p.add_argument("clip", nargs="?")
    common(p)
    p.add_argument("--ref", type=float, help="giây trong clip dùng để đọc toạ độ, nên rõ nét, không bị che; mặc định là đầu đoạn")
    p.add_argument("--zoom", help="grid: phóng to vùng x0,y0,x1,y1 để đọc chính xác hơn")
    p.add_argument("--start", type=float, default=0, help="lấy clip từ giây thứ mấy")
    p.add_argument("--dur", type=float, help="số giây; bỏ trống là hết clip")
    p.add_argument("--from", dest="from_", type=float, default=0, help="lớp hiện từ giây thứ mấy của đoạn lấy")
    p.add_argument("--hold", type=float, help="lớp kéo dài mấy giây; bỏ trống là tới hết")
    p.add_argument("--no-exit", dest="exit", action="store_false", help="label, zone: không tan ở cuối")
    p.add_argument("--focus", type=float, default=0.5, help="cắt khung: 0 giữ phần trên, 1 giữ phần dưới")
    p.add_argument("--insert", help="surface: ảnh hoặc clip để dán")
    p.add_argument("--quad", help="surface: 4 góc, trái trên - phải trên - phải dưới - trái dưới")
    p.add_argument("--fit", choices=("cover", "stretch"), default="cover", help="surface: cắt cho đúng tỉ lệ, hay kéo cho vừa")
    p.add_argument("--blend", choices=("normal", "paper", "light"), default="normal", help="surface: normal màn hình; paper in lên giấy, tường; light máy chiếu")
    p.add_argument("--shade", type=float, default=0.25, help="surface normal: hình dán tối sáng theo cảnh, 0-1")
    p.add_argument("--round", type=float, default=0.0, help="surface: bo góc theo cạnh ngắn, 0-0.5")
    p.add_argument("--opacity", type=float, default=1.0, help="surface: độ đậm, 0-1")
    p.add_argument("--appear", action="store_true", help="surface: hiện dần thay vì có sẵn từ khung đầu")
    p.add_argument("--draw", type=float, help="surface: nét vẽ hiện dần trong mấy giây, như có tay đang vẽ; dùng với --blend paper")
    p.add_argument("--neon", action="append", help='neon: "x,y|Chữ|cỡ|giây hiện", lặp lại được; thay x,y bằng 4 góc để chữ nằm trên mặt tường')
    p.add_argument("--glow", type=float, default=1.0, help="neon: độ hắt sáng, 0-2")
    p.add_argument("--radar", help="zone: tâm đĩa radar quét x,y")
    p.add_argument("--sides", default="", help='zone: số đo từng cạnh theo thứ tự --area, cách nhau |, ví dụ "5 m|20 m"')
    p.add_argument("--key", help="surface: màu phông trên màn hình, ví dụ #00FF00; ngón tay che vẫn ở trước")
    p.add_argument("--label", action="append", help='label: "x,y|Tên|dòng phụ", lặp lại được')
    p.add_argument("--stagger", type=float, default=0.5, help="label: các nhãn hiện cách nhau mấy giây")
    p.add_argument("--area", help="zone: từ 3 điểm x,y theo vòng")
    p.add_argument("--text", default="", help="zone: tên|dòng phụ")
    p.add_argument("--fill", type=float, default=0.28, help="zone: độ đậm nền tô, 0-1")
    p.add_argument("--box", help="cover: x0,y0,x1,y1")
    p.add_argument("--style", choices=("blur", "mosaic", "color"), default="blur", help="cover: kiểu che")
    p.add_argument("--shape", choices=("vuong", "tron"), default="vuong", help="cover: hình vùng che")
    p.add_argument("--margin", type=float, default=0.12, help="cover: phủ rộng thêm mỗi phía")
    p.add_argument("--color", default="#FFFFFF", help="màu chữ")
    p.add_argument("--accent", help="màu nhấn: dòng phụ, vòng sáng, vùng khoanh (mặc định vàng), màu neon (mặc định xanh)")
    p.add_argument("--panel", default="#14161B", help="màu nền thẻ; cover color: màu phủ")
    p.add_argument("--big", type=float, default=0.038, help="cỡ chữ theo cạnh ngắn")
    p.add_argument("--font", default=FONT)
    a = p.parse_args()
    if a.mode == "list":
        for k, f in {**MODES, "grid": grid}.items(): print(f"{k:<9}{f.__doc__.splitlines()[0]}")
        return
    if not a.clip or not Path(a.clip).is_file(): die(f"không thấy clip {a.clip or '(chưa ghi)'}")
    if Path(a.clip).suffix.lower() in IMG: die("cần clip, không phải ảnh. Ảnh tĩnh thì đặt chữ thẳng trong CapCut")
    if not Path(a.font).is_file(): die(f"không thấy font {a.font}")
    for k, lo, hi in (("focus", 0, 1), ("shade", 0, 1), ("round", 0, 0.5), ("opacity", 0, 1), ("fill", 0, 1), ("margin", 0, 1), ("glow", 0, 2), ("big", 0.01, 0.2)):
        if not lo <= getattr(a, k) <= hi: die(f"--{k} từ {lo} đến {hi}")
    if a.draw is not None and not 0.2 <= a.draw <= 60: die("--draw từ 0,2 đến 60 giây")
    a.accent = a.accent or ("#45C4FF" if a.mode == "neon" else "#FFD23F")
    whole_dur = media_dur(a.clip)
    left = whole_dur - a.start
    if a.start < 0 or a.from_ < 0 or left <= 0.2: die(f"clip dài {whole_dur:.1f}s, --start hoặc --from không hợp lệ")
    if a.mode == "grid":
        if not a.sheet: die("grid cần --sheet")
        t = a.start if a.ref is None else a.ref
        if not 0 <= t < whole_dur: die(f"--ref phải nằm trong clip ({whole_dur:.1f}s)")
        sh = show_from(a, "luoi")
        grid(a, Clip(a.clip, sh.W, sh.H, sh.fps, min(t, max(0, whole_dur - 2 / sh.fps)), 0.1, a.focus))
        return
    sh = show_from(a, f"{a.mode} {Path(a.clip).stem}")
    W, H, fps = sh.W, sh.H, sh.fps
    total = math.floor(min(a.dur or left, left) * fps + 1e-6) / fps
    f0 = round(a.from_ * fps)
    n = min(round((a.hold or 1e5) * fps), round(total * fps) - f0)
    if n < fps * 0.8: die("lớp cần ít nhất 0,8 giây")
    ref = f0 if a.ref is None else round((a.ref - a.start) * fps)
    if not f0 <= ref < f0 + n: die(f"--ref phải nằm trong đoạn đang làm: từ {a.start + f0 / fps:.2f} đến {a.start + (f0 + n - 1) / fps:.2f}s")
    whole = Clip(a.clip, W, H, fps, a.start, total, a.focus)

    class Part:
        def at(self, t): return whole.at(t + f0 / fps)
    fn = MODES[a.mode](Ctx(a, sh, Part(), n, ref - f0))
    sh.scenes.append(Layer("canh", 0, total, whole.at, src=a.clip, src_in=a.start))
    sh.overlays.append(Layer(a.mode, f0 / fps, n / fps, lambda t: fn(int(clamp(round(t * fps), 0, n - 1)), t)))
    sh.notes.append("đừng cắt, đổi tốc độ hay phóng riêng clip: lớp đã khớp từng khung, muốn đổi thì sửa rồi chạy lại")
    if a.mode == "cover": sh.notes.append("dự án CapCut vẫn chứa clip gốc CHƯA che: chỉ gửi người khác bản video đã xuất, không gửi thư mục dự án")
    sound = has_audio(a.clip)
    cap, a.capcut = a.capcut, None
    if sound: sh.audio.append({"src": a.clip, "start": 0, "in": a.start, "duration": total})
    deliver(sh, a)
    if cap:  # CapCut: tiếng nằm ngay trong clip gốc
        sh.audio = []
        sh.capcut(cap)
        if sound:
            f = Path(cap) / "spec.json"
            spec = json.loads(f.read_text("utf-8"))
            spec["scenes"][0]["volume"] = 1
            f.write_text(json.dumps(spec, ensure_ascii=False, indent=1), "utf-8")


if __name__ == "__main__":
    main()
