---
name: freeze-frame-video
description: "Dừng hình trong clip: đứng khung rồi cắt người thành nhãn dán, đổi nền, hiện tên giới thiệu nhân vật; chụp khoảnh khắc thành ảnh viền trắng rồi ghép tường ảnh; phân thân đứng lại từng chỗ; tàn ảnh bám theo người. Ra MP4 hoặc lớp cho CapCut. Dùng khi cần: freeze frame, giới thiệu nhân vật, dừng hình hiện tên, phân thân, clone, tàn ảnh, polaroid."
---

# Dừng hình, phân thân, tàn ảnh

`scripts/freezekit.py` nhận một clip, tự tách người, xuất MP4 hoặc từng lớp cho CapCut.

## Chọn kiểu

| Kiểu | Trông như | Hợp với | Yêu cầu quay |
|---|---|---|---|
| `intro` | đang chạy thì đứng hình, người bật thành nhãn dán, nền đổi, tên và vai quét ra, rồi clip chạy tiếp | đội nhóm, đầu bếp, nhân vật vlog, hài | thấy rõ người lúc dừng |
| `snap` | chớp sáng, khung vừa chụp thành ảnh viền trắng bay lên góc, cuối video ghép tường ảnh | du lịch, sự kiện, đám cưới | clip nào cũng được, không cần tách người |
| `clones` | người đi tới đâu để lại một bản đứng yên ở đó | nhảy, thể thao, thay đồ | máy cố định, người đổi chỗ |
| `trail` | các bản trễ nhịp bám sau người, nhuộm màu hoặc giữ màu thật | nhảy, võ, chạy bộ | người chuyển động nhanh |

Nền của `intro` (`--look`): `sticker` nền phẳng có chấm, `tia` tia truyện tranh, `toi` cảnh cũ mờ tối, `bao` giấy báo đen trắng. Ghi nhiều kiểu cách nhau bằng dấu phẩy để mỗi người một nền.

Người trượt vào chỗ nối cảnh theo nhạc: `beat-sync-editing`. Chữ sau lưng, viền sáng chạy quanh người: `subject-text-video`. Ảnh tĩnh: `photo-memory-video`.

## Chạy

Cần `ffmpeg`, `pip install numpy pillow opencv-python rembg onnxruntime`, skill `subject-text-video` và `capcut-draft` cạnh skill này.

```bash
K=skills/freeze-frame-video/scripts/freezekit.py
python $K intro clip.mp4 --stop "1.5 | Minh Anh | Đầu bếp" --stop "4 | Tuấn | Phụ bếp" --look tia,bao --colors "#FF4D2E,#FFC93C" --sheet xem.jpg --draft
python $K intro clip.mp4 --music nhac.mp3 --stop "p5 | Minh Anh" --beats 4 --out gioi-thieu.mp4
python $K snap clip.mp4 --stop "1 | Hội An" --stop "2.5 | Đà Nẵng" --stop "4 | Huế" --wall 2 --out anh-roi.mp4
python $K clones clip.mp4 --stop 1 --stop 2.4 --stop 3.8 --fixed --capcut du-an --name "Phân thân"
python $K trail clip.mp4 --copies 4 --lag 0.2 --colors "#FF2D6F,#22D3EE" --from 1 --span 3 --out tan-anh.mp4
```

- Giây trong `--stop` tính theo clip gốc. `p5` là phách thứ 5 của `--music`, tính trên video thành phẩm.
- `intro`: `--hold` số giây đứng (1,8) hoặc `--beats` số phách; `--zoom`, `--outline`, `--y`, `--big`.
- `snap`: `--strip duoi` nếu ảnh che mặt ở phía trên; `--wall 0` là không ghép tường.
- `clones`: `--look that | mo | bong`; `--gone` mấy giây cuối các bản lần lượt tan.
- Tách nhầm: `--box x0,y0,x1,y1` chỉ lấy người trong vùng; `--fixed` bỏ vật đứng yên bị nhận là người (chỉ khi máy cố định và người luôn di chuyển); phông xanh thì `--key "#00FF00"`.

## Quy trình

1. Xem clip, chọn khung người đẹp nhất: mắt mở, tay chân tách khỏi thân, không nhoè.
2. `--sheet --draft --at` đúng mốc dừng để soi đường cắt và chỗ đặt tên. Mép xấu thì dời mốc vài khung.
3. Dựng `--out`. `clones` và `trail` tách từng khung, chừng nửa giây mỗi khung ở lần đầu.
4. Sửa tiếp trong CapCut: `--capcut`, rồi `capkit.py check` và `build --copy` theo `capcut-draft`.
5. Thêm tiếng máy ảnh hoặc impact đúng khung chớp trắng.

## Trong CapCut sửa được gì

- `intro`: clip gốc cắt sẵn từng đoạn còn nguyên tiếng, khung đứng là ảnh, nền, người, thẻ tên và chớp là các lớp riêng. Tên, vai gõ lại được; tên dài hơn hẳn thì chạy lại để thẻ vừa chữ.
- `snap`: mỗi tấm ảnh một lớp, dời giờ được.
- `clones`, `trail`: tắt từng bản, đổi độ mờ. Không cắt hay đổi tốc độ clip nền vì phần che đã khớp từng khung.

## Giới hạn

- Clip khi dừng im tiếng gốc: nên có nhạc hoặc tiếng động nền.
- Tay chân nhoè lúc chạy nhanh sẽ cắt không gọn.
- `clones` không có bóng đổ của các bản. Máy quay cầm tay sẽ lệch, script có cảnh báo.
- Người đứng yên thì `trail` không thấy gì.
- `--capcut` chỉ nhận clip cắt giữa khung (`--focus 0.5`).

## Soát trước khi gửi

- [ ] Đường cắt không mất tai, tay, tóc; không dính vật phía sau.
- [ ] Tên đúng chính tả, đọc kịp (ít nhất 1 giây), không che mặt.
- [ ] Mốc dừng trúng phách, có tiếng đi kèm.
- [ ] Sau khi dừng, clip chạy tiếp không nhảy khung.
- [ ] Người được nêu tên đã đồng ý lên hình.

Cách làm tay và nguồn ý tưởng: [references/cach-lam.md](references/cach-lam.md).
