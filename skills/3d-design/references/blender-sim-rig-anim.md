# Blender: Mô phỏng vải, Rigging cơ bản & Animation nảy bóng

Ghi chú kỹ thuật thực chiến trong Blender (>= 4.2) cho ba mảng cơ bản của hoạt hình 3D: **Cloth Simulation (vải)**, **Rigging (gắn xương)** và **Animation nguyên lý nảy bóng**.

## 1. Mô phỏng vải (Cloth Simulation)
1. **Chuẩn bị lưới (Topology):** Lưới vải phải chia đều bằng ô vuông (*Subdivide* 20–40 lần với cờ/ khăn/ váy), **Apply Scale (`Ctrl+A → Scale`)** trước khi bật Physics.
2. **Bật Cloth & Pin Group:**
   - Chọn các đỉnh cố định (cạp váy, mép treo cờ, vai áo) → tạo *Vertex Group* tên `Pin` → gán trong *Cloth → Shape → Pin Group*.
   - Chọn preset chất liệu (*Silk* nhẹ bay, *Cotton* rủ vừa, *Denim* cứng), bật **Object Collisions** và **Self Collisions** (tăng `Quality Steps` lên `8-12` nếu vải hay xuyên qua nhau).
3. **Vật va chạm (Collision):** Bật modifier *Collision* cho nhân vật/ cột cờ, giảm *Thickness Outer* xuống `0.005–0.01 m` để vải ôm sát mà không bị hở khoảng trắng.
4. **Làm mượt & Bake:** Đặt **Subdivision Surface** và **Solidify** (dày 1–3 mm) **phía sau** Cloth trong danh sách Modifier; luôn **Bake All Dynamics** trước khi render để tránh nhảy khung hình.

## 2. Rigging cơ bản (Gắn xương & điều khiển)
1. **Tạo bộ xương (Armature):** Đặt xương đúng khớp giải phẫu ở chế độ *Front/Side Orthographic*, đặt tên đối xứng kết thúc bằng `.L` / `.R` để dùng được *Symmetrize*.
2. **Gắn lưới (Skinning):** Chọn Mesh trước → giữ Shift chọn Armature → `Ctrl+P` → **With Automatic Weights**.
3. **Sửa lỗi kéo méo (Weight Paint):** Chuyển sang *Weight Paint* kiểm từng khớp khi xoay ở *Pose Mode*; dùng *Normalize All* để tổng trọng số tại mỗi đỉnh luôn bằng `1.0`.
4. **Ràng buộc IK (Inverse Kinematics):** Ở *Pose Mode*, tách xương điều khiển (IK target không nối cha trực tiếp vào chuỗi chân/ tay), thêm Bone Constraint **IK** với `Chain Length = 2` (đùi–cẳng chân hoặc cánh tay–cẳng tay) và gắn xương *Pole Target* để kiểm soát hướng gập đầu gối/ khuỷu tay.

## 3. Animation nảy bóng (Squash & Stretch + Graph Editor)
Bài tập nền tảng cho mọi chuyển động 3D (timing, spacing, arcs, trọng lượng):
1. **Đặt keyframe gốc (Pose-to-Pose):** Khung 1 (đỉnh trên) → Khung 12 (chạm sàn `Z = R`) → Khung 22 (nảy lên thấp hơn 65%) → lặp giảm dần biên độ và khoảng cách khung theo trọng lực.
2. **Sửa đường cong rơi trong Graph Editor (`Location Z`):**
   - Tại **đỉnh trên**: tiếp tuyến phẳng (*Auto Clamped*) để bóng chậm lại lơ lửng tự nhiên (*slow-in / slow-out*).
   - Tại **điểm chạm sàn**: đổi tay cầm thành **Vector / Free (`V → Free`)** tạo góc nhọn hình chữ **V ngược** — bóng đập xuống với vận tốc lớn nhất rồi bật lên ngay, không bị "lờ đờ" ở đáy.
3. **Co giãn (Squash & Stretch) bảo toàn thể tích:**
   - Trước khi chạm 1 frame: kéo dài nhẹ theo hướng rơi (`Scale Z = 1.18`, `X = Y = 0.92`).
   - Đúng frame chạm sàn: ép dẹt (`Scale Z = 0.72`, `X = Y = 1.18`), nhớ đặt gốc toạ độ (*Origin*) hoặc xương gốc ở **đáy quả bóng** để bóng dính sàn không bị lún/ bay lên.
   - Sau khi nảy lên 2 frame: trả về `1.0, 1.0, 1.0`.
