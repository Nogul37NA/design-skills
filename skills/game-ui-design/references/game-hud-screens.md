# HUD và các màn hình

## Bố cục HUD
- **Giữa màn là của game.** HUD ở bốn góc và mép; chỉ tâm ngắm, gợi ý tương tác, cảnh báo khẩn mới vào giữa.
- Thông tin liếc nhiều nhất đặt gần hướng mắt thường nhìn (với game góc nhìn thứ ba: quanh nhân vật, phía dưới giữa hoặc góc dưới).
- Bố cục quen thuộc theo quy ước chung (không của riêng game nào):
  - góc trên trái: trạng thái nhân vật (máu, năng lượng, chân dung)
  - góc trên phải: bản đồ nhỏ, tạm dừng, tài nguyên
  - mép trái/ phải giữa: nhiệm vụ, nhật ký sự kiện
  - góc dưới: hành động, kỹ năng, vật phẩm nhanh (cảm ứng: hai cụm điều khiển)
  - trên giữa: thời gian, điểm, thanh máu trùm; thông báo
- Theo quy ước của thể loại giúp người chơi không phải học lại - phá quy ước cần lý do.
- HUD phủ dưới ~15-25% diện tích; đếm phần tử thường trực: quá 10-12 là dấu hiệu cần gom/ ẩn.
- Cho tuỳ chỉnh: độ mờ HUD, bật/ tắt từng phần, cỡ; chế độ HUD tối giản.

### Theo thể loại (điểm cần chú ý)
| Thể loại | HUD cần |
|---|---|
| Hành động/ phiêu lưu | máu, năng lượng, vật phẩm nhanh, mục tiêu; ẩn khi khám phá |
| Bắn súng | tâm ngắm, đạn, máu, hướng bị bắn (meta), la bàn/ bản đồ nhỏ |
| Nhập vai | thanh kỹ năng + hồi chiêu, trạng thái (buff/ debuff), nhiệm vụ, nhiều menu sâu |
| Chiến thuật/ xây dựng | tài nguyên, lựa chọn đang chọn, bảng lệnh, bản đồ nhỏ; mật độ cao - chữ nhỏ hơn nhưng vẫn đủ ngưỡng |
| Giải đố/ casual | số lượt/ thời gian, mục tiêu màn, điểm; gần như không HUD khác |
| Đua xe/ thể thao | vị trí, vòng, tốc độ, bản đồ đường; thời gian lớn |
| Đối kháng | hai thanh máu đối xứng, thời gian giữa, thanh chiêu |
| Chạy vô tận/ arcade | điểm lớn, mạng, vật phẩm đang kích hoạt |

### Thành phần
- **Thanh (máu, năng lượng)**: đọc bằng độ dài trước con số; chia vạch nếu cần ước lượng; phần vừa mất rút chậm; sắp cạn thì nhấp nháy + meta (viền màn). Thanh ngắn quá (< ~3% bề ngang) không đọc được mức.
- **Vòng hồi chiêu**: quét kim đồng hồ phủ lên biểu tượng + số giây; sẵn sàng thì loé sáng.
- **Bản đồ nhỏ**: xoay theo hướng nhìn hoặc cố định Bắc (cho chọn); biểu tượng ít loại, hình dạng khác nhau; mục tiêu ngoài bản đồ ghim ở viền.
- **Dấu mục tiêu/ la bàn**: khoảng cách kèm theo; giới hạn số dấu cùng lúc.
- **Thông báo/ nhật ký**: xếp hàng dọc, tự mất sau 3-5 giây, gộp cái trùng ("x3"); không che điều khiển.
- **Gợi ý tương tác**: biểu tượng nút + động từ ("Mở", "Nói chuyện") cạnh vật thể.
- **Số sát thương bay**: cỡ theo độ lớn, màu theo loại; cho tắt.
- **Phụ đề**: xem trợ năng.

## Điều khiển cảm ứng
- **Hai cụm**: trái di chuyển (cần ảo), phải hành động. Vùng giữa và trên để nhìn/ vuốt camera.
- **Cần ảo**: loại **nổi** (xuất hiện ở chỗ ngón cái chạm trong nửa trái) dễ dùng hơn loại cố định; đường kính nền ~18-25 mm; có vùng chết nhỏ ở tâm; hiện mờ khi không dùng.
- **Nút hành động**: nút chính lớn nhất (>= 12-15 mm) ở chỗ ngón cái phải nghỉ tự nhiên; nút phụ xếp vòng cung quanh nó theo tần suất; nút càng ít dùng càng xa và nhỏ (nhưng >= 7 mm).
- Tối đa ~4-5 nút hành động thường trực; nhiều hơn thì dùng nút theo ngữ cảnh, giữ - kéo, vuốt, bánh xe chọn.
- Ngón tay che nút: biểu tượng lớn, đơn giản; hồi chiêu hiện quanh viền; phản hồi nhấn bằng phóng to/ sáng + rung.
- Cho người chơi **kéo thả sắp lại nút, đổi cỡ, độ mờ**, và đảo tay trái/ phải.
- Màn dọc một tay: điều khiển ở nửa dưới; trên cùng chỉ để xem.
- Tránh mép dưới cùng và các góc bo (cử chỉ hệ thống); chừa vùng an toàn.
- Cử chỉ (vuốt, chụm) phải được dạy và có cách thay thế bằng nút.

