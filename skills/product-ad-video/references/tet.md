# TVC Tết: tệp mô tả, mốc thời gian, cách làm tay

Đo theo clip 7563796076780735762 của kênh edit.v53 (quảng cáo trà, khung ngang 16:9, 30 giây). `tetkit.py` dựng từ một tệp `.json`; tạo tệp mẫu bằng `--mau tet.json`. Ảnh ghi tên theo thư mục chứa tệp `.json`.

## Khoá chung

| Khoá | Ý nghĩa |
|---|---|
| `brand` | tên thương hiệu (bắt buộc) |
| `logo` | logo PNG tách nền; tự đổi về một màu (xanh đậm trên nền sáng, trắng trên nền đỏ). Bỏ trống: hoa năm cánh + tên |
| `colors` | đổi màu: `sky` nền xanh, `navy` chữ, `yellow` chữ nhấn, `red`, `orange`, `glow` ba màu nền Tết, `blue` khung cuối |
| `font`, `font_italic`, `font_script` | tệp `.ttf` cho chữ thường, chữ nghiêng, chữ viết tay |
| `scenes` | danh sách cảnh theo thứ tự; bỏ bớt, lặp lại, đổi chỗ tuỳ ý. Cảnh nào cũng nhận `dur` (giây) |

## Các cảnh

| `type` | Giây | Khoá cần có | Khoá thêm |
|---|---|---|---|
| `loi-ich` | 3,35 | `image` người PNG tách nền, cắt ngang hông; `title` 2-3 dòng, phần trong `*sao*` là chữ trắng nhỏ | `items` 3-4 mục `["la", "DÒNG 1\|DÒNG 2"]`; hình: `la giot tim sao khien tick` hoặc PNG; `x` vị trí người |
| `dan-hang` | 3,4 | `products` 1-7 PNG tách nền (món chính ở giữa); `title` tối đa 4 dòng, chữ viết tay | `badge` khiên, `seals` 2-5 dấu tròn: chữ hoặc PNG |
| `hop-qua` | 6,2 | `title` 2 dòng | `box` ảnh hộp thật PNG (bỏ trống thì tự dựng hộp ba mặt), `box_title` chữ in trên hộp, `products`, `note` |
| `guong-mat` | 5,35 | `images` 2-4 ảnh dọc; `title` 4 dòng | `names` `"Dòng nhỏ\|Tên"`, `name_color`, `focus` 0-1 giữ phần trên hay dưới ảnh |
| `trao-tay` | 5,25 | `image` ảnh gia đình ngang, người ở nửa trái; `title` một câu | `box`, `hand` bàn tay PNG, `hand_at` [x, y], `hand_size`, `focus`, `focus_x` 0-1 giữ bên trái hay phải ảnh (khung dọc cần) |
| `logo` | 0,9 | không | đặt sau cảnh nào thì cuối cảnh đó mây trắng tự nở ra lộ logo |

## Mốc trong từng cảnh (giây tính từ đầu cảnh)

| Cảnh | Mốc | Chuyển động | Tiếng gợi ý |
|---|---|---|---|
| `loi-ich` | 0,03-0,36 | người phóng từ đáy khung lên | whoosh ngắn |
| | 0,36-0,98 | tiêu đề phóng ra, quá đà 7% rồi thu lại | "pop" |
| | 0,9 rồi cách 0,66 | bong bóng nảy ra, chữ mở ngang từ giữa (dấu tick cách 0,48) | "tách" từng mục |
| `dan-hang` | 0,12-0,34 | dàn hàng bật lên | "cộp" |
| | 0,38 / 0,52 / 0,78 | khiên xoay vào / khẩu hiệu trượt từ mép trái / từng dấu tròn lật ngang, cách 0,36 | |
| | 2,45-3,0 | vệt sáng quét qua sản phẩm | "ting" |
| `hop-qua` | 0,05-0,8 | hộp bay từ góc trên phải, vừa xoay vừa đậu | whoosh dài + "bịch" |
| | 0,95-1,75 | hai dải ruy băng chạy ra từ hộp | |
| | 1,15-2,5 | lon giữa hiện trước, hai bên tách dần ra | |
| | 1,35-1,9 | hoa mai xoay nở | chuông nhỏ |
| | 2,45-3,25 | tiêu đề phóng ra | trống |
| | 2,95-3,65 và 4,6 | pháo hoa nét | pháo hoa xa |
| | 3,45-4,1 và 5,55-6,0 | vệt sáng quét hộp | "ting" |
| | 5,96-6,17 | tất cả tan vào quầng sáng | |
| `guong-mat` | 0-1,0 | khẩu hiệu nổi khối phóng ra | trống |
| | 0,38 / 1,42 / 2,2 | khung 1 mở từ trên xuống, khung 2-3 mở từ trái sang; tên hiện sau 0,6 giây | whoosh nhẹ |
| `trao-tay` | 0,15-0,8 | hộp (và bàn tay) đưa vào từ phải | whoosh |
| | 0,75-1,15 | câu chúc chạy dọc dải xanh | |
| cuối cảnh | 0,3 giây cuối | mây trắng nở từ giữa lộ logo | "phụt" |

## Làm tay trong CapCut

- Nền: màu đặc + ảnh quầng sáng, giữ nguyên suốt hai cảnh `hop-qua` và `guong-mat`, chỉ thay vật phía trên: mắt thấy liền mạch.
- Bật vào: Hoạt ảnh vào "Phóng to", 0,3 giây; thêm khung hình chính tỷ lệ 107% rồi về 100%.
- Khung người: mặt nạ "Chia đôi" nghiêng 6 độ, làm mềm mép, dời mặt nạ trong 0,4 giây; vạch vàng là sticker đường thẳng.
- Mây trắng: lớp phủ "khói trắng" chế độ Màn hình, đặt logo lên đúng lúc trắng kín.

## Ảnh cần chuẩn bị

- Người: tách nền bằng `photo-retouching` hoặc công cụ xoá phông; ảnh cao từ 1000 px.
- Ba gương mặt: chừa khoảng trống trên đầu cỡ 1/5 ảnh, tên hiện ở đó.
- Bàn tay: PNG cổ tay chạm mép dưới hoặc phải ảnh; chỉnh `hand_at` để đầu ngón nằm trên góc dưới phải của hộp mà không che chữ.
- Hộp: có ảnh hộp thật thì dùng `box`, chụp chéo từ trên xuống, thấy mặt trên và hai mặt bên. Hộp tự dựng chỉ để duyệt ý hoặc khi chưa có bao bì.
- Ảnh kho miễn phí: xem lại giấy phép, không để người trong ảnh trông như đang bảo chứng cho sản phẩm. Ghi tên hay chức danh chỉ khi người đó đã ký đồng ý.
