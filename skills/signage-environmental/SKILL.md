---
name: signage-environmental
description: "Biển báo, biển hiệu và hệ thống định hướng (wayfinding): bệnh viện, trường học, văn phòng, trung tâm thương mại, bãi xe, sự kiện; điểm ra quyết định, cỡ chữ theo khoảng cách nhìn, song ngữ, mũi tên, độ cao lắp, vật liệu, sơ đồ tầng. Luôn dùng khi thiết kế biển chỉ dẫn, biển hiệu, signage; mọi câu hỏi biển hiệu cần chữ cao bao nhiêu để đọc từ xa (10 m, 20 m, 50 m) đều dùng skill này."
---

# Signage & Environmental Graphics

Biển tốt giúp người lạ **đi đúng đường mà không phải hỏi**, ở tốc độ đang đi, trong ánh sáng thật. Một hệ biển là một **hệ thống**: cùng tên gọi, cùng biểu tượng, cùng vị trí lắp, lặp lại đến khi người dùng tin nó. Dùng cùng: `brand-identity` (màu, chữ, logo), `typography-lettering` (chữ Việt dễ đọc, chữ cắt CNC), `print-production` (in, vật liệu, gia công), `illustration-design` (biểu tượng, supergraphic), `3d-design` (dựng phối cảnh biển trong không gian), `event-invitation-design` (backdrop, standee sự kiện).

## Khi nào đọc file nào
- Chiến lược định hướng: khảo sát, luồng đi, điểm ra quyết định, đặt tên điểm đến, phân cấp biển, nội dung từng loại biển, sơ đồ vị trí: `references/wayfinding.md`
- Thiết kế mặt biển: cỡ chữ theo khoảng cách, chữ Việt, song ngữ, biểu tượng, mũi tên, màu và tương phản, tiếp cận, bảng hiệu mặt tiền, đồ hoạ môi trường: `references/sign-design.md`
- Vật liệu, gia công, chiếu sáng, lắp đặt, độ cao, an toàn, hồ sơ cho nhà thầu, quy định (PCCC, quảng cáo ngoài trời): `references/fabrication-install.md`
- Công cụ: `scripts/sign.py`; mẫu: `assets/signs.example.json`

## Quy trình
1. **Bối cảnh** (thiếu mới hỏi): loại công trình, mặt bằng (ảnh chụp/ bản vẽ), người dùng (khách lần đầu, người lớn tuổi, người nước ngoài, người khuyết tật), số tầng, lối vào, nhận diện thương hiệu, ngân sách, hạn thi công.
2. **Khảo sát luồng đi**: đi thử từ từng lối vào đến từng điểm đến; đánh dấu **điểm ra quyết định** (ngã rẽ, sảnh, thang, cửa) - mỗi điểm cần một biển.
3. **Danh sách điểm đến và tên gọi** (một tên cho một nơi, trùng với tên trên bản đồ, website, lời lễ tân); song ngữ nếu có khách nước ngoài.
4. **Họ biển (sign family)**: định danh lối vào/ totem -> bảng chỉ dẫn tổng (directory) -> chỉ hướng (treo trần, gắn tường) -> định danh phòng -> quy định/ an toàn. Mỗi loại một mã (O1, D1, I1…), kích thước, cách lắp, vật liệu.
5. **Cỡ chữ theo khoảng cách nhìn**: `py scripts/sign.py size 15` (và `--speed` cho người lái xe); làm mẫu 1:1 và đứng thử tại chỗ.
6. **Viết spec** (`assets/signs.example.json`): loại biển, từng biển (vị trí, nội dung, mũi tên, biểu tượng, toạ độ trên mặt bằng).
7. **Lint**: `py scripts/sign.py check signs.json` - chữ đủ lớn, vừa mặt biển, đủ song ngữ, mũi tên hợp lệ, tương phản, chiều cao biển treo, Unicode NFC, cùng điểm đến cùng tên.
8. **Hồ sơ biển**: `py scripts/sign.py build signs.json --out out --pdf --png` - tóm tắt loại biển, bảng biển, mặt biển theo tỉ lệ có kích thước, mặt đứng lắp đặt (người 1,7 m làm thước), sơ đồ vị trí; `schedule.csv` cho nhà thầu báo giá.
9. **Duyệt mẫu và thi công**: mẫu thật một biển mỗi loại (màu, chữ, vật liệu dưới ánh sáng thật), kiểm tại chỗ sau lắp, chỉnh nội dung trước khi sản xuất hàng loạt.

