# Chữ tiếng Việt: dấu, font, Unicode

## Cấu tạo chữ Việt
- **29 chữ cái** (a ă â b c d đ e ê g h i k l m n o ô ơ p q r s t u ư v x y) + 5 dấu thanh (sắc ` ́`, huyền ` ̀`, hỏi ` ̉`, ngã ` ̃`, nặng ` ̣`).
- **Dấu phụ trên chữ**: mũ (â ê ô), móc/ trăng (ă), râu (ơ ư), gạch ngang (đ). Dấu thanh đặt **lên trên** (sắc, huyền, hỏi, ngã) hoặc **dưới** (nặng).
- **Dấu chồng** (tổ hợp mũ/ trăng/ râu + thanh): "ấ ầ ẩ ẫ ậ", "ắ ằ ẳ ẵ ặ", "ế ề ể ễ ệ", "ố ồ ổ ỗ ộ", "ớ ờ ở ỡ ợ", "ứ ừ ử ữ ự". Đây là ca khó nhất khi xếp chữ: cao hơn chữ không dấu 1.5-2 lần.
- Tổng ký tự chữ cái có dấu cần kiểm: **93 thường + 93 hoa = 186** (script `typetool.py vncheck`).

## Tiêu chí chọn font cho tiếng Việt
1. **Đủ glyph** (186 ký tự); kiểm bằng `vncheck`, không tin mô tả "hỗ trợ Latin Extended".
2. **Dấu đặt đúng**: dấu mũ và thanh không chạm nhau, dấu nặng dưới không dính baseline kế tiếp, dấu móc/râu (ơ, ư) rõ.
3. **Chiều cao dấu hợp lý**: dấu của chữ hoa không vượt quá ascender nhiều; chồng hai dấu vẫn đọc được ở cỡ nhỏ.
4. **Có nhiều weight** (400/500/700 tối thiểu) và italic nếu cần; italic có đủ dấu không.
5. **Dễ đọc ở cỡ nhỏ**: x-height vừa, khoảng cách chữ rộng đủ.
6. **Giấy phép** phù hợp mục đích (OFL, thương mại).
7. **Nạp web nhẹ**: có WOFF2, subset `vietnamese` (Google Fonts đã có).
Font thiết kế riêng cho tiếng Việt thường tốt nhất: **Be Vietnam Pro** (sans), **Playfair Display** (có subset vietnamese; dùng cỡ lớn), **Inter**, **Noto Sans/ Noto Serif**, **Source Serif 4**, **Lora**, **Montserrat**, **Manrope**, **Plus Jakarta Sans** (đã liệt kê ở `design-foundations/references/typography.md`). Luôn **xác nhận từng weight** bằng `vncheck` hoặc trang Google Fonts.
Nhiều font display/ viết tay/ pixel (Bauhaus 93, Agency FB, Press Start 2P, nhiều font script) **không đủ dấu**: luôn kiểm.

## Line-height, khoảng cách cho dấu
| Ngữ cảnh | Line-height | Ghi chú |
|---|---|---|
| Display một dòng, cỡ lớn | 1.0-1.15 | Chỉ khi một dòng hoặc font có dấu thấp; thêm `padding-top` 0.05-0.12em |
| Tiêu đề nhiều dòng | **1.15-1.25** | Không dưới 1.1: dấu dòng dưới chạm chân dòng trên |
| Tiêu đề nhỏ | 1.25-1.35 | |
| Thân bài | 1.5-1.65 | |
| Chữ hoa (ALL CAPS) | 1.3-1.5 | Dấu chồng cần rộng hơn chữ thường |
| Chữ nhỏ/ caption | 1.4-1.5 | |
- **Không `overflow:hidden`** sát chữ (web) hoặc khung cắt vừa hàng chữ (poster): dấu bị xén.
- **Padding trên** dòng đầu của khối: `padding-top: 0.1em` cho chữ hoa có dấu.
- **Letter-spacing**: tiêu đề lớn -0.01 đến -0.02em (không âm hơn); chữ hoa nhãn +0.08 đến +0.14em.
- **Căn dọc trong nút/ thanh**: font có dấu cao làm chữ lệch lên; dùng `padding` đều, kiểm bằng mắt trên "Ắ" và "g/y".

## Chữ hoa
- Chữ hoa tiếng Việt có dấu **cao**: cần cỡ và line-height lớn hơn.
- Dùng `text-transform: uppercase` chuyển đúng dấu ("ế" -> "Ế") nếu font có glyph hoa; kiểm với chữ như "ơ" -> "Ơ".
- Với tiêu đề dài, ưu tiên viết hoa chữ đầu (Sentence case) thay vì ALL CAPS: dễ đọc hơn.
- Tên riêng: viết hoa mỗi tiếng ("Nguyễn Thị Thuỷ Tiên"); chú ý chính tả "Thuỷ/ Thủy" (cả hai dùng ở VN; chọn theo yêu cầu người dùng và nhất quán).

