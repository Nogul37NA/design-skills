# Thiết kế email

## Loại email
| Loại | Mục tiêu | Lưu ý thiết kế |
|---|---|---|
| Chào mừng (sau đăng ký) | giới thiệu, đặt kỳ vọng, hành động đầu tiên | gửi ngay; nói sẽ gửi gì, bao lâu một lần; ưu đãi chào mừng nếu đã hứa |
| Newsletter/ bản tin | giữ quan hệ, đưa người đọc về nội dung | 3-5 mục, mục chính lớn; nhịp đều; tóm tắt ngắn + link đọc tiếp |
| Khuyến mãi/ chiến dịch | bán | ưu đãi rõ (bao nhiêu, đến khi nào, điều kiện), một nút chính, hình sản phẩm thật |
| Giỏ hàng bỏ dở, nhắc lại | quay lại hoàn tất | ảnh và tên đúng sản phẩm đã chọn, nút về thẳng giỏ; không ép bằng giảm giá mỗi lần |
| Giao dịch (xác nhận đơn, vận chuyển, hoá đơn, đặt lại mật khẩu, OTP) | thông tin chính xác | nội dung giao dịch lên đầu, ít quảng cáo; gửi tức thì; không cần đồng ý tiếp thị nhưng phải đúng |
| Thư mời sự kiện | đăng ký/ tham dự | ai - gì - khi nào - ở đâu ngay đầu, nút đăng ký, thêm vào lịch, bản đồ (xem `event-invitation-design`) |
| Bản tin nội bộ | cập nhật nhân viên | tiêu đề mục rõ, ngắn, dễ quét; liên hệ người phụ trách |
| Khảo sát/ đánh giá | phản hồi | một câu hỏi ngay trong email (điểm 1-5 là các link) giúp tăng phản hồi |

## Tiêu đề, preheader, người gửi
- **Tên người gửi**: thương hiệu hoặc "Tên người · Thương hiệu"; nhất quán giữa các lần gửi.
- **Tiêu đề**: cụ thể lợi ích/ thông tin ("Trà Tết đã về - hộp quà Sen Hồ Tây"), phần quan trọng trong 35-45 ký tự đầu; trung thực với nội dung (không "Re:", "Fwd:" giả, không giật tít).
- Tránh: VIẾT HOA cả câu, "!!!", từ ngữ ép buộc kiểu "KHẨN", quá nhiều biểu tượng cảm xúc; dùng 0-1 biểu tượng nếu hợp giọng thương hiệu.
- **Preheader** 40-110 ký tự: bổ sung tiêu đề (ưu đãi, hạn, chi tiết) - nếu không đặt, hộp thư lấy chữ đầu email ("Xem trên trình duyệt…").
- Cá nhân hoá tên trong tiêu đề: chỉ khi dữ liệu sạch; luôn có giá trị mặc định ("bạn").
- Thử A/B tiêu đề với mẫu đủ lớn; chỉ thay một biến mỗi lần.

## Cấu trúc nội dung
1. Đầu: logo (nhỏ, link về trang chủ), tuỳ chọn "Xem trên trình duyệt".
2. **Màn hình đầu**: tiêu đề lớn nói điều chính + 1-2 câu + nút chính (ảnh hero hỗ trợ, không thay chữ).
3. Thân: nội dung hỗ trợ theo thứ tự quan trọng (sản phẩm, lợi ích, chi tiết ưu đãi, bằng chứng).
4. Nút lặp lại (email dài).
5. Chân: thông tin doanh nghiệp, lý do nhận email, hủy đăng ký, tuỳ chọn nhận tin, liên hệ, mạng xã hội.
- Người đọc lướt: tiêu đề phụ, đoạn 2-3 câu, danh sách, số cụ thể; mỗi khối một ý.
- Ưu đãi ghi đủ điều kiện (mức giảm tối đa, hạn, sản phẩm áp dụng) ngay trong email - không giấu ở trang khác.

## Bố cục
- Khung **600 px** (550-640), một cột là mặc định; hai cột cho thẻ sản phẩm, xếp chồng trên điện thoại; ba cột chỉ cho biểu tượng/ link nhỏ.
- Lề trong 24-40 px máy tính, 16-20 px điện thoại; khoảng cách khối 24-40 px.
- Canh trái cho đoạn văn; canh giữa chỉ cho tiêu đề ngắn, nút, chân trang.
- Nhịp nền: có thể xen khối nền màu nhạt để chia phần, nhưng đừng biến email thành trang web dài.

