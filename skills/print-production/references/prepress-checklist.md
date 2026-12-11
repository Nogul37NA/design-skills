# Checklist chế bản và gửi nhà in

## A. Soát file (đánh dấu từng mục)
**Khổ và lề**
- [ ] Khổ thành phẩm ghi bằng mm, đúng brief; hướng ngang/dọc đúng.
- [ ] Canvas = thành phẩm + 3 mm bleed mỗi cạnh; PDF đúng khổ này.
- [ ] Chữ/logo/QR cách mép cắt >= 5 mm, cách nếp gấp >= 3 mm (log đo của `render_print.py --safe 5`).
- [ ] Nền, ảnh, hoa văn tràn tới hết bleed.

**Nội dung**
- [ ] Soát chính tả, dấu, tên riêng, ngày giờ (cả dương lịch và âm lịch), địa chỉ, SĐT, giá. Đọc lại **từng ký tự** với brief.
- [ ] Chữ có dấu không bị cắt, không chồng dòng (xem ở 100%).
- [ ] Không còn lorem ipsum, chữ mẫu, "XXX".
- [ ] Mã QR quét được (thử bằng điện thoại trên bản in thử hoặc màn hình), dẫn đúng URL.
- [ ] Thông tin bắt buộc theo luật (bao bì: thành phần, HSD, xuất xứ; quảng cáo: điều kiện) đã đủ.

**Ảnh/vector**
- [ ] Ảnh >= 300 dpi hiệu dụng (>= 150 dpi cho khổ lớn xem xa).
- [ ] Không ảnh vỡ, méo, watermark; quyền sử dụng ảnh/font rõ ràng.
- [ ] Vector sạch, nét tối thiểu 0,25 pt; không hiệu ứng làm mờ/ bóng đổ ghép bằng ảnh thấp phân giải.

**Chữ và font**
- [ ] Font nhúng đủ trong PDF (kiểm tra bằng Acrobat: File > Properties > Fonts) hoặc đã chuyển outline.
- [ ] Font variable xuất PDF bằng Chrome là Type 3: báo nhà in hoặc dùng font tĩnh.
- [ ] Chữ đảo >= 8 pt, không nét mảnh; chữ nhỏ không đặt trên ảnh nhiễu.

**Màu**
- [ ] Đã ghi chế độ màu (RGB/CMYK) và bảng màu mục tiêu.
- [ ] Đen nhỏ = K100; đen lớn = rich black; TAC <= 300%.
- [ ] Màu quan trọng đã có mã Pantone/CMYK hoặc yêu cầu in thử.

**Gia công**
- [ ] Lớp CUT/FOLD/FOIL/UV/EMBOSS tách riêng, một màu, đặt tên rõ ràng.
- [ ] Hướng chữ trên nắp gấp đúng (xoay 180 độ nếu gấp ra sau).
- [ ] Tai dán/ gáy keo/ nắp có chỗ chồng đủ rộng (>= 10 mm).

## B. Đặt tên file
`<sản-phẩm>_<khổ-mm>_<mặt>_<phiên-bản>.pdf`, ví dụ `thiep-cuoi_127x178_mat-truoc_v02.pdf`. Khuôn: `..._khuon-cat.svg/pdf`. Luôn kèm một ảnh xem trước nhỏ (PNG).

## C. Mẫu ghi chú cho nhà in (copy, điền, gửi cùng file)
```
Sản phẩm:       <thiệp cưới / lì xì / hộp...>
Khổ thành phẩm: <rộng x cao> mm        Số mặt: <1/2>
Số lượng:       <...>                  Giao trước ngày: <...>
Giấy:           <loại, định lượng>     Cán màng: <không / bóng / mờ / soft touch>
Gia công:       <ép kim vàng ở lớp FOIL_GOLD / UV chọn vùng ở SPOT_UV / bế theo khuôn_cat / cấn gấp ở FOLD>
File:           PDF 2 trang (mặt trước, mặt sau), tràn lề 3 mm, chữ vector, font nhúng
Màu:            File RGB; xin chuyển CMYK theo profile của nhà in. Màu quan trọng: <đỏ #A61E1A ...>.
                Xin in thử (digital proof) trước khi chạy hàng loạt.
Lưu ý:          <ví dụ: vàng kim phải là ép kim, không in mực; hình trên nắp đã xoay 180 độ>
Liên hệ:        <tên, SĐT>
```

## D. In thử trước khi chạy lô
1. In nháp 1 bản (máy in văn phòng ở 100%, "Actual size") để kiểm tra khổ, vị trí, chữ.
2. Nếu in offset: yêu cầu proof màu hoặc **chạy mẫu** vài tờ.
3. Cắt, gấp mẫu theo khuôn để kiểm tra nắp, tai dán, độ dày giấy.
4. Chỉ duyệt sau khi: nhận đúng cỡ chữ, màu đạt, khuôn khít, dấu tiếng Việt rõ.
5. Ghi lại kết luận: màu cần chỉnh gì, khuôn lệch bao nhiêu mm.

## E. Báo cáo cuối (3 dòng)
1. File đã giao: tên, khổ, số trang.
2. Giả định và việc **chưa kiểm** (ví dụ: chưa in thử, màu RGB).
3. Việc người dùng cần làm: chọn nhà in, in thử, duyệt màu.
