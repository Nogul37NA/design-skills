# Màu khi in

## Sự thật cơ bản
- Màn hình: RGB phát sáng, gam rộng. In offset: CMYK phản xạ, gam hẹp hơn: **xanh ngọc rực, cam neon, đỏ tươi, hồng pastel nhạt, tím** đều bị đổi. Vàng kim, bạc không có trong CMYK.
- Trình duyệt/HTML chỉ xuất RGB. Đừng "đoán CMYK" bằng cách đổi mã màu: nhờ phần mềm/nhà in chuyển bằng profile.
- Giấy ảnh hưởng màu: giấy couche giữ màu sáng nhất; giấy mỹ thuật/kraft làm màu **sẫm và đục** hơn. Đỏ trên kraft ngả nâu.

## Quy trình an toàn
1. Chốt **bảng màu mục tiêu** của dự án: tên, mã HEX, CMYK gần đúng, Pantone gần nhất (nếu cần màu chuẩn).
2. Giao PDF RGB (hoặc PDF CMYK nếu đã chuyển) + bảng màu + yêu cầu **in thử** (digital proof hoặc in nháp 1 bản).
3. Màu thương hiệu bắt buộc chính xác (logo): dùng **màu pha Pantone (spot)** hoặc đặt đúng giá trị CMYK do guideline; không dùng "gần giống".
4. Sau khi in thử, chỉnh màu trên bản vẽ trước khi chạy hàng loạt.

## Đen in
| Dùng cho | Giá trị | Vì sao |
|---|---|---|
| Chữ nhỏ, nét mảnh | **K 100** (C0 M0 Y0 K100) | Một bản màu, không lệch |
| Mảng đen lớn, nền đen | Rich black: C60 M40 Y40 K100 (hoặc theo nhà in) | Đen sâu |
| Không nên | Đen 4 màu 100/100/100/100 | Tổng mực 400% làm nhòe, dính |
- **Tổng lượng mực (TAC)**: giữ <= 300% trên giấy không tráng, <= 320-340% trên couche. Hỏi nhà in.
- Chữ nhỏ màu (nhiều bản màu): nếu lệch bản chữ bị mờ viền. Ưu tiên chữ màu một-hai bản (ví dụ M100 Y100) hoặc dùng màu pha.

## Mã màu gần đúng cho tông Tết, cưới (tham khảo, phải in thử)
| Tên | HEX (màn hình) | CMYK gợi ý | Ghi chú |
|---|---|---|---|
| Đỏ son | #A61E1A | C20 M100 Y100 K25 | Dễ ngả cam; đặt Pantone 187/1805 nếu cần chuẩn |
| Đỏ tươi | #D81F26 | C10 M100 Y95 K0 | |
| Vàng kim (giả) | #F0C878 | C5 M25 Y60 K0 | Không phải kim loại; muốn ánh kim thì ép kim |
| Hồng đào | #F6C9C0 | C0 M30 Y20 K0 | Dễ đục, nên in thử |
| Xanh ngọc lục | #13564F | C85 M40 Y65 K40 | Sẫm hơn trên giấy mỹ thuật |
| Kem | #F8F3EC | C2 M4 Y8 K0 | Hoặc dùng màu giấy kem thay vì in nền |
| Xô thơm | #8E9E80 | C45 M25 Y55 K5 | |
Đây là ước lượng; **không** thay cho bản in thử.

## Chuyển PDF sang CMYK (nếu có Ghostscript)
Chuyển thô, chỉ để gửi nhà in nếu họ chấp nhận; nhà in thường tự chuyển theo profile của họ tốt hơn.
```
gswin64c -dBATCH -dNOPAUSE -sDEVICE=pdfwrite -dPDFSETTINGS=/prepress ^
  -sColorConversionStrategy=CMYK -dProcessColorModel=/DeviceCMYK ^
  -sOutputFile=out_cmyk.pdf in_rgb.pdf
```
Hạn chế: không giữ màu pha; màu ngoài gam bị cắt đột ngột (đỏ rực, xanh neon). Luôn mở lại xem và đối chiếu.
Các profile nhà in hay dùng: Coated FOGRA39, US Web Coated SWOP, Japan Color 2001. **Hỏi nhà in** dùng cái nào.

## Màu pha, ép kim, UV
- **Màu pha (spot)**: mực pha sẵn theo Pantone. Dùng cho logo màu đặc biệt, màu rất đặc (cam, xanh neon), kim loại in mực. Đắt hơn vì thêm một bản in.
- **Ép kim**: không phải màu mực; cần lớp riêng + chọn cuộn kim.
- **Mực kim nhũ/Pantone Metallic**: mô phỏng kim loại bằng mực, ít sáng hơn ép kim.

## Chữ trên nền màu
- Chữ sáng trên nền đỏ/xanh đậm: cỡ >= 8 pt, weight >= 500.
- Chữ vàng nhạt trên đỏ in CMYK có thể đục: tăng độ sáng chữ hoặc giảm độ sáng nền một chút khi in thử.
- Tương phản: vẫn >= 4,5:1 theo màu mục tiêu (xem `design-foundations/references/color.md`).
