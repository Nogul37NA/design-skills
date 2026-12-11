# Chỉ đạo nghệ thuật (art direction)

Art direction = quyết định **vì sao** nó trông như vậy, rồi giữ nhất quán trên nhiều sản phẩm và người làm.

## 1. Concept: một câu
Mẫu: "Về **[chủ đề]** bằng **[cách nhìn/ thủ pháp]** để người xem cảm thấy **[cảm xúc]**."
Ví dụ: "Về ký ức mùa nước nổi bằng những đường lượn chồng lớp để người xem cảm thấy chậm và ấm."
Thử concept bằng 3 câu hỏi: (1) người ngoài hiểu không? (2) hình ảnh nào **không** phục vụ câu này? (loại bỏ) (3) có thể mở thành loạt không?
Concept tốt thường có một **sự căng** (đối lập): tĩnh/ động, cũ/ mới, mềm/ cứng, đông/ thưa.

## 2. Ngôn ngữ thị giác (một trang)
| Mục | Cần ghi |
|---|---|
| Cảm xúc/ từ khoá | 3 từ cảm giác + 3 từ "không phải" |
| Màu | 5-7 màu có vai trò; tỉ lệ; nhiệt độ; mức bão hoà |
| Nét/ khối | Mịn hay thô; đường nét đều hay nghiêng; góc tròn hay sắc |
| Chất liệu/ texture | Phẳng, giấy, hạt, vải, kim loại; cách thể hiện (grain, loang, cắt) |
| Bố cục | Đối xứng/ lệch; dày/ thưa; tỉ lệ khoảng trống; hướng nhìn chủ đạo |
| Ánh sáng | Nguồn, hướng, độ gắt/ mềm, nhiệt độ |
| Chữ (nếu có) | Họ chữ, vai trò, vị trí; không chữ cũng là quyết định |
| Quy tắc phá lệ | Khi nào được phá (một điểm nhấn duy nhất) |
Kiểm: đưa bảng này cho người khác, họ vẽ ra một tác phẩm "đúng chất" mà không cần hỏi thêm?

## 3. Mood board (bảng tham chiếu)
- 6-12 mục: màu, hình, chất liệu, bố cục, ánh sáng, chữ; ba nhóm: **cảm giác**, **hình thức**, **kỹ thuật**.
- Mỗi mục ghi **lấy gì** (một điều cụ thể): "độ tương phản thấp của tranh thuỷ mặc", "bố cục lệch trong in ấn Nhật" - không "giống bức X".
- Cách làm trong skill: liệt kê bằng chữ, kèm bảng màu (`genart.py palette`) và vài phác nhanh (`genart.py`); người dùng thêm ảnh thật. Có thể dựng trang HTML lưới 3x3 (ô màu, ô chữ, ô phác) nếu cần xem tổng thể.
- Đa dạng nguồn: hội hoạ, kiến trúc, vải, tự nhiên, in ấn cổ, bao bì; đừng chỉ tham khảo thiết kế cùng ngành.
- Tham chiếu để **học nguyên tắc**, không để chép; ghi nguồn khi dùng ảnh người khác.

## 4. Từ concept đến tác phẩm
1. **Thumbnail** 6-9 bố cục nhỏ (đen trắng, giá trị trước): chọn 2.
2. **Thử màu** trên bố cục đã chọn: 3 phương án (`palette --scheme`).
3. **Phát triển một**: thêm chất liệu và chi tiết có chủ đích; để vùng nghỉ.
4. **Phê bình** (checklist ở SKILL.md): chỉnh 2-3 vòng, mỗi vòng sửa 1-2 thứ.
5. **Chốt**: dừng khi thêm chi tiết không làm ý rõ hơn.
Quy tắc: mỗi vòng chỉnh chỉ đổi **một nhóm biến** (bố cục, hoặc màu, hoặc chi tiết) để biết cái nào có hiệu quả.

## 5. Series và bộ sưu tập
- **Cố định**: lưới, bảng màu, họ nét, tỉ lệ khổ, vị trí tiêu đề/ số thứ tự.
- **Đổi một biến**: màu chủ đạo, hoặc thông số thuật toán (seed, mật độ), hoặc chủ thể.
- **Nhịp**: 3, 5, 7 tác phẩm hoạt động tốt; có "bản mở" (dễ vào), "bản trung tâm" (mạnh nhất), "bản kết" (lắng).
- Đặt tên theo hệ (số, mùa, vị trí, thời điểm) thay vì tên rời rạc.
- Kiểm: trải các bản cạnh nhau, nheo mắt; còn nhận ra là một bộ? có bản nào lạc nhịp?

## 6. Art direction cho dự án (thương hiệu, poster, bìa, chiến dịch)
- Hỏi: tác phẩm phục vụ mục tiêu gì; ai nhìn, ở đâu, trong bao lâu.
- Định "giọng" (quiet/ loud, ấm/ lạnh, thủ công/ công nghiệp) theo thương hiệu (`brand-identity`).
- Hình ảnh chủ đạo: một **hình/ thủ pháp** dùng nhắc lại (ví dụ đường lượn, vòng tròn, hạt).
- Chuẩn bị bộ định hướng: bảng ngôn ngữ thị giác + 3-5 ví dụ đúng + 3 ví dụ sai.
- Lên danh sách sản phẩm (poster, social, bao bì, backdrop) và xác định cái nào cần nghệ thuật nhất, cái nào chỉ cần nhất quán.

## 7. Ảnh chụp/ AI: chỉ đạo qua mô tả
Khi cần ảnh (chụp hoặc AI), mô tả theo thứ tự: **chủ thể + hành động**, **bối cảnh**, **ánh sáng** (nguồn, hướng, nhiệt độ), **ống kính/ góc** (cận, trung, rộng; ngang tầm mắt, từ trên), **màu + chất liệu**, **cảm xúc**, **điều không muốn**. Không để AI tự tạo chữ cần chính xác. Xem thêm `social-visual-design/references/ai-image-prompts.md`.
Shot list ảnh: 1 ảnh hero + 3 ảnh chi tiết + 2 ảnh bối cảnh; đặt tên và kích thước theo đích dùng.

## 8. Cách phản hồi, phê bình
Dùng 4 bước: **ghi nhận** (cái đang hiệu quả), **hỏi** (ý định là gì?), **chỉ ra khoảng cách** (so với concept/ mục tiêu), **gợi một thử nghiệm** (đổi một biến cụ thể).
Tránh "đẹp/ xấu", "thích/ không thích"; thay bằng "mắt dừng ở đâu", "cảm xúc đọc được là gì", "chi tiết nào không phục vụ ý chính".
Phê bình 5 góc nhìn nhanh: **ý** (concept), **hình** (bố cục, giá trị), **màu**, **kỹ** (chất lượng thực hiện), **bối cảnh** (hợp đích, hợp văn hoá).

## 9. Mẫu tài liệu định hướng nghệ thuật
```
Dự án: ...                       Concept (1 câu): ...
Cảm xúc: ... / không phải: ...   Màu: #... (vai trò) ... ; tỉ lệ 60/30/10
Nét & khối: ...                  Chất liệu/ texture: ...
Bố cục: ...                      Ánh sáng: ...
Hình lặp lại: ...                Phá lệ cho phép: ...
Ví dụ đúng: 1) ... 2) ... 3) ...   Ví dụ sai: 1) ... 2) ...
Sản phẩm: ... ; kích thước/ đích in: ...
```