## Kerning và khoảng cách
- Cặp hay gặp: **Vi Ví Việt, To Tơ Tô, Yo Ya, Ty Th, Lê Lề, Tr, Wa, AV, AT, Ho**; với chữ có dấu hoa: kiểm khoảng giữa dấu và chữ lân cận (dấu của chữ này không chạm chữ kia).
- Chữ có dấu **kerning thường kém** hơn chữ không dấu: font có thể kern "Vi" nhưng không kern "Vì". Kiểm cặp thật từ nội dung dự án.
- Logo: kerning thủ công (xem `lettering.md`).

## Unicode và dữ liệu
- **NFC** (dấu dựng sẵn: "ế" = 1 mã) là chuẩn nên lưu; **NFD** (tách "e" + dấu mũ + dấu sắc) làm lỗi tìm kiếm, so sánh, đôi khi lỗi hiển thị.
- Chuẩn hoá: Python `unicodedata.normalize("NFC", s)`; JS `s.normalize("NFC")`.
- Lỗi hay gặp: sao chép từ Word/ PDF làm hiện "ê ́" tách rời; kiểu gõ cũ (VNI/ TCVN3/ VISCII) hiển thị ký tự lạ -> chuyển Unicode.
- Đặt `lang="vi"` trên `<html>` (ảnh hưởng chọn glyph theo ngôn ngữ, ngắt dòng, đọc màn hình).
- Sắp xếp, tìm kiếm: dùng `localeCompare('vi')` hoặc bỏ dấu có kiểm soát; không so sánh byte.

## Ngắt dòng, căn lề, gạch nối
- Tiếng Việt: từ **đơn âm tiết**, ngắt dòng ở khoảng trắng; **không gạch nối** ("hyphens: none").
- Căn đều hai bên (`justify`) tạo khoảng trống xấu với từ ngắn: ưu tiên căn trái.
- Tránh "mồ côi" (một từ trên dòng cuối): `text-wrap: balance` (tiêu đề), `text-wrap: pretty` (đoạn).
- Ngắt đừng tách "Quận | 1", "ngày | 20/12", "TP. | Hồ Chí Minh": dùng khoảng trắng không ngắt (U+00A0) cho cụm cố định.
- Độ dài dòng 45-75 ký tự (thân); dòng quá dài hay quá ngắn đều mệt mắt.

## Số, tiền, ngày
- Dấu phân cách hàng nghìn **dấu chấm**, thập phân **dấu phẩy**: "1.250.000đ", "3,5 kg". (Chọn một kiểu và nhất quán; tài liệu quốc tế có thể dùng kiểu khác: ghi rõ.)
- Đơn vị tiền: "đ", "₫", "VNĐ", "VND"; đặt **sau số**, cách nhau hay không: nhất quán.
- Ngày: "20/12/2026" hoặc "20.12.2026" hoặc "ngày 20 tháng 12 năm 2026"; giờ: "18:00" hoặc "18 giờ".
- Số điện thoại: nhóm 4-3-3: "0900 000 000" hoặc 3-3-4 "090 000 0000"; dùng **chữ số lining** (đều chiều cao) cho bảng; **chữ số oldstyle** chỉ cho đoạn văn.
- Số tabular (`font-variant-numeric: tabular-nums`) cho bảng giá để cột thẳng hàng.

## Dự phòng font (fallback stack)
```css
font-family: "Be Vietnam Pro", "Inter", system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, "Noto Sans", sans-serif;
```
- Fallback phải **đủ dấu tiếng Việt**: Segoe UI, Arial, Roboto, Noto Sans đều đủ; font hệ thống khác có thể thiếu: kiểm.
- Serif: `"Playfair Display", Georgia, "Times New Roman", serif`.
- Đặt `size-adjust`/ `ascent-override` cho font dự phòng nếu muốn tránh nhảy bố cục khi tải font.

## Lỗi hay gặp
1. Font thiếu glyph: dấu "Ắ" hiện ở font khác, nhìn lệch.
2. Dấu bị xén do `overflow:hidden` hoặc line-height quá thấp.
3. Dấu chồng chạm chữ dòng trên trong tiêu đề nhiều dòng.
4. Dùng NFD (tách dấu) gây lệch khi in hoặc hiển thị.
5. Chữ hoa nhỏ cỡ nhỏ khó đọc: tăng cỡ, giãn chữ.
6. Chữ viết tay cho thông tin quan trọng (SĐT, địa chỉ): khó đọc.
7. Không kiểm "Thuỷ/ Thủy" và "òa/ oà": chính tả không nhất quán trong cùng văn bản.
8. Gạch nối cuối dòng trong tiếng Việt (sai).
9. Chữ trắng trên nền ảnh cỡ nhỏ: dấu mờ, nhoè.
10. Font display không có dấu dùng cho tiêu đề tiếng Việt.
