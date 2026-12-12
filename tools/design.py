"""design.py — một lệnh cho mọi việc xuất và kiểm tra thiết kế trong bộ skill design.

Thay cho các bản export_mp4.py / render.py chép riêng ở từng dự án.

Cần (cài một lần):
    py -m pip install playwright      # chỉ thư viện; dùng Microsoft Edge/ Chrome có sẵn
    winget install Gyan.FFmpeg        # cho MP4/GIF và ảnh xem lại
macOS/ Linux: dùng `python3` thay `py`; ffmpeg: `brew install ffmpeg` hoặc `sudo apt install ffmpeg`.
Không có Edge/ Chrome: `python3 -m playwright install chromium`, hoặc đặt DESIGN_BROWSER=<đường dẫn trình duyệt>.

Lệnh:
    py tools/design.py info   <dự án>                 # xem định dạng, theme, thời lượng
    py tools/design.py export <dự án> [tùy chọn]      # xuất ảnh + video cho mọi định dạng × theme
    py tools/design.py check  <dự án> [tùy chọn]      # chấm lỗi đo được + ảnh xem lại bằng mắt
    py tools/design.py review <dự án> [tùy chọn]      # check + số liệu cho hội đồng 5 vai → _check/review.md

<dự án> là thư mục chứa index.html (hoặc chính file .html). Trang dùng tools/scene-runtime.js;
trang cũ chỉ có window.seek/fps/duration vẫn xuất được, thêm --size 1080x1920.

Tùy chọn chung:
    --format story,post     chỉ làm các định dạng này
    --theme '',kem          chỉ làm các theme này ('' = mặc định)
    --size 1080x1920        cho trang cũ không khai báo formats
Tùy chọn export:
    --still                 chỉ xuất ảnh tĩnh (JPG + PNG), không làm video
    --gif                   thêm GIF (rộng 540px) để xem nhanh / gửi chat
    --fast                  chụp frame JPEG thay vì PNG: nhanh hơn, chất lượng giảm rất ít
    --audio nhac.mp3        ghép nhạc nền (tự cắt và fade 0.6s cuối)

project.json (không bắt buộc, cạnh index.html): {"name": "tet-2027", "audio": "nhac.mp3"}
Kết quả nằm trong <dự án>/export/ và <dự án>/_check/.
"""
import argparse
import base64
import json
import math
import os
import pathlib
import shutil
import subprocess
import sys
import time

sys.stdout.reconfigure(encoding="utf-8")

def sync_playwright():
    """Nạp Playwright khi cần (để `--help`, `info` chạy được cả khi chưa cài)."""
    try:
        from playwright.sync_api import sync_playwright as sp
    except ImportError:
        sys.exit("Thiếu Playwright. Cài: python -m pip install playwright (Windows: py -m pip install playwright)")
    return sp()


# ---------------------------------------------------------------- chung

def resolve(path):
    p = pathlib.Path(path).resolve()
    html = p / "index.html" if p.is_dir() else p
    if not html.exists():
        sys.exit(f"Không thấy {html}")
    proj = html.parent
    meta = {}
    if (proj / "project.json").exists():
        meta = json.loads((proj / "project.json").read_text(encoding="utf-8"))
    meta.setdefault("name", proj.name)
    return html, proj, meta


def launch(p):
    exe = os.environ.get("DESIGN_BROWSER")  # chỉ định trình duyệt: đường dẫn chrome/msedge/chromium
    for kw in ([{"executable_path": exe}] if exe else []) + [{"channel": "msedge"}, {"channel": "chrome"}, {}]:
        try:
            return p.chromium.launch(**kw)
        except Exception:
            continue
    sys.exit("Không mở được trình duyệt (Edge/Chrome/Chromium). Cài Edge hoặc Chrome, chạy: python -m playwright install chromium, hoặc đặt DESIGN_BROWSER")


def need_ffmpeg():
    f = shutil.which("ffmpeg")
    if not f:
        sys.exit("Không thấy ffmpeg trong PATH. Cài: winget install Gyan.FFmpeg (Windows) · brew install ffmpeg (macOS) · sudo apt install ffmpeg (Linux), rồi mở terminal mới.")
    return f


PARAMS = {}   # --set key=value: tham số cá nhân hoá truyền vào URL cho mọi biến thể
TAG = ""      # --tag: hậu tố tên file khi xuất bản cá nhân hoá


def url_for(html, fmt=None, theme="", extra=""):
    from urllib.parse import quote
    q = ["export"]
    if fmt and fmt != "default":
        q.append(f"format={fmt}")
    if theme:
        q.append(f"theme={theme}")
    q += [f"{k}={quote(v)}" for k, v in PARAMS.items()]
    if extra:
        q.append(extra)
    return html.as_uri() + "?" + "&".join(q)


def open_page(browser, url, w, h):
    page = browser.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
    page.goto(url, wait_until="networkidle")
    page.evaluate("window.sceneReady || (document.fonts ? document.fonts.ready.then(() => true) : true)")
    return page


def probe(browser, html, size):
    """Đọc cấu hình cảnh: formats, themes, fps, duration, poster."""
    w, h = size or (1080, 1920)
    page = open_page(browser, url_for(html), w, h)
    cfg = page.evaluate("""() => window.scene ? JSON.parse(JSON.stringify(window.scene)) :
        ({legacy: true, fps: window.fps || 30, duration: window.duration || 0})""")
    page.close()
    if cfg.get("legacy"):
        cfg.update(formats={"default": [w, h]}, themes=[""], poster=max(0, cfg["duration"] - .8),  # tránh khung mờ dần cuối
                   safe={"top": 0, "bottom": 0, "left": 0, "right": 0})
        if not size:
            print("! Trang cũ không khai báo kích thước — đang giả định 1080x1920 (dùng --size để đổi).")
    return cfg


def pick(all_items, wanted):
    if wanted is None:
        return list(all_items)
    want = [x.strip().strip("'\"") for x in wanted.split(",")]
    bad = [x for x in want if x not in all_items]
    if bad:
        sys.exit(f"Không có: {bad}. Có sẵn: {list(all_items)}")
    return want


def variant_name(meta, fmt, theme, n_formats):
    parts = [meta["name"]]
    if theme:
        parts.append(theme)
    if n_formats > 1 and fmt != "default":
        parts.append(fmt)
    if TAG:
        parts.append(TAG)
    return "-".join(parts)


def parse_size(s):
    if not s:
        return None
    w, h = s.lower().split("x")
    return int(w), int(h)


# ---------------------------------------------------------------- export

