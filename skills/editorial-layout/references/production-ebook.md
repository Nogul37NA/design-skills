# Sản xuất: số trang, gáy, xuất file, ebook

## Số trang và cách đóng
| Cách đóng | Số trang | Ghi chú |
|---|---|---|
| **Ghim giữa (saddle stitch)** | bội 4; ~8-64 (đến ~80 với giấy mỏng) | rẻ, bản tin/ catalogue/ tạp chí mỏng; ảnh/ chữ ở lề trong dễ "trôi" khi trang nhiều (creep): chừa thêm lề trong |
| **Vào keo (perfect binding)** | bội 8 hoặc 16 (thếp); > ~48 trang | gáy vuông, có chữ gáy; cần lề trong rộng (+3-6 mm) |
| **Khâu chỉ + keo (sewn)** | bội 16 (hoặc 8) | bền, mở phẳng, sách dày/ chất lượng |
| **Lò xo/ gáy xoắn** | bất kỳ (chẵn) | sổ tay, tài liệu; lề trong rộng cho lỗ |
| **Bìa cứng (hardcover)** | theo thếp; có gáy tròn/ vuông | chi phí cao, bìa bồi |
- `py scripts/layout.py signature --pages N [--type saddle|perfect --sig 16]` tính số trang cần làm tròn và **thứ tự ghép bản** của sách ghim.
- Nhà in chọn thếp theo **khổ máy và khổ giấy**: **hỏi nhà in số trang tối ưu trước khi chốt nội dung** để không dư trang trắng hoặc tốn giấy.
- Trang trắng cuối: dùng làm trang "Về tác giả", ghi chú, danh mục sách khác, thay vì để trống.

## Độ dày gáy và bìa trải phẳng
- Gáy ≈ (số trang ÷ 2) × độ dày một tờ + độ dày hai bìa. Độ dày tờ ≈ định lượng (g/m²) × độ xốp ÷ 1000 mm: offset ~1,1-1,3; couche ~0,9-1,0; giấy xốp (ví dụ bãi bằng) 1,5+.
- `py scripts/layout.py spine --pages 240 --gsm 80 --bulk 1.25 --board 2` ước tính; **luôn hỏi nhà in số độ dày thật của giấy đã chọn hoặc làm mẫu thử (dummy)** vì sai 1 mm làm lệch chữ gáy.
- **Bìa trải phẳng** = bìa sau + gáy + bìa trước + tràn lề 3 mm mỗi phía; bìa cứng thêm phần gập (15-20 mm tuỳ nhà in). Chữ gáy chỉ khi gáy >= ~5-6 mm; chữ đọc từ trên xuống ở sách Việt.
- Bìa sau: tóm tắt, giá/ mã vạch (do nhà xuất bản/ đơn vị phát hành cấp), thông tin nhà xuất bản: **không tự bịa**, người dùng cung cấp.
- Dùng `print-production` để thêm bleed, dấu cắt, hệ màu, kiểm file in cho bìa và ruột.

## Giấy và hoàn thiện (gợi ý)
- **Ruột sách chữ**: offset/ bãi bằng/ giấy xốp 60-80 gsm (xốp: nhẹ, dịu mắt); **sách ảnh/ tạp chí**: couche mờ/ bóng 100-150 gsm.
- **Bìa**: couche 250-300 gsm cán màng mờ/ bóng; bìa cứng bồi; có thể ép kim/ UV điểm (xem `print-production/references/finishing.md`).
- Chọn giấy theo ảnh/ chữ: giấy xốp thấm mực, ảnh mềm; giấy bóng cho màu rực; giấy mỏng lộ chữ mặt sau: chữ hai mặt thẳng hàng giúp giảm.
- **In thử** (proof) màu bìa và vài trang ruột; **mẫu giấy** (dummy trắng) xem độ dày, gáy, cảm giác.

## Xuất PDF
- **PDF ruột từ `layout.py build --pdf`** là bản dàn khổ thật (font nhúng, vector); dùng để duyệt, in thử khổ nhỏ, gửi nhà in có yêu cầu bleed riêng hoặc dán vào phần mềm khác.
- **Gửi nhà in**: nhiều nhà in cần PDF có **bleed 3 mm + dấu cắt**, ruột và bìa riêng, trang đơn (không ghép bản trừ khi yêu cầu), ảnh 300 ppi, màu CMYK/ Pantone: chuyển sang `print-production` (render_print.py) hoặc phần mềm dàn trang (InDesign/ Affinity/ Scribus) để xuất PDF/X.
- PDF chuyển từ Chromium xuất RGB; nhà in đổi sang CMYK; **kiểm màu trên bản in thử**; màu đen chữ nên là K 100 (không rich black cho chữ nhỏ).
- **Trang đơn vs ghép bản**: gửi **trang đơn thứ tự đọc** (1, 2, 3 ...); nhà in tự ghép bản (imposition); chỉ gửi bản đã ghép khi họ yêu cầu.
- **Ghi rõ thông số**: khổ thành phẩm, số trang, giấy, định lượng, kiểu đóng, bìa trải phẳng, số lượng.

