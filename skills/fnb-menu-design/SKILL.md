---
name: fnb-menu-design
description: "Thực đơn nhà hàng, quán cà phê, trà sữa, bar, tiệm bánh: menu in (A4, A3, gấp), menu điện thoại quét QR, menu treo tường/ màn hình; sắp mục, đặt món lãi cao, tên và mô tả món, cách ghi giá, song ngữ, phân tích thực đơn. Luôn dùng khi làm menu, thực đơn."
---

# F&B Menu Design

Thực đơn là **người bán hàng thầm lặng**: khách đọc trung bình vài phút, và thứ họ gọi phụ thuộc nhiều vào cách món được sắp xếp, gọi tên, mô tả và ghi giá. Thiết kế thực đơn = quyết định bán gì (dữ liệu) + dẫn mắt (bố cục) + chữ đọc được trong ánh sáng quán + trung thực về giá và thành phần. Dùng cùng: `brand-identity` (cá tính quán), `typography-lettering` (phông đủ dấu), `photo-art-direction` (ảnh món), `print-production` (bleed, giấy, cán màng), `signage-environmental` (bảng treo quầy, cỡ chữ theo khoảng cách), `ui-app-design` (thực đơn đặt món trong app), `accessibility-localization` (song ngữ, tương phản), `social-visual-design` (ảnh món đăng mạng).

## Khi nào đọc file nào
- Chiến lược và bố cục: cấu trúc mục, số món, thứ tự, điểm nhìn, món đóng khung, giá, phân tích thực đơn, các loại thực đơn (tiệc, set, đồ uống, trẻ em): `references/menu-strategy.md`
- Chữ và nội dung: tên món, mô tả, song ngữ, nhãn, dị ứng, ghi chú giá - thuế - phí, niêm yết giá, rượu bia: `references/menu-writing.md`
- Định dạng và sản xuất: khổ in và gấp, cỡ chữ, ảnh món, giấy và gia công, thực đơn QR/ điện thoại, bảng màn hình và bảng treo, cập nhật: `references/formats-production.md`
- Công cụ: `scripts/menukit.py`; mẫu: `assets/menu.example.json`

## Quy trình
1. **Brief** (thiếu mới hỏi): loại quán và mức giá, khách chính, bối cảnh đọc (tại bàn, tại quầy, mang về, ánh sáng), danh sách món + giá hiện tại, dữ liệu bán và giá vốn nếu có, món muốn đẩy, ngôn ngữ, định dạng (in/ QR/ bảng), tần suất đổi giá, nhận diện.
2. **Phân tích**: `engineer` nếu có `cost` và `sold` -> biết món nào là Ngôi sao/ Ngựa thồ/ Câu đố/ Yếu; quyết định bỏ, giữ, đẩy.
3. **Cấu trúc**: 4-7 mục, mỗi mục <= 7-10 món; thứ tự mục theo trình tự gọi; trong mục đặt món muốn bán ở đầu/ cuối, đóng khung tối đa 1-2 món.
4. **Viết**: tên món rõ, mô tả <= 20 tiếng (nguyên liệu chính, cách làm, điểm riêng), tên Anh nếu có khách nước ngoài; nhãn và dị ứng.
5. **Dựng**: viết `menu.json` -> `py scripts/menukit.py check menu.json` -> `build ... --png` -> xem bản in, điện thoại, bảng.
6. **Thử thật**: in đúng cỡ, đọc tại bàn trong ánh sáng quán (kể cả người lớn tuổi); quét QR bằng điện thoại thường; đứng ở quầy đọc bảng.
7. **Giao**: PDF in (+ ghi chú giấy, gia công), thư mục trang điện thoại, ảnh bảng màn hình, tệp `menu.json` để sửa giá; quy trình cập nhật.

## Nguyên tắc cốt lõi
- **Ít hơn bán nhiều hơn**: quá nhiều lựa chọn làm khách chọn chậm và chọn món quen; cắt món Yếu trước khi thiết kế.
- **Vị trí là thông điệp**: đầu và cuối mỗi mục được nhớ nhất; một khung cho món muốn bán - đóng khung nhiều là hết tác dụng.
- **Giá không dẫn đường**: không dóng một cột giá thẳng hàng xa tên món với chấm dẫn, không xếp theo giá tăng dần, không ký hiệu "₫/ đ" từng dòng; giá cùng cỡ chữ với tên, đặt gần tên. (Cỡ S/M/L hai cột thì dóng cột là hợp lý.)
- **Giá vẫn phải rõ và đúng**: ghi đơn vị (nghìn đồng), đã gồm thuế GTGT/ phí phục vụ hay chưa, "theo thời giá" phải hỏi được; giá trên mọi bản (in, QR, bảng, app) khớp nhau.
- **Tên rõ, mô tả gợi**: khách phải hiểu đó là món gì; mô tả nói nguyên liệu chính, cách làm, nguồn gốc - không tính từ rỗng ("thơm ngon hảo hạng").
- **Đọc được trong ánh sáng quán**: chữ thân >= 9-10 pt (quán tối, khách lớn tuổi: 11-12 pt), tương phản >= 4,5:1, không chữ mảnh trên nền ảnh.
- **Ảnh ít mà thật**: 1 ảnh đẹp/ mục hơn là ảnh mọi món; ảnh đúng món, đúng định lượng; quán cao cấp thường không dùng ảnh.
- **Dị ứng và chế độ ăn**: đánh dấu nhất quán, có chú giải và lời nhắc báo nhân viên; không cam kết "không chứa" nếu bếp dùng chung.
- **Một nguồn dữ liệu**: mọi định dạng sinh từ một tệp; đổi giá một chỗ, xuất lại tất cả; ghi ngày cập nhật.
- **Thực đơn là vật thể**: kích thước vừa bàn, chất liệu chịu nước và lau chùi, hợp cá tính quán.
- **Không bịa**: giá, thành phần, nguồn gốc, chứng nhận ("hữu cơ", "nhà làm") phải đúng; mẫu minh hoạ ghi rõ.

