# Họa tiết, in và chất liệu

## Kiểu lặp
| Kiểu | Cách xếp | Hiệu ứng | `type` |
|---|---|---|---|
| Lặp thẳng (block/ straight) | ô lặp thẳng hàng, cột | dễ thấy lưới, hợp kẻ ô, họa tiết hình học | `straight` |
| So le dọc (half-drop) | cột lẻ tụt nửa ô | tự nhiên, khó thấy lưới - phổ biến nhất cho hoa lá | `half-drop` |
| So le ngang (brick) | hàng lẻ lệch nửa ô | như xếp gạch, hợp motif nằm ngang | `brick` |
| Đối xứng gương (mirror) | ô lật ngang/ dọc xen kẽ | trang trọng, đối xứng (khăn, vải bọc) | `mirror` |
| Toả (tossed) | motif xoay nhiều hướng trong ô | không có chiều trên dưới - tiết kiệm vải khi giác sơ đồ | xoay `rot` từng motif |
| Một chiều/ hai chiều | motif cùng hướng / đảo hướng | một chiều đẹp nhưng tốn vải (rập phải cùng chiều) | |
| Viền (border), đặt vị trí (placement/ engineered) | họa tiết theo mép vải hoặc theo rập | khăn, áo dài, váy - không lặp toàn thân | |

## Dựng khối lặp
1. Vẽ motif riêng (SVG, màu theo bảng).
2. Chọn **ô gốc** (rộng × cao mm) và kiểu lặp; đặt 2-5 motif trong ô (to, vừa, nhỏ) để mật độ đều.
3. Motif chạm mép ô sẽ tự xuất hiện ở mép đối diện (script vẽ cả các ô lân cận rồi cắt khối).
4. Xem thử nhiều khối (`preview`), nheo mắt tìm: **vệt/ sọc lặp, lỗ trống, cụm dày** -> dời motif, thêm motif lấp.
5. Kiểm ở tỉ lệ thật (in 1:1 hoặc ghép lên hình phẳng/ ảnh người mẫu).
- Kích thước khối lặp phải phù hợp máy: in trục (rotary) theo chu vi trục (thường 640 mm hoặc bội số - hỏi nhà máy), in lưới phẳng theo khung, in kỹ thuật số linh hoạt; khổ vải chia hết cho bề rộng khối để mép vải đẹp.
- Tỉ lệ gợi ý: motif chính 3-8 cm cho sơ mi/ đồ trẻ em, 8-20 cm cho váy/ áo dài, 20-60 cm cho khăn, rèm, vải bọc.

## Phối màu (colorways)
- Thường 2-4 phối mỗi họa tiết: phối gốc, phối trung tính bán chạy, phối mùa/ lễ.
- Giữ **quan hệ sáng tối** giữa các phối (motif sáng trên nền tối vẫn sáng trên nền tối) để họa tiết đọc được như nhau.
- Tương phản nền/ motif: cao cho họa tiết nổi bật; thấp (tone-on-tone) cho vẻ thanh lịch.
- Phối rẻ: giảm số màu (gộp màu) cho in lưới số lượng nhỏ.

