---
name: logo-intro-video
description: Mở màn logo, tên thương hiệu, tên kênh bằng lệnh (logokit.py) - bản vẽ kỹ thuật dựng thành khối logo 3D, vòng sáng nhật thực hiện logo, sao chổi, viên thuốc, bóng nảy, cánh quạt, lật logo, vệt cam, khiên sọc, đồng hồ cát. Ra .mov trong suốt cho CapCut, MP4 hoặc dự án CapCut. Luôn dùng khi cần intro logo, logo động, logo 3D, mở đầu thương hiệu, ident, sting.
---

# Mở màn logo

`scripts/logokit.py` nhận tên thương hiệu tiếng Việt có dấu, logo PNG (nếu có), ra đoạn mở màn 4-9 giây. Mười mẫu dựng lại theo từng khung hình của clip gốc, khung cuối đọc được rõ.

Liên quan: `kinetic-text-video` (chữ tiêu đề động không có logo), `shape-motion-graphics` (`drop` logo rơi, chấm tròn, điện tâm đồ), `motion-design` (nguyên lý, logo động bằng HTML/ GSAP), `brand-identity` (vẽ logo), `mask-transition` (chuyển cảnh bằng mặt nạ cho cả chuỗi clip).

## Chọn mẫu

| Cần | Lệnh | Trông như | Dài | Đặt tiếng |
|---|---|---|---|---|
| Công nghệ, đồ ăn vặt, tên ngắn 3-8 chữ | `spin` | hai vệt loé nhập thành vòng tròn, 8 cánh quạt mọc ra và xoay, vòng bẹp thành nửa vòng rồi lật thành nhãn nhỏ (`--tag`), chữ bật từng chữ, rắc hạt sáng rồi tan từ phải sang trái | 5,0s | "pop" ở 0,2; whoosh ở 1,7; tiếng bật mỗi chữ từ 2,05 |
| Ứng dụng, sản phẩm có logo biểu tượng | `flip` | logo nhỏ lắc, lật cạnh, bẹp thành vạch kéo hai dải gạch, chữ dãn ra hai bên có lệch màu đỏ lam, nửa phải mờ đi, quầng ấm, tan thành hạt, còn đốm loé ngang | 4,0s | glitch ở 2,3; riser 2,9-3,25; tiếng tan ở 3,3 |
| Kênh trẻ, thời trang, hai từ | `swoop` | vệt cong cam quét, chữ đầu rơi to rồi thu nhỏ, chấm cam kéo thành gạch trượt, các chữ còn lại lộn vòng bay vào, từ cuối màu nhấn và chớp lần lượt | 4,2s | whoosh 0-0,8; impact 0,85; tiếng lách cách 2,35-2,85 |
| Công nghệ, studio, kênh dựng phim, nền tối | `comet` | chấm sáng tung lên rơi xuống, chữ văng tung toé rồi rơi vào chỗ, chấm quay lại kéo đuôi sao chổi lượn một vòng quanh tên rồi rơi vào giữa, cả tên đổi sang màu chấm | 6,0s | "thump" ở 0,78; lách cách 1,5-2,3; whoosh vòng 2,3-4,5; impact 4,6 |
| Mỹ phẩm, giáo dục, ứng dụng, nền trắng | `capsule` | các viên thuốc phát sáng lượn vòng, viên nào về tới chỗ thì hoá thành một chữ xoay bật lên cao, treo một nhịp rồi rơi xuống nhún; logo hiện dần bên trái | khoảng 5,4s | "pop" mỗi lần hoá chữ (0,63; 1,03; 1,65; 2,09; 2,8; 3,43 với tên 6 chữ); tiếng chạm nhẹ sau đó 0,9 |
| Trẻ em, trò chơi, kênh vui, nhịp nhanh | `bounce` | bóng nảy trên khối vuông làm lún mặt khối, khối bẹp mất, bóng lăn trái dựng từng cột hai màu, cột hạ xuống lộ chữ, bóng vọt qua tên rồi lăn khuất | 5,8s | "boing" ở 0,05 và 1,05; nốt nhạc lên dần 2,05-3,0; whoosh 3,6; "thump" 4,35 |
| Kiến trúc, nội thất, xây dựng, bất động sản, nền trắng | `blueprint` | máy quay lướt trên bản vẽ kỹ thuật, nét phác logo chồng nhiều lớp thành khối, các mảnh màu lấp dần, máy quay xoay 90° rồi nhìn thẳng từ trên, tên dựng đứng rồi xẹp phẳng, bản vẽ tan vào nền trắng | 8,6s | bút chì sột soạt 0,6-2,2; whoosh 1,6 và 2,5; lách cách lắp ghép 3,9-5,3; impact nhẹ 6,8 |
| Công nghệ, xe, vận tải, hàng cao cấp, nền đen | `moon` | đốm sáng kéo thành vòng đèn quanh một chụp tròn tối, chụp xoay lại như vầng trăng, hiện mặt logo tròn; quầng sáng thở, viền loé, tia sáng lướt chéo qua mặt | 7,4s | riser 0,2-3,0; impact 3,2; tiếng điện rè 3,8-5,2; "shing" ở 4,3 và 5,7 |
| Hãng xe, đội thể thao, cửa hàng, có huy hiệu | `badge` | nền màu hiện từ tối, các sọc mọc từ dưới lên đẩy thân khiên mang logo trồi lên, giữ, vệt sáng trắng quét qua rồi chớp | 3,7s | tiếng máy nổ hoặc "thump" ở 1,0; whoosh sáng ở 2,9 |
| Phim ngắn, MV, du lịch, cần cảnh thật | `hourglass` | khung viền trắng gập từ dải ngang thành chữ X, thắt lại như đồng hồ cát để đổi sang cảnh 2, mở ra kín khung; tiêu đề hiện từ bóng mờ | 6,4s | chuông hoặc "swish" ở 0,3; cắt nhạc ở 2,75 |

