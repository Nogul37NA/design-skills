#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""soundkit - âm thanh cho video: phách nhạc, cắt nhạc vừa thời lượng, hiệu ứng tiếng, trộn theo bảng cue.

Lệnh:
  beats  dò nhịp độ (BPM) và vị trí phách, ô nhịp -> JSON, nhãn Audacity, EDL marker
  fit    rút ngắn hoặc kéo dài bản nhạc cho vừa thời lượng, nối ở đầu ô nhịp, giữ mở đầu và kết
  sfx    tạo hiệu ứng tiếng cơ bản bằng tổng hợp (whoosh, riser, impact, pop, click, ding, beep, roomtone)
  cue    trộn theo bảng cue JSON (lời/ nhạc/ hiệu ứng theo mốc thời gian, tự hạ nhạc khi có lời) + xuất stem
  list   liệt kê hiệu ứng có sẵn

Cần: Python 3.8+ (thư viện chuẩn), ffmpeg + ffprobe.
"""
import argparse
import array
import json
import math
import os
import re
import shutil
import subprocess
import sys

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

SR = 11025
HOP = 256


def die(msg):
    print("LỖI: " + msg, file=sys.stderr)
    sys.exit(2)


def need():
    for t in ("ffmpeg", "ffprobe"):
        if not shutil.which(t):
            die("Không thấy %s trong PATH - cài ffmpeg trước." % t)


def run(cmd, binary=False):
    r = subprocess.run(cmd, capture_output=True)
    return r.returncode, (r.stdout if binary else r.stdout.decode("utf-8", "replace")), r.stderr.decode("utf-8", "replace")


def duration(path):
    if not os.path.isfile(path):
        die("Không thấy tệp: " + path)
    code, out, err = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", path])
    try:
        return float(out.strip())
    except ValueError:
        die("Không đọc được thời lượng của %s" % path)


def tc(t):
    return "%d:%05.2f" % (int(t // 60), t % 60)


def loudness(path):
    code, out, err = run(["ffmpeg", "-v", "info", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"])
    tail = err[err.rfind("Summary:"):] if "Summary:" in err else ""
    i = re.search(r"I:\s+(-?[\d.]+) LUFS", tail)
    p = re.search(r"Peak:\s+(-?[\d.]+|-inf) dBFS", tail)
    return (float(i.group(1)) if i else None, float(p.group(1)) if p and p.group(1) != "-inf" else None)


# ---------------- beats ----------------

def envelope(path):
    code, raw, err = run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", str(SR), "-af", "highpass=f=40", "-f", "s16le", "-"], binary=True)
    if code != 0 or len(raw) < SR * 2:
        die("Không giải mã được âm thanh (hoặc ngắn hơn 1 giây): " + err[:200])
    a = array.array("h")
    a.frombytes(raw[:len(raw) // 2 * 2])
    if sys.byteorder == "big":
        a.byteswap()
    n = len(a) // HOP
    env = [0.0] * n
    for i in range(n):
        seg = a[i * HOP:(i + 1) * HOP]
        env[i] = math.log1p(sum(map(abs, seg)) / HOP)
    return env, len(a) / SR


def analyze_beats(path, bpm_min=70, bpm_max=180, bpm_hint=None):
    env, dur = envelope(path)
    n = len(env)
    fps = SR / HOP
    # thông lượng năng lượng: phần tăng lên so với trung bình cục bộ
    flux = [0.0] * n
    for i in range(1, n):
        d = env[i] - env[i - 1]
        flux[i] = d if d > 0 else 0.0
    mean = sum(flux) / n
    if mean <= 1e-9:
        die("Âm thanh gần như im lặng - không dò được phách")
    flux = [f / mean for f in flux]
    if bpm_hint:
        bpm_min, bpm_max = bpm_hint * 0.94, bpm_hint * 1.06
    lag_min, lag_max = int(fps * 60 / bpm_max), int(fps * 60 / bpm_min) + 1
    best, scores = None, {}
    m = n - lag_max * 4
    if m < fps * 3:
        die("Bản nhạc quá ngắn để dò nhịp (cần ≥ ~8 giây)")
    for lag in range(lag_min, lag_max + 1):
        s = 0.0
        for k in (1, 2, 4):
            L = lag * k
            s += sum(flux[i] * flux[i + L] for i in range(0, m, 2)) / k
        bpm = 60 * fps / lag
        s *= math.exp(-0.5 * (math.log2(bpm / 118.0) / 0.9) ** 2)   # ưu tiên nhẹ vùng 90-150
        scores[lag] = s
        if best is None or s > scores[best]:
            best = lag
    # tinh chỉnh chu kỳ (số thực) quanh giá trị tốt nhất bằng cách thử lưới phách
    def grid_score(period, phase):
        s, t, c = 0.0, phase, 0
        while t < n - 1:
            j = int(t)
            s += max(flux[max(0, j - 1):j + 2])
            c += 1
            t += period
        return s / max(c, 1)
    bp, bph, bs = float(best), 0.0, -1.0
    for dp in [x / 20.0 for x in range(-12, 13)]:
        period = best + dp
        for ph in range(0, int(period)):
            sc = grid_score(period, ph)
            if sc > bs:
                bs, bp, bph = sc, period, float(ph)
    beats = []
    t = bph
    while t < n:
        beats.append(t / fps)
        t += bp
    bpm = 60 * fps / bp
    vals = sorted(scores.values())
    conf = scores[best] / (vals[len(vals) // 2] + 1e-9)
    # phách mạnh đầu ô: trong 4 pha, pha nào có năng lượng tần thấp/ tổng lớn nhất
    def beat_energy(k):
        j = int(beats[k] * fps)
        return sum(env[max(0, j - 1):j + 3])
    sums = [sum(beat_energy(k) for k in range(ph, len(beats), 4)) / max(1, len(range(ph, len(beats), 4))) for ph in range(4)]
    down = sums.index(max(sums))
    if sums[down] < sums[0] * 1.03:
        down = 0
    # đoạn theo năng lượng (mỗi ô nhịp)
    bars = [beats[k] for k in range(down, len(beats), 4)]
    bar_en = []
    for a, b in zip(bars, bars[1:] + [dur]):
        i0, i1 = int(a * fps), max(int(a * fps) + 1, min(n, int(b * fps)))
        bar_en.append(sum(env[i0:i1]) / (i1 - i0))
    return {"bpm": round(bpm, 2), "confidence": round(conf, 2), "duration": round(dur, 3), "beats": [round(b, 3) for b in beats],
            "downbeat_index": down, "bars": [round(b, 3) for b in bars], "bar_energy": [round(e, 3) for e in bar_en]}


def frames_tc(t, fps):
    f = int(round(t * fps))
    base = int(round(fps))
    return "%02d:%02d:%02d:%02d" % (f // (base * 3600), f // (base * 60) % 60, f // base % 60, f % base)


def cmd_beats(args):
    need()
    r = analyze_beats(args.input, args.bpm_min, args.bpm_max, args.bpm)
    print("%s: %.1fs | nhịp độ ~%.1f BPM | %d phách, %d ô (giả định nhịp 4/4) | độ tin %.1f" % (
        os.path.basename(args.input), r["duration"], r["bpm"], len(r["beats"]), len(r["bars"]), r["confidence"]))
    if r["confidence"] < 1.6:
        print("[CẢNH] phách không rõ (nhạc không trống, rubato, hoặc đổi nhịp độ) - kết quả kém tin cậy; thử --bpm nếu biết nhịp độ")
    print("[GHI ] có thể lệch gấp đôi/ một nửa (%.0f hoặc %.0f BPM) - nghe lại với tiếng gõ nhịp; phách mạnh đầu ô là phỏng đoán" % (r["bpm"] * 2, r["bpm"] / 2))
    en = r["bar_energy"]
    if en:
        lo, hi = min(en), max(en)
        marks = []
        for k in range(1, len(en)):
            if hi - lo > 0.3 and abs(en[k] - en[k - 1]) > (hi - lo) * 0.35:
                marks.append((r["bars"][k], "mạnh lên" if en[k] > en[k - 1] else "lắng xuống"))
        r["changes"] = [{"t": t, "kind": k} for t, k in marks]
        if marks:
            print("Điểm đổi năng lượng (chỗ hợp để đổi cảnh lớn): " + ", ".join("%s %s" % (tc(t), k) for t, k in marks[:12]))
    print("Đầu ô nhịp: " + "  ".join(tc(b) for b in r["bars"][:16]) + (" …" if len(r["bars"]) > 16 else ""))
    if args.json:
        json.dump(r, open(args.json, "w", encoding="utf-8"), indent=1)
        print("JSON -> " + args.json)
    if args.labels:
        with open(args.labels, "w", encoding="utf-8") as fh:
            for k, b in enumerate(r["beats"]):
                pos = (k - r["downbeat_index"]) % 4
                fh.write("%.3f\t%.3f\t%s\n" % (b, b, "Ô %d" % ((k - r["downbeat_index"]) // 4 + 1) if pos == 0 else str(pos + 1)))
        print("Nhãn Audacity -> " + args.labels)
    if args.edl:
        with open(args.edl, "w", encoding="utf-8") as fh:
            fh.write("TITLE: Beat markers\nFCM: NON-DROP FRAME\n\n")
            for k, b in enumerate(r["bars"], 1):
                a = frames_tc(b + 3600, args.fps)
                e = frames_tc(b + 3600 + 1.0 / args.fps, args.fps)
                fh.write("%03d  001      V     C        %s %s %s %s  \n |C:ResolveColorBlue |M:O %d |D:1\n\n" % (k, a, e, a, e, k))
        print("EDL marker (đầu ô, timeline bắt đầu 01:00:00:00, %g fps) -> %s" % (args.fps, args.edl))


# ---------------- fit ----------------

def cmd_fit(args):
    need()
    r = analyze_beats(args.input, args.bpm_min, args.bpm_max, args.bpm)
    D, target, xf = r["duration"], args.to, args.crossfade
    bars = r["bars"]
    en = r["bar_energy"]
    if len(bars) < 6:
        die("Không đủ ô nhịp để nối (bản nhạc quá ngắn hoặc không dò được phách)")
    out = args.out
    segs = None
    if target < D - 0.5:
        # giữ [0, bars[i]] + [bars[j], D]; chọn i < j sao cho tổng gần target, hai ô ở chỗ nối giống năng lượng
        best = None
        for i in range(2, len(bars) - 2):
            for j in range(i + 1, len(bars)):
                total = bars[i] + (D - bars[j]) - xf
                err = abs(total - target)
                if total > target + 0.05 and not args.allow_longer:
                    continue
                sim = abs(en[i - 1] - en[j - 1]) if j - 1 < len(en) else 1.0
                tail_ok = 0 if (D - bars[j]) >= min(4.0, target * 0.2) else 2.0
                score = err * 1.0 + sim * 1.5 + tail_ok
                if best is None or score < best[0]:
                    best = (score, i, j, total)
        if best is None:
            die("Không tìm được chỗ nối cho thời lượng %.1fs - thử --allow-longer hoặc thời lượng khác" % target)
        _, i, j, total = best
        segs = [(0.0, bars[i] + xf / 2), (bars[j] - xf / 2, D)]
        desc = "giữ 0-%s, bỏ %s-%s (%d ô), nối vào %s" % (tc(bars[i]), tc(bars[i]), tc(bars[j]), j - i, tc(bars[j]))
    elif target > D + 0.5:
        # lặp đoạn giữa [a, b] k lần
        q = len(bars) // 4
        a_i, b_i = max(1, q), min(len(bars) - 2, len(bars) - q)
        loop_len = bars[b_i] - bars[a_i]
        if loop_len < 2:
            die("Đoạn giữa quá ngắn để lặp")
        k = (target - D) / (loop_len - xf)
        k = max(1, int(math.ceil(k)) if args.allow_longer else int(round(k)))
        segs = [(0.0, bars[b_i] + xf / 2)] + [(bars[a_i] - xf / 2, bars[b_i] + xf / 2)] * (k - 1) + [(bars[a_i] - xf / 2, D)]
        total = D + k * (loop_len - xf)
        desc = "lặp đoạn %s-%s thêm %d lần" % (tc(bars[a_i]), tc(bars[b_i]), k)
    else:
        segs = [(0.0, D)]
        total = D
        desc = "đã gần đúng thời lượng - chỉ cắt/ mờ dần cuối"
    parts, labels = [], []
    for n, (a, b) in enumerate(segs):
        parts.append("[0:a]atrim=start=%.3f:end=%.3f,asetpts=PTS-STARTPTS[s%d]" % (max(0, a), b, n))
        labels.append("[s%d]" % n)
    cur = labels[0]
    for n in range(1, len(labels)):
        parts.append("%s%sacrossfade=d=%.3f:c1=qsin:c2=qsin[x%d]" % (cur, labels[n], xf, n))
        cur = "[x%d]" % n
    final = "atrim=end=%.3f" % target if total > target else "anull"
    fade = min(args.fade_out, target / 4)
    need_fade = total > target + 0.05 or args.force_fade
    parts.append("%s%s%s[out]" % (cur, final, (",afade=t=out:st=%.3f:d=%.3f" % (target - fade, fade)) if need_fade else ""))
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", args.input, "-filter_complex", ";".join(parts), "-map", "[out]"]
    if out.lower().endswith(".mp3"):
        cmd += ["-c:a", "libmp3lame", "-b:a", "256k"]
    elif out.lower().endswith((".m4a", ".aac")):
        cmd += ["-c:a", "aac", "-b:a", "256k"]
    cmd.append(out)
    code, _, err = run(cmd)
    if code != 0:
        die("ffmpeg lỗi: " + err[-400:])
    od = duration(out)
    print("%s (%.1fs, ~%.0f BPM) -> %s (%.1fs, mục tiêu %.1fs)" % (os.path.basename(args.input), D, r["bpm"], out, od, target))
    if abs(od - target) > 0.5:
        print("[CẢNH] lệch %+.1fs so với đích: chỉ nối được ở đầu ô nhịp (mỗi ô ~%.1fs) - đổi --to, hoặc --allow-longer để cắt + mờ dần đúng đích" % (od - target, 240.0 / r["bpm"]))
    print("Cách làm: %s; nối chồng %.2fs%s" % (desc, xf, "; mờ dần %.1fs cuối" % fade if need_fade else "; giữ kết gốc của bản nhạc"))
    print("NGHE LẠI chỗ nối: nối đúng đầu ô nhưng giai điệu, hợp âm, lời hát có thể không khớp - đổi --to vài giây hoặc tự chọn điểm nếu nghe gợn.")
    if r["confidence"] < 1.6:
        print("[CẢNH] phách không rõ ở bản nhạc này - chỗ nối có thể lệch nhịp")


# ---------------- sfx ----------------

SFX = {
    "whoosh": ("vệt gió lướt qua - cho chữ/ hình trượt vào, chuyển cảnh", 0.6,
               "anoisesrc=c=pink:d={d}:a=0.9:r=48000,highpass=f=350,lowpass=f=7000,flanger=delay=4:depth=6:speed=2:width=80,volume='pow(sin(PI*t/{d}),2)':eval=frame"),
    "riser": ("dâng dần lên - dẫn vào khoảnh khắc lộ diện, cuối là impact", 2.0,
              "aevalsrc='0.35*sin(2*PI*(180*t+(1600/(2*{d}))*t*t))*pow(t/{d},2)+0.5*(random(0)*2-1)*pow(t/{d},3)':d={d}:s=48000,highpass=f=200"),
    "impact": ("cú đập trầm - nhấn tiêu đề, lộ sản phẩm, cắt mạnh", 1.2,
               "aevalsrc='0.95*sin(2*PI*(48+70*exp(-20*t))*t)*exp(-4.5*t)+0.45*(random(0)*2-1)*exp(-35*t)':d={d}:s=48000,lowpass=f=5000"),
    "pop": ("tiếng bật nhỏ - biểu tượng, thẻ chữ, nút bấm hiện ra", 0.12,
            "aevalsrc='0.8*sin(2*PI*(1100-3500*t)*t)*exp(-38*t)':d={d}:s=48000"),
    "click": ("tiếng tách khô - gõ, chọn, đếm", 0.04,
              "aevalsrc='0.9*(random(0)*2-1)*exp(-320*t)':d={d}:s=48000,highpass=f=1500"),
    "ding": ("chuông trong - đúng, hoàn thành, thông báo", 1.0,
             "aevalsrc='0.5*sin(2*PI*1318.5*t)*exp(-5*t)+0.25*sin(2*PI*2637*t)*exp(-8*t)+0.12*sin(2*PI*3955*t)*exp(-12*t)':d={d}:s=48000"),
    "beep": ("bíp đơn - che từ, đếm ngược, cảnh báo", 0.25,
             "sine=f=1000:d={d}:r=48000,volume=0.5,afade=t=in:d=0.005,afade=t=out:st={e}:d=0.01"),
    "swell": ("nền dày lên rồi tắt - chuyển đoạn chậm, cảm xúc", 3.0,
              "aevalsrc='(0.22*sin(2*PI*110*t)+0.18*sin(2*PI*164.8*t)+0.14*sin(2*PI*220.3*t)+0.1*sin(2*PI*329.6*t))*pow(sin(PI*t/{d}),2)':d={d}:s=48000,lowpass=f=2500,aecho=0.6:0.5:120:0.35"),
    "roomtone": ("nền phòng rất nhỏ - lấp khoảng lặng chết giữa các câu thoại", 10.0,
                 "anoisesrc=c=brown:d={d}:a=0.035:r=48000,lowpass=f=900,highpass=f=60,afade=t=in:d=0.3,afade=t=out:st={e}:d=0.3"),
}


def cmd_music(args):
    """Nhạc nền tổng hợp hai đoạn: 'thưa' (bass + tiếng tích lệch phách, không trống) rồi 'có trống' (kick, hat, clap, hợp âm, rải)."""
    try:
        import numpy as np
    except ImportError:
        die("Lệnh music cần numpy: pip install numpy")
    import wave
    SR, DUR, BEAT = 48000, float(args.dur), 60.0 / args.bpm
    if DUR < 4 or DUR > 180:
        die("--dur nên trong khoảng 4-180 giây")
    sw = DUR if args.switch is None else max(0.0, min(DUR, args.switch))
    sw = round(sw / BEAT) * BEAT                                   # mốc chuyển đoạn rơi đúng phách
    n = int(SR * DUR)
    L, Rr = np.zeros(n), np.zeros(n)
    rng = np.random.default_rng(args.seed)

    def put(start, sig, gl=1.0, gr=1.0):
        i = int(start * SR)
        if i >= n or i < 0:
            return
        sig = sig[:n - i]
        L[i:i + len(sig)] += sig * gl
        Rr[i:i + len(sig)] += sig * gr

    def env(length, decay):
        x = np.arange(int(length * SR)) / SR
        return x, np.exp(-x * decay)

    def pluck(freq, length=0.45, decay=7.0, bright=0.35):
        x, e = env(length, decay)
        s = np.sin(2 * np.pi * freq * x) + bright * np.sin(4 * np.pi * freq * x) * np.exp(-x * 12) + 0.15 * np.sin(6 * np.pi * freq * x) * np.exp(-x * 18)
        return s * e * np.minimum(1, x / 0.004)

    def kick():
        x, e = env(0.28, 14)
        return np.sin(2 * np.pi * (48 * x + 70 * (1 - np.exp(-x * 30)) / 30)) * e

    def hat(decay=70, length=0.06):
        x, e = env(length, decay)
        return np.diff(rng.standard_normal(len(x)), prepend=0) * e * 0.5

    def clap():
        x, e = env(0.16, 28)
        return np.convolve(rng.standard_normal(len(x)) * e, np.ones(6) / 6, mode="same") * 1.2

    tr = 2 ** (args.transpose / 12.0)
    N = {"F2": 87.31, "G2": 98.0, "A2": 110.0, "C3": 130.81, "B3": 246.94, "C4": 261.63, "D4": 293.66, "E4": 329.63, "F4": 349.23,
         "G4": 392.0, "A4": 440.0, "B4": 493.88, "C5": 523.25, "D5": 587.33, "E5": 659.25, "G5": 783.99}
    N = {k2: v * tr for k2, v in N.items()}
    # đoạn thưa: thứ, chờ đợi
    barsA = ["A2", "A2", "F2", "G2"]
    nA = int(round(sw / BEAT))
    for b in range(nA):
        ts = b * BEAT
        root = N[barsA[(b // 4) % 4]]
        if b % 2 == 0:
            put(ts, pluck(root, 0.5, 6, 0.5) * 0.42)
        put(ts + BEAT / 2, hat(90, 0.04) * (0.20 if b % 4 != 3 else 0.32), 0.9, 0.7)
        if b % 4 == 2:
            put(ts + BEAT * 0.75, pluck(root * 4 * (1.189 if (b // 4) % 2 else 1.0), 0.35, 9, 0.2) * 0.13, 0.5, 1.0)
    # đoạn có trống: trưởng, đi tới
    prog = [("C3", ["C4", "E4", "G4"]), ("G2", ["B3", "D4", "G4"]), ("A2", ["C4", "E4", "A4"]), ("F2", ["C4", "F4", "A4"])]
    arp = ["C5", "E5", "G5", "E5", "D5", "G5", "B4", "D5", "C5", "E5", "A4", "C5", "A4", "C5", "F4", "A4"]
    nB = int((DUR - sw) / BEAT + 1e-6)
    end_hit = None
    if nB >= 4:
        end_hit = sw + (nB - max(2, int(round(1.0 / BEAT)))) * BEAT   # cú kết cách cuối khoảng 1 giây, trên phách
    for b in range(nB):
        ts = sw + b * BEAT
        if end_hit is not None and ts >= end_hit - 1e-6:
            break
        root, chord = prog[(b // 4) % 4]
        put(ts, kick() * 0.85)
        put(ts, hat() * 0.18, 0.7, 1.0)
        put(ts + BEAT / 2, hat() * 0.30, 0.7, 1.0)
        if b % 2 == 1:
            put(ts, clap() * 0.32, 1.0, 0.9)
        bs = pluck(N[root], 0.42, 8, 0.6) * 0.5
        put(ts, bs)
        put(ts + BEAT / 2, bs * 0.6)
        if b % 2 == 0:
            for j, nm in enumerate(chord):
                put(ts, pluck(N[nm], 0.6, 6, 0.3) * 0.16, 1.0 - 0.2 * j, 0.6 + 0.2 * j)
        put(ts + BEAT / 2 * (b % 2), pluck(N[arp[b % len(arp)]], 0.3, 10, 0.25) * 0.17, 0.7, 1.0)
    if end_hit is not None:
        for nm in ["C3", "C4", "E4", "G4", "C5"]:
            put(end_hit, pluck(N[nm], 1.0, 3.2, 0.3) * 0.2)
        put(end_hit, kick() * 0.9)
    mix = np.stack([L, Rr], axis=1)
    fade = np.ones(n)
    fi, fo = int(0.02 * SR), int(0.25 * SR)
    fade[:fi] = np.linspace(0, 1, fi)
    fade[-fo:] = np.linspace(1, 0, fo)
    mix *= fade[:, None]
    mix = np.tanh(mix * 1.1) / np.tanh(1.1)
    peak = float(np.abs(mix).max()) or 1.0
    mix *= (10 ** (args.gain / 20.0)) / peak
    with wave.open(args.out, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((mix * 32767).astype("<i2").tobytes())
    print("Nhạc -> %s  (%.1fs, %d BPM, một phách %.3fs, một ô %.2fs, đỉnh %.0f dBFS)" % (args.out, DUR, args.bpm, BEAT, BEAT * 4, args.gain))
    if nA and nB:
        print("  0:00.00-%s đoạn thưa (không trống) | %s-hết đoạn có trống%s" % (tc(sw), tc(sw), (", cú kết ở %s" % tc(end_hit)) if end_hit is not None else ""))
    print("  Đặt mốc cắt cảnh trên bội số của %.3fs (phách) - tốt nhất là %.2fs (đầu ô) - để hình rơi đúng nhịp." % (BEAT, BEAT * 4))
    print("Nhạc tổng hợp bằng công thức: không vướng bản quyền nhưng nghe đơn giản - dùng cho bản nháp/ demo; bản phát hành nên thay nhạc có giấy phép.")


def cmd_list(args):
    for k, (desc, d, _) in SFX.items():
        print("%-9s %.2fs  %s" % (k, d, desc))


def cmd_sfx(args):
    need()
    names = list(SFX) if args.name == "all" else [args.name]
    if args.name != "all" and args.name not in SFX:
        die("Không có hiệu ứng '%s'. Có: %s, all" % (args.name, ", ".join(SFX)))
    many = len(names) > 1
    if many:
        os.makedirs(args.out, exist_ok=True)
    for nm in names:
        desc, d0, graph = SFX[nm]
        d = args.dur if (args.dur and not many) else d0
        g = graph.replace("{d}", "%.3f" % d).replace("{e}", "%.3f" % max(0.0, d - (0.3 if nm == "roomtone" else 0.01)))
        dst = os.path.join(args.out, nm + ".wav") if many else args.out
        tail = "" if nm in ("roomtone",) else ",afade=t=out:st=%.3f:d=%.3f" % (d * 0.9, d * 0.1)
        tmp = dst + ".tmp.wav"
        code, _, err = run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", g + tail, "-ac", "2", "-ar", "48000", "-c:a", "pcm_f32le", tmp])
        if code != 0:
            die("Không tạo được %s: %s" % (nm, err[-300:]))
        code, _, err = run(["ffmpeg", "-v", "info", "-i", tmp, "-af", "volumedetect", "-f", "null", "-"])
        m = re.search(r"max_volume: (-?[\d.]+) dB", err)
        want = -36.0 if nm == "roomtone" else args.gain     # nền phòng phải rất nhỏ
        adj = (want - float(m.group(1))) if m else 0.0
        code, _, err = run(["ffmpeg", "-y", "-v", "error", "-i", tmp, "-af", "volume=%.2fdB" % adj, "-c:a", "pcm_s24le", dst])
        os.remove(tmp)
        if code != 0:
            die("Không tạo được %s: %s" % (nm, err[-300:]))
        _, pk = loudness(dst)
        print("%-9s %.2fs  đỉnh %s dBFS -> %s" % (nm, d, ("%.1f" % pk) if pk is not None else "?", dst))
    print("Hiệu ứng tổng hợp, không vướng bản quyền, chất lượng mức phác thảo/ video mạng xã hội - phim, quảng cáo nên dùng thư viện thu thật.")


# ---------------- cue ----------------

BUSES = ("dialogue", "music", "sfx", "ambience")


def cmd_cue(args):
    need()
    try:
        d = json.load(open(args.cues, encoding="utf-8"))
    except Exception as e:
        die("Không đọc được bảng cue: %s" % e)
    base = os.path.dirname(os.path.abspath(args.cues))
    total = float(d.get("duration", 0) or 0)
    cues = d.get("cues") or []
    if not cues:
        die("Bảng cue chưa có 'cues'")
    issues, items = [], []
    for n, c in enumerate(cues, 1):
        f = c.get("file", "")
        path = f if os.path.isabs(f) else os.path.join(base, f)
        bus = c.get("bus", "sfx")
        if bus not in BUSES:
            die("cue %d: bus phải là %s" % (n, "/".join(BUSES)))
        if not os.path.isfile(path):
            issues.append(("LỖI", "cue %d: không thấy tệp %s" % (n, f)))
            continue
        src = duration(path)
        at = float(c.get("at", 0))
        ts = float(c.get("trim_start", 0))
        dur = float(c["dur"]) if c.get("dur") else src - ts
        if c.get("loop") and total:
            dur = float(c["dur"]) if c.get("dur") else total - at
        elif dur > src - ts + 0.01:
            issues.append(("CẢNH", "cue %d (%s): 'dur' %.1fs dài hơn tệp (%.1fs) - thêm \"loop\": true nếu muốn lặp" % (n, f, dur, src - ts)))
            dur = src - ts
        if total and at + dur > total + 0.05:
            issues.append(("CẢNH", "cue %d (%s): kết thúc ở %.1fs, vượt thời lượng %.1fs - sẽ bị cắt" % (n, f, at + dur, total)))
            dur = max(0.05, total - at)
        if total and at >= total:
            issues.append(("LỖI", "cue %d (%s): bắt đầu ở %.1fs, sau khi video kết thúc" % (n, f, at)))
            continue
        items.append({"n": n, "path": path, "bus": bus, "at": at, "ts": ts, "dur": dur, "gain": float(c.get("gain_db", 0)),
                      "fi": float(c.get("fade_in", 0.01)), "fo": float(c.get("fade_out", 0.03 if bus == "sfx" else 0.3)),
                      "loop": bool(c.get("loop")), "name": c.get("name") or os.path.basename(f)})
    if not total:
        total = max(i["at"] + i["dur"] for i in items) if items else 0
    sfx = sorted((i for i in items if i["bus"] == "sfx"), key=lambda i: i["at"])
    for a, b in zip(sfx, sfx[1:]):
        if b["at"] - a["at"] < 0.08:
            issues.append(("GHI", "hiệu ứng “%s” và “%s” gần như trùng lúc (%s) - dễ thành cục âm, tách ra hoặc bỏ một" % (a["name"], b["name"], tc(a["at"]))))
    if not any(i["bus"] == "dialogue" for i in items) and d.get("duck", True) is not False:
        d["duck"] = False
    print("Bảng cue: %d mục, %.1fs" % (len(items), total))
    for i in sorted(items, key=lambda i: (BUSES.index(i["bus"]), i["at"])):
        print("  %-9s %s  %5.1fs  %+5.1f dB  %s%s" % (i["bus"], tc(i["at"]), i["dur"], i["gain"], i["name"], " (lặp)" if i["loop"] else ""))
    for lv, msg in issues:
        print("[%-4s] %s" % (lv, msg))
    if any(lv == "LỖI" for lv, _ in issues):
        sys.exit(1)
    if args.dry:
        print("Chạy thử: chưa xuất tệp.")
        return
    cmd = ["ffmpeg", "-y", "-v", "error"]
    parts = []
    by_bus = {b: [] for b in BUSES}
    for k, i in enumerate(items):
        if i["loop"]:
            cmd += ["-stream_loop", "-1"]
        cmd += ["-i", i["path"]]
        fo_st = max(0.0, i["dur"] - i["fo"])
        parts.append("[%d:a]atrim=start=%.3f:duration=%.3f,asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,volume=%.2fdB,afade=t=in:d=%.3f,afade=t=out:st=%.3f:d=%.3f,adelay=%d:all=1[c%d]" % (
            k, i["ts"], i["dur"], i["gain"], max(i["fi"], 0.001), fo_st, max(i["fo"], 0.001), int(round(i["at"] * 1000)), k))
        by_bus[i["bus"]].append("[c%d]" % k)
    used = [b for b in BUSES if by_bus[b]]
    for b in used:
        ins = by_bus[b]
        if len(ins) == 1:
            parts.append("%sapad,atrim=duration=%.3f[%s]" % (ins[0], total, b))
        else:
            parts.append("%samix=inputs=%d:normalize=0:dropout_transition=0,apad,atrim=duration=%.3f[%s]" % ("".join(ins), len(ins), total, b))
    duck = d.get("duck", True)
    ducked = None
    if duck is not False and "dialogue" in used and ("music" in used or "ambience" in used):
        # Hạ nhạc theo MỐC THỜI GIAN của các cue lời (không theo mức tín hiệu): đúng số dB, đoán trước được.
        opt = duck if isinstance(duck, dict) else {}
        amount = abs(float(opt.get("amount_db", 12)))
        att, rel = float(opt.get("attack", 0.25)), float(opt.get("release", 0.6))
        g = 10 ** (-amount / 20.0)
        wins = sorted((i["at"], i["at"] + i["dur"]) for i in items if i["bus"] == "dialogue")
        merged = []
        for a, b in wins:                      # gộp các câu cách nhau ít hơn thời gian nhả + vào
            if merged and a - merged[-1][1] < att + rel:
                merged[-1][1] = max(merged[-1][1], b)
            else:
                merged.append([a, b])
        ramps = ["clip((t-%.3f)/%.3f\\,0\\,1)*clip((%.3f-t)/%.3f\\,0\\,1)" % (a - att, att, b + rel, rel) for a, b in merged]
        env = ramps[0]
        for r_ in ramps[1:]:
            env = "max(%s\\,%s)" % (env, r_)
        targets = [b for b in ("music", "ambience") if b in used and b in opt.get("buses", ["music"])]
        for b in targets:
            parts.append("[%s]volume='1-%.4f*(%s)':eval=frame[%sd]" % (b, 1 - g, env, b))
        if targets:
            ducked = targets
            print("Hạ %s %.0f dB trong %d khoảng có lời (vào %.2fs, nhả %.2fs)" % (" + ".join(targets), amount, len(merged), att, rel))
    final = {}
    for b in used:
        if ducked and b in ducked:
            final[b] = "[%sd]" % b
        else:
            final[b] = "[%s]" % b
    stems = args.stems
    maps = []
    if stems:
        os.makedirs(stems, exist_ok=True)
        for b in used:
            parts.append("%sasplit=2[%s_m][%s_s]" % (final[b], b, b))
            final[b] = "[%s_m]" % b
    mix_in = "".join(final[b] for b in used)
    lim = "alimiter=limit=%.3f:level=disabled" % (10 ** (args.ceiling / 20.0))
    if len(used) == 1:
        parts.append("%s%s[mix]" % (mix_in, lim))
    else:
        parts.append("%samix=inputs=%d:normalize=0,%s[mix]" % (mix_in, len(used), lim))
    cmd += ["-filter_complex", ";".join(parts), "-map", "[mix]", "-c:a", "pcm_s24le", "-ar", "48000", args.out]
    if stems:
        for b in used:
            cmd += ["-map", "[%s_s]" % b, "-c:a", "pcm_s24le", "-ar", "48000", os.path.join(stems, "stem-%s.wav" % b)]
    code, _, err = run(cmd)
    if code != 0:
        die("ffmpeg lỗi: " + err[-600:])
    I, pk = loudness(args.out)
    if args.normalize and I is not None:
        # Bù gain về đúng mức đích rồi chặn đỉnh; chặn đỉnh làm tụt âm lượng nên lặp tối đa 3 lượt.
        gain, raw_i = 0.0, I
        tmp = args.out + ".norm.wav"
        for _ in range(3):
            gain += args.target - I
            code, _, err = run(["ffmpeg", "-y", "-v", "error", "-i", args.out, "-af", "volume=%.2fdB,%s" % (gain, lim), "-c:a", "pcm_s24le", "-ar", "48000", tmp])
            if code != 0:
                die("ffmpeg lỗi khi chuẩn hoá: " + err[-400:])
            I, pk = loudness(tmp)
            if I is None or abs(I - args.target) <= 0.3:
                break
        os.replace(tmp, args.out)
        print("Chuẩn hoá: %.1f -> %s LUFS (bù %+.1f dB, trần đỉnh %.1f dBFS). Stem giữ mức gốc, chưa bù." % (raw_i, ("%.1f" % I) if I is not None else "?", gain, args.ceiling))
        if gain > 6:
            print("[GHI ] bù hơn 6 dB: bộ chặn đỉnh làm việc nhiều, nghe lại các cú nhấn (impact, kick) xem có bị bẹt không")
    print("Bản trộn -> %s  (%.1fs, %s LUFS, đỉnh %s dBFS)%s" % (args.out, duration(args.out), ("%.1f" % I) if I is not None else "?", ("%.1f" % pk) if pk is not None else "?",
                                                              "; nhạc tự hạ khi có lời" if ducked else ""))
    if stems:
        for b in used:
            p = os.path.join(stems, "stem-%s.wav" % b)
            si, sp = loudness(p)
            print("  stem %-9s %s LUFS, đỉnh %s dBFS -> %s" % (b, ("%.1f" % si) if si is not None else "?", ("%.1f" % sp) if sp is not None else "?", p))
    if I is not None:
        t = args.target
        if abs(I - t) > 1.5:
            print("[CẢNH] âm lượng %.1f LUFS, mục tiêu %.0f LUFS - chỉnh gain_db các cue (lệch %+.1f dB) hoặc chạy lại với --normalize" % (I, t, t - I))
    if pk is not None and pk > args.ceiling + 0.3:
        print("[CẢNH] đỉnh %.1f dBFS vượt trần %.1f dBFS" % (pk, args.ceiling))


def main():
    ap = argparse.ArgumentParser(description="Âm thanh cho video: phách nhạc, cắt nhạc, hiệu ứng tiếng, trộn theo cue")
    sub = ap.add_subparsers(dest="cmd")

    def tempo_args(p):
        p.add_argument("--bpm", type=float, help="nhịp độ đã biết (thu hẹp vùng dò)")
        p.add_argument("--bpm-min", type=float, default=70)
        p.add_argument("--bpm-max", type=float, default=180)
    p = sub.add_parser("beats", help="dò nhịp độ và phách")
    p.add_argument("input")
    tempo_args(p)
    p.add_argument("--json")
    p.add_argument("--labels", help="tệp nhãn Audacity (.txt)")
    p.add_argument("--edl", help="EDL marker đầu ô nhịp")
    p.add_argument("--fps", type=float, default=30)
    p.set_defaults(fn=cmd_beats)
    p = sub.add_parser("fit", help="cắt/ kéo nhạc vừa thời lượng")
    p.add_argument("input")
    p.add_argument("--to", type=float, required=True, help="thời lượng đích (giây)")
    p.add_argument("--out", required=True)
    p.add_argument("--crossfade", type=float, default=0.12)
    p.add_argument("--fade-out", type=float, default=2.0)
    p.add_argument("--force-fade", action="store_true", help="luôn mờ dần ở cuối")
    p.add_argument("--allow-longer", action="store_true", help="cho phép dài hơn đích rồi cắt + mờ dần")
    tempo_args(p)
    p.set_defaults(fn=cmd_fit)
    p = sub.add_parser("sfx", help="tạo hiệu ứng tiếng")
    p.add_argument("name", help="tên hiệu ứng hoặc all")
    p.add_argument("--out", required=True, help="tệp .wav (hoặc thư mục khi all)")
    p.add_argument("--dur", type=float)
    p.add_argument("--gain", type=float, default=-3.0, help="đỉnh đích dBFS (mặc định -3)")
    p.set_defaults(fn=cmd_sfx)
    p = sub.add_parser("music", help="tạo nhạc nền tổng hợp (cần numpy)")
    p.add_argument("--out", required=True, help="tệp .wav")
    p.add_argument("--dur", type=float, required=True, help="thời lượng giây")
    p.add_argument("--bpm", type=int, default=120)
    p.add_argument("--switch", type=float, help="giây chuyển từ đoạn thưa sang đoạn có trống (bỏ trống = thưa cả bài; 0 = có trống cả bài)")
    p.add_argument("--transpose", type=int, default=0, help="dịch giọng theo nửa cung")
    p.add_argument("--gain", type=float, default=-3.0, help="đỉnh đích dBFS (mặc định -3)")
    p.add_argument("--seed", type=int, default=7)
    p.set_defaults(fn=cmd_music)
    p = sub.add_parser("list", help="liệt kê hiệu ứng")
    p.set_defaults(fn=cmd_list)
    p = sub.add_parser("cue", help="trộn theo bảng cue")
    p.add_argument("cues")
    p.add_argument("--out", default="mix.wav")
    p.add_argument("--stems", help="thư mục xuất stem từng nhóm")
    p.add_argument("--dry", action="store_true", help="chỉ soát bảng cue")
    p.add_argument("--target", type=float, default=-14.0, help="LUFS mục tiêu để so (mặc định -14)")
    p.add_argument("--ceiling", type=float, default=-1.0, help="trần đỉnh dBFS (mặc định -1)")
    p.add_argument("--normalize", action="store_true", help="bù gain bản trộn về đúng --target, có chặn đỉnh ở --ceiling")
    p.set_defaults(fn=cmd_cue)
    args = ap.parse_args()
    if not args.cmd:
        ap.print_help()
        sys.exit(2)
    args.fn(args)


if __name__ == "__main__":
    main()
