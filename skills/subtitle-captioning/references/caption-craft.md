# Kỹ thuật viết và trình bày phụ đề tiếng Việt

## 1. Chữ phải đọc kịp

**Tốc độ đọc** = số ký tự (có khoảng trắng) / số giây cue hiển thị.

| Người xem | Ký tự/ giây gợi ý |
|---|---|
| Trẻ nhỏ, người lớn tuổi, nội dung khó (y khoa, pháp lý, kỹ thuật) | 12-14 |
| Người lớn, phim/ video thường | 15-17 |
| Clip ngắn mạng xã hội (xem lướt, quen đọc nhanh) | 18-21 |
| Chữ nhảy 1-3 từ theo nhịp nói | 22-25 (cue rất ngắn, mắt bắt cụm chứ không đọc từng chữ) |

- Cue 1 dòng ngắn: tối thiểu khoảng **0,83 giây** (20 khung hình ở 24 fps), nếu không người xem thấy chữ "nháy" mà không đọc kịp.
- Cue dài: **không quá 7 giây** (video thường). Dài hơn thì người xem đọc xong rồi nhìn chữ đứng yên; tách cue ở chỗ ngắt ý.
- Khoảng **2 khung hình** giữa hai cue liên tiếp (80 ms ở 25 fps) để mắt thấy chữ cũ biến mất, chữ mới hiện.
- **Rút chữ trước khi nhét nhanh**: phụ đề không cần chép nguyên văn. Bỏ từ đệm (ờ, ừm, à, thì, là mà…), nhắc lại, "dạ vâng" thừa, nhưng giữ nghĩa, giọng và đúng tên/ số.
- Vào cue **sát lúc người nói bắt đầu** (trễ không quá khoảng 0,1 giây), ra cue sau khi dứt câu 0,2-0,5 giây nếu không có câu kế; có câu kế thì ra trước nó một khe.
- Gặp cảnh cắt (đổi cảnh): cue không nên kéo qua điểm cắt nếu có thể; nếu cue chạm sát điểm cắt, đặt vào/ ra **đúng khung cắt** hoặc cách vài khung, đừng để lệch 1-2 khung gây giật.

## 2. Bố cục dòng

- **Tối đa 2 dòng**. Một dòng nếu vừa; không tách 2 dòng chỉ vì "cho đẹp" khi tổng <= giới hạn một dòng (lint W07).
- Chiều dài dòng: video 16:9 khoảng **42 ký tự**; video dọc **24-28 ký tự** (khung hẹp và chữ phải to).
- **Hình tháp**: nếu có hai dòng, dòng dưới dài bằng hoặc hơn dòng trên một chút; tránh dòng trên dài hơn hẳn (chữ như mái hiên che hình).
- Căn **giữa** là mặc định; phim có nhiều hộp thoại ở hai bên khung thì căn theo vị trí người nói chỉ khi chắc chắn không rối.
- Đặt **đáy khung**, cách mép dưới khoảng 5-8% chiều cao (video ngang). Nếu đáy có chữ quay sẵn (tên, địa điểm, quảng cáo) thì nhấc phụ đề lên **trên chữ đó**, đừng chồng.

### Chỗ ngắt dòng (thứ tự ưu tiên)

1. **Sau dấu câu**: `.` `?` `!` `…` rồi `,` `;` `:`.
2. **Trước liên từ/ giới từ mở mệnh đề**: và, nhưng, mà, để, nếu, khi, vì, thì, hoặc, rồi.
3. Giữa **chủ ngữ và vị ngữ**, giữa hai mệnh đề cùng cấp.
4. Cân bằng độ dài hai dòng là việc **thứ yếu** so với ba điều trên.

**Tránh** (lint W06, W11):

| Không để cuối dòng | Không để đầu dòng | Không tách |
|---|---|---|
| của, và, là, để, với, những, các, một, cho, trong, như, nhưng, mà, vì, nếu, khi, từ, ở, tại, trên, về, theo, bằng, đã, đang, sẽ, rất, không, chưa, cũng, hay, hoặc, đại từ xưng hô đứng trước tên (anh, chị, ông, bà…) | nhé, nhỉ, nha, ạ, à, hả, đấy, đâu, này, kia, ấy, thôi, luôn, lắm, quá, nữa, cơ, vậy, thế, dấu câu | từ ghép (chia sẻ, sản phẩm), họ tên (Nguyễn Văn An), tên thương hiệu/ địa danh, số + đơn vị (5 triệu, 10 %, 8h30), ngày tháng (12 tháng 12), tên + chức danh |

