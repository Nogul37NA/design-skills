# Mở màn logo: mốc thời gian và cách làm tay

Nguồn: kênh TikTok @edit.v53. Các clip dưới đây không có lời giảng; các bước rút từ hình màn hình dựng và từ kết quả xem từng khung. Thông số trong `logokit.py` đo trên các khung đó, tính từ lúc hình đầu tiên hiện ra.

## spin: quạt xoay thành nhãn (7626244590336576776)

| Giây | Chuyện xảy ra |
|---|---|
| 0-0,25 | hai vệt sáng dẹt (viên thuốc trắng, quầng lam) chập lại ở tâm |
| 0,2-0,6 | vòng tròn bật ra, nét dày khoảng 30% bán kính rồi mảnh dần còn 7% |
| 0,35-1,0 | 8 cánh hình giọt nước mọc từ tâm, xám chuyển trắng, xoay đều khoảng 260 độ/giây |
| 1,62-1,86 | cả khối bẹp dọc còn 20%, hơi giãn ngang |
| 1,86-2,1 | còn nửa vòng rỗng (cạnh phẳng trên, cung dưới) rộng dần |
| 2,1-2,6 | nửa vòng đặc lại thành nhãn trắng chữ đen, lật nghiêng -22 đến -35 độ, thu nhỏ, đậu trên giữa chữ |
| 2,04 + 0,085 x thứ tự | từng chữ bật lên từ thấp, to 155% về 100% |
| 3,4-4,0 | quầng hạt sáng quanh chữ, mép chữ lấm tấm; nhãn bay vút lên góc phải |
| 4,05-4,85 | chữ tan từ phải sang trái, vụn ở mép tan nhảy ngang |

Làm tay: vòng tròn và cánh là hình vẽ, mỗi cánh một keyframe co giãn lệch nhau; bẹp bằng co giãn dọc; nhãn là nửa hình tròn với keyframe vị trí, góc xoay. Chữ: mỗi chữ cái một lớp, hoạt ảnh "bật lên". Tan: hiệu ứng "hạt" hoặc "tan biến" có hướng từ phải.

## flip: logo lắc, kéo vệt, chữ hai bên (7626244590336576776, đoạn sau)

| Giây | Chuyện xảy ra |
|---|---|
| 0-0,15 | logo nhỏ bật ra |
| 0,15-2,05 | logo lắc trái phải khoảng 12 độ, chu kỳ 0,75 giây; 0,6-1,0 lật một vòng quanh trục dọc (mỏng như vạch ở giữa) |
| 2,05-2,2 | bẹp thành vạch ngang, hai dải gạch nối dài hai bên |
| 2,2-2,32 | logo bung lại, dải gạch trôi ra ngoài và mờ |
| 2,3-2,55 | chữ trượt từ logo ra hai bên, giãn chữ khoảng 0,6 em, lệch màu đỏ trái lam phải rồi khớp lại |
| 2,9-3,25 | chữ nửa phải mờ dần sang xám, cả khối ngả vàng ấm có quầng |
| 3,2-3,55 | kéo dọc nhoè rồi vỡ hạt |
| 3,35-4,0 | còn một đốm loé vàng và vạch sáng ngang mảnh, tắt dần |

Làm tay: keyframe xoay cho logo; lật bằng co giãn ngang về 0 rồi âm; vạch là logo co dọc về 5%. Lệch màu: hiệu ứng "RGB" hoặc "glitch" 0,2 giây. Đốm loé: hiệu ứng "lens flare" ngang.

## swoop: vệt cam, chữ lộn vào (7620806147196374290)

| Giây | Chuyện xảy ra |
|---|---|
| 0-0,85 | 5-6 vệt cong cam (cung tròn có đuôi mảnh dần) quét qua nền đen |
| 0,8-1,02 | chữ đầu rơi từ trên, to 320% về 180% |
| 1,05-1,45 | chữ đầu thu về 100%, dạt sang trái chỗ đứng khi chữ còn giãn rộng |
| 1,15-2,3 | chấm cam cạnh chữ đầu; 1,6-2,0 kéo thành gạch trượt sang phải; 2,0-2,25 co lại rồi tắt |
| 2,35 + 0,035 x thứ tự | các chữ còn lại lộn vào: xoay tới 75 độ, to nhỏ 45-180%, lệch 7-8% khung |
| 2,8-3,15 | khoảng chữ khép từ rộng về 0,1 em |
| 2,95-3,2 | dấu mũ nhỏ màu nhấn bay lên trên từ cuối rồi tắt |
| từ 3,2 | chữ màu nhấn chớp sáng lần lượt, mỗi chữ 0,1 giây |

Làm tay: vệt cam là đường cong với hoạt ảnh "vẽ đường" và mặt nạ đuôi mờ; mỗi chữ cái một lớp, keyframe vị trí, xoay, co giãn; khoảng chữ khép bằng keyframe "khoảng cách ký tự".

## comet: chấm sao chổi dội chữ (7601447101649718536)

Toạ độ tính theo bề ngang khung 16:9, gốc ở giữa tên.

