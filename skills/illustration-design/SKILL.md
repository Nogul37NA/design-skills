---
name: illustration-design
description: "Minh hoạ vector SVG: cảnh, vật thể, minh hoạ cho web/ sách/ bao bì/ social, họa tiết lặp liền mạch, sticker đơn lẻ; phong cách (phẳng, hình học, nét), màu, bố cục; xuất PNG. Luôn dùng khi vẽ minh hoạ, illustration, hình vẽ SVG, pattern. Nhân vật/ mascot có hồ sơ thì dùng character-design."
---

# Illustration Design

Minh hoạ = kể một ý bằng hình, nhất quán trong phong cách. Skill này dựng minh hoạ **vector SVG** viết bằng code (sạch, sửa được, co giãn mọi cỡ). Skill nền: `design-foundations`. Skill ứng dụng: `packaging-design`, `brand-identity`, `social-visual-design`, `event-invitation-design`. Pixel art có skill riêng: `pixel-art-design`. Ảnh AI/ảnh chụp: `social-visual-design/references/ai-image-prompts.md`.

## Khi nào đọc file nào
- Phong cách, hình khối, màu và giá trị, bố cục, nhân vật, chi tiết, lỗi hay gặp: `references/fundamentals.md`
- Dựng SVG bằng code (lớp, biến màu, tái sử dụng), bộ icon, họa tiết, mascot, sticker, xuất file, đề tài Việt, bản quyền: `references/production.md`
- Công cụ: `scripts/illu.py` (pattern, check, sticker, png); khung cảnh mẫu có lớp và biến màu: `assets/scene-template.svg`

## Quy trình (theo thứ tự)
1. **Brief gọn** (một lượt, thiếu mới hỏi): minh hoạ cái gì và **ý/cảm xúc** cần truyền; dùng ở đâu và kích thước (bao bì, web hero, bìa sách, sticker, icon); đối tượng; **phong cách tham chiếu** (3 ảnh/ từ khoá: phẳng, ấm, tối giản...); bảng màu thương hiệu (nếu có); nhân vật cố định hay mới; bao nhiêu hình trong bộ.
2. **Chốt phong cách trong 1 câu + 3 quy tắc**: ví dụ "phẳng ấm, không nét viền, bóng một mảng, bo tròn góc" (`fundamentals.md`, mục Phong cách). Mọi hình sau tuân theo; đây là chìa khoá nhất quán.
3. **Palette** 5-8 màu có vai trò (nền, chủ thể, nhấn, bóng, sáng, ink); giá trị (sáng-tối) quyết định hơn sắc.
4. **Phác thô bằng khối** (hình cơ bản): silhouette đọc được ở màu đen đặc; thử 2-3 bố cục (thumbnail) rồi chọn.
5. **Dựng SVG theo lớp** (`production.md`): `<g id="...">` từ xa tới gần, `viewBox` rõ, màu dùng class/biến CSS để đổi palette một chỗ. Bắt đầu từ `assets/scene-template.svg` khi là cảnh.
6. **Chi tiết sau cùng và ít**: thêm nét, hoa văn, ánh sáng; mỗi chi tiết phải phục vụ ý chính. Dừng sớm hơn bạn nghĩ.
7. **Kiểm**: `py scripts/illu.py check hinh.svg` (số màu, nét, ảnh raster, chữ, filter); xuất PNG và xem ở cỡ nhỏ nhất sẽ dùng và ở nền thật; nheo mắt xem hình còn đọc được không.
8. **Xuất và bàn giao**: SVG nguồn + PNG các cỡ (và sticker/pattern nếu có); ghi palette và quy tắc phong cách.

