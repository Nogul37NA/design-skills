# Trợ năng, bản địa hoá, tài sản và kiểm thử

## Trợ năng (accessibility)
Làm từ đầu rẻ hơn nhiều so với thêm sau. Nhóm theo nhu cầu:
- **Nhìn**
  - Cỡ chữ chỉnh được (ít nhất 2-3 mức), cỡ UI chỉnh được; tương phản cao (chế độ riêng nếu được).
  - **Không dùng màu làm tín hiệu duy nhất**: phe, độ hiếm, trạng thái kèm hình dạng, biểu tượng, hoa văn, chữ. Khoảng 1/12 nam giới có khiếm khuyết sắc giác - phổ biến nhất là lẫn đỏ - lục.
  - Chế độ mù màu tốt nhất là **cho chọn màu** của các nhóm quan trọng (địch, bạn, dấu mục tiêu), không phải phủ bộ lọc lên cả màn.
  - `gameui.py check` với `state_colors` cảnh báo cặp màu khó phân biệt (xấp xỉ).
  - Chữ có nền/ viền; tránh chữ mảnh; không đặt chữ trên vùng chuyển động mạnh.
- **Nghe**
  - Phụ đề cho lời thoại (bật sẵn hoặc hỏi ngay từ đầu), có tên người nói, nền tối, cỡ chỉnh được.
  - Tín hiệu âm thanh quan trọng (tiếng bước chân, cảnh báo) có tín hiệu hình/ rung đi kèm.
  - Thanh âm lượng riêng: nhạc, hiệu ứng, lời thoại.
- **Vận động**
  - Đổi phím/ sắp lại nút; chỉnh độ nhạy, vùng chết; đảo trục.
  - Thay **giữ** bằng **bật/ tắt**; thay **bấm liên tục** bằng giữ; nới thời gian cho thao tác tính giờ (QTE) hoặc cho tắt.
  - Chơi được bằng một tay nếu thể loại cho phép; vùng chạm lớn; không bắt cử chỉ phức tạp mà không có cách khác.
- **Nhận thức**
  - Mục tiêu hiện tại luôn xem lại được; hướng dẫn xem lại được; độ khó chỉnh được.
  - Ngôn ngữ đơn giản; biểu tượng kèm nhãn; không dồn nhiều thông tin mới một lúc.
  - Tạm dừng được; không phạt vì đọc chậm.
- **Nhạy cảm với chuyển động/ ánh sáng**
  - Cho tắt/ giảm: rung màn hình, nhoè chuyển động, chớp sáng, lắc camera; chỉnh góc nhìn (FOV) với game góc nhìn thứ nhất.
  - Tránh chớp nháy nhanh diện rộng (trên ~3 lần/ giây) - nguy cơ với người động kinh nhạy sáng.
- Tham khảo danh sách chi tiết: Game Accessibility Guidelines (gameaccessibilityguidelines.com); yêu cầu riêng của từng nền tảng đọc ở tài liệu chính thức. Liên quan: `accessibility-localization`.

## Bản địa hoá
- Chữ dịch **dài hơn**: tiếng Đức, Nga, Pháp, Việt có thể dài hơn tiếng Anh 30-40% (nhãn ngắn có khi gấp đôi); tiếng Trung, Nhật, Hàn ngắn hơn nhưng cần cỡ lớn hơn để đọc. Nút và nhãn co giãn theo chữ; thử bằng chuỗi giả lập dài.
- **Không ghép câu** từ mảnh ("Bạn nhận được " + n + " " + tên vật); dùng chuỗi có biến và quy tắc số nhiều.
- **Không nhúng chữ vào ảnh** (nút, logo phụ, bảng hướng dẫn) - mỗi ngôn ngữ phải vẽ lại.
- Phông đủ bộ ký tự cho mọi ngôn ngữ mục tiêu (tiếng Việt: dấu chồng; CJK: phông riêng, dung lượng lớn - tính vào kích thước game); có phông dự phòng.
- Số, ngày, tiền, dấu thập phân theo ngôn ngữ (vi: 1.250,5; en: 1,250.5).
- Biểu tượng và cử chỉ tay, màu mang nghĩa có thể khác theo văn hoá - soát với người bản xứ.
- Ngôn ngữ viết phải sang trái (Ả Rập, Do Thái): bố cục lật gương - quyết định sớm nếu là thị trường mục tiêu.
- Lồng tiếng/ phụ đề: thời lượng khác nhau giữa các ngôn ngữ.
- Bảng thuật ngữ thống nhất cho tên kỹ năng, vật phẩm, hệ thống.

## Kiếm tiền có đạo đức
- **Giá và thứ nhận được rõ ràng** trước khi bấm; tiền thật hiện bằng tiền thật, không chỉ qua nhiều lớp tiền ảo quy đổi lắt léo.
- Xác nhận trước khi trừ; hoàn tác/ hoàn tiền theo chính sách nền tảng.
- **Không mẫu tối (dark pattern)**: nút mua nổi còn nút đóng ẩn/ trễ; đồng hồ đếm ngược giả; đặt nút mua vào chỗ nút chơi vừa nằm; gây tội lỗi khi từ chối ("Không, tôi không muốn thắng"); quảng cáo giả làm nút game.
- Vật phẩm ngẫu nhiên trả tiền: công bố tỉ lệ; nhiều nước có quy định riêng - đây là thông tin chung, không phải tư vấn pháp lý; kiểm quy định thị trường phát hành và chính sách cửa hàng ứng dụng.
- Game cho trẻ em: không quảng cáo/ mua hàng lẫn vào lối chơi; cổng phụ huynh; tuân thủ quy định bảo vệ dữ liệu trẻ em của thị trường.
- Quảng cáo có thưởng: người chơi chủ động chọn, nói rõ phần thưởng; quảng cáo xen kẽ không chen giữa lúc đang thao tác.

