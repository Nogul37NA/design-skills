# Cổng soát: từ nhận job tới gửi khách

Bốn chỗ phải qua. Script chặn được ba chỗ đầu; chỗ cuối là lời của người dùng.

| Chỗ | Lệnh | Không đạt thì |
|---|---|---|
| Trước khi dựng bản đầy đủ | `soat.py truoc job.md` | Chốt nốt, xin tư liệu. Bản nháp (`--draft`, `sheet`, `preview`) vẫn làm được |
| Dựng xong | `soat.py sau job.md V.mp4` | Sửa rồi dựng lại, chưa cần ai xem |
| Người soát độc lập | `soat.py phieu job.md V.mp4` | Sửa lỗi nặng; tối đa 2 vòng rồi hỏi người dùng |
| Trước khi gửi | `soat.py gui job.md V.mp4` | Không nén, không tải lên, không gửi |

`capkit.py build`, `comfykit.py build` tự chạy `truoc`, và `capkit.py pack --duyet V.mp4` tự chạy `gui`, khi có `job.md` cùng thư mục hoặc trên đó tối đa 4 cấp. Script dựng tự viết (`dung.py`) thì gọi `soat.py truoc` ở dòng đầu và dừng nếu mã thoát khác 0.

## Thời gian đọc chữ

Khai `chu` trong `job.md`: trỏ tới `spec.json`, hoặc script tự viết xuất ra tệp JSON `[{"start": 0, "duration": 2.4, "text": "..."}]` lấy từ chính biến dựng chữ, không gõ tay lần hai. Chữ phải đứng yên ít nhất 1 giây và đủ 1 giây cho mỗi 20 ký tự, sau khi trừ thời gian bay vào, mờ ra (`chu-dong`). Dòng có chuyển động khác hẳn thì thêm khoá `"chu-dong": 0.3` cho riêng dòng đó; chữ in trên thẻ, trên hình cũng khai như một dòng. `truoc` báo ngay từ khi chưa dựng.

## Người soát độc lập

Phiên dựng không tự chấm bài mình, không tự đóng vai khách hay người xem.

1. `phieu` in lời giao và tạo bảng ảnh cùng các khung lớn lúc có chữ. Giao **nguyên văn** lời đó cho một agent mới (`token-tools:reviewer`, không có thì agent thường). Không dùng agent kiểu fork, vì nó mang theo ngữ cảnh của phiên dựng. Không kể thêm mình đã làm gì, lo chỗ nào.
2. Vai reviewer chỉ được đọc, nên phiên dựng chạy `ghi` với **đúng số và câu tóm tắt** ở dòng KẾT QUẢ, và đưa nguyên bảng lỗi cho người dùng. Không sửa số, không ghi khi chưa có báo cáo.
3. Không mở được agent: nói với người dùng là chưa có người soát, để họ xem bảng ảnh. Không tự soát rồi ghi tên khác.
4. Người soát vẫn có thể bỏ sót. Người dùng xem bảng ảnh trước khi đồng ý gửi.
5. Thấy lỗi người soát báo là sai: nêu cả hai ý cho người dùng quyết, không tự hạ mức.

## Người dùng nghe

`nghe --loi-nguoi-dung "..."` chỉ chạy sau khi người dùng nói trong khung chat là đã nghe bản đó, ghi đúng lời họ. "Ok", "làm tiếp" mà không nhắc tới nghe hay tiếng thì hỏi lại.

## Cho qua có chủ ý

- Một lỗi cụ thể: thêm `bo-qua: đoạn chữ của lỗi | lý do` vào khối soat.
- Cả cổng: `--bo-cong "lý do"` ở `capkit.py`, `comfykit.py`.

Cả hai chỉ dùng khi người dùng đồng ý, và phải nhắc lại trong lời báo cáo. Cổng gửi đạt **không** phải là được phép gửi: vẫn hỏi người dùng trước khi gửi hay tải lên.

Kết quả gắn với mã của tệp video. Dựng lại, dù chỉ đổi âm lượng, là phải soát, xem và nghe lại.
