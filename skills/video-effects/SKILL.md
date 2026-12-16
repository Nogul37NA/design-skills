---
name: video-effects
description: Bộ 21 hiệu ứng dựng video chạy bằng lệnh (fxkit.py), ảnh/ clip vào - MP4 ra, ghép được vào CapCut - xé giấy, nhát chém, bừng màu, cảnh trong chữ, số chạy, dải ảnh cong, khối lập phương, thẻ bài, cắt theo phách, speed ramp, sóng nhạc, trình phát nhạc kèm lời, chữ vòng quanh vật, nhảy khỏi khung, gợn sóng, phản chiếu nước, kính mờ, viết tay, viền phát sáng, dải chéo mở đầu, lật trang. Use when asked for "hiệu ứng video, hiệu ứng CapCut, chuyển cảnh đẹp, bắt beat, dựng theo nhạc, intro, xé giấy, video trong chữ, sóng nhạc, video lời bài hát, speed ramp, kính mờ, viết tay, viền phát sáng, lật trang, video effects, transition, beat sync".
---

# Hiệu ứng dựng video

Mỗi hiệu ứng là một lệnh trong `scripts/fxkit.py`: đưa ảnh hoặc clip vào, nhận một đoạn MP4. Ghép các đoạn bằng `capcut-draft` (mỗi đoạn là một cảnh), `video-editing`, hoặc `batch` có `join`.

Liên quan: `short-form-video` (hook, kịch bản), `sound-design` (tiếng đi kèm, nhạc), `motion-design` (đồ hoạ chuyển động bằng code), `capcut-draft` (dự án CapCut), `color-grading`.

## Quy trình

1. **Kịch bản trước, hiệu ứng sau.** Chốt ý, số cảnh, nhạc. Đánh dấu 2-3 chỗ cần nhấn: mở đầu, lúc lộ sản phẩm, kết.
2. **Chọn hiệu ứng theo ý cần nói** (bảng dưới). Không chọn vì đẹp.
3. **Xem nhanh**: `--sheet xem.jpg --draft` ra bảng khung hình trong vài giây, mở ra nhìn.
4. **Dựng**: `--out doan.mp4`. Nhiều đoạn thì viết tệp JSON theo `assets/batch.example.json`, chạy `batch viec.json --sheet` trước rồi mới `batch viec.json`.
5. **Đặt tiếng theo số đo**: `python scripts/fxkit.py moc doan.mp4` in ra giây có chuyển động mạnh. Đổi `--dur` hoặc số ảnh là mốc dời theo: **đo lại, không dùng lại mốc cũ**. Lệch trên 0,1 giây là nhận ra.
6. **Ghép** cùng chữ, nhạc, tiếng động. Cú đáp của hiệu ứng phải trùng phách.
7. **Soát** theo danh sách cuối trang.

## Chọn hiệu ứng

| Cần nói | Lệnh | Tiếng |
|---|---|---|
| Mở màn, công bố | `tear` xé giấy, `textfill` cảnh trong chữ, `band` dải chéo kiểu phim | xé giấy, whoosh + impact |
| Tên, lời chúc, chữ ký | `write` viết tay | bút sột soạt, ding |
| Thông số, giá, thông tin | `glass` thẻ kính mờ | whoosh nhẹ, tích mỗi dòng |
| Mốc năm, con số | `counter` | tích tắc, impact ở số cuối |
| Nhiều ảnh, nhiều mẫu | `beatcut` theo phách, `curved` dải cong, `cube` khối lập phương | trống, whoosh |
| Album, catalogue, thực đơn | `flip` lật trang | lật giấy |
| Chọn một trong nhiều | `cards` thẻ bài | lật thẻ, impact |
| Trước/ sau, đổi cảm xúc | `colorpop` bừng màu, `slice` nhát chém | ding, tiếng kiếm |
| Chuyển cảnh êm | `ripple` gợn sóng | giọt nước |
| Nhấn chủ thể | `popout` nhảy khỏi khung, `orbit` chữ vòng quanh, `outline` nét vẽ phát sáng | pop, shimmer |
| Cảnh quay thật | `speedramp` nhanh chậm theo phách | trống rõ |
| Bài hát, podcast | `player` đĩa than + lời, `wave` sóng nhạc | chính bài nhạc |
| Không gian sang, tĩnh | `reflect` mặt nước | nước nhẹ |

