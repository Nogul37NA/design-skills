# Đồ hoạ gian hàng

## Ba tầng theo cao độ
| Tầng | Cao độ | Nội dung | Đọc từ |
|---|---|---|---|
| Trên | > 2,0-2,2 m (trên đầu đám đông), bảng treo, đỉnh vách | **Logo/ tên thương hiệu** | 10-30 m |
| Giữa | 1,2-2,0 m (tầm mắt) | **Một câu thông điệp**, hình sản phẩm chủ lực, 3 lợi ích ngắn | 3-8 m |
| Dưới | 0,9-1,5 m, mặt quầy, bảng nhỏ, màn hình | chi tiết, thông số, giá, mã QR | 0,5-2 m |
| Chân vách | < 0,9 m | **không chữ quan trọng** - màu nền, họa tiết, ảnh kéo dài | - |
- Người đứng trong gian, quầy, kệ che phần dưới vách: kiểm bằng mặt đứng có vẽ vật dụng (`boothkit.py build`).
- Mỗi vách một việc: vách sau = nhận diện + thông điệp; vách bên = bằng chứng/ dòng sản phẩm. Đừng lặp cùng nội dung trên ba vách.

## Thông điệp
- **Một câu** nói bạn làm gì cho ai, <= 7-10 tiếng: "Hộp quà trà cho mùa Tết". Không phải khẩu hiệu chung chung ("Vươn tầm cao mới").
- Tối đa 3 gạch ý phụ, mỗi ý 3-5 tiếng. Vách không phải tờ rơi - chi tiết để nhân viên nói, tài liệu cầm tay, màn hình.
- Phép thử: người lạ đi ngang 3 giây có nói lại được bạn bán gì không?
- Song ngữ ở hội chợ quốc tế: tiếng chính lớn, tiếng phụ 60-70% cỡ, không dịch mọi thứ.

## Cỡ chữ theo khoảng cách
- Quy tắc kinh nghiệm: chiều cao chữ (chữ hoa) ≈ **khoảng cách / 200** là mức đọc được, **khoảng cách / 120** là đọc thoải mái khi lướt qua.

| Đọc từ | Tối thiểu | Thoải mái |
|---|---|---|
| 1 m | 0,5 cm | 0,8 cm |
| 2 m | 1 cm | 1,7 cm |
| 5 m | 2,5 cm | 4,2 cm |
| 10 m | 5 cm | 8,3 cm |
| 15 m | 7,5 cm | 12,5 cm |
| 30 m | 15 cm | 25 cm |
- Chữ Việt có dấu chồng (Ấ, Ễ, Ộ): tăng ~20% và nới giãn dòng (>= 1,25 với chữ hoa).
- Chữ thân bài trên vách cho người đứng cách 1-2 m: cao 2-3,5 cm (≈ 80-140 pt tuỳ phông); dòng <= 40-50 ký tự.
- Phông không chân hoặc có chân chắc nét, độ đậm vừa - đậm; tránh nét mảnh, chữ viết tay cho thông tin; tránh chữ toàn in hoa cho câu dài.
- Tương phản chữ - nền mạnh (>= 7:1 cho thông điệp xa); chữ trên ảnh cần vùng yên hoặc lớp phủ.
- Chi tiết thêm về tầm nhìn và biển: `signage-environmental`.

## Màu và hình
- 1 màu chủ của thương hiệu phủ mảng lớn để nhận ra từ xa; hội chợ là rừng màu - mảng lớn, đơn giản thắng chi tiết.
- Nhìn gian hàng xóm (nếu biết) để không chìm cùng màu.
- **Một hình lớn** tốt hơn mười hình nhỏ. Ảnh sản phẩm lớn hơn thật gây chú ý; ảnh người nhìn vào ống kính/ nhìn về sản phẩm dẫn mắt.
- Ảnh kho quen mặt làm gian giống mọi gian khác - ưu tiên ảnh riêng (`photo-art-direction`).
- Đèn hội trường làm màu nhạt và ngả: màu đậm, bão hoà hơn bản màn hình một chút; kiểm bằng in thử.
- Vật liệu bóng (PP bóng, mica) loá dưới đèn chiếu - dùng bề mặt mờ cho vùng có chữ.

