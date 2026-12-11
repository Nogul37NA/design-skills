# Critique checklist - tự chấm trước khi giao

Cách dùng: duyệt từng nhóm, đánh dấu Đạt/Chưa/Không áp dụng. Mục [B] là bắt buộc: còn mục [B] chưa đạt thì chưa giao (hoặc nói rõ lý do và rủi ro). Điểm: mỗi nhóm 0-20; tổng /100. Dưới 70: làm lại phần yếu nhất. 70-85: sửa các mục chưa đạt. Trên 85: giao.

## A. Mục đích và nội dung (20)
- [B] Nhìn 3 giây có hiểu đây là gì, dành cho ai, làm gì tiếp theo?
- [B] Có một hành động/thông điệp chính duy nhất rõ ràng.
- Copy cụ thể, có lợi ích/con số thật; không sáo rỗng.
- Nội dung ưu tiên đúng thứ tự quan trọng, không chèn cho đầy.
- Dữ liệu, logo, testimonial là thật hoặc được đánh dấu placeholder rõ ràng.

## B. Phân cấp và bố cục (20)
- [B] Có điểm nhìn đầu tiên rõ; test nheo mắt vẫn thấy tiêu đề + CTA.
- Khoảng cách theo thang 8pt, nhóm gần nhau thuộc cùng một nhóm.
- Căn lề nhất quán; các cạnh thẳng hàng với lưới.
- Khoảng trắng đủ thở, nhịp section có biến thiên.
- Không mọi thứ căn giữa; không mọi khối cùng một công thức.

## C. Typography (20)
- [B] ≤ 2 họ font; có subset vietnamese; dấu hiển thị đúng ở chữ hoa và thường.
- Thang cỡ nhất quán; thân bài ≥ 16px (web); line-height 1.5-1.65.
- Độ dài dòng 45-75 ký tự; heading dùng balance; không dòng mồ côi.
- Weight có chủ đích (3-4 mức); tương phản giữa các cấp rõ.
- Số liệu căn thẳng (tabular nums) khi cần.

## D. Màu (20)
- [B] Chữ ≥ 4.5:1 (lớn/UI ≥ 3:1) trên mọi nền thực tế, kể cả hover/disabled/dark mode.
- Tỉ lệ 60-30-10; một màu nhấn chính; palette dựng từ brand.
- Chữ trên ảnh có scrim; không dựa vào màu làm tín hiệu duy nhất.
- Neutral có hơi sắc thương hiệu; gradient (nếu có) cùng họ và có lý do.
- Dark mode (nếu có) kiểm riêng, không đảo ngược.

## E. Chất lượng kỹ thuật và tiếp cận (20)
- [B] Responsive ở 360 / 768 / 1280 không vỡ, không cuộn ngang.
- [B] Focus nhìn thấy, tương tác bằng bàn phím, touch target ≥ 44px.
- Alt text cho ảnh có nghĩa; thẻ tiêu đề đúng cấp; `lang="vi"`.
- Ảnh tối ưu (WebP/AVIF, kích thước đúng, lazy-load dưới màn hình đầu); font preconnect + swap.
- Dùng tokens thay vì giá trị rời rạc; không có style thừa/ghi đè lộn xộn.
- `prefers-reduced-motion` được tôn trọng; hiệu ứng không che nội dung.

## Lỗi "trông như AI làm" - rà soát từng mục
1. Gradient tím-xanh/tím-hồng mặc định, mesh gradient, chữ gradient ở mọi tiêu đề.
2. Emoji thay icon, trong tiêu đề, bullet, nút.
3. Căn giữa mọi thứ; mọi section = tiêu đề giữa + lưới 3 thẻ bằng nhau.
4. Card-itis: mọi thứ nằm trong thẻ bo lớn + viền + bóng.
5. Bóng đổ dày, glow neon, glassmorphism không có lý do; viền sáng gradient quanh khối.
6. Quá nhiều bo tròn 24-32px, pill chip, badge "mới/AI-powered" vô nghĩa.
7. Font mặc định không chủ ý (Inter + tím) hoặc 3-4 font hỗn tạp.
8. Copy sáo rỗng: "Giải pháp toàn diện", "Nâng tầm trải nghiệm", "Cách mạng hoá", "Trong thế giới số hiện nay".
9. Số liệu, logo khách hàng, đánh giá bịa; ảnh stock chung chung; avatar giả.
10. Icon nhiều style khác nhau; icon trong vòng tròn tô màu cho từng điểm.
11. Lưới 3x2 tính năng đều tăm tắp không có nhấn mạnh; thiếu một khối "khác biệt".
12. Hiệu ứng nổi bật mọi nơi: float, pulse, parallax, hover-scale trên mọi phần tử.
13. Dùng tính từ trong UI thay vì thông tin ("Nhanh chóng. Mạnh mẽ. Đơn giản.").
14. Thiếu trạng thái thật: empty, loading, error, hover.
Mỗi lỗi tìm ra: thay bằng quyết định cụ thể (một màu nhấn, một font, bố cục bất đối xứng, con số thật, một ý tưởng đặc trưng).

## Cách critique có ích
1. Nhìn tổng thể 3 giây rồi ghi cảm giác đầu; so với 3 tính từ trong hướng nghệ thuật.
2. Chạy từng nhóm A-E; ghi bằng chứng (ảnh chụp, giá trị contrast) cho mục [B].
3. Ưu tiên sửa: (1) làm sai chức năng/đọc không được, (2) phân cấp, (3) nhất quán, (4) tinh tế.
4. Sửa xong chấm lại; ghi điểm trước/sau.
5. Báo cáo cho người dùng ngắn: điểm, 3 điểm mạnh, 1-3 điểm còn mở, giả định đã dùng.

## Mẫu ghi điểm
```
Tổng: 82/100  (A 17 | B 16 | C 17 | D 16 | E 16)
Mạnh: phân cấp rõ, palette gọn, font hỗ trợ tiếng Việt tốt.
Còn mở: ảnh hero là placeholder; contrast nút phụ 4.2:1 cần đổi sang #1E40AF.
Giả định: màu thương hiệu #1D4ED8, chưa có logo vector.
```
