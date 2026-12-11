# Thiết kế mặt biển và đồ hoạ môi trường

## Cỡ chữ theo khoảng cách nhìn (kinh nghiệm)
| Khoảng cách | Chữ hoa tối thiểu (~2,8 mm/m) | Chữ hoa thoải mái (~4 mm/m) | Ví dụ |
|---|---|---|---|
| 1-3 m | 5-8 mm | 10-15 mm | biển tên phòng, bảng nội quy |
| 6 m | ~17 mm | ~25 mm | biển chỉ hướng gắn tường |
| 10-15 m | 28-42 mm | 40-60 mm | biển treo trần sảnh |
| 30 m | ~85 mm | ~120 mm | biển mặt tiền, bãi xe |
| 50-100 m | 140-280 mm | 200-400 mm | pylon ven đường, biển toà nhà |
- `py scripts/sign.py size <mét>`; người lái xe: `--speed km/h --words N` (ước lượng: 2,5 s phản xạ + 0,33 s mỗi từ).
- Hệ số giảm khi: chữ mảnh, tương phản thấp, ánh sáng yếu, người lớn tuổi, góc nhìn xiên lớn - tăng 25-50%.
- Tiêu chuẩn tiếp cận một số nước quy định cỡ chữ tối thiểu theo khoảng cách và độ cao; công trình có yêu cầu riêng thì theo yêu cầu đó.
- **Luôn làm mẫu 1:1** (in giấy dán tạm) và đứng thử ở khoảng cách thật.

## Chữ
- Sans serif rõ nét, độ rộng chữ vừa, nét đều, x-height lớn, khoảng hở (aperture) rộng: Be Vietnam Pro, Inter, Source Sans 3, IBM Plex Sans, Noto Sans - **đủ dấu tiếng Việt và dấu đặt rõ khi in lớn** (kiểm bằng `typography-lettering`).
- Đậm vừa (Medium/ Semibold) cho chữ sáng trên nền tối; Regular/ Medium cho chữ tối trên nền sáng (chữ sáng trên nền tối trông đậm hơn).
- Chữ thường + hoa ("Nhà vệ sinh") dễ đọc hơn VIẾT HOA cả cụm; viết hoa chỉ cho từ rất ngắn (LỐI RA, EXIT) hoặc mã.
- Khoảng chữ hơi rộng (+10-20/1000 em) cho biển xa; khoảng dòng 1,2-1,4 để dấu thanh không chạm dòng trên.
- Dấu tiếng Việt khi cắt CNC/ decal: dấu là mảnh rời - kiểm kích thước nhỏ nhất (>= 3-5 mm cho cắt mica/ thép), có cầu nối/ khung khi cần; file chữ ở **Unicode dựng sẵn (NFC)**, đã chuyển outline cho nhà thầu.
- Số: số tabular cho bảng chỉ dẫn tầng/ phòng.

## Song ngữ
- Ngôn ngữ chính (tiếng Việt) lớn hơn, trên; tiếng Anh nhỏ hơn (60-70%), dưới hoặc cạnh, phân biệt bằng màu/ độ đậm/ nghiêng nhẹ.
- Cùng thứ tự và vị trí ở mọi biển; không trộn ("Toilets/ Vệ sinh" chỗ này, "Vệ sinh/ Toilets" chỗ khác).
- Biểu tượng giảm phụ thuộc ngôn ngữ; với 3 ngôn ngữ trở lên ưu tiên biểu tượng + mã khu/ số.

## Biểu tượng và mũi tên
- Hệ biểu tượng thông tin công cộng quen thuộc (ISO 7001, bộ biểu tượng AIGA/ DOT - miền công cộng ở Hoa Kỳ); biển an toàn theo ISO 7010/ quy chuẩn Việt Nam hiện hành.
- Một phong cách (độ dày nét, góc bo, khung) cho cả hệ; biểu tượng >= 1,5-2 lần chữ hoa; có chữ đi kèm (biểu tượng ít phổ biến không tự giải thích).
- Mũi tên: thân dày, đầu rõ, 8 hướng; cùng một hình mũi tên cho cả hệ; mũi tên >= chiều cao chữ hoa × 1,5.
- Biểu tượng nhà vệ sinh: nam, nữ, tiếp cận, gia đình/ thay tã; nhà vệ sinh không phân giới: chữ + biểu tượng bồn cầu/ chung.

