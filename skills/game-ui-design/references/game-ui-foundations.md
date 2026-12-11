# Nền tảng giao diện game

## Bốn loại giao diện
| Loại | Nằm ở đâu | Ví dụ | Khi dùng |
|---|---|---|---|
| **Non-diegetic** | lớp phủ trên màn hình, nhân vật không thấy | thanh máu ở góc, bộ đếm, bản đồ nhỏ | rõ, nhanh; mặc định cho phần lớn game |
| **Diegetic** | trong thế giới game, nhân vật cũng thấy | đồng hồ trên tay nhân vật, số đạn in trên súng, bản đồ giấy cầm tay | tăng nhập vai; khó đọc hơn, tốn công |
| **Spatial** | trong không gian 3D nhưng nhân vật không thấy | vòng chọn dưới chân, đường dẫn hướng, tên trên đầu | gắn thông tin vào đúng vật thể |
| **Meta** | hiệu ứng trên màn hình phản ánh trạng thái | viền đỏ khi sắp chết, màn mờ khi choáng | cảm xúc, cảnh báo khẩn; không thay số liệu chính xác |
- Phối hợp: thông tin cần **chính xác** (số tiền, số đạn) dùng lớp phủ; thông tin cần **cảm nhận** (nguy hiểm, hướng bị đánh) dùng meta/ spatial.
- Càng nhập vai (kinh dị, phiêu lưu kể chuyện) càng ít lớp phủ; càng cạnh tranh/ chiến thuật càng cần số liệu rõ.

## Thứ bậc thông tin
Với mỗi thông tin, hỏi: người chơi cần nó **khi nào** và **gấp tới đâu**?
| Mức | Là gì | Xử lý |
|---|---|---|
| 1 - sống còn, liên tục | máu, đạn/ năng lượng, mục tiêu trước mặt, hồi chiêu | luôn hiện, gần vùng nhìn, đọc bằng **hình** (thanh, vòng) trước chữ |
| 2 - cần thường xuyên | bản đồ nhỏ, nhiệm vụ đang làm, tài nguyên | ở mép, nhỏ hơn; có thể mờ đi khi không đổi |
| 3 - theo sự kiện | nhận vật phẩm, lên cấp, thông báo | hiện rồi tự biến mất; xếp hàng, không chồng |
| 4 - khi người chơi muốn | chỉ số chi tiết, túi đồ, bảng kỹ năng, cài đặt | sau một nút; không ở HUD |
- **Phép thử 5 giây**: thông tin không ảnh hưởng quyết định trong 5 giây tới thì không ở HUD thường trực.
- **Hiện theo ngữ cảnh**: thanh máu đầy thì mờ/ ẩn, bị đánh thì hiện; gợi ý nút chỉ hiện khi tới gần vật tương tác.
- Thay đổi quan trọng phải **thu hút mắt**: nhấp nháy ngắn, đổi màu, phóng nhẹ - mắt ngoại vi nhạy với chuyển động hơn là với chữ.
- Gom nhóm theo ý nghĩa (trạng thái nhân vật một góc, bản đồ - nhiệm vụ một góc, hành động một góc); vị trí cố định suốt game để thành phản xạ.

## Nền tảng và cách điều khiển
| | Di động | PC | Console/ TV | Máy cầm tay |
|---|---|---|---|---|
| Khoảng cách xem | ~30 cm | ~60 cm | ~2,5-3 m | ~35 cm |
| Điều khiển | ngón tay che màn hình | chuột chính xác + phím | tay cầm, không có con trỏ | tay cầm, có thể cảm ứng |
| Lưu ý | tầm ngón cái, vùng an toàn tai thỏ, phiên ngắn, một tay hay hai tay | rê chuột (hover), phím tắt, nhiều độ phân giải, siêu rộng | tiêu điểm rõ, mép TV bị cắt, chữ lớn | màn nhỏ độ phân giải thấp, chữ phải lớn |
- **Thiết kế từ nền tảng khó nhất** (thường là màn nhỏ nhất hoặc xa nhất), rồi nới ra. UI làm cho PC đem sang TV/ máy cầm tay gần như luôn có chữ quá nhỏ.
- **Tay cầm**: mọi mục phải tới được bằng phím hướng; luôn có một mục đang được chọn (tiêu điểm) nhìn rõ từ 3 m (viền dày + phóng nhẹ + đổi sáng, không chỉ đổi màu); thứ tự di chuyển theo vị trí hình học; nút xác nhận/ quay lại nhất quán; hiện **gợi ý nút** ở chân màn hình; biểu tượng nút đổi theo thiết bị đang dùng.
- **Chuột**: trạng thái rê, vùng bấm rộng hơn hình, cuộn, chuột phải/ kéo thả cho túi đồ; phím tắt hiện ngay trên nút.
- **Cảm ứng**: không có trạng thái rê - đừng giấu thông tin sau rê chuột; ngón tay che thứ nó chạm - phản hồi phải hiện **bên cạnh/ phía trên** ngón.

## Vùng an toàn và tỉ lệ màn hình
- **Điện thoại**: tai thỏ/ đục lỗ một bên khi cầm ngang (bên nào tuỳ chiều xoay - chừa cả hai), góc bo, thanh điều hướng phía dưới. Dùng vùng an toàn hệ điều hành trả về; **nền** tràn hết màn, **nội dung** nằm trong vùng an toàn.
- **TV**: một số TV cắt mép hình (overscan) - giữ chữ và điều khiển trong khoảng 90% giữa màn hình; cho người chơi chỉnh vùng hiển thị nếu được.
- **Neo (anchor)**: mỗi phần tử neo vào góc/ cạnh gần nhất, không đặt theo toạ độ tuyệt đối. Màn rộng hơn thì HUD giãn ra mép; màn hẹp hơn (4:3) thì các nhóm xích lại - kiểm chồng lấn ở tỉ lệ hẹp nhất.
- **Siêu rộng 21:9/ 32:9**: đừng để HUD dính mép xa tầm mắt - giới hạn HUD trong khung 16:9 giữa hoặc cho chỉnh.
- **Co giãn**: chọn một khung tham chiếu (vd 1920 x 1080), co theo chiều cao hoặc theo tỉ lệ nhỏ hơn; cho người chơi **thanh trượt cỡ UI** (80-130%).
- `gameui.py build` vẽ cùng một HUD trên các thiết bị mẫu để soát việc này.

