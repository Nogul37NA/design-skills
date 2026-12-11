---
name: character-design
description: "Nhân vật 2D và 3D: mascot thương hiệu, nhân vật truyện/ hoạt hình/ game/ sticker, nhân vật dựng theo ảnh chân dung; tính cách, hình khối, tỉ lệ, biểu cảm, dáng, bảng nhân vật (xoay 4 góc), tách lớp cho hoạt hình, mascot 3D trong Blender có khung xương, GLB, STL in figure. Luôn dùng khi thiết kế mascot, nhân vật, character sheet."
---

# Thiết kế nhân vật 2D và 3D

Nhân vật tốt là nhân vật **người ta nhận ra chỉ bằng bóng đen**, **đoán được tính cách trước khi nó mở miệng**, và **vẽ lại được hàng trăm lần mà vẫn là nó**. Vẽ một hình đẹp là dễ; khó là giữ nó nhất quán qua mọi góc, mọi biểu cảm, mọi người vẽ.

Liên quan: `illustration-design` (cảnh, phong cách vector), `brand-identity` (mascot trong hệ nhận diện), `sticker-emoji-pack` (bộ sticker từ nhân vật), `pixel-art-design` (nhân vật pixel, sprite), `motion-design` (chuyển động), `3d-design` (ánh sáng, vật liệu, xuất model), `apparel-merch` và `packaging-design` (nhân vật trên áo, bao bì), `game-ui-design`.

## Quy trình

1. **Brief** (một lượt, thiếu mới hỏi): nhân vật dùng **để làm gì** (mascot bán hàng, truyện, game, sticker, đồ chơi); ai xem (trẻ em, dân văn phòng, cộng đồng game); đặt ở đâu và **cỡ nhỏ nhất** sẽ xuất hiện (icon 32 px? biển 3 m?); 2D, 3D hay cả hai; có cần chuyển động không; thương hiệu (màu, giọng); 3 tính từ tính cách; tham chiếu thích/ không thích.
2. **Tính cách trước, hình sau**: viết hồ sơ ngắn - tên, vai trò, 3 tính từ, điểm mạnh, tật xấu dễ thương, một câu cửa miệng, một **chi tiết đặc trưng** (cái nón, vết bớt, cái đuôi). Xem `references/character-fundamentals.md`.
3. **Khám phá bằng bóng đen**: 10-20 bóng dáng khác nhau về hình khối và tỉ lệ, chọn 2-3 cái đọc được nhất; rồi mới thêm mặt, màu, chi tiết.
4. **Chốt** bằng `character.json` -> `charkit.py sheet` ra hồ sơ nhân vật; sửa theo cảnh báo của `check`.
5. **Hồ sơ nhân vật đủ bộ**: bảng xoay, biểu cảm, dáng, màu, quy chuẩn được/ không được - `references/character-sheets.md`.
6. **Chuyển động 2D**: `charkit.py parts` ra SVG tách lớp có điểm xoay (đưa vào video: ánh sáng, bóng đổ theo nguồn sáng, đám đông - `motion-design` recipes mục 15); **3D**: `charkit.py render3d` dựng trong Blender - `references/character-3d.md`.
7. **Bàn giao**: SVG/ AI nguồn, PNG nền trong, hồ sơ nhân vật PDF, model .blend/ .glb, quyền sử dụng.

## Script

```bash
py scripts/charkit.py check  assets/character.example.json
py scripts/charkit.py sheet  assets/character.example.json --out out     # sheet.svg (+ sheet.png nếu có Playwright)
py scripts/charkit.py parts  assets/character.example.json --out out     # parts.svg tách lớp + pivots.json
py scripts/charkit.py render3d assets/character.example.json --out out3d [--blender PATH] [--turntable 36] [--stl]
```

