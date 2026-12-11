"""gen_dieline.py - sinh khuôn bao bì (SVG) + khung nghệ thuật HTML theo kích thước mm.

Loại khuôn:
    tuck    hộp nắp gài thẳng (straight tuck end): thân 4 mặt + tai dán + nắp/đáy có lưỡi gài
    sleeve  bao lồng (4 mặt + tai dán, không nắp): bọc ngoài hộp/ly/thỏi
    label   nhãn quấn quanh chai/lọ tròn: chu vi = pi x đường kính + phần chồng

Ví dụ:
    py gen_dieline.py tuck   --w 60 --d 40 --h 120 --name hop-tra
    py gen_dieline.py sleeve --w 70 --d 70 --h 90  --name bao-long
    py gen_dieline.py label  --dia 45 --h 80 --overlap 6 --name nhan-chai
Đầu ra (cạnh --out-dir, mặc định thư mục hiện tại):
    <name>_khuon.svg   3 lớp: CUT (hồng, liền), FOLD (xanh, đứt), NOTE (ghi chú, không in); khổ = hộp + bleed
    <name>_art.html    khung nghệ thuật: mỗi mặt là một khối .panel đúng toạ độ mm, sẵn ?view / ?debug để
                       dùng với print-production/scripts/render_print.py
    in ra bảng mặt (x, y, rộng, cao) và khổ tờ để trải phẳng
Quy ước: gốc (0,0) ở góc trên trái của tờ CÓ bleed; thân hộp cao H bắt đầu ở y = bleed + nắp trên.
Hộp giấy cứng cần nhà in chạy mẫu trắng: độ dày giấy làm các nắp lệch; thêm 0,3-0,5 mm cho mỗi chỗ chồng.
"""
import argparse
import math
import pathlib
import sys

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")


