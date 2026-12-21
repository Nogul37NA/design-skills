---
name: interview-meme-style
description: "Dựng video dọc 9:16 kiểu \"phỏng vấn hài - bị REJECTED\" (trend câu hỏi xong trả lời xong có nhạc, giống các clip phỏng vấn nhân viên Viettel): khung video bo góc trên nền đen, câu hỏi chữ vàng từ khoá đỏ, khoảng lặng ngượng, cắt zoom vào người trả lời, chữ bật nghiêng ở câu chốt, khung thu nhỏ + dấu REJECTED đập xuống + nhạc + chữ chạy kiểu credit (tên, địa chỉ quán). Có rejectkit.py dựng MP4 từ spec. Use when asked for phỏng vấn kiểu Viettel, trend REJECTED, phỏng vấn hài, hỏi xoáy đáp xoay, street interview meme."
---

# Video phỏng vấn hài kiểu "REJECTED"

Rút ra từ clip mẫu của trang Viettel Lai Châu ("Góc trải lòng...", 25,7 giây, 3 vòng hỏi đáp), đo từng khung. Số đo chi tiết: `references/style.md`. Đây là ghi chép một trend công khai. Không dùng lại hình, tên hay logo Viettel.

Cái buồn cười nằm ở **nhịp**, không nằm ở hiệu ứng: hỏi nghiêm túc → im lặng ngượng → trả lời "lật" → bị đóng dấu loại ngay lập tức → nhạc + credit chạy như hết phim. Lặp lại 3-5 lần, mỗi lần một câu.

Liên quan: `short-form-video` (hook, đăng), `video-editing` (`soat.py`, cắt), `sound-design` (nhạc), `subtitle-captioning`, `capcut-draft` (khi khách muốn tự sửa).

## Cấu trúc một vòng (6-11 giây)

| Đoạn | Trong clip mẫu | Ghi chú |
|---|---|---|
| Câu hỏi | 0 - 2,3s, khung rộng thấy cả hai người, chữ câu hỏi hiện ngay từ khung đầu | vàng, từ khoá đỏ, 2 dòng, 1/5 dưới khung |
| Khoảng lặng | 0,5 - 2s im, người được hỏi nghĩ, liếc mắt | **giữ lại**, đừng cắt khoảng lặng ở đây |
| Zoom | cắt thẳng sang cỡ cận người trả lời (khoảng 1,4 lần), chữ câu hỏi tắt cùng lúc | cắt trong khoảng lặng, trước khi trả lời |
| Trả lời | câu ngắn, có cú lật | chữ bật vàng nghiêng 15-25° đúng chữ chốt, 1-3 tiếng |
| Thu khung | 0,87s, đều (không ease), bắt đầu khoảng 0,6s trước khi hết lời | 980x960 → 716x720, dịch lên trên |
| Dấu + nhạc | dấu đỏ to gấp 2,8 lần đập xuống trong 0,16s, khung rung nhẹ, nhạc vào cùng lúc | tiếng nói tắt ở đây |
| Chữ chạy | credit chữ có chân, căn giữa, chạy từ y = 1454 lên, 300 px/giây, khoảng 2,4s | rồi cắt thẳng sang vòng sau |

## Trước khi dựng, hỏi đủ

- **Clip gốc** và mỗi clip là câu hỏi nào. Một clip một câu, quay dọc, có cả người hỏi và người trả lời trong hình.
- **Đoạn chữ chạy** đúng từng chữ khách gửi (tên quán, hệ thống, địa chỉ các cơ sở). Lỗi gõ như "Ngõ1" sửa thành "Ngõ 1" thì nói lại với khách.
- **Nhạc**: không tách nhạc từ clip của trang khác. Khách muốn đúng bài của clip mẫu thì nhờ khách dò tên bài (Shazam đúng đoạn đóng dấu) rồi lấy từ kho nhạc CapCut/ TikTok. Trend dùng âm thanh thịnh hành, thường gắn khi đăng trên TikTok. Có tệp nhạc được phép dùng thì khai `sting`. Không có thì script tạo nhạc tạm, **phải thay trước khi đăng**.
- Thứ tự vòng: vòng đầu là câu buồn cười nhất (làm hook).
- Giao MP4 hay dự án CapCut để khách tự sửa (`capcut-draft`).

## Quy trình

1. Chép lời có mốc từng từ: `python scripts/rejectkit.py words clip1.mp4 clip2.mp4 ...` (cần `pip install faster-whisper`). Mô hình nhỏ nghe sai tiếng Việt nhiều, dùng `large-v3` và **nghe lại** những câu đưa lên chữ.
2. Với mỗi clip ghi mốc theo giờ clip gốc: `in` (ngay trước câu hỏi, bỏ lần quay hỏng), `punch` (trong khoảng lặng, sau câu hỏi khoảng 0,3s), `end` (hết từ cuối của câu trả lời), `pop.at` (chữ chốt).
3. Xem khung hình để đặt `frame_y` (mép trên của khung vuông, 0-1) và `face` (tâm mặt người trả lời, x/y 0-1 theo khung gốc).
4. Viết `spec.json` theo `assets/spec.example.json`. Câu hỏi: đánh dấu từ khoá đỏ bằng `*...*`.
5. Khách cần sửa chữ trong CapCut (đọc trước `capcut-draft/references/loi-da-gap.md`): `capcut spec.json --dir capcut --name "Tên v1"` xuất mỗi vòng một clip (khung, zoom, dấu, tiếng nói; không chữ, không nhạc) cùng `capcut.json`, rồi `capkit.py build capcut.json --root <thư mục> --copy` và `pack` (`capcut-draft`). Câu hỏi, chữ bật, chữ REJECTED và credit thành chữ CapCut (clip chỉ vẽ viền dấu; chữ dấu đập xuống bằng keyframe scale); nhạc intro và nhạc đóng dấu là tệp riêng ở mỗi vòng. Credit trong bản CapCut: mỗi khối "tiêu đề / nội dung" một chữ, chạy đúng 300 px/giây như mẫu, tắt hẳn khi tới giữa vùng mờ (không mờ dần: CapCut 10 luôn vẽ chữ trên lớp hình, đã thử dải đen che chữ và không được).
6. `check spec.json` → `sheet spec.json --out xem.jpg` và **mở ảnh ra xem** (mỗi hàng một vòng: câu hỏi, zoom, chữ bật, dấu, credit, cuối vòng) → `build spec.json --out video.mp4 --draft` → xem → bỏ `--draft`.
7. Soát theo danh sách cuối trang, rồi `soat.py` của `video-editing` nếu có `job.md`.

