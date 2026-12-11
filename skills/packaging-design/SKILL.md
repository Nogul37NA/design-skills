---
name: packaging-design
description: "Bao bì sản phẩm: hộp giấy (hộp gài, âm dương, nam châm, hộp quà), bao lồng, túi giấy, nhãn chai/ lọ, tem, túi zip/ pouch, lon, ly; khuôn bế (dieline), thông tin bắt buộc trên nhãn Việt Nam, mã vạch, nhiều biến thể/ vị. Luôn dùng khi thiết kế bao bì, hộp, nhãn sản phẩm."
---

# Packaging Design

Bao bì là vật 3D phải làm việc: bảo vệ, bán hàng trên kệ, đúng luật nhãn, và sản xuất được. Skill nền: `design-foundations` (chữ, màu, bố cục) và **`print-production`** (bleed, màu in, gia công, gửi nhà in; đọc nó trước khi xuất file). Thiệp/lì xì là ấn phẩm sự kiện: xem `event-invitation-design`. Nhận diện thương hiệu tổng thể (logo, guideline) chưa có skill riêng; hỏi người dùng logo/màu/font sẵn có.

## Khi nào đọc file nào
- Chọn kiểu bao bì, kết cấu, tính kích thước từ sản phẩm, vật liệu, gia công: `references/structures.md`
- Nội dung bắt buộc trên nhãn Việt Nam, mã vạch, chữ tối thiểu, cảnh báo, nhóm hàng đặc biệt (thực phẩm, mỹ phẩm, thuốc): `references/labeling-vn.md`
- Bố cục các mặt, phân cấp trên kệ, hệ bao bì nhiều mùi/vị, màu và chất liệu truyền tải ngành hàng, lỗi hay gặp: `references/design-system.md`
- Sinh khuôn bế + khung nghệ thuật theo mm: `scripts/gen_dieline.py`
- Nhãn phẳng (tem sản phẩm) có đủ khối thông tin: `assets/label-template.html`
- Xuất file in, khuôn, ghi chú nhà in: `../print-production`

## Quy trình (theo thứ tự)
1. **Brief gọn** (một lượt, thiếu mới hỏi): sản phẩm và ngành (thực phẩm, mỹ phẩm, thời trang, quà, điện tử); **kích thước sản phẩm thật** (mm, cân nặng); kênh bán (kệ siêu thị, online, quà tặng); thương hiệu (logo, màu, font, giọng); đối tượng; số lượng; ngân sách/chất liệu; **thông tin pháp lý** phải in; có nhiều biến thể (mùi/vị/cỡ) không.
2. **Chọn kết cấu** theo `structures.md`: kiểu hộp/túi, vật liệu, độ dày; tính kích thước trong = sản phẩm + khoảng hở (thường +2 đến 3 mm mỗi chiều cho hộp giấy; hộp cứng/nam châm +1.5 mm).
3. **Sinh khuôn bằng script** (không vẽ khuôn bằng tay):
   ```
   py scripts/gen_dieline.py tuck   --w 60 --d 40 --h 120 --name hop
   py scripts/gen_dieline.py sleeve --w 70 --d 70 --h 90  --name bao-long
   py scripts/gen_dieline.py label  --dia 45 --h 80 --overlap 6 --name nhan-chai
   ```
   Ra `<name>_khuon.svg` (CUT/FOLD/NOTE) và `<name>_art.html` (mỗi mặt là khối `.panel` đúng toạ độ mm). Đưa khuôn cho nhà in **xác nhận** trước khi thiết kế tiếp; nhà in có khuôn riêng.
4. **Chốt nội dung** (chữ pháp lý, tên, định lượng, thành phần, mã vạch, QR) trước hết; kiểm tra với `labeling-vn.md`. Đây là việc quyết định mặt nào chứa gì.
5. **Thiết kế mặt trước trước** (mặt bán hàng, đọc được trong 2 giây), rồi mặt sau (thông tin), hông, nắp. Hệ thống hoá theo `design-system.md`. Hình trên nắp bị gấp ra sau/đáy phải **xoay đúng chiều** khi hộp đóng.
6. **Mockup**: dùng ảnh ghép phẳng (`_art.html` ở `?debug`) để soi, rồi gấp hộp giấy thật từ bản in nháp 1:1 (rẻ nhất, ra nhiều lỗi nhất). Cần ảnh 3D thì dùng Blender MCP hoặc mockup có sẵn của người dùng; **không** hứa ảnh render là bản in.
7. **Xuất in** bằng `print-production/scripts/render_print.py` (tờ trải phẳng, bleed 3 mm); kèm khuôn `.svg`, ghi chú nhà in, **mẫu trắng (dummy)** trước khi in lô.
8. **Chạy checklist** cuối file.

