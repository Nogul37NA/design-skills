# Sản xuất minh hoạ SVG

## Cấu trúc file SVG
```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 600" width="800" height="600">
  <title>Tên minh hoạ</title><desc>Mô tả ngắn cho trợ năng</desc>
  <style>
    :root { --c-sky:#f8dcb4; --c-ink:#2f3b2c; }
    .sky  { fill:var(--c-sky); }
    .line { fill:none; stroke:var(--c-ink); stroke-width:3; stroke-linecap:round; stroke-linejoin:round; }
  </style>
  <g id="bg">...</g> <g id="hills">...</g> <g id="character">...</g> <g id="fx">...</g>
</svg>
```
- **`viewBox` luôn có**; `width/height` tuỳ chọn. Hệ toạ độ gọn (800x600, 1000x1000, 24x24 cho icon).
- **Lớp `<g id>` từ xa tới gần**; đặt tên có nghĩa để bật/tắt, đổi, xuất từng lớp.
- **Màu bằng class + biến CSS** (`--c-*`): đổi palette ở một chỗ (ngày/đêm, các biến thể thương hiệu). Lưu ý: biến CSS trong `<style>` hoạt động khi SVG được nhúng trực tiếp hoặc mở trong trình duyệt; một số phần mềm (Illustrator, in) không hiểu: xuất bản "flatten" (màu thẳng) khi giao in.
- **Tái sử dụng**: `<symbol id="leaf">` + `<use href="#leaf" x= y= />`; `transform` để xoay/lật; giữ độ dày nét theo `vector-effect="non-scaling-stroke"` khi cần.
- **Clip/ mask**: dùng hạn chế; `clipPath` ổn, `mask` và `filter` nặng.
- **Chữ**: tránh `<text>` trong tệp giao; chuyển outline (Inkscape: Object to Path; hoặc dùng `fonttools`); nếu cần để chữ, ghi font.
- **Đường dẫn**: ít điểm neo, số thập phân 1-2 chữ số; tránh `matrix()` lớn khó sửa.
- **Trợ năng**: `<title>` + `<desc>` hoặc `aria-label` khi nhúng web; `role="img"`.
- **Kích thước**: SVG minh hoạ web < 100-300 KB; icon < 2 KB.

## Quy trình dựng cảnh bằng code
1. **Hộp nền**: viewBox, nền, đường chân trời (nếu có).
2. **Khối lớn trước**: bầu trời, mặt đất, đồi, nước (hình lớn bằng path đơn giản).
3. **Chủ thể**: dựng từ hình cơ bản (circle, rect rx, path); đặt ở điểm nhìn.
4. **Lớp trung gian**: cây, nhà, thuyền; giảm độ bão hoà khi xa.
5. **Chi tiết nhỏ + ánh sáng**: bóng, ánh, lấp lánh; không quá 10% diện tích.
6. **Kiểm** (`illu.py check`), xuất PNG, xem ở cỡ nhỏ, chỉnh.
Mẫu: `assets/scene-template.svg` (bình minh trên đồi).

## Hoạ tiết lặp liền mạch (pattern)
- Dùng `illu.py pattern`: dots, waves, scales, chevron, rings, leaves; tuỳ `--size`, `--c1/--c2/--bg/--stroke`.
- **Quy tắc seamless**: mọi hình tràn mép phải được vẽ lặp ở ô bên kia (script đã làm). Kiểm bằng bản xem 4x4: không có đường nối, không có "đốm" lặp rõ.
- Tự thiết kế pattern: bắt đầu bằng 1 ô; đặt hình xuyên biên, sao chép sang biên đối diện; thử xếp 3x3.
- Mật độ: pattern nền để dưới chữ cần độ tương phản thấp (giảm opacity hoặc dùng màu gần nền).
- In: pattern vector scale tốt; nét mảnh < 0.25 pt có thể mất; kiểm với `print-production`.
- Dùng pattern như nền bao bì, vải, bìa, nền social; bản trong `<pattern>` của SVG hoặc xếp bằng CSS `background`.

## Bộ icon
- **Lưới 24x24** (hoặc 32x32), vùng an toàn 2 px, nét **2 px** (hoặc 1.5), đầu nét tròn, góc bo 2 px.
- **Keyline** (khung chuẩn): hình tròn 20, vuông 18, ngang 20x16, dọc 16x20: giúp icon nhìn cân.
- Một phong cách: nét (outline) hoặc đặc (filled) hoặc hai tông; **không trộn**.
- Mỗi icon 1 ý, ít chi tiết; thử ở 16 px.
- Bộ nhất quán: cùng nét, cùng góc, cùng độ chi tiết, cùng điểm nhấn màu.
- Xuất: SVG riêng từng icon (`viewBox="0 0 24 24"`, không width/height cứng, `currentColor` cho màu), sprite `<symbol>` cho web, PNG 24/48/96.

