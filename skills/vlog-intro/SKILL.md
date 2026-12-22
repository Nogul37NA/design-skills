---
name: vlog-intro
description: Làm 2-4 giây mở đầu vlog, video du lịch, nhìn lại năm (vlogkit.py) - ảnh chớp rồi tách đôi như cửa mở, chữ hoặc số năm chạy lộ cảnh rồi phóng xuyên vào clip, giấy xé ghép lại theo phách nhạc, viết tay lên kính sương mờ rồi lau sạch. Ra MP4 hoặc dự án CapCut giữ clip gốc. Luôn dùng khi cần intro vlog, mở đầu video du lịch, tên chuyến đi, tổng kết năm, recap.
---

# Mở đầu vlog

`scripts/vlogkit.py` dựng phần mở đầu và nối liền vào clip chính: cảnh hiện ra trong lúc mở là chính clip đang chạy, không có chỗ khựng.

Liên quan: `kinetic-text-video` (chỉ có chữ), `mask-transition` (nối các cảnh sau đó), `photo-memory-video` (cả video ảnh), `subject-text-video` (chữ sau lưng người), `sound-design` (tạo tiếng động).

## Chọn kiểu

| Cần | Kiểu | Trông như | Dài | Tiếng |
|---|---|---|---|---|
| Khoe nhiều nơi trước khi vào chuyện | `gate` | tấm bìa giấy đỏ tách ngang, ảnh đổi trong khe, cụm thẻ ảnh xoay 3D có tên neon, một thẻ phóng ra thành clip | 5,1s; `--short` 2,3s | tích tắc mỗi ảnh, whoosh khi thẻ phóng ra |
| Tên nơi đến là chính | `fill` | nền đen, chữ hiện từng cái theo máy bay, clip chạy trong chữ, phóng xuyên, dòng phụ neon | 2-3s | pop mỗi chữ, whoosh khi phóng xuyên |
| Nhìn lại năm, kỷ niệm, sinh nhật | `fill --count 2005-2026` | số năm lớn lộ cảnh chạy nhanh rồi phóng xuyên | 4,9s | tích tắc nhanh, whoosh |
| Hoài niệm, có vật chính rõ | `torn` | trời thả xuống, tiền cảnh dâng lên, vật chính trượt vào, mép giấy trắng | 1,8s, khớp nhạc | giấy xé, thịch mỗi phách |
| Mưa, quán cà phê, chân dung | `fog` | kính ướt mưa, tên hiện trong, tay lau quanh chữ rồi quét kín | 3,7s | mưa nền, lau kính |

Bốn kiểu dựng lại theo từng khung hình của clip gốc.

```bash
python scripts/vlogkit.py gate clip.mp4 --photos 1.jpg 2.jpg 3.jpg 4.jpg 5.jpg 6.jpg --text "ĐÀ LẠT" --sub "săn mây|đồi chè|tập 3" --sheet xem.jpg --draft
python scripts/vlogkit.py fill clip.mp4 --text "PHÚ|QUỐC" --sub "vlog hè" --out mo.mp4
python scripts/vlogkit.py fill clip.mp4 --count 2005-2026 --music nhac.mp3 --out nam.mp4
python scripts/vlogkit.py torn clip.mp4 --box 0.6,0.3,0.86,0.63 --music nhac.mp3 --capcut thu-muc --name "Tên dự án"
python scripts/vlogkit.py fog  clip.mp4 --text "Mưa|đầu mùa" --out suong.mp4
```

- `gate`: `--sub` là chữ trên các mảnh giấy nhỏ, cách nhau bằng `|`; `--accent` màu giấy; `--cover bia.jpg` dùng ảnh bìa riêng; `--short` bỏ cụm ảnh xoay; `--angle 90` mở hai bên.
- `fill`: `--plain` bỏ máy bay và lá bay.
- `torn`: `--box` khung quanh vật chính, toạ độ 0-1. Không ghi thì script tự tìm người hoặc vật nổi nhất. `--parts 3` chia dải ngang thay vì tách vật.
- Khoá chung: `--start` lấy clip từ giây nào; `--dur` tổng số giây (8); `--cy` tâm chữ; `--color`, `--bg`, `--font`; `--step` giây mỗi ảnh, chữ, số, mảnh; `--wait` giữ chữ bao lâu trước khi mở; `--seed` đổi hình ngẫu nhiên; `--size 1920x1080`.

## Quy trình

1. Chọn clip **đẹp nhất** cho cảnh mở ra, lấy đúng khúc bằng `--start`. Đoạn đầu cần có chuyển động nhẹ, máy không rung.
2. Chữ ngắn: tên nơi đến 2-8 chữ cái mỗi dòng. Thông tin còn lại để ở `--sub`.
3. Chạy `--sheet --draft`, xem chữ có đè mặt người, có đọc được trên nền không.
4. Dựng `--out`, hoặc `--capcut` rồi `capkit.py check`, `build --copy`. Script in giờ từng tiếng động cần đặt.

Mẹo từng kiểu và cách làm tay trong CapCut: `references/cach-lam.md`.

## Trong CapCut sửa được gì

- Clip chính là tệp gốc, còn tiếng (khi không dùng `--music`). `gate`: từng ảnh chớp cũng là tệp gốc, đổi được.
- `fill`: màn che chỉ là màu phẳng, chỉnh màu hay thay clip khác **cùng độ dài** đều được.
- `torn`, `fog`, tấm bìa và cụm ảnh xoay của `gate` chứa sẵn hình: đổi clip, đổi ảnh hoặc chỉnh màu thì chạy lại lệnh.

## Giới hạn

- `gate` đổi khoảng 6 ảnh mỗi giây trong khe: người nhạy cảm ánh sáng có thể khó chịu. Tránh xen ảnh rất sáng với rất tối, hoặc tăng `--step 0.35`.
- Script không tự tạo tiếng động, chỉ in giờ. Claude không nghe được nhạc: nhờ người dùng nghe lại.
- Chữ mảnh trong `fill` cho thấy rất ít cảnh: dùng font đậm.

## Soát trước khi gửi

- [ ] Vào cảnh chính trước giây thứ 4; video dưới 30 giây thì trước giây thứ 2,5.
- [ ] Đọc kịp tên nơi đến ở lần xem đầu, dấu tiếng Việt đủ.
- [ ] Clip lộ ra có gì đáng xem, không phải trời trống hay lưng người.
- [ ] Nhạc bùng hoặc whoosh trùng lúc cảnh mở kín khung.