## Công cụ (`scripts/menukit.py`, chỉ thư viện chuẩn; PDF/ PNG cần Edge + playwright)
```
py scripts/menukit.py check assets/menu.example.json
py scripts/menukit.py build assets/menu.example.json --out out --png
py scripts/menukit.py engineer assets/menu.example.json
```
- **Spec**: `name`, `venue` {`name`, `tagline`, `address`, `phone`, `hours`, `wifi`, `logo`}, `title`, `brand` {`bg`, `text`, `muted`, `accent`, `line`, `font`, `heading_font`}, `lang` (`["vi"]` hoặc `["vi", "en"]`), `format` (`a4` | `a3` | `a5` | `dl` | `a4l`), `columns`, `pages` (số trang mong muốn), `font_pt`, `autofit`, `margin_mm`, `bleed_mm`, `leaders`, `price_style` (`short` 65 | `k` 65K | `full` 65.000), `currency`, `outputs` (`print`, `mobile`, `board`), `board_columns`, `board_desc`, `notes`, `updated`, `vat_included_pct` (cho `engineer`).
- **Mục**: `title`, `title_en`, `note`, `sizes` (ví dụ `["M", "L"]` -> cột giá theo cỡ), `break_before` (`column` | `page`), `items`.
- **Món**: `name`, `name_en`, `desc`, `desc_en`, `price` hoặc `prices` (theo `sizes`, hoặc `[{label, price}]`) hoặc `price_text` ("Theo thời giá"), `tags` (`chay`, `thuan-chay`, `cay`, `moi`, `ban-chay`, `dac-biet`, `khong-gluten`, `co-con`), `allergens` (14 nhóm: `gluten`, `giap-xac`, `trung`, `ca`, `dau-phong`, `dau-nanh`, `sua`, `hat`, `can-tay`, `mu-tat`, `me`, `sulfite`, `lupin`, `nhuyen-the`), `featured`, `sold_out`, `cost`, `sold`.
- **build**: bản in PDF nhiều cột, tự co chữ (tối đa ~22%) cho vừa `pages` và báo LỖI nếu vẫn tràn, số chú giải dị ứng + chú giải cuối trang, ghi chú đơn vị giá tự thêm; trang điện thoại một tệp HTML (thanh mục dính, vùng chạm 44 px, dị ứng viết chữ, món tạm hết); bảng màn hình 1920x1080 tự co chữ, cảnh báo khi chữ < 22 px; `--png` thêm ảnh xem thử.
- **check**: thiếu tên/ giá, giá thiếu ba số 0, giá lẻ, lệch số cỡ, trùng tên, > 10 món/ mục, quá nhiều món đóng khung, mô tả dài, VIẾT HOA, thiếu tên Anh, mã dị ứng/ nhãn lạ, giá vốn >= giá bán, xếp theo giá tăng dần, thiếu ghi chú thuế/ phí/ dị ứng, NFC, tương phản, nền màu chưa có bleed.
- **engineer**: theo từng mục - % giá vốn, lãi gộp/ phần, tỉ trọng bán, xếp nhóm và gợi ý. Ngưỡng: phổ biến = 70% x (1/ số món), lãi = lãi gộp bình quân theo số bán.
- Script không tạo mã QR (dùng công cụ tạo QR, trỏ tới URL nơi đặt trang điện thoại), không dựng thực đơn gấp có ảnh - các bố cục đó dựng tay theo `formats-production.md`.

## Checklist trước khi in/ phát hành
- [ ] Mỗi mục <= 7-10 món; món Yếu đã được cân nhắc bỏ; món muốn bán ở vị trí nổi bật, tối đa 1-2 khung/ mục.
- [ ] Tên món rõ, mô tả <= 20 tiếng, không lỗi chính tả, dấu tiếng Việt đầy đủ; tên Anh tự nhiên (không dịch máy từng chữ).
- [ ] Giá đúng với máy bán hàng; đơn vị giá, thuế GTGT, phí phục vụ ghi rõ; "theo thời giá" có cách hỏi.
- [ ] Nhãn chay/ cay/ mới nhất quán; chất gây dị ứng có chú giải và lời nhắc.
- [ ] In thử đúng cỡ: đọc được tại bàn trong ánh sáng quán; chữ nhỏ nhất >= 8 pt, thân >= 9-10 pt.
- [ ] Bản điện thoại: mở nhanh, không cuộn ngang, không cần tải ứng dụng/ đăng nhập; QR quét được từ thực tế (kích thước, độ tương phản).
- [ ] Bảng màn hình: đọc được từ vị trí xếp hàng; không quá nhiều món một màn.
- [ ] Giá và món trùng khớp giữa bản in, QR, bảng, ứng dụng giao hàng (nếu chênh giá thì có chủ ý).
- [ ] Tệp in: đúng khổ, bleed 3 mm nếu nền màu, phông nhúng; chất liệu chịu lau chùi.
- [ ] Có ngày cập nhật và người chịu trách nhiệm sửa giá.
