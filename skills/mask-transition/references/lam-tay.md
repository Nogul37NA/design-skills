# Làm tay trong CapCut và cách thêm kiểu

Rút từ các bài dạy của kênh TikTok edit.v53, viết lại theo cách tự kiểm chứng bằng `maskkit.py`.

## Nguyên tắc chung

- Cảnh sau nằm ở **lớp phủ**, bắt đầu trước chỗ cắt, mặt nạ mở kín khung đúng phách.
- Đặt keyframe cuối trước (khung kín), rồi mới lùi về đầu để đặt keyframe đầu (khung đóng). Làm ngược dễ lệch.
- Viền mặt nạ trắng, dày khoảng 5. Viền phải ra khỏi khung hình trước chỗ cắt.
- Keyframe để thẳng thì cứng: chọn đường cong ra chậm.

## Từng kiểu (đo trên hình của clip gốc)

**`jump`** (7673032963214380296): dừng hình khung đầu cảnh sau, *Tách nền tuỳ chỉnh* lấy vật chính, đặt cuối cảnh trước. Keyframe cuối: đúng chỗ, 100%. Keyframe đầu: ló ở mép khung, 40%. Bay 6 khung hình, chậm dần, nằm yên 2 khung rồi cắt sang cảnh sau. Hướng vào đổi liên tục: dưới, phải, trái, trên. Mỗi cảnh 0,35-0,5 giây.

**`wipe`** (cùng clip): *Mặt nạ tuyến tính*, tâm ở góc dưới bên phải, 0 tới 90 độ trong 6-8 khung hình. Chỗ nối kế quay ngược lại.

**`mirror`** (7705045027168308488): nhân vật tách nền nằm trên cùng suốt hai giây. Dưới là *Mặt nạ gương* viền trắng, xoay 360 độ và rộng dần; bên trong là đoạn phức hợp gồm 20 cảnh, mỗi cảnh 3 khung hình. Hết vòng, dải nằm ngang; nhân vật mới từ dưới trồi lên, 35% tới 100% trong 8 khung, nhân vật cũ mờ đi.

**`panels`** (cùng clip): chủ thể tách nền ra trước. *Mặt nạ chữ nhật* chia ba phần, lớp sau trễ hơn; mỗi mảnh mở đầu bằng một khung hình loé trắng mờ. Đường nối đen mảnh. Biến thể trong clip: mảnh xiên, bốn tam giác thành hình thoi, bốn góc.

**`corners`** (7670641063119293714): dừng hình nhân vật chính, tách nền, để trên cùng. Bốn clip thu 50% ở bốn góc, mỗi clip hiện sau 4 nhịp, loé trắng rất nhẹ, không viền.

**`settle`** (7656063533079137543): ảnh 0,6-0,7 giây. Đầu: nghiêng 15 độ, phóng tràn khung, tăng sáng, tương phản, phơi sáng; về bình thường sau khoảng 0,2 giây. Nửa sau độ mờ giảm về 0 (đen).

**`ink`** (7643409056475925768): clip gốc chọn một vệt mực đen trắng trong thư viện của CapCut và dùng làm mặt nạ cho cảnh mới. Cảnh mới hiện ở giữa trước, rồi loang ra cả khung trong khoảng 1,5-3 giây. Mép mực xám rộng nên cảnh cũ còn thấy mờ qua vệt, ở mép có các nét cọ tối xiên.

**`watch`** (7637897853507226898): khung ngang 16:9. Clip gốc đặt một clip phông xanh đồng hồ quả quýt treo xích lên trên cùng, tách phông. Trục treo ở trên khung, đồng hồ đung đưa ở khoảng 4/5 chiều cao. Mỗi lần dây xích quét qua (khoảng nửa giây) là đổi ảnh: phía dây đã đi qua là ảnh mới, lúc vừa mở có loé trắng. Ảnh đổi theo nhịp, khoảng 0,9-1 giây một ảnh, và mỗi lần quét đổi chiều. Script vẽ sẵn đồng hồ nên không cần tải phông xanh.

**`eye`** (7634067567874821394): khung ngang, mỗi cảnh 2 giây. Ba lớp: nền đen, ảnh gốc mang *mặt nạ hình tròn* kéo rộng hết khung, làm mờ mép, và nhân vật tách nền ở trên cùng.

