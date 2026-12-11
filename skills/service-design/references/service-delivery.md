# Ý tưởng, thử nghiệm, triển khai và đo

## Từ điểm đau tới ý tưởng
- Chuyển điểm đau thành câu hỏi "**Làm thế nào để…**": "Làm thế nào để khách biết mình còn phải chờ bao lâu?"
- Phát nhiều ý tưởng trước khi chọn; mời cả tuyến đầu, hậu cần, CNTT.
- Các hướng thường hiệu quả:
  - **Bỏ bước**: bước nào khách/ nhân viên làm mà không ai cần kết quả?
  - **Dời bước**: làm trước từ xa (điền phiếu, thanh toán), làm sau (gửi hoá đơn qua tin nhắn).
  - **Gộp/ tách luồng**: quầy nhanh cho việc đơn giản; một đầu mối cho việc phức tạp.
  - **Tự phục vụ** cho việc đơn giản, **người thật** cho việc khó và lúc khách lo.
  - **Báo trước**: nói điều sắp xảy ra, cần chuẩn bị gì, mất bao lâu.
  - **Nối kênh**: thông tin đi theo khách, không bắt khai lại.
  - **Trao quyền** cho tuyến đầu xử lý tại chỗ trong một hạn mức.
  - **Vật chứng tốt hơn**: biển, phiếu, tin nhắn rõ ràng thay cho giải thích miệng lặp lại.
- Học từ ngành khác có cùng bài toán (xếp hàng, đặt lịch, giao nhận).

## Xếp ưu tiên
- Ma trận **tác động với khách × công sức/ chi phí**: làm ngay (tác động cao, công thấp), lên kế hoạch (cao - cao), làm khi tiện (thấp - thấp), bỏ (thấp - cao).
- Thêm: **tần suất** (bao nhiêu khách gặp), **mức nghiêm trọng**, **rủi ro**, sự phù hợp với mục tiêu kinh doanh.
- `opportunities.md` của script chỉ xếp sơ bộ theo cảm xúc, chờ, điểm dễ hỏng - phải bổ sung các yếu tố trên cùng người vận hành.
- Chọn ít việc, làm tới nơi; ghi rõ người nhận và chỉ số.

## Thử nghiệm dịch vụ (prototype)
Dịch vụ thử được trước khi xây - và nên thử, vì thay quy trình tốn kém và khó quay lại.

| Cách | Thử được gì | Công |
|---|---|---|
| **Kịch bản tranh** (storyboard) | trình tự, tình huống, phản ứng ban đầu | rất thấp |
| **Đi bàn** (desktop walkthrough): mô hình giấy, hình người | luồng di chuyển, chỗ nghẽn | thấp |
| **Diễn vai** khách - nhân viên | lời thoại, kịch bản, chỗ lúng túng | thấp |
| **Vật chứng giả**: biển, phiếu, tin nhắn mẫu | khách có hiểu, có làm theo không | thấp |
| **Phù thuỷ xứ Oz**: người làm thay hệ thống phía sau | có đáng tự động hoá không | vừa |
| **Mô phỏng không gian** bằng bìa, băng dính sàn | bố trí quầy, hàng đợi | vừa |
| **Chạy thử** (pilot) một ca/ một điểm/ một nhóm khách | hiệu quả thật, tác động vận hành | cao |
- Mỗi lần thử: giả thuyết gì, đo gì, thế nào là đạt. Quan sát cả khách lẫn nhân viên.
- Chạy thử: có nhóm so sánh hoặc số trước/ sau; đủ dài để qua hiệu ứng mới lạ; chuẩn bị đường lui.
- Thử với khách thật cần đồng ý; không thử điều gây rủi ro an toàn, tiền bạc cho khách.

