---
name: hand-drawn-video
description: "Nét vẽ tay và chữ viết tay chạy trên clip, ảnh: khoanh tròn, gạch chân, mũi tên, tia, bút nhấn, dấu tick, X, tim, sao; ghi chú viết tay tiếng Việt; chữ ký do vệt sáng viết ra; viền phác quanh người trong ảnh. Ra MP4 hoặc lớp trong suốt cho CapCut. Dùng khi cần: doodle, vẽ lên video, khoanh vùng, mũi tên chỉ, chữ viết tay, chữ ký phát sáng, scribble."
---

# Nét vẽ tay trên video

Nét được vẽ dần như có người cầm bút, sau đó rung nhẹ cho sống. Mỗi nét là một lớp trong suốt riêng.

## Chọn kiểu

| Cờ | Dùng để | Ghi |
|---|---|---|
| `--mark` | khoanh, gạch, chỉ mũi tên vào chi tiết | `"hình \| toạ độ \| giây \| tuỳ chọn"` |
| `--note` | lời ghi chú viết tay cạnh mũi tên | `"chữ \| x,y \| giây \| tuỳ chọn"` |
| `--sign` | tên người, tên quán: vệt sáng xanh lao từ dưới lên, viết từng nét, vút ra ngoài lượn vòng rồi viết tiếp, để lại chữ trắng | `"tên \| x,y \| giây \| tuỳ chọn"` |
| `--trace` | viền phác hai lượt quanh người | PNG tách nền cùng cỡ ảnh |

Hình: `khoanh, gach, gach2, song, nhan, khung, cheo, tick, sao, tim, tia, to, muiten`. Xem giải thích: `penkit.py list`.
Vật đang di chuyển: `motion-tracking-video`. Chữ in chuyển động: `kinetic-text-video`. Viền sáng quanh người trong clip: `subject-text-video`.

## Chạy

Cần `ffmpeg`, `pip install numpy pillow opencv-python`. Chữ viết tay cần thêm skill `video-effects` cạnh skill này.

```bash
K=skills/hand-drawn-video/scripts/penkit.py
python $K clip.mp4 --mark "khoanh | 0.64,0.43,0.34,0.19 | 0.5 | mau=#FF3B30" \
  --mark "muiten | 0.25,0.2,0.47,0.37 | 1.2" --note "Nhìn chỗ này | 0.36,0.16 | 1.6" --sheet xem.jpg --draft
python $K clip.mp4 --music nhac.mp3 --mark "tim | 0.5,0.3,0.2,0.1 | p5 | but=neon mau=#FF5CA8 den=6" --out tim.mp4
python $K nen.mp4 --sign "Phượng Nguyễn | 0.5,0.5 | 0.4" --dur 6 --capcut du-an
python $K nguoi.jpg --trace nguoi-tach.png --pen phan --out vien.mp4
```

- Toạ độ 0-1 theo khung hình. Hình thường: tâm x,y rồi rộng, cao. `muiten`: điểm đầu rồi điểm đích.
- Giây: số, hoặc `p5` là phách thứ 5 của `--music`.
- Tuỳ chọn: `mau=` màu, `but=` `long` / `phan` / `neon` / `nhan`, `net=` độ dày, `ve=` số giây vẽ, `den=` tan ở giây, `co=` cỡ chữ.
- Chung: `--pen --color --width`, `--boil 0` để nét đứng yên.

- `--sign`: đẹp nhất trên nền đen hoặc tối, tên 1-3 chữ hoặc chữ cái đầu với `co=0.3`. Quầng sáng mặc định xanh lam `#0A14FF`, đổi bằng `mau=`; `ve=3` để viết đúng 3 giây.

## Quy trình

1. Xem khung hình tại giây cần vẽ, đọc toạ độ vật. Vật phải gần như đứng yên trong lúc nét còn trên hình.
2. Mỗi lúc một ý: khoanh, rồi mũi tên, rồi chữ, cách nhau 0,3-0,8 giây theo lời nói.
3. `--sheet --draft` soát vị trí và chính tả, rồi `--out`.
4. Sửa tiếp trong CapCut: `--capcut`, rồi `capkit.py check` và `build --copy` theo `capcut-draft`.

## Trong CapCut sửa được gì

Dời, thu phóng, xoay, đổi giờ, tắt từng nét. Chữ viết tay là hình, không gõ lại được: đổi chữ thì chạy lại. Thêm tiếng bút sột soạt đúng lúc vẽ.

## Giới hạn

- Nét không bám theo vật di chuyển.
- Font viết tay có sẵn trên Windows thiếu nhiều chữ Việt, script tự vẽ thêm móc và dấu thanh; luôn soi lại chữ. Font đủ dấu thì ghi `--font`.
- `--trace` chỉ nhận ảnh.
- Bút nhấn `nhan` đẹp trên nền sáng, nền tối sẽ đục.

## Soát trước khi gửi

- [ ] Chính tả và dấu đúng khi soi cỡ 100%.
- [ ] Khoanh, mũi tên trúng vật từ đầu tới lúc nét tan.
- [ ] Không quá 3 nét cùng lúc, tối đa hai màu.
- [ ] Không che mặt, giá, nút của TikTok.
- [ ] Chữ ký: không giả chữ ký thật của người khác.

Mẹo, cách làm tay và nguồn ý tưởng: [references/cach-lam.md](references/cach-lam.md).