## Tách màu và phương pháp in
| Phương pháp | Đặc điểm | Màu | Phù hợp |
|---|---|---|---|
| In lưới (screen) phẳng/ thủ công | mỗi màu một khuôn; màu đậm, bền; chi phí khuôn | ít màu (1-6), màu pha (spot) | áo phông, túi vải, số lượng vừa - lớn |
| In trục (rotary) | công nghiệp, nhanh, khổ lớn | 8-16 trục | vải cuộn số lượng lớn |
| In kỹ thuật số lên vải (digital textile) | không giới hạn màu, chuyển màu, ảnh | không giới hạn | vải cuộn số lượng nhỏ, mẫu, lụa |
| In chuyển nhiệt (sublimation) | mực thăng hoa vào sợi polyester | không giới hạn | đồ thể thao polyester sáng màu; không dùng cho bông |
| DTG (in trực tiếp lên áo) | in như máy in phun lên áo may sẵn | không giới hạn | áo bông số lượng nhỏ, đặt theo yêu cầu |
| DTF / decal ép nhiệt | in lên phim rồi ép | không giới hạn | logo nhỏ, nhiều chất liệu; mặt in hơi bóng/ dày |
| Thêu | chỉ trên vải; tính theo số mũi | 1-12 màu chỉ | logo, chi tiết cao cấp; tránh chi tiết < 1 mm, chữ < 5 mm |
| Dệt jacquard | họa tiết dệt trong vải | theo số màu sợi | vải cao cấp, nhãn dệt, khăn |
| Nhuộm (nhúng, buộc, sáp ong/ batik, chàm) | thủ công, mỗi chiếc khác nhau | ít | sản phẩm thủ công |
- **Tách màu in lưới**: mỗi màu một lớp vector riêng, màu pha (Pantone); **bẫy màu** (trap 0,2-0,5 mm) chỗ hai màu chạm nhau; nền tối cần **lót trắng**; ghi thứ tự in.
- Nét/ chữ nhỏ nhất: in lưới ~0,5 mm nét, chữ >= 6-8 pt; thêu chữ >= 5 mm cao; DTG chi tiết tốt hơn.
- File: vector SVG/ AI/ PDF đúng mm cho in lưới; ảnh 150-300 dpi ở kích thước thật cho in kỹ thuật số; hồ sơ màu theo nhà in.
- **Strike-off**: in thử trên đúng vải trước khi sản xuất; duyệt màu, độ nét, độ bền giặt.

## Sợi và vải
| Sợi | Đặc điểm | Lưu ý |
|---|---|---|
| Bông (cotton) | thoáng, thấm hút, mềm | co rút 3-8%, nhăn; chải kỹ (combed) mịn hơn |
| Lanh (linen), gai | mát, cứng cáp, nhăn tự nhiên | đắt, co rút |
| Lụa tơ tằm | bóng, mềm, mát | giặt tay/ giặt khô, dễ phai nắng |
| Polyester | bền, ít nhăn, rẻ, khô nhanh | kém thoáng; in chuyển nhiệt được |
| Viscose/ rayon, modal, lyocell | mềm, rủ, mát | yếu khi ướt, co |
| Spandex/ elastane | co giãn (2-10% pha) | không chịu nhiệt cao |
| Len, cashmere | ấm | ít dùng ở khí hậu nóng |
- **Dệt thoi** (woven: sơ mi, kaki, denim, lụa) vs **dệt kim** (knit: jersey áo phông, rib, nỉ) - rập và cách may khác.
- **g/m² (GSM)**: 80-120 nhẹ (voan, sơ mi mỏng), 140-190 áo phông, 200-280 áo phông dày/ nỉ mỏng/ kaki, 300+ nỉ, denim, vải bọc. `py scripts/textile.py fabric --gsm 180`.
- **Khổ vải**: dệt thoi thường 110-150 cm; dệt kim dạng ống (ghi "ống") hoặc mở khổ 160-185 cm.
- **Co rút**: giặt thử mẫu vải, ghi % dọc/ ngang; rập cộng bù co rút hoặc chọn vải đã xử lý co.
- **Độ bền màu**: giặt, ma sát, mồ hôi, ánh sáng - yêu cầu kết quả thử từ nhà cung cấp cho đơn lớn.

## Định mức vải
- Định mức = diện tích rập / (khổ × hiệu suất giác sơ đồ) × (1 + co rút) + hao hụt.
- Hiệu suất giác sơ đồ thường 75-88% (họa tiết một chiều, kẻ ô cần khớp -> thấp hơn).
- Vải dệt kim thường mua theo **kg**: kg = mét × khổ (m) × g/m² / 1.000.
- `py scripts/textile.py fabric --gsm 180 --area 1.15 --width 180 --qty 200 --efficiency 0.8 --shrink 5` cho báo giá sơ bộ; định mức thật lấy từ sơ đồ giác của xưởng.