### `character.json` (đơn vị: 1 = chiều cao đầu)
```json
{
  "name": "Bé Sen", "role": "mascot quán trà", "traits": ["hiếu khách", "tò mò", "hơi vụng"],
  "heads_tall": 2.4,
  "build": {"head_w": 1.1, "body_w": 0.85, "limb": 0.2, "shoulder": 1.0, "belly": true},
  "ears": "round | cat | rabbit | bear | leaf | human | none",
  "tail": "none | round | long",
  "hat": "none | non-la | cap | beanie | bow",
  "eyes": "dot | oval | round",
  "hair": "none | short | crop | undercut | spiky | bob | long | buns | ponytail",
  "glasses": "none | rect | round | halfrim",
  "face": {"shape": "round | oval", "jaw": 0.2, "brows": "thin | thick | straight", "eye_shape": "default | narrow", "nose": false, "eye_scale": 1.0, "blush": 1.0},
  "default_expression": "calm",
  "outfit": {"top": "none | tee | polo | hoodie | apron | dress", "bottom": "none | shorts | pants | skirt",
             "print": "none | stripes | dots", "emblem": "none | heart | star | cup", "scarf": false, "shoes": false},
  "markings": ["stripes", "spots", "socks", "mask", "tail_tip"],
  "colors": {"body": "#F2C4A8", "belly": "#FFF4E6", "line": "#3B2A22", "eye": "#2B1E18", "cheek": "#F28C8C", "accent": "#5C8F4E", "hat": "#D9B26A",
             "hair": "#3B2A22", "top": "#E8574A", "bottom": "#3E5C8A", "shoes": "#4A3426", "scarf": "#E5484D", "emblem": "#FFFFFF", "marking": "#C96A1E", "nose": "#E88A8A"},
  "palette_names": {"accent": "Xanh lá sen"},
  "min_size_px": 48,
  "expressions": ["neutral", "happy", "laugh", "surprised", "sad", "angry", "wink", "sleepy", "love"],
  "poses": ["idle", "wave", "cheer", "point", "run", "sit"]
}
```

Ba mẫu: `assets/character.human.example.json` (người: tóc undercut, kính, polo, mặt oval), `assets/character.example.json` (Bé Sen, tối giản) và `assets/character.cat.example.json` (mèo cam vằn, tạp dề, có `markings` + `outfit`).

- **Tóc, trang phục, hoạ tiết** là các lớp ghép thêm: tóc (mái theo kiểu, nhìn đúng ở 4 góc), áo/ quần/ váy/ tạp dề/ khăn/ giày, hình in trên áo (sọc, chấm, huy hiệu tim/ sao/ ly), vằn - đốm - tất - mảng mắt - chóp đuôi trên thân. Bỏ trống `colors.marking` thì script lấy màu thân làm tối đi.
- **3D**: các khối da (đầu, thân, tay chân, tai, đuôi, mõm) được **gộp thành một lưới liền**, làm mượt chỗ nối, skin mềm theo 9 xương; vằn/ đốm/ bụng/ tất/ tai trong/ mõm **tô bằng màu đỉnh** (xuất theo GLB); nhân vật có tai thú có thêm mõm, mũi, ria. Thân áo + tay áo và cạp quần + ống quần cũng được gộp thành lưới liền có skin, nên tay áo/ ống quần nối liền và uốn theo xương; tóc, váy, tạp dề, khăn, kính là khối rời gắn theo xương. Nhân vật người (`face.nose`, `eye_shape: narrow`, `hair: undercut`) có mắt tròng trắng - tròng đen, sống mũi, môi, cằm, tóc là khối bồng mượt và phần cạo tô mờ dần trên da đầu. Ảnh dáng và ảnh xoay 360° nhìn hơi từ trên xuống, có bóng tiếp đất; bảng xoay 4 góc vẫn là hình chiếu thẳng.

- **Dựng theo ảnh người thật**: chỉ lấy các nét nhìn thấy (kiểu và màu tóc, kính, áo, màu da) để chọn tham số - ra nhân vật hoạt hình "cùng kiểu", không phải chân dung giống mặt. Dùng ảnh của chính khách hoặc người đã đồng ý.

### Script kiểm gì
- **Màu**: số màu chính (> 6 khó nhớ, khó in), tương phản nét với thân, mắt với mặt, các mảng cạnh nhau **cùng giá trị sáng tối** (in đen trắng hay nhìn xa sẽ dính), màu nhấn có đủ khác thân không.
- **Tỉ lệ**: `heads_tall` ngoài 1,5-8; tay chân quá mảnh so với cỡ nhỏ nhất; đầu quá to cho nhân vật cần cử động nhiều.
- **Cỡ nhỏ**: tính mắt, má, nét ra bao nhiêu px ở `min_size_px` - dưới ~1,5 px là mất khi làm icon/ sticker.
- **Hồ sơ**: thiếu tính cách, thiếu chi tiết đặc trưng, thiếu biểu cảm cơ bản (vui, buồn, ngạc nhiên, giận).
- Hồ sơ SVG có sẵn **ô bóng đen** và **ô thử cỡ nhỏ** để nhìn bằng mắt - đó là phép thử quan trọng nhất.

