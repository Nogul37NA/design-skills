#!/usr/bin/env python3
"""soat.py - cổng soát job dựng video: đủ đầu vào trước khi dựng, đúng kỹ thuật trước khi gửi.

  python soat.py moi THU_MUC [--ten "Tên job"]     tạo job.md từ mẫu (không ghi đè)
  python soat.py truoc job.md                      trước khi dựng: ô chưa chốt, tệp tải dở, thiếu clip, font
  python soat.py sau job.md VIDEO.mp4 [--anh A.jpg]  sau khi dựng: khung, độ dài, đen, đứng hình, âm lượng, tiếng lệch hình, chữ đọc kịp
  python soat.py phieu job.md VIDEO.mp4            in lời giao cho người soát độc lập, kèm ảnh từng lúc có chữ
  python soat.py ghi job.md VIDEO.mp4 --nguoi AI --nang N --vua N [--loi "..."]   ghi lại đúng dòng KẾT QUẢ của người soát
  python soat.py nghe job.md VIDEO.mp4 --loi-nguoi-dung "..."   ghi lại lời người dùng xác nhận đã nghe
  python soat.py gui job.md VIDEO.mp4              cổng gửi: đủ ba điều trên cho đúng tệp này mới đạt

In tối đa 20 dòng. Mã thoát: 0 đạt, 1 còn LỖI, 2 không chạy được. Cần ffmpeg, numpy, Pillow.
Kết quả lưu ở .soat.json cạnh job.md, gắn với mã SHA-256 của video: dựng lại là phải soát lại.
Script không nghe được lời và không chấm được thẩm mỹ.
"""
import argparse
import hashlib
import json
import os
import re
import sys
import time
import zipfile

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import videdit as V  # noqa: E402

KEYS = {"khung", "fps", "dai", "am-luong", "tu-lieu", "font", "clip", "tieng-dong", "moc", "chu", "chu-dong", "bo-qua"}
MULTI = {"clip", "font", "tu-lieu", "bo-qua"}
PARTIAL = (".crdownload", ".part", ".partial", ".download", ".opdownload", ".!ut")
VIET = "ăâđêôơưĂÂĐÊÔƠƯạảấầẩẫậắằẳẵặẹẻẽếềểễệịỉĩọỏốồổỗộớờởỡợụủứừửữựỳỵỷỹ₫"
MAX_LINES = 20
LAG = 0.15          # giây, lệch tiếng - hình bắt đầu thấy rõ
HZ = 30
STILL_MIN, CHARS_PER_S = 1.0, 20   # chữ phải đứng yên ít nhất 1 giây, và đủ lâu để đọc 20 ký tự mỗi giây
MAX_ROUNDS = 2
DARK = 60           # độ sáng trung bình của khung, thang 0-255


class Report:
    def __init__(self, skips=()):
        self.rows, self.skips = [], []
        for line in skips:
            key, _, why = (x.strip() for x in line.partition("|"))
            if len(key) < 4 or not why:
                raise OSError(f"bo-qua: '{line}' phải có dạng 'đoạn chữ của lỗi | lý do'")
            self.skips.append((key.lower(), why))

    def add(self, level, msg):
        why = next((w for k, w in self.skips if k in msg.lower()), "") if level == "LỖI" else ""
        if why:
            level, msg = "BỎ", f"{msg} - cho qua vì: {why}"
        self.rows.append((level, msg))

    def show(self, title):
        order = {"LỖI": 0, "CẢNH": 1, "BỎ": 2, "CHƯA": 3, "ĐẠT": 4}
        rows = sorted(self.rows, key=lambda r: order[r[0]])
        print(title)
        room = MAX_LINES - 2
        cut = rows if len(rows) <= room else rows[:room - 1]
        for level, msg in cut:
            print(f"[{level:<4}] {msg}")
        if len(cut) < len(rows):
            rest = rows[len(cut):]
            print(f"... còn {len(rest)} dòng ({sum(r[0] == 'LỖI' for r in rest)} LỖI, {sum(r[0] == 'CẢNH' for r in rest)} CẢNH)")
        n = {k: sum(r[0] == k for r in rows) for k in order}
        print(f"{n['LỖI']} lỗi, {n['CẢNH']} cảnh báo, {n['CHƯA']} mục chưa kiểm được.")
        return 1 if n["LỖI"] else 0


