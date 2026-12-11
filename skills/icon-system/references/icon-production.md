# Sản xuất và bàn giao icon

## SVG sạch
```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor"
     stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
  <path d="M3 12h18M14 5l7 7-7 7"/>
</svg>
```
- `viewBox="0 0 24 24"` đúng lưới; **không** `width`/ `height` cứng (để CSS quyết định), không `x`/ `y`.
- Màu: `currentColor` (hoặc `none`); không mã màu, không `opacity` tuỳ tiện.
- Thuộc tính nét đặt một lần trên `<svg>` cho bộ nét; bộ đặc dùng `fill="currentColor"`.
- Không `transform` (áp vào toạ độ), không `style` nội tuyến, không `<style>`, `class`, `id` thừa, không `<image>`, `<text>` (chuyển chữ thành đường nét), không bộ lọc; tránh mask/ clipPath/ chuyển màu.
- Gộp đường khi hợp lý; số làm tròn 2-3 chữ số thập phân; bỏ metadata, chú thích, thuộc tính của phần mềm vẽ.
- Bộ nét: quyết định một lần **giữ nét** (nhẹ, đổi độ dày bằng CSS được, nhưng một số nơi cần hình) hay **chuyển nét thành hình** (outline stroke: cần cho phông icon, một số công cụ Android/ iOS; không đổi độ dày được nữa). Giữ tệp nguồn dạng nét.
- Xuất từ phần mềm vẽ: tắt "responsive"/ giữ viewBox, không nhúng phông, không xuất khung nền; chạy công cụ tối ưu (SVGO hoặc `iconkit.py build`) rồi **xem lại hình** - tối ưu quá tay có thể làm méo.

## Đặt tên và từ khoá
- Tên theo **hình**, chữ thường, gạch ngang, tiếng Anh: `bell`, `arrow-right`, `map-pin`, `chevron-down`. Nghĩa thay đổi theo ngữ cảnh, hình thì không.
- Thứ tự: `đối-tượng[-bộ-phận][-biến-thể]`: `user-plus`, `bell-off`, `heart-filled`, `arrow-up-right`; cỡ ở thư mục hoặc hậu tố `-16`.
- Nhất quán từ vựng: chọn một trong `close`/ `x`, `trash`/ `delete`, `settings`/ `gear` và giữ.
- **Từ khoá** (tags) chứa nghĩa và từ đồng nghĩa, cả tiếng Việt: `bell` -> thông báo, chuông, nhắc, notification, alert. Người tìm gõ theo nghĩa.
- Tên là giao diện lập trình: đổi tên = thay đổi phá vỡ -> giữ bí danh và ghi chú ngừng dùng.

## Cách đưa icon vào sản phẩm
| Cách | Ưu | Lưu ý |
|---|---|---|
| SVG nội tuyến/ component (React, Vue, web component) | đổi màu, cỡ, nét bằng thuộc tính; chỉ đóng gói icon được dùng (tree-shaking) | chuẩn hiện nay cho ứng dụng web |
| Sprite `<symbol>` + `<use href="sprite.svg#i-home">` | một tệp, lưu bộ nhớ đệm, HTML gọn | tệp ngoài cần cùng nguồn gốc; không tree-shake |
| `<img src="home.svg">`/ CSS background | đơn giản | không theo `currentColor` |
| CSS `mask-image` + `background: currentColor` | đổi màu được với tệp ngoài | cần hỗ trợ mask; không có nội dung cho trình đọc màn hình |
| Phông icon | một tệp, dùng như chữ | lỗi khi phông không tải (hiện ô vuông), khó canh, tiếp cận kém, cần chuyển nét thành hình - hạn chế dùng mới |
| PNG | nơi không nhận SVG (email, một số ứng dụng) | xuất 1x, 2x, 3x; mất khả năng đổi màu |
- **iOS**: PDF/ SVG vector trong asset catalog (template image để nhuộm màu) hoặc SF Symbols tuỳ biến; **Android**: Vector Drawable (chuyển từ SVG - không hỗ trợ mọi tính năng SVG), nhuộm bằng tint. Cả hai: kiểm sau chuyển đổi.
- Email: PNG 2x có `alt` - xem `email-design`.

