---
name: countdown-video
description: Video đếm ngược bằng đồng hồ lật (countkit.py) - giao thừa 23:59:55 tới 00:00:00 rồi pháo hoa bung, số năm nổ thành tia lửa; đếm tới giờ mở bán, khai trương, livestream; đếm lùi 10, 9, 8. Ra MP4 hoặc dự án CapCut nhiều lớp. Luôn dùng khi cần đếm ngược, countdown, đồng hồ lật, flip clock, chúc mừng năm mới, giao thừa, pháo hoa.
---

# Đếm ngược

`scripts/countkit.py` vẽ đồng hồ thẻ lật, tới vạch 0 thì đổi sang pháo hoa (tự vẽ, hoặc clip của bạn), kèm dòng ngày, lời viết tay có dấu tiếng Việt và chữ tia lửa cuối clip. Nhịp và tỉ lệ đo theo từng khung hình clip gốc.

Liên quan: `beat-sync-editing` (cắt theo phách), `kinetic-text-video` (chữ động), `photo-memory-video` (ảnh nhìn lại năm, ghép trước đoạn này), `sound-design` (tiếng tích tắc, tiếng nổ), `event-invitation-design` (thiệp Tết).

## Chọn kiểu

| Cần | Lệnh | Trông như |
|---|---|---|
| Giao thừa, chúc năm mới | `nam-moi --year 2027` | 23:59:55 lật tới 00:00:00, cả ba thẻ lật cùng lúc, thẻ xám hoá kính trong, pháo hoa bung, đồng hồ chạy tiếp 00:00:01… |
| Giờ mở bán, khai trương, livestream | `gio "20:00:00"` | giờ thật chạy tới giờ đích, sau vạch 0 hiện sản phẩm (`--clip`) |
| Đếm lùi trò chơi, chương trình, mở clip | `lui "10"` hoặc `lui "1:30"` | 10, 09, 08 … 00 rồi đứng ở 00; dưới 60 giây dùng một thẻ to |

```bash
python scripts/countkit.py nam-moi --year 2027 --sheet xem.jpg --draft                      # xem nhanh
python scripts/countkit.py nam-moi --year 2027 --end "2027|Chúc mừng năm mới" --music nhac.mp3 --drop 21.4 --out giao-thua.mp4
python scripts/countkit.py nam-moi --year 2027 --clip phao-hoa.mp4 --capcut du-an/ --name "Giao thua"
python scripts/countkit.py gio "20:00:00" --photo hop.jpg --clip san-pham.mp4 --glass "#000000" --say "Mở bán lúc 20 giờ|Vào mua thôi" --out mo-ban.mp4
python scripts/countkit.py lui "10" --say "Chuẩn bị|Bắt đầu!" --out dem-10.mp4
```

## Khoá hay dùng

| Khoá | Việc |
|---|---|
| `--say "trước\|sau\|sau nữa"` | lời viết tay dưới đồng hồ; bỏ trống thì `nam-moi` tự viết theo năm; `--say ""` để tắt |
| `--date "trước\|sau"` | dòng nhỏ phía trên; `nam-moi` tự ghi thứ và ngày dương. Muốn có ngày âm thì ghi cả dòng, đã tra lịch |
| `--before 5`, `--after 5.2` | số nhịp lật trước vạch 0, số giây giữ sau vạch 0 |
| `--end "2027\|Chúc mừng năm mới"` | mỗi cụm 3 giây: chữ phóng ra, cháy tua tủa rồi vỡ thành bụi lửa |
| `--music`, `--drop 21.4` | giây 21,4 của bài nhạc rơi đúng vạch 0 |
| `--clip`, `--start` | cảnh thật sau vạch 0 thay cho pháo hoa tự vẽ |
| `--photo`, `--dim` | cảnh phía sau đồng hồ trước vạch 0, mức làm tối |
| `--fire "#00E5FF,#FFFFFF"` | màu pháo hoa theo thương hiệu |
| `--card`, `--color`, `--glass` | màu thẻ, màu số, màu kính sau vạch 0 (cảnh sáng dùng `#000000`) |
| `--scale`, `--cy`, `--cards 1-3` | cỡ, vị trí dọc, số thẻ |

## Quy trình

1. Chạy `--sheet --draft`, xem lời có đúng dấu, đúng năm, không chạm mép.
2. Có nhạc thì nghe tìm giây nhạc bùng lên, đưa vào `--drop`. Vạch 0 nằm ở giây `before - 0,47` (mặc định 4,53).
3. Pháo hoa quay thật đẹp hơn pháo hoa tự vẽ: có clip của mình hoặc clip được phép dùng thì đưa vào `--clip`, dài ít nhất bằng `--after`.
4. Ra MP4, hoặc `--capcut` rồi `capkit.py build`: đồng hồ, từng dòng ngày, từng câu lời là lớp riêng, đổi nền hoặc tắt từng lớp được.
5. Tiếng: tích tắc ở mỗi lần đổi số (0,53; 1,53; …), tiếng nổ ở vạch 0. Xem `sound-design`.

Mốc thời gian đo từ clip gốc và cách làm tay trong CapCut: `references/cach-lam.md`.

## Giới hạn

- Số và chữ là điểm ảnh: đổi giờ hay lời thì chạy lại lệnh.
- Đây là video, không phải đồng hồ chạy thật theo giờ máy. Phát lúc giao thừa thì bấm phát lúc 23:59:55.
- Hơn 60 nhịp lật thì video dài và dựng lâu; thường 5-10 nhịp là đủ.
- Phông viết tay của Windows thiếu dấu tiếng Việt nên bộ tự vẽ dấu (cần skill `hand-drawn-video` bên cạnh). Máy không có phông đó thì dùng chữ thẳng.

## Soát trước khi gửi

- [ ] Đúng năm, đúng thứ, đúng giờ mở bán. Ngày âm đã tra lịch.
- [ ] Nhạc bùng đúng lúc 00:00:00.
- [ ] Đọc được số và lời khi pháo hoa sáng nhất.
- [ ] Clip pháo hoa, nhạc có quyền dùng khi chạy quảng cáo.
- [ ] Pháo hoa chớp nhiều: ghi cảnh báo nếu chiếu cho khán giả nhạy cảm với ánh sáng.
