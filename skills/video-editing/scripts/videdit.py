#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""videdit.py - công cụ hậu kỳ video quanh ffmpeg: đọc thông số, cắt khoảng lặng, dựng theo danh sách cắt,
đo nhịp dựng, cân âm lượng, xuất theo nền tảng và soát tệp giao.
Thư viện chuẩn Python; cần ffmpeg + ffprobe trong PATH.

  py videdit.py probe clip.mp4                                  # thông số, cảnh báo (VFR, HDR, xoay, âm thanh)
  py videdit.py silence clip.mp4 --out cut.json [--noise -35 --min 0.5 --pad 0.12]
        # tìm khoảng lặng -> danh sách cắt giữ phần có tiếng (jump cut)
  py videdit.py paper sub.srt --src clip.mp4 --keep 1-5,9,12-20 --out cut.json [--pad 0.15]
        # "dựng trên giấy": chọn câu trong bản gỡ băng SRT -> danh sách cắt
  py videdit.py assemble cut.json --out rough.mp4 [--edl rough.edl] [--res 1920x1080 --fps 25]
        # dựng danh sách cắt (nhiều nguồn được), fade âm 8 ms ở mỗi điểm cắt
  py videdit.py edl cut.json --out cut.edl                      # xuất CMX3600 để mở trong phần mềm dựng
  py videdit.py scenes final.mp4 [--threshold 0.3] [--json] [--genre short | --mood hype]
        # tìm điểm cắt cảnh, độ dài cảnh trung bình, nhịp; so với thể loại hoặc mood
  py videdit.py mood [hype]                                    # công thức dựng theo mood (nhịp, nhạc, chuyển cảnh, SFX, look)
  py videdit.py init du-an-khach-a [--mood hype --ratio 9:16]  # tạo thư mục dự án chuẩn + brief.md
  py videdit.py loudness final.mp4 [--target -14] [--out fixed.mp4]   # đo LUFS; có --out thì chuẩn hoá 2 lượt
  py videdit.py export final.mp4 --preset vertical --out reels.mp4 [--fit crop|pad|blur] [--focus 0.5] [--loudnorm]
        # preset: youtube, youtube-4k, vertical, square, feed45, web, review, master
  py videdit.py check reels.mp4 --preset vertical               # soát tệp giao so với preset

