---
name: ux-writing
description: "Viết chữ giao diện (UX writing, microcopy) tiếng Việt cho app và web: nhãn nút, tiêu đề màn hình, nhãn và gợi ý ô nhập, thông báo lỗi, trạng thái rỗng, xác nhận xoá/ thanh toán, thông báo thành công, thông báo đẩy, onboarding, luồng đăng ký; giọng, xưng hô, bảng thuật ngữ. Luôn dùng khi viết hoặc sửa chữ trên giao diện, thông báo lỗi, nhãn nút."
---

# Viết chữ giao diện

Chữ là giao diện: người dùng đọc nhãn trước khi nhìn hình. Chữ tốt giúp họ **biết đang ở đâu, làm được gì, chuyện gì vừa xảy ra, làm gì tiếp** - bằng ít chữ nhất mà vẫn đủ.

Liên quan: `ui-app-design` (màn hình), `design-handoff` (bàn giao bảng chữ), `accessibility-localization` (dịch, tràn chữ, dễ đọc), `ux-research` (thử với người dùng), `brand-identity` (giọng thương hiệu gốc).

## Quy trình

1. **Hỏi bối cảnh**: sản phẩm, người dùng (tuổi, mức quen công nghệ), tình huống dùng (vội, lo, thong thả), giọng thương hiệu đã có, xưng hô, có dịch không, giới hạn ký tự của thành phần.
2. **Xem chữ trong màn hình**, không sửa chữ rời: cần ảnh/ luồng để biết trước và sau câu đó là gì.
3. **Chốt nền**: giọng và tông, xưng hô, bảng thuật ngữ, quy ước viết - xem `references/voice-tone-style.md`.
4. **Viết theo loại** - xem `references/microcopy-patterns.md`; mỗi chuỗi đưa 2-3 phương án khi là chỗ quan trọng (nút chính, lỗi, xác nhận), kèm lý do.
5. **Soát**: gom vào `strings.json`, chạy `uxcopy.py lint`; đọc to trong màn hình thật.
6. **Thử** chỗ có rủi ro (thanh toán, xoá, quyền) - xem `references/testing-handoff.md`.
7. **Bàn giao**: `uxcopy.py deck` ra bảng chữ + CSV + JSON; lần sau dùng `diff` để báo thay đổi.

## Bốn tiêu chí (theo thứ tự ưu tiên)

1. **Rõ**: dùng từ của người dùng, một nghĩa, không biệt ngữ. "Chưa gửi được" hơn "Giao dịch thất bại do lỗi hệ thống".
2. **Gọn**: bỏ chữ không mang thông tin. Nhưng không gọn tới mức mất nghĩa.
3. **Hữu ích**: nói bước tiếp theo. Lỗi = chuyện gì + làm gì.
4. **Đúng giọng**: nhất quán với thương hiệu; tông đổi theo tình huống (vui khi thành công, điềm tĩnh khi lỗi, nghiêm khi tiền bạc).

Rõ thắng gọn; hữu ích thắng đúng giọng. Không đùa khi người dùng đang gặp sự cố.

## Script

```bash
py scripts/uxcopy.py lint assets/strings.example.json
py scripts/uxcopy.py deck assets/strings.example.json --out out   # copy-deck.html, strings.csv, vi.json
py scripts/uxcopy.py diff strings-v1.json strings-v2.json
```

### `strings.json`
```json
{
  "product": "Tên sản phẩm", "lang": "vi", "pronoun": "bạn",
  "allow": ["email"],
  "glossary": [{"use": "đăng nhập", "avoid": ["login", "sign in"], "note": ""}],
  "strings": [
    {"key": "cart.empty.title", "type": "title", "text": "Giỏ hàng đang trống", "max": 40, "note": ""}
  ]
}
```
- `type`: `button, link, title, label, placeholder, hint, error, empty, success, toast, confirm, tooltip, notification, body`. Không khai thì script đoán theo tên khoá.
- `max`: giới hạn ký tự của thành phần (vượt = LỖI). Không khai thì dùng mức gợi ý theo loại (vượt = CẢNH BÁO).
- `allow`: từ tiếng Anh được chấp nhận (email, wifi…). `pronoun`: cách gọi người dùng đã chọn.
- Cũng nhận tệp phẳng `{"khoá": "chữ"}` (tệp ngôn ngữ của ứng dụng).
- Khoá đặt theo `màn-hình.thành-phần.vai-trò`: `form.phone.error`; `deck` nhóm theo phần đầu của khoá.

