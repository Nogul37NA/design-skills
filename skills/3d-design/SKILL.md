---
name: 3d-design
description: "Ảnh sản phẩm và mockup 3D bằng Blender: packshot, mockup hộp/ chai/ lon/ cốc có nhãn, vật liệu PBR, đèn studio, nền trong suốt, GIF xoay 360°, isometric SVG, kiểm model cho web/ AR/ in 3D. Luôn dùng khi cần render 3D, mockup 3D, packshot, Blender. Nhân vật/ mascot 3D thì dùng character-design."
---

# 3D Design

3D trong thiết kế là để **trình bày một thứ chưa chụp được** (bao bì chưa in, sản phẩm chưa sản xuất, gian hàng chưa dựng) hoặc **cho người xem xoay/ đặt nó** (web, AR). Ảnh phải tin được: tỉ lệ thật, vật liệu thật, ánh sáng có chủ ý. Dùng cùng: `packaging-design` (dieline, nhãn, thông tin bắt buộc), `brand-identity` (màu/ logo), `social-visual-design` (kích thước ảnh), `motion-design` (chuyển động, xuất video), `illustration-design` (minh hoạ phẳng), `print-production` (in 3D/ in ấn), `typography-lettering` (chữ Việt trên nhãn, chữ 3D).

## Khi nào đọc file nào
- Nền tảng: đơn vị và tỉ lệ, mô hình hoá và lưới, vật liệu PBR, ánh sáng, máy ảnh, render và màu: `references/3d-fundamentals.md`
- Ảnh sản phẩm và mockup: bố cục, góc máy, kiểu đèn, nhãn quấn trụ, phông, turntable, hậu kỳ, isometric: `references/product-viz.md`
- Bàn giao: web (glTF, three.js, `<model-viewer>`), AR (GLB/ USDZ), in 3D, ngân sách lưới/ texture, đặt tên, bản quyền model/ HDRI/ font: `references/delivery-web-ar-print.md`
- Mô phỏng vải (Cloth), gắn xương (Rigging IK) và animation nảy bóng trong Blender: `references/blender-sim-rig-anim.md`
- Công cụ: `scripts/d3.py` (gọi `scripts/blender_scene.py` bên trong Blender); mẫu: `assets/product.example.json`, `assets/label-tin.html`, `assets/iso.example.json`

## Quy trình
1. **Mục đích và đầu ra** (thiếu mới hỏi): ảnh tĩnh (kênh, kích thước, nền trắng/ màu/ trong suốt), ảnh xoay, model cho web/ AR, file in 3D? Có model/ dieline/ ảnh nhãn chưa, hay dựng từ kích thước?
2. **Số đo thật**: kích thước sản phẩm bằng mm (cao, đường kính, độ dày nắp), vật liệu thật (thiếc sơn bóng, giấy mỹ thuật, gốm men). 3D dựng theo **mét, tỉ lệ 1:1** - sai tỉ lệ thì ánh sáng, độ sâu trường ảnh và bóng đều sai.
3. **Hình khối**: hộp/ trụ/ cầu/ nón có bo cạnh; chai, cốc, lọ dùng `lathe` (xoay mặt cắt); model có sẵn dùng `import` (tự co và đặt lên sàn). Không có cạnh sắc tuyệt đối ngoài đời: luôn bo (bevel) nhỏ.
4. **Nhãn/ texture**: thiết kế nhãn bằng HTML/ SVG, xuất đúng tỉ lệ chu vi: `py scripts/d3.py texture nhan.html --wrap R H --out nhan.png`. Nội dung chính đặt ở **1/3 giữa** chiều ngang (mặt hướng máy ảnh).
5. **Cảnh**: viết spec (`assets/product.example.json`): vật thể, vật liệu, kiểu đèn (`studio`/ `soft`/ `dramatic`), phông, máy ảnh (tiêu cự, góc phương vị, độ cao).
6. **Render nháp** `--preview` (một nửa kích thước, ít mẫu) -> xem ảnh -> chỉnh góc máy, đèn, vật liệu -> render cuối.
7. **Kiểm**: tỉ lệ các vật đúng thực tế? nhãn đọc được, không méo, dấu tiếng Việt đủ? vùng cháy sáng/ đen kịt? bóng tiếp đất (vật không lơ lửng)? màu thương hiệu lệch nhiều không?
8. **Giao**: PNG (+ nền trong suốt nếu cần), GIF/ MP4 xoay, file `.blend` để chỉnh tiếp, spec JSON; model web/AR qua `inspect` không còn LỖI.

