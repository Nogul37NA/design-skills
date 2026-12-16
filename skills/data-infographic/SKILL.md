---
name: data-infographic
description: "Biểu đồ và infographic: chọn loại biểu đồ theo câu hỏi, tiêu đề là kết luận, tô sáng điểm chính, nhãn trực tiếp, số kiểu Việt, nguồn số liệu; infographic ảnh dài cho mạng xã hội, trang báo cáo, poster số liệu, slide số liệu. Luôn dùng khi vẽ biểu đồ, trình bày số liệu (kể cả tệp CSV/ Excel có sẵn), làm infographic, data viz, hoặc chỉ hỏi nên dùng loại biểu đồ nào."
---

# Data & Infographic

Infographic tốt trả lời **một câu hỏi** bằng số liệu thật, để người xem hiểu trong vài giây và tin được. Đẹp là để dễ hiểu, không thay sự thật. Dùng cùng: `design-foundations` (bố cục/ màu), `typography-lettering` (chữ Việt), `social-visual-design` (kích thước mạng xã hội), `presentation-deck-design` (slide số liệu), `editorial-layout` (báo cáo nhiều trang), `illustration-design` (biểu tượng/ minh hoạ), skill `dataviz` nếu có (bảng màu, quy tắc biểu đồ chung).

## Khi nào đọc file nào
- Chọn biểu đồ theo câu hỏi, quy tắc từng loại, lỗi gây hiểu sai, màu và chữ trong biểu đồ: `references/chart-choice.md`
- Kể chuyện và bố cục infographic: câu hỏi, cấu trúc khối, kích thước, nhịp, biểu tượng, chữ số kiểu Việt: `references/infographic-story.md`
- Trung thực dữ liệu, nguồn, làm sạch số, truy cập, kiểm trước khi đăng: `references/data-integrity.md`
- Công cụ: `scripts/infog.py`; mẫu: `assets/infographic.example.json`

## Quy trình
1. **Câu hỏi và người xem** (thiếu mới hỏi): infographic trả lời câu gì? ai xem, ở đâu (Facebook/ Zalo/ báo cáo in/ slide)? kích thước? dữ liệu nằm ở đâu, nguồn nào, năm nào?
2. **Dữ liệu trước, hình sau**: nhận số liệu từ người dùng (CSV, bảng, báo cáo); **không bịa số**. Thiếu dữ liệu: dùng số minh hoạ có **đánh dấu rõ** (`"illustrative": true` -> nhãn "Số liệu minh hoạ") và nói người dùng cần thay.
3. **Rút thông điệp**: mỗi biểu đồ một kết luận, viết thành **tiêu đề câu khẳng định** ("Trà xanh dẫn đầu với 42% lượt chọn"). 3-6 thông điệp cho một infographic.
4. **Chọn biểu đồ** theo loại câu hỏi (so sánh, xu hướng, thành phần, phân bố, thay đổi) - xem `chart-choice.md`. Ưu tiên thanh ngang và đường; donut <= 5 phần; không 3D.
5. **Viết spec JSON** (`assets/infographic.example.json`): header, số lớn, các biểu đồ (loại ở `"kind"`), trích nổi, mốc thời gian/ các bước, footer nguồn.
6. **Lint**: `py scripts/infog.py check spec.json` - tiêu đề là kết luận, có nguồn/ đơn vị, số phần, tổng %, trục.
7. **Dựng**: `py scripts/infog.py compose spec.json --out out --png` (1080 px rộng, ảnh dài) hoặc một biểu đồ: `py scripts/infog.py chart chart.json --out out --png`. Xem ảnh: số có khớp dữ liệu? nhãn đè nhau? dấu tiếng Việt?
8. **Kiểm trước khi giao**: so số trên ảnh với nguồn, tổng %, đơn vị, năm; đọc thử trên điện thoại; giao PNG + SVG + HTML + spec (để sửa số sau này).

