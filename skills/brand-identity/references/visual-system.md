# Hệ thống hình ảnh

Chi tiết nền về màu, chữ, lưới: `design-foundations/references/{color,typography,layout-tokens}.md`. Ở đây chỉ là phần riêng cho thương hiệu.

## Hệ màu thương hiệu
Cấu trúc (6-8 màu là đủ):
| Vai trò | Số lượng | Ghi chú |
|---|---|---|
| Chủ đạo (primary) | 1 | Nhận diện, ~30% diện tích |
| Nhấn (accent) | 1 (tối đa 2) | Nút, điểm nhìn, ~10% |
| Nền (neutral sáng) | 1-2 | Kem/ trắng ngà thường ấm hơn trắng tinh, ~60% |
| Chữ (neutral tối) | 1-2 | Gần đen có sắc, không #000 thuần |
| Chức năng | 0-3 | Thành công, cảnh báo, lỗi: chỉ cho giao diện |
- Định nghĩa **tông** của từng màu bằng HEX; thêm bậc sáng/tối (bậc 100-900) cho giao diện nếu cần.
- **Kiểm tương phản bằng script** (`brand_kit.py`): mọi cặp chữ/nền dùng thật >= 4,5:1; chữ lớn (>= 24 px hoặc 18,66 px đậm) >= 3:1; màu nhấn dùng cho chữ nhỏ phải đạt.
- **Màu in**: ghi CMYK gần đúng + Pantone gần nhất; chỉ định **màu nào là chuẩn** (thường: màu in chuẩn cho nhận diện in, HEX cho số). Thử in màu chủ đạo.
- Không dùng quá 3 màu bão hoà trong một thiết kế; màu thứ 4 trở đi chỉ ở minh hoạ.
- Dark mode (nếu có giao diện): màu nền tối có sắc thương hiệu, không đảo thuần tuý; giảm độ bão hoà màu nhấn.

## Hệ chữ
- **Tối đa 2 family**: một cho tiêu đề (hoặc display), một cho nội dung. Có thể 1 family nhiều weight.
- Tiếng Việt: kiểm "Ắ Ệ Ữ Ợ Ẳ ấ ệ ữ ợ ẳ" ở các weight dùng; font có subset `vietnamese`.
- Logo font khác font hệ thống? Ghi rõ: logo là hình, **font thương hiệu** chỉ cho chữ khác.
- Thang chữ: 5-7 cấp (display, h1, h2, h3, body, nhỏ, nhãn); tỉ lệ 1.2-1.333; body >= 16 px web / 9-10 pt in; line-height 1.4-1.6 body, 1.1-1.25 tiêu đề (tiếng Việt không dưới 1.1).
- Giấy phép: ưu tiên font mở (Google Fonts, SIL OFL) cho web/in; font trả phí cần giấy phép thương mại và (web) giấy phép nhúng.
- Cặp font hay dùng: serif tương phản (Playfair Display) + sans trung tính (Be Vietnam Pro); sans hình học + mono; serif cổ + sans nhân văn. Chọn theo cá tính, không theo mốt.

## Họa tiết, hình ảnh, icon
- **Họa tiết thương hiệu**: một hình lặp lại hoặc một quy tắc (đường cong, chấm, sọc, khối). Dùng làm nền bao bì, bìa, nền social. Giảm độ mờ khi dưới chữ.
- **Phong cách ảnh**: ánh sáng (tự nhiên/ studio), tông (ấm/ lạnh), bố cục (cận cảnh/ rộng), chủ thể (người/ sản phẩm). Viết 5 quy tắc và 3 ví dụ "không nên".
- **Minh hoạ**: một phong cách (nét, phẳng, ảnh cắt dán), cùng độ dày nét, cùng bảng màu.
- **Icon**: một bộ cùng lưới (24 px), cùng độ dày nét (1.5-2 px), cùng kiểu đầu nét; không trộn nhiều bộ.
- **Nguồn**: tự vẽ SVG, ảnh do người dùng chụp/mua giấy phép; không lấy ảnh/icon không rõ bản quyền.

## Lưới và khoảng cách
- Đơn vị cơ sở 8 px (4 px cho chi tiết nhỏ); in dùng mm (2/4/8 mm).
- Bán kính bo: **một hoặc hai giá trị** cho cả hệ (ví dụ 4 px và 999 px).
- Bóng đổ: tối đa 1 kiểu; hoặc không dùng (nhận diện phẳng).
- Đường viền: 1 độ dày chuẩn (1 px, 0.25 pt in).

## Token (tokens.css)
`brand_kit.py` sinh:
```css
:root{
  --color-primary:#...; --color-accent:#...; --color-bg:#...; --color-text:#...;
  --font-display:"..."; --font-body:"...";
  --radius:...; --space-1:4px; --space-2:8px; ...
}
```
Mọi skill khác (web, social, event, bao bì) nên đọc từ file này thay vì tự nhập màu.

## Quy tắc chồng logo + hình
- Logo trên ảnh: dùng phiên bản đảo/một màu + lớp phủ đảm bảo tương phản >= 3:1 ở vùng logo.
- Logo trên màu chủ đạo: dùng bản đảo (trắng/kem).
- Không đặt logo chính lên họa tiết dày; tạo ô nền đặc.

## Kiểm tra hệ thống
1. Che logo: còn nhận ra màu + chữ + họa tiết?
2. Đặt 5 ứng dụng cạnh nhau: nhận ra cùng bộ?
3. Chuyển đen trắng: phân cấp còn đọc được?
4. Mọi cặp chữ/nền đạt tương phản (xem `contrast.txt`).
5. Hệ có "một ý chính" hay nhiều ý rời rạc?