## Điểm chạm và đa kênh
- Lập **bảng điểm chạm**: bước - kênh - vật chứng - ai chịu trách nhiệm - tình trạng (tốt/ cần sửa/ thiếu).
- **Nhất quán**: cùng thông tin, giá, chính sách, giọng điệu trên mọi kênh.
- **Liên tục**: khách đổi kênh giữa chừng không phải làm lại (giỏ hàng, hồ sơ, lịch sử trao đổi đi theo).
- Mỗi kênh làm việc nó làm tốt nhất; đừng ép mọi thứ vào ứng dụng. Luôn có **lối tới người thật**.
- Thiết kế từng điểm chạm bằng skill tương ứng: tin nhắn và kịch bản (`ux-writing`), biển và chỉ dẫn (`signage-environmental`), biểu mẫu (`business-documents`), ứng dụng (`ui-app-design`), email (`email-design`), không gian quầy (`exhibition-booth` cho gian tạm).
- Tin nhắn dịch vụ: nói rõ ai gửi, việc gì, khách cần làm gì, khi nào; một tin một việc; có cách trả lời/ liên hệ.

## Kịch bản và chuẩn phục vụ
- **Chuẩn** viết theo kết quả khách nhận, đo được: "khách được chào trong 30 giây", "trả lời tin nhắn trong 5 phút giờ hành chính" - không phải khẩu hiệu "phục vụ tận tâm".
- **Kịch bản** là khung, không phải lời thuộc lòng: mở đầu, việc cần hỏi, việc cần báo, câu kết; kèm ví dụ cách nói với tình huống khó.
- Viết cùng nhân viên giỏi nhất; thử bằng diễn vai.
- Danh sách kiểm cho việc dễ sót (mở ca, bàn giao ca, trước khi khách về).
- Quy định phải kèm **lý do** - người hiểu lý do mới xử lý đúng tình huống ngoài kịch bản.

## Cứu dịch vụ (service recovery)
Trục trặc được xử lý tốt có thể để lại ấn tượng tốt hơn cả khi không có trục trặc; xử lý tệ thì mất khách và thêm lời chê.
1. **Nhận lỗi nhanh**, không đổ cho khách hay bộ phận khác; xin lỗi thật.
2. **Nghe hết**, nhắc lại để chắc đã hiểu.
3. **Sửa ngay** điều sửa được; điều chưa sửa được thì nói rõ ai làm gì, khi nào xong.
4. **Bù** tương xứng (không nhất thiết bằng tiền): ưu tiên lượt sau, miễn phí một phần, quà nhỏ.
5. **Báo lại** khi đã xong - đừng để khách phải hỏi.
6. **Ghi nhận** để sửa nguyên nhân gốc.
- Điều kiện: tuyến đầu có **quyền và hạn mức** tự quyết (đổi, hoàn, tặng tới mức X) không cần xin ý kiến; có kịch bản cho 5 sự cố hay gặp nhất.
- Chủ động báo trước khi khách phát hiện (trễ giao, lỗi hệ thống) giảm bực hơn mọi lời xin lỗi sau.
- Khiếu nại là dữ liệu miễn phí: phân loại, đếm, tìm nguyên nhân gốc. Phần lớn khách không hài lòng **không** khiếu nại mà lặng lẽ bỏ đi.
- Lĩnh vực có quy định về giải quyết khiếu nại (ngân hàng, viễn thông, y tế, thương mại điện tử…): theo đúng thời hạn và thủ tục luật định - thông tin chung, không phải tư vấn pháp lý.

## Trải nghiệm nhân viên
- Vẽ **hành trình của nhân viên** cho cùng dịch vụ: họ cần biết gì, dùng công cụ gì, chờ ai, bị khách hỏi điều gì mà không trả lời được.
- Dấu hiệu vận hành đang đè lên người: mẹo lách hệ thống, sổ tay riêng, nhập liệu hai lần, phải xin duyệt việc nhỏ.
- Thay đổi dịch vụ = thay đổi công việc của ai đó: nói lý do, cùng thiết kế, đào tạo bằng thực hành, có người hỗ trợ tuần đầu.
- Đo cả phía nhân viên: thời gian xử lý, số lần chuyển tiếp, mức hài lòng, tỉ lệ nghỉ việc ở tuyến đầu.
- Chỉ tiêu nội bộ có thể phá trải nghiệm: thưởng theo số cuộc gọi/ giờ làm nhân viên ngắt máy sớm. Soát chỉ tiêu trước khi trách người.