def span(text, what):
    m = re.fullmatch(r"\s*([\d.]+)\s*(?:-\s*([\d.]+)\s*)?", text)
    if not m:
        raise OSError(f"{what}: không hiểu '{text}', viết dạng 14-16")
    lo = float(m.group(1))
    return lo, float(m.group(2)) if m.group(2) else lo


def load(path):
    if not os.path.isfile(path):
        raise OSError(f"không có tệp: {path}")
    with open(path, encoding="utf-8-sig") as f:
        text = f.read()
    blocks = re.findall(r"^```soat\s*\n(.*?)^```", text, re.S | re.M)
    if len(blocks) != 1:
        raise OSError(f"{path}: cần đúng một khối ```soat, đang có {len(blocks)}")
    job = {k: [] if k in MULTI else "" for k in KEYS}
    for line in blocks[0].splitlines():
        if not line.strip():
            continue
        key, sep, value = line.partition(":")
        key = key.strip()
        if not sep or key not in KEYS:
            raise OSError(f"khoá lạ trong khối soat: '{line.strip()}'. Khoá dùng được: {', '.join(sorted(KEYS))}")
        if key in MULTI:
            if value.strip():
                job[key].append(value.strip())
        elif job[key]:
            raise OSError(f"khoá '{key}' ghi hai lần")
        else:
            job[key] = value.strip()
    sec = re.search(r"^## Chốt trước khi dựng\s*\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    if not sec:
        raise OSError(f"{path}: thiếu mục '## Chốt trước khi dựng'")
    base = os.path.dirname(os.path.abspath(path))
    job["_ma"] = hashlib.sha256(blocks[0].encode()).hexdigest()[:16]
    return job, sec.group(1), lambda p: os.path.normpath(os.path.join(base, p))


# ----------------------------------------------------------------------------- chữ đọc kịp
def read_texts(path):
    """[(bắt đầu, kết thúc, chữ, giây chuyển động riêng hoặc None)] từ spec của capkit/ comfykit, hoặc danh sách [{start, duration, text}]."""
    try:
        with open(path, encoding="utf-8-sig") as f:
            s = json.load(f)
    except ValueError as e:
        raise OSError(f"{path}: JSON hỏng: {e}")
    rows, t = [], 0.0
    if isinstance(s, dict):
        for c in s.get("scenes", []):
            if isinstance(c.get("text"), str):
                rows.append(dict(c, start=t))
            t += c.get("duration", 0)
        s = rows + s.get("texts", [])
    out = []
    for i, x in enumerate(s, 1):
        text = " ".join(str(x[k]) for k in ("small", "big", "text") if x.get(k)).replace("*", "").replace("\n", " ").strip()
        if not text or "start" not in x or not x.get("duration"):
            raise OSError(f"{path}: chữ thứ {i} cần text, start, duration")
        out.append((float(x["start"]), float(x["start"]) + float(x["duration"]), text, x.get("chu-dong")))
    return out


def check_texts(R, job, rel, end=None):
    if not job["chu"]:
        R.add("CHƯA", "không khai chu, chưa đo được chữ có đọc kịp không")
        return
    p = rel(job["chu"])
    if not os.path.isfile(p):
        R.add("CHƯA" if end is None else "LỖI", f"chưa có tệp chu: {job['chu']}")
        return
    texts = read_texts(p)
    if not texts:
        R.add("CHƯA", f"tệp chu không có dòng chữ nào: {job['chu']}")
        return
    moving = float(job["chu-dong"] or 0.5)
    bad, close = 0, end
    if close is None and job["dai"]:      # chưa dựng: lấy độ dài đã khai làm điểm kết
        lo, hi = span(job["dai"], "dai")
        last = max(row[1] for row in texts)
        close = min(hi, last) if last >= lo - 0.1 else None
    for a, b, text, own in texts:
        stays = close is not None and b >= close - 0.05      # chữ giữ tới hết video thì không có đoạn mờ ra
        move = float(own) if own is not None else moving / 2 if stays else moving
        still = min(b, close if stays else b) - a - move
        need = max(STILL_MIN, len(text) / CHARS_PER_S)
        if still < need - 0.02:
            bad += 1
            R.add("LỖI", f"giây {a:.1f}: \"{text[:30]}\" đứng yên {max(0, still):.2f}s, cần {need:.1f}s")
    if not bad:
        R.add("ĐẠT", f"{len(texts)} dòng chữ đọc kịp (đã trừ thời gian chữ chuyển động)")


# ----------------------------------------------------------------------------- mới
def cmd_moi(a):
    out = os.path.join(a.dir, "job.md")
    if os.path.exists(out):
        raise OSError(f"đã có {out}, không ghi đè")
    with open(os.path.join(HERE, "..", "assets", "job.mau.md"), encoding="utf-8") as f:
        text = f.read()
    os.makedirs(a.dir, exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(text.replace("{ten}", a.ten or os.path.basename(os.path.abspath(a.dir))))
    print(f"Đã tạo {out}")
    return 0


# ----------------------------------------------------------------------------- trước khi dựng
def missing_glyphs(path, chars):
    from PIL import ImageFont
    f = ImageFont.truetype(path, 48)

    def shape(c):
        m = f.getmask(c)
        return m.size, bytes(m)
    blank = {shape("\uffff"), shape("\U0010fffe")}
    return [c for c in chars if shape(c) in blank]


def cmd_truoc(a):
    job, gate, rel = load(a.job)
    R = Report(job["bo-qua"])
    boxes = re.findall(r"^\s*[-*] \[( |x|X)\]\s*(.+)$", gate, re.M)
    if not boxes:
        R.add("LỖI", "mục 'Chốt trước khi dựng' không có ô nào")
    todo = [t for mark, t in boxes if mark == " "]
    empty = [t for mark, t in boxes if mark != " " and t.rstrip().endswith(":")]
    for t in todo:
        R.add("LỖI", "chưa chốt: " + t.split(":")[0])
    for t in empty:
        R.add("LỖI", "đánh dấu xong nhưng chưa ghi câu trả lời: " + t.split(":")[0])
    if boxes and not todo and not empty:
        R.add("ĐẠT", f"đã chốt {len(boxes)} mục")

    if not job["tu-lieu"]:
        R.add("CHƯA", "không khai tu-lieu, chưa dò được tệp tải dở")
    for d in job["tu-lieu"]:
        root = rel(d)
        if not os.path.isdir(root):
            R.add("LỖI", f"không có thư mục tư liệu: {d}")
            continue
        n, bad = 0, []
        for folder, _, names in os.walk(root):
            for name in names:
                p = os.path.join(folder, name)
                n += 1
                if name.lower().endswith(PARTIAL):
                    bad.append((p, "tải dở"))
                elif name.startswith(".") or name.lower() in ("thumbs.db", "desktop.ini"):
                    continue
                elif os.path.getsize(p) == 0:
                    bad.append((p, "rỗng"))
                elif name.lower().endswith(".zip") and not zipfile.is_zipfile(p):
                    bad.append((p, "zip hỏng hoặc tải dở"))
        for p, why in bad:
            R.add("LỖI", f"{why}: {os.path.relpath(p, root)}")
        if not n:
            R.add("LỖI", f"thư mục tư liệu trống: {d}")
        elif not bad:
            R.add("ĐẠT", f"tư liệu {d}: {n} tệp, không có tệp tải dở")

    ok = 0
    for line in job["clip"]:
        src, scene, rng = ([x.strip() for x in line.split("|")] + ["", ""])[:3]
        label = scene or src
        if not src:
            R.add("LỖI", f"{label}: chưa có clip")
            continue
        p = rel(src)
        if not os.path.isfile(p):
            R.add("LỖI", f"{label}: không có tệp {src}")
            continue
        if p.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
            ok += 1
            continue
        try:
            info = V.probe(p)
        except OSError:
            R.add("LỖI", f"{label}: không mở được {src}, tệp hỏng hoặc tải dở")
            continue
        if not info["v"]:
            R.add("LỖI", f"{label}: {src} không có hình")
            continue
        if rng:
            lo, hi = span(rng, f"clip {label}")
            if hi > info["dur"] + 0.05 or hi <= lo:
                R.add("LỖI", f"{label}: cần giây {lo:g}-{hi:g}, {os.path.basename(src)} chỉ dài {info['dur']:.1f}s")
                continue
        ok += 1
    if ok:
        R.add("ĐẠT", f"{ok} clip mở được")
    if not job["clip"]:
        R.add("CHƯA", "không khai clip nào, chưa kiểm được thiếu cảnh")

    chu = rel(job["chu"]) if job["chu"] else ""
    used = {c for row in read_texts(chu) for c in row[2] if not c.isspace()} if os.path.isfile(chu) else set()
    for f in job["font"]:
        p = rel(f)
        if not os.path.isfile(p):
            R.add("LỖI", f"không có font: {f}")
            continue
        try:
            miss = missing_glyphs(p, sorted(used | set(VIET)))
        except OSError:
            R.add("LỖI", f"không đọc được font: {f}")
            continue
        # Có tệp chu thì chỉ ký tự video dùng mới là LỖI; chưa có thì coi như cần đủ chữ cái, trừ ký hiệu ₫
        need = [c for c in miss if (c in used if used else c != "₫")]
        name = f"font {os.path.basename(p)}"
        if need:
            R.add("LỖI", f"{name} thiếu {len(need)} ký tự {'video đang dùng' if used else 'tiếng Việt'}: {''.join(need[:12])}")
        elif miss:
            R.add("CẢNH", f"{name} thiếu {''.join(miss[:12])}, " + ("video này không dùng" if used else "đừng dùng trong chữ"))
        else:
            R.add("ĐẠT", f"{name} đủ chữ tiếng Việt")
    if not job["font"]:
        R.add("CHƯA", "không khai font")
    check_texts(R, job, rel)
    return R.show("SOÁT TRƯỚC KHI DỰNG")


# ----------------------------------------------------------------------------- sau khi dựng
def raw(args):
    import subprocess
    return subprocess.run([V.FFMPEG, "-v", "error", "-nostdin", *args, "-"], capture_output=True,
                          stdin=subprocess.DEVNULL).stdout


def gray_frames(path):
    import numpy as np
    w, h = 96, 96
    data = raw(["-i", path, "-an", "-vf", f"fps={HZ},scale={w}:{h},format=gray", "-f", "rawvideo"])
    return np.frombuffer(data, "u1")[:len(data) // (w * h) * w * h].reshape(-1, h, w).astype("f4")


def motion_peaks(f):
    """Giây có cú chuyển động bật lên rõ so với xung quanh, tính theo ô 16px động mạnh nhất để không sót vật nhỏ."""
    import numpy as np
    diff = np.abs(np.diff(f, axis=0))
    d = diff.reshape(len(diff), 6, 16, 6, 16).mean((2, 4)).reshape(len(diff), -1).max(1)
    out = []
    for i in range(len(d)):
        near = d[max(0, i - 3):i + 4]
        around = np.median(d[max(0, i - 15):i + 16])
        if d[i] >= near.max() and d[i] >= max(3.0, 1.8 * around):
            out.append((i + 1) / HZ)
    return out


def sound_hits(path):
    """Giây tiếng động bật lên: năng lượng 10ms tăng vọt so với 60ms trước đó."""
    import numpy as np
    sr = 8000
    x = np.frombuffer(raw(["-i", path, "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le"]), "f4")
    n = sr // 100
    e = np.sqrt((x[:len(x) // n * n].reshape(-1, n) ** 2).mean(1)) if len(x) >= n else np.zeros(0)
    if not len(e) or e.max() < 1e-4:
        return []
    out = []
    for i in range(len(e)):
        before = e[max(0, i - 6):i].max() if i else 0.0
        if e[i] > 0.12 * e.max() and e[i] > 2.5 * before and (not out or i / 100 - out[-1] > 0.2):
            out.append(i / 100)
    return out


def runs(mask):
    out, start = [], None
    for i, v in enumerate(list(mask) + [False]):
        if v and start is None:
            start = i
        elif not v and start is not None:
            out.append((start, i))
            start = None
    return out


def times(ts, n=6):
    return ", ".join(f"{t:.2f}" for t in ts[:n]) + (f" và {len(ts) - n} chỗ nữa" if len(ts) > n else "")


def sheet(path, dur, out, n=16, cols=8, at=None, width=180):
    """Một ảnh gom n khung cách đều (hoặc đúng các giây trong at), có ghi giây."""
    from PIL import Image, ImageDraw
    import io
    cells = []
    for t in at or [dur * (k + 0.5) / n for k in range(n)]:
        t = min(dur - 0.05, t)
        data = raw(["-ss", f"{t:.3f}", "-i", path, "-frames:v", "1", "-vf", f"scale={width}:-2", "-f", "image2pipe", "-c:v", "png"])
        if data:
            cells.append((t, Image.open(io.BytesIO(data)).convert("RGB")))
    if not cells:
        raise OSError("không trích được khung hình")
    w, h = cells[0][1].size
    img = Image.new("RGB", (cols * (w + 4), -(-len(cells) // cols) * (h + 18)), "#202020")
    d = ImageDraw.Draw(img)
    for k, (t, im) in enumerate(cells):
        x, y = k % cols * (w + 4), k // cols * (h + 18)
        img.paste(im, (x, y + 16))
        d.text((x + 3, y + 2), f"{t:.1f}s", fill="white")
    img.save(out, quality=85)


def cmd_sau(a):
    import numpy as np
    job, _, rel = load(a.job)
    info = V.probe(a.video)
    R, v, au, dur = Report(job["bo-qua"]), info["v"], info["a"], info["dur"]
    if not v:
        raise OSError("tệp không có luồng hình")

    if job["khung"]:
        m = re.fullmatch(r"(\d+)\s*[xX]\s*(\d+)", job["khung"])
        if not m:
            raise OSError(f"khung: không hiểu '{job['khung']}', viết dạng 1080x1920")
        w, h = int(m.group(1)), int(m.group(2))
        same = (v["w"], v["h"]) == (w, h)
        near = abs(v["w"] / v["h"] - w / h) < 0.01
        R.add("ĐẠT" if same else "CẢNH" if near else "LỖI", f"khung {v['w']}x{v['h']}" + ("" if same else
              f", cần {w}x{h}" + (" (cùng tỉ lệ, bản nháp?)" if near else "")))
    if job["fps"]:
        R.add("ĐẠT" if abs(v["fps"] - float(job["fps"])) < 0.1 else "LỖI", f"{v['fps']:g} fps")
    if job["dai"]:
        lo, hi = span(job["dai"], "dai")
        R.add("ĐẠT" if lo - 0.1 <= dur <= hi + 0.1 else "LỖI", f"dài {dur:.2f}s" + ("" if lo - 0.1 <= dur <= hi + 0.1 else f", cần {job['dai']}s"))
    if v["pix_fmt"] != "yuv420p" or v["codec"] not in ("h264", "hevc"):
        R.add("CẢNH", f"mã {v['codec']} {v['pix_fmt']}, một số máy không phát được")

    f = gray_frames(a.video)
    if len(f) < 3:
        raise OSError("không giải mã được hình")
    lum, hi95 = f.mean((1, 2)), np.percentile(f.reshape(len(f), -1), 95, axis=1)
    d = np.abs(np.diff(f, axis=0)).mean((1, 2))
    black = [(s / HZ, e / HZ) for s, e in runs(hi95 < 24) if e - s >= 2]
    R.add("LỖI" if black else "ĐẠT", "khung đen: " + ", ".join(f"{s:.2f}-{e:.2f}s" for s, e in black[:5]) if black else "không có khung đen")
    dark = [(s / HZ, e / HZ) for s, e in runs((lum < DARK) & (hi95 >= 24)) if e - s >= HZ]
    if dark:
        R.add("CẢNH", "hình tối, xem lại trên điện thoại: " + ", ".join(f"{s:.1f}-{e:.1f}s" for s, e in dark[:5]))
    still = [(s / HZ, e / HZ) for s, e in runs(d < 0.02) if e - s >= 1.5 * HZ]
    if still:
        R.add("CẢNH", "hình đứng yên: " + ", ".join(f"{s:.1f}-{e:.1f}s" for s, e in still[:5]))
    back = np.abs(f[2:] - f[:-2]).mean((1, 2))
    flash = [(i + 1) / HZ for i in range(len(back)) if min(d[i], d[i + 1]) > 6 and back[i] < 0.3 * min(d[i], d[i + 1])]
    if flash:
        R.add("CẢNH", f"hình chớp đúng một khung ở giây {times(flash)}")

    if not au:
        R.add("LỖI" if job["am-luong"] else "CẢNH", "không có tiếng")
    else:
        target = float(job["am-luong"] or -14)
        m = V.measure_loudness(a.video, target, -1.0)
        if "inf" in str(m["input_i"]):
            R.add("LỖI", "tiếng im lặng hoàn toàn")
        else:
            loud, peak = float(m["input_i"]), float(m["input_tp"])
            R.add("ĐẠT" if abs(loud - target) <= 1.5 else "CẢNH", f"âm lượng {loud:.1f} LUFS (đích {target:g})")
            R.add("ĐẠT" if peak <= -0.9 else "CẢNH", f"đỉnh {peak:.1f} dBTP" + ("" if peak <= -0.9 else ", dễ vỡ tiếng, nên dưới -1"))
            r = V.run(["-i", a.video, "-vn", "-af", "silencedetect=noise=-50dB:d=0.7", "-f", "null", "-"])
            gaps = list(zip(re.findall(r"silence_start: (-?[\d.]+)", r.stderr), re.findall(r"silence_end: ([\d.]+)", r.stderr)))
            if gaps:
                R.add("CẢNH", "mất tiếng: " + ", ".join(f"{max(0, float(s)):.1f}-{float(e):.1f}s" for s, e in gaps[:5]))

    peaks = motion_peaks(f)

    def far(ts, shift=0.0):
        return [t for t in ts if not peaks or min(abs(t + shift - p) for p in peaks) > LAG]
    if job["moc"]:
        try:
            marks = [float(x) for x in job["moc"].split(",")]
        except ValueError:
            raise OSError(f"moc: không hiểu '{job['moc']}', viết dạng 2.5, 8.5")
        miss = far(marks)
        R.add("LỖI" if miss else "ĐẠT", f"không thấy chuyển động ở mốc {times(miss)}" if miss else f"{len(marks)} mốc có chuyển động đúng chỗ")
    if job["tieng-dong"]:
        p = rel(job["tieng-dong"])
        if not os.path.isfile(p):
            R.add("LỖI", f"không có tệp tieng-dong: {job['tieng-dong']}")
        else:
            hits = sound_hits(p)
            miss = far(hits)
            if not hits:
                R.add("CẢNH", "tệp tieng-dong không có tiếng bật nào")
            else:
                n, ok = len(hits), len(hits) - len(miss)
                shift = min((k / 20 for k in range(-10, 11)), key=lambda x: (len(far(hits, x)), abs(x)))
                gain = len(miss) - len(far(hits, shift))
                if n >= 4 and abs(shift) >= LAG and gain >= 0.25 * n:
                    R.add("CẢNH", f"cả dải tiếng động có vẻ {'sớm' if shift > 0 else 'muộn'} {abs(shift):.2f}s so với hình ({ok}/{n} khớp)")
                elif ok < 0.5 * n:
                    R.add("CẢNH", f"chỉ {ok}/{n} tiếng động trùng cú chuyển động; nghe lại giây {times(miss, 12)}")
                else:
                    R.add("ĐẠT", f"{ok}/{n} tiếng động trùng cú chuyển động")
                    if miss:  # tiếng đặt ở lúc hình bắt đầu/ dừng cũng rơi vào đây, nên không gọi là lỗi
                        R.add("CHƯA", f"cần nghe lại giây {times(miss, 12)}: hình ở đó không có cú bật rõ")
    else:
        R.add("CHƯA", "không khai tieng-dong, chưa đo được tiếng có khớp hình không")

    check_texts(R, job, rel, dur)
    out = a.anh or beside(a.video, "soat")
    sheet(a.video, dur, out)
    code = R.show(f"SOÁT TRƯỚC KHI GỬI: {os.path.basename(a.video)}")
    print(f"Bảng ảnh: {out}")
    save(a.job, a.video, sau={"dat": code == 0, "ma": job["_ma"]})
    return code


# ----------------------------------------------------------------------------- người soát độc lập và cổng gửi
def beside(video, kind):
    """Tên ảnh có mã tệp, để dựng lại cùng tên không ghi đè ảnh của vòng soát trước."""
    stem = os.path.splitext(os.path.basename(video))[0]
    return os.path.join(os.path.dirname(os.path.abspath(video)), f"{kind}-{stem}-{sha(video)[:6]}.jpg")


def sha(path):
    if not os.path.isfile(path):
        raise OSError(f"không có tệp: {path}")
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for part in iter(lambda: f.read(1 << 20), b""):
            h.update(part)
    return h.hexdigest()


def state(job_path):
    p = os.path.join(os.path.dirname(os.path.abspath(job_path)), ".soat.json")
    if not os.path.isfile(p):
        return p, {}
    try:
        with open(p, encoding="utf-8") as f:
            return p, json.load(f)
    except ValueError:
        raise OSError(f"{p} hỏng; xoá tệp này rồi soát lại")


def save(job_path, video, **record):
    p, data = state(job_path)
    row = data.setdefault(sha(video), {})
    row["tep"] = os.path.basename(video)
    for k, v in record.items():
        row[k] = dict(v, luc=time.strftime("%Y-%m-%d %H:%M"))
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    os.replace(tmp, p)


def cmd_phieu(a):
    job, _, rel = load(a.job)
    _, data = state(a.job)
    row = data.get(sha(a.video), {})
    if not row.get("sau", {}).get("dat"):
        raise OSError("bản này chưa đạt 'soat.py sau'. Sửa lỗi máy bắt được trước, rồi mới nhờ người soát")
    done = [r["tep"] for k, r in data.items() if r.get("soat") and k != sha(a.video)]
    dur, pics = V.probe(a.video)["dur"], [beside(a.video, "soat")]
    if not os.path.isfile(pics[0]):
        sheet(a.video, dur, pics[0])
    if job["chu"] and os.path.isfile(rel(job["chu"])):
        mids = sorted({round(min((s + e) / 2, dur - 0.1), 2) for s, e, *_ in read_texts(rel(job["chu"])) if s < dur})
        # ảnh to, mỗi tấm 4 khung: ảnh nhỏ làm người soát sót chữ đè logo
        mids = [t for i, t in enumerate(mids) if not i or t - mids[i - 1] > 0.15][:24]
        for k in range(0, len(mids), 4):
            pics.append(beside(a.video, f"chu{k // 4 + 1}"))
            sheet(a.video, dur, pics[-1], cols=4, at=mids[k:k + 4], width=480)
    print(f"""Bạn soát một video do người khác dựng. Bạn không tham gia dựng. Chỉ đọc, không sửa tệp nào.
Yêu cầu của job: {os.path.abspath(a.job)}
Video: {os.path.abspath(a.video)}
Xem đủ từng ảnh sau (ảnh đầu là toàn bộ video, các ảnh sau là khung lớn lúc có chữ):
{chr(10).join(pics)}
Không đọc mã dựng, không hỏi người dựng.

Tìm lỗi, theo thứ tự:
1. Sai yêu cầu: chữ, giá, khuyến mãi không có trong kịch bản đã duyệt; thiếu cảnh; sai font, màu thương hiệu.
2. Với từng khung lớn, xem chỗ ngay dưới mỗi dòng chữ: chữ đè mặt, logo hoặc chữ in trên sản phẩm; chữ lẫn nền; chữ sát mép hoặc nằm dưới nút của ứng dụng (dưới 80% chiều cao).
3. Chính tả, dấu tiếng Việt, tên sản phẩm.
4. Ba giây đầu không rõ video nói về gì; cuối video không rõ phải làm gì.
5. Hình trống, lặp, mờ, cắt mất đầu người.
Mức: NẶNG = không được gửi; VỪA = nên sửa; NHẸ = tuỳ. Không chắc thì ghi "chưa chắc". Không có lỗi thì nói không có, không cố tìm cho đủ.
Bạn không nghe được tiếng: không nhận xét về tiếng.

Trả về tối đa 10 dòng: mức | giây | lỗi | cách sửa. Dòng cuối ghi đúng dạng:
KẾT QUẢ: nặng <số>, vừa <số> | <tóm tắt một dòng>""")
    if len(done) >= MAX_ROUNDS:
        print(f"\n[CHO NGƯỜI DỰNG] Đã qua {len(done)} bản soát ({', '.join(done[-3:])}). Dừng và hỏi người dùng trước khi sửa thêm vòng nữa.")
    return 0


def cmd_ghi(a):
    load(a.job)
    if a.nang < 0 or a.vua < 0:
        raise OSError("số lỗi không được âm")
    if (a.nang or a.vua) and not a.loi:
        raise OSError("có lỗi thì phải ghi --loi")
    save(a.job, a.video, soat={"nguoi": a.nguoi, "nang": a.nang, "vua": a.vua, "loi": a.loi})
    print(f"Đã ghi: {a.nang} nặng, {a.vua} vừa.")
    return 0


def cmd_nghe(a):
    load(a.job)
    if len(a.loi_nguoi_dung.strip()) < 2:
        raise OSError("cần nguyên văn lời người dùng")
    save(a.job, a.video, nghe={"loi": a.loi_nguoi_dung.strip()})
    print("Đã ghi người dùng xác nhận đã nghe.")
    return 0


def cmd_gui(a):
    job, _, _ = load(a.job)
    row = state(a.job)[1].get(sha(a.video), {})
    R = Report()
    sau, soat, nghe = row.get("sau"), row.get("soat"), row.get("nghe")
    if not sau:
        R.add("LỖI", "chưa chạy 'soat.py sau' cho đúng tệp này")
    elif sau["ma"] != job["_ma"]:
        R.add("LỖI", "thông số trong job.md đã đổi sau lần soát, chạy lại 'soat.py sau'")
    else:
        R.add("ĐẠT" if sau["dat"] else "LỖI", "soát bằng máy " + ("đạt" if sau["dat"] else "còn LỖI"))
    if not soat:
        R.add("LỖI", "chưa có người soát độc lập ('soat.py phieu')")
    elif soat["nang"]:
        R.add("LỖI", f"người soát còn {soat['nang']} lỗi nặng: {soat['loi']}")
    else:
        R.add("CẢNH" if soat["vua"] else "ĐẠT", f"{soat['nguoi']} đã soát, không có lỗi nặng" + (f", {soat['vua']} lỗi vừa: {soat['loi']}" if soat["vua"] else ""))
    R.add("ĐẠT" if nghe else "LỖI", f"người dùng đã nghe: \"{nghe['loi'][:60]}\"" if nghe else "người dùng chưa xác nhận đã nghe hết video")
    for line in job["bo-qua"]:
        R.add("BỎ", "đang cho qua: " + line)
    return R.show(f"CỔNG GỬI: {os.path.basename(a.video)}")


def main():
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("moi", help="tạo job.md từ mẫu"); p.add_argument("dir"); p.add_argument("--ten"); p.set_defaults(fn=cmd_moi)
    p = sub.add_parser("truoc", help="soát trước khi dựng"); p.add_argument("job"); p.set_defaults(fn=cmd_truoc)
    p = sub.add_parser("sau", help="soát trước khi gửi"); p.add_argument("job"); p.add_argument("video")
    p.add_argument("--anh", help="nơi lưu bảng ảnh (mặc định cạnh video)"); p.set_defaults(fn=cmd_sau)
    p = sub.add_parser("phieu", help="lời giao cho người soát độc lập"); p.add_argument("job"); p.add_argument("video"); p.set_defaults(fn=cmd_phieu)
    p = sub.add_parser("ghi", help="ghi dòng KẾT QUẢ của người soát"); p.add_argument("job"); p.add_argument("video"); p.add_argument("--nguoi", required=True)
    p.add_argument("--nang", type=int, required=True); p.add_argument("--vua", type=int, required=True); p.add_argument("--loi", default=""); p.set_defaults(fn=cmd_ghi)
    p = sub.add_parser("nghe", help="ghi lời người dùng xác nhận đã nghe"); p.add_argument("job"); p.add_argument("video")
    p.add_argument("--loi-nguoi-dung", required=True); p.set_defaults(fn=cmd_nghe)
    p = sub.add_parser("gui", help="cổng gửi"); p.add_argument("job"); p.add_argument("video"); p.set_defaults(fn=cmd_gui)
    a = ap.parse_args()
    try:
        return a.fn(a)
    except (OSError, ValueError) as e:
        print(f"DỪNG: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