## Nguyên tắc cốt lõi
- **Biển ở điểm ra quyết định**, không rải đều; không có ngã rẽ thì không cần biển chỉ hướng, nhưng đường dài > 30-50 m cần biển xác nhận ("vẫn đúng đường").
- **Một tên, một nơi, mọi chỗ**: tên trên biển = trên bản đồ = trên website = lời lễ tân; không gọi "Phòng họp Sen" chỗ này và "P.101" chỗ khác mà không có cả hai.
- **Ít chữ, đọc trong 2-3 giây**: 4-6 điểm đến mỗi biển chỉ hướng; điểm đến xa gom thành khu ("Khu B"), gần thì cụ thể.
- **Chữ đủ lớn cho khoảng cách thật**: ước chừng 3-4 mm chữ hoa cho mỗi mét khoảng cách nhìn (kinh nghiệm, không phải quy chuẩn) - luôn kiểm bằng mẫu 1:1 tại chỗ.
- **Tương phản cao, không chói**: chữ/ nền >= 7:1 cho biển (tối thiểu 4,5:1); mặt mờ (matt) tránh loá; không đặt chữ trên ảnh/ hoạ tiết.
- **Mũi tên và biểu tượng chuẩn quen thuộc**: mũi tên đi kèm chữ ở phía hướng chỉ; biểu tượng công cộng theo hệ quen thuộc (ISO 7001 cho thông tin công cộng; biển an toàn theo quy chuẩn), một phong cách cho cả hệ.
- **Đặt ở nơi mắt tìm**: biển treo trần trên lối đi (đáy >= 2,1-2,4 m), biển tường ở tầm mắt (tâm ~1,4-1,6 m), biển định danh phòng cạnh cửa phía tay nắm; nhất quán vị trí trong cả công trình.
- **Tiếp cận cho mọi người**: chữ sans rõ, chữ thường + hoa, không viết hoa cả câu dài; tương phản; biển tên phòng cho người khiếm thị (chữ nổi, Braille) khi công trình yêu cầu; lối đi tiếp cận được chỉ rõ.
- **Biển an toàn, PCCC, biển giao thông** theo quy chuẩn hiện hành - không "thiết kế lại" cho hợp nhận diện; skill không thay tư vấn PCCC/ pháp lý.
- **Thương hiệu ở mức hệ thống**: màu, chữ, chất liệu mang nhận diện; độ rõ ưu tiên hơn trang trí.

## Công cụ (`scripts/sign.py`, chỉ thư viện chuẩn)
```
py scripts/sign.py size  15                     # chữ hoa cho 15 m: tối thiểu ~42 mm, thoải mái ~60 mm
py scripts/sign.py size  30 --speed 40 --words 3   # người lái xe 40 km/h đọc 3 từ
py scripts/sign.py check assets/signs.example.json
py scripts/sign.py build assets/signs.example.json --out out --pdf --png
```
- **Loại biển** (`types`): `code, name, w, h` (mm), `mount` (`tường` | `treo trần` | `chân đứng`), `bottom` (đáy cách sàn) hoặc `center` (tâm cách sàn), `view_dist` (m) hoặc `cap` (chữ hoa mm), `columns` (biển treo trần xếp điểm đến theo cột), `band`, `radius`, `palette`, `material`, `illum`, `max_items`, `over_door`, `regulated` (biển theo quy chuẩn riêng: chỉ báo lỗi cứng).
- **Biển** (`signs`): `id, type, location, qty, notes`, `items: [{picto, text, en, arrow}]` hoặc biển định danh `title, title_en, number`; `footer`; `x, y, face` cho sơ đồ.
- Biểu tượng có sẵn: `wc, man, woman, accessible, elevator, stairs, info, exit, cafe, parking, reception, no_smoking, meeting`; mũi tên: `left, right, ahead/up, down, up-left, up-right, down-left, down-right`.
- Biểu tượng vẽ sẵn chỉ để minh hoạ hồ sơ; sản xuất thật dùng bộ biểu tượng chuẩn/ có giấy phép và biển an toàn đúng quy chuẩn.
- PDF/ PNG cần Microsoft Edge + `py -m pip install playwright`.

## Checklist trước khi giao
- [ ] Mỗi điểm ra quyết định trên mọi tuyến (từ mọi lối vào, kể cả lối tiếp cận cho xe lăn) có biển; tuyến dài có biển xác nhận.
- [ ] Tên điểm đến thống nhất giữa các biển, bản đồ, website; song ngữ đầy đủ nếu dự án song ngữ.
- [ ] Chữ đủ lớn cho khoảng cách nhìn (đã thử mẫu 1:1); <= 6 điểm đến mỗi biển; mũi tên đúng hướng tại vị trí lắp.
- [ ] Tương phản >= 7:1 (tối thiểu 4,5:1), bề mặt chống loá, chiếu sáng đủ ban đêm.
- [ ] Độ cao lắp: biển treo không cản người đi (đáy >= 2,1-2,4 m), biển tường ở tầm mắt, không che sprinkler/ camera/ đèn sự cố.
- [ ] Biển an toàn/ PCCC/ tiếp cận theo quy chuẩn hiện hành, do đơn vị có thẩm quyền xác nhận.
- [ ] `check` không còn LỖI; hồ sơ gồm bảng biển, mặt biển có kích thước, mặt đứng lắp, sơ đồ vị trí, CSV; mẫu thật đã duyệt.
