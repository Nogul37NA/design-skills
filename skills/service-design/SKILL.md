---
name: service-design
description: "Thiết kế dịch vụ qua mọi kênh, cả phần khách thấy và vận hành phía sau: bản đồ hành trình khách hàng, service blueprint, điểm chạm, chờ đợi, khoảnh khắc quyết định, cải thiện quy trình cho cửa hàng, quán ăn, phòng khám, ngân hàng, dịch vụ công. Luôn dùng khi hỏi customer journey, service blueprint, trải nghiệm dịch vụ."
---

# Thiết kế dịch vụ

Dịch vụ không phải một màn hình hay một tấm biển - nó là **chuỗi việc xảy ra theo thời gian**, qua nhiều kênh, do nhiều người và hệ thống cùng làm. Khách chỉ thấy phần nổi; chất lượng phần nổi do phần chìm quyết định. Thiết kế dịch vụ là làm cho cả chuỗi ăn khớp: khách làm được việc của họ, nhân viên làm được việc của mình.

Liên quan: `ux-research` (phỏng vấn, tổng hợp), `ui-app-design` và `web-landing-design` (điểm chạm số), `signage-environmental` (biển, chỉ dẫn tại chỗ), `ux-writing` (tin nhắn, kịch bản), `business-documents` (quy trình, biểu mẫu), `data-infographic`, `fnb-menu-design`, `exhibition-booth`.

## Nguyên tắc

- **Lấy con người làm tâm** - cả khách lẫn nhân viên. Dịch vụ làm khổ nhân viên sẽ làm khổ khách.
- **Bằng chứng trước ý kiến**: bản đồ vẽ từ quan sát và phỏng vấn, không từ phòng họp. Chỗ nào là giả định thì **ghi là giả định**.
- **Toàn cảnh**: trước - trong - sau; mọi kênh; cả phía sau quầy.
- **Cùng làm**: người trực tiếp phục vụ và người vận hành tham gia vẽ; họ biết chỗ hỏng.
- **Làm thử rẻ, sớm**: diễn vai, mô hình giấy, chạy thử một ca/ một điểm trước khi đổi quy trình toàn hệ thống.
- Không bịa dữ liệu nghiên cứu, lời khách, số liệu vận hành. Ví dụ minh hoạ phải ghi rõ là minh hoạ.

## Quy trình

1. **Hỏi**: dịch vụ gì, cho ai; vấn đề hay mục tiêu (khách phàn nàn gì, chỉ số nào xấu); phạm vi (đoạn nào của hành trình, kênh nào); ai tham gia cung cấp; đã có dữ liệu gì (khiếu nại, khảo sát, số liệu chờ, ghi âm tổng đài); ràng buộc (nhân sự, hệ thống, quy định, ngân sách); ai quyết định.
2. **Tìm hiểu** - `references/service-design-foundations.md`: bên liên quan, nghiên cứu khách và nhân viên, đi thử dịch vụ.
3. **Vẽ hiện trạng**: hành trình khách rồi blueprint - `references/journey-blueprint.md`; ghi `service.json`, chạy `servicekit.py build`.
4. **Tìm chỗ sửa**: điểm đau, chờ, chuyển giao, điểm dễ hỏng; xếp ưu tiên cùng người vận hành.
5. **Ý tưởng -> blueprint tương lai**: vẽ lại bản mong muốn, chỉ ra thay đổi ở hậu trường và hỗ trợ cần có.
6. **Thử** rồi **triển khai, đo** - `references/service-delivery.md`.

## Script

```bash
py scripts/servicekit.py check assets/service.example.json
py scripts/servicekit.py build assets/service.example.json --out out [--view blueprint|journey|both]
# -> blueprint.svg, journey.svg, steps.csv, opportunities.md
```

### `service.json`
```json
{
  "name": "Tên dịch vụ - tình huống",
  "persona": "Ai (một nhóm khách cụ thể)",
  "scenario": "Đang cố làm gì, trong hoàn cảnh nào",
  "source": "Dựa trên: 8 phỏng vấn, 2 buổi quan sát… / giả định chưa kiểm",
  "phases": [
    {"name": "Đặt lịch", "steps": [
      {
        "customer": "Nhắn tin hỏi giá và giờ trống",
        "channel": "Tin nhắn",
        "evidence": ["Tin trả lời tự động"],
        "frontstage": ["Lễ tân: trả lời, đề xuất 2 khung giờ"],
        "backstage": ["Lễ tân: xem lịch bác sĩ"],
        "support": ["Phần mềm lịch hẹn"],
        "time_min": 5, "wait_min": 45, "emotion": -1,
        "thinking": "Chưa ai trả lời",
        "pain": "Chờ 45 phút", "opportunity": "Cho tự chọn giờ trống",
        "fail": "Tin nhắn bị trôi", "recovery": "Rà hộp thư mỗi 15 phút",
        "metric": "Thời gian phản hồi đầu tiên"
      }
    ]}
  ]
}
```
- Mỗi bước là **một việc khách làm** (`customer`, bắt buộc). Các hàng khác là mảng chuỗi; ghi `"Vai: việc"` ở tiền sảnh/ hậu trường để script đếm số lần chuyển giao.
- `evidence` thứ khách thấy/ cầm/ nhận; `frontstage` việc nhân viên/ hệ thống làm **trước mặt khách**; `backstage` việc khách không thấy; `support` hệ thống, quy trình, bên thứ ba đứng sau.
- `time_min` thời gian khách bỏ công, `wait_min` thời gian khách chờ (phút); `emotion` từ -2 tới 2.
- `fail` điểm dễ hỏng + `recovery` cách cứu; `metric` chỉ số đo bước đó.
- `--view journey` vẽ bản hành trình (hành động, kênh/ điểm chạm, suy nghĩ, cảm xúc, điểm đau, cơ hội) từ cùng tệp.

