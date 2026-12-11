---
name: calendar-stationery
description: "Lịch và văn phòng phẩm in: lịch treo tường, lịch để bàn, lịch poster, lịch doanh nghiệp làm quà Tết, âm lịch Việt Nam (Tết, can chi, tháng nhuận), ngày lễ; sổ tay, planner, bộ quà văn phòng phẩm. Luôn dùng khi làm lịch, lịch Tết, sổ tay, planner."
---

# Lịch và văn phòng phẩm

Lịch là ấn phẩm được **nhìn mỗi ngày suốt một năm**, từ khoảng cách 0,5 m (để bàn) tới 3 m (treo tường). Hai việc phải đúng tuyệt đối: **ngày tháng** (thứ, ngày âm, ngày lễ) và **đọc được từ xa**. Hình đẹp đến sau.

Liên quan: `print-production` (tệp in, giấy, gia công), `brand-identity` (quà tặng doanh nghiệp), `illustration-design`/ `photo-art-direction` (bộ 12 hình), `event-invitation-design` (thiệp Tết, lì xì đi kèm), `editorial-layout` (ruột sổ nhiều trang).

## Quy trình

1. **Hỏi**: loại lịch, năm, ai dùng và treo/ đặt ở đâu, số lượng, tặng hay bán; có ngày âm không (mọi ngày hay chỉ mùng 1 - rằm), tuần bắt đầu thứ Hai hay Chủ nhật, sự kiện riêng của công ty; chủ đề 12 tháng; khổ, kiểu đóng, ngân sách, **hạn giao** (lịch Tết phải xong trước Tết 4-8 tuần).
2. **Dữ liệu ngày**: `calkit.py data --year` cho Tết, tháng nhuận, ngày lễ. Đối chiếu lịch nghỉ chính thức của năm đó.
3. **Chọn loại, khổ, lưới** - xem `references/calendar-design.md`.
4. **Dựng**: `calkit.py build` cho bản lưới ngày chuẩn (treo tường, để bàn, poster); phần hình 12 tháng thiết kế riêng rồi đưa vào `images`.
5. **Soát ngày**: kiểm tay ít nhất ngày 1/1 là thứ mấy, Tết, 29/2 (năm nhuận), tháng có 6 hàng, ngày lễ, các sự kiện riêng. **Một ngày sai là hỏng cả lô in.**
6. **Sản xuất** - xem `references/calendar-production.md`: giấy, lò xo, đế, in thử, tiến độ.
7. Sổ, planner: `references/stationery-planner.md`; `calkit.py paper` sinh trang ruột.

## Script

```bash
py scripts/calkit.py lunar 2027-02-06               # -> ngày 1 tháng Giêng năm Đinh Mùi
py scripts/calkit.py data --year 2027 --out cal.json  # Tết, tháng nhuận, ngày lễ; JSON 365 ngày (thứ, ngày âm, lễ)
py scripts/calkit.py check assets/calendar.example.json
py scripts/calkit.py build assets/calendar.example.json --out out
# -> calendar.pdf (bìa + 12 tháng, hoặc 1 tờ poster), preview-*.png (có đường cắt), calendar.html

py scripts/calkit.py paper --type dot --size A5 --step 5 --margin 10 --out dot-a5.svg
py scripts/calkit.py paper --type weekly --size A5 --gutter 6
```

### `calendar.json`
```json
{
  "year": 2027, "type": "wall | desk | poster", "size": [297, 420],
  "title": "Tên thương hiệu", "tagline": "",
  "week_start": "mon | sun", "lunar": "all | key | none",
  "cover": true, "binding": "wire-top | none", "bleed": 3,
  "colors": {"bg": "#FBF8F1", "ink": "#1E2A26", "accent": "#B4321E", "muted": "#6B716A", "panel": "#1F5E3F"},
  "images": ["thang-01.jpg", "… 12 ảnh"],
  "events": [{"date": "2027-03-20", "label": "Sinh nhật công ty"}]
}
```
- `type`: `wall` (đứng, hình nửa trên, lưới nửa dưới, nhãn lễ trong ô), `desk` (ngang, mảng hình bên trái, ghi chú lễ dưới lưới), `poster` (cả năm một tờ, 3 x 4 tháng).
- `size`: `[rộng, cao]` mm hoặc tên khổ; mặc định wall 297x420, desk 210x148, poster 420x594.
- `lunar`: `all` ngày âm ở mọi ô; `key` chỉ mùng 1 và rằm; `none`. Mùng 1 ghi dạng `ngày/tháng` (thêm `n` nếu tháng nhuận).
- `accent`: màu Chủ nhật, ngày lễ, mùng 1 - rằm; `panel`: màu mảng hình khi chưa có ảnh và màu bìa.
- Phông kèm sẵn: Be Vietnam Pro, Playfair Display (400, 500).

