# Nền tảng, truy cập, đặc thù Việt Nam

## Nền tảng
| | iOS | Android (Material) | Web |
|---|---|---|---|
| Vùng chạm tối thiểu | 44×44 pt | 48×48 dp | 44 px (mobile), 24 px (desktop, WCAG 2.2) |
| Điều hướng chính | Thanh tab dưới (<= 5) | Thanh điều hướng dưới (3-5), rail/ ngăn kéo cho lớn | Thanh trên/ thanh bên |
| Quay lại | Nút trái trên + vuốt cạnh trái | Cử chỉ/ nút hệ thống | Nút trình duyệt, đường dẫn |
| Hộp thoại/ sheet | Sheet kéo từ dưới, action sheet | Bottom sheet, dialog | Modal có Esc và bẫy focus |
| Chữ | San Francisco, Dynamic Type | Roboto/ Noto, sp theo cài đặt | font web, rem |
| Biểu tượng/ nút | SF Symbols, nút phẳng | Material Symbols, nút filled/ tonal | bộ nhất quán |
- **Theo quy ước nền tảng** cho điều hướng, cử chỉ, hộp thoại, chọn ngày/ giờ; người dùng đã quen.
- App chạy cả hai hệ: giữ **một ngôn ngữ thương hiệu** (màu, chữ, bo góc), **hành vi theo nền tảng** (back, sheet).
- **PWA/ web mobile**: thanh trình duyệt co giãn: dùng `100dvh`, không `100vh`; `viewport-fit=cover`; `env(safe-area-inset-*)`.
- Hướng dẫn chính thức thay đổi theo phiên bản: kiểm Apple Human Interface Guidelines, Material Design, WCAG hiện hành thay vì tin con số cố định trong skill này khi cần chính xác tuyệt đối.

## Truy cập (WCAG 2.2 AA là mục tiêu)
**Nhìn thấy**
- Tương phản chữ >= 4,5:1 (chữ lớn >= 24 px hoặc 18,66 px đậm: 3:1); thành phần giao diện (viền ô, biểu tượng quan trọng, focus) >= 3:1.
- Không truyền ý bằng màu một mình; hỗ trợ **phóng chữ 200%** và **reflow** ở 320 px không cuộn ngang.
- Chữ >= 16 px thân; khoảng cách dòng >= 1,4; khoảng cách đoạn >= 1,5× cỡ chữ.
- Hỗ trợ **dark mode**, **tăng tương phản**, **giảm chuyển động** (`prefers-reduced-motion`).
**Thao tác**
- Mọi thứ dùng được bằng **bàn phím**; thứ tự focus hợp lý; **vòng focus nhìn thấy** (không `outline:none` trơ).
- Vùng chạm đủ lớn, khoảng cách >= 8 px; có cách thay thế cho cử chỉ phức tạp (vuốt, kéo, nhấn giữ).
- Không đặt giới hạn thời gian ngắn (OTP có gửi lại, phiên có cảnh báo).
- Không nhấp nháy > 3 lần/ giây.
**Hiểu được và truyền đạt**
- `lang="vi"`; một `<h1>` mỗi trang, heading theo thứ tự; vùng (landmark): header, nav, main.
- Nút/ liên kết có **tên** (`aria-label` cho nút biểu tượng); ảnh có `alt` (trang trí: `alt=""`).
- Ô nhập có **nhãn liên kết** (`<label for>`), lỗi gắn bằng `aria-describedby`, `aria-invalid`; thông báo động qua `role="status"/ aria-live`.
- Công tắc/ tab/ hộp thoại: dùng vai trò và trạng thái đúng (`role="switch" aria-checked`, `aria-modal`).
- Không xoá nội dung nhập khi lỗi; cho xem lại mật khẩu; cho phép dán.
**Kiểm**
- Chạy `uikit.py audit` (bắt một phần); sau đó **tự thử**: chỉ bàn phím (Tab, Enter, Esc), trình đọc màn hình (NVDA/ VoiceOver/ TalkBack) đọc đúng tên, phóng 200%, dark mode, tắt ảnh.
- Kiểm tự động chỉ bắt khoảng 30-40% vấn đề truy cập; ghi rõ phần chưa thử thủ công.

