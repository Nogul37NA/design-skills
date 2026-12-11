# Lettering và logotype

**Typography** là chọn và xếp chữ có sẵn; **lettering** là vẽ chữ riêng cho từng từ/ cụm; **logotype** là chữ làm thương hiệu. Skill này dựng bằng SVG; nét tay tinh xảo (thư pháp, brush) cần nghệ nhân.

## Giải phẫu chữ
Đường chuẩn (xem `assets/lettering-grid.svg`):
- **Baseline**: đường đáy chữ.
- **x-height**: chiều cao chữ thường (a, c, e, o...).
- **Cap height**: chiều cao chữ hoa.
- **Ascender**: nét lên của b, d, h, k, l.
- **Descender**: nét xuống của g, p, q, y.
- **Vùng dấu trên**: giữa x-height và cap/ascender; dấu mũ/ móc/ thanh trên chữ thường nằm ở đây.
- **Vùng dấu nặng**: ngay dưới baseline.
Thành phần khác: **bowl** (bụng chữ), **counter** (lòng chữ), **stem** (thân), **serif** (chân), **terminal** (đầu nét), **apex**, **shoulder**, **spine**.
Tỉ lệ: x-height lớn = dễ đọc cỡ nhỏ, hiện đại; x-height nhỏ = cổ điển, thanh lịch.

## Quy trình thiết kế logotype
1. **Từ khoá** (từ `brand-identity/references/strategy.md`): cá tính 3 từ -> đặc điểm chữ (mềm/ cứng, rộng/ hẹp, đều/ biến thiên nét).
2. **Chọn nền**: một font có sẵn đủ dấu để tuỳ biến (nhanh, giấy phép rõ) **hoặc** vẽ hoàn toàn từ đầu.
3. **Gõ tên** ở cỡ lớn (>= 200 px) trong 4-6 font ứng viên (`typetool.py specimen`/ `pair`); chọn 2.
4. **Điều chỉnh** (bên dưới): kerning, nối chữ, một chi tiết đặc trưng.
5. **Dựng SVG**: chuyển thành đường dẫn, dọn điểm neo, đối xứng chi tiết; một chi tiết duy nhất lặp lại (một nét cong, một dấu cách điệu).
6. **Thử khắc nghiệt**: 16 px, 20 mm in, một màu, nghịch màu, nền ảnh; xem `brand-identity/references/logo.md`.
7. **Biến thể**: ngang/ dọc, chữ + biểu tượng, một màu.
8. **Giao**: SVG outline + PNG; ghi font gốc và giấy phép (nếu dựa trên font có sẵn).

## Điều chỉnh từ font có sẵn (cách nhanh, hiệu quả)
Từ một font tốt, tạo khác biệt bằng 3-5 thay đổi chủ ý, không đổi hết:
- **Kerning thủ công** từng cặp.
- **Tuỳ biến một chữ** (chữ cái đầu, chữ có dấu, chữ "a" hay "t") bằng cách cắt/ nối/ bo.
- **Nối chữ (ligature)** hai chữ liền nhau (tr, th, ng) bằng một nét chung.
- **Đổi dấu thanh**: vẽ lại dấu (tròn, giọt, lá) theo cá tính, cùng độ dày với nét chữ.
- **Cân bằng quang học**: chỉnh độ đậm dày/ mỏng từng chữ cho đều mắt.
- **Cắt/ khoét**: bỏ một phần nét (đuôi chữ, lòng chữ) để tạo hình.
Giữ **một ý** duy nhất; nhiều tuỳ biến làm chữ lộn xộn.

## Kerning thủ công (quy trình)
1. Đặt chữ ở cỡ lớn, bôi đen, hạ độ mờ hoặc tô mờ để thấy **khoảng trắng** giữa các chữ, không phải đường nét.
2. Mục tiêu: **diện tích khoảng trắng giữa các cặp bằng nhau** (tròn-tròn gần hơn thẳng-thẳng; chéo-chéo chồng lên).
3. Kiểm từ xa (nheo mắt) để thấy chỗ hở/ đặc.
4. Xử lý theo loại cặp: **thẳng-thẳng** (ll) rộng nhất; **thẳng-tròn** (lo) hơi hẹp; **tròn-tròn** (oo) hẹp hơn; **chéo** (AV, Vi, Ty) chồng sát; **chữ có dấu**: dấu của chữ trước không chạm chữ sau.
5. Kiểm lại ở cỡ nhỏ: cặp quá sát hoặc quá lỏng bộc lộ.
6. Chữ in hoa giãn: cộng tracking đều rồi kerning lại cặp chéo.
Lưu ý với font có dấu chồng: kerning bỏ qua dấu nên kiểm riêng cặp chữ hoa có dấu.

## Cân bằng quang học
- Chữ tròn (O, C, S) phải **nhô nhẹ** (0.01-0.02 em) qua baseline và cap height để trông ngang hàng chữ thẳng.
- Nét ngang mỏng hơn nét dọc (trong font có tương phản) để trông đều.
- Nét giao nhau (x, k, M) mỏng ở điểm giao để tránh "tối" chỗ nối.
- Chữ nghiêng/ chữ ghép: kiểm góc nghiêng đồng nhất.
- Đặt chữ có đuôi/ chân khác nhau cạnh nhau: bù khoảng trắng.

