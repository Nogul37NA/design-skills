# Sản xuất, ebook và bàn giao

Chi tiết về hồ sơ màu, tách màu, PDF in: skill `print-production`. Phần này chỉ nêu điều riêng của bìa sách.

## Hỏi nhà in trước khi dựng tệp
- **Số gáy** cho đúng số trang và loại giấy ruột; khuôn bìa của họ (nhất là bìa cứng, bìa có tai).
- Tràn lề (3 hay 5 mm), dấu cắt, dấu gấp.
- Hồ sơ màu và chuẩn PDF (thường PDF/X, CMYK); tổng lượng mực tối đa.
- Giấy bìa, gia công có sẵn, cách nộp lớp gia công.
- Có bản in thử (proof) không, thời gian, số lượng tối thiểu.

## Giấy bìa
| Loại | Định lượng | Ghi chú |
|---|---|---|
| Ivory/ bristol (một mặt tráng) | 230-300 g/m² | phổ biến cho bìa mềm; mặt tráng in ngoài |
| Couché | 250-300 g/m² | màu tươi, cần cán màng để khỏi nứt gấp |
| Giấy mỹ thuật có vân/ kraft | 220-300 g/m² | chất cảm tay; màu in trầm hơn, ảnh kém nét |
| Carton bọc (bìa cứng) | carton 2-3 mm + tờ bọc 128-157 g/m² | |
- Chiều thớ giấy song song gáy để bìa không vênh - việc của nhà in, nhưng nên hỏi.

## Gia công
| Kỹ thuật | Hiệu ứng | Lưu ý thiết kế |
|---|---|---|
| Cán màng mờ | dịu, sang; màu trầm đi một chút | nền đậm dễ lộ vân tay -> màng mờ chống xước/ mịn |
| Cán màng bóng | màu rực, bền | dễ chói dưới đèn |
| Phủ UV định hình (spot UV) | bóng nổi từng vùng trên nền mờ | lớp riêng, màu đặc 100%; nét >= 0,5 pt; tránh chữ nhỏ; lệch ±0,3-0,5 mm |
| Ép kim (nhũ vàng, bạc, màu) | ánh kim | lớp riêng vector; nét >= 0,3-0,5 mm; không ép trên chi tiết li ti; không ép qua đường gấp |
| Dập nổi/ dập chìm | khối nổi theo hình | cần khuôn; hình đơn giản, đủ lớn; mặt trong bìa thấy vết |
| Bế hình (cửa sổ) | lộ lớp trong | cách mép và gáy >= 10 mm; tăng chi phí |
| Mực pha (Pantone), mực kim loại | màu ngoài dải CMYK | thêm một bản in |
- Mỗi gia công = một lớp/ tệp riêng, cùng khổ, có tên rõ ("UV", "Ep kim"), kèm bản xem ghép.
- Gia công tăng chi phí và thời gian; ghi là **tuỳ chọn** nếu ngân sách chưa chốt.
- Cán màng trước, ép kim/ UV sau; đường gấp gáy cần cấn (rãnh) để không nứt màng.

## Tệp in
- Một PDF trải bìa đúng khổ **gồm tràn lề**, có dấu cắt và dấu gấp nằm ngoài vùng tràn (hoặc theo yêu cầu nhà in).
- CMYK theo hồ sơ nhà in; ảnh >= 300 ppi ở cỡ in; nét mảnh >= 0,25 pt.
- Chữ đen nhỏ: K100, in đè. Nền đen lớn: đen giàu (ví dụ C60 M40 Y40 K100 - theo nhà in), không dùng cho chữ nhỏ.
- Chữ nhúng phông hoặc chuyển thành đường nét; mã vạch là vector, K100.
- Không để chữ trắng nhỏ có chân mảnh trên nền 4 màu (dễ lệch chồng màu).
- `bookcover.py build` xuất PDF RGB không dấu cắt: dùng để duyệt bố cục; tệp in cuối cần xử lý tiếp.
- Luôn **in thử cỡ thật**, cắt, gấp theo gáy, bọc lên một cuốn cùng khổ và độ dày; xem ở ánh sáng thường.

## Bìa ebook và ảnh bán hàng
- Chỉ bìa 1, **không tràn lề, không gáy**; RGB (sRGB), JPG chất lượng cao hoặc PNG.
- Tỉ lệ thường dùng 1:1,5 đến 1:1,6 (ví dụ 1600 x 2560 px); mỗi nền tảng có yêu cầu riêng - kiểm hướng dẫn hiện hành của nơi phát hành.
- Kiểm ở cỡ rất nhỏ (60-160 px) và trên nền trắng lẫn nền tối; trên máy đọc mực điện tử bìa hiện **thang xám** - tương phản sáng tối phải đủ.
- Bìa trắng: thêm viền 1 px xám nhạt để không tan vào nền trang.
- Ảnh cho sàn: bìa 1 phẳng (ảnh chính) + mockup 3D + ảnh bìa 4 + vài trang ruột.
- `thumb.png` từ `build` là bìa 1 rộng 160 px để thử nhanh.

## Mockup
- Dùng để trình và quảng bá: sách đứng nghiêng thấy gáy, sách nằm, chồng sách, tay cầm.
- Độ dày gáy trong mockup phải đúng thật - mockup gáy dày cho sách 80 trang là đánh lừa.
- Mockup không thay bản in thử. Dựng 3D: skill `3d-design`.

## Bàn giao
- PDF in + các lớp gia công + bản xem ghép (JPG) + tệp nguồn + phông (theo giấy phép) + ảnh gốc.
- Bìa ebook, ảnh bìa các cỡ cho sàn, mockup.
- Phiếu quy cách: khổ, số trang, gáy (ghi nguồn số gáy), giấy bìa, gia công, màu, số lượng.
- Bảng quy cách bộ sách (nếu là series).
- Giấy tờ quyền sử dụng ảnh/ minh hoạ/ phông.

## Lỗi thường gặp
- Chốt bìa trước khi chốt số trang -> gáy sai, chữ gáy trèo sang bìa.
- Tự ước lượng gáy, không hỏi nhà in.
- Chữ/ logo sát mép cắt hoặc sát gáy; khung viền sát mép (lệch cắt lộ ngay).
- Màu gáy khác hẳn hai bìa, không kéo lấn -> lệch gấp thành vạch.
- Tên sách đẹp ở cỡ thật nhưng mất hút ở ảnh thu nhỏ.
- Mã vạch trên nền màu/ bị thu quá nhỏ -> không quét được.
- Ảnh 72 ppi lấy từ web; ảnh không có quyền in thương mại.
- Chữ in hoa có dấu bị cắt đầu, dấu chạm dòng trên.
- Màu rực trên màn hình, xỉn khi in vì không xem trước ở CMYK.
- Lời bìa 4 dài kín mặt, cỡ 7 pt.
- Bìa "đẹp" nhưng sai thể loại.
- Quên bìa ebook, quên bản thang xám.
