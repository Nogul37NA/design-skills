---
name: book-cover-design
description: "Bìa sách in và ebook: ý tưởng theo thể loại, chữ tên sách tiếng Việt, bìa 1 - gáy - bìa 4 - tai, tính độ dày gáy theo số trang và giấy, ISBN, bìa cứng, bìa bộ sách, bìa ebook/ Kindle, gia công, file gửi nhà in. Luôn dùng khi thiết kế bìa sách, bìa tạp chí/ báo cáo/ luận văn."
---

# Thiết kế bìa sách

Bìa sách làm ba việc trong vài giây: **báo thể loại**, **gợi giọng điệu**, **làm người ta cầm lên** (hoặc bấm vào). Nó là quảng cáo của cuốn sách, không phải tóm tắt nội dung.

Liên quan: `editorial-layout` (ruột sách, số trang), `typography-lettering` (chữ tên sách), `illustration-design`/ `photo-art-direction` (hình bìa), `print-production` (tệp in, gia công), `design-foundations`.

## Quy trình

1. **Hỏi**: tên sách, tên phụ, tác giả, thể loại, độc giả, 3-5 sách cùng kệ, giọng điệu; khổ sách, số trang, loại giấy ruột, kiểu bìa (mềm/ có tai/ cứng); nhà xuất bản, ISBN, giá; bán ở đâu (nhà sách, sàn trực tuyến); hạn và nhà in.
2. **Đọc** bản thảo hoặc tóm tắt + 1-2 chương: tìm hình ảnh, vật, khoảnh khắc, câu chữ có thể thành ý tưởng bìa.
3. **Ý tưởng** - xem `references/cover-concept.md`: 3 hướng khác nhau thật sự (chữ là chính/ hình ẩn dụ/ cảnh hay nhân vật), mỗi hướng một câu lý do.
4. **Tính khổ**: `bookcover.py spec` cho gáy và trải bìa; xin **số gáy chính thức từ nhà in**.
5. **Dựng**: bìa 1 trước (kiểm ở ảnh thu nhỏ), rồi gáy, bìa 4, tai - xem `references/cover-anatomy.md`. `bookcover.py build` dựng nhanh bản chữ + màu để chốt bố cục; bìa có hình minh hoạ riêng thì dựng HTML/ SVG tay trên khuôn.
6. **Soát**: tràn chữ, tương phản, ISBN, gáy; in thử cỡ thật, gấp lại, đặt lên kệ cạnh sách khác.
7. **Bàn giao** nhà in - xem `references/cover-production.md`.

## Script

```bash
# Tính gáy + khổ trải bìa, xuất khuôn SVG
py scripts/bookcover.py spec --trim 140x205 --pages 240 --gsm 80 --bulk 1.25 --flap 80 --out khuon.svg
py scripts/bookcover.py spec --trim 160x240 --pages 320 --gsm 100 --binding hardcover
py scripts/bookcover.py spec --trim 140x205 --pages 240 --spine 13.5     # dùng số gáy nhà in cho

# Soát thông số và nội dung
py scripts/bookcover.py check assets/cover.example.json

# Dựng bìa trải (cần Edge + playwright)
py scripts/bookcover.py build assets/cover.example.json --out out
# -> cover-spread.pdf, spread-guides.png (có đường cắt/ gấp/ an toàn), front.png, thumb.png (160 px), cover.html
```

### `cover.json`
```json
{
  "title": "", "subtitle": "", "author": "", "publisher": "", "series": "", "category": "",
  "quote": "trích nhận xét (bìa 4)", "blurb": "lời giới thiệu, xuống dòng = đoạn mới", "bio": "",
  "isbn": "978-…", "price": "128.000 đ",
  "trim": [140, 205], "pages": 240, "paper_gsm": 80, "bulk": 1.25, "spine_mm": null,
  "bleed": 3, "flap": 0, "binding": "paperback", "spine_text": true,
  "style": "type | band | frame | split",
  "colors": {"bg": "#F4EFE6", "ink": "#1E2A26", "accent": "#1F5E3F"},
  "fonts": {"title": "Playfair Display", "body": "Be Vietnam Pro"},
  "image": "anh-bia.jpg", "flap_front": "chữ tai trước"
}
```
- `style`: `type` (chữ là chính), `band` (dải màu chứa tên sách), `frame` (khung, canh giữa - hợp sách kinh điển), `split` (nửa trên hình/ màu, nửa dưới chữ).
- `spine_mm`: số gáy nhà in cho; bỏ trống thì ước lượng = số trang / 2 x định lượng x độ xốp / 1000.
- `bulk` (độ xốp, cm³/g): giấy couché ~0,8-0,9; offset/ ford ~1,2-1,3; giấy xốp nhẹ ~1,5-1,8.
- Có `flap` thì tiểu sử (`bio`) sang tai sau, `flap_front` ở tai trước.
- Phông kèm sẵn: Playfair Display, Be Vietnam Pro (400, 500) - đủ dấu tiếng Việt.

