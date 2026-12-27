# Các kiểu bắt beat và cách làm tay

Rút từ các bài dạy của kênh TikTok edit.v53 (bài "giật giật theo nhạc" 1,1 triệu lượt xem là mẫu chính).

## Giật giật: giữ 5 phách, rồi mỗi phách một hình

Mẫu gốc: đoạn nhiễu hạt 2 phách, 4 clip mỗi clip 5 phách, 12 clip mỗi clip 1 phách, 5 ảnh tan vào nhau, cảnh kết đi bộ.

Làm tay chỗ nối: đóng băng khung đầu của clip sau, đưa xuống lớp phủ, dài 0,3 giây, kết thúc đúng chỗ cắt, tách nhân vật. Keyframe cuối ở đúng vị trí, keyframe đầu ngoài khung bên trái; clip kế tiếp thì bên phải. Thêm *Làm mờ chuyển động* cho lớp phủ, lớp gợn nước hoà trộn *Làm sáng* và *Rung* nhẹ ở chỗ nối. Phát sáng nhẹ cho cả video.

## Slow rồi bắt beat

Cảnh mở chậm tới hết đoạn dạo, bật màu hoặc chớp trắng một lần ở chỗ bùng, sau đó cắt theo phách. Biến thể: đoạn dạo giảm độ bão hoà còn -50, về 0 đúng phách bùng.

## Kéo giật (`ramp`)

Tốc độ: đường cong nhanh trước chậm sau, mỗi clip dài đúng hai phách. Khung: đầu phóng to, giữa thu về, cuối phóng nhẹ.

## Tua tới rồi tua ngược (`rewind`)

Mỗi cảnh là một vòng: nửa đầu tua tới, nửa sau tua ngược đúng đoạn đó. Hai nửa cộng lại vừa số phách của cảnh. Dùng clip có động tác rõ (quay đầu, vung tay, hất tóc); 4-8 cảnh liên tiếp là đủ. Nên quay 60 hình/giây.

Làm tay trong CapCut:

1. Cắt clip, *Tốc độ > Đường cong > Tuỳ chỉnh*: nhanh trước, chậm sau. Bật *Bổ sung khung hình* nếu clip 30 hình/giây.
2. Nhân đôi, *Đảo ngược*, đường cong chậm trước, nhanh sau. Chỉnh bằng điểm trên đường cong, không kéo mép clip.
3. Keyframe tỉ lệ: 100% ở đầu clip trước và cuối clip sau, 130% ở chỗ hai clip gặp nhau. Clip trước giảm tốc, clip sau tăng tốc. Cảnh kế tiếp làm ngược: 130, 100, 130.
4. Ảnh đen ở lớp phủ: gần 100% đúng chỗ nối, về 0% trong khoảng 0,13 giây sau chỗ nối và chỉ tối lại 0,1 giây cuối cảnh. Giữa cảnh sáng bình thường.
   Hai cảnh nối nhau bằng chuyển cảnh vụt nhoè ngang thật ngắn.
5. Khung âm bản: một khung hình đầu cảnh, *Đảo màu* trong mặt nạ chữ nhật. Không quá 3 lần mỗi giây.

## Cảnh âm bản (`neg`)

Năm chiêu, mỗi cảnh một chiêu, cảnh dài 0,6-0,8 giây:

1. `phong`: hoạt ảnh phóng to nhoè lúc vào; gần cuối có hai ô *Đảo màu* (mặt nạ chữ nhật) rồi một chớp đảo màu cả khung.
2. `lat`: cắt đoạn cuối thành các mẩu 0,1 giây, mẩu lẻ thì *Phản chiếu* và giảm bão hoà về đen trắng.
3. `rung`: chuyển động nhoè ngang lúc vào và giữa cảnh, tắt đen 1-2 khung hình ở cuối.
4. `mat`: ô đảo màu ngang mặt 2 khung hình, rồi phóng tới 125% và vụt nhoè sang cảnh sau.
5. `nhip`: nửa phách màu, vụt nhoè, nửa phách đen trắng; lặp hai ba lần thì nhìn rõ nhịp nhất.

