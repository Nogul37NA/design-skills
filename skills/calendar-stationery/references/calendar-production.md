# Sản xuất lịch

Hồ sơ màu, tách màu, PDF in: skill `print-production`. Thông số dưới đây là giá trị thường gặp - mỗi xưởng một khác, **xin khuôn và báo giá trước khi dựng tệp**.

## Giấy
| Phần | Giấy thường dùng | Định lượng |
|---|---|---|
| Tờ lịch treo tường | couché mờ/ bóng, giấy mỹ thuật, ford (ghi chú được) | 150-250 g/m² |
| Tờ lịch để bàn | couché mờ, ivory, giấy mỹ thuật | 200-300 g/m² |
| Bìa lịch treo tường | couché/ ivory, cán màng | 250-300 g/m² |
| Đế lịch để bàn | carton 1,5-2,5 mm bồi giấy in | |
| Poster cả năm | couché 150-200, giấy mỹ thuật | |
| Lịch bloc | giấy mỏng 50-70 g/m² | |
- Cần **viết ghi chú** lên lịch: chọn giấy không tráng (ford, mỹ thuật) hoặc couché mờ không cán màng ở vùng lưới.
- Giấy dày quá, lò xo khó lật; mỏng quá, thấu mực mặt sau và quăn.

## Đóng và treo
| Kiểu | Dùng cho | Chừa trong thiết kế |
|---|---|---|
| Lò xo kép (wire-o) cạnh trên + móc treo | treo tường, để bàn | dải 10-15 mm cạnh trên không có chữ/ chi tiết quan trọng; lỗ lò xo ăn ~6-8 mm; móc treo ở giữa cần khuyết lò xo |
| Nẹp sắt/ nẹp nhựa trên (và dưới) | treo tường 7 tờ, 1 tờ | 8-12 mm cạnh trên bị nẹp che |
| Ghim giữa (dạng tạp chí, mở ra treo) | lịch treo gấp đôi | lỗ treo đục Ø5-6 mm cách mép 8-10 mm ở mỗi tờ; số trang chia hết cho 4 |
| Keo đầu (bloc, xé) | bloc, giấy ghi chú | 10-15 mm đầu tờ |
| Thẻ rời + đế | để bàn hộp | theo rãnh đế |
- Lò xo màu: trắng, đen, bạc, vàng - chọn theo thiết kế.
- Lịch để bàn chữ A: đế gập ba mặt; tờ lịch ngắn hơn đế 5-10 mm; hai mặt tờ đều có thể in (một mặt lịch, một mặt hình).
- Trong `calendar.json`, `binding: "wire-top"` chỉ đánh dấu vị trí lỗ treo trên ảnh xem thử; vùng chừa thật theo khuôn xưởng.

## Gia công
- **Cán màng** bìa và tờ hình (mờ sang, bóng rực); không cán vùng cần viết.
- **Ép kim** năm, logo; **phủ UV định hình** trên hình; **dập nổi** logo đế.
- **Bế** bo góc, bế hình đế; **đục lỗ**.
- **Bồi** carton cho đế, cho lịch một tờ cứng.
- Mỗi gia công là một lớp tệp riêng, màu đặc - xem `print-production`.
- Bao bì: túi OPP, phong bì, hộp, túi giấy - tính vào ngân sách và thời gian.

## Tệp in
- Mỗi tờ một trang PDF đúng khổ + tràn lề 3 mm; thứ tự: bìa, tháng 1 … 12 (và mặt sau nếu in hai mặt - ghi rõ mặt nào đi với mặt nào).
- Chữ và số cách mép cắt >= 6-8 mm; cách vùng lò xo/ nẹp theo khuôn.
- CMYK theo hồ sơ của xưởng; ảnh >= 300 ppi; số ngày màu đen dùng K100; đỏ ngày lễ là đỏ 2 màu (M100 Y100 hoặc theo bảng màu) để nét sắc.
- Số ngày nhỏ, ngày âm: không dùng chữ 4 màu chồng (dễ lệch) - một hoặc hai màu mực.
- Đế lịch: tệp riêng theo khuôn bế, có đường gấp, vùng dán.
- `calkit.py build` xuất PDF RGB không dấu cắt để **duyệt nội dung và bố cục**; tệp in cuối xử lý tiếp theo quy cách xưởng.

## Soát bản in thử - bắt buộc
1. Đối chiếu **từng tháng** với một nguồn lịch khác: thứ của ngày 1, số ngày trong tháng, ngày âm mùng 1 và rằm, Tết.
2. Ngày lễ, nghỉ bù theo thông báo chính thức của năm.
3. Sự kiện riêng: khách hàng ký duyệt.
4. Chính tả tên tháng, tên lễ, thông tin công ty, mã QR (quét thử).
5. Thứ tự tờ, mặt trước/ sau, chiều lật.
6. Vùng lò xo, lỗ treo không cắt vào chữ/ mặt người trong ảnh.
7. Màu so với bản duyệt; số ngày đọc được ở khoảng cách dùng thật (treo lên tường, lùi ra 3 m).
- Hai người soát độc lập. Lỗi ngày tháng chỉ phát hiện sau khi phát lịch là lỗi không sửa được.

## Tiến độ mùa lịch Tết (tham khảo)
| Mốc | Trước Tết Âm lịch |
|---|---|
| Brief, chủ đề, ngân sách | 5-6 tháng |
| Thiết kế, chụp/ vẽ 12 hình | 4-5 tháng |
| Duyệt nội dung, danh sách ngày | 3-4 tháng |
| In thử, soát | 3 tháng |
| In, gia công, đóng | 2-3 tháng |
| Giao hàng, phát tặng | 4-8 tuần (trước Tết Dương lịch càng tốt) |
- Xưởng in quá tải từ tháng 10 đến tháng 12 dương: đặt lịch in sớm, giá và thời gian tăng dần về cuối năm.
- Lịch nghỉ chính thức của năm sau thường được công bố vào nửa cuối năm - nếu in trước đó, chỉ đánh dấu ngày lễ cố định, đừng in "nghỉ bù".

## Lỗi thường gặp
- Sai thứ/ sai ngày âm do tự gõ tay hoặc dùng mẫu năm cũ.
- Dùng lịch âm Trung Quốc cho lịch Việt Nam.
- Tháng 6 hàng không vừa khung -> ép chữ, gộp ô.
- Lò xo/ nẹp cắt vào tiêu đề, logo, đầu người trong ảnh.
- Cán màng bóng toàn bộ -> không viết được, chói đèn.
- Số ngày mảnh, nhạt, đặt trên ảnh rối.
- Chủ nhật đỏ nhạt trên nền kem -> không thấy từ xa.
- 12 hình mỗi hình một kiểu.
- Logo, thông tin công ty quá lớn trên mọi tờ.
- Không in thử, không soát chéo.
- Giao lịch sau Tết Dương lịch.
