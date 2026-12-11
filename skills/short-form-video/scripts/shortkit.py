#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""shortkit - công cụ cho video ngắn dọc (TikTok, Reels, Shorts).

Lệnh:
  plan      soát kịch bản JSON: hook, nhịp, tốc độ lời, chữ trên hình, CTA, thời lượng -> bảng nhịp
  safezone  vẽ khung vùng an toàn 1080x1920 (SVG/ PNG) và kiểm hộp chữ có bị giao diện che không
  pace      đo nhịp video đã dựng: cắt đầu tiên, độ dài cảnh, 3 giây đầu, khung đen/ lặng đầu clip, thông số tệp
  reframe   chuyển ngang -> dọc 9:16: cắt có lia theo mốc thời gian, hoặc nền mờ, hoặc thêm viền
  sheet     bảng khung hình: 3 giây đầu (hook) + toàn bộ video, có thể phủ vùng an toàn

Cần: Python 3.8+ (thư viện chuẩn); ffmpeg + ffprobe cho pace/ reframe/ sheet/ safezone PNG.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

W, H = 1080, 1920
# Vùng bị giao diện che (px trên khung 1080x1920). ƯỚC LƯỢNG - giao diện app đổi thường xuyên và khác theo máy.
ZONES = {
    "tiktok": {"top": 160, "bottom": 480, "left": 60, "right": 180, "ten": "TikTok"},
    "reels": {"top": 270, "bottom": 670, "left": 65, "right": 130, "ten": "Instagram/ Facebook Reels"},
    "shorts": {"top": 290, "bottom": 580, "left": 60, "right": 190, "ten": "YouTube Shorts"},
}
ZONES["chung"] = {k: max(z[k] for z in list(ZONES.values())) for k in ("top", "bottom", "left", "right")}
ZONES["chung"]["ten"] = "Chung cho cả ba (lấy phần che lớn nhất)"
LIMITS = {  # (ngắn nhất nên có, vùng hay dùng, dài nhất nên dừng) giây - gợi ý biên tập, không phải giới hạn kỹ thuật
    "tiktok": (7, 45, 90), "reels": (7, 45, 90), "shorts": (10, 50, 60), "chung": (7, 45, 60),
}


def die(msg):
    print("LỖI: " + msg, file=sys.stderr)
    sys.exit(2)


def need(*tools):
    for t in tools:
        if not shutil.which(t):
            die("Không thấy %s trong PATH - cài ffmpeg trước." % t)


def run(cmd, cwd=None):
    r = subprocess.run(cmd, capture_output=True, cwd=cwd)
    return r.returncode, r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace")


