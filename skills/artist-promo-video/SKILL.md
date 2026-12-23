---
name: artist-promo-video
description: "Video giới thiệu ca sĩ, nghệ sĩ, KOL, nhân vật 46 giây (bản ngắn 35 giây): logo trên mặt nước, tên phát sáng, vòng đĩa xoay, thẻ số liệu trôi, lịch diễn, thẻ ảnh treo dây, lời kết. Từ 1-3 ảnh và vài dòng chữ; xuất MP4 hoặc dự án CapCut. Use for: video giới thiệu ca sĩ, profile nghệ sĩ, artist promo."
---

# Video giới thiệu ca sĩ, nghệ sĩ

`scripts/starkit.py` dựng sáu cảnh theo từng khung hình clip gốc: logo, tên, con số, lịch trình, dự án, lời kết. Vòng bảy đĩa xoay chậm và thanh nghe nhạc đứng suốt video.

```bash
python scripts/starkit.py --artist "Minh Anh" --photos a.jpg,b.jpg,c.jpg --size 1920x1080 --draft --sheet xem.jpg
python scripts/starkit.py --artist "Minh Anh" --photos a.jpg,b.jpg,c.jpg --covers 1.jpg,2.jpg,3.jpg --logo logo.png \
  --total "1,2 tỷ > TỔNG LƯỢT XEM" --stats "YouTube > 480 tr > lượt xem > Kênh chính thức > Xem|TikTok > 3,5 tr > người theo dõi > Đã xác minh > Theo dõi" \
  --event "12.04 > THÁNG 4 2026 > Đêm nhạc Minh Anh > TP. Hồ Chí Minh > 19:00 > SẮP DIỄN RA" \
  --projects tu-thien.jpg,bang-khen.jpg --url minhanh.vn --music nhac.mp3 --size 1920x1080 --out ca-si.mp4
python scripts/starkit.py --artist "Minh Anh" ... --short --out doc.mp4
python scripts/starkit.py --artist "Minh Anh" ... --capcut du-an/ --name "Gioi thieu ca si"
```

Cần skill `capcut-draft` nằm cạnh. Font lấy sẵn trên Windows. Khung: dọc 1080x1920 (mặc định), ngang như gốc `--size 1920x1080`.

Gần giống: `lyrics-video` (lời bài hát), `photo-memory-video` (kỷ niệm), `app-promo-video` (ứng dụng, cửa hàng), `fashion-promo-video` (thời trang).

## Cách làm

1. **Hỏi đủ:** tên, 1-3 ảnh, số liệu từng nền tảng, lịch diễn, địa chỉ web. Số liệu và lịch phải lấy từ người dùng, không tự bịa. Chưa có thì video để "00" và máy nhắc trên màn hình; đừng giao bản đó.
2. **Quyền dùng ảnh, nhạc:** hỏi người dùng có quyền dùng ảnh nghệ sĩ, bìa đĩa và bản nhạc không, nhất là khi video để quảng cáo.
3. **Ảnh nghệ sĩ:** ảnh ngang, mặt gần giữa. Thứ tự: ảnh mở đầu, ảnh sau thẻ số liệu, ảnh cho nửa cuối. Máy tự làm tối để chữ nổi. Mặt bị cắt thì đổi `--focus` (0 giữ phần trên, 1 giữ phần dưới).
4. **Bìa đĩa:** 1-7 ảnh vuông `--covers`. Chưa có thì `--songs "Tên bài|Tên bài"`, máy vẽ đĩa màu có tên bài.
5. **Logo:** PNG tách nền. Chưa có thì máy vẽ đĩa than từ `--badge "MA|MUSIC|ZONE"`.
6. **Xem trước** `--sheet --draft`, soát chữ rồi mới xuất.

## Chữ

Các phần cách nhau bằng `>`, các thẻ cách nhau bằng `|`.

| Cờ | Chỗ hiện | Nên |
|---|---|---|
| `--label`, `--lead`, `--artist` | Cụm tên phát sáng | tên dưới 14 ký tự |
| `--about` | Đoạn nhỏ dưới vòng đĩa | dưới 30 từ |
| `--stats-title`, `--total` | Hai góc trên cảnh con số | số tổng ngắn |
| `--stats "tên > số > đơn vị > ghi chú > nút > #màu"` | Thẻ kính trôi ngang | 2-10 thẻ; mỗi thẻ thêm bớt 1,1 giây |
| `--player "tên > dòng nhỏ > nút"` | Thanh vàng dưới | |
| `--event-title`, `--event "ngày > tháng > tên > nơi > giờ > nhãn"` | Khung lịch trình | tên dưới 26 ký tự |
| `--project-title`, `--project-text`, `--projects` | Tiêu đề, đoạn văn, hai thẻ treo | đoạn dưới 35 từ |
| `--love-title`, `--motto`, `--channel`, `--url`, `--quote`, `--join` | Khung lời kết | |

Màu: `--gold` (chữ nhấn), `--cyan` (logo vẽ sẵn).

## Lưu ý

- Tên không dấu dùng font viết tay có sẵn. Tên có dấu tiếng Việt thì font đó thiếu chữ, máy tự chuyển sang chữ nghiêng đậm Cambria. Muốn chữ viết tay có dấu: `--script-font` trỏ tới font Việt hoá của bạn.
- Thẻ số liệu dùng chữ cái đầu trong vòng màu, không vẽ sẵn logo nền tảng. Muốn dùng logo thì lấy bản chính thức, theo quy định của họ, đặt đè trong CapCut.
- `--short` cắt ba đoạn đứng yên, hợp TikTok và Reels.
- Chữ nhỏ trong thẻ như clip gốc; điều quan trọng đặt ở số lớn và khung lịch.

Mốc giây từng cảnh và chỗ khác gốc: [references/moc-thoi-gian.md](references/moc-thoi-gian.md).
