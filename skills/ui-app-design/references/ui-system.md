# Hệ thống thiết kế UI

## Lưới và khoảng cách
- **Đơn vị 4 px, bước 8 px**: 4, 8, 12, 16, 24, 32, 48, 64 (biến `--s-1..--s-8` trong `tokens.css`). Không dùng số lẻ (13, 17...).
- **Lề màn hình mobile**: 16-20 px; **khoảng cách giữa khối** 16-24 px; **trong thẻ** 12-16 px.
- **Lưới**: mobile 4 cột (lề 16-20, rãnh 12-16); tablet 8 cột; desktop 12 cột, nội dung tối đa 1200-1280 px, dòng chữ <= 70 ký tự.
- **Nhóm bằng khoảng cách trước, viền sau**: gần nhau = liên quan; chỉ thêm viền/ nền khi khoảng cách chưa đủ.
- **Vùng an toàn**: chừa thanh trạng thái, tai thỏ, thanh điều hướng/ chỉ báo home (~34 px đáy iOS); thanh tab dưới có padding đáy.

## Chữ
| Vai trò | Cỡ (px/ dp) | Độ đậm | Line-height |
|---|---|---|---|
| Hiển thị (hiếm) | 32-40 | 500 | 1.2 |
| Tiêu đề màn | 24-28 | 500 | 1.25 |
| Tiêu đề phần | 18-20 | 500 | 1.3 |
| Thân | **16** | 400 | 1.5 |
| Thân nhỏ/ phụ | 14 | 400 | 1.4 |
| Nhãn/ chú thích | 12-13 | 500 | 1.35 |
| Nút | 16 | 500 | 1 (cao 48-52) |
- **Hai-ba cỡ chính** cho một màn; thứ bậc bằng cỡ + độ đậm + màu, không dùng quá 3 độ đậm.
- Font: một họ sans có Việt đủ dấu (Be Vietnam Pro, Inter, Roboto, Noto Sans), kiểm bằng `typography-lettering/scripts/typetool.py vncheck`; font hệ thống làm dự phòng.
- Cho phép **phóng chữ** (đơn vị `rem`/ `sp`); thử 200% không vỡ, không cắt.
- Số: `tabular-nums` trong bảng giá/ danh sách số; tiền đậm hơn nhãn.
- Chữ Việt có dấu cao: không `overflow:hidden` sát chữ; nút/ ô nhập cao đủ.

## Màu và token
- Tạo bằng `py scripts/uikit.py palette --brand "#HEX"`: thang 50-950 (OKLCH) + vai trò **sáng/ tối** đã chỉnh đạt WCAG.
- **Vai trò (đặt tên theo mục đích, không theo màu)**:
  | Token | Dùng cho |
  |---|---|
  | `bg`, `surface`, `surface-2` | nền trang, thẻ/ ô, nền phụ |
  | `text`, `muted` | chữ chính, chữ phụ (>= 4,5:1) |
  | `border`, `border-strong` | đường kẻ trang trí; viền ô nhập/ điều khiển (>= 3:1) |
  | `primary`, `on-primary`, `primary-hover` | nút chính và chữ trên nó |
  | `primary-text` | liên kết, nút chữ (>= 4,5:1 trên surface) |
  | `primary-soft`, `on-primary-soft` | nền nhấn nhẹ, chip, biểu tượng nền |
  | `focus` | vòng focus (>= 3:1) |
  | `success/ warning/ danger/ info` (+`-soft`, `on-…-soft`) | trạng thái |
- Quy tắc dùng: **một màu chính** cho hành động chính; màu trạng thái chỉ cho trạng thái; không dùng màu trạng thái làm trang trí.
- **Không truyền ý bằng màu một mình** (thêm biểu tượng, nhãn, hình dạng).
- **Tỉ lệ**: ~60% nền trung tính, ~30% bề mặt/ chữ, ~10% nhấn.
- **Token ngữ nghĩa trong mã**: `color: var(--text)`, không `#161C18`; đổi theme chỉ đổi biến.
- **Dark mode**: bộ vai trò riêng (nền ~L 0.16-0.26, chữ ~L 0.95); chính sáng hơn; bóng đổ thay bằng độ sáng bề mặt (surface sáng dần theo độ nổi); kiểm lại mọi cặp (`contrast.txt`).
- Màu thương hiệu quá nhạt/ rực: palette sẽ tối/ sáng lại để đạt tương phản; ghi vào bàn giao giá trị đã chỉnh.

## Bo góc, bóng, viền
- Bo góc theo token: nhỏ 8, vừa 12, lớn 16, tròn 999; **một mức bo cho cùng loại** (nút = ô nhập = thẻ nhỏ).
- Bóng: 1-2 mức nhẹ; ưu tiên **viền mảnh** (`border`) cho thẻ; bóng cho lớp nổi (sheet, menu).
- Độ nổi (elevation): nền < thẻ < menu/ sheet < hộp thoại; thể hiện bằng bóng hoặc sáng bề mặt (dark).