## Chữ
- Thân 16-18 px, giãn dòng 1,5-1,6; tiêu đề 24-32 px; chân trang >= 13 px.
- Phông: phông web (Google Fonts) chỉ hiện trên Apple Mail, iOS, một số Android/ Thunderbird; Gmail và Outlook dùng phông dự phòng - chọn chuỗi dự phòng gần dáng (Arial/ Helvetica cho sans, Georgia cho serif) và kiểm tiếng Việt đủ dấu trên phông dự phòng.
- Không đặt chữ quan trọng trong ảnh; nếu banner có chữ, nhắc lại bằng chữ thật hoặc đưa vào alt.

## Màu
- Theo thương hiệu, tương phản chữ/ nền >= 4,5:1 (`accessibility-localization` kiểm), nút >= 3:1 so với nền xung quanh.
- Link trong đoạn: gạch chân + màu.
- Đặt cả màu cho **chế độ tối** (`brand.dark`): nền không đen tuyệt đối, chữ không trắng tinh, màu nhấn sáng hơn.

## Nút (CTA)
- Động từ + đối tượng: "Xem bộ quà Tết", "Hoàn tất đơn hàng" - không "Bấm vào đây".
- Cao >= 44 px, chữ 16 px đậm, bo góc nhẹ; một màu chính cho mọi nút chính.
- Nút dựng bằng HTML (không phải ảnh) để hiện cả khi tắt ảnh; trên điện thoại có thể rộng toàn khung.

## Ảnh
- Bề rộng thiết kế 600 px (hero) - xuất ảnh 2 lần (1.200 px) cho màn hình nét, đặt `width="600"`; sản phẩm vuông 2 lần kích thước hiển thị.
- JPG cho ảnh chụp/ minh hoạ nhiều màu (chất lượng 70-82), PNG cho logo/ nền trong suốt; GIF động nhẹ (< 1 MB, khung đầu đủ nghĩa vì Outlook chỉ hiện khung đầu).
- Không SVG, không ảnh nền làm phần chính (Outlook không hiện), không chữ nhỏ trong ảnh.
- Alt: mô tả điều người đọc cần ("Hộp quà xanh rêu, nắp in hoa sen"); ảnh trang trí `alt=""`; alt của logo là tên thương hiệu.
- Bố cục phải còn hiểu được khi **tắt ảnh** (Outlook mặc định, nhiều doanh nghiệp chặn ảnh).

## Chế độ tối
- Ba kiểu trình đọc mail: không đổi màu; đổi một phần (chỉ nền sáng -> tối); đảo toàn bộ (Gmail app iOS/ Outlook app) - không kiểm soát hoàn toàn được.
- Logo, biểu tượng PNG trong suốt màu tối: đặt trên dải nền sáng cố định (khối `header` có `bg`), hoặc thêm viền sáng mảnh quanh hình.
- Tránh ảnh có nền trắng cắt vuông trên nền email màu - trên nền tối thành khối trắng; dùng nền ảnh trùng màu khối hoặc bo góc có chủ ý.
- Kiểm ảnh xem thử `dark` + gửi thử Gmail app.

## Tiếp cận
- `lang` đúng, bảng dàn trang có `role="presentation"`, tiêu đề dùng thẻ h1-h3 theo thứ tự, alt ảnh, chữ link rõ, không chỉ dùng màu.
- Chữ có thể phóng to (không cố định chiều cao khối chữ), canh trái đoạn dài, câu ngắn.
- Email song ngữ: tách hai khối với `lang` riêng hoặc gửi hai phiên bản theo ngôn ngữ người nhận (tốt hơn).

## Cá nhân hoá và nội dung động
- Tên, sản phẩm đã xem/ mua, khu vực, ngày - chỉ khi dữ liệu đúng; dữ liệu sai còn tệ hơn không cá nhân hoá.
- Mọi biến cần giá trị mặc định và thử với dữ liệu trống, tên rất dài, ký tự đặc biệt.
- Khối hiển thị theo điều kiện (phân khúc) do dịch vụ gửi xử lý - ghi rõ logic trong ghi chú bàn giao.
