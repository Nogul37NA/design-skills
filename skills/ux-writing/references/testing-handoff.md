# Thử nghiệm, viết cho dịch và bàn giao chữ

## Tự soát trước
1. **Đọc to** trong màn hình thật: chỗ nào vấp là chỗ cần sửa.
2. **Phép thử người lạ**: đưa riêng câu chữ cho người chưa biết sản phẩm - họ có hiểu phải làm gì?
3. **Phép thử trò chuyện**: bạn có nói câu này với một người đứng trước mặt không?
4. **Cắt một nửa**, rồi cắt nửa nữa - còn đủ nghĩa không?
5. **Trường hợp cực hạn**: biến ngắn nhất/ dài nhất, số 0, 1, nhiều; tên có dấu, tên rất dài.
6. `uxcopy.py lint` cho lỗi bề mặt và nhất quán.

## Thử với người dùng
| Phương pháp | Cách làm | Trả lời câu hỏi |
|---|---|---|
| Thử hiểu (5 giây) | Cho xem màn hình 5 giây, hỏi "trang này để làm gì, bạn sẽ bấm vào đâu?" | Thông điệp chính có tới không |
| Điền từ (cloze) | Xoá mỗi từ thứ 5-6 trong đoạn, nhờ điền | Đoạn văn có dễ hiểu không (điền đúng phần lớn = dễ) |
| Tô sáng | In chữ, nhờ tô xanh chỗ rõ/ đỏ chỗ khó hiểu | Từ/ câu nào gây vướng |
| Chọn nhãn | Đưa 2-3 nhãn cho một hành động, hỏi "bấm nút này sẽ xảy ra gì?" | Nhãn nào khớp kỳ vọng |
| Thử khả dụng | Giao nhiệm vụ, quan sát chỗ dừng lại đọc/ đọc sai | Chữ có giúp hoàn thành việc không |
| A/B | Hai phiên bản chữ trên sản phẩm thật | Phiên bản nào cho kết quả tốt hơn trên chỉ số đã chọn |
- 5 người đúng nhóm người dùng đã lộ phần lớn vấn đề về hiểu. Cách hỏi không dẫn dắt: xem `ux-research`.
- A/B: đổi **một** thứ; chọn chỉ số trước (hoàn thành biểu mẫu, không phải chỉ lượt bấm); cần đủ lượt xem mới kết luận - không tuyên bố thắng thua từ vài chục lượt. Không bịa kết quả.
- Nguồn từ ngữ của người dùng: phiếu hỗ trợ, đánh giá, từ khoá tìm kiếm trong sản phẩm, ghi âm phỏng vấn.

## Đo sau khi phát hành
- Tỉ lệ hoàn thành luồng, tỉ lệ lỗi ở từng ô, số phiếu hỗ trợ về cùng một câu hỏi, lượt bấm "Trợ giúp", tỉ lệ bật quyền.
- Thông báo lỗi nào hiện nhiều nhất -> sửa nguyên nhân (thiết kế), không chỉ sửa chữ.

## Viết cho dịch và cho biến
- **Không ghép câu từ mảnh**: "Bạn có " + n + " sản phẩm " + "trong giỏ" -> một chuỗi trọn câu có biến `{count}`. Trật tự từ khác nhau giữa các ngôn ngữ.
- Biến **có tên**: `{name}`, `{count}`, `{date}` - không `%s`. Ghi chú biến là gì và ví dụ giá trị.
- Số nhiều: tiếng Việt không biến hình ("1 sản phẩm", "5 sản phẩm") nhưng tiếng Anh và nhiều tiếng khác có - dùng cú pháp số nhiều ICU khi đa ngôn ngữ; trường hợp 0 thường cần câu riêng ("Giỏ hàng trống").
- Không nhúng chữ vào ảnh.
- Tránh thành ngữ, chơi chữ, viết tắt - khó dịch.
- Chừa chỗ: bản dịch có thể dài hơn 30-40% (Đức, Nga) hoặc ngắn hơn (Trung, Nhật); tiếng Việt thường dài hơn tiếng Anh 10-30% và cao hơn vì dấu.
- Mỗi chuỗi kèm **ngữ cảnh** cho người dịch: ở màn hình nào, loại gì, giới hạn ký tự, ảnh chụp.
- Cùng một từ tiếng Anh có thể cần hai khoá khác nhau ("Open" = mở/ đang mở) - đừng dùng chung khoá cho hai ngữ cảnh.
- Chi tiết: `accessibility-localization`.

