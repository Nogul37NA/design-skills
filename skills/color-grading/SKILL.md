---
name: color-grading
description: "Chỉnh màu video và ảnh: cân trắng, phơi sáng, màu da, khớp màu giữa các cảnh/ máy quay, look (teal-orange, phim, ấm), LUT, log/ S-Log/ Rec.709, waveform, vectorscope, DaVinci Resolve. Luôn dùng khi chỉnh màu, color grading, áp LUT, video lệch màu."
---

# Chỉnh màu video và ảnh

Chỉnh màu có hai việc khác nhau, làm theo thứ tự: **sửa cho đúng** (correction - phơi sáng, cân trắng, các cảnh khớp nhau) rồi mới **tạo cảm xúc** (grading - look). Look đẹp đặt lên hình sai chỉ cho ra hình sai có màu lạ. Người xem không để ý màu đúng, nhưng thấy ngay **da người sai** và **hai cảnh liền nhau lệch màu**.

Liên quan: `video-editing` (chỉnh màu sau khi khoá hình), `photo-art-direction` (ánh sáng lúc chụp quyết định 80% màu), `design-foundations` và `brand-identity` (bảng màu thương hiệu), `accessibility-localization` (tương phản chữ trên hình).

Làm trong CapCut (*Adjust*, *HSL*, *Curves*, nạp LUT) hoặc DaVinci Resolve (cây node chuẩn, scope, khớp cảnh, LUT): xem `video-editing/references/capcut-davinci.md`. Chỉ màu (selective color) & chỉnh màu nhanh chân dung trên CapCut: `references/selective-color-capcut.md`. Look theo mood video: `video-editing/references/mood-recipes.md`.

## Quy trình

1. **Hỏi**: tư liệu quay bằng gì, **hồ sơ màu nào** (Rec.709 thường, log, HDR/ HLG, RAW), xem ở đâu (điện thoại, web, TV, màn LED), cảm xúc/ thương hiệu muốn gì, có ảnh/ phim mẫu không, có người trong hình không (da là mốc), số cảnh và số máy quay.
2. **Đo trước khi chỉnh**: `analyze` các cảnh (bảng lệch giữa các cảnh), `scopes` cho cảnh chính. Mắt thích nghi rất nhanh với màu sai - scope thì không.
3. **Sửa từng cảnh** theo thứ tự ở dưới, cảnh "anh hùng" (đẹp nhất, có người) làm trước rồi khớp các cảnh khác theo nó.
4. **Khớp cảnh**: trong một phân đoạn, các cảnh phải như cùng một lúc, cùng một nơi. `match` cho điểm khởi đầu.
5. **Look**: một look cho cả phim, cường độ vừa phải (`lut --look … --intensity 0.6`). Xem `references/looks-and-pipeline.md`.
6. **Kiểm**: `apply --split --frame` ở vài cảnh (sáng nhất, tối nhất, có da, có màu thương hiệu); xem trên **điện thoại** và một màn hình khác; nghỉ mắt 5 phút rồi xem lại.
7. **Xuất** đúng nhãn màu (BT.709 cho SDR) và xem lại tệp đã xuất trên trình phát thật.

## Thứ tự chỉnh một cảnh (đừng đảo)

| Bước | Việc | Nhìn vào đâu |
|---|---|---|
| 0 | Chuyển log/ RAW về không gian làm việc (LUT/ chuyển đổi của hãng máy) | Hình hết bạc, tương phản bình thường |
| 1 | **Phơi sáng**: điểm đen, điểm trắng, rồi vùng trung | Waveform: đen sát đáy nhưng không bệt, trắng gần đỉnh nhưng không cháy |
| 2 | **Cân trắng**: nhiệt độ (lam - vàng) rồi tint (lục - đỏ tím) | Vùng trắng/ xám về tâm vectorscope; RGB parade bằng nhau ở vùng trung tính |
| 3 | **Tương phản** và đường cong | Tách chủ thể khỏi nền; giữ chi tiết ở da |
| 4 | **Bão hoà** | Vectorscope không vượt các ô đích; da không cam rực |
| 5 | **Da người** | Nằm trên đường màu da; sáng da trên waveform khoảng 50-70% tuỳ tông da |
| 6 | Chỉnh **vùng** (trời, nền, mặt, sản phẩm) | Dẫn mắt về chủ thể; vừa đủ |
| 7 | **Look** | Sau cùng, một lớp riêng, bật/ tắt để so |