### Âm lịch
Tính theo thuật toán thiên văn (sóc và trung khí theo giờ Việt Nam, UTC+7) - cùng phương pháp các bảng lịch Việt Nam phổ biến dùng. Đã đối chiếu: Tết 2023-2028, tháng Sáu nhuận 2025, tháng Tư nhuận 2020, Tết 1985 (Việt Nam khác Trung Quốc một tháng). Phạm vi 1900-2199; đã quét cả dải này về tính liên tục (mỗi tháng 29-30 ngày, mỗi năm đúng một ngày mùng 1 Tết trong khoảng 20/1-21/2) - phép quét này bắt lỗi cấu trúc, không thay cho đối chiếu với lịch chính thống.

## Giới hạn - nói rõ

- **Ngày nghỉ lễ**: script đánh dấu các ngày lễ cố định theo Bộ luật Lao động (1/1, mùng 1-3 Tết, 10/3 âm, 30/4, 1/5, 2/9) và một số ngày kỷ niệm phổ biến. Số ngày nghỉ Tết thực tế, ngày nghỉ thứ hai dịp Quốc khánh, **nghỉ bù và hoán đổi** do cơ quan nhà nước thông báo từng năm - phải đối chiếu; đây là thông tin chung, không phải tư vấn pháp lý.
- Ngày âm là kết quả tính toán: với lịch in số lượng lớn hoặc năm ở xa, đối chiếu thêm một nguồn lịch chính thống. Script không tính giờ hoàng đạo, ngày tốt xấu, tiết khí chi tiết.
- `build` dựng lưới ngày và khung; không vẽ hình 12 tháng. PDF là RGB từ trình duyệt, không dấu cắt, không hồ sơ màu in.
- Vị trí lò xo, lỗ treo, đế lịch theo khuôn của xưởng - xin khuôn trước.
- `paper` sinh một trang SVG; dàn thành ruột sổ nhiều trang là việc của `editorial-layout`/ nhà in.

## Kiểm trước khi in

- [ ] Đúng năm; 1/1 đúng thứ; tháng 2 đúng 28/29 ngày; mọi tháng đủ ngày, không lặp, không sót
- [ ] Tết và ngày âm đối chiếu nguồn thứ hai; tháng nhuận (nếu có) ghi đúng
- [ ] Ngày lễ, nghỉ bù theo thông báo chính thức; sự kiện riêng đúng ngày, đúng chính tả
- [ ] Số ngày đọc được ở khoảng cách dùng (treo tường 2-3 m, để bàn 0,5-0,7 m)
- [ ] Chủ nhật/ ngày lễ không chỉ phân biệt bằng màu yếu; tương phản đủ
- [ ] Chừa vùng lò xo/ lỗ treo/ nẹp; tràn lề 3 mm; chữ cách mép >= 6-8 mm
- [ ] 12 hình là một bộ (cùng phong cách, màu), hợp mùa/ tháng; có quyền sử dụng
- [ ] Thông tin công ty đúng (tên, địa chỉ, điện thoại, web); đã in thử và lật thử cả 12 tháng

## Tài liệu tham khảo

- `references/calendar-design.md` - loại lịch, khổ, lưới tháng, số ngày, âm lịch, ngày lễ, bộ 12 hình, lịch doanh nghiệp
- `references/calendar-production.md` - giấy, đóng, đế, gia công, tệp in, tiến độ mùa Tết, lỗi thường gặp
- `references/stationery-planner.md` - planner, sổ tay, kiểu kẻ, giấy viết, bìa và đóng sổ, văn phòng phẩm đồng bộ
