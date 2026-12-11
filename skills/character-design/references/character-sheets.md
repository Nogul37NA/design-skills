# Hồ sơ nhân vật và chuẩn bị chuyển động 2D

Hồ sơ nhân vật (character sheet, model sheet) là **hợp đồng hình ảnh**: ai cầm nó cũng vẽ ra đúng nhân vật. Nó quan trọng hơn bất kỳ bức minh hoạ đẹp nào.

## 1. Bảng xoay (turnaround)

- Tối thiểu 4 góc: **trước, 3/4, nghiêng, sau**. Nhân vật bất đối xứng (tóc rẽ ngôi, khăn một bên, túi đeo chéo) cần thêm 3/4 sau hoặc nghiêng phía kia.
- Cùng dáng trung tính (tay hơi tách thân, chân hơi dang), cùng cỡ, đặt trên **cùng đường nền**.
- Kẻ **vạch ngang** xuyên qua mọi góc: đỉnh đầu, mắt, cằm, vai, eo, gối, bàn chân. Mỗi vạch chia đầu ghi số (1, 2, 3...).
- Ghi chú bên cạnh: số đầu, mắt nằm ở đâu trên mặt, tai cao bao nhiêu, nón che tới đâu.
- Mắt ở góc 3/4: mắt xa thu hẹp lại, dời về phía mũi; ở góc nghiêng chỉ thấy một mắt; ở sau không thấy mặt nhưng thấy đuôi, gáy, mặt sau nón.
- Cách kiểm: lật ngang bảng, đặt nửa trong suốt chồng lên nhau, hoặc dựng nhanh 3D (khối cơ bản) rồi xoay.

## 2. Bảng biểu cảm

- Cùng góc (trước hoặc 3/4), cùng cỡ đầu, xếp lưới, ghi tên dưới mỗi ô.
- Bộ cơ bản 6-9: bình thường, vui, cười to, ngạc nhiên, buồn, giận, nháy mắt, buồn ngủ, yêu thích.
- Biến thể theo nơi dùng: sticker (xin chào, cảm ơn, xin lỗi, ok, chờ, ngại, khóc to), game (đau, chiến thắng, thua), dịch vụ khách hàng (lắng nghe, xin lỗi, chúc mừng).
- Mỗi biểu cảm ghi rõ **lông mày - mắt - miệng** đổi thế nào, để người làm động ghép đúng.

## 3. Bảng dáng (pose)

- 6-12 dáng theo tình huống thật: đứng chờ, vẫy chào, giơ hai tay mừng, chỉ hướng, chạy, ngồi, cầm sản phẩm, cúi chào, suy nghĩ.
- Mỗi dáng có **đường hành động**; vai và hông nghiêng ngược nhau (contrapposto) cho dáng đứng tự nhiên.
- Kiểm bóng đen từng dáng: đọc được hành động không.
- Ghi những dáng **không làm được** do tỉ lệ (tay chibi không chạm đỉnh đầu) để biên kịch, người làm nội dung biết.

## 4. Bảng màu nhân vật

- Ô màu + tên + HEX (+ RGB cho video, CMYK/ Pantone cho in, mã chỉ cho thêu).
- Mũi tên chỉ màu vào bộ phận; ghi màu bóng (đổ bóng) và màu sáng nếu phong cách có tô khối.
- Biến thể ánh sáng nếu dùng trong truyện/ game: ban ngày, ban đêm, dưới đèn ấm.

## 5. So chiều cao cả dàn (line-up)

- Các nhân vật đứng cạnh nhau trên cùng đường nền, cùng tỉ lệ, kẻ vạch chiều cao.
- Kiểm: khác nhau về chiều cao, hình khối chính, màu chủ đạo; bóng đen không trùng.

## 6. Quy chuẩn mascot (được/ không được)

Đặt cuối hồ sơ, dạng ô có dấu ✓ / ✗:

- ✗ kéo giãn, bóp méo tỉ lệ; ✗ đổi màu thân, bỏ chi tiết đặc trưng; ✗ thêm viền/ bóng đổ/ hiệu ứng ngoài quy chuẩn; ✗ đặt trên nền làm mất tương phản; ✗ dáng/ biểu cảm trái tính cách (mascot thân thiện không làm mặt khinh bỉ); ✗ đặt cạnh nội dung nhạy cảm (rượu, chính trị, bạo lực).
- ✓ khoảng trống quanh nhân vật, cỡ nhỏ nhất (px/ mm), nền khuyên dùng, cách đặt với logo.
- Ai được vẽ biến thể mới và quy trình duyệt.

## 7. Chuẩn bị chuyển động 2D

### Tách lớp
- Mỗi bộ phận chuyển động một lớp/ nhóm, **đặt tên rõ**: `head`, `eye_L`, `eye_R`, `brow_L`, `mouth`, `ear_L`, `body`, `arm_L_upper`, `hand_L`, `leg_L`, `tail`, `hat`.
- Trái/ phải theo **nhân vật** (tay trái nhân vật nằm bên phải người xem ở mặt trước) - ghi quy ước ngay đầu tệp.
- Vẽ **phần khuất** dưới chỗ nối: đầu vai vẽ tròn đủ dưới thân, để khi xoay tay không hở lỗ.
- Thứ tự lớp: tay xa - chân xa - thân - chân gần - đầu - tay gần.

### Điểm xoay (pivot)
- Mỗi bộ phận có điểm xoay tại khớp: vai, khuỷu, cổ tay, hông, gối, cổ, gốc tai, gốc đuôi.
- Script `charkit.py parts` ghi pivot vào `data-pivot` của từng nhóm SVG và `pivots.json`.

### Mắt và khẩu hình
- Mắt: mở, nửa nhắm, nhắm (để chớp), cộng các mắt theo biểu cảm.
- Khẩu hình nói tối thiểu 6 hình: **khép (M B P)**, **hé (răng: S T D...)**, **A**, **E/ I**, **O/ U**, **nghỉ**. Tiếng Việt: thanh điệu không đổi khẩu hình; nguyên âm rõ (a, o, ô, u) cần miệng mở/ tròn rõ.
- Chớp mắt 2-5 giây một lần, ngẫu nhiên; đây là chuyển động "sống" rẻ nhất.

### Công cụ
| Công cụ | Hợp cho |
|---|---|
| After Effects (+ Duik/ RubberHose) | video quảng cáo, mạng xã hội |
| Rive | app, web, game nhẹ - tương tác, máy trạng thái |
| Spine / DragonBones | game 2D, khung xương + lưới biến dạng |
| Live2D | nhân vật kiểu anime, VTuber - cần vẽ tách rất chi tiết |
| Lottie (từ AE) | icon/ mascot động trong app, web |
| Sprite sheet (khung từng hình) | pixel art, game cổ điển - xem `pixel-art-design` |

- Chuyển động theo tính cách: nhân vật năng động nảy, nhanh, vượt quá đích (overshoot); nhân vật điềm đạm chậm, ít nảy. Nguyên lý ở `motion-design`.

## 8. Bàn giao hồ sơ

- `sheet.svg/ pdf`: bảng xoay + biểu cảm + dáng + màu + quy chuẩn (+ hồ sơ tính cách 1 trang).
- `parts.svg` có lớp, `pivots.json`; PNG nền trong cho từng biểu cảm/ dáng ở 2 cỡ (1000 px, 512 px).
- Tệp nguồn (AI/ Figma/ SVG), phông chữ tên nhân vật nếu có.
- Ghi quyền: ai sở hữu nhân vật, được dùng cho gì, có được tạo biến thể không.
