# Từng loại ấn phẩm sự kiện

Khổ là thành phẩm (mm). Cộng 3 mm bleed mỗi cạnh khi dựng file in. Chi tiết số đo: `print-production/references/specs.md`.

## Thiệp mời (cưới, tiệc, lễ)
| Mục | Gợi ý |
|---|---|
| Khổ | 127 x 178 (5x7"), 105 x 148 (A6), 140 x 140 hoặc 150 x 150 (vuông), 100 x 210 (dài) |
| Giấy | 250-350 gsm; mỹ thuật/cotton/Bristol. Ép kim cần >= 250 gsm |
| Mặt trước | Lời mời + tên + ngày + nơi (đủ để hiểu một mình) |
| Mặt sau | Hai họ, lịch tháng đánh dấu ngày, bản đồ/QR, RSVP, dòng "Thân gửi ...", lời cảm ơn |
| Phụ | Phong bì (kích thước phong bì lớn hơn thiệp 5-10 mm mỗi cạnh), thẻ nhỏ, tem niêm phong, thiệp cảm ơn |
Bố cục thường dùng: **khung vòm/oval**, **viền đôi mảnh**, **tên lớn ở 1/3 trên**, **khối ngày 3 phần** (số ngày lớn | thứ-tháng-năm | giờ), **ngày âm nhỏ nghiêng**.

## Bao lì xì
| Mục | Gợi ý |
|---|---|
| Khổ | Thành phẩm 90 x 170 (phổ biến), 80 x 160; trải phẳng ~ 192 x 240 + bleed |
| Cấu trúc | Mặt trước, mặt sau, tai dán 12 mm, nắp trên (vòm) 40 mm, nắp đáy 30 mm; hình trên nắp **xoay 180 độ** |
| Giấy | 150-200 gsm (mềm, gấp không nứt); bìa mỹ thuật nếu ép kim |
| Nội dung | Nhãn trên cùng (năm), hình giáp, câu chúc 2 dòng (1 nhấn nghiêng), con dấu chữ lớn ("Lộc", "Phúc"), mặt sau: Thân gửi / Từ |
| Gia công | Ép kim vàng ở nhãn, vòng chấm, con dấu; khuôn bế/cấn bắt buộc có |
| Khuôn | `print-production/assets/dieline-template.svg`, CUT hồng / FOLD xanh |
| Bộ ba mẫu | Đỏ son (truyền thống), hồng đào (nhẹ nhàng), ngọc lục (khác biệt); cùng lưới, mỗi mẫu một dáng/nhân vật có câu chuyện riêng gắn với câu chúc |
Lỗi hay gặp: chữ nhãn quá nhỏ (nên >= 3,2 mm / 9 pt), vòng chấm quá mảnh (chấm >= 0,45 mm), nền đỏ dễ ngả cam khi in.

## Backdrop, standee, bảng chào mừng
| Món | Khổ | Lưu ý |
|---|---|---|
| Backdrop chụp ảnh | 3000-6000 x 2000-2500 | Chữ lớn (tiêu đề >= 200 mm cao chữ), logo cách mép >= 200 mm, chừa vùng bị người che (chân, giữa) |
| Standee | 600 x 1600 hoặc 800 x 1800 | Chân standee che ~150-200 mm đáy: không đặt chữ ở đó; xem ở khoảng cách 2-3 m |
| Bảng chào mừng | A1 (594 x 841), A2, 600 x 900 | Tên cặp đôi/sự kiện + ngày + 1 câu; chữ viết tay lớn, vài hoạ tiết |
| Sơ đồ bàn | A1 hoặc A2 | Danh sách tên rõ, chia cột theo bàn; font >= 24 pt; kiểm tra chính tả mọi tên |
| Bảng hướng dẫn (lối vào, wifi, photobooth) | A3/A4 | 1 thông điệp/bảng |
- Độ phân giải: in khổ lớn 72-100 dpi ở kích thước thật (xem xa). Vector thì không giới hạn.
- Bleed 5-10 mm; chừa lề cho khoen/lỗ treo.
- Chất liệu: bạt PP/Hiflex, decal dán xốp (foam), forex, mi-ca; hỏi nhà in cách xử lý mép.

## Menu, thẻ tên, tag, thẻ bàn
| Món | Khổ | Gợi ý |
|---|---|---|
| Menu bàn tiệc | 100 x 210 (DL) hoặc 148 x 210 | Tên món, mô tả ngắn; 1 font cho tên món, 1 cho mô tả; không quá 8 dòng |
| Thẻ tên bàn/khách | 90 x 55 gấp lều hoặc phẳng | Tên viết tay hoặc script >= 24 pt |
| Tag quà (hang tag) | 50 x 90, lỗ tròn 4 mm cách mép 5 mm | Hoa văn một phía, chữ cảm ơn phía sau |
| Thiệp cảm ơn | 105 x 148 hoặc 127 x 178 | Câu cảm ơn ngắn + chữ ký + 1 hoạ tiết |
| Tem niêm phong phong bì | tròn 30-40 mm | Monogram một màu; dập nổi nếu có |

## E-invitation / bản điện thoại
- Khổ: 1080 x 1920 (story/zalo), 1080 x 1350 (feed 4:5), 1080 x 1080.
- Chữ >= 36 px nội dung, >= 28 px nhãn nhỏ; tiêu đề >= 110 px.
- Có **liên kết bản đồ/QR**, nút phản hồi nếu là web; ghi rõ ngày giờ ở 1 nhìn.
- Có thể làm bản động ngắn (loop 5-8 s): xem `motion-design`.
- Dung lượng: PNG/JPG < 2 MB để gửi chat không bị nén nặng.

## Bộ ấn phẩm đề xuất theo ngân sách
- **Tối giản**: 1 thiệp 2 mặt + 1 ảnh điện thoại.
- **Chuẩn**: thiệp + phong bì + bản điện thoại + bảng chào mừng + sơ đồ bàn + thiệp cảm ơn.
- **Đầy đủ**: chuẩn + menu + thẻ bàn + tag quà + backdrop/standee + tem niêm phong + ép kim.
