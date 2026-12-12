r"""nhacnen.py — soạn nhạc nền gốc cho video bằng tổng hợp (numpy), không dùng mẫu thu sẵn => không vướng bản quyền.

Phong cách: electronic êm, hiện đại — pad ấm + arp gảy có tiếng vọng chấm dôi + kick 4 phách, clap, hat nghịch phách,
sub bass, sidechain "thở" theo kick, reverb tích chập. Vòng hợp âm giọng thứ i9 – VImaj9 – IIImaj7 – VIIadd9.

Khớp nhịp với hình: chọn --bpm sao cho một cảnh = số nguyên ô nhịp (ví dụ cảnh 5,2 s = 2 ô ở 92,3 BPM),
và --drop = mốc cảnh chính đầu tiên: lưới phách được dời để phách mạnh rơi đúng lúc đó.

  py nhacnen.py --dur 34 --bpm 92.3 --key D --drop 3.6 --dip 19.2 --outro 29.6 --out nhac-nen.wav

  --dur     thời lượng (giây)                 --key   chủ âm giọng thứ: C C# D … B (mặc định D)
  --drop    lúc trống + bass vào, lọc mở       --dip   (tuỳ chọn) mốc cần "nén lại" 1,6 s trước đó, ví dụ cảnh lộ sản phẩm
  --outro   lúc trống rút, pad dâng, tắt dần    --seed  đổi để có biến thể khác (pha, reverb, hat)
Ra WAV 48 kHz 16 bit stereo, đỉnh ~ -1 dBFS; trộn với hiệu ứng bằng `soundkit.py cue … --normalize`.

"""
import wave, os, sys, argparse
try:
    import numpy as np
except ImportError:
    sys.exit("Thiếu numpy. Cài: python -m pip install numpy (Windows: py -m pip install numpy)")
sys.stdout.reconfigure(encoding="utf-8")

ap = argparse.ArgumentParser(description="Soạn nhạc nền gốc (electronic êm) khớp mốc cảnh")
ap.add_argument("--dur", type=float, required=True)
ap.add_argument("--bpm", type=float, default=92.3)
ap.add_argument("--key", default="D")
ap.add_argument("--drop", type=float, default=None, help="mặc định 10%% thời lượng")
ap.add_argument("--dip", type=float, default=None)
ap.add_argument("--outro", type=float, default=None, help="mặc định 87%% thời lượng")
ap.add_argument("--seed", type=int, default=2026)
ap.add_argument("--out", default="nhac-nen.wav")
A = ap.parse_args()

SR = 48000
DUR = A.dur
N = int(SR * DUR)
BEAT = 60.0 / A.bpm
BAR = BEAT * 4
DROP = A.drop if A.drop is not None else round(DUR * .1, 2)
OUTRO = A.outro if A.outro is not None else round(DUR * .87, 2)
CAM = A.dip if A.dip is not None else -99.0            # không có mốc nén thì tắt
G0 = DROP - np.ceil(DROP / BAR) * BAR                  # gốc lưới (≤ 0): ĐẦU Ô NHỊP rơi đúng DROP
NAMES = {"C": 0, "C#": 1, "DB": 1, "D": 2, "D#": 3, "EB": 3, "E": 4, "F": 5, "F#": 6, "GB": 6, "G": 7, "G#": 8, "AB": 8, "A": 9, "A#": 10, "BB": 10, "B": 11}
if A.key.upper() not in NAMES: sys.exit(f"Giọng không hợp lệ: {A.key}")
R0 = 48 + NAMES[A.key.upper()]
if R0 > 55: R0 -= 12                                    # giữ chủ âm trong C3–G3
rng = np.random.default_rng(A.seed)

t_all = np.arange(N) / SR


def midi(m): return 440.0 * 2 ** ((m - 69) / 12)


def fft_filter(x, lo=None, hi=None, slope=2):
    """Lọc thông dải mềm trên miền tần số (đủ cho nhạc nền, không cần scipy)."""
    n = len(x)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    g = np.ones_like(f)
    if hi: g /= np.sqrt(1 + (f / hi) ** (2 * slope))
    if lo: g /= np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** (2 * slope))
    return np.fft.irfft(X * g, n)


def saw(freq, t, phase=0.0):
    # răng cưa giới hạn dải (cộng hài) để không bị răng cưa số
    out = np.zeros_like(t)
    k = 1
    while k * freq < 9000 and k <= 24:
        out += np.sin(2 * np.pi * k * freq * t + phase * k) / k
        k += 1
    return out * 0.55


