---
name: email-design
description: "Email HTML: newsletter, khuyến mãi, chào mừng, giỏ hàng bỏ dở, email giao dịch, thư mời; tiêu đề và preheader, bố cục 600 px, nút chống vỡ, chế độ tối, chạy đúng trên Outlook/ Gmail, bản chữ thuần, UTM, hủy đăng ký. Luôn dùng khi làm email marketing, newsletter, mẫu email."
---

# Email Design

Email là kênh **người nhận đã cho phép bạn vào hộp thư** - mỗi lần gửi phải đáng mở, đọc nhanh trên điện thoại và hiển thị đúng trên những trình đọc mail rất cũ (Outlook dùng bộ dựng Word). Thiết kế email = nội dung rõ một mục tiêu + bố cục đơn giản + kỹ thuật HTML kiểu cũ + tôn trọng người nhận. Dùng cùng: `brand-identity` (màu, chữ, giọng), `social-visual-design` và `illustration-design` (ảnh, banner), `photo-art-direction` (ảnh sản phẩm), `accessibility-localization` (tương phản, alt, song ngữ), `event-invitation-design` (thư mời), `data-infographic` (số liệu trong bản tin), `web-landing-design` (trang đích).

## Khi nào đọc file nào
- Chiến lược, loại email, tiêu đề và preheader, cấu trúc nội dung, bố cục, chữ, màu, nút, ảnh, chế độ tối, tiếp cận, cá nhân hoá: `references/email-design.md`
- Kỹ thuật dựng HTML: bảng lồng, CSS inline, Outlook, Gmail, Apple Mail, phông, ảnh, dung lượng, chế độ tối, biến của dịch vụ gửi, gửi thử: `references/email-html.md`
- Vào hộp thư và tuân thủ: SPF/ DKIM/ DMARC, hủy đăng ký một chạm, danh sách, tần suất, đồng ý, quy định thư rác và dữ liệu cá nhân, email giao dịch: `references/deliverability-compliance.md`
- Công cụ: `scripts/mailkit.py`; mẫu: `assets/email.example.json` + ảnh `hero.jpg`, `product-*.jpg`, `logo.png`

## Quy trình
1. **Brief** (thiếu mới hỏi): loại email, **một mục tiêu chính** (bấm gì?), người nhận (phân khúc, họ đã làm gì), ưu đãi/ thông tin, hạn, dịch vụ gửi (Mailchimp, Brevo, SendGrid, Amazon SES, hệ thống nội bộ…) và cú pháp biến, có cần song ngữ.
2. **Nội dung trước, thiết kế sau**: tiêu đề (<= 45 ký tự phần quan trọng), preheader 40-110 ký tự bổ sung, tiêu đề lớn, 1-3 đoạn ngắn, nút chính, nội dung phụ; viết bản chữ thuần đọc được.
3. **Bố cục**: khung 600 px một cột, khối theo thứ tự quan trọng; hai cột chỉ cho sản phẩm/ thẻ, tự xếp chồng trên điện thoại; nút chính trong màn hình đầu.
4. **Dựng**: viết `email.json` (thương hiệu + khối `header`, `hero`, `text`, `columns`, `button`, `quote`, `divider`, `spacer`, `footer`), `py scripts/mailkit.py build email.json --out out --png`.
5. **Xem và kiểm**: ảnh xem thử máy tính/ điện thoại/ chế độ tối/ tắt ảnh; `check` (tự chạy sau build); sửa nội dung nếu tắt ảnh mất ý chính.
6. **Gửi thử** tới hộp thư thật (Gmail web + app, Outlook Windows/ web, Apple Mail iPhone, ứng dụng mail Việt phổ biến của khách) hoặc dịch vụ xem trước nhiều trình đọc mail; bấm từng link; kiểm biến cá nhân hoá với dữ liệu trống.
7. **Giao**: `email.html` (ảnh đã host https), `email.txt`, ảnh xem thử, danh sách biến và giá trị mặc định, ghi chú phân khúc/ thời gian gửi, checklist đã gửi thử; `check --send` không còn LỖI.

