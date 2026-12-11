---
name: copy-editing-vi
description: "Biên tập bản thảo và văn bản tiếng Việt: sửa câu lủng củng, lỗi chính tả (hỏi/ ngã, s/x, i/y), viết hoa, dấu câu, số - ngày - tiền, thuật ngữ nhất quán, câu rườm, văn dịch cho tự nhiên, ghi chú cho tác giả. Luôn dùng khi được nhờ biên tập, sửa văn, soát chính tả, hiệu đính bản dịch, rà bản thảo sách/ báo cáo/ bài viết. Bản đã dàn trang sắp in thì dùng proofreading-pre-press."
---

# Biên tập bản thảo tiếng Việt

Biên tập là làm cho bản thảo **nói đúng điều tác giả muốn nói, bằng giọng của tác giả, với ít vướng víu nhất cho người đọc**. Người biên tập giỏi sửa ít hơn người ta tưởng: mỗi thay đổi phải có lý do nói ra được (sai, mơ hồ, không nhất quán, hoặc cản người đọc) - "tôi thích thế này hơn" không phải lý do.

Liên quan: `ux-writing` (chữ giao diện, quy ước viết sản phẩm số), `editorial-layout` (dàn trang, lỗi dàn trang sau biên tập), `book-cover-design` (lời giới thiệu bìa 4), `business-documents` (thể thức văn bản), `subtitle-captioning` (phụ đề), `accessibility-localization` (ngôn ngữ dễ hiểu, bản địa hoá).

## Ba mức biên tập - xác định trước khi sửa một chữ

| Mức | Hỏi gì | Sửa gì | Không làm |
|---|---|---|---|
| **Nội dung, cấu trúc** | Bản thảo có đạt mục đích với người đọc này không? | Bố cục, thứ tự, thiếu/ thừa phần, lập luận, mạch truyện | Chưa sửa câu chữ (phần này còn bị viết lại) |
| **Câu chữ** (copy edit) | Từng câu có đúng, rõ, gọn, nhất quán không? | Chính tả, ngữ pháp, dùng từ, câu rườm, thuật ngữ, viết hoa, số liệu, quy ước | Không viết lại theo giọng mình; không đổi cấu trúc lớn |
| **Soát lỗi** (đọc bông) | Còn lỗi nào lọt trước khi phát hành? | Lỗi đánh máy, dấu câu, khoảng trắng, lỗi dàn trang | Không sửa văn; mọi thay đổi lớn hơn một từ phải hỏi |

Làm **đúng mức được giao** và theo thứ tự trên. Sửa dấu phẩy ở một chương sắp bị cắt là phí công; viết lại câu ở vòng đọc bông là phá lịch in.

## Quy trình

1. **Nhận việc**: mức biên tập, loại văn bản và người đọc, giọng mong muốn, quy ước có sẵn (của nhà xuất bản/ công ty), hạn, cách nhận phản hồi (Track Changes, gợi ý trong Google Docs, bảng ghi chú), **quyền sửa** (sửa thẳng hay chỉ đề xuất).
2. **Đọc lượt đầu không sửa**: nắm ý, giọng, lỗi lặp lại. `stats` cho quy mô; `check` cho bức tranh lỗi cơ học; `stylesheet` rút quy ước đang dùng.
3. **Chốt bảng quy ước** (style sheet) với tác giả/ chủ biên: mọi quyết định "hoà hay hòa", "kỹ hay kĩ", viết hoa, số, tên riêng. Xem `references/vietnamese-style.md`.
4. **Dọn lỗi cơ học bằng máy**: `fix` (khoảng trắng, dấu câu, NFC, thống nhất dấu thanh/ nháy/ ba chấm, thuật ngữ) để mắt người dành cho nghĩa.
5. **Biên tập bằng mắt**, theo `references/editing-method.md`: mỗi lượt một việc; thay đổi nghĩa thì **ghi chú hỏi tác giả**, không tự quyết.
6. **Trả bản**: bản có đánh dấu thay đổi (`diff` → HTML, hoặc Track Changes), danh sách câu hỏi, bảng quy ước đã cập nhật, tóm tắt các loại sửa chính.
7. **Vòng sau**: tác giả trả lời → dọn → đọc lại **toàn bộ** một lượt sạch → `check` lần cuối → đọc bông sau dàn trang.

## Nguyên tắc cốt lõi