Kết bằng `end` với `fx: loe`.

## Chữ to sau lưng nhân vật (`slide`, `swing`)

Đo từ clip 7659415265406356743, khung ngang, 0,467 giây một cảnh, 10-14 cảnh.

`slide`, giây tính từ chỗ cắt:

| Giây | Hình |
|---|---|
| 0 | ảnh mới đứng yên, chưa có chữ |
| 0,02-0,31 (từ dưới: 0,15-0,31) | chữ có chân màu trắng, rộng 0,83 khung, trượt vào và đậm dần |
| 0,1-0,33 (từ dưới: 0,04-0,25) | nhân vật tách nền của cảnh sau trượt vào cùng hướng, đè lên chữ |
| 0,3-0,467 | đứng yên cho người xem đọc, rồi cắt sang ảnh gốc của nhân vật vừa vào |

`swing`: 0-0,13 giây ảnh và người nhoè dọc, lệch xuống rồi nét lại, chữ vẫn nét; chữ nghiêng nhanh tới 20 độ trong 0,17 giây, giữ, rồi 0,25 giây cuối về gần thẳng. Cảnh kế nghiêng ngược chiều. Phủ vết xước phim rất mờ.

Làm tay trong CapCut: ảnh gốc ở dưới, chữ ở giữa, bản tách nền ở trên. Nửa đầu dùng hoạt ảnh vào *Trượt lên/ trái/ phải* 0,3 giây cho chữ và nhân vật. Nửa sau dùng hoạt ảnh vào *Rung dọc* 0,13 giây cho ảnh và nhân vật, hoạt ảnh kết hợp *Đung đưa* cho chữ. Canh mỗi ảnh đúng một phách rồi chép thuộc tính sang ảnh sau.

## Lưới bốn ảnh rồi nhấn một vật (`grid`, `dissolve`, `hole`)

Theo khung hình clip gốc 7612737882490440968 (dọc, khoảng 94 BPM, nửa phách 0,317 giây):

| Giây | Nửa phách | Thấy gì |
|---|---|---|
| 0,1 | 0 | khe rộng nửa ô hé ở mép ngoài ô trên trái trong 3 khung hình, lộ nửa trái ảnh |
| 1,0 | 3 | khe bật rộng kín ô, cả màn nảy dọc 3% rồi tắt; cùng lúc khe ô trên phải hé từ mép phải |
| 1,6 / 2,3 / 3,0 | 5 / 7 / 9 | lần lượt ô 2, 3, 4 kín; mỗi lần nảy một cái |
| 3,6 / 4,0 / 4,7 | 11 / 12,5 / 14,5 | bóng trắng của vật chính: một phần ba trái, phải, rồi giữa; quầng đen mềm quanh vật |
| 5,1 / 5,5 | 16 / 17 | phần trái, phần phải lên màu thật; giữa còn trắng |
| 6,0 | 18 | giữa lên màu; nền hoá đen trắng, hơi xanh ở 3 khung đầu; chữ đỏ nghiêng đóng trên cả bốn ô; chữ xanh nở giữa vật |
| 6,0-8,6 | 18-28 | nền tối dần, chỉ còn mảng sáng |
| 7,0-8,0 | 22-25 | vật thứ hai viền trắng dày trồi từ đáy, dừng ở 3/4 khung |
| 8,4 | 26 | nhảy lên giữa trong 3-4 khung, thế chỗ vật đầu, vọt quá một chút rồi về |
| 8,7 | 28 | `dissolve`: mỗi 0,63 giây một ảnh, hoà nhoè 4-5 khung |
| 11,3-11,6 | | `hole`: bánh xe phóng nhẹ tới, rồi về cỡ cũ |
| 11,7-11,85 | | mâm xe trượt sang phải như nắp đậy, trong vòng lốp là cảnh sau thu nhỏ |
| 12,25-12,55 | | bật tới 1,4 lần trong một khung, rồi qua hẳn vòng lốp |
| 12,7-12,8 | | `roi`: xe nhỏ nghiêng rơi từ trên xuống trong 4 khung, cắt sang cảnh trên cao đúng chỗ nó chạm |
| 12,9-13,9 | | `rewind`: clip đi vòng quanh đầu xe rồi quay lại |
| 13,9-15,2 | | clip tiến vào bánh xe (`hold` hoặc `ramp`) |
| 15,3-16,7 | | `hole` với `exit: slide`: mâm trượt sang trái, clip chạy trong vòng lốp, cuối cùng vòng lốp trượt đi |
| 17,1-17,4 | | `bat`: xe của cảnh cuối bật ra giữa khung, giữ rồi biến mất |
| 17,55-18,0 | | màn đen sáng dần lên cảnh cuối |
| 18,4-18,7 | | `song`: cả khung lượn sóng dọc rồi tắt |

