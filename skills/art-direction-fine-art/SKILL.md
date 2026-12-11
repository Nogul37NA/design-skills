---
name: art-direction-fine-art
description: "Chỉ đạo nghệ thuật và sáng tác mỹ thuật: concept, mood board, ngôn ngữ thị giác, series tác phẩm, generative art bằng code, mỹ thuật Việt (Đông Hồ, sơn mài, thư pháp), artist statement, poster triển lãm, in giclée. Luôn dùng khi làm tranh, tác phẩm nghệ thuật, triển lãm, art direction, generative art."
---

# Art Direction & Fine Art

Nghệ thuật khác thiết kế ứng dụng ở chỗ **ý tưởng và cảm xúc đến trước công năng**. Skill này giúp: (1) chỉ đạo nghệ thuật cho một dự án hoặc loạt tác phẩm, (2) sáng tác tranh/ấn phẩm nghệ thuật dạng vector/generative, (3) trình bày và phê bình tác phẩm. Skill nền: `design-foundations` (quy trình, chấm). Minh hoạ ứng dụng/ nhân vật: `illustration-design`. Pixel: `pixel-art-design`. In ấn nghệ thuật: `print-production`.

## Khi nào đọc file nào
- Phát triển concept, ngôn ngữ thị giác, mood board, series, art direction cho dự án, cách phản hồi: `references/art-direction.md`
- Lý thuyết bố cục, giá trị, màu, Gestalt, trường phái làm kho từ vựng: `references/composition-theory.md`
- Generative art (thuật toán, thông số, chọn lọc) và mỹ thuật Việt (chất liệu, hoạ tiết, thư pháp, cách diễn giải hiện đại): `references/generative-and-vietnamese-art.md`
- Trình bày: artist statement, chú thích tác phẩm, art poster, in giclée, đóng khung, triển lãm: `references/presentation.md`
- Công cụ: `scripts/genart.py` (flow, truchet, ridges, pack, phyllo, palette, guides)
- Poster nghệ thuật A3 in được (tranh làm chủ, chữ phụ): `assets/art-poster-template.html` + tranh mẫu `assets/art-example.svg`; xuất bằng `print-production/scripts/render_print.py`

## Quy trình (theo thứ tự)
1. **Brief gọn** (một lượt, thiếu mới hỏi): mục đích (tác phẩm riêng, poster, bộ sưu tập, bìa, triển lãm, dự án thương hiệu có chất nghệ thuật); **chủ đề/cảm xúc** (một từ cũng được); chất liệu hoặc "giọng" mong muốn (tranh vector, generative, hoạ tiết dân gian, trừu tượng...); kích thước/ đích in; số tác phẩm (một hay loạt); điều **không** muốn.
2. **Concept một câu**: "Về [điều gì] bằng [cách nhìn/ thủ pháp] để người xem cảm thấy [điều gì]". Không có câu này thì mọi lựa chọn hình ảnh sau chỉ là trang trí.
3. **Ngôn ngữ thị giác** (`art-direction.md`): bảng màu (5-7), kiểu nét/ khối, chất liệu/ texture, quy tắc bố cục, tỉ lệ khoảng trống; viết thành bảng một trang.
4. **Mood board**: 6-12 mục tham chiếu (màu, hình, chất liệu, bố cục); với skill này, mô tả bằng chữ + bảng màu + phác bằng `genart.py`; người dùng bổ sung ảnh thật. Luôn lấy cảm hứng ở **nguyên tắc**, không chép tác phẩm cụ thể.
5. **Thử nhanh nhiều biến thể**: `genart.py` đổi `--seed`/thông số; hoặc 3-4 bố cục thumbnail khác nhau. Chọn 1-2 hướng, bỏ phần còn lại một cách có lý do.
6. **Phát triển và chốt**: chỉnh bố cục (`guides` để kiểm 1/3, tỉ lệ vàng, đường chéo), giá trị (ảnh xám), màu (`palette`), mật độ chi tiết. Đặt **một điểm nhìn đầu tiên** và các vùng nghỉ.
7. **Series** (nếu có): cố định ngôn ngữ thị giác, đổi một biến; đặt các tác phẩm cạnh nhau kiểm nhịp và sự thống nhất.
8. **Phê bình và trình bày**: chấm bằng checklist, viết artist statement ngắn và chú thích; chọn cách in/ đóng khung (`presentation.md`).

