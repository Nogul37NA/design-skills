# Phương pháp biên tập: các lượt đọc, ghi chú, đọc bông, bàn giao

## 1. Nhận việc - hỏi đủ trước khi nhận

- **Mức biên tập** (cấu trúc/ câu chữ/ soát lỗi) và **quyền sửa** (sửa thẳng, sửa có theo dõi, hay chỉ ghi chú).
- Loại văn bản, **người đọc**, nơi phát hành, giọng mong muốn.
- Quy ước có sẵn: sổ tay biên tập của nhà xuất bản/ toà soạn/ công ty, bảng thuật ngữ, các tập trước trong cùng bộ.
- Độ dài (số chữ - `stats`), hạn, số vòng, cách trao đổi với tác giả.
- Phần nào **không được đụng**: trích dẫn nguyên văn, văn bản pháp lý, lời thoại phương ngữ, thơ.
- Đọc thử 2-3 trang ở ba chỗ khác nhau để ước lượng: bản thảo sạch khoảng 8-12 trang/ giờ ở mức câu chữ; bản nặng 3-5 trang/ giờ. (Ước lượng thô, tuỳ loại văn bản.)

## 2. Biên tập cấu trúc (nếu được giao)

Trả lời bằng **thư nhận xét** 1-3 trang, không sửa trực tiếp vào bản thảo:

1. Bản thảo muốn làm gì, cho ai - đã làm được tới đâu (nói điều tốt trước, cụ thể).
2. 3-5 vấn đề lớn nhất, xếp theo mức ảnh hưởng: thiếu/ thừa phần, thứ tự, lập luận hổng, nhân vật/ mạch truyện, mở và kết.
3. Với mỗi vấn đề: ví dụ ở trang nào, vì sao là vấn đề **với người đọc**, 1-2 hướng xử lý.
4. Việc nhỏ lặp lại (để tác giả tự sửa hàng loạt).

Công cụ: lập **dàn ý ngược** (mỗi đoạn/ chương một dòng nói nó làm gì) - chỗ lặp, chỗ nhảy cóc, chỗ lạc đề lộ ra ngay.

## 3. Biên tập câu chữ - mỗi lượt một việc

| Lượt | Tìm gì | Hỗ trợ |
|---|---|---|
| 0. Dọn máy | Khoảng trắng, dấu câu, NFC, quy ước đã chốt | `fix`, rồi `diff` xem lại |
| 1. Nghĩa và câu | Câu sai, mơ hồ, rườm, sai quan hệ từ, sai từ | Đọc chậm, từng câu; đọc thành tiếng đoạn khó |
| 2. Nhất quán | Tên riêng, thuật ngữ, viết hoa, số, xưng hô, thì và ngôi kể | Bảng quy ước; tìm kiếm từng tên/ thuật ngữ; `check` mã K |
| 3. Số liệu và sự thật | Phép tính, tổng phần trăm, ngày tháng, tuổi, tên chức danh, trích dẫn | Tính lại; đối chiếu nguồn; đánh dấu chỗ chưa kiểm được |
| 4. Tham chiếu chéo | "xem chương 3", số hình/ bảng, chú thích, mục lục khớp đề mục | Lập danh sách và dò |
| 5. Đọc sạch | Đọc bản đã nhận hết thay đổi, như người đọc lần đầu | Đổi phông/ cỡ chữ hoặc in ra để mắt thấy mới |

**Bảng quy ước (style sheet)** là công cụ trung tâm: mỗi quyết định ghi một dòng (chữ, số, tên, viết hoa, ngoại lệ). `stylesheet` dựng nháp từ bản thảo; người biên tập chốt cột "Chốt" và cập nhật suốt quá trình. Bảng này đi kèm bản thảo sang người đọc bông và người dàn trang.

### Những gì KHÔNG sửa

- Giọng, nhịp, lựa chọn từ ngữ có chủ ý của tác giả.
- Lời thoại, phương ngữ, cách nói riêng của nhân vật.
- Trích dẫn nguyên văn (kể cả khi nguồn viết sai: giữ và ghi chú, hoặc dùng "[sic]" theo quy ước).
- Thuật ngữ chuyên ngành mà mình không chắc - hỏi.
- Những gì "tôi sẽ viết khác" nhưng không sai.

## 4. Ghi chú cho tác giả (query)

Hỏi khi: nghĩa không rõ, sự thật đáng ngờ, mâu thuẫn nội bộ, thiếu thông tin, thay đổi sẽ ảnh hưởng nghĩa/ giọng.

| Kém | Tốt |
|---|---|
| "Câu này tối nghĩa." | "Câu này có thể hiểu là (a) công ty mua lại đối thủ hoặc (b) đối thủ mua lại công ty. Anh/ chị muốn nói ý nào? Nếu (a), đề xuất: '…'." |
| "Sai." | "Trang 12 ghi thành lập năm 1998, trang 40 ghi 1996. Năm nào đúng ạ?" |
| "Viết lại đoạn này." | "Đoạn này lặp ý của đoạn 2 trang trước. Đề xuất gộp, giữ ví dụ về X. Anh/ chị thấy sao?" |