Số phách đã dựng khớp: `grid` 14, `dissolve` 1 x 4, `hole` 2, `hold` + `roi` 0,5, `hold` 0,25, `rewind` 1,75, `hold` 2, `hole` 2,5, `hold` + `bat` 1,5, `end` + `song` 2.

Làm tay trong CapCut: bốn ảnh thu 50% ở bốn góc, *Mặt nạ* chữ nhật đặt khung hình chính bề ngang 50% rồi 100%; bóng trắng là ảnh tách nền kéo độ sáng tối đa, nhân ba lớp cắt bằng *Mặt nạ* tách; tới phách bùng thì ghép nền thành clip ghép, *Bão hoà* về 0, tăng *Tương phản*, khung hình chính *Độ sáng* giảm dần; vật thứ hai dùng *Nét viền* trắng.

## Dãy cột nhân vật (`columns`)

Theo clip gốc 7566504951267069202 (ngang, mỗi người khoảng 2 giây, 5 người, kết 1,6 giây):

| Giây trong lượt | Thấy gì |
|---|---|
| lượt đầu 0-0,22 | hai vạch dọc bên trái, dày khoảng 1/9 bề ngang thật: tấm nền và người đứng ngoài mép phải tấm, cao 0,61 khung |
| 0,22-0,62 | hai vạch bung ngang, nhanh rồi chậm, thành tấm nền trắng xám có bóng đen to phía sau và người màu phía trước; riêng người đầu đứng ngay mép phải tấm, các người sau gần giữa tấm |
| 0,3-1,3 | máy quay tiến tới: cột cao 1,11 khung, trăng phóng gấp đôi và dạt sang phải |
| cuối lượt, 0,17 giây | vài sợi sáng ngang rỉ ra, hình còn nguyên |
| đúng mốc | cả khung thành sợi ngang một khung hình |
| 0-0,13 sau mốc | hình còn xé răng cưa rồi liền; cột mới bung từ hai vạch trong 0,4 giây |
| 0-0,5 sau mốc | máy quay lia sang cột mới, chậm dần rồi trôi nhẹ |
| đoạn kết | xé một lần nữa, giật lùi gần nửa đường trong 0,14 giây, lùi tiếp thong thả tới 0,95 giây thì thấy cả dãy, đứng yên; dưới chân mỗi tấm có vệt màu hắt xuống nước |

Tấm nền rộng 0,545 chiều cao, cột cách cột 0,633 chiều cao. Bóng to hơn người 1,2 lần, lệch về bên kia, viền màu mờ: tím, xanh dương, hồng tím, xanh ngọc, cam thay phiên. Người bị cắt thẳng ở đáy tấm nền.

Làm tay trong CapCut: tấm nền là ảnh trắng tối góc; bóng là bản tách nền kéo *Độ sáng* về 0, phóng 120%; người tách nền ở trên cùng, cả ba dùng hoạt ảnh vào *Kéo giãn ngang* 0,4 giây. Ghép mỗi người thành clip ghép, đặt cách đều nhau, keyframe vị trí của cả nhóm theo phách; chỗ nối thêm hiệu ứng *Nhiễu ngang* 0,3 giây.

## Chia đôi so chi tiết (`halves`)