def env_adsr(n, a, r, sus=1.0):
    e = np.full(n, sus)
    na, nr = int(a * SR), int(r * SR)
    if na: e[:na] = np.linspace(0, sus, na)
    if nr: e[-nr:] *= np.linspace(1, 0, nr) ** 1.5
    return e


def place(buf, sig, at, ch=None):
    i = int(at * SR)
    if sig.ndim == 1: sig = np.vstack([sig, sig])
    if i < 0: sig, i = sig[:, -i:], 0                       # nốt bắt đầu trước giây 0: cắt phần đầu
    n = buf.shape[1]
    if i >= n or sig.shape[1] == 0: return
    j = min(n, i + sig.shape[1])
    buf[:, i:j] += sig[:, : j - i]


# Vòng hợp âm (mỗi ô nhịp một hợp âm), theo chủ âm R0
r = R0
CHORDS = [([r, r + 3, r + 7, r + 10, r + 14], r - 12),                    # i9
          ([r - 4 + d for d in (0, 4, 7, 11, 14)], r - 16),               # VImaj9
          ([r - 9] + [r + 3 + d for d in (0, 4, 7, 11)], r - 9),          # IIImaj7
          ([r - 2 + d for d in (0, 4, 7, 14)], r - 14)]                   # VIIadd9

pad = np.zeros((2, N)); arp = np.zeros((2, N)); bass = np.zeros((2, N)); drums = np.zeros((2, N)); fx = np.zeros((2, N))

# ---------- Pad: 3 răng cưa lệch tông mỗi nốt, lọc theo đoạn ----------
bar_starts = np.arange(G0 - BAR * 2, DUR + BAR, BAR)
for bi, b0 in enumerate(bar_starts):
    notes, root = CHORDS[bi % 4]
    d = BAR + 0.6
    tt = np.arange(int(d * SR)) / SR
    sig = np.zeros((2, len(tt)))
    for m in notes:
        for det, pan in ((-7, 0), (0, None), (7, 1)):
            f = midi(m) * 2 ** (det / 1200)
            v = saw(f, tt, rng.uniform(0, 6.28))
            if pan is None: sig += v * 0.5
            else: sig[pan] += v * 0.7
    mid = b0 + BAR / 2
    cutoff = 700 if mid < DROP else (1500 if CAM - 1.6 < mid < CAM else (2600 if mid < OUTRO else 3200))
    for c in range(2): sig[c] = fft_filter(sig[c], lo=110, hi=cutoff)
    sig *= env_adsr(len(tt), 0.45, 0.6)
    place(pad, sig * 0.05, b0)

# ---------- Arp gảy: nốt móc đơn đi lên theo hợp âm, quãng tám trên, vọng chấm dôi ----------
step = BEAT / 2
k = 0
s = G0 - BAR * 2
while s < DUR - 1.0:
    if s >= 0.0:
        bi = int(np.floor((s - (G0 - BAR * 2)) / BAR))
        notes, _ = CHORDS[bi % 4]
        seq = notes[1:] + [notes[1] + 12]
        m = seq[k % len(seq)] + 12
        sparse = s < DROP and k % 2 == 1           # đoạn mở thưa hơn
        if not sparse:
            d = 0.5
            tt = np.arange(int(d * SR)) / SR
            f = midi(m)
            v = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * 2 * f * tt) * np.exp(-tt * 18)) * np.exp(-tt * 7.5)
            v *= np.minimum(1, tt / 0.003)
            vel = 0.75 + 0.25 * ((k % 4) == 0)
            pan = 0.5 + 0.25 * np.sin(k * 1.3)
            place(arp, np.vstack([v * (1 - pan), v * pan]) * 0.11 * vel, s)
    s += step; k += 1
# vọng chấm dôi (3/4 phách), hồi tiếp đảo kênh
dly = int(BEAT * 0.75 * SR)
echo = arp.copy()
for n in range(1, 5):
    sh = np.zeros_like(arp)
    src = arp[::-1] if n % 2 else arp
    sh[:, dly * n:] = src[:, : N - dly * n] * (0.38 ** n)
    echo += sh
arp = np.vstack([fft_filter(echo[0], lo=300, hi=7000), fft_filter(echo[1], lo=300, hi=7000)])

