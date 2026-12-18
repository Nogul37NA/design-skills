# Số đo phong cách vlog KOC đi sắm

Nguồn: một clip TikTok công khai (KOC đi mua nệm tại một chi nhánh chuỗi nệm ở Hải Phòng), 1080x1920, 30 khung/giây, 96 giây, xem tháng 12/2026. Đo bằng `vlogkit.py mau` và trên khung hình gốc. Mã màu lấy từ video đã nén nên sai lệch khoảng 5 đơn vị. Đây là ghi chép một clip, **không phải chuẩn của nền tảng hay của thương hiệu nào**.

## Nhịp

| Chỉ số | Clip mẫu | Nên |
|---|---|---|
| Số lần cắt | 29 | 20-35 cho 90 giây |
| Cảnh trung bình | 3,2 giây | 2-4 giây |
| Cảnh đầu | 6,6 giây (đi bộ một mạch tới cửa, có facecam) | được dài nếu có facecam và chữ |
| Cảnh dài nhất | 8 giây (ngồi trên nệm, không facecam) | dưới 6 giây |
| Chuyển cảnh | toàn cắt thẳng | cắt thẳng; lia máy khi đổi khu |

Độ dài các cảnh từ giây 30-70: 1,5-3 giây; từ giây 70 trở đi giãn ra 5-8 giây (nghe chính sách), đây là đoạn chùng nhất.

## Khung facecam

- Chữ nhật dọc tỉ lệ khoảng 3:4, rộng khoảng 30% khung, bo góc khoảng 8% bề rộng khung facecam, không viền, bóng rất nhẹ.
- Đặt bên trái, tâm ở `x` 0.18-0.24, `y` 0.42-0.58; dời lên xuống theo cảnh để không che vật chính.
- Có ở giây 0-24 (đi tới cửa, đi giữa kệ, nghe nhân viên giới thiệu). Bỏ khi người nói đã vào hình.
- Facecam là camera trước quay cùng lúc; lời nói lấy từ đây.

## Chữ

| Vai trò | Kiểu | Cỡ (theo bề ngang) | Màu | Vị trí |
|---|---|---|---|---|
| Dòng nhỏ trên tiêu đề | không chân, thường | 3,5% | trắng | ngay trên tiêu đề |
| Tiêu đề tên cửa hàng | có chân nghiêng kiểu Didone | chữ hoa cao khoảng 7% khung, cả cụm rộng khoảng 58% | xanh rất nhạt `#B9E5FB`, bóng tối mềm | `y` 0.25-0.32 |
| Tên sản phẩm | như tiêu đề, nhỏ hơn | khoảng 45% cỡ tiêu đề | trắng | `y` khoảng 0.24 |
| Chữ ghi chú | không chân, chữ thường, độ đậm vừa | 3,4-3,8% | trắng, bóng mềm | `y` 0.18-0.24 hoặc 0.57-0.62 |
| Giá combo | ba dòng: "mua combo" + tên nghiêng, giá, quà | như ghi chú, giá đậm hơn | trắng | `y` khoảng 0.20 |
| Địa chỉ | không chân | như ghi chú | trắng | `y` khoảng 0.37, trên đầu người nói |

- Một cụm chữ một ý, 1-2 dòng, hiện 2-6 giây. Không có phụ đề chạy theo lời.
- Clip mẫu không có nền chữ: trên nền trần trắng (giây 9-17, 60-64, 88-91) chữ gần như không đọc được. `vlogkit.py` tự thêm nền tối mờ (đen, 34%) khi nền dưới chữ sáng trên 66%.

## Sticker

- Mèo meme với dòng "full combo với GIÁ SIÊU HỜI!!!" (giây 65-69), nhãn vàng "QUẤT LUÔN" (giây 70), heo hồng cạnh câu ngân sách (giây 15-17), bông hoa nhỏ góc dưới ở cảnh đầu.
- Rộng 15-28% khung, đặt ngay dưới chữ đi kèm.

## Tiếng

- Tiếng gốc, nói chuyện với nhân viên; không nghe rõ nhạc nền. -18 LUFS tích hợp, dải 7,4 LU.
- Lời nói có chỗ nhầm số (bảo hành "15" so với chữ "10 năm"), chữ trên hình là nguồn đúng.

## Cấu trúc đo được

Móc bằng lời (giây 0-3: "đi nát Hải Phòng rồi giờ mới biết cửa hàng ở ngay gần nhà") -> tên cửa hàng (3-6) -> nhu cầu: nệm 15 năm lõm, ngân sách nửa tháng lương (7-17) -> tên sản phẩm (19-21) -> lợi ích: thoáng, mát xa nhẹ, ôm mà không lún (25-48) -> giá combo và quà (49-56) -> màu ga (57-60) -> hạn khuyến mãi đến hết tháng (61-64) -> chốt mua (65-71) -> bảo hành (73-76) -> ngủ thử 120 đêm, đổi trả một lần (77-85) -> giao và lắp miễn phí (88-91) -> địa chỉ (92-96).
