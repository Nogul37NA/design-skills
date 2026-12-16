"""handoff.py - chuẩn bị gói bàn giao thiết kế cho lập trình.
Chỉ thư viện chuẩn; `inspect` cần Microsoft Edge + `py -m pip install playwright`.

  py handoff.py inspect page.html --out out [--select ".btn,.card,h1"] [--width 1280] [--base 4]
        # đo trang HTML/ nguyên mẫu bằng trình duyệt: kiểm kê màu, cỡ chữ, khoảng cách, bo góc, đổ bóng;
        # thông số từng thành phần được chọn (kích thước, đệm, chữ, màu) + ảnh đánh số (redline.png);
        # soát: khoảng cách lệch thang, quá nhiều cỡ chữ/ màu gần trùng, tương phản, vùng chạm, alt/ nhãn, tràn ngang ở 390 px
        # -> spec.html, spec.json, tokens.suggested.json
  py handoff.py assets export/ [--max-kb 300]
        # soát tài sản xuất: tên tệp, đủ @1x/@2x/@3x, kích thước 2x = 2 x 1x, dung lượng, trùng lặp, ảnh trong SVG
  py handoff.py doc handoff.json --out out
        # lint gói bàn giao (trạng thái màn hình/ thành phần, điểm ngắt, tiếp cận, nội dung chữ, câu hỏi mở, tiêu chí nghiệm thu)
        # và dựng handoff.html

Mã thoát: 1 nếu có LỖI.
"""
import argparse
import datetime
import hashlib
import html
import json
import pathlib
import re
import struct
import sys

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

esc = html.escape


def _launch_browser(pw, **kw):
    """Mở Chromium qua Playwright: Edge -> Chrome -> Chromium của Playwright.
    Đặt biến DESIGN_BROWSER=<đường dẫn tới chrome/msedge/chromium> để chỉ định trình duyệt."""
    import os
    exe = os.environ.get("DESIGN_BROWSER")
    tries = ([{"executable_path": exe}] if exe else []) + [{"channel": "msedge"}, {"channel": "chrome"}, {}]
    err = None
    for t in tries:
        try:
            return pw.chromium.launch(**t, **kw)
        except Exception as e:  # thử trình duyệt kế tiếp
            err = e
    raise RuntimeError("Không mở được trình duyệt (Edge/Chrome/Chromium). Cài Edge hoặc Chrome, "
                       "hoặc chạy: python -m playwright install chromium, hoặc đặt DESIGN_BROWSER.\n" + str(err))


def vn(x, d=1):
    s = f"{x:,.{d}f}".replace(",", "§").replace(".", ",").replace("§", ".")
    if d and "," in s:
        s = s.rstrip("0").rstrip(",")
    return s


class Rep:
    def __init__(self):
        self.e, self.w, self.i = [], [], []

    def done(self, ok="Không phát hiện lỗi."):
        seen = set()
        for tag, arr in (("THÔNG TIN", self.i), ("CẢNH BÁO", self.w), ("LỖI", self.e)):
            for m in arr:
                if (tag, m) not in seen:
                    seen.add((tag, m))
                    print(f"{tag} {m}")
        if not self.e and not self.w and ok:
            print(ok)
        return 1 if self.e else 0