## Cỡ dùng và căn chỉnh
- Dùng đúng cỡ đã vẽ hoặc bội số: icon lưới 24 dùng ở 24 (hoặc 20/ 32 khi bộ chịu được); tránh cỡ lẻ (17, 22) gây mờ.
- Cạnh chữ: icon cao ≈ chiều cao dòng chữ hoặc bằng cỡ chữ x 1,25; canh giữa theo chiều cao chữ hoa/ chữ thường (thường dịch xuống ~0,125em); khoảng cách icon - chữ 4-8 px.
- `width: 1em; height: 1em` để icon theo cỡ chữ; `flex: none` để không bị bóp.
- **Vùng chạm** >= 44x44 px (hoặc 48 dp trên Android) dù hình chỉ 24 - thêm đệm trong nút.
- Màu: thừa hưởng màu chữ; tương phản icon mang nghĩa >= 3:1 với nền; trạng thái vô hiệu giảm tương phản nhưng vẫn thấy.
- Không kéo giãn, không đổi tỉ lệ, không thêm bóng/ viền tuỳ ý.

## Tiếp cận
- **Icon trang trí** (đã có chữ bên cạnh): `aria-hidden="true"`, không có `title`.
- **Nút chỉ có icon**: tên truy cập trên nút - `<button aria-label="Đóng">` hoặc chữ ẩn thị giác; icon bên trong `aria-hidden`.
- **Icon mang thông tin đứng một mình** (trạng thái): `role="img"` + `aria-label`, hoặc tốt hơn là thêm chữ.
- Chú giải khi rê chuột (tooltip) cho nút icon trên máy tính; trên cảm ứng không có rê chuột - nhãn chữ vẫn là cách chắc nhất.
- Không truyền nghĩa chỉ bằng màu (đỏ/ xanh): thêm hình khác nhau (dấu tích, dấu X, tam giác cảnh báo).
- Chế độ tương phản cao/ màu cưỡng bức: `currentColor` giúp icon đổi theo; kiểm lại.
- Hoạt ảnh icon: ngắn, có ý nghĩa, tắt theo `prefers-reduced-motion` - xem `motion-design`.

## Hiệu năng
- Một icon nét điển hình 200-600 byte; quá 2-3 KB là dấu hiệu chưa làm sạch hoặc quá phức tạp.
- Chỉ đóng gói icon được dùng; sprite lớn hàng trăm icon nên chia theo trang/ nhóm.
- Nội tuyến icon quan trọng trên màn hình đầu để khỏi nhấp nháy; phần còn lại tải sau.

## Phiên bản và phát hành
- Đánh phiên bản theo ngữ nghĩa: thêm icon = phụ; sửa hình nhỏ = vá; đổi tên/ xoá/ đổi lưới = chính.
- Nhật ký thay đổi có hình trước - sau; icon ngừng dùng giữ lại ít nhất một phiên bản chính kèm cảnh báo.
- Nguồn sự thật: thư mục SVG trong kho mã (hoặc thư viện trong công cụ thiết kế đồng bộ ra kho); `lint` chạy tự động khi có thay đổi.
- Gói phát hành: `svg/`, sprite, manifest JSON (tên, từ khoá), component, trang xem thử, tệp giấy phép.

## Giấy phép (thông tin chung, không phải tư vấn pháp lý)
- Bộ mã nguồn mở phổ biến dùng giấy phép MIT, ISC, Apache 2.0 (dùng thương mại được, giữ thông báo giấy phép) hoặc CC BY (phải ghi công); kiểm giấy phép của đúng phiên bản đang dùng.
- Một số bộ có phần miễn phí và phần trả tiền với điều khoản khác nhau; biểu tượng hệ thống của nền tảng (ví dụ SF Symbols) có giới hạn chỉ dùng trên nền tảng đó.
- Sửa/ mở rộng bộ mã nguồn mở: ghi nguồn gốc và giấy phép trong kho; icon tự vẽ thêm nên theo cùng quy tắc hình.
- Logo, nhãn hiệu của bên khác không thuộc giấy phép bộ icon - theo hướng dẫn thương hiệu của họ.
- Icon do AI sinh: kiểm độ nhất quán, và không sao chép bộ có bản quyền.
