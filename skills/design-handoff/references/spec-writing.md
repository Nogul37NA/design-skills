# Viết thông số và tài liệu bàn giao

## Nguyên tắc
- Ghi **ý đồ và quy tắc**, không chỉ con số: "thẻ giãn đều theo cột, cao theo nội dung, tối thiểu 3 dòng mô tả" hữu ích hơn "thẻ 336x220".
- Chỉ ghi điều **không tự thấy được** từ tệp thiết kế: hành vi, điều kiện, ngoại lệ, lý do.
- Một nguồn sự thật: tệp thiết kế cho hình; tài liệu bàn giao cho hành vi; kho token cho giá trị. Không chép lại con số ở ba nơi.
- Viết cho người chưa dự buổi họp nào: đủ ngữ cảnh, không viết tắt riêng.

## Redline - đo cái gì
- Kích thước: cố định, tối thiểu/ tối đa, hay theo nội dung.
- Đệm trong (padding) và khoảng cách giữa các phần tử (gap) - đo từ khung chứa, không từ mép chữ nhìn thấy.
- Chữ: họ phông, cỡ, độ đậm, giãn dòng, giãn chữ, canh; số dòng tối đa và cách cắt.
- Màu chữ, nền, viền (tên token + độ mờ); bo góc; bóng; độ dày viền.
- Lưới: số cột, rãnh, lề, bề rộng tối đa.
- Thứ tự lớp (z-index) cho phần nổi: thanh dính, hộp thoại, thông báo.
- Đừng redline mọi thứ: thành phần thư viện chỉ cần tên + biến thể. `handoff.py inspect --select` đo nhanh các thành phần đã dựng.

## Tương tác - mẫu "Khi … thì …"
| Khi (trigger) | Thì (result) | Chuyển động |
|---|---|---|
| Bấm "Gửi" khi còn ô sai | Không gửi; lỗi hiện dưới từng ô; tiêu điểm vào ô sai đầu | - |
| Gửi thành công | Thay biểu mẫu bằng lời xác nhận | mờ dần 200 ms |
| Cuộn quá 80 px | Thanh đầu trang thu nhỏ còn 56 px | 150 ms ease-out |
- Nêu: điều kiện, kết quả, tiêu điểm đi đâu, dữ liệu có giữ không, có hoàn tác không.
- Chuyển động: thuộc tính đổi, thời lượng, đường cong (easing), độ trễ; hành vi khi `prefers-reduced-motion`.
- Cử chỉ (vuốt, kéo, giữ): luôn có cách thay thế bằng nút.
- Xác thực: kiểm khi nào (rời ô, khi gửi), quy tắc, thông báo.

## Bảng nội dung chữ
- Mỗi dòng: **khoá** (`form.phone.error`) - **chữ** - ghi chú (giới hạn ký tự, biến).
- Gồm cả: thông báo lỗi, trạng thái rỗng, nhãn nút khi đang tải, chữ thay thế ảnh (`alt`), tên truy cập của nút icon, tiêu đề trang.
- Biến viết rõ: `Còn {count} sản phẩm`; nêu dạng số ít/ nhiều nếu đa ngôn ngữ.
- Định dạng: số `1.250.000 đ`, ngày `08/12/2026`, giờ 24 h.
- Chép chữ từ bảng, không gõ lại từ ảnh - tránh sai dấu.

## Ghi chú tiếp cận
- **Cấu trúc**: một `h1`, thứ bậc tiêu đề; vùng (đầu trang, điều hướng, nội dung chính, chân trang).
- **Thứ tự tiêu điểm** khi khác thứ tự nhìn; tiêu điểm đi đâu khi mở/ đóng hộp thoại.
- **Tên truy cập** cho nút icon, liên kết "Xem thêm", ảnh mang nghĩa; ảnh trang trí `alt=""`.
- **Biểu mẫu**: nhãn luôn hiện; lỗi gắn với ô và được đọc lên; `autocomplete`, kiểu bàn phím.
- **Vùng chạm** >= 44x44 px (tối thiểu 24x24); tương phản chữ >= 4,5:1, thành phần >= 3:1.
- **Thông báo động**: nội dung thay đổi (giỏ hàng +1, lỗi) cần được thông báo.
- Chi tiết: skill `accessibility-localization`.

## Cấu trúc `handoff.json`
```json
{
  "project": "", "version": "1.0", "date": "YYYY-MM-DD", "owner": "", "summary": "",
  "links": {"design": "", "prototype": ""},
  "scope_in": [], "scope_out": [],
  "tokens": "tệp/ phiên bản token dùng",
  "breakpoints": [{"name": "Điện thoại", "min": 0, "notes": "bố cục thay đổi thế nào"}],
  "screens": [{
    "name": "", "purpose": "", "image": "anh-man-hinh.png",
    "states": ["default", "loading", "empty", "error"], "states_na": [],
    "interactions": [{"trigger": "", "result": "", "motion": ""}],
    "copy": [{"key": "", "text": ""}],
    "notes": [], "a11y": []
  }],
  "components": [{"name": "", "status": "new|changed|existing", "interactive": true,
                  "states": ["default", "hover", "focus", "disabled"], "notes": ""}],
  "assets": [{"name": "", "format": "", "sizes": ""}],
  "acceptance": [],
  "open_questions": [{"q": "", "owner": "", "due": "YYYY-MM-DD"}],
  "changelog": [{"date": "", "change": ""}]
}
```
- `states_na`: trạng thái không áp dụng (ví dụ trang tĩnh không có "rỗng") - ghi rõ để người đọc biết là đã cân nhắc.
- `status`: `existing` = dùng nguyên thành phần thư viện; `changed` phải có `notes` nói đổi gì; `new` cần đủ trạng thái.
- `interactive: false` cho thành phần chỉ hiển thị (thẻ, nhãn).
- `image`: đường dẫn tương đối so với thư mục `--out`.

## Tiêu chí nghiệm thu thiết kế
- Viết thành câu kiểm được: "Ở 390 px không cuộn ngang", "Đi hết luồng bằng bàn phím", "Khoảng cách khớp token, sai lệch <= 1 px".
- Phủ: bố cục ở các điểm ngắt, trạng thái, chữ, tiếp cận, hiệu năng nhìn thấy (ảnh không nhảy bố cục), chuyển động.
- Thống nhất mức sai lệch chấp nhận: phông hiển thị khác nhau giữa hệ điều hành; không đòi khớp từng điểm ảnh ở chỗ không quan trọng.

## Phiên bản và thay đổi
- Mỗi bản bàn giao có số phiên bản và ngày; thay đổi sau đó ghi vào nhật ký: đổi gì, vì sao, ảnh hưởng màn hình nào.
- Thay đổi sau khi đã dựng = yêu cầu mới: báo trực tiếp, không lặng lẽ sửa tệp.
