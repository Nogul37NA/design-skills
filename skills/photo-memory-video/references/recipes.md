# Thông số và cách làm tay trong CapCut

Rút từ các bài dạy của kênh TikTok edit.v53, đối chiếu khung hình và lời giảng.

## Bức tường ảnh (`wall`)

Khoá: `--gap` giây giữa hai ảnh, `--life` giây một ảnh thu nhỏ tới hết, `--accent` màu quầng viền, `--subject`, `--subject-alpha` (0,7 để thấy ảnh phía sau), `--seed` đổi cách rải.

Làm tay: ảnh đầu đặt keyframe, kéo tới cuối rồi thu nhỏ tới khi biến mất. Thêm hiệu ứng viền trắng. Nhân bản thành nhiều lớp phủ, thay ảnh, xếp lệch giờ, dời chỗ. Xuất ra, nhập lại, thêm *Làm mờ chuyển động*: độ mờ 40, hoà trộn 20, số lần 4. Đặt nhân vật tách nền lên trên, nét viền phát sáng.

## Vòng xoay ký ức (`spin`)

Khoá: `--each` giây mỗi ảnh khi không có nhạc, `--angle` độ xoay ban đầu (15).

Làm tay: ảnh dài 0,3 giây. Keyframe cuối: thẳng, vừa khung. Keyframe đầu: xoay 15 độ, phóng kín màn. Giữa ảnh độ mờ 100, hai đầu độ mờ 0. Chép sang lớp phủ, lệch nửa ảnh để lớp này tan lúc lớp kia rõ nhất. Nhân bản rồi dùng *Thay thế*.

## Khe nghiêng mở màn (`--cover`)

Khoá: `--open` giây mở xong, `--tilt` độ nghiêng ban đầu (-30).

Làm tay: ảnh bìa ở lớp phủ, *Mặt nạ gương*, *Đảo ngược*. Đầu: khe đóng kín, xoay -30 độ. Giây 3: góc về 0, khe hé. Cuối: khe mở hết. Nhân đôi lớp, lớp dưới thay bằng nền đen, làm mờ viền 12-20 để mép khe có bề dày.

## Lưới 9 ô bậc thang (`grid`)

Khoá: `--step` khung hình giữa hai ảnh (15). Có `--music`/ `--bpm` thì theo phách.

Làm tay: nền đen, 5 clip lớp phủ, mỗi clip bắt đầu sau clip trước 15 khung hình, hiệu ứng *Lưới chín ô*, tiếng bánh răng. Script in ra các mốc đặt tiếng.

## Dải phim và lời (`reel`)

Khoá: `--lyrics` tệp .srt theo giờ của đoạn nhạc đang dùng, `--each` giây mỗi ảnh.

Lời là chữ CapCut thật khi xuất dự án. Mỗi câu dưới 35 ký tự để cột chữ bên trái không quá 4 dòng.

## Thẻ ảnh trượt vào xếp hàng (`stack`)

Đo theo clip 7660034929497033992 của kênh edit.v53, giây 0-5, khung ngang 16:9. Một nhịp là 0,47 giây (`--gap`; có `--music`/ `--bpm` thì theo phách).

- **Giấy xám:** trên sáng, dưới tối. Mỗi thẻ mới vào thì nền loé sáng rồi dịu xuống. Bụi và sợi xước đổi khoảng 12 lần mỗi giây.
- **Bốn thẻ:** tỉ lệ khoảng 9:20, cao 3/4 khung, không viền, cùng nghiêng 6,7 độ ngược chiều kim đồng hồ, cách nhau rõ. Bóng cứng màu xám lệch trái và xuống dưới. Thẻ trượt nửa chiều cao khung trong 0,36 giây, nhanh trước chậm sau, hiện dần trong 0,1 giây đầu. Thẻ 1, 3 từ trên xuống; thẻ 2, 4 từ dưới lên. Xếp từ phải sang trái, mỗi nhịp một thẻ.
- **Nghỉ một nhịp:** tắt thẻ, nền tối, sáng lên, tối đen, loé trắng.
- **Ảnh nửa khung (`--panels`):** tám ảnh, cách nhau 0,14 giây, lần lượt nửa trái rồi nửa phải, trượt vào từ mép, chỗ giáp nhau mờ rộng khoảng 1/5 khung. Ảnh cuối tràn ra cả khung.
- **Nhân vật trồi lên (`--pop`):** nhân vật tách nền vọt lên từ mép dưới trên giấy trắng, chậm dần trong một nhịp, rồi nền thật hiện ra đúng chỗ.
- **Phần còn lại:** cắt thẳng, mỗi nhịp một ảnh.

