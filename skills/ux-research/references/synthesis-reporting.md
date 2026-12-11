# Tổng hợp và truyền đạt

## Từ ghi chú đến phát hiện
1. **Ghi chú nguyên tử**: mỗi thẻ một quan sát/ trích lời, có mã người và loại (điểm đau, nhu cầu, hành vi, trích lời, ý tưởng). 15-40 thẻ mỗi buổi.
2. **Nhóm từ dưới lên**: xếp thẻ giống nhau lại gần, chưa đặt tên; tránh nhóm theo câu hỏi kịch bản hay theo màn hình (ra lại đúng cấu trúc đã có).
3. **Đặt tên nhóm bằng một nhận định**: "Gom danh sách người nhận là việc tốn công nhất" - không phải "Danh sách".
4. **Đếm số người** mỗi nhóm (không đếm số thẻ - một người nói nhiều tạo nhiều thẻ). `uxr.py affinity` làm việc này.
5. **Tìm điều ngược lại**: ai không khớp chủ đề? vì sao? Khác biệt giữa các nhóm người dùng thường là phát hiện giá trị.
6. **Viết phát hiện** và mức ưu tiên.
- Làm cùng nhóm (thiết kế, sản phẩm, kỹ thuật) trong 1-2 giờ ngay sau đợt nghiên cứu - họ tin điều tự tay nhóm ra.
- Chủ đề chỉ một người nhắc: ghi là tín hiệu cần kiểm thêm, trừ khi đó là lỗi nghiêm trọng quan sát được.
- Cẩn thận thiên kiến: xác nhận (chỉ thấy điều mình tin), người nói hay (lời trích đắt lấn át), buổi cuối (nhớ rõ nhất).

## Viết một phát hiện
| Phần | Ví dụ |
|---|---|
| **Phát hiện** (một câu, là nhận định) | Người đặt quà không tải được danh sách người nhận mà không cần trợ giúp |
| **Bằng chứng** | 4/6 người không hoàn thành hoặc cần trợ giúp (P2, P3, P5, P6); P3: "Tôi không biết file phải có những cột gì" |
| **Vì sao quan trọng** | Đây là bước bắt buộc trước khi đặt; cảm xúc thấp nhất trong hành trình |
| **Mức nghiêm trọng** | Cao - chặn nhiệm vụ chính |
| **Khuyến nghị** | Cho tải file mẫu; báo lỗi từng dòng; cho sửa ngay trên trang |
- Tách **quan sát** (điều thấy/ nghe) - **diễn giải** (vì sao) - **khuyến nghị** (làm gì). Khuyến nghị là đề xuất của người nghiên cứu, nhóm thiết kế có thể có cách tốt hơn.
- Cả điều đang tốt (để đừng làm hỏng).

## Mức nghiêm trọng (vấn đề khả dụng)
| Mức | Nghĩa | Xử lý |
|---|---|---|
| 4 - Chặn | không hoàn thành được nhiệm vụ chính, mất dữ liệu, mất tiền | sửa trước khi phát hành |
| 3 - Cao | nhiều người vướng lâu, cần trợ giúp, sai mà không biết | sửa sớm |
| 2 - Vừa | chậm lại, khó chịu nhưng tự vượt qua | lên kế hoạch |
| 1 - Nhẹ | thẩm mỹ, chữ nghĩa, ít người gặp | khi tiện |
- Cân ba yếu tố: tần suất (bao nhiêu người gặp), tác động (hậu quả), lặp lại (gặp một lần hay mỗi lần).
- Ưu tiên = mức nghiêm trọng x mức quan trọng của nhiệm vụ, cân với công sức sửa.

## Chân dung người dùng (persona)
- Là **tổng hợp từ dữ liệu** của một nhóm người có mục tiêu và hành vi giống nhau - không phải hồ sơ khách hàng tưởng tượng.
- Giữ: vai trò và bối cảnh, mục tiêu, trở ngại, hành vi chính, công cụ đang dùng, một trích lời thật, vài thang đặc điểm phân biệt các persona với nhau.
- Bỏ: chi tiết trang trí không ảnh hưởng thiết kế (cung hoàng đạo, sở thích cà phê), nhân khẩu rập khuôn. Tuổi/ giới chỉ khi dữ liệu cho thấy chúng liên quan hành vi.
- 2-4 persona là đủ; chỉ rõ persona chính của sản phẩm.
- Chưa có nghiên cứu: gọi là **proto-persona/ bản giả định**, liệt kê điều cần kiểm - `uxr.py persona` tự dán nhãn khi thiếu `evidence`.
- Ảnh: tránh ảnh kho gây thiên kiến; chữ cái đầu hoặc minh hoạ trung tính; ảnh người tham gia thật cần đồng ý riêng.
- Thay thế/ bổ sung: **việc cần làm (JTBD)** - "Khi [tình huống], tôi muốn [động cơ], để [kết quả]" - tập trung vào tình huống thay vì con người.

