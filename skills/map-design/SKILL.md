---
name: map-design
description: "Bản đồ: chỉ đường (đám cưới, cửa hàng, sự kiện), sơ đồ khu/ mặt bằng hội chợ, bản đồ du lịch minh hoạ, bản đồ số liệu theo vùng (choropleth); ký hiệu, nhãn, chú giải, thước tỉ lệ, dữ liệu OSM, bản đồ Việt Nam đúng chủ quyền. Luôn dùng khi vẽ bản đồ, sơ đồ đường đi."
---

# Map Design

Bản đồ tốt trả lời **một câu hỏi cho một người đọc**: "đi đến đâu, đi thế nào", "chỗ nào nhiều/ ít". Mọi thứ không giúp trả lời câu hỏi đó là nhiễu - bản đồ thiết kế là bản đồ đã **bỏ bớt**. Dùng cùng: `data-infographic` (số liệu, tiêu đề là kết luận), `signage-environmental` (bảng bản đồ tại chỗ, "bạn đang ở đây"), `event-invitation-design` (bản đồ trên thiệp), `illustration-design` (bản đồ minh hoạ vẽ tay), `print-production` (in khổ lớn), `accessibility-localization` (màu, mù màu, song ngữ).

## Khi nào đọc file nào
- Nguyên tắc thiết kế bản đồ: loại bản đồ, thứ bậc, màu, ký hiệu, chữ và nhãn, chú giải, thước, bố cục trang, bản đồ minh hoạ, bản đồ trên web/ điện thoại: `references/cartography.md`
- Bản đồ số liệu: choropleth, chuẩn hoá, phân lớp, bảng màu, ký hiệu tỉ lệ, bản đồ điểm, khi nào không nên dùng bản đồ: `references/thematic-maps.md`
- Dữ liệu và pháp lý: nguồn dữ liệu (OpenStreetMap, ranh giới hành chính, Natural Earth), giấy phép, GeoJSON, toạ độ và phép chiếu, đơn giản hoá, bản đồ Việt Nam (chủ quyền, địa danh, đơn vị hành chính hiện hành): `references/map-data.md`
- Công cụ: `scripts/mapkit.py`; mẫu: `assets/event-map.example.json`, `assets/choropleth.example.json`, `assets/thi-tran-sen.geojson` (thị trấn giả định, toạ độ mét)

## Quy trình
1. **Câu hỏi và người đọc**: bản đồ để làm gì (tìm đường, chọn địa điểm, so sánh vùng), xem ở đâu (thiệp in, điện thoại, bảng tại chỗ, báo cáo), kích thước thật, ngôn ngữ.
2. **Dữ liệu**: chỉ lấy lớp cần (đường chính, nước, điểm mốc, khu vực); nguồn có giấy phép phù hợp; ranh giới và địa danh đúng thời điểm; số liệu có nguồn, năm, đã chuẩn hoá nếu là choropleth.
3. **Phạm vi và khái quát hoá**: khung vừa đủ (điểm đến + điểm xuất phát/ mốc nhận biết), bỏ ngõ nhỏ, làm thẳng đường quanh co khi là sơ đồ.
4. **Thứ bậc thị giác**: nền trầm - nước - khu vực - đường - điểm đích nổi bật nhất; màu và cỡ nói điều gì quan trọng.
5. **Dựng**: viết `map.json` (khung, crs, lớp, kiểu, nhãn, chú giải), `py scripts/mapkit.py render map.json --out out --png --pdf`; đọc cảnh báo nhãn bị bỏ, chỉnh ưu tiên/ cỡ/ `label_xy`.
6. **Hoàn thiện**: tiêu đề (với bản đồ số liệu: câu kết luận), chú giải, thước tỉ lệ, mũi tên bắc (nếu không ngầm hiểu), nguồn + bản quyền, ghi "minh hoạ" nếu không chính xác; tinh chỉnh trong trình vẽ vector nếu cần.
7. **Kiểm**: xem ở kích thước thật, in thử; người lạ dùng bản đồ tìm đường được không; `check` không còn LỖI; mù màu (`accessibility-localization cvd`).

## Nguyên tắc cốt lõi
- **Bỏ bớt là thiết kế**: mỗi đường, nhãn, màu phải giúp trả lời câu hỏi; bản đồ chỉ đường không cần mọi con phố.
- **Thứ bậc rõ**: điểm đích và tuyến đi nổi nhất; đường chính > đường nhánh; nền và vùng phụ trầm, ít bão hoà.
- **Màu có nghĩa quen thuộc**: nước xanh lam, cây xanh lục, đường trắng/ vàng nhạt trên nền ấm; màu nhấn dành cho thông tin chính.
- **Nhãn là nửa bản đồ**: điểm - nhãn bên phải trên; sông - chữ nghiêng màu nước theo dòng; vùng - chữ giãn ở tâm; không chồng, không đè ký hiệu; cỡ theo cấp quan trọng.
- **Đánh số thay vì nhồi nhãn**: nhiều điểm gần nhau -> số trong vòng tròn + danh sách bên cạnh.
- **Số liệu theo vùng phải chuẩn hoá**: tỉ lệ, mật độ, bình quân - không tô màu số đếm thô (vùng to sẽ "trông" nhiều).
- **Phân lớp có chủ đích**: 3-7 lớp, phương pháp ghi rõ, ngưỡng tròn số dễ đọc; vùng không có dữ liệu có ký hiệu riêng.
- **Trung thực về độ chính xác**: bản đồ minh hoạ/ sơ đồ không theo tỉ lệ phải ghi rõ; không vẽ đường đi qua chỗ không đi được.
- **Ghi nguồn và bản quyền** dữ liệu (OpenStreetMap: "© OpenStreetMap contributors"); không chụp màn hình bản đồ thương mại để dùng lại.
- **Bản đồ Việt Nam đúng chủ quyền**: thể hiện quần đảo Hoàng Sa, Trường Sa và các đảo thuộc chủ quyền Việt Nam; dùng đơn vị hành chính và địa danh hiện hành; không dùng dữ liệu ranh giới thể hiện sai chủ quyền.