## Spec

Thời gian theo **giờ của clip gốc** (giây), đường dẫn tính từ vị trí `spec.json`.

| Khoá vòng | Ý nghĩa |
|---|---|
| `src`, `in`, `end` | clip, điểm vào, lúc hết lời trả lời |
| `punch`, `zoom`, `face` | lúc cắt sang cận, độ phóng (1,4), tâm mặt [x, y] |
| `frame_y` | mép trên của khung rộng (0,2-0,3 với người đứng, ~0,26 với người ngồi) |
| `question` | câu hỏi, `*từ khoá*` màu đỏ; `q_until` nếu muốn tắt chữ khác lúc `punch` |
| `pop` | `text`, `at`, `x`, `y` (theo khung, mặc định 0,5/0,72), `size`, `angle` (20) |
| `stamp_pos`, `stamp_width`, `stamp_angle`, `tail`, `shrink_before`, `pop_hold` | chỉnh dấu và nhịp cuối vòng khi cần. Chữ bật tắt đúng lúc khung bắt đầu thu nhỏ; chữ chốt rơi vào từ cuối thì khung thu nhỏ lùi lại cho chữ hiện đủ `pop_hold` (0,6s) |

Toàn video: `credits` (mỗi phần tử một dòng, `""` là dòng trống, dòng đầu to hơn), `stamp_text`, `sting`, `sting_in` (bắt đầu từ giây nào của tệp nhạc), `sting_volume`, `intro` (nhạc đầu mỗi vòng, chạy tới lúc cắt zoom), `intro_volume` (0,4), `intro_duration`, `voice_volume`, `fonts`, `grade` (tăng nhẹ bão hoà, mặc định bật).

Font mặc định (OFL, tải theo `assets/fonts/DOC-TOI.txt`), chọn bằng cách đặt cạnh chữ trong clip mẫu: **Shantell Sans** (trục Informal 100, Bounce 40) cho câu hỏi và chữ bật, **Texturina** (opsz 12, wght 340) cho credit, **Alfa Slab One** cho dấu. Clip mẫu dùng font của CapCut; ba font này là bản miễn phí gần dáng nhất trong khoảng 50 font đã thử.

## Quy tắc chính

- **Câu hỏi nghiêm túc, câu trả lời lật.** Cú lật phải nằm ở nửa sau câu trả lời ("Không, nhưng mà..."). Câu trả lời dài hơn 2 câu thì cắt bớt.
- **Không cắt khoảng lặng giữa hỏi và đáp**, chỉ cắt nó ngắn lại nếu dài hơn 2 giây.
- **Chữ ít**: chỉ câu hỏi và một chữ bật mỗi vòng. Không phụ đề câu trả lời.
- Chữ bật không che mặt, đặt ngang ngực người trả lời.
- **Nhịp cuối vòng giữ y hệt mọi vòng** (thu khung, dấu, nhạc, credit). Sự lặp lại là cái hài.
- Credit lặp ở mọi vòng, nên địa chỉ đọc được qua nhiều lần xem; không cần chạy chậm.
- Ánh sáng tự nhiên, thấy biển hiệu quán trong khung rộng nếu được. Mic cầm tay hướng vào người nói.

## Không làm

- Không dùng tên, logo, đồng phục, nhạc của trang mẫu.
- Không bịa câu trả lời, không lồng tiếng thay người thật.
- Không đăng thay khách. Nhạc tạm của script không phải nhạc để đăng.

## Soát trước khi giao

- [ ] Câu hỏi trên hình khớp lời nói từng chữ (nghe lại, mô hình chép lời hay sai dấu).
- [ ] Credit khớp chữ khách gửi từng ký tự, đủ dấu tiếng Việt.
- [ ] Mỗi vòng: chữ câu hỏi tắt đúng lúc cắt zoom; chữ bật trúng từ chốt (lệch dưới 0,2s).
- [ ] Dấu đập đúng lúc nhạc vào; không còn tiếng nói lọt sau dấu.
- [ ] Khung cận không cắt mất cằm hay đỉnh đầu; chữ không che mặt.
- [ ] Clip hết hình trước khi hết vòng thì đứng hình: xem đoạn đó có lộ không.
- [ ] Đã thay nhạc tạm bằng nhạc được phép dùng, hoặc ghi rõ cho khách gắn âm thanh khi đăng.
- [ ] Xem liền với clip mẫu: cùng nhịp, cùng cỡ khung.