## Bản đồ hành trình (journey map)
- Một bản đồ = **một người dùng + một tình huống + một mục tiêu**; ghi nguồn dữ liệu.
- Cột: 4-6 giai đoạn theo góc nhìn người dùng (không theo phòng ban). Hàng: làm gì - điểm chạm/ kênh - nghĩ gì (trích lời) - cảm xúc - điểm đau - cơ hội.
- Đường cảm xúc dựa trên điều họ nói/ biểu hiện; điểm thấp nhất là nơi ưu tiên.
- Bao gồm cả phần ngoài sản phẩm (Excel, Zalo, xin ý kiến sếp) - cơ hội hay nằm ở đó.
- Mục chưa có dữ liệu dán nhãn "giả định" (script tự làm khi thiếu `source`).
- Bản đồ hiện trạng (as-is) trước, tương lai (to-be) sau; **service blueprint** thêm các hàng hậu trường (nhân viên, hệ thống) khi thiết kế dịch vụ.
- Chỉ làm khi nhóm sẽ dùng để ra quyết định - không phải để treo tường.

## Số đo
- **Tỉ lệ hoàn thành**: số người hoàn thành không cần trợ giúp/ n; báo kèm khoảng tin cậy (Wald hiệu chỉnh hợp mẫu nhỏ). 5/6 = 83% nhưng khoảng tin cậy 95% khoảng 42-99%.
- **Thời gian thực hiện**: chỉ tính lượt hoàn thành; phân phối lệch phải -> dùng trung bình nhân hoặc trung vị.
- **Lỗi**: số lỗi trung bình mỗi lượt; phân loại lỗi (nhầm đường, nhập sai, hiểu sai nhãn).
- **SUS** (10 câu, 0-100): câu lẻ tính (điểm - 1), câu chẵn tính (5 - điểm), tổng x 2,5. Khoảng 68 là trung bình trong các bộ dữ liệu chuẩn hoá được trích dẫn nhiều (Sauro và Lewis); > 80 là rất tốt; không phải phần trăm. Mẫu nhỏ: khoảng tin cậy rộng - dùng để theo dõi xu hướng với cùng phương pháp.
- **SEQ** (1 câu, 1-7 sau mỗi nhiệm vụ): nhanh, nhạy theo nhiệm vụ.
- Luôn ghi n; không viết "67% người dùng" từ 4/6 - viết "4/6 người tham gia".
- So sánh trước/ sau: cùng nhiệm vụ, cùng tiêu chí, cùng kiểu người; chênh lệch nằm trong khoảng tin cậy chưa phải khác biệt.
- `uxr.py sus`, `tasks` tính các số trên.

## Báo cáo
- **Một trang đầu**: mục tiêu, cách làm (ai, bao nhiêu, khi nào), 3-5 phát hiện chính, khuyến nghị hàng đầu, giới hạn.
- Thân: mỗi phát hiện một mục theo khung trên, kèm ảnh chụp màn hình có đánh dấu/ đoạn phim ngắn/ trích lời.
- Phụ lục: kịch bản, bảng người tham gia (ẩn danh), bảng vấn đề đầy đủ, số đo.
- Hình thức theo người nhận: bản ghi nhớ 1-2 trang, slide (xem `presentation-deck-design`), bảng vấn đề trong công cụ quản lý việc, buổi xem chung 30 phút với các đoạn phim.
- Nêu **giới hạn** thẳng thắn: mẫu nhỏ, một địa phương, nguyên mẫu, người tham gia đều dùng điện thoại đời mới.
- Ẩn danh: mã người, che mặt/ tên/ số liệu riêng trong ảnh và phim; trích lời không để lộ danh tính.
- Lưu kho nghiên cứu: phát hiện gắn thẻ, tìm lại được, có ngày - nghiên cứu cũ có hạn dùng.
- Sau báo cáo: buổi quyết định (phát hiện nào thành việc, ai nhận), và kiểm lại sau khi sửa.
