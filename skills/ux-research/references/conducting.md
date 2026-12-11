# Tiến hành nghiên cứu

## Kịch bản phỏng vấn
- Cấu trúc 45-60 phút: mở đầu và đồng ý (5') -> làm quen (5') -> chủ đề chính theo trình tự thời gian của một lần cụ thể (25-35') -> đào sâu điểm đáng chú ý -> kết ("còn điều gì tôi chưa hỏi?") (5').
- 8-12 câu chính; mỗi câu có 2-3 câu gợi sâu dự phòng. Kịch bản là bản đồ, không phải bảng hỏi - đi theo câu chuyện của họ.
- Bắt đầu rộng và dễ, hẹp dần; chuyện nhạy cảm (tiền, sai sót) để sau khi đã có thiện cảm.

## Câu hỏi
| Tránh | Vì sao | Thay bằng |
|---|---|---|
| "Bạn thấy tính năng mới tiện đúng không?" | dẫn dắt | "Bạn thấy tính năng này thế nào?" |
| "Bạn có sẽ dùng nếu có…?" "Bạn sẵn sàng trả bao nhiêu?" | đoán tương lai, lịch sự nói có | "Lần gần nhất bạn cần việc đó, bạn đã làm gì?" "Hiện bạn trả gì cho việc này?" |
| "Bạn có hay so sánh giá và đọc đánh giá không?" | hai ý + có/ không | "Trước khi đặt, bạn thường làm những gì?" |
| "Tại sao bạn không dùng…?" | nghe như chất vấn | "Điều gì khiến bạn chọn cách đó?" |
| "Bạn muốn app có thêm gì?" | bắt người dùng thiết kế | "Phần nào khiến bạn mất thời gian nhất?" |
| "Onboarding có rõ không?" | thuật ngữ | "Lần đầu mở ứng dụng, chuyện gì đã diễn ra?" |
| "Bạn thường…/ nói chung…" | câu trả lời lý tưởng hoá | "Kể về lần gần nhất…" |
- Câu gợi sâu: "Kể thêm về chuyện đó." "Lúc đó bạn nghĩ gì?" "Rồi sao nữa?" "Ý bạn là…?" (lặp lại lời họ) "Cho tôi xem được không?"
- **Im lặng** 3-5 giây sau câu trả lời - phần hay thường đến sau.
- Xin xem hiện vật: file Excel, tin nhắn, ảnh chụp, ứng dụng họ đang dùng.
- Không: giải thích sản phẩm, gợi ý đáp án, gật gù tán thành một phía, tranh luận, hứa tính năng.
- Lời khen/ chê chung chung ("cũng được", "đẹp") chưa phải dữ liệu - hỏi tiếp điều cụ thể.
- `uxr.py questions` bắt các mẫu trên theo chữ; có báo nhầm (ví dụ "và" nối hai danh từ) - dùng như người soát thứ hai.

## Kiểm thử khả dụng
- **Chuẩn bị**: 4-7 nhiệm vụ, 30-60 phút; nguyên mẫu/ sản phẩm chạy được đúng các luồng đó; dữ liệu giả hợp lý; thử thiết bị, ghi màn hình + tiếng (+ mặt nếu đồng ý); một người điều phối, một người ghi.
- **Nhiệm vụ là tình huống, không phải chỉ dẫn**:
  - Kém: "Bấm vào Bộ lọc và chọn giá dưới 600 nghìn" (lộ đường đi, lộ từ trên giao diện).
  - Tốt: "Công ty duyệt 600 nghìn một người. Hãy tìm một hộp quà phù hợp." 
- Mỗi nhiệm vụ có **tiêu chí hoàn thành** định trước và điểm bắt đầu rõ; nhiệm vụ đầu dễ để làm quen; thứ tự hợp lý hoặc xoay vòng khi so sánh.
- **Mở đầu**: "Chúng tôi thử sản phẩm, không thử bạn. Không có đúng sai. Tôi không thiết kế nó nên bạn cứ nói thật. Bạn nói to điều đang nghĩ nhé."
- **Điều phối**: quan sát, không chỉ dẫn; khi họ hỏi "bấm đây à?" -> "Bạn sẽ làm gì nếu tôi không ở đây?"; khi im lâu -> "Bạn đang nghĩ gì?"; chỉ trợ giúp khi bế tắc hẳn và ghi lại là "cần trợ giúp".
- **Ghi**: hoàn thành (có/ không/ cần trợ giúp), thời gian, số lỗi, đường đi, lời nói nguyên văn, chỗ do dự; sau mỗi nhiệm vụ có thể hỏi mức khó (thang 1-7, SEQ); cuối buổi SUS nếu cần số tổng.
- **Sau buổi**: 5 phút ghi ngay 3 điều nổi bật; sau mỗi 2-3 người rà lại - vấn đề hiển nhiên có thể sửa nguyên mẫu rồi thử tiếp.
- Từ xa có điều phối: như trên qua gọi video, nhờ chia sẻ màn hình; kiểm kết nối trước. Không điều phối: nhiệm vụ viết cực rõ, có câu hỏi xác nhận, chạy thử trước với 2 người.
- Thử trên thiết bị và bối cảnh thật khi quan trọng (điện thoại, một tay, ngoài trời, mạng yếu).
- Mời nhóm thiết kế/ phát triển quan sát (phòng bên/ xem trực tiếp), mỗi người ghi quan sát - thuyết phục hơn mọi báo cáo.

