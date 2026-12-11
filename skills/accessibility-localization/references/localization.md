# Bản địa hoá (localization)

**i18n** (quốc tế hoá) = thiết kế/ lập trình để thay ngôn ngữ được; **l10n** (bản địa hoá) = dịch và điều chỉnh cho từng thị trường. Người thiết kế quyết định phần lớn i18n: chỗ cho chữ, ảnh không chứa chữ, bố cục lật được.

## Chuỗi giao diện
- Mỗi chữ hiển thị là một **khoá** trong tệp chuỗi (JSON, .po, .xliff, .arb…), kèm ghi chú ngữ cảnh (ở đâu, giới hạn bao nhiêu, là động từ hay danh từ).
- **Không ghép câu** từ mảnh ("Bạn có" + n + "tin nhắn") - trật tự từ khác nhau giữa ngôn ngữ; dùng một chuỗi có biến: `Bạn có {count} tin nhắn`.
- **Biến có tên** (`{name}`, `{total}`), không `%s` liên tiếp khó đổi chỗ; dịch giả cần biết biến là gì.
- **Số nhiều** theo quy tắc từng ngôn ngữ (CLDR): tiếng Việt chỉ một dạng (`other`), tiếng Anh `one`/`other`, tiếng Nga/ Ba Lan/ Ả Rập nhiều dạng. Dùng cú pháp ICU: `{count, plural, one {# item} other {# items}}`.
- **Giống/ xưng hô**: tiếng Việt xưng hô theo quan hệ (bạn, anh/ chị, quý khách) - chọn một giọng thống nhất cho thương hiệu; tiếng Pháp/ Đức cần biến giống.
- Không dùng chuỗi giống nhau cho hai nghĩa khác nhau ("Mở" = mở cửa hàng / mở tệp) - mỗi ngữ cảnh một khoá.
- Chữ trong ảnh, video, PDF: tách lớp chữ để dịch (SVG/ HTML có chữ thật, phụ đề riêng).

## Giãn nở độ dài
| Từ -> sang | Thay đổi thường gặp |
|---|---|
| Anh -> Việt | dài hơn 10-40% (nhiều âm tiết, có khoảng trắng giữa tiếng) |
| Việt -> Anh | ngắn hơn hoặc tương đương |
| Anh -> Đức, Pháp, Nga | dài hơn 20-35%, từ ghép rất dài (Đức) |
| Anh -> Trung, Nhật, Hàn | ít ký tự hơn nhưng mỗi ký tự rộng và cao hơn; cần cỡ chữ lớn hơn chút |
| Chuỗi ngắn (<10 ký tự) | có thể dài gấp 2-3 lần ("OK", "Lưu") |
- Nút co theo chữ (không cố định bề rộng), cho phép xuống dòng ở tiêu đề và mô tả, tránh cắt bằng "…" ở thông tin quan trọng.
- Chừa chỗ: tab dưới, nhãn nút, tiêu đề thẻ, bảng là nơi hay tràn nhất.
- Thử bằng **pseudo-localization** trước (`py scripts/a11y.py pseudo`), rồi bản dịch thật (`strings --fit`).

## Định dạng theo locale
| | vi-VN | en-US | en-GB/ quốc tế |
|---|---|---|---|
| Số | 1.250.000; 3,5 | 1,250,000; 3.5 | 1,250,000; 3.5 |
| Tiền | 1.250.000 ₫ (hoặc 1.250.000 đ, VND 1.250.000) | VND 1,250,000 / ₫1,250,000 | VND 1,250,000 |
| Phần trăm | 25% (hoặc 25 %) | 25% | 25% |
| Ngày | 07/12/2026; 7 tháng 12, 2026; Thứ Hai, 07/12/2026 | Dec 7, 2026; 12/7/2026 | 7 December 2026; 7/12/2026 |
| Giờ | 14:30; 2 giờ 30 chiều | 2:30 PM | 14:30 |
| Tuần bắt đầu | Thứ Hai | Chủ Nhật | Thứ Hai |
| Đơn vị | mét, kg, °C | ft, lb, °F (Mỹ) | mét, kg, °C |
- Ngày dạng số dễ nhầm DD/MM với MM/DD - ở giao diện đa ngôn ngữ nên viết tên tháng.
- Định dạng bằng thư viện locale (Intl/ ICU), không tự ghép chuỗi; giá trị gốc lưu dạng chuẩn (ISO 8601, số nguyên đồng).
- Lịch âm (Tết, rằm): ghi cả âm và dương khi cần (xem `event-invitation-design`).
- **Tên người**: tiếng Việt họ trước tên ("Nguyễn Thị Lan" - gọi "chị Lan"); form dùng một ô "Họ và tên" hoặc "Họ"/"Tên" có ghi rõ, không giả định tên đệm; sắp xếp theo tên (chữ cuối) trong danh sách Việt.
- **Địa chỉ Việt**: số nhà, đường, phường/ xã, (quận/ huyện nếu còn áp dụng), tỉnh/ thành - đơn vị hành chính có thể thay đổi sau sắp xếp, nên dùng danh mục cập nhật, cho phép ô tự do.
- **Số điện thoại**: lưu dạng quốc tế (+84…), hiển thị nhóm số dễ đọc; chấp nhận nhập 0 đầu hoặc +84.

