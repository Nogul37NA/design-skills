"""Dựng cả video theo nhịp nhạc từ spec.json. Ra MP4, hoặc dự án nhiều lớp cho CapCut.

    python beatkit.py nhip nhac.mp3                          # BPM, phách, chỗ nhạc bùng lên
    python beatkit.py ke-hoach spec.json                     # bảng cắt: giây, số phách, tư liệu
    python beatkit.py dung spec.json --sheet xem.jpg --draft
    python beatkit.py dung spec.json --out video.mp4
    python beatkit.py dung spec.json --capcut thu-muc --name "Tên dự án"
    python beatkit.py tach anh.jpg --out anh-tach.png --box 0.2,0.15,0.8,1   # tách nền nháp
"""
import argparse
import json
import math
import random
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parents[2] / "capcut-draft" / "scripts"
if not (KIT / "layerkit.py").is_file():
    sys.exit(f"LỖI: cần skill capcut-draft cạnh skill này ({KIT / 'layerkit.py'})")
sys.path.insert(0, str(KIT))
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402
from layerkit import cv2  # noqa: E402  (báo cách cài nếu thiếu)
from layerkit import (IMG, Clip, Layer, blur_time, clamp, common, cover, damped, deliver, detect_beats, die, e_expo,  # noqa: E402
                      e_io, e_out, load, media_dur, mix, place, seg, show_from, unmul)

STYLES = {
    "slow": "chạy chậm, phóng nhẹ: đoạn dẫn trước khi nhạc bùng",
    "hold": "giữ 3-5 phách; nhân vật của cảnh sau trượt vào trước chỗ cắt, xen kẽ phải trái",
    "ramp": "clip nhanh trước chậm sau, khung co rồi giãn: kéo giật",
    "hit": "mỗi phách một hình, phóng vào rồi dừng, rung ngắn",
    "end": "cảnh kết đứng yên, phóng rất nhẹ",
}
KEYS = {"name", "music", "music_in", "bpm", "offset", "size", "fps", "sections", "texts"}


def grid_of(s, here):
    """Trả (độ dài phách, giây của phách đầu tính theo timeline)."""
    if s.get("bpm"): return 60 / s["bpm"], s.get("offset", 0.0)
    if not s.get("music"): die("spec cần music hoặc bpm")
    bpm, b, _, _ = detect_beats(here / s["music"], s.get("music_in", 0))
    print(f"  nhạc {bpm:.1f} BPM, phách đầu ở {b[0]:.2f}s (sai thì ghi bpm và offset vào spec)")
    return 60 / bpm, s.get("offset", b[0])


def read(path):
    here = Path(path).resolve().parent
    try: s = json.loads(Path(path).read_text("utf-8-sig"))
    except (OSError, ValueError) as e: die(f"không đọc được {path}: {e}")
    if set(s) - KEYS: die(f"spec có khoá lạ: {', '.join(sorted(set(s) - KEYS))}")
    cuts, beat = [], 0
    for i, sec in enumerate(s.get("sections") or die("spec cần sections"), 1):
        if sec.get("style") not in STYLES: die(f"phần {i}: style phải là {', '.join(STYLES)}")
        n = sec.get("beats", 0)
        if n <= 0 or not sec.get("items"): die(f"phần {i}: cần beats > 0 và items")
        for it in sec["items"]:
            it = dict(it) if isinstance(it, dict) else {"src": it}
            if set(it) - {"src", "in", "subject", "focus"}: die(f"phần {i}: khoá lạ {set(it) - {'src', 'in', 'subject', 'focus'}}")
            for k in ("src", "subject"):
                if it.get(k):
                    it[k] = here / it[k]
                    if not it[k].is_file(): die(f"phần {i}: thiếu tệp {it[k]}")
            cuts.append({**it, "style": sec["style"], "sec": i, "b0": beat, "n": n, "speed": sec.get("speed", 0.5)})
            beat += n
    return s, here, cuts


def ramp_curve(q):
    """Phần clip đã chạy ở tiến độ q: nhanh gấp khoảng 2,2 lần lúc đầu, 0,4 lần lúc cuối."""
    return 0.4 * q + 0.6 * e_out(q)


def punch(style, q, t):
    if style == "hit": return 1.16 - 0.16 * e_expo(clamp(q * 1.8))
    if style == "ramp": return (mix(1.16, 1.0, e_out(q / 0.45)) if q < 0.45 else mix(1.0, 1.1, e_io((q - 0.45) / 0.55)))
    if style == "slow": return 1.0 + 0.08 * q
    if style == "end": return 1.0 + 0.04 * q
    return 1.0 + 0.05 * q