## Nguyên tắc cốt lõi
- **Ý trước kỹ thuật.** Tác phẩm đẹp mà không nói gì chỉ là hoạ tiết. Nói được concept trong một câu, và mọi quyết định (màu, nét, bố cục) phục vụ câu đó.
- **Hạn chế tạo phong cách.** Ít màu, ít kiểu nét, một chất liệu; nghệ thuật mạnh nhờ quyết định và lựa chọn, không nhờ thêm.
- **Giá trị (sáng-tối) mang bố cục; màu mang cảm xúc.** Kiểm ảnh xám; sau đó mới tinh chỉnh sắc.
- **Một điểm nhìn đầu tiên + vùng nghỉ.** Mọi nơi đều chi tiết = không nơi nào được nhìn.
- **Khoảng trống là thành phần.** Chừa chỗ thở; âm bản (negative space) dẫn mắt.
- **Nhịp và biến đổi**: lặp lại tạo trật tự; phá lặp tạo sống động (một yếu tố khác biệt trong cái giống nhau).
- **Generative = tác giả chọn luật và chọn lọc.** Thuật toán sinh ra nhiều; con người chọn, chỉnh thông số, cắt, đặt bố cục. Ghi seed và thông số để tái lập.
- **Tôn trọng văn hoá**: mỹ thuật dân gian, tôn giáo, lịch sử dùng với hiểu biết và ghi nguồn cảm hứng; diễn giải, không bắt chước máy móc, không biếm hoạ biểu tượng thiêng liêng.
- **Bản quyền**: không sao chép tác phẩm cụ thể, không "theo phong cách của nghệ sĩ còn sống để thay thế họ"; học từ nguyên tắc (màu, nhịp, bố cục), tạo tác phẩm mới. Palette và thuật toán công khai dùng được.
- **Thành thật về khả năng**: skill dựng được tranh vector, generative, hoạ tiết, poster nghệ thuật; sơn dầu, màu nước, tranh sơn mài thật, điêu khắc cần nghệ nhân/ chất liệu thật: đưa ra thiết kế, bản phác và hướng dẫn, không giả làm bản gốc.
- **Không hứa giá trị nghệ thuật/ đầu tư**: không đưa ra lời khuyên định giá tác phẩm hay đầu tư.

## Công cụ (`scripts/genart.py`)
```
py scripts/genart.py flow    --seed 7 --colors "#9c4f1e,#d98e4a,#2f3b2c" --out dong-chay.svg --png
py scripts/genart.py truchet --seed 3 --cols 14 --bg "#3f6a9a" --colors "#1f3a5f,#f6f4ee" --out truchet.svg
py scripts/genart.py ridges  --seed 5 --bg "#1c1b19" --colors "#f2efe8" --rows 40 --out nui.svg
py scripts/genart.py pack    --seed 2 --colors "#b23a2e,#e2b93b,#2e4a6b" --out vong.svg
py scripts/genart.py phyllo  --n 1200 --bg "#1a1512" --colors "#7a1f1a,#c9a24b" --out huongduong.svg
py scripts/genart.py palette "#b13e53" --scheme split      # analogous|complement|triad|split|tetrad|mono
py scripts/genart.py palette --named dong-ho               # dong-ho | son-mai | cham | thuy-mac | hoang-hon | rung
py scripts/genart.py guides --w 1600 --h 1000 --out luoi.svg
```
- Cùng `--seed` + tham số = cùng tranh; đổi seed để thử; ghi seed vào tên file tác phẩm được chọn.
- Kết quả là SVG (vector, co giãn khổ lớn); `--png` xuất ảnh; để in lớn, dùng SVG/PDF vector qua `print-production`.
- Bảng màu `--named` (Đông Hồ, sơn mài, chàm, thuỷ mặc...) là **gần đúng, gợi ý**; chất liệu thật khác.

## Checklist trước khi giao
- [ ] Concept nói được trong một câu; ngôn ngữ thị giác viết rõ (màu, nét, chất liệu, bố cục).
- [ ] Một điểm nhìn đầu tiên rõ; có vùng nghỉ và khoảng trống chủ ý.
- [ ] Ảnh xám vẫn đọc được; giá trị đủ ba mức; tương phản ở chủ thể.
- [ ] Palette giới hạn (<= 7), có vai trò; không màu lạc.
- [ ] Series: cùng ngôn ngữ, đổi một biến; đặt cạnh nhau thấy là bộ.
- [ ] Generative: ghi seed + thông số; đã chọn lọc từ nhiều biến thể; không chi tiết thừa.
- [ ] Không sao chép tác phẩm/ phong cách nghệ sĩ cụ thể; nguồn cảm hứng văn hoá được tôn trọng và ghi chú.
- [ ] Đích in/ trưng bày đã tính (kích thước, độ phân giải, chất liệu giấy, bleed theo `print-production`).
- [ ] Artist statement và chú thích đúng sự thật, không bịa quá trình/ chất liệu/ giải thưởng.
- [ ] Giao SVG nguồn + PNG + ghi chú (seed, palette, thông số) và, nếu có, khuôn/ hướng dẫn in.
