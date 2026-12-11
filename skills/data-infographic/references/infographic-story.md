# Kể chuyện và bố cục infographic

## Từ dữ liệu đến câu chuyện
1. **Câu hỏi**: người xem muốn biết gì? ("Người Việt uống trà thế nào?")
2. **Câu trả lời một câu** (tiêu đề chính): "Trà vẫn là thức uống của buổi sáng."
3. **3-6 phát hiện** ủng hộ câu trả lời, mỗi phát hiện = một khối có tiêu đề kết luận.
4. **Ngữ cảnh**: so với gì (năm trước, trung bình, nhóm khác)? Một con số đứng một mình ít ý nghĩa.
5. **Kết**: hàm ý/ hành động/ câu đáng nhớ (callout).
6. **Nguồn và phương pháp**: ai thu thập, khi nào, mẫu bao nhiêu, định nghĩa.
Loại bỏ phát hiện không phục vụ câu trả lời, dù số liệu "thú vị".

## Cấu trúc khối (ảnh dài cuộn dọc)
| Khối | Vai trò |
|---|---|
| `header` | nhãn chủ đề + tiêu đề trả lời câu hỏi + dẫn nhập 1-2 câu |
| `stats` | 2-4 số lớn mở màn (móc câu) |
| `chart` ×3-6 | mỗi biểu đồ một phát hiện, tiêu đề kết luận |
| `callout` | câu đáng nhớ/ hàm ý (một lần, giữa hoặc gần cuối) |
| `timeline` / `steps` | quá trình, mốc lịch sử, hướng dẫn |
| `text` | giải thích ngắn khi cần |
| `footer` | nguồn, phương pháp, tác giả, năm, nhãn "Số liệu minh hoạ" nếu có |
Thứ tự gợi ý: header -> stats -> phát hiện mạnh nhất -> phát hiện hỗ trợ -> callout -> hướng dẫn/ hành động -> footer.

## Kích thước và kênh
| Kênh | Kích thước | Ghi chú |
|---|---|---|
| Facebook/ Zalo bài đăng | 1080 × 1350 (4:5) mỗi ảnh; hoặc ảnh dài 1080 × (2000-6000) | ảnh dài bị thu nhỏ trong bảng tin: tiêu đề phải đọc được ở ô xem trước |
| Instagram carousel | 1080 × 1350 mỗi trang, 5-10 trang | mỗi trang một phát hiện; trang đầu là móc câu |
| Story/ Reels | 1080 × 1920 | chừa vùng an toàn trên/ dưới (xem `social-visual-design`) |
| LinkedIn | 1080 × 1350 hoặc PDF carousel | |
| Báo cáo in A4 | 210 × 297 mm, 300 dpi | xem `editorial-layout`, `print-production` |
| Slide | 1920 × 1080 | một biểu đồ một slide (`presentation-deck-design`) |
| Web | SVG/ HTML co giãn | có bảng dữ liệu thay thế |
- `compose` mặc định 1080 px rộng, ảnh dài; muốn carousel: tạo nhiều spec ngắn (header + 1 biểu đồ) với `"width":1080` rồi cắt theo khối, hoặc dựng mỗi trang một spec.
- Chữ nhỏ nhất trên ảnh 1080 px: 20 px (nguồn), nhãn biểu đồ 20-22 px.

## Bố cục
- **Một cột, nhịp đều**: khoảng cách giữa khối lớn (56-72 px), trong khối nhỏ; lề 56-64 px.
- **Điểm vào rõ**: tiêu đề lớn trên cùng (60-70 px), số lớn ngay sau.
- **Lưới**: các khối thẳng lề trái; số lớn chia 2-4 cột đều.
- **Nhịp**: xen biểu đồ - số lớn - câu trích - minh hoạ để không đơn điệu; không đặt 4 biểu đồ cùng loại liên tiếp.
- **Khoảng trắng** giúp tách ý; không nhồi biểu tượng trang trí.
- **Thương hiệu**: màu nhấn và chữ theo nhận diện (đổi `accent` trong theme hoặc theo `brand-identity`), logo nhỏ ở footer.

## Biểu tượng và minh hoạ
- Biểu tượng một phong cách (nét đều), hỗ trợ nhận biết chủ đề; **không thay số**.
- Icon array (người/ ô) khi tỉ lệ cần "cảm"; số người = số ô thật, không phóng to biểu tượng để biểu thị số.
- Minh hoạ chủ đề ở header (một hình), xem `illustration-design`; tránh ảnh stock lẫn với biểu đồ.

## Chữ
- Tiêu đề serif/ display có Việt đủ dấu (Playfair Display đã kèm), thân và nhãn sans (Be Vietnam Pro).
- Tiêu đề biểu đồ là câu kết luận (34-40 px); phụ đề nói đơn vị/ phạm vi (22-24 px, xám).
- Số lớn: ngắn, không xuống dòng; đơn vị nhỏ hơn hoặc trong nhãn.
- Không viết hoa cả câu; nhãn chủ đề nhỏ có thể viết hoa giãn chữ.

## Viết chữ cho infographic
- **Tiêu đề**: câu trả lời, không phải chủ đề ("Trà vẫn là thức uống của buổi sáng", không "Thói quen uống trà").
- **Tiêu đề biểu đồ**: kết luận cụ thể có số ("Chỉ 34 trong 100 người mua theo thương hiệu").
- **Phụ đề**: đo gì, đơn vị, phạm vi, thời gian ("% người trả lời, n = 1.200, 2026").
- **Chú thích**: giải thích bất thường ("Năm 2023 đổi cách khảo sát").
- **Nguồn**: tên đơn vị/ tài liệu, năm; đường dẫn nếu đăng web.
- Ngắn, động từ mạnh, không biệt ngữ; con số đi kèm so sánh.

## Chuỗi infographic (series)
- Cùng khung, màu, chữ; mỗi số một chủ đề con; đánh số "1/5".
- Trang đầu là câu hỏi lớn + phát hiện mạnh nhất; trang cuối tóm tắt + nguồn.
