---
name: audio-reactive-video
description: "Hình chạy theo âm thanh thật của bài nhạc hoặc giọng nói: ảnh đen trắng loang màu từ vòng neon theo phách, đốm màu nở dần, dây đàn rung, vật trong ảnh cháy sáng, vòng phổ quanh logo, thanh sóng nhạc. Ra MP4 hoặc lớp trong suốt cho CapCut. Dùng khi cần: visualizer, sóng nhạc, audio spectrum, hiệu ứng dây đàn, podcast có sóng âm, hình nhảy theo nhạc."
---

# Hình chạy theo âm thanh

Script đọc tiếng thật rồi vẽ theo từng khung hình. Clip gốc giữ nguyên, phần chạy theo tiếng là lớp trong suốt.

## Chọn kiểu

| Kiểu | Trông như | Đưa vào | Chạy theo |
|---|---|---|---|
| `lights` | mỗi phách một ảnh đen trắng, bóng tím nhảy vào vòng neon, màu loang tròn ra kín khung rồi sang ảnh kế | 5-20 ảnh rực màu | phách |
| `color` | ảnh đen trắng sáng, từng đốm màu mép mềm nở ra, đốm cuối loang kín, sang ảnh kế | 1-5 ảnh nhiều màu | phách |
| `string` | dây đàn trắng mảnh có bóng đen, gảy rồi rung tắt, vòng sáng lớn toả từ chỗ gảy | cảnh rộng, chậm | phách, tiếng trầm |
| `flash` | ảnh giữ nguyên, từng vật thay nhau cháy sáng ba khung hình đúng phách | ảnh nhiều vật bày sẵn | phách, nửa phách |
| `ring` | vòng phổ toả quanh tâm, có thể đặt logo giữa | ảnh bìa bài hát, kênh nhạc | phổ âm |
| `bars` | hàng thanh sóng bo tròn | podcast, trích đoạn nói, nhạc | phổ âm |

Bốn kiểu đầu dựng lại theo từng khung hình của clip gốc; `ring`, `bars` là kiểu thêm. `lights`, `color`, `flash` chiếm cả khung nên chỉ chọn một, ghép thêm `string`, `ring`, `bars` được.

Ghép bằng dấu phẩy: `color,bars`. Tối đa hai kiểu, thêm nữa sẽ rối. Có lời bài hát: `lyrics-video`. Cắt cảnh theo phách: `beat-sync-editing`.

## Chạy

Cần `ffmpeg` và `pip install numpy pillow opencv-python`.

```bash
K=skills/audio-reactive-video/scripts/soundkit.py
python $K string clip.mp4 --music nhac.mp3 --sheet xem.jpg --draft
python $K ring bia.jpg --music nhac.mp3 --logo logo.png --dur 15 --out vong-pho.mp4
python $K bars noi-chuyen.mp4 --accent "#FFFFFF" --accent2 "#FFD23F" --capcut du-an    # tiếng lấy trong clip
python $K lights a1.jpg a2.jpg a3.jpg a4.jpg --music nhac.mp3 --dur 8 --out vong-neon.mp4
python $K color a1.jpg a2.jpg --music nhac.mp3 --spots "0.3,0.4 0.7,0.5 0.5,0.7" --out dom-mau.mp4
python $K string canh.mp4 --music nhac.mp3 --strings 4 --vertical --cx 0.12 --gap 0.045 --out day-doc.mp4
python $K flash ban-an.jpg --music nhac.mp3 --box 0.1,0.5,0.3,0.8 --box 0.6,0.4,0.9,0.7 --out vat-nhay.mp4
```

- Không ghi `--music` thì dùng tiếng trong clip. `--music-in` chọn đoạn nhạc.
- `--beats 2` hoặc `4` để thưa hơn. Script không cho nháy quá 3 lần mỗi giây.
- `--amp` độ mạnh, `--cx --cy` vị trí, `--accent --accent2` hai màu.
- `lights`: `--lead` số phách bóng nảy tại chỗ trước khi loang màu; `--spots` ghi chỗ đặt vòng cho từng ảnh.
- `color`: `--pulses` số đốm, `--size-spot` cỡ đốm. `--vivid` độ rực ảnh màu (1 là giữ nguyên).
- Ảnh ít hơn số phách thì quay vòng lại từ đầu.
- `flash`: `--on` mỗi lần sáng bao lâu, `--calm` chỉ nháy đúng phách.
- `flash`: mỗi `--box` bao gọn một vật, lượt đầu nháy theo thứ tự ghi. Toạ độ theo khung đã cắt. Viền không đẹp thì tách trong phần mềm ảnh, lưu PNG cỡ bằng ảnh gốc rồi dùng `--cut`.

## Quy trình

1. Chọn đoạn nhạc có trống hoặc bass rõ. Nhạc êm, không trống: chọn `ring`, `bars`.
2. `--sheet --draft` xem vị trí có che mặt, chữ không. Đọc BPM và giây phách đầu script in ra.
3. Dựng `--out`, **bật tiếng xem**: lệch phách thì ghi `--bpm` và `--first`.
4. Sửa tiếp trong CapCut: `--capcut`, rồi `capkit.py check` và `build --copy` theo `capcut-draft`.

## Trong CapCut sửa được gì

Tắt, đổi độ đậm, thu phóng, dời lớp, chỉnh màu cảnh nền, thêm chữ đều được. Không cắt hay đổi tốc độ riêng nhạc hoặc lớp: hai thứ khớp từng khung. Đổi nhạc thì chạy lại.

## Giới hạn

- Dò phách tốt với nhạc nhịp đều; nhạc rubato, nhịp thay đổi sẽ lệch dần, nên chia đoạn.
- `flash` chỉ nhận ảnh. Vật trùng màu nền thì tự tách không sạch.
- Lớp `.mov` cho CapCut nặng: `ring` có ảnh giữa khoảng 17 MB mỗi giây ở 1080x1920, `color` kín khung còn hơn. Dựng đúng đoạn cần dùng.

## Soát trước khi gửi

- [ ] Nghe bằng tai: hình lên đúng tiếng trống ở đầu, giữa và cuối.
- [ ] Không che mặt, chữ, nút của TikTok.
- [ ] Không chớp trắng toàn khung liên tục; cảnh báo người nhạy sáng nếu chớp nhiều.
- [ ] Nhạc có quyền dùng.

Mẹo, cách làm tay và nguồn ý tưởng: [references/cach-lam.md](references/cach-lam.md).
