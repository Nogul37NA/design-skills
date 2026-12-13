---
name: photo-retouching
description: "Retouch và chỉnh sửa ảnh: chân dung, cưới, thời trang, beauty (mịn da giữ chi tiết, tách tần số, dodge & burn), ảnh sản phẩm tách nền trắng cho Shopee/ TMĐT, món ăn, nội thất (sửa méo, sáng tối), làm nét, đạo đức chỉnh ảnh. Luôn dùng khi chỉnh ảnh, retouch, xoá phông, tách nền, kể cả khi người dùng đưa sẵn một tấm ảnh và chỉ nhờ sửa nhanh (ấm hơn, sáng da, nền trắng)."
---

# Chỉnh sửa và retouch ảnh

Retouch tốt là retouch **không ai nhận ra**: người xem thấy một bức ảnh đẹp, người trong ảnh thấy chính mình vào ngày đẹp nhất, sản phẩm trông đúng như khi cầm trên tay. Mọi thao tác trả lời được câu hỏi "cái này làm người xem phân tâm khỏi chủ thể ở chỗ nào?" - không trả lời được thì đừng làm.

Liên quan: `photo-culling-workflow` (chọn ảnh, đặt tên, xuất, lưu trữ - làm **trước** skill này), `photo-art-direction` (định hướng hình ảnh, ánh sáng khi chụp), `color-grading` (look và LUT, khớp màu), `print-production` (CMYK, hồ sơ màu khi in), `social-visual-design` (ảnh thành bài đăng), `packaging-design`, `fnb-menu-design`.

## Thứ tự chỉnh - đi từ toàn cục đến chi tiết

| Bước | Việc | Lý do đứng ở đây |
|---|---|---|
| 0 | **Đọc ảnh**: chủ thể là gì, mắt đi đâu trước, cái gì gây phân tâm | Không có mục tiêu thì chỉnh mãi không xong |
| 1 | Hiệu chỉnh ống kính, làm thẳng, cắt khung | Đổi hình học trước khi vẽ lên nó |
| 2 | **Cân trắng** | Mọi quyết định màu sau đó dựa trên nó |
| 3 | Phơi sáng, điểm đen/ trắng, vùng sáng/ tối | Đặt dải sáng trước khi chỉnh tương phản |
| 4 | Tương phản, đường cong | |
| 5 | Màu: HSL, bão hoà, tông da | |
| 6 | Chỉnh cục bộ: làm sáng mặt, tối nền, dẫn mắt | |
| 7 | **Retouch**: dọn, tách tần số, dodge & burn, liquify | Chỉ ảnh chủ lực hoặc theo hợp đồng |
| 8 | Khử nhiễu → làm nét **theo đầu ra** | Làm nét là bước cuối, sau khi đổi cỡ |
| 9 | Xuất và kiểm | Xem `photo-culling-workflow` |

Bước 1-6 làm trên RAW, **đồng bộ cho cả nhóm ảnh cùng ánh sáng**. Bước 7 làm từng tấm trong phần mềm có lớp. Chi tiết: `references/retouch-workflow.md`.

## Quy trình làm việc với Claude

1. **Hỏi**: loại ảnh và mục đích (in, web, sàn thương mại điện tử, mạng xã hội), **mức retouch** đã thoả thuận, ảnh tham chiếu về màu/ phong cách, điều **không được đổi** (nốt ruồi, sẹo, hình thể, màu sản phẩm), số lượng và hạn.
2. **Đo trước khi chỉnh**: `analyze` cho từng ảnh và độ đều của cả bộ.
3. **Chỉnh cơ bản một tấm chuẩn** của mỗi nhóm ánh sáng → đồng bộ (`fix --ref` hoặc `--recipe`). Với RAW: làm trong Lightroom/ Capture One, script chỉ dùng để đo và kiểm.
4. **Retouch** ảnh chủ lực theo `references/retouch-workflow.md` và `references/genre-recipes.md`. Claude hướng dẫn từng bước, tách tần số (`freqsep`) nếu cần lớp sẵn.
5. **Kiểm**: `check truoc sau` + `compare` → xem ở 100% **và** ở cỡ người xem thật sẽ thấy; để ảnh nghỉ rồi nhìn lại.
6. **Gửi duyệt** bản trước - sau, ghi rõ đã làm gì; sửa theo phản hồi trong số vòng đã thoả thuận.

## Nguyên tắc cốt lõi

- **Không phá huỷ.** Ảnh gốc không bao giờ bị ghi đè; chỉnh bằng lớp điều chỉnh, mặt nạ, smart object; mỗi nhóm thao tác một lớp có tên.
- **Giữ kết cấu.** Da có lỗ chân lông, vải có sợi, gỗ có vân. Làm mịn bằng blur là cách nhanh nhất để ảnh trông rẻ tiền.
- **Sửa cái tạm thời, giữ cái thuộc về người đó.** Mụn, vết xước, sợi tóc bay, quầng thâm do thiếu ngủ: dọn. Nốt ruồi, sẹo, nếp nhăn cười, hình dáng cơ thể: **hỏi trước**, mặc định giữ.
- **Giảm, không xoá.** Nếp nhăn và quầng mắt giảm 30-60% trông trẻ và thật; xoá sạch trông như mặt nạ.
- **Màu da đúng trước, đẹp sau.** Da người Việt nằm ở vùng vàng - cam; lệch sang hồng tím hoặc xanh xám là thấy "sai" ngay dù không gọi được tên.
- **Sản phẩm phải trung thực.** Màu, tỉ lệ, chất liệu đúng với hàng thật - ảnh đẹp hơn hàng là tự tạo đơn trả hàng.
- **Nhất quán cả bộ quan trọng hơn hoàn hảo từng tấm.**
- **Lùi ra xa.** Thu nhỏ ảnh, lật ngang, rời mắt 10 phút. Mắt quen rất nhanh với cái sai mình vừa tạo.