### `lint` kiểm gì
- **Từng chuỗi**: rỗng, chữ giữ chỗ, vượt giới hạn, VIẾT HOA, Viết Hoa Từng Chữ, nhiều chấm than, dấu câu cuối nút/ tiêu đề, nhãn mơ hồ (OK, Có/ Không, "bấm vào đây"), lỗi không có bước tiếp theo, giọng quy lỗi ("không hợp lệ", "bạn nhập sai"), thuật ngữ kỹ thuật (mã lỗi, timeout, server), câu xác nhận "Bạn có chắc không?", "Thành công!" trống nghĩa, chữ gợi ý trong ô lặp lại nhãn, ngoặc biến không cân, số kiểu Anh, khoảng trắng thừa, chưa chuẩn NFC.
- **Cả bộ**: trùng khoá, cùng câu viết nhiều kiểu, xưng hô lẫn lộn (bạn/ quý khách/ anh chị), tự xưng lẫn lộn (chúng tôi/ shop), ký hiệu tiền lẫn lộn (đ/ VND/ đồng), lẫn hai kiểu bỏ dấu (xoá - xóa, huỷ - hủy), từ trong danh sách tránh của bảng thuật ngữ, chữ tiếng Anh chưa dịch, lạm dụng "Vui lòng".

## Giới hạn - nói rõ

- Script soát **quy tắc bề mặt**; không đánh giá được câu có đúng ngữ cảnh, đúng giọng, đúng sự thật hay không. Kết quả sạch không có nghĩa chữ đã tốt.
- Giới hạn tính bằng **ký tự**, không phải bề rộng thật - chữ "W" rộng hơn "i". Đo tràn khung thật: `a11y.py` trong `accessibility-localization`.
- Danh sách từ mơ hồ/ kỹ thuật là gợi ý chung; có sản phẩm dùng "Xác nhận" là hợp lý.
- Không bịa tính năng, chính sách, số liệu vào chữ (thời gian giao, mức hoàn tiền) - hỏi lại người phụ trách. Chữ về pháp lý, điều khoản, đồng ý dữ liệu cá nhân cần người có chuyên môn duyệt (thông tin chung, không phải tư vấn pháp lý).

## Kiểm trước khi giao

- [ ] Mỗi nút nói rõ hành động; cặp nút trong hộp thoại không phải "Có/ Không"
- [ ] Mỗi lỗi: chuyện gì xảy ra + làm gì tiếp, không quy lỗi, không mã kỹ thuật
- [ ] Trạng thái rỗng có lý do và lối đi tiếp
- [ ] Xác nhận hành động không hoàn tác: nêu đối tượng và hậu quả
- [ ] Xưng hô, thuật ngữ, kiểu bỏ dấu, định dạng số - ngày - tiền nhất quán
- [ ] Nhãn luôn hiện (không dùng chữ gợi ý trong ô thay nhãn); nút icon có tên truy cập
- [ ] Chuỗi có biến đọc xuôi với giá trị ngắn nhất và dài nhất; không ghép câu từ mảnh
- [ ] Đã đọc to trong màn hình thật; `lint` không còn LỖI
- [ ] Bảng chữ có khoá, loại, giới hạn, ghi chú ngữ cảnh

## Tài liệu tham khảo

- `references/voice-tone-style.md` - giọng và tông, xưng hô tiếng Việt, bảng thuật ngữ, quy ước viết
- `references/microcopy-patterns.md` - công thức và ví dụ cho từng loại chữ
- `references/testing-handoff.md` - thử nghiệm chữ, viết cho dịch, bảng chữ, quy trình làm việc
