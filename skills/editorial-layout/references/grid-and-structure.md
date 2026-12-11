# Khổ, lưới và cấu trúc ấn phẩm

## Khổ thường gặp (mm, rộng × cao)
| Ấn phẩm | Khổ gợi ý | Ghi chú |
|---|---|---|
| Sách văn học/ sách thường | 130×200, 140×205, 145×205, 148×210 (A5) | nhà in ở Việt Nam hay dùng 13×20,5; 14,5×20,5; 16×24 |
| Sách tham khảo/ giáo trình | 160×240, 170×240, 176×250 (B5), 190×260 | cột phụ/ chú thích bên lề |
| Sách ảnh/ catalogue | 210×210, 210×280, 230×300, 297×210 (ngang) | nhiều ảnh, lưới nhiều cột |
| Tạp chí | 210×280, 230×300, 205×275 | 2-3 cột, tiêu đề mạnh |
| Báo cáo/ tài liệu | A4 210×297 | một cột + cột bên, hoặc hai cột |
| Brochure/ tờ gấp | A4 gấp ba (99×210 mỗi mặt), A5 | xem `print-production` cho khuôn gấp |
| Ebook/ PDF màn hình | 6×9 in, A5 dọc, hoặc tỉ lệ 3:4 | chữ lớn hơn |
- Chọn khổ theo **khổ giấy cắt không phí** của nhà in (hỏi trước); khổ đặc biệt tăng chi phí.
- Khổ dọc cho chữ; ngang/ vuông cho ảnh; **tỉ lệ 2:3 hoặc 1:√2** dễ hài hoà.

## Lề và lưới
**Lề**: lề trong (gáy) < lề trên < lề ngoài < lề dưới là trật tự cổ điển (nhìn hai trang đối diện như một khối). `layout.py grid` có hai thước:
- `--canon vandegraaf`: lề trong 1/9 chiều rộng, lề trên 1/9 chiều cao, lề ngoài 2/9 chiều rộng, lề dưới 2/9 chiều cao (vùng chữ ~67%).
- `--canon tschichold`: tỉ lệ 2:3:4:6 (trong : trên : ngoài : dưới).
- Lề thực dụng cho khổ A5: trên 18-20, ngoài 18-22, dưới 22-26, trong 16-20 mm. **Sách dày** (> 300 trang) tăng lề trong 3-6 mm (phần ăn vào gáy keo).
- Báo cáo A4: lề ngoài hẹp 15-20 mm nhưng chừa cột bên (ghi chú/ số liệu) 40-55 mm nếu cần.
- **Lề an toàn** cho ghim/ keo/ khâu: chữ không sát gáy; ảnh tràn qua gáy cần chừa phần mất.

**Lưới cột**
- Chia vùng chữ thành 2-6 cột bằng nhau, **rãnh 4-6 mm**. 6 cột cho nhiều cấu hình (6; 3+3; 2+4; 2+2+2).
- Một lưới dùng suốt; đổi cấu hình cột theo nội dung (chữ 1 cột; ảnh 2-4 cột).
- **Module** (chia thêm hàng): cho catalogue, tạp chí ảnh; hàng cao bội đường cơ sở.
- **Đường cơ sở**: line-height làm đơn vị dọc; vùng chữ cao = bội nguyên của đơn vị (layout.py tính số dòng/ trang và độ dư).
- **Thước vàng**: lề ngoài lớn dành chỗ chú thích bên lề, số trang, ghi chú nhỏ.

## Trang đối diện (spread) và nhịp
- **Thiết kế theo cặp trang**, không từng trang. Xem hai trang cạnh nhau (bắt đầu từ trang trái 2-3, 4-5...; trang 1 là trang phải đứng một mình).
- **Nhịp**: xen **trang thở** (nhiều khoảng trắng, mở chương, trích dẫn), **trang chữ**, **trang ảnh**. Tránh nhiều trang cùng một cấu hình liên tục.
- **Điểm nhìn đầu tiên** mỗi spread (một ảnh/ tiêu đề/ khối màu), rồi dẫn mắt xuống.
- **Khoảng trắng chủ động**: dành cho mở chương, giữa phần; không nhồi cho đủ trang, cũng không để trống vì thiếu nội dung.
- **Thang tỉ lệ**: ảnh lớn - vừa - nhỏ (3:2:1); ảnh nhỏ cạnh ảnh lớn giúp có nhịp.

## Cấu trúc sách
Thứ tự phổ biến (trang phải = lẻ):
1. **Trang tên rút gọn** (half title, tuỳ chọn), 2. trống, 3. **Trang tên sách** (tên, tác giả, nhà xuất bản), 4. **Trang bản quyền** (sau trang tên: thông tin xuất bản, bản quyền, in tại), 5. **Lời tựa/ lời giới thiệu**, 6. **Mục lục**, rồi **chương** (mở trang phải), cuối: **phụ lục**, **tài liệu tham khảo**, **chỉ mục**, **lời cảm ơn**, **về tác giả**, **trang cuối**.
- **Chương mở trang phải** (recto); trang trái trước đó có thể trắng.
- **Trang bản quyền**: nội dung theo nhà xuất bản (tên đơn vị, năm, ISBN do nhà xuất bản cấp, số đăng ký/ giấy phép, nơi in): **không tự bịa**, người dùng cung cấp/ xác nhận.
- **Mục lục**: số trang khớp thực tế (layout.py tự đếm); chỉ 1-2 cấp.
- **Trang không in số**: trang đầu sách, mở chương, trang trắng.

