# Kết quả đo gọi đúng skill

Đo bằng `run.py` trên 167 câu (155 câu nên gọi skill, 12 câu không nên gọi), model sonnet, mỗi câu một lượt, ngày 11/12/2026.

| Lần đo | Mô tả skill | Token luôn nạp mỗi phiên | Gọi đúng skill | Gọi nhầm skill khác | Câu không liên quan bị gọi skill |
|---|---|---|---|---|---|
| Mốc | Bản cũ (~78.000 ký tự) | ~36.000 | 98/155 (63%) | 3 | 0/12 |
| 1 | Rút gọn (~14.700 ký tự) | ~9.000 | 117/155 (75%) | 0 | 0/12 |
| 2 | Rút gọn + "Luôn dùng khi…" | ~9.400 | 141/155 (91%) | 0 | 0/12 |

Mỗi câu chỉ chạy một lần nên có sai số ngẫu nhiên vài câu. Câu còn trượt ở lần 2 phần lớn là câu nhắc tới tệp không có ("logo này", "font này"), Claude đi tìm tệp trước khi gọi skill.

## Lần 3 - 13/12/2026: thêm câu khó, sửa mô tả 13 skill

Thêm 38 câu (205 câu: 187 nên gọi skill, 18 không nên gọi):
- `phan-biet` (24 câu): câu dễ nhầm giữa hai skill (social/ display-ads, video ngắn/ storyboard/ dựng, ảnh: chọn/ chỉnh/ chỉ đạo chụp…).
- `nhac-tep` (8 câu, cùng 6 câu cũ có chữ "này"): câu nhắc tới tệp, chạy trong thư mục có sẵn tệp mẫu (`files`), cho tới 4 lượt.
- `gan-linh-vuc` (6 câu): gần thiết kế nhưng không nên gọi skill (âm lịch hôm nay, mua máy ảnh…).

Phát hiện: khi đã thấy tệp, Claude tự viết script xử lý luôn, bỏ qua skill; với câu hỏi kiến thức ngắn
("tràn lề bao nhiêu", "nên dùng biểu đồ nào") Claude trả lời thẳng. Sửa câu "Luôn dùng khi…" của 13 skill:
nói rõ cả khi người dùng đưa sẵn tệp và khi chỉ hỏi nhanh.

| Model | Bản mô tả | Gọi đúng skill | Câu cũ | Dễ nhầm | Nhắc tệp | Gọi nhầm skill khác | Câu không liên quan bị gọi skill |
|---|---|---|---|---|---|---|---|
| sonnet | trước khi sửa | 166/187 (89%) | 155/167 | 22/24 | 1/8 | 0 | 0/18 |
| sonnet | sau khi sửa | **185/187 (99%)** | 166/167 | 24/24 | 7/8 | 0 | 0/18 |
| haiku | sau khi sửa | 157/187 (84%) | - | - | - | 0 | 0/18 |

- Chi phí một lượt 205 câu: sonnet ~15,7 USD, haiku ~0,9 USD.
- Haiku trượt chủ yếu vì chạy Bash xem thư mục trước khi chọn skill (24/30 câu trượt), kể cả câu không nhắc tệp:
  đó là thói quen của model, sửa mô tả không giải quyết được mà còn tốn token mỗi phiên.
- Chưa đo opus (đắt). Mỗi câu chạy một lần; các câu trượt đã chạy lại 2-3 lần khi sửa.
- Lệnh: `python3 evals/trigger/run.py --out kq.json`, chỉ chạy lại câu trượt: `--rerun kq.json --repeat 3`.