| Giây trong cảnh | Hình |
|---|---|
| 0-0,5 | khe mắt từ một vạch mở tới 1/6 chiều cao, ảnh đen trắng gắt, ánh tím lạnh |
| 0,5-0,9 | mở nhanh tới gần 9/10 chiều cao, đốm sáng xanh hiện bên phải |
| 0,9 | loé sang màu, nhoè toả từ tâm; nhân vật đủ màu hiện trọn, không bị mí mắt cắt |
| 0,95-1,7 | mí khép dần còn một vạch, nhân vật đứng yên |
| 1,72-2,1 | vệt sáng ống kính phủ cả khung, lan sang 0,1 giây đầu cảnh sau; hai kiểu vệt thay phiên |
| 1,8-1,95 | nhân vật nhoè to rồi tan; cảnh cuối thì giữ lại |

Vệt sáng trong script là hình vẽ, gốc dùng clip quay thật nên có vân mịn hơn.

**`ember`** (7625359122602511624): khung ngang, một cảnh 5,3 giây. Trong clip gốc: ảnh nhân vật tách nền; một bản tô kín bằng dải màu cam (nhân vật tách nền làm mặt nạ cho ảnh màu); hai bản nối nhau bằng chuyển cảnh lửa có sẵn trong CapCut; dưới cùng là các trang truyện, mỗi trang 0,1 giây, hoà vào nhau và nhoè mép; trên cùng thêm hiệu ứng méo sóng và viền sáng.

| Giây | Hình |
|---|---|
| 0-1,28 | bóng người màu cam trồi thẳng từ mép dưới lên, đều tốc độ, nền đen |
| 1,28-1,75 | lửa đỏ cam cháy từ đỉnh đầu xuống, mép dưới lởm chởm như tro, bóng bị kéo xoè hai bên; phần đã cháy lộ nhân vật đỏ sẫm |
| 1,75-1,8 | nhân vật đỏ sẫm, nền đen |
| 1,8-1,97 | loé sáng, hình méo như sóng nhiệt rồi lành; nền trang truyện hiện mờ rồi rõ |
| 1,97-5,3 | nhân vật cam rực viền sáng, lắc nhẹ; nền đen trắng nhoè đổi mỗi 0,1 giây |

**`scan`** (7668753675329817863): khung ngang, mỗi cảnh 2,3-3 giây. Clip gốc chỉ dùng một ảnh, đặt chồng hiệu ứng quét 3D có sẵn của CapCut (đi theo độ xa gần của ảnh) và bộ lọc màu tăng dần.

| Giây trong cảnh | Hình |
|---|---|
| 0-0,1 | ảnh đen trắng, vài đốm hồng nhấp nháy trên trời |
| 0,1-0,5 | bầu trời cháy trắng từ trái sang phải, vùng mây sẫm hiện lưới chấm nhỏ xanh tím |
| 0,5-0,9 | trời dịu lại, màu còn nhạt; cây, nhà ở chân trời loé chấm; vệt chấm đầu tiên nằm ngay chân trời |
| 0,9-1,7 | dải chấm vuông rộng dần, quét xuống đáy; màu chấm là màu tại chỗ đẩy rực lên, vùng sáng cháy hẳn |
| 1,7-2,2 | chấm thưa dần rồi tắt, màu đậm dần tới đủ |
| 2,2-3 | đứng yên đủ màu, cắt thẳng sang cảnh sau |

**`blinds`** (7653463317591215368): khung 3:4 (1080x1440). Clip gốc làm một dải phông xanh cao 90 px dày dần từ 0, nhân thành 16 dải xếp kín khung, xuất ra rồi đặt đè lên ảnh cũ và tách màu xanh để lộ ảnh mới. Mép dưới mỗi sọc đứng yên, mép trên dâng đều tốc độ trong 1,2 giây (bản chậm 1,95 giây), không nhoè, không viền. Ảnh giữ nguyên khoảng 0,45 giây rồi sang lượt kế, đi về giữa hai ảnh. Hai mép có hàng gạch đứt dọc, đen trên nền sáng, trắng trên nền tối.

**`rings`** (7575348430185221383): nền đen, một clip chạy suốt, nhân ba lớp chồng nhau, độ mờ 40%, 50%, 100% từ dưới lên, mỗi lớp một *mặt nạ hình tròn*. Keyframe đặt trên **mặt nạ**, không đặt trên clip, nên hình bên trong đứng yên.

