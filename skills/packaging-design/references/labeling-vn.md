# Nhãn hàng hóa Việt Nam (tóm tắt thiết kế)

> **Đây không phải tư vấn pháp lý.** Quy định thay đổi và khác theo ngành. Luôn yêu cầu người dùng đối chiếu với văn bản hiện hành (ví dụ Nghị định 43/2017/NĐ-CP về nhãn hàng hóa, được sửa đổi bởi Nghị định 111/2021/NĐ-CP; thông tư/quy chuẩn riêng của ngành) và với cơ quan hoặc đơn vị tư vấn. Skill chỉ giúp **sắp xếp** nội dung đã được xác nhận.

## Nội dung bắt buộc cơ bản (theo hướng dẫn chung)
Thể hiện bằng **tiếng Việt**, rõ ràng, dễ thấy, không bị che:
1. **Tên hàng hóa** (tên gọi sản phẩm).
2. **Tên và địa chỉ** tổ chức/cá nhân chịu trách nhiệm về hàng hóa (nhà sản xuất hoặc nhà nhập khẩu/phân phối).
3. **Xuất xứ hàng hóa** (ví dụ "Sản xuất tại Việt Nam"; hàng nhập: nước xuất xứ + nhà nhập khẩu).
Tuỳ nhóm hàng, thường có thêm: **định lượng** (khối lượng/thể tích), **thành phần/thành phần định lượng**, **ngày sản xuất, hạn sử dụng (HSD)**, **hướng dẫn sử dụng, bảo quản**, **cảnh báo an toàn**, **số lô**, **mã số đăng ký/công bố** (thực phẩm, mỹ phẩm, thuốc), **mã vạch** (khi cần).
Thông tin bổ sung, nước ngoài, thương hiệu có thể thêm nhưng **không che hoặc lấn** nội dung bắt buộc tiếng Việt.

## Cỡ chữ
- Chiều cao chữ và chữ số của nội dung bắt buộc: **tối thiểu 1,2 mm** (xấp xỉ 6-7 pt cho font thông thường: đo chiều cao chữ cái thường x, và kiểm bằng thước trên bản in).
- Khuyến nghị thiết kế: 7-8 pt trở lên cho chữ có dấu; chữ đảo màu >= 8 pt, nét không mảnh.
- Định lượng thể hiện **gần tên sản phẩm** theo quy định chiều cao chữ theo diện tích mặt chính (hỏi chuyên gia: tuỳ vùng diện tích nhãn).

## Vị trí nội dung
- Mặt chính (trước): tên hàng hoá, logo, định lượng (nếu bắt buộc ở mặt chính).
- Mặt phụ/ sau: thành phần, hướng dẫn, nhà sản xuất, HSD, cảnh báo, mã vạch.
- HSD/lô: nơi dễ thấy, in/khắc ổn định (có thể ghi chú "HSD: xem trên nắp/đáy" nếu hợp lệ), chừa ô cho in phun ngày.

## Mã vạch (EAN/UPC), QR
- **EAN-13** ở 100% = 37,29 x 25,93 mm; cho phép thu/phóng 80-200%. Giữ **vùng trống (quiet zone)** hai bên và mã tối trên nền sáng; không tô gradient, không nền đậm.
- Mã vạch cần mã số từ tổ chức cấp mã (GS1 Việt Nam); không tự đặt số. Chưa có: để khung đúng cỡ + ghi "mã vạch: chưa cấp".
- **QR**: >= 20 x 20 mm cho in thường (nhỏ hơn: thử quét), tương phản cao, vùng trống 4 module; thử quét trên bản in thử.
- Hướng mã vạch song song với chiều quét/cạnh dài (hộp: dọc thân thường dễ cho máy quét).

## Biểu tượng, chứng nhận
- Chỉ dùng logo chứng nhận (Organic, Halal, HACCP, ISO, FSC, Kosher, VietGAP...) khi **được cấp và đúng phạm vi**; dùng đúng mẫu do tổ chức cấp. Không "trang trí" bằng dấu giả.
- Ký hiệu tái chế, "không ăn", "tránh xa tầm tay trẻ em", ký hiệu nhiệt độ: dùng biểu tượng chuẩn.
- Tuyên bố sức khoẻ/quảng cáo ("tốt nhất", "chữa bệnh", "organic"...) phải có căn cứ: tránh nếu không có giấy tờ.

## Nhóm hàng cần lưu ý (hỏi người dùng)
| Nhóm | Hay có thêm |
|---|---|
| Thực phẩm, đồ uống | Thành phần theo thứ tự giảm dần, giá trị dinh dưỡng (nếu công bố), chất gây dị ứng, cách bảo quản, số tự công bố, ngày SX/HSD |
| Mỹ phẩm | Danh sách thành phần (INCI), số công bố sản phẩm mỹ phẩm, công dụng, cảnh báo, dung tích, nhà sản xuất |
| Thuốc, thực phẩm chức năng | Theo quy định riêng: số đăng ký, cảnh báo "không phải là thuốc", đối tượng sử dụng |
| Đồ chơi, điện, hoá chất | Dấu hợp quy (CR), cảnh báo an toàn, độ tuổi, điện áp, ký hiệu nguy hiểm |
| Hàng nhập khẩu | Nhãn phụ tiếng Việt (có thể dán thêm), nhà nhập khẩu, xuất xứ |
| Rượu bia | Nồng độ cồn, cảnh báo, quy định quảng cáo riêng |
| Hàng thời trang | Thành phần vải, hướng dẫn giặt, kích cỡ, xuất xứ |

## Khối thông tin trên mẫu `assets/label-template.html`
Template có khối `PRODUCT` với các trường: `name, brand, variant, net (định lượng), ingredients, usage, storage, warning, origin, maker { name, address, phone }, lot, mfg, exp, barcode, claim`. Trường trống hiển thị nhãn "cần bổ sung" để không in nhầm.

## Cách làm việc với người dùng
1. Hỏi: nhóm hàng, đã có số công bố/đăng ký chưa, ai chịu trách nhiệm (tên, địa chỉ chính xác).
2. Điền khối dữ liệu từ thông tin **do người dùng cung cấp**; không bịa; chỗ thiếu: placeholder đánh dấu.
3. In **bản thử 1:1** để kiểm cỡ chữ, vị trí, mã vạch/QR quét được.
4. Nhắc người dùng kiểm tra pháp lý trước khi in lô.
