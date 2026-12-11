# Thông số kỹ thuật quảng cáo hiển thị

Các con số dưới đây là mức **thông dụng** tại thời điểm viết - nền tảng thay đổi thường xuyên và mỗi mạng quảng cáo/ trang báo có bảng riêng. Luôn đối chiếu trang thông số hiện hành trước khi nộp.

## Banner HTML5
- **Một cỡ một gói zip**, tự chứa: `index.html` ở gốc + ảnh, CSS, JS, phông trong cùng gói; không thư mục con sâu, tên tệp ASCII không dấu, không khoảng trắng.
- **Dung lượng**: thường <= 150 KB/ zip (Google Ads và nhiều mạng); một số trang báo cho 200-300 KB hoặc cho tải thêm sau (polite load) - hỏi bên bán vị trí.
- **Số tệp**: giới hạn (Google Ads khoảng 40 tệp).
- **Kích thước**: khai `<meta name="ad.size" content="width=300,height=250">`; nội dung đúng kích thước, không tràn.
- **Loại tệp**: HTML, CSS, JS, JSON, PNG, JPG, GIF, SVG (và phông trong gói nếu nền tảng cho); không video/ âm thanh tự phát.
- **Tài nguyên ngoài**: phần lớn bị chặn; chỉ một số thư viện/ phông từ máy chủ được nền tảng cho phép. An toàn nhất: nhúng mọi thứ, chỉ nhúng tập ký tự phông cần dùng.
- **Hoạt ảnh**: tổng <= 30 giây (kể cả lặp), sau đó đứng yên; <= 3 vòng; CSS animation hoặc thư viện nhẹ; không dùng `localStorage`, không theo dõi riêng, không mở rộng ngoài khung (trừ định dạng expandable riêng).
- **Viền**: nền trắng/ sáng cần viền nhìn thấy (1 px xám) để tách khỏi nội dung trang.

## clickTag
- Nền tảng cần thay URL đích để đo lượt bấm -> không viết URL cứng trong `<a href>`/ `window.open("https…")`.
- Google Ads (tải HTML5 lên trực tiếp): khai `var clickTag = "https://…";` trong `<head>` và mở bằng `window.open(window.clickTag)`.
- Máy chủ quảng cáo khác (chuẩn IAB phổ biến): đọc `clickTag` từ tham số URL của tệp (`?clickTag=…`), có URL dự phòng - script hỗ trợ `platform: "generic"`.
- Campaign Manager 360/ Studio, các nền tảng rich media có thư viện riêng (Enabler, exit events) - dùng mẫu của nền tảng đó.
- Toàn bộ banner là vùng bấm; bấm mở tab mới.

## Ảnh tĩnh và ảnh dự phòng
- Định dạng JPG/ PNG (GIF động nếu được), đúng điểm ảnh từng cỡ, thường <= 150 KB; sRGB.
- Ảnh dự phòng (backup) cho mỗi banner HTML5: cùng cỡ, là khung cuối.
- Màn hình nét: một số nền tảng nhận ảnh 2x (600x500 cho vị trí 300x250) - kiểm giới hạn dung lượng.

## Cỡ thông dụng
| Tên | Cỡ (px) | Ghi chú |
|---|---|---|
| Medium rectangle | 300x250 | phổ biến nhất, web + di động |
| Large rectangle | 336x280 | |
| Leaderboard | 728x90 | đầu trang máy tính |
| Half page | 300x600 | diện tích lớn, hiệu quả cao |
| Wide skyscraper | 160x600 | cột bên |
| Billboard | 970x250 | đầu trang, nổi bật |
| Large leaderboard | 970x90 | |
| Mobile banner | 320x50 | dải mỏng di động |
| Large mobile banner | 320x100 | |
| Square | 250x250, 200x200 | ít dùng |
- Trang báo/ mạng trong nước có cỡ riêng (ví dụ banner nền, banner giữa bài, cỡ theo cột) - xin bảng thông số của từng bên.

## Quảng cáo thích ứng (responsive display)
- Nộp tài sản rời: ảnh ngang 1,91:1 (khuyến nghị 1200x628), vuông 1:1 (1200x1200), logo 1:1 và 4:1, tiêu đề ngắn (~30 ký tự), tiêu đề dài (~90), mô tả (~90), tên doanh nghiệp.
- Ảnh: ít hoặc không chữ, chủ thể ở giữa (bị cắt tự động), không viền/ khung giả, không ghép lưới nhiều ảnh.
- Kiểm các bản xem trước tổ hợp - tiêu đề nào cũng phải đứng được với ảnh nào.

## Mạng xã hội (ảnh)
| Vị trí | Tỉ lệ | Cỡ khuyến nghị |
|---|---|---|
| Bảng tin | 1:1, 4:5 | 1080x1080, 1080x1350 |
| Story, reels, TikTok | 9:16 | 1080x1920 (vùng an toàn trên/ dưới) |
| Link/ ngang | 1,91:1 | 1200x628 |
- Video: xem `video-storyboard`, `motion-design` (thời lượng, phụ đề, 3 giây đầu).

## Quy trình nộp và lỗi hay bị từ chối
1. `build` -> `check` không LỖI.
2. Tải zip lên công cụ kiểm tra HTML5 của nền tảng (trình xác thực) -> sửa cảnh báo.
3. Xem trước, bấm thử: URL đúng, mở tab mới, UTM có mặt.
4. Nộp kèm ảnh dự phòng; ghi tên theo quy ước `chiendich_cỡ_bienthe`.
- Lỗi thường gặp: zip quá dung lượng; thiếu `ad.size`; URL cứng/ thiếu clickTag; tham chiếu tệp ngoài; thư mục lồng (index.html không ở gốc); hoạt ảnh quá 30 giây; nền trắng không viền; chữ mờ/ nhỏ; nội dung vi phạm chính sách (xem `policy-measurement.md`).
