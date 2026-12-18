---
name: koc-store-vlog
description: Dựng video dọc 9:16 kiểu KOC/ UGC đi sắm tại cửa hàng - quay tay đi vào cửa hàng, khung facecam bo góc, tiêu đề "một ngày sắm sửa tại" chữ nghiêng có chân, chữ ghi chú nhỏ, giá combo, sticker, địa chỉ cuối video; phân tích clip mẫu (cắt cảnh, nhịp, âm lượng). Use when asked for "vlog đi sắm, review tại cửa hàng, KOC, UGC, dắt khách đến store, video đi mua, facecam, edit giống clip TikTok này".
---

# Vlog KOC đi sắm tại cửa hàng

Rút ra từ một clip TikTok công khai xem kỹ từng giây (96 giây, KOC đi mua nệm tại một cửa hàng ở Hải Phòng, tháng 12/2026). Số đo: `references/style.md`. Cách chấm một clip mẫu và bản chấm clip này: `references/danh-gia.md`.

Dạng video: **một người mua thật kể chuyện đi mua**, không phải quảng cáo đọc lời. Người xem tin vì thấy cửa hàng thật, nhân viên thật, nằm thử thật. Ba điểm phải đạt: **câu móc là vấn đề của người mua, chữ đọc được trên mọi nền, cuối video có địa chỉ.**

Liên quan: `video-effects` (bắt buộc, script dùng chung), `capcut-draft` (giao dự án CapCut), `video-editing` (cắt khoảng lặng, cổng soát `soat.py`), `subtitle-captioning`, `sound-design`, `short-form-video` (móc, nhịp chung).

## Trước khi dựng, hỏi đủ

Ghi vào `job.md` (tạo bằng `soat.py moi` của `video-editing`). Thiếu thì `build` dừng; `sheet` và `build --draft` vẫn chạy.

- **Clip mẫu** khách muốn giống: có tệp thì chạy `mau` trước (mục Xem clip mẫu). Chỉ có link thì xin khách tải về; không lấy hình của clip mẫu để dựng.
- **Tư liệu đã quay**: cảnh đi tới cửa hàng, đi trong cửa hàng, nói chuyện với nhân viên, cận tay ấn/ nằm thử, bảng giá, cảnh ngoài cửa khi kết. **Facecam** là clip selfie quay cùng lúc (iPhone quay hai camera, hoặc quay riêng rồi khớp tiếng).
- **Giá, quà, hạn khuyến mãi, bảo hành, chính sách đổi trả**: chỉ lấy từ kịch bản hoặc văn bản của cửa hàng. Lời nói trong clip hay nói nhầm (clip mẫu: miệng nói bảo hành "15", chữ trên hình ghi "10 năm").
- **Có được trả tiền không** -> khoá `quangcao` trong spec. Có thì bật nhãn nội dung thương hiệu trên TikTok và ghi rõ là quảng cáo trong chú thích. Luật Quảng cáo sửa đổi có hiệu lực từ 1/1/2026 buộc người có ảnh hưởng ghi rõ nội dung quảng cáo; kiểm văn bản hiện hành trước khi khẳng định chi tiết với khách.
- **Khách nhận gì**: MP4, hay dự án CapCut để tự sửa chữ.

## Xem clip mẫu

```
python scripts/vlogkit.py mau clip-mau.mp4 --dir mau
```

Ra bảng khung theo từng giây (đánh dấu giây có cắt cảnh), `mau.json` (số lần cắt, độ dài cảnh trung bình và dài nhất, LUFS). **Mở từng bảng ra xem**, rồi chấm theo `references/danh-gia.md`: móc, cấu trúc, chữ, nhịp, tiếng, lời mời, độ thật, tuân thủ. Ghi điểm mạnh nên giữ và điểm yếu sẽ sửa trong bản của khách.

## Cấu trúc (giữ thứ tự, độ dài theo clip 60-95 giây)

