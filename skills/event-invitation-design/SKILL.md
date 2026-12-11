---
name: event-invitation-design
description: "Ấn phẩm sự kiện và lễ Tết, bản in và bản điện thoại: thiệp cưới, thiệp mời sinh nhật/ tất niên/ khai trương/ hội nghị, thiệp Tết/ Noel, bao lì xì, backdrop, bảng chào mừng, menu tiệc, bảng tên, văn phong Việt. Luôn dùng khi làm thiệp cưới, thiệp mời, lì xì, backdrop sự kiện."
---

# Event Invitation Design

Làm bộ ấn phẩm cho một sự kiện: nội dung đúng, đẹp, in được, và đồng bộ giữa các món. Skill nền: `design-foundations` (chữ, màu, bố cục). In ấn: **đọc `print-production`** trước khi xuất file in (bleed, màu, khuôn, nhà in). Ảnh số/story: `social-visual-design`. Chuyển động (e-card động): `motion-design`.

## Khi nào đọc file nào
- Chọn khổ, số mặt, nội dung bắt buộc và bố cục cho từng loại ấn phẩm (thiệp, backdrop, standee, menu, tag...): `references/formats.md`
- Viết chữ: lễ nghi cưới (vu quy/thành hôn/tân hôn), nhà trai nhà gái, ngày âm lịch, mẫu câu chúc, văn phong từng loại sự kiện: `references/vietnamese-copy.md`
- Dựng nhanh một thiệp có 2 mặt + bản điện thoại + xuất in: `assets/invite-template.html` (kèm `assets/fonts/` đã có đủ dấu tiếng Việt)
- Số đo, khổ, lề, màu in, khuôn: `../print-production` (cùng bộ skill)

## Quy trình (theo thứ tự)
1. **Brief gọn** (một lượt, thiếu mới hỏi): loại sự kiện; **chủ nhân và người nhận** (ai mời ai, thân mật hay trang trọng); ngày giờ (dương + âm nếu là lễ truyền thống), địa điểm đầy đủ; cần RSVP/quà/trang phục không; **bộ ấn phẩm** cần những món nào; số lượng in; ngân sách giấy/gia công; mood và màu mong muốn; có ảnh, logo, tên font sẵn không.
2. **Chốt nội dung trước, thiết kế sau.** Viết toàn bộ chữ vào một khối dữ liệu (như `EVENT` trong template), rồi đọc lại **từng ký tự** với brief: tên, ngày, thứ trong tuần, giờ, địa chỉ, SĐT. Ngày âm lịch **không tự tính**: ghi lại cho người dùng kiểm tra.
3. **Định hướng một ý chính**: một hình/hoạ tiết đặc trưng xuyên suốt (khung vòm, nét xoắn, cành hoa, con giáp...) dùng lặp lại ở mọi món. Không rải trang trí. Xem "Hệ thống bộ ấn phẩm" bên dưới.
4. **Chọn hệ thiết kế**: 2 font (display/chữ viết tay + serif hoặc sans thông tin), 3 màu chủ đạo + 1 nhấn, quy ước phân cấp. Font phải có subset `vietnamese` (Great Vibes, Playfair Display, Be Vietnam Pro, Allura, Pinyon Script, Corinthia... đã được kiểm); **kiểm bằng "Ắ Ệ Ữ Ợ Ẳ"** trước khi chốt, đặc biệt chữ viết tay.
5. **Dựng mặt trước trước, rồi mặt sau, rồi bản điện thoại.** Mỗi bản đủ độc lập: người xem điện thoại phải đọc được ngày, giờ, địa điểm, cách đi.
6. **Xuất**: bản in theo `print-production` (PDF 3 mm bleed, PNG 300 dpi, khuôn); bản điện thoại 1080 x 1920 hoặc 1080 x 1350; ảnh vuông cho chat 1080 x 1080.
7. **Review** (xem checklist), rồi viết **ghi chú cho nhà in** (mẫu ở `print-production/references/prepress-checklist.md`). Đề nghị **in thử một bản** trước khi in cả lô, nhất là thiệp có ép kim.

## Nguyên tắc cốt lõi
- **Người đọc cần 5 thứ, theo thứ tự**: *ai mời* / *việc gì* / *khi nào* / *ở đâu* / *làm gì tiếp* (phản hồi, đi thế nào). Nếu thiếu một, thiệp hỏng bất kể đẹp đến đâu.
- **Phân cấp bằng cỡ và độ đậm, không bằng màu loè loẹt**: tên/tiêu đề lớn nhất -> ngày -> địa điểm -> chi tiết nhỏ. Tối đa 3 cấp cỡ chữ chính; dòng nhỏ (nhãn, thông tin phụ) >= 7 pt khi in.
- **Một điểm nhấn kim loại hoặc đặc biệt** (ép kim, UV): chọn chỗ đáng giá nhất (tên, khung, con dấu), không rải khắp thiệp. Tách lớp riêng.
- **Lễ truyền thống = trang trọng, kiệm, cân đối.** Căn giữa hợp với thiệp cưới, nhưng phá nhịp bằng một khối lệch (cột ngày, hai cột nhà trai/gái, lịch nhỏ).
- **Chữ viết tay (script)** chỉ dùng cho tên/ lời chào lớn, >= 28 pt, không viết hoa toàn bộ; không dùng cho thông tin.
- **Mặt sau là nơi thông tin phụ** (hai họ, lịch, bản đồ, RSVP, dòng chấm viết tên khách, lời cảm ơn). Không nhồi mặt trước.
- **Văn phong và xưng hô đúng** theo `references/vietnamese-copy.md`: đừng dùng "bạn" cho thiệp cưới của trưởng bối; đừng viết "Quý khách" cho thiệp sinh nhật bạn bè.
- **Nội dung nhạy cảm** (tên người, quan hệ, địa chỉ, SĐT): dùng đúng như người dùng cung cấp; dữ liệu mẫu phải ghi rõ "mẫu"; không tự bịa tên thật.
- **Không dùng ảnh/biểu tượng bản quyền của bên thứ ba**; hoa lá, hoạ tiết tự vẽ bằng SVG hoặc ảnh người dùng cung cấp.

