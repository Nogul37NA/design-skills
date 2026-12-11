# Bản đồ hành trình và service blueprint

## Hai công cụ, hai câu hỏi
| | Bản đồ hành trình (journey map) | Service blueprint |
|---|---|---|
| Trả lời | Khách **trải qua** điều gì, cảm thấy sao? | Tổ chức **làm thế nào** để tạo ra trải nghiệm đó? |
| Góc nhìn | của khách | của khách + phía sau quầy |
| Hàng | hành động, điểm chạm/ kênh, suy nghĩ, cảm xúc, điểm đau, cơ hội | bằng chứng, hành động khách, tiền sảnh, hậu trường, hỗ trợ (+ thời gian, chỉ số) |
| Dùng khi | tìm hiểu, tạo đồng cảm, chọn chỗ đáng sửa | tìm nguyên nhân, thiết kế lại vận hành, bàn giao triển khai |
- Thường làm hành trình trước, rồi "đào xuống" thành blueprint ở đoạn cần sửa. `servicekit.py` vẽ cả hai từ một tệp.

## Vẽ bản đồ hành trình
1. **Chọn một chân dung, một tình huống** ("khách lần đầu, đặt lịch giờ nghỉ trưa"). Tình huống khác - bản khác.
2. **Giai đoạn** theo cách khách nghĩ: biết tới - cân nhắc - bắt đầu - dùng - kết thúc - sau đó (đặt tên theo dịch vụ: tìm hiểu, đặt lịch, tới nơi, điều trị, thanh toán, chăm sóc sau).
3. **Bước** = một việc khách làm, viết bằng động từ từ phía khách ("Nhắn tin hỏi giá"), không phải việc của tổ chức ("Tiếp nhận yêu cầu"). 8-15 bước cho một bản.
4. **Điểm chạm và kênh** ở mỗi bước: khách gặp ai/ cái gì, qua đâu.
5. **Suy nghĩ**: câu hỏi, nỗi lo trong đầu khách - tốt nhất là lời nguyên văn.
6. **Cảm xúc**: chấm -2 tới +2 theo dữ liệu, vẽ thành đường.
7. **Điểm đau** (điều cản trở, gây khó chịu, tốn công) và **cơ hội** (hướng sửa, chưa phải giải pháp chi tiết).
- Bao gồm cả bước **không chạm tổ chức**: hỏi bạn bè, so sánh chỗ khác, chờ ở nhà - thường là nơi quyết định.
- Đừng bỏ đoạn **trước** (kỳ vọng hình thành) và **sau** (ấn tượng đọng lại, quay lại hay không).
- Mỗi ô một ý ngắn; chi tiết để ở ghi chú.

### Đường cảm xúc
- Chấm từ bằng chứng: lời khách, biểu hiện khi quan sát, điểm đánh giá theo bước. Đường phẳng lì hoặc toàn số tròn đẹp thường là đoán.
- **Đỉnh và kết thúc** (peak-end): người ta nhớ khoảnh khắc mạnh nhất (tốt hoặc tệ) và đoạn cuối, không nhớ trung bình. Ưu tiên: xoá đáy sâu nhất -> làm đoạn kết tốt -> tạo một đỉnh đáng nhớ.
- Dồn chỗ khó chịu về sớm, kết bằng điều dễ chịu (thanh toán trước, tặng quà/ dặn dò chu đáo sau).
- Đáy cảm xúc không phải lúc nào cũng xoá được (tiêm đau, chờ kết quả) - khi đó thiết kế **sự chuẩn bị và nâng đỡ** quanh nó.

### Khoảnh khắc quyết định (moments of truth)
- Những bước khách hình thành hoặc đổi hẳn đánh giá: lần chạm đầu tiên, lúc trả tiền, lúc có trục trặc, lúc nhận kết quả.
- Đánh dấu 2-4 khoảnh khắc trên bản đồ; đó là nơi đầu tư cho đúng trước tiên.

## Vẽ service blueprint
Các hàng, từ trên xuống:

| Hàng | Là gì | Ví dụ |
|---|---|---|
| **Bằng chứng hữu hình** | thứ khách thấy, nghe, cầm, nhận ở bước đó | biển hiệu, tin xác nhận, phiếu, đồng phục, mùi, màn hình chờ |
| **Hành động của khách** | việc khách làm | tới quầy, điền phiếu |
| *— đường tương tác —* | khách gặp tổ chức | |
| **Tiền sảnh** | việc nhân viên/ hệ thống làm **trước mặt khách** | lễ tân chào, ứng dụng hiện mã |
| *— đường tầm nhìn —* | dưới đường này khách không thấy | |
| **Hậu trường** | việc nhân viên làm khuất mắt khách để phục vụ bước đó | xếp lịch, chuẩn bị dụng cụ, duyệt hồ sơ |
| *— đường tương tác nội bộ —* | tuyến đầu gặp bộ phận/ hệ thống khác | |
| **Quy trình hỗ trợ** | hệ thống, bộ phận, bên thứ ba, chính sách đứng sau | phần mềm lịch hẹn, kho, kế toán, đơn vị giao hàng |

Hàng bổ sung khi cần: thời gian (làm/ chờ), chỉ số, quy định/ chính sách, cảm xúc, điểm dễ hỏng (F), điểm chờ (W), điểm quyết định.

