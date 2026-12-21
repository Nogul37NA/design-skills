---
name: photo-puppet-animation
description: Làm một ảnh tĩnh cử động (puppetkit.py) - tách tóc, tay áo, váy, khăn rồi cho đung đưa lặp liền mạch, đắp nền phía sau, nhịp thở, máy quay trôi, cánh hoa/ bụi/ tuyết bay. Ra MP4 hoặc lớp cho CapCut. Luôn dùng khi cần ảnh tĩnh chuyển động, live wallpaper, tranh/ nhân vật anime cử động, tóc bay, váy bay, animate ảnh.
---

# Làm ảnh tĩnh cử động

Nguyên lý: mỗi phần mềm (tóc, váy) có **gốc** đứng yên và **ngọn** lắc nhiều nhất, ngọn trễ hơn gốc. `scripts/puppetkit.py` làm việc đó từ một tệp spec.

Liên quan: `illustration-design`, `character-design` (vẽ nhân vật có lớp sẵn), `video-effects` lệnh `parallax` (chỉ cần chiều sâu, không cần cử động), `photo-retouching` (tách nền kỹ), `capcut-draft`.

## Quy trình

1. **Nhìn ảnh, chọn 1-3 phần** để cử động: phần có mép rõ và nền phía sau đơn giản. Mặt, tay cầm đồ vật: để yên.
2. **Viết spec** theo `assets/spec.example.json`. Toạ độ 0-1 tính trên khung xuất (sau khi ảnh được cắt lấp khung).
3. **Soát vùng**: `python scripts/puppetkit.py ve spec.json --out khung.jpg`, mở ra xem. Vùng phải ôm **rộng hơn mép ngoài** của phần đó một chút, nhưng không chạm mặt. Ô vuông (gốc) nằm ở chỗ phần đó dính vào người.
4. **Xem thử**: `dung spec.json --sheet xem.jpg --draft --at 0,0.5,1,1.5,2,2.5`.
5. **Chưa sạch** (quầng, nền lem): `tach spec.json --dir lop` ra `nen.png` và từng phần cùng khung. Sửa mép, vẽ nền trong phần mềm ảnh, rồi ghi `background` và `parts[].src` vào spec.
6. **Dựng**: `--out video.mp4`, hoặc `--capcut thu-muc`.

## Thông số mỗi phần

| Khoá | Nghĩa | Tóc dài | Váy, áo choàng | Khăn, ruy băng |
|---|---|---|---|---|
| `amp` | độ lắc ở ngọn | 4-6 | 2-4 | 8-14 |
| `cycle` | giây một vòng | 3 | 3-4 | 2 |
| `soft` | gốc cứng tới đâu (cao là cứng) | 1,6 | 1,4 | 1,2 |
| `delay` | ngọn trễ (0-0,5 vòng) | 0,25 | 0,18 | 0,35 |
| `phase` | lệch nhau giữa các phần | 0 | 0,3 | 0,15 |

Hai lọn tóc cùng `phase` thì trông như một tấm bìa: luôn lệch 0,1-0,2. `cycle` được làm tròn để vòng lặp khép kín.

Phần chung: `breath` (tâm, cỡ vùng ngực, `amp` 0,008-0,015), `camera` (`zoom` hai đầu bằng nhau thì lặp được; `x`, `y` độ trôi 0,004-0,01), `particles` (`petal`, `dust`, `snow`; 10-25 hạt), `feather` độ mềm mép vùng.

## Giới hạn

- Không làm được quay đầu, chớp mắt, nói, đi lại. Cần các thứ đó thì vẽ thêm lớp hoặc dùng phần mềm rig.
- Đắp nền tự động chỉ đủ khi phần lắc dưới khoảng 6 độ và nền mềm. Lắc mạnh hoặc nền nhiều chi tiết: vẽ `background`.
- Ảnh người thật: cần người đó đồng ý. Giữ cử động tự nhiên của gió và nhịp thở, không dựng hành động họ không làm.

## Soát trước khi gửi

- [ ] Không hở mối nối ở gốc, không thấy hai lọn tóc chồng bóng.
- [ ] Nền quanh phần cử động không lem.
- [ ] Phát lặp hai lần không thấy chỗ nối (khi `zoom` hai đầu bằng nhau).

Cách tách lớp bằng Photoshop và làm chuyển động trong After Effects: `references/layering.md`.
