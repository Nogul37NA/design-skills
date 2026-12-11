# Sticker in, phát hành và bản quyền

## Sticker in

### Kiểu cắt
- **Die-cut (bế đứt)**: cắt đứt cả lớp decal và lớp đế theo hình sticker - từng chiếc rời, hợp phát tặng, bán lẻ.
- **Kiss-cut (bế nửa)**: chỉ cắt lớp decal, đế còn nguyên - dễ bóc, phần đế thừa in được thông tin; dùng cho sticker rời có đế vuông và cho **tờ sticker** (nhiều hình trên một tờ).
- **Tờ sticker (sticker sheet)**: A6/ A5/ A4 nhiều hình kiss-cut - cách tốt để bán cả bộ.
- **Cuộn**: sticker dán bao bì số lượng lớn, dán máy hoặc tay - xem `packaging-design`.
- Hình cắt: tròn, vuông bo góc, hoặc theo đường bao hình (offset). Đường bao càng đơn giản càng cắt sạch.

### Chất liệu (thông lệ - hỏi xưởng mẫu thật)
| Chất liệu | Đặc điểm | Dùng cho |
|---|---|---|
| Decal giấy | rẻ, viết được lên, kém bền nước | dán sổ, bao bì khô, phát tặng ngắn hạn |
| Decal nhựa (PVC/ PP) trắng | bền nước, dai, màu tươi | laptop, bình nước, dùng lâu |
| Decal trong | nền trong suốt | cần in **lót trắng** dưới màu nếu muốn màu đặc |
| Decal kraft, decal bạc/ hologram, decal vỡ | hiệu ứng riêng | bao bì thủ công, tem bảo hành, bản đặc biệt |
- **Cán màng** bóng hoặc mờ: chống xước, chống nước, bền màu ngoài trời hơn; mờ sang hơn nhưng màu trầm xuống.
- Dùng ngoài trời/ xe/ mũ bảo hiểm: decal nhựa + mực chịu UV + cán màng; hỏi xưởng độ bền thực tế.
- Keo: thường, keo mạnh, keo bóc được không để lại vết - chọn theo bề mặt dán.

### Cỡ
- Sticker dán laptop/ sổ: phổ biến 4-8 cm; dán bao bì: 2-5 cm; tem niêm phong: 2-4 cm.
- Dưới ~2 cm: chỉ hình rất đơn giản, không chữ nhỏ; hỏi xưởng cỡ bế nhỏ nhất.
- In giấy thử cỡ thật, cắt, dán lên vật thật trước khi đặt.

### Tệp in
- **Vector** nếu có thể; ảnh raster **300 dpi ở cỡ in thật**; hệ màu theo yêu cầu xưởng (thường CMYK) - xem `print-production`.
- **Tràn lề (bleed)** 2-3 mm vượt ra ngoài đường cắt: nền/ viền kéo dài hết vùng tràn để dao lệch không lộ giấy trắng.
- **Vùng an toàn**: chữ và chi tiết quan trọng cách đường cắt >= 2-3 mm.
- **Viền trắng** quanh hình (sticker die-cut kiểu quen thuộc): đường cắt nằm **giữa** dải trắng, dải trắng rộng >= 2-3 mm mỗi phía - dao lệch nhẹ vẫn đẹp.
- **Đường cắt** là một nét vector kín trên **lớp riêng**, màu pha (spot) đặt tên theo quy ước của xưởng (thường "CutContour" hoặc tương tự), nét mảnh, không in. Tránh góc nhọn và khe hẹp (bo góc >= ~1 mm).
- Decal trong, decal kim loại: lớp **lót trắng** riêng theo quy ước xưởng.
- Chuyển chữ thành nét; nhúng ảnh; kèm bản PDF xem thử có hiện đường cắt.

### Xếp tờ
```
py scripts/stickerkit.py layout --size 50x50 --paper A4 --gap 3 --margin 8 --qty 200 --out out/sheet.svg
```
- Tính số sticker mỗi tờ (thử cả xoay 90°), số tờ cho số lượng cần, và ghi khuôn SVG: lớp `bleed` (vùng tràn) và lớp `cut` (đường cắt).
- **Khe** giữa các sticker thường >= 2-3 mm và >= 2 lần tràn lề; **lề tờ** tuỳ máy in và máy bế (kẹp giấy, dấu định vị).
- Đây là **ước lượng để lên phương án**; khổ in được, lề, khe tối thiểu, dấu định vị do xưởng quyết - xin khuôn của họ. Nhiều xưởng tự xếp tờ: chỉ cần gửi từng sticker kèm đường cắt.
- Tờ sticker bán lẻ: bố cục là một thiết kế - hình lớn nhỏ xen kẽ, tên bộ, thông tin tác giả ở phần đế.

### Duyệt và kiểm
- Xin **mẫu in thật** trên đúng chất liệu trước khi chạy số lượng: màu, độ lệch dao, độ bóc, độ bám.
- Kiểm hàng: lệch cắt, xước màng, bong mép, lệch màu giữa các tờ; thoả thuận dung sai và tỉ lệ hao hụt từ đầu.

