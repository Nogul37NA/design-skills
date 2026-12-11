---
name: photo-art-direction
description: "Chỉ đạo buổi chụp ảnh thương mại: concept, moodboard, brief cho nhiếp ảnh gia, shot list, call sheet, sơ đồ đèn, ánh sáng theo chất liệu, ảnh sản phẩm/ TMĐT, lookbook, chọn ảnh qua contact sheet, model release. Luôn dùng khi lên kế hoạch buổi chụp, art direction cho ảnh."
---

# Photo Art Direction

Chỉ đạo hình ảnh là biến mục tiêu truyền thông thành **những bức ảnh cụ thể chụp được trong một ngày**: biết chụp gì, cho kênh nào, theo tinh thần nào, ai làm gì, và giao ra sao. Ảnh tốt nhất là ảnh đã được nghĩ kỹ trước khi bấm máy. Dùng cùng: `design-foundations` (bố cục, màu), `brand-identity` (tinh thần thương hiệu), `art-direction-fine-art` (concept, moodboard nghệ thuật), `social-visual-design` (kích thước kênh, chữ trên ảnh), `packaging-design` (sản phẩm cần chụp), `3d-design` (khi không chụp được thì dựng 3D), `video-storyboard` (khi buổi chụp kèm quay), `print-production` (ảnh in).

## Khi nào đọc file nào
- Concept, moodboard, brief cho nhiếp ảnh gia, casting, stylist, địa điểm, shot list, ngân sách, chỉ đạo tại buổi chụp: `references/brief-and-shoot.md`
- Ánh sáng (chất lượng, hướng, tỉ lệ, kiểu đèn chân dung, đèn theo chất liệu sản phẩm), ống kính, góc, bố cục, màu và cân trắng: `references/light-and-camera.md`
- Chọn ảnh, hướng dẫn hậu kỳ, chỉnh màu nhất quán, quy cách giao theo kênh, đặt tên, metadata, quyền sử dụng, model release, ảnh AI: `references/post-and-delivery.md`
- Công cụ: `scripts/photo.py`; mẫu: `assets/shoot.example.json` (call sheet), `assets/light.example.json` (sơ đồ đèn)

## Quy trình
1. **Mục tiêu và đầu ra** (thiếu mới hỏi): ảnh dùng ở đâu (trang sản phẩm, Shopee, Instagram, banner, in), bao nhiêu ảnh, tỉ lệ nào, hạn giao, ngân sách, có người mẫu không, chụp ở studio hay địa điểm?
2. **Concept một câu + moodboard**: tinh thần ("ấm, tĩnh, thủ công"), ánh sáng, bảng màu, chất liệu, cách tạo dáng; 8-15 ảnh tham khảo kèm **lý do chọn** từng ảnh (lấy ánh sáng của ảnh này, màu của ảnh kia). Ảnh tham khảo để định hướng, không sao chép bố cục của tác giả khác.
3. **Shot list**: mỗi shot = mô tả, tỉ lệ khung, ống kính/ góc, ánh sáng, đạo cụ, kênh dùng, thời gian, ưu tiên (bắt buộc/ nếu kịp). Chụp rộng hơn để cắt nhiều kênh từ một ảnh (4:5 -> 1:1, 3:2 -> 16:9).
4. **Call sheet**: `py scripts/photo.py callsheet shoot.json --out out --pdf` - lịch, đoàn, địa điểm, thiết bị, giao ảnh, đồng ý hình ảnh; lint báo thiếu tỉ lệ/ kênh, quá giờ, thiếu model release.
5. **Sơ đồ đèn** cho shot quan trọng: `py scripts/photo.py diagram light.json --out light.svg --png` - gửi trước cho nhiếp ảnh gia/ trợ lý.
6. **Tại buổi chụp**: cân màu bằng thẻ xám, chụp nối máy (tethering) lên màn hình đã cân màu, duyệt shot đầu tiên với khách, đánh dấu xong từng shot; sao lưu thẻ nhớ 2 bản trước khi xoá.
7. **Chọn ảnh**: `py scripts/photo.py contact thu_muc --out out --ratios 1:1,4:5,9:16 --png` - xem khung cắt từng kênh; chọn theo shot list, không theo cảm hứng.
8. **Hậu kỳ và giao**: hướng dẫn retouch (giữ thật), chỉnh màu nhất quán cả bộ; `py scripts/photo.py check out/*.jpg --ratio 4:5 --min-long 2000 --srgb` rồi `strip` gỡ GPS/ metadata trước khi gửi ra ngoài.