## Màu và tương phản
- Tương phản chữ/ nền >= 7:1 cho biển (tối thiểu 4,5:1 như WCAG cho chữ thường); biểu tượng/ mũi tên >= 4,5:1. `check` tính cho từng loại biển.
- Một số hướng dẫn tiếp cận dùng **chênh lệch độ phản xạ ánh sáng (LRV) >= 70 điểm** giữa chữ và nền - dùng giá trị LRV của nhà sản xuất sơn/ vật liệu thật.
- Nền tối chữ sáng giảm loá và dễ đọc ban đêm khi chiếu sáng từ trong (hộp đèn); nền sáng hợp nội thất sáng.
- Bề mặt **mờ (matt/ satin)**; bóng gây phản chiếu đèn - không đọc được.
- Biển phải nổi khỏi tường: tương phản giữa biển và tường (khung, nền khác độ sáng).
- Màu an toàn (đỏ cấm/ PCCC, xanh lá thoát nạn, vàng cảnh báo, xanh dương bắt buộc) **dành cho biển an toàn** - không dùng làm màu trang trí của hệ thông tin.

## Bố cục mặt biển
- Lưới: lề trong >= 0,8-1 lần chữ hoa; khoảng giữa các dòng điểm đến >= 0,5 lần chữ hoa; căn trái (dễ quét) trừ biển định danh ngắn.
- Mũi tên một phía, biểu tượng một cột, chữ một cột - cột thẳng hàng giữa các biển cùng loại.
- Để chỗ cho nội dung tương lai (thêm phòng): mô-đun thay được (thanh trượt, tấm gài).
- Kích thước mô-đun theo khổ vật liệu (tấm 1.220 × 2.440 mm) để giảm hao hụt.
- `build` vẽ mặt biển theo tỉ lệ thật và báo tràn (theo ước lượng bề rộng ký tự - thận trọng); kiểm lại trong phần mềm dàn trang/ vẽ kỹ thuật.

## Tiếp cận
- Người khiếm thị/ thị lực kém: tương phản, chữ lớn, không chói, biển đặt nhất quán; biển tên phòng có **chữ nổi + Braille** khi công trình yêu cầu (vị trí cạnh cửa phía tay nắm, cao ~1,2-1,6 m theo tiêu chuẩn áp dụng).
- Người dùng xe lăn: tầm mắt thấp hơn (~1,1-1,2 m); bảng chỉ dẫn/ bản đồ đặt thấp hơn hoặc nghiêng; chỉ rõ lối tiếp cận, thang máy, nhà vệ sinh tiếp cận.
- Người lớn tuổi: chữ lớn hơn, tương phản cao, tránh chữ mảnh.
- Người không đọc được chữ/ trẻ em: biểu tượng, màu khu, mốc nhận biết.
- Đối chiếu quy chuẩn tiếp cận công trình hiện hành cho người khuyết tật.

## Bảng hiệu mặt tiền
- Đọc được từ phía đối diện đường/ xe chạy (`size --speed`); tên thương hiệu là chính, ngành hàng/ sản phẩm phụ.
- Chữ nổi (khối, có đèn hắt sau tạo quầng - halo, hoặc đèn mặt), hộp đèn, chữ cắt trên nền.
- Ban đêm: kiểm độ sáng (không chói, không lệch màu thương hiệu), giờ bật tắt.
- Quy định địa phương về kích thước, vị trí, ngôn ngữ (chữ nước ngoài kèm tiếng Việt), cấp phép quảng cáo ngoài trời - kiểm với cơ quan quản lý.

## Đồ hoạ môi trường
- **Supergraphic** (đồ hoạ tường khổ lớn), decal kính, tường thương hiệu, câu chuyện, timeline - tạo bản sắc và mốc nhận biết.
- **Decal kính an toàn**: dải/ hoạ tiết ngang tầm mắt (khoảng 0,9-1,0 m và 1,4-1,6 m) để người không đâm vào cửa kính; vẫn thấy được xuyên qua.
- Đồ hoạ không được làm nhiễu biển định hướng: vùng quanh biển để trống, màu biển khác màu đồ hoạ.
- File in khổ lớn: vector hoặc ảnh 100-150 ppi ở kích thước thật (nhìn xa); chia tấm theo khổ máy in và mối nối không cắt qua chữ/ mặt người (`print-production`).