## Khảo sát
- Mỗi câu phục vụ một quyết định; 5-10 phút là giới hạn thực tế; câu quan trọng đặt sớm, nhân khẩu đặt cuối.
- Một câu một ý; từ ngữ thường ngày; khoảng thời gian cụ thể ("trong 30 ngày qua").
- **Thang đo**: cân đối hai chiều, nhãn chữ cho mọi mức (Rất khó - Khó - Bình thường - Dễ - Rất dễ), 5 hoặc 7 mức, cùng chiều suốt bảng hỏi; có "Không áp dụng/ Không biết" khi hợp lý.
- Lựa chọn: đầy đủ, không chồng lấn (18-24, 25-34…), có "Khác (ghi rõ)"; xáo thứ tự lựa chọn không có thứ bậc.
- Tránh: câu dẫn dắt, hai ý, phủ định kép, câu bắt buộc quá nhiều, lưới ma trận dài (người trả lời chọn thẳng cột).
- Câu mở ít mà đắt ("Điều gì suýt khiến bạn không đặt?"); đặt sau câu đóng liên quan.
- Câu kiểm tra chú ý và câu sàng lọc ở đầu; thử bảng hỏi với 3-5 người (nói to khi trả lời) trước khi gửi.
- Cách phát ảnh hưởng mẫu: gửi cho khách hàng hiện có ≠ đăng mạng xã hội ≠ chặn hỏi trong ứng dụng. Ghi rõ cách lấy mẫu và tỉ lệ phản hồi.
- NPS, CSAT, CES: dễ thu nhưng không nói vì sao - luôn kèm một câu mở; đừng tối ưu con số thay cho trải nghiệm.

## Phương pháp khác (tóm tắt)
- **Phân loại thẻ**: 30-60 thẻ, mỗi thẻ một nội dung bằng lời người dùng; mở: họ tự nhóm và đặt tên; phân tích nhóm hay đi cùng nhau và tên nhóm họ dùng.
- **Kiểm tra cây**: 8-10 nhiệm vụ tìm kiếm trên cây điều hướng chữ; đo tỉ lệ đúng, đúng ngay lần đầu, nơi rẽ sai.
- **Thử 5 giây**: cho xem 5 giây, hỏi "Trang này về việc gì? Bạn nhớ gì? Bạn sẽ làm gì tiếp?".
- **Đánh giá chuyên gia**: 2-4 người rà độc lập theo bộ nguyên tắc (10 nguyên tắc của Nielsen: hiển thị trạng thái, khớp thế giới thật, kiểm soát và hoàn tác, nhất quán, ngăn lỗi, nhận ra thay vì nhớ, linh hoạt, tối giản, giúp sửa lỗi, trợ giúp), gộp và xếp mức nghiêm trọng. Tìm được lỗi hiển nhiên; không thay được người dùng thật.
- **Nhật ký**: mỗi ngày một mục ngắn theo mẫu (làm gì, lúc nào, khó gì, ảnh chụp); phỏng vấn mở đầu và kết thúc.

## Ghi chép
- Ghi **quan sát và lời nguyên văn**, không ghi kết luận: "P3 cuộn qua nút Lọc hai lần, nói 'chỗ lọc giá ở đâu nhỉ'" - không phải "bộ lọc khó tìm".
- Mã người (P1…), mốc thời gian trong bản ghi; lời nguyên văn trong ngoặc kép.
- Mỗi quan sát một dòng/ một thẻ (nguyên tử) để sau này nhóm được.
- Người ghi riêng khi có thể; bản ghi âm là dự phòng, không thay ghi chú.
- Gỡ băng tự động: kiểm tên riêng, tiếng địa phương, đoạn chồng tiếng trước khi trích.
