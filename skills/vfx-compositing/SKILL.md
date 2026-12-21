---
name: vfx-compositing
description: "Bộ 14 kỹ xảo VFX năng lượng, tu tiên và hạt bằng lệnh (vfxkit.py) - kiếm khí (slash), lôi độn (lightning), hào quang (aura), kiếm trận xoắn ốc (vortex), tan biến (dissolve), thủy mực (ink), dải bùa (talisman), vòng đấu thánh (tunnel), uy áp (pressure), vết nứt (rift), cổng 3 tầng (polarportal), phật nộ (lotus), mực hoá chữ (inkglyph), thuỷ cầu (orb). Xuất MP4 hoặc .mov trong suốt cho CapCut."
---

# Kỹ xảo VFX & Ghép lớp năng lượng

Tạo nhanh 14 lớp kỹ xảo năng lượng, tu tiên, hạt tan biến và thủy mực bằng `scripts/vfxkit.py`. Hỗ trợ ba chế độ: **trộn thẳng lên ảnh/ clip** (truyền tệp nguồn), **xuất nền đen `.mp4`** (ghép *Screen* trong CapCut), hoặc **xuất nền trong suốt `.mov` ProRes 4444** (đặt thẳng lên track Overlay của `capcut-draft`).

Liên quan: `video-effects` (hiệu ứng chuyển cảnh CapCut), `capcut-draft` (ghép vào dự án CapCut), `sound-design` (tiếng kiếm, sấm, năng lượng), `color-grading` (kéo tương phản nền tối làm nổi ánh sáng). Chi tiết thông số và cách ghép lớp: `references/vfx-guide.md`.

## 14 hiệu ứng trong `vfxkit.py`

| Lệnh | Hiệu ứng | Nền đen / `.mov` | Trộn lên ảnh/ clip | Tiếng gợi ý |
|---|---|---|---|---|
| `slash` | Kiếm khí / dư ảnh kiếm cong vuốt nhọn + tia lửa | Có | Có (1 ảnh/ clip) | rút kiếm + vung mạnh |
| `lightning` | Lôi độn nâng cao: sét phân nhánh + 2 vầng sáng + đường hầm lam-vàng | Có | Có (1 ảnh/ clip) | sấm nổ + điện rè |
| `aura` | Dị hỏa / hào quang ôm viền + đốm lửa bốc lên | Có | Có (1 ảnh/ clip) | gió rít trầm + lửa |
| `vortex` | Kiếm trận nghiêng 3D + phi kiếm bay xoắn ốc (sin/cos) | Có | Có (1 ảnh/ clip) | kiếm bay xoay + bass |
| `talisman` | Dải bùa phát sáng cầu vồng cuộn chạy, vệt đuôi xoắn ốc | Có | Có (1 ảnh/ clip) | chuông ngân + shimmer |
| `tunnel` | Vòng đấu thánh: ống vòng tròn sáng sâu về tâm + hạt 2 lớp + rung | Có | Có (1 ảnh/ clip) | bass sâu + rung chấn |
| `pressure` | Uy áp: trụ năng lượng chảy + đĩa sóng xung kích dọc & ngang | Có | Có (1 ảnh/ clip) | sóng trầm + gió mạnh |
| `rift` | Vết nứt không gian có chiều sâu vũ trụ trôi lệch (parallax) | Có | Có (1 ảnh/ clip) | xé không gian + impact |
| `polarportal` | Cổng 3 tầng toạ độ cực (nứt ngoài, tinh thể giữa, vũ trụ tâm) | Có | Có (1 ảnh/ clip) | năng lượng tụ + sóng |
| `lotus` | Phật nộ: 4 lớp trận pháp, lửa tâm, 12 hạt xoắn ốc nổ bùng | Có | Có (1 ảnh/ clip) | lửa cuộn + nổ lớn |
| `orb` | Thuỷ cầu / Thái dương 3D: vân cuộn, viền Fresnel sáng, sóng ngang | Có | Có (1 ảnh/ clip) | nước/ lửa tụ + xung kích |
| `inkglyph` | Mực hoá chữ: chữ thư pháp lao về máy quay + vết mực nổ văng | Có (`.mov` bỏ giấy, giữ mực đen) | Có (1 ảnh/ clip) | cọ mực quét + trống |
| `dissolve` | Tan biến thành hạt phát sáng bay theo gió | `.mov` + ảnh: tan ra nền trong suốt | Có (1 ảnh/ clip) | cát/ bụi tan dần |
| `ink` | Thủy mực loang mở cảnh hoặc chuyển cảnh | - | Có (1 hoặc 2 ảnh/ clip) | cọ mực / nước loang |

```bash
python scripts/vfxkit.py list
python scripts/vfxkit.py slash canh.jpg --accent "#00F0FF" --angle -25 --out kiemkhi.mp4
python scripts/vfxkit.py slash --accent "#00F0FF" --out kiemkhi.mov               # .mov nền trong suốt ProRes 4444 cho CapCut
python scripts/vfxkit.py lightning --accent "#B388FF" --out set_nenden.mp4        # .mp4 nền đen ghép Screen
python scripts/vfxkit.py aura canh.jpg --accent "#FF6B1A" --out dihoa.mp4
python scripts/vfxkit.py dissolve canh.jpg --accent "#FFD54A" --dir right --out tanbien.mp4
python scripts/vfxkit.py ink canh1.jpg canh2.jpg --out thuymuc.mp4
python scripts/vfxkit.py vortex canh.jpg --accent "#00FFA6" --blades 8 --out kiemtran.mp4
```

## Quy trình

1. **Xem nhanh trước khi dựng:** chạy `--sheet xem.jpg --draft` để kiểm vị trí tia kiếm, tâm vòng xoáy, hướng tan biến (tránh che mặt nếu cần thấy rõ biểu cảm).
2. **Chọn bảng màu năng lượng nhất quán** (xem `references/vfx-guide.md`): không trộn quá 2 màu phát sáng trong cùng một cảnh.
3. **Ghép vào CapCut (sửa được từng lớp & chỉnh màu cảnh gốc):**
   - **Cách tốt nhất (tự động):** Xuất đuôi **`.mov`** không truyền ảnh nguồn (`vfxkit.py slash --out kiemkhi.mov`) → xuất ProRes 4444 nền trong suốt → đưa vào mục `overlays[]` của `capcut-draft` (`capkit.py build`). Ảnh gốc ở Track 0 giữ nguyên màu để chỉnh màu/ filter trong CapCut; lớp VFX nằm ở Track 1+ kéo vị trí/ phóng to/ tắt bật tự do; chữ là `texts[]` CapCut sửa trực tiếp.
   - **Cách ghép tay (.mp4 nền đen):** Đặt lên lớp phủ (*Overlay*) → *Hoà trộn (Blend)* → **Màn hình (Screen)** hoặc **Làm sáng (Lighten)**.
4. **Đặt tiếng động:** dùng `video-effects/scripts/fxkit.py moc tep.mp4` để tìm đúng giây bùng sáng.

## Giới hạn

- `rift`, `polarportal`, `inkglyph` có phần tối: ghép bằng `.mov`, đừng dùng nền đen + *Screen* (phần tối sẽ mất).
- Không thay thế mô phỏng 3D phức tạp (lửa/ nước có va chạm vật thể thật trong Blender hoặc Trapcode Particular trong After Effects).
- Chớp sáng của `lightning` được khống chế tối đa 2–3 nhịp mỗi đoạn để an toàn cho mắt.
