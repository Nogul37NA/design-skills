#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""audiokit.py - hậu kỳ âm thanh lời nói/ podcast quanh ffmpeg: đo, làm sạch giọng, rút khoảng lặng, trộn nhạc nền
có ducking, chuẩn hoá âm lượng và xuất kèm thẻ, soát tệp giao.
Thư viện chuẩn Python; cần ffmpeg + ffprobe trong PATH.

  py audiokit.py analyze thu.wav [--json]                 # LUFS, đỉnh thật, nền ồn, vỡ tiếng, lệch kênh, tỉ lệ lặng
  py audiokit.py clean thu.wav --out sach.wav [--level light|standard|heavy] [--no-denoise]
        # cắt tần thấp, khử ồn, khử xuýt, nén, giới hạn đỉnh
  py audiokit.py tighten sach.wav --out gon.wav [--max-pause 0.7] [--noise -40]
        # rút ngắn khoảng lặng dài còn tối đa N giây (không cắt sạch)
  py audiokit.py mix gon.wav --music nen.mp3 --out tap.wav [--music-level -22] [--intro 4] [--outro 6] [--no-duck]
  py audiokit.py export tap.wav --preset podcast --out tap-01.mp3 [--title … --artist … --album … --track 1 --cover bia.jpg]
        # preset: podcast, podcast-mono, music, audiobook, video
  py audiokit.py check tap-01.mp3 --preset podcast        # soát tệp giao