# ---------- inspect ----------
INSPECT_JS = r"""({select}) => {
  const rgb = s => { const m = (s || '').match(/rgba?\(([^)]+)\)/); if (!m) return null;
    const p = m[1].split(/[,\s\/]+/).filter(Boolean).map(Number); return {r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1}; };
  const hex = c => '#' + [c.r, c.g, c.b].map(v => Math.round(v).toString(16).padStart(2, '0')).join('').toUpperCase();
  const lum = c => { const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
    return 0.2126 * f(c.r) + 0.7152 * f(c.g) + 0.0722 * f(c.b); };
  const over = (top, bot) => ({r: top.r * top.a + bot.r * (1 - top.a), g: top.g * top.a + bot.g * (1 - top.a), b: top.b * top.a + bot.b * (1 - top.a), a: 1});
  const bgOf = el => { const stack = []; let e = el;
    while (e && e.nodeType === 1) { const cs = getComputedStyle(e); if (cs.backgroundImage !== 'none') return null;
      const c = rgb(cs.backgroundColor); if (c && c.a > 0) { stack.push(c); if (c.a >= 1) break; } e = e.parentElement; }
    let base = {r: 255, g: 255, b: 255, a: 1}; for (let i = stack.length - 1; i >= 0; i--) base = over(stack[i], base); return base; };
  const inv = {text: {}, bg: {}, border: {}, font: {}, size: {}, weight: {}, space: {}, radius: {}, shadow: {}, lh: {}};
  const add = (k, v) => { inv[k][v] = (inv[k][v] || 0) + 1; };
  const px = v => Math.round(parseFloat(v) * 100) / 100;
  const issues = {contrast: [], target: [], alt: [], label: [], name: [], lh: [], small: []};
  const snippet = el => (el.innerText || el.getAttribute('aria-label') || el.tagName).trim().replace(/\s+/g, ' ').slice(0, 40);
  const all = [document.body, ...document.body.querySelectorAll('*')].slice(0, 4000);
  for (const el of all) {
    const cs = getComputedStyle(el); const r = el.getBoundingClientRect();
    if (cs.display === 'none' || cs.visibility === 'hidden' || !r.width || !r.height) continue;
    const tag = el.tagName.toLowerCase();
    if (['script', 'style', 'svg', 'path', 'circle', 'rect', 'line', 'g', 'use', 'symbol', 'defs', 'br'].includes(tag) || el.closest('svg')) {
      if (tag !== 'svg') continue; }
    const hasText = [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim().length > 0);
    const bg = rgb(cs.backgroundColor); if (bg && bg.a > 0) add('bg', hex(bg));
    for (const s of ['Top', 'Right', 'Bottom', 'Left']) if (parseFloat(cs['border' + s + 'Width']) > 0 && cs['border' + s + 'Style'] !== 'none') {
      const c = rgb(cs['border' + s + 'Color']); if (c && c.a > 0) { add('border', hex(c)); break; } }
    for (const p of ['paddingTop', 'paddingRight', 'paddingBottom', 'paddingLeft', 'marginTop', 'marginRight', 'marginBottom', 'marginLeft', 'rowGap', 'columnGap']) {
      const v = px(cs[p]); if (v > 0 && isFinite(v)) add('space', v); }
    const rad = px(cs.borderTopLeftRadius); if (rad > 0 && rad < 500) add('radius', rad);
    if (cs.boxShadow !== 'none') add('shadow', cs.boxShadow);
    if (hasText) {
      const c = rgb(cs.color), fs = px(cs.fontSize), fw = parseInt(cs.fontWeight);
      add('text', hex(c)); add('font', cs.fontFamily.split(',')[0].replace(/["']/g, '').trim()); add('size', fs); add('weight', fw);
      const lh = cs.lineHeight === 'normal' ? null : px(cs.lineHeight) / fs; if (lh) add('lh', Math.round(lh * 100) / 100);
      const b = bgOf(el);
      if (b && c) { const fg = over(c, b); const l1 = lum(fg), l2 = lum(b); const ratio = (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
        const large = fs >= 24 || (fs >= 18.66 && fw >= 700); const need = large ? 3 : 4.5;
        const off = el.closest('[disabled],[aria-disabled="true"]');
        if (ratio < need && !off) issues.contrast.push({t: snippet(el), fg: hex(fg), bg: hex(b), ratio: Math.round(ratio * 100) / 100, need, fs}); }
      if (fs < 12) issues.small.push({t: snippet(el), fs});
      if (lh && lh < 1.3 && fs <= 18 && (el.innerText || '').length > 90) issues.lh.push({t: snippet(el), lh: Math.round(lh * 100) / 100});
    }
    const inter = ['a', 'button', 'input', 'select', 'textarea'].includes(tag) || el.getAttribute('role') === 'button';
    if (inter && el.type !== 'hidden') {
      const inline = tag === 'a' && cs.display.startsWith('inline') && !cs.display.includes('block') && !cs.display.includes('flex');
      if (!inline && (r.width < 44 || r.height < 44)) issues.target.push({t: snippet(el) || tag, w: Math.round(r.width), h: Math.round(r.height)});
      if (tag === 'button' || tag === 'a' || el.getAttribute('role') === 'button') {
        const name = (el.innerText || '').trim() || el.getAttribute('aria-label') || el.getAttribute('title') ||
          (el.querySelector('img[alt]') || {alt: ''}).alt; if (!name) issues.name.push(el.outerHTML.slice(0, 70)); }
      if (['input', 'select', 'textarea'].includes(tag) && !['submit', 'button', 'hidden'].includes(el.type)) {
        const lab = (el.id && document.querySelector('label[for="' + el.id + '"]')) || el.closest('label') || el.getAttribute('aria-label') || el.getAttribute('aria-labelledby');
        if (!lab) issues.label.push(el.outerHTML.slice(0, 70)); }
    }
    if (tag === 'img' && !el.hasAttribute('alt')) issues.alt.push((el.getAttribute('src') || '').slice(-40));
  }
  const comps = []; let n = 0;
  if (select) for (const sel of select.split(',').map(s => s.trim()).filter(Boolean)) {
    let els = []; try { els = [...document.querySelectorAll(sel)]; } catch (e) { comps.push({sel, error: true}); continue; }
    for (const el of els.slice(0, 3)) {
      const cs = getComputedStyle(el), r = el.getBoundingClientRect(); if (!r.width || n >= 24) continue; n++;
      const c = rgb(cs.color), bg = rgb(cs.backgroundColor), bd = parseFloat(cs.borderTopWidth) > 0 ? rgb(cs.borderTopColor) : null;
      comps.push({n, sel, text: snippet(el), x: r.left + scrollX, y: r.top + scrollY, w: Math.round(r.width * 10) / 10, h: Math.round(r.height * 10) / 10,
        pad: [cs.paddingTop, cs.paddingRight, cs.paddingBottom, cs.paddingLeft].map(px), gap: px(cs.columnGap) || 0,
        font: cs.fontFamily.split(',')[0].replace(/["']/g, '').trim(), fs: px(cs.fontSize), fw: parseInt(cs.fontWeight),
        lh: cs.lineHeight === 'normal' ? 'normal' : px(cs.lineHeight), ls: cs.letterSpacing,
        color: c ? hex(c) : '', bg: bg && bg.a > 0 ? hex(bg) + (bg.a < 1 ? ' @' + Math.round(bg.a * 100) + '%' : '') : '',
        border: bd ? px(cs.borderTopWidth) + 'px ' + hex(bd) : '', radius: px(cs.borderTopLeftRadius), shadow: cs.boxShadow === 'none' ? '' : cs.boxShadow});
    } }
  for (const c of comps) { if (c.error) continue; const d = document.createElement('div');
    d.style.cssText = 'position:absolute;z-index:99999;pointer-events:none;border:1.5px solid #E5484D;left:' + c.x + 'px;top:' + c.y + 'px;width:' + c.w + 'px;height:' + c.h + 'px;box-sizing:border-box';
    const b = document.createElement('span'); b.textContent = c.n;
    b.style.cssText = 'position:absolute;left:-1.5px;top:-18px;background:#E5484D;color:#fff;font:600 11px/16px Arial;padding:0 5px;border-radius:3px';
    if (c.y < 20) b.style.top = '0'; d.appendChild(b); document.body.appendChild(d); }
  return {inv, issues, comps, w: document.documentElement.scrollWidth, h: document.documentElement.scrollHeight};
}"""


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def near_dupes(colors, limit=14):
    out, keys = [], sorted(colors)
    for i, a in enumerate(keys):
        for b in keys[i + 1:]:
            ra, rb = hex_rgb(a), hex_rgb(b)
            d = sum((x - y) ** 2 for x, y in zip(ra, rb)) ** 0.5
            if 0 < d < limit:
                out.append((a, b, d))
    return out


