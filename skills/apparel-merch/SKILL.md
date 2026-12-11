---
name: apparel-merch
description: "Hình in/ thêu trên áo thun, polo, hoodie, đồng phục công ty/ lớp/ đội, local brand, quần jogger/ short/ legging, túi tote và vật phẩm: ý tưởng, vị trí và cỡ hình, màu mực trên vải, chọn in lụa/ DTF/ DTG/ thêu/ decal/ thăng hoa, file in, mockup. Luôn dùng khi làm áo đồng phục, áo lớp, áo team building, merch, in áo."
---

# Thiết kế áo, quần và vật phẩm (merch)

Hình trên áo không phải poster thu nhỏ: nó nằm trên **một cơ thể đang chuyển động**, trên vải có màu và độ co giãn, được làm ra bằng một phương pháp có giới hạn cứng. Một thiết kế tốt là thiết kế **người ta muốn mặc lại lần thứ hai** - và in ra đúng như bản duyệt.

Liên quan: `brand-identity` (logo, màu), `illustration-design` và `typography-lettering` (hình, chữ), `fashion-textile` (hoạ tiết vải, bộ sưu tập), `print-production` (màu, tệp in), `3d-design` và `photo-art-direction` (mockup, ảnh sản phẩm), `packaging-design` (bao gói), `sticker-emoji-pack`.

## Quy trình

1. **Hỏi**: ai mặc, dịp gì (đồng phục mặc hằng ngày, sự kiện một lần, hàng bán); sản phẩm và chất vải, màu vải; **số lượng** và các size; ngân sách mỗi chiếc; hạn giao; đã có logo/ hình chưa; xưởng đã chọn chưa (xin bảng size, khổ in tối đa, phương pháp họ làm).
2. **Chọn phương pháp** theo số lượng, vải, độ chi tiết - `references/apparel-print-methods.md`. Phương pháp quyết định cách vẽ, nên chọn **trước** khi thiết kế.
3. **Thiết kế** hình, vị trí, cỡ - áo: `references/apparel-design-placement.md`; quần: `references/pants-printing.md`.
4. Ghi `order.json`, chạy `merchkit.py build` -> phiếu kỹ thuật; sửa theo cảnh báo.
5. **Mockup** để duyệt ý tưởng; chuẩn bị **tệp sản xuất** đúng yêu cầu xưởng.
6. **Duyệt mẫu thật**, rồi mới sản xuất loạt; kiểm hàng khi nhận - `references/merch-production.md`.

## Script

```bash
py scripts/merchkit.py check assets/order.example.json
py scripts/merchkit.py build assets/order.example.json --out out   # techpack.svg + spec.csv
py scripts/merchkit.py build assets/order.pants.example.json --out out-quan   # quần: jogger | shorts | leggings
py scripts/merchkit.py run --qty 120 --ratio "S:1,M:3,L:3,XL:2,2XL:1"
py scripts/merchkit.py dpi --px 3600x4800 --cm 30x40
```