```bash
python scripts/logokit.py list
python scripts/logokit.py spin "BULAO" --tag SHI --sheet xem.jpg --draft              # xem nhanh 12 khung
python scripts/logokit.py spin "BULAO" --tag SHI --out mo.mov                          # nền trong suốt cho CapCut
python scripts/logokit.py flip "NHÀ|MÌNH" --logo logo.png --out lat.mov                 # dấu | chia chữ hai bên logo
python scripts/logokit.py swoop "VISUAL VIBE" --accent "#FF8A1E" --photo canh.mp4 --out vet.mp4
python scripts/logokit.py comet "PHỐ NHỎ" --accent "#C73CF5" --out chom.mp4             # --logo: hiện mờ lúc chấm bay qua
python scripts/logokit.py capsule "PHỐ NHỎ" --logo logo.png --out vien.mp4             # nền trắng chữ đen
python scripts/logokit.py bounce "PHỐ NHỎ" --accent "#2BF57E" --out bong.mp4
python scripts/logokit.py blueprint "PHỐ NHỎ" --logo logo.png --accent "#1A0B22" --size 1920x1080 --out banve.mp4
python scripts/logokit.py moon "PHỐ NHỎ" --logo logo-trang.png --accent "#A8000F" --out trang.mp4
python scripts/logokit.py badge "AN" --sub "AN PHÁT" --bg "#0B3D91" --accent "#FFFFFF" --out khien.mp4
python scripts/logokit.py badge --logo khien.png --stripes "#DA251D,#FFCD00" --out khien.mp4
python scripts/logokit.py hourglass "ROMANTIC" --sub "OPEN TODAY" --clips a.mp4,b.mp4 --size 1920x1080 --out mo.mp4
python scripts/logokit.py hourglass "ĐÀ LẠT" --clips a.mp4,b.mp4 --capcut du-an/ --name "Mo man Da Lat"
```

Khoá chung: `--color` màu chữ (trắng), `--accent` màu nhấn (`swoop` cam, `flip` quầng vàng ấm, `badge` thân khiên vàng, `comet` tím, `capsule` hồng, `bounce` xanh, `blueprint` và `moon` là màu mặt đĩa logo), `--bg` màu nền, `--photo` cảnh phía sau, `--scale 0.5-1.8` to nhỏ cả khối, `--font`, `--speed`, `--dur` giữ khung cuối lâu hơn, `--blur 4` nhoè chuyển động, `--size 1920x1080`, `--capcut` xuất dự án.

