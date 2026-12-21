---
name: after-effects-vfx
description: "Kỹ xảo After Effects & tạo nhanh lớp VFX kiểu AE (aekit.py) - lửa (fire), biến hình (morph), logo cát chảy (sand); kèm công thức làm tay trong Adobe After Effects và xuất ProRes 4444 nền trong suốt ghép vào CapCut. Dùng khi hỏi về hiệu ứng lửa, tan biến, biến hình, logo cát chảy, After Effects VFX."
---

# Kỹ xảo After Effects (Lửa, Tan biến, Biến hình, Logo cát chảy)

Tổng hợp công thức dựng 4 kỹ xảo đặc trưng của **Adobe After Effects** (xem chi tiết từng node/ plugin trong `references/ae-recipes.md`) và cung cấp script `scripts/aekit.py` (lửa, biến hình, cát chảy) để tạo nhanh bản nháp `.mp4` hoặc lớp `.mov` ProRes 4444 nền trong suốt ghép thẳng vào CapCut khi chưa cần mở AE.

Liên quan: `vfx-compositing` (kỹ xảo năng lượng/ tu tiên `vfxkit.py`), `motion-design` (12 nguyên lý animation & easing), `video-effects` (hiệu ứng CapCut `fxkit.py`), `capcut-draft` (đưa lớp `.mov` trong suốt vào dự án CapCut).

## 3 hiệu ứng trong `aekit.py`

| Lệnh | Hiệu ứng | Đầu vào | Đầu ra |
|---|---|---|---|
| `fire` | Lửa bùng cuộn từ đáy / quanh chủ thể + tàn lửa bay | 0 ảnh (nền đen/`.mov`) hoặc 1 ảnh/ clip | `.mp4` hoặc `.mov` trong suốt |
| `sand` | Logo cát chảy tụ vào thành hình (hoặc tan thành cát) | 1 logo/ ảnh PNG | `.mp4` hoặc `.mov` trong suốt |
| `morph` | Biến hình mượt kèm xoáy méo & bừng sáng giữa 2 ảnh/ logo | 2 ảnh/ logo | `.mp4` |

Tan biến thành hạt: dùng `vfxkit.py dissolve` của skill `vfx-compositing`.

```bash
python scripts/aekit.py list
python scripts/aekit.py fire canh.jpg --out lua.mp4
python scripts/aekit.py fire --out lua_overlay.mov                 # nền trong suốt ProRes 4444 cho CapCut
python scripts/aekit.py sand logo.png --mode form --out cat.mp4    # cát chảy tụ thành logo
python scripts/aekit.py morph anh1.jpg anh2.jpg --out bienhinh.mp4
python ../vfx-compositing/scripts/vfxkit.py dissolve canh.jpg --dir up --accent "#F5C451" --out tanbien.mp4   # tan biến
```

## Quy trình kết hợp AE & CapCut
1. **Dựng nháp nhanh:** chạy `aekit.py <lệnh> ... --sheet xem.jpg --draft` để chốt nhịp và bố cục.
2. **Dựng bản tinh trong After Effects** (khi cần kiểm soát hạt 3D sâu, motion blur thật): mở công thức tương ứng trong `references/ae-recipes.md`.
3. **Xuất ghép vào CapCut:** xuất **QuickTime → Apple ProRes 4444 (`RGB + Alpha`, Premultiplied - Matted With Color: Black)**; kiểu *Straight* làm CapCut hiện viền sáng, hoặc nền đen tuyệt đối để ghép chế độ *Screen / Add*.
