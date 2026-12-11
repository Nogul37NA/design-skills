---
name: ux-research
description: "Nghiên cứu người dùng (user research): lập kế hoạch, câu hỏi phỏng vấn, tuyển bao nhiêu người, phỏng vấn sâu, kiểm thử khả dụng (usability test), khảo sát, tổng hợp kết quả thành insight, persona, journey map, SUS, báo cáo. Luôn dùng khi cần phỏng vấn người dùng, test sản phẩm với người thật, làm khảo sát hay tổng hợp insight/ persona."
---

# UX Research

Nghiên cứu người dùng là để **giảm rủi ro cho một quyết định thiết kế** - không phải để có slide đẹp. Bắt đầu từ quyết định cần ra, chọn phương pháp rẻ nhất trả lời được, nói chuyện với đúng người, và tách bạch **điều quan sát được** khỏi **điều suy ra**. Dùng cùng: `ui-app-design` và `web-landing-design` (thiết kế thứ được kiểm thử), `accessibility-localization` (người dùng khuyết tật, đa ngôn ngữ), `data-infographic` (biểu đồ kết quả), `presentation-deck-design` (trình bày phát hiện), `business-documents` (kế hoạch, báo cáo dạng văn bản), `design-foundations` (chấm thiết kế).

## Khi nào đọc file nào
- Lập kế hoạch và chọn phương pháp, tuyển người, cỡ mẫu, đạo đức và đồng ý, ngân sách/ thời gian: `references/planning-methods.md`
- Tiến hành: kịch bản phỏng vấn, câu hỏi tốt/ xấu, kiểm thử khả dụng (nhiệm vụ, điều phối), khảo sát (thang đo, thứ tự câu), ghi chép: `references/conducting.md`
- Tổng hợp và truyền đạt: ghi chú, nhóm chủ đề, phát hiện - bằng chứng - khuyến nghị, mức nghiêm trọng, persona, journey map, số đo và khoảng tin cậy, báo cáo: `references/synthesis-reporting.md`
- Công cụ: `scripts/uxr.py`; mẫu trong `assets/`: `interview-guide.example.txt`, `sus.example.csv`, `tasks.example.csv`, `notes.example.csv`, `journey.example.json`, `persona.example.json`

## Quy trình
1. **Quyết định cần ra**: nhóm sẽ làm gì khác đi tuỳ theo kết quả? Nếu kết quả nào cũng không đổi gì - không cần nghiên cứu.
2. **Câu hỏi nghiên cứu** (3-5 câu, không phải câu hỏi phỏng vấn) + những gì đã biết (dữ liệu, phản hồi, nghiên cứu cũ).
3. **Chọn phương pháp** theo loại câu hỏi: *vì sao/ như thế nào* -> định tính (phỏng vấn, quan sát, kiểm thử); *bao nhiêu/ bao nhiêu phần trăm* -> định lượng (khảo sát, số liệu sử dụng, A/B).
4. **Tuyển người** đúng nhóm (tiêu chí hành vi, không chỉ nhân khẩu), bảng sàng lọc, quà cảm ơn, phiếu đồng ý.
5. **Kịch bản**: viết -> `py scripts/uxr.py questions guide.txt --minutes 45` -> thử với một người (pilot) -> sửa.
6. **Tiến hành**: nghe nhiều hơn nói, hỏi về việc đã xảy ra, ghi lời nguyên văn; mỗi buổi xong ghi 3 điều nổi bật ngay.
7. **Tổng hợp**: ghi chú nguyên tử (mỗi thẻ một quan sát, có mã người) -> nhóm chủ đề -> `affinity` đếm số người -> phát hiện có bằng chứng -> khuyến nghị xếp ưu tiên.
8. **Truyền đạt**: báo cáo ngắn kết luận trước; persona/ journey map chỉ khi nhóm sẽ dùng; số đo luôn kèm n và khoảng tin cậy.
9. **Theo dõi**: phát hiện nào thành việc, ai làm, kiểm lại sau khi sửa.

## Nguyên tắc cốt lõi
- **Hành vi hơn ý kiến**: điều người ta làm (lần gần nhất, đang làm trước mắt bạn) đáng tin hơn điều họ nói sẽ làm hay nói là thích.
- **Không dẫn dắt**: câu hỏi mở, trung tính, một ý; im lặng chờ; không giải thích hộ, không bán hàng, không bào chữa cho thiết kế.
- **Đúng người**: 5 người đúng nhóm hơn 20 người tiện tìm; đồng nghiệp và bạn bè không phải người dùng.
- **Đủ là đủ**: kiểm thử khả dụng 5-6 người mỗi nhóm thường lộ phần lớn vấn đề hay gặp; phỏng vấn dừng khi ít điều mới; khảo sát mới cần hàng trăm.
- **Định tính không đếm phần trăm**: "4/6 người" là mô tả mẫu này, không phải "67% người dùng". Định lượng cần mẫu và cách lấy mẫu phù hợp.
- **Bằng chứng đi kèm**: mỗi phát hiện dẫn về người nói/ làm (P1, P4), trích lời, hoặc số; giả định phải dán nhãn giả định.
- **Tách quan sát - diễn giải - khuyến nghị**: "3/6 người bấm nhầm nút Huỷ" (quan sát) khác "nút Huỷ quá nổi" (diễn giải) khác "đổi kiểu nút" (khuyến nghị).
- **Số nhỏ thì khiêm tốn**: mẫu nhỏ cho khoảng tin cậy rộng; không so hai phiên bản bằng 5 người mỗi bên.
- **Tôn trọng người tham gia**: đồng ý có hiểu biết, quyền dừng, ẩn danh, chỉ thu dữ liệu cần, lưu trữ an toàn, xoá đúng hạn; đặc biệt cẩn trọng với trẻ em, sức khoẻ, tài chính.
- **Nghiên cứu để dùng**: một trang kết luận có người đọc hơn 60 trang không ai mở; mời nhóm cùng xem buổi thử.
- **Không bịa dữ liệu**: không viết persona, trích lời, số liệu "cho đủ"; khi chưa có nghiên cứu, gọi đúng tên là giả định cần kiểm.

