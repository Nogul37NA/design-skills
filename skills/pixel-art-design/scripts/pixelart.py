"""pixelart.py - dựng pixel art từ file chữ .pxl: PNG đúng pixel, sprite sheet, JSON, GIF, kiểm lỗi. Chỉ dùng thư viện chuẩn.

Định dạng .pxl (mỗi ký tự = 1 pixel):
    // chú thích
    palette:
      . = transparent
      k = #1a1c2c
      r = #b13e53
    frame idle:
      ..kkkk..
      .krrrrk.
      ...
    frame squash:
      ...
Quy tắc: mọi frame cùng kích thước; hàng liên tục, kết thúc bằng dòng trống hoặc từ khoá kế tiếp.

Lệnh:
    py pixelart.py render nhan-vat.pxl --scale 16 --out ./ra --fps 6
    py pixelart.py render nhan-vat.pxl --scale 8 --outline "#1a1c2c" --bg "#566c86"
    py pixelart.py check  nhan-vat.pxl
    py pixelart.py palette --list
    py pixelart.py palette sweetie-16 --pxl          # in khối palette: để dán vào file .pxl

render xuất vào --out (mặc định thư mục hiện tại):
    <tên>_<frame>@<N>x.png     từng frame phóng đại nguyên (nearest, không làm mờ)
    <tên>_sheet.png            các frame xếp hàng, kích thước thật (1x) - dùng cho game
    <tên>_sheet@<N>x.png       bản phóng đại để xem
    <tên>_sheet.json           toạ độ từng frame (x, y, w, h) + fps
    <tên>@<N>x.gif             hoạt ảnh (cần ffmpeg), nền trong suốt
Tuỳ chọn: --outline "#hex" thêm viền 1 px (cộng 1 px mỗi cạnh), --bg "#hex" tô nền cho bản xem, --cols N (số cột sheet).
check báo: màu dùng/ khai, ký tự lạ, frame lệch kích thước, pixel lẻ (không có hàng xóm cùng màu, kể cả chéo), số màu > 16.
"""
import argparse
import json
import pathlib
import shutil
import struct
import subprocess
import sys
import tempfile
import zlib

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

PALETTES = {
    "pico-8": ["#000000", "#1D2B53", "#7E2553", "#008751", "#AB5236", "#5F574F", "#C2C3C7", "#FFF1E8",
               "#FF004D", "#FFA300", "#FFEC27", "#00E436", "#29ADFF", "#83769C", "#FF77A8", "#FFCCAA"],
    "sweetie-16": ["#1a1c2c", "#5d275d", "#b13e53", "#ef7d57", "#ffcd75", "#a7f070", "#38b764", "#257179",
                   "#29366f", "#3b5dc9", "#41a6f6", "#73eff7", "#f4f4f4", "#94b0c2", "#566c86", "#333c57"],
    "gameboy-4": ["#0f380f", "#306230", "#8bac0f", "#9bbc0f"],
}
KEYS = "k0123456789abcdefghijlmnopqrstuvwxyz"


def hex_rgba(h):
    h = h.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) not in (6, 8):
        raise ValueError(f"màu không hợp lệ: #{h}")
    v = [int(h[i:i + 2], 16) for i in range(0, len(h), 2)]
    return tuple(v + [255]) if len(v) == 3 else tuple(v)


def parse_pxl(path):
    pal, frames, cur, mode = {}, [], None, None
    lines = pathlib.Path(path).read_text(encoding="utf-8").splitlines()
    for n, raw in enumerate(lines, 1):
        line = raw.rstrip()
        s = line.strip()
        if not s or s.startswith("//"):
            if s == "" and mode == "frame":
                mode = None
            continue
        if s.lower() == "palette:":
            mode = "pal"; continue
        if s.lower().startswith("frame") and s.endswith(":"):
            name = s[5:-1].strip() or f"f{len(frames)}"
            cur = (name, [])
            frames.append(cur)
            mode = "frame"; continue
        if mode == "pal":
            if "=" not in s:
                raise SystemExit(f"dòng {n}: palette cần 'k = #hex' hoặc '. = transparent'")
            k, v = (x.strip() for x in s.split("=", 1))
            if len(k) != 1:
                raise SystemExit(f"dòng {n}: khoá palette phải là 1 ký tự")
            pal[k] = (0, 0, 0, 0) if v.lower() == "transparent" else hex_rgba(v)
        elif mode == "frame":
            cur[1].append(s.replace(" ", ""))
        else:
            raise SystemExit(f"dòng {n}: nội dung ngoài palette/frame: {s[:30]!r}")
    if not frames:
        raise SystemExit("không có frame nào")
    return pal, frames