- Ngắn, cụ thể, trung tính, **kèm đề xuất**; mỗi ghi chú một vấn đề.
- Gom vấn đề lặp lại thành **một** ghi chú chung ở đầu ("Tôi đã thống nhất 'kỹ' thay 'kĩ' trong cả bản thảo, theo bảng quy ước").
- Phân biệt: **đã sửa** (báo để biết), **đề xuất** (cần đồng ý), **câu hỏi** (cần trả lời).

## 5. Theo dõi thay đổi

- Word: **Track Changes** + Comment. Google Docs: chế độ **Đề xuất**. Markdown/ văn bản thuần: giữ bản gốc, `diff ban-goc ban-sua --out thay-doi.html`.
- Sửa cơ học hàng loạt (khoảng trắng, dấu nháy) có thể làm **không theo dõi** nếu đã thoả thuận, để bản theo dõi không bị nhiễu - nhưng phải ghi trong thư trả bản.
- Đặt tên phiên bản: `TenBanThao_v02_BT-cauchu_20261208.docx`; không ghi đè bản tác giả gửi.
- Một nguồn sự thật: không để hai người sửa song song trên hai tệp.

## 6. Biên tập bản dịch (hiệu đính)

- Đối chiếu **nguyên bản** từng đoạn ở lượt đầu: sót câu, sai nghĩa, số liệu, tên riêng, phủ định, thì.
- Lượt hai chỉ đọc bản Việt: có tự nhiên không, có "mùi dịch" không (trật tự từ kiểu Anh, bị động thừa, "một cách", "những… nhất", đại từ lặp).
- Thống nhất cách xử lý: tên riêng (nguyên dạng/ phiên âm), đơn vị đo (đổi hay giữ), thành ngữ, chú thích của người dịch.
- Thuật ngữ theo bảng; lần đầu có thể kèm nguyên ngữ trong ngoặc.

## 7. Đọc bông (sau dàn trang, trước in/ phát hành)

Đọc trên **bản đã dàn** (PDF/ bản in thử), so với bản thảo đã duyệt. Chỉ sửa lỗi; thay đổi làm xô dòng phải cân nhắc.

**Chữ**
- [ ] Lỗi đánh máy còn sót, chữ dính nhau, mất dấu/ vỡ dấu do phông (ệ, ữ, ặ)
- [ ] Dấu câu, nháy mở đóng, ngoặc
- [ ] Số liệu, ngày tháng, tên riêng, chức danh - dò lại lần cuối
- [ ] Chữ bị mất/ lặp ở chỗ ngắt trang, ngắt cột

**Dàn trang** (phối hợp `editorial-layout`)
- [ ] Dòng mồ côi/ dòng goá (một dòng lẻ đầu hoặc cuối trang), đề mục nằm cuối trang
- [ ] Ngắt dòng xấu: tách tên riêng, số và đơn vị, "ông/ bà" và tên; dòng cuối đoạn chỉ có một chữ ngắn
- [ ] Số trang liên tục; đầu trang/ chân trang đúng chương
- [ ] **Mục lục** khớp đề mục và số trang thật
- [ ] Hình, bảng: đúng chỗ, đúng số, chú thích khớp, nguồn đầy đủ
- [ ] Chú thích cuối trang: số khớp, nằm đúng trang
- [ ] Tham chiếu chéo ("xem trang…") đúng sau khi dàn
- [ ] Cấp đề mục nhất quán về kiểu chữ; khoảng cách đều
- [ ] Trang bản quyền, tên tác giả, ISBN, bìa - gáy - bìa 4 (đọc **từng chữ**: lỗi ở bìa là lỗi đắt nhất)

**Cách đọc**: đọc chậm, che dòng dưới bằng thước; đọc một lượt riêng chỉ cho đề mục, một lượt chỉ cho số và tên; đọc ngược từng câu từ cuối trang để bắt lỗi đánh máy; hai người đọc độc lập nếu là ấn phẩm in số lượng lớn.

**Ký hiệu sửa bông**: dùng bộ ký hiệu của nơi phát hành (gạch bỏ, chèn, đổi chỗ, xuống dòng, viết hoa/ thường…) ghi ở **lề**, cùng dòng với chỗ sửa; trên PDF dùng công cụ ghi chú, mỗi lỗi một ghi chú.

## 8. Trả bản và bàn giao

Gói trả bản gồm:

1. **Bản thảo có theo dõi thay đổi** (hoặc `thay-doi.html`) và **bản sạch**.
2. **Thư trả bản** (nửa trang): đã làm mức nào; 3-5 loại sửa chính và lý do; các quyết định quy ước đã áp; việc còn mở.
3. **Danh sách câu hỏi** cho tác giả (trang/ đoạn, câu hỏi, đề xuất).
4. **Bảng quy ước** đã cập nhật + tệp thuật ngữ.
5. Danh sách **chỗ cần kiểm chứng** mà người biên tập chưa xác minh được.

Trước khi gửi: chạy `check` lần cuối trên bản sạch; đọc lại chính thư và ghi chú của mình (lỗi chính tả trong ghi chú của người biên tập làm mất lòng tin nhanh nhất).