| Đoạn | Giây (clip 96s) | Hình | Chữ |
|---|---|---|---|
| Móc | 0-3 | đi tới mặt tiền, facecam nói | `ghichu`: vấn đề của người mua |
| Nơi đến | 3-6 | đẩy cửa bước vào | `tieude`: "một ngày sắm sửa tại" + tên cửa hàng |
| Nhu cầu, ngân sách | 7-17 | đi giữa các kệ, facecam | `ghichu`: "budget chỉ bằng nửa tháng lương" |
| Sản phẩm | 17-30 | nhân viên giới thiệu | `tieude` nhỏ: tên sản phẩm |
| Lợi ích thấy được | 30-48 | cận tay ấn, nằm nghiêng, ngồi mép | `ghichu`: mỗi lợi ích một câu |
| Giá, quà | 49-56 | bảng giá, cận chất liệu ga | `gia`: combo, giá, quà |
| Hạn, chốt | 60-72 | mở hộp quà, sticker | `ghichu` hạn khuyến mãi, `sticker` "quất luôn" |
| Yên tâm | 72-91 | bảo hành, ngủ thử, giao hàng | `ghichu` từng chính sách |
| Địa chỉ | 92-96 | selfie ngoài cửa, chỉ tay vào biển hiệu | `diachi` |

Ngắn hơn 60 giây: bỏ đoạn yên tâm còn một câu, gộp nhu cầu vào móc.

## Quy trình

1. Cắt lời thừa (`video-editing`: `videdit.py silence`), giữ tiếng gốc: tiếng nói chuyện thật là chất của dạng này.
2. Nghe, ghi mốc của từng **ý**: vấn đề, ngân sách, tên sản phẩm, lợi ích, giá, hạn, chính sách. Chữ chỉ cho các ý này; không chạy phụ đề toàn bộ lời.
3. Viết `spec.json` theo `assets/spec.example.json`.
4. `python scripts/vlogkit.py check spec.json`: sửa hết cảnh báo hoặc ghi lý do giữ.
5. `sheet spec.json --out xem.jpg` và **mở ảnh ra xem**: chữ có đè facecam, mặt người, sản phẩm không; nền chữ có cần không. Cần xem giây cụ thể: `--at 0.5,4,12`.
6. `build spec.json --out video.mp4` (`--draft` khi thử). Đọc các dòng "lưu ý" về nền sáng.
7. Giao CapCut: `capcut spec.json --out capcut.json`, rồi `capkit.py build capcut.json` của `capcut-draft`. Facecam thành lớp hình chữ nhật: thêm mặt nạ bo góc trong CapCut. Chữ là chữ CapCut, sửa được.
8. Soát theo danh sách cuối trang.

## Spec

Thời gian tính bằng giây, đường dẫn tính từ vị trí `spec.json`.

| Toàn video | |
|---|---|
| `quangcao` | `true`/ `false`, bắt buộc khai |
| `music`, `music_volume` (0.08), `music_in` | nhạc nền nằm dưới tiếng nói |
| `audio[]` | tiếng động: `src`, `start`, `volume`, `in`, `duration` |
| `font` | `sans`, `bold`, `serif` (đường dẫn) khi khách có font riêng |

| Cảnh (`scenes[]`) | |
|---|---|
| `src`, `in`, `duration`, `volume`, `zoom` ([1.0, 1.04]), `focus` (0 giữ phần trên) | clip hoặc ảnh |
| `into` | `cut` (mặc định, như clip mẫu), `whip` (lia máy), `blur` |
| `pip` | khung facecam: `src`, `in`, `x`, `y` (tâm khung, 0-1), `w` (0.30 bề ngang), `ratio` (0.75), `round`, `volume`, `focus` (0.35). Có facecam thì tiếng cảnh tự tắt, tiếng facecam là lời nói |

| Chữ (`texts[]`) | Khoá | Hiện ra |
|---|---|---|
| `tieude` | `small`, `big` | dòng nhỏ không chân hiện lên, tên chữ nghiêng có chân xanh nhạt thu về |
| `ghichu` | `text` (tối đa 2 dòng, ngắt bằng `\n`) | chữ trắng nhỏ, bóng mềm, trồi lên |
| `gia` | `lead`, `name` (nghiêng), `price` (đậm), `note` | ba dòng căn giữa |
| `sticker` | `src` (PNG trong suốt), `text`, `w` (0.26) | chữ ở trên, ảnh bật ra rồi lắc nhẹ |
| `diachi` | `text` | ghim đỏ + địa chỉ |