## Hệ thống bộ ấn phẩm
Một sự kiện thường có nhiều món. Giữ **cố định**: bảng màu, 2 font, hoạ tiết đặc trưng, hệ lề, kiểu nhãn nhỏ, vị trí logo/monogram. Chỉ đổi: kích thước, mật độ chữ, vị trí hoạ tiết.
| Cấp | Món | Vai trò |
|---|---|---|
| 1 (bắt buộc) | Thiệp mời / bao lì xì | Thông tin chính, đồ mang về |
| 2 | Bản điện thoại (e-invite), ảnh chia sẻ | Gửi nhanh, nhắc lại |
| 3 | Backdrop, standee, bảng chào mừng, sơ đồ bàn | Không gian sự kiện, chụp ảnh |
| 4 | Menu, thẻ tên, tag quà, thiệp cảm ơn, tem niêm phong | Chi tiết trải nghiệm |
Làm cấp 1-2 xong rồi mới mở rộng. Mỗi món mới kiểm tra: đặt cạnh thiệp có nhận ra cùng bộ không (đưa 3 món cạnh nhau, nheo mắt xem).

## Loại sự kiện (gợi ý nhanh)
- **Cưới**: kem/xô thơm/vàng kim; vòm cửa, hoa vẽ nét; chữ viết tay cho tên + serif cho thông tin; bản in 127 x 178 hoặc 105 x 148; thêm mặt sau hai họ + lịch.
- **Lì xì Tết**: đỏ son/vàng/hồng đào/ngọc lục; con giáp + hoa mai/đào, câu chúc ngắn 2 dòng; khổ 90 x 170 (thành phẩm), có khuôn cắt gấp; ép kim vàng ở nhãn và con dấu. Mẫu: `examples/li-xi-2027/` trong repo.
- **Sinh nhật/baby shower/đầy tháng**: màu tươi, hoạ tiết chủ đề, chữ vui; khổ vuông 140 hoặc 150; nhấn lớn vào tuổi/tên bé.
- **Tất niên/gala/khai trương/hội nghị**: nhận diện doanh nghiệp, tiêu đề đậm, lịch trình, dress code, QR check-in; backdrop 3000-6000 x 2000-2500 mm.
- **Noel/Tết dương/lễ hội**: một hoạ tiết mùa (tuyết, cây thông, đèn, pháo hoa), nền đậm, chữ sáng; cẩn thận độ tương phản của chữ vàng.

## Xuất file
Dùng script của `print-production` với template:
```
py ../print-production/scripts/render_print.py thiep.html --trim 127x178 --views front,back --name thiep
```
- Bản điện thoại: mở `thiep.html?view=mobile` ở viewport 1080x1920 và chụp (hoặc `py ../../tools/design.py export` nếu dùng engine Scene).
- Xem khung cắt/an toàn: thêm `--debug`.
- Quy đổi: 1 mm = 3,78 CSS px; 9 pt = 12 px.

## Checklist trước khi giao
- [ ] **5 thứ** có đủ: ai mời / việc gì / khi nào / ở đâu / làm gì tiếp.
- [ ] Tên, ngày, thứ, giờ, địa chỉ, SĐT khớp brief **từng ký tự**; thứ khớp ngày; ngày âm đã được người dùng xác nhận.
- [ ] Dấu tiếng Việt đúng và không bị cắt, kể cả chữ viết tay (soi ở 100%, 300 dpi).
- [ ] Xưng hô và văn phong đúng với người mời và người nhận.
- [ ] Phân cấp đọc được khi thu nhỏ còn 300 px rộng: tên -> ngày -> nơi.
- [ ] Chữ nhỏ >= 7 pt khi in (>= 8 pt nếu đảo màu); tương phản >= 4,5:1.
- [ ] Mọi món trong bộ cùng một hệ (màu, font, hoạ tiết); đặt cạnh nhau nhận ra một bộ.
- [ ] Khuôn, bleed, vùng an toàn, lớp ép kim/UV theo `print-production`; có ghi chú nhà in và khuyến nghị in thử.
- [ ] Bản điện thoại độc lập đọc được; có cách phản hồi/đường đi nếu cần.
- [ ] Không còn dữ liệu mẫu hoặc placeholder; nếu người dùng chưa cho thông tin thật, đánh dấu rõ chỗ cần điền.
