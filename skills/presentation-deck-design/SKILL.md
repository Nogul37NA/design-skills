---
name: presentation-deck-design
description: "Slide thuyết trình: pitch deck gọi vốn, báo cáo cho ban điều hành, giới thiệu công ty/ sản phẩm, bài giảng, hội thảo; kể chuyện kết luận trước, tiêu đề là câu kết luận, layout, ghi chú thuyết trình, xuất PDF/ PNG. Luôn dùng khi làm slide, deck, bài thuyết trình, PowerPoint."
---

# Presentation Deck Design

Slide không phải tài liệu. Người nghe **nghe và nhìn cùng lúc**: nếu slide đầy chữ, họ đọc và bỏ qua người nói. Mục tiêu của deck là **giúp một nhóm người cụ thể ra một quyết định hoặc nhớ một ý** trong thời gian có hạn. Nền tảng chữ/ màu/ bố cục: `design-foundations`; chữ Việt: `typography-lettering`; số liệu: `dataviz` (nếu có); nhận diện: `brand-identity`. Cần file `.pptx` chỉnh sửa được: dùng skill `pptx` và áp các nguyên tắc ở đây.

## Khi nào đọc file nào
- Cấu trúc kể chuyện, tiêu đề là kết luận, độ dài, ghi chú, các mẫu deck (pitch, báo cáo, đào tạo, proposal): `references/storytelling.md`
- Layout, chữ, màu, ảnh, biểu đồ, hoạt ảnh, lỗi thường gặp, kích thước chuẩn: `references/slide-design.md`
- Trình bày, tài liệu phát, xuất file, chạy thử, hội trường/ trực tuyến: `references/delivery.md`
- Công cụ: `scripts/deck.py`; mẫu: `assets/outline.example.json`, `assets/deck-template.html`

## Quy trình
1. **Brief** (hỏi gọn, thiếu mới hỏi): người nghe là ai và họ biết gì sẵn; **quyết định/ hành động** muốn họ làm sau buổi; thời lượng; nơi trình bày (phòng họp, hội trường, họp trực tuyến, gửi đọc); thương hiệu/ màu/ font có sẵn; dữ liệu và ảnh thật có chưa.
2. **Một câu thông điệp**: "Sau buổi này, [người nghe] sẽ [làm gì] vì [lý do chính]." Không viết được câu này thì chưa nên mở công cụ.
3. **Dàn ý theo kể chuyện**: bối cảnh/ vấn đề -> bằng chứng -> giải pháp -> kế hoạch -> yêu cầu hành động. Đặt **kết luận ở đầu** (người bận chỉ cần slide 2). Chọn khung ở `storytelling.md`.
4. **Viết outline JSON**: mỗi slide một ý; **title = câu kết luận** (<= 12 từ); chi tiết đẩy vào `notes`. Số slide ≈ thời lượng / 1-2 phút.
5. **Lint**: `py scripts/deck.py lint outline.json --minutes 20`. Sửa mọi LỖI, cân nhắc CẢNH BÁO (quá chữ, quá ý, tiêu đề là nhãn, 3 slide liền cùng layout, thiếu ghi chú).
6. **Dựng**: `py scripts/deck.py build outline.json --out deck` (chọn `"theme"`: ink, forest, night, sun; `py scripts/deck.py themes` để xem tương phản). Mở `deck/index.html` kiểm bằng mắt, bấm N xem ghi chú.
7. **Xuất**: `py scripts/deck.py export deck/index.html --pdf --png`. Script báo slide nào tràn/ sát lề dưới; sửa tới khi sạch. Xem lại ảnh PNG (đặc biệt chữ hoa có dấu, ảnh nền).
8. **Giao**: PDF để gửi/ in, HTML để trình chiếu, PNG nếu cần chèn; bản **tài liệu phát** tách riêng nếu người nghe cần đọc chi tiết (xem `delivery.md`). Nhắc người dùng chạy thử với đồng hồ.

