# Trung thực dữ liệu, nguồn, truy cập

## Nguồn dữ liệu
- **Dữ liệu do người dùng cung cấp** là mặc định; hỏi nguồn gốc, năm, cách thu thập, cỡ mẫu.
- Dữ liệu công khai: dùng nguồn chính thức (cơ quan thống kê, báo cáo gốc của tổ chức), **trích bản gốc**, không trích lại từ bài báo nếu có thể; ghi tên, năm, đường dẫn.
- **Không bịa số**. Khi chưa có dữ liệu, dùng số minh hoạ **có nhãn** "Số liệu minh hoạ" (`"illustrative": true`) và nói rõ cần thay trước khi đăng.
- **Không tự tra cứu và chép số** từ trí nhớ như số thật; nếu phải tham khảo, nói rõ cần người dùng xác minh với nguồn.
- Trích khảo sát: ghi cỡ mẫu (n), thời gian, đối tượng, cách hỏi; khảo sát trực tuyến tự chọn không đại diện toàn dân.

## Làm sạch và chuẩn hoá
- **Đơn vị thống nhất** (nghìn/ triệu/ tỷ đồng; % hay điểm %); ghi rõ danh nghĩa hay đã điều chỉnh lạm phát.
- **Cùng kỳ, cùng định nghĩa** khi so sánh (năm dương lịch vs năm tài chính; định nghĩa "người dùng hoạt động").
- **Tỉ lệ thay vì số tuyệt đối** khi so vùng/ nhóm có quy mô khác (trên 1.000 dân, % doanh thu).
- **Thiếu dữ liệu**: để trống và ghi chú, không nội suy âm thầm.
- **Làm tròn**: làm tròn sau khi tính; ghi chú nếu tổng thành 99%/ 101%.
- **Kiểm ngoại lệ**: số bất thường có thể là lỗi nhập; hỏi lại trước khi tô sáng.
- **Lưu spec JSON** cùng ảnh: người khác kiểm và sửa số được.

## Không gây hiểu sai
- Thanh/ cột bắt đầu từ 0; đường không từ 0 phải thể hiện rõ giá trị trục.
- Không chọn khoảng thời gian có lợi; nếu cắt khoảng, nói vì sao.
- Không suy nhân quả từ tương quan ("người uống trà sống thọ hơn" cần nghiên cứu nhân quả, không phải một biểu đồ).
- Ghi rõ **% vs điểm %** ("tăng 5 điểm %" khác "tăng 5%").
- Phân biệt **trung bình và trung vị** cho dữ liệu lệch (thu nhập).
- Sai số/ khoảng tin cậy với khảo sát mẫu nhỏ: ghi chú hoặc không so sánh khác biệt nhỏ.
- Dự báo phải ghi là dự báo, có nguồn/ giả định; nét đứt cho phần dự báo trên đường.
- Không dùng biểu tượng/ diện tích làm sai tỉ lệ.
- Tài chính, y tế, chính sách: số liệu nhạy cảm cần nguồn chính thức; skill không đưa lời khuyên tài chính/ y tế.

## Quyền riêng tư
- Không công bố dữ liệu cá nhân nhận diện được (tên, số điện thoại, địa chỉ) trong infographic.
- Nhóm nhỏ (< 10 người) có thể làm lộ danh tính: gộp hoặc ẩn.
- Dữ liệu nội bộ doanh nghiệp: hỏi người dùng có được phép công bố không.

## Truy cập
- SVG có `<title>` và `<desc>` (script sinh tự động từ dữ liệu); ảnh PNG đăng mạng cần **mô tả thay thế (alt)** nêu thông điệp và số chính.
- Đăng web: kèm **bảng dữ liệu** hoặc liên kết dữ liệu gốc.
- Tương phản: chữ >= 4,5:1, mảng đồ hoạ >= 3:1 với nền (`infog.py themes`); không dùng màu là kênh duy nhất (thêm nhãn).
- Chữ >= 20 px trên ảnh 1080 px; tránh chữ trên nền hoạ tiết.
- Thứ tự đọc logic từ trên xuống.

## Kiểm trước khi đăng
1. So **từng số** trên hình với dữ liệu gốc (hai người kiểm nếu quan trọng).
2. Tổng %, đơn vị, năm, cỡ mẫu.
3. Tiêu đề có nói quá dữ liệu không? ("gấp đôi" có đúng không?)
4. Trục, tỉ lệ, thứ tự sắp xếp.
5. Nguồn ghi đủ; nhãn minh hoạ còn không (gỡ khi đã thay số thật).
6. Chính tả, dấu tiếng Việt, định dạng số.
7. Xem trên điện thoại thật; xem ở ô xem trước của mạng xã hội.
8. `py scripts/infog.py check spec.json` không còn LỖI.