def export(args):
    html, proj, meta = resolve(args.project)
    out = proj / "export"
    out.mkdir(exist_ok=True)
    audio = args.audio or meta.get("audio")
    if audio:
        audio = (proj / audio) if not pathlib.Path(audio).is_absolute() else pathlib.Path(audio)
        if not audio.exists():
            sys.exit(f"Không thấy file nhạc {audio}")
    ffmpeg = None if args.still and not args.gif else need_ffmpeg()
    made = []
    with sync_playwright() as p:
        browser = launch(p)
        cfg = probe(browser, html, parse_size(args.size))
        fmts = pick(cfg["formats"], args.format)
        themes = pick(cfg["themes"], args.theme)
        fps, dur, poster = cfg["fps"], cfg["duration"], cfg.get("poster", cfg["duration"])
        for fmt in fmts:
            w, h = cfg["formats"][fmt]
            for theme in themes:
                stem = variant_name(meta, fmt, theme, len(cfg["formats"]))
                page = open_page(browser, url_for(html, fmt, theme), w, h)
                clip = {"x": 0, "y": 0, "width": w, "height": h}
                # Ảnh tĩnh tại thời điểm poster
                page.evaluate(f"window.seek({poster})")
                jpg, png = out / f"{stem}.jpg", out / f"{stem}.png"
                page.screenshot(path=str(jpg), type="jpeg", quality=92, clip=clip)
                page.screenshot(path=str(png), type="png", clip=clip)
                made += [jpg, png]
                if args.still or not dur:
                    page.close()
                    print(f"✓ {stem}: ảnh tĩnh")
                    continue
                mp4 = out / f"{stem}.mp4"
                frames = round(fps * dur)
                kind = "mjpeg" if args.fast else "png"
                enc = subprocess.Popen(
                    [ffmpeg, "-y", "-loglevel", "error", "-f", "image2pipe", "-c:v", kind, "-framerate", str(fps),
                     "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p",
                     "-movflags", "+faststart", str(mp4)], stdin=subprocess.PIPE)
                t0 = time.time()
                for i in range(frames):
                    page.evaluate(f"window.seek({i / fps})")
                    shot = page.screenshot(type="jpeg", quality=95, clip=clip) if args.fast \
                        else page.screenshot(type="png", clip=clip)
                    enc.stdin.write(shot)
                    if i % (fps * 2) == 0:
                        print(f"  {stem}: frame {i}/{frames}", flush=True)
                enc.stdin.close()
                if enc.wait() != 0:
                    sys.exit(f"ffmpeg lỗi khi ghép {mp4.name}")
                page.close()
                finish_video(ffmpeg, mp4, jpg, audio, dur)
                made.append(mp4)
                if args.gif:
                    gif = mp4.with_suffix(".gif")
                    subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-i", str(mp4), "-vf",
                                    "fps=15,scale=540:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=160[p];[b][p]paletteuse=dither=bayer:bayer_scale=4",
                                    str(gif)], check=True)
                    made.append(gif)
                print(f"✓ {stem}: {frames} frame trong {time.time() - t0:.0f}s")
        browser.close()
    print("\nĐã xuất vào", out)
    for f in made:
        print(f"  {f.name:40s} {f.stat().st_size / 1024:8.0f} KB")


def finish_video(ffmpeg, mp4, cover, audio, dur):
    """Ghép nhạc (nếu có) và gắn ảnh bìa vào MP4."""
    tmp = mp4.with_name(mp4.stem + ".tmp.mp4")
    # Mọi -i phải đứng trước: tuỳ chọn đặt trước một -i là tuỳ chọn của ĐẦU VÀO đó (ffmpeg báo EINVAL với -af/-c:a)
    cmd = [ffmpeg, "-y", "-loglevel", "error", "-i", str(mp4)]
    if audio:
        cmd += ["-i", str(audio)]
    cmd += ["-i", str(cover)]
    maps = ["-map", "0:v:0", "-map", f"{2 if audio else 1}:v", "-c:v", "copy", "-disposition:v:1", "attached_pic"]
    if audio:
        maps += ["-map", "1:a", "-af", f"afade=t=out:st={max(0, dur - 0.6):.3f}:d=0.600", "-c:a", "aac", "-b:a", "192k"]
    maps += ["-t", str(dur)]                                 # nhạc dài hơn video: cắt đúng thời lượng
    subprocess.run(cmd + maps + ["-movflags", "+faststart", str(tmp)], check=True)
    tmp.replace(mp4)


# ---------------------------------------------------------------- check

PROBE_JS = r"""
() => {
  const stage = document.querySelector('.stage') || document.body;
  const sr = stage.getBoundingClientRect();
  const inline = new Set(['inline', 'inline-block', 'inline-flex', 'contents']);
  const blocks = new Map(), nodes = new Map();
  const walker = document.createTreeWalker(stage, NodeFilter.SHOW_TEXT);
  for (let n; (n = walker.nextNode());) {
    if (!n.textContent.trim()) continue;
    let el = n.parentElement;
    const leaf = el;
    while (el !== stage && inline.has(getComputedStyle(el).display)) el = el.parentElement;
    if (!blocks.has(el)) { blocks.set(el, leaf); nodes.set(el, []); }
    nodes.get(el).push(n);
  }
  const vis = el => { for (let e = el; e && e !== document.body; e = e.parentElement) {
      const s = getComputedStyle(e); if (s.display === 'none' || s.visibility === 'hidden' || +s.opacity < .05) return false; }
    return true; };
  const loaded = new Set([...document.fonts].filter(f => f.status === 'loaded').map(f => f.family.replace(/["']/g, '')));
  const declared = new Set([...document.fonts].map(f => f.family.replace(/["']/g, '')));
  const generic = new Set(['serif', 'sans-serif', 'monospace', 'cursive', 'fantasy', 'system-ui', 'ui-serif', 'ui-sans-serif']);
  const out = [];
  for (const [el, leaf] of blocks) {
    if (!vis(leaf)) continue;
    // Hộp của khối = chỉ các mảnh chữ của chính nó (không gộp khối con lồng bên trong, ví dụ dòng 2 của tiêu đề)
    const rects = nodes.get(el).flatMap(n => { const r = document.createRange(); r.selectNodeContents(n);
      return [...r.getClientRects()]; }).filter(x => x.width > 0 && x.height > 0);
    if (!rects.length) continue;
    const x0 = Math.min(...rects.map(x => x.left)) - sr.left, y0 = Math.min(...rects.map(x => x.top)) - sr.top;
    const x1 = Math.max(...rects.map(x => x.right)) - sr.left, y1 = Math.max(...rects.map(x => x.bottom)) - sr.top;
    const s = getComputedStyle(leaf);
    const family = s.fontFamily.split(',')[0].trim().replace(/["']/g, '');
    const text = nodes.get(el).map(n => n.textContent).join(' ').replace(/\s+/g, ' ').trim();
    // Kiểm từng mảnh chữ theo đúng kiểu (nghiêng/đậm) của nó; liệt kê ký tự rơi sang font dự phòng
    let font = 'ok';
    const missing = new Set();
    for (const n of nodes.get(el)) {
      const ns = getComputedStyle(n.parentElement), fam = ns.fontFamily.split(',')[0].trim().replace(/["']/g, '');
      if (!generic.has(fam) && !declared.has(fam)) { font = 'không được nạp — đang hiện bằng font dự phòng'; break; }
      if (!declared.has(fam)) continue;
      for (const ch of new Set(n.textContent.replace(/\s/g, '')))
        if (!document.fonts.check(`${ns.fontStyle} ${ns.fontWeight} 16px "${fam}"`, ch)) missing.add(ch);
    }
    if (font === 'ok' && missing.size) font = `ký tự ${[...missing].join(' ')} chưa có font (đang dùng font dự phòng)`;
    else if (font === 'ok' && declared.has(family) && !loaded.has(family)) font = 'chưa tải xong';
    // Đo mực chữ thật: baseline dòng đầu/cuối, đỉnh nét cao nhất, đáy đuôi chữ thấp nhất, mép trái mực của ký tự đầu
    const cv = (window.__cv ||= document.createElement('canvas').getContext('2d'));
    const fontOf = e => { const z = getComputedStyle(e); return `${z.fontStyle} ${z.fontWeight} ${z.fontSize} ${z.fontFamily}`; };
    const ns = nodes.get(el), first = ns[0], last = ns[ns.length - 1];
    const charRect = (n, i) => { const rr = document.createRange(); rr.setStart(n, i); rr.setEnd(n, i + 1); return rr.getBoundingClientRect(); };
    const fi = first.textContent.search(/\S/), li = last.textContent.search(/\S\s*$/);
    cv.font = fontOf(first.parentElement);
    const fm = cv.measureText(first.textContent[fi]), r0 = charRect(first, fi);
    const base0 = r0.top + fm.fontBoundingBoxAscent - sr.top;
    let asc = 0, desc = 0;
    for (const n of ns) { cv.font = fontOf(n.parentElement);
      for (const ch of new Set(n.textContent.replace(/\s/g, ''))) { const m = cv.measureText(ch);
        asc = Math.max(asc, m.actualBoundingBoxAscent); desc = Math.max(desc, m.actualBoundingBoxDescent); } }
    cv.font = fontOf(last.parentElement);
    const r1 = charRect(last, li), base1 = r1.top + cv.measureText(last.textContent[li]).fontBoundingBoxAscent - sr.top;
    const lines = Math.max(1, Math.round((base1 - base0) / parseFloat(s.fontSize) / 0.9) + 1);
    out.push({ text: text.slice(0, 60), box: [x0, y0, x1, y1].map(v => Math.round(v)),
      inkTop: Math.round(base0 - asc), inkBottom: Math.round(base1 + desc), inkLeft: +(r0.left - sr.left - fm.actualBoundingBoxLeft).toFixed(1),
      boxLeft: Math.round(r0.left - sr.left), lines, lh: parseFloat(s.lineHeight) || parseFloat(s.fontSize) * 1.2,
      asc: Math.round(asc), desc: Math.round(desc),
      size: parseFloat(s.fontSize), weight: +s.fontWeight || 400, family, font, color: s.color,
      fill: s.webkitTextFillColor, align: getComputedStyle(el).textAlign,
      overflow: el.scrollWidth > el.clientWidth + 1 || el.scrollHeight > el.clientHeight + 1 && getComputedStyle(el).overflow !== 'visible' });
  }
  // Thống kê token: số giá trị khác nhau của bo góc, bóng đổ, màu chữ
  const all = [...stage.querySelectorAll('*')].filter(vis);
  const uniq = f => [...new Set(all.map(f).filter(Boolean))];
  return { blocks: out, stageBg: getComputedStyle(stage).backgroundColor,
    radii: uniq(e => { const v = getComputedStyle(e).borderTopLeftRadius; return v !== '0px' ? v : null; }),
    shadows: uniq(e => { const v = getComputedStyle(e).boxShadow; return v !== 'none' ? v : null; }) };
}
"""