**Cách làm**
1. Chép hàng **hành động của khách** từ bản hành trình.
2. Với mỗi bước hỏi lần lượt xuống dưới: khách thấy gì? ai làm gì trước mặt khách? để người đó làm được thì phía sau phải có ai làm gì? hệ thống/ quy định nào đỡ?
3. Nối mũi tên dòng việc và thông tin qua các đường (trong SVG của script, các ô cùng cột là cùng bước).
4. Ghi thời gian, đánh dấu chờ và điểm dễ hỏng.
5. Đem cho người tuyến đầu và hậu cần soát: "thực tế có đúng vậy không?" - bản đầu tiên luôn sai ở đâu đó.
- Làm trên tường với giấy dán cùng cả nhóm trước; số hoá sau.
- Blueprint **hiện trạng** vẽ đúng như đang xảy ra (kể cả lách quy trình), không phải như sổ tay quy định.

### Đọc blueprint tìm vấn đề
- **Cột trống phía dưới**: tiền sảnh hứa điều mà phía sau không có gì đỡ -> phụ thuộc cá nhân, dễ hỏng.
- **Nhiều mũi tên qua đường tương tác nội bộ**: chuyển giao nhiều -> chậm, rơi thông tin.
- **Khách phải lặp lại** thông tin đã đưa: hệ thống không nối nhau.
- **Chờ không có bằng chứng**: khách không biết đang tới đâu.
- **Một vai xuất hiện ở mọi cột**: điểm nghẽn.
- **Bằng chứng nghèo nàn** ở khoảnh khắc quyết định.
- **Đổi kênh** mà ngữ cảnh không đi theo (đặt trên ứng dụng, tới quầy phải khai lại).
- **Việc hậu trường không phục vụ bước nào của khách**: lãng phí, hoặc phục vụ quy định - kiểm xem còn cần không.
- **Điểm dễ hỏng không có cách cứu**.

## Chờ đợi
Chờ là điểm đau phổ biến nhất của dịch vụ. Không phải lúc nào cũng rút ngắn được, nhưng **cảm nhận** về chờ thì thiết kế được:
- Chờ **không biết bao lâu** dài hơn chờ biết trước -> báo thời gian dự kiến, số thứ tự, tiến độ.
- Chờ **không có việc gì** dài hơn chờ có việc -> cho điền phiếu, xem thực đơn, đọc hướng dẫn trong lúc chờ.
- Chờ **trước khi bắt đầu** dài hơn chờ khi đã vào quy trình -> ghi nhận khách ngay (chào, lấy số, nhận đơn).
- Chờ **không rõ lý do** dài hơn chờ có giải thích -> nói thật vì sao trễ.
- Chờ **thấy bất công** (người đến sau được trước) gây bực nhất -> hàng đợi minh bạch, giải thích khi có ưu tiên.
- Chờ **một mình, lo lắng** dài hơn -> trấn an, có người để hỏi.
- Dịch vụ càng giá trị, người ta càng chịu chờ - nhưng đừng dựa vào đó.
- Rút chờ thật: đặt lịch, làm trước việc giấy tờ từ xa, tách luồng nhanh/ chậm, dồn nhân lực giờ cao điểm, bỏ bước duyệt thừa.

## Điểm dễ hỏng và đường lỗi
- Liệt kê chỗ hay trục trặc: hết hàng, trễ hẹn, hệ thống treo, thanh toán lỗi, thiếu giấy tờ, giao nhầm.
- Với mỗi điểm: **phòng** (làm sao ít xảy ra), **phát hiện** (ai biết, khi nào), **cứu** (ai làm gì, khách được báo và bù thế nào).
- Thiết kế chống lỗi (poka-yoke): danh sách kiểm, xác nhận lại thông tin, biểu mẫu không cho bỏ trống ô cần, nhắc lịch tự động.
- Vẽ riêng **bản đồ đường lỗi** cho 1-2 sự cố hay gặp nhất: trải nghiệm khi hỏng quyết định lòng tin.
- Chi tiết cứu dịch vụ: `service-delivery.md`.

## Từ hiện trạng tới tương lai
1. **Hiện trạng** (as-is) được người trong cuộc xác nhận.
2. Chọn điểm đau ưu tiên; phát ý tưởng.
3. **Tương lai** (to-be): vẽ lại hành trình mong muốn, rồi đi xuống từng hàng - cần đổi gì ở vật chứng, kịch bản tuyến đầu, việc hậu trường, hệ thống, chính sách.
4. So hai bản: liệt kê **khoảng cách** thành việc cần làm, có người nhận.
- Bản tương lai không khả thi nếu hàng dưới không đổi. Hỏi ở mỗi ý tưởng: "để điều này xảy ra đều đặn, mỗi ngày, ở mọi chi nhánh, cần gì?"
- Giữ bản đồ sống: một người chủ trì, cập nhật khi quy trình đổi; ghi ngày và nguồn dữ liệu.

## Trình bày bản đồ
- Tiêu đề nói rõ: dịch vụ - chân dung - tình huống - ngày - nguồn.
- Một màu cho mỗi hàng; đánh dấu khoảnh khắc quyết định và điểm đau lớn nhất để người xem thấy trong 10 giây.
- Kèm lời nguyên văn và ảnh hiện trường ở các điểm đau chính.
- In khổ lớn (A1/ A0) dán tường cho buổi làm việc; bản rút gọn một trang cho lãnh đạo: 3 phát hiện, 3 đề xuất.
- Biểu đồ số liệu đi kèm: `data-infographic`.
