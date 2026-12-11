# Ứng dụng nhận diện

## Thứ tự làm (theo giá trị trên công sức)
1. **Logo + biến thể + favicon/avatar** (nền của mọi thứ).
2. **Danh thiếp** (kiểm tra hệ thống ở khổ nhỏ, in dễ).
3. **Bộ social**: avatar, ảnh bìa, 3 mẫu bài đăng (`social-visual-design`).
4. **Chữ ký email, tiêu đề tài liệu, slide mẫu**.
5. **Bao bì/ tem nhãn** (`packaging-design`).
6. **Văn phòng phẩm** (tiêu đề thư, phong bì, folder, hoá đơn, sổ).
7. **Biển hiệu, đồng phục, xe, trang trí cửa hàng**: sau cùng, chi phí cao.
8. **Web/landing** (`web-landing-design`) dùng `tokens.css`.

## Danh thiếp
| Mục | Giá trị |
|---|---|
| Khổ | 90 x 54 mm (VN), 85 x 55 (quốc tế); bleed 3 mm; an toàn 4-5 mm |
| Giấy | 300-400 gsm; mỹ thuật nếu ép kim/ dập nổi |
| Chữ | Tên >= 9 pt; chức danh 7-8 pt; liên hệ >= 7 pt; không chữ nhỏ hơn 6.5 pt |
| Nội dung | Tên, chức danh, 1-3 cách liên hệ (SĐT, email, web hoặc mạng xã hội), địa chỉ nếu cần; QR (>= 15-20 mm) khi hữu ích |
| Mặt sau | Logo + màu nền thương hiệu, hoặc họa tiết, hoặc thông tin ngôn ngữ thứ hai |
| Gia công | Bo góc 3 mm, ép kim nhỏ, dập nổi logo, UV chọn vùng; chỉ chọn một |
Template: `assets/business-card-template.html`; xuất bằng `print-production/scripts/render_print.py`.

## Văn phòng phẩm
| Món | Khổ | Gợi ý |
|---|---|---|
| Tiêu đề thư (letterhead) | A4 210 x 297 | Logo cách mép >= 15 mm; chừa 25 mm ở dưới cho chữ ký/footer; nội dung đặt font hệ thống (Word) dùng được |
| Phong bì | DL 110 x 220, C5 162 x 229 | Logo mặt trước góc trái trên; địa chỉ ở dưới |
| Folder | A4 + gáy | Túi 80-100 mm, danh thiếp khe |
| Sổ, bìa thư | A5, A6 | Ép kim logo, ruy băng theo màu nhấn |
| Hoá đơn/ phiếu | A5/A4 | Nền trắng, logo nhỏ, bảng rõ; thiết kế theo luật hoá đơn (đơn vị kế toán/ pháp lý xác nhận) |
| Thẻ nhân viên | 54 x 86 | Logo, tên, mã, ảnh |

## Mạng xã hội
- Avatar: biểu tượng riêng (không wordmark) trên nền màu chủ đạo, trong vòng tròn an toàn (chừa 15% mép).
- Ảnh bìa: logo/ tagline trong vùng an toàn từng nền tảng (xem `social-visual-design/references/sizes.md`).
- 3 mẫu bài đăng: **thông báo**, **trích dẫn**, **sản phẩm**; cùng lưới, logo, kiểu chữ; chỉ đổi nội dung.
- Highlight/ icon story: một bộ icon cùng nét.

## Email và tài liệu số
- Chữ ký email: tên, chức danh, 2 liên hệ, logo nhỏ (<= 150 x 50 px, tệp nhẹ), không ảnh lớn.
- Slide: nền sáng hoặc tối + màu chủ đạo; tiêu đề font display, nội dung font body; trang bìa, chương, nội dung, kết (4 layout).
- Báo giá/hợp đồng: tiêu đề thư + bảng; font dự phòng dùng được trên Word.

## Bao bì
Dùng hệ màu, chữ, họa tiết của thương hiệu; biến thể sản phẩm đổi màu phụ. Quy trình ở `packaging-design`. Lưu ý màu in và chất liệu làm màu đổi.

## Biển hiệu, môi trường
- Bảng hiệu: kích thước thật + khoảng nhìn; logo đủ lớn; tương phản cao; ánh sáng ban đêm (đèn hắt hay hộp đèn: màu LED đổi màu).
- Đồng phục: logo thêu/ in chuyển nhiệt; chi tiết >= 1 mm; số màu giới hạn (chỉ 1-2 màu để thêu).
- Cửa hàng: bảng màu + vật liệu + họa tiết; nội thất hợp cá tính; ánh sáng nhất quán.
Những mục này cần nhà thầu; skill chỉ đưa ra bản vẽ ý và thông số, không thay bản vẽ kỹ thuật.

## Brand guideline: cấu trúc trang
1. Bìa + câu định vị.
2. Câu chuyện, giá trị, cá tính, giọng nói.
3. Logo: chính, biến thể, vùng trống, cỡ nhỏ nhất, **không được làm**.
4. Màu: bảng, vai trò, HEX/RGB/CMYK/Pantone, **tỉ lệ sử dụng**, ma trận tương phản.
5. Chữ: font, thang cỡ, ví dụ tiếng Việt, quy tắc.
6. Họa tiết, ảnh, minh hoạ, icon.
7. Ứng dụng: danh thiếp, văn phòng phẩm, social, bao bì (ảnh ghép).
8. Tài nguyên tải về, liên hệ.
Độ dài: 8-20 trang; **hình nhiều hơn chữ**; mỗi quy tắc có ví dụ đúng/sai.

## Bàn giao và duy trì
- Thư mục: `01-logo/`, `02-mau-chu/`, `03-ung-dung/`, `04-guideline/`, `tokens.css`.
- Phiên bản hoá (`v1.0`, ngày), ghi thay đổi.
- Người chịu trách nhiệm nhận diện: ai duyệt thiết kế mới.
- Nhắc người dùng: tra cứu/ đăng ký nhãn hiệu; lưu file gốc (SVG, font); kiểm giấy phép.