## Nguyên tắc cốt lõi
- **Một ý, một điểm nhìn đầu tiên.** Mỗi hình có chủ thể rõ, nền hỗ trợ không tranh. Hỏi: "người xem nhìn đâu trước, hiểu gì trong 2 giây?"
- **Hình khối đơn giản, silhouette mạnh.** Phức tạp hoá bằng chi tiết chỉ sau khi hình bóng đã đúng.
- **Giá trị (sáng-tối) trước màu.** Chuyển sang xám: hình vẫn đọc được thì màu mới đẹp. Ba mức giá trị cho một cảnh: sáng, giữa, tối; phân bổ chủ thể ở nơi tương phản cao nhất.
- **Hạn chế bằng quy tắc**: ít màu, ít độ dày nét, ít kiểu góc (bo tròn hay vuông, không trộn), cùng một hướng sáng. Quy tắc làm nên phong cách.
- **Nhân vật nhất quán**: cùng tỉ lệ đầu thân, cùng cách vẽ mắt/mũi/tay, cùng độ dày nét ở mọi hình. Lập bảng nhân vật (character sheet) trước khi làm nhiều cảnh.
- **Bố cục có kế hoạch**: quy tắc 1/3, đường dẫn mắt, lớp tiền-trung-hậu cảnh, khoảng thở; tránh đặt chủ thể chính sát mép khi không cố ý.
- **Vector sạch**: ít điểm neo, đường cong mượt, không phần tử ẩn, không ảnh raster nhúng; đặt tên lớp; `viewBox` luôn có; chữ chuyển outline khi giao.
- **Gradient, filter, bóng mờ dùng rất tiết chế**: nặng, in/xuất lệch giữa phần mềm; ưu tiên khối phẳng + vài lớp màu; texture (grain) đặt như lớp riêng và xuất bằng ảnh nếu cần.
- **Phù hợp đích dùng**: bao bì cần số màu giới hạn và nét dày đủ để in; icon cần rõ ở 16-32 px; sticker cần viền và hình đóng; web cần tải nhẹ (SVG < 100-300 KB).
- **Bản quyền và đạo đức**: không sao chép nhân vật có bản quyền (Disney, Sanrio...) hay "vẽ theo phong cách của một hoạ sĩ còn sống" để thay thế họ; lấy cảm hứng ở mức nguyên tắc (hình khối, màu), không chép chi tiết; nhân vật và hoạ tiết dân gian dùng tôn trọng nguồn gốc.
- **Nói rõ giới hạn**: SVG viết bằng code làm rất tốt minh hoạ phẳng/hình học/họa tiết; tranh sơn dầu, tả thực, nhân vật chi tiết cần hoạ sĩ hoặc ảnh. Nếu yêu cầu vượt khả năng, đề xuất phong cách đơn giản hoá thay vì làm kém.

## Công cụ (`scripts/illu.py`)
```
py scripts/illu.py pattern leaves --size 48 --bg "#fbf6ec" --c1 "#38b764" --c2 "#257179" --out la.svg --png
py scripts/illu.py check   hinh.svg
py scripts/illu.py sticker hinh.svg --margin 10 --out sticker.svg
py scripts/illu.py png     hinh.svg --width 1200 --out hinh.png
```
- `pattern`: dots, waves, scales (vảy/sóng), chevron, rings (vòng đồng tâm), leaves; tile liền mạch + bản xem lặp 4x4.
- `check`: kiểm viewBox, số màu, gradient/filter, ảnh raster, `<text>`, độ dày nét, id trùng.
- `sticker`: tạo viền trắng ngoài hình (tăng độ dày nét + tô trắng bản sao dưới hình).
- `png`: xuất PNG nền trong suốt bằng Microsoft Edge (cần `py -m pip install playwright`).

## Checklist trước khi giao
- [ ] Ý chính và điểm nhìn đầu tiên rõ; silhouette đọc được khi tô đen.
- [ ] Phong cách nhất quán (màu, nét, góc, nguồn sáng) giữa mọi hình trong bộ.
- [ ] Giá trị sáng-tối đúng: ảnh xám vẫn đọc được; chủ thể tương phản với nền.
- [ ] Palette <= 8 màu có vai trò; hợp thương hiệu/ngữ cảnh; chữ trên hình đạt tương phản.
- [ ] `illu.py check` không lỗi nặng; không ảnh raster; chữ đã outline; `viewBox` đúng; lớp có tên.
- [ ] Xem ở cỡ nhỏ nhất sẽ dùng và trên nền thật (sáng/tối).
- [ ] Hoạ tiết lặp: không thấy đường nối khi xếp; sticker: viền kín, không lõm vụn.
- [ ] Không sao chép tác phẩm/nhân vật có bản quyền; ghi nguồn nếu dùng tư liệu dân gian/ palette mở.
- [ ] Giao SVG nguồn + PNG các cỡ + ghi chú phong cách/palette.