## Đường nối, góc, chỗ khuất
- Vách ghép từ nhiều tấm: **không để chữ, mặt người, logo cắt qua đường nối** và góc vách; hỏi kích thước từng tấm.
- Khung nhôm gian tiêu chuẩn che 2-3 cm mỗi mép tấm: chừa lề an toàn 5 cm.
- Ổ điện, công tắc, cửa kho, tay nắm: đánh dấu trên bản vẽ để đồ hoạ né.
- Mặt quầy, mặt bục, sàn (in thảm/ decal sàn) cũng là bề mặt đồ hoạ.

## Màn hình và nội dung động
- Màn hình là thỏi nam châm nếu nội dung **hiểu được không cần tiếng** trong 5-10 giây đầu: chữ lớn, vòng lặp 30-60 giây, không cần xem từ đầu.
- Đặt ở tầm mắt (tâm 1,5-1,65 m) cho xem gần; cao hơn cho xem xa. Không đặt quay vào trong gian.
- Chữ trên màn hình theo cùng quy tắc khoảng cách. Độ sáng đủ dưới đèn hội trường.
- Màn hình cảm ứng: cao 0,9-1,2 m, nghiêng; nội dung dùng được trong 30 giây.
- Dựng nội dung: `motion-design`, `video-storyboard`. Luôn có bản dự phòng (USB, ảnh tĩnh) khi mất mạng.

## Ấn phẩm và vật phẩm đi kèm
- Tờ một trang/ catalogue mỏng, danh thiếp, mã QR dẫn tới tài liệu số (nhẹ cho khách, đo được lượt quét).
- Mã QR trên vách: cạnh >= khoảng cách quét / 10 (quét từ 1 m -> >= 10 cm), đặt ở 1,0-1,5 m, có dòng nói quét để được gì; quét thử.
- Standee, bảng giá, bảng lịch demo, thẻ tên, đồng phục: cùng hệ màu và phông.
- Quà tặng có ích và mang về được; ghi thương hiệu vừa phải.

## Tệp in khổ lớn
- **Tỉ lệ**: dựng 1:10 (hoặc 1:4, 1:5) - ghi rõ tỉ lệ trong tên tệp và trong tệp; 1:10 thì 300-600 ppi ở tệp tương đương 30-60 ppi ở cỡ thật.
- **Độ phân giải cần** theo khoảng cách xem: ppi ≈ 87 / khoảng cách (m). Xem 1 m ~ 90 ppi; 1,5 m ~ 60; 3 m ~ 30. Vách người đứng sát: 100-150 ppi cho ảnh. `boothkit.py ppi` tính nhanh; hỏi nhà in mức tối thiểu của máy.
- Chữ, logo, hình phẳng: **vector**. Ảnh điểm: kiểm ở 100% cỡ thật trên màn hình (phóng tệp 1:10 lên 1000%).
- Màu: CMYK theo hồ sơ nhà in; màu thương hiệu kèm mã tham chiếu để nhà in cân; đen lớn dùng đen giàu theo hướng dẫn nhà in.
- Tràn lề/ phần quấn: bạt, PP dán: 1-2 cm; vải căng khung (có viền silicon): 2-5 cm mỗi cạnh theo khuôn; hỏi nhà thầu.
- Mỗi tấm một tệp, đặt tên theo vị trí: `vach-sau_6000x2500_1-10.pdf`; kèm sơ đồ vị trí các tấm (mặt đứng) và bản xem ghép.
- **In thử** một mảng cỡ thật có chữ nhỏ nhất và một vùng da người/ màu thương hiệu.

## Vật liệu in thường gặp
| Vật liệu | Dùng cho | Ghi chú |
|---|---|---|
| Vải căng khung nhôm (SEG), có/ không đèn hắt | vách lớn, hộp đèn | liền mạch, không loá, gấp gọn tái dùng; cần khung |
| PP/ decal dán lên vách, format | gian tiêu chuẩn | rẻ, nhanh; dễ phồng, có đường nối |
| Bạt hiflex | backdrop ngoài trời, tạm | rẻ; bóng, kém sang ở cự ly gần |
| In UV trực tiếp lên format/ mica/ gỗ | logo nổi, bảng | bền, phẳng |
| Chữ nổi mica, inox, đèn LED | logo trên cao | nhận diện xa, tạo chiều sâu |
| Decal sàn, thảm in | sàn | chống trượt; theo quy định sàn |
- Vật liệu cần chứng nhận chống cháy theo yêu cầu nhà triển lãm - hỏi trước.
