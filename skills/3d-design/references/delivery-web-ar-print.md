# Bàn giao: web, AR, in 3D, bản quyền

## Định dạng
| Định dạng | Dùng | Ghi chú |
|---|---|---|
| **GLB/ glTF 2.0** | web (three.js, Babylon, `<model-viewer>`), Android AR (Scene Viewer), nhiều phần mềm | chuẩn mở, mét, Y lên; GLB là một file gói cả texture |
| **USDZ** | iOS/ iPadOS AR Quick Look, Vision Pro | xuất từ Blender (USD) hoặc Reality Converter (Mac) |
| **FBX** | game engine, phần mềm cũ | đơn vị/ trục hay lệch; kiểm lại sau nhập |
| **OBJ (+MTL)** | trao đổi lưới đơn giản | không có PBR đầy đủ, không hoạt hình |
| **STL / 3MF** | in 3D | STL chỉ lưới, không màu/ đơn vị; 3MF có đơn vị và màu - ưu tiên nếu máy in hỗ trợ |
| **STEP** | CAD, sản xuất | từ phần mềm CAD, không phải Blender |
| **.blend** | file gốc để chỉnh | đóng gói texture (File > External Data > Pack Resources) trước khi gửi |

## Ngân sách cho web/ AR (gợi ý)
| Mục tiêu | Tam giác | Texture | Dung lượng |
|---|---|---|---|
| Ảnh sản phẩm trên trang (nhiều model) | 10-50k | 1024 | < 2-3 MB |
| Model chính trang sản phẩm/ AR | 50-100k | 2048 (màu), 1024 (khác) | < 5-10 MB |
| Hero cấu hình/ trưng bày máy mạnh | 100-500k | 2048-4096 | < 20 MB |
- Kiểm: `py scripts/d3.py inspect model.glb --target web|ar|mobile|hero`.
- Giảm lưới: Decimate (Blender), giữ hình bóng; chi tiết nhỏ nướng (bake) vào normal map.
- Nén: Draco hoặc meshopt (lưới), KTX2/ Basis hoặc WebP (texture) - qua `gltf-transform` (`npx @gltf-transform/cli optimize in.glb out.glb`) hoặc tuỳ chọn nén khi xuất từ Blender.
- Gộp vật liệu/ texture atlas để giảm số lệnh vẽ; áp (apply) modifier khi xuất (glTF exporter: Apply Modifiers).
- **Gốc ở tâm đáy, đúng mét, trục chuẩn**: AR đặt vật theo gốc; sai đơn vị = vật khổng lồ/ tí hon.

## Hiển thị trên web
- `<model-viewer>` (Google, mã nguồn mở): `<model-viewer src="tra.glb" ios-src="tra.usdz" ar camera-controls auto-rotate poster="poster.webp" alt="Hộp trà Lộc Trà xoay 360 độ">` - có ảnh poster để tải nhanh, `alt` cho trình đọc màn hình.
- three.js khi cần tương tác riêng (đổi màu, cấu hình sản phẩm); xem skill `motion-web-design` nếu có, hoặc `web-landing-design`.
- Luôn có **ảnh tĩnh thay thế** (poster/ fallback) cho máy yếu, mạng chậm, và người tắt chuyển động (`prefers-reduced-motion`: tắt auto-rotate).
- Tải lười (lazy) model dưới màn hình đầu.

## AR
- Android: GLB qua Scene Viewer; iOS: USDZ qua AR Quick Look - `<model-viewer>` lo cả hai.
- Kích thước thật tuyệt đối (người dùng đặt hộp trà lên bàn thật để so).
- Vật liệu: tránh transmission phức tạp, hiệu ứng chỉ có trong Blender (procedural node không xuất được -> nướng thành texture).
- Thử trên máy thật (iPhone + Android tầm trung).

## In 3D
- Lưới **kín (manifold)**, không mặt tự cắt, pháp tuyến đúng; dùng 3D-Print Toolbox (Blender) để kiểm/ sửa.
- **Độ dày thành** tối thiểu: FDM 1,2-2 mm; resin 0,8-1 mm; chi tiết nổi >= 0,5 mm (FDM), >= 0,2 mm (resin).
- Đơn vị mm khi xuất STL (Blender: Scene Unit Scale 0,001 hoặc scale khi xuất); `inspect --target print3d` để xem kích thước.
- Phần nhô > 45° cần giá đỡ (support); chia mảnh nếu lớn hơn bàn in; dung sai lắp ghép 0,2-0,4 mm.
- Chữ nổi/ chìm: >= 1 mm cao, nét >= 0,8 mm; font đậm.
- Xuất STL nhị phân hoặc 3MF; gửi xưởng kèm kích thước, vật liệu (PLA, PETG, resin), màu, số lượng.

## Đặt tên và tổ chức file
- `tenSP_bienThe_vN.blend`, vật đặt tên rõ (`Hop`, `Nap`, `Nhan`), vật liệu `Mat_...`, collection theo nhóm (Sản phẩm, Đạo cụ, Đèn, Máy ảnh).
- Texture cùng thư mục `textures/`, đường dẫn tương đối; ghi màu thương hiệu dùng (hex/ Pantone).
- Thư mục giao: `renders/` (PNG, nền trong suốt), `turntable/` (GIF, MP4), `model/` (GLB, USDZ), `source/` (.blend, spec JSON, file nhãn HTML/ SVG), `LICENSES.txt`.

## Bản quyền và trung thực
- **Model mua/ tải** (Sketchfab, CGTrader, TurboSquid, Fab): đọc giấy phép - CC-BY cần ghi tên tác giả; "editorial use only" không dùng quảng cáo thương mại; nhiều giấy phép cấm bán lại model gốc.
- **HDRI/ texture**: Poly Haven, ambientCG là CC0; vẫn nên ghi nguồn.
- **Font trên nhãn/ chữ 3D**: giấy phép phải cho phép nhúng vào ảnh/ model (xem `typography-lettering`); font hệ thống Windows/ macOS không mặc định được phép phân phối trong file model.
- **Thương hiệu, sản phẩm của người khác** (logo, bao bì, thiết kế được bảo hộ): không dựng mockup gây hiểu là sản phẩm của họ; mockup của khách hàng thì dùng file khách cung cấp.
- **Ảnh 3D bán trước** sản phẩm chưa sản xuất: ghi "hình minh hoạ, sản phẩm thực tế có thể khác"; không dựng chứng nhận/ tem kiểm định không có. Đây là nguyên tắc nghề, không phải tư vấn pháp lý - quy định quảng cáo cụ thể cần kiểm với cơ quan/ luật sư.
- Ảnh/ model do AI tạo: kiểm điều khoản công cụ; ghi rõ khi khách hàng yêu cầu.

## Bàn giao cho khách
- Ảnh: PNG/ JPG đúng kích thước từng kênh (xem `social-visual-design`), bản nền trong suốt.
- Video/ GIF xoay, ảnh poster.
- Model web/ AR đã tối ưu + ảnh poster + đoạn mã nhúng mẫu.
- File gốc .blend đã đóng gói texture, spec JSON, file nhãn nguồn.
- Danh sách tài nguyên bên thứ ba và giấy phép.
