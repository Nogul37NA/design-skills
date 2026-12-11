# Xây và vận hành bộ icon

## Kiểm kê trước khi vẽ
1. Thu thập mọi icon đang dùng (ảnh chụp màn hình, thư mục tài sản, thư viện thiết kế, mã nguồn).
2. Lập bảng: hình - tên - nghĩa - nơi dùng - cỡ - nguồn (bộ nào, tự vẽ).
3. Tìm: cùng nghĩa nhiều hình; cùng hình nhiều nghĩa; lẫn nhiều bộ/ nhiều độ dày nét; icon không ai dùng; icon thiếu nhãn.
4. Quyết định cho từng dòng: giữ - gộp - vẽ lại - bỏ.
- Kết quả thường gặp: 30-40% icon bỏ được; 10-20 khái niệm thiếu icon.

## Danh mục khái niệm
- Nhóm: **điều hướng** (nhà, quay lại, menu, tìm), **hành động** (thêm, sửa, xoá, chia sẻ, tải), **trạng thái và phản hồi** (thành công, lỗi, cảnh báo, thông tin, đang tải), **đối tượng** (người, tệp, lịch, giỏ, quà), **phương tiện** (phát, dừng, âm lượng), **giao tiếp** (thư, chuông, trò chuyện), **theo ngành** (trà, giao hàng, thanh toán).
- Mỗi khái niệm: định nghĩa một dòng, khi dùng/ không dùng, nhãn chữ đi kèm chuẩn.
- Bắt đầu nhỏ: 40-80 icon phủ sản phẩm thật tốt hơn 500 icon "phòng khi cần".

## Dùng bộ có sẵn, mở rộng, hay tự vẽ
| Lựa chọn | Khi nào | Lưu ý |
|---|---|---|
| Dùng nguyên bộ mã nguồn mở | sản phẩm nội bộ, giai đoạn đầu, ít nguồn lực | chọn bộ đủ lớn, đang được duy trì, giấy phép phù hợp, cá tính hợp thương hiệu |
| Bộ có sẵn + vẽ thêm icon riêng | phổ biến nhất | icon vẽ thêm theo đúng lưới, nét, bo của bộ gốc; `lint` với cùng thiết lập |
| Tự vẽ toàn bộ | thương hiệu cần cá tính riêng, sản phẩm lớn | chi phí vẽ và duy trì đáng kể; cần người chịu trách nhiệm |
- Đừng trộn hai bộ khác độ dày nét/ độ bo trong một giao diện.
- Tiêu chí chọn bộ: độ phủ khái niệm của sản phẩm, có bản 16/ 20/ 24, có cặp nét - đặc, chất lượng SVG, tần suất cập nhật, giấy phép.

## Quy tắc của bộ (ghi thành tài liệu một trang)
- Lưới, vùng đệm, hình khoá.
- Độ dày nét, đầu nét, góc nối, bán kính bo, góc cho phép.
- Kiểu (nét/ đặc), cách làm biến thể đặc, cách vẽ trạng thái tắt, vị trí và cỡ dấu hiệu phụ.
- Mức chi tiết: ví dụ nên/ không nên.
- Đặt tên, từ khoá, cấu trúc thư mục.
- Cách dùng: cỡ, màu, khoảng cách với chữ, vùng chạm, tiếp cận.
- Kèm tệp `iconset.json` để `iconkit.py` kiểm đúng quy tắc.

## Quy trình bổ sung icon
1. **Yêu cầu**: khái niệm, nơi dùng, vì sao icon hiện có không đáp ứng, có nhãn chữ đi kèm không.
2. **Rà**: đã có icon nào cùng nghĩa? có thể dùng chữ thay icon?
3. **Vẽ** trên khung keyline theo quy tắc; đủ cặp/ biến thể cần thiết.
4. **Kiểm**: `lint`; xem trong lưới cả bộ ở cỡ thật; thử nhận diện nếu là khái niệm mới.
5. **Duyệt**: một người giữ bộ (hoặc nhóm nhỏ) duyệt hình và tên.
6. **Phát hành**: thêm vào nguồn, từ khoá, nhật ký thay đổi, tăng phiên bản.
- Icon chỉ dùng một chỗ, một lần (chiến dịch): giữ riêng, không đưa vào bộ lõi.

## Khi nào không dùng icon
- Khái niệm trừu tượng không có ẩn dụ rõ ("chính sách", "tối ưu") - chữ rõ hơn.
- Danh sách dài mà mỗi dòng một icon khác nhau: mắt phải giải mã từng hình - icon thành nhiễu.
- Hành động quan trọng/ không hoàn tác được (xoá, thanh toán): dùng chữ, icon chỉ là phụ.
- Khi nhãn chữ đã rõ và không gian không chật: icon trang trí vừa phải.

## Thử nhận diện
- **Đoán nghĩa**: đưa icon không nhãn, hỏi "bạn nghĩ đây là gì/ bấm vào sẽ xảy ra gì?"; 5-10 người đúng nhóm người dùng. Đa số đoán sai -> đổi ẩn dụ hoặc thêm nhãn.
- **Tìm trong ngữ cảnh**: giao nhiệm vụ trên giao diện thật ("hãy lưu sản phẩm này"), xem họ có bấm đúng icon.
- **So sánh phương án**: 2-3 hình cho một khái niệm, hỏi hình nào khớp nhất.
- Xem thêm `ux-research` về cách hỏi không dẫn dắt.

## Lỗi thường gặp
- Trộn nhiều bộ icon/ nhiều độ dày nét.
- Chỉ thu nhỏ bản 24 xuống 16 -> chi tiết dính, nét mờ.
- Icon đẹp ở 800% nhưng không đọc được ở cỡ thật.
- Viết cứng màu trong SVG -> không theo chủ đề sáng/ tối.
- Nút chỉ có icon không có tên truy cập; vùng chạm nhỏ bằng hình.
- Icon lạ không nhãn cho chức năng quan trọng.
- Tên theo nghĩa (`notification`) rồi dùng lại hình cho nghĩa khác.
- Thư viện phình to vì ai cũng thêm, không ai duyệt.
- Dùng logo bên thứ ba vẽ lại theo phong cách bộ.
- Không ghi giấy phép của bộ gốc.