## Thiết kế dấu tiếng Việt trong lettering
- **Cùng ngôn ngữ nét với chữ**: dấu cùng độ dày, cùng đầu nét (tròn/ vuông), cùng độ cong.
- **Vị trí**: dấu mũ ở giữa trên chữ; dấu thanh đặt bên cạnh mũ (xếp ngang hoặc xếp dọc) nhưng không chạm; dấu nặng dưới baseline cách 0.1-0.15 em.
- **Chiều cao dấu**: không cao quá ascender; hai dấu chồng cần khoảng thở rõ.
- **Chữ hoa**: dấu nằm cao hơn cap height; chừa chỗ dòng trên.
- **Biến thể dấu**: giọt, lá, chấm tròn; dùng nhất quán cả bộ.
- Kiểm với "Ắ Ặ Ế Ệ Ổ Ộ Ợ Ữ Ự" ngay từ đầu, không để cuối cùng.

## Dựng bằng SVG
- **Nét đơn (monoline)** cho lettering đơn giản: `stroke-width` đều, `stroke-linecap: round`, `stroke-linejoin: round`; dễ đồng nhất và dễ chỉnh. Ví dụ chữ "Lộc" trong `assets/lettering-grid.svg`.
- **Hình khối (filled)** cho chữ có tương phản nét: dựng từ path, đối xứng bằng `transform`; ít điểm neo.
- **Từ chữ có sẵn**: dùng font -> chuyển outline (Inkscape: Object to Path; fonttools: `ttx`/ `svgPathPen` do người dùng tự cài) rồi chỉnh tay; ghi lại font gốc và giấy phép (OFL cho phép sửa; thương mại cần kiểm).
- **Đường dẫn sạch**: điểm neo ở điểm cực (trên/ dưới/ trái/ phải), tay cầm ngang/ dọc; không điểm thừa.
- **Thử nhỏ** sớm (lưới 16 px) để biết chi tiết nào mất.
- **Hệ lưới**: lưới 8 hoặc 10 đơn vị; bán kính bo thống nhất; góc nghiêng dùng 1-2 giá trị.

## Chữ viết tay, thư pháp, brush
- **Chữ viết tay** (script): chỉ cho tên/ lời chào/ từ nhấn, cỡ >= 28 pt, không viết hoa toàn bộ, không dùng cho thông tin quan trọng; kiểm đủ dấu.
- **Thư pháp thật**: nét bút lông/ bút dạ từ nghệ nhân; scan/ vector hoá giữ nét tay; skill không giả tạo bằng code. Dùng font thư pháp có đủ dấu hoặc nhờ nghệ nhân; xem `art-direction-fine-art/references/generative-and-vietnamese-art.md`.
- **Brush lettering**: nét dày-mỏng theo hướng bút (xuống dày, lên mỏng); khi vector hoá, giữ cách đổi độ dày.
- **Chữ cổ/ chữ Nôm/ chữ Hán**: chỉ khi người dùng cung cấp nội dung đúng và kiểm nghĩa; không tự ghép.

## Chữ trang trí và expressive typography
- **Chữ làm hình**: chữ lớn, cắt, chồng, trộn tỉ lệ; một thông điệp, đọc được.
- **Chữ trên đường cong**: SVG `textPath`; giữ khoảng cách đều; tránh chữ nhỏ trên đường cong gắt.
- **Chữ 3D/ bóng/ viền**: dùng ít; kiểm tương phản; tránh hiệu ứng nặng.
- **Chữ trên ảnh**: scrim/ gradient, đủ tương phản (>= 4.5:1; chữ lớn >= 3:1).
- **Chữ động** (kinetic): xem `motion-design`.
- **Hình chữ cái đầu (drop cap)**: 3-4 dòng cao, chữ cái đầu to; kiểm dấu chồng không đè dòng trên.

## Phối chữ trong bố cục
- Tối đa 2 họ, 3 cỡ chính, 2-3 weight.
- Tương phản bằng **cỡ** (tỉ lệ >= 1.5), **độ đậm**, **họ** (serif/ sans), **viết hoa/ thường**, **màu**; đổi một lần một trục.
- Canh trục: trái chung, hoặc giữa chung; đừng trộn nhiều trục.
- Chia đoạn: khoảng cách giữa các nhóm > khoảng cách trong nhóm.
- Hệ thống: cỡ tiêu đề / thân / chú thích, tỉ lệ thang (1.25-1.333).
- Chữ dài: 45-75 ký tự/ dòng; tiêu đề ngắn.

## Kiểm cuối logotype/ lettering
1. Đọc đúng từ ở 16 px và từ xa 3 m?
2. Dấu tiếng Việt rõ, cùng ngôn ngữ nét, không chạm?
3. Kerning đều mắt (nheo mắt kiểm)?
4. Một ý tuỳ biến chính, không nhiều?
5. Một màu vẫn sống? nghịch màu?
6. Đã outline; đường dẫn sạch?
7. Giấy phép font gốc (nếu dựa trên font) cho phép dùng làm logo?
8. Khác biệt với logo/ chữ đã có (người dùng tự tra cứu nhãn hiệu)?