def fmt(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def poly(pts):
    return "M" + " L".join(f"{fmt(x)},{fmt(y)}" for x, y in pts) + " Z"


def build_tuck(w, d, h, glue, tuck, bleed):
    """Trả (panels, cut_paths, fold_lines, tờ_w, tờ_h). Nắp trên + đáy dưới gắn vào mặt 1 (rộng w)."""
    top = d + tuck          # nắp (sâu d) + lưỡi gài (tuck)
    x0 = bleed + glue
    y0 = bleed + top        # đỉnh thân
    xs = [x0, x0 + w, x0 + w + d, x0 + 2 * w + d, x0 + 2 * w + 2 * d]  # biên 4 mặt
    panels = [
        ("Mặt trước", xs[0], y0, w, h),
        ("Hông phải", xs[1], y0, d, h),
        ("Mặt sau", xs[2], y0, w, h),
        ("Hông trái", xs[3], y0, d, h),
    ]
    yb = y0 + h             # đáy thân
    sheet_w = xs[4] + bleed
    sheet_h = yb + top + bleed
    r = min(4, tuck / 2)
    dust = d * 0.9          # tai chắn bụi
    ins = min(3, d / 6)     # vát tai chắn bụi
    cut = []
    # thân: đường bao ngoài (tai dán -> mặt 4), trừ phần nắp/đáy vẽ riêng
    # tai dán (trái), vát 2 góc 3 mm
    cut.append(poly([(bleed + 2, y0 + 2), (xs[0], y0), (xs[0], yb), (bleed + 2, yb - 2)]))
    # nắp trên gắn mặt 1: lưỡi gài + nắp
    fx, fx2 = xs[0], xs[1]
    cut.append(f"M{fmt(fx)},{fmt(y0)} L{fmt(fx)},{fmt(y0 - d)} M{fmt(fx2)},{fmt(y0)} L{fmt(fx2)},{fmt(y0 - d)}")
    cut.append(f"M{fmt(fx)},{fmt(y0 - d)} L{fmt(fx + 1)},{fmt(y0 - top + r)} Q{fmt(fx + 1)},{fmt(y0 - top)} {fmt(fx + 1 + r)},{fmt(y0 - top)} "
               f"L{fmt(fx2 - 1 - r)},{fmt(y0 - top)} Q{fmt(fx2 - 1)},{fmt(y0 - top)} {fmt(fx2 - 1)},{fmt(y0 - top + r)} L{fmt(fx2)},{fmt(y0 - d)}")
    # đáy gắn mặt 1 (đối xứng)
    cut.append(f"M{fmt(fx)},{fmt(yb)} L{fmt(fx)},{fmt(yb + d)} M{fmt(fx2)},{fmt(yb)} L{fmt(fx2)},{fmt(yb + d)}")
    cut.append(f"M{fmt(fx)},{fmt(yb + d)} L{fmt(fx + 1)},{fmt(yb + top - r)} Q{fmt(fx + 1)},{fmt(yb + top)} {fmt(fx + 1 + r)},{fmt(yb + top)} "
               f"L{fmt(fx2 - 1 - r)},{fmt(yb + top)} Q{fmt(fx2 - 1)},{fmt(yb + top)} {fmt(fx2 - 1)},{fmt(yb + top - r)} L{fmt(fx2)},{fmt(yb + d)}")
    # nắp sau (mặt 3): chỉ phần gấp vào, ngắn bằng d
    bx, bx2 = xs[2], xs[3]
    cut.append(poly([(bx, y0), (bx, y0 - d + 2), (bx + 2, y0 - d), (bx2 - 2, y0 - d), (bx2, y0 - d + 2), (bx2, y0)]))
    cut.append(poly([(bx, yb), (bx, yb + d - 2), (bx + 2, yb + d), (bx2 - 2, yb + d), (bx2, yb + d - 2), (bx2, yb)]))
    # tai chắn bụi ở hai hông
    for px, pw in ((xs[1], d), (xs[3], d)):
        cut.append(poly([(px, y0), (px + ins, y0 - dust), (px + pw - ins, y0 - dust), (px + pw, y0)]))
        cut.append(poly([(px, yb), (px + ins, yb + dust), (px + pw - ins, yb + dust), (px + pw, yb)]))
    # đường bao thân (các cạnh còn lại)
    cut.append(f"M{fmt(xs[4])},{fmt(y0)} L{fmt(xs[4])},{fmt(yb)}")  # chỉ cạnh phải là đường cắt; cạnh trên/dưới thân là nếp gấp
    # gấp
    fold = []
    for xx in xs[1:4]:
        fold.append((xx, y0, xx, yb))
    fold.append((xs[0], y0, xs[0], yb))                    # tai dán
    fold.append((xs[0], y0, xs[1], y0)); fold.append((xs[0], yb, xs[1], yb))       # nắp/đáy mặt 1
    fold.append((xs[2], y0, xs[3], y0)); fold.append((xs[2], yb, xs[3], yb))
    fold.append((xs[1], y0, xs[2], y0)); fold.append((xs[3], y0, xs[4], y0))
    fold.append((xs[1], yb, xs[2], yb)); fold.append((xs[3], yb, xs[4], yb))
    fold.append((xs[0], y0 - d, xs[1], y0 - d)); fold.append((xs[0], yb + d, xs[1], yb + d))  # gấp lưỡi gài
    # 4 cạnh dọc thân là đường gấp, cạnh ngang thân (đỉnh/đáy) là gấp nắp
    return panels, cut, fold, sheet_w, sheet_h


def build_sleeve(w, d, h, glue, bleed):
    x0 = bleed + glue
    y0 = bleed
    xs = [x0, x0 + w, x0 + w + d, x0 + 2 * w + d, x0 + 2 * w + 2 * d]
    panels = [("Mặt trước", xs[0], y0, w, h), ("Hông phải", xs[1], y0, d, h),
              ("Mặt sau", xs[2], y0, w, h), ("Hông trái", xs[3], y0, d, h)]
    cut = [poly([(bleed + 2, y0 + 3), (xs[0], y0), (xs[0], y0 + h), (bleed + 2, y0 + h - 3)]),
           f"M{fmt(xs[0])},{fmt(y0)} L{fmt(xs[4])},{fmt(y0)} L{fmt(xs[4])},{fmt(y0 + h)} L{fmt(xs[0])},{fmt(y0 + h)} Z"]
    fold = [(xx, y0, xx, y0 + h) for xx in xs[:4]]
    return panels, cut, fold, xs[4] + bleed, y0 + h + bleed


def build_label(dia, h, overlap, bleed):
    circ = math.pi * dia
    w = circ + overlap
    panels = [("Nhãn (một vòng + chồng %s mm)" % fmt(overlap), bleed, bleed, w, h)]
    cut = [f"M{fmt(bleed)},{fmt(bleed)} L{fmt(bleed + w)},{fmt(bleed)} L{fmt(bleed + w)},{fmt(bleed + h)} L{fmt(bleed)},{fmt(bleed + h)} Z"]
    fold = [(bleed + circ, bleed, bleed + circ, bleed + h)]  # vạch chia: chu vi đủ một vòng
    return panels, cut, fold, w + 2 * bleed, h + 2 * bleed, circ


def svg_out(panels, cut, fold, sw, sh, title, notes):
    s = [f'<?xml version="1.0" encoding="UTF-8"?>',
         f'<!-- {title}. Đơn vị mm. Lớp: CUT (cắt, hồng liền), FOLD (gấp, xanh đứt), NOTE (không in). Gốc ở góc tờ có bleed. -->',
         f'<svg xmlns="http://www.w3.org/2000/svg" width="{fmt(sw)}mm" height="{fmt(sh)}mm" viewBox="0 0 {fmt(sw)} {fmt(sh)}">',
         '<g id="CUT" fill="none" stroke="#E6007E" stroke-width="0.25">']
    s += [f'  <path d="{c}"/>' for c in cut]
    s.append('</g>')
    s.append('<g id="FOLD" fill="none" stroke="#00A0E3" stroke-width="0.25" stroke-dasharray="2 1.2">')
    s += [f'  <line x1="{fmt(a)}" y1="{fmt(b)}" x2="{fmt(c)}" y2="{fmt(e)}"/>' for a, b, c, e in fold]
    s.append('</g>')
    s.append('<g id="NOTE" font-family="Arial, sans-serif" font-size="3" fill="#555" text-anchor="middle">')
    for n, x, y, w, h in panels:
        s.append(f'  <text x="{fmt(x + w / 2)}" y="{fmt(y + h / 2)}">{n}</text>')
        s.append(f'  <text x="{fmt(x + w / 2)}" y="{fmt(y + h / 2 + 4)}" font-size="2.4">{fmt(w)} x {fmt(h)} mm</text>')
    for i, t in enumerate(notes):
        s.append(f'  <text x="{fmt(sw / 2)}" y="{fmt(sh - 1 - 3 * (len(notes) - 1 - i))}" font-size="2.2" text-anchor="middle">{t}</text>')
    s.append('</g></svg>')
    return "\n".join(s)


def html_out(panels, sw, sh, bleed, title):
    ps = "\n".join(
        f'  <div class="panel" style="left:{fmt(x)}mm;top:{fmt(y)}mm;width:{fmt(w)}mm;height:{fmt(h)}mm" data-name="{n}">'
        f'<div class="safe"><span class="lb">{n}</span></div></div>' for n, x, y, w, h in panels)
    return f"""<!doctype html>
<html lang="vi"><head><meta charset="utf-8"><title>{title}</title>
<style>
/* Khổ tờ in = hộp trải phẳng + bleed. Mỗi mặt là .panel đúng toạ độ mm; thiết kế đặt TRONG panel.
   Nền/ảnh tràn: để trong .sheet (sau .panel) hoặc dùng .bg trong từng panel và cho tràn ra ngoài panel bằng inset âm. */
:root{{--w:{fmt(sw)}mm;--h:{fmt(sh)}mm;--bleed:{fmt(bleed)}mm;--safe:4mm;--paper:#fff;--ink:#222}}
@page{{size:var(--w) var(--h);margin:0}}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{background:#fff}} body{{font-family:"Be Vietnam Pro","Segoe UI",sans-serif;color:var(--ink)}}
.sheet{{position:relative;width:var(--w);height:var(--h);overflow:hidden;background:var(--paper);break-after:page}}
.panel{{position:absolute;overflow:visible}}
.safe{{position:absolute;inset:var(--safe)}}
.lb{{font-size:3mm;color:#aaa}}
.sheet[hidden]{{display:none}}
.debug .panel{{outline:.2mm dashed #00a0e3}} .debug .safe{{outline:.2mm dotted #e6007e}}
</style></head><body>
<section class="sheet" data-side="print">
{ps}
</section>
<script>
const q=new URLSearchParams(location.search);
if(q.has('debug'))document.documentElement.classList.add('debug');
</script>
</body></html>
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("type", choices=["tuck", "sleeve", "label"])
    ap.add_argument("--w", type=float, help="rộng mặt trước (mm)")
    ap.add_argument("--d", type=float, help="sâu / hông (mm)")
    ap.add_argument("--h", type=float, required=True, help="cao (mm)")
    ap.add_argument("--dia", type=float, help="đường kính chai (label)")
    ap.add_argument("--overlap", type=float, default=6, help="phần chồng nhãn (mm)")
    ap.add_argument("--glue", type=float, default=12, help="tai dán (mm)")
    ap.add_argument("--tuck", type=float, default=15, help="lưỡi gài (mm)")
    ap.add_argument("--bleed", type=float, default=3)
    ap.add_argument("--name", default="bao-bi")
    ap.add_argument("--out-dir", default=".")
    a = ap.parse_args()
    out = pathlib.Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    notes = [f"Khổ tờ trải phẳng có bleed {fmt(a.bleed)} mm", "Hồng = cắt, xanh đứt = gấp; hình trên nắp quay đúng chiều khi gấp"]
    circ = None
    if a.type in ("tuck", "sleeve"):
        if not (a.w and a.d):
            ap.error("tuck/sleeve cần --w và --d")
        if a.type == "tuck":
            panels, cut, fold, sw, sh = build_tuck(a.w, a.d, a.h, a.glue, a.tuck, a.bleed)
            title = f"Hộp nắp gài {fmt(a.w)}x{fmt(a.d)}x{fmt(a.h)}"
        else:
            panels, cut, fold, sw, sh = build_sleeve(a.w, a.d, a.h, a.glue, a.bleed)
            title = f"Bao lồng {fmt(a.w)}x{fmt(a.d)}x{fmt(a.h)}"
    else:
        if not a.dia:
            ap.error("label cần --dia")
        panels, cut, fold, sw, sh, circ = build_label(a.dia, a.h, a.overlap, a.bleed)
        title = f"Nhãn chai Ø{fmt(a.dia)} cao {fmt(a.h)}"
        notes.append(f"Chu vi {fmt(circ)} mm; chồng {fmt(a.overlap)} mm; cách nhãn tới mép chai >= 1 mm")
    (out / f"{a.name}_khuon.svg").write_text(svg_out(panels, cut, fold, sw, sh, title, notes), encoding="utf-8")
    (out / f"{a.name}_art.html").write_text(html_out(panels, sw, sh, a.bleed, title), encoding="utf-8")
    print(f"{title}: tờ {fmt(sw)} x {fmt(sh)} mm (đã gồm bleed {fmt(a.bleed)} mm); thành phẩm trải phẳng {fmt(sw - 2 * a.bleed)} x {fmt(sh - 2 * a.bleed)} mm")
    for n, x, y, w, h in panels:
        print(f"  {n:<28} x={fmt(x):>7}  y={fmt(y):>7}  {fmt(w):>7} x {fmt(h)} mm")
    print(f"-> {out / (a.name + '_khuon.svg')}\n-> {out / (a.name + '_art.html')}")
    print(f"Xuất: py ../../print-production/scripts/render_print.py {a.name}_art.html --trim {fmt(sw - 2 * a.bleed)}x{fmt(sh - 2 * a.bleed)} --views print --name {a.name}")


if __name__ == "__main__":
    main()