Theo clip gốc 7658976027338657042 (gần vuông, mỗi ảnh 0,464 giây):

| Giây | Thấy gì |
|---|---|
| 0-0,55 | ảnh chính ở nửa trái, nửa phải đen |
| 0,55-0,78 | ảnh chính phóng tới khuôn mặt, mép phải lấn dần hết khung |
| 0,786 | cắt: nửa phải hiện ảnh thứ nhất, nhãn "FACE" chữ có chân nghiêng 45 độ kèm mũi tên |
| mỗi 0,464 | nửa phải đổi ảnh, nửa trái đứng yên |
| 0,24 giây cuối của nhóm | nhãn biến mất, ảnh chính lia nhanh tới chỗ kế tiếp, dừng đúng lúc cắt |

Mỗi nhóm 4 ảnh. Bốn góc cả khung tối dần. Làm tay: ảnh chính đặt keyframe vị trí và tỉ lệ ở hai đầu đoạn lia, ảnh phụ dùng *Mặt nạ* chữ nhật nửa khung.

## Ngả đỏ, ba chữ, ba dải phim (`mono`, `trio`, `bands`)

Theo clip gốc 7632879688913816840 (ngang, 0,4 giây một phách):

| Đoạn | Thấy gì |
|---|---|
| `mono`, 5 phách | chỗ tối xanh than, chỗ sáng đỏ cam; ô vuông cạnh 0,14-0,2 bề ngang là âm bản trắng ngà và xanh, hai góc có chấm vuông, con trỏ chuột ở góc dưới phải; ô đứng bên phải 0,1 giây đầu, rồi nhảy phải trên, trái trên, giữa, trái dưới, phải dưới, mỗi lần trễ hơn phách 0,05 giây và trượt qua một khung hình ở giữa đường, 0,08 giây cuối nhảy lại phải trên; từ phách 2,4 tới 4 nét phấn trắng toả ra mép, phách khác có quầng sáng cong |
| `trio`, 3 phách | "BOW" ba lần ngang khung, chữ đặc chạy trái, giữa, phải; hai chữ kia chỉ có viền; ảnh màu, đen trắng, vàng và xanh ngọc gắt; chữ hiện sớm từ 0,07 giây cuối của cảnh đỏ; mỗi lần đổi rung đúng hai khung hình, bóng chồng theo chiều dọc |
| `bands`, 1,4 phách mỗi clip | 0,2 giây đầu khung đầy lùi thành ô rộng 0,52; ba hàng lặp hình, hàng trên và hàng dưới trôi ngược nhau; đổi clip bằng hoà loang 0,17 giây; cuối cùng tiến vào trong 0,3 giây tới khi còn viền đen mảnh, trôi nốt qua viền rồi nhoè tâm và loá |

Trong clip gốc `mono` và `trio` dùng cùng một clip nối tiếp nhau, lặp ba lượt rồi tới `bands`. Làm tay: `mono` là *Bộ lọc* đơn sắc đỏ, ô vuông là bản sao clip đặt đúng chỗ, *Đảo màu*, *Mặt nạ* chữ nhật nhảy theo keyframe; `bands` là clip ghép ba hàng, mỗi hàng ba bản sao, keyframe tỉ lệ 190% về 100%.

## Chia ba màn hình

Ba dải ảnh trượt vào lệch nhau khoảng 7 khung hình, đường cong ra chậm (mũ 3), nhân vật tách nền nhảy lên trên cùng ở phách kế.

## Nhịp nhanh 16 ô

Lưới 4x4, ảnh hiện lần lượt, khoảng cách giảm dần từ nửa phách còn 0,1 giây: cảm giác tăng tốc trước cao trào. Chỉ dùng một lần trong video.

## Lỗi hay gặp

- Mọi cảnh cùng một độ dài: đều đều, hết hứng. Luôn xen 4-5 phách với 1 phách.
- Cắt đúng phách nhưng động tác trong clip lệch phách: chỉnh `in` để cú đánh tay, quay đầu rơi vào phách.
- Rung ở mọi chỗ cắt: chỉ rung ở đoạn cao trào.