## Phát hành sticker số

### Chuẩn bị gói
- **Tên bộ**: ngắn, có tên nhân vật; mô tả một câu nói rõ tính cách và dịp dùng.
- **Thứ tự**: sticker dùng nhiều nhất lên đầu (chào, ok, cảm ơn, cười).
- **Emoji/ từ khoá gắn với từng sticker** (nơi nền tảng yêu cầu): chọn emoji người dùng sẽ gõ khi cần câu đó - đây là cách sticker được gợi ý.
- **Ảnh bìa/ khay/ tab**: mặt nhân vật rõ nhất, cắt sát.
- Thông tin tác giả, liên kết, điều khoản dùng theo mẫu của nền tảng.

### Đường phát hành (kiểm quy trình hiện hành của từng nền tảng)
- **Tự đăng, dùng ngay**: một số nền tảng cho tạo gói qua bot/ công cụ trong ứng dụng và chia sẻ bằng liên kết.
- **Máy chủ/ không gian làm việc**: emoji và sticker do quản trị viên tải lên; số chỗ phụ thuộc cấp của máy chủ.
- **Qua duyệt**: chợ sticker của nền tảng (có chia doanh thu) hoặc kho ứng dụng - mất thời gian duyệt, có thể bị trả về.
- **Chương trình đối tác**: nền tảng chỉ nhận qua lời mời/ đăng ký nhà sáng tạo.
- Việc tạo tài khoản, chấp nhận điều khoản, khai thông tin thanh toán và bấm nộp là của **chủ bộ sticker**.

### Lý do thường bị từ chối/ gỡ
- Dùng nhân vật, logo, người nổi tiếng, hình ảnh của bên khác.
- Nội dung bạo lực, khiêu dâm, thù ghét, xúc phạm tôn giáo/ dân tộc, chính trị nhạy cảm, quảng cáo trá hình.
- Tệp sai thông số, nền không trong suốt, hình quá mờ/ quá nhỏ, sticker gần như trùng nhau.
- Sticker **khó dùng trong trò chuyện** (chỉ là logo, ảnh chụp, hình không biểu đạt gì).
- Chữ sai chính tả, ngôn ngữ không khớp thị trường đăng ký.
- Mỗi nền tảng có danh sách riêng - đọc trước khi vẽ, không phải sau khi bị trả về.

## Bản quyền và quyền hình ảnh
Thông tin chung, **không phải tư vấn pháp lý**.
- **Nhân vật tự sáng tạo**: giữ tệp gốc, bản phác có ngày tháng làm bằng chứng quá trình; cân nhắc đăng ký quyền tác giả/ nhãn hiệu khi nhân vật có giá trị thương mại.
- **Làm thuê**: hợp đồng ghi rõ ai sở hữu nhân vật, phạm vi dùng (nền tảng, thời hạn, lãnh thổ, có được in vật phẩm không), quyền chỉnh sửa và làm tiếp bộ sau.
- **Không dùng** khi chưa được phép: nhân vật phim/ truyện/ game, logo, ảnh chế có chủ, ca từ, khẩu hiệu đã đăng ký. "Vẽ lại theo phong cách riêng" không làm nó thành của mình.
- **Người thật** (bạn bè, đồng nghiệp, người nổi tiếng): cần sự đồng ý của người đó; bộ nội bộ cũng nên hỏi trước - sticker bị gửi đi rất xa.
- **Phông chữ**: kiểm giấy phép cho dùng trong sản phẩm phát hành/ bán.
- **Hình do công cụ AI tạo**: kiểm điều khoản công cụ và quy định của nền tảng nhận sticker; tình trạng bảo hộ có thể không rõ ràng.
- Sticker in bán: thêm nghĩa vụ ghi nhãn hàng hoá theo quy định nơi bán.

## Bộ sticker thương hiệu
- Mục tiêu là **được dùng**, không phải được thấy logo. Bộ sticker thương hiệu sống được khi người dùng gửi nó vì nó nói hộ họ.
- Mascot diễn tình huống đời thường của khách (đói, lười, chờ lương, thứ Hai) - sản phẩm/ logo xuất hiện nhẹ, ở một phần nhỏ của bộ.
- Giữ màu và nét nhận diện, nhưng cho phép giọng vui hơn tài liệu thương hiệu chính thức; thống nhất giới hạn với người giữ thương hiệu (`brand-identity`).
- Bộ theo chiến dịch/ mùa: nhỏ, ra đúng dịp, có ngày kết thúc.
- Đo: số lượt tải/ thêm bộ, số lượt gửi (nếu nền tảng cung cấp), sticker nào được gửi nhiều nhất - dùng để làm bộ sau.
- Bản in của cùng bộ (tờ sticker tặng kèm đơn hàng) nối trải nghiệm số với vật thật - xem `apparel-merch` cho bộ vật phẩm.