## Mascot và nhân vật
- Dựng từ hình cơ bản: đầu (circle/ellipse), thân (path), tay chân (path nét tròn hoặc rect rx).
- Lập character sheet trước (nhìn thẳng + 4 biểu cảm), rồi mới vẽ cảnh.
- Mỗi bộ phận là nhóm riêng (`<g id="head">`, `<g id="arm-l">`) để chỉnh pose/ hoạt ảnh.
- Phiên bản nhỏ (avatar 32-64 px) và một màu cho logo/ tem.
- Hoạt ảnh bằng SVG/CSS (blink, vẫy tay) hoặc `motion-design` khi cần.

## Sticker
- `illu.py sticker hinh.svg --margin 10`: viền trắng bao ngoài; xem lại ở chỗ lõm và nơi hai phần gần nhau (viền có thể bít).
- Cắt bế: ghi lớp đường cắt (`CUT`) theo đường viền: xem `print-production`; viền đủ dày (>= 1.5-2 mm khi in).
- Sticker chat: PNG 512x512, nền trong suốt, viền trắng 8-16 px, hình trọn vẹn không sát mép; nén < 500 KB.
- Bộ 8-12 sticker cùng nhân vật; mỗi sticker một cảm xúc/ hành động rõ.

## Xuất và đích dùng
| Đích | Định dạng | Lưu ý |
|---|---|---|
| Web | SVG (nhúng hoặc `<img>`) hoặc WebP/PNG | Tối giản đường dẫn; nhớ `viewBox`; tương phản chữ |
| Social | PNG đúng kích thước nền tảng | `social-visual-design/references/sizes.md` |
| In (bao bì, poster) | PDF/SVG vector, CMYK qua nhà in | `print-production`: bleed, màu, nét tối thiểu |
| Sách/ tài liệu | SVG/PDF vector hoặc PNG 300 dpi | Màu thử in; nét không dưới 0.25 pt |
| App/icon | SVG + PNG theo kích thước | Mỗi kích thước kiểm tra ở cỡ thật |
| Hoạt ảnh | SVG + CSS/ WAAPI hoặc Lottie | `motion-design` |
- PNG nền trong suốt: `illu.py png hinh.svg --width 1200`.
- Giao kèm SVG nguồn và ghi palette/ quy tắc phong cách.

## Đề tài Việt Nam (gợi ý)
- **Cảnh**: ruộng bậc thang, làng quê, sông nước, thuyền, phố cổ, cầu, mái ngói, đồi chè, biển, hoa sen.
- **Vật**: nón lá, áo dài, xe đạp, đèn lồng, mâm cỗ, bánh chưng/ bánh tét, ly cà phê phin, xe máy, quạt giấy.
- **Hoạ tiết**: trống đồng (vòng đồng tâm, tia), mây xoắn, sóng nước, hoa sen, tre; **Đông Hồ** (khối phẳng, viền đậm).
- **Màu**: đỏ son, vàng nghệ, xanh lục, chàm, trắng ngà; chọn một chủ đạo, hai phụ.
- **Cách làm**: đơn giản hoá thành hình khối; giữ đặc trưng nhận diện (nón lá: hình nón; áo dài: thân dài, tà); tránh khuôn mẫu/ rập khuôn về con người.
- Chất liệu tôn giáo, lịch sử, thiêng liêng: giữ tôn trọng, không biếm hoạ.

## Bản quyền và nguồn
- Tự vẽ bằng code hoặc dùng tư liệu có giấy phép rõ (CC0, SIL OFL cho font). Ghi nguồn khi giấy phép yêu cầu.
- Không sao chép nhân vật có bản quyền, logo, tác phẩm cụ thể; không "đúng phong cách của nghệ sĩ X" để thay thế họ.
- Hoạ tiết dân gian thuộc di sản chung: dùng sáng tạo, không dùng như nhãn bảo hộ của người khác.
- Ảnh AI tạo ra có thể có vấn đề bản quyền/ nhãn: nói rõ nguồn khi người dùng cung cấp.

## Ghi chú giao nhận (mẫu)
```
Minh hoạ: <tên>   Kích thước gốc: <viewBox>   Định dạng: SVG + PNG <các cỡ>
Phong cách: <một câu + 3 quy tắc>   Palette: <HEX từng màu, vai trò>
Font (nếu có chữ): <tên, giấy phép / đã outline>
Lớp: bg, ..., character ...   Biến thể: <ngày/đêm, một màu>
Lưu ý: <kiểm tra in thử màu, viền sticker, v.v.>
```