# Lấy điểm ảnh nền (đã ẩn chữ) trong từng khung chữ, tính contrast ở mức 10% điểm ảnh tệ nhất
CONTRAST_JS = r"""
async ([png, blocks]) => {
  const img = new Image(); img.src = 'data:image/png;base64,' + png; await img.decode();
  const c = document.createElement('canvas'); c.width = img.width; c.height = img.height;
  const g = c.getContext('2d'); g.drawImage(img, 0, 0);
  const lin = v => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; };
  const L = (r, gg, b) => .2126 * lin(r) + .7152 * lin(gg) + .0722 * lin(b);
  const parse = s => (s.match(/[\d.]+/g) || []).map(Number);
  return blocks.map(b => {
    const col = parse(b.fill && !b.fill.startsWith('rgba(0, 0, 0, 0)') ? b.fill : b.color);
    if (col.length > 3 && col[3] < .5) return null;   // chữ trong suốt/gradient: kiểm bằng mắt
    const [x0, y0, x1, y1] = b.box.map(v => Math.max(0, v));
    const w = Math.min(c.width, x1) - x0, h = Math.min(c.height, y1) - y0;
    if (w < 2 || h < 2) return null;
    const d = g.getImageData(x0, y0, w, h).data, Lt = L(col[0], col[1], col[2]), ratios = [];
    const step = Math.max(1, Math.floor(Math.sqrt(w * h / 4000)));
    for (let y = 0; y < h; y += step) for (let x = 0; x < w; x += step) {
      const i = (y * w + x) * 4, Lb = L(d[i], d[i + 1], d[i + 2]);
      ratios.push((Math.max(Lt, Lb) + .05) / (Math.min(Lt, Lb) + .05));
    }
    ratios.sort((a, b) => a - b);
    return { p10: ratios[Math.floor(ratios.length * .1)], median: ratios[Math.floor(ratios.length / 2)] };
  });
}
"""


# Khoảng thở giữa các khối lớn (hình, thẻ, thanh): đo bằng khung thật sau transform 3D.
# "Khối" = một phần tử con của stage (hoặc của lớp bọc phủ gần kín stage như .world/.deck/.ui) có vẽ nền đặc,
# gradient tuyến tính, viền hay ảnh; quầng sáng radial-gradient không tính. Chồng lên nhau là cố ý (lớp kính
# đè hình) nên bỏ qua; chỉ cảnh báo khi hai khối gần chạm mà chưa chạm.
GAP_JS = r"""
(minGap) => {
  const stage = document.querySelector('.stage') || document.body, S = stage.getBoundingClientRect();
  const SA = S.width * S.height;
  const alpha = c => { const m = c.match(/rgba?\(([^)]+)\)/); if (!m) return 0; const v = m[1].split(/[ ,\/]+/).filter(Boolean); return v.length > 3 ? parseFloat(v[3]) : 1; };
  const visible = e => { for (let n = e; n && n !== stage.parentElement; n = n.parentElement) {
      const cs = getComputedStyle(n); if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) < .05) return false; }
    return true; };
  const painted = e => { const cs = getComputedStyle(e), bi = cs.backgroundImage;
    if (['IMG', 'VIDEO', 'svg'].includes(e.tagName)) return true;
    if (alpha(cs.backgroundColor) >= .08) return true;
    if (bi && bi !== 'none' && !/^radial-gradient/.test(bi.trim())) return true;
    return parseFloat(cs.borderTopWidth) > 0 && alpha(cs.borderTopColor) >= .08; };
  const units = [];
  const walk = el => { for (const c of el.children) {
      const r = c.getBoundingClientRect();
      if (r.width * r.height >= .85 * SA && !painted(c)) { walk(c); continue; }      // lớp bọc: đi vào trong
      if (c.tagName === 'CANVAS' || c.tagName === 'SCRIPT' || c.tagName === 'STYLE') continue;
      let box = null;
      for (const e of [c, ...c.querySelectorAll('*')]) {
        if (!painted(e) || !visible(e)) continue;
        const q = e.getBoundingClientRect(); if (q.width < 2 || q.height < 2) continue;
        box = box ? [Math.min(box[0], q.left), Math.min(box[1], q.top), Math.max(box[2], q.right), Math.max(box[3], q.bottom)]
                  : [q.left, q.top, q.right, q.bottom];
      }
      if (!box) continue;
      const bw = box[2] - box[0], bh = box[3] - box[1];
      if (bw * bh >= .6 * SA) continue;                                              // nền
      if (bw < .12 * S.width && bh < .12 * S.height) continue;                       // chi tiết nhỏ
      units.push({ name: (c.id ? '#' + c.id : '.' + [...c.classList].join('.')) || c.tagName.toLowerCase(), box });
  } };
  walk(stage);
  const out = [];
  for (let i = 0; i < units.length; i++) for (let j = i + 1; j < units.length; j++) {
    const [a, b] = [units[i].box, units[j].box];
    const ox = Math.min(a[2], b[2]) - Math.max(a[0], b[0]), oy = Math.min(a[3], b[3]) - Math.max(a[1], b[1]);
    const nw = Math.min(a[2] - a[0], b[2] - b[0]), nh = Math.min(a[3] - a[1], b[3] - b[1]);
    let gap = null;
    if (ox > .3 * nw && oy < 0) gap = -oy;                                           // trên - dưới
    else if (oy > .3 * nh && ox < 0) gap = -ox;                                      // trái - phải
    if (gap !== null && gap < minGap) out.push({ a: units[i].name, b: units[j].name, gap: Math.round(gap) });
  }
  return out;
}
"""


