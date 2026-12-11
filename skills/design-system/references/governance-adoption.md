# Kiểm kê, áp dụng và vận hành

## Kiểm kê giao diện (trước khi xây)
1. Chụp màn hình các luồng chính của mọi sản phẩm; cắt và gom theo loại: nút, ô nhập, thẻ, tiêu đề, màu, icon.
2. Đếm: bao nhiêu kiểu nút, bao nhiêu màu xám, bao nhiêu cỡ chữ. Con số này là lý lẽ thuyết phục nhất.
3. Mã nguồn: `dskit.py audit src/ --tokens tokens.json` (màu, số đo viết cứng); trang đã dựng: `handoff.py inspect` (skill `design-handoff`).
4. Với mỗi nhóm: giữ kiểu nào làm chuẩn, gộp kiểu nào, bỏ kiểu nào.
5. Phỏng vấn ngắn người thiết kế và lập trình viên: cái gì làm họ chậm, cái gì hay bị làm lại.
- Kết quả: danh sách token và thành phần ưu tiên, kèm ảnh "trước".

## Nguyên tắc của hệ thống
- 3-5 nguyên tắc **giúp ra quyết định**, có vế đánh đổi: "Rõ ràng hơn thông minh", "Mặc định dùng được, tuỳ biến có kiểm soát", "Tiếp cận là điều kiện, không phải tuỳ chọn".
- Nguyên tắc ai cũng đồng ý ("đơn giản", "đẹp") không giúp gì khi hai phương án cùng hợp lý.

## Lộ trình cho nhóm nhỏ
| Giai đoạn | Việc | Dấu hiệu xong |
|---|---|---|
| 1. Nền | Kiểm kê; token màu, chữ, khoảng cách; `build` ra biến CSS | Trang mới dùng token, không viết cứng |
| 2. Lõi | 8-12 thành phần dùng nhiều nhất, có tài liệu | Một luồng thật dựng hoàn toàn bằng thành phần |
| 3. Lan rộng | Thay dần ở màn hình cũ theo dịp sửa; chế độ tối; mẫu | Tỉ lệ dùng token tăng đều |
| 4. Vận hành | Quy trình đóng góp, phiên bản, đo lường | Yêu cầu mới được xử lý có hạn |
- Áp dụng theo kiểu "chạm tới đâu, dọn tới đó" tốt hơn một đợt viết lại toàn bộ.
- Chọn một dự án thật làm nơi thử; hệ thống xây trong chân không thường không ai dùng.

## Mô hình tổ chức
- **Một người/ nhóm giữ** (tập trung): nhất quán cao, dễ thành nút cổ chai.
- **Đóng góp từ các nhóm** (liên kết): gần nhu cầu thật, cần người duyệt và tiêu chí rõ.
- Thực tế: lõi nhỏ giữ token và thành phần nền + các nhóm sản phẩm đóng góp. Với 1-3 người: một người chịu trách nhiệm, dành thời gian cố định mỗi tuần.

## Quy trình đóng góp
1. **Đề xuất**: bài toán, nơi dùng (>= 3 chỗ?), vì sao thành phần hiện có không đáp ứng, ảnh ví dụ.
2. **Rà**: mở rộng thành phần có sẵn được không? có phải nhu cầu riêng một sản phẩm?
3. **Thiết kế + dựng** song song: biến thể, trạng thái, tiếp cận, token.
4. **Duyệt**: người giữ hệ thống + một người thiết kế + một lập trình viên; theo danh sách kiểm.
5. **Phát hành**: tài liệu, nhật ký, phiên bản, thông báo.
- Tiêu chí vào thư viện: dùng lại được, không trùng, đủ trạng thái, đạt tiếp cận, có tài liệu, có người chịu trách nhiệm.
- Cái không vào thư viện vẫn có chỗ: "mẫu của sản phẩm" - dùng token, không cần chuẩn hoá.

## Phiên bản và thay đổi
- Phiên bản ngữ nghĩa: **vá** (sửa lỗi, không đổi hình thấy được) - **phụ** (thêm token/ thành phần/ biến thể) - **chính** (đổi tên, xoá, đổi hành vi, đổi hình rõ rệt).
- Nhật ký thay đổi cho người dùng hệ thống: Thêm - Đổi - Sửa - Ngừng dùng - Xoá; kèm ảnh trước/ sau cho thay đổi hình.
- Đổi giá trị token (màu đậm hơn) có thể ảnh hưởng mọi màn hình: xem trước bằng so ảnh, thông báo.

## Ngừng dùng (deprecation)
1. Đánh dấu ngừng dùng + nêu cái thay thế + hướng dẫn chuyển.
2. Giữ bí danh (token cũ trỏ sang token mới) ít nhất một phiên bản chính.
3. Cảnh báo trong mã/ thư viện thiết kế; `audit` đếm chỗ còn dùng.
4. Xoá khi số chỗ dùng về 0 hoặc tới hạn đã báo.

## Đo lường
- **Mức phủ**: tỉ lệ dùng token (`audit`), số giá trị viết cứng còn lại, tỉ lệ thành phần hệ thống trên tổng thành phần giao diện, số màn hình đã chuyển.
- **Sức khoẻ thư viện thiết kế**: tỉ lệ thành phần bị tách, số kiểu/ màu rời.
- **Hiệu quả**: thời gian từ thiết kế đến dựng xong một màn hình; số lỗi giao diện/ tiếp cận mỗi đợt; số câu hỏi lặp lại.
- **Hài lòng**: khảo sát ngắn người dùng hệ thống mỗi quý.
- Theo dõi **xu hướng**, đừng lấy một con số làm mục tiêu cứng (100% token không có nghĩa giao diện tốt). Không bịa số liệu.

## Truyền thông
- Một trang tài liệu dễ tìm: bắt đầu thế nào, token, thành phần, cách đề xuất.
- Thông báo phát hành ngắn; giờ hỏi đáp định kỳ; kênh hỏi nhanh.
- Kể bằng ví dụ "trước - sau" và thời gian tiết kiệm.

## Giấy phép và bên thứ ba (thông tin chung, không phải tư vấn pháp lý)
- Dựa trên bộ mã nguồn mở (thư viện thành phần, icon, phông): giữ thông báo giấy phép, ghi nguồn, kiểm điều khoản dùng thương mại và nhúng phông của đúng phiên bản đang dùng.
- Phông chữ: giấy phép web/ ứng dụng thường tách riêng với giấy phép máy tính.

## Lỗi thường gặp
- Xây thư viện đồ sộ trước khi có sản phẩm nào dùng.
- Token chỉ có tầng gốc (`blue-500` khắp nơi) -> không đổi chủ đề được.
- Quá nhiều token/ biến thể "phòng khi cần".
- Thư viện thiết kế và mã lệch tên, lệch hình.
- Không ai chịu trách nhiệm; hệ thống chết sau đợt hăng hái đầu.
- Hệ thống thành cảnh sát: cấm đoán thay vì giúp làm nhanh.
- Bỏ qua tiếp cận ở thành phần gốc -> lỗi nhân lên mọi màn hình.
- Đổi tên/ xoá không báo, không có đường chuyển.
- Tài liệu chỉ có hình, không nói khi nào dùng.
- Chế độ tối làm sau cùng bằng cách đảo màu.
