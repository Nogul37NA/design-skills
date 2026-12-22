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

## Thêm kiểu mới vào `maskkit.py`

Viết hàm `kieu(st, J)` trả về `fn(t)`, rồi thêm vào `STYLES` cùng độ dài mặc định.

- `J.shot(t)`, `J.prev(t)` là cảnh mới, cảnh cũ; `J.new(t)`, `J.old(t)` là mặt nạ chủ thể; `J.pool(i)` là khung của các clip khác.
- `t` chạy từ 0 tới `J.ln`; tại đó cảnh mới phải kín khung, không còn viền.
- `st.cut(ảnh, d)` nhận **khoảng cách có dấu** tính bằng px: dương là bên trong. Hình phức tạp ghép bằng `np.minimum` (giao) và `np.maximum` (hợp).
- `J.k` là số thứ tự chỗ nối, dùng để đổi hướng.
- Kiểm: so khung ngay trước và ngay sau chỗ cắt, gần như trùng nhau là đúng.
