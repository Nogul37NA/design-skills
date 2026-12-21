---
name: shape-motion-graphics
description: Đồ hoạ chuyển động từ hình cơ bản bằng lệnh (shapekit.py) - chấm tròn tách hàng và xoay vòng, đường điện tâm đồ phát sáng, bóng nảy trên dây, bình đầy phần trăm, chữ/ logo rơi có rung, cột số liệu mọc. Ra .mov nền trong suốt cho CapCut hoặc MP4. Luôn dùng khi cần motion graphics bằng hình khối, loading, đường nhịp tim, thanh phần trăm động, biểu đồ động cho video.
---

# Đồ hoạ chuyển động từ hình cơ bản

`scripts/shapekit.py` vẽ hình bằng code, nên nét ở mọi cỡ và đổi màu theo thương hiệu trong một khoá.

Liên quan: `motion-design` (nguyên lý, logo reveal bằng HTML/ GSAP/ Remotion), `video-effects` (hiệu ứng trên ảnh, clip), `data-infographic` (biểu đồ tĩnh, chọn loại biểu đồ), `capcut-draft` (đặt lớp `.mov` vào `overlays[]`).

## Chọn mẫu

| Cần | Lệnh | Khoá riêng | Dài |
|---|---|---|---|
| Mở màn, chờ, chuyển ý | `dots` | `--count` 2-10 | 5s |
| Sức khoẻ, hồi hộp, cảm xúc | `ecg` | `--count` (cứ 2 là một nhịp) | 3s |
| Độ êm, đàn hồi, vui | `bounce` | `--text` hiện sau khi bóng yên | 4,2s |
| Phần trăm, tiến độ, pin, nước | `fill` | `--to 72 --text` | 4s |
| Công bố chữ, logo | `drop` | `--text` hoặc `--logo logo.png` | 2,2s |
| So sánh 2-6 số | `bars` | `--values "A:42,B:68" --unit "%"` | 3,5s |

```bash
python scripts/shapekit.py list
python scripts/shapekit.py ecg --color "#2FB4FF" --sheet xem.jpg --draft
python scripts/shapekit.py drop --logo logo.png --accent "#FFB020" --out roi.mov     # nền trong suốt
python scripts/shapekit.py bounce --text "Êm như mây" --bg "#FFFFFF" --color "#111111" --out nay.mp4
python scripts/shapekit.py bars --values "Nệm A:42,Nệm B:68" --unit "%" --size 1920x1080 --bg "#101418" --out cot.mp4
```

Khoá chung: `--color` nét và chữ, `--accent` màu nhấn, `--speed`, `--dur` giữ khung cuối lâu hơn, `--blur` (4 cho chuyển động nhanh), `--font`.

## Quy trình

1. Chốt **một ý** hình này phải nói. Không có ý thì không thêm hình động.
2. Lấy màu từ bảng thương hiệu; tối đa hai màu cộng trắng/ đen.
3. `--sheet --draft`, xem khung cuối đọc được chưa.
4. Đè lên cảnh quay thì xuất `.mov`; đứng một mình thì MP4 có `--bg`.
5. Đặt tiếng ở mốc va chạm: `bounce` 0,55 - 1,49 - 2,17 giây; `drop` 0,42 giây; `dots` gom lại 4,6 giây.

Nguyên lý, đường cong, cách làm tay trong CapCut và cách viết thêm mẫu: `references/motion-recipes.md`.

## Giới hạn

- Chữ và số bên trong hình là điểm ảnh, đổi thì chạy lại lệnh. Chữ hay sửa thì đặt bằng chữ CapCut.
- `bars`: trục luôn bắt đầu từ 0, không nhận số âm. Số liệu phải có nguồn.
- `.mov` có màu nhân sẵn alpha, đúng kiểu CapCut đọc. Đưa vào After Effects thì chọn *Premultiplied - Matted With Color: Black*. Soát bằng `--sheet`.

## Soát trước khi gửi

- [ ] Khung cuối đứng yên đủ 1 giây cho người xem đọc.
- [ ] Chữ, số tương phản với cảnh phía sau.
- [ ] Số trên hình trùng số trong kịch bản.
