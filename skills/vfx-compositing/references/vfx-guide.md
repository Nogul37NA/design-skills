# Hướng dẫn thông số & ghép lớp VFX (`vfxkit.py`)

## Bảng màu kỹ xảo tu tiên / năng lượng

| Chủ đề | Màu `--accent` gợi ý | Ghi chú phối nền |
|---|---|---|
| Kiếm khí / Thanh Nguyên / Hàn Lập | `#00FFA6` hoặc `#00F0FF` | Kéo nền tối hơn 20–30%, tông xanh lạnh |
| Dị hỏa / Phượng Hoàng / Đấu Thánh | `#FF6B1A` hoặc `#FFD54A` | Thêm chút tương phản vùng tối để lửa gắt |
| Lôi độn / Thiên Lôi | `#B388FF` hoặc `#7DD3FC` | Chớp trắng lõi + quầng tím/ lam |
| Ma khí / Huyết sát | `#FF1E3C` | Kết hợp `video-effects` lệnh `redeye` |
| Thủy mực cổ phong | `#111111` (mực đen) trên nền sáng | Dùng lệnh `ink` |

## Thông số từng lệnh

- **`slash`** (mặc định 2,0s): `--angle` góc chém (độ, mặc định `-22`), `--cx --cy` tâm đường chém, `--count` số nhát chém (1–3), `--accent`.
- **`lightning`** (mặc định 2,2s): `--bolts` số tia sét (1–3), `--cx --cy` điểm đích, `--accent`.
- **`aura`** (mặc định 3,5s): `--cx --cy` tâm chủ thể, `--power` cường độ hạt/ sóng nhiệt (0.5–2.0), `--accent`.
- **`vortex`** (mặc định 3,2s): `--cx --cy` tâm kiếm trận, `--blades` số thanh kiếm/ cánh sáng xoay quanh (4–12), `--accent`.
- **`dissolve`** (mặc định 3,0s): `--dir right/left/up` hướng hạt bay, `--at` thời điểm bắt đầu tan (0–1), `--accent`.
- **`ink`** (mặc định 2,6s): 1 ảnh (mực loang mở cảnh từ giấy trắng/ tối) hoặc 2 ảnh (mực loang chuyển từ cảnh A sang cảnh B), `--cx --cy` điểm giọt mực rơi.
- **`talisman`** (3,0s): `--cx --cy --accent` (dải bùa cầu vồng + quỹ đạo xoắn ốc).
- **`tunnel`** (3,2s): `--rings` số vòng (4-12), `--cx --cy --accent` (ống vòng đấu thánh + hạt 2 lớp + rung camera).
- **`pressure`** (3,0s): `--cx --cy --accent` (trụ năng lượng chảy + đĩa sóng xung kích dọc & ngang).
- **`rift`** (3,0s): `--angle` góc nghiêng vết nứt, `--accent` (vết nứt có chiều sâu vũ trụ trôi lệch).
- **`polarportal`** (3,2s): `--cx --cy --accent --accent2` (cổng 3 tầng toạ độ cực + sóng xung kích).
- **`lotus`** (3,4s): `--cx --cy --accent --accent2` (4 lớp trận pháp + lửa tâm + 12 hạt xoắn ốc nổ bùng).
- **`inkglyph`** (2,6s): `--text "KIẾM QUYẾT"`, `--bg` màu giấy khi không có ảnh nguồn.
- **`orb`** (3,2s): `--cx --cy --r` bán kính khối cầu (0,15-0,35), `--accent` (khối cầu 3D viền Fresnel + sóng ngang).

## Mẹo ghép nền đen vào CapCut
1. Chạy lệnh **không truyền ảnh nguồn** (áp dụng cho `slash`, `lightning`, `aura`, `vortex`) để xuất MP4 nền đen tuyền.
2. Trong CapCut: kéo clip VFX lên track *Overlay* → chọn *Blend (Hoà trộn)* → **Screen (Màn hình)** → kéo vị trí, xoay góc hoặc đặt keyframe bám theo đường vung tay.
3. Đặt thêm hiệu ứng *Shake (Rung)* ngắn 0,15s ở clip nền ngay khung hình kiếm khí/ tia sét đạt đỉnh sáng.
