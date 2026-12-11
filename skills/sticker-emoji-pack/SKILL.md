---
name: sticker-emoji-pack
description: "Bộ sticker và emoji cho Telegram, Zalo, WhatsApp, LINE, iMessage, Discord, Slack và sticker in (die-cut, kiss-cut, tờ sticker): tình huống trò chuyện, biểu cảm đọc được ở cỡ nhỏ, viền trắng, chữ tiếng Việt, sticker động, quy cách nộp từng nền tảng. Luôn dùng khi làm sticker, emoji."
---

# Bộ sticker và emoji

Sticker là **một câu nói bằng hình**: người gửi chọn nó thay cho việc gõ chữ. Bộ sticker tốt không phải 16 bức vẽ đẹp, mà là 16 câu người ta thực sự cần nói, do cùng một nhân vật nói, đọc được trong một giây ở cỡ ngón tay cái.

Nền chung (màu, chữ, bố cục): `design-foundations`. Vẽ nhân vật, minh hoạ vector, viền sticker cho một hình: `illustration-design`. Mascot thương hiệu: `brand-identity`. Chuyển động: `motion-design`. In ấn: `print-production`. Sticker là một món trong bộ vật phẩm: `apparel-merch`.

## Quy trình

1. **Mục đích và người gửi** - ai gửi cho ai, trong cuộc trò chuyện nào (bạn bè, đồng nghiệp, cộng đồng game, khách của thương hiệu)? Bộ để dùng thật, để quảng bá, hay để bán? Nền tảng nào trước?
2. **Nhân vật/ chủ đề** - một nhân vật (hoặc một hệ hình) với tính cách rõ và 2-3 nét nhận diện giữ nguyên qua mọi sticker. Xem `references/sticker-concept-expression.md`.
3. **Danh sách tình huống trước, vẽ sau** - viết bảng: mỗi sticker = một tình huống trò chuyện + biểu cảm/ tư thế + (nếu có) 1-3 từ. Soát bằng `plan`.
4. **Phác cả bộ ở cỡ nhỏ** - phác 16 ô tem cùng lúc, nhìn ở cỡ 2-3 cm: cái nào không đọc ra cảm xúc thì đổi tư thế, không thêm chi tiết.
5. **Vẽ hoàn thiện** - vector hoặc raster lớn hơn cỡ nộp (ít nhất gấp đôi); nét, viền trắng, màu thống nhất.
6. **Xuất theo nền tảng** - `export`, rồi `check`. Thông số trong `references/sticker-platform-specs.md` - **kiểm lại trang chính thức trước khi nộp**.
7. **Xem thử** - `preview`: nền sáng, nền tối, nền ảnh; cỡ 64/ 32/ 20 px. Gửi thử trong một cuộc trò chuyện thật.
8. **Nộp/ phát hành** - tên bộ, ảnh bìa/ khay, emoji gắn với từng sticker, bản quyền. Sticker in: `references/sticker-print-release.md` và `layout`.

## Script

`scripts/stickerkit.py` (Python 3.8+, chỉ thư viện chuẩn; `preview` và `export` cần Playwright + Microsoft Edge).

```
py scripts/stickerkit.py specs [--platform telegram]
py scripts/stickerkit.py plan assets/pack.example.json
py scripts/stickerkit.py export assets/sample --platform telegram --out out/telegram
py scripts/stickerkit.py check out/telegram --platform telegram
py scripts/stickerkit.py preview out/telegram --out out/preview
py scripts/stickerkit.py layout --size 50x50 --paper A4 --gap 3 --qty 200 --out out/sheet.svg
```

