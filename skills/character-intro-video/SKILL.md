---
name: character-intro-video
description: Video giới thiệu nhân vật, thành viên, đội nhóm (introkit.py) - đứng hình nền đỏ; bóng đen trước trăng đỏ; sân khấu rọi đèn; poster chữ khổng lồ sau lưng; dải chéo vàng kim rồi chữ khoét lộ mặt; bóng hai người chia đôi đen trắng; tay xé giấy, người chui ra. Ra MP4 hoặc dự án CapCut nhiều lớp. Luôn dùng khi cần giới thiệu nhân vật, ra mắt đội, khách mời, đối đầu, character intro, team intro.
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
| Một nhân vật, thật hoành tráng, nhiều thông tin | `giant` | ảnh gốc khép cửa lại, tên khổng lồ hai dòng sau lưng, từng chữ xoay bay vào, khung vuông sáng xoay, hộp ảnh nhỏ và câu giới thiệu; đổi dáng, đổi người bằng cú giật hình |
| Mở màn sang, nhanh, 2 giây mỗi người | `gold` | người trồi lên giữa sảnh lớn in chấm vàng nâu, hai tấm chéo khép vào, tên vàng, tia điện; rồi nền đen, chữ to khoét lộ khuôn mặt trượt vào |
| Mở màn bất ngờ, chất truyện tranh | `tear` | tờ giấy trắng có khe, ngón tay thò ra cạy, xé toạc hai phía, người bật ra đè lên mép giấy, chớp cháy sáng rồi thành poster có tên |
| Hai người đối đầu, tên phim, trinh thám | `split` | chân dung chia hai nửa đen trắng, đường chia xoay dựng đứng, hai bóng người tách sang hai bên, tên hiện từng chữ |

```bash
python scripts/introkit.py freeze "an.png@an.jpg|Minh Anh|Trưởng nhóm|Người giữ nhịp cho cả đội" "binh.png@binh.jpg|Quốc Bình|Quay phim" --team "Phố Nhỏ" --sheet xem.jpg --draft
python scripts/introkit.py moon an.png binh.png chi.png dung.png --music nhac.mp3 --size 1920x1080 --out doi-hinh.mp4
python scripts/introkit.py stage "an.png|Minh Anh|Trưởng nhóm" "binh.png|Quốc Bình|Quay phim" --team "PHỐ NHỎ" --capcut du-an/ --name "Ra mat doi"
python scripts/introkit.py giant "an.png+an2.png@an.jpg|Minh Anh|Trưởng nhóm|Người giữ nhịp cho cả đội" --size 1920x1080 --out minh-anh.mp4
python scripts/introkit.py gold "an.png|Minh Anh|Trưởng nhóm" --bg sanh.jpg --music nhac.mp3 --size 1920x1080 --out vang-kim.mp4
python scripts/introkit.py split "an.png|Minh Anh|Phe đỏ" "binh.png|Quốc Bình|Phe xanh" --team "Hai thế giới" --sub "Hồi thứ nhất" --out doi-dau.mp4
python scripts/introkit.py tear "an.png|Minh Anh|Trưởng nhóm|Người giữ nhịp cho cả đội" --team "Phố Nhỏ" --out xe-giay.mp4
```

Mỗi người là một cụm trong ngoặc kép: `tệp.png|Tên|Vai trò|Câu giới thiệu`. Thiếu phần nào thì bỏ trống phần đó. Ở `stage`, câu cuối mà ngắn (biệt danh, tên tiếng Anh) thì thành dòng tên thứ hai như clip gốc.

## Ảnh đầu vào

- PNG nền trong suốt, một người một tệp. `moon` và `stage` cần ảnh đủ từ đầu tới chân; `freeze` dùng ảnh nửa người cũng đẹp, ảnh từ đùi trở lên giống clip gốc nhất.
- `freeze`: thêm ảnh gốc sau dấu `@` để có đoạn đứng hình thật; không có thì nền đầu là mảng màu tự vẽ. Ảnh gốc và PNG phải cùng khung, chưa cắt cúp. Muốn nối từ clip đang chạy thì xuất khung hình cuối của clip làm ảnh gốc.
- `giant`: thêm dáng thứ hai của cùng người bằng dấu `+` (`an.png+an2.png`), ảnh gốc vẫn sau dấu `@`. Tên hai từ trở lên đẹp nhất; tên một từ thì dòng kia lấy `--team`, rồi vai trò.
- `gold`: chữ khoét lấy vai trò, không có thì lấy `--team`, rồi tên. Bối cảnh lấy `--bg`, rồi ảnh gốc sau dấu `@`, không có thì tự vẽ sảnh cột vòm. Nên dùng ảnh nền không có người.
- `split`: đúng hai người; người thứ ba (nếu có) chỉ dùng cho đoạn chân dung mở đầu. Dáng đứng gọn, viền rõ thì bóng đẹp.
- `tear`: ảnh nửa người hoặc dáng chồm tới, tay vung ra là đẹp nhất; phần dưới đùi nằm khuất sau giấy. Câu giới thiệu đặt phía sau người và tự né sang trái, dưới 40 chữ cái thì dễ đọc.
- Chỉ dùng ảnh người đã đồng ý lên video.