Tách nhân vật cần `rembg`. Không có thì đặt `<tên ảnh>-tach.png` (cùng cỡ ảnh gốc) cạnh ảnh, hoặc `--no-pop`. Ít ảnh thì script dùng lại ảnh cũ; đẹp nhất là từ 12 ảnh trở lên.

Làm tay trong CapCut: mỗi thẻ là một lớp có mặt nạ chữ nhật, keyframe vị trí. Ảnh nửa khung dùng mặt nạ tuyến tính dọc, tăng độ mờ mép. Nhân vật dùng *Xoá nền*.

## Thẻ bài đăng, người trồi khỏi lưới (`post`)

Đo theo clip 7570269634721615122 của kênh edit.v53 (giây 49-55). Khung mặc định 1080x1440 như clip gốc; khung dọc 9:16 giãn thêm phần bìa, khung ngang và vuông đặt thẻ giữa nền mờ.

**Ảnh.** Mỗi thẻ một thư mục:

| Tệp | Dùng cho | Không có thì |
|---|---|---|
| `chinh.jpg` | bốn ô bên phải, người trồi lên | lấy ảnh đầu theo tên |
| `chinh-tach.png` | người đã tách nền, cùng cỡ `chinh.jpg` | tự tách bằng `rembg` |
| `bia.jpg` | dải ảnh trên cùng, nên là cảnh trống | có từ 7 ảnh thì lấy ảnh cuối, ít hơn thì dùng ảnh chính |
| `dai-dien.jpg` | hai ảnh đại diện | ảnh ô giữa hàng cuối |
| 5 ảnh khác | năm ô nhỏ | ít hơn thì lặp lại |

Đưa ảnh rời cũng được: cứ 7 ảnh thành một thẻ, theo thứ tự chính, năm ô, bìa.

Khoá: `--who` tên, `--say` câu của từng thẻ (ghi nhiều lần, dưới 60 ký tự, có emoji), `--each` giây mỗi thẻ (từ 1,2), `--turn` `xen`/ `xoay`/ `cat`, `--paper` và `--ink` màu giấy, màu chữ, `--font` phông của tên, `--no-pop` giữ người trong lưới.

**Bố cục, tính theo bề ngang thẻ:** bìa cao 0,235; ảnh đại diện 0,164 bo góc nhẹ, một cái đè mép dưới bìa bên phải, một cái bên trái phía dưới; tên trắng cạnh ảnh đại diện phải, tên viền xanh cạnh ảnh đại diện trái; lưới bắt đầu ở 0,57, mỗi ô 0,221, khe 0,02. Ảnh chính phủ bốn ô, khe trắng đè lên ảnh nhưng **nằm sau người**. Đầu người cao hơn mép lưới 0,07-0,15; người vươn cao thì câu nói tự nhích lên gần tên.

**Chọn ảnh chính:** người to, chiếm gần hết bề ngang bốn ô, dáng nghiêng hoặc giơ tay, nền tối hoặc đậm màu. Người nhỏ đứng thẳng giữa khung thì cảm giác bật ra yếu đi nhiều. Năm ảnh ô nên cùng một nơi, cùng tông màu với ảnh chính; bìa là cảnh trống của nơi đó.

**Đổi thẻ:**

