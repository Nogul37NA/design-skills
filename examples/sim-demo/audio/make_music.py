#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Nhạc nền 21 giây cho bản demo, tổng hợp bằng numpy (không dùng mẫu âm thanh của ai).
Phần A (0-9,5 s, La thứ, thưa, không trống) cho đoạn "vấn đề"; phần B (9,5-21 s, Đô trưởng, có trống) cho đoạn "giải pháp".
Chạy: py make_music.py nhac.wav
"""
import sys
import wave
import numpy as np

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

SR, DUR, BEAT = 48000, 21.0, 0.5          # 120 BPM
n = int(SR * DUR)
t = np.arange(n) / SR
L = np.zeros(n)
R = np.zeros(n)
rng = np.random.default_rng(7)


def add(buf, start, sig):
    i = int(start * SR)
    if i >= n:
        return
    sig = sig[:n - i]
    buf[i:i + len(sig)] += sig


def env(length, decay):
    x = np.arange(int(length * SR)) / SR
    return x, np.exp(-x * decay)


def pluck(freq, length=0.45, decay=7.0, bright=0.35):
    x, e = env(length, decay)
    s = np.sin(2 * np.pi * freq * x) + bright * np.sin(2 * np.pi * 2 * freq * x) * np.exp(-x * 12) + 0.15 * np.sin(2 * np.pi * 3 * freq * x) * np.exp(-x * 18)
    a = np.minimum(1, x / 0.004)
    return s * e * a


def kick():
    x, e = env(0.28, 14)
    return np.sin(2 * np.pi * (48 * x + 70 * (1 - np.exp(-x * 30)) / 30)) * e


def hat(decay=70, length=0.06):
    x, e = env(length, decay)
    s = rng.standard_normal(len(x))
    s = np.diff(s, prepend=0)              # nghiêng về tần cao
    return s * e * 0.5


def clap():
    x, e = env(0.16, 28)
    s = rng.standard_normal(len(x)) * e
    return np.convolve(s, np.ones(6) / 6, mode="same") * 1.2


NOTE = {"A2": 110.0, "C3": 130.81, "D3": 146.83, "E3": 164.81, "F2": 87.31, "G2": 98.0, "F3": 174.61, "G3": 196.0,
        "A3": 220.0, "B3": 246.94, "C4": 261.63, "D4": 293.66, "E4": 329.63, "F4": 349.23, "G4": 392.0, "A4": 440.0,
        "B4": 493.88, "C5": 523.25, "D5": 587.33, "E5": 659.25, "G5": 783.99, "C2": 65.41, "E2": 82.41}

# ---- Phần A: 0 - 9,5 s (19 phách) ----
barsA = ["A2", "A2", "F2", "G2", "A2", "A2", "F2"]           # mỗi ô 4 phách; ô cuối bị riser che
for b in range(19):
    ts = b * BEAT
    root = NOTE[barsA[min(b // 4, len(barsA) - 1)]]
    if b % 2 == 0:
        s = pluck(root, 0.5, 6, 0.5) * 0.42
        add(L, ts, s); add(R, ts, s)
    # tiếng "tích" lệch phách: cảm giác chờ đợi
    h = hat(90, 0.04) * (0.20 if b % 4 != 3 else 0.32)
    add(L, ts + BEAT / 2, h * 0.9); add(R, ts + BEAT / 2, h * 0.7)
    if b % 4 == 2:
        m = pluck(root * 4 * (1.189 if (b // 4) % 2 else 1.0), 0.35, 9, 0.2) * 0.13   # nốt cao lửng, quãng ba thứ
        add(L, ts + BEAT * 0.75, m * 0.5); add(R, ts + BEAT * 0.75, m)

# ---- Phần B: 9,5 - 24 s (23 phách) ----
t0 = 9.5
prog = [("C3", ["C4", "E4", "G4"]), ("G2", ["B3", "D4", "G4"]), ("A2", ["C4", "E4", "A4"]), ("F2", ["C4", "F4", "A4"]),
        ("C3", ["C4", "E4", "G4"]), ("C3", ["C4", "E4", "G4"])]
arp = ["C5", "E5", "G5", "E5", "D5", "G5", "B4", "D5", "C5", "E5", "A4", "C5", "A4", "C5", "F4", "A4", "C5", "E5", "G5", "E5"]
for b in range(23):
    ts = t0 + b * BEAT
    last = ts >= 20.0
    root, chord = prog[min(b // 4, len(prog) - 1)]
    if not last:
        k = kick() * 0.85
        add(L, ts, k); add(R, ts, k)
        for off in (0.0, 0.5):
            h = hat() * (0.30 if off else 0.18)
            add(L, ts + off * BEAT, h * 0.7); add(R, ts + off * BEAT, h)
        if b % 2 == 1:
            c = clap() * 0.32
            add(L, ts, c); add(R, ts, c * 0.9)
        bs = pluck(NOTE[root], 0.42, 8, 0.6) * 0.5
        add(L, ts, bs); add(R, ts, bs)
        add(L, ts + BEAT / 2, bs * 0.6); add(R, ts + BEAT / 2, bs * 0.6)
        if b % 2 == 0:
            for j, nm in enumerate(chord):
                s = pluck(NOTE[nm], 0.6, 6, 0.3) * 0.16
                add(L, ts, s * (1.0 - 0.2 * j)); add(R, ts, s * (0.6 + 0.2 * j))
        m = pluck(NOTE[arp[b % len(arp)]], 0.3, 10, 0.25) * 0.17
        add(L, ts + BEAT / 2 * (b % 2), m * 0.7); add(R, ts + BEAT / 2 * (b % 2), m)
# hợp âm kết ngân ở 20,0 s
for j, nm in enumerate(["C3", "C4", "E4", "G4", "C5"]):
    s = pluck(NOTE[nm], 1.0, 3.2, 0.3) * 0.2
    add(L, 20.0, s); add(R, 20.0, s)
k = kick() * 0.9
add(L, 20.0, k); add(R, 20.0, k)

mix = np.stack([L, R], axis=1)
fade = np.ones(n)
fi = int(0.02 * SR); fade[:fi] = np.linspace(0, 1, fi)
fo = int(0.25 * SR); fade[-fo:] = np.linspace(1, 0, fo)
mix *= fade[:, None]
mix = np.tanh(mix * 1.1) / np.tanh(1.1)                     # bão hoà mềm, tránh vỡ
mix *= 0.7 / np.abs(mix).max()                               # đỉnh khoảng -3 dBFS
out = sys.argv[1] if len(sys.argv) > 1 else "nhac.wav"
with wave.open(out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype("<i2").tobytes())
print("Nhạc -> %s (%.1fs, 120 BPM)" % (out, DUR))
