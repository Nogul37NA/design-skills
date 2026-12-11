# Trả video nhanh mà không ẩu

Dựng nhanh không đến từ tay nhanh. Nó đến từ ba thứ: **chuẩn bị sẵn** (không làm lại việc đã làm), **chốt sớm** (không sửa những thứ lẽ ra phải hỏi từ đầu) và **soát có hệ thống** (không phải giao lại vì lỗi). Phần lớn thời gian bị mất ở vòng sửa, không phải ở lúc dựng.

## 1. Bộ đồ nghề chuẩn bị một lần, dùng mãi

| Thứ | Nội dung | Tạo bằng |
|---|---|---|
| Cấu trúc thư mục dự án | `00_brief`, `01_footage`, `02_audio`, `03_graphics`, `04_project`, `05_review`, `06_export` | `videdit.py init <thư mục>` |
| Brief mẫu | Mục đích, nơi đăng, tỉ lệ, độ dài, mood, thông điệp, lời kêu gọi, hạn giao, số vòng duyệt | Có sẵn trong `00_brief/brief.md` khi chạy `init` |
| Dự án mẫu theo tỉ lệ | Dự án CapCut/ DaVinci đã đặt sẵn 9:16 và 16:9, fps, track chữ, logo, outro, lớp chỉnh màu | Làm một lần rồi nhân bản (CapCut: nhân bản dự án; DaVinci: *Export project* `.drp` hoặc lưu timeline mẫu) |
| Kiểu chữ thương hiệu | Phông, cỡ, màu, viền/ bóng, vị trí trong vùng an toàn | CapCut *Save preset*; DaVinci *Power Bin* / Macro chữ |
| LUT theo khách hoặc theo mood | Mỗi khách một tệp `.cube` | `gradekit.py lut --look ... --out khach-a.cube` |
| Thư viện hiệu ứng tiếng | whoosh, riser, impact, pop, click, ding, beep, swell, roomtone | `soundkit.py sfx all`, rồi bổ sung từ thư viện có giấy phép |
| Thư viện nhạc có giấy phép | Phân theo mood và BPM, lưu kèm giấy phép | Xem `sound-design` |
| Cây node màu mẫu (DaVinci) | 8 node chuẩn | Xem `capcut-davinci.md` |
| Preset xuất | Dọc, ngang, bản duyệt có mã giờ, master | `videdit.py export --preset ...` hoặc preset trong phần mềm |
| Phím tắt | Thuộc 15 phím chính (cắt, trim, xoá dồn, marker, chèn, ghi đè) | Bảng trong `capcut-davinci.md` |

## 2. Chốt trước khi dựng (5-10 phút, tiết kiệm cả vòng sửa)

Hỏi và **ghi vào `brief.md`**, gửi lại khách một tin nhắn xác nhận:

1. Đăng ở đâu → tỉ lệ khung, độ dài tối đa.
2. Một thông điệp, một lời kêu gọi.
3. Mood: một từ và một video mẫu (xem `mood-recipes.md`).
4. Nhạc: khách có sẵn, chọn từ thư viện, hay nhạc trong app (nếu nhạc trong app thì chỉ đăng trong app đó).
5. Chữ cần có: tên sản phẩm, giá, ưu đãi, số điện thoại. **Xin bản chữ chính thức** ngay từ đầu, đừng gõ lại từ giọng nói hoặc ảnh chụp.
6. Logo, phông, màu thương hiệu.
7. Số vòng duyệt và **hạn phản hồi** của khách.
8. Hạn giao, và giao những bản nào (dọc, ngang, có hoặc không phụ đề).

## 3. Khung thời gian mẫu: clip 15-60 giây giao trong 2-3 giờ

