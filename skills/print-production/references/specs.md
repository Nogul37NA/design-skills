# Số đo in ấn

## Đổi đơn vị
- 1 inch = 25,4 mm = 72 pt = 96 CSS px. **1 mm = 3,7795 CSS px**; 1 pt = 0,3528 mm.
- Pixel ở 300 dpi: `px = mm x 300 / 25.4 = mm x 11,811`. 150 dpi: x 5,906.
- Hệ số chụp trình duyệt ra 300 dpi: `device_scale_factor = 300 / 96 = 3,125`.
- Cỡ chữ: 9 pt = 3,175 mm = 12 CSS px; 8 pt = 2,82 mm; 6 pt = 2,12 mm.

## Khổ giấy thường dùng (thành phẩm, mm, ngang x dọc)
| Khổ | mm | px @300dpi (có thể chưa gồm bleed) |
|---|---|---|
| A3 | 297 x 420 | 3508 x 4961 |
| A4 | 210 x 297 | 2480 x 3508 |
| A5 | 148 x 210 | 1748 x 2480 |
| A6 | 105 x 148 | 1240 x 1748 |
| A7 | 74 x 105 | 874 x 1240 |
| DL (flyer dài) | 99 x 210 | 1169 x 2480 |
| Danh thiếp VN | 90 x 54 (hoặc 90 x 50) | 1063 x 638 |
| Danh thiếp quốc tế | 85 x 55 | 1004 x 650 |
| Thiệp 5x7 inch | 127 x 178 | 1500 x 2102 |
| Thiệp vuông | 140 x 140 hoặc 150 x 150 | |
| Postcard 4x6 inch | 102 x 152 | |
| Lì xì thông dụng | 90 x 170 (hoặc 80 x 160, 85 x 165) | |
| Poster A2 / A1 / A0 | 420 x 594 / 594 x 841 / 841 x 1189 | |
| Standee | 600 x 1600, 800 x 1800 | |
| Backdrop sự kiện | 3000 x 2000 đến 6000 x 2500 (hỏi nhà in) | in khổ lớn: 72-100 dpi đủ |
| Thẻ treo (tag) | 50 x 90 | |
| Tem nhãn tròn | 30, 40, 50, 60 mm (đường kính) | |

Khổ giấy gốc offset phổ biến để nhà in "ghép khuôn": 65 x 86 cm, 79 x 109 cm. Hỏi nhà in cách ghép để tiết kiệm giấy.

## Tràn lề, vùng an toàn
| Thông số | Giá trị | Ghi chú |
|---|---|---|
| Bleed | **3 mm** mỗi cạnh (in khổ lớn/banner: 5-10 mm) | Nền/ảnh/hoa văn phải tràn đủ |
| Lề an toàn | **5 mm** từ mép cắt (tối thiểu 3 mm) | Chữ, logo, mã QR |
| Cách đường gấp | >= 3 mm mỗi bên | Chữ không nằm trên nếp gấp |
| Sách/tạp chí gáy keo | lề trong +5 đến +10 mm | Tránh chữ chìm vào gáy |
| Canvas thiết kế | trim + 2 x bleed | Ví dụ thiệp 127 x 178 -> 133 x 184 |

## Chữ và nét tối thiểu
| Đối tượng | Tối thiểu | Ghi chú |
|---|---|---|
| Chữ thường (đen trên trắng) | 6 pt (nên >= 8 pt) | Chữ có dấu tiếng Việt: nên >= 7 pt |
| Chữ đảo (trắng trên nền màu/ảnh) | **8 pt**, không dùng font nét mảnh | Hay bị bít khi in |
| Chữ hoa giãn cách (label) | 7 pt, weight >= 500 | Giãn 0.12-0.2em giúp đọc |
| Nét kẻ dương (màu đậm trên trắng) | 0,25 pt (0,09 mm), nên 0,5 pt | |
| Nét kẻ âm (trắng trên màu) | 0,5 pt trở lên | |
| Chấm tròn / hoa văn nhỏ | đường kính >= 0,4 mm | Lì xì 0,45 mm chạy ổn |
| Khoảng hở giữa hai nét | >= 0,3 mm | Nhỏ hơn bị dính mực |
| Mã vạch EAN | giữ nguyên tỉ lệ 80-200%; quiet zone đủ | Không tô màu nhạt |
| Mã QR | >= 20 x 20 mm, nền sáng, mã tối, tương phản cao | In thử và quét thử |

## Khai khổ trong HTML (mẫu dùng chung)
```html
<style>
:root{ --trim-w:127mm; --trim-h:178mm; --bleed:3mm; --safe:5mm;
       --w:calc(var(--trim-w) + 2*var(--bleed)); --h:calc(var(--trim-h) + 2*var(--bleed)); }
@page{ size:var(--w) var(--h); margin:0 }           /* PDF: mỗi .sheet một trang */
html,body{ margin:0; background:#fff }
.sheet{ position:relative; width:var(--w); height:var(--h); overflow:hidden; break-after:page }
.safe-box{ position:absolute; inset:calc(var(--bleed) + var(--safe)) }   /* vùng chữ */
/* khung gỡ lỗi: bật bằng ?debug */
.debug .sheet::after{ content:""; position:absolute; inset:var(--bleed); outline:.2mm solid #e6007e }  /* mép cắt */
.debug .safe-box{ outline:.2mm dashed #00a0e3 }                                                          /* an toàn */
</style>
<script>
const q = new URLSearchParams(location.search);
if (q.has('debug')) document.documentElement.classList.add('debug');
const view = q.get('view') || 'print';     // front | back | print (cả hai, mỗi mặt một trang)
// hiện/ẩn .sheet theo view: print = hiện tất cả; front/back = chỉ mặt đó
document.querySelectorAll('.sheet').forEach(s => { s.hidden = !(view==='print' || s.dataset.side===view); });
</script>
```
`render_print.py` dựa vào: `?view=<tên>`, `?debug`, phần tử `.sheet` (canvas) ở góc trên trái.
Dùng `mm` cho mọi kích thước thiết kế; cỡ chữ dùng `pt` hoặc `mm` để quy đổi trực tiếp.

## Phát hiện ảnh thiếu độ phân giải
`dpi hiệu dụng = pixel_ảnh / (chiều_rộng_in_mm / 25,4)`. Ví dụ ảnh 1800 px đặt rộng 133 mm: 1800 / 5,24 = 343 dpi, đạt. Ảnh 800 px cùng chỗ: 153 dpi, mờ khi in sát.
