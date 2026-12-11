# Layout, phân cấp và Design Tokens

## 1. Lưới 8pt
- Mọi khoảng cách (margin, padding, gap) và kích thước (nút, input, icon container) là bội của 8: 8, 16, 24, 32, 40, 48, 64, 80, 96, 128, 160. Bước 4 cho chi tiết nhỏ (icon-text gap, padding chip).
- Thang spacing: `4, 8, 12, 16, 24, 32, 48, 64, 96, 128`. Đặt tên theo bậc (`--space-1..10`).
- Chiều cao kiểm soát: nút 40/48, input 48, thanh nav 64-72. Touch target ≥ 44x44 (mobile), khuyến nghị 48.
- Line-height thân bài chọn sao cho là bội của 4 (16px/24px, 18px/28px).
- Ảnh/khung theo tỉ lệ cố định (1:1, 4:5, 3:2, 16:9); không kéo méo.

## 2. Grid
| Breakpoint | Cột | Gutter | Margin | Container tối đa |
|---|---|---|---|---|
| ≥ 1280 desktop | 12 | 24-32 | auto | 1120-1280 |
| 768-1279 tablet | 8 | 24 | 32 | 100% |
| < 768 mobile | 4 | 16 | 16-24 | 100% |
- Dùng CSS Grid: `grid-template-columns: repeat(12, minmax(0, 1fr)); gap: var(--gutter);`.
- Nội dung đọc: 6-8 cột (đọc ~65ch); hero: lệch 7/5 hoặc 8/4 thay vì 6/6 cứng.
- Phá lưới có chủ ý: một phần tử tràn lề hoặc lệch cột để tạo nhịp, nhưng giữ quan hệ với lưới.
- Container query/`clamp()` cho thành phần co giãn; tránh nhiều breakpoint ngẫu nhiên (3-4 là đủ: 480/768/1024/1280).
- Poster/social/video: dùng lưới theo khung hình (ví dụ 1080x1350: lề an toàn 64-96px; 1920x1080: lề 96-120px, vùng an toàn tiêu đề 90%).

## 3. Khoảng trắng và nhóm
- Luật gần gũi: khoảng cách giữa các nhóm ≥ 1.5-2x khoảng cách trong nhóm (ví dụ trong nhóm 16, giữa nhóm 40-48).
- Section dọc: 96-160px desktop, 56-80px mobile; section hero có thể lớn hơn. Nhịp có biến thiên (không mọi section cùng padding).
- Khoảng trắng quanh yếu tố quan trọng = quyền ưu tiên. Mật độ cao chỉ khi người dùng cần so sánh/scan (bảng, dashboard).
- Căn lề chung: xác định vài đường căn (trái nội dung, trái ảnh, giữa) và bám theo; không để mép lệch 2-3px.
- Tỉ lệ trang trí: ~60-70% thông tin/nội dung, 30-40% khoảng thở với trang marketing; dashboard ngược lại.

## 4. Phân cấp thị giác
Công cụ (xếp từ mạnh đến yếu): kích thước → tương phản (màu/giá trị) → weight → vị trí/khoảng trắng → hình dạng/nền → chuyển động.
Quy tắc:
1. Một điểm nhìn chính (hero heading hoặc hình), một điểm phụ (CTA), còn lại lùi.
2. Chỉ 3 mức chữ chính trên một màn hình: tiêu đề, thân, phụ/nhãn.
3. Hướng đọc: F-pattern (trang văn bản, danh sách), Z-pattern (landing, quảng cáo), trung tâm (poster). Đặt CTA ở điểm kết thúc đường mắt.
4. Mật độ tương phản: nếu mọi thứ đậm/lớn, không còn phân cấp. Làm yếu cái phụ trước khi làm mạnh cái chính.
5. Mỗi khối có mục đích; bỏ trang trí không truyền tải thông tin.
6. Test nheo mắt/blur: phần tử quan trọng vẫn nổi lên; test thang xám: phân cấp không dựa hoàn toàn vào màu.

Mẫu bố cục tránh công thức một kiểu: xen kẽ (ảnh trái/phải), một khối số liệu lớn, một khối chữ khổng lồ, một khối bảng so sánh, một khối quote; mỗi khối khác cấu trúc nhưng cùng token.

## 5. Component cơ bản (kích thước tham khảo)
- Nút: cao 40/48, padding ngang 16-24, radius theo hệ (4/8/999), chữ 14-16 weight 600; trạng thái default/hover/active/focus/disabled/loading.
- Input: cao 48, viền 1px neutral-300 (đạt 3:1 với nền), focus 2px brand + offset; label luôn hiển thị phía trên; thông báo lỗi bằng chữ + icon.
- Card: padding 24-32, radius đồng nhất, 1 trong 3 kiểu: viền mảnh / nền phủ / bóng nhẹ (không cả ba).
- Radius: chọn một hệ (0-2 sắc cạnh; 8 hiện đại; 16-24 thân thiện) và dùng nhất quán; phần tử lồng nhau: radius ngoài = radius trong + padding.
- Shadow: tối đa 3 mức, mờ và thấp (`0 1px 2px`, `0 4px 12px`, `0 12px 32px`, alpha 6-14%); không dùng bóng đen đậm.
- Icon: 1 bộ duy nhất (Lucide, Phosphor, Heroicons, Material Symbols), cùng stroke (1.5-2px) và cỡ lưới 16/20/24.

## 6. Design tokens
Hai tầng:
1. Primitive: giá trị thô (`--blue-600: #1D4ED8`, `--space-4: 16px`).
2. Semantic: vai trò (`--color-action: var(--blue-600)`, `--color-text-muted`). Component chỉ dùng semantic.
Quy ước đặt tên: `--{nhóm}-{vai trò}-{biến thể}` (ví dụ `--color-surface-raised`, `--radius-md`, `--shadow-sm`, `--fs-lg`, `--space-6`, `--dur-fast`, `--ease-out`).
Mẫu đầy đủ: `assets/tokens.css` (màu, type, spacing, radius, shadow, motion, breakpoint tham chiếu, dark mode, reduced motion).

Cách dùng:
```css
@import "tokens.css";
.btn-primary {
  background: var(--color-action);
  color: var(--color-on-action);
  padding: var(--space-3) var(--space-6);
  border-radius: var(--radius-md);
  font: 600 var(--fs-sm)/1 var(--font-sans);
  transition: background var(--dur-fast) var(--ease-out);
}
.btn-primary:hover { background: var(--color-action-hover); }
.btn-primary:focus-visible { outline: 3px solid var(--color-focus); outline-offset: 2px; }
```
Quy tắc:
- Thay giá trị primitive theo thương hiệu; đừng sửa tên semantic.
- Không dùng số ma thuật (13px, #3a3a3a) ngoài token; thêm token nếu thật sự cần.
- Truyền token cho skill khác (JSON/CSS) để web, motion, social, video dùng chung bảng màu và font.
- Motion token: `--dur-fast 120ms`, `--dur-base 200ms`, `--dur-slow 360ms`, easing `cubic-bezier(.2,.8,.2,1)`; tôn trọng `prefers-reduced-motion`.