## Công cụ (`scripts/uxr.py`, chỉ thư viện chuẩn; `--png` cần Edge + playwright)
```
py scripts/uxr.py questions assets/interview-guide.example.txt --minutes 45
py scripts/uxr.py sus assets/sus.example.csv
py scripts/uxr.py tasks assets/tasks.example.csv
py scripts/uxr.py sample --population 5000 --moe 5 --response-rate 20
py scripts/uxr.py sample --problem-p 0.31 --users 5
py scripts/uxr.py affinity assets/notes.example.csv --out out --png
py scripts/uxr.py journey assets/journey.example.json --out out --png
py scripts/uxr.py persona assets/persona.example.json --out out --png
```
- **questions**: đọc các dòng kết thúc bằng "?" - bắt câu dẫn dắt ("đúng không", từ mang đánh giá), giả định tương lai ("bạn có sẽ", "sẵn sàng trả"), hai ý, câu đóng, "tại sao", từ tuyệt đối, thuật ngữ nghề, hỏi giải pháp, dồn nhiều câu, câu quá dài; số câu so với thời lượng; thiếu phần xin đồng ý; thiếu câu về trải nghiệm gần đây. Là gợi ý theo mẫu chữ - có báo nhầm, người viết quyết định.
- **sus**: CSV `participant,q1..q10` (thang 1-5) -> điểm từng người, trung bình, độ lệch chuẩn, khoảng tin cậy 95% (phân phối t), xếp hạng tham khảo (68 = trung bình); cảnh báo n nhỏ, trả lời một mức.
- **tasks**: CSV `participant,task,success,time_s,errors` (success 1/ 0/ 0.5 = cần trợ giúp) -> tỉ lệ hoàn thành + khoảng tin cậy Wald hiệu chỉnh, thời gian trung bình nhân của lượt hoàn thành, lỗi trung bình.
- **sample**: cỡ mẫu khảo sát (tổng thể, biên sai số, độ tin cậy, tỉ lệ phản hồi) hoặc xác suất phát hiện vấn đề với n người thử.
- **affinity**: CSV `participant,type,theme,note` (type: pain, need, behavior, quote, idea) -> bảng thẻ theo chủ đề (HTML/ PNG) + đếm số người mỗi chủ đề; nhắc chủ đề chỉ có 1 người, ghi chú chưa nhóm, tên chủ đề chung chung.
- **journey**: JSON giai đoạn (`actions`, `touchpoints`, `thoughts`, `emotion` -2..2, `pains`, `opportunities`, mỗi mục có thể kèm `source`) -> bản đồ hành trình có đường cảm xúc; mục thiếu nguồn được dán nhãn "giả định".
- **persona**: JSON (`name`, `role`, `quote`, `context`, `goals`, `frustrations`, `behaviors`, `scales`, `evidence`) -> thẻ chân dung; thiếu `evidence` thì ghi "Bản giả định".
- Script không phân tích nội dung thay người nghiên cứu: gán chủ đề, diễn giải, khuyến nghị là việc của người làm.

## Checklist
- [ ] Có quyết định cần ra và 3-5 câu hỏi nghiên cứu; phương pháp khớp loại câu hỏi.
- [ ] Người tham gia đúng nhóm theo hành vi; có bảng sàng lọc; không phải người quen/ nội bộ.
- [ ] Phiếu đồng ý: mục đích, ghi âm/ hình, ai xem, lưu bao lâu, quyền dừng; dữ liệu cá nhân lưu riêng, ẩn danh khi báo cáo.
- [ ] Kịch bản đã qua `questions` và một buổi thử; câu mở, trung tính, hỏi về lần gần nhất; nhiệm vụ kiểm thử là tình huống, không lộ đáp án.
- [ ] Ghi chú có mã người, lời nguyên văn trong ngoặc kép, tách quan sát và diễn giải.
- [ ] Mỗi phát hiện có: nội dung, bằng chứng (ai, bao nhiêu người, trích lời/ số), mức nghiêm trọng, khuyến nghị.
- [ ] Số đo kèm n và khoảng tin cậy; không đổi "4/6" thành phần trăm của người dùng.
- [ ] Persona/ journey map dựa trên dữ liệu; phần giả định có nhãn.
- [ ] Báo cáo: kết luận trước, 1-2 trang tóm tắt, phụ lục chi tiết; nêu giới hạn của nghiên cứu.
- [ ] Phát hiện đã thành việc có người nhận; có kế hoạch kiểm lại.