## Nguyên tắc cốt lõi
- **Một email, một mục tiêu**: một nút chính (có thể lặp lại ở cuối); nội dung phụ không cạnh tranh.
- **Tiêu đề + preheader + tên người gửi** quyết định việc mở: cụ thể, trung thực, không giật tít/ VIẾT HOA/ "!!!"; preheader không lặp tiêu đề.
- **Điện thoại trước**: phần lớn email được mở trên điện thoại - chữ >= 16 px, nút >= 44 px cao, một cột, đọc được khi lướt.
- **Chữ là chữ thật**: không gói thông điệp trong ảnh (tắt ảnh là mất hết, không dịch/ đọc được, dễ vào spam); ảnh có alt mô tả.
- **Kỹ thuật bảo thủ**: bảng lồng, CSS inline, bề rộng cố định 600 px + co giãn, không flex/ grid/ position/ JavaScript/ form; phông web chỉ là phần thưởng, luôn có phông dự phòng.
- **Chế độ tối là mặc định của nhiều người**: logo/ ảnh nền trong suốt cần nền hoặc viền; màu do mình đặt cho tối tốt hơn để trình đọc mail tự đảo.
- **Nhẹ**: HTML < 102 KB (Gmail cắt phần cuối, gồm link hủy đăng ký), ảnh nén (thường < 200 KB/ ảnh), tổng email < 1 MB.
- **Tôn trọng người nhận**: chỉ gửi cho người đã đồng ý; hủy đăng ký dễ thấy và hoạt động; tên, địa chỉ người gửi thật; tần suất vừa phải.
- **Đo nhưng không soi**: UTM để biết hiệu quả; tỉ lệ mở không còn chính xác (Apple Mail Privacy Protection) - đánh giá theo bấm, chuyển đổi, hủy đăng ký.

## Công cụ (`scripts/mailkit.py`, chỉ thư viện chuẩn)
```
py scripts/mailkit.py build assets/email.example.json --out out --png
py scripts/mailkit.py check out/email.html            # --send: chế độ trước khi gửi thật
```
- **build**: ra `email.html` (khung 600 px, bảng lồng, CSS inline, ghost table cho Outlook, cột inline-block tự xếp chồng < 620 px, nút chống vỡ có `mso-padding-alt`, preheader ẩn + đệm ký tự, meta chế độ tối + lớp màu tối riêng, `role="presentation"`, `lang`), `email.txt` (bản chữ thuần, link kèm URL), `preview/email.local.html` (ảnh lấy từ thư mục spec, biến thay bằng `sample`), với `--png` thêm `previews.png` + 4 ảnh (máy tính, điện thoại, tối, tắt ảnh). UTM tự gắn vào link http(s) không chứa biến.
- **Spec**: `subject`, `preheader`, `lang`, `from_name`, `asset_base` (URL thư mục ảnh khi gửi), `utm`, `sample`, `brand` (`bg`, `surface`, `text`, `muted`, `primary`, `on_primary`, `accent`, `border`, `font`, `heading_font`, `webfont_url`, `dark`{…}), `blocks`. Chữ trong khối nhận `**đậm**` và `[chữ](url)`; biến theo cú pháp dịch vụ gửi `{{ten_bien}}`.
- **check**: dung lượng/ ngưỡng 102 KB, NFC, `<title>`, `lang`, preheader, độ dài tiêu đề + dấu hiệu spam, thẻ không hỗ trợ (script, form, iframe, svg…), ảnh thiếu alt/ alt là tên tệp/ thiếu width/ SVG/ base64/ tương đối/ http, link rỗng/ `#`/ http/ chữ link mơ hồ, thiếu hủy đăng ký, chữ < 13 px, bảng > 640 px, CSS flex/ grid/ position/ float, style bị cắt do nháy lồng, ít chữ nhiều ảnh, biến `{{ }}` lệch; `--send` thêm: ảnh phải https tuyệt đối, không còn `example.com`.
- PNG cần Microsoft Edge + `py -m pip install playwright`. Ảnh xem thử dựng bằng Edge (gần Apple Mail/ Gmail web) - **không thay được gửi thử Outlook Windows**.

## Checklist trước khi gửi
- [ ] Một mục tiêu, nút chính rõ trong màn hình đầu điện thoại; tiêu đề cụ thể <= 45 ký tự phần chính; preheader bổ sung.
- [ ] Tắt ảnh vẫn hiểu thông điệp và bấm được; mọi ảnh có alt hoặc `alt=""`.
- [ ] Chữ >= 16 px thân, >= 13 px chân trang; tương phản đạt AA cả sáng lẫn tối; logo đọc được trên nền tối.
- [ ] HTML < 102 KB; ảnh https đã host, nén, có width; không SVG/ script/ form.
- [ ] Mọi link đúng, có UTM; hủy đăng ký và tuỳ chọn nhận tin hoạt động; tên, địa chỉ doanh nghiệp, lý do nhận email ở chân.
- [ ] Biến cá nhân hoá có giá trị mặc định; thử với dữ liệu trống và tên dài.
- [ ] Bản chữ thuần kèm theo; `check --send` không LỖI; đã gửi thử Gmail, Outlook, Apple Mail (sáng/ tối, điện thoại/ máy tính).
- [ ] Danh sách nhận đã đồng ý; tên miền gửi có SPF, DKIM, DMARC; nội dung ưu đãi/ giá/ hạn chính xác.