def check(args):
    html, proj, meta = resolve(args.project)
    out = proj / "_check"
    out.mkdir(exist_ok=True)
    ffmpeg = shutil.which("ffmpeg")
    report, total_fail, total_warn = [], 0, 0
    with sync_playwright() as p:
        browser = launch(p)
        cfg = probe(browser, html, parse_size(args.size))
        fmts = pick(cfg["formats"], args.format)
        themes = pick(cfg["themes"], args.theme)
        for fmt in fmts:
            w, h = cfg["formats"][fmt]
            k = w / 1080                      # quy đổi ngưỡng cỡ chữ theo bề rộng canvas
            for theme in themes:
                stem = variant_name(meta, fmt, theme, len(cfg["formats"]))
                page = open_page(browser, url_for(html, fmt, theme), w, h)
                page.evaluate(f"window.seek({cfg.get('poster', cfg['duration'])})")
                safe = page.evaluate("window.scene ? window.scene.safe : null") or \
                    {"top": 0, "bottom": 0, "left": 0, "right": 0}
                data = page.evaluate(PROBE_JS)
                clip = {"x": 0, "y": 0, "width": w, "height": h}
                poster_png = out / f"{stem}.png"
                page.screenshot(path=str(poster_png), clip=clip)
                # Ẩn chữ để đo nền phía sau
                page.add_style_tag(content=".stage, .stage * { color: transparent !important; "
                                           "-webkit-text-fill-color: transparent !important; "
                                           "text-shadow: none !important; -webkit-text-stroke: 0 !important; }")
                bg = base64.b64encode(page.screenshot(type="png", clip=clip)).decode()
                con = page.evaluate(CONTRAST_JS, [bg, data["blocks"]])
                frames = []
                extra, small = {}, {}                         # chữ ở các cảnh khác khung poster (chỉ khi --scenes)
                min_gap = round(24 * min(w, h) / 1080)
                tight = {}                                    # (khối a, khối b) -> [khoảng hở nhỏ nhất, giây]
                def note_gaps(t):
                    for g in page.evaluate(GAP_JS, min_gap):
                        key = (g["a"], g["b"])
                        if key not in tight or g["gap"] < tight[key][0]:
                            tight[key] = [g["gap"], t]
                if not cfg["duration"]:
                    note_gaps(None)
                if cfg["duration"]:
                    page.close()
                    page = open_page(browser, url_for(html, fmt, theme), w, h)
                    for i in range(8):
                        t = cfg["duration"] * (i + .5) / 8
                        page.evaluate(f"window.seek({t})")
                        note_gaps(t)
                        f = out / f".frame{i}.png"
                        page.screenshot(path=str(f), clip=clip)
                        frames.append(f)
                    if getattr(args, "scenes", False):
                        # Video nhiều cảnh: khung poster chỉ thấy chữ của MỘT cảnh. Đo tương phản và cỡ chữ mỗi 0,5 giây,
                        # chỉ tính là lỗi khi trượt ở 2 lần đo liên tiếp (bỏ qua khoảnh khắc đang chuyển cảnh).
                        hid = open_page(browser, url_for(html, fmt, theme), w, h)
                        hid.add_style_tag(content=".stage, .stage * { color: transparent !important; "
                                           "-webkit-text-fill-color: transparent !important; "
                                           "text-shadow: none !important; -webkit-text-stroke: 0 !important; }")
                        at_poster, streak = {b["text"] for b in data["blocks"]}, {}
                        for i in range(int(cfg["duration"] / .5) + 1):
                            t = min(cfg["duration"], i * .5)
                            page.evaluate(f"window.seek({t})")
                            hid.evaluate(f"window.seek({t})")
                            blocks = page.evaluate(PROBE_JS)["blocks"]
                            shot = base64.b64encode(hid.screenshot(type="png", clip=clip)).decode()
                            bad = set()
                            for b, c in zip(blocks, hid.evaluate(CONTRAST_JS, [shot, blocks])):
                                if b["text"] in at_poster or not c:
                                    continue
                                if b["size"] < 24 * k:
                                    small[b["text"]] = (b["size"], t)
                                large = b["size"] >= 64 * k or (b["size"] >= 52 * k and b["weight"] >= 600)
                                need = 3.0 if large else 4.5
                                if c["p10"] < need:
                                    bad.add(b["text"])
                                    streak[b["text"]] = streak.get(b["text"], 0) + 1
                                    if streak[b["text"]] >= 2 and (b["text"] not in extra or c["p10"] < extra[b["text"]][0]):
                                        extra[b["text"]] = (c["p10"], need, t, c.get("median", c["p10"]))
                            for key in list(streak):
                                if key not in bad:
                                    streak[key] = 0
                        hid.close()
                page.close()

                fails, warns, rows = [], [], []
                families = {b["family"] for b in data["blocks"]}
                sizes = sorted({round(b["size"]) for b in data["blocks"]}, reverse=True)
                for b, c in zip(data["blocks"], con):
                    x0, y0, x1, y1 = b["box"]
                    tag = f"«{b['text'][:32]}»"
                    large = b["size"] >= 64 * k or (b["size"] >= 52 * k and b["weight"] >= 600)
                    need = 3.0 if large else 4.5
                    if c:
                        ok = c["p10"] >= need
                        rows.append(f"| {b['text'][:34]} | {b['size']:.0f}px | {b['family']} | "
                                    f"{c['p10']:.1f} (cần {need}) | {'✓' if ok else '✗'} |")
                        if not ok:
                            (fails if c["p10"] < need * .75 else warns).append(
                                f"Contrast {tag} = {c['p10']:.1f}:1 ở vùng tệ nhất, cần ≥ {need}:1")
                    else:
                        rows.append(f"| {b['text'][:34]} | {b['size']:.0f}px | {b['family']} | – (chữ gradient/trong suốt: xem bằng mắt) | · |")
                    if x0 < 0 or y0 < 0 or x1 > w or y1 > h:
                        fails.append(f"Chữ {tag} bị cắt ra ngoài khung")
                    elif x0 < safe["left"] or y0 < safe["top"] or x1 > w - safe["right"] or y1 > h - safe["bottom"]:
                        warns.append(f"Chữ {tag} nằm ngoài safe zone (bị UI nền tảng che hoặc sát mép)")
                    if b["overflow"]:
                        fails.append(f"Chữ {tag} tràn khỏi khung chứa")
                    if b["font"] != "ok":
                        fails.append(f"Font {b['family']} cho {tag}: {b['font']}")
                    if b["size"] < 24 * k:
                        fails.append(f"Chữ {tag} cỡ {b['size']:.0f}px — dưới mức tối thiểu {24 * k:.0f}px")
                    elif b["size"] < 32 * k and len(b["text"]) > 40:
                        warns.append(f"Đoạn {tag} dài mà cỡ {b['size']:.0f}px — khó đọc trên điện thoại, nên ≥ {32 * k:.0f}px")
                for text, (p10, need, t, med) in sorted(extra.items(), key=lambda kv: kv[1][2]):
                    if med >= need:                           # phần lớn khối chữ đạt: thường là khối hai màu (từ được tô nền), máy chỉ biết một màu
                        warns.append(f"Contrast «{text[:32]}» ở giây {t:.1f}: một phần khối chỉ {p10:.1f}:1 (phần lớn đạt {med:.1f}:1) — "
                                     "nếu khối có từ đổi màu/ tô nền thì xem bằng mắt")
                    else:
                        (fails if p10 < need * .75 else warns).append(
                            f"Contrast «{text[:32]}» = {p10:.1f}:1 ở giây {t:.1f} (cảnh khác khung poster), cần ≥ {need}:1")
                for text, (size, t) in sorted(small.items(), key=lambda kv: kv[1][1]):
                    fails.append(f"Chữ «{text[:32]}» cỡ {size:.0f}px ở giây {t:.1f} — dưới mức tối thiểu {24 * k:.0f}px")
                if cfg["duration"] >= 8 and not getattr(args, "scenes", False):
                    warns.append("Video dài: chỉ mới soát chữ ở khung poster — chạy lại với --scenes để soát chữ ở mọi cảnh")
                if len(families) > 2:
                    warns.append(f"Dùng {len(families)} họ font ({', '.join(sorted(families))}) — nên ≤ 2")
                for a, b2 in zip(sizes, sizes[1:]):
                    if a / b2 < 1.2 and a >= 40 * k:
                        warns.append(f"Hai cấp chữ {a}px và {b2}px quá gần nhau (×{a / b2:.2f}) — phân cấp mờ, nên ≥ ×1.25")
                if len(data["radii"]) > 3:
                    warns.append(f"{len(data['radii'])} kiểu bo góc khác nhau — nên gom về ≤ 3")
                if len(data["shadows"]) > 3:
                    warns.append(f"{len(data['shadows'])} kiểu đổ bóng khác nhau — nên ≤ 3 mức")
                # (1) Khoảng cách dòng trong một khối nhiều dòng: đuôi chữ dòng trên vs nét cao/dấu dòng dưới
                for b in data["blocks"]:
                    if b["lines"] > 1 and b["size"] >= 40 * k:
                        clear = b["lh"] - b["asc"] - b["desc"]
                        if clear < .06 * b["size"]:
                            (fails if clear < 0 else warns).append(
                                f"Dòng trong «{b['text'][:28]}» quá sát: chỉ còn {clear:.0f}px giữa đuôi chữ và dấu/nét cao "
                                f"(line-height {b['lh'] / b['size']:.2f}) — tiếng Việt nên ≥ {(b['asc'] + b['desc']) / b['size'] + .08:.2f}")
                # (2) Khoảng cách mực giữa các khối chữ xếp chồng (cùng cột)
                stack = sorted([b for b in data["blocks"]], key=lambda b: b["inkTop"])
                gaps = []
                for a, b2 in zip(stack, stack[1:]):
                    if min(a["box"][2], b2["box"][2]) - max(a["box"][0], b2["box"][0]) <= 0:
                        continue
                    gap = b2["inkTop"] - a["inkBottom"]
                    big = max(a["size"], b2["size"])
                    gaps.append(f"«{a['text'][:14]}»→«{b2['text'][:14]}» {gap}px")
                    if gap < .06 * big:
                        (fails if gap < 0 else warns).append(
                            f"«{a['text'][:20]}» và «{b2['text'][:20]}» gần như chạm nhau (mực chữ cách {gap}px)")
                # (3) Căn quang học: các khối cùng mép trái nhưng mực chữ đầu dòng lệch nhau
                groups = {}
                for b in data["blocks"]:
                    if b["align"] in ("left", "start"):
                        groups.setdefault(round(b["boxLeft"] / 24), []).append(b)
                for grp in groups.values():
                    if len(grp) < 2:
                        continue
                    lo, hi = min(grp, key=lambda b: b["inkLeft"]), max(grp, key=lambda b: b["inkLeft"])
                    if hi["inkLeft"] - lo["inkLeft"] > max(3, .02 * hi["size"]):
                        warns.append(f"Lệch mép trái quang học {hi['inkLeft'] - lo['inkLeft']:.0f}px: «{hi['text'][:18]}» "
                                     f"thụt vào so với «{lo['text'][:18]}» — bù bằng margin-left âm cho khối thụt")
                # (4) Số tông màu chữ
                # chữ khắc âm bản (cùng màu nền trang, ví dụ chữ trong con dấu) không tính là một tông riêng
                tones = {b["color"] for b in data["blocks"]} - {data.get("stageBg")}
                if len(tones) > 3:
                    warns.append(f"{len(tones)} màu chữ khác nhau — nên ≤ 3 (chữ chính, chữ phụ, một màu nhấn)")
                lefts = {round(b["box"][0] / 8) for b in data["blocks"] if b["align"] in ("left", "start")}
                centers = {round((b["box"][0] + b["box"][2]) / 16) for b in data["blocks"] if b["align"] == "center"}
                if len(lefts) + len(centers) > 4:
                    warns.append(f"{len(lefts) + len(centers)} trục căn lề khác nhau — bố cục có thể rời rạc")

                for (ua, ub), (gap, t) in sorted(tight.items(), key=lambda kv: kv[1][0]):
                    when = f" ở giây {t:.1f}" if t is not None else ""
                    warns.append(f"Khối {ua} và {ub} chỉ cách nhau {gap}px{when} — trông dính, nên ≥ {min_gap}px "
                                 "(hoặc chồng hẳn lên nhau nếu cố ý)")

                review = make_review(ffmpeg, out, stem, poster_png, frames, w, h)
                for f in frames:
                    f.unlink(missing_ok=True)
                total_fail += len(fails)
                total_warn += len(warns)
                verdict = "❌ CHƯA ĐẠT" if fails else ("⚠️ ĐẠT, CÓ GÓP Ý" if warns else "✅ ĐẠT")
                report += [f"## {stem} ({w}×{h}) — {verdict}", ""]
                report += [f"- ❌ {x}" for x in fails] + [f"- ⚠️ {x}" for x in warns]
                if not fails and not warns:
                    report.append("- Không phát hiện lỗi đo được.")
                report += ["", "| Chữ | Cỡ | Font | Contrast (10% tệ nhất) | |", "|---|---|---|---|---|", *rows, ""]
                report += [f"Thang cỡ chữ: {' → '.join(f'{s}px' for s in sizes)}  ·  "
                           f"bo góc: {len(data['radii'])} kiểu  ·  đổ bóng: {len(data['shadows'])} kiểu", "",
                           "Khoảng cách mực chữ giữa các khối (nhịp dọc): " + (" · ".join(gaps) or "–"), ""]
                if review:
                    report += [f"Ảnh xem lại bằng mắt: `{review.name}` — gốc · nheo mắt (làm mờ) · ảnh xám · "
                               "cỡ feed 300px" + (" · 8 khoảnh khắc của video" if frames else ""), ""]
                icon = "❌" if fails else ("⚠️" if warns else "✅")
                print(f"{icon} {stem}: {len(fails)} lỗi, {len(warns)} góp ý")
                for x in fails:
                    print("   ❌", x)
                for x in warns:
                    print("   ⚠️", x)
        browser.close()

    head = [f"# Kiểm tra thiết kế — {meta['name']}", "",
            f"Tổng: {total_fail} lỗi, {total_warn} góp ý. Lỗi (❌) phải sửa trước khi giao; góp ý (⚠️) cân nhắc.",
            "Máy chỉ đo được tầng **Đúng**. Tầng **Rõ** và **Hay** xem ảnh review: nheo mắt vẫn thấy điểm nhìn đầu tiên? "
            "Ảnh xám vẫn phân cấp? Cỡ 300px vẫn đọc được tiêu đề?", ""]
    (out / "report.md").write_text("\n".join(head + report), encoding="utf-8")
    print("\nBáo cáo:", out / "report.md")
    return 1 if total_fail else 0