### Script kiểm gì
- Thiếu chân dung khách, tình huống, nguồn dữ liệu; quá ít/ quá nhiều bước; thiếu giai đoạn trước/ sau.
- Bước thiếu hành động của khách, emotion/ thời gian sai dạng (LỖI).
- Bước không có bằng chứng hữu hình; có tiền sảnh mà trống hậu trường và hỗ trợ; cả bản đồ không có hậu trường.
- Cảm xúc thấp mà không ghi điểm đau; điểm đau chưa có cơ hội; điểm dễ hỏng chưa có cách cứu; chưa đánh dấu điểm dễ hỏng nào; chưa có chỉ số.
- Khách chờ >= 10 phút mà không có gì báo tiến độ; chờ chiếm quá nửa thời gian.
- Kết thúc là điểm thấp nhất hoặc dưới trung bình; không có khoảnh khắc tích cực; mọi bước cùng một mức cảm xúc (dấu hiệu đoán).
- Đổi kênh nhiều; khách gặp nhiều vai, chuyển giao nhiều lần.
- `opportunities.md` xếp điểm đau theo điểm sơ bộ (cảm xúc thấp, chờ lâu, có điểm dễ hỏng).

## Giới hạn - nói rõ

- Script soát **cấu trúc** của bản đồ; không biết nội dung có đúng với thực tế không. Một bản đồ đẹp vẽ từ phỏng đoán vẫn là phỏng đoán.
- Điểm ưu tiên trong `opportunities.md` chỉ để mở đầu cuộc bàn: chưa tính tần suất, số khách bị ảnh hưởng, giá trị kinh doanh, chi phí và độ khó sửa.
- Một tệp là **một chân dung khách, một tình huống**. Nhóm khách khác, tình huống khác (đường vui, đường lỗi) cần bản riêng.
- Bản vẽ SVG rộng theo số bước (khoảng 184 px mỗi bước): hơn ~20 bước thì nên tách; in khổ lớn hoặc xem phóng to.
- Các ngưỡng (10 phút chờ, 50% thời gian, 4-20 bước) là quy tắc kinh nghiệm.
- Lĩnh vực có quy định riêng (y tế, tài chính, dữ liệu cá nhân, dịch vụ công): thay đổi quy trình phải đối chiếu quy định - thông tin ở đây là chung, không phải tư vấn pháp lý.

## Kiểm trước khi trình bày/ triển khai

- [ ] Bản đồ ghi rõ của ai, tình huống nào, dựa trên dữ liệu gì; giả định được đánh dấu
- [ ] Có đủ trước - trong - sau; có cả kênh số lẫn tại chỗ nếu khách dùng cả hai
- [ ] Mỗi bước tiền sảnh có hậu trường và hệ thống đỡ phía sau
- [ ] Người trực tiếp phục vụ đã xem và xác nhận hiện trạng
- [ ] Điểm đau có bằng chứng (lời khách, quan sát, số liệu), không chỉ cảm giác của nhóm
- [ ] Điểm dễ hỏng có cách cứu: ai làm gì, khách được báo thế nào
- [ ] Bản tương lai chỉ rõ thay đổi ở từng hàng: con người, quy trình, hệ thống, vật chứng
- [ ] Ý tưởng chính đã thử ở quy mô nhỏ với khách và nhân viên thật
- [ ] Có chỉ số trước/ sau và người chịu trách nhiệm cho từng thay đổi
- [ ] Nhân viên được hướng dẫn, có công cụ và quyền xử lý tình huống

## Tài liệu tham khảo

- `references/service-design-foundations.md` - phạm vi, bên liên quan, nghiên cứu, chân dung khách, việc cần làm, hệ sinh thái
- `references/journey-blueprint.md` - cách vẽ hành trình và blueprint, cảm xúc, chờ đợi, khoảnh khắc quyết định, điểm dễ hỏng, từ hiện trạng tới tương lai
- `references/service-delivery.md` - ý tưởng và ưu tiên, thử nghiệm dịch vụ, điểm chạm và kịch bản, cứu dịch vụ, trải nghiệm nhân viên, chỉ số, triển khai, lỗi thường gặp
