# Chọn ảnh, hậu kỳ, giao ảnh, quyền

## Chọn ảnh
1. **Loại kỹ thuật**: mất nét, nhắm mắt, nhoè, phơi sáng hỏng.
2. **Theo shot list**: mỗi shot chọn 1-3 ứng viên; ảnh "đẹp nhưng ngoài danh sách" là phần thêm, không thay shot bắt buộc.
3. **Kiểm khung cắt**: `py scripts/photo.py contact thu_muc --ratios 1:1,4:5,9:16 --png` - ảnh có còn đẹp khi cắt cho từng kênh?
4. **Xem cả bộ**: đặt các ảnh chọn cạnh nhau, loại ảnh lệch tinh thần/ màu.
5. Gửi khách contact sheet có số thứ tự; khách chọn theo số; ghi lại lựa chọn và số lượng hậu kỳ trong gói.
- Chấm sao: 1 loại, 3 dùng được, 5 chọn chính (Lightroom/ Capture One/ Bridge dùng cùng thang).

## Hướng dẫn hậu kỳ (gửi người retouch)
| Mục | Được làm | Không làm |
|---|---|---|
| Sản phẩm | xoá bụi, xơ, vết keo, vết xước do vận chuyển; làm thẳng nhãn; chỉnh màu đúng mẫu | đổi hình dáng, kích thước, màu khác thực tế; thêm tính năng không có |
| Da người | xoá mụn, vết tạm thời, giảm quầng mắt nhẹ; giữ kết cấu da | làm mịn nhựa, đổi dáng người, bóp eo, kéo chân, đổi màu da |
| Thực phẩm | xoá vụn thừa, cân màu ngon mắt | thêm thành phần không có trong món bán |
| Nền | làm sạch, tách nền trắng TMĐT, nối nền | ghép bối cảnh gây hiểu sai nơi chốn/ quy mô |
| Ghép | thay trời, ghép nhiều phơi sáng, chồng nét - khi phục vụ hình ảnh và không gây hiểu sai | ghép người vào sự kiện họ không có mặt |
- Cung cấp: ảnh đánh dấu vùng cần sửa, ảnh tham chiếu màu, mã màu thương hiệu, kích thước giao.
- Giữ file lớp (PSD/ TIFF 16-bit) để sửa lần 2; quy định số lần sửa trong hợp đồng.

## Chỉnh màu nhất quán
- Bắt đầu từ ảnh có thẻ xám: cân trắng, phơi sáng -> **đồng bộ (sync) cho cả set**.
- Tạo **preset/ LUT** của bộ ảnh (tương phản, đường cong, HSL, hạt) và lưu theo dự án để chụp bổ sung sau.
- Màu sản phẩm/ màu thương hiệu dùng mặt nạ chỉnh riêng, không để preset kéo lệch.
- Kiểm cả bộ trong lưới (Survey/ Compare view) để thấy ảnh lệch.
- Xem thử trên điện thoại thật (màn OLED đẩy bão hoà) và màn hình thường.

## Quy cách giao theo kênh (gợi ý, kiểm quy định hiện hành của nền tảng)
| Kênh | Tỉ lệ | Kích thước gợi ý | Ghi chú |
|---|---|---|---|
| Sàn TMĐT ảnh chính | 1:1 | 1.000-2.000 px cạnh | nền trắng/ trơn, sản phẩm chiếm phần lớn khung; xem quy định từng sàn về chữ/ khung viền |
| Web trang sản phẩm | 1:1 hoặc 4:5 | 2.000-2.560 px cạnh dài | sRGB, JPEG 80-85 hoặc WebP/ AVIF, < 300-500 KB/ ảnh |
| Banner web | 16:9, 21:9 | 2.400-3.000 px ngang | chừa vùng chữ, kiểm bản mobile cắt 4:5 |
| Instagram/ Facebook bài | 4:5 (dọc) hoặc 1:1 | 1.080 × 1.350 / 1.080 × 1.080 | |
| Story/ Reels | 9:16 | 1.080 × 1.920 | vùng an toàn trên/ dưới |
| Báo chí/ PR | 3:2 | cạnh dài >= 3.000 px | kèm chú thích, tác giả |
| In | theo khổ + tràn lề 3 mm | 300 ppi ở kích thước in | TIFF/ JPEG chất lượng cao; chuyển CMYK theo hồ sơ nhà in (`print-production`) |
- Kiểm: `py scripts/photo.py check out/*.jpg --ratio 4:5 --min-long 2000 --max-kb 500 --srgb` hoặc `--print 210x297`.
- **sRGB cho mọi kênh số**: ảnh Adobe RGB/ ProPhoto đăng lên web bị nhạt màu - **chuyển** (convert) sang sRGB, không chỉ gán (assign).