### `order.json` (cm)
```json
{
  "name": "Áo đồng phục",
  "product": "tee | polo | hoodie | tote | jogger | shorts | leggings",
  "fabric": "cotton 100% 220 gsm",
  "color": {"name": "Xanh rêu", "hex": "#2F4F3A"},
  "ref_size": "L",
  "size_chart": {"S": {"chest": 48, "length": 66}, "L": {"chest": 52, "length": 70}},
  "quantities": {"S": 12, "L": 36},
  "prints": [
    {"name": "Logo ngực trái", "position": "left-chest", "w": 8, "h": 3.2, "from_collar": 7,
     "method": "embroidery", "colors": ["#F4EFE2"], "min_text_mm": 6, "min_line_mm": 1.2, "file": "logo.png"}
  ],
  "care_label": "Thành phần, hướng dẫn giặt…"
}
```
- `size_chart`: `chest` là **ngang áo đo phẳng** (nửa vòng ngực), `length` dài áo; túi dùng `width`, `height`. Bỏ trống thì script dùng bảng mẫu và nhắc xin bảng thật.
- `position`: `left-chest, right-chest, center-chest, full-front, hem, nape, upper-back, full-back, sleeve-left, sleeve-right`; túi: `center, center-back`. Trái/ phải tính theo **người mặc**.
- `from_collar`: từ mép cổ tới đỉnh hình; `x_offset` lệch ngang; `w`, `h` cỡ hình.
- **Quần** (`jogger` = quần dài thun/ nỉ, `shorts`, `leggings`): `size_chart` dùng `waist` (cạp **đo phẳng**, chun ở trạng thái nghỉ), `length` (dài quần cả cạp), `thigh` (ngang đùi đo phẳng), `inseam` (dài đũng trong), `opening` (ngang gấu đo phẳng). `position`: `thigh-left/right` (đùi), `side-left/right` (dọc ống sát sườn), `shin-left/right` (ống dưới), `hem-left/right` (gấu), `back-pocket-left/right` (mông/ túi sau), `waistband-front/back` (cạp), `allover` (in tràn). Khoảng cách: `from_waist` từ **mép trên cạp** tới đỉnh hình, hoặc `from_hem` từ đáy hình tới gấu. Tuỳ chọn: `side_pockets`, `back_pocket`, `waistband_cm`, `stretch_pct` (độ giãn ngang khi mặc), `print_before_sew` (in trên mảnh rập trước khi may), `reads: "down|up"` cho chữ dọc. Mẫu: `assets/order.pants.example.json`.
- `method`: `screen` (in lụa), `dtf`, `dtg`, `embroidery` (thêu), `heat-vinyl` (decal ép nhiệt), `sublimation` (thăng hoa).
- `colors` màu mực/ chỉ (hex để soát tương phản; gửi xưởng kèm mã Pantone/ mã chỉ); `gradient: true` nếu có chuyển sắc; `min_line_mm`, `min_text_mm` nét mảnh nhất và chữ thấp nhất trong hình ở cỡ in thật; `file` tệp PNG/ JPEG để kiểm dpi và tỉ lệ.

### Script kiểm gì
- **Cỡ và vị trí**: hình không vừa **size nhỏ nhất trong đơn** (LỖI) hoặc chiếm > 70% bề ngang size đó; lớn hơn cỡ thường gặp của vị trí; quá sát/ quá xa cổ; sát lai; chạm túi hoodie; giữa ngực áo polo (nẹp cúc); các hình chồng nhau.
- **Quần**: hình không vừa mặt ống ở size nhỏ nhất (LỖI) hoặc chiếm > 62% mặt ống (cong theo chân, nhìn thẳng không thấy hết); hình ngang **vùng gối** (in dày dễ nứt/ bong); hình đùi sát **miệng túi sườn** hoặc quá sát cạp; hình dọc ống vắt qua **đường may sườn**, dài qua gối, thiếu hướng đọc; hình cao hơn **cạp** (LỖI), in/ thêu thường trên **cạp chun**; **vải co giãn** với in dày/ thêu, kèm cỡ hình sau khi giãn và cỡ nên thiết kế; mảng thêu lớn ở mông; **in tràn** không phải thăng hoa (LỖI), nhắc in theo rập từng size và lộ trắng khi giãn; ống quần may sẵn khó lồng bàn in.
- **Theo phương pháp**: in lụa > 6 màu, chuyển sắc, nét < 0,3 mm, số lượng < 30, lót trắng trên vải tối; thêu chữ < 5 mm, nét < 1 mm, mảng > 150 cm², vải mỏng, chuyển sắc; DTF mảng > 600 cm², chi tiết rời quá mảnh; DTG trên vải ít cotton; thăng hoa trên vải không phải polyester hoặc vải tối (LỖI); decal > 3 màu, nét < 1 mm.
- **Màu**: mực gần trùng màu vải.
- **Tệp**: dpi ở cỡ in thật (< 100 LỖI, < 200 cảnh báo), tỉ lệ tệp khác khung in, tệp ảnh điểm cho phương pháp cần vector.
- **Đơn hàng**: size không có trong bảng, thiếu chất vải, thiếu nhãn, nhắc duyệt mẫu size nhỏ nhất và lớn nhất.

