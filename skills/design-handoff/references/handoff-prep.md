# Chuẩn bị trước khi bàn giao

## Dọn tệp thiết kế
- **Tách rõ**: trang "Sẵn sàng dựng" (chỉ bản chốt) - "Đang làm" - "Lưu trữ". Lập trình viên không phải đoán khung nào là bản cuối.
- **Đặt tên** khung theo luồng và trạng thái: `Đặt hàng / 02 Biểu mẫu / Lỗi`. Lớp có tên theo vai trò (`Nút chính`, `Thẻ sản phẩm`), không `Frame 427`, `Rectangle 12`.
- **Dùng thành phần** của thư viện thay bản sao rời; gỡ thành phần bị tách (detached) hoặc ghi chú vì sao.
- **Dùng token/ biến** cho màu, chữ, khoảng cách, bo, bóng. Giá trị rời là câu hỏi chờ sẵn: "#1F5F3F này là brand hay lỗi gõ?"
- **Bố cục tự co** (auto layout/ ràng buộc) thể hiện ý đồ: cái gì giãn, cái gì cố định, cái gì ôm nội dung. Khung ghép tay bằng toạ độ tuyệt đối không nói được điều đó.
- **Số chẵn**: toạ độ và kích thước nguyên, không 23,64 px. Khoảng cách theo thang (4 hoặc 8).
- **Nội dung thật**: tên dài, giá lớn, đoạn chữ dài nhất và ngắn nhất, đủ dấu tiếng Việt. Không lorem ipsum.
- **Dọn**: bỏ lớp ẩn, phương án bị loại, ghi chú cũ; ảnh đã cắt đúng, có quyền dùng.

## Trạng thái của màn hình
| Trạng thái | Câu hỏi cần trả lời |
|---|---|
| Mặc định | Có dữ liệu điển hình trông thế nào? |
| Đang tải | Khung xương, vòng quay hay giữ nội dung cũ? Phần nào hiện trước? |
| Rỗng | Lần đầu chưa có gì; đã xoá hết; tìm không ra - mỗi loại nói gì, mời làm gì? |
| Lỗi | Mất mạng, máy chủ lỗi, không có quyền, không tìm thấy - thông báo, nút thử lại, dữ liệu đã nhập có giữ? |
| Thành công | Xác nhận ở đâu, bao lâu, đi đâu tiếp? |
| Một phần | Tải được một nửa; danh sách rất dài (phân trang/ cuộn vô hạn); dữ liệu cũ khi ngoại tuyến |
| Cực hạn | 1 mục, 1.000 mục; tên 80 ký tự; số 9 chữ số; không có ảnh đại diện |

## Trạng thái của thành phần
- Tương tác: mặc định, rê chuột, **tiêu điểm bàn phím** (viền rõ, tương phản >= 3:1), nhấn, vô hiệu, đang tải.
- Chọn: chọn/ không chọn/ nửa chọn (ô kiểm cha).
- Ô nhập: rỗng, có chữ gợi ý, đang nhập, đã điền, lỗi (kèm thông báo), thành công, chỉ đọc, vô hiệu.
- Trên cảm ứng không có rê chuột - không giấu thông tin sau rê chuột.
- Thành phần đã có trong thư viện: chỉ cần ghi "dùng nguyên", không vẽ lại trạng thái.

## Điểm ngắt và co giãn
- Thiết kế ít nhất **điện thoại (360-390)** và **máy tính (1280-1440)**; thêm máy tính bảng nếu bố cục đổi khác hẳn.
- Với mỗi điểm ngắt ghi: số cột, lề, cái gì xếp chồng, cái gì ẩn/ thu vào menu, cỡ chữ tiêu đề đổi không.
- Giữa các điểm ngắt: phần nào **giãn** theo bề rộng, phần nào **cố định**, bề rộng tối đa của nội dung (dòng chữ 45-75 ký tự), ảnh giữ tỉ lệ và cắt theo điểm neo nào.
- Chữ dài: xuống dòng, cắt bằng dấu ba chấm (mấy dòng), hay co cỡ? Bản dịch dài hơn 30-40% thì sao (xem `accessibility-localization`).
- Bàn phím ảo che nội dung; vùng an toàn (tai thỏ, thanh điều hướng) trên điện thoại.

## Token
- Giao **tên token**, không giao mã màu: `color.text.secondary` thay `#55635B`. Lập trình viên dùng biến sẵn có, giao diện đổi chủ đề được.
- Ba tầng thường dùng: giá trị gốc (`green-700`) -> ngữ nghĩa (`color.action.primary`) -> thành phần (`button.primary.bg`).
- Thang khoảng cách 4/ 8: 4, 8, 12, 16, 24, 32, 48, 64. Thang chữ 5-7 cỡ. Bo 2-4 bậc. Bóng 2-3 mức.
- Giá trị ngoài token: hoặc thêm token (có lý do), hoặc sửa thiết kế về token gần nhất. `handoff.py inspect` liệt kê giá trị lệch thang và màu gần trùng.

## Tài sản xuất
| Loại | Định dạng | Lưu ý |
|---|---|---|
| Icon, logo, hình phẳng | SVG | `viewBox`, `currentColor` cho icon, không nhúng ảnh điểm; xem `icon-system` |
| Ảnh chụp | JPG hoặc WebP/ AVIF | chất lượng 75-85; kèm kích thước hiển thị để dựng `srcset` |
| Ảnh có nền trong | PNG hoặc WebP | PNG-8 nếu ít màu |
| Ứng dụng iOS | PDF/ SVG vector hoặc PNG @1x @2x @3x | |
| Ứng dụng Android | Vector Drawable hoặc PNG mdpi (1x), hdpi (1,5x), xhdpi (2x), xxhdpi (3x), xxxhdpi (4x) | |
| Hoạt ảnh | Lottie JSON, video MP4/ WebM | kèm ảnh tĩnh dự phòng; xem `motion-design` |
- **Tên tệp**: chữ thường, không dấu, gạch ngang, theo nội dung - `hero-tet.jpg`, `icon-check.svg`, `hop-an@2x.png`.
- Bản @2x đúng gấp đôi bản 1x; kích thước 1x là số chẵn để không lẻ điểm ảnh.
- Ảnh web: dung lượng mục tiêu dưới 200-300 KB cho ảnh lớn, dưới 50 KB cho ảnh nhỏ; ảnh quan trọng ghi `alt`.
- Phông chữ: tên họ, độ đậm dùng, nguồn và giấy phép (nhúng web/ ứng dụng), phông dự phòng.
- `handoff.py assets` kiểm tên, cặp mật độ, dung lượng, trùng lặp.

## Lỗi thường gặp khi chuẩn bị
- Chỉ có "đường hạnh phúc": không có rỗng, lỗi, đang tải.
- Chỉ có bản máy tính; bản điện thoại "tự co".
- Màn hình dùng chữ ngắn đẹp; nội dung thật làm vỡ bố cục.
- Mỗi màn hình một khoảng cách: 14, 15, 17, 18.
- Tệp đầy phương án cũ, không rõ bản nào chốt.
- Giao ảnh chụp màn hình thay cho tệp có thể kiểm tra.
- Sửa thiết kế sau bàn giao mà không báo.