## Đặt tên và tổ chức
- `MÃDỰÁN-SHOT-SỐ_kênh.jpg`, ví dụ `LT-TET27-S04-012_4x5.jpg`; không dấu, không khoảng trắng.
- Thư mục: `01_RAW/`, `02_CHON/`, `03_HAUKY_PSD/`, `04_GIAO/web/`, `04_GIAO/tmdt/`, `04_GIAO/social/`, `04_GIAO/in/`.
- Lưu trữ RAW + file lớp tối thiểu theo hợp đồng (thường 1-3 năm), 2 nơi.

## Metadata và quyền riêng tư
- **Gỡ GPS** trước khi đăng/ gửi ra ngoài (ảnh chụp tại nhà riêng, trường học, nhà người mẫu): `py scripts/photo.py strip in/*.jpg --out sach/` (giữ hồ sơ màu, không nén lại).
- Ghi **tác giả/ bản quyền** (Artist, Copyright, IPTC Creator/ Credit) cho ảnh giao báo chí, kho ảnh - bằng Lightroom/ exiftool; `strip` gỡ cả phần này, nên ghi lại sau khi gỡ nếu cần.
- Ảnh có cờ xoay EXIF: xoay thật (xuất lại từ phần mềm) trước khi gỡ metadata.
- Không đăng ảnh có biển số xe, giấy tờ, màn hình chứa dữ liệu cá nhân, mặt người qua đường dễ nhận diện khi không cần thiết; làm mờ khi cần.

## Quyền sử dụng ảnh (thông tin chung, không phải tư vấn pháp lý)
- **Quyền tác giả** ảnh thường thuộc nhiếp ảnh gia trừ khi hợp đồng chuyển giao; khách hàng nhận **quyền sử dụng** theo phạm vi: kênh (số, in, quảng cáo trả tiền, ngoài trời, bao bì), lãnh thổ, thời hạn, độc quyền.
- Ghi rõ trong hợp đồng: số ảnh, phạm vi quyền, quyền chỉnh/ cắt, ghi tên tác giả, phí gia hạn, quyền đăng portfolio của nhiếp ảnh gia.
- **Model release** (đồng ý sử dụng hình ảnh) cho mọi người nhận diện được, phạm vi khớp quyền sử dụng; trẻ em cần người giám hộ ký. **Property release** cho địa điểm riêng, tác phẩm nghệ thuật, nhãn hiệu nổi bật trong khung.
- Ảnh kho (stock): đọc giấy phép (royalty-free vs rights-managed, "editorial only" không dùng quảng cáo); giữ hoá đơn/ giấy phép.
- Hình ảnh thương hiệu/ sản phẩm của bên khác trong khung: tránh để nổi bật nếu không được phép.
- Quy định cụ thể (quảng cáo thực phẩm, mỹ phẩm, dược, đồ uống có cồn, hình ảnh trẻ em) cần kiểm với văn bản hiện hành/ luật sư.

## Ảnh AI và ảnh ghép
- Ảnh tạo bằng AI hoặc ghép lớn: ghi rõ khi dùng cho quảng cáo sản phẩm có thật nếu có thể gây hiểu nhầm về sản phẩm, kết quả sử dụng hoặc con người thật.
- Không dùng AI tạo khuôn mặt giống người thật cụ thể, hay "ảnh khách hàng" giả.
- Mở rộng nền (generative expand) để có tỉ lệ khác: được nếu không thêm chi tiết sai lệch sản phẩm; kiểm kỹ mép, chữ, tay.
- Xem điều khoản công cụ AI về quyền thương mại; giữ nhật ký prompt/ phiên bản.

## Bàn giao
- Ảnh theo từng kênh (thư mục riêng), contact sheet ảnh đã giao, preset/ LUT của bộ, sơ đồ đèn + ghi chú thiết lập (để chụp bổ sung), danh sách quyền và model release, call sheet đã đánh dấu.
