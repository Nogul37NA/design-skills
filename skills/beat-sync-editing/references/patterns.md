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

## Chia ba màn hình

Ba dải ảnh trượt vào lệch nhau khoảng 7 khung hình, đường cong ra chậm (mũ 3), nhân vật tách nền nhảy lên trên cùng ở phách kế.

## Nhịp nhanh 16 ô

Lưới 4x4, ảnh hiện lần lượt, khoảng cách giảm dần từ nửa phách còn 0,1 giây: cảm giác tăng tốc trước cao trào. Chỉ dùng một lần trong video.

## Lỗi hay gặp

- Mọi cảnh cùng một độ dài: đều đều, hết hứng. Luôn xen 4-5 phách với 1 phách.
- Cắt đúng phách nhưng động tác trong clip lệch phách: chỉnh `in` để cú đánh tay, quay đầu rơi vào phách.
- Rung ở mọi chỗ cắt: chỉ rung ở đoạn cao trào.