## Công cụ (`scripts/mapkit.py`, chỉ thư viện chuẩn)
```
py scripts/mapkit.py render assets/event-map.example.json  --out out --png
py scripts/mapkit.py render assets/choropleth.example.json --out out --png --pdf
py scripts/mapkit.py classify 62 74 79 88 93 --k 3
py scripts/mapkit.py check  map.json
```
- **render**: SVG (chữ thật, sửa tiếp được trong trình vẽ vector), `--png` (`--scale 2` cho ảnh nét), `--pdf` vector đúng khổ (`size_mm`). Khung: tiêu đề, phụ đề, vùng bản đồ có viền, chú giải tự sinh, thước tỉ lệ 1-2-5 (đúng khoảng cách thật theo vĩ độ với `lonlat`), mũi tên bắc, dòng nguồn + ghi chú.
- **Spec**: `title`, `subtitle`, `source`, `note`, `illustrative`, `crs` (`lonlat` | `local` mét), `size` [px] hoặc `size_mm`, `bounds` [x0, y0, x1, y1] theo toạ độ dữ liệu, `padding`, `style` (`bg`, `font`, `label_size`…), `legend_position`, `north`, `scale_bar`, `layers`.
- **Lớp**: `polygon` (`style`, `category` + `colors`, `choropleth` {`field`, `k`, `method` | `breaks`, `palette` `xanh-la|xanh-lam|cam|tim|xam` hoặc phân kỳ `lam-do|luc-tim` với `diverging`, `unit`, `title`, `normalized`, `show_values`}), `line` (`style` hoặc `style_field` + `styles` với `stroke`, `width`, `casing`, `dash`, `legend`; nhãn theo hướng đường, `label_on_line` cho sông), `point` (`symbol` `circle|square|pin|number`, `category`, `colors`, `index` danh sách đánh số). Chung: `data` (tệp GeoJSON hoặc nội tuyến), `filter` {thuộc tính: giá trị}, `label`, `label_size`, `label_color`, `italic`, `priority` (nhỏ = đặt trước), `fit` (có tính vào khung không). Thuộc tính đối tượng `label_xy` đặt nhãn vùng bằng tay, `no` số thứ tự điểm.
- **Nhãn**: thử nhiều vị trí quanh điểm, tránh chồng nhãn/ ký hiệu/ chú giải/ thước; nhãn không đặt được được báo tên - sửa bằng ưu tiên, cỡ, `label_xy`, đánh số, hoặc phóng khung.
- **classify**: so sánh ngưỡng quantile/ khoảng đều/ ngắt tự nhiên (Jenks) và số vùng mỗi lớp.
- **check**: tiêu đề, nguồn (+ ghi công OpenStreetMap), ghi "minh hoạ", thước, NFC, choropleth (chuẩn hoá, số lớp, đơn vị, âm/ dương -> phân kỳ, bảng màu sai loại), quá nhiều nhóm màu điểm, nhãn nhỏ, nhãn bị bỏ.
- PNG/ PDF cần Microsoft Edge + `py -m pip install playwright`. Script không tải dữ liệu bản đồ: người dùng cung cấp GeoJSON (tự vẽ, trích OpenStreetMap, ranh giới chính thức).

## Checklist trước khi giao
- [ ] Bản đồ trả lời đúng câu hỏi; điểm đích/ thông tin chính nổi bật nhất; đã bỏ chi tiết thừa.
- [ ] Nhãn đọc được ở kích thước thật (màn hình >= 11 px, in >= 6-7 pt), không chồng; địa danh đúng chính tả, đủ dấu, đúng tên hiện hành.
- [ ] Chú giải đủ mọi ký hiệu/ màu đang dùng; thước tỉ lệ (hoặc ghi "không theo tỉ lệ"); hướng bắc khi cần.
- [ ] Nguồn dữ liệu, năm, bản quyền (OSM...), ghi "minh hoạ" nếu là sơ đồ/ dữ liệu giả định.
- [ ] Choropleth: dữ liệu đã chuẩn hoá, 3-7 lớp, phương pháp phân lớp ghi rõ, vùng thiếu dữ liệu có ký hiệu, tiêu đề là kết luận.
- [ ] Màu phân biệt được khi mù màu/ in đen trắng; tương phản nhãn đủ.
- [ ] Bản đồ có lãnh thổ Việt Nam: đủ Hoàng Sa, Trường Sa, đường biên giới và đơn vị hành chính đúng; đã đối chiếu dữ liệu chính thức.
- [ ] `check` không LỖI; đã xem/ in thử ở kích thước thật; người lạ thử dùng.