## Cỡ chữ
- Thứ quyết định là **góc nhìn** = cỡ thật / khoảng cách, không phải số px. Quy tắc dùng ở đây: cỡ chữ (em) nên >= **20 phút góc**, dưới 15 là quá nhỏ.

| Thiết bị mẫu | Xem từ | Tối thiểu (~15') | Nên (~20') |
|---|---|---|---|
| Điện thoại 6,1" 1080p ngang | 30 cm | ~22 px | ~30 px |
| Máy tính 24" 1080p | 60 cm | ~10 px | ~13 px (thân bài nên 16-18) |
| TV 55" 1080p | 3 m | ~21 px | ~28 px |
| TV 32" 720p | 2,5 m | ~20 px | ~27 px (ở 720p) |
| Máy cầm tay 7" 800p | 35 cm | ~13 px | ~18 px |

  (số tính bằng `gameui.py size`; px là điểm ảnh thật của thiết bị)
- Chữ đọc **khi đang hành động** cần lớn hơn chữ đọc trong menu; số quan trọng (máu, đạn, thời gian) lớn nhất.
- Phông: nét đều, khoảng hở chữ rộng, phân biệt rõ 1/l/I, 0/O; chữ số **đều bề rộng** (tabular) cho bộ đếm để không giật. Phông trang trí chỉ cho tiêu đề.
- **Tiếng Việt**: phông phải đủ dấu (ă â ê ô ơ ư đ + 5 thanh, cả chữ hoa có dấu chồng Ấ Ễ Ộ); nhiều phông game/ pixel thiếu - thử chuỗi "Ấp Ủ Ước Mơ Đường Trường Nguyễn" trước khi chọn. Giãn dòng >= 1,3; chừa chỗ phía trên cho dấu trong nút và nhãn.
- Chữ trên hình game: luôn có viền, bóng hoặc tấm nền bán trong suốt - nền phía sau thay đổi liên tục.
- Tương phản: chữ/ nền >= 4,5:1 (chữ lớn 3:1); phần tử đồ hoạ mang nghĩa >= 3:1.

## Vùng chạm (cảm ứng)
- Tối thiểu ~7 mm (44 pt/ 48 dp); **nút hành động bấm không nhìn** nên 9-12 mm trở lên; cách nhau >= 1,5-2 mm.
- Vùng chạm có thể lớn hơn hình vẽ. Nút sát mép: kéo vùng chạm ra tận mép.
- Hai ngón cái quét hai cung tròn từ hai góc dưới (cầm ngang); giữa màn và mép trên khó với - đặt thứ ít bấm (tạm dừng, bản đồ) ở trên.
- Chi tiết bố trí điều khiển cảm ứng: `game-hud-screens.md`.

## Phản hồi - "game feel"
- Mọi thao tác có đáp lại **trong ~100 ms**: nút lún/ sáng, tiếng bấm, rung nhẹ. Không phản hồi = người chơi bấm lại.
- Trạng thái nút: thường, tiêu điểm/ rê, nhấn, khoá (kèm lý do), đang hồi (vòng quét + số giây).
- Thay đổi số: đếm chạy, bật nhẹ, đổi màu thoáng qua (tăng/ giảm), số bay ra từ nơi phát sinh về bộ đếm.
- Thanh máu: phần vừa mất hiện màu khác rồi rút dần - thấy được vừa mất bao nhiêu.
- Chuyển cảnh UI nhanh: 100-200 ms cho phần tử, 200-350 ms cho màn; menu dùng hằng ngày không bắt chờ hoạt ảnh; cho bỏ qua.
- "Juice" phục vụ rõ ràng: phần thưởng lớn thì ăn mừng lớn, thao tác thường thì gọn. Tôn trọng cài đặt giảm chuyển động/ rung màn hình.
- Âm thanh UI là một nửa phản hồi: bấm, xác nhận, lỗi, nhận thưởng - cùng một họ âm.
- Nguyên lý easing, thời lượng: `motion-design`.

## Phong cách hình ảnh
- UI thuộc về **thế giới của game**: chất liệu, hình khối, phông, biểu tượng lấy từ bối cảnh (gỗ - giấy cho phiêu lưu dân gian; kính - đường mảnh cho khoa học viễn tưởng) - nhưng độ rõ đi trước trang trí.
- UI phải **tách khỏi hình game**: khác độ bão hoà/ độ sáng với cảnh, có viền hoặc nền; cảnh rực thì UI trầm và ngược lại.
- Một hệ: bo góc, độ dày viền, bóng, bảng màu, 2 phông; biểu tượng cùng lưới và nét (`icon-system`).
- **Màu mang nghĩa nhất quán** trong cả game: nguy hiểm, hồi phục, tiền, độ hiếm, phe. Mỗi nghĩa kèm **hình dạng/ biểu tượng** riêng - xem trợ năng.
- Thử phong cách trên ảnh chụp game thật, cảnh sáng nhất và tối nhất.
- Quy trình: khung xám -> 2-3 hướng phong cách trên một màn -> bộ thành phần (nút, khung, thanh, ô vật phẩm, hộp thoại) -> áp cho mọi màn.
