---
name: print-production
description: "Chuẩn bị file in đúng kỹ thuật: khổ giấy, tràn lề 3 mm, vùng an toàn, 300 dpi, CMYK và RGB, màu đen in, Pantone, giấy và định lượng, gia công (cán màng, UV, ép kim, dập nổi, bế), kiểm PDF trước khi gửi nhà in. Luôn dùng khi chuẩn bị file in, gửi nhà in, preflight, kể cả câu hỏi nhanh về tràn lề, CMYK/ RGB, lớp ép kim/ UV/ bế."
---

# Print Production

Biến một thiết kế trên màn hình thành file in được: đúng khổ, đúng lề, đúng màu, có khuôn gia công, kèm ghi chú cho nhà in. Skill nền: `design-foundations` (chữ, màu, bố cục). Skill dùng skill này: `event-invitation-design` (thiệp, lì xì, backdrop). Ảnh số (social, web) không cần skill này, xem `social-visual-design`.

## Khi nào đọc file nào
- Cần số đo (khổ giấy, bleed, lề an toàn, chữ nhỏ nhất, dpi, mm sang px): `references/specs.md`
- Cần chọn giấy, định lượng, gia công (ép kim, UV, bế...) và chi phí tương đối: `references/finishing.md`
- Cần màu (RGB sang CMYK, đen in, màu pha, ép kim, in thử): `references/color-print.md`
- Chuẩn bị gửi nhà in, soát lỗi, viết ghi chú: `references/prepress-checklist.md`
- Làm khuôn cắt/gấp: `assets/dieline-template.svg`
- Xuất file: `scripts/render_print.py` (HTML sang PDF vector + PNG 300dpi, đo vùng an toàn)

## Quy trình (theo thứ tự)
1. **Hỏi 5 điều** (một lượt, thiếu mới hỏi): sản phẩm và **khổ thành phẩm** (mm); số mặt; số lượng và nhà in/công nghệ (offset, kỹ thuật số, in lụa, in UV); giấy và gia công dự kiến; có màu thương hiệu cần chuẩn không. Chưa biết nhà in thì giả định **offset/kỹ thuật số, tràn lề 3 mm, lề an toàn 5 mm** và ghi rõ giả định.
2. **Khai khổ** bằng mm trong CSS: `--trim` (thành phẩm), `--bleed` (3mm), `--safe` (5mm). Canvas = thành phẩm + 2 x bleed. Mọi tính toán dùng mm, không đoán px.
3. **Dựng thiết kế** với 3 vùng rõ ràng: nền/ảnh/hoa văn tràn ra hết bleed; chữ, logo, mã vạch nằm trong vùng an toàn; đường cắt/gấp chỉ ở khuôn, không in vào thiết kế.
4. **Màu và chữ**: theo `references/color-print.md` và bảng chữ tối thiểu ở `references/specs.md`. Chữ nhỏ trên nền màu: tăng cỡ và độ đậm, tránh nét mảnh.
5. **Làm khuôn** nếu sản phẩm có gấp/bế (lì xì, hộp, túi, thiệp gấp): copy `assets/dieline-template.svg`, ba lớp CUT (cắt), FOLD (gấp), NOTE (ghi chú, không in). Khuôn nằm riêng một trang/file, chồng khít lên hình in.
6. **Xuất**: `py scripts/render_print.py ...` (xem dưới). Mở PNG 300dpi ở 100% soi dấu tiếng Việt và mép; xem log đo vùng an toàn.
7. **Chạy checklist** `references/prepress-checklist.md`, viết **ghi chú cho nhà in** (mẫu cuối file checklist). Luôn khuyên **in thử** trước khi in số lượng lớn.

