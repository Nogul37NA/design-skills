---
name: exhibition-booth
description: "Gian hàng triển lãm, hội chợ, pop-up, kiosk trong trung tâm thương mại: mục tiêu tham gia, kiểu gian (3x3, góc, đảo), phân vùng, quầy sampling, đồ hoạ theo cao độ, cỡ chữ theo khoảng cách, vật liệu, ánh sáng, quy định ban tổ chức, file in khổ lớn. Luôn dùng khi thiết kế booth, gian hàng, quầy trưng bày."
---

# Thiết kế gian hàng triển lãm

Gian hàng là **một cuộc trò chuyện bắt đầu từ 15 mét**: khách thấy tên bạn từ đầu lối đi, hiểu bạn bán gì khi đi ngang, và có lý do bước vào. Thiết kế phục vụ mục tiêu tham gia và con người đứng trong gian - không phải để đẹp trên bản phối cảnh.

Liên quan: `signage-environmental` (biển, cỡ chữ theo khoảng cách), `print-production` (in khổ lớn), `3d-design` (phối cảnh, isometric), `brand-identity`, `event-invitation-design` (backdrop, standee, ấn phẩm sự kiện), `motion-design` (nội dung màn hình).

## Quy trình

1. **Hỏi**: hội chợ nào, khách tham quan là ai; **mục tiêu đo được** (số khách tiềm năng, đơn hàng, cuộc hẹn); kích thước và kiểu gian (mấy mặt mở), gian tiêu chuẩn hay đất trống; **sổ tay nhà triển lãm** (chiều cao, điện, treo trần, hạn nộp bản vẽ); sản phẩm cần trưng bày, hoạt động tại gian (demo, thử, bốc thăm), số nhân sự; ngân sách, có tái dùng không; tiến độ.
2. **Thông điệp 3 tầng** - xem `references/booth-strategy-layout.md`: ai (logo) - làm gì (một câu) - bằng chứng/ chi tiết.
3. **Mặt bằng**: chia vùng đón - trưng bày - tư vấn - kho; viết `booth.json`, chạy `boothkit.py check`.
4. **Đồ hoạ vách** theo cao độ và khoảng cách - xem `references/booth-graphics.md`; `boothkit.py build` vẽ mặt đứng và xuất thông số in.
5. **Vật liệu, ánh sáng, điện, màn hình** - xem `references/booth-production.md`.
6. **Xin duyệt** bản vẽ với ban tổ chức; chốt nhà thầu; in thử một phần đồ hoạ ở cỡ thật.
7. **Vận hành**: kịch bản đón khách, phân ca, thu thông tin khách, theo dõi sau hội chợ.

## Script

```bash
py scripts/boothkit.py check assets/booth.example.json
py scripts/boothkit.py build assets/booth.example.json --out out
# -> floor-plan.svg, elevation-back.svg, elevation-left.svg…, iso.svg, graphics-spec.csv
py scripts/boothkit.py ppi --width 5 --height 2.5 --view 1.5 --scale 10
```

### `booth.json` (đơn vị mét)
```json
{
  "name": "Tên gian", "type": "row | corner | peninsula | island",
  "width": 6, "depth": 3, "height": 2.5, "max_height": 2.5, "staff": 3, "view_distance": 1.5,
  "items": [
    {"name": "Quầy", "kind": "counter", "x": 4.1, "y": 1.7, "w": 1.4, "d": 0.5, "h": 1.0}
  ],
  "graphics": [
    {"wall": "back", "name": "Logo", "kind": "logo", "x": 1.3, "y": 2.05, "w": 2.2, "h": 0.4, "text_h": 0.3, "distance": 15}
  ]
}
```
- **Toạ độ sàn**: `x` từ trái sang phải khi đứng ở lối đi nhìn vào; `y` từ vách sau ra lối đi. `w` rộng theo x, `d` sâu theo y, `h` cao; `rot: 90` để xoay.
- `type`: `row` mở mặt trước; `corner` mở trước + phải; `peninsula` mở trước + trái + phải; `island` mở cả bốn. Ghi `open: ["front", "left"]` nếu góc mở bên trái.
- `kind` vật dụng: `counter, table, chair, display, screen, storage, plant, podium, shelf`.
- **Đồ hoạ**: `wall` là `back`, `left` hoặc `right`; `x` dọc theo vách (vách sau: trái -> phải; vách bên: từ vách sau ra lối đi); `y` là cao độ mép dưới; `text_h` chiều cao chữ (m); `distance` khoảng cách cần đọc được (m); `kind`: `logo, headline, body, image`; `layer: true` cho ảnh nền nằm dưới các đồ hoạ khác.