Chung: `start`, `duration`, `x`, `y`, `size` (nhân cỡ), `nen` (`"auto"` mặc định: tự thêm nền tối mờ khi nền sáng; `true`; `false`).

## Quy tắc chính

- **Câu đầu là vấn đề của người mua**, nói bằng giọng đời thường ("nệm nằm 15 năm lõm hết rồi"), không mở bằng tên thương hiệu. Tên cửa hàng hiện ở giây 3-6.
- **Facecam lúc đi, toàn cảnh lúc thử.** Đoạn đi đường và đi giữa kệ có facecam bên trái, khoảng giữa khung. Khi người nói đã vào hình (ngồi, nằm thử) thì bỏ facecam.
- **Đổi hình 2-4 giây**, cảnh dài nhất dưới 6 giây trừ khi có facecam. Clip mẫu bị chùng ở các đoạn 5-8 giây một khung đứng.
- **Chữ nhỏ, ít, trắng**: cỡ khoảng 3,6% bề ngang, chữ thường, một ý một cụm. Đặt ở `y` 0.18-0.24 (trên đầu người) hoặc 0.58-0.62. Nền trần trắng của cửa hàng làm chữ trắng mất hẳn: để `nen` tự thêm nền tối.
- **Một kiểu chữ nghiêng có chân** cho tên cửa hàng và tên sản phẩm; mọi chữ khác không chân. Không thêm màu thứ ba.
- **Lợi ích phải thấy được**: tay ấn rồi nhả, nằm nghiêng ôm gối, ngồi mép nệm. Mỗi lợi ích một cảnh, một dòng chữ.
- **Tiếng**: giữ tiếng thật; chuẩn -14 LUFS (`build` tự làm; clip mẫu chỉ -18 LUFS, nhỏ hơn video khác trên feed). Nhạc nền 0.05-0.1 hoặc không có.
- **Kết**: selfie trước biển hiệu + `diachi` đứng tới giây cuối; nói tên chi nhánh. Thêm hạn khuyến mãi nếu có.
- Sticker meme dùng tối đa 2-3 lần, đúng lúc chốt giá hoặc quyết định mua.

## Không làm

- Không bịa trải nghiệm, đánh giá, giá, quà, công dụng sức khoẻ ("hỗ trợ tuần hoàn máu" chỉ dùng khi nhà sản xuất có tài liệu và khách đã duyệt).
- Không dựng clip được trả tiền mà giấu việc quảng cáo; không bỏ khoá `quangcao` cho qua cảnh báo.
- Không lấy hình, nhạc, sticker của clip mẫu hay của người khác để dựng; sticker phải có quyền dùng (tự vẽ, kho CapCut, khách cấp).
- Không quay mặt khách và nhân viên khác khi họ chưa đồng ý; làm mờ nếu lọt vào hình.
- Không đăng thay khách.

## Soát trước khi giao

Danh sách để tự sửa trong lúc dựng. Chấm bản cuối là việc của một agent mới theo `soat.py phieu`; gửi khách chỉ khi `soat.py gui` đạt.

- [ ] `check` không còn cảnh báo, hoặc mỗi cảnh báo giữ lại có lý do.
- [ ] Giây 0-1,5 có câu móc trên hình; giây 3-6 có tên cửa hàng.
- [ ] Giá, hạn, bảo hành, địa chỉ khớp văn bản của cửa hàng từng ký tự (không theo lời nói trong clip).
- [ ] Xem khung hình thật: chữ đọc được trên nền trần sáng, không đè facecam, mặt người, logo sản phẩm.
- [ ] Chữ trong `y` 0.10-0.78, không lấn cột nút bên phải (x > 0.86).
- [ ] Không có cảnh đứng yên quá 6 giây mà không có facecam.
- [ ] Âm lượng khoảng -14 LUFS, lời nói rõ hơn nhạc; tắt tiếng vẫn hiểu ý chính nhờ chữ.
- [ ] `quangcao` khai đúng; chú thích bài đăng có nhãn quảng cáo khi được trả tiền.
- [ ] Đặt cạnh clip mẫu, xem liền hai video: cùng cỡ chữ, cùng nhịp.