## Giới hạn - nói rõ

- Nhân vật dựng bằng script là **khung tham số** (đầu, thân, tay chân, tai, nón, mắt, miệng từ hình cơ bản) - dùng để **chốt tỉ lệ, màu, biểu cảm, dáng và làm bản xoay chuẩn**, hoặc làm mascot phẳng tối giản. Nhân vật nhiều chi tiết, tả thực, phong cách riêng cần hoạ sĩ vẽ tay dựa trên khung này; nói thẳng với người dùng thay vì làm kém.
- 3D trong Blender: thân liền dựng bằng voxel remesh từ khối cơ bản (lưới dày, 40-90 nghìn tam giác, **không có UV** - màu nằm ở màu đỉnh; muốn nhẹ cho web/ AR thì retopology hoặc decimate + bake texture), skin tự gán theo khối gần nhất (đủ cho vẫy tay - bước - ngồi, vai và háng có thể méo ở dáng mạnh). Đây là mức mascot đồ chơi/ đất sét, **không phải** nhân vật tả thực có lông, cơ, nếp vải - thứ đó cần sculpt, retopology, UV và texture vẽ tay.
- Trang phục 3D chỉ là lớp vỏ ôm thân: hình in sọc/ chấm chưa lên 3D, huy hiệu chỉ là đĩa tròn; tóc 3D là mũ tóc cắt theo mái, mép còn răng cưa nhẹ. Tạp dề chỉ hiện ở mặt trước (2D không vẽ dây sau lưng).
- STL in 3D: script ghép khối và báo kích thước; độ dày thành, phần nhô, cần giá đỡ hay không - **kiểm lại trong phần mềm slicer** và hỏi xưởng in.
- Không vẽ lại nhân vật có bản quyền (Doraemon, Pikachu, Mickey...) hay "theo phong cách" một hoạ sĩ còn sống để thay họ; công cụ AI tạo nhân vật có thể vướng quyền - ghi rõ nguồn gốc khi bàn giao. Đăng ký nhãn hiệu/ bản quyền mascot là việc pháp lý - chỉ thông tin chung.

## Kiểm trước khi bàn giao

- [ ] Bóng đen đọc được, khác các nhân vật khác trong dàn và khác mascot đối thủ
- [ ] Tính cách thấy được qua hình khối, tư thế mặc định, biểu cảm mặc định
- [ ] Tỉ lệ ghi bằng số (bao nhiêu đầu), vạch chia trên bảng xoay
- [ ] Bảng xoay 4 góc khớp nhau: cao mắt, vai, eo, chiều dài tay ngang nhau ở mọi góc
- [ ] Đủ biểu cảm cơ bản và dáng cho mọi nơi sẽ dùng
- [ ] Bảng màu có mã HEX (+ CMYK/ Pantone nếu in, mã chỉ nếu thêu), giá trị sáng tối tách bạch
- [ ] Thử ở cỡ nhỏ nhất thật (icon, sticker) và trên nền sáng/ tối/ ảnh
- [ ] Quy chuẩn: được làm/ không được làm (không kéo méo, không đổi màu, không bỏ chi tiết đặc trưng...)
- [ ] Tệp: nguồn vector có lớp đặt tên, PNG nền trong, model 3D nếu có; quyền sử dụng ghi rõ

## Tài liệu tham khảo

- `references/character-fundamentals.md` - tính cách -> hình khối, bóng đen, tỉ lệ đầu thân, mặt và biểu cảm, màu và giá trị, trang phục và chi tiết đặc trưng, mascot thương hiệu, chất Việt, lỗi thường gặp
- `references/character-sheets.md` - bảng xoay, biểu cảm, dáng, màu, so chiều cao, quy chuẩn mascot; chuẩn bị chuyển động 2D (tách lớp, điểm xoay, khẩu hình, Rive/ Spine/ Live2D/ AE)
- `references/character-3d.md` - từ 2D sang 3D, khối và topology, khung xương và tư thế, vật liệu và ánh sáng nhân vật, xuất GLB/ VRM cho web - AR - game, in figure 3D, dùng Blender MCP

**Có sẵn tượng bán thân tả thực (GLB)?** Dùng `scripts/blender_bust_body.py` để dựng thân - tay - chân tỉ lệ người thật nối liền bên dưới và gắn khung xương 15 xương; xem mục cuối `references/character-3d.md`.
