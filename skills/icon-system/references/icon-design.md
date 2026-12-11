# Thiết kế icon

## Ẩn dụ và ý nghĩa
- Thứ tự ưu tiên: (1) quy ước đã quen trên nền tảng (kính lúp, bánh răng, thùng rác, ngôi nhà), (2) vật thể liên quan trực tiếp (hộp quà, tách trà), (3) ẩn dụ (bóng đèn = ý tưởng), (4) ký hiệu trừu tượng - luôn cần nhãn.
- Ít icon thật sự "phổ quát": nhà, tìm kiếm, đóng (X), in, phát/ dừng, giỏ hàng. Ba gạch (menu), ba chấm, trái tim/ ngôi sao/ dấu trang (lưu? thích?) vẫn gây nhầm - **kèm nhãn chữ khi có chỗ**.
- Tránh ẩn dụ lỗi thời hoặc phụ thuộc văn hoá (hộp thư kiểu Mỹ, cử chỉ tay, con vật mang nghĩa khác nhau); đĩa mềm = lưu vẫn dùng được vì đã thành quy ước.
- Một khái niệm - một icon; hai hành động khác nhau không dùng chung hình (đóng ≠ xoá ≠ huỷ).
- Vẽ thử 3-5 phương án bằng bút cho khái niệm khó; chọn phương án đọc được khi thu về 16 px.
- Hành động = vật + dấu hiệu (tài liệu + dấu cộng = tạo mới); giữ dấu hiệu phụ (cộng, trừ, tích, cảnh báo) cùng kích thước và vị trí (góc dưới phải) trong cả bộ.

## Lưới và khung vẽ
| Khung | Dùng cho | Nét gợi ý | Vùng đệm |
|---|---|---|---|
| 16 | giao diện dày đặc, bảng, cạnh chữ nhỏ | 1-1,5 | 1 |
| 20 | giao diện máy tính, nút gọn | 1,5 | 1,5-2 |
| 24 | chuẩn chung web/ app | 1,5-2 | 2 |
| 32-48 | tính năng, trạng thái rỗng, điều hướng lớn | 2-3 | 3-4 |
- Một bộ lớn thường vẽ trên 24 và vẽ lại riêng cho 16 (không chỉ thu nhỏ: bớt chi tiết, nét dày tương đối hơn).
- **Vùng đệm** (padding): không vẽ vào, trừ khi cần bù quang học (đỉnh nhọn, hình tròn nhô nhẹ).
- **Hình khoá** (keyline) trong vùng vẽ 20x20 của khung 24: tròn Ø20, vuông 18x18, chữ nhật đứng 16x20, chữ nhật nằm 20x16. Hình dạng nào bám hình khoá tương ứng -> các icon trông cùng cỡ dù số đo khác nhau. `iconkit.py grid` sinh khung này.
- Canh giữa quang học: tam giác "phát" dịch về phía đỉnh nhọn; hình có đuôi (bong bóng thoại, kính lúp) canh theo khối chính.

## Nét, góc, bo
- **Độ dày nét** một giá trị cho cả bộ (2 trên lưới 24 là phổ biến; 1,5 thanh hơn, hợp giao diện dày). Chi tiết bên trong có thể mảnh hơn một bậc - nhưng phải là quy tắc, không tuỳ hứng.
- **Đầu nét**: tròn (mềm, thân thiện), vuông/ phẳng (kỹ thuật, sắc). **Góc nối**: tròn hoặc vát nhọn - cùng họ với đầu nét.
- **Bán kính bo** hình ngoài: một vài giá trị (ví dụ 1 và 2 trên lưới 24); bo trong = bo ngoài - độ dày nét.
- **Góc**: ưu tiên 45° và 90°; góc khác (30°/ 60°, 15°) dùng nhất quán khi cần.
- **Khe hở** giữa hai nét/ hình >= độ dày nét (tối thiểu 1 đơn vị ở cỡ nhỏ nhất); nét chạm nhau thì chạm hẳn.
- Đường cong: ít điểm neo, tay nắm ngang/ dọc; cung tròn là cung tròn thật.
- Bám lưới: nét 2 đặt trên toạ độ nguyên -> mép nét rơi đúng điểm ảnh ở 24 px; nét 1/ 1,5 đặt trên nửa đơn vị. Đường chéo và cong không bám được - chấp nhận.