Mã thoát: 1 nếu có LỖI. Thông số nền tảng thay đổi theo thời gian - đối chiếu hướng dẫn hiện hành nơi đăng.
"""
import argparse
import json
import os
import pathlib
import re
import shutil
import statistics
import struct
import subprocess
import sys
import tempfile
from fractions import Fraction

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

FFMPEG = shutil.which("ffmpeg")
FFPROBE = shutil.which("ffprobe")

PRESETS = {
    # w, h, max_fps, crf, audio bitrate, LUFS đích, ghi chú
    "youtube": dict(w=1920, h=1080, max_fps=60, crf=17, ab="256k", lufs=-14, desc="YouTube/ Facebook ngang 16:9 1080p"),
    "youtube-4k": dict(w=3840, h=2160, max_fps=60, crf=16, ab="256k", lufs=-14, desc="YouTube 4K 16:9"),
    "vertical": dict(w=1080, h=1920, max_fps=30, crf=20, ab="192k", lufs=-14, desc="Reels/ TikTok/ Shorts dọc 9:16"),
    "square": dict(w=1080, h=1080, max_fps=30, crf=20, ab="192k", lufs=-14, desc="Bảng tin vuông 1:1"),
    "feed45": dict(w=1080, h=1350, max_fps=30, crf=20, ab="192k", lufs=-14, desc="Bảng tin dọc 4:5"),
    "web": dict(w=1280, h=720, max_fps=30, crf=23, ab="128k", lufs=-16, desc="Nhúng web, tệp nhẹ 720p"),
    "review": dict(w=960, h=540, max_fps=30, crf=28, ab="96k", lufs=None, desc="Bản duyệt nhẹ, có mã giờ đốt vào hình"),
    "master": dict(w=None, h=None, max_fps=None, crf=None, ab=None, lufs=None, desc="Bản lưu ProRes 422 HQ + PCM 24 bit"),
}
# Độ dài cảnh trung bình (giây) tham khảo theo thể loại - khoảng thường gặp, không phải luật
GENRES = {
    "ad": (1.0, 2.5, "quảng cáo ngắn"), "short": (1.0, 3.0, "clip ngắn mạng xã hội"),
    "vlog": (2.5, 6.0, "vlog/ kể chuyện"), "tutorial": (4.0, 12.0, "hướng dẫn/ màn hình"),
    "interview": (5.0, 15.0, "phỏng vấn/ nói trước máy"), "film": (3.0, 8.0, "phim/ tài liệu"),
}

# Công thức dựng theo mood - xem references/mood-recipes.md. asl = độ dài cảnh trung bình (giây) cho clip 15-90 s
MOODS = {
    "hype": dict(name="năng động, trend", asl=(0.4, 1.2), bpm=(120, 150), look="teal-orange", sfx="whoosh, impact, riser, pop",
                 cut="cắt đúng phách, dày gấp đôi khi nhạc drop", trans="cắt thẳng theo phách; whip/ zoom/ flash 2-4 khung chỉ ở điểm đổi đoạn nhạc",
                 text="1-3 chữ to, hiện trong 2-4 khung kèm pop", tips=["Cứ 8-16 phách cho một cảnh dài 1-2 giây để thở.",
                 "Speed ramp: nhanh - chậm ở khoảnh khắc chính - nhanh."]),
    "emotional": dict(name="cảm xúc, ấm áp", asl=(3.0, 7.0), bpm=(60, 90), look="warm-film", sfx="swell, nền không khí; gần như không SFX thiết kế",
                      cut="theo câu nói và hơi thở, cắt sau khi cảm xúc đã hiện trên mặt", trans="cắt thẳng; mờ chồng khi thời gian đổi",
                      text="ít chữ, phông mảnh, mờ dần 10-15 khung", tips=["Có một khoảnh khắc tắt nhạc cho câu quan trọng nhất.",
                      "Ưu tiên cảnh phản ứng, cận tay, cận mặt."]),
    "luxury": dict(name="sang trọng, cao cấp", asl=(2.5, 6.0), bpm=(70, 100), look="moody-dark", sfx="impact trầm nhẹ, swell; rất ít",
                   cut="ít cảnh, mỗi cảnh chuyển động chậm có chủ đích", trans="cắt thẳng, match cut; mờ chồng 15-25 khung khi đổi chương",
                   text="chữ nhỏ, giãn chữ rộng, nhiều khoảng trống", tips=["Không sticker, không chuyển cảnh trend, không chữ nảy.",
                   "Đen sâu, bão hoà thấp, một màu nhấn thương hiệu."]),
    "fun": dict(name="hài, meme, đời thường", asl=(0.8, 2.5), bpm=(100, 130), look="clean-pop", sfx="pop, ding, beep",
                cut="jump cut lộ, cắt ngay sau câu đùa", trans="smash cut, zoom giật 130-150%, freeze frame",
                text="phụ đề to, nhấn màu từ khoá", tips=["Không đè hiệu ứng lên chính câu đùa.",
                "Nhạc/ tiếng trend trong app thường chỉ được dùng khi đăng trong app đó."]),
    "story": dict(name="kể chuyện, tài liệu", asl=(3.0, 8.0), bpm=(70, 100), look="warm-film", sfx="roomtone, foley thật",
                  cut="theo câu chuyện (paper edit), J/L-cut là chính", trans="cắt thẳng",
                  text="tên người, địa điểm; phụ đề", tips=["Nhạc vào - ra theo đoạn, không phủ kín.",
                  "B-roll phải minh hoạ đúng điều đang nói."]),
    "tech": dict(name="công nghệ, doanh nghiệp", asl=(1.5, 3.5), bpm=(100, 120), look="cool-clean", sfx="click, pop, whoosh nhẹ",
                 cut="gọn, mỗi cảnh một thông tin, che điểm cắt bằng đồ hoạ", trans="cắt thẳng, trượt có ease",
                 text="thẻ chữ, số liệu, icon đồng bộ SFX", tips=["Một hệ chuyển động duy nhất, có quán tính.",
                 "Chữ đủ to để đọc trên điện thoại."]),
    "suspense": dict(name="hồi hộp, teaser", asl=(1.0, 4.0), bpm=(80, 110), look="moody-dark", sfx="riser, impact, beep, khoảng lặng",
                     cut="cảnh ngắn dần về cuối", trans="cắt đen, im lặng 0,5-1 s trước khi lộ diện",
                     text="ít, xuất hiện từng chữ", tips=["Chỉ lộ sản phẩm/ thông tin chính ở cuối.",
                     "Impact rơi đúng khung lộ diện."]),
    "nostalgic": dict(name="hoài niệm, kỷ niệm", asl=(2.5, 6.0), bpm=(70, 95), look="vintage-fade", sfx="swell, tiếng không khí nền",
                      cut="chậm, chèn ảnh tĩnh phóng chậm", trans="mờ chồng, light leak",
                      text="phông viết tay hoặc máy chữ, ít", tips=["Một kiểu hiệu ứng thời gian cho cả video.",
                      "Không chồng VHS + phim cháy + sọc cùng lúc."]),
}


# ----------------------------------------------------------------------------- tiện ích
def need_ff():
    if not FFMPEG or not FFPROBE:
        raise OSError("không tìm thấy ffmpeg/ ffprobe trong PATH")


def run(args):
    return subprocess.run([FFMPEG, "-hide_banner", "-nostdin", *args], capture_output=True, text=True,
                          encoding="utf-8", errors="replace")


def must(r, what):
    if r.returncode:
        raise OSError(f"ffmpeg lỗi khi {what}:\n" + "\n".join(r.stderr.strip().splitlines()[-8:]))
    return r


def probe(path):
    need_ff()
    if not os.path.isfile(path):
        raise OSError(f"không có tệp: {path}")
    r = subprocess.run([FFPROBE, "-v", "error", "-print_format", "json", "-show_format", "-show_streams", path],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        raise OSError(f"ffprobe không đọc được {path}: {r.stderr.strip()[:200]}")
    d = json.loads(r.stdout)
    v = next((s for s in d["streams"] if s["codec_type"] == "video" and s.get("disposition", {}).get("attached_pic") != 1), None)
    a = next((s for s in d["streams"] if s["codec_type"] == "audio"), None)
    info = dict(path=path, dur=float(d["format"].get("duration", 0) or 0), size=int(d["format"].get("size", 0) or 0),
                bitrate=int(d["format"].get("bit_rate", 0) or 0), container=d["format"].get("format_name", ""),
                v=None, a=None, n_audio=sum(s["codec_type"] == "audio" for s in d["streams"]))
    if v:
        rf, af = Fraction(v.get("r_frame_rate", "0/1")), Fraction(v.get("avg_frame_rate", "0/1") or "0/1")
        rot = 0
        for sd in v.get("side_data_list", []):
            if "rotation" in sd:
                rot = int(sd["rotation"])
        rot = rot or int(v.get("tags", {}).get("rotate", 0) or 0)
        w, h = v["width"], v["height"]
        if abs(rot) in (90, 270):
            w, h = h, w
        info["v"] = dict(codec=v["codec_name"], profile=v.get("profile", ""), w=w, h=h, rot=rot,
                         fps=float(rf) if rf else 0.0, avg_fps=float(af) if af else 0.0,
                         pix_fmt=v.get("pix_fmt", ""), trc=v.get("color_transfer", ""), prim=v.get("color_primaries", ""),
                         sar=v.get("sample_aspect_ratio", "1:1"), field=v.get("field_order", "progressive"),
                         bitrate=int(v.get("bit_rate", 0) or 0))
    if a:
        info["a"] = dict(codec=a["codec_name"], sr=int(a.get("sample_rate", 0) or 0), ch=a.get("channels", 0),
                         bitrate=int(a.get("bit_rate", 0) or 0))
    return info


def hms(t):
    t = max(0.0, t)
    return f"{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{t % 60:06.3f}"


def tc(t, fps):
    """Mã giờ không rớt khung (non-drop) theo số khung nguyên gần nhất."""
    base = max(1, round(fps))
    f = round(t * fps)
    return f"{f // (3600 * base):02d}:{f // (60 * base) % 60:02d}:{f // base % 60:02d}:{f % base:02d}"


def parse_time(s):
    sec = 0.0
    for p in str(s).replace(",", ".").split(":"):
        sec = sec * 60 + float(p)
    return sec


# ----------------------------------------------------------------------------- probe
def warnings_for(i):
    out, v, a = [], i["v"], i["a"]
    if not v:
        return ["không có luồng hình"]
    if v["avg_fps"] and abs(v["fps"] - v["avg_fps"]) / v["fps"] > 0.01:
        out.append(f"tốc độ khung thay đổi (VFR: danh định {v['fps']:.3f}, trung bình {v['avg_fps']:.3f}) - "
                   "quay điện thoại/ ghi màn hình hay bị; đổi về khung cố định trước khi dựng để khỏi lệch tiếng")
    if v["trc"] in ("smpte2084", "arib-std-b67"):
        out.append(f"nguồn HDR ({v['trc']}) - xuất SDR cần tone-map, script này không làm")
    if v["rot"]:
        out.append(f"có metadata xoay {v['rot']} độ - kích thước hiển thị là {v['w']}x{v['h']}")
    if v["field"] not in ("progressive", "unknown", ""):
        out.append(f"hình xen kẽ ({v['field']}) - cần khử xen kẽ (yadif/ bwdif) trước khi đăng web")
    if v["sar"] not in ("1:1", "0:1", ""):
        out.append(f"điểm ảnh không vuông (SAR {v['sar']})")
    if v["pix_fmt"] and "420" not in v["pix_fmt"] and v["codec"] in ("h264", "hevc"):
        out.append(f"định dạng điểm ảnh {v['pix_fmt']} - nhiều trình phát chỉ đọc yuv420p")
    if not a:
        out.append("không có âm thanh")
    else:
        if a["sr"] not in (48000, 44100):
            out.append(f"tần số lấy mẫu âm {a['sr']} Hz - chuẩn video là 48000 Hz")
        if a["ch"] == 1:
            out.append("âm thanh mono - phần lớn nền tảng muốn stereo")
    return out


def cmd_probe(a):
    i = probe(a.file)
    if a.json:
        print(json.dumps(i, ensure_ascii=False, indent=2))
        return 0
    v, au = i["v"], i["a"]
    print(f"{os.path.basename(a.file)}   {hms(i['dur'])}   {i['size'] / 1e6:.1f} MB   {i['bitrate'] / 1e6:.2f} Mb/s   [{i['container'].split(',')[0]}]")
    if v:
        ratio = v["w"] / v["h"]
        print(f"Hình: {v['codec']} {v['profile']}  {v['w']}x{v['h']} ({ratio:.3f}:1)  {v['fps']:.3f} fps  {v['pix_fmt']}  "
              f"{v['trc'] or 'chưa gắn nhãn màu'}")
    if au:
        print(f"Tiếng: {au['codec']}  {au['sr']} Hz  {au['ch']} kênh  {au['bitrate'] / 1000:.0f} kb/s  ({i['n_audio']} luồng)")
    for w in warnings_for(i):
        print("CẢNH BÁO: " + w)
    return 0


# ----------------------------------------------------------------------------- danh sách cắt
def save_cutlist(path, title, fps, clips):
    base = pathlib.Path(path).resolve().parent
    for c in clips:
        try:
            c["src"] = str(pathlib.Path(c["src"]).resolve().relative_to(base)).replace("\\", "/")
        except ValueError:
            c["src"] = str(pathlib.Path(c["src"]).resolve()).replace("\\", "/")
        c["in"], c["out"] = round(c["in"], 3), round(c["out"], 3)
    pathlib.Path(path).write_text(json.dumps(dict(title=title, fps=fps, clips=clips), ensure_ascii=False, indent=1),
                                  encoding="utf-8")


def load_cutlist(path):
    d = json.loads(pathlib.Path(path).read_text(encoding="utf-8-sig"))
    base = pathlib.Path(path).resolve().parent
    clips = []
    for n, c in enumerate(d["clips"], 1):
        src = pathlib.Path(c["src"])
        src = src if src.is_absolute() else base / src
        cin, cout = parse_time(c["in"]), parse_time(c["out"])
        if cout <= cin:
            raise ValueError(f"clip {n}: out ({cout}) không sau in ({cin})")
        if not src.is_file():
            raise OSError(f"clip {n}: không có tệp nguồn {src}")
        clips.append(dict(src=str(src), **{"in": cin, "out": cout}, note=c.get("note", "")))
    if not clips:
        raise ValueError("danh sách cắt rỗng")
    return d.get("title") or pathlib.Path(path).stem, d.get("fps"), clips


def cmd_silence(a):
    i = probe(a.file)
    if not i["a"]:
        print("Tệp không có âm thanh.")
        return 1
    r = must(run(["-i", a.file, "-vn", "-af", f"silencedetect=noise={a.noise}dB:d={a.min}", "-f", "null", "-"]),
             "dò khoảng lặng")
    starts = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", r.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: (-?[\d.]+)", r.stderr)]
    if len(ends) < len(starts):
        ends.append(i["dur"])
    sil = [(max(0.0, s), min(i["dur"], e)) for s, e in zip(starts, ends) if e > s]
    keeps, cur = [], 0.0
    for s, e in sil:
        ks, ke = (cur - a.pad if cur > 0 else 0.0), s + a.pad
        if ke - max(0.0, ks) >= a.min_keep and s > cur:
            keeps.append([max(0.0, ks), min(i["dur"], ke)])
        cur = e
    if i["dur"] - cur > 0.05:
        keeps.append([max(0.0, cur - a.pad if cur > 0 else 0.0), i["dur"]])
    merged = []
    for k in keeps:
        if merged and k[0] <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], k[1])
        else:
            merged.append(k)
    kept = sum(e - s for s, e in merged)
    print(f"{len(sil)} khoảng lặng (dưới {a.noise} dB, dài >= {a.min}s), tổng {sum(e - s for s, e in sil):.1f}s")
    print(f"Giữ {len(merged)} đoạn = {kept:.1f}s / {i['dur']:.1f}s ({kept / i['dur'] * 100:.0f}%), bỏ {i['dur'] - kept:.1f}s")
    if a.out:
        fps = i["v"]["fps"] if i["v"] else 25
        save_cutlist(a.out, pathlib.Path(a.file).stem + " - cắt lặng", round(fps, 3),
                     [dict(src=a.file, **{"in": s, "out": e}) for s, e in merged])
        print(f"Ghi {a.out} - xem lại rồi: assemble {a.out} --out ra.mp4")
    else:
        for s, e in sil[:40]:
            print(f"  lặng {hms(s)} -> {hms(e)}  ({e - s:.2f}s)")
    return 0


SRT_TIME = re.compile(r"((?:\d+:)?\d{1,2}:\d{2}[,.]\d{1,3})\s*-->\s*((?:\d+:)?\d{1,2}:\d{2}[,.]\d{1,3})")


def read_srt(path):
    raw = pathlib.Path(path).read_bytes()
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeError:
        text = raw.decode("utf-16", errors="replace")
    cues = []
    for block in re.split(r"\n\s*\n", text.replace("\r\n", "\n")):
        lines = block.split("\n")
        ti = next((k for k, l in enumerate(lines) if SRT_TIME.search(l)), None)
        if ti is None:
            continue
        m = SRT_TIME.search(lines[ti])
        cues.append((parse_time(m.group(1)), parse_time(m.group(2)), " ".join(lines[ti + 1:]).strip()))
    return cues


def parse_ranges(spec, n):
    picked = []
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        lo, _, hi = part.partition("-")
        lo, hi = int(lo), int(hi or lo)
        if not (1 <= lo <= hi <= n):
            raise ValueError(f"khoảng {part} ngoài 1-{n}")
        picked.append((lo, hi))
    return picked


def cmd_paper(a):
    cues = read_srt(a.srt)
    if not cues:
        print("Không đọc được cue nào trong SRT.")
        return 1
    if not a.keep:
        for n, (s, e, t) in enumerate(cues, 1):
            print(f"{n:>4}  {hms(s)}  {e - s:5.1f}s  {t}")
        print("\nChọn câu bằng --keep, ví dụ --keep 1-5,9,12-20 (thứ tự ghi là thứ tự dựng).")
        return 0
    dur = probe(a.src)["dur"]
    clips = []
    for lo, hi in parse_ranges(a.keep, len(cues)):
        seg = cues[lo - 1:hi]
        cur_s, cur_e, texts = seg[0][0], seg[0][1], [seg[0][2]]
        for s, e, t in seg[1:]:
            if s - cur_e <= a.join:                # câu liền nhau: giữ nguyên nhịp nói
                cur_e = e
                texts.append(t)
            else:
                clips.append((cur_s, cur_e, " ".join(texts)))
                cur_s, cur_e, texts = s, e, [t]
        clips.append((cur_s, cur_e, " ".join(texts)))
    out = [dict(src=a.src, **{"in": max(0.0, s - a.pad), "out": min(dur, e + a.pad)}, note=t[:80]) for s, e, t in clips]
    total = sum(c["out"] - c["in"] for c in out)
    fps = probe(a.src)["v"]["fps"]
    save_cutlist(a.out, pathlib.Path(a.srt).stem + " - dựng giấy", round(fps, 3), out)
    print(f"{len(out)} clip, tổng {total:.1f}s -> {a.out}")
    return 0


def edl_text(title, fps, clips):
    lines = [f"TITLE: {title}", "FCM: NON-DROP FRAME", ""]
    rec = 3600.0                                    # bản dựng bắt đầu ở 01:00:00:00 theo thông lệ
    for n, c in enumerate(clips, 1):
        d = c["out"] - c["in"]
        lines.append(f"{n:03d}  AX       AA/V  C        {tc(c['in'], fps)} {tc(c['out'], fps)} {tc(rec, fps)} {tc(rec + d, fps)}")
        lines.append(f"* FROM CLIP NAME: {os.path.basename(c['src'])}")
        if c.get("note"):
            lines.append(f"* COMMENT: {c['note']}")
        rec += d
    return "\n".join(lines) + "\n"


def cmd_edl(a):
    title, fps, clips = load_cutlist(a.cutlist)
    fps = a.fps or fps or probe(clips[0]["src"])["v"]["fps"]
    pathlib.Path(a.out).write_text(edl_text(title, fps, clips), encoding="utf-8")
    print(f"{len(clips)} sự kiện, {fps:g} fps (mã giờ không rớt khung) -> {a.out}")
    if abs(fps - round(fps)) > 0.01:
        print("LƯU Ý: fps lẻ (23,976/ 29,97) - mã giờ tính theo số khung; kiểm lại vài điểm cắt sau khi nhập.")
    return 0


def cmd_assemble(a):
    title, fps0, clips = load_cutlist(a.cutlist)
    srcs = list(dict.fromkeys(c["src"] for c in clips))
    infos = {s: probe(s) for s in srcs}
    first = infos[srcs[0]]["v"]
    if a.res:
        W, H = (int(x) for x in a.res.lower().split("x"))
    else:
        W, H = first["w"], first["h"]
    fps = a.fps or fps0 or first["fps"]
    has_audio = all(infos[s]["a"] for s in srcs)
    if not has_audio:
        print("CẢNH BÁO: có nguồn không có âm thanh - bản dựng sẽ không có tiếng.")
    for n, c in enumerate(clips, 1):
        if c["out"] > infos[c["src"]]["dur"] + 0.05:
            print(f"CẢNH BÁO: clip {n} out {c['out']:.2f}s vượt độ dài nguồn {infos[c['src']]['dur']:.2f}s")
    args, parts, labels = [], [], ""
    for k, c in enumerate(clips):
        d = c["out"] - c["in"]
        args += ["-ss", f"{c['in']:.3f}", "-t", f"{d:.3f}", "-i", c["src"]]
        parts.append(f"[{k}:v]scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2,"
                     f"setsar=1,fps={fps:g},setpts=PTS-STARTPTS[v{k}]")
        labels += f"[v{k}]"
        if has_audio:
            f = min(0.008, d / 4)
            parts.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,asetpts=PTS-STARTPTS,"
                         f"afade=t=in:d={f:.3f},afade=t=out:st={d - f:.3f}:d={f:.3f}[a{k}]")
            labels += f"[a{k}]"
    parts.append(f"{labels}concat=n={len(clips)}:v=1:a={1 if has_audio else 0}[v]" + ("[a]" if has_audio else ""))
    graph = ";\n".join(parts)
    enc = ["-map", "[v]"] + (["-map", "[a]", "-c:a", "aac", "-b:a", "256k"] if has_audio else []) + \
          ["-c:v", "libx264", "-crf", str(a.crf), "-preset", "medium", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
           "-y", a.out]
    with tempfile.TemporaryDirectory() as tmp:
        gf = os.path.join(tmp, "graph.txt")
        pathlib.Path(gf).write_text(graph, encoding="utf-8")
        r = run(args + ["-/filter_complex", gf] + enc)
        if r.returncode:                           # ffmpeg cũ (< 7): tuỳ chọn tên khác
            r = run(args + ["-filter_complex_script", gf] + enc)
        must(r, "dựng danh sách cắt")
    total = sum(c["out"] - c["in"] for c in clips)
    print(f"Dựng {len(clips)} clip từ {len(srcs)} nguồn, {total:.1f}s, {W}x{H} {fps:g} fps -> {a.out}")
    if a.edl:
        pathlib.Path(a.edl).write_text(edl_text(title, fps, clips), encoding="utf-8")
        print(f"EDL -> {a.edl}")
    return 0


# ----------------------------------------------------------------------------- nhịp dựng
def cmd_scenes(a):
    i = probe(a.file)
    r = must(run(["-i", a.file, "-an", "-vf", f"scale=320:-2,select='gt(scene,{a.threshold})',showinfo", "-f", "null", "-"]),
             "dò điểm cắt cảnh")
    cuts = sorted(float(x) for x in re.findall(r"pts_time:([\d.]+)", r.stderr))
    edges = [0.0] + [c for c in cuts if 0.2 < c < i["dur"] - 0.2] + [i["dur"]]
    shots = [e - s for s, e in zip(edges, edges[1:]) if e - s > 0]
    asl, med = statistics.mean(shots), statistics.median(shots)
    res = dict(duration=round(i["dur"], 3), cuts=[round(c, 3) for c in edges[1:-1]], shots=len(shots), asl=round(asl, 2),
               median=round(med, 2), shortest=round(min(shots), 2), longest=round(max(shots), 2),
               cuts_per_min=round((len(shots) - 1) / i["dur"] * 60, 1))
    if a.mood:
        lo, hi = MOODS[a.mood]["asl"]
        res["mood"] = dict(name=a.mood, asl_range=[lo, hi], verdict="ok" if lo <= asl <= hi else ("fast" if asl < lo else "slow"))
    if a.json:
        print(json.dumps(res, ensure_ascii=False, indent=1))
        return 0
    print(f"{res['shots']} cảnh trong {hms(i['dur'])}  |  {res['cuts_per_min']} lần cắt/ phút")
    print(f"Độ dài cảnh: trung bình {asl:.2f}s, trung vị {med:.2f}s, ngắn nhất {min(shots):.2f}s, dài nhất {max(shots):.2f}s")
    bins = [(0, 1), (1, 2), (2, 4), (4, 8), (8, 15), (15, 1e9)]
    for lo, hi in bins:
        n = sum(lo <= s < hi for s in shots)
        label = f"{lo}-{hi}s" if hi < 1e9 else f">{lo}s"
        print(f"  {label:>7} {'#' * round(n / len(shots) * 40):<40} {n}")
    if a.genre:
        lo, hi, name = GENRES[a.genre]
        verdict = "trong khoảng thường gặp" if lo <= asl <= hi else ("nhanh hơn thường gặp" if asl < lo else "chậm hơn thường gặp")
        print(f"So với {name} ({lo:g}-{hi:g}s/ cảnh): {verdict}. Đây là mốc tham khảo, không phải luật.")
    if a.mood:
        m = MOODS[a.mood]
        lo, hi = m["asl"]
        verdict = "đúng nhịp" if lo <= asl <= hi else ("nhanh hơn" if asl < lo else "chậm hơn")
        print(f"So với mood '{a.mood}' - {m['name']} ({lo:g}-{hi:g}s/ cảnh): {verdict}.")
        if asl > hi:
            print(f"  Gợi ý: {m['cut']}.")
        elif asl < lo:
            print("  Gợi ý: giữ cảnh lâu hơn, bớt cắt; mood này cần thời gian để thấm.")
        for t in m["tips"]:
            print(f"  Nhắc: {t}")
        if a.mood == "suspense" and len(shots) >= 4:
            half = len(shots) // 2
            if statistics.mean(shots[half:]) >= statistics.mean(shots[:half]):
                print("  LƯU Ý: nửa sau không ngắn hơn nửa đầu - teaser hồi hộp nên cắt ngắn dần về cuối.")
    first = shots[0]
    if first > max(4.0, asl * 2):
        print(f"LƯU Ý: cảnh mở đầu dài {first:.1f}s - với video mạng xã hội, 3 giây đầu cần có thay đổi hình hoặc chữ.")
    long_ix = [k for k, s in enumerate(shots) if s > max(15, asl * 4)]
    for k in long_ix[:5]:
        print(f"LƯU Ý: cảnh dài {shots[k]:.1f}s tại {hms(edges[k])} - cân nhắc chèn B-roll/ đổi cỡ cảnh/ chữ.")
    print("Phát hiện dựa trên thay đổi hình giữa hai khung: chuyển cảnh mờ dần, cắt giữa hai cảnh giống nhau có thể sót; "
          "chớp sáng, lia máy nhanh có thể bị tính thừa. Chỉnh --threshold (0,2 nhạy hơn, 0,4 chặt hơn).")
    return 0


def cmd_mood(a):
    if not a.name:
        print("Mood có sẵn (xem references/mood-recipes.md):")
        for k, m in MOODS.items():
            print(f"  {k:<10} {m['name']:<26} cảnh {m['asl'][0]:g}-{m['asl'][1]:g}s  nhạc {m['bpm'][0]}-{m['bpm'][1]} BPM  look {m['look']}")
        return 0
    m = MOODS[a.name]
    if a.json:
        print(json.dumps(dict(mood=a.name, **m), ensure_ascii=False, indent=1))
        return 0
    print(f"Mood: {a.name} - {m['name']}")
    print(f"  Độ dài cảnh TB : {m['asl'][0]:g}-{m['asl'][1]:g} giây")
    print(f"  Nhạc           : {m['bpm'][0]}-{m['bpm'][1]} BPM")
    print(f"  Cắt            : {m['cut']}")
    print(f"  Chuyển cảnh    : {m['trans']}")
    print(f"  Chữ            : {m['text']}")
    print(f"  Hiệu ứng tiếng : {m['sfx']}")
    print(f"  Look màu       : {m['look']}")
    for t in m["tips"]:
        print(f"  Nhắc           : {t}")
    print("Lệnh gợi ý (chạy từ thư mục skills/):")
    print(f"  py color-grading/scripts/gradekit.py lut --look {m['look']} --out {a.name}.cube")
    first_sfx = m["sfx"].split(",")[0].split()[0]
    if first_sfx in ("whoosh", "riser", "impact", "pop", "click", "ding", "beep", "swell", "roomtone"):
        print(f"  py sound-design/scripts/soundkit.py sfx {first_sfx}")
    print("  py sound-design/scripts/soundkit.py beats nhac.mp3            # kiểm BPM nhạc")
    print(f"  py video-editing/scripts/videdit.py scenes tinh.mp4 --mood {a.name}   # kiểm nhịp sau khi dựng")
    return 0


BRIEF_TEMPLATE = """# Brief - {title}

