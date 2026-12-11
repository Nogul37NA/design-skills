# Quy trình hậu kỳ, duyệt, xuất và giao

## 1. Nhận và tổ chức tư liệu

- **Sao lưu trước khi làm**: 2 bản trên 2 ổ khác nhau (tốt hơn: 3 bản, 1 bản ở nơi khác). Không dựng trực tiếp trên thẻ nhớ.
- **Cây thư mục**:
  ```
  2026-12_TenDuAn/
    01_tu-lieu/  (theo ngày quay / máy: A-cam, B-cam, dien-thoai, man-hinh)
    02_am-thanh/ (thu-roi, nhac, tieng-dong, loi-doc)
    03_do-hoa/   (logo, phong, anh, lower-third)
    04_du-an/    (tệp dự án phần mềm dựng, có số phiên bản)
    05_xuat/     (duyet/, giao/, master/)
    06_tai-lieu/ (kich-ban, go-bang, ghi-chu-duyet, giay-phep-nhac)
  ```
- **Đặt tên tệp xuất**: `TenDuAn_noi-dang_ti-le_vNN_YYYYMMDD.mp4` - ví dụ `BinhMinh_reels_9x16_v03_20261208.mp4`. Không dùng "final", "final2", "chot-that".
- **Ghi lại** fps, độ phân giải, hồ sơ màu của từng nguồn (`probe`).

### Xử lý tư liệu "khó" ngay từ đầu

| Dấu hiệu (`probe`) | Vấn đề | Xử lý |
|---|---|---|
| VFR (fps danh định khác trung bình) | Quay điện thoại, ghi màn hình: tiếng lệch dần trong phần mềm dựng | Đổi về fps cố định trước khi dựng: `ffmpeg -i in.mp4 -vf fps=30 -c:v libx264 -crf 16 -c:a copy out.mp4` |
| HDR (smpte2084/ HLG) | Xuất SDR bị bạc/ gắt màu | Tone-map trong phần mềm dựng có quản lý màu; hoặc quay lại ở SDR |
| Metadata xoay | Khung hiển thị khác khung lưu | Kiểm khung sau khi nhập; xuất lại nếu phần mềm bỏ qua metadata |
| Xen kẽ (interlaced) | Răng cưa khi chuyển động | Khử xen kẽ (yadif/ bwdif) trước khi dựng |
| Nhiều fps trong một dự án | Giật khi trộn 25 và 30 | Chọn fps dự án theo **nơi giao** và nguồn chính; nguồn khác chuyển đổi có kiểm soát |
| Tệp 4K nặng, máy yếu | Dựng giật | Tạo **proxy** (bản nhẹ cùng tên, cùng fps, cùng độ dài) rồi nối lại bản gốc khi xuất |

**Chọn fps dự án**: 24/ 25 cho phim, kể chuyện (25 ở vùng điện 50 Hz như Việt Nam để tránh nháy đèn); 30 cho mạng xã hội, màn hình; 50/ 60 cho thể thao, game, hoặc để làm chậm. Không đổi fps giữa chừng.

## 2. Các bản dựng

| Bản | Mục tiêu | Chưa cần |
|---|---|---|
| Lắp ráp (assembly) | Mọi đoạn dùng được, theo thứ tự câu chuyện | Nhịp, tiếng, màu |
| **Thô** (rough cut) | Cấu trúc đúng, độ dài gần đích (dư 10-20%) | Chuyển cảnh, nhạc chính thức |
| **Tinh** (fine cut) | Nhịp từng điểm cắt, B-roll, J/L-cut, nhạc tạm đúng chỗ | Màu, trộn tiếng cuối |
| **Khoá hình** (picture lock) | Không đổi độ dài nữa; khách **ký duyệt** | - |
| Hoàn thiện | Tiếng, màu, đồ hoạ, phụ đề | - |
| Giao | Xuất theo nền tảng, soát, lưu trữ | - |

Lưu **phiên bản dự án** mỗi mốc (`_v01`, `_v02`); không ghi đè.

## 3. Vòng duyệt

- Gửi bản duyệt **nhẹ, có mã giờ** (`export --preset review --label "DUYET v2"`), kèm: đây là bản gì, cần duyệt điều gì ở vòng này (cấu trúc? nhịp? chữ?), **điều chưa xong** (màu tạm, nhạc tạm), hạn phản hồi.
- Ghi chú **theo mã giờ**, mỗi ghi chú một việc: `00:00:12:05 - bỏ câu "như đã nói"`. Một người phía khách **tổng hợp** và giải quyết mâu thuẫn nội bộ trước khi gửi.
- Thoả thuận **số vòng** (thường 2-3) và điều gì tính là thay đổi phạm vi (đổi kịch bản sau khoá hình).
- Mỗi vòng trả lời từng ghi chú: đã sửa/ không sửa vì…/ cần làm rõ. Ghi vào nhật ký phiên bản.
- Ghi chú mơ hồ ("chưa đã", "nhanh hơn") → hỏi lại bằng **ví dụ cụ thể** hoặc đưa 2 phương án.