## Nguyên tắc cốt lõi
- **Bắt đầu từ nơi ảnh được xem**: ảnh Shopee 1:1 nhỏ trên điện thoại cần sản phẩm to, rõ; banner web cần khoảng trống cho chữ; ảnh in cần độ phân giải.
- **Một bộ ảnh, một ngôn ngữ**: cùng hướng sáng, nhiệt độ màu, độ tương phản, góc máy, cách chỉnh màu - nhìn cả lưới thấy cùng một thương hiệu.
- **Ánh sáng là quyết định lớn nhất**: chọn chất lượng (mềm/ cứng), hướng và tỉ lệ sáng trước, rồi mới chọn đạo cụ.
- **Sản phẩm là nhân vật chính**: sắc nét, đúng màu thật, nhãn đọc được, không bị đạo cụ lấn; màu sai trong ảnh bán hàng là lý do trả hàng.
- **Tỉ lệ thật và tôn trọng người trong ảnh**: retouch xoá khuyết điểm tạm thời (mụn, xơ vải, bụi), không biến đổi cơ thể/ sản phẩm khác sự thật; ảnh trẻ em, người thật cần đồng ý bằng văn bản.
- **Chuẩn bị nhiều hơn chụp**: shot list ưu tiên, kế hoạch dự phòng (trời mưa, người mẫu đến muộn), đạo cụ dư.
- **Chụp cho hậu kỳ**: RAW, phơi sáng đúng, thẻ xám đầu mỗi set, khung rộng hơn thành phẩm, ảnh nền trống (clean plate) khi cần ghép.
- **Quyền rõ ràng**: ai sở hữu ảnh, dùng ở đâu, bao lâu, có được chỉnh/ cắt không - ghi trong hợp đồng; người mẫu ký model release; địa điểm có phép chụp.
- **Metadata không lộ thông tin**: gỡ GPS và thông tin máy trước khi đăng/ gửi; giữ hồ sơ màu sRGB.

## Công cụ (`scripts/photo.py`, chỉ thư viện chuẩn)
```
py scripts/photo.py callsheet assets/shoot.example.json --out out --pdf
py scripts/photo.py diagram   assets/light.example.json --out out/light.svg --png
py scripts/photo.py contact   thu_muc_anh --out out --ratios 1:1,4:5,9:16 --cols 4 --png
py scripts/photo.py check     out/*.jpg --ratio 4:5 --min-long 2000 --max-kb 800 --srgb [--print 210x297] [--credit]
py scripts/photo.py strip     out/*.jpg --out sach/
```
- **callsheet**: HTML A4 ngang (trang 1: địa điểm, định hướng + bảng màu + ảnh tham khảo, lịch trình, đoàn, thiết bị, giao ảnh, đồng ý hình ảnh; trang 2: shot list có ô đánh dấu) -> PDF; xuất kèm `shotlist.csv` cho bảng tính. Lint: thiếu mô tả/ tỉ lệ/ kênh, trùng id, tổng thời gian vượt lịch, có người mà chưa có model release, có trẻ em, chưa có phép địa điểm, số điện thoại cá nhân.
- **diagram**: chủ thể ở giữa, máy ảnh, đèn theo góc (0 = phía máy, âm = trái máy, 180 = sau chủ thể) và khoảng cách mét; tản sáng `softbox, octa, stripbox, umbrella, beauty_dish, bare, grid, fresnel, led, window, sun`; tấm `reflector, flag, scrim`; phông nền; vòng mét; chú giải vai trò/ công suất; tự co khung.
- **check**: JPEG/ PNG - kích thước (theo cờ xoay EXIF), tỉ lệ, MP, dung lượng, hồ sơ màu ICC (tên), ppi in theo khổ mm, máy/ ống/ thông số chụp, GPS, tác giả/ bản quyền. Mã thoát 1 khi có LỖI.
- **strip**: gỡ EXIF, XMP, IPTC, ghi chú (JPEG) và eXIf/ text (PNG), **giữ ICC**; cảnh báo khi ảnh dựa vào cờ xoay EXIF. Không nén lại ảnh (không mất chất lượng).
- **contact**: lưới ảnh nền tối, tên file, kích thước, thông số, khung cắt giữa cho từng tỉ lệ kênh, ô chấm sao để duyệt.
- PDF/ PNG cần Microsoft Edge + `py -m pip install playwright`.

## Checklist trước khi giao
- [ ] Mỗi ảnh trả lời một shot trong shot list; đủ shot bắt buộc; đủ tỉ lệ cho từng kênh.
- [ ] Cả bộ nhất quán ánh sáng, màu, góc; sản phẩm đúng màu thật (so mẫu dưới đèn chuẩn), sắc nét, nhãn đọc được.
- [ ] Retouch giữ thật: không đổi dáng người, không làm sản phẩm khác thực tế; bụi/ xơ/ vết keo đã sạch.
- [ ] Quy cách: sRGB cho web, kích thước/ dung lượng theo kênh, ppi đủ cho in; đặt tên thống nhất; `check` không LỖI.
- [ ] Đã gỡ GPS/ metadata thừa (`strip`); có tác giả/ bản quyền nếu cần.
- [ ] Model release, phép địa điểm, phạm vi quyền sử dụng đã ghi; ảnh AI/ ghép được ghi rõ khi cần.