## Mức chi tiết và phong cách
- Bỏ mọi thứ không giúp nhận ra: cái máy ảnh cần thân + ống kính, không cần nút và dây đeo.
- Cùng mức chi tiết trong bộ: không để một icon tả thực cạnh một icon tối giản.
- Góc nhìn nhất quán: chính diện phẳng là mặc định; phối cảnh (hộp 3D) dùng có quy tắc.
- Cá tính bộ đến từ vài quyết định lặp lại: độ bo, đầu nét, có khe hở "ngắt nét" hay không, tỉ lệ hình. Ghi lại thành quy tắc.
- Hoà hợp với chữ: độ dày nét gần với nét chữ thân ở cỡ dùng (chữ 14-16 px thường hợp nét 1,5-2 ở icon 20-24).

## Biến thể
- **Nét (outline) và đặc (filled)**: dùng làm cặp trạng thái (chưa chọn - đang chọn) trong thanh điều hướng. Bản đặc không phải tô kín bản nét: chi tiết bên trong đảo thành khoảng âm, giữ cùng bóng ngoài.
- Trong bộ đặc: khoảng âm (nét cắt) >= 1,5-2 đơn vị để không bít ở cỡ nhỏ.
- **Hai tông** (duotone): một lớp chính + một lớp nhạt (opacity 20-40% của currentColor) - vẫn đổi màu được.
- **Cỡ**: bản 16 riêng cho icon phức tạp; bản 32-48 có thể thêm chi tiết.
- **Trạng thái**: tắt/ bị vô hiệu dùng gạch chéo theo cùng góc (45°) và cùng khe hở quanh gạch; có huy hiệu (chấm thông báo) chừa chỗ ở góc trên phải.
- **Có hướng**: mũi tên, quay lại, gửi, hoàn tác - vẽ đủ cặp; với giao diện viết phải sang trái (RTL) lật icon chỉ hướng di chuyển/ tiến trình, không lật đồng hồ, dấu tích, logo, phát nhạc.

## Cân bằng quang học - kiểm bằng mắt
1. Xếp cả bộ thành lưới ở cỡ dùng thật (16/ 24 px), nheo mắt: icon nào nổi lên (đậm/ to) hoặc chìm (nhạt/ nhỏ)?
2. Đặt icon cạnh nhãn chữ trong nút/ thanh điều hướng thật.
3. Xem trên nền tối: nét sáng trên nền tối trông dày hơn - bộ rất mảnh có thể cần kiểm lại.
4. Xem trên màn hình thường (1x) lẫn màn hình nét (2x-3x).
5. Lật gương/ xoay 180° bản xem để mắt thấy lỗi cân đối.
- `iconkit.py lint` báo icon chạm mép, nhỏ hơn 70% vùng vẽ, trọng tâm lệch, độ phủ mực lệch xa trung vị - dùng làm danh sách nghi vấn, mắt quyết định.

## Icon thương hiệu, icon ứng dụng, pictogram
- **Icon ứng dụng** (app icon) là bài toán khác: một hình nhận diện, có màu, theo mặt nạ từng nền tảng (bo vuông iOS, adaptive Android có vùng an toàn), đọc được ở 29-60 px - xem `brand-identity`, `ui-app-design`.
- **Logo bên thứ ba** (mạng xã hội, thanh toán): dùng tệp chính thức, không vẽ lại theo nét của bộ, giữ màu/ khoảng trống theo hướng dẫn của họ.
- **Pictogram biển báo** (nhà vệ sinh, lối thoát): theo tiêu chuẩn và quy định tương ứng, nét đậm, đọc từ xa - xem `signage-environmental`.
- **Icon minh hoạ lớn** (trạng thái rỗng, tính năng): được phép nhiều chi tiết và màu - xem `illustration-design`; vẫn nên cùng họ nét với bộ giao diện.