## Nguyên tắc cốt lõi
- **Tỉ lệ thật, đơn vị mét.** Hộp trà cao 13 cm là `0.13`. Model nhập từ nguồn khác: kiểm đơn vị (`inspect`) trước.
- **Bo cạnh và chi tiết vừa đủ**: bevel 1-3 mm bắt sáng làm vật "thật"; chi tiết nhỏ hơn mức nhìn thấy ở kích thước ảnh là phí.
- **Vật liệu theo thông số vật lý**: kim loại `metallic` 1 (màu nằm ở phản xạ), phi kim 0; độ nhám (roughness) quyết định cảm giác chất liệu nhiều hơn màu. Không dùng màu bão hoà 100% hay trắng tinh (255) cho vật liệu.
- **Ánh sáng có chủ ý**: một đèn chính tạo khối, đèn phụ mở vùng tối, đèn viền tách vật khỏi nền. Đèn lớn = bóng mềm. Vật bóng (kim loại, gốm men) "đẹp" nhờ cái nó phản chiếu - cần đèn dải/ tấm lớn.
- **Máy ảnh như chụp thật**: 70-100 mm cho sản phẩm (ít méo), góc thấp 5-15° cho vật đứng (oai, gần mắt người mua), 30-45° cho vật nằm/ bộ sản phẩm; tránh góc rộng < 35 mm làm méo nhãn.
- **Bóng tiếp đất**: vật phải chạm sàn (z = 0) và có bóng tiếp xúc; lơ lửng nhìn giả ngay.
- **Màu quản lý bằng AgX**: render dùng AgX (mặc định Blender 4+); màu thương hiệu trên nhãn hiển thị khác màu phẳng - so với mẫu và chỉnh `exposure`, không chỉnh mã màu gốc của thương hiệu.
- **Mockup phải nói thật**: ảnh 3D để duyệt/ quảng bá sản phẩm chưa sản xuất cần ghi "hình minh hoạ" khi bán trước; không dựng chứng nhận, tem kiểm định, giải thưởng không có thật lên bao bì.
- **Nhẹ cho web/ AR**: < 100k tam giác, texture 1024-2048, GLB < 5-10 MB; nặng hơn thì giảm lưới/ nén.

## Công cụ (`scripts/d3.py`, chỉ thư viện chuẩn)
```
py scripts/d3.py texture assets/label-tin.html --wrap 0.045 0.13 --out assets/label-tin.png
py scripts/d3.py render  assets/product.example.json --out out --preview      # nháp nhanh
py scripts/d3.py render  assets/product.example.json --out out                # bản cuối 1600 px
py scripts/d3.py render  assets/product.example.json --out out --turntable 36 --gif --mp4
py scripts/d3.py iso     assets/iso.example.json --out iso.svg
py scripts/d3.py inspect model.glb --target web|ar|mobile|hero|print3d
```
- **render** cần Blender >= 4.2 (đã thử 5.2): tìm theo `--blender`, biến `BLENDER`, PATH, thư mục cài thường gặp. Chạy nền `blender -b --factory-startup`, lưu `render.png` + `scene.blend` + `blender.log`.
  - Vật thể: `box, cylinder, sphere, torus, cone, lathe` (mặt cắt `[[r, z], ...]`, có UV để dán nhãn), `text` (chữ 3D, font TTF có dấu), `import` (obj/ glb/ gltf/ stl/ fbx, `fit` = chiều cao mét).
  - Vật liệu preset: `plastic_matte, plastic_gloss, ceramic, metal, brushed_metal, gold, glass, paper, rubber, wood, emissive` + `color, roughness, metallic, transmission, coat, image`.
  - Đèn: `studio` (ba điểm), `soft` (đèn trần lớn, bóng mềm, nền sáng), `dramatic` (bên + viền, nên dùng phông tối); tự co theo kích thước cảnh; `light_power`, `exposure`, `world_strength` để chỉnh.
  - Máy ảnh tự căn khung: `lens`, `azimuth` (0 = chính diện), `elevation`, `fill` (vật chiếm bao nhiêu khung), `dof` + `fstop`.
  - `"transparent": true`: nền trong suốt, sàn thành shadow catcher (giữ bóng). `engine: eevee` nhanh hơn cho nháp; `cycles` cho bản cuối (thuỷ tinh, phản xạ đúng).
  - Turntable xoay cả nhóm vật quanh tâm, xuất `turn_###.png`; `--gif`/ `--mp4` cần ffmpeg.
- **texture**: HTML/ SVG -> PNG (Playwright + Edge); `--wrap R H` tính kích thước theo chu vi trụ.
- **iso**: các hộp `pos/size/color/label` -> SVG isometric có đổ sáng ba mặt; tự sắp thứ tự trước/ sau.
- **inspect**: tam giác, đỉnh, kích thước theo trục lên (glTF Y lên, STL Z lên), gốc ở tâm đáy?, UV, pháp tuyến, vật liệu, texture (cỡ ảnh nhúng), cảnh báo theo mục tiêu.
- Có Blender MCP đang kết nối: có thể chạy `blender_scene.py` trong phiên Blender mở sẵn để chỉnh tay tiếp; vẫn giữ spec JSON làm nguồn.

## Checklist trước khi giao
- [ ] Kích thước thật (mét), các vật cùng cảnh đúng tỉ lệ với nhau.
- [ ] Cạnh có bo; vật chạm sàn, có bóng tiếp xúc.
- [ ] Nhãn đúng tỉ lệ (không kéo giãn), nội dung chính ở mặt trước, chữ Việt đủ dấu, đọc được ở kích thước giao.
- [ ] Vật liệu đúng chất (kim loại/ phi kim, độ nhám); không cháy sáng mất chi tiết nhãn; không vùng đen kịt.
- [ ] Góc máy và tiêu cự hợp sản phẩm; bố cục chừa chỗ cho chữ nếu dùng làm banner.
- [ ] Màu thương hiệu đã so; ghi "hình minh hoạ" nếu sản phẩm chưa có thật.
- [ ] Giao PNG/ GIF/ MP4 + `.blend` + spec; model web/AR qua `inspect`, ghi nguồn và giấy phép model/ HDRI/ font bên thứ ba.
