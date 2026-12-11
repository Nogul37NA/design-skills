---
name: photo-culling-workflow
description: "Quy trình sau buổi chụp: sao lưu 3-2-1, chọn lọc ảnh (culling) nhiều lượt, loại ảnh mờ/ nhắm mắt, đánh sao, đặt tên tệp, chỉnh hàng loạt, xuất theo mục đích, sRGB, bỏ GPS, giao ảnh cho khách và lưu trữ. Luôn dùng khi có hàng trăm/ nghìn ảnh cưới, sự kiện cần chọn và giao."
---

# Chọn lọc và xử lý ảnh sau buổi chụp

Một buổi chụp cho ra hàng trăm đến hàng nghìn tấm; khách cần **vài chục tấm tốt nhất, đúng hẹn, đúng cỡ**. Phần lớn thời gian hậu kỳ mất vào chọn và quản lý tệp chứ không phải chỉnh ảnh. Quy tắc gốc: **sao lưu trước - chọn trước khi chỉnh - chỉnh hàng loạt trước khi chỉnh từng tấm - không bao giờ ghi đè tệp gốc**.

Liên quan: `photo-art-direction` (trước buổi chụp: concept, shot list, sơ đồ đèn, contact sheet có khung cắt), `color-grading` (cân màu, look, LUT), `print-production` (tệp in), `social-visual-design` (kích thước và vùng an toàn), `brand-identity` (phong cách ảnh thương hiệu).

## Quy trình

1. **Hỏi**: loại buổi chụp, số ảnh đã chụp và **số ảnh giao đã hứa**, hạn giao, ảnh dùng ở đâu (web, mạng xã hội nào, in khổ nào), có RAW không, phong cách chỉnh, có cần watermark/ bản quyền, ai duyệt.
2. **Nhận và sao lưu** (trước khi mở bất cứ ảnh nào): chép thẻ vào máy + ổ thứ hai; kiểm số tệp khớp; chưa xoá thẻ cho tới khi đã có 2 bản. `meta` để biết khoảng thời gian, máy, ống kính, ảnh có GPS.
3. **Quét**: `scan` → CSV + bảng chọn HTML: độ nét, phơi sáng, nhóm ảnh gần trùng, gợi ý.
4. **Chọn** theo ba lượt (xem `references/culling-method.md`); ghi điểm vào cột `rating`. Máy gợi ý, **người quyết định**.
5. **Tách ảnh chọn**: `pick` chép ảnh (kèm RAW, XMP) sang thư mục riêng. `rename` đặt tên có nghĩa.
6. **Chỉnh**: đồng bộ theo nhóm ánh sáng (cân trắng, phơi sáng, preset) → từng ảnh → retouch cho ảnh chủ lực. Dùng phần mềm RAW; skill này không chỉnh ảnh.
7. **Xuất**: `export` theo từng nơi dùng; kiểm 100% ở vài ảnh, kiểm trên điện thoại.
8. **Giao và lưu trữ** (xem `references/export-delivery-archive.md`).

## Số liệu tham khảo

| Loại buổi chụp | Tỉ lệ giữ thường gặp | Ghi chú |
|---|---|---|
| Cưới, sự kiện | 10-25% số ảnh chụp | Đủ nhân vật, đủ diễn biến; mỗi khoảnh khắc 1-2 tấm |
| Chân dung, gia đình | 5-15% | Mỗi bố cục/ biểu cảm một tấm tốt nhất |
| Sản phẩm, ẩm thực | Theo shot list | Mỗi góc đã duyệt một tấm; ưu tiên đúng màu, nét toàn sản phẩm |
| Bất động sản, nội thất | Mỗi phòng 2-4 góc | Đường thẳng đứng thẳng, phơi sáng cửa sổ |
| Du lịch, tài liệu | 3-10% | Chọn theo câu chuyện, không theo từng tấm đẹp |

Tỉ lệ là thói quen thị trường; **hợp đồng với khách quyết định**.