## Tài sản UI
- **9-slice (9-patch)**: khung, nút, bảng vẽ nhỏ rồi kéo giãn phần giữa, giữ nguyên 4 góc - ghi rõ lề cắt (trái, trên, phải, dưới) cho từng tệp; góc và viền không chứa chi tiết bị kéo méo.
- **Atlas/ sprite sheet**: gom ảnh UI vào tấm lớn (kích thước luỹ thừa 2 nếu engine/ nền tảng cần), chừa đệm 2-4 px giữa các ảnh để không lem màu; nhóm atlas theo màn để tải vừa đủ.
- **Độ phân giải**: vẽ ở cỡ lớn nhất cần (vd cho 4K hoặc @3x) rồi thu nhỏ; hoặc vector/ SDF cho biểu tượng và chữ để sắc nét mọi cỡ.
- **Chữ**: dùng phông động/ SDF của engine, không xuất chữ thành ảnh. Kiểm giấy phép phông cho việc nhúng vào game.
- **Đặt tên**: `ui_<nhóm>_<tên>_<trạng thái>` - `ui_btn_primary_pressed`, `ui_icon_coin`, `ui_frame_panel_9s`; chữ thường, gạch dưới, không dấu, không khoảng trắng; trạng thái: `normal, focus, pressed, disabled`.
- Định dạng: PNG trong suốt cho ảnh điểm (nén theo nền tảng trong engine); SVG nếu engine hỗ trợ; âm thanh UI kèm theo.
- Tách lớp tĩnh/ động: phần tử thay đổi mỗi khung hình (số, thanh) nằm canvas riêng để không vẽ lại cả UI.

## Bàn giao cho engine
- Bảng cho mỗi phần tử: **điểm neo, khoảng lùi, kích thước, cách co giãn**, thứ tự lớp; `sizes.csv` của `gameui.py build` là điểm bắt đầu.
- Khung tham chiếu và cách co (Unity: Canvas Scaler - Scale With Screen Size, match width/ height; Unreal UMG: anchors + DPI scaling; Godot: Control anchors + stretch mode) - tên tuỳ chọn có thể đổi theo phiên bản, xem tài liệu engine.
- Vùng an toàn: lập trình lấy từ hệ điều hành và áp vào khung chứa HUD.
- Trạng thái của mọi thành phần; thông số chuyển động (thời lượng, easing, trễ); âm thanh gắn với sự kiện nào.
- Thứ tự di chuyển tiêu điểm cho tay cầm; nút mặc định mỗi màn; bảng biểu tượng nút theo thiết bị.
- Bảng chuỗi chữ có khoá, ghi chú ngữ cảnh và giới hạn độ dài.
- Nguyên mẫu bấm được (hoặc video) cho các tương tác khó tả. Quy trình chung: `design-handoff`.
- Soát bản dựng **trong engine, trên thiết bị thật** - không soát bằng ảnh thiết kế.

## Thử với người chơi
- Sớm, với khung xám: 5 người mỗi vòng đủ lộ phần lớn lỗi lớn. Không giải thích trước - xem họ tự làm.
- Việc cần giao: bắt đầu chơi; tìm và dùng một vật phẩm; đổi một cài đặt; tạm dừng và thoát; mua/ nâng cấp.
- Quan sát: họ nhìn đâu, bấm nhầm đâu, hỏi gì, có nhận ra máu thấp không, có đọc hướng dẫn không.
- Hỏi sau khi chơi: "Thanh/ biểu tượng này nghĩa là gì?" - không hỏi "bạn có thích không".
- Thử ở điều kiện thật: điện thoại nhỏ ngoài sáng, TV từ ghế sofa, tay cầm; người thuận tay trái; người mới chơi game.
- Đo trong game (nếu có): tỉ lệ bỏ ở từng bước hướng dẫn, màn nào thoát nhiều, cài đặt nào hay bị đổi.
- Phương pháp: `ux-research`.

## Lỗi thường gặp
- Chữ đẹp trên màn hình thiết kế nhưng không đọc được trên điện thoại/ TV.
- HUD đặt theo toạ độ tuyệt đối - vỡ ở tỉ lệ màn khác; nút nằm dưới tai thỏ.
- Quá nhiều thứ thường trực; thông báo che điều khiển.
- Nút cảm ứng nhỏ, sát nhau, ngoài tầm ngón cái; nút tạm dừng cạnh nút hành động.
- Tay cầm không tới được một mục; không thấy tiêu điểm đang ở đâu.
- Màu là tín hiệu duy nhất (đỏ/ lục cho địch/ bạn).
- UI đẹp nhưng lạc khỏi thế giới game; hoặc hoà vào cảnh tới mức không thấy.
- Hoạt ảnh menu chậm, không bỏ qua được; màn kết quả bắt chờ.
- Hướng dẫn là tường chữ; hoặc không có cách xem lại.
- Phông thiếu dấu tiếng Việt, chữ rơi về phông dự phòng lệch kiểu; dấu bị cắt trong nút.
- Chữ nhúng trong ảnh; nút vỡ khi dịch.
- Không có phụ đề, không đổi được phím, không tắt được rung màn.
- Xác nhận mơ hồ ("Bạn chắc chứ? Có/ Không"); xoá dữ liệu lưu quá dễ.
- Sao chép giao diện của một game nổi tiếng thay vì thiết kế cho vòng lặp chơi của mình.