def build(a, s, here, cuts):
    if s.get("size") and a.size == "1080x1920": a.size = "x".join(map(str, s["size"]))
    a.fps = s.get("fps", a.fps)
    sh = show_from(a, s.get("name", "bat beat"))
    W, H = sh.W, sh.H
    step, off = grid_of(s, here)
    at = lambda b: 0.0 if b == 0 else sh.snap(off + b * step)  # noqa: E731  cảnh đầu phủ cả phần trước phách một
    sub = 1 if a.draft else a.blur
    rnd = random.Random(5)
    for i, c in enumerate(cuts):
        t0, t1 = at(c["b0"]), at(c["b0"] + c["n"])
        d, st, src = t1 - t0, c["style"], Path(c["src"])
        video = src.suffix.lower() not in IMG
        need = {"slow": d * c["speed"], "ramp": d}.get(st, d)
        left = media_dur(src) - c.get("in", 0) if video else 0
        if video and left < need - 1 / sh.fps:
            print(f"  cảnh báo: {src.name} chỉ còn {left:.1f}s, cảnh {i + 1} cần {need:.1f}s - sẽ đứng hình ở cuối")
        shot = Clip(src, W, H, sh.fps, c.get("in", 0), need, c.get("focus", 0.4))
        dirs = (rnd.choice((-1, 1)), rnd.choice((-1, 1)))

        def fn(t, shot=shot, d=d, st=st, dirs=dirs, sp=c["speed"]):
            def one(u):
                u = max(0.0, u)
                q = clamp(u / d)
                tt = u * sp if st == "slow" else d * ramp_curve(q) if st == "ramp" else u
                k = damped(u, 7.5, 13) * W * 0.011 if st == "hit" else 0  # rung tắt dần ngay sau chỗ cắt
                z = punch(st, q, u) + (0.025 if st == "hit" else 0)      # phóng dư để rung không hở mép
                return place(shot.at(tt), W, H, W / 2 + k * dirs[0], H / 2 + k * dirs[1], z, edge=True)
            fast = st in ("hit", "ramp") and t < 0.14
            return blur_time(one, t, 0.8 / sh.fps, sub if fast else 1)
        # cảnh không phải nướng hiệu ứng thì đưa tệp gốc vào CapCut để đổi đoạn, chỉnh màu được
        raw = st in ("hold", "end") and (not video or left >= d)
        sh.scenes.append(Layer(st, 0, d, fn, src=src if raw and a.capcut else None,
                               zoom=[1.0, round(punch(st, 1, 0), 3)], src_in=c.get("in", 0)))
        if c.get("subject"):
            if i == 0: die("cảnh đầu không dùng subject: subject trượt vào trên cảnh đứng trước nó")
            im = cover(load(c["subject"], keep=True), W, H, c.get("focus", 0.4))
            side = -1 if sum(1 for x in cuts[:i] if x.get("subject")) % 2 else 1
            ln = sh.snap(min(a.slide, 0.8 * (t0 - at(cuts[i - 1]["b0"]))))

            def move(t, im=im, ln=ln, side=side):
                # đáp đúng phách: khung cuối của lớp gần trùng khung đầu cảnh sau
                f = lambda u: place(im, W, H, W / 2 + side * W * 1.05 * (1 - e_out(clamp(u / ln))), H / 2)  # noqa: E731
                return blur_time(f, t, 0.9 / sh.fps, sub)
            sh.overlays.append(Layer("truot-" + src.stem, sh.snap(t0 - ln), ln, move))
    for tx in s.get("texts", []):
        tx = dict(tx)
        k = tx.pop("section", None)
        if k:
            mine = [c for c in cuts if c["sec"] == k]
            if not mine: die(f"texts: không có phần {k}")
            tx.setdefault("start", at(mine[0]["b0"]))
            tx.setdefault("duration", at(mine[-1]["b0"] + mine[-1]["n"]) - tx["start"])
        if "start" not in tx or "duration" not in tx: die("texts: cần section, hoặc start và duration")
        sh.texts.append(tx)
    total = sum(x.dur for x in sh.scenes)
    if s.get("music"):
        m = here / s["music"]
        have = media_dur(m) - s.get("music_in", 0)
        if have < total - 0.05: print(f"  cảnh báo: nhạc còn {have:.1f}s, video dài {total:.1f}s")
        sh.audio.append({"src": m, "start": 0, "in": s.get("music_in", 0), "duration": min(total, have), "fade_out": 0.6})
    hits = [at(c["b0"]) for c in cuts if c["style"] == "hit"]
    sh.notes += ["nhạc là một đoạn riêng, đổi bài thì phải dựng lại vì nhịp đổi",
                 "thêm ánh sáng/ hạt nhiễu trong kho hiệu ứng cho cả video nếu muốn"]
    if len(hits) > 1 and step < 1 / 3: print("  cảnh báo: nhạc trên 180 BPM, style hit đổi hình quá 3 lần/giây; dùng beats 2")
    return sh