Ví dụ:

```
Chưa tốt:  Giá chỉ 1.250.000 đồng thôi
           nhé các bạn
Tốt hơn:   Giá chỉ 1.250.000 đồng
           thôi nhé các bạn
Tốt nhất:  Giá chỉ 1.250.000 đồng thôi nhé các bạn      (vừa một dòng thì để một dòng)
```

## 3. Chữ và dấu câu tiếng Việt

- **Unicode NFC**: "ệ" là một ký tự (U+1EC7), không phải "e" + dấu mũ + dấu nặng rời. Văn bản dán từ vài nguồn cũ (hoặc từ Mac/ PDF) có thể ở dạng tổ hợp NFD: hiển thị vỡ dấu ở một số trình phát, đo độ dài sai. `fix` đổi về NFC.
- **Không cách** trước `, ; : ! ?`; **có cách** sau. Dấu ba chấm: chọn **một kiểu** cho cả tệp (`…` hoặc `...`).
- **Viết hoa**: đầu câu, tên riêng, theo quy ước của dự án; không viết hoa cả cue để "nhấn mạnh" (khó đọc, lint I02). Nhấn mạnh bằng nghiêng `<i>…</i>` hoặc màu ở kiểu chữ, ít dùng.
- **Số Việt**: dấu chấm ngăn hàng nghìn, dấu phẩy thập phân - `1.250.000`, `3,5`, `12,5 %`. Số nhỏ (một đến mười) viết chữ khi đứng trong câu văn, viết số khi đi kèm đơn vị. Nhất quán trong cả tệp. Nội dung tiếng Anh giữ kiểu Anh (1,250,000).
- **Giờ, ngày, tiền**: `8h30`, `12/12`, `1,2 triệu đồng`. Đọc thành tiếng thế nào thì viết thế (người nói "một triệu hai" thì `1,2 triệu`).
- **Từ tiếng Anh xen trong câu Việt**: giữ nguyên chính tả đúng của từ (`marketing`, `deadline`), nghiêng nếu cần phân biệt; tên sản phẩm giữ viết hoa theo thương hiệu. Không "Việt hoá" tuỳ tiện.
- **Từ đồng âm/ gần âm** hay sai khi gỡ băng tự động: dấu hỏi/ ngã (nghĩ/ nghỉ, sử/ sữa, đã/ đả), s/x, ch/tr, d/gi/r, -n/-ng, -t/-c. Chạy mắt qua toàn bộ, đừng tin dấu của máy.
- **Chữ ghi ở phụ đề phải đúng với điều người xem nghe thấy**: không "sửa văn" lời nói thành văn viết đến mức đổi nghĩa/ giọng; nhưng được bỏ ngập ngừng và lặp.

## 4. Nhiều người nói, tiếng động, nhạc

- **Đối thoại hai người trong một cue**: mỗi lượt một dòng, mở bằng gạch ngang và một cách: `- Bạn có nghe thấy không?` / `- Có chứ.` Cả hai dòng đều có gạch (lint W10 báo khi lệch).
- **Người nói ngoài khung/ chưa rõ ai**: ghi tên hoặc vai trước lời, ví dụ `MC:` / `(Giọng người dẫn)`, chỉ dùng khi người xem không phân biệt được.
- **Phụ đề cho người khiếm thính (SDH/ closed caption)**: thêm tiếng động và nhạc có ý nghĩa trong ngoặc vuông: `[Tiếng chuông cửa]`, `[Nhạc vui tươi]`, `[Cười]`. Viết thường, ngắn, ở thì hiện tại, không ghi tiếng không liên quan cốt truyện. Bản phụ đề cho người nghe được (không SDH) thì **không** ghi các thẻ này.
- **Lời bài hát**: bọc hai bên bằng `♪`, mỗi cue một câu hát.
- **Chữ trên hình** (biển hiệu, tin nhắn, tiêu đề quay sẵn): chỉ dịch/ ghi nếu cần để hiểu cảnh; đặt phụ đề **không chồng** lên chữ đó.
- **Tiếng nước ngoài trong video**: phụ đề tiếng Việt cho phần lời; không đè nghĩa của câu đã được người nói dịch rồi.