def make_review(ffmpeg, out, stem, poster, frames, w, h):
    if not ffmpeg:
        print("  (không có ffmpeg: bỏ qua ảnh xem lại)")
        return None
    review = out / f"{stem}-review.jpg"
    H = 720
    # gốc | làm mờ (phép nheo mắt) | ảnh xám | cỡ feed 300px (phóng lại cho dễ so)
    fc = (f"[0:v]scale=-2:{H},split=4[a][b][c][d];[b]gblur=sigma=14[b2];[c]hue=s=0[c2];"
          f"[d]scale=300:-2,scale=-2:{H}:flags=neighbor[d2];[a][b2][c2][d2]hstack=4[top]")
    cmd = [ffmpeg, "-y", "-loglevel", "error", "-i", str(poster)]
    if frames:
        for f in frames:
            cmd += ["-i", str(f)]
        tw = round(4 * H * w / h / 8 / 2) * 2   # 8 ô cùng tổng bề rộng với hàng trên
        ins = "".join(f"[{i + 1}:v]scale={tw}:-2[f{i}];" for i in range(8))
        fc += ";" + ins + "".join(f"[f{i}]" for i in range(8)) + "hstack=8[bot];[top][bot]vstack=2:shortest=0[o]"
        fc = fc.replace("hstack=4[top]", "hstack=4,scale=" + str(tw * 8) + ":-2[top]")
    else:
        fc = fc.replace("[top]", "[o]")
    r = subprocess.run(cmd + ["-filter_complex", fc, "-map", "[o]", "-q:v", "3", str(review)],
                       capture_output=True, text=True)
    if r.returncode != 0:
        print("  (ảnh xem lại lỗi:", r.stderr.strip()[:200], ")")
        return None
    return review