| Giây | Chuyện xảy ra |
|---|---|
| 0-0,75 | chấm (đường kính 4,2%) từ giữa tung lên cao 20% rồi rơi về; đuôi loe xuống dưới, đậm nhất lúc chấm ở đỉnh |
| 0,1-0,75 | logo xám mờ 30% hiện ở giữa khi chấm bay qua |
| 0,8-1,27 | chữ bật ra từ tâm, chữ giữa trước, chữ đầu thì lăn vào từ bên trái và rõ dần |
| 1,5; 1,53; 1,8; 1,87; 2,33 | từng chữ rơi vào chỗ rồi nhún nhỏ dần; chữ áp chót treo trên cao rồi nảy thêm một nhịp nên về sau cùng |
| 2,25-4,5 | chấm vào từ góc trái trên, lượn một vòng theo chiều kim đồng hồ: phải 2,85, dưới 3,3, trái 3,95, đỉnh 4,45; đuôi luôn hướng về phía tâm tên và quay theo như kim đồng hồ |
| 4,5-4,64 | chấm rơi vào giữa, tên đổi màu từ giữa ra hai bên |

Làm tay: chấm là hình tròn, đuôi là tam giác bo mờ dần, gộp thành một clip ghép rồi đặt điểm xoay ở giữa tên và keyframe góc xoay. Mỗi chữ cái một lớp, keyframe vị trí và xoay.

## capsule: viên thuốc hoá thành chữ (7597167904794086674)

| Giây | Chuyện xảy ra |
|---|---|
| 0-0,65 | viên tím (dài 10%, thon hai đầu, có quầng) lượn từ góc phải trên xuống rồi vòng sang trái |
| 0,63; 1,03; 1,65; 2,09; 2,8; 3,43 | mỗi viên hồng về tới chỗ thì thành một chữ đang lộn ngược |
| sau đó 0-0,3 | chữ xoay về thẳng và bay lên cao 19% |
| 0,3-0,6 | treo gần như yên |
| 0,6-0,93 | rơi xuống, chạm chỗ rồi nhún hai nhịp nhỏ |
| 3,6-4,25 | logo hiện dần bên trái tên |

Làm tay: viên là hình thoi dài bo mờ, bật hoạt ảnh bám đường cong; chữ dùng keyframe vị trí, xoay. Luôn có hai viên cùng bay để hình không trống.

## bounce: bóng nảy dựng cột (7582215015004998919)

| Giây | Chuyện xảy ra |
|---|---|
| 0-0,2 | khối trắng mọc từ vạch chân, đẩy bóng bay lên |
| 0,45-0,6 | khối bẹp còn một phần tư rồi phồng lại |
| 1,05-1,15 | bóng rơi xuống làm mặt khối lõm, nảy thấp và treo trên khối |
| 1,83-1,97 | khối bẹp mất, bóng chạm vạch chân |
| 2,0-3,1 | bóng lăn sang trái; cột trắng, xanh xen kẽ mọc từ phải sang trái, ở giây 2,0; 2,23; 2,43; 2,53; 2,73 |
| mỗi cột 0,27 + 0,1 + 0,23 | mọc, giữ, hạ xuống để lộ chữ từ trên xuống |
| 3,17-3,6 | bóng nhích lên chậm rồi nhanh dần, chữ đầu chỉ lộ phần nằm dưới bóng |
| 3,6-4,35 | bóng vọt cầu vồng qua cả tên, rơi cạnh chữ cuối |
| 4,35-4,8 | bóng lăn nhanh dần rồi khuất sau một mép vô hình |

Làm tay: cột là hình chữ nhật với mặt nạ tuyến tính đi lên rồi đi xuống, chữ dùng mặt nạ ngược lại. Chữ hẹp, đậm, giãn rộng.

## blueprint: bản vẽ dựng thành logo (7568454482963533074)

Clip gốc ngang 16:9 (dải giữa khung dọc). Góc xoay tính theo logo: 0° là logo đứng thẳng.

| Giây | Chuyện xảy ra |
|---|---|
| 0-0,6 | giấy trắng, lấm tấm bóng xám nhạt |
| 0,6-1,5 | máy quay sà xuống thấp, nét trục dài và nét phác logo cùng chạy ra; góc xoay 128° về 99° |
| 1,5-2,3 | nét phác nhân thành chồng nhiều lớp; ba vệt đen nhoè lướt sát ống kính, mỗi vệt 0,15-0,2 giây |
| 2,2-2,9 | cột đo và mũi tên mọc thẳng lên; chấm tròn, đầu mũi tên lớn lướt qua phía trước |
| 2,65-4,5 | xoay từ 85° về 34°, máy quay chỉ cao khoảng 18-20° so với mặt giấy; chồng nét thấp dần, hiện khung dây hình trụ |
| 3,9-5,3 | mảnh chữ nhật màu thật của logo lấp dần, từ một phần mười đến bảy phần mười khối |
| 4,9-6,2 | từng chữ của tên dựng đứng thành chồng, xuất hiện lộn xộn |
| 5,2-6,95 | máy quay nâng từ 29° lên 90°, góc xoay về 0°, bản vẽ nhạt từ 64% còn 15% |
| 6,8-7,8 | khối và chữ xẹp phẳng, bản vẽ mất hẳn, máy quay lùi chậm |