## Mức retouch - thoả thuận trước

| Mức | Gồm | Thời gian ước lượng/ ảnh |
|---|---|---|
| **Cơ bản** (mọi ảnh giao) | Cân trắng, phơi sáng, tương phản, màu, cắt, làm nét | 0,5-2 phút (đồng bộ hàng loạt) |
| **Tiêu chuẩn** | + dọn mụn/ bụi/ vật gây phân tâm nhỏ, làm đều da nhẹ, mắt - răng nhẹ | 5-15 phút |
| **Cao cấp** | + tách tần số, dodge & burn chi tiết, tóc, quần áo, nền, ghép | 30-120 phút |
| **Sản phẩm** | Tách nền, dọn bụi/ xước, đều màu, đổ bóng, khớp màu mẫu | 5-30 phút tuỳ độ phức tạp |

Thời gian là ước lượng thô để báo giá, khác nhau theo người và ảnh.

## Script

```bash
py scripts/retouchkit.py analyze anh.jpg                 # hoặc cả thư mục: thêm độ đều của bộ ảnh
py scripts/retouchkit.py fix anh.jpg --out sua.jpg --auto
py scripts/retouchkit.py fix anh.jpg --out sua.jpg --wb-point 0.42,0.31 --exposure 0.5 --shadows 0.3 --vibrance 0.15 --sharpen 0.6
py scripts/retouchkit.py fix thu-muc/ --out da-sua/ --auto --ref thu-muc/anh-chuan.jpg   # một công thức cho cả nhóm
py scripts/retouchkit.py fix thu-muc/ --out da-sua/ --recipe da-sua/anh-chuan.recipe.json
py scripts/retouchkit.py freqsep chan-dung.png --radius 6 --out-dir lop/
py scripts/retouchkit.py compare goc.jpg sua.jpg --out truoc-sau.jpg --mode split
py scripts/retouchkit.py check goc.jpg sua.jpg           # mã thoát 1 nếu có LỖI
```

- `analyze`: phơi sáng (p1/ trung vị/ p99), % cháy và bệt, ám màu (nhiệt, tint), bão hoà, độ nét, nhiễu, chỉ số da (sáng, R/G, G/B) + gợi ý. Nhiều ảnh: độ lệch sáng (EV) và nhiệt màu giữa các tấm.
- `fix`: mọi lần chạy ghi `ten.recipe.json` cạnh ảnh ra - áp lại được cho ảnh khác bằng `--recipe`. `--auto` dè dặt (khử 80% ám màu, bù tối đa +1,5 EV). `--wb-point x,y` là cách cân trắng đáng tin nhất: chỉ vào thẻ xám/ vật trắng. Không ghi đè ảnh gốc.
- `freqsep`: hai PNG - lớp thấp (màu, khối) và lớp cao (kết cấu, xám 50%); ghép lại bằng **Linear Light**.
- `check` mã: **R01** mất kết cấu da, **R02** mặt phẳng, **R03** da sáng vọt, **R04** tông da đổi, **C01** bão hoà, **C02/ C03** cháy/ bệt thêm, **S01** viền làm nét, **S02** nhiễu tăng, **G01** vùng đổi lớn, **K01** đã cắt khung.

## Giới hạn - nói rõ

- Script làm việc trên **ảnh 8 bit đã giải mã** (JPEG/ PNG/ TIFF). Không đọc RAW, không thay Lightroom/ Capture One/ Photoshop: `fix` hợp để cứu nhanh JPEG, xử lý hàng loạt ảnh web, và làm bản xem trước; ảnh giao chất lượng cao nên chỉnh từ RAW.
- **Nhận diện da theo khoảng màu** - sai khi ánh sáng có màu, da rất sáng/ rất tối, hoặc có vật màu da (gỗ, cát, tường vàng). Các mã R chỉ là dấu hiệu để nhìn lại.
- `--auto` cân trắng bằng điểm gần trung tính hoặc trung bình toàn ảnh: **sai** với ảnh hoàng hôn, ánh nến, sân khấu, ảnh có một màu chủ đạo - đó là ý đồ, không phải lỗi.
- `check` so hai ảnh **cùng khung**; ảnh đã cắt/ xoay/ bóp hình thì hầu hết phép so bị bỏ qua. Nó không biết đẹp hay xấu, không phát hiện liquify tinh vi, không thay việc xem ở 100%.
- Claude **không tự retouch cục bộ** (heal, clone, dodge & burn, tách nền thủ công) bằng script này - phần đó là hướng dẫn thao tác trong phần mềm ảnh. Nếu môi trường có công cụ tạo/ sửa ảnh bằng AI, phải nói rõ với khách phần nào do AI tạo.
- Màu trên màn hình chưa cân chỉnh không đáng tin: khớp màu sản phẩm cần màn hình đã cân, mẫu thật và ánh sáng chuẩn. Các ngưỡng số trong tài liệu là điểm xuất phát, chưa được kiểm trên bộ ảnh thật của bạn.