## Soát bản in thử (proof)
1. **Chính tả và nội dung** (đọc to; người khác đọc); **tên riêng, số liệu, địa chỉ, giá**.
2. **Số trang và mục lục** khớp; chương mở trang phải; chú thích ảnh đúng ảnh.
3. **Tiêu đề, trang cuối chương, mồ côi/ góa phụ**; trang trắng không mong muốn.
4. **Ảnh**: độ nét, màu, bản quyền/ nguồn; ảnh sát gáy/ lề.
5. **Lề/ dấu cắt**: chữ cách mép cắt >= 5 mm; chữ sát gáy mất không?
6. **Bìa**: gáy khớp, chữ gáy giữa, mã vạch đọc được (nếu có), màu.
7. **Chữ nhỏ**: bảng, chú thích, dấu chồng, chữ đảo trắng trên nền: đủ đọc ở kích thước thật?
Ghi vấn đề thành danh sách đánh số trang/ vị trí; sửa một lượt rồi in thử lại phần bị ảnh hưởng.

## Ebook (EPUB) và PDF màn hình
- **EPUB reflow**: chữ tự tràn theo màn hình; **không** cố định lề/ ngắt trang như in; dùng thẻ ngữ nghĩa (h1-h3, p, blockquote, figure), CSS đơn giản; font nhúng có Việt đủ dấu; ảnh nén (<= 1500 px cạnh dài); mục lục điều hướng (nav).
- **EPUB bố cục cố định** cho sách ảnh/ thiếu nhi: nặng, tương thích kém; chỉ khi cần.
- **PDF màn hình**: khổ nhỏ (A5/ 6×9), chữ 11-12 pt, lề nhỏ hơn in, liên kết mục lục, dấu trang (bookmarks); nén ảnh 150-200 ppi.
- **Chuyển từ nguồn markdown**: dùng công cụ như Pandoc hoặc Calibre/ Sigil để tạo EPUB, kiểm bằng EPUBCheck và thử trên 2-3 đầu đọc (người dùng tự cài). `layout.py` tạo PDF; nó **không xuất EPUB**.
- **Truy cập**: văn bản chọn được (PDF có thẻ nếu cần), mô tả ảnh (alt), thứ tự đọc đúng, tương phản chữ >= 4,5:1, ngôn ngữ `vi`.

## Thủ tục xuất bản (không phải tư vấn pháp lý)
- Ở Việt Nam, xuất bản sách thường qua **nhà xuất bản** hoặc đơn vị liên kết có thẩm quyền; **mã ISBN, số đăng ký kế hoạch xuất bản, giấy phép xuất bản, nộp lưu chiểu** là thủ tục do nhà xuất bản/ cơ quan quản lý thực hiện. Skill này **không** tạo hay bịa các mã/ số này.
- **Bản quyền**: nội dung, ảnh, minh hoạ, font, trích dẫn phải có quyền dùng; ghi nguồn; xin phép trích dài; font OFL hoặc đã mua giấy phép phù hợp in ấn.
- **Ấn phẩm nội bộ/ tài liệu doanh nghiệp** có thể có quy định riêng (in nội bộ không kinh doanh): **người dùng xác nhận với đơn vị có thẩm quyền**.
- Trang bản quyền, mã vạch, thông tin nhà in/ nhà xuất bản: **người dùng cung cấp**; skill chỉ dàn.

## Lỗi hay gặp
1. Số trang không chia hết 4/ 8/ 16 → dư trang trắng hoặc tốn giấy.
2. Chữ sát gáy (lề trong quá nhỏ) với sách keo.
3. Chương không mở trang phải; trang trắng ngẫu nhiên.
4. Mục lục lệch số trang vì sửa sau.
5. Ảnh thấp độ phân giải, ảnh tràn không có bleed.
6. Gáy sai độ dày: chữ gáy lệch.
7. Justify tiếng Việt: sông trắng, khoảng cách từ không đều.
8. Gạch nối cuối dòng cho tiếng Việt.
9. Tiêu đề mục cuối trang, một dòng góa phụ.
10. Không in thử, không có mẫu giấy.
11. Dùng ảnh/ font không có quyền.
12. Tự điền ISBN/ giấy phép/ mã vạch giả.