## Luồng màn hình
- Từ mở game tới **đang chơi**: càng ít bước càng tốt (người quay lại: 1-2 chạm - nút "Chơi tiếp" là mặc định).
- Mọi màn có lối **quay lại** nhất quán (cùng vị trí, cùng nút tay cầm); không ngõ cụt.
- Menu sâu tối đa ~3 tầng; biết mình đang ở đâu (tiêu đề màn, tab đang chọn).
- Hộp thoại không mở chồng hộp thoại.
- Vẽ và soát bằng `gameui.py flow`.

## Các màn
### Màn tiêu đề và menu chính
- Tên game, một hành động chính nổi bật (Chơi/ Chơi tiếp), các mục phụ nhỏ hơn: Chơi mới, Cài đặt, (Cửa hàng), Giới thiệu, Thoát (PC).
- Tiêu điểm mặc định nằm ở hành động chính. Phiên bản game ở góc. Nền là thế giới game, không tranh với menu.

### Tạm dừng
- Dừng hẳn game (chơi đơn), làm tối/ mờ cảnh; mục: **Tiếp tục** (mặc định), Cài đặt, Chơi lại/ Điểm lưu gần nhất, Thoát về menu (có xác nhận nếu mất tiến trình).
- Mở bằng một nút luôn thấy (di động) hoặc nút chuẩn của tay cầm; tự tạm dừng khi mất tiêu điểm/ có cuộc gọi/ rút tay cầm.
- Game trực tuyến không dừng được: nói rõ, vẫn cho mở cài đặt.

### Cài đặt
- Nhóm: Âm thanh (tổng, nhạc, hiệu ứng, lời thoại), Hình ảnh, Điều khiển (độ nhạy, đảo trục, đổi phím, rung), Trò chơi (độ khó, ngôn ngữ), Trợ năng (phụ đề, cỡ chữ, mù màu, giảm rung/ chớp), Tài khoản.
- Áp dụng **ngay** và thấy/ nghe được kết quả khi đang chỉnh; có "Về mặc định"; mỗi mục có mô tả một dòng.
- Trợ năng và phụ đề nên hỏi ngay lần mở đầu tiên, trước đoạn phim đầu.

### Túi đồ, trang bị
- Lưới ô đều; ô đủ lớn cho biểu tượng + số lượng; độ hiếm bằng màu viền **và** dấu/ hình góc.
- Chọn ô -> bảng chi tiết bên cạnh (tên, mô tả, chỉ số, **so sánh** với đồ đang dùng bằng mũi tên tăng/ giảm + số).
- Lọc, sắp xếp, đánh dấu mới; thao tác chính một nút (dùng/ trang bị), thao tác phá huỷ cần giữ hoặc xác nhận.
- Chuột: kéo thả + chuột phải; tay cầm: con trỏ theo ô + bảng lệnh; cảm ứng: chạm chọn, nút hành động rõ.

### Cửa hàng
- Giá rõ, **đơn vị tiền rõ** (tiền thật kèm ký hiệu tiền tệ; tiền trong game kèm biểu tượng); số dư luôn thấy.
- Bước xác nhận trước khi trừ tiền; nói rõ được gì; vật phẩm ngẫu nhiên thì công bố tỉ lệ.
- Xem đạo đức kiếm tiền trong `game-ui-production.md`.

### Kết quả (thắng/ thua/ hết màn)
- Thứ tự: kết quả (thắng/ thua) -> điểm/ sao/ thưởng (cho hiện lần lượt, **bấm để bỏ qua**) -> hành động: **Tiếp/ Chơi lại** (mặc định), Về menu.
- Thua: chơi lại càng nhanh càng tốt, không trừng phạt bằng chờ đợi; nói ngắn vì sao thua nếu có ích.

### Tải (loading)
- Có tiến trình hoặc chuyển động cho biết không treo; mẹo chơi ngắn, đọc kịp; chuyển cảnh mượt vào game.

### Hướng dẫn đầu game (onboarding)
- **Dạy bằng chơi**: mỗi lần một cơ chế, ngay lúc cần, trong tình huống an toàn; người chơi làm rồi mới qua.
- Chữ ngắn (một câu) + chỉ vào đúng chỗ trên màn; không tường chữ, không bắt đọc 5 màn trước khi chơi.
- Cho bỏ qua với người đã biết; xem lại được trong menu (mục Trợ giúp/ Điều khiển).
- Mở dần giao diện: HUD và menu phức tạp chỉ hiện khi tính năng được mở.
- Nhắc lại theo ngữ cảnh nếu người chơi lâu không dùng một cơ chế.

### Hộp thoại và xác nhận
- Chỉ dùng cho việc cần quyết định; tiêu đề là câu hỏi cụ thể, nút là **động từ** ("Thoát màn", "Ở lại"), không "Có/ Không" mơ hồ.
- Hành động phá huỷ (xoá lưu, bán đồ hiếm): nút nguy hiểm không phải mặc định; cân nhắc giữ-để-xác-nhận.
- Đóng được bằng nút quay lại; không tự đóng khi đang cần đọc.
- Chữ giao diện: `ux-writing`.

### Lời thoại và phụ đề
- Tên người nói, tối đa 2 dòng, ~35-40 ký tự/ dòng trên TV; nền tối bán trong suốt; cỡ chỉnh được.
- Tự chạy hoặc bấm để tiếp (cho chọn); bỏ qua được; xem lại lịch sử thoại với game nhiều truyện.
