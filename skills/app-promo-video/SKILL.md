---
name: app-promo-video
description: "Video giới thiệu ứng dụng, website, khoá học, cửa hàng kiểu motion graphics 14 giây: hạt tụ thành logo, trang chọn món có giá nhảy số, chữ từng cụm, vòng tròn mở logo, danh sách ưu đãi, màn kết có địa chỉ. Chỉ cần tên, logo và vài dòng chữ; xuất MP4 hoặc dự án CapCut. Use for: video giới thiệu app, app promo, explainer ngắn, quảng cáo dịch vụ."
---

# Video giới thiệu ứng dụng, cửa hàng

`scripts/appkit.py` dựng video 14 giây, bảy cảnh, theo từng khung hình clip gốc. Bốn món là 14 giây; mỗi món thêm bớt là 0,83 giây.

```bash
python scripts/appkit.py --brand "PHỐ NHỎ" --logo logo.png --sheet xem.jpg --draft
python scripts/appkit.py --brand "PHỐ NHỎ" --logo logo.png --title "CHỌN MÓN" \
  --cats "Cà phê|Trà|Bánh|Nước ép" --items cf.png,tra.png,banh.png,ep.png \
  --prices "29|35|22|39" --unit K --words "ngon trọn vị|mỗi sáng|cùng|bạn" \
  --offers "GIẢM 20%|TẶNG TOPPING|GIAO NHANH" --badges "Đặt món > phonho.vn" \
  --slogan "Ghé là ghiền" --music nhac.mp3 --out app.mp4
python scripts/appkit.py --brand "PHỐ NHỎ" ... --capcut du-an/ --name "Gioi thieu app"
```

Cần skill `capcut-draft` nằm cạnh. Font lấy sẵn trên Windows. Khung: dọc 1080x1920 (mặc định), ngang `--size 1920x1080`, 4:3 như gốc `--size 1440x1080`.

Gần giống: `product-ad-video` (một sản phẩm, ảnh lớn), `logo-intro-video` (chỉ mở màn logo), `tutorial-video-layout` (hướng dẫn dùng).

## Cách làm

1. **Hỏi đủ:** tên, logo, 2-5 nhóm kèm ảnh và giá, 1-4 ưu đãi, địa chỉ web. Giá, ưu đãi và địa chỉ phải lấy từ người dùng, không tự bịa. Chữ mặc định chỉ để thử.
2. **Logo:** PNG tách nền hoặc ảnh vuông. Máy đặt lên đĩa trắng viền đậm để đọc được trên cả nền trắng lẫn xanh; `--bare` để giữ nguyên dạng. Hạt lấy màu và hình từ nét đậm của logo, nên logo ít chi tiết cho hình rõ nhất.
3. **Ảnh món:** PNG tách nền đẹp nhất (`photo-retouching`). Ảnh kín nền thành thẻ bo góc. Chưa có ảnh: bốn hình kim loại vẽ sẵn `tai-nghe`, `sach`, `so-tay`, `micro` (mặc định), hoặc biểu tượng cảm xúc `--items "☕|🍵|🍰|🥤"`.
4. **Xem trước** `--sheet --draft`, soát chữ rồi mới xuất.
5. **CapCut:** mỗi cảnh một clip, kéo nhịp theo nhạc dễ.

## Chữ

| Cờ | Chỗ hiện | Nên |
|---|---|---|
| `--brand` | Dưới logo, ba lần | 1-3 từ |
| `--title`, `--sub` | Góc trang chọn món | dưới 12 ký tự |
| `--cats` | Hàng nhãn, số nhóm quyết định số món | mỗi nhãn dưới 10 ký tự |
| `--item-names` | Nhãn nhỏ dưới ảnh | bỏ trống thì lấy tên nhóm |
| `--prices`, `--unit`, `--unit-before` | Khung giá nhảy số | giá ngắn; `--unit '$' --unit-before` cho 9.99 đô |
| `--words "cụm|từ|từ|từ"` | Chữ giữa nền trắng | cụm đầu 2-4 từ, sau đó mỗi nhịp 1-2 từ |
| `--desc` | Dưới logo giữa video | 1-3 dòng ngắn |
| `--offers`, `--offer-title` | Ba nhãn trôi lên | chữ hoa, dưới 16 ký tự |
| `--badges "dòng nhỏ > địa chỉ|..."` | Nhãn đen màn kết | 1-3 nhãn |
| `--terms`, `--slogan` | Dòng cuối, câu cuối | |

Màu: `--main` (chính), `--navy` (đậm), `--sky` (sóng dưới). Đổi cả ba cùng tông, ví dụ xanh lá: `--main "#1F9D55" --navy "#0B3B24" --sky "#5FD38D"`.

## Lưu ý

- Màn kết không vẽ sẵn logo của Google Play, App Store hay Chrome; muốn dùng thì lấy huy hiệu chính thức và theo quy định của họ, đặt đè trong CapCut.
- Chữ `--desc` và nút cạnh giá nhỏ như clip gốc: thông tin quan trọng đặt ở `--offers` và `--badges`.
- Biểu tượng cảm xúc là hình của Windows, viền dày, chỉ nên dùng để thử.

Mốc giây từng cảnh và chỗ khác gốc: [references/moc-thoi-gian.md](references/moc-thoi-gian.md).
