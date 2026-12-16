# Job: {ten}

Nguồn sự thật của job. Phiên mới hoặc agent chỉ cần đọc tệp này. Giữ dưới 1 trang: thay dòng cũ, không viết nối nhật ký.

## Chốt trước khi dựng

Đánh dấu `[x]` và ghi câu trả lời. Còn ô trống thì `soat.py truoc` báo LỖI. Câu chỉ khách trả lời được thì chuyển xuống "Chờ khách".

- [ ] Giao cái gì (MP4/ dự án CapCut sửa được chữ/ cả hai):
- [ ] Màu (giữ màu gốc/ chỉnh màu):
- [ ] Font và màu thương hiệu:
- [ ] Clip mẫu muốn giống, và giống ở điểm nào:
- [ ] Kịch bản và giá, khuyến mãi đã duyệt (nguồn):
- [ ] Nhạc và lời đọc (tệp nào, được phép dùng chưa):
- [ ] Ai nghe duyệt tiếng:

## Xong khi

`soat.py gui job.md VIDEO` đạt, nghĩa là với đúng tệp đó:

- `soat.py sau` không còn LỖI
- Người soát không tham gia dựng đã xem, không còn lỗi nặng
- Người dùng đã nghe hết video

## Thông số cho soat.py

Mỗi dòng một khoá. Đường dẫn tính từ tệp này. Bỏ dòng không dùng. `clip` lặp được: `tệp | cảnh | giây bắt đầu-kết thúc`; cảnh chưa có clip thì để trống phần tệp.

```soat
khung: 1080x1920
fps: 30
dai: 14-16
am-luong: -14
tu-lieu: source
font:
clip:  | cảnh 1 |
tieng-dong:
moc:
chu:
chu-dong: 0.5
```

`tieng-dong` là tệp WAV chỉ có tiếng động, không nhạc, không lời. `moc` là các giây phải có cú cắt hoặc chuyển động mạnh, vd `2.5, 8.5`. `chu` là spec.json, hoặc tệp JSON `[{"start": 0, "duration": 2.4, "text": "..."}]`; `chu-dong` là tổng giây chữ bay vào và mờ ra. Cho qua một LỖI có chủ ý, sau khi người dùng đồng ý: `bo-qua: đoạn chữ của lỗi | lý do`.

## Đang ở đâu

- Bản đang duyệt:
- Việc kế tiếp:

## Quyết định đã chốt

- (ngày) quyết định, lý do

## Chờ khách

| Câu hỏi | Vướng cảnh nào | Tạm dùng gì |
|---|---|---|
