# Công thức dựng tay trong Adobe After Effects

Bốn công thức cốt lõi cho kỹ xảo lửa, tan biến, biến hình và logo cát chảy trong After Effects (kèm chuẩn xuất đưa sang CapCut).

## 1. Hiệu ứng Lửa (Fire — Procedural, không cần stock)
1. Tạo Solid đen → áp **Fractal Noise** (`Fractal Type: Dynamic Twist`, `Contrast: 160`, `Brightness: -30`), đặt biểu thức `time * 180` vào *Evolution* và kéo *Offset Turbulence* chạy dọc lên trên (`[width/2, height - time*420]`).
2. Dùng mặt nạ (Mask) hình ngọn lửa hoặc bo quanh chủ thể, tăng *Mask Feather* `40-80px`.
3. Thêm **Turbulent Displace** (`Amount: 45`, `Size: 35`, *Evolution* theo `time * 240`) để ngọn lửa uốn lượn hữu cơ.
4. Tô màu lửa bằng **Colorama** (Preset *Fire*: đen → đỏ thẫm → cam → vàng → trắng lõi) hoặc **CC Toner / Tritone** + **Glow**.
5. Đặt chế độ hoà trộn lớp lửa là **Screen** hoặc **Add** lên cảnh gốc; thêm lớp **CC Particle World** (hạt nhỏ cam-vàng, trọng lực âm `-0.3`) làm tàn lửa bay.

## 2. Hiệu ứng Tan biến (Particle Dissolve)
1. Nhân đôi lớp chủ thể đã tách nền (Roto Brush / PNG alpha):
   - **Lớp gốc:** áp **Linear Wipe** (hoặc **Gradient Wipe** dùng bản đồ Fractal Noise) để chủ thể biến mất dần từ mép theo hướng gió.
   - **Lớp hạt:** tạo Solid mới → **CC Particle World** (hoặc Trapcode Particular) → đặt nguồn phát bám theo mép quét của Wipe, `Velocity: 0.4`, `Gravity: -0.05`, màu hạt lấy từ tông màu chủ thể hoặc vàng phát sáng, bật *Motion Blur*.
2. Thêm **Directional Blur** nhẹ ngay vùng mép chuyển tiếp để hạt tách ra mượt khỏi thân.

## 3. Hiệu ứng Biến hình (Morph giữa 2 hình/ logo)
- **Với vector / logo (Shape Layer):** Chuyển cả 2 hình thành Shape Path → copy keyframe *Path* của hình B dán vào timeline của hình A (cách nhau `0.4-0.7s`) → chỉnh *Graph Editor* dạng chữ S gắt (vào nhanh, ra chậm) → bật **Motion Blur** và thêm **Turbulent Displace** nhỏ ở đỉnh giữa để che vết chuyển.
- **Với ảnh thật / chân dung:** Đặt 2 ảnh nối tiếp nhau → dùng **Reshape** (vẽ mask biên tương ứng) hoặc **Mesh Warp** kéo đường nét ảnh A khớp sang ảnh B trong `0.5s`, kết hợp **Cross Dissolve** và **Optics Compensation / Glow** ở giữa điểm chuyển.

## 4. Logo Cát chảy (Sand Flow Reveal)
1. Đặt logo PNG tách nền vào Pre-comp → áp **Card Dance** hoặc **CC Pixel Polly / CC Particle World** với lực gió ngang (*Turbulent Field* + *Wind X*) để logo vỡ thành hàng nghìn hạt cát nhỏ bay đi trong `2.0s`.
2. **Đảo ngược thời gian (`Ctrl+Alt+R` — Time-Reverse Layer)** để hạt cát từ ngoài khung chảy ngược vào và tụ khít thành logo sắc nét.
3. Ngay khoảnh khắc logo tụ xong, chớp nhẹ **Light Sweep (CC Light Sweep)** quét qua mặt logo + tiếng *shimmer*.

## 5. Chuẩn xuất từ AE đưa sang CapCut
- **Render Queue → Output Module:** Format `QuickTime`, Video Codec `Apple ProRes 4444`, Channels `RGB + Alpha`, Color `Premultiplied (Matted)`, *Matted With Color* màu đen. CapCut 10 đọc `.mov` theo màu nhân sẵn alpha (đo trong CapCut thật 20/12/2026): xuất *Straight* thì mép mờ, vệt nhoè bị viền sáng.
- Kéo tệp `.mov` thẳng vào track Overlay của CapCut (hoặc khai báo trong `overlays[]` của `capcut-draft`): nền trong suốt, không viền. `capkit.py check` cảnh báo nếu tệp còn là màu thẳng.