## 5. Song ngữ

- Hai kiểu: **hai dòng trong một cue** (Việt trên, Anh dưới, hoặc ngược lại) hoặc **hai tệp riêng** (người xem chọn). Hai tệp riêng luôn tốt hơn nếu nền tảng hỗ trợ.
- Hai dòng chung: dòng ngôn ngữ chính **to hơn/ trắng**, dòng phụ nhỏ hơn hoặc màu nhạt; nhưng cỡ 2 dòng + 2 dòng vẫn **không che quá 1/5 khung** (video 16:9).
- **Bảng tốc độ đọc** áp cho **từng ngôn ngữ riêng**: hai ngôn ngữ dài ngắn khác nhau cho cùng một ý; nếu giữ giờ chung thì ngôn ngữ dài hơn quyết định thời gian hiển thị.
- Dịch xong **chạy lint lại**: cue dịch dài hơn gốc hay vượt tốc độ đọc.

## 6. Caption video dọc (Reels, TikTok, Shorts)

- **Vùng an toàn**: các nền tảng phủ giao diện lên khung - tên tài khoản, mô tả và nút thanh ở **đáy** (khoảng 20-25% chiều cao), cụm nút (thích, bình luận, chia sẻ) ở **cạnh phải**, thanh trên đầu. Rút gọn quy tắc: đặt chữ trong **khoảng giữa 1/3 và 2/3 chiều cao khung**, cách mép phải ~10-15%. Mỗi nền tảng thay giao diện theo thời gian - luôn đăng thử ở chế độ riêng tư và xem trên điện thoại thật.
- **Kiểu chữ**: sans-serif đậm, to (khoảng 3-4% chiều cao khung 1920 px là 60-75 px), viền dày 8-12% cỡ chữ hoặc nền mờ; tương phản cao với mọi cảnh (kiểm cả cảnh sáng nhất và tối nhất).
- **Chữ nhảy 1-3 từ** (`--profile burst`): cue ngắn theo nhịp nói, một dòng, ở giữa khung hoặc hơi thấp. Tốt cho clip năng lượng cao, quảng cáo ngắn; **mỏi mắt** nếu kéo dài hơn khoảng 1-2 phút liên tục.
- **Tô sáng từ đang nói** (`--karaoke`): màu nhấn (vàng, xanh lá, cam) khác màu chữ nền; chỉ **một** màu nhấn cho cả clip. Mốc từ phải bám âm thanh để trông "đúng"; nếu mốc ước lượng, giữ cue ngắn (<= 2 giây) để lệch không lộ.
- **Một ý một cue** và ngắt theo nhịp người nói, không theo chiều dài; hook 3 giây đầu có thể **to hơn** các cue sau.
- **Nhấn từ khoá**: tô màu/ phóng to 1-2 từ mỗi cue là đủ; tô cả câu thì mất tác dụng.
- Video xem **không tiếng** là mặc định trên feed: caption phải **đủ nghĩa một mình**, đừng chỉ ghi nửa lời.

## 7. Phối với hình

- Không che **mặt, miệng, tay người nói**, sản phẩm, chữ quay sẵn.
- Khi nền sáng thay đổi, dùng **viền** hoặc **nền mờ** (không dùng chỉ đổ bóng); đừng nhấp nháy màu giữa các cue.
- **Cỡ chữ** nên đọc được trên **điện thoại cầm tay**: video 1080 px ngang thì cỡ chữ tối thiểu khoảng 36-40 px; khi mô phỏng bằng cách thu nhỏ khung về chiều rộng ~ 360 px phải còn đọc được.
- **Màu**: trắng/ vàng nhạt trên viền đen là an toàn nhất; chữ đen trên nền trắng chỉ khi mọi cảnh sáng. Kiểm tương phản (xem `accessibility-localization`).
- Phụ đề **tiếng Việt cần phông đủ dấu**: Arial, Segoe UI, Roboto, Be Vietnam Pro, Montserrat (có subset Việt), Noto Sans. Phông trang trí thường thiếu dấu chồng (ệ, ữ, ặ): kiểm chữ có dấu nặng nhất trước khi chốt (xem `typography-lettering`).