## 4. Xuất

### Thông số chung an toàn (video trực tuyến SDR)

- **Hộp chứa** MP4, **hình** H.264 High, **điểm ảnh** yuv420p 8 bit, quét liên tục, điểm ảnh vuông, **màu** BT.709.
- **Tiếng** AAC-LC, 48 kHz, stereo, 192-320 kb/s.
- **fps** giữ như dự án (không tự đổi 25 ↔ 30).
- **`faststart`** (moov ở đầu) để phát được khi đang tải.
- Nền tảng **mã hoá lại** mọi thứ tải lên: giao tệp **chất lượng cao hơn cần thiết** (CRF thấp/ bitrate cao) để sau khi nén lại vẫn đẹp. Tệp nhúng web tự phục vụ thì ngược lại: cân dung lượng.
- H.265/ HEVC, AV1 nhỏ hơn ở cùng chất lượng nhưng tương thích kém hơn; chỉ dùng khi nơi nhận nói rõ.

### Theo nơi đăng (đối chiếu hướng dẫn hiện hành - các con số độ dài/ dung lượng thay đổi thường xuyên)

| Nơi | Khung | Ghi chú dựng |
|---|---|---|
| YouTube | 16:9, 1080p hoặc 4K | Tải 4K được nền tảng nén ở chất lượng tốt hơn; ảnh bìa riêng; chương mục theo mã giờ trong mô tả |
| YouTube Shorts, Reels, TikTok | 9:16, 1080x1920 | Hook 3 giây; chữ trong vùng an toàn; nhiều người xem không bật tiếng → có caption |
| Bảng tin Facebook/ Instagram/ LinkedIn | 4:5 hoặc 1:1 (chiếm màn hình hơn 16:9) | Tự phát không tiếng: 3 giây đầu phải hiểu bằng hình + chữ |
| Web tự phục vụ | 16:9, 720p-1080p | `web` preset; thêm ảnh poster; cân nhắc nhiều mức chất lượng nếu video dài |
| Trình chiếu sự kiện/ màn LED | Theo **độ phân giải thật** của màn | Hỏi kỹ thuật viên: codec, fps, có tiếng không, tỉ lệ lạ (LED thường không phải 16:9) |
| TV/ rạp/ OTT | Theo **bản đặc tả giao hàng** | Không tự suy: codec (ProRes, XDCAM, DCP…), âm lượng, thanh màu, mã giờ bắt đầu |

### Bản master
- Một bản **không nén mạnh** (ProRes 422 HQ + PCM, `export --preset master`), **không chữ/ logo/ phụ đề** nếu có thể (bản "sạch"), cộng bản có đồ hoạ.
- Tiếng tách lớp (thoại, nhạc, tiếng động) nếu khách có thể làm bản ngôn ngữ khác.

## 5. Soát tệp giao (QC)

`check` làm phần máy đo được. Phần còn lại là **xem hết tệp đã xuất**, từ đầu đến cuối, có tiếng:

- [ ] Đúng phiên bản, đúng tên tệp, đúng khung và độ dài
- [ ] Khung đầu **không đen**, là hình đẹp (thường thành ảnh xem trước); không thừa đen/ lặng ở cuối
- [ ] Không khung nháy (flash frame), không hở đen giữa hai clip, không "media offline"
- [ ] Tiếng và hình **đồng bộ** ở đầu, giữa, cuối
- [ ] Âm lượng đạt đích, lời rõ trên loa điện thoại, không méo, không nhạc đè lời
- [ ] Chính tả mọi chữ trên hình, tên và chức danh, số liệu, logo đúng bản
- [ ] Chữ trong vùng an toàn, phụ đề không che mặt/ chữ khác
- [ ] Màu da tự nhiên, các cảnh khớp nhau, không cảnh quên chỉnh
- [ ] Quyền dùng nhạc, hình, phông có giấy tờ; thông tin bắt buộc (nếu là quảng cáo ngành có quy định)
- [ ] Xem thử trên **điện thoại thật**, và trên nền tảng ở chế độ riêng tư trước khi công khai

## 6. Giao và lưu trữ

Gói giao: tệp theo từng nơi đăng, ảnh bìa, phụ đề rời (`.vi.srt`), bản master, **ghi chú giao** (thông số, phiên bản, nhạc và giấy phép, điều cần biết khi đăng).

Lưu trữ sau dự án: tệp dự án + tư liệu **đã dùng** + master + giấy phép + ghi chú, ở 2 nơi. Ghi hạn lưu đã thoả thuận với khách. Tư liệu có người (nhất là trẻ em, nhân viên, khách hàng): lưu và dùng lại theo đúng điều đã được đồng ý.