Làm tay: trong CapCut chỉ gần giống: đặt ảnh bản vẽ, dùng "3D xoay" (nghiêng X khoảng 70°, xoay Z từ 90° về 0°), nhân 8-10 lớp logo nét lệch nhau theo trục dọc rồi gộp clip ghép. Muốn khối thật thì dựng bằng phần mềm 3D.

## moon: vòng sáng thành logo (7568946073352359186)

| Giây | Chuyện xảy ra |
|---|---|
| 0,1-0,8 | đốm sáng ở phía trái dưới kéo thành cung, hắt vệt mờ ra ngoài |
| 0,8-1,6 | cung sáng chạy theo chiều kim đồng hồ dọc miệng chụp tròn đang nghiêng; lòng chụp sáng gần miệng, có gân song song |
| 1,6-2,2 | tấm sáng mờ trượt từ trái qua phải trong lòng chụp rồi tắt |
| 2,5-3,1 | chụp xoay thẳng về phía người xem, vòng sáng ôm xuống dưới, thu nhỏ dần |
| 3,1-3,7 | đĩa logo hiện như sau lớp kính mờ, độ rõ 30% lên 100% |
| 3,75-5,5 | tên hiện nửa trên trước, chập chờn; quầng sáng chớp tắt theo nhịp không đều; viền trắng loé ở 4,8 và 5,45 |
| 4,2-5,5; 5,65-6,6 | tia sáng xanh trắng nghiêng 28° lướt từ trên xuống, kéo theo lớp ửng tím |
| từ 3,2 | cả khối thu nhỏ chậm, bề ngang đĩa từ 33% còn 18% khung ngang |

Clip gốc giữ tên chỉ hiện nửa trên tới hết; ở đây tên rõ hẳn từ giây 5,5 để người xem đọc được.

Làm tay: clip vòng đèn dùng hiệu ứng xoá nền đen (chế độ hoà trộn "Màn"), logo có mặt nạ tròn, keyframe độ mờ 30 lên 100 ở giây 3; quầng sáng là vòng tròn mờ viền với hoạt ảnh "nhấp nháy"; tia sáng đặt trên logo, chế độ "Màn", cùng mặt nạ tròn.

## badge: sọc màu đẩy khiên lên (7632251613259812104)

| Giây | Chuyện xảy ra |
|---|---|
| 0,05-0,35 | nền màu hiện từ đen, mép tối như đèn rọi |
| 0,2-0,27 | ô đen hiện ra, cao gần nửa khiên |
| 0,28-1,12 | băng màu trồi từ đáy ô: các sọc cao 42% khiên lần lượt lên, rồi co còn 6% mỗi sọc; thân khiên mang logo trồi theo, ô cao dần đủ khiên |
| 1,1-3,0 | giữ, phóng chậm 100% lên 105% |
| 2,85-3,3 | vệt sáng trắng mềm quét từ trái sang phải |
| 3,2-3,7 | chớp trắng rồi mở lại |

Làm tay: mỗi sọc là một hình chữ nhật trong một clip ghép có mặt nạ hình khiên; keyframe vị trí dọc cho cả khối. Vệt sáng: hình trắng mờ viền, hoà trộn "làm sáng", keyframe từ trái sang phải.

## hourglass: khung đồng hồ cát (7648154786625228039)

Khung nhìn là phần giao của hai mặt nạ hình nơ, đo theo nửa khung (u, v từ -1 đến 1):

- Mặt nạ ngang: |v| ≤ h0 + |u| x A. A = 0 là dải ngang; A lớn dần thì cạnh trên dưới gập thành chữ V quay vào giữa.
- Mặt nạ dọc: |u| ≤ w0 + |v| x B. Hiện từ 0,4 giây thành hai tam giác đen hai bên, nhọn dần vào giữa rồi thành dải dọc hơi thắt.
- Mỗi mép có viền trắng dày khoảng 1,4% chiều cao khung.

| Giây | h0, A | w0, B |
|---|---|---|
| 0 | 0,64, 0 | ngoài khung |
| 0,4 | 0,48, 0,45 | 1,2, 0,02 |
| 0,8 | 0,14, 2,0 | 0,58, 0,42 |
| 1,04 | 0,06, 3,6 | 0,46, 0,55 |
| 1,4 | ra khỏi khung | 0,44, 0,42 |
| 2,0 | | 0,42, 0,12 |
| 2,75 | | 0,27, 0,02: hẹp nhất, đổi cảnh |

Sau 2,75 giây chạy ngược lại các mốc trên; 5,55-6,2 dải ngang mở rộng ra ngoài khung, viền tắt ở 6,3. Tiêu đề 0-0,7 giây: bốn bóng phóng to mờ nhập lại thành chữ rõ.

Làm tay: hai lớp đen có mặt nạ "đường thẳng" gập ở giữa (hoặc hai mặt nạ "gương" xoay), keyframe góc và vị trí theo bảng; cắt cảnh ở chỗ hẹp nhất.
