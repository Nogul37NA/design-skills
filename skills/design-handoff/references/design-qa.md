# Đi qua, soát bản dựng và quản lý thay đổi

## Làm việc cùng lập trình viên từ sớm
- Mời lập trình viên xem **trước khi chốt**: họ chỉ ra chỗ khó dựng, thành phần có sẵn, ràng buộc dữ liệu - rẻ hơn nhiều so với sửa sau.
- Hỏi: thư viện thành phần nào đang dùng, dữ liệu trả về có gì, giới hạn nền tảng, phần nào tốn công nhất.
- Bàn giao theo lát nhỏ (một luồng) tốt hơn một gói lớn.

## Buổi đi qua (30-45 phút)
1. Mục tiêu người dùng và phạm vi đợt này (cái gì **không** làm).
2. Đi theo luồng chính trên nguyên mẫu, rồi tới nhánh lỗi và trạng thái rỗng.
3. Chỉ ra thành phần mới/ đã đổi; phần còn lại dùng thư viện.
4. Điểm ngắt: cái gì đổi ở điện thoại.
5. Chỗ có chuyển động, chỗ khó về tiếp cận.
6. Câu hỏi mở - gán người trả lời và hạn ngay trong buổi.
- Ghi lại quyết định vào tài liệu bàn giao; không để trong trò chuyện riêng.

## Soát bản dựng (design QA)
- Soát trên **bản dựng thật**, thiết bị thật hoặc trình duyệt thật; không soát qua ảnh chụp do người khác gửi.
- Thứ tự: luồng chính chạy được -> bố cục ở từng điểm ngắt -> trạng thái -> chữ -> chi tiết thị giác -> tiếp cận -> chuyển động.

### Danh sách soát
- **Bố cục**: lề, lưới, khoảng cách theo thang; canh hàng; không cuộn ngang; bề rộng tối đa; phần dính (sticky) không che nội dung.
- **Chữ**: phông đã tải đúng (không rơi về phông dự phòng), cỡ, đậm, giãn dòng; dấu tiếng Việt không bị cắt; xuống dòng/ cắt chữ đúng quy tắc.
- **Màu**: đúng token; chế độ tối (nếu có); tương phản.
- **Thành phần**: đủ rê chuột, tiêu điểm, nhấn, vô hiệu, đang tải.
- **Trạng thái màn hình**: đang tải, rỗng, lỗi, thành công - tự tạo ra bằng cách ngắt mạng, xoá dữ liệu, nhập sai.
- **Nội dung cực hạn**: tên dài, số lớn, danh sách rỗng/ rất dài, ảnh lỗi.
- **Ảnh**: nét trên màn hình mật độ cao, đúng tỉ lệ, không nhảy bố cục khi tải.
- **Tiếp cận**: đi bằng bàn phím, tiêu điểm thấy rõ, thứ tự hợp lý; phóng 200%; thử trình đọc màn hình ở luồng chính.
- **Chuyển động**: thời lượng, đường cong; tắt khi người dùng chọn giảm chuyển động.
- **Thiết bị**: ít nhất một điện thoại nhỏ (360), một điện thoại thường, một máy tính; trình duyệt chính của người dùng.
- `handoff.py inspect <địa chỉ bản dựng>` cho kiểm kê nhanh: giá trị lệch thang, màu lạ, tương phản, vùng chạm - đối chiếu với lần đo nguyên mẫu.

### So sánh với thiết kế
- Đặt ảnh thiết kế chồng lên bản dựng (độ mờ 50%) hoặc cạnh nhau cùng bề rộng.
- So **quy tắc**, không so từng điểm ảnh: khoảng cách đúng token chưa, canh hàng đúng chưa. Chênh 1 px do làm tròn hay phông hiển thị khác là bình thường.
- Khác biệt có thể do thiết kế sai (không dựng được, thiếu trạng thái): sửa thiết kế và ghi nhật ký.

## Ghi lỗi giao diện
Mỗi lỗi một phiếu, đủ để sửa mà không phải hỏi lại:
- **Tiêu đề**: ở đâu - sai gì ("Biểu mẫu đặt hàng - thông báo lỗi số điện thoại không hiện").
- **Môi trường**: thiết bị, hệ điều hành, trình duyệt, bề rộng, bản dựng.
- **Các bước** để thấy lỗi.
- **Thực tế** và **mong đợi** (kèm ảnh/ video có đánh dấu, liên kết tới khung thiết kế, tên token).
- **Mức độ**.

| Mức | Nghĩa | Ví dụ |
|---|---|---|
| Chặn | Không hoàn thành được việc; mất dữ liệu | Nút gửi không bấm được trên điện thoại |
| Nặng | Làm được nhưng sai/ gây hiểu lầm; lỗi tiếp cận lớn | Thiếu trạng thái lỗi; chữ không đọc được |
| Vừa | Lệch thiết kế thấy rõ | Sai khoảng cách, sai phông, sai màu |
| Nhẹ | Chi tiết nhỏ | Lệch 2 px, bo sai bậc |
- Gom lỗi nhẹ cùng màn hình vào một phiếu; không gửi 40 phiếu "lệch 1 px".
- Phân biệt **lỗi dựng** (khác thiết kế) với **đổi thiết kế** (ý mới) - cái sau là yêu cầu mới, xếp ưu tiên riêng.
- Giọng: mô tả hiện tượng, không quy lỗi cho người.

## Quản lý thay đổi sau bàn giao
- Tệp thiết kế đã bàn giao là bản khoá: sửa trên nhánh/ trang riêng, chốt rồi mới cập nhật.
- Mỗi thay đổi: ghi nhật ký (ngày, đổi gì, vì sao, màn hình ảnh hưởng), báo trực tiếp cho người dựng, tăng số phiên bản.
- Thay đổi khi đang dựng: cân chi phí cùng lập trình viên; cái nào chờ được thì để đợt sau.
- Khi bản dựng khác thiết kế vì lý do hợp lý (kỹ thuật, dữ liệu): cập nhật thiết kế theo bản dựng để hai bên không lệch dần.

## Sau khi phát hành
- Soát lại trên môi trường thật với dữ liệu thật.
- Ghi lại: câu hỏi nào lặp lại nhiều (-> đưa vào mẫu bàn giao), thành phần nào nên vào thư viện, token nào thiếu.
- Cập nhật thư viện thiết kế cho khớp mã nguồn.

## Lỗi thường gặp
- "Ném qua tường": gửi liên kết rồi biến mất tới ngày phát hành.
- Không có tiêu chí nghiệm thu -> tranh cãi "thế này đã đúng chưa".
- Soát quá muộn, sát ngày phát hành, không còn thời gian sửa.
- Đòi khớp từng điểm ảnh ở chỗ không quan trọng, bỏ sót trạng thái lỗi và bàn phím.
- Sửa thiết kế lặng lẽ sau bàn giao.
- Lỗi ghi mơ hồ: "trông chưa giống", không ảnh, không bước làm lại.