# ---------------------------------------------------------------- review (hội đồng 5 vai)

# Đánh dấu các khối chữ ở khung poster, rồi ở từng thời điểm đo: chữ đã hiện rõ (opacity hiệu dụng) và đã về vị trí chưa
TAG_JS = r"""
() => {
  const stage = document.querySelector('.stage') || document.body, sr = stage.getBoundingClientRect();
  const inline = new Set(['inline', 'inline-block', 'inline-flex', 'contents']), seen = new Set(), out = [];
  const walker = document.createTreeWalker(stage, NodeFilter.SHOW_TEXT);
  for (let n; (n = walker.nextNode());) {
    if (!n.textContent.trim()) continue;
    let el = n.parentElement;
    while (el !== stage && inline.has(getComputedStyle(el).display)) el = el.parentElement;
    if (seen.has(el)) continue; seen.add(el);
    const b = el.getBoundingClientRect();
    out.push({ i: out.length, hid: b.width === 0, size: parseFloat(getComputedStyle(n.parentElement).fontSize), y: b.top - sr.top, x: b.left - sr.left,
               text: (el.innerText || el.textContent || '').replace(/\s+/g, ' ').trim().slice(0, 30) });
    el.dataset.rv = out.length - 1;
  }
  window.__rv = out;
  return out;
}
"""
READY_JS = r"""
() => {
  const stage = document.querySelector('.stage') || document.body, sr = stage.getBoundingClientRect();
  return window.__rv.map(r => {
    const el = stage.querySelector(`[data-rv="${r.i}"]`); if (!el) return false;
    // opacity hiệu dụng = tích opacity từ chữ lên tới stage; lấy chữ con có opacity thấp nhất (chữ tách từng từ)
    const eff = e => { let o = 1; for (; e && e !== stage.parentElement; e = e.parentElement) o *= +getComputedStyle(e).opacity; return o; };
    let op = eff(el); for (const c of el.querySelectorAll('*')) op = Math.min(op, eff(c));
    const b = el.getBoundingClientRect();
    if (b.width === 0) return false;                       // đang ẩn (cảnh khác) thì chưa đọc được
    if (r.hid) {                                           // ẩn ở khung poster: không có vị trí chuẩn, coi là xong khi hiện rõ và đứng yên giữa hai lần đo
      const pv = (window.__rvp || (window.__rvp = {}))[r.i]; window.__rvp[r.i] = [b.top, b.left];
      return op > .6 && !!pv && Math.abs(pv[0] - b.top) < 8 && Math.abs(pv[1] - b.left) < 8;
    }
    return op > .6 && Math.abs(b.top - sr.top - r.y) < 8 && Math.abs(b.left - sr.left - r.x) < 8;
  });
}
"""
DIFF_JS = r"""
async ([a, b]) => {
  const load = async s => { const i = new Image(); i.src = 'data:image/jpeg;base64,' + s; await i.decode(); return i; };
  const [A, B] = await Promise.all([load(a), load(b)]);
  const w = 120, h = Math.round(A.height * w / A.width), px = i => { const c = document.createElement('canvas');
    c.width = w; c.height = h; const g = c.getContext('2d'); g.drawImage(i, 0, 0, w, h); return g.getImageData(0, 0, w, h).data; };
  const p = px(A), q = px(B); let s = 0;
  for (let k = 0; k < p.length; k += 4) s += Math.abs(p[k] - q[k]) + Math.abs(p[k + 1] - q[k + 1]) + Math.abs(p[k + 2] - q[k + 2]);
  return s / (p.length / 4) / 3;
}
"""
BG_JS = r"""
async (png) => {
  const i = new Image(); i.src = 'data:image/png;base64,' + png; await i.decode();
  const c = document.createElement('canvas'); c.width = 90; c.height = Math.round(i.height * 90 / i.width);
  const g = c.getContext('2d'); g.drawImage(i, 0, 0, c.width, c.height);
  const d = g.getImageData(0, 0, c.width, c.height).data; let r = 0, gg = 0, b = 0, n = 0;
  for (let k = 0; k < d.length; k += 4) { r += d[k]; gg += d[k + 1]; b += d[k + 2]; n++; }
  r /= n * 255; gg /= n * 255; b /= n * 255;
  const mx = Math.max(r, gg, b), mn = Math.min(r, gg, b), l = (mx + mn) / 2;
  const s = mx === mn ? 0 : (l > .5 ? (mx - mn) / (2 - mx - mn) : (mx - mn) / (mx + mn));
  return { hex: '#' + [r, gg, b].map(v => Math.round(v * 255).toString(16).padStart(2, '0')).join(''), l, s };
}
"""