def to_pixels(pal, frames):
    out = []
    for name, rows in frames:
        w = max(len(r) for r in rows)
        grid = []
        for y, r in enumerate(rows):
            if len(r) != w:
                raise SystemExit(f"frame {name}: hàng {y + 1} dài {len(r)} (cần {w})")
            row = []
            for ch in r:
                if ch not in pal:
                    raise SystemExit(f"frame {name}: ký tự {ch!r} chưa khai trong palette")
                row.append(pal[ch])
            grid.append(row)
        out.append((name, grid))
    sizes = {(len(g[0]), len(g)) for _, g in out}
    if len(sizes) > 1:
        raise SystemExit(f"các frame khác kích thước: {sorted(sizes)}")
    return out


def outline(grid, color):
    h, w = len(grid), len(grid[0])
    T = (0, 0, 0, 0)
    big = [[T] * (w + 2) for _ in range(h + 2)]
    for y in range(h):
        for x in range(w):
            big[y + 1][x + 1] = grid[y][x]
    res = [r[:] for r in big]
    for y in range(h + 2):
        for x in range(w + 2):
            if big[y][x][3] == 0:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w + 2 and 0 <= ny < h + 2 and big[ny][nx][3] > 0:
                        res[y][x] = color
                        break
    return res


def scale_grid(grid, n, bg=None):
    rows = []
    for r in grid:
        row = []
        for p in r:
            if bg and p[3] < 255:
                a = p[3] / 255
                p = tuple(round(p[i] * a + bg[i] * (1 - a)) for i in range(3)) + (255,)
            row.extend([p] * n)
        rows.extend([row[:] for _ in range(n)])
    return rows


def write_png(path, grid):
    h, w = len(grid), len(grid[0])
    raw = bytearray()
    for r in grid:
        raw.append(0)
        for p in r:
            raw.extend(p)

    def chunk(t, d):
        c = struct.pack(">I", len(d)) + t + d
        return c + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)

    data = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))
    pathlib.Path(path).write_bytes(data)