Riêng từng mẫu: `blueprint`, `moon` đặt `--logo` lên một đĩa tròn màu `--accent` (logo vuông kín nền thì phủ cả đĩa; không có logo thì lấy chữ cái đầu của tên), tên trên 16 chữ tự xuống hai dòng; `moon --steady` tắt nhấp nháy; `blueprint --seed` đổi bản vẽ; `capsule --logo` (đặt trước tên; không có thì chỉ có chữ), `--accent2` màu viên đầu tiên; `comet --logo` (không có thì dùng dấu sao); `spin --tag` chữ trên nhãn (bỏ trống thì nhãn biến mất), `--tagcolor`, `--blades 3-16`; `flip --logo` (không có thì dùng dấu sao bốn cánh); `badge --logo --sub --stripes` (danh sách màu sọc trên đầu khiên); `hourglass --clips` (một hoặc hai cảnh, cảnh 2 hiện ở chỗ thắt 2,75 giây), `--sub` dòng nhỏ phía dưới.

## Quy trình

1. Tên **1-2 từ, tối đa khoảng 12 ký tự**. `swoop`: từ cuối mang màu nhấn. `flip`: chia hai nửa bằng `|`; không chia thì cắt đôi theo số chữ.
2. Có logo thì đưa PNG đã tách nền (xem `photo-retouching`). `badge` đặt logo trong thân khiên, nên logo một màu tối trên nền sáng dễ đọc nhất.
3. Chạy `--sheet --draft` trước, xem chữ đủ dấu (Ở, Ậ, Ữ) và không chạm mép.
4. `spin`, `flip`, `swoop`, `comet`, `bounce`, `moon` đẹp nhất trên nền đen như clip gốc. Đè lên cảnh sáng thì làm tối cảnh 40-60%.
5. `hourglass` hợp video ngang: dọc 9:16 thì khung nằm trong một dải 16:9 giữa màn hình như clip gốc. Cắt nhạc hoặc đổi đoạn đúng 2,75 giây. Cảnh 1 cần dài ít nhất 2,75 giây, cảnh 2 ít nhất 3,65 giây (tính từ `--start`): ngắn hơn thì MP4 đứng hình, CapCut báo lỗi.
6. Xuất `.mov` rồi đặt vào `overlays[]` của `capkit.py`, hoặc `--capcut` để có sẵn dự án: `hourglass` giữ clip gốc thành cảnh, khung và tiêu đề là hai lớp riêng.

Cách làm tay trong CapCut, mốc thời gian đo từ clip gốc: `references/cach-lam.md`.

## Giới hạn

- Chữ và logo là điểm ảnh: đổi chữ thì chạy lại lệnh.
- Logo nhiều màu chi tiết nhỏ sẽ khó đọc ở `flip` (cao khoảng 10% bề ngang). Dùng bản logo một màu.
- `comet`, `capsule`, `bounce` giữ tên ở khung cuối. Đẹp nhất với tên 4-8 chữ cái; tên từ 12 chữ trở lên thì chữ nhỏ và các chữ chồng nhau lúc bay.
- `blueprint` có nền giấy riêng: không nhận `--photo`, `--bg`, không ra `.mov`. Dự án CapCut tách hai lớp, bản vẽ và khối logo. Khung ngang giống clip gốc nhất.
- `blueprint`, `moon`: màu logo phải nổi trên màu `--accent`. Logo đen thì đổi `--accent` sang màu sáng.
- `capsule` trên nền tối: thêm `--color "#FFFFFF"` vì chữ mặc định màu đen.
- `badge` khi `--dur` dài hơn 3,7 giây thì giữ khung cuối sau chớp trắng.
- `.mov` có màu nhân sẵn alpha, đúng kiểu CapCut đọc. After Effects: chọn *Premultiplied - Matted With Color: Black*.

## Soát trước khi gửi

- [ ] Tên thương hiệu đúng chính tả, đủ dấu, đúng cách viết hoa của hãng.
- [ ] Logo không méo, không bị cắt; màu đúng bộ nhận diện.
- [ ] Tên đứng rõ ít nhất 1 giây. `spin`, `flip` tan hết ở cuối như clip gốc: nối cảnh tiếp ngay chỗ tan, đừng để màn đen.
- [ ] `moon`: quầng sáng nhấp nháy khoảng hai lần mỗi giây; phát trên màn hình lớn hoặc cho trẻ em thì thêm `--steady`.
- [ ] Chớp trắng của `badge` và lệch màu của `flip` không lặp liên tục: người nhạy cảm ánh sáng dễ khó chịu.