| Mục | Nội dung |
|---|---|
| Mục đích, người xem | |
| Nơi đăng | |
| Tỉ lệ khung | {ratio} |
| Độ dài | |
| Mood | {mood} |
| Video mẫu khách thích / không thích | |
| Một thông điệp | |
| Một lời kêu gọi | |
| Nhạc (nguồn, giấy phép) | |
| Chữ chính thức (tên, giá, ưu đãi, liên hệ) | dán bản khách gửi, không gõ lại |
| Logo, phông, màu | |
| Số vòng duyệt, hạn phản hồi của khách | |
| Hạn giao, các bản cần giao | |

## Đã chốt với khách
- 

## Ghi chú sửa theo vòng (mã giờ - nội dung - xong?)
### Vòng 1
- 
"""


def cmd_init(a):
    root = pathlib.Path(a.dir)
    dirs = ["00_brief", "01_footage", "02_audio/music", "02_audio/sfx", "02_audio/vo", "03_graphics", "04_project",
            "05_review", "06_export"]
    for d in dirs:
        (root / d).mkdir(parents=True, exist_ok=True)
    brief = root / "00_brief" / "brief.md"
    if brief.exists():
        print(f"Đã có {brief} - giữ nguyên.")
    else:
        mood = a.mood or ""
        if a.mood:
            m = MOODS[a.mood]
            mood = (f"{a.mood} - {m['name']}: cảnh {m['asl'][0]:g}-{m['asl'][1]:g}s, nhạc {m['bpm'][0]}-{m['bpm'][1]} BPM, "
                    f"look {m['look']}")
        brief.write_text(BRIEF_TEMPLATE.format(title=root.name, ratio=a.ratio or "", mood=mood), encoding="utf-8")
        print(f"Tạo {brief}")
    print(f"Thư mục dự án: {root.resolve()}")
    for d in dirs:
        print(f"  {d}/")
    print("Tiếp theo: điền brief.md, gửi khách xác nhận; chép tư liệu vào 01_footage rồi chạy probe.")
    return 0


# ----------------------------------------------------------------------------- âm lượng
def measure_loudness(path, target=-14.0, tp=-1.0):
    r = must(run(["-i", path, "-vn", "-af", f"loudnorm=I={target}:TP={tp}:LRA=11:print_format=json", "-f", "null", "-"]),
             "đo âm lượng")
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr, re.S)
    if not m:
        raise OSError("không đọc được kết quả loudnorm")
    return json.loads(m.group(0))


def loudnorm_filter(m, target, tp):
    return (f"loudnorm=I={target}:TP={tp}:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
            f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")


def cmd_loudness(a):
    i = probe(a.file)
    if not i["a"]:
        print("Tệp không có âm thanh.")
        return 1
    m = measure_loudness(a.file, a.target, a.tp)
    if "inf" in str(m["input_i"]):
        print("Âm thanh im lặng hoàn toàn - không đo được.")
        return 1
    I, TP, LRA = float(m["input_i"]), float(m["input_tp"]), float(m["input_lra"])
    print(f"Âm lượng tích hợp {I:.1f} LUFS | đỉnh thật {TP:.1f} dBTP | dải động LRA {LRA:.1f} LU   (đích {a.target:g} LUFS, đỉnh <= {a.tp:g})")
    diff = I - a.target
    if abs(diff) <= 1.0 and TP <= a.tp + 0.1:
        print("Đạt (lệch trong ±1 LU).")
    else:
        if abs(diff) > 1.0:
            print(f"Lệch {diff:+.1f} LU so với đích: {'to quá - nền tảng sẽ tự hạ' if diff > 0 else 'nhỏ quá - người xem phải vặn to'}.")
        if TP > a.tp + 0.1:
            print(f"Đỉnh thật {TP:.1f} dBTP vượt {a.tp:g} - dễ méo sau khi nén lại.")
    if a.out:
        must(run(["-i", a.file, "-af", loudnorm_filter(m, a.target, a.tp), "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
                  "-ar", "48000", "-movflags", "+faststart", "-y", a.out]), "chuẩn hoá âm lượng")
        m2 = measure_loudness(a.out, a.target, a.tp)
        print(f"Đã chuẩn hoá -> {a.out}: {float(m2['input_i']):.1f} LUFS, đỉnh {float(m2['input_tp']):.1f} dBTP (hình giữ nguyên, tiếng mã hoá lại AAC)")
        if abs(float(m2["input_i"]) - a.target) > 1.0:
            print("Chưa tới đích: bản thu có đỉnh cao so với mức trung bình. Nén/ giới hạn đỉnh (compressor, limiter) khi trộn rồi đo lại.")
    return 0


# ----------------------------------------------------------------------------- xuất
def find_font():
    for p in (r"C:\Windows\Fonts\arial.ttf", "/System/Library/Fonts/Supplemental/Arial.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if os.path.isfile(p):
            return p.replace("\\", "/").replace(":", "\\:")
    return None


def cmd_export(a):
    i = probe(a.file)
    v = i["v"]
    if not v:
        print("Tệp không có hình.")
        return 1
    for w in warnings_for(i):
        print("CẢNH BÁO: " + w)
    P = PRESETS[a.preset]
    if a.preset == "master":
        args = ["-i", a.file, "-c:v", "prores_ks", "-profile:v", "3", "-pix_fmt", "yuv422p10le", "-vendor", "apl0"]
        args += (["-c:a", "pcm_s24le", "-ar", "48000"] if i["a"] else ["-an"]) + ["-y", a.out]
        if not a.out.lower().endswith(".mov"):
            print("LỖI: bản master ProRes cần đuôi .mov")
            return 1
        must(run(args), "xuất master")
        print(f"Master ProRes 422 HQ -> {a.out} ({os.path.getsize(a.out) / 1e6:.0f} MB)")
        return 0
    W, H = P["w"], P["h"]
    src_ar, dst_ar = v["w"] / v["h"], W / H
    same = abs(src_ar - dst_ar) < 0.01
    fit = "pad" if same else a.fit
    fx, fy = min(1.0, max(0.0, a.focus)), min(1.0, max(0.0, a.focus_y))
    if fit == "crop":
        chain = f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}:(iw-{W})*{fx}:(ih-{H})*{fy}"
        lost = 1 - (min(src_ar, dst_ar) / max(src_ar, dst_ar))
        print(f"Cắt khung {v['w']}x{v['h']} -> {W}x{H}: mất {lost * 100:.0f}% diện tích hình (tâm ngang {fx:g}, dọc {fy:g}).")
    elif fit == "blur":
        chain = (f"[0:v]split[bg0][fg0];[bg0]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
                 f"boxblur=24:4,eq=brightness=-0.08[bg];[fg0]scale={W}:{H}:force_original_aspect_ratio=decrease[fg];"
                 f"[bg][fg]overlay=(W-w)/2:(H-h)/2")
    else:
        chain = f"[0:v]scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2"
        if not same:
            print(f"Thêm viền đen để giữ trọn khung {v['w']}x{v['h']} trong {W}x{H}.")
    fps = v["fps"]
    if P["max_fps"] and fps > P["max_fps"] + 0.5:
        fps = fps / 2 if abs(fps / 2 - P["max_fps"]) < 1 else P["max_fps"]
        print(f"Hạ tốc độ khung {v['fps']:g} -> {fps:g} fps.")
    chain += f",setsar=1,fps={fps:g}"
    if a.preset == "review" or a.timecode:
        font = find_font()
        ff = f"fontfile='{font}':" if font else ""
        fs = max(16, H // 28)
        chain += (f",drawtext={ff}timecode='00\\:00\\:00\\:00':rate={fps:g}:fontsize={fs}:fontcolor=white:box=1:"
                  f"boxcolor=black@0.55:boxborderw=6:x=(w-tw)/2:y=h-th-{fs}")
        if a.label:
            safe = re.sub(r"[^\w .\-]", "", a.label)
            chain += (f",drawtext={ff}text='{safe}':fontsize={fs}:fontcolor=white@0.8:box=1:boxcolor=black@0.4:"
                      f"boxborderw=6:x={fs}:y={fs}")
    chain += "[v]"
    args = ["-i", a.file, "-filter_complex", chain, "-map", "[v]"]
    if i["a"]:
        args += ["-map", "0:a:0", "-c:a", "aac", "-b:a", P["ab"], "-ar", "48000", "-ac", "2"]
        if a.loudnorm and P["lufs"] is not None:
            m = measure_loudness(a.file, P["lufs"], -1.0)
            if "inf" not in str(m["input_i"]):
                args += ["-af", loudnorm_filter(m, P["lufs"], -1.0)]
                print(f"Âm lượng {float(m['input_i']):.1f} -> {P['lufs']} LUFS.")
    crf = a.crf if a.crf is not None else P["crf"]
    args += ["-c:v", "libx264", "-preset", a.speed, "-crf", str(crf), "-profile:v", "high", "-pix_fmt", "yuv420p",
             "-bf", "2", "-g", str(max(12, round(fps * 2))), "-color_primaries", "bt709", "-color_trc", "bt709",
             "-colorspace", "bt709", "-movflags", "+faststart", "-y", a.out]
    must(run(args), "xuất")
    o = probe(a.out)
    print(f"{P['desc']} -> {a.out}: {o['v']['w']}x{o['v']['h']} {o['v']['fps']:g} fps, {hms(o['dur'])}, "
          f"{o['size'] / 1e6:.1f} MB ({o['bitrate'] / 1e6:.1f} Mb/s)")
    return 0


# ----------------------------------------------------------------------------- soát tệp giao
def moov_first(path):
    """True nếu 'moov' đứng trước 'mdat' (phát được ngay khi đang tải); None nếu không phải MP4/MOV."""
    try:
        with open(path, "rb") as f:
            size = os.path.getsize(path)
            pos, order = 0, []
            while pos + 8 <= size and len(order) < 12:
                f.seek(pos)
                n, typ = struct.unpack(">I4s", f.read(8))
                if n == 1:
                    n = struct.unpack(">Q", f.read(8))[0]
                elif n == 0:
                    n = size - pos
                if n < 8:
                    break
                order.append(typ)
                pos += n
        if b"moov" in order and b"mdat" in order:
            return order.index(b"moov") < order.index(b"mdat")
    except (OSError, struct.error):
        pass
    return None


def cmd_check(a):
    i = probe(a.file)
    P = PRESETS[a.preset]
    v, au = i["v"], i["a"]
    rows = []

    def add(level, msg):
        rows.append((level, msg))

    if not v:
        add("LỖI", "không có luồng hình")
    else:
        if P["w"]:
            if (v["w"], v["h"]) == (P["w"], P["h"]):
                add("ĐẠT", f"khung {v['w']}x{v['h']}")
            elif abs(v["w"] / v["h"] - P["w"] / P["h"]) < 0.01:
                add("CẢNH", f"khung {v['w']}x{v['h']} đúng tỉ lệ nhưng khác cỡ đích {P['w']}x{P['h']}")
            else:
                add("LỖI", f"khung {v['w']}x{v['h']} sai tỉ lệ so với {P['w']}x{P['h']} - nền tảng sẽ thêm viền hoặc cắt")
        if a.preset != "master":
            add("ĐẠT" if v["codec"] in ("h264", "hevc") else "CẢNH", f"mã hình {v['codec']} {v['profile']}")
            add("ĐẠT" if v["pix_fmt"] == "yuv420p" else "CẢNH",
                f"điểm ảnh {v['pix_fmt']}" + ("" if v["pix_fmt"] == "yuv420p" else " - an toàn nhất là yuv420p (8 bit)"))
        if P["max_fps"] and v["fps"] > P["max_fps"] + 0.5:
            add("CẢNH", f"{v['fps']:g} fps cao hơn mức preset {P['max_fps']} fps")
        else:
            add("ĐẠT", f"{v['fps']:g} fps")
        for w in warnings_for(i):
            if "âm" not in w and "Hz" not in w and "mono" not in w:
                add("CẢNH", w)
    if not au:
        add("CẢNH", "không có âm thanh (đúng nếu chủ ý)")
    else:
        add("ĐẠT" if au["sr"] == 48000 else "CẢNH", f"âm {au['codec']} {au['sr']} Hz {au['ch']} kênh")
        if au["ch"] == 1:
            add("CẢNH", "âm thanh mono")
        if P["lufs"] is not None:
            m = measure_loudness(a.file, P["lufs"], -1.0)
            if "inf" in str(m["input_i"]):
                add("CẢNH", "âm thanh im lặng hoàn toàn")
            else:
                I, TP = float(m["input_i"]), float(m["input_tp"])
                add("ĐẠT" if abs(I - P["lufs"]) <= 1.5 else "CẢNH", f"âm lượng {I:.1f} LUFS (đích {P['lufs']})")
                add("ĐẠT" if TP <= -0.9 else "CẢNH", f"đỉnh thật {TP:.1f} dBTP (nên <= -1)")
        r = run(["-t", "5", "-i", a.file, "-vn", "-af", "silencedetect=noise=-50dB:d=0.4", "-f", "null", "-"])
        s0 = re.search(r"silence_start: (-?[\d.]+)", r.stderr)
        e0 = re.search(r"silence_end: ([\d.]+)", r.stderr)
        if s0 and float(s0.group(1)) <= 0.05:
            add("CẢNH", f"im lặng ở đầu {float(e0.group(1)) if e0 else 5:.1f}s")
    if v:
        r = run(["-t", "3", "-i", a.file, "-an", "-vf", "blackdetect=d=0.08:pix_th=0.10", "-f", "null", "-"])
        b = re.search(r"black_start:([\d.]+) black_end:([\d.]+)", r.stderr)
        if b and float(b.group(1)) <= 0.05:
            add("CẢNH", f"khung đen ở đầu {float(b.group(2)):.2f}s - khung đầu thường là ảnh xem trước; mạng xã hội mất hook")
        else:
            add("ĐẠT", "không có khung đen ở đầu")
        if i["dur"] > 4:
            r = run(["-sseof", "-3", "-i", a.file, "-an", "-vf", "blackdetect=d=0.5:pix_th=0.10", "-f", "null", "-"])
            b = re.search(r"black_start:([\d.]+) black_end:([\d.]+)", r.stderr)
            if b and float(b.group(2)) - float(b.group(1)) > 1.0:
                add("CẢNH", f"đen ở cuối {float(b.group(2)) - float(b.group(1)):.1f}s - cắt bớt nếu không chủ ý")
    mf = moov_first(a.file)
    if mf is True:
        add("ĐẠT", "faststart (moov ở đầu tệp)")
    elif mf is False:
        add("CẢNH", "moov ở cuối tệp - web phải tải hết mới phát; xuất lại với -movflags +faststart")
    add("GHI", f"dài {hms(i['dur'])}, {i['size'] / 1e6:.1f} MB, {i['bitrate'] / 1e6:.2f} Mb/s")
    print(f"Soát {os.path.basename(a.file)} theo preset {a.preset} ({P['desc']})")
    for level, msg in rows:
        print(f"[{level:<4}] {msg}")
    n_err, n_warn = sum(l == "LỖI" for l, _ in rows), sum(l == "CẢNH" for l, _ in rows)
    print(f"\n{n_err} lỗi, {n_warn} cảnh báo. Script không xem được nội dung: vẫn phải xem hết tệp bằng mắt và tai trước khi giao.")
    return 1 if n_err else 0


# ----------------------------------------------------------------------------- CLI
def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("probe"); p.add_argument("file"); p.add_argument("--json", action="store_true"); p.set_defaults(fn=cmd_probe)
    p = sub.add_parser("silence"); p.add_argument("file"); p.add_argument("--out")
    p.add_argument("--noise", type=float, default=-35.0, help="ngưỡng dB coi là lặng (mặc định -35)")
    p.add_argument("--min", type=float, default=0.5, help="khoảng lặng ngắn nhất tính (giây)")
    p.add_argument("--pad", type=float, default=0.12, help="chừa lại ở mỗi đầu đoạn nói (giây)")
    p.add_argument("--min-keep", dest="min_keep", type=float, default=0.25); p.set_defaults(fn=cmd_silence)
    p = sub.add_parser("paper"); p.add_argument("srt"); p.add_argument("--src"); p.add_argument("--keep"); p.add_argument("--out")
    p.add_argument("--pad", type=float, default=0.15); p.add_argument("--join", type=float, default=0.6,
                                                                       help="nối hai câu liền nhau nếu cách nhau <= giây này")
    p.set_defaults(fn=cmd_paper)
    p = sub.add_parser("assemble"); p.add_argument("cutlist"); p.add_argument("--out", required=True); p.add_argument("--edl")
    p.add_argument("--res"); p.add_argument("--fps", type=float); p.add_argument("--crf", type=int, default=18)
    p.set_defaults(fn=cmd_assemble)
    p = sub.add_parser("edl"); p.add_argument("cutlist"); p.add_argument("--out", required=True); p.add_argument("--fps", type=float)
    p.set_defaults(fn=cmd_edl)
    p = sub.add_parser("scenes"); p.add_argument("file"); p.add_argument("--threshold", type=float, default=0.3)
    p.add_argument("--genre", choices=list(GENRES)); p.add_argument("--mood", choices=list(MOODS))
    p.add_argument("--json", action="store_true"); p.set_defaults(fn=cmd_scenes)
    p = sub.add_parser("mood"); p.add_argument("name", nargs="?", choices=list(MOODS)); p.add_argument("--json", action="store_true")
    p.set_defaults(fn=cmd_mood)
    p = sub.add_parser("init"); p.add_argument("dir"); p.add_argument("--mood", choices=list(MOODS)); p.add_argument("--ratio")
    p.set_defaults(fn=cmd_init)
    p = sub.add_parser("loudness"); p.add_argument("file"); p.add_argument("--target", type=float, default=-14.0)
    p.add_argument("--tp", type=float, default=-1.0); p.add_argument("--out"); p.set_defaults(fn=cmd_loudness)
    p = sub.add_parser("export"); p.add_argument("file"); p.add_argument("--preset", choices=list(PRESETS), required=True)
    p.add_argument("--out", required=True); p.add_argument("--fit", choices=("crop", "pad", "blur"), default="crop")
    p.add_argument("--focus", type=float, default=0.5, help="tâm ngang khi cắt khung, 0 trái - 1 phải")
    p.add_argument("--focus-y", dest="focus_y", type=float, default=0.5, help="tâm dọc khi cắt khung, 0 trên - 1 dưới")
    p.add_argument("--loudnorm", action="store_true", help="chuẩn hoá âm lượng về đích của preset (2 lượt)")
    p.add_argument("--timecode", action="store_true", help="đốt mã giờ vào hình"); p.add_argument("--label", help="chữ góc trên (vd DUYET v2)")
    p.add_argument("--crf", type=int); p.add_argument("--speed", default="slow", help="preset x264: medium, slow, slower…")
    p.set_defaults(fn=cmd_export)
    p = sub.add_parser("check"); p.add_argument("file"); p.add_argument("--preset", choices=list(PRESETS), required=True)
    p.set_defaults(fn=cmd_check)
    a = ap.parse_args()
    try:
        if a.cmd == "paper" and a.keep and not (a.src and a.out):
            raise ValueError("paper --keep cần --src và --out")
        sys.exit(a.fn(a))
    except (OSError, ValueError, KeyError) as e:
        print(f"Lỗi: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