## Bảng chữ (copy deck)
- Một dòng một chuỗi: **khoá - loại - chữ - số ký tự/ giới hạn - ghi chú ngữ cảnh**.
- Khoá theo `màn-hình.thành-phần.vai-trò`: `checkout.address.error.required`. Khoá ổn định; đổi chữ không đổi khoá.
- Gồm cả chữ "không nhìn thấy": tên truy cập, `alt`, tiêu đề trang, thông báo cho trình đọc màn hình, email/ thông báo đẩy.
- Nguồn sự thật: một tệp (JSON trong kho mã hoặc bảng tính đồng bộ) - không để chữ chốt nằm trong tệp thiết kế, tin nhắn và mã cùng lúc.
- `uxcopy.py deck` dựng `copy-deck.html` (để duyệt), `strings.csv` (cho người dịch/ bảng tính), `vi.json` (cho lập trình).
- Cập nhật: `uxcopy.py diff cũ mới` liệt kê thêm/ xoá/ đổi và cảnh báo khi biến thay đổi.

## Làm việc trong nhóm
- Tham gia **từ lúc phác luồng**, không phải "điền chữ vào ô" khi thiết kế đã xong: nhiều vấn đề chữ thật ra là vấn đề luồng (hỏi quá nhiều, sai thứ tự, thiếu bước).
- Trong tệp thiết kế dùng chữ thật ngay từ bản nháp; lorem ipsum che vấn đề.
- Duyệt: người viết - người thiết kế - chủ sản phẩm; pháp lý/ chăm sóc khách hàng cho chỗ liên quan. Ghi quyết định và lý do.
- Khi không có người viết chuyên: bảng quy ước một trang + mẫu theo loại + `lint` tự động giúp cả nhóm viết tạm đủ tốt.
- Chữ do AI gợi ý: kiểm sự thật (chính sách, con số), giọng, thuật ngữ; không đưa thẳng vào sản phẩm.

## Phiếu đánh giá một màn hình (0-2 điểm mỗi dòng)
| Tiêu chí | Câu hỏi |
|---|---|
| Rõ | Người lạ có hiểu mà không cần giải thích? |
| Gọn | Còn chữ nào bỏ được mà không mất nghĩa? |
| Hữu ích | Có nói bước tiếp theo? |
| Nhất quán | Đúng thuật ngữ, xưng hô, quy ước? |
| Giọng | Đúng tính cách, đúng tông tình huống? |
| Tiếp cận | Nhãn hiện, tên truy cập đủ, không dựa vào màu/ vị trí? |
| Trung thực | Không hứa quá, không mẫu tối? |
- Dùng để so trước - sau và chỉ ra chỗ cần sửa; không phải điểm tuyệt đối.

## Lỗi thường gặp
- Viết chữ sau cùng, trong ô đã cố định kích thước.
- Mỗi màn hình một cách gọi cho cùng một thứ.
- Lỗi chung chung cho mọi trường hợp ("Đã xảy ra lỗi").
- Hộp xác nhận cho mọi thứ -> người dùng bấm "Có" không đọc.
- Dịch từng chữ từ tiếng Anh ("Bạn đã sẵn sàng!" cho "You're all set!").
- Giọng vui nhộn ở chỗ người dùng đang bực.
- Chữ gợi ý trong ô thay nhãn.
- Sửa chữ thẳng trong mã, bảng chữ không cập nhật.
