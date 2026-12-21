# Công thức dựng tay trong CapCut (bổ sung cho `fxkit.py`)

Tổng hợp các kỹ thuật cần công cụ dựng trực tiếp trong **CapCut / JianYing** (hoặc After Effects / Blender) vì phụ thuộc tách người động, tracking vật thể, hoặc kho hiệu ứng sẵn có.

## 1. Motion Tracking chữ & vật thể (Tracking chữ / 3D XYZ)
- **Tracking chữ bám vật thể:** Đặt lớp chữ → chọn *Theo dõi (Tracking)* → khoanh khung vào điểm có độ tương phản cao (đỉnh đầu, logo áo, tay cầm) → bật *Tỉ lệ* nếu vật thể tiến lại gần/ xa ra.
- **Tracking tốc độ ánh sáng:** Cắt ngắn 0,2-0,4s mỗi mốc bám, thêm hiệu ứng *Mờ chuyển động (Motion Blur)* 40-60% + đồ thị tốc độ vào nhanh ra chậm.
- **Trục 3D XYZ (CapCut PC / JianYing Pro):** Dùng keyframe xoay trục X/Y/Z hoặc hiệu ứng *3D Zoom Pro* trên ảnh tách lớp (nền mờ + chủ thể trước + chữ ở giữa) để tạo cảm giác camera lượn quanh vật thể.

## 2. Mặt nạ đổi màu, Chỉ màu & Chỉnh nét HD
- **Mặt nạ đổi màu:** Nhân đôi clip gốc đưa lên lớp phủ → *Hiệu chỉnh (Adjust)* đổi HSL (hoặc đổi tông màu) → dùng *Mặt nạ tách/ tròn* kéo làm mờ viền (*Feather*) 15-30% → đặt 2 keyframe trượt mặt nạ qua khung hình.
- **Chỉ màu (Selective Color):** Trong *HSL*, kéo độ bão hoà (*Saturation*) tất cả màu về `-100`, chỉ giữ lại 1-2 kênh màu chủ đạo (đỏ, vàng hoặc xanh ngọc) ở `+20` đến `+40`.
- **Chỉnh nét video HD:** *Độ sắc nét (Sharpen)* `+25` đến `+45`, *Độ tương phản* `+8`, *Bóng* `-5`, tránh đẩy Sharpen quá `+60` gây viền gai.
- **Làm mờ mặt tự động:** Nhân đôi clip → thêm hiệu ứng *Mờ (Blur)* → dùng *Mặt nạ tròn* khoanh mặt + bật *Tracking* bám theo khuôn mặt.

## 3. Bắn đạn xuyên khung hình & Nhân vật đẩy giao diện
- **Bắn đạn / vật thể xuyên khung:** Tách nền khung hình đích thành 2 lớp (trước & sau) → cho vật thể/ đạn bay ngang giữa hai lớp bằng keyframe vị trí + *Motion Blur* → đúng thời điểm chạm mép khung, thêm lớp *Kính vỡ / Tia lửa* (chế độ hoà trộn *Screen / Lighten*) + rung camera 3-4 khung hình.
- **Nhân vật đẩy hiệu ứng giao diện:** Tách nền nhân vật đưa lên lớp trên cùng → căn tay nhân vật chạm vào cạnh thẻ UI/ khung video → đặt đồng bộ keyframe trượt vị trí X của thẻ UI khớp với nhịp đẩy tay.

## 4. Bố cục video hướng dẫn 2 tầng & 3 tầng (9:16)
- **Kiểu 2 tầng gọn (viral tutorial):** Trên 45% đặt clip kết quả 16:9, dưới 50% đặt quay màn hình timeline CapCut, ngăn giữa bằng dải đen mảnh chạy phụ đề trắng chữ không chân in nghiêng gọn 1 dòng + sticker bàn tay chỉ thao tác.
- **Kiểu 3 tầng có nhận diện:** Trên 30% kết quả → dải đen phụ đề → giữa 45% quay màn hình timeline → dưới 25% banner thương hiệu/ avatar cố định.
- **Nhịp cắt:** Bỏ chào hỏi dài dòng, giây 0-3 vào thẳng bước đầu tiên; tắt tiếng gốc của video minh hoạ, dẫn bằng giọng đọc rõ ràng.

## 5. VFX Tu tiên / Hoạt hình 3D (CapCut + Blender / AE)
- **Kiếm khí / Dư ảnh kiếm / Dị hỏa / Lôi độn:** Dùng clip hiệu ứng nền đen (*stock VFX*) đặt ở lớp phủ với chế độ hoà trộn **Screen** hoặc **Add (Linear Dodge)** → dùng keyframe vị trí/ xoay bám theo đường vung kiếm → thêm *Glow* và *Camera Shake* đúng khung va chạm.
- **Hiệu ứng tan biến / Cát chảy (After Effects / Blender):** Cần hệ hạt (Particle / Simulation); sau khi xuất MP4 nền đen hoặc ProRes 4444 nền trong suốt thì đưa vào CapCut ghép cùng nhạc và chuyển cảnh `portal` / `slice` của `fxkit.py`.
