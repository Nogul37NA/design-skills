# Bố cục, màu và từ vựng trường phái

## Yếu tố và nguyên lý
**Yếu tố**: điểm, đường, hình, khối (3D), màu, giá trị (sáng-tối), chất cảm (texture), không gian.
**Nguyên lý**: cân bằng, tương phản, nhấn mạnh (focal point), nhịp, chuyển động, thống nhất, tỉ lệ, biến đổi.
Cách dùng: mỗi tác phẩm chọn 2-3 nguyên lý làm trục, các cái còn lại phục vụ.

## Giá trị (sáng-tối)
- Chuyển ảnh sang xám để kiểm; đủ ba nhóm: sáng, giữa, tối. Một nhóm chiếm ~60%, một ~30%, một ~10%.
- **High-key** (sáng) = nhẹ, mơ; **low-key** (tối) = bí ẩn, kịch tính; **tương phản thấp** = tĩnh, thuỷ mặc; **tương phản cao** = mạnh, năng động.
- Điểm nhìn đầu tiên = nơi **tương phản giá trị lớn nhất**; nơi quan trọng nhất đặt ở đó.

## Màu
| Khái niệm | Dùng |
|---|---|
| Hài hoà tương đồng (analogous) | Nhẹ, êm; thêm một màu nhấn đối |
| Bổ sung (complement) | Mạnh, sống động; một màu chủ đạo (80%), một màu nhấn (20%) |
| Tam giác (triad), tách bổ sung (split) | Phong phú mà vẫn cân; hạ bão hoà 2 trong 3 |
| Đơn sắc (mono) | Sang, tinh; dùng thay đổi giá trị và chất cảm |
| Nhiệt độ | Ấm tiến, lạnh lùi: tạo chiều sâu bằng ấm-lạnh |
| Tương phản đồng thời | Màu đổi theo màu bao quanh; kiểm mảng màu trong ngữ cảnh thật |
| Bão hoà | Chỗ bão hoà cao = nhấn; nền hạ bão hoà |
| Ý nghĩa văn hoá | Đỏ: may mắn/ cảnh báo; vàng: hoàng kim; trắng: tinh khiết/ tang; xanh lá: bình an |
- Quy tắc: **một màu chủ đạo, một màu phụ, một màu nhấn**; đừng đều nhau.
- Dùng `genart.py palette <hex> --scheme ...` để lấy khung, rồi chỉnh tay.
- Màu tự nhiên (đất, lá, chàm) thường hài hoà hơn màu sinh nhân tạo bão hoà hết.

## Sơ đồ bố cục
| Sơ đồ | Hiệu quả |
|---|---|
| Quy tắc 1/3 | Chủ thể ở giao điểm; cân động |
| Tỉ lệ vàng (0.382/0.618) | Gần 1/3, tự nhiên; hợp bố cục nghiêng |
| Đường chéo | Chuyển động, năng lượng; hướng nhìn dẫn qua tranh |
| Tam giác | Ổn định (đỉnh trên) hoặc căng (đỉnh dưới) |
| Đối xứng trục | Trang nghiêm, tĩnh, lễ nghi |
| Đường cong chữ S | Dẫn mắt mềm, cảnh quan |
| Khung trong khung | Chiều sâu; hướng ánh nhìn |
| Lặp và phá lặp | Nhịp và điểm nhấn |
| Tràn mép / cắt (crop) | Gần, căng; gợi phần ngoài khung |
| Khoảng trống lớn | Yên tĩnh, tối giản; chủ thể nhỏ tạo cô độc hoặc rộng mở |
Công cụ: `genart.py guides --w W --h H` tạo lớp lưới (1/3, vàng, chéo) để đặt đè lên tranh.

## Khoảng trống (negative space)
- Khoảng trống có hình dạng; thiết kế nó như thiết kế chủ thể.
- Chủ thể hướng nhìn vào trong khung (chừa chỗ trước mặt/ hướng đi).
- Tránh khoảng trống chia đều vô nghĩa (đặt vật ở giữa mọi lúc); chủ ý thì tốt.

## Gestalt (thị giác nhóm)
Gần nhau, giống nhau, liên tục, khép kín, hình-nền, chung số phận: mắt nhóm các yếu tố theo các luật này. Dùng để tạo nhóm không cần khung; tránh nhóm nhầm (hai thứ không liên quan đặt gần nhau).

## Nhịp, chuyển động, tỉ lệ
- Nhịp đều (lặp) = tĩnh; nhịp tăng dần = chuyển động; nhịp phá = nhấn.
- Hướng chuyển động trái-sang-phải = tiến (văn hoá chữ viết); phải-sang-trái = lùi/ về.
- Tỉ lệ: một yếu tố lớn gấp 3-5 lần các yếu tố khác tạo thứ bậc rõ.

## Trừu tượng hoá
Thang: **tả thực** -> **cách điệu** -> **đơn giản hoá** -> **trừu tượng hình học** -> **trừu tượng cảm xúc**. Chọn vị trí trên thang theo concept; càng trừu tượng càng cần màu, giá trị, nhịp, bố cục làm việc nặng.
Kỹ thuật: bỏ chi tiết, phóng to một phần, lặp, tách khối, thay màu thật bằng màu cảm xúc, gộp hình.

## Từ vựng trường phái (để lấy nguyên tắc, không để chép)
| Trường phái | Nguyên tắc dùng được |
|---|---|
| Ấn tượng | Bắt khoảnh khắc ánh sáng, nét rời, màu pha bằng mắt |
| Hậu ấn tượng | Màu cảm xúc, nét dày, hình khối đơn giản |
| Lập thể (Cubism) | Nhiều góc nhìn cùng lúc, chia mảng |
| Bauhaus | Hình học cơ bản, ba màu chính, chữ sans, công năng |
| De Stijl | Lưới vuông góc, màu thuần, nét đen |
| Art Deco | Đối xứng, hình học trang trí, vàng, đường dọc |
| Siêu thực | Ghép phi lý, giấc mơ, tỉ lệ sai có chủ ý |
| Trừu tượng biểu hiện | Cử chỉ, mảng màu lớn, cảm xúc |
| Pop art | Màu phẳng, chấm in, biểu tượng đại chúng |
| Tối giản (Minimalism) | Rất ít yếu tố, khoảng trống, vật liệu thuần |
| Thiết kế Thuỵ Sĩ | Lưới chặt, chữ sans, bất đối xứng, khoảng trắng |
| Ukiyo-e / in khắc gỗ Nhật | Mảng phẳng, nét viền, bố cục bất đối xứng, cắt cảnh bằng cạnh |
| Thuỷ mặc | Mực nhạt đậm, khoảng trống, nét một lần, ý hơn hình |
Ghi: học từ nguyên tắc, kết hợp với concept của mình; không chép tác phẩm cụ thể.

## Kiểm bố cục nhanh
1. Điểm nhìn đầu tiên ở đâu? Có đúng chỗ mong muốn không?
2. Ảnh xám còn đọc được không? Tương phản ở chủ thể?
3. Mắt đi theo đường nào? Có chỗ thoát khỏi khung không mong muốn không?
4. Khoảng trống phân bố có chủ ý?
5. Có gì thừa? Bỏ đi mà ý còn nguyên thì bỏ.
6. Tangent (đường chạm đúng mép)? Cắt tại khớp?
7. Thu nhỏ 1/4: còn nhận ra bố cục?
