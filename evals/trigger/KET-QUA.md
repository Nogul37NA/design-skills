# Kết quả đo gọi đúng skill

Đo bằng `run.py` trên 167 câu (155 câu nên gọi skill, 12 câu không nên gọi), model sonnet, mỗi câu một lượt, ngày 11/12/2026.

| Lần đo | Mô tả skill | Token luôn nạp mỗi phiên | Gọi đúng skill | Gọi nhầm skill khác | Câu không liên quan bị gọi skill |
|---|---|---|---|---|---|
| Mốc | Bản cũ (~78.000 ký tự) | ~36.000 | 98/155 (63%) | 3 | 0/12 |
| 1 | Rút gọn (~14.700 ký tự) | ~9.000 | 117/155 (75%) | 0 | 0/12 |
| 2 | Rút gọn + "Luôn dùng khi…" | ~9.400 | 141/155 (91%) | 0 | 0/12 |

Mỗi câu chỉ chạy một lần nên có sai số ngẫu nhiên vài câu. Câu còn trượt ở lần 2 phần lớn là câu nhắc tới tệp không có ("logo này", "font này"), Claude đi tìm tệp trước khi gọi skill.
