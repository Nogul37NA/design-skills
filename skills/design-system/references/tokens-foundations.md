# Token và nền tảng

## Ba tầng token
| Tầng | Ví dụ | Trả lời | Ai dùng |
|---|---|---|---|
| Gốc (primitive) | `color.green.700 = #1F5E3F`, `space.4 = 16px` | Có những giá trị nào? | chỉ token khác tham chiếu |
| Ngữ nghĩa (semantic) | `color.action.primary = {color.green.700}` | Giá trị dùng để làm gì? | thành phần và màn hình |
| Thành phần (component) | `button.primary.bg = {color.action.primary}` | Chỗ cụ thể nào dùng? | bên trong một thành phần |
- Mã giao diện dùng tầng **ngữ nghĩa**; không gọi thẳng `green.700`. Đổi thương hiệu hay chế độ tối chỉ cần đổi ánh xạ ngữ nghĩa -> gốc.
- Tầng thành phần chỉ thêm khi cần (nhiều thương hiệu, thành phần phức tạp). Nhóm nhỏ: hai tầng là đủ.
- Token là **quyết định có tên**: nếu không giải thích được khi nào dùng, chưa nên thành token.

## Đặt tên
- Cấu trúc: `loại.vai-trò.biến-thể.trạng-thái` - `color.text.secondary`, `color.action.primary-hover`, `space.4`, `radius.md`, `font.size.lg`.
- Ngữ nghĩa đặt theo **vai trò**, không theo hình: `color.text.danger` chứ không `color.text.red`; `color.bg.surface` chứ không `color.white-bg`.
- Gốc đặt theo **thang**: `green.50…900`; khoảng cách theo bội số (`space.4` = 4 x 4 px) hoặc cỡ áo (`sm, md, lg`) - chọn một kiểu.
- Chữ thường, gạch ngang, tiếng Anh; nhất quán số ít. Tên là giao diện lập trình: đổi tên là thay đổi phá vỡ.
- Tránh: tên gắn giá trị (`space.16px`), tên gắn chỗ dùng quá hẹp (`color.homepage-banner`), viết tắt khó đoán.

## Màu
- **Thang gốc**: mỗi sắc 8-11 bậc (50-900/ 950). Dùng không gian đều theo cảm nhận (OKLCH) để các bậc cách đều về độ sáng: `dskit.py ramp`. Bậc cùng số ở các sắc khác nhau nên có độ sáng gần nhau - đổi sắc mà không vỡ tương phản.
- Cần: 1 màu thương hiệu, 1 thang trung tính (xám, có thể ngả ấm/ lạnh theo thương hiệu), màu trạng thái (thành công, cảnh báo, lỗi, thông tin). Màu nhấn thứ hai chỉ khi thật cần.
- **Vai trò ngữ nghĩa** tối thiểu:
  - chữ: `text.primary`, `text.secondary`, `text.disabled`, `text.on-action`, `text.link`, `text.danger`
  - nền: `bg.page`, `bg.surface`, `bg.subtle`, `bg.overlay`
  - viền: `border.subtle` (trang trí), `border.strong` (ô nhập - cần 3:1), `border.focus`
  - hành động: `action.primary`, `-hover`, `-pressed`, `-disabled`
  - trạng thái: `status.success/ warning/ danger/ info` (kèm nền nhạt và chữ)
- **Tương phản** (WCAG 2.2 AA): chữ thường 4,5:1; chữ lớn (>= 24 px, hoặc >= 18,66 px đậm) 3:1; thành phần giao diện và viền ô nhập 3:1. Khai các cặp dùng thật vào `$pairs`.
- Quy tắc nhanh trên thang 50-900: bậc >= 600 làm chữ trên nền trắng; bậc <= 400 cần chữ tối đặt lên - kiểm bằng `ramp`.
- Không dùng màu làm tín hiệu duy nhất (lỗi cần cả icon/ chữ).