| Preset `export` | Cỡ | Dùng |
|---|---|---|
| `web` | Cạnh dài 2048 px, JPEG 85, sRGB | Thư viện xem trực tuyến, gửi khách |
| `social-45` / `social-11` / `story` | 1080x1350 / 1080x1080 / 1080x1920, JPEG 88 | Bảng tin dọc, vuông, story/ reels |
| `print` | Giữ nguyên cỡ và hồ sơ màu, JPEG 95 | Gửi lab in ảnh |
| `thumb` | Cạnh dài 400 px | Ảnh thu nhỏ, bảng chọn |

## Script

```bash
py scripts/cullkit.py meta ANH/                                         # máy, ống kính, ISO, khoảng thời gian, GPS
py scripts/cullkit.py scan ANH/ --out ANH/cull.csv --sheet ANH/sheet.html
py scripts/cullkit.py pick ANH/cull.csv --to chon/ --min-rating 3       # hoặc --suggest keep để lấy theo gợi ý
py scripts/cullkit.py rename chon/ --pattern "{date}_{shoot}_{seq:04d}" --shoot cuoi-an-binh      # xem trước
py scripts/cullkit.py rename chon/ --pattern "{date}_{shoot}_{seq:04d}" --shoot cuoi-an-binh --apply
py scripts/cullkit.py rename --undo chon/rename-log.csv                 # hoàn tác
py scripts/cullkit.py export chon/ --preset web --out giao/web --copyright "© 2026 Ten Studio"
py scripts/cullkit.py export chon/ --preset social-45 --out giao/instagram --fit crop --focus-y 0.35 --watermark "© Ten Studio"
```

- `scan`: **độ nét** = phương sai Laplacian trên ảnh thu về 1024 px (số tương đối trong cùng buổi); đánh dấu mềm/ nhoè khi dưới 35% trung vị (`--blur`). **Nhóm gần trùng** = ảnh liên tiếp có dHash khác nhau <= 10 bit (`--dup`) và chụp cách nhau <= 20 giây (`--window`). Trong mỗi nhóm, tấm nét nhất được gợi ý `keep`, còn lại `alt`; ảnh đơn có cờ lỗi thành `review`.
- CSV có cột `rating` và `note` để người điền (mở bằng Excel/ Google Sheets, mã hoá UTF-8 có BOM).
- `pick`, `rename` mang theo tệp RAW và sidecar (`.xmp`, `.dop`, `.pp3`) cùng tên. `pick` mặc định **chép**; `--move` mới chuyển.
- `rename`: biến `{date}` (YYYYMMDD), `{time}`, `{shoot}`, `{seq}`, `{name}`; sắp theo ngày chụp trong EXIF; mặc định chỉ xem trước.
- `export`: xoay theo EXIF, chuyển sRGB và nhúng hồ sơ (trừ `print`), làm nét nhẹ sau khi thu nhỏ, **bỏ toàn bộ EXIF gồm GPS**, chỉ ghi lại `--copyright`. `--fit crop` cắt quanh tâm (`--focus-x`, `--focus-y`), `--fit pad` thêm viền (`--pad-color`).
- Không lệnh nào xoá ảnh.

## Giới hạn - nói rõ

- Máy đo **nét và sáng**, không đo **đẹp**: không biết nhắm mắt, biểu cảm, khoảnh khắc, bố cục, ai là nhân vật chính. Ảnh nét nhất trong loạt chưa chắc là ảnh nên giữ; ảnh "mềm" có thể là chủ ý (chuyển động, xoá phông). Gợi ý chỉ để **xếp thứ tự xem**, không để loại tự động.
- Độ nét đo toàn khung: ảnh xoá phông mạnh (nền mờ rộng) có điểm thấp dù mắt nét. So trong cùng nhóm thì đáng tin hơn so giữa các cảnh.
- Pillow **không đọc RAW**: quét trên JPEG chụp kèm hoặc JPEG xem trước xuất từ phần mềm RAW. Tệp HEIC cần chuyển sang JPEG trước.
- `export` là xuất kỹ thuật (cỡ, màu, nén), **không chỉnh ảnh**. Cắt theo tâm cố định: ảnh có người/ chữ sát mép phải xem lại hoặc cắt tay.
- Watermark là chữ góc dưới phải, một kiểu; logo và bố trí riêng làm trong phần mềm thiết kế.
- Ảnh có người: giao, đăng và lưu theo **đúng điều đã thoả thuận** với người trong ảnh (nhất là trẻ em); skill này không thẩm định pháp lý.
