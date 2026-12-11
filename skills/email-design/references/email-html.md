# Kỹ thuật HTML email

## Vì sao khác web
- Không có trình duyệt chung: Gmail (web/ app, gỡ nhiều CSS, cắt HTML > 102 KB), Outlook Windows bản cài đặt (dựng bằng Word: không hỗ trợ margin trên nhiều thẻ, max-width, ảnh nền CSS, bo góc), Outlook mới/ web, Apple Mail/ iOS (hỗ trợ tốt nhất), Yahoo, Samsung Mail, ứng dụng mail trên Android.
- Không JavaScript, không form đáng tin, không video nhúng, không SVG (Gmail/ Outlook), CSS ngoài (`<link>` stylesheet) bị bỏ; `<style>` trong `<head>` được nhiều nơi hỗ trợ nhưng không phải tất cả -> **CSS inline** cho mọi thứ quan trọng, `<style>` chỉ cho responsive và chế độ tối.
- Kiểm hỗ trợ từng thuộc tính tại các trang tra cứu hỗ trợ CSS cho email (ví dụ caniemail).

## Khung chuẩn
- `<!DOCTYPE html>`, `<html lang="vi">`, `meta charset utf-8`, `viewport`, `x-apple-disable-message-reformatting`, `color-scheme`, `<title>` = tiêu đề.
- Preheader: `div` ẩn đầu `<body>` + đệm ký tự vô hình (`&#847;&zwnj;&nbsp;`) để hộp thư không kéo chữ phía sau vào.
- Bảng ngoài 100% (màu nền) -> bảng trong 600 px (`width="600"` + `style="width:100%;max-width:600px"`), Outlook bọc bằng bảng điều kiện `<!--[if mso]>`.
- Mọi bảng dàn trang: `role="presentation" cellspacing="0" cellpadding="0" border="0"`.
- Khoảng cách bằng `padding` trên `<td>` (không margin); dòng trống bằng `<td>` có chiều cao + `font-size:0;line-height:0`.

## Cột co giãn (hybrid)
- Mỗi cột là `div` `display:inline-block; width:100%; max-width:Npx` -> tự xuống dòng khi khung hẹp, kể cả nơi không hỗ trợ media query (Gmail app với tài khoản không phải Google).
- Outlook không hiểu max-width -> **ghost table**: `<!--[if mso]><table><tr><td width="N"><![endif]-->` quanh các cột.
- `font-size:0` ở ô chứa cột để bỏ khoảng trắng giữa inline-block; đặt lại cỡ chữ trong cột.
- Media query `@media (max-width:620px)` để chỉnh lề, cỡ tiêu đề, ảnh toàn khung.

## Nút chống vỡ
- `<table><tr><td bgcolor="…" style="border-radius;mso-padding-alt">` + `<a style="display:inline-block;padding:14px 28px">` - vùng bấm là cả nút trên hầu hết trình đọc, Outlook hiện nền nhờ `bgcolor` + `mso-padding-alt`.
- Không dùng ảnh làm nút. Muốn nút bo góc trên Outlook Windows cần VML `<v:roundrect>` (tuỳ chọn).

## Ảnh
- Luôn `width` (số, không px) + `style="display:block;width:100%;max-width:…;height:auto;border:0"`; `height` khi cần giữ chỗ khung lúc tắt ảnh.
- Host trên https (CDN/ dịch vụ gửi), đường dẫn tuyệt đối; không nhúng base64; tên tệp không dấu, không khoảng trắng.
- Ảnh nền: cần màu nền dự phòng; Outlook cần VML `v:rect` + `v:fill`.
- GIF động: Outlook Windows chỉ hiện khung đầu.

## Phông
- `<link>` Google Fonts trong `<!--[if !mso]><!-->` (Outlook Windows có thể đổi phông lạ thành Times New Roman nếu không chặn).
- Chuỗi phông: `"Be Vietnam Pro", Arial, Helvetica, sans-serif`. Tên phông có khoảng trắng phải để trong nháy **khác loại** với nháy của thuộc tính `style` (lỗi kinh điển làm hỏng cả thuộc tính - `check` bắt được).
- Kiểm tiếng Việt: dấu trên phông dự phòng Arial/ Helvetica/ Georgia ổn; tránh phông dự phòng hệ thống thiếu dấu.

## Dung lượng
- Gmail cắt HTML > ~102 KB ("[Thư đã bị cắt bớt]") - mất chân trang, link hủy đăng ký, có thể mất pixel đo mở. Dịch vụ gửi thêm mã theo dõi và viết lại link (làm dài thêm) -> giữ HTML < 80-90 KB.
- Rút gọn: bỏ chú thích, gộp style lặp, ít khối lồng, không copy HTML từ trình soạn thảo kéo thả rồi chỉnh tay chồng chéo.

## Chế độ tối
- `<meta name="color-scheme" content="light dark">` + `@media (prefers-color-scheme: dark)` với lớp `.dm-*` (`!important`) - Apple Mail, iOS, một số Outlook.
- Outlook.com/ app: thuộc tính `[data-ogsc]` (chữ) và `[data-ogsb]` (nền).
- Gmail app: tự đảo màu, không đọc CSS tối - chỉ kiểm thử và chọn màu bền (logo trên nền cố định, tránh chữ trong ảnh).

## Biến của dịch vụ gửi
- Cú pháp khác nhau: `{{first_name}}` (nhiều dịch vụ, Handlebars/ Liquid), `*|FNAME|*` (Mailchimp), `{{ contact.FIRSTNAME }}` (Brevo)… - dùng đúng cú pháp của dịch vụ thật, thêm giá trị mặc định theo cách của dịch vụ đó.
- Link hủy đăng ký thường là biến do dịch vụ tạo (`{{unsubscribe_url}}`, `*|UNSUB|*`) - không tự làm link giả.
- `sample` trong spec chỉ dùng cho bản xem thử.

## Bản chữ thuần
- Gửi kèm (multipart/alternative): một số người dùng/ thiết bị đọc bản này, bộ lọc spam cũng xem; `mailkit.py build` tạo `email.txt`.
- Link viết đầy đủ URL, tiêu đề phân cách bằng dòng trống/ chữ hoa, không dòng quá dài.

## UTM và theo dõi
- `utm_source=newsletter&utm_medium=email&utm_campaign=…` (+ `utm_content` cho từng nút nếu cần so sánh); thống nhất cách đặt tên.
- Không gắn UTM vào link hủy đăng ký, link tới dịch vụ bên thứ ba không phải của mình nếu không cần.
- Tỉ lệ mở bị thổi phồng do Apple Mail Privacy Protection tải trước ảnh - dùng bấm và chuyển đổi làm thước đo chính.

## Gửi thử
- Danh sách thử: Gmail (web Chrome, app iOS + Android), Outlook Windows (bản cài đặt), Outlook web/ mới, Apple Mail (iPhone + Mac), Yahoo; nếu khách hàng doanh nghiệp: Outlook là ưu tiên.
- Mỗi lần thử: sáng/ tối, tắt ảnh, phóng to chữ, bấm từng link, kiểm biến trống, tiêu đề + preheader hiển thị trong danh sách thư.
- Dịch vụ xem trước nhiều trình đọc mail (trả phí) giúp chụp hàng chục trình đọc cùng lúc - vẫn nên mở thật trên điện thoại.
