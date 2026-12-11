# Nhân vật 3D

## 1. Từ 2D sang 3D

- Bắt đầu từ **bảng xoay** đã chốt: đặt ảnh trước và nghiêng làm ảnh nền (reference image) ở hai trục trong Blender, khớp vạch mắt - vai - eo.
- Nhân vật 2D "ăn gian" (mắt to tràn má, tai luôn quay ra trước) - quyết định trước 3D sẽ ăn gian thế nào: mắt là đĩa dẹt dán mặt, hay mắt cầu khoét hốc.
- Dựng **khối thô trước** (blockout) bằng cầu, trụ, viên nang - xoay xem đủ góc, chỉnh tỉ lệ - rồi mới làm chi tiết. Script `charkit.py render3d` làm đúng bước này.

## 2. Hình khối và topology

| Mục đích | Cách dựng |
|---|---|
| Mascot đồ chơi, ảnh tĩnh, quảng cáo | khối cơ bản + Subdivision Surface, ghép bằng giao nhau; không cần topology sạch |
| Hoạt hình, game | lưới quad liền, vòng cạnh (edge loop) quanh mắt, miệng, khớp vai - khuỷu - gối; retopology sau sculpt |
| In 3D | một khối kín (manifold), không tự cắt, thành đủ dày |

- Số tam giác tham khảo: mascot web/ AR 10-50k; game di động 3-15k; ảnh render tĩnh không giới hạn.
- Đặt gốc toạ độ (origin) ở **giữa hai bàn chân**, chân chạm Z = 0, nhân vật nhìn về **-Y** (mặt trước Blender), tỉ lệ thật (mascot 1,2 m nếu làm bộ hoá trang; figure 10 cm nếu in).

## 3. Khung xương và tư thế

- Xương tối thiểu cho mascot: `root` → `spine` → `head`; `arm.L/R` (+ `forearm`), `leg.L/R`; tuỳ chọn `ear`, `tail`, `hat`.
- **Gắn cứng** (parent từng bộ phận vào một xương): nhanh, không lỗi trọng số, hợp nhân vật kiểu đồ chơi khối rời. **Skinning mềm** (automatic weights + sửa trọng số): cần cho thân liền khối uốn cong.
- Đặt tên `.L/.R` để Blender đối xứng tư thế (Pose > Copy/ Paste Flipped).
- Tư thế chính: A-pose/ T-pose để bàn giao rig; dáng mặc định (tay hơi tách, trọng tâm một bên) để render.
- Biểu cảm 3D: shape key (mở miệng, chớp mắt, nhướng mày) hoặc thay texture mặt (2D trên 3D - rẻ, hợp mascot đơn giản).

## 4. Vật liệu và ánh sáng nhân vật

| Kiểu | Thiết lập |
|---|---|
| Đất sét/ nhựa mềm (clay) | Principled, roughness 0,5-0,7, subsurface nhẹ (0,05-0,1) |
| Nhựa đồ chơi bóng | roughness 0,2-0,3, coat 0,3 |
| Lông tơ giả | roughness cao + sheen; lông thật (hair particles) nặng, chỉ khi cần |
| Hoạt hình (toon) | Shader to RGB + Color Ramp 2-3 bậc, nét viền bằng Solidify lật pháp tuyến hoặc Line Art |

- Đèn ba điểm cho nhân vật: đèn chính chéo trên 45°, đèn phụ mềm phía kia, **đèn viền** sau lưng tách nhân vật khỏi nền (quan trọng nhất cho mascot tông tối).
- Mắt cần **điểm sáng** (catchlight) - thêm cầu tự phát sáng nhỏ hoặc đèn riêng; mắt không có điểm sáng trông vô hồn.
- Ánh sáng, máy ảnh, render chi tiết: xem `3d-design`.

## 5. Xuất model

| Đích | Định dạng | Ghi chú |
|---|---|---|
| Web (three.js, model-viewer), AR Android | **GLB** | áp modifier, texture ≤ 2048 px, kèm rig + hoạt ảnh |
| AR iOS | USDZ | chuyển từ GLB (Reality Converter) |
| Game (Unity, Godot, Unreal) | FBX/ GLB | tỉ lệ 1 đơn vị = 1 m, trục Y-up khi xuất |
| Avatar VTuber, VRChat | VRM | cần quy chuẩn xương humanoid |
| In 3D | STL/ 3MF | một khối kín, mm |

- Kiểm model: `3d-design/scripts/d3.py inspect model.glb` (số tam giác, kích thước, texture).

## 6. In figure 3D

- Cỡ in phổ biến 6-15 cm; ghi kích thước thật trước khi in.
- **Thành và chi tiết mảnh**: nhựa FDM ≥ 1,2-2 mm, resin ≥ 0,8-1 mm; tai, đuôi, ngón tay mảnh dễ gãy - làm dày hoặc dán vào thân.
- **Điểm gãy**: cổ, cổ chân là chỗ chịu lực - chân chibi ngắn và to là lợi thế.
- Đế: đế tròn/ đế chữ nhật ghép liền nếu nhân vật đứng không vững; trọng tâm phải nằm trong vùng chân.
- Phần nhô > 45° cần giá đỡ (support) - xoay hướng in hoặc chia khối (đầu, thân, phụ kiện) rồi ghép chốt.
- Tô màu: in một màu rồi sơn tay, in đa màu (đa đầu phun), hoặc chia mảnh theo màu.
- Script `render3d --stl` ghép khối bằng voxel remesh thành một khối kín và báo kích thước; vẫn phải kiểm trong slicer (Cura, PrusaSlicer, Bambu Studio).