Chi tiết từng bước, cách đọc scope, cách khớp cảnh: `references/color-correction.md`.

## Script

```bash
py scripts/gradekit.py analyze a.mp4 b.mp4 c.mp4            # số đo + cảnh báo từng cảnh, bảng lệch giữa các cảnh
py scripts/gradekit.py scopes a.mp4 --at 3.5 --out scopes.png   # khung hình + waveform + vectorscope
py scripts/gradekit.py looks                                 # 8 look có sẵn
py scripts/gradekit.py lut --look teal-orange --intensity 0.7 --out look.cube
py scripts/gradekit.py lut assets/grade.example.json --out thuong-hieu.cube   # LUT từ thông số riêng
py scripts/gradekit.py match b.mp4 --ref a.mp4 --out b-khop.cube              # đưa cảnh b về gần cảnh a
py scripts/gradekit.py apply a.mp4 --lut look.cube --split --frame 3.5 --out truoc-sau.png
py scripts/gradekit.py apply a.mp4 --lut look.cube --out a-mau.mp4            # H.264 CRF 18, tiếng giữ nguyên
```

- `analyze` đo: độ sáng (trung bình, 1%, 50%, 99%), % cháy sáng và bệt đen, cân trắng ở vùng trung tính (đỏ-lam, lục), bão hoà, góc màu của vùng giống da so với đường màu da (~123° trên vectorscope). Nhận cả ảnh và video (lấy 5 khung rải đều, đổi bằng `--frames`).
- `grade.json`: `exposure` (stop), `temperature`/ `tint` (-100…100), `lift`/ `gamma`/ `gain` theo [R, G, B], `contrast` quanh `pivot`, `curve` (độ cong chữ S 0-1), `saturation`, `fade` (nâng đen), `split` (màu vùng tối, vùng sáng, lượng), `look` (lấy look có sẵn làm nền), `intensity` (0-1).
- LUT xuất ra là `.cube` 33 điểm (đổi `--size 17|65`), dùng được trong Premiere, DaVinci Resolve, Final Cut, CapCut, OBS, Photoshop và ffmpeg (`lut3d`).
- Look có sẵn: `clean-pop`, `warm-film`, `teal-orange`, `cool-clean`, `vintage-fade`, `bw-contrast`, `moody-dark`, `neutral`.

## Giới hạn - nói rõ

- Số đo tính trên khung hình thu nhỏ, giá trị đã mã hoá gamma 8 bit: đủ để **phát hiện lệch và so cảnh**, không thay scope của phần mềm chỉnh màu và **màn hình đã cân chỉnh**. Claude không "nhìn" màu như người: kết luận thẩm mỹ cuối cùng cần mắt người trên màn hình tốt.
- Dò vùng da dựa trên khoảng màu: tường gỗ, cát, đồ ăn màu cam cũng bị tính; cảnh không có người thì bỏ qua dòng này. Đường màu da áp dụng cho **mọi tông da** (khác nhau ở độ sáng và bão hoà, không ở góc màu), nhưng ánh sáng màu có chủ ý (neon, hoàng hôn) sẽ lệch - đó không phải lỗi.
- LUT của script giả định đầu vào **Rec.709/ sRGB**. Tư liệu log phải qua LUT chuyển đổi của hãng máy trước; script không có các LUT đó, không xử lý RAW, không tone-map HDR.
- `match` chỉ khớp trung bình và độ tản từng kênh RGB: là điểm khởi đầu, sai khi hai cảnh khác nội dung. LUT không thay được chỉnh **theo vùng** (mặt nạ, bám chuyển động).
- `apply` mã hoá lại video 8 bit H.264: dùng để xem trước và giao nhanh. Bản chỉnh màu nghiêm túc làm trong phần mềm dựng/ chỉnh màu trên tư liệu gốc, 10 bit trở lên nếu có.
- Màu sau khi đăng còn bị nền tảng nén lại và màn hình người xem làm lệch: kiểm trên thiết bị thật, đừng đuổi theo độ chính xác tuyệt đối.