- *Khối xoay*, 0,52 giây: thẻ mới vào từ trái, khối lùi còn 80% ở giữa chừng, nền đen, chân có bóng phản chiếu. Góc theo giây: 0,03 là 9 độ; 0,10 là 27; 0,19 là 42; 0,29 là 57; 0,38 là 69; 0,45 là 79. Bóng sàn xám và rõ hình, sát chân có vạch tối.
- *Cắt chéo*, 0,87 giây: một vạch mảnh từ góc phải trên xuống góc trái dưới (0,05 giây), hai nửa bật ngang ra hai bên 0,26 bề ngang trong 0,05 giây kèm nhoè, trôi rất chậm tới 0,36 trong nửa giây, rồi văng hẳn. Mép cắt đổ bóng mờ xuống thẻ mới.
- Thẻ cuối mờ đen trong 0,45 giây.

Làm tay trong CapCut: ghép 9 ảnh vào lưới, đặt lên nền trắng, thêm nhãn dán lưới trắng 2x2. Đưa ảnh chính phủ bốn ô, thêm một bản nữa đã *Xoá nền* nằm trên lưới. Xuất ảnh thẻ, nhập lại rồi thêm chuyển cảnh *Khối lập phương* và *Cắt chéo* giữa các thẻ. Bản `--capcut` của script là từng đoạn thẻ và chuyển cảnh nối nhau; sửa chữ trên thẻ thì chạy lại lệnh.

## Đường hầm ảnh (`tunnel`)

Đo theo clip 7587010375304924423 của kênh edit.v53 (giây 0-5 và 77-85), khung ngang 16:9.

- **Ống:** ảnh dán kín thành ống, đầu ảnh ở mép gần người xem. 25 ô một vòng: 5 ảnh lặp lại 5 lần quanh ống, nên màu lặp đều và mắt không bị rối. Vòng sau lấy 5 ảnh khác. Mỗi vòng dài 0,8 bán kính ống.
- **Máy quay:** nằm sát đáy ống (thấp hơn trục 0,92 bán kính), **ngửa lên 13 độ**, tiêu cự bằng chiều ngang khung. Đừng để nhìn thẳng: các vòng sẽ thành hình tròn đều, mất cảm giác đứng dưới đáy nhìn lên. Cuối ống nằm ở khoảng 90% chiều cao khung.
- **Chuyển động:** trôi đều về phía người xem, 1,11 vòng ảnh mỗi giây, không xoay. Có `--music` hoặc `--bpm` thì mỗi vòng khớp một phách hay hai phách. Nhanh chậm: `--rush`.
- **Sáng tối (góc quanh ống, 0 là đỉnh, 180 là đáy):** đủ sáng tới 110 độ, 135 độ còn 3/4, từ 160 độ còn 40% và ngả xám. Tối dần mượt, không có vạch.
- **Cuối ống:** một đĩa trắng nhìn rõ hình tròn, rộng khoảng 1/7 chiều ngang khung, chân đĩa ngả xám, nằm sau chân người. Các vòng xa bạc dần trước khi tới đĩa.
- **Người (`--subject`):** quay lưng, đi vào vầng sáng. Lúc đầu cao 2/3 khung, chân khuất mép dưới; cuối đoạn còn chưa tới 1/3. Clip nền trong suốt thì bước chân thật; PNG thì người chỉ nhún nhẹ theo bước.

Khoá: `--sec` độ dài (8), `--around` số ô một vòng (25; bớt đi thì ảnh to hơn), `--strip` số ảnh khác nhau trong một vòng (5; 0 là mỗi ô một ảnh; nên để `--around` chia hết cho số này), `--rush` (1), `--seed` đổi cách xáo ảnh, `--focus` khi mặt người bị cắt (mỗi ô tỉ lệ 3:4).

Clip gốc dùng clip quay trong từng ô; script dùng ảnh tĩnh.

Làm tay trong CapCut: kéo 4 đường tham chiếu ngang và 4 đường dọc, xếp 25 clip thành lưới 5x5 trên nền đen. Đặt hiệu ứng đường hầm ghép hình lên trên cùng; ở keyframe đầu kéo tốc độ về 0, độ giãn 40, sau đó chỉ chỉnh thông số xoay. Gộp thành clip ghép. Thêm clip người quay từ sau lưng, tách nền, chỉnh màu cho hợp. Lót một nền trắng ở lớp dưới cùng để lộ vầng sáng cuối ống.