## Nguyên tắc cốt lõi
- **Một biểu đồ, một thông điệp**; tiêu đề nói kết luận, phụ đề nói đo cái gì (đơn vị, phạm vi, thời gian).
- **Tô sáng một điểm, phần còn lại xám.** Màu là để chỉ chỗ cần nhìn, không để trang trí. Nhiều màu chỉ khi các nhóm cần phân biệt (<= 5-6).
- **Nhãn trực tiếp** thay chú giải xa; bỏ lưới dày, viền, bóng, 3D; số đặt ngay đầu thanh/ cuối đường.
- **Trục trung thực**: thanh/ cột **bắt đầu từ 0**; đường có thể không từ 0 nhưng phải ghi rõ trục; không cắt trục để phóng đại.
- **So sánh được bằng mắt**: độ dài (thanh) > vị trí (điểm) > góc/ diện tích (donut, bong bóng). Donut chỉ cho phần của tổng, <= 5 phần.
- **Số liệu thật, có nguồn và thời điểm.** Ghi "Nguồn: …, năm …" mỗi biểu đồ hoặc ở cuối; số minh hoạ phải gắn nhãn; không suy diễn nhân quả từ tương quan.
- **Số kiểu Việt nhất quán**: 1.250.000 (chấm hàng nghìn), 3,5 (phẩy thập phân), "tỷ/ triệu/ nghìn"; làm tròn hợp lý; đơn vị ghi rõ.
- **Đọc được trên điện thoại**: ảnh 1080 px rộng, chữ >= 20-22 px; ảnh dài cuộn dọc, mỗi khối một ý.
- **Tương phản và mù màu**: chữ >= 4,5:1, mảng đồ hoạ >= 3:1 so với nền; không dùng đỏ-xanh lá làm cặp phân biệt duy nhất; có nhãn chữ.
- **Biểu tượng là hỗ trợ**, không thay số: icon array (ô vuông 100) chỉ khi cần cảm giác "x trên 100 người".
- **Ít hơn là rõ hơn**: 3-6 biểu đồ cho một infographic; quá nhiều thì tách thành chuỗi.

## Công cụ (`scripts/infog.py`, chỉ thư viện chuẩn)
```
py scripts/infog.py themes
py scripts/infog.py check   assets/infographic.example.json
py scripts/infog.py compose assets/infographic.example.json --out out --png [--scale 2]
py scripts/infog.py chart   chart.json --out out --png
```
- **Biểu đồ**: `hbar` (thanh ngang, mặc định sắp xếp), `column` (cột, thời gian ngắn/ ít nhóm), `line` (xu hướng, nhãn cuối đường, tô sáng một chuỗi), `donut` (<= 5 phần, chữ giữa), `waffle` (100 ô), `stacked` (thanh chồng 100% theo nhóm), `dumbbell` (trước/ sau).
- **Khối compose**: `header, stats, chart, text, callout, timeline, steps, footer`; `"illustrative": true` ở cấp trang gắn nhãn minh hoạ cho mọi biểu đồ và footer.
- Theme `ink` (nền sáng) và `night` (nền tối); màu đã kiểm tương phản (`themes`). Số định dạng kiểu Việt tự động (`unit`, `decimals`).
- SVG có `<title>/<desc>` mô tả dữ liệu cho trình đọc màn hình. PNG cắt đúng khối nội dung.
- Chưa có: bản đồ, biểu đồ phân tán/ bong bóng, sankey, bảng nhiệt - dùng thư viện chuyên (D3, Vega-Lite, Datawrapper, Flourish, matplotlib) theo cùng nguyên tắc.
- `--png` cần Microsoft Edge + `py -m pip install playwright`.

## Checklist trước khi giao
- [ ] Có câu hỏi/ thông điệp chính; mỗi biểu đồ một tiêu đề kết luận + phụ đề đơn vị/ thời gian.
- [ ] Số trên hình khớp dữ liệu gốc (kiểm từng số); tổng % hợp lý; làm tròn nhất quán.
- [ ] Nguồn + năm cho mọi số; số minh hoạ có nhãn "Số liệu minh hoạ".
- [ ] Loại biểu đồ đúng câu hỏi; thanh/ cột từ 0; donut <= 5 phần; không 3D.
- [ ] Tô sáng đúng điểm cần nhìn; nhãn trực tiếp; không chú giải xa.
- [ ] Số kiểu Việt (1.250; 3,5), đơn vị rõ; chữ Việt đủ dấu.
- [ ] `check` không còn LỖI; tương phản đạt; đọc thử trên điện thoại.
- [ ] Giao PNG + SVG/ HTML + spec JSON; ghi rõ phần dữ liệu chưa xác minh.
