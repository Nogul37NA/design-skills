# Bộ skill design chuyên nghiệp cho Claude

85 skill giúp Claude thiết kế như một designer: web/landing, motion, ảnh social/poster, video/storyboard, in ấn, sự kiện, bao bì, nhận diện thương hiệu, pixel art, minh hoạ, nghệ thuật, typography/lettering, bài thuyết trình, UI/ứng dụng, dàn trang ấn phẩm, infographic số liệu, 3D, chỉ đạo hình ảnh, biển báo/ định hướng, thời trang/ họa tiết vải, tiếp cận/ bản địa hoá, email, bản đồ, quảng cáo hiển thị, tài liệu doanh nghiệp, thực đơn, nghiên cứu người dùng, hệ thống icon, bàn giao thiết kế, hệ thống thiết kế, chữ giao diện, bìa sách, lịch/ văn phòng phẩm, gian hàng triển lãm, giao diện game, CV/ portfolio, thiết kế dịch vụ, áo/ vật phẩm in, sticker/ emoji và giấy chứng nhận/ voucher/ vé — dựa trên một skill nền chung.


## Cài đặt (Claude Code)

Trong Claude Code, gõ:

```
/plugin marketplace add Nogul37NA/design-skills
/plugin install design-skill@design-skill
```

Hoặc một lệnh (Claude Code 2.1.275 trở lên):

```
/plugin install design-skill --marketplace Nogul37NA/design-skills
```

Cập nhật bản mới: `/plugin marketplace update design-skill`. Mở phiên mới để skill được nạp.