## Nguyên tắc cốt lõi
- **Trình duyệt chỉ ra RGB.** Không hứa màu in giống màn hình. Nói thẳng: nhờ nhà in chuyển CMYK và in thử, nhất là đỏ son, vàng, xanh ngọc, hồng pastel (hay ngả màu hoặc đục).
- **Tràn lề 3 mm là bắt buộc** với mọi thiết kế có nền màu/ảnh sát mép. Thiếu bleed thì dao cắt lệch sẽ lộ viền trắng.
- **Vùng an toàn 5 mm** (3 mm là tối thiểu tuyệt đối). Chữ nằm sát đường gấp: cách đường gấp thêm >= 3 mm mỗi bên.
- **Chữ là vector**: PDF giữ chữ dạng chữ, không rasterize. Font biến thiên (variable) khi xuất PDF từ Chrome bị nhúng dạng Type 3: dùng bản font tĩnh (static) cho file in, hoặc nhờ nhà in chấp nhận.
- **Ảnh**: >= 300 dpi ở kích thước in thật (ảnh in poster lớn xem từ xa: 150 dpi đủ). Ảnh nhỏ kéo lên là lỗi phổ biến nhất; kiểm tra bằng `px / (mm / 25.4)`.
- **Hiệu ứng đặc biệt (ép kim, UV, dập nổi)**: tách thành **lớp riêng, một màu, 100% đen**, đặt tên rõ (`FOIL_GOLD`, `SPOT_UV`); không dùng gradient trong lớp ép kim. Kim loại không có trong CMYK.
- **Khuôn bế**: đường cắt không có độ dày in; nét liền = cắt, nét đứt = gấp/cấn. Đừng để chữ/hoa văn quan trọng cắt qua đường gấp.
- **Số liệu thật**: tên, ngày, giá, SĐT lấy nguyên văn từ brief. In sai là in lại cả lô.

## Xuất file (tóm tắt)
Trang HTML có canvas cố định theo mm (xem cách khai ở `references/specs.md` mục "Khai khổ trong HTML"):
```
py scripts/render_print.py trang.html --trim 133x184 --bleed 3 --views front,back --name thiep
py scripts/render_print.py trang.html --trim 90x170 --bleed 3 --pdf-view print --name lixi --safe 5 --debug
```
- Mỗi `--views` x là một lần mở `trang.html?view=x` rồi chụp PNG 300dpi, cắt **đúng** số px = mm x 300 / 25.4 và ghi 300dpi vào file (cần ffmpeg).
- `--pdf-view print` (mặc định `print`): mở `?view=print` và in PDF đúng khổ `trim + 2 bleed`, mỗi mặt một trang, nền in đủ, chữ vector.
- `--safe 5`: đo từng khối chữ, báo mm tới mép cắt; dưới ngưỡng thì in cảnh báo.
- `--debug`: thêm `&debug` vào URL để trang vẽ khung cắt/an toàn (trang tự xử lý, xem `references/specs.md`).
- Cần: `py -m pip install playwright` (dùng Microsoft Edge có sẵn), ffmpeg trong PATH (hoặc `winget install Gyan.FFmpeg`).
- Chrome làm tròn khổ trang PDF khoảng 0,1 mm: chấp nhận được vì nằm trong bleed; đừng cố sửa.

## Ghi chú CMYK (tóm tắt)
Nếu cần PDF CMYK thật và máy có Ghostscript, lệnh ở `references/color-print.md`. Không có thì giao PDF RGB + bảng màu mục tiêu (CMYK gần đúng) + yêu cầu in thử. Tuyệt đối không "tự chuyển" ảnh sang CMYK bằng cách đổi mã màu CSS.

## Checklist trước khi giao
- [ ] Khổ thành phẩm, số mặt, số lượng khớp brief; ghi rõ đơn vị mm.
- [ ] Tràn lề 3 mm ở mọi mép có nền/ảnh; không có chi tiết quan trọng trong 5 mm sát mép.
- [ ] Ảnh >= 300 dpi ở kích thước in; không ảnh nhúng liên kết mất.
- [ ] Chữ >= cỡ tối thiểu; chữ trắng trên nền >= 8 pt, không nét mảnh; dấu tiếng Việt không bị cắt.
- [ ] Font nhúng đủ (hoặc chuyển outline); không rơi về font hệ thống.
- [ ] Màu: ghi rõ RGB/CMYK, màu quan trọng có mã Pantone/CMYK mục tiêu; đen in đúng loại.
- [ ] Lớp đặc biệt (ép kim/UV/bế) tách riêng, đặt tên, một màu.
- [ ] Khuôn cắt/gấp khít với hình in; chiều gấp và hướng chữ trên các nắp gấp đã đúng.
- [ ] Có ghi chú nhà in + khuyến nghị in thử; tên file rõ: `ten_khổ_mặt_v01.pdf`.