## Chỉ số
| Chỉ số | Đo gì | Lưu ý |
|---|---|---|
| **CSAT** (hài lòng sau một lượt) | cảm nhận về lượt phục vụ vừa xong | hỏi ngay sau, 1 câu + lý do |
| **NPS** (sẵn lòng giới thiệu, 0-10) | quan hệ tổng thể với thương hiệu | % người chấm 9-10 trừ % chấm 0-6; đọc phần lý do, đừng chỉ nhìn số |
| **CES** (mức công sức khách phải bỏ) | dịch vụ dễ hay khó | gắn chặt với việc khách có quay lại không |
| **Giải quyết ngay lần đầu** | khách có phải liên hệ lại không | cho tổng đài, quầy |
| **Thời gian**: chờ, xử lý, từ đầu tới cuối | hiệu quả, điểm nghẽn | đo cả trung vị và nhóm chậm nhất, không chỉ trung bình |
| **Tỉ lệ bỏ giữa chừng** theo bước | chỗ khách rơi | cho luồng nhiều bước |
| **Tỉ lệ lỗi/ làm lại**, khiếu nại theo loại | chất lượng | phân loại nguyên nhân |
| **Quay lại/ giữ chân**, doanh thu mỗi khách | kết quả kinh doanh | chậm, cần thời gian |
- Gắn mỗi chỉ số với **một bước** trên blueprint và một người chịu trách nhiệm.
- Kết hợp cảm nhận (khảo sát) với hành vi (dữ liệu vận hành); số tốt mà khách vẫn bỏ đi thì đang đo sai thứ.
- Khảo sát ngắn, đúng lúc; đừng ép khách chấm điểm cao (làm bẩn dữ liệu).
- Không bịa số, không trình bày ước đoán thành số đo. Ghi cỡ mẫu và thời gian.

## Triển khai
- **Kế hoạch theo hàng của blueprint**: con người (vai trò, đào tạo), quy trình (kịch bản, chuẩn, danh sách kiểm), hệ thống (phần mềm, dữ liệu), vật chứng (biển, mẫu, tin nhắn), chính sách.
- Triển khai từng đợt: một điểm -> vài điểm -> toàn bộ; sửa sau mỗi đợt.
- **Tài liệu bàn giao**: blueprint tương lai, bảng điểm chạm, kịch bản, mẫu vật chứng, chỉ số và cách đo, người chủ trì.
- Nhịp cải tiến: xem chỉ số và phản hồi hằng tuần/ tháng; đi thử dịch vụ định kỳ; cập nhật blueprint.
- Một **người chủ dịch vụ** chịu trách nhiệm xuyên bộ phận - không có thì mỗi phòng tối ưu phần mình và khách rơi vào khe giữa.

## Lỗi thường gặp
- Vẽ bản đồ trong phòng họp, không gặp khách, không ra hiện trường.
- "Khách hàng nói chung" - một bản đồ cho mọi người, mọi tình huống.
- Chỉ vẽ kênh số, quên điện thoại, quầy, giấy tờ, người giao hàng.
- Dừng ở hành trình khách, không xuống hậu trường - nên ý tưởng không triển khai được.
- Vẽ quy trình theo sổ tay thay vì việc thật sự xảy ra.
- Bản đồ đẹp để trình bày rồi cất; không ai chủ trì, không cập nhật.
- Sửa điểm chạm lẻ (làm lại ứng dụng) trong khi vấn đề ở chính sách hoặc chuyển giao.
- Không mời tuyến đầu; áp thay đổi từ trên xuống rồi trách nhân viên không làm theo.
- Không thử trước; đổi toàn hệ thống một lần.
- Không có mốc đo trước, nên không biết sau có tốt hơn.
- Tối ưu thời gian xử lý nội bộ mà tăng công sức của khách.
- Không thiết kế cho lúc hỏng; nhân viên không có quyền xử lý.
- Tự động hoá chỗ khách cần người; bắt người làm chỗ đáng tự động.
- Bỏ quên nhóm khách ở rìa (lớn tuổi, không rành công nghệ, khuyết tật).
- Số liệu và lời khách "minh hoạ" lẫn vào bản chính thức mà không đánh dấu.
