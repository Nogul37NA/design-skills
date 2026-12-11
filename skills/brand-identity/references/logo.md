# Logo

## Loại logo, khi nào dùng
| Loại | Mô tả | Hợp khi | Rủi ro |
|---|---|---|---|
| Wordmark | Chỉ chữ, chữ được thiết kế | Tên ngắn, riêng biệt, chữ là lợi thế | Khó làm icon nhỏ |
| Lettermark / monogram | 1-3 chữ cái | Tên dài, thương hiệu cá nhân, tem/ép kim | Dễ giống người khác |
| Biểu tượng + chữ (combination) | Icon cạnh/trên chữ | Phổ biến nhất, linh hoạt | Hai phần phải cùng độ nặng |
| Biểu tượng riêng (pictorial/abstract) | Chỉ hình | Thương hiệu đã nổi, ứng dụng avatar | Cần đầu tư nhận diện ban đầu |
| Emblem / huy hiệu | Chữ nằm trong khung | Truyền thống, thủ công, cà phê, bia | Chi tiết nhỏ khó thu |
| Mascot | Nhân vật | Trẻ em, F&B, game | Cần hoạ sĩ, bản quyền nhân vật |
Mặc định: wordmark hoặc biểu tượng + chữ, đơn giản, một màu vẫn sống.

## Quy trình làm logo
1. **Từ khoá**: từ chiến lược chọn 3 ý hình ảnh (vật, hình, cảm giác). Ví dụ "trà, hơi nước, buổi sáng".
2. **Thô trước** (20+ phác thảo): đen trắng, không màu; mỗi ý thử 3 cách (cụ thể, trừu tượng, chữ).
3. **Chọn 2-3 hướng**, vẽ lại sạch bằng **SVG** (đường cong ít điểm, góc chính xác, lưới 8 hoặc 10 đơn vị).
4. **Thử khắc nghiệt** (bên dưới). Loại cái hỏng.
5. **Ghép chữ**: chọn font cho wordmark, **chỉnh kerning bằng tay** cặp chữ khó (AV, Yo, Th), dấu tiếng Việt cao; chỉnh cân quang học (chữ O tròn nhô nhẹ).
6. **Biến thể** và **vùng trống**; xuất file.

## Vẽ logo bằng SVG (hướng dẫn nhanh)
- `viewBox` vuông hoặc theo tỉ lệ logo; không dùng `<text>` cho file giao: **chuyển chữ thành đường dẫn (outline)** (ví dụ dùng Inkscape/Illustrator/`fonttools`); nếu chưa outline được, ghi rõ font cần cài.
- Tối đa 2-3 màu phẳng; không gradient mờ, không bóng đổ, không filter (in và thu nhỏ hỏng).
- Nét mảnh nhất >= 1/40 chiều cao logo (để còn thấy ở cỡ nhỏ).
- Hình học: dùng hình cơ bản (tròn, chữ nhật bo, đường cong Bezier), đối xứng/tâm có chủ ý; cùng bán kính bo ở toàn bộ logo.
- Đặt tên nhóm (`<g id="mark">`, `<g id="wordmark">`) để tách biến thể.

## Biến thể bắt buộc
| Biến thể | Dùng |
|---|---|
| Chính (primary) | Mặc định: biểu tượng + chữ, ngang hoặc dọc tuỳ không gian |
| Ngang / dọc | Đổi theo khung (header web, bao bì) |
| Biểu tượng riêng (mark) | Avatar, favicon, tem, dập nổi |
| Wordmark riêng | Nơi hẹp chiều cao |
| Một màu (đen, trắng) | Dấu, nền ảnh, ép kim, khắc, fax |
| Đảo màu | Nền tối/ màu |
| Nhỏ (small-size) | Cỡ < 20 mm hoặc < 100 px: ít chi tiết hơn, giãn chữ rộng hơn |
Mỗi biến thể có file SVG riêng; PNG nền trong suốt xuất ở 3 cỡ: 1024 px, 512 px, 128 px; favicon 32, 180 px.

## Vùng trống và cỡ nhỏ nhất
- **Vùng trống (clearspace)** = x quanh logo, với x = chiều cao một chữ cái hoặc 1/2 chiều cao biểu tượng. Không chữ/hình khác xâm nhập.
- **Cỡ nhỏ nhất**: in: chiều rộng >= 20 mm (biểu tượng riêng >= 8 mm); màn hình: rộng >= 80 px (biểu tượng >= 24 px). Đo bằng thử thật, ghi số vào guideline.
- Ép kim: chi tiết >= 0.25 mm; dập nổi: >= 0.5 mm.

## Thử khắc nghiệt (bắt buộc trước khi giao)
1. **16 px và 32 px** (favicon): biểu tượng còn nhận ra?
2. **20 mm in** ở 300 dpi, và in thử.
3. **Đen trắng, đảo màu**: không mất hình.
4. **Nền ảnh/nền màu bất kỳ**: có phiên bản đọc được.
5. **Nheo mắt (blur) và nhìn từ xa**: còn một hình chính?
6. **Lật/ xoay**: không đọc nhầm nghĩa (đặc biệt mark chữ).
7. **Đặt cạnh logo đối thủ**: có khác biệt rõ không, có giống ai không (khuyên người dùng tự tra cứu).
8. **Chữ có dấu**: đọc đúng "Ắ Ệ Ữ Ợ Ẳ" trong wordmark; dấu không đè lên nét khác.

## Lỗi thường gặp
Chi tiết nhỏ quá nhiều; gradient/bóng đổ; biểu tượng và chữ khác độ đậm; dùng font mặc định chưa chỉnh kerning; clip-art/ icon bản quyền; ý quá "đoán nghĩa" (ghép 4 ý vào một hình); không có phiên bản một màu; giống hệt logo nổi tiếng; màu trên bản in khác màn hình; dấu tiếng Việt mất ở cỡ nhỏ.

## Sử dụng sai (đưa vào guideline)
Không kéo méo, đổi màu ngoài bảng, thêm bóng/viền, xoay, đặt lên nền tương phản kém, nén chữ, bỏ vùng trống, đổi font, thêm hiệu ứng. Minh hoạ mỗi lỗi bằng hình nhỏ.

## Bàn giao logo
`logo-chinh.svg`, `logo-ngang.svg`, `logo-doc.svg`, `logo-bieutuong.svg`, `logo-den.svg`, `logo-trang.svg`, kèm PNG (1024/512/128), `favicon.svg`/`favicon-32.png`/`apple-touch-180.png`. Ghi font gốc và giấy phép (hoặc đã outline).