## Giới hạn - nói rõ

- Bảng size mẫu, cỡ tối đa theo vị trí và ngưỡng theo phương pháp là **thông lệ phổ biến**; máy, khung, mực của mỗi xưởng khác nhau. **Thông số của xưởng bạn đặt mới là căn cứ** - hỏi trước khi chốt tệp.
- Dáng áo trong phiếu kỹ thuật ước lượng từ hai số đo (ngang, dài), dáng quần từ năm số đo phẳng (cạp, dài, đùi, đũng, gấu), vị trí gối là ước lượng; dùng để chỉ **vị trí và cỡ hình**, không phải rập may hay bản vẽ phom dáng. In tràn quần cần **rập thật của xưởng** - script không sinh rập.
- Script không nhìn vào nội dung hình: nét mảnh, chữ nhỏ, chuyển sắc là số **bạn khai**. Không kiểm màu in thật (màu hex trên màn hình khác mực trên vải).
- Không đưa giá: giá in phụ thuộc xưởng, thời điểm, số lượng - xin báo giá thật.
- Ghi nhãn hàng hoá, bản quyền hình ảnh/ nhân vật/ logo đội bóng, quyền hình ảnh cá nhân: thông tin chung, không phải tư vấn pháp lý.
- Quần jean/ kaki/ quần tây (vải dệt thoi, có khoá kéo, ly, túi hộp) và váy chưa có dáng riêng trong script - dùng `jogger`/ `shorts` để chỉ vị trí rồi ghi chú thêm. Nón, cốc, bình nước… chưa có trong script; nguyên tắc ở `references/merch-production.md`.

## Kiểm trước khi gửi xưởng

- [ ] Phương pháp hợp với số lượng, chất vải và độ chi tiết của hình
- [ ] Cỡ hình đã thử trên size nhỏ nhất và lớn nhất (in giấy cỡ thật, ướm lên áo)
- [ ] Vị trí ghi bằng số: cách cổ (áo)/ cách mép trên cạp hoặc gấu (quần), cách đường giữa/ đường may sườn; trái/ phải theo người mặc
- [ ] Quần: hình tránh gối, miệng túi, đường may; vải co giãn đã thử kéo căng; đã chốt in trước hay sau khi may
- [ ] Nét mảnh nhất và chữ nhỏ nhất đạt ngưỡng của phương pháp
- [ ] Màu: mã Pantone/ mã chỉ cho từng màu; đủ tương phản trên màu vải thật
- [ ] Tệp: vector (chữ đã chuyển thành nét) hoặc ảnh 300 dpi ở cỡ in thật, nền trong suốt; mỗi vị trí một tệp, đặt tên rõ
- [ ] Phiếu kỹ thuật + mockup + bảng số lượng theo size đi kèm
- [ ] Nhãn cổ, nhãn giặt, bao gói đã quyết
- [ ] Hình, phông chữ, ảnh có quyền dùng cho mục đích thương mại
- [ ] Đã duyệt **mẫu thật**; thoả thuận dung sai vị trí, tỉ lệ lỗi, đổi trả, hạn giao

## Tài liệu tham khảo

- `references/apparel-print-methods.md` - so sánh in lụa, DTF, DTG, thêu, decal, thăng hoa; chọn theo số lượng - vải - hình; giới hạn và chuẩn bị tệp cho từng phương pháp
- `references/apparel-design-placement.md` - ý tưởng hình cho áo, vị trí và cỡ chuẩn, cỡ theo size, màu trên vải, chữ, đồng phục, mockup, phiếu kỹ thuật
- `references/pants-printing.md` - in/ thêu trên quần: loại quần và vải, vị trí và cỡ chuẩn, đo quần, in trước hay sau khi may, vải co giãn, cạp chun, in tràn thăng hoa theo rập, đồ bộ áo - quần đồng bộ, lỗi thường gặp
- `references/merch-production.md` - phôi áo và vải, bảng size và chia size, nhãn, vật phẩm khác (tote, nón, cốc…), bộ merch, đặt hàng, duyệt mẫu, kiểm hàng, bản quyền, lỗi thường gặp
