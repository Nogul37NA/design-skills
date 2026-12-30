---
name: event-promo-video
description: Video quảng bá giải đấu, sự kiện, đêm nhạc, khai mạc (eventkit.py) - khối màu neon đẩy ngang với chữ nghiêng to nhảy cỡ, ô đảo màu; hoặc poster nhiều lớp có tia lửa, tên vàng, máy quay ghé từng khách mời. Ra MP4 dọc, ngang hoặc dự án CapCut. Luôn dùng khi cần video giới thiệu giải đấu, sự kiện, event promo, tournament, line-up nghệ sĩ, thư mời dạng video.
---

# Video quảng bá sự kiện

`scripts/eventkit.py` dựng hai kiểu, nhịp và bố cục đo theo từng khung hình clip gốc.

Liên quan: `event-invitation-design` (thiệp, backdrop, standee bản tĩnh), `character-intro-video` (giới thiệu kỹ từng người), `countdown-video` (đếm ngược tới giờ mở màn), `sound-design` (nhạc, tiếng vụt, tiếng nổ), `capcut-draft` (đưa vào CapCut).

## Chọn kiểu

| Cần | Kiểu | Trông như |
|---|---|---|
| Teaser thể thao, khai mạc, bán vé, 4-8 giây, chất trẻ | `blocks` | ảnh đứng một nhịp rồi chữ trắng nghiêng cực to đập vào, nhảy nhỏ dần hai nấc, viền chữ neon lặp phía sau; mảng neon trùm từ phải sang; ảnh kế đẩy cả màn đi, dải neon chạy ngang mang theo chữ |
| Đêm nhạc, giải đấu có khách mời, đại hội, 11-25 giây | `poster` | tường tối, tia lửa bùng lên, nhóm người trồi lên sau gờ đá, tên vàng rơi từ sát ống kính về chỗ; chớp sáng rồi máy quay ghé từng người kèm tên; cuối cùng lùi về cả tấm poster, gợn nước một nhịp |

```bash
python scripts/eventkit.py blocks "GIẢI ĐẤU|KHAI MẠC|HÔM NAY" --photos san.mp4,chay.mp4 --end "GIẢI PHỐ NHỎ|18.07.2027|Nhà thi đấu trung tâm" --size 1920x1080 --out giai-dau.mp4
python scripts/eventkit.py poster "ĐÊM HỘI" --cast "an.png:MINH ANH,binh.png:QUỐC BÌNH,chi.png:LAN CHI,dung.png:TIẾN DŨNG" --date "CHỦ NHẬT • 18.07" --time "19:00-23:00" --host "Phố Nhỏ|tổ chức" --details "Vé vào cửa tự do|Mở cổng từ 18 giờ|Sân vận động trung tâm" --out dem-hoi.mp4
python scripts/eventkit.py poster "ĐÊM HỘI" --cast "an.png:MINH ANH" --sheet xem.jpg --draft
```

## Tư liệu

- `blocks`: mỗi từ một màn, xoay vòng ba kiểu màn: ảnh tối, nền phẳng, ảnh có dải neon. `--photos` dùng cho màn 1, 3, 4, 6... Clip đang chuyển động (sút bóng, chạy) đẹp hơn ảnh đứng; mỗi màn cần 1,5-3 giây clip. Ảnh đứng được tự lia, lắc nhẹ và giật vào theo nhịp chữ cho giống cảnh quay, nên chọn ảnh rộng, chủ thể ở giữa, còn chỗ trống quanh người. Không có ảnh thì mọi màn là nền phẳng, tự đảo màu xen kẽ.
- `blocks`: từ ngắn 4-8 chữ cái là đẹp nhất. Từ dài tự thu lại cho vừa khung.
- `poster`: 1-6 người, PNG nền trong suốt, đã tách nền sạch. Người đầu tiên đứng giữa phía trước, người 2 bên trái, người 3 bên phải, người 4 ló phía sau; hai người thì đứng hai bên. Ảnh từ đùi trở lên giống clip gốc nhất. Script tự hạ sáng rìa người, thêm viền sáng và bóng đổ cho hợp cảnh đêm nên cứ đưa ảnh sáng bình thường; ảnh cắt ngang thân thì mép dưới tự mờ dần. Tên người sau dấu hai chấm, bỏ trống được.
- `poster`: tên sự kiện dưới 13 chữ cái thì một dòng, dài hơn tự chia hai dòng.
- Ảnh khách mời, cầu thủ phải được đồng ý dùng để quảng bá; không ghép người chưa nhận lời.

