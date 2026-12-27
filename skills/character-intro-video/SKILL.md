---
name: character-intro-video
description: Video giới thiệu nhân vật, thành viên, đội nhóm (introkit.py) - đứng hình rồi nền đỏ và tên đổ vào; bóng đen trước vầng trăng đỏ lên màu từng người theo phách; sân khấu rọi đèn, người trước lùi vào hàng sau. Ra MP4 hoặc dự án CapCut nhiều lớp. Luôn dùng khi cần giới thiệu nhân vật, ra mắt đội, giới thiệu khách mời, character intro, team intro.
---

# Giới thiệu nhân vật

`scripts/introkit.py` nhận ảnh người đã tách nền kèm tên và vai trò, dựng mỗi người một màn. Bố cục và nhịp đo theo từng khung hình clip gốc.

Liên quan: `video-effects` (`charintro` là poster giấy dán băng dính, `teamintro` là các ô chéo cho cả nhóm), `beat-sync-editing` (cắt theo phách), `capcut-draft` (đưa vào CapCut), `sound-design` (tiếng vụt, tiếng dập).

## Chọn kiểu

| Cần | Kiểu | Trông như |
|---|---|---|
| Giới thiệu kỹ từng người, chất poster | `freeze` | ảnh đứng hình, nền khép lại sau lưng, người ngả xám trượt sang một bên, tấm màu bật lên, tên và vai trò quét vào; người sau đổi bên, đổi màu |
| Ra mắt cả đội 3-5 người một lúc | `moon` | bóng đen chụm trước vầng trăng mực đỏ, toả ra hai bên, rồi từng người lên màu theo phách |
| Đọc danh sách, chương trình, gala | `stage` | màn nhung và đèn rọi, người mới trồi lên, người trước thu nhỏ lùi vào hàng bên phải, thẻ bìa ghi vai trò |

```bash
python scripts/introkit.py freeze "an.png@an.jpg|Minh Anh|Trưởng nhóm|Người giữ nhịp cho cả đội" "binh.png@binh.jpg|Quốc Bình|Quay phim" --team "Phố Nhỏ" --sheet xem.jpg --draft
python scripts/introkit.py moon an.png binh.png chi.png dung.png --music nhac.mp3 --size 1920x1080 --out doi-hinh.mp4
python scripts/introkit.py stage "an.png|Minh Anh|Trưởng nhóm" "binh.png|Quốc Bình|Quay phim" --team "PHỐ NHỎ" --capcut du-an/ --name "Ra mat doi"
```

Mỗi người là một cụm trong ngoặc kép: `tệp.png|Tên|Vai trò|Câu giới thiệu`. Thiếu phần nào thì bỏ trống phần đó. Ở `stage`, câu cuối mà ngắn (biệt danh, tên tiếng Anh) thì thành dòng tên thứ hai như clip gốc.

## Ảnh đầu vào

- PNG nền trong suốt, một người một tệp. `moon` và `stage` cần ảnh đủ từ đầu tới chân; `freeze` dùng ảnh nửa người cũng đẹp, ảnh từ đùi trở lên giống clip gốc nhất.
- `freeze`: thêm ảnh gốc sau dấu `@` để có đoạn đứng hình thật; không có thì nền đầu là mảng màu tự vẽ. Ảnh gốc và PNG phải cùng khung, chưa cắt cúp. Muốn nối từ clip đang chạy thì xuất khung hình cuối của clip làm ảnh gốc.
- Chỉ dùng ảnh người đã đồng ý lên video.

## Khoá hay dùng

| Khoá | Việc |
|---|---|
| `--team` | tên nhóm hoặc chương trình: dòng đầu khung (`freeze`), dòng chữ chuyển màu (`stage`) |
| `--sub` | `freeze`: dòng nhỏ dưới tên nhóm và ở chân khung |
| `--each` | giây mỗi người: `freeze` 4.3, `stage` 1.8. Với `moon` là khoảng cách giữa hai lần lên màu, 0.48 |
| `--music`, `--music-in`, `--bpm` | dò phách, làm tròn thời lượng mỗi người về số phách chẵn, nhạc vào đúng phách |
| `--colors "#E6000A,#F07E00"` | `freeze`: màu tấm nền từng người, dùng màu thương hiệu |
| `--flip` | `freeze`: người đầu tiên đứng bên trái |
| `--moon`, `--mark "PHỐ NHỎ"` | `moon`: màu vòng trăng, chữ đen trong lòng trăng thay cho nét cọ; khung ngang thì người che bớt chữ, khung dọc đọc được cả |
| `--label`, `--hold 2.1` | `moon`: hiện tên dưới chân, số giây giữ cả đội ở cuối |
| `--curtain` | `stage`: màu màn nhung |
| `--size 1920x1080` | khung ngang như clip gốc; mặc định dọc 1080x1920 |

## Quy trình

1. Gom ảnh, tách nền, kiểm tên và vai trò có dấu với chính người đó.
2. Chạy `--sheet --draft`, xem mặt có bị chữ che không, tên có bị thu quá nhỏ không.
3. Vai trò nên 1-3 từ, câu giới thiệu dưới 30 chữ cái ở khung ngang.
4. Có nhạc thì thêm `--music`; bài khó dò phách thì ghi thẳng `--bpm`.
5. Ra MP4, hoặc `--capcut` rồi `capkit.py build`: nền, người, chữ là lớp riêng, tắt hay đổi từng lớp được.

Mốc thời gian đo từ clip gốc và cách làm tay trong CapCut: `references/cach-lam.md`.

## Giới hạn

- Không tự tách nền: dùng CapCut, Canva hoặc công cụ tách nền khác trước.
- Chữ trên các lớp là điểm ảnh, đổi tên thì chạy lại lệnh.
- Clip gốc của `freeze` có cả đoạn phim chạy trước lúc đứng hình; bộ này bắt đầu từ khung đứng hình, đoạn phim ghép thêm ở phía trước.
- `moon` canh người theo hai bàn chân nên áo, tóc bay lệch một bên vẫn đứng đúng chỗ; khung dọc đẹp với 3-4 người, đông hơn thì chồng vai nhau.
- `stage` khung ngang giữ ba người trong hàng phía sau, khung dọc giữ hai.

## Soát trước khi gửi

- [ ] Tên, dấu, chức danh đúng với từng người, đúng thứ tự.
- [ ] Viền tách nền sạch, không còn quầng nền cũ quanh tóc.
- [ ] Mặt không bị chữ, sọc hay thẻ bìa che.
- [ ] Màu lên đúng phách ở `moon`.
- [ ] Ảnh và nhạc có quyền dùng khi chạy quảng cáo.
