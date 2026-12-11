# Nền tảng 3D cho người làm thiết kế

## Đơn vị, trục, tỉ lệ
- **Mét, 1:1.** Blender/ glTF dùng mét; in 3D quen mm; FBX/ OBJ hay lẫn cm/ mm -> nhập vào thấy to gấp 100 hoặc 1.000 lần.
- **Trục lên**: Blender Z lên; glTF, three.js, Unity Y lên (bộ xuất tự đổi). OBJ xuất từ Blender mặc định Y lên.
- **Gốc (origin)** ở tâm đáy vật: đặt lên sàn, xoay, đặt AR đều đúng.
- Kích thước tham chiếu: lon 330 ml Ø 66 × 115 mm; chai nước 500 ml Ø 65 × 210 mm; cốc cà phê Ø 80-90 × 95 mm; hộp trà 100 g Ø 80-90 × 120-140 mm; điện thoại 72 × 150 × 8 mm; tờ A4 210 × 297 mm. Ưu tiên số đo người dùng đưa.

## Mô hình hoá
| Cách | Dùng cho | Ghi chú |
|---|---|---|
| Khối cơ bản + bo cạnh | hộp, khối, nắp, đế | bevel 1-3 mm, 3-4 đoạn |
| Xoay mặt cắt (lathe/ screw) | chai, lọ, cốc, lon, bát | vẽ nửa mặt cắt có độ dày thành |
| Đùn (extrude) từ hình 2D | logo 3D, chữ, biển hiệu | SVG -> curve -> extrude + bevel |
| Subdivision (lưới lồng) | vật cong mềm, đồ nhựa đúc | lưới tứ giác (quad), giữ cạnh bằng vòng cạnh phụ |
| Điêu khắc (sculpt) | nhân vật, hữu cơ | nặng; cần retopology cho web |
| CAD (NURBS/ khối đặc) | sản phẩm kỹ thuật, in 3D | xuất STEP/ STL; chuyển sang lưới khi render |
- **Lưới sạch**: tứ giác, phân bố đều, không mặt trùng, pháp tuyến hướng ra ngoài (Recalculate Outside), không đỉnh trùng.
- **Độ dày thật**: thành lon 0,1 mm có thể làm phẳng; thành cốc gốm 3-5 mm phải có - viền miệng bắt sáng.
- **Làm mịn**: shade smooth + giữ cạnh gãy theo góc (smooth by angle ~30-40°); bevel có harden normals.
- **UV**: trải UV để dán texture; trụ/ chai: UV hình chữ nhật quấn quanh (u theo góc, v theo cao) - `lathe` trong script đã làm sẵn.

## Vật liệu PBR (Principled BSDF)
| Thông số | Ý nghĩa | Giá trị gợi ý |
|---|---|---|
| Base Color | màu bề mặt (phi kim) / màu phản xạ (kim loại) | sRGB 30-240, không đen tuyệt đối/ trắng tuyệt đối |
| Metallic | 0 phi kim, 1 kim loại; không để lưng chừng (trừ chuyển tiếp) | 0 hoặc 1 |
| Roughness | 0 gương, 1 mờ hoàn toàn | gương 0-0,05; gốm men 0,08-0,15; nhựa bóng 0,15-0,3; kim loại 0,2-0,4; nhựa mờ 0,45-0,6; giấy 0,8-0,95 |
| IOR | chiết suất | nước 1,33; thuỷ tinh 1,45-1,52; nhựa 1,46-1,5 |
| Transmission | truyền sáng (thuỷ tinh, nhựa trong) | 1 cho thuỷ tinh; cần Cycles |
| Coat | lớp phủ bóng trên nền (sơn xe, gốm men, hộp thiếc sơn) | 0,3-1, nhám 0,03-0,1 |
| Sheen | vải, nhung | 0,3-1 |
| Subsurface | sáp, da, xà phòng, sữa | thấp, bán kính theo mét thật |
| Normal/ Bump | chi tiết nhỏ không tạo lưới (vân giấy, dập nổi, chải xước) | ảnh normal, cường độ 0,1-1 |
- Gia công in trên bao bì: **ép kim** = vùng metallic 1 + roughness 0,2 (dùng mask); **UV định hình** = vùng roughness thấp hơn; **dập nổi** = bump/ normal; **giấy kraft** = màu nâu + vân + roughness 0,9.
- Texture màu ở **sRGB**; roughness/ metallic/ normal ở **Non-Color**.
- Thư viện: Poly Haven (CC0), ambientCG (CC0); ghi nguồn dù CC0.

