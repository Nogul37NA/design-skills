# Bao lì xì Tết Đinh Mùi 2027: tóm tắt thiết kế và tự chấm

## Thiết kế
- Hướng: ấm áp, gọn gàng, hiện đại (tránh: rườm rà kiểu hoa văn dày đặc). Ý tưởng đặc trưng: **một nét xoắn duy nhất** dùng cho sừng dê, lông xoăn trên mình dê, hoạ tiết mây ở nắp và mặt sau, và biểu tượng trên nắp trên.
- Con dê: tự vẽ bằng SVG (thân là cụm mây tròn, sừng xoắn có vân, chỏm lông xoăn, râu nhỏ, má hồng, cài hoa trên sừng), đứng trên một vầng tròn, có cành mai hoặc đào vắt ngang. Không dùng ảnh hay nhân vật có sẵn.
- Font (2 họ): **Playfair Display** cho câu chúc (dòng 2 in nghiêng) và chữ "Lộc"; **Be Vietnam Pro** cho nhãn (3,2 mm), câu phụ (3,05 mm), mặt sau.
- Bố cục mặt trước: nhãn trên cùng, dê ở giữa, câu chúc **căn trái** (không căn giữa mọi thứ), con dấu "Lộc" ở góc dưới phải.

| Mẫu | Nền | Vầng tròn | Chữ | Nhấn | Hoa | Câu chúc |
|---|---|---|---|---|---|---|
| 1. Son kim | #A61E1A | #BE3226 | #FFF4E0 | #F0C878 | mai | Một năm *đủ đầy*: Tài lộc vào nhà, bình an ở lại. |
| 2. Hồng đào | #F6C9C0 | #FCE5DE | #6E1F33 | #9A2C47 | đào | Vui như *xuân mới*: Chúc nụ cười nở sớm hơn hoa đào. |
| 3. Ngọc lục | #13564F | #1D6A61 | #F7EBD3 | #E9C27A | mai | Vững chân, *lên cao*: Bước nào cũng chắc, đỉnh nào cũng tới. |

## Khuôn (mm)
- Thành phẩm 90 × 170. Trải phẳng 192 × 240, tờ in 198 × 246 (tràn lề 3 mm mỗi phía).
- Từ trái sang: mặt trước | mặt sau | tai dán 12 mm (dán vào mặt trong mặt trước). Nắp trên 40 mm (vòm) và nắp đáy 30 mm đều nối với mặt trước, gấp ra sau. Nắp đáy dán keo lên mặt sau.
- Hình trên hai nắp đã **xoay 180°** để khi gấp ra sau thì đọc xuôi.
- Đường cắt: hồng #E6007E, nét liền. Đường gấp: xanh #00A0E3, nét đứt. Khuôn nằm ở **trang 2** của PDF và trong file PNG nền trong suốt riêng, chồng khít lên hình in.

## Kiểm tra
- Kích thước: PNG in 2339 × 2906 px (300 dpi); mặt trước 1063 × 2008 px (300 dpi); ảnh ghép 1080 × 1080.
- PDF 2 trang, vector, font nhúng (Be Vietnam Pro dạng TrueType, Playfair Display dạng Type 3 vì là font biến thiên). Khổ trang Chrome làm tròn còn 197,96 × 245,88 mm, lệch 0,1 mm và nằm trong phần tràn lề.
- Vùng an toàn: `render.py` đo từng khối chữ. Cả 3 mẫu có 9/9 khối nằm trong vùng an toàn; khối gần mép nhất cách mép cắt hoặc đường gấp **9 mm** (yêu cầu ≥ 5 mm).
- Dấu tiếng Việt: soi ảnh 300 dpi ở 100%. Các chữ "Một năm", "đủ đầy", "Vững chân", "xuân mới", "XUÂN ĐINH MÙI", "CHÚC MỪNG NĂM MỚI", "Lộc" không bị cắt dấu, không chồng dòng.
- Tương phản: chữ chính 7,4 đến 11:1; nhãn nhỏ màu nhấn: đỏ 7,8:1, hồng 5,0:1, xanh 5,0:1 (đều ≥ 4,5).