- **Giữ giọng tác giả.** Sửa lỗi, không sửa phong cách. Lặp có chủ ý, câu dài có nhịp, phương ngữ trong lời thoại: để yên.
- **Nhất quán thắng "đúng nhất".** Tiếng Việt có nhiều điểm hai cách đều được chấp nhận (hoà/ hòa, kỹ/ kĩ, viết hoa chức danh). Chọn một, ghi vào bảng quy ước, áp cho cả bản thảo.
- **Không chắc thì tra, không tra được thì hỏi.** Tên riêng, số liệu, trích dẫn, ngày tháng: đối chiếu nguồn; không "sửa cho hợp lý".
- **Mỗi lượt một việc**: lượt cấu trúc, lượt câu, lượt nhất quán, lượt số liệu - tên riêng, lượt cuối đọc thành tiếng. Mắt không bắt được mọi loại lỗi cùng lúc.
- **Sửa ít nhất đủ dùng**: đổi một từ được thì không viết lại câu.
- **Ghi chú lịch sự, cụ thể, có đề xuất**: "Câu này có thể hiểu hai cách (A hoặc B) - anh/ chị muốn nói ý nào? Nếu A, đề xuất: …"
- **Máy bắt lỗi cơ học, người bắt lỗi nghĩa.** Công cụ không biết "bàn hoàn" hay "bàng hoàng", không biết câu có đúng sự thật không.

## Script

```bash
py scripts/copykit.py stats ban-thao.md                         # số chữ, câu, thời gian đọc, câu dài nhất
py scripts/copykit.py check ban-thao.md --glossary assets/glossary.example.txt
py scripts/copykit.py stylesheet ban-thao.md --out quy-uoc.md   # bảng quy ước rút từ bản thảo, để người chốt
py scripts/copykit.py fix ban-thao.md --out ban-sua.md --tone new --quotes curly --ellipsis char --glossary thuat-ngu.txt
py scripts/copykit.py fix ban-thao.md --out ban-sua.md --spelling    # sửa cả các cặp chính tả trong danh sách - xem lại bằng diff
py scripts/copykit.py diff ban-thao.md ban-sua.md --out thay-doi.html   # gạch đỏ phần bỏ, tô xanh phần thêm
```

- Đọc `.txt`, `.md`, `.docx` (chỉ lấy chữ). Bỏ qua khối mã, mã trong dòng, URL, email, phần front matter. Ghi `.txt`/ `.md`.
- Mã `check`: **U** Unicode (NFC, ký tự vô hình), **P** dấu câu - khoảng trắng, **S01** nghi sai chính tả, **G01** sai bảng thuật ngữ, **D01** lặp từ, **C** viết hoa, **L01** câu trên 45 chữ, **K01-K08** không nhất quán toàn văn (nháy, gạch, ba chấm, ngăn hàng nghìn, %, dấu thanh, i/ y, viết hoa). Mã thoát 1 nếu có LỖI.
- `fix` chỉ làm việc **an toàn**: NFC, ký tự vô hình, khoảng trắng quanh dấu câu và ngoặc, dấu cách đôi; các lựa chọn `--tone`, `--quotes`, `--ellipsis`, `--glossary`, `--spelling` chỉ chạy khi yêu cầu. Không sửa lặp từ, viết hoa, số, câu.
- `--tone new` = hoà, thuỷ, khoẻ; `--tone old` = hòa, thủy, khỏe (chỉ đổi âm tiết mở oa/ oe/ uy, không đụng "quý").
- Tệp thuật ngữ: mỗi dòng `dạng đúng <= dạng sai 1 | dạng sai 2`. Xem `assets/glossary.example.txt`.

## Giới hạn - nói rõ

- Script **không hiểu nghĩa**: không bắt được từ đúng chính tả nhưng sai chỗ (bàn hoàn/ bàng hoàng, tham quan/ thăm hỏi), sai ngữ pháp, sai sự thật, mơ hồ, lập luận hỏng. Danh sách chính tả chỉ gồm các cặp phổ biến mà dạng sai gần như không bao giờ đúng; **hỏi/ ngã và s/x nói chung không được soát** - cần người hoặc bộ kiểm chính tả có từ điển.
- Một số cảnh báo là **dương tính giả**: chữ thường sau dấu chấm của chữ viết tắt lạ, tên riêng có chữ thường theo chủ ý, dấu phẩy trong số liệu tiếng Anh. Đọc từng cảnh báo, đừng sửa mù.
- `fix --spelling` thay theo danh sách, không xét ngữ cảnh: luôn xem `diff` sau đó.
- Nguồn `.docx`: chỉ đọc chữ, **không giữ định dạng, chú thích, Track Changes**; kết quả dùng để tham chiếu khi sửa trong Word, không thay tệp Word.
- Chuẩn chính tả tiếng Việt có những điểm **chưa thống nhất** giữa các nhà xuất bản, báo, trường học (i/ y, đặt dấu thanh, viết hoa tên tổ chức): skill này không tuyên bố cách nào là duy nhất đúng - theo quy ước của nơi phát hành.
- Kiểm chứng sự thật ở mức biên tập là **đánh dấu chỗ cần kiểm**, không thay cho thẩm định chuyên môn (y tế, pháp lý, tài chính) và quy trình xuất bản theo quy định.