| Bước | Thời gian | Việc | Dấu hiệu xong |
|---|---|---|---|
| Nhận và kiểm | 10' | Sao lưu, `videdit.py probe` mọi tệp, xử lý VFR/ xoay | Không còn cảnh báo đỏ |
| Xem và chọn | 15-20' | Xem tư liệu ở tốc độ 1,5-2x, đánh dấu đoạn dùng được (marker, màu) | Có danh sách cảnh chọn |
| Nhạc trước | 10' | Chọn nhạc theo mood, `soundkit.py beats`, cắt nhạc vừa thời lượng (`soundkit.py fit`) | Nhạc đúng độ dài, có dấu phách |
| Bản thô | 30-40' | Hook → ý chính → kết. Chưa có chữ, chưa chỉnh màu | Xem một lượt thấy đủ ý |
| **Gửi khách duyệt cấu trúc** (nếu được) | 5' | `videdit.py export --preset review` | Khách xác nhận thứ tự và nội dung |
| Bản tinh | 20-30' | Nhịp, che jump cut, `scenes --mood` | Nhịp trong khoảng của mood |
| Tiếng | 15' | Dọn giọng, SFX, hạ nhạc dưới lời, `loudness` | -14 LUFS, lời rõ trên loa điện thoại |
| Màu | 10-15' | LUT của khách hoặc mood, chỉnh cảnh lệch, da | `gradekit.py analyze` không cảnh báo da |
| Chữ và phụ đề | 15-20' | Kiểu chữ có sẵn, auto caption, **soát chính tả** | Tên riêng, số, giá đúng với bản chữ khách gửi |
| Xuất và soát | 10' | Xuất, `videdit.py check`, xem hết trên điện thoại | Không lỗi, mã thoát 0 |

Video dài hơn thì nhân bước *Xem và chọn* và *Bản thô* theo độ dài tư liệu. Đó là hai bước tốn thời gian nhất.

## 4. Mẹo tăng tốc theo mức hiệu quả

1. **Duyệt cấu trúc sớm.** Gửi bản thô không chữ, không màu, kèm câu "vòng này chỉ duyệt thứ tự và nội dung". Sai cấu trúc phát hiện ở phút 40 rẻ hơn rất nhiều so với phát hiện sau khi đã làm xong chữ và màu.
2. **Chọn nhạc trước khi dựng.** Dựng theo phách có sẵn nhanh hơn nhiều so với dựng xong mới tìm nhạc rồi cắt lại.
3. **Dựng trên giấy cho video có lời.** Gỡ băng (auto caption) → chọn câu → `videdit.py paper`. Cách này nhanh hơn nghe đi nghe lại trên timeline.
4. **Cắt khoảng lặng bằng máy, sửa bằng tay.** `videdit.py silence` hoặc *Auto cut* trong CapCut, rồi nghe lại những chỗ cắt.
5. **Gom ghi chú sửa theo mã giờ.** Một người phía khách tổng hợp, gửi **một lần** cho mỗi vòng. Không sửa theo từng tin nhắn lẻ.
6. **Dùng proxy** cho tư liệu 4K, H.265 hoặc 10-bit. Phát mượt giúp quyết định nhanh hơn.
7. **Xuất nhiều bản một lần.** Render Queue trong DaVinci, hoặc chạy `videdit.py export` nhiều preset từ một bản master.
8. **Video theo loạt:** làm xong clip đầu thì lưu thành mẫu (chữ, nhạc nền, outro, màu). Từ clip thứ hai chỉ còn thay tư liệu và chữ.

## 5. Những bước không được bỏ dù gấp

- **Soát chữ:** tên riêng, giá, số điện thoại, ngày giờ. Một lỗi ở đây buộc phải xuất lại và gây mất uy tín nhiều hơn mọi lỗi dựng.
- **Âm lượng:** `videdit.py loudness`. Video nhỏ tiếng hoặc vỡ tiếng trên điện thoại là lỗi người xem nhận ra ngay.
- **Xem hết tệp đã xuất**, ít nhất một lần trên điện thoại nếu video đăng mạng xã hội.
- **`videdit.py check`** đúng preset nơi đăng.
- **Giữ master không chữ và tệp dự án.** Vòng sửa sau sẽ nhanh nhờ có chúng.

## 6. Nói với khách khi hạn quá gấp

- Đề xuất **cắt phạm vi** thay vì hạ chất lượng. Ví dụ: giao bản dọc trước, bản ngang sau; dùng phụ đề tự động đã soát thay vì chữ động làm tay; dùng một look chung thay vì chỉnh màu từng cảnh.
- Nói rõ **điều kiện để kịp hạn**: tư liệu đủ trước giờ X, phản hồi trong Y giờ, tối đa Z vòng sửa.
- Báo tiến độ theo mốc (đã có bản thô, đã xong tiếng, đang xuất). Khách đỡ hỏi, người dựng đỡ bị ngắt quãng.