## Nguyên tắc cốt lõi
- **Mặt trước = hero, mặt sau = thông tin.** Mặt trước chỉ có: logo/thương hiệu, tên sản phẩm (và biến thể), một hình/biểu tượng đặc trưng, định lượng nhỏ. Không nhồi thành phần ở mặt trước.
- **Thử "3 giây trên kệ"**: thu nhỏ còn 1/3, nheo mắt: còn nhận ra thương hiệu, tên sản phẩm và biến thể? Nếu hai biến thể giống nhau, thất bại.
- **Biến thể cùng hệ**: cố định lưới, vị trí logo, kiểu chữ; chỉ đổi màu chủ đạo, hình/biểu tượng, tên vị/mùi. Mỗi biến thể có **mã màu riêng** nhận ra từ xa.
- **Tuân thủ nhãn pháp lý**: nội dung bắt buộc + cỡ chữ tối thiểu + vị trí; xem `labeling-vn.md` và **luôn nhắc người dùng kiểm tra với văn bản hiện hành/đơn vị tư vấn**: skill này không phải tư vấn pháp lý.
- **Kết cấu quyết định thiết kế**: nếp gấp, tai dán, dập ghim, lỗ treo, mép bế là ranh giới; chữ/hoa văn quan trọng cách >= 3 mm (nên 5 mm), không cắt ngang nếp gấp trừ khi cố ý liền mạch.
- **Chất liệu truyền ý nghĩa**: kraft = tự nhiên, giấy mỹ thuật = cao cấp, nhựa trong = nhìn thấy sản phẩm. Chọn chất liệu **trước** màu, vì kraft/mỹ thuật làm màu in sẫm và đục.
- **Tiết chế gia công**: một hiệu ứng đặc biệt (ép kim hoặc UV hoặc dập nổi) ở chỗ quan trọng nhất; tách lớp riêng, một màu.
- **Bền vững**: giảm lớp, ưu tiên giấy FSC, một chất liệu để dễ tái chế; hạn chế cán màng nhựa, nếu cần ghi hướng dẫn phân loại.
- **Chữ tiếng Việt**: dấu thanh trên chữ in hoa nhỏ rất dễ bít khi in: cỡ >= 7 pt, weight >= 500, line-height >= 1.25; soi bản in 300 dpi ở 100%.
- **Số liệu thật**: không tự bịa thành phần, hạn dùng, giấy phép, chứng nhận (Organic, Halal, HACCP...). Chưa có thì để ô trống đánh dấu "cần bổ sung".

## Xuất file
Khung `_art.html` đã đúng `@page` và `.sheet`. Thiết kế đặt trong `.panel`/`.safe`; nền và ảnh tràn đặt trong `.sheet` (sau các panel) để chạm bleed.
```
py ../print-production/scripts/render_print.py hop_art.html --trim 212x230 --views print --name hop
```
Giao: PDF in, khuôn SVG (CUT/FOLD), PNG kiểm tra, danh sách việc người dùng phải làm (in thử, duyệt màu, duyệt pháp lý).

## Checklist trước khi giao
- [ ] Kích thước sản phẩm thật đã đo; khoảng hở và độ dày giấy đã tính; nhà in xác nhận khuôn.
- [ ] Hệ đường CUT/FOLD đúng; tai dán, nắp gài, hướng chữ trên nắp đúng.
- [ ] Mặt trước đọc được trong 2 giây, thu nhỏ 1/3 vẫn nhận ra thương hiệu + sản phẩm + biến thể.
- [ ] Đủ nội dung bắt buộc, cỡ chữ >= 1,2 mm cao chữ (tối thiểu pháp lý), mã vạch >= 80% và đủ vùng trống; đã dặn người dùng kiểm tra pháp lý.
- [ ] Không bịa thành phần, chứng nhận, giấy phép; chỗ chưa có dữ liệu đánh dấu rõ.
- [ ] Dấu tiếng Việt đúng/không bị bít; chữ đảo >= 8 pt.
- [ ] Màu: bảng CMYK/Pantone mục tiêu, ghi chú ảnh hưởng của chất liệu; yêu cầu in thử.
- [ ] Gia công đặc biệt tách lớp (FOIL, SPOT_UV, EMBOSS), một màu, nét đủ dày.
- [ ] Đã gấp thử mẫu giấy 1:1 hoặc yêu cầu mẫu trắng (dummy).
- [ ] Ghi chú nhà in + tên file rõ ràng: `sanpham_khoMM_mat_v01.pdf`.
