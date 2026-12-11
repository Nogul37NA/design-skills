# Bảng kích thước & safe zone (cập nhật 2026)

Nền tảng đổi quy cách thường xuyên. Các số dưới đây là mặc định an toàn tại thời điểm viết; nếu chiến dịch quan trọng/chạy ads, xác nhận lại ở trang hướng dẫn chính thức của nền tảng. Mục đánh dấu (?) là chưa chắc chắn, cần xác nhận.

Đơn vị: px (rộng x cao). Mặc định xuất PNG (chữ/logo) hoặc JPG chất lượng 85-92 (ảnh chụp).

## Facebook
| Loại | Kích thước | Ghi chú |
|---|---|---|
| Post dọc 4:5 (ưu tiên) | 1080x1350 hoặc 1200x1500 | hiển thị tốt nhất trên mobile |
| Post vuông 1:1 | 1080x1080 | |
| Post link/landscape | 1200x630 (1.91:1) | ảnh preview link/OG image |
| Cover page | 1640x624 (hiển thị 820x312 desktop, mobile cắt thành ~640x360) | chữ/logo nằm giữa, cách mép mỗi bên >= 20% rộng; avatar đè góc trái dưới |
| Cover event | 1920x1005 (?) | tỉ lệ ~1.91:1 (không phải 16:9) |
| Story/Reel | 1080x1920 (9:16) | xem safe zone dọc bên dưới |
| Avatar page | 720x720 (hiển thị tròn) | giữ chủ thể trong vòng tròn 80% |
| Ads feed | 1080x1350 / 1080x1080 | chữ chiếm <= ~20-30% diện tích là khuyến nghị cũ, nay không phạt nhưng ảnh ít chữ vẫn hiệu quả hơn |

## Instagram
| Loại | Kích thước | Ghi chú |
|---|---|---|
| Feed 4:5 (ưu tiên) | 1080x1350 | |
| Feed 1:1 | 1080x1080 | |
| Feed landscape | 1080x566 (1.91:1) | ít dùng |
| Story / Reel | 1080x1920 | |
| Reel cover | 1080x1920; lưới profile hiển thị crop 3:4 (1080x1440) và có thể 1:1 ở nơi khác | chủ thể/chữ nằm trong khung giữa 1080x1440 (và nên an toàn trong 1080x1080 ở giữa) |
| Carousel | 1080x1350 mọi slide cùng tỉ lệ | slide đầu quyết định crop lưới |
| Avatar | 320x320 (hiển thị tròn) | |

## TikTok
| Loại | Kích thước | Ghi chú |
|---|---|---|
| Video/ảnh dọc, cover | 1080x1920 | |
| Photo mode/carousel | 1080x1920 hoặc 1080x1350 | |
| Profile | 200x200 min | |

## YouTube
| Loại | Kích thước | Ghi chú |
|---|---|---|
| Thumbnail | 1280x720 (16:9), < 2MB, JPG/PNG | góc phải dưới bị đè timestamp (~ 160x50); chữ <= 3-5 từ |
| Banner kênh | 2560x1440, < 6MB | vùng an toàn mọi thiết bị: 1546x423 ở giữa; TV dùng cả ảnh, desktop ~ 2560x423 |
| Avatar | 800x800 | |
| Shorts cover | 1080x1920 | |

## LinkedIn
| Loại | Kích thước |
|---|---|
| Post ảnh ngang | 1200x627 |
| Post vuông / dọc | 1080x1080 / 1080x1350 |
| Carousel (PDF) | 1080x1350 mỗi trang |
| Cover cá nhân | 1584x396 (avatar đè góc trái dưới) |
| Cover trang công ty | 1128x191 (?) (một số bản mới 1128x376) |
| Logo công ty | 300x300 |

## X (Twitter)
| Loại | Kích thước |
|---|---|
| Post ảnh | 1600x900 (16:9); 1080x1350 dọc cũng hiển thị lớn |
| Header | 1500x500 (avatar đè góc trái dưới; mobile cắt trên/dưới) |
| Avatar | 400x400 |

## Việt Nam
| Loại | Kích thước | Ghi chú |
|---|---|---|
| Zalo OA cover | 1920x1080 (?) hoặc theo mục "Ảnh bìa" trong OA Manager | xác nhận trong trang quản lý OA |
| Zalo OA avatar | 500x500 | |
| Zalo OA bài viết/ảnh bìa bài | 1200x630 (?) | |
| Zalo ZNS / tin broadcast ảnh | 1080x1080 hoặc 16:9 (?) | |
| Shopee ảnh sản phẩm | 1024x1024 (tối thiểu 500x500), nền sạch | |
| Shopee banner shop (web) | 1200x... (?) tỉ lệ ~ 3:1; xác nhận trong Kênh Người Bán | |
| Shopee banner chiến dịch app/ads | 1080x1080 hoặc 1200x628 (?) | |
| TikTok Shop ảnh sản phẩm | 1:1, >= 600x600 (khuyến nghị 800+) | |

## Poster in (300dpi)
| Khổ | mm | Pixel @300dpi | + bleed 3mm mỗi cạnh |
|---|---|---|---|
| A5 | 148x210 | 1748x2480 | 1819x2551 |
| A4 | 210x297 | 2480x3508 | 2551x3579 |
| A3 | 297x420 | 3508x4961 | 3579x5032 |
| A2 | 420x594 | 4961x7016 | 5032x7087 |

Công thức: px = mm / 25.4 x 300; bleed 3mm = +35px mỗi cạnh. Chữ/logo cách mép cắt >= 5mm (59px @300dpi). Poster lớn (A2 trở lên) có thể dựng ở 150dpi rồi để nhà in upscale — hỏi nhà in. Trình duyệt xuất RGB; nếu in offset cần CMYK, bàn giao PDF/PNG RGB kèm ghi chú.

## Safe zone dọc 9:16 (1080x1920): Story / Reel / TikTok / Shorts
Giả định chung cho cả bốn nền tảng (lấy giá trị an toàn nhất):
- Trên: chừa 250px (thanh tên, tiến trình).
- Dưới: chừa 420-480px (caption, nút, nhạc, hashtag; TikTok/Reels cao nhất).
- Phải: chừa 120-150px (cột nút like/comment/share).
- Trái: chừa 60px.
=> Vùng chữ/logo/CTA an toàn xấp xỉ: x 60..930, y 250..1440. Template có overlay debug: `.debug` = viền lề đều (`--margin`); `.debug.story` (thêm class `story` vào `<body>` khi canvas 1080x1920) = safe zone 9:16 (top 250, right 150, bottom 480, left 60).

## Safe zone feed
- 4:5 / 1:1: chừa lề >= 60px (5.5%) mọi cạnh; ảnh có thể bị crop sang 1:1 ở lưới profile -> chữ chính nằm trong hình vuông giữa.
- Thumbnail YouTube: tránh góc phải dưới; chữ nằm 2/3 trái hoặc trên.
- Cover/banner (FB, LinkedIn, X, YouTube): chủ thể ở giữa; góc trái dưới có avatar đè; kiểm tra bản mobile bị crop.

## Định dạng & dung lượng
- PNG: chữ sắc nét, logo, đồ họa phẳng. JPG 85-92: ảnh chụp, gradient mượt. WebP không nên là bản giao (không phải nền tảng nào cũng nhận).
- Facebook/Instagram nén lại ảnh: xuất đúng kích thước chuẩn, tránh ảnh >= 8MB; gradient dễ bị banding -> thêm noise nhẹ (xem layouts.md).
- Màu: sRGB.