ROLES = [
    ("Art Director", "ý tưởng và tính riêng",
     ["Thiết kế có một ý tưởng riêng không, hay là công thức quen thuộc của thể loại? Đổi tên sản phẩm/sự kiện có còn dùng được không (nếu còn: thiếu ý tưởng)?",
      "Điểm nhìn đầu tiên khi nheo mắt (ảnh làm mờ) có đúng là thứ quan trọng nhất không?",
      "Khoảng trống có chủ ý hay là chỗ bị bỏ quên? Mảng hình có đặc quá, đều quá (trông như clip-art) không?"]),
    ("Typographer", "chữ và lưới",
     ["Phân cấp đọc theo đúng thứ tự mong muốn? Thang cỡ chữ có nhịp rõ?",
      "Mép trái/phải có thật sự thẳng khi nhìn (căn quang học)? Phần tử phụ có khớp đúng đường của khối chữ?",
      "Ngắt dòng: từ ghép tiếng Việt có bị tách, có chữ mồ côi, dấu có chạm nhau?"]),
    ("Màu sắc & văn hoá", "màu, chất liệu, ngữ cảnh",
     ["Màu nền có đúng cảm xúc (rực rỡ / sang / ấm) hay bị đục, ngả nâu, xám?",
      "Màu nhấn có còn là một màu duy nhất, dùng đúng chỗ? Theme phụ có giữ được tinh thần chủ đề?",
      "Biểu tượng văn hoá dùng đúng, không sáo rỗng, không sai ngữ cảnh?"]),
    ("Motion Designer", "nhịp và chuyển động",
     ["Giây đầu có đủ hook cho feed lướt nhanh? Thứ tự xuất hiện có kể đúng câu chuyện?",
      "Đoạn giữ cuối có còn chuyển động nhẹ giữ mắt, hay đứng im?",
      "Easing có cảm giác vật lý (vào nhanh, dừng mềm), vòng lặp có liền mạch?"]),
    ("Social & hiệu quả", "đăng thật, dùng thật",
     ["Ở cỡ feed (ảnh 300px) tiêu đề còn đọc được và nổi bật giữa các bài khác?",
      "Safe zone, dung lượng, tỉ lệ đúng nền tảng?",
      "Có cá nhân hoá / tái sử dụng được (tên người gửi, logo, hàng loạt) không cần sửa code?"]),
]


