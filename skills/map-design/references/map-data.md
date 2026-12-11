# Dữ liệu bản đồ, toạ độ và pháp lý

(Thông tin chung để làm đúng hướng, không phải tư vấn pháp lý - đối chiếu văn bản và giấy phép hiện hành.)

## Nguồn dữ liệu
| Nguồn | Có gì | Giấy phép/ lưu ý |
|---|---|---|
| OpenStreetMap | đường, toà nhà, sông hồ, điểm (POI), ranh giới | ODbL - được dùng, kể cả thương mại, phải ghi "© OpenStreetMap contributors"; chia sẻ lại cơ sở dữ liệu phái sinh theo điều kiện ODbL |
| Natural Earth | bản đồ nền tỉ lệ nhỏ (quốc gia, sông, thành phố) | phạm vi công cộng; ranh giới thể hiện theo thực tế kiểm soát, **có thể không đúng quan điểm chủ quyền Việt Nam** - kiểm và chỉnh |
| Dữ liệu ranh giới hành chính của cơ quan nhà nước | ranh giới tỉnh, xã | dùng nguồn chính thức, đúng thời điểm sắp xếp hành chính |
| Bộ dữ liệu ranh giới toàn cầu khác | ranh giới nhiều cấp | đọc giấy phép (nhiều bộ cấm dùng thương mại), kiểm chủ quyền và cập nhật |
| Tự vẽ/ số hoá | sơ đồ khu, sự kiện, campus | toạ độ mét cục bộ (`crs: local`) là đủ cho sơ đồ |
- Ảnh chụp màn hình bản đồ thương mại (ứng dụng bản đồ phổ biến) để in/ đăng lại thường **vi phạm điều khoản** - dùng dữ liệu mở hoặc nút/ link mở bản đồ.
- Số liệu thống kê theo vùng: tổng cục/ cục thống kê, bộ ngành - ghi năm, mã vùng để ghép đúng ranh giới.

## GeoJSON
- Toạ độ thứ tự **[kinh độ, vĩ độ]** (không phải vĩ - kinh), hệ WGS84 (EPSG:4326).
- Đối tượng: Point, LineString, Polygon (vòng ngoài + lỗ), Multi*; `properties` chứa tên, mã, giá trị.
- Tệp ranh giới chi tiết rất nặng -> đơn giản hoá (giữ hình dạng nhận ra được ở tỉ lệ dùng; các công cụ đơn giản hoá bản đồ có thuật toán giữ ranh giới chung không hở).
- Ghép số liệu theo **mã** vùng, không theo tên (tên có biến thể dấu, "Tp.", "Thành phố").
- `mapkit.py` đọc GeoJSON trực tiếp; lọc lớp bằng `filter` theo thuộc tính.

## Phép chiếu
- Web Mercator (`crs: lonlat` trong script): chuẩn bản đồ web, giữ góc và hình dạng nhỏ, **phóng đại diện tích về phía cực** - ở vĩ độ Việt Nam sai lệch vừa phải, dùng tốt cho thành phố/ tỉnh/ quốc gia.
- Bản đồ thế giới/ châu lục so sánh diện tích: dùng phép chiếu đồng diện tích (Equal Earth…) - dựng bằng phần mềm GIS rồi xuất SVG.
- Thước tỉ lệ trên Mercator chỉ đúng gần vĩ độ giữa khung - với bản đồ quốc gia trải dài (Việt Nam ~15 độ vĩ), ghi thước "tại vĩ độ …" hoặc bỏ thước.
- Hệ toạ độ quốc gia VN-2000 dùng trong đo đạc/ địa chính - chuyển sang WGS84 trước khi dùng với dữ liệu web.

## Bản đồ có lãnh thổ Việt Nam
- Thể hiện đầy đủ chủ quyền: đất liền, các đảo, **quần đảo Hoàng Sa (thuộc thành phố Đà Nẵng) và quần đảo Trường Sa (thuộc tỉnh Khánh Hoà)**, vùng biển - theo dữ liệu, bản đồ chính thức của cơ quan có thẩm quyền.
- Luật Đo đạc và bản đồ (2018) và các nghị định hướng dẫn, xử phạt quy định về xuất bản, phát hành bản đồ; bản đồ thể hiện sai chủ quyền, biên giới có thể bị xử phạt, thu hồi - ấn phẩm, quà tặng, hình in trên áo, bao bì, ứng dụng đều bị kiểm tra.
- Dữ liệu ranh giới quốc tế/ mở có thể thiếu Hoàng Sa, Trường Sa hoặc vẽ "đường lưỡi bò" (đường chín đoạn) - **không dùng** dữ liệu, ảnh bản đồ, quả địa cầu có đường này.
- Bản đồ Việt Nam ở tỉ lệ nhỏ (một trang): đặt khung phụ/ vị trí cho Hoàng Sa, Trường Sa có ghi tên; không cắt bỏ vì "không vừa khung".
- **Đơn vị hành chính**: năm 2025 Việt Nam sắp xếp lại đơn vị hành chính (sáp nhập tỉnh, bỏ cấp huyện, sắp xếp xã) - dùng danh sách và ranh giới hiện hành, ghi rõ thời điểm; số liệu theo đơn vị cũ cần quy đổi trước khi lên bản đồ mới.
- Địa danh: tiếng Việt có dấu, NFC, theo tên chính thức; tên nước ngoài theo cách viết thông dụng hoặc chính thức.

## Quyền riêng tư và an toàn
- Không đánh dấu địa chỉ nhà riêng, vị trí cá nhân khi không có đồng ý; bản đồ khách hàng/ ca bệnh dùng mức tổng hợp (vùng), không chấm từng địa chỉ.
- Khu vực quân sự, hạ tầng nhạy cảm: không đăng chi tiết.
- Bản đồ sơ tán, an toàn (PCCC) theo quy chuẩn chuyên ngành - xem `signage-environmental`.

## Bàn giao
- SVG (chữ thật, lớp rõ) + PNG/ PDF đúng kích thước dùng; tệp dữ liệu GeoJSON đã đơn giản hoá; spec `map.json` để dựng lại khi dữ liệu đổi.
- Ghi nguồn, năm, giấy phép, người phụ trách cập nhật (sự kiện hằng năm, đơn vị hành chính thay đổi).