## Ánh sáng
- **Ba điểm**: chính (key) 30-45° bên, cao 30-45°; phụ (fill) phía đối diện, 25-40% công suất; viền (rim) phía sau tạo đường sáng tách vật khỏi nền.
- **Kích thước đèn** quyết định độ mềm bóng: đèn lớn/ gần = mềm; nhỏ/ xa = gắt.
- **Luật nghịch đảo bình phương**: đèn xa gấp đôi -> sáng còn 1/4; script nhân công suất theo khoảng cách để độ sáng ổn định khi đổi cỡ cảnh.
- **Vật bóng phản chiếu môi trường**: muốn dải sáng đẹp trên chai/ lon -> đèn tấm dài dọc theo vật (strip light); muốn kim loại có chiều sâu -> có vùng tối trong môi trường để phản chiếu (đặt tấm đen).
- **HDRI** (ảnh môi trường 360°) cho ánh sáng/ phản chiếu tự nhiên; studio HDRI cho sản phẩm. Tăng giảm cường độ thay vì chỉnh màu.
- **Màu ánh sáng**: trung tính cho sản phẩm (màu thật); ấm/ lạnh nhẹ để tạo cảm xúc (key ấm 4.500 K, rim lạnh 7.000 K).
- Thiếu sáng -> tăng đèn, không đẩy exposure quá +1 (nhiễu).

## Máy ảnh
| Tiêu cự (full-frame) | Cảm giác | Dùng |
|---|---|---|
| 24-35 mm | rộng, méo phối cảnh | không gian, nội thất, gian hàng |
| 50 mm | như mắt | cảnh sống động có bối cảnh |
| 70-105 mm | phẳng, ít méo | sản phẩm, packshot (mặc định 85) |
| 135-200 mm | nén phối cảnh | chi tiết, hero cận cảnh |
| Orthographic | không phối cảnh | sơ đồ kỹ thuật, isometric, mặt đứng |
- Góc thấp 5-15° cho vật đứng; 30-45° cho bộ sản phẩm nằm; 90° (top-down/ flat lay) cho đồ phẳng.
- **Đường thẳng đứng phải thẳng**: máy ảnh ngang (tilt 0) hoặc dùng shift để tránh vật "đổ" ra sau.
- **Độ sâu trường ảnh**: f/2,8-5,6 ở tỉ lệ thật cho mờ nhẹ hậu cảnh; cảnh sai tỉ lệ sẽ cho mờ sai.
- Bố cục: quy tắc 1/3, chừa không gian cho chữ khi làm banner; xem `design-foundations`.

## Render và màu
- **Cycles** (dò tia): đúng vật lý (thuỷ tinh, phản xạ, bóng mềm) - bản cuối; 64-256 mẫu + khử nhiễu (denoise).
- **EEVEE** (thời gian thực): nhanh, hợp nháp, hoạt hình nhiều khung; thuỷ tinh/ phản xạ kém chính xác hơn.
- **AgX** (mặc định từ Blender 4.0): xử lý vùng sáng mượt, hơi giảm bão hoà màu rất rực; look "Medium High Contrast" cho sản phẩm. "Standard" giữ màu phẳng gần sRGB nhưng cháy sáng gắt.
- Xuất PNG 16-bit/ EXR khi còn hậu kỳ; PNG 8-bit/ JPG cho giao cuối; render lớn gấp 1,5-2 lần kích thước dùng rồi thu nhỏ để sắc nét.
- **Render pass** (bóng, phản xạ, mask từng vật) giúp chỉnh trong Photoshop/ Affinity mà không render lại.

## Thuật ngữ
packshot (ảnh sản phẩm nền trơn), cyclorama/ phông cong (sàn uốn liền tường, không thấy góc), shadow catcher (sàn chỉ giữ bóng trên nền trong suốt), turntable (xoay 360°), bevel (bo cạnh), lathe/ screw (xoay mặt cắt), UV (toạ độ dán ảnh), PBR (vật liệu theo vật lý), HDRI (ảnh môi trường), normal map (ảnh giả chi tiết nổi), polycount (số đa giác), LOD (mức chi tiết theo khoảng cách), bake (nướng chi tiết/ ánh sáng vào ảnh).
