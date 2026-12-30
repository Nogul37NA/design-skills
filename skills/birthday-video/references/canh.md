# Tệp mô tả thiệp sinh nhật

## Khoá chung

| Khoá | Việc |
|---|---|
| `ten` | tên người nhận, bắt buộc. Từ hai chữ trở lên thì tự chia hai dòng; tên gọi một hai chữ trông đẹp hơn cả họ tên |
| `ngay`, `tuoi`, `cau` | ba dòng nhỏ dưới tên, để trống được |
| `anh` | danh sách ảnh, tính từ cạnh tệp mô tả. Ảnh 1: cảnh `ten`, `ket`; ảnh 2: `khung-anh`; ảnh 3: `trong`; ảnh 4: `luc-be`; ảnh 5: `trai-tim`. Thiếu thì quay vòng; `[]` thì dùng gấu bông |
| `hinh` | thư mục hình dán, mặc định `hinh` |
| `nen` | thay nền bằng ảnh, ví dụ `{"troi": "nen-troi.jpg"}`. Tên nền: `troi`, `lua-hong`, `ca-ro`, `dau`, `no-xanh`, `hong`, `net-banh`, `xanh` |
| `font` | thay font, ví dụ `{"chu": "Montserrat-ExtraBoldItalic.ttf"}`. Vai: `chu`, `tieu_de`, `ten`, `viet_tay`, `nho` |
| `canh` | danh sách cảnh, theo thứ tự chạy |

PNG đã tách nền được dùng thẳng. Ảnh thường được tách bằng rembg, kết quả lưu cạnh ảnh gốc với đuôi `-tach.png`; tách xấu thì sửa tệp đó rồi chạy lại.

Clip gốc dùng Montserrat ExtraBold Italic cho chữ chính. Máy có font này thì khai ở `font`; không thì script dùng Segoe UI Black Italic, có đủ dấu.

## Khoá của từng cảnh

| Khoá | Việc |
|---|---|
| `kieu`, `loi`, `giay` | kiểu cảnh, các dòng chữ, số giây |
| `chuyen` | kiểu chuyển từ cảnh trước vào cảnh này |
| `ban` | hình nhân vật: `vong-tron`, `ban-nho`, `reo`, `the-xien`, `cuon-so`, `vom-kinh`, `to-lich`, `ket` |
| `dung_anh` | `true`: thay nhân vật bằng ảnh người, ở `vong-tron`, `ban-nho`; ở `ket` mặc định đã là ảnh, `false` để dùng hình dán |
| `tach` | `false`: `luc-be` để nguyên ảnh có nền trong khung, hợp ảnh cũ và ảnh chụp cả khung cảnh; mặc định tách nền cho đầu nhô khỏi khung |
| `ban2` | hình nhỏ trên cùng của `vong-tron` |
| `mon` | món đồ: `ban-nho`, `the-xien`, `cuon-so` |
| `banh`, `banh1`, `banh2` | bánh: `banh` ở `banh-to`, `bang-cheo`; `banh1`, `banh2` ở `hai-banh` |
| `trai` | `true`: thẻ của `the-xien` nằm bên trái |
| `loi2` | bốn dòng nửa sau của `hai-banh` |
| `nhan` | chữ cong của `cuon-so`, `vom-kinh` |
| `trang` | bốn dòng trên hai trang sổ; bỏ đi thì cảnh `cuon-so` không có sổ, nên giảm `giay` còn 2.4 |
| `so` | số to trên tờ lịch |

## Tên hình dán

Đặt PNG nền trong suốt vào thư mục `hinh`, đúng tên dưới đây. Có thể đặt thêm tên khác rồi gọi ở `ban`, `mon`, `banh`.

`banh-tang`, `banh-lat`, `banh-nho`, `banh-vong`, `qua`, `dau`, `nam`, `dan`, `trong`, `tim`, `tim-do`, `meo`, `tho`, `nai`, `gau`, `cun`, `not`, `co-gai`, `buom`, `hoa`; chưa dùng sẵn ở cảnh nào: `bong`, `keo`, `tiec`, `mat-cuoi`.

Rộng từ 600 px, hình cắt sát, `dan` nên để dựng đứng, `not` là hình một màu (script tự tô).

Nguồn dùng được: Fluent Emoji 3D của Microsoft (giấy phép MIT, 256 px, phóng to hơi mềm nhưng khối 3D vẫn đẹp; cây đàn cần xoay dựng đứng), OpenMoji, bộ hình của Canva theo gói đang có, hoặc tự vẽ (`illustration-design`, `sticker-emoji-pack`). Nhân vật hoạt hình nổi tiếng thì chỉ để tặng riêng, không đăng bán hay chạy quảng cáo.

## Chuyển cảnh

| `chuyen` | Trông như |
|---|---|
| `cat` | cắt thẳng |
| `chop` | loé trắng rồi thu nét từ gần ra xa |
| `cuon` | nhoè ngang, trang cũ lật qua |
| `hut` | vòng trắng hút vào giữa |
| `lac` | rung và nhoè phóng to, sáng dần |
| `vut` | vụt ngang rất nhanh |
| `phong` | lao vào cảnh cũ, cảnh mới hiện chồng lên |
| `chay` | hình chảy như chất lỏng |
| `xoan` | nhoè toả rồi cảnh mới hiện từ giữa |
| `gon` | méo gợn sóng, tan vào cảnh mới |
| `toa` | nhoè toả tâm, hơi xoáy |
| `xoay-trang` | vệt trắng xoáy khép vào rồi mở ra |
| `tia` | hai tia sáng chéo quét qua |
