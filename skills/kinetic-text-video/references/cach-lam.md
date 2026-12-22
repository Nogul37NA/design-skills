# Chữ động: cách làm tay và cách thêm mẫu

Nguồn: kênh TikTok @edit.v53, rút từ lời giảng của các clip ghi ở từng mục. Thông số trong `textkit.py` là của bộ này.

## Làm tay trong CapCut

**Thanh quét** (7635324063904320775)
1. Chữ chính, khoảng cách ký tự 4, tạo clip ghép.
2. Thanh dọc: chữ "I", tắt tỉ lệ cố định, thu hẹp ngang, kéo dài dọc. Keyframe: thu về 0 ở đầu; 1 giây đứng bên phải; 1,5 giây sang trái; dừng một nhịp; thêm 1 giây về phải; thu về 0. Đường cong kiểu cubic.
3. Lớp chữ thứ nhất: mặt nạ tuyến tính xoay 90 độ, keyframe chạy theo thanh.
4. Ghép luồng sáng hình thang mờ dần sau thanh, hoà trộn làm sáng. Chép lớp chữ, đổi sang kiểu chỉ có viền, đảo mặt nạ: thanh đi tới đâu chữ đổi kiểu tới đó.

**Chữ treo** (7622562483147902226)
1. Vũng sáng: nền trắng, mặt nạ tròn mềm viền, biến dạng 4 góc cho nằm bẹt dưới sàn.
2. Bóng chữ trên sàn: chữ đen, biến dạng theo vũng sáng, độ mờ khoảng 60.
3. Mỗi chữ cái một clip ghép; dây là nền trắng với mặt nạ gương xoay -90 độ, cao khoảng 5. Ghép dây với chữ.
4. Keyframe ở giây 2, đầu video kéo ra khỏi khung; thêm hiệu ứng lắc trái phải, cường độ khoảng 15.

**Sóng** (7576464410454101266): dãy dấu gạch khít nhau, hoạt ảnh "sóng", mỗi bản một màu đỏ, lục, lam, ghép lại; đặt chữ trên nền đen, hoà trộn "làm sáng", kéo sóng từ dưới lên bằng keyframe.

**Chữ biến sắc** (7643675956527303954): chép lớp chữ, lùi ra sau một khoảng, thêm kiểu chữ hoa có viền đỏ phát sáng, thêm hoạt ảnh chữ. Ghép tất cả rồi thêm hiệu ứng nhiễu, hoạt ảnh to nhỏ từng chữ. Chèn ảnh ánh ngọc, hoà trộn **Nhân** để chữ đổi màu óng ánh.

**Hoa văn mở màn** (7587374980585786631): một dãy ký tự lặp ("I", "-", "."), gấp đôi khoảng cách, phóng kín khung, thêm hoạt ảnh vào; đặt video lên trên chữ, hoà trộn "làm sáng". Đổi ký tự là đổi hoa văn.

## Nguyên tắc chuyển động đã dùng

- Chữ treo rơi lệch nhau, tổng độ lệch 0,65 giây, rồi đèn mới bật: người xem đọc chữ trước, thấy bóng sau.
- Vạch dừng khoảng nửa giây ở mỗi đầu, để mắt kịp đọc trước lần quét kế.
- Cả cụm chữ treo đung đưa cùng nhau rất nhẹ; lệch pha nhiều thì chữ va nhau, đọc không ra.
- Vạch dọc mở từ giữa ra mép, nên vật chính ở giữa hiện trước.

## Thêm mẫu

Viết hàm `ten(a, W, H)` trả `(độ dài, fn)`; `fn(t)` trả ảnh RGBA cỡ khung, màu đã nhân alpha. Dòng đầu docstring hiện ở `list`. Khai vào `MODES`. `Words` lo việc dàn chữ: `full` chữ đặc, `hollow` chữ rỗng, `glyphs` và `tile` cho từng ký tự. Khung cuối phải là chữ đọc được.