```
python scripts/fxkit.py list
python scripts/fxkit.py tear bia.jpg sanpham.jpg --out xe.mp4 --dur 2.5
python scripts/fxkit.py beatcut a.jpg b.jpg c.jpg d.mp4 --music nhac.mp3 --every 2 --out beat.mp4
python scripts/fxkit.py glass canh.mp4 --title "Nệm Cloud 2.0" --lines "Dày 20 cm|Bảo hành 10 năm" --out the.mp4
python scripts/fxkit.py write nen.jpg --text "Chúc mừng\nnăm mới" --accent "#FFB020" --out chu.mp4
python scripts/fxkit.py orbit nen.jpg --subject nguoi.png --text "TÊN SẢN PHẨM" --sheet xem.jpg
python scripts/fxkit.py cards a.png b.png c.png --bg "#F0F6FF,#A0C6FA" --out the.mp4
python scripts/fxkit.py moc the.mp4
python scripts/fxkit.py speedramp di-duong.mp4 --music nhac.mp3 --dur 8 --smooth --out ramp.mp4
```

Khoá chung: `--size` (mặc định 1080x1920), `--fps`, `--dur`, `--music`, `--bpm`, `--src-in`, `--focus` (0 giữ phần trên, 1 phần dưới), `--font`, `--bg`, `--accent` (hầu hết hiệu ứng), `--blur` (nhoè chuyển động, 1 = tắt). Khoá riêng: `fxkit.py <lệnh> -h`. Cách dùng từng hiệu ứng: `references/effects.md`.

## Nguyên tắc

- **Tối đa 2-3 loại hiệu ứng** mỗi video; một loại là chủ đạo. Phần còn lại cắt thẳng.
- **Xen nhanh và chậm**: sau đoạn cắt dồn phải có cảnh đứng yên 1,5-3 giây cho người xem đọc.
- **Đúng phách**: cú đáp nằm trên phách. Biết BPM thì đặt `--bpm`; `--music` tự dò, nghe lại để chắc.
- **Màu ánh sáng** (`--accent`) lấy từ bảng màu thương hiệu.
- **Không lặp cảnh**: một gương mặt, một clip chỉ dùng cho một hiệu ứng, trừ khi cố ý nhắc lại.
- **Thương hiệu sáng** (nệm, mỹ phẩm, đồ trẻ em): `cards`, `cube`, `popout` mặc định nền tối, thêm `--bg` màu nhạt.
- **Chớp sáng không quá 3 lần mỗi giây** (an toàn cho người nhạy cảm ánh sáng). `beatcut --style flash` với `--every 1` ở nhạc trên 180 BPM là vượt.
- Chữ trong cảnh phải đọc được lúc đứng yên; giữ ngoài 10% trên và 20% dưới của khung dọc.

## Giới hạn

- `orbit`, `popout` và `outline --subject` cần **PNG tách nền cùng khung với ảnh nền**; chủ thể phải đứng yên. Tách nền: công cụ trong CapCut, Canva, hoặc xuất lớp riêng từ tệp thiết kế.
- `wave` và `player` luôn nền tối: sóng và chữ là màu sáng, `--bg` không đổi được. Thương hiệu cần hình sáng thì chọn hiệu ứng khác.
- Không tự bám theo vật chuyển động (tracking) và không tự tách người khỏi video.
- Đoạn MP4 đã "đóng cứng": muốn đổi chữ bên trong thì chạy lại lệnh. Chữ cần sửa nhiều thì đặt trong CapCut.
- Khoảng 2-4 giây máy cho mỗi 10 khung hình 1080x1920; dùng `--draft` khi thử.
- Nhạc và ảnh phải là thứ người dùng được phép dùng.

## Soát trước khi gửi

- [ ] Mở bảng khung hình của **bản đã ghép**: chữ, nhãn không che mặt, logo, chữ phản chiếu; không chìm vào nền cùng màu (thêm viền trắng).
- [ ] `moc` từng đoạn, so với mốc tiếng. `cards` đủ một tiếng lật cho mỗi lá.
- [ ] Chỗ nối không có khung đen; đủ khung hình và thời lượng.
- [ ] Đọc hết cảnh báo script in ra (font thiếu dấu, ảnh phóng mờ), không lọc bỏ.
- [ ] Âm lượng khoảng -14 LUFS, đỉnh dưới -1 dBFS. Máy không nghe được: nói rõ cần người nghe lại.