## Thành phần cơ bản và trạng thái
| Thành phần | Quy cách |
|---|---|
| **Nút chính** | Cao 48-52, bo theo token, nền `primary`, chữ `on-primary` 16/500; **một nút chính mỗi màn**; trạng thái: mặc định, nhấn (tối hơn), vô hiệu (giảm độ tương phản + giải thích), đang tải (vòng + giữ độ rộng) |
| **Nút phụ/ chữ** | `primary-soft` hoặc viền; nút chữ cho hành động thứ yếu (>= 44 px cao vùng chạm) |
| **Ô nhập** | Cao 48-52, nhãn trên, viền `border-strong`, focus vòng `focus`, lỗi viền `danger` + biểu tượng + chữ lỗi; placeholder là ví dụ, không thay nhãn |
| **Chọn/ công tắc/ checkbox** | Vùng chạm >= 44; công tắc có nhãn bên trái, trạng thái rõ không chỉ bằng màu |
| **Chip/ phân đoạn** | Chip cao >= 36 (vùng chạm 44); chọn rõ bằng nền + dấu; phân đoạn 2-4 mục |
| **Danh sách** | Dòng cao 56-72; biểu tượng/ ảnh trái, tiêu đề + phụ giữa, meta/ mũi tên phải; cả dòng bấm được |
| **Thẻ** | Ảnh (tuỷ chọn) + tiêu đề + phụ + giá; cả thẻ bấm được; không lồng thẻ trong thẻ |
| **Thanh tab dưới** | 3-5 mục, biểu tượng + nhãn, mục hiện tại đậm + màu `primary-text`; cao >= 56 + vùng an toàn |
| **Thanh trên** | Cao 56, tiêu đề, quay lại trái, tối đa 2 hành động phải (có nhãn truy cập) |
| **Hộp thoại/ sheet** | Sheet dưới cho lựa chọn trên mobile; hộp thoại chỉ cho quyết định chặn; nút chính bên phải/ dưới, đóng bằng vuốt/ nút/ Esc |
| **Toast/ banner** | Toast tự tắt có Hoàn tác; banner cho thông tin kéo dài, màu trạng thái soft + biểu tượng |
| **Bảng** (desktop) | Hàng >= 40, tiêu đề cột dính, số căn phải, sắp xếp/ lọc, trạng thái trống/ tải/ lỗi |
| **Khung xương** | Hình khối xám mờ theo bố cục thật, nhấp nháy nhẹ (tôn trọng giảm chuyển động) |
Mỗi thành phần: **mặc định - hover (web) - nhấn - focus - vô hiệu - tải - lỗi**. Ghi vào bàn giao.

## Biểu tượng và hình ảnh
- Một bộ biểu tượng cùng phong cách (nét 2 px, góc bo), cỡ 20/24; kèm **nhãn chữ** cho điều hướng; mọi biểu tượng độc lập có `aria-label`.
- Ảnh: tỉ lệ cố định (16:9, 4:3, 1:1), `object-fit: cover`, ảnh thay thế/ khung xương khi tải, `alt` có nghĩa; nén, nhiều kích thước.
- Minh hoạ trạng thái trống: đơn giản, cùng ngôn ngữ; xem `illustration-design`.

## Chuyển động
- **Mục đích**: giải thích thay đổi (vào/ ra, lên/ xuống), phản hồi chạm, dẫn mắt; không trang trí.
- **Thời lượng**: phản hồi nhấn 100-150 ms; chuyển màn/ sheet 200-300 ms; easing `cubic-bezier(.2,0,0,1)` (vào: giảm tốc; ra: tăng tốc).
- Tôn trọng `prefers-reduced-motion` (thay bằng mờ dần/ bỏ); không nhấp nháy > 3 lần/ giây.
- Chi tiết kỹ thuật chuyển động: `motion-design`.

## Bố cục theo thiết bị
- **Mobile**: một cột; hành động chính ở nửa dưới; thanh tab dưới; cuộn dọc; tránh hover.
- **Tablet**: hai cột (danh sách + chi tiết); hỗ trợ xoay.
- **Desktop/ web app**: thanh bên + nội dung; mật độ cao hơn; phím tắt; hover/ focus; bảng.
- **Đáp ứng (responsive)**: điểm gãy ~600 và ~1024 px; thành phần co theo container; chữ vẫn >= 16 px thân.
- Thử ở **360 px** (Android nhỏ), 390, 430, tablet; chiều ngang; phóng chữ 200%.

## Dashboard (bố cục)
- Hàng trên: 3-4 **thẻ KPI** (số lớn + so sánh kỳ trước + hướng mũi tên và màu, kèm chữ).
- Giữa: **một-hai biểu đồ chính** (xu hướng, phân bổ); dưới: bảng chi tiết có lọc.
- Bộ lọc thời gian ở góc trên, giữ trạng thái khi chuyển; có trạng thái tải/ trống/ lỗi từng thẻ.
- Cảnh báo/ bất thường nổi trội hơn số bình thường; không quá 5-7 thông điệp mỗi màn.

## Bàn giao
- **Token**: `tokens.css` (màu sáng/ tối, khoảng cách, bo góc, chuyển động) + bảng cỡ chữ.
- **Thành phần**: danh sách + trạng thái + kích thước + ví dụ dùng/ không dùng.
- **Luồng**: sơ đồ + ghi chú hành vi: xác thực, kiểm lỗi, tải, rỗng, ngoại tuyến, cuộn, bàn phím, quay lại.
- **Văn bản**: bảng chuỗi giao diện (key, nội dung, ghi chú độ dài), thuật ngữ cố định.
- **Truy cập**: nhãn, thứ tự focus, vai trò (role), thông báo động (live region).
- **Hành vi động**: thời lượng, easing, giảm chuyển động.
- **Dữ liệu mẫu** và trường hợp biên (tên dài, số lớn, rỗng).
- Ghi **giả định chưa kiểm** và thứ cần thử với người dùng.
