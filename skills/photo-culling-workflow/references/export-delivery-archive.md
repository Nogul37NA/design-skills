# Nhận tệp, chỉnh hàng loạt, xuất, giao và lưu trữ

## 1. Nhận và sao lưu

- **3-2-1**: 3 bản, trên 2 loại thiết bị, 1 bản ở nơi khác (đám mây hoặc ổ để ở chỗ khác).
- Ngay sau buổi chụp: thẻ → ổ làm việc → ổ sao lưu. **Kiểm số tệp và dung lượng** khớp. Chỉ format thẻ khi đã có 2 bản và đã mở thử vài tệp.
- Chụp việc quan trọng: máy có 2 khe thẻ ghi song song; không dùng một thẻ thật lớn cho cả ngày.
- **Cấu trúc thư mục**:
  ```
  2026/2026-12-08_cuoi-an-binh/
    01_goc/        (RAW + JPEG nguyên bản, không sửa, không đổi tên ở đây nếu đã có catalog trỏ tới)
    02_chon/       (ảnh đã chọn, đã đổi tên)
    03_chinh/      (tệp làm việc: PSD/ TIFF retouch)
    04_giao/       (web/, in/, mang-xa-hoi/)
    05_tai-lieu/   (hợp đồng, shot list, cull.csv, giấy đồng ý dùng ảnh)
  ```
- **RAW + JPEG**: RAW để chỉnh, JPEG để xem nhanh/ quét. Hai tệp cùng tên phải đi cùng nhau khi chép, đổi tên (`pick`, `rename` làm việc này).
- **Sidecar** (`.xmp`…): chứa điểm sao, chỉnh sửa. Mất sidecar = mất công chỉnh.

## 2. Đặt tên tệp

- Mẫu: `YYYYMMDD_ten-buoi_0001.jpg` → sắp theo tên là sắp theo thời gian; tên nói lên nội dung khi tệp đi lạc.
- Không dấu tiếng Việt, không dấu cách, không ký tự đặc biệt; dùng gạch nối và gạch dưới.
- Số thứ tự **đủ chữ số** (0001, không phải 1) để sắp đúng.
- Đổi tên **một lần**, sau khi chọn và trước khi chỉnh/ giao. Khách phản hồi theo tên tệp - đổi tên sau khi giao là rối.
- Thương mại điện tử: tên theo **mã hàng + góc**: `SKU123_front.jpg`, `SKU123_detail-01.jpg`.

## 3. Chỉnh hàng loạt trước, từng tấm sau

1. **Gom theo điều kiện ánh sáng** (cùng địa điểm, cùng nguồn sáng, cùng thiết lập máy).
2. Chỉnh **một tấm đại diện** của mỗi nhóm: cân trắng → phơi sáng → tương phản → hiệu chỉnh ống kính → preset phong cách.
3. **Đồng bộ** sang cả nhóm; lướt lại, sửa tấm lệch.
4. Chỉnh **từng tấm**: cắt, làm thẳng, vùng sáng tối cục bộ.
5. **Retouch** (da, vật thừa, ghép) chỉ cho ảnh chủ lực hoặc theo hợp đồng.
6. Nhất quán cả bộ quan trọng hơn hoàn hảo từng tấm: xem lưới ảnh thu nhỏ, tấm nào "nhảy" ra về màu/ sáng thì sửa. (`color-grading` có lệnh `analyze` cho bảng lệch giữa nhiều ảnh.)

Chỉnh sửa **không phá huỷ** (RAW + sidecar/ catalog, lớp điều chỉnh). Tệp gốc không bao giờ bị ghi đè.

## 4. Xuất theo mục đích

| Mục đích | Cỡ | Định dạng | Màu | Ghi chú |
|---|---|---|---|---|
| Thư viện xem trực tuyến, gửi khách | Cạnh dài 2048-2560 px | JPEG chất lượng 80-88 | sRGB, nhúng hồ sơ | Đủ nét trên màn hình, tệp ~0,5-1,5 MB |
| Website | Theo khung hiển thị x2 (màn hình mật độ cao) | JPEG 75-85 hoặc WebP/ AVIF | sRGB | Dung lượng ảnh hưởng tốc độ trang; có nhiều cỡ (srcset) |
| Bảng tin mạng xã hội | 1080x1350 (4:5), 1080x1080 | JPEG 85-90 | sRGB | Dọc 4:5 chiếm màn hình nhất; nền tảng nén lại |
| Story, reels | 1080x1920 | JPEG 85-90 | sRGB | Chừa vùng giao diện trên/ dưới |
| In ảnh ở lab | Cỡ gốc; đủ 300 ppi ở khổ in (240 ppi vẫn tốt) | JPEG 95-100 hoặc TIFF | Theo lab (thường sRGB; có lab nhận Adobe RGB) | Hỏi lab; cắt đúng tỉ lệ khổ in |
| In offset (sách, brochure) | 300 ppi ở cỡ thật | TIFF/ PSD | Theo nhà in (CMYK + hồ sơ) | Xem `print-production` |
| Lưu trữ | Cỡ gốc | RAW + sidecar; TIFF 16 bit/ PSD cho ảnh đã retouch | Không gian rộng | JPEG không phải bản lưu trữ |