## 7. Dùng Blender MCP (khi đang kết nối)

- Chạy `scripts/blender_character.py` trong phiên Blender mở sẵn để người dùng chỉnh tay tiếp (sculpt thêm, sửa dáng); vẫn giữ `character.json` làm nguồn cho màu và tỉ lệ.
- Kiểm cảnh bằng công cụ tóm tắt đối tượng trước khi sửa; không xoá đối tượng có sẵn của người dùng khi chưa hỏi.

## 8. Công cụ AI tạo 3D

- Công cụ tạo model 3D từ ảnh/ chữ cho ra lưới tam giác dày, topology rối, texture nướng sẵn - dùng làm **bản phác hoặc nền để retopology**, không bàn giao thẳng cho game/ hoạt hình.
- Ghi rõ trong bàn giao phần nào do AI tạo; kiểm điều khoản thương mại của công cụ.

## Script dựng "thân liền" như thế nào

`blender_character.py` không để các khối rời chạm nhau (trông như đồ chơi ghép) mà:

1. Dựng khối cơ bản ở **thế chữ A** (tay dang ~34°) để tay không dính vào hông khi gộp.
2. Gộp mọi khối da bằng **voxel remesh** rồi làm mượt - chỗ nối cổ, vai, háng, gốc tai, gốc đuôi thành mặt cong liền.
3. **Skin**: mỗi đỉnh lấy xương của khối gốc gần nhất, rồi làm mềm trọng số qua các cạnh lân cận (7 lượt).
4. **Tô màu đỉnh** theo toạ độ ở thế nghỉ: bụng, mõm, tai trong, tất, chóp đuôi, vằn (trán, sau đầu, lưng, tay chân, đuôi), đốm, mảng mắt. Vật liệu đọc thuộc tính màu `Col`, thêm bump nhiễu nhẹ cho chất đất sét.
5. Mắt, mũi, miệng, ria đặt bằng cách **chiếu tia lên mặt lưới đã gộp**, nên nằm đúng trên mõm.

Muốn "thật" hơn mức này: sculpt thêm trong Blender từ `character.blend`, retopology, trải UV, bake màu đỉnh ra texture rồi vẽ tiếp (Substance Painter/ Blender texture paint); lông thật dùng hair curves - không xuất được qua GLB.

## Ghép tượng bán thân tả thực với thân có khung xương

Khi đã có một tượng bán thân tả thực (GLB có texture, từ công cụ AI hoặc quét ảnh) và cần nhân vật toàn thân cử động được, dùng `scripts/blender_bust_body.py`. Không ghép đầu tả thực lên thân kiểu đồ chơi: lệch phong cách và lộ chỗ nối ở cổ.

```
blender -b --factory-startup -P scripts/blender_bust_body.py -- bust.glb ./out [--height 1.70] [--preview] [--turntable 24] [--pants #2B2F3A] [--shoes #D9D9D4]
```

Cách làm cho hài hoà:

- **Giữ nguyên cả tượng** (đầu, cổ, vai, cổ áo), chỉ nối ở mặt cắt ngang ngực, nơi là vải áo một màu nên đường nối khó thấy.
- **Tỉ lệ người thật**: đo đầu của tượng, co giãn để cả người cao 7,4 đầu.
- **Thân mọc ra từ mặt cắt**: vòng đầu tiên của thân lấy đúng đường viền mặt cắt, độ sâu ngực lấy theo tượng.
- **Trục thân - chân đặt dưới tâm lồng ngực**, không đặt dưới cổ. Tượng thường có tư thế đầu đưa ra trước; đặt dưới cổ thì bụng bị đẩy ra trước khi nhìn nghiêng.
- **Màu lấy từ chính tượng**: màu áo lấy quanh mặt cắt, màu da lấy ở cổ; áo của thân mờ dần vào màu thật ở mép nối.
- **Hàn đỉnh trước khi giảm lưới** (modifier Weld). Đỉnh trùng vị trí ở mép mảnh UV mà không hàn thì giảm lưới xé thành lỗ, nhìn như hạt lấm tấm.
- **Texture đổi thành màu đỉnh** trước khi giảm lưới, rồi gán lại theo đỉnh gốc gần nhất, vì giảm lưới làm vỡ UV.

Kết quả: `character.glb` (15 xương: gốc, sống lưng, đầu, mỗi bên có bắp tay, cẳng tay, bàn tay, đùi, ống chân, bàn chân; hoạt ảnh `wave`), `character.blend`, 4 góc nhìn, cận cảnh, 3 dáng (vẫy, bước, khoanh tay).

Giới hạn: tay chân là khối trơn, bàn tay chưa có ngón; quần và giày là màu phẳng; mặt không có xương biểu cảm; GLB khoảng 450 nghìn tam giác, dùng màu đỉnh thay cho texture. Giả định tượng nhìn về -Y và đáy cắt ngang ngực. Chỉ dùng tượng của người đã đồng ý cho dùng hình ảnh.
