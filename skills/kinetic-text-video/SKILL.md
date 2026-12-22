---
name: kinetic-text-video
description: Chữ động mở màn cho video bằng lệnh (textkit.py) - thanh quét biến chữ rỗng thành chữ đặc, chữ treo dây thả xuống đung đưa, chữ đổ đầy bằng sóng nước, chữ dội nhiều lớp màu, hoa văn mở màn lộ cảnh. Ra .mov nền trong suốt cho CapCut hoặc MP4. Luôn dùng khi cần intro chữ, chữ động, hiệu ứng chữ, tiêu đề mở đầu, tên kênh, chữ treo, chữ sóng, mở màn, đóng màn video.
---

# Chữ động mở màn

`scripts/textkit.py` nhận chữ tiếng Việt có dấu, ra lớp trong suốt để đè lên cảnh. Khung cuối luôn là chữ đặc, đứng yên, đọc được.

Liên quan: `motion-design` (nguyên lý, chữ động bằng HTML/ GSAP), `video-effects` (`textfill` cảnh trong chữ, `counter` số chạy, `orbit` chữ vòng quanh người, `write` viết tay), `shape-motion-graphics` (`drop` chữ/ logo rơi), `typography-lettering` (chọn font đủ dấu).

## Chọn mẫu

| Cần | Lệnh | Trông như | Dài | Đặt tiếng |
|---|---|---|---|---|
| Tên kênh, thương hiệu, gọn và sang | `slide` | vạch trắng hắt luồng sáng quét qua lại, chữ nghiêng đặc đổi thành viền rồi đặc lại, dòng nhỏ bên dưới | 5,9s | whoosh ở 1,1, 2,15 và 4,15 giây |
| Khai trương, kịch tính, tối | `hang` | chữ nằm dẹt treo dây trắng thả xuống, đèn rọi sàn bật lên, bóng chữ trong vũng sáng | 5,0s | dây kéo 0,1-1,5; công tắc đèn 1,9 giây |
| Vui, trẻ, biển, đồ uống | `wave` | chữ trắng bị sóng đỏ, lục, lam cuộn dâng lên | 5,0s | nước dâng từ 0,35 đến 4,6 giây |
| Nhạc mạnh, giảm giá, công nghệ | `echo` | nhiễu lục tím, viền neon đỏ, chữ ánh ngọc nhảy to nhỏ rồi phóng sát mặt | 4,0s | nhiễu ở 0 và 1,75; bass ở 2,2 giây |
| Mở hoặc đóng cảnh | `matte` | cảnh hiện từ nền đen qua vạch dọc trượt lệch, vạch cao dần, mảng loang | 1,6s; có chữ 2,55s | riser rồi impact khi mở hết |

Năm mẫu dựng lại theo từng khung hình của clip gốc.

```bash
python scripts/textkit.py list
python scripts/textkit.py slide "NHÀ MÌNH" --sub "HÀ NỘI" --sheet xem.jpg --draft   # dấu | là xuống dòng
python scripts/textkit.py slide "NHÀ MÌNH" --out chu.mov                           # nền trong suốt cho CapCut
python scripts/textkit.py hang "Ở ĐÂY" --out treo.mp4                              # không ghi nền: nền đen
python scripts/textkit.py wave "ĐÀ LẠT" --accent "#0E7C86" --accent2 "#FFB020" --out song.mp4
python scripts/textkit.py echo "GIẢM GIÁ" --out bien-sac.mov
python scripts/textkit.py matte --shape khoi --photo canh.mp4 --out mo.mp4
python scripts/textkit.py matte "XIN CHÀO" --shape vach --close --photo canh.mp4 --out dong.mp4
```

`matte --shape`: `vach` vạch dọc trượt so le, `cao` vạch cao dần từ trái, `khoi` mảng loang; kiểu thêm: `tron`, `soc`, `ngang`, `cheo`, `xoay`. `slide --beam 0` tắt luồng sáng. `hang --lie 1` chữ đứng thẳng, `--no-spot` bỏ đèn. Khoá chung: `--color`, `--accent`, `--font`, `--speed`, `--dur` giữ khung cuối lâu hơn, `--blur 4` nhoè chuyển động, `--size 1920x1080`, `--capcut` xuất dự án.

## Quy trình

1. Chữ mở màn **1-4 từ một dòng, tối đa 2 dòng**. Dài hơn thì để phần còn lại làm phụ đề.
2. Chọn một mẫu cho cả video; mở bằng `matte` thì đóng bằng `matte --close` cùng hoa văn.
3. Kiểm font đủ dấu trước: xem Ở, Ậ, Ữ trong `--sheet`. Font mảnh không hợp `wave`, `echo`.
4. Bốn mẫu chữ đẹp nhất trên nền đen như clip gốc. Đè lên cảnh sáng thì luồng sáng, đèn rọi gần như mất: tối cảnh 40-60% phía sau.
5. Xuất `.mov`, đặt vào `overlays[]` của `capkit.py` hoặc kéo thẳng vào CapCut; đặt tiếng theo bảng.

Cách làm tay trong CapCut và cách thêm mẫu: `references/cach-lam.md`.

## Giới hạn

- Chữ là điểm ảnh: đổi chữ thì chạy lại lệnh.
- `echo` nhấp nháy ở vùng chữ khoảng nửa giây mỗi lần: người nhạy cảm ánh sáng có thể khó chịu.
- `hang` với hơn 10 chữ sẽ nhỏ và rối; tách dòng hoặc chọn mẫu khác.
- `.mov` có màu nhân sẵn alpha, đúng kiểu CapCut đọc. After Effects: chọn *Premultiplied - Matted With Color: Black*.

## Soát trước khi gửi

- [ ] Chữ đúng chính tả, đủ dấu, dấu không bị cắt ở mép.
- [ ] Khung cuối đứng yên ít nhất 1 giây.
- [ ] Đọc được trên nền thật, xem ở cỡ điện thoại.
- [ ] Chữ không nằm dưới nút của TikTok/ Reels.