### Script soát gì
Số trang lẻ/ không đủ tay sách; gáy dưới 3 mm mà có chữ (LỖI), gáy hẹp; tai quá ngắn/ quá rộng; tương phản chữ - nền; ISBN-13 sai số kiểm tra; ảnh bìa dưới 300 ppi ở cỡ in; chữ giữ chỗ; lời bìa 4 quá dài; đo trong trình duyệt: chữ tràn khỏi bìa 1/ bìa 4/ tai, chữ gáy quá nhỏ, tên sách dưới ~9 px ở ảnh thu nhỏ 160 px. Tên sách tự co cho vừa.

## Giới hạn - nói rõ

- **Gáy là ước lượng.** Giấy cùng định lượng của các nhà cung cấp dày khác nhau; keo, kiểu đóng cũng ảnh hưởng. Luôn lấy số của nhà in. Thông số bìa cứng (carton 2,5 mm, mép gấp 16 mm, bản lề 8 mm) là giá trị thường gặp, mỗi xưởng một khác.
- `build` cho bìa **chữ + màu + một ảnh**; không vẽ minh hoạ. PDF là RGB từ trình duyệt, không dấu cắt, không hồ sơ màu in - cần chuyển theo quy cách nhà in (`print-production`).
- Mã vạch sinh ra đúng cấu trúc EAN-13 nhưng **phải quét thử** trên bản in; ISBN do nhà xuất bản cấp - không tự đặt. Ví dụ trong `assets/` là số minh hoạ.
- Không bịa trích nhận xét, giải thưởng, số bản bán. Ảnh/ minh hoạ/ phông phải có quyền dùng cho in thương mại.
- Quy định về thông tin ghi trên xuất bản phẩm (tên nhà xuất bản, giá, mã số…) theo pháp luật xuất bản hiện hành - nhà xuất bản quyết định; đây là thông tin chung, không phải tư vấn pháp lý.

## Kiểm trước khi gửi nhà in

- [ ] Bìa 1 đọc được tên sách ở ảnh thu nhỏ 160 px và từ khoảng cách 2-3 m
- [ ] Thể loại nhận ra trong 2 giây; không lẫn với sách cạnh tranh
- [ ] Gáy theo số nhà in; chữ gáy cách mép gấp >= 1,5 mm mỗi bên, đọc từ trên xuống
- [ ] Tràn lề 3 mm bốn phía; chữ và logo cách mép cắt >= 5 mm (cách gáy >= 8 mm)
- [ ] Bìa 4: lời giới thiệu soát chính tả, mã vạch trên nền trắng có vùng trống, giá, thông tin nhà xuất bản
- [ ] Ảnh >= 300 ppi ở cỡ in; màu chuyển CMYK đã xem lại; chữ đen nhỏ là đen đơn (K100)
- [ ] Lớp gia công (ép kim, UV định hình) ở tệp/ lớp riêng, màu đặc
- [ ] In thử cỡ thật, gấp theo gáy, bọc lên một cuốn cùng khổ

## Tài liệu tham khảo

- `references/cover-concept.md` - định vị, quy ước thể loại, ý tưởng, chữ tên sách, hình, màu, bìa bộ sách
- `references/cover-anatomy.md` - bìa 1, gáy, bìa 4, tai, bìa cứng và áo bìa, kích thước, khổ sách
- `references/cover-production.md` - tệp in, giấy bìa, gia công, ebook và ảnh bán hàng, mockup, lỗi thường gặp