Mã thoát: 1 nếu có LỖI. Mức âm lượng đích là mức thường dùng - đối chiếu yêu cầu hiện hành của nơi phát hành.
"""
import argparse
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

FFMPEG = shutil.which("ffmpeg")
FFPROBE = shutil.which("ffprobe")

PRESETS = {
    "podcast": dict(lufs=-16.0, tp=-1.0, ch=2, sr=44100, codec="mp3", br="128k", desc="podcast stereo, MP3 128 kb/s"),
    "podcast-mono": dict(lufs=-19.0, tp=-1.0, ch=1, sr=44100, codec="mp3", br="96k", desc="podcast chỉ có lời, mono, MP3 96 kb/s"),
    "music": dict(lufs=-14.0, tp=-1.0, ch=2, sr=44100, codec="mp3", br="320k", desc="nhạc cho nền tảng phát trực tuyến"),
    "audiobook": dict(lufs=-20.0, tp=-3.0, ch=1, sr=44100, codec="mp3", br="192k", desc="sách nói (đỉnh <= -3 dB, nền ồn <= -60 dB)"),
    "video": dict(lufs=-14.0, tp=-1.0, ch=2, sr=48000, codec="aac", br="256k", desc="tiếng cho video trực tuyến, AAC 48 kHz"),
}
LEVELS = {"light": 6, "standard": 12, "heavy": 20}


def need_ff():
    if not FFMPEG or not FFPROBE:
        raise OSError("không tìm thấy ffmpeg/ ffprobe trong PATH")


def run(args, cwd=None):
    return subprocess.run([FFMPEG, "-hide_banner", "-nostdin", *args], capture_output=True, text=True,
                          encoding="utf-8", errors="replace", cwd=cwd)


def must(r, what):
    if r.returncode:
        raise OSError(f"ffmpeg lỗi khi {what}:\n" + "\n".join(r.stderr.strip().splitlines()[-6:]))
    return r


def probe(path):
    need_ff()
    if not os.path.isfile(path):
        raise OSError(f"không có tệp: {path}")
    r = subprocess.run([FFPROBE, "-v", "error", "-print_format", "json", "-show_format", "-show_streams", path],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        raise OSError(f"ffprobe không đọc được {path}")
    d = json.loads(r.stdout)
    a = next((s for s in d["streams"] if s["codec_type"] == "audio"), None)
    if not a:
        raise OSError(f"{path} không có âm thanh")
    tags = {k.lower(): v for k, v in d["format"].get("tags", {}).items()}
    return dict(dur=float(d["format"].get("duration", 0) or 0), size=int(d["format"].get("size", 0) or 0),
                codec=a["codec_name"], sr=int(a.get("sample_rate", 0) or 0), ch=int(a.get("channels", 0) or 0),
                br=int(a.get("bit_rate", 0) or d["format"].get("bit_rate", 0) or 0), bits=a.get("bits_per_sample", 0),
                tags=tags, cover=any(s.get("disposition", {}).get("attached_pic") == 1 for s in d["streams"]))


def hms(t):
    t = max(0.0, t)
    return f"{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def loudness(path, target=-16.0, tp=-1.0):
    r = must(run(["-i", path, "-vn", "-af", f"loudnorm=I={target}:TP={tp}:LRA=11:print_format=json", "-f", "null", "-"]),
             "đo âm lượng")
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr, re.S)
    if not m:
        raise OSError("không đọc được kết quả loudnorm")
    return json.loads(m.group(0))


def astats(path):
    r = must(run(["-i", path, "-vn", "-af", "astats=metadata=0", "-f", "null", "-"]), "đo thống kê")
    chans, cur = [], None
    for ln in r.stderr.splitlines():
        m = re.search(r"\]\s*(Channel|Overall)\b:?\s*(\d*)", ln)
        if m and ("Channel:" in ln or ln.rstrip().endswith("Overall")):
            cur = {}
            chans.append(cur)
            continue
        m = re.search(r"\]\s*([A-Za-z][A-Za-z ]+?):\s*(-?[\d.]+|-?inf|nan)", ln)
        if m and cur is not None:
            try:
                cur[m.group(1).strip()] = float(m.group(2))
            except ValueError:
                pass
    if not chans:
        raise OSError("không đọc được astats")
    return chans[:-1] or chans, chans[-1]


def silences(path, noise, mind):
    r = must(run(["-i", path, "-vn", "-af", f"silencedetect=noise={noise}dB:d={mind}", "-f", "null", "-"]), "dò khoảng lặng")
    st = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", r.stderr)]
    en = [float(x) for x in re.findall(r"silence_end: (-?[\d.]+)", r.stderr)]
    return st, en


def measure(path):
    i = probe(path)
    m = loudness(path)
    chans, ov = astats(path)
    st, en = silences(path, -45, 0.4)
    if len(en) < len(st):
        en.append(i["dur"])
    sil = [(max(0, s), e) for s, e in zip(st, en) if e > s]
    quiet = "inf" in str(m["input_i"])
    out = dict(info=i, lufs=None if quiet else float(m["input_i"]), tp=None if quiet else float(m["input_tp"]),
               lra=None if quiet else float(m["input_lra"]), peak=ov.get("Peak level dB"), rms=ov.get("RMS level dB"),
               floor=ov.get("Noise floor dB", ov.get("RMS trough dB")), dc=ov.get("DC offset", 0.0),
               ch_rms=[c.get("RMS level dB") for c in chans], silence_total=sum(e - s for s, e in sil),
               head=sil[0][1] if sil and sil[0][0] <= 0.05 else 0.0,
               tail=(sil[-1][1] - sil[-1][0]) if sil and sil[-1][1] >= i["dur"] - 0.05 else 0.0,
               long_pauses=sum(1 for s, e in sil if e - s > 2.0))
    return out


def verdicts(s):
    v, i = [], s["info"]
    if s["lufs"] is None:
        return [("LỖI", "tệp im lặng hoàn toàn")]
    if s["peak"] is not None and s["peak"] >= -0.1:
        v.append(("LỖI", f"đỉnh chạm {s['peak']:.1f} dBFS - nhiều khả năng vỡ tiếng (clipping) từ lúc thu; khử vỡ chỉ cứu được một phần, thu lại nếu được"))
    elif s["tp"] > -1.0:
        v.append(("CẢNH", f"đỉnh thật {s['tp']:.1f} dBTP > -1 - dễ méo sau khi nén MP3/ AAC"))
    if s["floor"] is not None:
        if s["floor"] > -45:
            v.append(("CẢNH", f"nền ồn cao ({s['floor']:.0f} dB): quạt, điều hoà, phòng vang? Khử ồn mức standard/ heavy và xử lý nguồn ồn lần thu sau"))
        elif s["floor"] > -55:
            v.append(("GHI", f"nền ồn {s['floor']:.0f} dB - chấp nhận được cho podcast; sách nói cần <= -60"))
        else:
            v.append(("ĐẠT", f"nền ồn thấp ({s['floor']:.0f} dB)"))
    if s["lufs"] < -30:
        v.append(("CẢNH", f"thu quá nhỏ ({s['lufs']:.1f} LUFS): nâng lên sẽ kéo cả nền ồn; lần sau đặt mức thu để lời nói đỉnh quanh -12 dBFS"))
    if s["lra"] > 12:
        v.append(("CẢNH", f"dải động lớn (LRA {s['lra']:.0f} LU): lúc to lúc nhỏ - cần nén hoặc cân mức từng đoạn/ từng người"))
    if abs(s["dc"] or 0) > 0.005:
        v.append(("CẢNH", f"lệch DC {s['dc']:.3f} - thêm highpass (lệnh clean đã có)"))
    rm = [r for r in s["ch_rms"] if r is not None]
    if len(rm) == 2:
        if min(rm) < -70 <= max(rm):
            v.append(("CẢNH", "một kênh gần như im lặng - thu mono vào tệp stereo? Xuất mono (--preset podcast-mono) hoặc nhân đôi kênh"))
        elif abs(rm[0] - rm[1]) > 3:
            v.append(("CẢNH", f"hai kênh lệch nhau {abs(rm[0] - rm[1]):.1f} dB - lời nói nên nằm giữa"))
    if i["sr"] < 44100:
        v.append(("CẢNH", f"tần số lấy mẫu {i['sr']} Hz thấp - mất tiếng cao; thu ở 44,1 hoặc 48 kHz"))
    if s["head"] > 1.0:
        v.append(("GHI", f"lặng ở đầu {s['head']:.1f}s"))
    if s["tail"] > 2.0:
        v.append(("GHI", f"lặng ở cuối {s['tail']:.1f}s"))
    if s["long_pauses"]:
        v.append(("GHI", f"{s['long_pauses']} khoảng lặng dài hơn 2 giây - xem lệnh tighten"))
    return v


def cmd_analyze(a):
    s = measure(a.file)
    if a.json:
        print(json.dumps(s, ensure_ascii=False, indent=1))
        return 0
    i = s["info"]
    print(f"{os.path.basename(a.file)}   {hms(i['dur'])}   {i['codec']} {i['sr']} Hz {i['ch']} kênh {i['br'] // 1000 or '?'} kb/s   {i['size'] / 1e6:.1f} MB")
    if s["lufs"] is not None:
        print(f"Âm lượng {s['lufs']:.1f} LUFS | đỉnh thật {s['tp']:.1f} dBTP | dải động {s['lra']:.1f} LU | RMS {s['rms']:.1f} dB | nền ồn {s['floor']:.0f} dB")
        print(f"Lặng (dưới -45 dB): {s['silence_total']:.1f}s = {s['silence_total'] / i['dur'] * 100:.0f}% thời lượng")
    rows = verdicts(s)
    for lv, msg in rows:
        print(f"[{lv:<4}] {msg}")
    return 1 if any(lv == "LỖI" for lv, _ in rows) else 0


def out_codec(path, sr=None, ch=None, br=None):
    ext = pathlib.Path(path).suffix.lower()
    args = {".wav": ["-c:a", "pcm_s24le"], ".flac": ["-c:a", "flac"], ".mp3": ["-c:a", "libmp3lame", "-b:a", br or "192k"],
            ".m4a": ["-c:a", "aac", "-b:a", br or "192k"], ".aac": ["-c:a", "aac", "-b:a", br or "192k"]}.get(ext)
    if args is None:
        raise ValueError(f"đuôi tệp không hỗ trợ: {ext} (dùng .wav .flac .mp3 .m4a)")
    if sr:
        args += ["-ar", str(sr)]
    if ch:
        args += ["-ac", str(ch)]
    return args


def cmd_clean(a):
    s = measure(a.file)
    chain = ["highpass=f=80"]
    if not a.no_denoise:
        nf = max(-80.0, min(-20.0, (s["floor"] if s["floor"] is not None else -50.0) + 3))
        chain.append(f"afftdn=nr={LEVELS[a.level]}:nf={nf:.0f}")
    chain += ["deesser=i=0.35", "acompressor=threshold=0.09:ratio=3:attack=10:release=150:makeup=1.6",
              "alimiter=limit=0.84:level=false"]
    must(run(["-i", a.file, "-vn", "-af", ",".join(chain), *out_codec(a.out), "-y", a.out]), "làm sạch")
    t = measure(a.out)
    print("Chuỗi xử lý: " + " → ".join(c.split("=")[0] for c in chain))
    print(f"Trước: {s['lufs']:.1f} LUFS, đỉnh {s['tp']:.1f} dBTP, nền ồn {s['floor']:.0f} dB, dải động {s['lra']:.1f} LU")
    print(f"Sau:   {t['lufs']:.1f} LUFS, đỉnh {t['tp']:.1f} dBTP, nền ồn {t['floor']:.0f} dB, dải động {t['lra']:.1f} LU  -> {a.out}")
    if a.level == "heavy" and not a.no_denoise:
        print("LƯU Ý: khử ồn mạnh dễ sinh tiếng 'nước'/ giọng rỗng - NGHE lại, nếu có thì lùi về standard.")
    print("Chưa chuẩn hoá âm lượng: làm ở bước export. Nghe lại toàn bộ trước khi đi tiếp.")
    return 0


def cmd_tighten(a):
    i = probe(a.file)
    st, en = silences(a.file, a.noise, a.max_pause + 0.15)
    if len(en) < len(st):
        en.append(i["dur"])
    sil = [(max(0.0, s), min(i["dur"], e)) for s, e in zip(st, en) if e - s > a.max_pause]
    if not sil:
        print(f"Không có khoảng lặng nào dài hơn {a.max_pause}s.")
        return 0
    half = a.max_pause / 2
    keeps, cur = [], 0.0
    for s, e in sil:
        head = s <= 0.05
        tail = e >= i["dur"] - 0.05
        ke = s if head else s + half
        if ke > cur:
            keeps.append((cur, ke))
        cur = i["dur"] if tail else e - half
        if tail:
            keeps[-1] = (keeps[-1][0], min(i["dur"], s + half))
    if cur < i["dur"]:
        keeps.append((cur, i["dur"]))
    parts, labels = [], ""
    for k, (s, e) in enumerate(keeps):
        d = e - s
        f = min(0.01, d / 4)
        parts.append(f"[0:a]atrim=start={s:.3f}:end={e:.3f},asetpts=PTS-STARTPTS,afade=t=in:d={f:.3f},"
                     f"afade=t=out:st={d - f:.3f}:d={f:.3f}[a{k}]")
        labels += f"[a{k}]"
    parts.append(f"{labels}concat=n={len(keeps)}:v=0:a=1[a]")
    with tempfile.TemporaryDirectory() as tmp:
        gf = os.path.join(tmp, "g.txt")
        pathlib.Path(gf).write_text(";\n".join(parts), encoding="utf-8")
        enc = ["-map", "[a]", *out_codec(a.out), "-y", a.out]
        r = run(["-i", a.file, "-/filter_complex", gf] + enc)
        if r.returncode:
            r = run(["-i", a.file, "-filter_complex_script", gf] + enc)
        must(r, "rút khoảng lặng")
    new = sum(e - s for s, e in keeps)
    print(f"{len(sil)} khoảng lặng dài hơn {a.max_pause}s được rút còn {a.max_pause}s: {hms(i['dur'])} -> {hms(new)} "
          f"(bớt {i['dur'] - new:.1f}s, {(i['dur'] - new) / i['dur'] * 100:.0f}%) -> {a.out}")
    print("Nghe lại: khoảng dừng có chủ ý (sau câu hỏi, trước ý quan trọng) nên để nguyên - cắt tay ở những chỗ đó.")
    return 0


def cmd_mix(a):
    v = probe(a.file)
    probe(a.music)
    total = a.intro + v["dur"] + a.outro
    gain = 10 ** (a.music_level / 20)
    voice = f"[0:a]aresample=48000,aformat=channel_layouts=stereo,adelay={int(a.intro * 1000)}:all=1,apad=whole_dur={total:.3f},asplit=2[v][sc]"
    music = (f"[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{total:.3f},volume={gain:.4f},"
             f"afade=t=in:d=0.5,afade=t=out:st={max(0, total - max(1.0, a.outro)):.3f}:d={max(1.0, a.outro):.3f}[m]")
    if a.intro > 0 or a.outro > 0:
        # nhạc to hơn ở đoạn mở/ kết (không có lời): nâng ~ +10 dB rồi ducking kéo xuống khi có lời
        music = music.replace(f"volume={gain:.4f}", f"volume={min(1.0, gain * 3.2):.4f}")
    if a.no_duck:
        graph = f"{voice};{music};[v][m]amix=inputs=2:normalize=0:duration=first[a];[sc]anullsink"
    else:
        graph = (f"{voice};{music};[m][sc]sidechaincompress=threshold=0.02:ratio=10:attack=40:release=700:knee=4[d];"
                 f"[v][d]amix=inputs=2:normalize=0:duration=first[a]")
    must(run(["-i", a.file, "-stream_loop", "-1", "-i", a.music, "-filter_complex", graph, "-map", "[a]", "-t", f"{total:.3f}",
              *out_codec(a.out), "-y", a.out]), "trộn nhạc")
    print(f"Trộn lời + nhạc nền ({a.music_level:g} dB{'' if a.no_duck else ', tự hạ khi có lời'}), mở {a.intro:g}s, kết {a.outro:g}s "
          f"-> {a.out} ({hms(total)})")
    print("NGHE lại: nhạc không được tranh với lời (thử trên loa điện thoại). Quyền dùng nhạc phải có giấy phép cho podcast/ thương mại.")
    return 0


def cmd_export(a):
    P = PRESETS[a.preset]
    i = probe(a.file)
    m = loudness(a.file, P["lufs"], P["tp"])
    if "inf" in str(m["input_i"]):
        print("Tệp im lặng - không xuất.")
        return 1
    ch = P["ch"]
    ln = (f"loudnorm=I={P['lufs']}:TP={P['tp']}:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true"
          + (":dual_mono=true" if ch == 1 else ""))
    ext = pathlib.Path(a.out).suffix.lower()
    want = {"mp3": ".mp3", "aac": ".m4a"}[P["codec"]]
    if ext not in (want, ".wav", ".flac"):
        raise ValueError(f"preset {a.preset} xuất {want} (hoặc .wav/.flac để lưu trữ)")
    args = ["-i", a.file]
    cover = a.cover and ext == ".mp3"
    if cover:
        if not os.path.isfile(a.cover):
            raise OSError(f"không có ảnh bìa: {a.cover}")
        args += ["-i", a.cover, "-map", "0:a:0", "-map", "1:v:0", "-c:v", "mjpeg", "-disposition:v", "attached_pic",
                 "-metadata:s:v", "title=Album cover", "-metadata:s:v", "comment=Cover (front)"]
    else:
        args += ["-map", "0:a:0", "-vn"]
    args += ["-af", ln, *out_codec(a.out, P["sr"], ch, P["br"])]
    if ext == ".mp3":
        args += ["-id3v2_version", "3"]
    for k in ("title", "artist", "album", "track", "date", "genre", "comment"):
        val = getattr(a, k, None)
        if val:
            args += ["-metadata", f"{k}={val}"]
    must(run(args + ["-y", a.out]), "xuất")
    o, m2 = probe(a.out), loudness(a.out, P["lufs"], P["tp"])
    print(f"{P['desc']} -> {a.out}: {o['codec']} {o['sr']} Hz {o['ch']} kênh, {hms(o['dur'])}, {o['size'] / 1e6:.1f} MB")
    print(f"Âm lượng {float(m['input_i']):.1f} -> {float(m2['input_i']):.1f} LUFS (đích {P['lufs']:g}), đỉnh thật {float(m2['input_tp']):.1f} dBTP")
    if abs(float(m2["input_i"]) - P["lufs"]) > 1.0:
        print("Chưa tới đích: đỉnh cao so với mức trung bình - chạy clean (nén + giới hạn) trước rồi export lại.")
    if i["ch"] == 2 and ch == 1:
        print("Đã gộp stereo về mono: nghe lại, nếu hai kênh ngược pha thì tiếng sẽ mỏng/ mất.")
    return 0


def cmd_check(a):
    P = PRESETS[a.preset]
    s = measure(a.file)
    i = s["info"]
    rows = []
    want = "mp3" if P["codec"] == "mp3" else "aac"
    rows.append(("ĐẠT" if i["codec"] == want else "CẢNH", f"mã {i['codec']} (preset: {want})"))
    rows.append(("ĐẠT" if i["sr"] == P["sr"] else "CẢNH", f"{i['sr']} Hz (preset: {P['sr']})"))
    rows.append(("ĐẠT" if i["ch"] == P["ch"] else "CẢNH", f"{i['ch']} kênh (preset: {P['ch']})"))
    if s["lufs"] is None:
        rows.append(("LỖI", "tệp im lặng"))
    else:
        ok = abs(s["lufs"] - P["lufs"]) <= 1.0
        rows.append(("ĐẠT" if ok else "LỖI" if abs(s["lufs"] - P["lufs"]) > 3 else "CẢNH", f"âm lượng {s['lufs']:.1f} LUFS (đích {P['lufs']:g} ±1)"))
        rows.append(("ĐẠT" if s["tp"] <= P["tp"] + 0.1 else "CẢNH", f"đỉnh thật {s['tp']:.1f} dBTP (<= {P['tp']:g})"))
        if a.preset == "audiobook":
            rows.append(("ĐẠT" if -23 <= s["rms"] <= -18 else "CẢNH", f"RMS {s['rms']:.1f} dB (yêu cầu thường gặp -23…-18)"))
            rows.append(("ĐẠT" if (s["floor"] or 0) <= -60 else "CẢNH", f"nền ồn {s['floor']:.0f} dB (<= -60)"))
        elif s["floor"] is not None and s["floor"] > -45:
            rows.append(("CẢNH", f"nền ồn cao {s['floor']:.0f} dB"))
        if s["peak"] is not None and s["peak"] >= -0.1:
            rows.append(("LỖI", f"đỉnh mẫu {s['peak']:.1f} dBFS - vỡ tiếng"))
    if s["head"] > 1.0:
        rows.append(("CẢNH", f"lặng ở đầu {s['head']:.1f}s - người nghe tưởng lỗi; để 0,3-0,5s"))
    if s["tail"] > 3.0:
        rows.append(("CẢNH", f"lặng ở cuối {s['tail']:.1f}s"))
    missing = [k for k in ("title", "artist", "album") if not i["tags"].get(k)]
    rows.append(("CẢNH", "thiếu thẻ: " + ", ".join(missing)) if missing else ("ĐẠT", "có thẻ title/ artist/ album"))
    rows.append(("ĐẠT", "có ảnh bìa nhúng") if i["cover"] else ("GHI", "không có ảnh bìa nhúng (nền tảng podcast lấy ảnh từ RSS; nhúng thêm vẫn tốt)"))
    rows.append(("GHI", f"dài {hms(i['dur'])}, {i['size'] / 1e6:.1f} MB, {i['br'] // 1000} kb/s"))
    print(f"Soát {os.path.basename(a.file)} theo preset {a.preset} ({P['desc']})")
    for lv, msg in rows:
        print(f"[{lv:<4}] {msg}")
    ne, nw = sum(l == "LỖI" for l, _ in rows), sum(l == "CẢNH" for l, _ in rows)
    print(f"\n{ne} lỗi, {nw} cảnh báo. Script không nghe được nội dung: nghe hết tệp bằng tai nghe trước khi phát hành.")
    return 1 if ne else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("analyze"); p.add_argument("file"); p.add_argument("--json", action="store_true"); p.set_defaults(fn=cmd_analyze)
    p = sub.add_parser("clean"); p.add_argument("file"); p.add_argument("--out", required=True)
    p.add_argument("--level", choices=list(LEVELS), default="standard"); p.add_argument("--no-denoise", action="store_true")
    p.set_defaults(fn=cmd_clean)
    p = sub.add_parser("tighten"); p.add_argument("file"); p.add_argument("--out", required=True)
    p.add_argument("--max-pause", dest="max_pause", type=float, default=0.7); p.add_argument("--noise", type=float, default=-40.0)
    p.set_defaults(fn=cmd_tighten)
    p = sub.add_parser("mix"); p.add_argument("file"); p.add_argument("--music", required=True); p.add_argument("--out", required=True)
    p.add_argument("--music-level", dest="music_level", type=float, default=-22.0, help="mức nhạc dưới lời (dB)")
    p.add_argument("--intro", type=float, default=0.0); p.add_argument("--outro", type=float, default=0.0)
    p.add_argument("--no-duck", action="store_true"); p.set_defaults(fn=cmd_mix)
    p = sub.add_parser("export"); p.add_argument("file"); p.add_argument("--preset", choices=list(PRESETS), required=True)
    p.add_argument("--out", required=True)
    for k in ("title", "artist", "album", "track", "date", "genre", "comment", "cover"):
        p.add_argument("--" + k)
    p.set_defaults(fn=cmd_export)
    p = sub.add_parser("check"); p.add_argument("file"); p.add_argument("--preset", choices=list(PRESETS), required=True)
    p.set_defaults(fn=cmd_check)
    a = ap.parse_args()
    try:
        sys.exit(a.fn(a))
    except (OSError, ValueError, KeyError) as e:
        print(f"Lỗi: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