- **Điểm ảnh cần cho in** = cạnh in (inch) x ppi. Ví dụ in 20x30 cm (~8x12 inch) ở 300 ppi cần ~2400x3600 px.
- **sRGB** cho mọi thứ lên màn hình. Ảnh Adobe RGB/ Display P3 không chuyển đổi sẽ **bạc màu hoặc gắt** trên trình duyệt/ ứng dụng không quản lý màu. `export` chuyển và nhúng hồ sơ.
- **Làm nét khi xuất**: thu nhỏ làm mềm ảnh - thêm làm nét nhẹ sau khi đổi cỡ (màn hình: nhẹ; in giấy mờ: mạnh hơn giấy bóng). `export` thêm mức nhẹ cho màn hình.
- **Chất lượng JPEG**: trên 90 tệp phình nhanh mà mắt khó thấy khác; dưới 70 bắt đầu lộ khối ở vùng chuyển sắc (trời, da).
- **Tỉ lệ khung**: máy ảnh 3:2 (hoặc 4:3); đăng 4:5 hay in 20x25 đều **mất hình hai bên** - khi chụp chừa rộng, khi xuất kiểm ảnh có người sát mép (`--focus-x/-y`, hoặc `--fit pad`).

## 5. Dữ liệu trong ảnh: bản quyền và riêng tư

- EXIF chứa: ngày giờ, máy, ống kính, **số máy**, đôi khi **toạ độ GPS** (điện thoại luôn có nếu bật), tên người chụp.
- Ảnh giao/ đăng công khai: **bỏ GPS** (nhà riêng, trường học của trẻ, địa điểm chưa công bố). `export` bỏ toàn bộ EXIF và chỉ ghi lại dòng bản quyền.
- Nhiều nền tảng mạng xã hội tự gỡ metadata khi đăng, nhưng tệp gửi qua email/ ổ chia sẻ/ tin nhắn dạng tệp thì **còn nguyên**.
- **Bản quyền**: ghi `© năm Tên` vào metadata (`--copyright`); watermark nhỏ góc ảnh chỉ nên dùng cho ảnh xem trước/ quảng bá - watermark to phá ảnh và vẫn bị cắt đi được.
- **Quyền dùng ảnh có người**: thoả thuận rõ ảnh nào studio được dùng quảng bá; trẻ em cần đồng ý của cha mẹ/ người giám hộ; khách yêu cầu không đăng thì đánh dấu trong thư mục tài liệu.

## 6. Giao cho khách

- **Thư viện trực tuyến** (có mật khẩu, tải được, chọn yêu thích) + ảnh cỡ đầy đủ theo hợp đồng. Ghi rõ **hạn tải** và khuyên khách tự sao lưu.
- Tách thư mục theo mục đích: `web/` (đăng mạng), `in/` (cỡ đầy đủ). Khách không phải đoán tệp nào dùng cho gì.
- Kèm **ghi chú giao**: số ảnh, cách dùng từng thư mục, quyền sử dụng, hạn lưu trữ phía studio, cách yêu cầu chỉnh thêm.
- Trước khi gửi: mở ngẫu nhiên 10 tấm ở 100%, đếm số tệp, thử tải về từ đường dẫn, xem trên điện thoại.
- Vòng phản hồi: khách ghi **tên tệp + yêu cầu**; thoả thuận số vòng chỉnh.

## 7. Lưu trữ dài hạn

- Sau khi giao: giữ **RAW của ảnh đã chọn + sidecar + bản xuất cuối + tài liệu**; ảnh không chọn giữ theo thời hạn đã thoả thuận (ví dụ 6-12 tháng) rồi mới xoá.
- Ổ cứng hỏng theo thời gian: kiểm tra ổ lưu trữ **mỗi năm**, thay ổ sau 4-5 năm, luôn có 2 bản.
- Catalog/ thư viện phần mềm cũng phải sao lưu (mất catalog = mất chỉnh sửa và từ khoá).
- Thư mục và tên tệp tự mô tả (ngày + tên buổi) để vẫn tìm được khi không còn phần mềm cũ.

## 8. Checklist trước khi giao

- [ ] Đã có 2 bản sao lưu ảnh gốc
- [ ] Đủ ảnh bắt buộc theo danh sách; đúng số lượng đã hứa
- [ ] Không còn ảnh gần trùng; không có ảnh nhắm mắt/ biểu cảm xấu của ai đó
- [ ] Màu và sáng nhất quán cả bộ; da tự nhiên
- [ ] Tên tệp theo mẫu, liền mạch
- [ ] Đúng cỡ, sRGB, đã bỏ GPS; có dòng bản quyền
- [ ] Kiểm 100% vài tấm (nét, nhiễu, vết retouch), xem thử trên điện thoại
- [ ] Ghi chú giao và hạn tải; quyền sử dụng rõ ràng