## Chế độ tối
- Không đảo ngược máy móc: nền tối dùng xám rất đậm (không đen tuyệt đối), chữ trắng ngà (không trắng tuyệt đối) để bớt chói.
- Màu thương hiệu thường phải **nhạt hơn** ở chế độ tối (dùng bậc 300-400 thay 600-700) để đủ tương phản.
- Độ nổi: ở chế độ tối bóng gần như vô hình - thể hiện tầng bằng nền **sáng dần** (surface cao hơn = sáng hơn).
- Chỉ token ngữ nghĩa đổi theo chế độ; token gốc giữ nguyên.
- Kiểm lại: ảnh, minh hoạ, logo, biểu đồ, trạng thái vô hiệu, tiêu điểm.
- Triển khai: biến CSS trên `:root` + `@media (prefers-color-scheme: dark)` + `[data-theme]` để người dùng tự chọn.

## Chữ
- **Thang** 6-8 cỡ theo tỉ lệ: 1,2 (giao diện dày thông tin), 1,25 (phổ biến), 1,333 (trang giới thiệu). `dskit.py scale`. Làm tròn về số nguyên; hai cỡ liền nhau chênh >= 2 px.
- Thân bài 16 px (không dưới 14 cho chữ phụ, không dưới 12 cho chú thích).
- **Giãn dòng**: thân bài 1,5-1,6; tiêu đề 1,15-1,3. Tiếng Việt có dấu chồng (Ấ, Ỗ, Ự) - đừng xuống dưới 1,15; kiểm tiêu đề in hoa.
- Độ đậm 2-3 mức (400, 600, 700). Phông phải đủ dấu tiếng Việt ở mọi độ đậm dùng.
- Gói thành **kiểu chữ** (text style) ngữ nghĩa: `heading.lg`, `body.md`, `label.sm` = họ phông + cỡ + đậm + giãn dòng. Màn hình dùng kiểu chữ, không ghép lẻ.
- Dùng `rem` trong mã để tôn trọng cỡ chữ người dùng đặt.

## Khoảng cách và kích thước
- Thang bội số 4: 4, 8, 12, 16, 24, 32, 48, 64 (thêm 2 cho chi tiết rất nhỏ). 8-10 bậc.
- Dùng cho đệm, khoảng cách, kích thước icon, chiều cao thành phần (32/ 40/ 48).
- Quy tắc gần - xa: khoảng cách trong nhóm < giữa các nhóm < giữa các phần.
- Vùng chạm >= 44x44 px (tối thiểu 24x24).
- Lưới và điểm ngắt cũng là token: `breakpoint.md = 768px`, `container.max = 1120px`.

## Bo góc, viền, bóng
- Bo 3-4 bậc: nhỏ (ô nhập, nút), vừa (thẻ), lớn (hộp thoại), tròn (nhãn, ảnh đại diện). Phần tử lồng nhau: bo trong = bo ngoài - đệm.
- Viền: 1 px chuẩn; 2 px cho tiêu điểm/ đang chọn.
- Bóng 2-3 mức theo độ nổi: thẻ nổi, menu thả, hộp thoại. Bóng nhiều lớp mềm, màu ngả theo nền chứ không đen thuần.

## Chuyển động
- Thời lượng: nhanh 100-150 ms (rê chuột, nhấn), chuẩn 200-250 ms (hiện/ ẩn), chậm 300-400 ms (chuyển trang, khối lớn).
- Đường cong: vào (ease-out) cho phần tử xuất hiện, ra (ease-in) cho phần tử biến mất, chuẩn (ease-in-out) cho di chuyển.
- Token: `motion.duration.fast`, `motion.easing.out`. Tắt/ giảm theo `prefers-reduced-motion`. Chi tiết: `motion-design`.

## Đa thương hiệu/ đa chủ đề
- Cùng bộ tên ngữ nghĩa, mỗi thương hiệu một bảng ánh xạ sang token gốc riêng.
- Thành phần chỉ biết tên ngữ nghĩa -> đổi thương hiệu không sửa thành phần.
- Thử ngay từ đầu với 2 chủ đề (sáng/ tối) để lộ chỗ viết cứng.

## Phân phối
- Nguồn sự thật: một tệp token (JSON) trong kho mã, có phiên bản.
- Từ đó sinh: biến CSS (web), SCSS, JS/ TS, XML (Android), Swift (iOS), biến trong công cụ thiết kế.
- Công cụ phổ biến: Style Dictionary (chuyển đổi đa nền tảng), Tokens Studio/ biến của công cụ thiết kế (đồng bộ với tệp thiết kế). `dskit.py build` đủ cho web và nhóm nhỏ.
- Không sửa tay tệp sinh ra.