## Đặc thù Việt Nam
**Chữ và nhập liệu**
- Font đủ dấu tiếng Việt (186 ký tự); line-height >= 1,15 cho tiêu đề dấu chồng; xem `typography-lettering`.
- Bàn phím gõ Telex/ VNI: ô nhập **không** chặn/ làm lỗi khi người dùng đang gõ dấu (không xử lý sự kiện từng phím làm mất dấu; cẩn thận với `maxlength` và kiểm khi `compositionstart`).
- Lưu NFC; tìm kiếm **bỏ dấu có kiểm soát** (tìm "tra sen" ra "Trà sen") nhưng ưu tiên khớp có dấu.
- Sắp xếp theo `localeCompare('vi')`.
**Dữ liệu định dạng**
- **Tiền**: `1.250.000đ` (không số lẻ), đơn vị "đ"/ "₫" sau số; ô nhập tự thêm dấu chấm, bàn phím số.
- **Ngày**: `20/12/2026` (ngày/ tháng/ năm); tuần bắt đầu từ thứ Hai; lịch âm khi hợp ngữ cảnh (lễ, Tết) là tuỳ chọn.
- **Giờ**: 24 giờ (`18:00`), cho "18 giờ" trong văn bản trang trọng.
- **Số điện thoại**: 10 số bắt đầu bằng 0 (hoặc +84, bỏ 0 đầu); hiển thị nhóm `0900 000 000`; nhận dán cả `+84 900 000 000`; kiểm đầu số chỉ khi chắc, không chặn người dùng nhầm đầu số hợp lệ mới.
- **Họ tên**: một ô "Họ và tên" thường tốt hơn tách họ/ tên; cho tên dài; không giả định thứ tự.
- **Địa chỉ**: số nhà + đường, **phường/xã, quận/huyện, tỉnh/thành**; đơn vị hành chính thay đổi theo thời gian (sáp nhập, đổi tên): dùng danh mục cập nhật từ nguồn chính thức/ dịch vụ bản đồ, cho nhập tay dự phòng; gợi ý khi gõ.
- **CCCD/ CMND, mã số thuế, tài khoản**: chỉ hỏi khi pháp lý/ nghiệp vụ bắt buộc; mặt nạ khi hiển thị; giải thích mục đích lưu.
**Hành vi và hạ tầng**
- Phần lớn dùng **điện thoại Android tầm trung**, mạng 4G/ Wi-Fi không ổn định: ảnh nhẹ (WebP/ AVIF), khung xương, tải dần, chế độ ngoại tuyến cho việc chính, kích thước app nhỏ.
- **OTP qua SMS/ Zalo**: tự điền, gửi lại sau 30-60 s, hướng dẫn khi không nhận được.
- **Thanh toán quen thuộc**: COD, chuyển khoản/ VietQR, ví điện tử, thẻ nội địa/ quốc tế; hiện rõ phí, trạng thái, biên lai; không dùng logo thương hiệu thanh toán nếu chưa có phép/ chưa kiểm hướng dẫn nhận diện của họ.
- **Zalo/ Facebook** là kênh liên hệ chính: cho chia sẻ, mở trò chuyện hỗ trợ.
- **Mini-app/ nhúng** (Zalo Mini App, v.v.): theo giới hạn và hướng dẫn của nền tảng đó.
- Xin **vị trí/ thông báo/ danh bạ** đúng lúc kèm lý do; chỉ khi cần.
**Văn phong**
- Xưng hô thân thiện, rõ ("bạn"); tránh Hán Việt khó hiểu và tránh pha tiếng Anh tuỳ tiện; dùng **một** từ cho một khái niệm.
- Trang trọng cho tài chính/ y tế/ hành chính; thân mật cho tiêu dùng trẻ; nhất quán toàn app.
**Pháp lý và quyền riêng tư (không phải tư vấn pháp lý)**
- Thu thập dữ liệu cá nhân cần **đồng ý rõ ràng, mục đích cụ thể**, chính sách quyền riêng tư dễ đọc; cho xem/ xoá dữ liệu.
- Thanh toán, y tế, tài chính, trẻ em, quảng cáo có quy định riêng: **người dùng/ bộ phận pháp lý xác nhận**; không bịa nội dung pháp lý, mã giấy phép, chứng nhận.
- Không dark pattern: huỷ đăng ký dễ như đăng ký, mặc định không đồng ý nhận quảng cáo.

## Kiểm thử và chất lượng
- **Thiết bị thật**: một Android tầm trung, một iPhone, một máy nhỏ (360 px); mạng chậm (giả lập 3G).
- **Kịch bản**: dữ liệu rỗng, rất dài, lỗi mạng giữa chừng, quyền bị từ chối, xoay màn, phóng chữ, dark mode.
- **Hiệu năng**: thời gian tới tương tác < 3 s trên mạng 4G; cuộn 60 fps; ảnh nén.
- **Phân tích**: định nghĩa trước sự kiện đo (bắt đầu, xong, bỏ giữa chừng) để biết chỗ rơi rụng.
- **Chất lượng đầu ra**: so thiết kế với bản dựng bằng token và `audit`; kiểm từng trạng thái, không chỉ màn đẹp.
- Ghi rõ: skill này sinh prototype và đặc tả, **không thay** nghiên cứu người dùng, kiểm thử trên thiết bị thật, hay thẩm định pháp lý.

## Lỗi hay gặp
1. Màn đẹp ở trạng thái đầy, bỏ quên trống/ tải/ lỗi.
2. Nhiều nút chính cạnh tranh trên cùng một màn.
3. Placeholder thay nhãn, biến mất khi gõ.
4. Vùng chạm nhỏ, hai nút sát nhau.
5. Màu xám nhạt cho chữ phụ (< 4,5:1).
6. `outline:none` bỏ focus.
7. Bàn phím chữ cho ô số điện thoại/ số tiền.
8. Lỗi chung chung ("Đã có lỗi xảy ra"); xoá dữ liệu đã nhập khi lỗi.
9. Bắt đăng ký trước khi cho thấy giá trị.
10. Toàn bộ thao tác ẩn sau cử chỉ vuốt/ nhấn giữ.
11. Dark mode chỉ đảo màu, tương phản hỏng.
12. Dữ liệu mẫu hoàn hảo, không có tên dài/ số lớn/ rỗng.
13. Trộn từ "Checkout/ Thanh toán/ Mua hàng" cho cùng một việc.
14. Không kiểm trên máy thật và mạng chậm.
