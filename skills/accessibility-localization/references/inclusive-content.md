# Nội dung dễ hiểu và bao trùm

## Viết rõ (ngôn ngữ dễ hiểu)
- Điều quan trọng nhất trước; một đoạn một ý; tiêu đề nói nội dung ("Đổi trả trong 7 ngày", không phải "Thông tin").
- Câu ngắn: tiếng Việt đếm theo **tiếng** (âm tiết) - đại chúng dễ đọc khoảng 15-25 tiếng/ câu; quá 40 tiếng nên tách (`py scripts/a11y.py text`).
- Từ quen thuộc thay từ Hán Việt/ thuật ngữ khi có thể ("hết hạn" thay "quá thời hiệu"); giải thích viết tắt lần đầu: "Ban quản lý (BQL)".
- Câu chủ động, nói người đọc làm gì: "Nhập số điện thoại để nhận mã" thay "Số điện thoại cần được nhập".
- Danh sách có số cho các bước; tránh phủ định kép.
- Số liệu kèm so sánh dễ hình dung; đơn vị rõ.
- Thử với người đọc mục tiêu: họ có làm được việc sau khi đọc không?

## Alt ảnh
| Loại ảnh | Alt |
|---|---|
| Trang trí (hoa văn, ảnh nền không thông tin) | `alt=""` (trình đọc bỏ qua) |
| Ảnh có thông tin | điều người nhìn cần biết trong ngữ cảnh, 1-2 câu |
| Ảnh là link/ nút | đích đến/ hành động ("Giỏ hàng, 3 sản phẩm") |
| Ảnh có chữ | nội dung chữ đó |
| Biểu đồ, sơ đồ | kết luận chính + số liệu chính; chi tiết ở bảng/ mô tả dài bên cạnh |
| Ảnh sản phẩm TMĐT | màu, chất liệu, chi tiết phân biệt ("Áo phông trắng, họa tiết sen xanh rêu toàn thân, cổ tròn") |
- Không bắt đầu bằng "Hình ảnh…", "Ảnh của…" - trình đọc đã báo là ảnh.
- Không nhồi từ khoá SEO; không lặp lại chú thích ngay bên cạnh.
- Ảnh người: mô tả điều liên quan ngữ cảnh, tránh suy đoán chủng tộc/ tuổi/ giới khi không cần.

## Chữ liên kết và nút
- Nói đích đến hoặc hành động: "Xem chính sách đổi trả", "Tải báo cáo (PDF, 2,4 MB)".
- Tránh "Bấm vào đây", "Tại đây", "Xem thêm" lặp lại - người dùng trình đọc thường nghe danh sách link tách rời.
- Link mở tab mới/ tải tệp: báo trước.
- Nút dạng động từ + đối tượng: "Lưu địa chỉ", "Gửi yêu cầu đổi trả".

## Thông báo lỗi và trạng thái
- Nói chuyện gì xảy ra + cách sửa, giọng bình tĩnh, không đổ lỗi: "Số điện thoại gồm 10 chữ số, bắt đầu bằng 0. Bạn vừa nhập 9 chữ số."
- Không chỉ "Lỗi!", "Không hợp lệ", mã lỗi kỹ thuật.
- Thông báo thành công nói bước tiếp theo: "Đã gửi yêu cầu. Chúng tôi sẽ gọi lại trong 1 ngày làm việc."
- Trạng thái trống: giải thích và gợi ý hành động.

## Người lớn tuổi và người ít dùng công nghệ
- Chữ lớn hơn (18 px+ cho nội dung chính), tương phản cao, nút to, ít bước.
- Nhãn chữ kèm biểu tượng; tránh cử chỉ ẩn (vuốt, nhấn giữ) là cách duy nhất.
- Không giới hạn thời gian gắt (OTP cho đủ thời gian, có gửi lại); xác nhận trước thao tác quan trọng; dễ quay lại.
- Có kênh hỗ trợ người thật (số điện thoại, Zalo) dễ thấy.

## Đa dạng và tôn trọng
- Hình ảnh và ví dụ đa dạng (vùng miền, tuổi, giới, người khuyết tật trong vai trò bình thường, không chỉ "được giúp đỡ").
- Ngôn ngữ về người khuyết tật: đặt con người trước ("người khiếm thị", "người dùng xe lăn"), tránh từ mang tính thương hại hoặc kỳ thị.
- Form giới tính: chỉ hỏi khi cần, có lựa chọn "Khác"/ "Không muốn trả lời"; xưng hô trung tính khi chưa biết.
- Ví dụ tên, địa chỉ, số tiền trong thiết kế mẫu: dùng dữ liệu giả rõ ràng, tránh trông như dữ liệu thật của người khác.

## Phụ đề và bản ghi lời
- Phụ đề khớp lời, có tên người nói khi không rõ, ghi âm thanh quan trọng trong ngoặc vuông; 1-2 dòng, <= 42 ký tự/ dòng, 1-7 giây mỗi khung.
- Tiếng Việt: đủ dấu, chuẩn NFC, phông hiển thị dấu rõ trên nền video (viền/ nền mờ).
- Bản ghi lời (transcript) cho podcast, video dài; mô tả hình ảnh quan trọng không được nói ra.
- Video ngắn mạng xã hội: phụ đề in sẵn (nhiều người xem tắt tiếng) + phụ đề đóng khi nền tảng hỗ trợ.