## Phông và hệ chữ
- Tiếng Việt: phông có đủ 134 ký tự riêng của tiếng Việt (66 nguyên âm có dấu × hoa/ thường + đ/Đ), dấu chồng đặt đẹp (`typography-lettering` có script kiểm); chuẩn hoá **NFC** (dấu tổ hợp gây lỗi hiển thị/ tìm kiếm).
- Đa ngôn ngữ: chọn họ phông có các hệ chữ cần (Latin mở rộng, Cyrillic, Hy Lạp; CJK cần phông riêng như Noto Sans CJK; Thái, Khmer, Lào cần chiều cao dòng lớn hơn cho dấu trên/ dưới).
- Chữ Hán/ Nhật/ Hàn không in nghiêng, không giãn chữ kiểu Latin; ngắt dòng theo quy tắc riêng.
- Đặt `lang` đúng cho từng đoạn để trình duyệt chọn glyph đúng (chữ Hán giản thể/ phồn thể/ Nhật khác nét).

## Viết phải sang trái (RTL: Ả Rập, Do Thái, Ba Tư, Urdu)
- Lật toàn bộ bố cục (`dir="rtl"`, thuộc tính logic CSS `margin-inline-start`…): thanh điều hướng, mũi tên "tiếp theo", thanh tiến trình.
- Không lật: logo, số, mã sản phẩm, biểu đồ thời gian (tuỳ quy ước), biểu tượng mang hướng vật lý (đồng hồ, nút phát).
- Chuỗi trộn RTL và LTR (tên thương hiệu Latin trong câu Ả Rập) cần kiểm thử với người bản ngữ.

## Văn phong Việt - Anh
- Việt -> Anh: bỏ kính ngữ thừa ("Quý khách vui lòng" -> "Please"), câu chủ động ngắn, nút dạng động từ ("Đặt hàng" -> "Place order").
- Anh -> Việt: tránh dịch sát ("Bạn đã được đăng xuất" -> "Bạn đã đăng xuất"); giữ thuật ngữ quen thuộc của người dùng (giỏ hàng, đơn hàng, thanh toán, mã giảm giá), không lạm dụng tiếng Anh nếu đã có từ Việt phổ biến.
- Viết hoa: tiếng Việt viết hoa chữ đầu câu/ tên riêng ("Chính sách đổi trả"), không viết hoa mọi từ như kiểu tiêu đề tiếng Anh.
- Dấu câu: không có khoảng trắng trước dấu hai chấm, chấm hỏi (tiếng Pháp thì có).
- Song ngữ trên một ấn phẩm: phân cấp rõ ngôn ngữ chính/ phụ (cỡ, độ đậm, màu), thứ tự nhất quán (xem `signage-environmental`).

## Bảng thuật ngữ và quy trình dịch
1. **Đóng băng chữ nguồn** đủ ổn định; gom vào tệp chuỗi có ghi chú, ảnh chụp màn hình ngữ cảnh, giới hạn độ dài.
2. **Bảng thuật ngữ** (tên tính năng, tên sản phẩm, từ không dịch) + **hướng dẫn văn phong** (xưng hô, giọng, viết hoa).
3. Dịch bởi người (hoặc máy dịch + người biên tập) có hiểu sản phẩm; không gửi chuỗi rời không ngữ cảnh.
4. Kiểm kỹ thuật: `strings` (biến, plural, định dạng, tràn), pseudo cho chuỗi mới.
5. **Kiểm ngôn ngữ trên giao diện thật** (LQA) bởi người bản ngữ: nghĩa, giọng, ngắt dòng, cắt chữ.
6. Ảnh, màu, biểu tượng, ví dụ có phù hợp văn hoá (cử chỉ tay, màu tang, ngày lễ, ví dụ tên người/ tiền).
7. Cập nhật liên tục: chuỗi mới qua cùng quy trình; theo dõi khoá chưa dịch trước mỗi lần phát hành.