| Giây (vòng đầu) | Tâm vòng tròn | Đường kính so với chiều cao khung |
|---|---|---|
| 0 | góc dưới phải, nằm ngoài khung | 0,18 |
| 1,05 | giữa khung | 0,4 |
| 1,45 / 1,95 / 2,35 / 2,85 | giữa khung | 0,6 / 0,86 / 1,14 / 1,49 |
| 3,6 | giữa khung | kín khung |

Vòng hai trễ 0,5 giây, vòng ba trễ 1 giây, cùng nhịp nở. Chữ viết tay màu san hô (#E8826C), hai dòng, chỉ đặt trong lớp vòng thứ ba, viết dần từ giây 1,25 tới 2,65.

**`shards`** (7568418226657381640): mỗi mảnh là một bản sao của ảnh mới, cắt bằng mặt nạ, cách nhau 4 khung hình ở 30 khung/ giây. Trên mỗi mảnh có miếng trắng cùng hình: 25%, 42%, 62%, 100%, rồi tắt khi mảnh kế bật. Thứ tự các bộ mảnh trong clip gốc: bốn cột trái sang phải; ô giữa chia bốn; hình thoi chạm bốn cạnh; bốn góc ngoài hình thoi; bốn băng ngang; bốn phần tư khung; hình thoi nhỏ; hình thoi rồi góc lần nữa; cảnh cuối tám tam giác hình đá quý, trái sang phải, rồi đứng yên tới giây 1,33. Đoạn kết 0,94 giây: nhoè toả từ tâm tăng dần, giảm tương phản, từ giây 0,3 hình uốn cong như sóng, tối dần về đen. Các bộ không phủ kín thì ảnh trước nữa còn lộ ở ngoài, đó là chủ ý.

**`flip`** (7568754899433852168): khung ngang, 2,27 giây mỗi ảnh. Trang rộng 76%, cao 77% khung, viền đen mảnh, nền là ảnh mờ tím nhạt có hạt sáng trôi, đứng yên suốt video. Nếp gấp nghiêng 15 độ, đầu phải cao hơn.

| Giây | Nếp gấp ở đâu |
|---|---|
| 0 | góc dưới phải |
| 0,35 / 0,55 / 0,75 | 20% / 29% / 37% đường đi, chạm góc dưới trái quanh 0,7 |
| 1,15 / 1,65 | 57% / 78% |
| 2,27 | tới góc trên trái, trang kế bắt đầu gấp |
| 2,53 | mặt lật bay hẳn ra ngoài, trong lúc trang kế đã gấp được một đoạn |

Phần đã lật là hình soi gương của ảnh cũ qua nếp gấp, tràn ra ngoài trang, có bóng nhẹ. Trang trí nền: hạt sáng có quầng bay lượn; sao chổi lấp lánh vẽ hình chữ S rồi vòng lên ở góc trên phải, 3 giây một lượt; bông hồng nét trắng mờ ở mép phải; dòng chữ ký dưới khung. CapCut có chuyển cảnh lật trang sẵn; đặt lên ảnh đã thu nhỏ có viền, nền để ở lớp dưới.

## Thêm kiểu mới vào `maskkit.py`

Viết hàm `kieu(st, J)` trả về `fn(t)`, rồi thêm vào `STYLES` cùng độ dài mặc định.

- `J.shot(t)`, `J.prev(t)` là cảnh mới, cảnh cũ; `J.new(t)`, `J.old(t)` là mặt nạ chủ thể; `J.pool(i)` là khung của các clip khác.
- `t` chạy từ 0 tới `J.ln`; tại đó cảnh mới phải kín khung, không còn viền.
- `st.cut(ảnh, d)` nhận **khoảng cách có dấu** tính bằng px: dương là bên trong. Hình phức tạp ghép bằng `np.minimum` (giao) và `np.maximum` (hợp).
- Kiểu chiếm trọn cảnh như `eye`, `scan`, `flip` (thêm tên vào `FULL`): `J.raw(t)` là hình cảnh chưa phóng nhẹ, `J.ln` là cả cảnh, cảnh đầu cũng có lớp này. `J.any(k, t)` lấy hình cảnh bất kỳ, `J.span(k)` độ dài cảnh k, `J.n` số cảnh, `J.t0` giờ bắt đầu cảnh.
- `J.k` là số thứ tự chỗ nối, dùng để đổi hướng.
- Kiểm: so khung ngay trước và ngay sau chỗ cắt, gần như trùng nhau là đúng.