| Skill | Dùng khi | Ví dụ câu lệnh |
|---|---|---|
| `design-foundations` | Mọi việc thiết kế: typography, màu, layout, design tokens, tự chấm điểm trước khi giao | "Dựng palette và font cho thương hiệu cà phê màu nâu đất" |
| `web-landing-design` | Website, landing page, giao diện web | "Làm landing page cho khóa học UI/UX, phong cách editorial" |
| `motion-design` | Animation, kinetic typography, logo reveal, motion graphic xuất MP4/GIF | "Làm logo reveal 3 giây cho logo này, xuất MP4" |
| `social-visual-design` | Ảnh Facebook/Instagram/TikTok/YouTube, banner, poster, key visual | "Làm bộ 3 post Instagram 4:5 cho sale 12.12" |
| `video-storyboard` | Kịch bản, shot list, storyboard, prompt cho AI video/ảnh (Magnific, Midjourney, Kling, Veo…) | "Lên storyboard TikTok 30s quảng cáo nước hoa, kèm prompt Kling" |
| `print-production` | Chuẩn bị file in: khổ mm, tràn lề 3 mm, CMYK, khuôn bế/gấp, ép kim/UV, checklist gửi nhà in, xuất PDF/PNG 300 dpi | "Chuẩn bị file in thiệp 127x178, có ép kim vàng" |
| `event-invitation-design` | Thiệp cưới, lì xì, thiệp Tết, backdrop, menu, bộ ấn phẩm sự kiện, văn phong Việt | "Làm bộ thiệp cưới 2 mặt + bảng chào mừng + bản điện thoại" |
| `packaging-design` | Hộp, bao lồng, nhãn chai, tem; sinh khuôn bế theo mm, thông tin bắt buộc trên nhãn Việt Nam, mã vạch, hệ nhiều biến thể | "Làm hộp trà 60x40x120 mm 3 vị, kèm khuôn bế" |
| `brand-identity` | Chiến lược, logo, hệ màu/chữ, guideline, danh thiếp/văn phòng phẩm; sinh tokens.css + trang guideline + kiểm tương phản từ brand.json | "Làm bộ nhận diện cho quán trà, kèm guideline và danh thiếp" |
| `pixel-art-design` | Sprite, icon, tileset, hoạt ảnh pixel; palette, shading, dithering; dựng từ file .pxl ra PNG/sheet/GIF, kiểm lỗi | "Vẽ nhân vật 16x16 có 4 frame đi bộ, xuất sprite sheet" |
| `illustration-design` | Minh hoạ vector SVG: cảnh, nhân vật/mascot, bộ icon, họa tiết liền mạch, sticker; phong cách, màu, bố cục; công cụ pattern/check/sticker/png | "Vẽ minh hoạ bình minh cho bao bì trà, kèm họa tiết lá lặp" |
| `character-design` | Nhân vật 2D và 3D: mascot thương hiệu, nhân vật truyện/ hoạt hình/ game/ sticker, figure in 3D; tính cách -> hình khối, bóng đen, tỉ lệ đầu thân, biểu cảm, màu; hồ sơ nhân vật (bảng xoay 4 góc, biểu cảm, dáng, bảng màu, quy chuẩn mascot); tách lớp + điểm xoay cho Rive/ Spine/ Live2D/ AE; mascot 3D trong Blender có khung xương, tư thế, GLB, STL | "Thiết kế mascot cho quán trà: tính cách hiếu khách, 2,5 đầu, có lá sen trên đầu; ra bảng nhân vật và bản 3D xoay 360°" |
| `art-direction-fine-art` | Chỉ đạo nghệ thuật, concept/mood board, generative art, bố cục, mỹ thuật Việt (Đông Hồ, sơn mài, thư pháp), artist statement, poster nghệ thuật, in giclée | "Làm loạt 5 tranh generative chủ đề mùa nước nổi, kèm poster triển lãm" |
| `typography-lettering` | Kiểm font đủ 186 ký tự có dấu, specimen dấu chồng, ghép font, thang cỡ chữ, logotype/lettering, kerning, nạp font web/subset, giấy phép font | "Chọn cặp font cho thương hiệu trà, kiểm dấu tiếng Việt và thiết kế logotype 'Lộc Trà'" |
| `presentation-deck-design` | Slide deck: kể chuyện kết luận-trước, tiêu đề là câu kết luận, 10 layout, ghi chú thuyết trình, lint nội dung, xuất PDF vector/PNG, 4 theme đã kiểm tương phản | "Làm deck 12 slide xin duyệt ngân sách ra mắt sản phẩm, trình bày 15 phút" |
| `ui-app-design` | Thiết kế UI/UX app và web app: nhiệm vụ, IA, luồng, đủ trạng thái, hệ thống token (OKLCH, sáng/tối đạt WCAG), prototype bấm được, kiểm vùng chạm/ tương phản/ nhãn, đặc thù Việt (OTP, địa chỉ, tiền đồng) | "Thiết kế app đặt trà: đăng nhập OTP, giỏ hàng, đơn hàng, kèm bảng màu sáng/tối" |
| `editorial-layout` | Dàn trang sách/ tạp chí/ báo cáo/ catalogue: lưới và lề, thứ bậc chữ Việt, mục lục tự điền số trang, mở chương, đầu trang, copyfit, ghép bản, gáy, bản thảo markdown ra PDF khổ in | "Dàn cuốn sổ tay 120 trang khổ A5 từ file markdown, có mục lục và ảnh minh hoạ" |
| `data-infographic` | Biểu đồ và infographic: chọn biểu đồ theo câu hỏi, tiêu đề là kết luận, tô sáng một điểm, nhãn trực tiếp, nguồn và nhãn số liệu minh hoạ, số kiểu Việt, ảnh dài 1080 px | "Làm infographic về thói quen uống trà từ file khảo sát, đăng Facebook" |
| `3d-design` | Ảnh sản phẩm 3D và mockup bao bì bằng Blender: tỉ lệ thật, vật liệu PBR, đèn studio, nhãn quấn trụ, turntable, nền trong suốt; isometric SVG; kiểm model cho web/AR/in 3D | "Dựng mockup 3D hộp trà Ø 90 × 130 mm với nhãn này, kèm GIF xoay 360°" |
| `photo-art-direction` | Chỉ đạo buổi chụp ảnh: concept, moodboard, brief, shot list và call sheet PDF, sơ đồ đèn, ánh sáng theo chất liệu, chọn ảnh qua contact sheet có khung cắt theo kênh, hậu kỳ giữ thật, kiểm ảnh giao (tỉ lệ, sRGB, ppi, GPS), quyền và model release | "Lên shot list và call sheet cho buổi chụp bộ ảnh Tết của Lộc Trà" |
| `signage-environmental` | Biển báo và hệ thống định hướng: điểm ra quyết định, tên điểm đến thống nhất, họ biển, cỡ chữ theo khoảng cách nhìn, song ngữ, biểu tượng/ mũi tên, tương phản, độ cao lắp, vật liệu và hồ sơ biển (bảng biển, mặt biển, mặt đứng, sơ đồ vị trí) | "Thiết kế hệ biển chỉ dẫn tầng 1 cho nhà trà, song ngữ Việt - Anh" |
| `fashion-textile` | Thời trang và họa tiết vải: concept bộ sưu tập, câu chuyện màu, hình phẳng, họa tiết lặp liền mạch (thẳng, half-drop, brick, gương), phối màu, phương pháp in/ thêu, chất liệu và định mức, tech pack (thông số nhảy cỡ, BOM, quy cách may, nhãn, ký hiệu bảo quản) | "Thiết kế họa tiết sen in toàn thân áo phông và làm tech pack cho xưởng" |
| `accessibility-localization` | Tiếp cận và bản địa hoá: tương phản WCAG, mù màu, không chỉ dùng màu, chữ co giãn, bàn phím, alt ảnh, chữ link, form, chuyển động, phụ đề, PDF; chuỗi đa ngôn ngữ, biến và số nhiều, định dạng số/ ngày/ tiền theo locale, giãn nở và tràn chữ, phông đủ dấu, RTL, pseudo-localization | "Kiểm bảng màu và bản dịch tiếng Anh của app bán trà xem có đạt WCAG AA, có tràn chữ không" |
| `email-design` | Email HTML: newsletter, khuyến mãi, chào mừng, giao dịch; tiêu đề và preheader, một mục tiêu một nút, bố cục 600 px co giãn, nút chống vỡ, ảnh và alt, chế độ tối, kỹ thuật bảng lồng cho Outlook/ Gmail, bản chữ thuần, UTM, vào hộp thư và hủy đăng ký | "Làm email newsletter Tết cho khách quen của tiệm trà, chạy được trên Outlook và Gmail" |
| `map-design` | Bản đồ: chỉ đường, sơ đồ khu/ sự kiện, bản đồ minh hoạ, bản đồ số liệu theo vùng (choropleth); khái quát hoá, thứ bậc, ký hiệu và đánh số, nhãn tránh chồng, chú giải, thước tỉ lệ, phân lớp và bảng màu, nguồn dữ liệu/ OSM, bản đồ Việt Nam đúng chủ quyền và đơn vị hành chính | "Vẽ bản đồ đường đến hội chợ Tết cho thiệp mời, đánh số các khu gian hàng" |
| `display-ads` | Quảng cáo hiển thị: banner HTML5 và ảnh tĩnh nhiều cỡ, ảnh quảng cáo mạng xã hội; thông điệp một ý, bố cục theo tỉ lệ khung, hoạt ảnh nhiều khung, clickTag, ảnh dự phòng, giới hạn dung lượng/ thời lượng, vùng an toàn story, chính sách nội dung, A/B và UTM | "Làm bộ banner Tết 8 cỡ cho Google Display từ logo và ảnh hộp quà, có nút Đặt quà Tết" |
| `business-documents` | Tài liệu doanh nghiệp A4: báo giá, đề xuất, thư/ công văn, biên bản, thoả thuận (khung trình bày), đề nghị thanh toán, tiêu đề thư; cấu trúc từng loại, bảng số, tổng tiền - thuế GTGT, số tiền bằng chữ, khối chữ ký, thể thức hành chính, song ngữ, quy trình soát | "Làm báo giá 120 hộp quà Tết cho công ty Bình An, có chiết khấu 5% và thuế GTGT, xuất PDF" |
| `fnb-menu-design` | Thực đơn nhà hàng/ quán cà phê/ bar: bản in (A4, A3, A5, DL), thực đơn điện thoại cho QR, bảng màn hình; cấu trúc mục, vị trí món muốn bán, tên và mô tả món, cách ghi giá, nhãn và dị ứng, song ngữ, giấy và gia công, phân tích thực đơn (giá vốn, lãi gộp, Ngôi sao/ Ngựa thồ/ Câu đố/ Yếu) | "Làm lại menu quán cà phê 25 món: bản in A4, bản QR cho điện thoại và bảng màn hình quầy" |
| `ux-research` | Nghiên cứu người dùng: kế hoạch và chọn phương pháp, tuyển người, cỡ mẫu, phỏng vấn, kiểm thử khả dụng, khảo sát, đồng ý và dữ liệu cá nhân; tổng hợp (nhóm chủ đề, phát hiện - bằng chứng - khuyến nghị, mức nghiêm trọng), persona, journey map, số đo (SUS, tỉ lệ hoàn thành, khoảng tin cậy), báo cáo | "Soát kịch bản phỏng vấn này, rồi dựng journey map từ ghi chú 6 buổi phỏng vấn" |
| `icon-system` | Bộ icon nhất quán: ẩn dụ, lưới và hình khoá, độ dày nét - đầu nét - bo góc, cân bằng quang học, cỡ nhỏ, cặp nét/ đặc, SVG sạch dùng currentColor, đặt tên và từ khoá, sprite/ component/ PNG, cỡ dùng và tiếp cận, giấy phép, quy trình bổ sung icon | "Kiểm bộ icon SVG này có đều nét, đúng lưới 24 không, rồi đóng gói thành sprite" |
| `design-handoff` | Bàn giao cho lập trình: dọn tệp, đủ trạng thái màn hình và thành phần, điểm ngắt, token, thông số và redline, tương tác, bảng nội dung chữ, ghi chú tiếp cận, tài sản xuất @1x/@2x/@3x, tài liệu bàn giao, buổi đi qua, tiêu chí nghiệm thu, soát bản dựng và ghi lỗi giao diện | "Chuẩn bị gói bàn giao trang này cho dev: đo thông số, soát asset, viết tài liệu" |
| `design-system` | Hệ thống thiết kế: kiểm kê giao diện, token ba tầng (gốc - ngữ nghĩa - thành phần), thang màu OKLCH, thang chữ, khoảng cách, bo, bóng, chế độ tối, đa thương hiệu, thành phần (cấu tạo, biến thể, trạng thái, API, tiếp cận, tài liệu), mẫu, đóng góp, phiên bản, ngừng dùng, đo mức áp dụng | "Dựng bộ design token có dark mode từ màu thương hiệu này và quét xem code còn viết cứng màu ở đâu" |
| `ux-writing` | Chữ giao diện tiếng Việt: giọng và tông, xưng hô, bảng thuật ngữ, quy ước viết (viết hoa, dấu câu, số - ngày - tiền, bỏ dấu), nút, tiêu đề, biểu mẫu, thông báo lỗi, trạng thái rỗng, xác nhận, thành công, thông báo đẩy, onboarding, chữ cho trình đọc màn hình, viết cho dịch và biến, thử nghiệm chữ, bảng chữ bàn giao | "Viết lại các thông báo lỗi và nhãn nút của màn hình này cho rõ và nhất quán" |
| `book-cover-design` | Bìa sách in và ebook: brief, quy ước thể loại, ý tưởng, chữ tên sách tiếng Việt, hình và màu, bìa 1 - gáy - bìa 4 - tai, lời giới thiệu, mã vạch ISBN, tính gáy theo số trang và giấy, khổ trải bìa, bìa cứng, bìa bộ sách, ảnh thu nhỏ trên sàn sách, gia công, bàn giao nhà in | "Thiết kế bìa cho cuốn tản văn 240 trang khổ 14x20,5, tính luôn gáy và xuất trải bìa" |
| `calendar-stationery` | Lịch và văn phòng phẩm: lịch treo tường, để bàn, poster cả năm, lịch doanh nghiệp làm quà Tết; lưới tháng, số ngày, âm lịch Việt Nam (Tết, tháng nhuận, can chi), ngày lễ và sự kiện, bộ 12 hình, lò xo - nẹp - đế, giấy, tiến độ mùa Tết; planner, sổ tay kẻ ngang/ ô vuông/ chấm | "Làm lịch để bàn 2027 cho công ty, có ngày âm và ngày lễ, xuất PDF để in" |
| `exhibition-booth` | Gian hàng triển lãm/ hội chợ/ pop-up: mục tiêu tham gia, kiểu gian, hành trình 3 giây - 30 giây - 3 phút, phân vùng mặt bằng, kích thước con người, ba tầng đồ hoạ theo cao độ, cỡ chữ theo khoảng cách, màn hình, vật liệu và kết cấu tái dùng, ánh sáng, điện, quy định ban tổ chức, tệp in khổ lớn, ngân sách, tiến độ, vận hành, đo hiệu quả | "Bố trí gian 6x3 góc cho hội chợ, vẽ mặt bằng, mặt đứng vách và tính thông số in" |
| `game-ui-design` | Giao diện game cho di động/ PC/ console/ máy cầm tay: phân loại giao diện, thứ bậc thông tin, HUD quanh vùng hành động, neo và co giãn theo tỉ lệ màn hình, vùng an toàn, cỡ chữ theo góc nhìn, vùng chạm và tầm ngón cái, điều hướng tay cầm, phản hồi, menu/ tạm dừng/ cài đặt/ túi đồ/ cửa hàng/ kết quả/ hướng dẫn, trợ năng, bản địa hoá, kiếm tiền có đạo đức, tài sản 9-slice/ atlas, bàn giao engine | "Soát HUD game mobile này trên các cỡ màn hình và vẽ luồng màn hình từ menu tới màn chơi" |
| `cv-portfolio` | CV, thư xin việc và portfolio cá nhân: định vị theo vị trí, cấu trúc CV, gạch ý hành động - kết quả có số, bỏ sáo ngữ, 1-2 trang, bố cục một cột qua được ATS, ảnh và thông tin cá nhân theo thị trường, CV tiếng Anh; đối chiếu tin tuyển dụng; chọn dự án, cấu trúc case study, trang chủ, NDA, web và PDF; email ứng tuyển, LinkedIn, trình bày khi phỏng vấn | "Soát CV này, dựng lại thành PDF một trang và so với tin tuyển dụng đính kèm" |
| `subtitle-captioning` | Phụ đề và caption video tiếng Việt: tốc độ đọc, độ dài dòng, ngắt dòng theo nghĩa (không tách từ ghép, tên riêng, số + đơn vị), đối thoại, tiếng động cho người khiếm thính, song ngữ, caption dọc Reels/ TikTok (vùng an toàn, chữ nhảy, tô sáng từng từ), căn lại giờ, chọn SRT/ VTT/ ASS/ đốt vào hình, QC và bàn giao | "Soát và sửa file SRT này rồi đốt phụ đề vào video dọc cho Reels" |
| `service-design` | Thiết kế dịch vụ qua mọi kênh, cả phần khách thấy lẫn vận hành phía sau: phạm vi, bên liên quan, nghiên cứu tại chỗ, chân dung khách và việc cần làm, bản đồ hành trình có đường cảm xúc, service blueprint (bằng chứng, tiền sảnh, hậu trường, hỗ trợ), chờ đợi, khoảnh khắc quyết định, điểm dễ hỏng và cứu dịch vụ, ý tưởng và ưu tiên, thử nghiệm dịch vụ, kịch bản và chuẩn phục vụ, trải nghiệm nhân viên, chỉ số (CSAT, NPS, CES), triển khai | "Vẽ hành trình khách và service blueprint cho phòng khám này, chỉ ra chỗ nên sửa trước" |
| `video-editing` | Dựng và hậu kỳ video: tổ chức tư liệu, dựng trên giấy, cấu trúc và hook, bản thô - tinh - khoá hình, kiểu cắt (J-cut, L-cut, cắt theo hành động), nhịp dựng, B-roll, liên tục hình, tiếng và LUFS, đổi tỉ lệ khung, vòng duyệt theo mã giờ, xuất theo nền tảng, soát tệp giao, thao tác CapCut/ DaVinci Resolve, dựng theo 8 mood, quy trình trả video nhanh | "Cắt hết khoảng lặng trong video này, xuất bản dọc 9:16 cho Reels và soát file trước khi đăng" |
| `apparel-merch` | Hình in/ thêu trên áo thun, polo, hoodie, đồng phục, **quần jogger/ short/ legging** (đùi, dọc ống, túi sau, cạp chun, in tràn theo rập, vải co giãn), túi tote và vật phẩm: ý tưởng hình cho áo, vị trí và cỡ chuẩn, cỡ hình theo size, màu mực trên màu vải, chọn in lụa/ DTF/ DTG/ thêu/ decal/ thăng hoa theo số lượng - vải - độ chi tiết, giới hạn từng phương pháp, chuẩn bị tệp, mockup, phiếu kỹ thuật, bảng size và chia size, nhãn, bộ merch, đặt xưởng, duyệt mẫu, kiểm hàng, bản quyền | "Soát đơn áo đồng phục 120 chiếc này và vẽ phiếu kỹ thuật vị trí in gửi xưởng" |
| `color-grading` | Chỉnh màu video và ảnh: thứ tự sửa (phơi sáng, cân trắng, tương phản, bão hoà), đọc waveform/ vectorscope, màu da, khớp màu giữa các cảnh và máy quay, look (teal-orange, phim, đen trắng…), LUT kỹ thuật và sáng tạo, log/ Rec.709, màn hình, lệch màu khi xuất | "Phân tích 3 clip này xem lệch màu ở đâu, tạo LUT tông ấm kiểu phim và xuất ảnh so sánh trước - sau" |
| `audio-podcast-editing` | Biên tập âm thanh lời nói và podcast: chuẩn bị thu, biên tập nội dung ba lượt, cắt không lộ, chuỗi xử lý giọng (cắt tần thấp, khử ồn, khử xuýt, nén, giới hạn), cân mức nhiều người, nhạc hiệu và ducking, LUFS và đỉnh thật, MP3/ AAC/ WAV, thẻ ID3, ghi chú tập, kiểm trước phát hành | "Làm sạch bản thu podcast này, rút khoảng lặng, thêm nhạc mở đầu và xuất MP3 đúng chuẩn -16 LUFS" |
| `photo-culling-workflow` | Chọn lọc và xử lý ảnh sau buổi chụp: sao lưu 3-2-1, chọn ảnh ba lượt (lỗi kỹ thuật, trong từng loạt, theo câu chuyện), đánh sao và nhãn, đặt tên tệp, chỉnh hàng loạt trước từng tấm, xuất theo mục đích (web, 4:5, 1:1, 9:16, in), sRGB, bỏ GPS, bản quyền, giao khách và lưu trữ | "Quét thư mục 800 ảnh cưới này, gom ảnh trùng, gợi ý tấm nét nhất rồi xuất bộ đã chọn cho web và Instagram" |
| `copy-editing-vi` | Biên tập bản thảo tiếng Việt: ba mức (cấu trúc, câu chữ, soát lỗi), bảng quy ước biên tập, chính tả (hỏi/ ngã, s/x, i/y, hoà/ hòa), viết hoa, dấu câu, số - ngày - tiền, thuật ngữ nhất quán, câu rườm, ghi chú cho tác giả, theo dõi thay đổi, hiệu đính bản dịch, đọc bông trước in | "Soát bản thảo này: lỗi chính tả, dấu câu, chỗ không nhất quán; sửa phần an toàn và xuất bản so sánh thay đổi" |
| `sticker-emoji-pack` | Bộ sticker và emoji cho Telegram, WhatsApp, LINE, iMessage, Discord, Slack, Twitch và sticker in: nhân vật/ chủ đề của bộ, danh sách tình huống trò chuyện, biểu cảm đọc được ở cỡ nhỏ, hình bóng, nét - viền trắng - màu, chữ tiếng Việt trên sticker, nhất quán cả bộ, emoji tuỳ biến 20-32 px, sticker động, thông số tệp từng nền tảng, xuất và xem thử trên nền sáng/ tối, phát hành và bản quyền, sticker die-cut/ kiss-cut, tràn lề, đường cắt, xếp tờ | "Soát bộ 16 sticker này theo chuẩn Telegram, xuất thêm bản WhatsApp và xem thử trên nền tối" |
| `photo-retouching` | Chỉnh sửa và retouch ảnh chân dung, cưới, thời trang, sản phẩm, món ăn, nội thất: thứ tự chỉnh từ toàn cục đến chi tiết, cân trắng và màu da, dọn da, tách tần số, dodge & burn, ảnh sản phẩm nền trắng, làm nét theo đầu ra, mức retouch theo hợp đồng, đạo đức chỉnh ảnh | "Ảnh chân dung này bị tối và ám vàng: đo giúp, sửa cơ bản, rồi kiểm xem bản tôi retouch có bị quá tay không" |
| `proofreading-pre-press` | Soát bông bản đã dàn trang trước khi in: đối chiếu bản thảo với bản dàn, đọc nhiều lượt, lỗi chữ - ngắt dòng - dàn trang (dòng goá, mồ côi, đề mục cuối trang), số trang, mục lục, hình/ bảng, bìa, ký hiệu sửa bông, kiểm sửa giữa các vòng, phiếu duyệt in | "Soát PDF sách này trước khi in: mục lục, số trang, dòng mồ côi, và đối chiếu với bản thảo đã duyệt xem có rơi chữ không" |
| `short-form-video` | Video ngắn dọc 9:16 cho TikTok, Reels, Shorts: một ý mỗi video, hook 1-3 giây, cấu trúc theo dạng, kịch bản theo nhịp, quay bằng điện thoại, nhịp dựng, chữ trong vùng an toàn, phụ đề, nhạc, ảnh bìa và chú thích, chuyển ngang sang dọc, cắt video dài thành clip, đọc số liệu giữ chân | "Viết kịch bản TikTok 30 giây giới thiệu quán cà phê, soát hook và tốc độ lời, rồi chuyển video ngang này sang dọc" |
| `sound-design` | Âm thanh và nhạc cho video: bốn lớp âm (lời, nhạc, hiệu ứng, nền), bảng cue, chọn và cắt nhạc vừa thời lượng, dựng theo phách, hiệu ứng tiếng cho chuyển động, room tone, cân mức và hạ nhạc dưới lời, âm lượng chuẩn, xuất stem, bản quyền nhạc | "Cắt bản nhạc này còn đúng 30 giây, tạo whoosh và impact, rồi trộn với lời dẫn theo bảng cue" |
| `certificate-voucher-design` | Giấy chứng nhận, giấy khen, chứng nhận hoàn thành khoá học/ sự kiện, phiếu quà tặng, coupon, thẻ tích điểm, vé có cuống: thứ bậc nội dung, lời văn, khổ, khung viền, chữ trang trọng tiếng Việt, tên dài - ngắn, chỗ ký và đóng dấu, số hiệu và tra cứu xác thực, điều kiện - hạn dùng - mã voucher, số vé và cuống, chống gian lận ở mức thiết kế, in theo danh sách CSV (dữ liệu biến đổi), chuẩn hoá họ tên, cấp số/ mã, giấy - gia công - cắt - đánh số, bản PDF riêng từng người, lưu sổ cấp | "Dựng 120 giấy chứng nhận hoàn thành khoá học từ danh sách này, soát tên và đánh số hiệu" |
| `capcut-draft` | Tạo sẵn dự án CapCut máy tính (Windows) từ tư liệu và kịch bản: ghép cảnh, zoom ảnh, chữ tiếng Việt, phụ đề SRT, nhạc; mở bằng CapCut chỉnh tiếp rồi xuất; làm hàng loạt từ một mẫu | "Dựng video 15 giây từ 4 ảnh này thành dự án CapCut, có phụ đề và nhạc nền" |
| `video-effects` | Bộ 39 hiệu ứng dựng video bằng lệnh (`fxkit.py`): xé giấy, nhát chém, bừng màu, chỉ màu/ đổi màu, cảnh trong chữ, số chạy, dải ảnh cong, không gian 3D, khối lập phương, thẻ bài, intro nhóm/ team, cắt theo phách, speed ramp/ đảo ngược, sóng nhạc, trình phát nhạc, layout lyrics, chữ vòng quanh, nhảy khung, gợn sóng, phản chiếu, kính mờ, viết tay, viền sáng, dải chéo, lật trang, âm bản, vòng sáng, lưới 4/9 ô flashy, trượt gương, chớp mắt/ đồng tử, ảnh 2.5D, lắc đồng hồ, radar, sân khấu, sóng/ treo/ 3D chữ, xé không gian, bắn đạn, mắt đỏ, mờ mặt/ nét HD + công thức CapCut thủ công | "Làm đoạn mở đầu xé giấy rồi lướt 5 ảnh theo nhạc" |
| `vfx-compositing` | Bộ 14 kỹ xảo năng lượng, tu tiên, hạt (`vfxkit.py`): kiếm khí, lôi độn, hào quang, kiếm trận, tan biến hạt, thủy mực, bùa chú, đường hầm, vết nứt không gian, cổng, hoa sen, chữ mực, quả cầu…; xuất `.mov` nền trong suốt cho CapCut, nền đen ghép Screen hoặc trộn thẳng lên cảnh | "Thêm kiếm khí màu xanh ngọc và hiệu ứng tan biến hạt cho ảnh này" |
| `after-effects-vfx` | Kỹ xảo kiểu After Effects (`aekit.py`): lửa, logo cát chảy, biến hình; kèm công thức làm tay trong After Effects và cách xuất ProRes 4444 cho CapCut | "Cho logo này tụ lại từ cát vàng, nền trong suốt để ghép CapCut" |
| `tutorial-video-layout` | Dựng video hướng dẫn thao tác dọc 9:16 bố cục 2 tầng / 3 tầng (`tutkit.py`): tầng trên xem trước kết quả, dải đen phụ đề chữ trắng từ SRT, tầng giữa quay màn hình kèm mũi tên chỉ thao tác, tầng dưới banner thương hiệu + CTA | "Ghép clip kết quả và quay màn hình CapCut thành video hướng dẫn 3 tầng có phụ đề" |
| `icomfy-video-style` | Dựng video dọc theo phong cách reel iComfy: 3 kiểu (khuyến mãi, trải nghiệm, kiến thức), màu, font, chữ động, bố cục thẻ | "Dựng clip này giống page iComfy" |
| `interview-meme-style` | Video phỏng vấn hài kiểu "REJECTED" (trend hỏi xong trả lời xong có nhạc): khung bo góc nền đen, câu hỏi vàng từ khoá đỏ, zoom vào người trả lời, chữ bật nghiêng, dấu REJECTED + nhạc + chữ chạy địa chỉ quán | "Dựng 5 clip phỏng vấn này theo trend REJECTED, chữ chạy là địa chỉ 4 cơ sở" |
| `hibi-cake-style` | Dựng video dọc theo phong cách reel tiệm bánh Hibi's Cake: cắt 1,6 giây, chữ từ khoá kiểu scrapbook, nhãn giấy tên bánh, chuyển cảnh xé giấy và ba sọc | "Dựng clip bánh khúc cây này giống reel Hibi" |
| `beat-sync-editing` | Dựng cả video theo nhịp nhạc từ spec (`beatkit.py`): dò BPM và chỗ nhạc bùng, slow rồi bắt beat, nhân vật tách nền trượt vào, dãy cột nhân vật, chia đôi so chi tiết, ngả một màu có ô âm bản, ba dải phim, lưới bốn ảnh, tua ngược, mỗi phách một hình | "Dựng 12 clip này bắt beat theo bài nhạc, đoạn đầu slow rồi giật" |
| `photo-memory-video` | Video kỷ niệm từ ảnh tĩnh (`memkit.py`): bức tường ảnh, vòng xoay theo phách, lưới 9 ô, dải phim kèm lời bài hát, thẻ ảnh xếp hàng, đường hầm ảnh, thẻ bài đăng có người trồi khỏi lưới ảnh, khe nghiêng mở màn | "Ghép 20 ảnh kỷ yếu thành video tường ảnh thu nhỏ dần" |
| `photo-puppet-animation` | Ảnh tĩnh cử động, lặp liền mạch (`puppetkit.py`): tóc, tay áo, váy đung đưa, nhịp thở, máy quay trôi, cánh hoa/ bụi/ tuyết bay | "Làm tranh nhân vật này tóc bay, váy bay, lặp mãi" |
| `shape-motion-graphics` | Đồ hoạ chuyển động từ hình cơ bản (`shapekit.py`): chấm tròn, đường điện tâm đồ, bóng nảy, bình đầy phần trăm, chữ/ logo rơi, cột số liệu; `.mov` nền trong suốt hoặc MP4 | "Làm đường nhịp tim phát sáng nền trong suốt" |
| `subject-text-video` | Chữ và ánh sáng đi cùng người, vật trong clip (`subjectkit.py`): chữ lớn sau lưng, vòng chữ 3D xoay quanh, nét vẽ phát sáng rồi màu loang vào, thẻ kính mờ có logo và số liệu | "Cho chữ xoay quanh ly nước", "Mở cảnh bằng nét vẽ phát sáng" |
| `mask-transition` | Chuyển cảnh mặt nạ theo nhạc (`maskkit.py`): vật chính cảnh sau bay vào, khe gương xoay, màn hình chia mảnh, viền trắng quét, bốn góc bật, vệt mực, đồng hồ quả lắc, chớp mắt, bóng người cháy, quét chấm sáng, rèm sọc, vòng tròn nở, mảnh ghép, lật trang album | "Nối 6 clip bằng chuyển cảnh mặt nạ" |
| `lyrics-video` | Video lời bài hát từ ảnh/ clip và tệp .srt/ .lrc (`lyrickit.py`): đĩa than, thẻ trình phát nhạc, lời nghiêng 3D sau lưng nhân vật, đĩa CD mở màn, một từ lặp xếp chồng trên nền ca rô, karaoke | "Làm video lyrics bài này" |
| `audio-reactive-video` | Hình chạy theo âm thanh thật (`soundkit.py`): ảnh đen trắng loang màu theo phách, đốm màu, dây đàn rung, vật cháy sáng, vòng phổ quanh logo | "Cho ảnh nháy theo nhạc" |
| `kinetic-text-video` | Chữ động mở màn (`textkit.py`): thanh quét, chữ treo dây, chữ đổ đầy sóng nước, chữ dội nhiều lớp màu, hoa văn mở màn | "Làm chữ tiêu đề động cho intro" |
| `vlog-intro` | Mở đầu vlog 2-4 giây (`vlogkit.py`): ảnh tách đôi như cửa mở, số năm phóng xuyên vào clip, giấy xé, viết tay lên kính sương | "Làm intro vlog Đà Lạt" |
| `split-screen-video` | Chia màn hình (`splitkit.py`): trước sau có thanh kéo, 2-6 ô trượt vào theo phách, ảnh nhân đôi chớp theo phách, khung nhỏ đổi chỗ | "So sánh trước sau bằng thanh kéo" |
| `hand-drawn-video` | Nét vẽ và chữ viết tay trên clip, ảnh (`penkit.py`): khoanh tròn, mũi tên, ghi chú viết tay tiếng Việt, chữ ký do vệt sáng viết ra | "Khoanh tròn sản phẩm và ghi chú" |
| `photo-conveyor-video` | Băng ảnh và clip trôi (`beltkit.py`): băng cong kín khung, dải phim kèm lời nhạc và đĩa than, hành lang ảnh 3D, màn hình phối cảnh, tường ảnh cong soi bóng nước, vòng người quanh mặt đồng hồ | "Làm video ảnh kỷ niệm chạy băng" |
| `motion-tracking-video` | Bám chuyển động (`trackkit.py`): hình vẽ hiện dần trên trang sổ, thay màn hình, chữ neon đứng trong cảnh, khoanh lô đất có radar, che biển số | "Ghép hình vào màn hình điện thoại đang quay" |
| `freeze-frame-video` | Dừng hình (`freezekit.py`): cắt người thành nhãn dán, giới thiệu nhân vật, ảnh viền trắng ghép tường, phân thân, tàn ảnh | "Dừng hình giới thiệu từng người" |
| `character-intro-video` | Giới thiệu nhân vật, thành viên, đội nhóm (`introkit.py`), bảy kiểu: đứng hình nền đỏ, bóng đen trước trăng đỏ, sân khấu rọi đèn, chữ khổng lồ sau lưng, dải chéo vàng kim, bóng hai người chia đôi đen trắng, tay xé giấy hiện nhân vật | "Giới thiệu 4 thành viên đội mình" |
| `countdown-video` | Đếm ngược bằng đồng hồ lật (`countkit.py`): giao thừa có pháo hoa và số năm, giờ mở bán, khai trương, đếm lùi 10, 9, 8, máy bay kéo số năm cũ đi thả số mới | "Làm video đếm ngược giao thừa" |
| `logo-intro-video` | Mở màn logo, tên kênh (`logokit.py`), mười kiểu: vòng cánh quạt gập thành nhãn, logo lắc kéo vệt chữ, vệt cam quét, khiên logo, khung đồng hồ cát, chấm sáng dội chữ, viên thuốc hoá chữ, bóng nảy, bản vẽ kỹ thuật, vầng trăng | "Làm intro cho logo này" |
| `product-ad-video` | Quảng cáo sản phẩm 16,5 giây từ ảnh tách nền và vài câu chữ (`adkit.py`): câu hỏi gợi nhu cầu, tiêu đề rơi từng chữ, sản phẩm bật lên cùng cú té, tường thẻ kêu gọi; TVC Tết 25-30 giây (`tetkit.py`) | "Làm quảng cáo cho chai nước ép này" |
| `fashion-promo-video` | Giới thiệu thời trang, lookbook, người mẫu kiểu poster đỏ đen, cắt nhanh 9,8 giây (`lookkit.py`) | "Làm video lookbook từ 5 ảnh này" |
| `app-promo-video` | Giới thiệu ứng dụng, website, cửa hàng 14 giây (`appkit.py`): hạt tụ thành logo, trang chọn món có giá nhảy số, danh sách ưu đãi, màn kết có địa chỉ | "Làm video giới thiệu app đặt món" |
| `artist-promo-video` | Giới thiệu ca sĩ, nghệ sĩ, KOL 46 hoặc 35 giây (`starkit.py`): logo trên mặt nước, tên phát sáng, vòng đĩa, thẻ số liệu, lịch diễn, thẻ ảnh treo dây | "Làm video profile ca sĩ" |
| `course-promo-video` | Quảng bá khoá học, workshop, sự kiện 30 giây kiểu neon (`coursekit.py`): tên khoá, từng buổi kèm ảnh giảng viên, màn đăng ký | "Làm video tuyển sinh khoá dựng phim" |
| `birthday-video` | Thiệp sinh nhật động khung dọc 60 giây, 17 cảnh (`bdaykit.py`): tên người nhận, ảnh, hình dán, lời chúc mỗi cảnh một kiểu chữ | "Làm video chúc mừng sinh nhật Minh Anh" |
| `event-promo-video` | Quảng bá giải đấu, sự kiện, đêm nhạc (`eventkit.py`): khối neon đẩy ngang chữ nghiêng to, poster nhiều lớp có tia lửa | "Làm video giới thiệu giải bóng đá công ty" |