## Khoá hay dùng

| Khoá | Việc |
|---|---|
| `--team` | tên nhóm hoặc chương trình: dòng đầu khung (`freeze`), dòng chữ chuyển màu (`stage`), tiêu đề đỏ trên cùng (`tear`, không có thì lấy vai trò) |
| `--sub` | `freeze`: dòng nhỏ dưới tên nhóm và ở chân khung |
| `--each` | giây mỗi người: `freeze` 4.3, `stage` 1.8, `giant` 4 (mỗi dáng), `gold` 2, `tear` 6 (ít nhất 3.4). `split`: đoạn chân dung mở đầu 1.4, cộng thêm `--hold` ở cuối. Với `moon` là khoảng cách giữa hai lần lên màu, 0.48 |
| `--music`, `--music-in`, `--bpm` | dò phách, làm tròn thời lượng mỗi người về số phách chẵn, nhạc vào đúng phách |
| `--colors "#E6000A,#F07E00"` | `freeze`, `giant`, `tear`: màu từng người, dùng màu thương hiệu |
| `--flip` | `freeze`: người đầu tiên đứng bên trái |
| `--moon`, `--mark "PHỐ NHỎ"` | `moon`: màu vòng trăng, chữ đen trong lòng trăng thay cho nét cọ; khung ngang thì người che bớt chữ, khung dọc đọc được cả |
| `--label`, `--hold 2.1` | `moon`: hiện tên dưới chân, số giây giữ cả đội ở cuối |
| `--curtain` | `stage`: màu màn nhung |
| `--head 0.16,0.33` | `giant`, `gold`, `split`: đầu (cả tóc, mũ) cao bao nhiêu phần ảnh người; tự dò sẵn, chỉnh khi người bị phóng quá to hoặc quá nhỏ. Ghi 0 để tự dò, `giant` nhiều dáng thì mỗi dáng một số |
| `--thumbs`, `--label-box` | `giant`: tối đa 5 ảnh nhỏ (sản phẩm, kỹ năng), nhãn đầu hộp; bỏ trống thì cắt từ ảnh người |
| `--no-flash` | `giant`: bỏ cú giật hình, cắt thẳng; `tear`: bỏ chớp cháy sáng |
| `--skin "#F4CFCD"`, `--hand tay.png` | `tear`: màu da bàn tay vẽ sẵn, hoặc thay bằng PNG bàn tay của mình (ngón chỉ xuống, cổ tay ở góc trên bên phải; tay kia là bản xoay nửa vòng) |
| `--duo "#D8052E,#0A0A0C"`, `--no-branch` | `split`: hai màu nền, bỏ cành cây và con chim |
| `--size 1920x1080` | khung ngang như clip gốc; mặc định dọc 1080x1920 (`tear` gốc là khung dọc) |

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
- `giant`: người đứng yên và phóng chậm, không cử động như nhân vật 3D trong clip gốc. Có chớp sáng lúc đổi dáng, người xem nhạy ánh sáng thì thêm `--no-flash`.
- `split`: nét trong bóng người lấy từ chỗ sẫm màu của ảnh; ảnh phẳng, thiếu sáng thì ra bóng trơn.
- `tear`: bàn tay là tay vẽ kiểu truyện tranh, đi với ảnh chụp thật thì nên thay bằng `--hand`. Khung ngang được nhưng khe giấy thấp, người nhỏ hơn khung dọc. Chớp sáng dài bốn khung hình, người xem nhạy ánh sáng thì thêm `--no-flash`.
- `stage` khung ngang giữ ba người trong hàng phía sau, khung dọc giữ hai.

## Soát trước khi gửi

- [ ] Tên, dấu, chức danh đúng với từng người, đúng thứ tự.
- [ ] Viền tách nền sạch, không còn quầng nền cũ quanh tóc.
- [ ] Mặt không bị chữ, sọc hay thẻ bìa che.
- [ ] Màu lên đúng phách ở `moon`.
- [ ] Ảnh và nhạc có quyền dùng khi chạy quảng cáo.