## Khoá hay dùng

| Khoá | Việc |
|---|---|
| `--accent`, `--accent2` | `blocks`: màu mảng neon `#14FF00`, màu ô chớp `#EA00FF`. `poster`: màu chữ vàng `#DDB445`, màu lửa `#FF9A1E` |
| `--end "TÊN\|ngày\|địa điểm"` | `blocks`: thêm màn cuối đứng 3 giây có thông tin. Clip gốc không có màn này nhưng video đăng thật thì cần |
| `--pace 1.3` | `blocks`: mỗi màn đứng lâu hơn; 1 là nhịp clip gốc, rất nhanh |
| `--start 2` | `blocks`: lấy clip từ giây thứ 2 |
| `--date`, `--time`, `--host`, `--details` | `poster`: ngày, giờ ở góc trái, đơn vị tổ chức ở góc phải, 1-3 dòng thông tin dưới tên |
| `--wall nen.jpg` | `poster`: ảnh nền thay tường tối (sân khấu, sân bóng), tự hạ sáng |
| `--dur 25` | giữ hình cuối tới giây này để kịp đọc |
| `--speed 1.2`, `--seed 7` | chạy nhanh hơn; đổi hình đá, tia lửa |
| `--font chu.ttf` | font của chữ to; phải đủ dấu tiếng Việt |

## Quy trình

1. Chốt tên, ngày, giờ, địa điểm bằng chữ với người đặt trước khi dựng.
2. Chạy `--sheet xem.jpg --draft`, xem chữ có che mặt không, tên có đủ dấu không.
3. Ghép nhạc: `blocks` cần nhạc nhịp nhanh, đặt tiếng dập ở giây 0,05 - 0,27 - 0,48 và tiếng vụt ở 0,74; `poster` đặt tiếng nổ ở 0,55, tiếng dập ở 1,6, tiếng vụt ở mỗi lần máy quay chuyển người.
4. Ra MP4, hoặc `--capcut thu-muc/` rồi `capkit.py build`: mỗi màn là một clip riêng, đổi thứ tự hoặc cắt bớt được.

Mốc thời gian đo từ clip gốc và cách làm tay trong CapCut: `references/cach-lam.md`.

## Giới hạn

- Chưa có nhạc và tiếng động; thêm bằng CapCut hoặc `sound-design`.
- Chữ là điểm ảnh, đổi tên hay ngày thì chạy lại lệnh.
- `poster`: người trong ảnh đứng yên, chỉ máy quay chuyển động. Đá và lửa là hình tự vẽ bằng số, không phải ảnh chụp như clip gốc.
- `blocks` đổi hình dưới 0,3 giây một lần, `poster` có ba cú chớp trắng: người nhạy ánh sáng có thể khó chịu, nên ghi cảnh báo khi chiếu ở hội trường.
- Dựng `poster` 1080x1920 lâu hơn thời lượng video 5-15 lần, tuỳ máy; xem trước bằng `--sheet --draft`.

## Soát trước khi gửi

- [ ] Tên sự kiện, ngày, giờ, địa điểm khớp thông báo chính thức; thứ trong tuần đúng với ngày.
- [ ] Tên khách mời đủ dấu, đúng người, đúng thứ tự.
- [ ] Hình cuối đứng đủ lâu để đọc hết thông tin.
- [ ] Mặt người không bị tên hay dòng đầu khung che.
- [ ] Ảnh, clip, nhạc, logo có quyền dùng.