## Cấu trúc tạp chí và báo cáo
- **Tạp chí**: bìa; mục lục + lời toà soạn; bài chủ đề (mở bằng ảnh lớn/ tiêu đề lớn, trích dẫn nổi, khung bên); chuyên mục cố định (vị trí quen thuộc); quảng cáo (nếu có); trang cuối. Mỗi bài có **mở bài** (tiêu đề + sapô + ảnh), **thân** (hai-ba cột), **kết**.
- **Báo cáo thường niên/ tài liệu**: bìa, mục lục, thư ngỏ, tóm tắt điều hành, các phần số liệu (biểu đồ + bình luận), phụ lục. Mỗi phần mở bằng **trang tóm tắt** (kết luận chính), số liệu nổi bật dạng "số lớn".
- **Catalogue/ lookbook**: lưới module đều, mỗi sản phẩm: ảnh, tên, mô tả ngắn, giá/ mã; ảnh nhất quán (nền, ánh sáng, tỉ lệ); trang giới thiệu chủ đề; mã/ giá căn phải bảng; xem `packaging-design` nếu có nhãn sản phẩm.

## Trang mở chương và đầu trang
- **Mở chương**: số chương nhỏ (nhãn), tiêu đề lớn, khoảng trắng lớn phía trên (~1/4-1/3 trang), một đường nhấn nhỏ; có thể có lời đề từ (epigraph) nghiêng, cỡ nhỏ, căn phải.
- **layout.py**: `opener: "page"` (tựa chương một trang riêng, text bắt đầu trang kế) là mặc định cho sách có đầu trang chạy; `opener: "inline"` tựa + chữ chung trang (đầu trang vẫn hiện, do giới hạn Chromium).
- **Đầu trang chạy**: trang trái = tên sách, trang phải = tên chương; chữ nghiêng 8-8,5 pt, xám vừa đủ; **không** hiện ở trang mở chương/ trang trắng.
- **Số trang**: ngoài lề dưới (outer) hoặc giữa dưới; 8-9 pt; số lẻ bên phải. Báo cáo thường đặt số ngoài lề kèm tên phần.

## Ảnh trong trang
- **Độ phân giải** >= 300 ppi ở kích thước in; ảnh tràn lề cần bleed 3 mm (xuất bằng `print-production`).
- **Kích thước chuẩn**: một cột / hai cột / tràn trang; **canh theo lưới** (cạnh ảnh trùng cạnh cột); tỉ lệ cắt nhất quán (3:2, 4:3, 1:1).
- **Chú thích** đi liền ảnh; **nguồn/ tác giả ảnh** ghi rõ; ảnh có quyền sử dụng (tự chụp, được cấp phép, nguồn mở có ghi).
- **Ảnh và chữ**: không chữ trên ảnh nếu không có lớp phủ; tránh ảnh nhảy trang giữa chương (`break-inside: avoid`); ảnh người nhìn **vào** trang, không nhìn ra mép.
- **Nhất quán màu**: chỉnh tông ảnh về cùng nhiệt độ; RGB→CMYK cuối cùng do nhà in/ quy trình `print-production`.
- **Ảnh tràn qua gáy** (spread): tránh mặt người/ chi tiết quan trọng đúng gáy.

## Mẫu bố cục tạp chí (gợi ý)
| Mẫu | Mô tả |
|---|---|
| **Mở bài lớn** | Ảnh lớn tràn hai trang, tiêu đề lấn lên ảnh (lớp phủ), sapô một cột |
| **Hai cột + trích dẫn nổi** | thân 2 cột, một trích dẫn nổi xuyên cột giữa trang, ảnh một cột |
| **Ảnh bên lề** | cột chữ rộng, cột ảnh/ chú thích hẹp bên lề |
| **Phỏng vấn (Q&A)** | câu hỏi đậm/ màu nhấn, câu trả lời thường; tên người nói rõ |
| **Số liệu/ infographic** | lưới ô số lớn (3-4), một biểu đồ chính; xem `dataviz` |
| **Danh mục (listicle)** | số lớn + tiêu đề + 1-2 câu + ảnh nhỏ, lặp |
| **Chuyên mục** | khung cố định (mũ trang, tên chuyên mục) để người đọc nhận ra |

## Ebook/ đọc màn hình (tóm tắt)
- Chữ **reflow** (EPUB) khác bố cục cố định (PDF); PDF khổ thân thiện màn hình (A5, 6×9) cỡ chữ 11-12 pt.
- Mục lục điều hướng, liên kết nội bộ; ảnh nén; font nhúng đủ dấu.
- Chi tiết: `production-ebook.md`.