### Script kiểm gì
- **Mặt bằng**: vật dụng chồng nhau, vượt ra ngoài gian (LỖI); vượt chiều cao cho phép (LỖI); lối giữa hai vật < 0,9 m; vật cao chắn mép mở; quầy sát lối đi; khe chết với vách; tỉ lệ chiếm sàn; thiếu kho/ quầy; sức chứa (1,4 m²/ người) so với số nhân sự.
- **Đồ hoạ**: gắn vào mặt mở, vượt vách (LỖI); chữ nhỏ hơn khoảng cách/200 (cảnh báo), khoảng cách/120 (gợi ý); chữ dưới 0,9 m; nhận diện xa (>= 8 m) đặt dưới 2 m; chữ thân bài trên 2,1 m; bị vật dụng sát vách che; chồng nhau; thiếu logo/ câu thông điệp.
- **Thông số in** (`graphics-spec.csv`): kích thước mm, ppi cần ở cỡ thật ≈ 87 / khoảng cách xem (m), số điểm ảnh, cỡ tệp tỉ lệ 1:10.

## Giới hạn - nói rõ

- Các ngưỡng (0,9 m, 1,4 m²/ người, khoảng cách/200, 30-40% sàn, 1 nhân sự/ 4-6 m²) là **quy tắc kinh nghiệm** của ngành; không phải quy chuẩn. Quy định của ban tổ chức, nhà triển lãm và quy định phòng cháy mới là căn cứ - thông tin chung, không phải tư vấn pháp lý hay kỹ thuật kết cấu.
- Bản vẽ SVG là **sơ đồ bố trí** đúng tỉ lệ để duyệt ý tưởng; không phải bản vẽ thi công (không có kết cấu, mối nối, điện, tải trọng). Kết cấu cao, treo trần, sàn nâng cần nhà thầu và kỹ sư.
- Script coi vật dụng là hình hộp chữ nhật, xoay 0/90°; không kiểm đường chéo, cửa kho, tầm với, tầm nhìn 3D.
- Phối cảnh trục đo chỉ có khối và mảng đồ hoạ; cần hình ảnh thật thì dựng bằng `3d-design`.
- Không bịa quy định của một hội chợ cụ thể - hỏi sổ tay nhà triển lãm.

## Kiểm trước khi thi công

- [ ] Mục tiêu đo được; hoạt động tại gian phục vụ mục tiêu đó
- [ ] Từ 10-15 m thấy tên thương hiệu; đi ngang 3 giây hiểu bán gì
- [ ] Mặt mở thông thoáng; không vật gì lấn lối đi; lối trong gian >= 0,9-1,2 m
- [ ] Thông tin chính ở 1,2-2,2 m; không có chữ quan trọng dưới 0,9 m hay sau quầy/ kệ
- [ ] Có kho, chỗ sạc, chỗ để đồ cá nhân; thùng rác khuất
- [ ] Đủ ổ điện đúng vị trí; công suất đã đăng ký; đèn chiếu sản phẩm và mặt người
- [ ] Bản vẽ đã được ban tổ chức duyệt (chiều cao, vật liệu, treo trần)
- [ ] Tệp in đúng kích thước, tỉ lệ, ppi; chữ vector; đã in thử một mảng cỡ thật
- [ ] Kế hoạch lắp dựng - tháo dỡ, vận chuyển, lưu kho; phân ca nhân sự, kịch bản đón khách, cách ghi nhận khách

## Tài liệu tham khảo

- `references/booth-strategy-layout.md` - mục tiêu, kiểu gian, hành trình khách, phân vùng, kích thước con người, hoạt động
- `references/booth-graphics.md` - ba tầng thông điệp, cao độ, cỡ chữ, màu, ảnh, màn hình, tệp in khổ lớn
- `references/booth-production.md` - kết cấu, vật liệu, ánh sáng, điện, quy định, ngân sách, tiến độ, vận hành, đo hiệu quả