def cmd_inspect(a):
    r = Rep()
    src = a.page
    is_url = re.match(r"https?://", src)
    if not is_url and not pathlib.Path(src).exists():
        r.e.append(f"Không thấy tệp {src}")
        return r.done()
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        r.e.append("inspect cần playwright: py -m pip install playwright")
        return r.done()
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    url = src if is_url else pathlib.Path(src).resolve().as_uri()
    with sync_playwright() as p:
        br = _launch_browser(p, args=["--allow-file-access-from-files"])
        pg = br.new_page(viewport={"width": a.width, "height": 900})
        pg.goto(url)
        pg.wait_for_load_state("networkidle")
        pg.evaluate("() => document.fonts.ready.then(() => true)")
        data = pg.evaluate(INSPECT_JS, {"select": a.select})
        pg.screenshot(path=str(out / "redline.png"), full_page=True)
        mob = br.new_page(viewport={"width": 390, "height": 844})
        mob.goto(url)
        mob.wait_for_load_state("networkidle")
        over = mob.evaluate("() => document.documentElement.scrollWidth - window.innerWidth")
        br.close()
    inv, iss, comps = data["inv"], data["issues"], data["comps"]
    base = a.base
    num = lambda d: sorted(((float(k), v) for k, v in d.items()), key=lambda kv: kv[0])
    spaces, sizes, radii = num(inv["space"]), num(inv["size"]), num(inv["radius"])
    off = [(v, c) for v, c in spaces if abs(v / base - round(v / base)) > 0.01 and v not in (1, 2)]
    if off:
        tot = sum(c for _, c in off)
        r.w.append(f"{len(off)} giá trị khoảng cách lệch thang {base} px ({tot} lần dùng): "
                   + ", ".join(f"{vn(v, 2)} px x{c}" for v, c in sorted(off, key=lambda t: -t[1])[:8]))
    if len(spaces) > 12:
        r.i.append(f"{len(spaces)} giá trị khoảng cách khác nhau - một thang 8-10 bậc là đủ")
    if len(sizes) > 8:
        r.w.append(f"{len(sizes)} cỡ chữ khác nhau ({', '.join(vn(v, 2) for v, _ in sizes)} px) - gom về thang 5-7 cỡ")
    if len(inv["font"]) > 2:
        r.w.append(f"{len(inv['font'])} họ phông: {', '.join(inv['font'])}")
    for kind, lab in (("text", "chữ"), ("bg", "nền")):
        for x, y, d in near_dupes(inv[kind])[:6]:
            r.w.append(f"Hai màu {lab} gần trùng {x} và {y} (lệch {vn(d, 0)}) - gộp thành một token")
    if len(inv["text"]) > 7:
        r.i.append(f"{len(inv['text'])} màu chữ khác nhau - xem lại bảng màu")
    if len(radii) > 4:
        r.i.append(f"{len(radii)} bán kính bo khác nhau ({', '.join(vn(v, 2) for v, _ in radii)}) - gom về 2-4 bậc")
    if len(inv["shadow"]) > 3:
        r.i.append(f"{len(inv['shadow'])} kiểu đổ bóng khác nhau - gom về 2-3 mức độ nổi")
    for c in iss["contrast"][:10]:
        r.e.append(f"Tương phản {vn(c['ratio'], 2)}:1 < {vn(c['need'])}:1 - \"{c['t']}\" ({c['fg']} trên {c['bg']}, chữ {vn(c['fs'], 1)} px)")
    if len(iss["contrast"]) > 10:
        r.e.append(f"... và {len(iss['contrast']) - 10} chỗ tương phản thấp khác")
    small = [t for t in iss["target"] if t["w"] < 24 or t["h"] < 24]
    for t in small[:6]:
        r.e.append(f"Vùng bấm {t['w']}x{t['h']} px < 24x24 - \"{t['t']}\"")
    mid = [t for t in iss["target"] if t not in small]
    if mid:
        r.i.append(f"{len(mid)} vùng bấm nhỏ hơn 44x44 px (ví dụ \"{mid[0]['t']}\" {mid[0]['w']}x{mid[0]['h']}) - ổn với chuột, chật với ngón tay")
    for s in iss["alt"][:5]:
        r.w.append(f"Ảnh thiếu thuộc tính alt: …{s}")
    for s in iss["label"][:5]:
        r.w.append(f"Ô nhập không có nhãn: {s}")
    for s in iss["name"][:5]:
        r.w.append(f"Nút/ liên kết không có tên truy cập: {s}")
    for s in iss["small"][:4]:
        r.w.append(f"Chữ {vn(s['fs'], 1)} px (< 12 px): \"{s['t']}\"")
    for s in iss["lh"][:4]:
        r.w.append(f"Giãn dòng {vn(s['lh'], 2)} quá chật cho đoạn văn: \"{s['t']}\"")
    if over > 1:
        r.e.append(f"Ở bề rộng 390 px trang bị cuộn ngang {int(over)} px - chưa có bố cục cho điện thoại")
    for c in comps:
        if c.get("error"):
            r.e.append(f"Bộ chọn không hợp lệ: {c['sel']}")
    good = [c for c in comps if not c.get("error")]
    if a.select and not good:
        r.w.append("--select không khớp phần tử nào")
    # tokens gợi ý
    def top(d, n):
        return [k for k, _ in sorted(d.items(), key=lambda kv: -kv[1])[:n]]
    tokens = {"color": {"text": top(inv["text"], 6), "background": top(inv["bg"], 8), "border": top(inv["border"], 4)},
              "font": {"family": top(inv["font"], 3), "size": [v for v, _ in sizes], "weight": sorted(int(k) for k in inv["weight"]),
                       "lineHeight": sorted(float(k) for k in inv["lh"])},
              "space": [v for v, _ in spaces], "radius": [v for v, _ in radii], "shadow": top(inv["shadow"], 4),
              "_note": "Kiểm kê từ trang đã dựng - là điểm xuất phát, cần người thiết kế đặt tên và gom lại."}
    (out / "tokens.suggested.json").write_text(json.dumps(tokens, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "spec.json").write_text(json.dumps({"source": src, "width": a.width, "inventory": inv, "components": good,
                                               "issues": iss}, ensure_ascii=False, indent=2), encoding="utf-8")

    def sw(d):
        return "".join(f"<span class='sw'><i style='background:{k}'></i>{k}<b>x{v}</b></span>"
                       for k, v in sorted(d.items(), key=lambda kv: -kv[1]))

    def chips(pairs, unit=" px"):
        return "".join(f"<span class='chip'>{vn(v, 2)}{unit}<b>x{c}</b></span>" for v, c in pairs)

    rows = ""
    for c in good:
        pad = " ".join(vn(x, 2) for x in c["pad"])
        lh = c["lh"] if c["lh"] == "normal" else f"{vn(c['lh'], 2)} px"
        rows += (f"<tr><td class='n'>{c['n']}</td><td><code>{esc(c['sel'])}</code><br><span class='m'>{esc(c['text'])}</span></td>"
                 f"<td>{vn(c['w'])} x {vn(c['h'])}</td><td>{pad}</td><td>{esc(c['font'])}<br>{vn(c['fs'], 2)} px / {lh} · {c['fw']}</td>"
                 f"<td><span class='sw'><i style='background:{c['color']}'></i>{c['color']}</span>"
                 + (f"<br><span class='sw'><i style='background:{c['bg'].split(' ')[0]}'></i>{esc(c['bg'])}</span>" if c["bg"] else "")
                 + f"</td><td>{esc(c['border'])}<br>bo {vn(c['radius'], 2)}</td></tr>")
    css = """body{margin:0;padding:32px;font:14px/1.5 'Segoe UI',Arial,sans-serif;color:#1F2328}h1{font-size:24px;margin:0 0 4px}
h2{font-size:16px;margin:28px 0 8px}.sub{color:#5B6470;margin:0 0 20px}img.shot{max-width:100%;border:1px solid #DDE1E6}
table{border-collapse:collapse;width:100%;font-size:13px}th,td{text-align:left;padding:8px 10px;border-bottom:1px solid #E3E6EA;vertical-align:top}
th{font-size:11px;text-transform:uppercase;letter-spacing:.05em;color:#5B6470}.n{font-weight:600;color:#E5484D}.m{color:#5B6470;font-size:12px}
code{font:12px Consolas,monospace;background:#F3F4F6;padding:1px 4px;border-radius:3px}
.sw{display:inline-flex;align-items:center;gap:6px;margin:0 12px 6px 0;font:12px Consolas,monospace}.sw i{width:18px;height:18px;border-radius:4px;border:1px solid #D0D5DD}
.sw b,.chip b{color:#5B6470;font-weight:400;margin-left:4px}.chip{display:inline-block;border:1px solid #DDE1E6;border-radius:4px;padding:2px 8px;margin:0 6px 6px 0;font:12px Consolas,monospace}"""
    page = (f"<!doctype html><html lang='vi'><head><meta charset='utf-8'><title>Thông số - {esc(src)}</title><style>{css}</style></head><body>"
            f"<h1>Thông số bàn giao</h1><p class='sub'>{esc(src)} · bề rộng {a.width} px · trang {data['w']} x {data['h']} px · đo từ giá trị trình duyệt tính ra</p>"
            f"<img class='shot' src='redline.png' alt='Ảnh trang có đánh số thành phần'>"
            + (f"<h2>Thành phần</h2><table><tr><th>#</th><th>Bộ chọn</th><th>Rộng x cao</th><th>Đệm (trên phải dưới trái)</th><th>Chữ</th><th>Màu chữ/ nền</th><th>Viền/ bo</th></tr>{rows}</table>" if rows else "")
            + f"<h2>Màu chữ</h2>{sw(inv['text'])}<h2>Màu nền</h2>{sw(inv['bg'])}<h2>Màu viền</h2>{sw(inv['border'])}"
            f"<h2>Cỡ chữ</h2>{chips(sizes)}<h2>Khoảng cách</h2>{chips(spaces)}<h2>Bo góc</h2>{chips(radii)}"
            f"<h2>Phông</h2>{''.join(f'<span class=chip>{esc(k)}<b>x{v}</b></span>' for k, v in inv['font'].items())}</body></html>")
    (out / "spec.html").write_text(page, encoding="utf-8")
    print(f"Trang {data['w']} x {data['h']} px ở bề rộng {a.width}: {len(inv['text'])} màu chữ, {len(inv['bg'])} màu nền, {len(sizes)} cỡ chữ, "
          f"{len(spaces)} giá trị khoảng cách, {len(radii)} bo góc; {len(good)} thành phần được đo")
    print(f"-> {out / 'spec.html'}, redline.png, spec.json, tokens.suggested.json")
    return r.done("Không phát hiện lỗi. Số đo lấy từ trang đã dựng - đối chiếu với tệp thiết kế gốc nếu hai bên khác nhau.")


# ---------- assets ----------
def img_size(p):
    try:
        b = p.read_bytes()
    except OSError:
        return None
    if b[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", b[16:24])
    if b[:2] == b"\xff\xd8":
        i = 2
        while i < len(b) - 9:
            if b[i] != 0xFF:
                i += 1
                continue
            m = b[i + 1]
            if 0xC0 <= m <= 0xCF and m not in (0xC4, 0xC8, 0xCC):
                h, w = struct.unpack(">HH", b[i + 5:i + 9])
                return w, h
            i += 2 + struct.unpack(">H", b[i + 2:i + 4])[0]
        return None
    if b[:4] == b"RIFF" and b[8:12] == b"WEBP":
        kind = b[12:16]
        if kind == b"VP8X":
            return 1 + int.from_bytes(b[24:27], "little"), 1 + int.from_bytes(b[27:30], "little")
        if kind == b"VP8 ":
            w, h = struct.unpack("<HH", b[26:30])
            return w & 0x3FFF, h & 0x3FFF
        if kind == b"VP8L":
            n = int.from_bytes(b[21:25], "little")
            return (n & 0x3FFF) + 1, ((n >> 14) & 0x3FFF) + 1
    if b[:6] in (b"GIF87a", b"GIF89a"):
        return struct.unpack("<HH", b[6:10])
    return None


def cmd_assets(a):
    r = Rep()
    folder = pathlib.Path(a.folder)
    files = [f for f in sorted(folder.rglob("*")) if f.is_file() and f.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg", ".pdf")]
    if not files:
        r.e.append(f"Không thấy tài sản nào trong {folder} (png, jpg, webp, gif, svg, pdf)")
        return r.done()
    groups, hashes, total = {}, {}, 0
    for f in files:
        rel = f.relative_to(folder).as_posix()
        size = f.stat().st_size
        total += size
        if not size:
            r.e.append(f"{rel}: tệp rỗng")
            continue
        h = hashlib.md5(f.read_bytes()).hexdigest()
        if h in hashes:
            r.w.append(f"{rel}: trùng nội dung với {hashes[h]}")
        hashes[h] = rel
        stem = f.stem
        m = re.search(r"@(\d(?:\.\d)?)x$", stem)
        scale = float(m.group(1)) if m else 1.0
        base = stem[:m.start()] if m else stem
        if not re.fullmatch(r"[a-z0-9]+([-_][a-z0-9]+)*", base):
            r.w.append(f"{rel}: tên nên là chữ thường không dấu, không khoảng trắng, nối bằng gạch (hero-banner@2x.png)")
        ext = f.suffix.lower()
        if ext == ".svg":
            t = f.read_text(encoding="utf-8", errors="replace")
            if "<image" in t or "data:image" in t:
                r.w.append(f"{rel}: SVG chứa ảnh điểm bên trong - xuất lại vector thật hoặc dùng PNG/ WebP")
            if "viewBox" not in t:
                r.w.append(f"{rel}: SVG thiếu viewBox - không co giãn đúng")
            if size > 30 * 1024:
                r.i.append(f"{rel}: SVG {vn(size / 1024)} KB - tối ưu (bỏ metadata, làm tròn số)")
            continue
        if ext == ".pdf":
            continue
        dim = img_size(f)
        if not dim:
            r.w.append(f"{rel}: không đọc được kích thước ảnh")
            continue
        if size > a.max_kb * 1024:
            r.w.append(f"{rel}: {vn(size / 1024, 0)} KB > {a.max_kb} KB - nén lại hoặc đổi định dạng (ảnh chụp: JPG/ WebP; đồ hoạ phẳng: PNG-8/ SVG)")
        if ext == ".png" and dim[0] * dim[1] > 600 * 600 and size / (dim[0] * dim[1]) > 1.2:
            r.i.append(f"{rel}: PNG lớn {dim[0]}x{dim[1]} - nếu là ảnh chụp, JPG/ WebP nhẹ hơn nhiều")
        groups.setdefault((f.parent.relative_to(folder).as_posix(), base, ext), {})[scale] = (dim, rel)
    multi = [g for g in groups.values() if len(g) > 1 or any(s != 1 for s in g)]
    for (d, base, ext), g in groups.items():
        if not (len(g) > 1 or any(s != 1 for s in g)):
            continue
        name = (d + "/" if d != "." else "") + base + ext
        if 1.0 not in g:
            r.w.append(f"{name}: có bản @{'/@'.join(vn(s) + 'x' for s in sorted(g))} nhưng thiếu bản 1x")
            ref_s = min(g)
        else:
            ref_s = 1.0
        ref = g[ref_s][0]
        for s, (dim, rel) in sorted(g.items()):
            want = (ref[0] * s / ref_s, ref[1] * s / ref_s)
            if abs(dim[0] - want[0]) > 0.5 or abs(dim[1] - want[1]) > 0.5:
                r.e.append(f"{rel}: {dim[0]}x{dim[1]} px, đúng ra phải {vn(want[0], 0)}x{vn(want[1], 0)} (= {vn(s)} x bản {vn(ref_s)}x {ref[0]}x{ref[1]})")
            if s >= 2 and (dim[0] % int(s) or dim[1] % int(s)):
                r.w.append(f"{rel}: {dim[0]}x{dim[1]} không chia hết cho {int(s)} - bản 1x sẽ lẻ điểm ảnh, bị mờ")
        if multi and 2.0 not in g:
            r.i.append(f"{name}: thiếu bản @2x (màn hình nét)")
    if multi:
        for (d, base, ext), g in groups.items():
            if len(g) == 1 and 1.0 in g and ext == ".png":
                r.i.append(f"{(d + '/' if d != '.' else '') + base + ext}: chỉ có bản 1x trong khi tài sản khác có @2x")
    print(f"{len(files)} tệp, tổng {vn(total / 1024, 0)} KB; {len(multi)} tài sản có nhiều mật độ")
    return r.done("Không phát hiện lỗi về tên, kích thước, dung lượng.")


# ---------- doc ----------
SCREEN_STATES = [("default", "mặc định"), ("loading", "đang tải"), ("empty", "rỗng"), ("error", "lỗi")]
COMP_STATES = [("default", "mặc định"), ("hover", "rê chuột"), ("focus", "tiêu điểm bàn phím"), ("disabled", "vô hiệu")]
PLACEHOLDER = re.compile(r"lorem ipsum|\bTODO\b|\bTBD\b|x{4,}|\[[^\]]{0,30}\]", re.I)


def cmd_doc(a):
    r = Rep()
    try:
        s = json.loads(pathlib.Path(a.spec).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as ex:
        r.e.append(f"Không đọc được {a.spec}: {ex}")
        return r.done()
    for k in ("project", "version", "date", "owner", "summary"):
        if not s.get(k):
            r.e.append(f"Thiếu {k}")
    try:
        datetime.date.fromisoformat(str(s.get("date", "")))
    except ValueError:
        if s.get("date"):
            r.e.append("date phải theo dạng YYYY-MM-DD")
    links = s.get("links", {})
    for k, lab in (("design", "tệp thiết kế"), ("prototype", "nguyên mẫu")):
        if not links.get(k):
            r.w.append(f"links.{k} trống - người lập trình cần đường dẫn tới {lab}")
    if not s.get("scope_out"):
        r.i.append("Chưa ghi scope_out (những gì không thuộc đợt bàn giao này)")
    bps = s.get("breakpoints", [])
    if len(bps) < 2:
        r.w.append("Cần ít nhất 2 điểm ngắt (điện thoại và máy tính) kèm ghi chú bố cục thay đổi thế nào")
    screens = s.get("screens", [])
    if not screens:
        r.e.append("Chưa có screens")
    for sc in screens:
        nm = sc.get("name") or "(màn hình chưa đặt tên)"
        if not sc.get("purpose"):
            r.w.append(f"Màn hình '{nm}': thiếu purpose (người dùng làm gì ở đây)")
        st = [str(x).lower() for x in sc.get("states", [])]
        na = [str(x).lower() for x in sc.get("states_na", [])]
        for key, lab in SCREEN_STATES:
            if key not in st and key not in na:
                r.w.append(f"Màn hình '{nm}': chưa có trạng thái {lab} ({key}) - thiết kế nó, hoặc ghi vào states_na nếu không áp dụng")
        if not sc.get("a11y"):
            r.w.append(f"Màn hình '{nm}': thiếu ghi chú tiếp cận (thứ tự tiêu điểm, tên truy cập, tiêu đề, thông báo lỗi)")
        for it in sc.get("interactions", []):
            if not it.get("trigger") or not it.get("result"):
                r.w.append(f"Màn hình '{nm}': tương tác thiếu trigger hoặc result")
        for c in sc.get("copy", []):
            if PLACEHOLDER.search(str(c.get("text", ""))):
                r.w.append(f"Màn hình '{nm}': chữ '{c.get('key', '')}' còn là chữ giữ chỗ")
        if not sc.get("copy"):
            r.i.append(f"Màn hình '{nm}': chưa liệt kê nội dung chữ (copy) - lập trình viên sẽ gõ lại từ ảnh, dễ sai dấu")
    comps = s.get("components", [])
    for c in comps:
        nm = c.get("name") or "(thành phần chưa đặt tên)"
        if c.get("status") not in ("new", "changed", "existing"):
            r.w.append(f"Thành phần '{nm}': status phải là new, changed hoặc existing")
        if c.get("interactive", True) and c.get("status") != "existing":
            st = [str(x).lower() for x in c.get("states", [])]
            miss = [lab for key, lab in COMP_STATES if key not in st]
            if miss:
                r.w.append(f"Thành phần '{nm}': thiếu trạng thái {', '.join(miss)}")
        if c.get("status") == "changed" and not c.get("notes"):
            r.w.append(f"Thành phần '{nm}': đã đổi nhưng không ghi đổi gì so với bản cũ")
    for q in s.get("open_questions", []):
        if not q.get("owner"):
            r.w.append(f"Câu hỏi mở chưa có người trả lời: \"{str(q.get('q', ''))[:60]}\"")
        if not q.get("due"):
            r.i.append(f"Câu hỏi mở chưa có hạn: \"{str(q.get('q', ''))[:60]}\"")
    if not s.get("acceptance"):
        r.w.append("Chưa có acceptance (tiêu chí nghiệm thu thiết kế) - không có căn cứ để soát bản dựng")
    if not s.get("tokens"):
        r.i.append("Chưa nêu tokens (tệp token/ biến dùng cho đợt này)")
    if not s.get("assets"):
        r.i.append("Chưa liệt kê assets (tài sản xuất kèm)")
    if not s.get("changelog"):
        r.i.append("Chưa có changelog - lần cập nhật sau sẽ khó biết đổi gì")
    if a.out and not r.e:
        out = pathlib.Path(a.out)
        out.mkdir(parents=True, exist_ok=True)

        def ul(items):
            return "<ul>" + "".join(f"<li>{esc(str(x))}</li>" for x in items) + "</ul>" if items else "<p class='m'>-</p>"

        def pills(items, cls=""):
            return "".join(f"<span class='pill {cls}'>{esc(str(x))}</span>" for x in items)

        sec = ""
        for i, sc in enumerate(screens, 1):
            img = f"<img src='{esc(sc['image'])}' alt='Màn hình {esc(sc.get('name', ''))}'>" if sc.get("image") else ""
            inter = "".join(f"<tr><td>{esc(str(x.get('trigger', '')))}</td><td>{esc(str(x.get('result', '')))}</td><td>{esc(str(x.get('motion', '')))}</td></tr>"
                            for x in sc.get("interactions", []))
            copy = "".join(f"<tr><td><code>{esc(str(x.get('key', '')))}</code></td><td>{esc(str(x.get('text', '')))}</td></tr>" for x in sc.get("copy", []))
            sec += (f"<section><h3>{i}. {esc(sc.get('name', ''))}</h3><p>{esc(sc.get('purpose', ''))}</p>{img}"
                    f"<p class='lbl'>Trạng thái</p><p>{pills(sc.get('states', []))}{pills(sc.get('states_na', []), 'na')}</p>"
                    + (f"<p class='lbl'>Tương tác</p><table><tr><th>Khi</th><th>Thì</th><th>Chuyển động</th></tr>{inter}</table>" if inter else "")
                    + (f"<p class='lbl'>Nội dung chữ</p><table><tr><th>Khoá</th><th>Chữ</th></tr>{copy}</table>" if copy else "")
                    + f"<p class='lbl'>Ghi chú</p>{ul(sc.get('notes', []))}<p class='lbl'>Tiếp cận</p>{ul(sc.get('a11y', []))}</section>")
        lab = {"new": "Mới", "changed": "Đã đổi", "existing": "Có sẵn"}
        crow = "".join(f"<tr><td><b>{esc(c.get('name', ''))}</b></td><td><span class='pill {c.get('status', '')}'>{lab.get(c.get('status'), '?')}</span></td>"
                       f"<td>{pills(c.get('states', []))}</td><td>{esc(str(c.get('notes', '')))}</td></tr>" for c in comps)
        brow = "".join(f"<tr><td>{esc(str(b.get('name', '')))}</td><td>{esc(str(b.get('min', '')))}</td><td>{esc(str(b.get('notes', '')))}</td></tr>" for b in bps)
        arow = "".join(f"<tr><td><code>{esc(str(x.get('name', '')))}</code></td><td>{esc(str(x.get('format', '')))}</td><td>{esc(str(x.get('sizes', '')))}</td></tr>" for x in s.get("assets", []))
        qrow = "".join(f"<tr><td>{esc(str(q.get('q', '')))}</td><td>{esc(str(q.get('owner', '')))}</td><td>{esc(str(q.get('due', '')))}</td></tr>" for q in s.get("open_questions", []))
        lrow = "".join(f"<tr><td>{esc(str(x.get('date', '')))}</td><td>{esc(str(x.get('change', '')))}</td></tr>" for x in s.get("changelog", []))
        lk = " · ".join(f"<a href='{esc(v)}'>{esc(k)}</a>" for k, v in links.items() if v)
        css = """body{margin:0 auto;max-width:960px;padding:40px 32px;font:15px/1.55 'Segoe UI',Arial,sans-serif;color:#1F2328}
h1{font-size:28px;margin:0}h2{font-size:19px;margin:36px 0 10px;border-bottom:1px solid #DDE1E6;padding-bottom:6px}h3{font-size:16px;margin:24px 0 6px}
.meta,.m{color:#5B6470}.lbl{font-size:11px;text-transform:uppercase;letter-spacing:.06em;color:#5B6470;margin:14px 0 4px}
table{border-collapse:collapse;width:100%;font-size:14px;margin-bottom:8px}th,td{text-align:left;padding:7px 10px;border-bottom:1px solid #E3E6EA;vertical-align:top}
th{font-size:11px;text-transform:uppercase;letter-spacing:.05em;color:#5B6470}ul{margin:0;padding-left:20px}p{margin:0 0 8px}
img{max-width:100%;border:1px solid #DDE1E6;margin:8px 0}code{font:13px Consolas,monospace;background:#F3F4F6;padding:1px 4px;border-radius:3px}
.pill{display:inline-block;font-size:12px;border:1px solid #C9CED6;border-radius:10px;padding:0 9px;margin:0 6px 4px 0}
.pill.na{border-style:dashed;color:#5B6470}.pill.new{background:#E3F3E0;border-color:#9BC89A}.pill.changed{background:#FFF3C4;border-color:#E0C050}
section{break-inside:avoid}@media print{body{padding:0}a{color:inherit}}"""
        page = (f"<!doctype html><html lang='vi'><head><meta charset='utf-8'><title>Bàn giao - {esc(str(s['project']))}</title><style>{css}</style></head><body>"
                f"<h1>{esc(str(s['project']))}</h1><p class='meta'>Bàn giao thiết kế · phiên bản {esc(str(s['version']))} · {esc(str(s['date']))} · {esc(str(s['owner']))}</p>"
                f"<p>{lk}</p><h2>Tóm tắt</h2><p>{esc(str(s['summary']))}</p>"
                f"<p class='lbl'>Trong phạm vi</p>{ul(s.get('scope_in', []))}<p class='lbl'>Ngoài phạm vi</p>{ul(s.get('scope_out', []))}"
                f"<h2>Điểm ngắt</h2><table><tr><th>Tên</th><th>Từ (px)</th><th>Bố cục</th></tr>{brow}</table>"
                + (f"<h2>Token</h2><p>{esc(str(s['tokens']))}</p>" if s.get("tokens") else "")
                + f"<h2>Màn hình</h2>{sec}<h2>Thành phần</h2><table><tr><th>Tên</th><th>Tình trạng</th><th>Trạng thái</th><th>Ghi chú</th></tr>{crow}</table>"
                + (f"<h2>Tài sản</h2><table><tr><th>Tệp</th><th>Định dạng</th><th>Cỡ</th></tr>{arow}</table>" if arow else "")
                + f"<h2>Tiêu chí nghiệm thu</h2>{ul(s.get('acceptance', []))}"
                + (f"<h2>Câu hỏi mở</h2><table><tr><th>Câu hỏi</th><th>Ai trả lời</th><th>Hạn</th></tr>{qrow}</table>" if qrow else "")
                + (f"<h2>Lịch sử thay đổi</h2><table><tr><th>Ngày</th><th>Thay đổi</th></tr>{lrow}</table>" if lrow else "")
                + "</body></html>")
        hp = out / "handoff.html"
        hp.write_text(page, encoding="utf-8")
        print(f"Tài liệu bàn giao -> {hp} ({len(screens)} màn hình, {len(comps)} thành phần)")
    return r.done("Gói bàn giao đủ các mục. Vẫn nên có một buổi đi qua cùng lập trình viên.")


def main():
    ap = argparse.ArgumentParser(description="Chuẩn bị gói bàn giao thiết kế")
    sp = ap.add_subparsers(dest="cmd", required=True)
    i = sp.add_parser("inspect")
    i.add_argument("page")
    i.add_argument("--out", default="out")
    i.add_argument("--select", default="h1,h2,button,.btn,input,.card")
    i.add_argument("--width", type=int, default=1280)
    i.add_argument("--base", type=float, default=4)
    i.set_defaults(fn=cmd_inspect)
    s = sp.add_parser("assets")
    s.add_argument("folder")
    s.add_argument("--max-kb", type=int, default=300)
    s.set_defaults(fn=cmd_assets)
    d = sp.add_parser("doc")
    d.add_argument("spec")
    d.add_argument("--out")
    d.set_defaults(fn=cmd_doc)
    a = ap.parse_args()
    sys.exit(a.fn(a))


if __name__ == "__main__":
    main()