## Nguyên tắc cốt lõi
- **Một slide, một ý.** Hai ý là hai slide. Không "tiện thể".
- **Tiêu đề là câu khẳng định**, không phải nhãn: "Doanh thu tăng 40% nhờ kênh trực tuyến", không "Doanh thu". Đọc riêng các tiêu đề phải ra được câu chuyện.
- **Ít chữ, chữ to.** Gợi ý: <= 40-55 từ/ slide, <= 5 gạch đầu dòng, mỗi câu <= 12 từ; chữ thân >= 32 px trên canvas 1920 (≈ 24 pt) - nếu phải thu nhỏ để vừa thì slide quá dày.
- **Slide hỗ trợ lời nói, không thay lời nói.** Chi tiết nằm trong `notes` và tài liệu phát; không đọc nguyên slide.
- **Dữ liệu thật, nguồn rõ.** Số liệu mẫu phải đánh dấu "minh hoạ"; không bịa số liệu, khảo sát, trích dẫn, logo khách hàng. Thiếu dữ liệu thì để placeholder và nói rõ cần bổ sung.
- **Một biểu đồ, một thông điệp**: tô sáng cột/ điểm cần nhìn, mờ phần còn lại, đặt tiêu đề là kết luận của biểu đồ.
- **Nhất quán**: một họ chữ tiêu đề + một họ chữ thân, 1 màu nhấn, 1 lưới lề; layout lặp theo vai trò (phân đoạn luôn tối, v.v.).
- **Đổi nhịp**: xen số lớn, trích dẫn, ảnh, phân đoạn giữa các slide chữ; không để 3 slide liền cùng layout.
- **Tương phản & đọc từ xa**: chữ thân tương phản >= 4.5:1 (script kiểm theme); không chữ trên ảnh nếu thiếu lớp phủ; không dùng màu làm kênh duy nhất.
- **Tiếng Việt đủ dấu**: font có subset vietnamese (đã đóng gói Be Vietnam Pro, Playfair Display); line-height tiêu đề >= 1.15; không cắt dấu.
- **Slide đầu và cuối làm việc**: slide đầu nêu chủ đề + người trình bày; slide cuối là **hành động mong muốn + liên hệ**, không phải "Cảm ơn" trống.
- **Không hoạt ảnh trang trí.** Chỉ dùng chuyển cảnh/ hiện dần khi giúp dẫn dắt mắt; không cần trong deck gửi đọc.

## Công cụ (`scripts/deck.py`, chỉ thư viện chuẩn)
```
py scripts/deck.py themes
py scripts/deck.py build outline.json --out deck
py scripts/deck.py lint  outline.json --minutes 20
py scripts/deck.py export deck/index.html --pdf --png [--out dir]
```
- 10 layout: `title, section, bullets, two-col, compare, stat, quote, image, timeline, closing`. Chi tiết trường dữ liệu: đầu `deck.py` và `assets/outline.example.json`.
- Trình chiếu từ HTML: ←→/ Space chuyển, N ghi chú, F toàn màn hình; `?print` xếp mọi slide cho in/ PDF.
- Ảnh cho layout `image`: đặt `src` (đường dẫn tương đối với outline); thiếu ảnh có khung giữ chỗ. Ảnh phải có quyền sử dụng.
- Cần chỉnh nhiều hơn layout có sẵn: sửa `assets/deck-template.html` (CSS theme/ layout) hoặc sửa HTML đã dựng.
- `export` cần Microsoft Edge + `py -m pip install playwright`.

## Checklist trước khi giao
- [ ] Có câu thông điệp và hành động mong muốn; slide cuối nêu hành động đó.
- [ ] Đọc riêng các tiêu đề ra được câu chuyện; mọi tiêu đề là câu khẳng định.
- [ ] `lint` không còn LỖI; cảnh báo còn lại là có chủ ý.
- [ ] Mỗi slide một ý; <= ~55 từ; chữ thân >= 32 px; không đoạn văn dài.
- [ ] Số liệu có nguồn hoặc đánh dấu minh hoạ; biểu đồ có kết luận trong tiêu đề.
- [ ] `export` không báo tràn; đã xem ảnh các slide có dấu chồng, ảnh nền, bảng.
- [ ] Có ghi chú thuyết trình cho slide quan trọng; thời lượng khớp (1-2 phút/ slide).
- [ ] Ảnh/ font/ logo có quyền dùng; không logo/ trích dẫn bịa.
- [ ] Có bản PDF; tài liệu phát riêng nếu cần chi tiết; đã nhắc chạy thử với thiết bị thật.