Ghi chú: `motion-design` bổ sung cho skill `motion-web-design` sẵn có (website animation GSAP/Three.js) — không trùng.

## Cài thủ công (không dùng plugin)

**Claude Code trên Windows:** tải repo về rồi chạy trong thư mục repo:

```powershell
powershell -ExecutionPolicy Bypass -File .\install.ps1
```

Lệnh này chép các thư mục trong `skills/` vào `%USERPROFILE%\.claude\skills\`. Mở phiên mới để nạp.

**Claude Code trên macOS/ Linux:**

```bash
mkdir -p ~/.claude/skills && cp -R skills/* ~/.claude/skills/
```

Các script ghi lệnh dạng `py …` (Windows); trên macOS/ Linux dùng `python3 …`. Script cần trình duyệt sẽ thử lần lượt Edge → Chrome → Chromium của Playwright (`python3 -m playwright install chromium`); muốn chỉ định thì đặt `DESIGN_BROWSER=<đường dẫn trình duyệt>`.

**claude.ai / app Claude:** chạy `py package.py` để tạo `dist/<tên-skill>.zip`, rồi vào Settings → Capabilities → Skills → Upload skill.

## Cập nhật

Sửa file trong `skills/<tên>/`, rồi chạy lại `package.ps1` (hoặc `py package.py`). Người cài bằng plugin: `/plugin marketplace update design-skill`.

## Cấu trúc

```
skills/<tên>/SKILL.md        chỉ dẫn chính (Claude đọc khi skill được kích hoạt)
skills/<tên>/references/     kiến thức chi tiết, đọc khi cần
skills/<tên>/assets/         template HTML/CSS khởi đầu
skills/social-visual-design/scripts/render.py   HTML → PNG đúng kích thước (cần: pip install playwright; playwright install chromium)
skills/print-production/scripts/render_print.py HTML khổ mm → PDF vector + PNG 300 dpi đúng pixel + đo vùng an toàn
skills/art-direction-fine-art/scripts/genart.py  tranh generative SVG (flow, truchet, ridges, pack, phyllo), hài hoà màu, lưới bố cục; assets/art-poster-template.html poster A3
skills/typography-lettering/scripts/typetool.py  vncheck (186 ký tự có dấu), specimen, pair, scale; assets/lettering-grid.svg lưới lettering
skills/presentation-deck-design/scripts/deck.py  build/lint/export deck từ outline JSON; assets/deck-template.html, outline.example.json, fonts/
skills/ui-app-design/scripts/uikit.py  palette (token sáng/tối), proto (prototype bấm được + PNG), audit (kiểm HTML); assets/spec.example.json, proto-template.html
skills/editorial-layout/scripts/layout.py  grid, copyfit, signature, spine, check, build (markdown -> PDF nhiều trang); assets/sample/, fonts/ (Lora, Playfair, Be Vietnam Pro)
skills/data-infographic/scripts/infog.py  chart (SVG 7 loại), compose (infographic HTML -> PNG), check (lint số liệu), themes; assets/infographic.example.json
skills/3d-design/scripts/d3.py  render (cảnh sản phẩm qua Blender), texture (nhãn HTML -> PNG), iso (SVG isometric), inspect (glTF/OBJ/STL); blender_scene.py
skills/photo-art-direction/scripts/photo.py  callsheet (call sheet + shot list -> PDF/CSV), diagram (sơ đồ đèn SVG), check (kiểm ảnh giao), strip (gỡ metadata giữ ICC), contact (contact sheet có khung cắt)
skills/signage-environmental/scripts/sign.py  size (cỡ chữ theo khoảng cách/ tốc độ), check (lint hệ biển), build (hồ sơ biển HTML/PDF A3 + CSV)
skills/fashion-textile/scripts/textile.py      repeat (khối lặp họa tiết SVG mm + phối màu), techpack (tech pack PDF + CSV, lint), fabric (g/m², định mức vải)
skills/accessibility-localization/scripts/a11y.py  contrast (tương phản, ma trận bảng màu), cvd (mô phỏng mù màu), strings (lint chuỗi đa ngôn ngữ + đo tràn), pseudo, text (nội dung dễ hiểu)
skills/email-design/scripts/mailkit.py         build (email HTML + bản chữ thuần + ảnh xem thử máy tính/ điện thoại/ tối/ tắt ảnh), check (lint email)
skills/map-design/scripts/mapkit.py            render (bản đồ SVG/PNG/PDF từ GeoJSON), classify (phân lớp số liệu), check (lint bản đồ)
skills/display-ads/scripts/adkit.py            build (bộ banner HTML5 + zip + ảnh dự phòng + ảnh tĩnh từ một spec), check (lint thông số quảng cáo)
skills/business-documents/scripts/dockit.py     build (tài liệu A4 HTML + PDF từ spec: tự cộng tiền, thuế, số tiền bằng chữ, ước lượng ngắt trang), check (lint), words (đọc số thành chữ)
skills/fnb-menu-design/scripts/menukit.py      build (thực đơn in PDF + trang điện thoại + bảng màn hình từ một spec), check (lint thực đơn), engineer (phân tích lãi theo món)
skills/ux-research/scripts/uxr.py              questions (soát câu hỏi), sus, tasks (tỉ lệ hoàn thành + khoảng tin cậy), sample (cỡ mẫu), affinity, journey, persona (dựng HTML/PNG)
skills/illustration-design/scripts/illu.py  họa tiết liền mạch, kiểm SVG, viền sticker, xuất PNG; assets/scene-template.svg cảnh mẫu có lớp + biến màu
skills/character-design/scripts/charkit.py  check (màu, tỉ lệ, độ đọc ở cỡ nhỏ), sheet (hồ sơ nhân vật SVG/PNG: bảng xoay, biểu cảm, dáng, bóng đen, bảng màu), parts (SVG tách lớp + pivots.json), render3d (mascot 3D qua Blender: 4 góc, dáng, xoay 360°, GLB có rig, STL); blender_character.py
skills/pixel-art-design/scripts/pixelart.py  .pxl (mỗi ký tự = 1 pixel) -> PNG đúng pixel, sprite sheet + JSON, GIF, check, palette mở
skills/brand-identity/scripts/brand_kit.py  brand.json -> tokens.css + contrast.txt + brand-guideline.html
skills/brand-identity/assets/business-card-template.html  danh thiếp 90x54 in được
skills/packaging-design/scripts/gen_dieline.py  sinh khuôn bế SVG (hộp gài, bao lồng, nhãn chai) + khung nghệ thuật theo mm
skills/icon-system/scripts/iconkit.py          grid (khung vẽ keyline), lint (từng tệp SVG + đo cả bộ bằng trình duyệt), build (SVG sạch, sprite, manifest, CSS, trang xem thử, PNG)
skills/design-handoff/scripts/handoff.py       inspect (đo trang HTML: thông số, ảnh đánh số, kiểm kê token, cảnh báo), assets (soát tài sản xuất), doc (lint + dựng tài liệu bàn giao)
skills/design-system/scripts/dskit.py          ramp (thang màu OKLCH), scale (thang chữ), lint (token: tham chiếu, đặt tên, trùng, tương phản sáng/ tối), build (CSS/ SCSS/ JSON/ JS + trang tài liệu), audit (giá trị viết cứng, tỉ lệ dùng token)
skills/ux-writing/scripts/uxcopy.py            lint (soát chuỗi theo loại + nhất quán cả bộ), deck (bảng chữ HTML/ CSV/ JSON), diff (so hai phiên bản chữ)
skills/book-cover-design/scripts/bookcover.py  spec (gáy, khổ trải bìa, khuôn SVG), check (soát thông số và nội dung), build (PDF trải bìa, ảnh bìa 1, ảnh thu nhỏ, mã vạch EAN-13, đo tràn chữ)
skills/calendar-stationery/scripts/calkit.py   lunar (đổi dương - âm), data (Tết, tháng nhuận, ngày lễ, JSON cả năm), check, build (lịch treo tường/ để bàn/ poster ra PDF), paper (trang ruột sổ SVG)
skills/exhibition-booth/scripts/boothkit.py    check (soát mặt bằng và đồ hoạ vách), build (mặt bằng, mặt đứng, phối cảnh trục đo SVG + bảng thông số in), ppi (độ phân giải theo khoảng cách xem)
skills/game-ui-design/scripts/gameui.py    check/ build (soát HUD trên nhiều thiết bị mẫu, vẽ khung SVG + bảng kích thước), flow (soát luồng màn hình, sơ đồ SVG/ Mermaid), size (px -> mm, góc nhìn), devices
skills/cv-portfolio/scripts/cvkit.py    check (soát CV), build (HTML + PDF A4 + ảnh + bản chữ thuần, 2 mẫu), match (đối chiếu từ khoá tin tuyển dụng), case (soát bài case study)
skills/subtitle-captioning/scripts/subkit.py    lint (soát phụ đề), fix (chuẩn hoá, ngắt dòng, tách/ giãn cue), stats, convert (SRT/ VTT/ ASS/ TXT), retime (offset, fps, 2 mốc), draft (nháp từ kịch bản), burn (đốt phụ đề bằng ffmpeg, 4 kiểu chữ)
skills/service-design/scripts/servicekit.py    check/ build (soát và vẽ bản đồ hành trình + service blueprint SVG từ một tệp JSON, xuất steps.csv và danh sách điểm đau xếp ưu tiên)
skills/video-editing/scripts/videdit.py    probe, silence (cắt khoảng lặng), paper (dựng trên giấy từ SRT), assemble + edl (dựng danh sách cắt, CMX3600), scenes (nhịp dựng, so với thể loại/ mood), mood (công thức 8 mood), init (thư mục dự án + brief), loudness (đo/ chuẩn hoá LUFS), export (8 preset, crop/ pad/ blur), check (soát tệp giao)
skills/capcut-draft/scripts/capkit.py    list, check (soát spec), preview (ảnh xem thử), build (ghi dự án CapCut mới), verify (kiểm tệp thiếu, đoạn chồng), pack (nén dự án gửi khách); assets/spec.example.json
skills/video-effects/scripts/fxkit.py    39 hiệu ứng (ảnh/ clip -> MP4), --sheet xem nhanh, batch chạy hàng loạt và nối clip, tự dò phách; list để xem danh sách
skills/icomfy-video-style/scripts/comfykit.py    check, sheet, build (MP4 có tiếng từ spec), capcut (lớp chữ trong suốt + spec cho capkit); assets/brand.json, cần video-effects
skills/interview-meme-style/scripts/rejectkit.py    check, sheet (ảnh soát từng vòng), build (MP4 có tiếng và nhạc từ spec), capcut (clip từng vòng + spec cho capkit, chữ sửa được), words (mốc từng từ, cần faster-whisper)
skills/capcut-draft/scripts/layerkit.py    thư viện để các bộ dựng khác xuất lớp chuyển động (.mov nền trong suốt, ảnh) + spec cho capkit; không chạy trực tiếp
skills/vfx-compositing/scripts/vfxkit.py    list, 14 kỹ xảo (nền đen, .mov nền trong suốt hoặc trộn lên cảnh)
skills/after-effects-vfx/scripts/aekit.py    list, fire, sand, morph (tan biến dùng vfxkit.py dissolve)
skills/tutorial-video-layout/scripts/tutkit.py    check, sheet, build (video hướng dẫn 2-3 tầng từ spec)
skills/beat-sync-editing/scripts/beatkit.py    nhip (BPM, phách, chỗ bùng), ke-hoach (bảng cắt), tach (tách nền nháp), dung (MP4 hoặc dự án CapCut)
skills/photo-memory-video/scripts/memkit.py    wall, spin, grid, reel, stack, tunnel, post (MP4 hoặc từng lớp cho CapCut)
skills/photo-puppet-animation/scripts/puppetkit.py    ve (vẽ vùng để soát), tach (cắt phần, đắp nền), dung (MP4 hoặc lớp cho CapCut)
skills/shape-motion-graphics/scripts/shapekit.py    list, dots, ecg, bounce, fill, drop, bars (.mov trong suốt hoặc MP4)
skills/subject-text-video/scripts/subjectkit.py    list, mask, behind, orbit, lines, glass, trace (MP4 hoặc lớp CapCut)
skills/mask-transition/scripts/maskkit.py    các kiểu chuyển cảnh mặt nạ theo phách (MP4 hoặc dự án CapCut)
skills/lyrics-video/scripts/lyrickit.py    video lời bài hát từ .srt/ .lrc (MP4 hoặc dự án CapCut)
skills/audio-reactive-video/scripts/soundkit.py    hình chạy theo âm thanh (MP4 hoặc lớp CapCut)
skills/kinetic-text-video/scripts/textkit.py    chữ động mở màn (.mov trong suốt hoặc MP4)
skills/vlog-intro/scripts/vlogkit.py    mở đầu vlog (MP4 hoặc dự án CapCut)
skills/split-screen-video/scripts/splitkit.py    chia màn hình (MP4 hoặc lớp CapCut)
skills/hand-drawn-video/scripts/penkit.py    nét vẽ, chữ viết tay, chữ ký vệt sáng (MP4 hoặc lớp CapCut)
skills/photo-conveyor-video/scripts/beltkit.py    belt, rise, hall, cinema, water, clock, bands, wall (MP4 hoặc lớp CapCut)
skills/motion-tracking-video/scripts/trackkit.py    list, grid, surface, neon, label, zone, cover (MP4 hoặc lớp CapCut)
skills/freeze-frame-video/scripts/freezekit.py    list, intro, snap, clones, trail (MP4 hoặc lớp CapCut)
skills/character-intro-video/scripts/introkit.py    freeze, moon, stage, giant, gold, split, tear (MP4 hoặc dự án CapCut)
skills/countdown-video/scripts/countkit.py    đồng hồ lật đếm ngược, pháo hoa, máy bay đổi số năm (MP4 hoặc dự án CapCut)
skills/logo-intro-video/scripts/logokit.py    spin, flip, swoop, badge, hourglass, comet, capsule, bounce, blueprint, moon (.mov trong suốt, MP4 hoặc dự án CapCut)
skills/product-ad-video/scripts/adkit.py    quảng cáo sản phẩm (MP4 hoặc dự án CapCut)
skills/product-ad-video/scripts/tetkit.py    TVC Tết (MP4 hoặc dự án CapCut)
skills/fashion-promo-video/scripts/lookkit.py    giới thiệu thời trang (MP4 hoặc dự án CapCut)
skills/app-promo-video/scripts/appkit.py    giới thiệu ứng dụng, cửa hàng (MP4 hoặc dự án CapCut)
skills/artist-promo-video/scripts/starkit.py    giới thiệu nghệ sĩ (MP4 hoặc dự án CapCut)
skills/course-promo-video/scripts/coursekit.py    quảng bá khoá học, sự kiện (MP4 hoặc dự án CapCut)
skills/birthday-video/scripts/bdaykit.py    thiệp sinh nhật 60 giây (MP4 hoặc dự án CapCut)
skills/event-promo-video/scripts/eventkit.py    blocks, poster (MP4 hoặc dự án CapCut)
skills/apparel-merch/scripts/merchkit.py    check/ build (soát đơn in/ thêu áo - quần - túi, vẽ phiếu kỹ thuật SVG mặt trước - sau + spec.csv; quần: jogger/ shorts/ leggings), run (chia số lượng theo tỉ lệ size), dpi (độ phân giải ở cỡ in thật)
skills/color-grading/scripts/gradekit.py    analyze (phơi sáng, cân trắng, bão hoà, màu da, bảng so khớp cảnh), scopes (waveform + vectorscope), lut (LUT .cube từ JSON hoặc 8 look), match (khớp theo ảnh mẫu), apply (áp LUT, ảnh so sánh trước - sau)
skills/audio-podcast-editing/scripts/audiokit.py    analyze (LUFS, đỉnh thật, nền ồn, vỡ tiếng, lệch kênh), clean (làm sạch giọng 3 mức), tighten (rút khoảng lặng), mix (nhạc nền có ducking, mở/ kết), export (5 preset, thẻ ID3 + ảnh bìa), check (soát tệp giao)
skills/photo-culling-workflow/scripts/cullkit.py    scan (độ nét, phơi sáng, nhóm ảnh gần trùng, CSV + bảng chọn HTML), pick (chép ảnh chọn kèm RAW/ XMP), rename (đổi tên có xem trước và hoàn tác), export (6 preset, crop/ pad, watermark, bỏ GPS), meta (thống kê EXIF)
skills/copy-editing-vi/scripts/copykit.py    check (lỗi cơ học, chính tả hay sai, nhất quán, bảng thuật ngữ), fix (sửa phần an toàn, thống nhất dấu thanh/ nháy/ ba chấm), diff (HTML đánh dấu thêm - bớt), stylesheet (bảng quy ước từ bản thảo), stats
skills/sticker-emoji-pack/scripts/stickerkit.py    specs (thông số nền tảng), plan (soát kế hoạch bộ), check (soát PNG/ WebP), preview (xem thử 3 nền, 4 cỡ), export (đổi cỡ - thêm lề - PNG/ WebP), layout (xếp tờ sticker in + khuôn cắt SVG)
skills/photo-retouching/scripts/retouchkit.py    analyze (phơi sáng, ám màu, da, nét, nhiễu, độ đều cả bộ), fix (sửa cơ bản hàng loạt, lưu công thức, đồng bộ từ ảnh chuẩn), freqsep (tách tần số), compare, check (bắt chỉnh quá tay)
skills/proofreading-pre-press/scripts/proofkit.py    extract (rút chữ theo trang, cần pdftotext), check (lỗi chữ, dàn trang, đánh số -> danh sách theo trang + CSV), compare (câu rơi/ lặp/ đổi chữ, số liệu lệch), sheet (phiếu soát bông có ô ký duyệt)
skills/short-form-video/scripts/shortkit.py    plan (soát kịch bản JSON), safezone (khung vùng an toàn + kiểm hộp chữ), pace (nhịp cắt, 3 giây đầu, thông số), reframe (ngang -> dọc có lia theo mốc/ nền mờ), sheet (bảng khung hình hook + toàn bộ)
skills/sound-design/scripts/soundkit.py    beats (BPM, phách, ô nhịp -> JSON/ nhãn Audacity/ EDL), fit (cắt/ kéo nhạc vừa thời lượng), sfx (9 hiệu ứng tổng hợp), cue (trộn theo bảng cue, hạ nhạc khi có lời, đo LUFS, xuất stem)
skills/certificate-voucher-design/scripts/certkit.py    check (soát mẫu + danh sách), build (PDF mỗi người một trang, tên tự co, tách PDF riêng), names (chuẩn hoá họ tên), serial (số liên tiếp/ mã ngẫu nhiên)
skills/packaging-design/assets/label-template.html  tem nhãn 2 mặt có khối thông tin pháp lý
skills/event-invitation-design/assets/invite-template.html  thiệp 2 mặt + bản điện thoại, sửa khối EVENT là xong
tools/scene-runtime.js       khung chung cho mọi thiết kế ảnh/motion (định dạng, theme, seek, safe zone)
tools/design.py              một lệnh: info / export / check
tools/lint_skills.py         soát cấu trúc bộ skill (frontmatter, đường dẫn references/scripts, khớp số phiên bản)
tools/smoke_test.py          chạy thử mọi script (biên dịch + --help; chỉ cần numpy + Pillow)
.github/workflows/ci.yml     CI: lint + smoke trên Ubuntu và Windows, dựng thật bằng Chromium
examples/<dự án>/            thiết kế mẫu; export/ và _check/ là kết quả sinh ra (không đưa vào git)
output/                      thư mục làm việc riêng của bạn (bị bỏ qua, không lên repo)
```

## Engine xuất và kiểm tra (tools/)

Cần một lần: `py -m pip install playwright` và `winget install Gyan.FFmpeg` (dùng Microsoft Edge có sẵn, không tải Chromium).

```powershell
py tools\design.py info   examples\tet-2027      # định dạng, theme, thời lượng
py tools\design.py check  examples\tet-2027      # chấm lỗi + ảnh review → examples\tet-2027\_check\
py tools\design.py review examples\tet-2027      # check + số liệu cho hội đồng 5 vai → _check\review.md
py tools\design.py export examples\tet-2027      # JPG + PNG + MP4 cho mọi định dạng × theme → export\
```

Tùy chọn: `--format story,post`, `--theme kem`, `--still` (chỉ ảnh), `--gif`, `--fast`, `--audio nhac.mp3`,
`--set from="Gia đình Minh Anh" --tag minh-anh` (cá nhân hoá; tham số khai trong `Scene({ params })`).
Trang cũ (chỉ có `window.seek/fps/duration`) vẫn xuất được: thêm `--size 1080x1920`.

Một thiết kế mới: tạo `output/<tên>/index.html`, nạp `../../tools/scene-runtime.js`, gọi `Scene({...})` — xem mẫu `examples/tet-2027/index.html`.
Xem thử trong trình duyệt: mở file, thêm `?format=post&theme=kem&debug` (Space dừng, ← → tua).

`check` đo được tầng **Đúng** (contrast, safe zone, chữ tràn, font dự phòng cho chữ có dấu, cỡ chữ tối thiểu, số font/bo góc/bóng). Tầng **Rõ** và **Hay** xem bằng mắt trên ảnh review: gốc · làm mờ · xám · cỡ feed 300px · 8 khoảnh khắc video.

**Video nhiều cảnh**: thêm `--scenes` vào `check`/ `review` để soát tương phản và cỡ chữ mỗi 0,5 giây thay vì chỉ ở khung poster. Lỗi được ghi kèm giây; khối chữ hai màu (từ được tô nền) chỉ báo góp ý để xem bằng mắt.

## Kiểm tra trước khi phát hành

```bash
python tools/lint_skills.py    # 0 lỗi ❌
python tools/smoke_test.py     # 0 script hỏng
```

CI (`.github/workflows/ci.yml`) chạy hai lệnh trên ở mỗi lần push, trên Ubuntu và Windows, rồi dựng thử mẫu `tet-2027`, PDF in lì xì và tranh generative bằng Chromium.

## Review hội đồng 5 vai

`review` chạy `check` rồi đo thêm cho từng vai (Art Director, Typographer, Màu sắc & văn hoá, Motion, Social): thời điểm tiêu đề đọc được, đoạn đứng im dài nhất, màu nền trung bình, cỡ tiêu đề ở feed, có cá nhân hoá không. Kết quả là phiếu `_check/review.md` để chấm /10 từng vai. Quy trình, thang điểm, điều kiện giao: `skills/design-foundations/references/review-panel.md`.

## Cần kiểm lại

- Một số kích thước nền tảng ghi `(?)` trong `social-visual-design/references/sizes.md` (Zalo OA, Shopee, LinkedIn company cover, FB event cover).
- Thông số chi tiết từng tool AI video thay đổi nhanh — xem lại trang chính thức của tool.