def cmd_nhip(a):
    bpm, b, on, r = detect_beats(a.music, a.music_in)
    print(f"{bpm:.1f} BPM, một phách {60 / bpm:.3f}s, {len(b)} phách, phách đầu {b[0]:.2f}s")
    print("8 phách đầu:", ", ".join(f"{x:.2f}" for x in b[:8]))
    import subprocess
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a.music_in), "-t", "180", "-i", a.music, "-ac", "1", "-ar", "8000",
                                      "-f", "s16le", "-"], capture_output=True).stdout, "<i2").astype(float)
    e = np.array([np.sqrt(np.mean(x[int(p * 8000):int(q * 8000)] ** 2) + 1) for p, q in zip(b, b[1:])])
    jump = [(20 * math.log10(e[i:i + 4].mean() / e[i - 4:i].mean()), i) for i in range(4, len(e) - 3)]
    pick = []
    for g, i in sorted(jump, reverse=True):
        if g > 2 and all(abs(i - j) >= 8 for _, j in pick) and len(pick) < 3: pick.append((g, i))
    for g, i in sorted(pick, key=lambda v: v[1]): print(f"bùng lên ở {b[i]:.2f}s (phách {i}, to thêm {g:.0f} dB): đặt chỗ hết slow ở đây")
    if not pick: print("không thấy chỗ bùng rõ; nghe và tự chọn")


def cmd_plan(a):
    s, here, cuts = read(a.spec)
    step, off = grid_of(s, here)
    for i, c in enumerate(cuts, 1):
        t0 = 0 if c["b0"] == 0 else off + c["b0"] * step
        print(f"{i:>3}  {t0:6.2f} - {off + (c['b0'] + c['n']) * step:6.2f}s  {c['n']:>2} phách  {c['style']:<5} {Path(c['src']).name}"
              + ("  + nhân vật trượt vào" if c.get("subject") else ""))


def cmd_cut(a):
    """GrabCut: đủ cho ảnh nền gọn; nền rối thì tách trong CapCut/ Canva/ Photoshop."""
    im = Clip(a.image, *(Image.open(a.image).size), 30).at(0)
    h, w = im.shape[:2]
    k = min(1, 900 / max(h, w))
    sm = cv2.resize(im[..., 2::-1].copy(), None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    x0, y0, x1, y1 = (float(v) for v in a.box.split(","))
    hh, ww = sm.shape[:2]
    m = np.zeros((hh, ww), np.uint8)
    X, Y = max(1, int(x0 * ww)), max(1, int(y0 * hh))
    r = (X, Y, min(ww, round(x1 * ww)) - X, min(hh, round(y1 * hh)) - Y)  # chủ thể chạm mép ảnh thì hộp phải chạm mép
    cv2.grabCut(sm, m, r, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_RECT)
    al = np.where((m == 1) | (m == 3), 255, 0).astype(np.uint8)
    cnt, lab, stat, _ = cv2.connectedComponentsWithStats(al)
    if cnt < 2: die("không tách được gì, đổi --box cho ôm sát chủ thể")
    area = stat[1:, 4]
    al = np.where(np.isin(lab, 1 + np.flatnonzero(area > area.max() * 0.08)), 255, 0).astype(np.uint8)
    al = cv2.GaussianBlur(cv2.resize(cv2.erode(al, np.ones((3, 3), np.uint8)), (w, h), interpolation=cv2.INTER_LINEAR), (0, 0), 1.5)
    out = im.copy()
    out[..., 3] = al
    out[..., :3] = im[..., :3]
    Image.fromarray(out).save(a.out)
    print(f"Xong: {a.out} - mở ra xem mép tóc, tay trước khi dùng")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q = p.add_subparsers(dest="cmd", required=True)
    x = q.add_parser("nhip"); x.add_argument("music"); x.add_argument("--music-in", type=float, default=0); x.set_defaults(f=cmd_nhip)
    x = q.add_parser("ke-hoach"); x.add_argument("spec"); x.set_defaults(f=cmd_plan)
    x = q.add_parser("tach"); x.add_argument("image"); x.add_argument("--out", required=True); x.add_argument("--box", default="0.1,0.1,0.9,1"); x.set_defaults(f=cmd_cut)
    x = q.add_parser("dung"); x.add_argument("spec"); common(x)
    x.add_argument("--slide", type=float, default=0.33, help="giây nhân vật trượt vào")
    x.add_argument("--blur", type=int, default=4, help="số khung con nhoè chuyển động, 1 = tắt")
    x.set_defaults(f=lambda a: deliver(build(a, *read(a.spec)), a))
    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