def sheet_grid(frames, cols):
    n = len(frames)
    cols = cols or n
    rows_n = -(-n // cols)
    h, w = len(frames[0][1]), len(frames[0][1][0])
    T = (0, 0, 0, 0)
    g = [[T] * (w * cols) for _ in range(h * rows_n)]
    meta = []
    for i, (name, fr) in enumerate(frames):
        cx, cy = (i % cols) * w, (i // cols) * h
        for y in range(h):
            for x in range(w):
                g[cy + y][cx + x] = fr[y][x]
        meta.append({"name": name, "x": cx, "y": cy, "w": w, "h": h})
    return g, meta


def find_ffmpeg():
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    base = pathlib.Path.home() / "AppData/Local/Microsoft/WinGet/Packages"
    for p in base.glob("Gyan.FFmpeg*/**/bin/ffmpeg.exe"):
        return str(p)
    return None


def cmd_render(a):
    src = pathlib.Path(a.pxl)
    pal, fr = parse_pxl(src)
    frames = to_pixels(pal, fr)
    if a.outline:
        oc = hex_rgba(a.outline)
        frames = [(n, outline(g, oc)) for n, g in frames]
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    name = src.stem
    bg = hex_rgba(a.bg) if a.bg else None
    S = a.scale
    w, h = len(frames[0][1][0]), len(frames[0][1])
    for n, g in frames:
        write_png(out / f"{name}_{n}@{S}x.png", scale_grid(g, S, bg))
    sheet, meta = sheet_grid(frames, a.cols)
    write_png(out / f"{name}_sheet.png", sheet)
    write_png(out / f"{name}_sheet@{S}x.png", scale_grid(sheet, S, bg))
    (out / f"{name}_sheet.json").write_text(json.dumps(
        {"image": f"{name}_sheet.png", "frame_w": w, "frame_h": h, "fps": a.fps, "frames": meta},
        ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{name}: {len(frames)} frame {w}x{h} px; phóng đại {S}x = {w * S}x{h * S} px")
    print(f"-> {out / (name + '_sheet.png')} (1x, dùng cho game), {name}_sheet.json, ... @{S}x.png")
    if len(frames) > 1:
        ff = find_ffmpeg()
        if ff:
            with tempfile.TemporaryDirectory() as td:
                for i, (n, g) in enumerate(frames):
                    write_png(pathlib.Path(td) / f"f{i:03d}.png", scale_grid(g, S, bg))
                gif = out / f"{name}@{S}x.gif"
                subprocess.run([ff, "-loglevel", "error", "-y", "-framerate", str(a.fps), "-i", str(pathlib.Path(td) / "f%03d.png"),
                                "-vf", "split[s0][s1];[s0]palettegen=reserve_transparent=1[p];[s1][p]paletteuse",
                                "-loop", "0", str(gif)], check=True)
            print(f"-> {gif}")
        else:
            print("(không có ffmpeg: bỏ qua GIF)")
    return 0


def cmd_check(a):
    pal, fr = parse_pxl(a.pxl)
    frames = to_pixels(pal, fr)
    used = {}
    problems = 0
    for name, g in frames:
        h, w = len(g), len(g[0])
        for y in range(h):
            for x in range(w):
                p = g[y][x]
                if p[3] == 0:
                    continue
                used[p] = used.get(p, 0) + 1
                same = any(0 <= x + dx < w and 0 <= y + dy < h and g[y + dy][x + dx] == p
                           for dx in (-1, 0, 1) for dy in (-1, 0, 1) if (dx, dy) != (0, 0))
                if not same:
                    problems += 1
                    print(f"  pixel lẻ ở frame {name} ({x},{y}) màu #{p[0]:02x}{p[1]:02x}{p[2]:02x}: kiểm tra có phải nhiễu không")
    declared = {v for v in pal.values() if v[3] > 0}
    unused = declared - set(used)
    print(f"{len(frames)} frame {len(frames[0][1][0])}x{len(frames[0][1])}; dùng {len(used)} màu (khai {len(declared)})")
    if len(used) > 16:
        print(f"  CẢNH BÁO: {len(used)} màu > 16; thử gộp bớt")
        problems += 1
    for u in unused:
        print(f"  màu khai nhưng không dùng: #{u[0]:02x}{u[1]:02x}{u[2]:02x}")
    if len(frames) > 1:
        base = [[p[3] > 0 for p in r] for r in frames[0][1]]
        for name, g in frames[1:]:
            diff = sum(1 for y in range(len(g)) for x in range(len(g[0])) if (g[y][x][3] > 0) != base[y][x])
            print(f"  frame {name}: lệch hình bao so với frame đầu {diff} pixel")
    print("OK" if not problems else f"{problems} điểm cần xem")
    return 0


def cmd_palette(a):
    if a.list or not a.name:
        for k, v in PALETTES.items():
            print(f"{k:12} {len(v):>2} màu: {' '.join(v)}")
        return 0
    if a.name not in PALETTES:
        raise SystemExit(f"không có palette {a.name}; dùng --list")
    cols = PALETTES[a.name]
    if a.pxl:
        print("palette:\n  . = transparent")
        for i, c in enumerate(cols):
            print(f"  {KEYS[i]} = {c}")
    else:
        print(" ".join(cols))
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("render"); r.add_argument("pxl"); r.add_argument("--scale", type=int, default=8)
    r.add_argument("--out", default="."); r.add_argument("--fps", type=int, default=6)
    r.add_argument("--outline", default=None); r.add_argument("--bg", default=None); r.add_argument("--cols", type=int, default=0)
    c = sub.add_parser("check"); c.add_argument("pxl")
    p = sub.add_parser("palette"); p.add_argument("name", nargs="?"); p.add_argument("--list", action="store_true"); p.add_argument("--pxl", action="store_true")
    a = ap.parse_args()
    return {"render": cmd_render, "check": cmd_check, "palette": cmd_palette}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