# ---------- Trống: kick 4 phách, clap phách 2-4, hat nghịch phách ----------
kick_times = []
b = G0
while b < DUR:
    if DROP - 0.01 <= b < OUTRO + BAR:                 # trống chạy từ drop tới đầu đoạn tổng kết
        if not (CAM - 1.3 < b < CAM - 0.01):            # nén lại ngay trước cảnh camera
            kick_times.append(b)
    b += BEAT
for kt in kick_times:
    tt = np.arange(int(0.45 * SR)) / SR
    f = 46 + 95 * np.exp(-tt * 28)
    v = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 7) + 0.3 * rng.uniform(-1, 1, len(tt)) * np.exp(-tt * 120)
    place(drums, np.vstack([v, v]) * 0.42, kt)
for i, kt in enumerate(kick_times):
    if round((kt - G0) / BEAT) % 2 == 1:                 # phách 2 và 4
        tt = np.arange(int(0.3 * SR)) / SR
        nz = fft_filter(rng.uniform(-1, 1, len(tt)), lo=900, hi=6000) * np.exp(-tt * 22)
        place(drums, np.vstack([nz, nz * 0.9]) * 0.16, kt)
    hat_t = kt + BEAT / 2
    tt = np.arange(int(0.08 * SR)) / SR
    hz = fft_filter(rng.uniform(-1, 1, len(tt)), lo=7000) * np.exp(-tt * 70)
    p = 0.35 + 0.3 * (i % 2)
    place(drums, np.vstack([hz * (1 - p), hz * p]) * 0.2, hat_t)

# ---------- Sub bass: nốt gốc mỗi ô nhịp, từ drop ----------
for bi, b0 in enumerate(bar_starts):
    _, root = CHORDS[bi % 4]
    if b0 + BAR <= DROP or b0 >= OUTRO + BAR: continue
    d = BAR
    tt = np.arange(int(d * SR)) / SR
    f = midi(root)
    v = np.sin(2 * np.pi * f * tt) + 0.2 * np.sin(2 * np.pi * 2 * f * tt)
    v *= env_adsr(len(tt), 0.02, 0.25)
    start = max(b0, DROP)
    place(bass, np.vstack([v, v])[:, int((start - b0) * SR):] * 0.2, start)

# ---------- Sidechain: pad + bass + arp nhún theo kick (cảm giác "thở" hiện đại) ----------
duck = np.ones(N)
for kt in kick_times:
    i = int(kt * SR); j = min(N, i + int(0.5 * SR))
    tt = np.arange(j - i) / SR
    duck[i:j] = np.minimum(duck[i:j], 1 - 0.55 * np.exp(-tt / 0.11))
pad *= duck; bass *= duck; arp *= 0.5 + 0.5 * duck

# ---------- Swell cuối: pad dâng ở đoạn tổng kết ----------
sw = np.clip((t_all - OUTRO) / 1.2, 0, 1) * np.clip((DUR - 0.2 - t_all) / 2.4, 0, 1)
pad *= 1 + 0.6 * sw

# ---------- Reverb (tích chập với đuôi nhiễu tắt dần) cho pad, arp, clap ----------
def reverb(x, secs=2.6, decay=1.1, mix=0.32):
    L = int(secs * SR)
    tt = np.arange(L) / SR
    out = np.zeros_like(x)
    nfft = 1 << int(np.ceil(np.log2(N + L)))
    for c in range(2):
        ir = rng.uniform(-1, 1, L) * np.exp(-tt / (decay / 3))
        ir = fft_filter(ir, lo=200, hi=6000)
        ir /= np.sqrt(np.sum(ir ** 2))
        y = np.fft.irfft(np.fft.rfft(x[c], nfft) * np.fft.rfft(ir, nfft), nfft)[:N]
        out[c] = x[c] * (1 - mix) + y * mix * 1.6
    return out

wet = reverb(pad + arp + drums * 0.15)
mix = wet + drums * 0.85 + bass

# Vào/ra mềm, chặn đỉnh nhẹ
fade = np.clip(t_all / 0.25, 0, 1) * np.clip((DUR - t_all) / 1.6, 0, 1) ** 1.5
mix *= fade
mix /= np.max(np.abs(mix)) / 0.89
mix = np.tanh(mix * 1.1) / np.tanh(1.1)

out = os.path.abspath(A.out)
with wave.open(out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(mix.T, -1, 1) * 32767).astype("<i2").tobytes())
print("đã ghi", out, f"{DUR}s")