def probe(path):
    if not os.path.isfile(path):
        die("Không thấy tệp: " + path)
    need("ffprobe")
    code, out, err = run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", path])
    if code != 0:
        die("ffprobe không đọc được %s: %s" % (path, err[:200]))
    d = json.loads(out)
    v = next((s for s in d["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in d["streams"] if s["codec_type"] == "audio"), None)
    if not v:
        die("Tệp không có hình: " + path)
    num, den = (v.get("avg_frame_rate") or "0/1").split("/")
    fps = float(num) / float(den) if float(den) else 0.0
    rot = 0
    for sd in v.get("side_data_list", []) or []:
        if "rotation" in sd:
            rot = int(sd["rotation"])
    w, h = int(v["width"]), int(v["height"])
    if abs(rot) in (90, 270):
        w, h = h, w
    return {"w": w, "h": h, "fps": fps, "dur": float(d["format"].get("duration", 0) or 0), "vcodec": v.get("codec_name"),
            "acodec": a.get("codec_name") if a else None, "audio": bool(a), "size": int(d["format"].get("size", 0) or 0)}


def tc(t):
    return "%d:%04.1f" % (int(t // 60), t % 60)


def nwords(s):
    return len(re.findall(r"[^\W_]+", s or "", re.U))


# ---------------- plan ----------------

def cmd_plan(args):
    try:
        d = json.load(open(args.script, encoding="utf-8"))
    except Exception as e:
        die("Không đọc được kịch bản JSON: %s" % e)
    plat = (d.get("platform") or args.platform).lower()
    if plat not in LIMITS:
        die("platform phải là: " + ", ".join(LIMITS))
    beats = d.get("beats") or []
    if not beats:
        die("Kịch bản chưa có 'beats'")
    issues = []

    def add(lv, code, msg):
        issues.append((lv, code, msg))

    t = 0.0
    rows = []
    for i, b in enumerate(beats, 1):
        dur = float(b.get("dur", 0) or 0)
        if dur <= 0:
            add("LỖI", "B01", "nhịp %d: thiếu 'dur' (giây)" % i)
            dur = 0.0
        vo, txt = b.get("vo", ""), b.get("text", "")
        wv, wt = nwords(vo), nwords(txt)
        rate = wv / dur if dur else 0
        rows.append((i, t, dur, b.get("role", ""), wv, rate, wt, b.get("visual", "")))
        if wv and rate > 5.2:
            add("LỖI", "V01", "nhịp %d: lời %.1f tiếng/giây - không kịp đọc (cắt còn ~%d tiếng hoặc tăng lên %.1fs)" % (i, rate, int(dur * 4.5), wv / 4.5))
        elif wv and rate > 4.6:
            add("CẢNH", "V01", "nhịp %d: lời %.1f tiếng/giây - gấp; chỉ ổn với giọng nhanh, rõ" % (i, rate))
        elif wv and rate < 2.0 and dur > 2:
            add("GHI", "V02", "nhịp %d: lời thưa (%.1f tiếng/giây) - nhịp chùng nếu hình không đủ hấp dẫn" % (i, rate))
        if wt:
            need_t = 0.6 + wt * 0.28
            if wt > 12:
                add("CẢNH", "T01", "nhịp %d: chữ trên hình %d tiếng - quá dài cho một thẻ chữ (nên ≤ 7-10); tách thành nhiều thẻ" % (i, wt))
            if dur and need_t > dur + 0.05:
                add("CẢNH", "T02", "nhịp %d: chữ %d tiếng cần ~%.1fs để đọc, nhịp chỉ %.1fs" % (i, wt, need_t, dur))
        if dur > 5 and not b.get("cuts") and plat != "shorts":
            add("GHI", "P01", "nhịp %d dài %.1fs không ghi đổi hình ('cuts') - thêm đổi cỡ cảnh, B-roll hoặc chữ để giữ mắt" % (i, dur))
        if not b.get("visual"):
            add("GHI", "B02", "nhịp %d: chưa mô tả hình ('visual')" % i)
        t += dur
    total = t
    # hook
    first = beats[0]
    hook_end = float(first.get("dur", 0) or 0)
    if hook_end > 3.5:
        add("CẢNH", "H01", "nhịp mở đầu dài %.1fs - người xem quyết định lướt trong 1-3 giây; rút hook còn ≤ 3s" % hook_end)
    if not first.get("text") and not first.get("vo"):
        add("LỖI", "H02", "nhịp mở đầu không có chữ lẫn lời - hook phải nói được video này về cái gì/ cho ai")
    elif not first.get("text"):
        add("CẢNH", "H03", "hook không có chữ trên hình - nhiều người xem tắt tiếng")
    hook_text = (first.get("vo", "") + " " + first.get("text", "")).lower()
    if re.search(r"xin chào|chào (các |mọi )|hôm nay (mình|tôi|chúng)|mình là|tôi là|chào mừng", hook_text):
        add("CẢNH", "H04", "hook mở bằng lời chào/ giới thiệu - vào thẳng vấn đề, giới thiệu sau")
    # cấu trúc
    roles = [str(b.get("role", "")).lower() for b in beats]
    if not any(r in ("cta", "kêu gọi") for r in roles) and not d.get("cta"):
        add("CẢNH", "C01", "không có nhịp CTA (role: \"cta\") - người xem xong không biết làm gì tiếp")
    if roles.count("cta") > 1:
        add("CẢNH", "C02", "có %d nhịp CTA - một video một lời kêu gọi" % roles.count("cta"))
    # mạch "vấn đề - giải pháp"
    durs = [float(b.get("dur", 0) or 0) for b in beats]
    whole = sum(durs) or 1.0
    prob = sum(d2 for r, d2 in zip(roles, durs) if re.search(r"vấn đề|van de|nỗi đau|problem|pain", r))
    if prob / whole > 0.4:
        add("CẢNH", "S01", "phần vấn đề chiếm %.0f%% thời lượng (%.1fs) - nên ≤ 1/3; người lướt không chờ tới giải pháp" % (100 * prob / whole, prob))
    acc = 0.0
    for r, d2 in zip(roles, durs):
        if re.search(r"giải pháp|giai phap|solution|sản phẩm|san pham", r):
            if acc / whole > 0.5:
                add("CẢNH", "S02", "giải pháp xuất hiện ở %.1fs (%.0f%% video) - đưa lên trước nửa đầu" % (acc, 100 * acc / whole))
            break
        acc += d2
    for b in beats:
        if str(b.get("role", "")).lower() in ("cta", "kêu gọi"):
            say = (str(b.get("text", "")) + " " + str(b.get("vo", ""))).lower()
            if say.strip() and not re.search(r"soạn|gửi|bấm|nhấn|link|bio|quét|qr|inbox|nhắn|gọi|tải|truy cập|ghé|bình luận|comment|theo dõi|follow|lưu|chia sẻ|xem tiếp|phần \d|tại |\.vn|\.com|www|http|\d{4}", say):
                add("GHI", "C03", "lời kêu gọi “%s” chưa nói làm bằng cách nào (bấm đâu, nhắn gì, vào đâu)" % (str(b.get("text") or b.get("vo")).strip()[:40]))
    lo, mid, hi = LIMITS[plat]
    target = float(d.get("duration", 0) or 0)
    if target and abs(total - target) > max(1.0, target * 0.08):
        add("CẢNH", "D01", "tổng các nhịp %.1fs khác thời lượng dự kiến %.0fs" % (total, target))
    if total < lo:
        add("GHI", "D02", "video %.1fs - rất ngắn; đủ cho một ý duy nhất" % total)
    if total > hi:
        add("CẢNH", "D03", "video %.1fs vượt mức nên dừng (~%ds) cho %s - mỗi giây thêm phải xứng đáng" % (total, hi, ZONES[plat]["ten"]))
    cap = d.get("caption", "")
    tags = re.findall(r"#\w+", cap, re.U)
    if cap and len(cap) > 300:
        add("GHI", "M01", "chú thích %d ký tự - phần sau dấu 'xem thêm' ít người đọc; ý chính lên 1-2 dòng đầu" % len(cap))
    if len(tags) > 8:
        add("GHI", "M02", "%d hashtag - 3-5 cái đúng chủ đề là đủ" % len(tags))
    if not d.get("goal"):
        add("GHI", "M03", "chưa ghi 'goal' (mục tiêu: xem hết, lưu, theo dõi, bấm link, mua) - không có mục tiêu thì không đo được")

    print("Kịch bản: %s | %s | %d nhịp | %.1fs" % (d.get("title", os.path.basename(args.script)), ZONES[plat]["ten"], len(beats), total))
    print("%-3s %-7s %-5s %-10s %-5s %-9s %-4s %s" % ("#", "bắt đầu", "dài", "vai", "lời", "tiếng/s", "chữ", "hình"))
    for i, st, dur, role, wv, rate, wt, vis in rows:
        print("%-3d %-7s %-5.1f %-10s %-5d %-9s %-4d %s" % (i, tc(st), dur, role[:10], wv, ("%.1f" % rate) if wv else "-", wt, vis[:46]))
    tw = sum(r[4] for r in rows)
    print("Tổng lời: %d tiếng (%.1f tiếng/giây trên toàn video)" % (tw, tw / total if total else 0))
    order = {"LỖI": 0, "CẢNH": 1, "GHI": 2}
    for lv, code, msg in sorted(issues, key=lambda x: order[x[0]]):
        print("[%-4s] %s %s" % (lv, code, msg))
    ne = sum(1 for i in issues if i[0] == "LỖI")
    print("%d lỗi, %d cảnh báo, %d ghi chú." % (ne, sum(1 for i in issues if i[0] == "CẢNH"), sum(1 for i in issues if i[0] == "GHI")))
    sys.exit(1 if ne else 0)


# ---------------- safezone ----------------

def zone_of(args):
    z = dict(ZONES[args.platform])
    for k in ("top", "bottom", "left", "right"):
        v = getattr(args, k, None)
        if v is not None:
            z[k] = v
    return z


def zone_svg(z, boxes=None):
    x0, y0, x1, y1 = z["left"], z["top"], W - z["right"], H - z["bottom"]
    s = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" font-family="Arial, sans-serif">' % (W, H, W, H)]
    red = 'fill="#ff2d55" fill-opacity="0.28"'
    s.append('<rect x="0" y="0" width="%d" height="%d" %s/>' % (W, y0, red))
    s.append('<rect x="0" y="%d" width="%d" height="%d" %s/>' % (y1, W, z["bottom"], red))
    s.append('<rect x="0" y="%d" width="%d" height="%d" %s/>' % (y0, x0, y1 - y0, red))
    s.append('<rect x="%d" y="%d" width="%d" height="%d" %s/>' % (x1, y0, z["right"], y1 - y0, red))
    s.append('<rect x="%d" y="%d" width="%d" height="%d" fill="none" stroke="#00e676" stroke-width="4" stroke-dasharray="18 10"/>' % (x0, y0, x1 - x0, y1 - y0))
    s.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#00e676" stroke-width="2" stroke-opacity="0.6"/>' % (W // 2, y0, W // 2, y1))
    s.append('<text x="%d" y="%d" fill="#fff" font-size="34" text-anchor="middle" stroke="#000" stroke-width="0.6">%s - vùng an toàn %dx%d</text>' % (W // 2, y0 + 48, z["ten"], x1 - x0, y1 - y0))
    s.append('<text x="%d" y="%d" fill="#fff" font-size="28" text-anchor="middle">tên tài khoản, nút quay lại, tìm kiếm</text>' % (W // 2, max(40, y0 // 2 + 10)))
    s.append('<text x="%d" y="%d" fill="#fff" font-size="28" text-anchor="middle">chú thích, tên nhạc, thanh tiến độ, nút</text>' % (W // 2, y1 + z["bottom"] // 2))
    s.append('<text transform="translate(%d,%d) rotate(90)" fill="#fff" font-size="26" text-anchor="middle">thích · bình luận · chia sẻ</text>' % (x1 + z["right"] // 2 - 8, (y0 + y1) // 2))
    for b in boxes or []:
        col = "#ffea00" if b.get("_bad") else "#40c4ff"
        s.append('<rect x="%d" y="%d" width="%d" height="%d" fill="%s" fill-opacity="0.25" stroke="%s" stroke-width="4"/>' % (b["x"], b["y"], b["w"], b["h"], col, col))
        s.append('<text x="%d" y="%d" fill="%s" font-size="26">%s</text>' % (b["x"] + 8, b["y"] + 32, col, str(b.get("name", ""))[:30]))
    s.append("</svg>")
    return "\n".join(s)


def cmd_safezone(args):
    z = zone_of(args)
    x0, y0, x1, y1 = z["left"], z["top"], W - z["right"], H - z["bottom"]
    boxes, bad = [], 0
    if args.check:
        try:
            boxes = json.load(open(args.check, encoding="utf-8"))
            boxes = boxes.get("boxes", boxes) if isinstance(boxes, dict) else boxes
        except Exception as e:
            die("Không đọc được tệp hộp chữ: %s" % e)
        for b in boxes:
            try:
                bx, by, bw, bh = float(b["x"]), float(b["y"]), float(b["w"]), float(b["h"])
            except Exception:
                die("Mỗi hộp cần x, y, w, h (px trên khung 1080x1920): %r" % b)
            over = []
            if by < y0:
                over.append("trên %dpx" % (y0 - by))
            if by + bh > y1:
                over.append("dưới %dpx" % (by + bh - y1))
            if bx < x0:
                over.append("trái %dpx" % (x0 - bx))
            if bx + bw > x1:
                over.append("phải %dpx" % (bx + bw - x1))
            name = b.get("name", "hộp")
            if over:
                b["_bad"] = True
                bad += 1
                print("[LỖI ] %s: lấn vùng giao diện (%s)" % (name, ", ".join(over)))
            else:
                print("[ĐẠT ] %s: nằm trong vùng an toàn" % name)
            fs = b.get("font_px")
            if fs and float(fs) < 40:
                print("[CẢNH] %s: chữ %spx trên khung 1080 - nhỏ trên điện thoại (thân chữ nên ≥ 44-48, tiêu đề ≥ 70)" % (name, fs))
    print("%s: vùng an toàn x %d-%d, y %d-%d (%dx%d). Số đo là ước lượng - chụp màn hình app hiện tại để đo lại." % (z["ten"], x0, x1, y0, y1, x1 - x0, y1 - y0))
    out = args.out
    if out:
        svg = zone_svg(z, boxes)
        if out.lower().endswith(".svg"):
            open(out, "w", encoding="utf-8").write(svg)
        else:
            need("ffmpeg")
            # PNG trong suốt vẽ bằng ffmpeg (không cần thư viện ảnh): 4 dải đỏ + khung xanh
            f = ("color=c=black@0:s=%dx%d,format=rgba,"
                 "drawbox=0:0:%d:%d:red@0.28:t=fill,drawbox=0:%d:%d:%d:red@0.28:t=fill,"
                 "drawbox=0:%d:%d:%d:red@0.28:t=fill,drawbox=%d:%d:%d:%d:red@0.28:t=fill,"
                 "drawbox=%d:%d:%d:%d:lime@0.9:t=4") % (W, H, W, y0, y1, W, z["bottom"], y0, x0, y1 - y0, x1, y0, z["right"], y1 - y0, x0, y0, x1 - x0, y1 - y0)
            code, _, err = run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f, "-frames:v", "1", out])
            if code != 0:
                die("Không vẽ được PNG: " + err[:300])
        print("Khung vùng an toàn -> " + out)
    sys.exit(1 if bad else 0)


# ---------------- pace ----------------

def scene_cuts(path, thr):
    code, out, err = run(["ffmpeg", "-v", "info", "-i", path, "-an", "-vf", "select='gt(scene,%s)',showinfo" % thr, "-f", "null", "-"])
    return sorted(float(m) for m in re.findall(r"pts_time:([\d.]+)", err))


def cmd_pace(args):
    need("ffmpeg")
    info = probe(args.video)
    dur = info["dur"]
    cuts = [c for c in scene_cuts(args.video, args.threshold) if 0.05 < c < dur - 0.05]
    edges = [0.0] + cuts + [dur]
    shots = [b - a for a, b in zip(edges, edges[1:])]
    plat = args.platform
    issues = []

    def add(lv, code, msg):
        issues.append((lv, code, msg))

    ratio = info["w"] / info["h"]
    if abs(ratio - 9 / 16) > 0.02:
        add("LỖI" if ratio > 1 else "CẢNH", "F01", "khung %dx%d (tỉ lệ %.2f) không phải dọc 9:16 - dùng reframe" % (info["w"], info["h"], ratio))
    elif info["w"] < 1080:
        add("CẢNH", "F02", "độ phân giải %dx%d thấp hơn 1080x1920" % (info["w"], info["h"]))
    if info["fps"] and (info["fps"] < 23.5 or info["fps"] > 61):
        add("CẢNH", "F03", "tốc độ khung %.2f fps bất thường (thường 24/ 25/ 30/ 60)" % info["fps"])
    if not info["audio"]:
        add("CẢNH", "F04", "không có tiếng - video ngắn không tiếng bị hạn chế phân phối và mất một nửa tác động")
    lo, mid, hi = LIMITS[plat]
    if dur > hi:
        add("CẢNH", "D03", "dài %.1fs, vượt mức nên dừng (~%ds) cho %s" % (dur, hi, ZONES[plat]["ten"]))
    # đầu clip
    code, out, err = run(["ffmpeg", "-v", "info", "-t", "4", "-i", args.video, "-vf", "blackdetect=d=0.15:pix_th=0.10", "-af", "silencedetect=n=-45dB:d=0.3", "-f", "null", "-"])
    m = re.search(r"black_start:0(?:\.0+)?\s+black_end:([\d.]+)", err)
    if m and float(m.group(1)) > 0.2:
        add("LỖI", "H05", "mở đầu bằng %.1fs khung đen/ mờ dần từ đen - khung đầu tiên phải là hình mạnh nhất" % float(m.group(1)))
    m = re.search(r"silence_start: (-?[\d.]+)[\s\S]*?silence_end: ([\d.]+)", err)
    if info["audio"] and m and float(m.group(1)) <= 0.05 and float(m.group(2)) > 0.6:
        add("CẢNH", "H06", "%.1fs đầu không có tiếng - cho lời hoặc âm thanh vào ngay khung đầu" % float(m.group(2)))
    first_cut = cuts[0] if cuts else None
    in3 = sum(1 for c in cuts if c <= 3.0)
    if first_cut is None:
        add("CẢNH", "P02", "không thấy chỗ đổi cảnh nào - một cú máy liên tục; chỉ ổn khi hành động trong khung tự giữ được mắt"
            " (motion graphic chuyển cảnh bằng quét/ mờ hay bị sót ở ngưỡng mặc định: thử --threshold 0.12)")
    elif first_cut > 4.0:
        add("CẢNH", "P03", "đổi cảnh đầu tiên ở giây %.1f - 3 giây đầu đứng yên dễ bị lướt (trừ khi có chữ/ chuyển động mạnh)" % first_cut)
    avg = sum(shots) / len(shots)
    longest = max(shots)
    li = shots.index(longest)
    if longest > 8 and len(shots) > 1:
        add("CẢNH", "P04", "cảnh dài nhất %.1fs (từ %s) - kiểm xem có đủ thay đổi trong khung không" % (longest, tc(edges[li])))
    if avg < 0.6 and len(shots) > 6:
        add("GHI", "P05", "cảnh trung bình %.2fs - rất nhanh; người xem có kịp hiểu không?" % avg)
    print("%s: %dx%d, %.2f fps, %.1fs, %s%s, %.1f MB" % (os.path.basename(args.video), info["w"], info["h"], info["fps"], dur, info["vcodec"], "/" + info["acodec"] if info["acodec"] else "", info["size"] / 1e6))
    print("Số cảnh: %d | cắt đầu tiên: %s | số lần cắt trong 3s đầu: %d | cảnh trung bình %.1fs, trung vị %.1fs, dài nhất %.1fs" % (
        len(shots), ("%.1fs" % first_cut) if first_cut is not None else "-", in3, avg, sorted(shots)[len(shots) // 2], longest))
    if args.list:
        for i, (a, s) in enumerate(zip(edges, shots), 1):
            print("  %2d  %s  %5.1fs  %s" % (i, tc(a), s, "█" * max(1, int(round(s * 2)))))
    # nhịp theo phần ba
    if len(shots) >= 6:
        third = dur / 3
        cnt = [sum(1 for c in cuts if k * third <= c < (k + 1) * third) for k in range(3)]
        print("Số lần cắt theo ba phần của video: %d | %d | %d" % tuple(cnt))
    order = {"LỖI": 0, "CẢNH": 1, "GHI": 2}
    for lv, code, msg in sorted(issues, key=lambda x: order[x[0]]):
        print("[%-4s] %s %s" % (lv, code, msg))
    if not issues:
        print("[ĐẠT ] không thấy vấn đề về nhịp và thông số - phần nội dung do người xem quyết định")
    print("Dò cảnh theo ngưỡng %.2f: bỏ sót chuyển cảnh mờ dần và cắt giữa hai hình giống nhau; đổi ngưỡng bằng --threshold." % args.threshold)
    if args.json:
        json.dump({"info": info, "cuts": cuts, "shots": shots}, open(args.json, "w", encoding="utf-8"), indent=1)
    sys.exit(1 if any(i[0] == "LỖI" for i in issues) else 0)


# ---------------- reframe ----------------

def pan_expr(keys, maxx):
    """Biểu thức x cho bộ lọc crop: nội suy tuyến tính giữa các mốc (t, tâm 0-1)."""
    keys = sorted(keys, key=lambda k: k[0])
    pos = [(t, max(0.0, min(1.0, c))) for t, c in keys]

    def px(c):
        return "%.1f" % (c * maxx)
    expr = px(pos[-1][1])
    for (t0, c0), (t1, c1) in reversed(list(zip(pos, pos[1:]))):
        seg = "%s+(%s-%s)*(t-%.3f)/%.3f" % (px(c0), px(c1), px(c0), t0, max(t1 - t0, 0.001))
        expr = "if(lt(t\\,%.3f)\\,%s\\,%s)" % (t1, seg, expr)
    return "if(lt(t\\,%.3f)\\,%s\\,%s)" % (pos[0][0], px(pos[0][1]), expr)


def cmd_reframe(args):
    need("ffmpeg")
    info = probe(args.input)
    ow, oh = (int(x) for x in args.size.lower().split("x"))
    tr = ow / oh
    sr = info["w"] / info["h"]
    if args.mode == "crop":
        if sr <= tr + 0.01:
            vf = "scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d" % (ow, oh, ow, oh)
            note = "nguồn đã dọc/ hẹp - chỉ đổi cỡ"
        else:
            sw = int(round(oh * sr / 2) * 2)   # bề rộng sau khi co theo chiều cao
            maxx = sw - ow
            keys = [(0.0, args.x)]
            if args.keys:
                try:
                    kd = json.load(open(args.keys, encoding="utf-8"))
                    keys = [(float(k["t"]), float(k["x"])) for k in (kd.get("keys", kd) if isinstance(kd, dict) else kd)]
                except Exception as e:
                    die("Tệp mốc lia cần dạng [{\"t\": 0, \"x\": 0.5}, …] (x = tâm khung theo chiều ngang, 0-1): %s" % e)
                if not keys:
                    die("Tệp mốc lia rỗng")
            # x tâm 0-1 trên nguồn -> mép trái vùng cắt
            conv = [(t, (c * sw - ow / 2) / maxx if maxx else 0) for t, c in keys]
            vf = "scale=%d:%d,crop=%d:%d:x='%s':y=0" % (sw, oh, ow, oh, pan_expr(conv, maxx))
            note = "cắt %d%% bề ngang nguồn, %d mốc lia" % (round(ow / sw * 100), len(keys))
    elif args.mode == "blur":
        vf = ("split[a][b];[a]scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d,gblur=sigma=28,eq=brightness=-0.08[bg];"
              "[b]scale=%d:%d:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2") % (ow, oh, ow, oh, ow, oh)
        note = "giữ nguyên khung, nền mờ"
    else:
        vf = "scale=%d:%d:force_original_aspect_ratio=decrease,pad=%d:%d:(ow-iw)/2:(oh-ih)/2:color=%s" % (ow, oh, ow, oh, args.color)
        note = "giữ nguyên khung, thêm viền"
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", args.input]
    if args.mode == "blur":
        cmd += ["-filter_complex", vf]
    else:
        cmd += ["-vf", vf + ",setsar=1"]
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", str(args.crf), "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-c:a", "aac", "-b:a", "160k", args.out]
    code, _, err = run(cmd)
    if code != 0:
        die("ffmpeg lỗi: " + err[-500:])
    o = probe(args.out)
    print("%s -> %s  %dx%d, %.1fs (%s)" % (os.path.basename(args.input), args.out, o["w"], o["h"], o["dur"], note))
    if args.mode == "crop" and sr > tr + 0.01:
        print("Kiểm bằng `sheet`: chủ thể có lọt khỏi khung ở đoạn nào không. Lia mượt nhất khi ít mốc và mỗi mốc cách nhau ≥ 1 giây.")


# ---------------- sheet ----------------

def _lufs(path):
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", path, "-map", "0:a:0", "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    tail = r.stderr[r.stderr.rfind("Summary:"):] if "Summary:" in r.stderr else ""
    i = re.search(r"I:\s+(-?[\d.]+) LUFS", tail)
    p = re.search(r"Peak:\s+(-?[\d.]+) dBFS", tail)
    return (float(i.group(1)) if i else None, float(p.group(1)) if p else None)


def cmd_mux(args):
    """Ghép tiếng vào video (giữ nguyên hình), bù âm lượng về mức đích và chặn đỉnh."""
    need("ffmpeg", "ffprobe")
    for f in (args.video, args.audio):
        if not os.path.isfile(f):
            die("Không thấy tệp: %s" % f)
    I, _ = _lufs(args.audio)
    if I is None:
        die("Không đo được âm lượng của %s" % args.audio)
    lim = "alimiter=limit=%.3f:level=disabled:attack=3:release=60" % (10 ** (args.ceiling / 20.0))
    gain, got, pk = 0.0, I, None
    for _ in range(3):
        gain += args.lufs - got
        r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", args.video, "-i", args.audio, "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
                            "-af", "volume=%.2fdB,%s" % (gain, lim), "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-shortest",
                            "-movflags", "+faststart", args.out], capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode != 0:
            die("ffmpeg lỗi: " + r.stderr[-500:])
        got, pk = _lufs(args.out)
        if got is None or abs(got - args.lufs) <= 0.4:
            break
    def _dur(f):
        r2 = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True)
        try:
            return float(r2.stdout.strip())
        except ValueError:
            return 0.0
    print("Ghép -> %s  (hình giữ nguyên, tiếng AAC 192k)" % args.out)
    print("Âm lượng: nguồn %.1f LUFS -> %s LUFS (đích %.0f, bù %+.1f dB), đỉnh %s dBFS" % (I, ("%.1f" % got) if got is not None else "?", args.lufs, gain, ("%.1f" % pk) if pk is not None else "?"))
    dv, da = _dur(args.video), _dur(args.audio)
    if dv and da and abs(dv - da) > 0.3:
        print("[CẢNH] M01 hình dài %.1fs, tiếng dài %.1fs - tệp ra cắt theo phần ngắn hơn" % (dv, da))
    if pk is not None and pk > args.ceiling + 0.6:
        print("[CẢNH] M02 đỉnh %.1f dBFS vượt trần %.1f - mã hoá AAC có thể đẩy đỉnh lên; hạ --ceiling" % (pk, args.ceiling))
    if gain > 6:
        print("[GHI ] M03 bù hơn 6 dB: bộ chặn đỉnh làm việc nhiều - nghe lại các cú nhấn")


def cmd_sheet(args):
    need("ffmpeg")
    info = probe(args.video)
    dur = info["dur"]
    tw = 216
    th = int(round(tw * info["h"] / info["w"] / 2) * 2)
    overlay = ""
    if args.platform:
        z = ZONES[args.platform]
        s = tw / W if abs(info["w"] / info["h"] - 9 / 16) < 0.03 else None
        if s:
            overlay = ",drawbox=0:0:%d:%d:red@0.30:t=fill,drawbox=0:%d:%d:%d:red@0.30:t=fill,drawbox=%d:0:%d:%d:red@0.22:t=fill" % (
                tw, int(z["top"] * s), th - int(z["bottom"] * s), tw, int(z["bottom"] * s), tw - int(z["right"] * s), int(z["right"] * s), th)
    base = os.path.splitext(args.out)[0]
    ext = os.path.splitext(args.out)[1] or ".jpg"
    hook_out, full_out = base + "-hook" + ext, base + "-toan-bo" + ext
    n = 8
    hook_len = min(3.0, dur)
    f1 = "fps=%f,scale=%d:%d%s,tile=%dx1:padding=6:margin=6:color=0x202020" % (n / hook_len, tw, th, overlay, n)
    code, _, err = run(["ffmpeg", "-y", "-v", "error", "-t", "%.3f" % hook_len, "-i", args.video, "-vf", f1, "-frames:v", "1", "-update", "1", hook_out])
    if code != 0:
        die("ffmpeg lỗi (hook): " + err[-300:])
    cols = args.cols
    rows = args.rows
    total = cols * rows
    f2 = "fps=%f,scale=%d:%d%s,tile=%dx%d:padding=6:margin=6:color=0x202020" % (total / max(dur, 0.1), tw, th, overlay, cols, rows)
    code, _, err = run(["ffmpeg", "-y", "-v", "error", "-i", args.video, "-vf", f2, "-frames:v", "1", "-update", "1", full_out])
    if code != 0:
        die("ffmpeg lỗi (toàn bộ): " + err[-300:])
    print("3 giây đầu (%d khung, mỗi khung cách %.2fs) -> %s" % (n, hook_len / n, hook_out))
    print("Toàn bộ video (%d khung, mỗi khung cách %.1fs) -> %s" % (total, dur / total, full_out))
    print("Tự hỏi với bảng hook: tắt tiếng, chỉ nhìn 2 khung đầu - có biết video nói về gì và vì sao nên xem tiếp không?")


def main():
    ap = argparse.ArgumentParser(description="Công cụ cho video ngắn dọc (TikTok, Reels, Shorts)")
    sub = ap.add_subparsers(dest="cmd")
    plats = sorted(ZONES)
    p = sub.add_parser("plan", help="soát kịch bản JSON")
    p.add_argument("script")
    p.add_argument("--platform", choices=plats, default="chung")
    p.set_defaults(fn=cmd_plan)
    p = sub.add_parser("safezone", help="khung vùng an toàn + kiểm hộp chữ")
    p.add_argument("--platform", choices=plats, default="chung")
    p.add_argument("--out", help=".svg hoặc .png (trong suốt, phủ lên timeline)")
    p.add_argument("--check", help="JSON các hộp chữ: [{name, x, y, w, h, font_px}]")
    for k in ("top", "bottom", "left", "right"):
        p.add_argument("--" + k, type=int, help="ghi đè số đo (px)")
    p.set_defaults(fn=cmd_safezone)
    p = sub.add_parser("pace", help="đo nhịp video đã dựng")
    p.add_argument("video")
    p.add_argument("--platform", choices=plats, default="chung")
    p.add_argument("--threshold", type=float, default=0.30)
    p.add_argument("--list", action="store_true", help="in từng cảnh")
    p.add_argument("--json")
    p.set_defaults(fn=cmd_pace)
    p = sub.add_parser("reframe", help="ngang -> dọc")
    p.add_argument("input")
    p.add_argument("--out", required=True)
    p.add_argument("--mode", choices=("crop", "blur", "pad"), default="crop")
    p.add_argument("--x", type=float, default=0.5, help="tâm khung cắt theo chiều ngang, 0-1")
    p.add_argument("--keys", help="JSON mốc lia: [{t, x}]")
    p.add_argument("--size", default="1080x1920")
    p.add_argument("--color", default="black")
    p.add_argument("--crf", type=int, default=18)
    p.set_defaults(fn=cmd_reframe)
    p = sub.add_parser("sheet", help="bảng khung hình hook + toàn bộ")
    p.add_argument("video")
    p.add_argument("--out", default="sheet.jpg")
    p.add_argument("--platform", choices=plats, help="phủ vùng giao diện che")
    p.add_argument("--cols", type=int, default=8)
    p.add_argument("--rows", type=int, default=2)
    p.set_defaults(fn=cmd_sheet)
    p = sub.add_parser("mux", help="ghép tiếng vào video + chuẩn hoá âm lượng")
    p.add_argument("video")
    p.add_argument("audio")
    p.add_argument("--out", required=True)
    p.add_argument("--lufs", type=float, default=-14.0, help="âm lượng đích (mặc định -14 LUFS)")
    p.add_argument("--ceiling", type=float, default=-1.5, help="trần đỉnh dBFS (mặc định -1,5)")
    p.set_defaults(fn=cmd_mux)
    args = ap.parse_args()
    if not args.cmd:
        ap.print_help()
        sys.exit(2)
    args.fn(args)


if __name__ == "__main__":
    main()
