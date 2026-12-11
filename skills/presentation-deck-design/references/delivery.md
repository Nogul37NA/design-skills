# Trình bày, tài liệu phát và xuất file

## Chuẩn bị trình bày
- **Chạy thử với đồng hồ**, ít nhất hai lần to tiếng; ghi lại slide nào quá lâu/ quá nhanh. Mục tiêu: xong sớm 10% để còn chỗ cho hỏi đáp.
- **Biết 3 slide đầu thuộc lòng**: sự tự tin lúc mở quyết định không khí.
- **Đừng đọc slide.** Nói điều không có trên slide; slide là điểm neo.
- **Một ý, một nhịp**: sang slide, dừng nửa giây, rồi nói; để người nghe đọc tiêu đề.
- **Chuẩn bị câu hỏi khó**: liệt kê 5 câu hỏi dễ gặp nhất và đáp án; slide phụ lục cho số liệu chi tiết.
- **Kế hoạch B**: file PDF trên USB/ điện thoại/ đám mây; không dựa vào mạng; font nhúng (PDF) hoặc dùng HTML tự đóng gói (thư mục `deck/` có `fonts/`).

## Phòng họp và hội trường
- Kiểm **độ phân giải/ tỉ lệ** máy chiếu (16:9 hay 4:3), **độ sáng phòng**, màn hình phụ (chế độ người trình bày).
- Đứng cạnh màn hình, không che; nhìn người nghe nhiều hơn màn hình.
- Con trỏ laser/ bút chỉ: dùng vừa phải; thà một slide ít ý hơn là chỉ nhiều.
- **Hội trường lớn**: chữ >= 40 px, tương phản mạnh, ít chi tiết nhỏ.

## Họp trực tuyến
- **Chia sẻ cửa sổ/ tab trình chiếu**, không chia sẻ cả màn hình có thông báo.
- Chữ to hơn nữa (người xem dùng màn hình nhỏ/ điện thoại); tránh bảng dày.
- Dừng nhiều hơn để hỏi: cứ 3-5 slide kiểm tra "mọi người theo kịp chưa?".
- Gửi **PDF trước/ sau** buổi họp; không gửi file gốc nếu có dữ liệu nhạy cảm.
- Tắt thông báo, đóng ứng dụng; kiểm âm thanh, micro, đèn.

## Tài liệu phát (handout) tách khỏi slide
- Slide **không** chứa mọi chi tiết; người cần đọc thì nhận **tài liệu riêng** (1-3 trang hoặc một deck chi tiết/ phụ lục).
- Nội dung handout: tóm tắt, số liệu đầy đủ + nguồn, phương pháp, liên hệ.
- Có thể tạo từ cùng outline: bản **đọc** (nhiều chữ hơn, tiêu đề tự đủ nghĩa) và bản **trình bày** (ít chữ).
- PDF slide + `notes` chưa phải tài liệu phát tốt; viết lại thành văn bản mạch lạc.

## Xuất file
| Nhu cầu | Cách |
|---|---|
| Gửi đọc, in, lưu trữ | `deck.py export deck/index.html --pdf` (PDF vector 1920×1080, font nhúng, chữ chọn/ tìm được) |
| Chèn vào tài liệu/ mạng xã hội | `--png` (1920×1080 mỗi slide) |
| Trình chiếu | mở `deck/index.html`, ←→, F, N (ghi chú); cần cả thư mục `fonts/` và `assets/` |
| File PowerPoint chỉnh sửa được | dùng skill `pptx` dựng lại theo cùng outline/ theme |
| In nhiều slide/ trang | in PDF "nhiều trang trên một tờ" từ trình xem PDF (2-6 slide/ trang) |
- `export` báo **TRÀN** nếu nội dung sát/ vượt lề dưới hay bị cắt: sửa nội dung rồi xuất lại.
- Kiểm PDF ở 100%: chữ có dấu đủ, ảnh không méo, màu giống trên màn hình.
- Kích thước tệp: PDF nặng do ảnh lớn -> nén ảnh (JPG chất lượng 80-85, <= 2000 px).

## In ấn
- Slide nền tối tốn mực và nhìn tối khi in: tạo **bản in nền sáng** (đổi `"theme"`) khi cần in nhiều.
- In handout: A4 ngang 2-4 slide/ trang, chữ vẫn đọc được >= 8 pt; tài liệu in thiết kế lại thay vì thu nhỏ slide.
- In chuyên nghiệp (hội nghị, brochure): xem `print-production`.

## Truy cập và an toàn
- Độ tương phản, chữ to, mô tả ảnh (thêm lời nói hoặc ghi chú); không dùng chỉ màu để truyền ý.
- Dữ liệu nhạy cảm: xoá thông tin cá nhân/ khách hàng khi chưa được phép; kiểm metadata PDF.
- Bản quyền: ảnh, font, nhạc, logo có quyền dùng; ghi nguồn dữ liệu.
- Lời hứa pháp lý/ tài chính trong deck (dự báo, điều khoản, cam kết lợi nhuận): do người dùng và chuyên gia xác nhận; skill không thay tư vấn pháp lý/ tài chính, không bịa số liệu.

## Sau buổi
- Gửi **tóm tắt hành động** trong 24 giờ: quyết định, ai làm gì, hạn.
- Ghi lại câu hỏi người nghe hỏi; sửa deck cho lần sau (câu nào lặp lại thì thêm vào deck).
- Lưu outline JSON + deck HTML: sửa lại nhanh cho nhóm người nghe khác.