## Review nhiều vai và lần sửa thứ hai
Lần review với 6 vai (giám đốc nghệ thuật, chuyên gia chữ, hoạ sĩ minh hoạ, chế bản in, mạng xã hội, người dùng) cho **khoảng 76/100**. Đã sửa:
1. Nhãn "XUÂN ĐINH MÙI" và "2027": từ 2,5 mm lên **3,2 mm (khoảng 9 pt)**, giãn chữ 0,16em. Nay nhãn lớn hơn câu phụ, phân cấp đúng.
2. Bỏ dòng "Chúc mừng năm mới" ở cuối (lặp ý câu chúc); con dấu "Lộc" đứng một mình.
3. Vân sừng vẽ lại thành vạch cong vuông góc thân sừng, thưa dần về đầu xoắn (trước đây trông như đốm). Râu vẽ dưới đầu nên cằm đè lên gọn, hết vết khía.
4. Vòng chấm quanh vầng tròn: chấm tròn 0,45 mm (trước 0,3 mm) để in không mất.
5. Cành mai mẫu Ngọc lục: thêm viền vàng nhạt, nổi trên nền xanh.
6. Thêm `li-xi-2027_khuon-cat.svg`: khuôn vector đúng 198 × 246 mm, ba lớp **CUT** (cắt), **FOLD** (gấp), **NOTE** (ghi chú, không in); mở được bằng Illustrator/Inkscape.

## Lần sửa thứ ba: mỗi mẫu một dáng dê
- **Son kim:** dê ngậm một cành mai ở khoé miệng (lộc trong miệng), vẫn thấy nụ cười.
- **Hồng đào:** dê quàng khăn đỏ hồng chấm bi, đuôi khăn có tua, hoa đào cài trên sừng.
- **Ngọc lục:** dê đứng trên một mỏm núi màu đá sáng có vân, khớp với câu "Vững chân, lên cao".
- Đáy mặt trước: thêm đường chỉ vàng 0,3 mm từ lề trái nối tới con dấu "Lộc"; hạ khối câu chúc và câu phụ xuống 4 mm để khoảng trống chia đều (so sánh: `li-xi-2027_so-sanh_truoc-sau.png`).
- Dáng dê chọn bằng trường `pose` của từng mẫu trong `LIXI.themes` (`sprig`, `scarf`, `peak`).

## Điểm sau khi sửa (theo critique-checklist)
```
Tổng: 88/100  (A 19 | B 17 | C 18 | D 17 | E 17)
Mạnh: ba mẫu cùng lưới nhưng mỗi con dê có câu chuyện riêng gắn với câu chúc; phân cấp rõ; có khuôn vector cho nhà in.
Còn mở: ảnh ghép 1080 chưa có mục đích/CTA; màu RGB cần chuyển CMYK và in thử; nhãn 9 pt nên xem trên bản in thử.
```

## Ghi chú cho nhà in
- Màu đang là RGB (trình duyệt không xuất CMYK). Nhờ nhà in chuyển CMYK và **in thử** trước, nhất là đỏ son #A61E1A (dễ ngả cam) và hồng đào #F6C9C0 (dễ đục).
- Gợi ý ép kim vàng: nhãn trên cùng, vòng chấm và con dấu "Lộc" (mẫu Son kim, Ngọc lục). Nếu ép kim, cần tách thêm một lớp ép kim riêng.
- Khuôn: dùng `li-xi-2027_khuon-cat.svg` (hoặc trang 2 của PDF). Nếu máy bế cần màu pha có tên, đổi lớp CUT thành màu pha "CutContour".
- Giấy gợi ý 150–200 gsm, in một mặt. Tai dán 12 mm dán vào mặt trong mặt trước; nắp đáy dán lên mặt sau, nên dùng keo trong hoặc băng keo 2 mặt mảnh để vết keo không lộ.
- Bao vừa tờ 500.000đ (152 × 65 mm) mà không cần gấp.
- Playfair Display nhúng dạng Type 3; nếu RIP báo lỗi, chuyển chữ thành đường nét.

## Cách sửa
1. Mở `li-xi-2027.html`, sửa khối `const LIXI = {...}` ở đầu file: câu chúc, câu phụ, loại hoa (`mai`/`dao`), dáng dê (`sprig`/`scarf`/`peak`), bảng màu từng mẫu, nhãn, chữ trong con dấu.
2. Chạy `python render.py` để xuất lại toàn bộ. Thêm `--debug` để xuất ảnh có khung vùng an toàn.
3. Mở `li-xi-2027.html` trong trình duyệt để xem cả 3 tờ trải phẳng kèm khuôn và ảnh ghép.