- **specs** - khung, định dạng, dung lượng, ghi chú của: `telegram`, `telegram-emoji`, `whatsapp`, `line`, `imessage`, `discord-sticker`, `discord-emoji`, `slack-emoji`, `twitch-emote`. Số liệu là tham khảo.
- **plan** - đọc `pack.json` (`name`, `character`, `audience`, `platform`, `stickers[]` với `id`, `use`, `desc`, `text`). Báo: số lượng ngoài giới hạn nền tảng, trùng id, thiếu tình huống cơ bản (chào, cảm ơn, ok, cười, yêu thích, buồn, xin lỗi), nhiều sticker cùng một tình huống, cả bộ chỉ có cảm xúc tích cực, chữ dài hơn 3 từ, quá nhiều sticker có chữ. `use` nhận: greet, thanks, ok, no, laugh, love, sad, angry, sorry, surprise, tired, celebrate, bye, think, cheer, eat, work, wait, shy, other.
- **check** - đọc PNG (giải nén điểm ảnh) và WebP (chỉ kích thước, dung lượng): sai kích thước/ định dạng/ dung lượng, không có nền trong suốt, nền chưa xoá, hình chạm mép, lề nhỏ, hình chiếm dưới 60% khung, một sticker nhỏ hơn hẳn cả bộ, tên tệp có dấu. Thoát mã 1 khi có LỖI.
- **preview** - `preview.html` + `preview.png`: cả bộ trên nền sáng/ tối/ màu ở 150 px, rồi 64, 32, 20 px. Nhận PNG, WebP, SVG.
- **export** - nhận PNG/ WebP/ SVG; cắt nền thừa (`--no-trim` để giữ), co vừa khung trừ lề (`--pad`), căn giữa, xuất đúng định dạng nền tảng (`--format`); WebP tự hạ chất lượng cho tới khi đạt dung lượng. Cảnh báo khi nguồn nhỏ hơn cỡ xuất (bị phóng to).
- **layout** - số sticker trên tờ A5/ A4/ A3/ SRA3 hoặc `RxC` mm, tự thử xoay 90°, số tờ cần cho `--qty`; `--out` ghi khuôn SVG có lớp `bleed` và lớp `cut` (`--shape rect|rounded|circle`, `--bleed`).

Script **không** vẽ sticker, không làm sticker động, không tự tạo viền (dùng `illu.py` của `illustration-design` cho viền một hình), và không đăng lên nền tảng.

## Nguyên tắc

- **Tình huống trước hình vẽ.** Sticker không ai có dịp gửi là sticker chết, dù đẹp.
- **Biểu cảm phóng đại.** Ở 2 cm, nụ cười mỉm trông như mặt không cảm xúc. Đẩy mắt, miệng, tư thế, cả cơ thể.
- **Hình bóng nói trước.** Tô đen toàn bộ: còn đoán được đang làm gì thì sticker đọc được.
- **Một ý mỗi sticker.** Một cảm xúc, một hành động; đạo cụ chỉ khi nó là câu nói.
- **Nhất quán**: cùng tỉ lệ đầu - thân, độ dày nét, bảng màu, kiểu mắt, viền; cả bộ cùng độ lấp khung.
- **Viền trắng** (hoặc viền sáng) giữ hình trên nền tối và nền ảnh; nền trong suốt thật sự, không còn rìa trắng lem.
- **Chữ ít và to**: 1-3 từ, nét dày, có viền; tiếng Việt đủ dấu, dấu đọc được ở cỡ nhỏ. Một phần bộ không chữ để dùng được mọi lúc.
- **Emoji khác sticker**: emoji hiện ở 20-32 px giữa dòng chữ - chỉ một khuôn mặt hoặc một vật, lấp đầy khung, không chữ nhỏ, không viền dày.
- **Hình của mình.** Không dùng nhân vật, người thật, logo, meme có chủ khi chưa được phép.

## Kiểm trước khi giao

- [ ] Mỗi sticker gắn với một tình huống trò chuyện; đủ chào, cảm ơn, đồng ý, cười, thương, buồn, xin lỗi.
- [ ] Nhìn ở cỡ nhỏ nhất của nền tảng vẫn ra cảm xúc; đứng cạnh nhau trông là một bộ.
- [ ] Trên nền tối và nền ảnh: hình không chìm, không rìa lem.
- [ ] `check` không còn LỖI; kích thước, định dạng, dung lượng, số lượng đúng thông số **đã kiểm lại trên trang chính thức**.
- [ ] Chữ đúng chính tả và dấu; không có chữ dưới cỡ đọc được.
- [ ] Có ảnh bìa/ khay/ tab theo yêu cầu nền tảng; tên bộ, mô tả, emoji gắn kèm.
- [ ] Quyền với nhân vật, phông chữ, hình tham khảo đã rõ.
- [ ] Sticker in: tràn lề, đường cắt là lớp riêng, khe giữa các sticker đủ, đã hỏi khuôn của xưởng.

## Tài liệu

- `references/sticker-concept-expression.md` - nhân vật, danh sách tình huống, biểu cảm, hình bóng, nét - viền - màu, chữ, nhất quán, emoji, sticker động.
- `references/sticker-platform-specs.md` - thông số từng nền tảng, chuẩn bị và xuất tệp, dung lượng, xem thử, lỗi thường gặp.
- `references/sticker-print-release.md` - sticker in (kiểu cắt, chất liệu, tệp, xếp tờ), nộp duyệt và phát hành, bản quyền, lý do bị từ chối, bộ sticker thương hiệu.