def review(args):
    """Chạy check, đo thêm số liệu cho từng vai, rồi soạn _check/review.md để chấm bằng mắt."""
    rc = check(args)
    html, proj, meta = resolve(args.project)
    out = proj / "_check"
    metrics = []
    with sync_playwright() as p:
        browser = launch(p)
        cfg = probe(browser, html, parse_size(args.size))
        for fmt in pick(cfg["formats"], args.format):
            w, h = cfg["formats"][fmt]
            for theme in pick(cfg["themes"], args.theme):
                stem = variant_name(meta, fmt, theme, len(cfg["formats"]))
                page = open_page(browser, url_for(html, fmt, theme), w, h)
                poster, dur = cfg.get("poster", cfg["duration"]), cfg["duration"]
                clip = {"x": 0, "y": 0, "width": w, "height": h}
                page.evaluate(f"window.seek({poster})")
                tags = page.evaluate(TAG_JS)
                head = max(range(len(tags)), key=lambda i: tags[i]["size"]) if tags else None
                m = {"stem": stem, "w": w, "h": h, "dur": dur,
                     "head": tags[head]["text"] if tags else "", "head_size": tags[head]["size"] if tags else 0,
                     "params": list((page.evaluate("window.scene ? window.scene.params : {}") or {}).keys())}
                # Màu nền trung bình (ẩn chữ) ở khung poster
                page.add_style_tag(content=".stage *{color:transparent!important;-webkit-text-fill-color:transparent!important}")
                m["bg"] = page.evaluate(BG_JS, base64.b64encode(page.screenshot(type="png", clip=clip)).decode())
                page.close()
                if dur:
                    page = open_page(browser, url_for(html, fmt, theme), w, h)
                    page.evaluate(f"window.seek({poster})")
                    page.evaluate(TAG_JS)
                    step, prev, diffs, hook, allr = .25, None, [], None, None
                    # Video nhiều cảnh: chữ to nhất ở khung poster (giá, logo cuối) không phải tiêu đề mở đầu.
                    # Tính "tiêu đề đọc được" theo dòng chữ lớn ĐẦU TIÊN hiện ra (>= 30% cỡ lớn nhất và >= 48px).
                    top = max((g["size"] for g in tags), default=0)
                    big = [i for i, g in enumerate(tags) if g["size"] >= max(48, .3 * top)]
                    m["hook_text"] = m["head"]
                    for i in range(int(dur / step) + 1):
                        t = round(i * step, 3)
                        page.evaluate(f"window.seek({t})")
                        ready = page.evaluate(READY_JS)
                        if hook is None:
                            first = next((i for i in big if ready[i]), None)
                            if first is not None:
                                hook, m["hook_text"] = t, tags[first]["text"]
                        if allr is None and all(ready):
                            allr = t
                        shot = base64.b64encode(page.screenshot(type="jpeg", quality=60, clip=clip)).decode()
                        if prev:
                            diffs.append((t, page.evaluate(DIFF_JS, [prev, shot])))
                        prev = shot
                    page.close()
                    # Đoạn đứng im dài nhất (bỏ qua 0.7s fade cuối)
                    still, best, start = 0, (0, 0), None
                    for t, d in diffs:
                        if t > dur - .7:
                            break
                        if d < .35:
                            start = start if start is not None else t - step
                            if t - start > best[1] - best[0]:
                                best = (start, t)
                        else:
                            start = None
                    m.update(hook=hook, all_ready=allr, still=best,
                             activity=[(t, round(d, 2)) for t, d in diffs])
                metrics.append(m)
        browser.close()

    lines = [f"# Review hội đồng 5 vai — {meta['name']}", "",
             "Quy trình: (1) đọc số liệu máy đo bên dưới; (2) mở các ảnh `*-review.jpg` và ảnh xuất thật;",
             "(3) mỗi vai trả lời câu hỏi của mình, chấm /10, ghi 1–3 việc sửa cụ thể (đo được, làm được);",
             "(4) tổng hợp: điểm trung bình, ưu tiên sửa theo tác động. Chấm thẳng thắn — mục tiêu là tìm việc sửa, không phải khen.", "",
             f"Kết quả `check`: {'có lỗi ❌ — xem report.md, sửa trước khi chấm thẩm mỹ' if rc else 'không có lỗi ❌ (xem report.md cho góp ý ⚠️)'}.", ""]
    lines += ["## Số liệu máy đo", "", "| Biến thể | Tiêu đề đọc được lúc | Toàn bộ chữ xong lúc | Đoạn đứng im dài nhất | Nền trung bình | Tiêu đề ở cỡ feed 300px |",
              "|---|---|---|---|---|---|"]
    notes = {r[0]: [] for r in ROLES}
    for m in metrics:
        feed = m["head_size"] * 300 / m["w"]
        bgd = m["bg"]
        if m["dur"]:
            still = m["still"][1] - m["still"][0]
            hook_s = f"{m['hook']:.2f}s" if m["hook"] is not None else "không bao giờ"
            if m["hook"] is not None and m.get("hook_text"):
                hook_s += f" («{m['hook_text']}»)"
            all_s = f"{m['all_ready']:.2f}s" if m["all_ready"] is not None else "–"
            still_s = f"{still:.2f}s ({m['still'][0]:.1f}–{m['still'][1]:.1f}s)" if still else "0s"
            if m["hook"] is None or m["hook"] > 1.5:
                notes["Motion Designer"].append(f"❌ {m['stem']}: tiêu đề đọc được lúc {hook_s} — feed lướt nhanh cần ≤ 1.0–1.5s")
            elif m["hook"] > 1.0:
                notes["Motion Designer"].append(f"⚠️ {m['stem']}: tiêu đề đọc được lúc {hook_s} — nên ≤ 1.0s")
            if still > 2.0:
                notes["Motion Designer"].append(f"⚠️ {m['stem']}: đứng gần như im {still:.1f}s ({m['still'][0]:.1f}–{m['still'][1]:.1f}s) — thêm chuyển động nhẹ giữ mắt")
        else:
            hook_s = all_s = still_s = "ảnh tĩnh"
        if bgd["l"] < .25 and bgd["s"] > .3:
            notes["Màu sắc & văn hoá"].append(f"⚠️ {m['stem']}: nền trung bình {bgd['hex']} là màu đậm nhưng rất tối (L {bgd['l']:.0%}) — trên điện thoại dễ trông đục, ngả nâu; nâng độ sáng lên ≥ 25–30%")
        if feed < 11:
            notes["Social & hiệu quả"].append(f"❌ {m['stem']}: tiêu đề chỉ còn {feed:.0f}px ở cỡ feed — khó đọc")
        elif feed < 14:
            notes["Social & hiệu quả"].append(f"⚠️ {m['stem']}: tiêu đề {feed:.0f}px ở cỡ feed — vừa đủ, nên ≥ 14px")
        lines.append(f"| {m['stem']} | {hook_s} | {all_s} | {still_s} | {bgd['hex']} (L {bgd['l']:.0%}, S {bgd['s']:.0%}) | {feed:.0f}px |")
    if metrics and not metrics[0]["params"]:
        notes["Social & hiệu quả"].append("⚠️ Chưa có tham số cá nhân hoá (Scene({ params })) — muốn đổi tên người gửi/logo phải sửa code")
    elif metrics:
        notes["Social & hiệu quả"].append(f"✅ Cá nhân hoá qua URL: {', '.join(metrics[0]['params'])} (xuất: design.py export --set key=giá_trị --tag tên)")
    notes["Typographer"].append("Xem report.md: contrast, căn quang học, khoảng cách mực chữ, thang cỡ chữ, số tông màu.")
    for m in metrics:
        if m.get("activity"):
            # thang log: 0.35 (gần đứng im) → ▁, mỗi bậc gấp đôi lượng thay đổi điểm ảnh
            bars = "".join(" ▁▂▃▄▅▆▇█"[0 if d < .35 else min(8, 1 + int(math.log2(d / .35)))] for _, d in m["activity"])
            lines.append(f"\nNhịp chuyển động {m['stem']} (mỗi ô 0.25s): `{bars}`")
    lines.append("")
    for name, focus, qs in ROLES:
        lines += [f"## {name} — {focus}", "", "Máy đo:"]
        lines += [f"- {x}" for x in notes[name]] or ["- (không có số liệu tự động — chấm bằng mắt)"]
        lines += ["", "Câu hỏi khi xem ảnh:"] + [f"- {q}" for q in qs]
        lines += ["", "Điểm: __/10", "", "Việc sửa:", "1. ", ""]
    lines += ["## Tổng hợp", "", "Điểm trung bình: __/10  ·  Tầng Đúng / Rõ / Hay: __ / __ / __", "",
              "Ưu tiên sửa (tác động lớn nhất trước):", "1. ", ""]
    (out / "review.md").write_text("\n".join(lines), encoding="utf-8")
    print("\nSố liệu cho hội đồng:")
    for name in notes:
        for x in notes[name]:
            print(f"  [{name}] {x}")
    print("Phiếu review:", out / "review.md")
    return rc


# ---------------------------------------------------------------- info

def info(args):
    html, proj, meta = resolve(args.project)
    with sync_playwright() as p:
        browser = launch(p)
        cfg = probe(browser, html, parse_size(args.size))
        browser.close()
    print(f"{meta['name']}  —  {html}")
    print(f"  thời lượng {cfg['duration']}s @ {cfg['fps']}fps, ảnh tĩnh tại t={cfg.get('poster')}s")
    for k, (w, h) in cfg["formats"].items():
        print(f"  định dạng {k:10s} {w}×{h}  (tỉ lệ {w / math.gcd(w, h):.0f}:{h / math.gcd(w, h):.0f})")
    print("  theme:", ", ".join(t or "(mặc định)" for t in cfg["themes"]))


def main():
    ap = argparse.ArgumentParser(description="Xuất và kiểm tra thiết kế HTML (ảnh + motion).")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("info", "export", "check", "review"):
        s = sub.add_parser(name)
        if name in ("check", "review"):
            s.add_argument("--scenes", action="store_true", help="video nhiều cảnh: soát tương phản và cỡ chữ mỗi 0,5 giây, không chỉ khung poster")
        s.add_argument("project")
        s.add_argument("--format")
        s.add_argument("--theme")
        s.add_argument("--size")
        s.add_argument("--set", action="append", default=[], metavar="KEY=VALUE",
                       help="tham số cá nhân hoá, ví dụ --set from='Gia đình Minh Anh' (lặp được)")
        s.add_argument("--tag", default="", help="hậu tố tên file, ví dụ --tag minh-anh")
        if name == "export":
            s.add_argument("--still", action="store_true")
            s.add_argument("--gif", action="store_true")
            s.add_argument("--fast", action="store_true")
            s.add_argument("--audio")
    a = ap.parse_args()
    global TAG
    for kv in a.set:
        if "=" not in kv:
            sys.exit(f"--set cần dạng KEY=VALUE, nhận được: {kv}")
        k, v = kv.split("=", 1)
        PARAMS[k.strip()] = v
    TAG = a.tag
    sys.exit({"info": info, "export": export, "check": check, "review": review}[a.cmd](a) or 0)


if __name__ == "__main__":
    main()
