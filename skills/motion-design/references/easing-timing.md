# Easing & timing

## Token mẫu (CSS)

```css
:root {
  --ease-out: cubic-bezier(0.22, 1, 0.36, 1);      /* easeOutQuint: vào, reveal */
  --ease-out-expo: cubic-bezier(0.16, 1, 0.3, 1);  /* hero, text reveal mạnh */
  --ease-in: cubic-bezier(0.64, 0, 0.78, 0);       /* ra, thoát */
  --ease-in-out: cubic-bezier(0.65, 0, 0.35, 1);   /* di chuyển trong màn hình */
  --ease-standard: cubic-bezier(0.4, 0, 0.2, 1);   /* Material standard */
  --ease-overshoot: cubic-bezier(0.34, 1.56, 0.64, 1); /* pop, nhún nhẹ */
  --ease-sine: cubic-bezier(0.37, 0, 0.63, 1);     /* loop ambient */

  --dur-instant: 100ms;
  --dur-fast: 150ms;
  --dur-base: 250ms;
  --dur-slow: 400ms;
  --dur-slower: 600ms;
  --dur-hero: 800ms;
}
```

## Bảng thời lượng theo loại chuyển động

| Loại | Duration | Easing | Ghi chú |
|---|---|---|---|
| Press/active feedback | 80–120ms | ease-out | phải thấy ngay |
| Hover, focus ring, đổi màu | 120–200ms | ease-out / ease-standard | |
| Toggle, checkbox, switch | 150–220ms | ease-standard | |
| Tooltip, popover mở | 150–200ms | ease-out | đóng 100–150ms |
| Dropdown, menu | 150–250ms | ease-out | |
| Accordion, expand | 200–350ms | ease-in-out | tỷ lệ theo chiều cao, có trần |
| Modal/dialog vào | 250–350ms | ease-out | ra 200–250ms ease-in |
| Drawer/sheet | 300–450ms | ease-out-expo | |
| Page/view transition | 300–500ms | ease-in-out | |
| Toast vào / tự ẩn | 250ms / 200ms | ease-out / ease-in | hiển thị 4–6s |
| Skeleton shimmer | 1.2–2s loop | linear | |
| Spinner | 0.8–1s/vòng | linear | |
| Progress bar xác định | theo thực tế | linear/ease-out | |
| Text reveal (line) | 600–900ms | ease-out-expo | stagger 60–100ms |
| Text reveal (char) | 400–600ms | ease-out | stagger 20–40ms |
| Hero/section intro | 700–1100ms | ease-out-expo | |
| Logo reveal | 1.2–3s tổng | custom | hold ≥ 0.8s |
| Count-up số | 800–1500ms | ease-out | |
| Ambient/background loop | 4–12s | sine | biên độ nhỏ |
| Transition video | 0.3–0.6s | in-out | cắt ở beat |

## Quy tắc timing

- Dưới 100ms: coi như tức thì. 100–300ms: UI phản hồi. 300–500ms: chuyển lớn. > 500ms: chỉ cho trình diễn/brand/video.
- Phần tử nhỏ/khoảng cách ngắn thì nhanh; lớn/xa thì chậm hơn nhưng có trần.
- Thoát nhanh hơn vào ~30%. Chuyển động người dùng khởi tạo (nhấn) nhanh hơn chuyển động hệ thống (tự hiện).
- Mobile nhanh hơn một chút (màn nhỏ, khoảng cách ngắn); desktop trang trọng hơn một chút.
- Video 30fps: 1 frame = 33ms; chuyển động nhỏ tối thiểu 6–8 frame (~200–270ms) mới đọc được. Hold trạng thái cuối ≥ 12 frame.

## Chọn easing theo hướng

- Vào (xuất hiện, tiến tới trạng thái nghỉ): ease-out (decelerate).
- Ra (rời khỏi): ease-in (accelerate).
- Di chuyển/biến đổi giữa hai trạng thái trên màn: ease-in-out.
- Liên tục không có điểm nghỉ (spinner, marquee, progress): linear.
- Muốn đàn hồi: overshoot bezier (y > 1) hoặc spring. Overshoot chỉ nên ≤ 10% với UI.

## Spring

Dùng khi muốn chuyển động có thể ngắt và tự nhiên (kéo thả, gesture). Thông số tham chiếu: stiffness 170–300, damping 20–30, mass 1 (cứng và nhanh = stiffness cao, damping vừa). Trong CSS dùng `linear()` easing để xấp xỉ spring:

```css
--spring: linear(0, 0.18 4%, 0.62 11%, 0.95 19%, 1.08 27%, 1.06 34%, 1.01 45%, 0.99 58%, 1 75%, 1);
transition: transform 600ms var(--spring);
```

Trong GSAP: `ease: "back.out(1.7)"`, `"elastic.out(1, 0.4)"`, hoặc CustomEase. Trong Remotion: `spring({frame, fps, config: {damping: 12}})`.

## Tương đương GSAP

| CSS | GSAP |
|---|---|
| ease-out quint | `power4.out` hoặc `expo.out` |
| ease-in quint | `power4.in` |
| ease-in-out | `power3.inOut` |
| overshoot | `back.out(1.5)` |
| sine | `sine.inOut` |

## Stagger

- List thường: 40–80ms mỗi item. Grid: stagger theo khoảng cách từ góc/tâm (`from: "center"`, `grid: "auto"`).
- Tổng stagger ≤ 600ms: `each = Math.min(0.06, 0.6 / n)`.
- Chars: 15–40ms; words: 60–120ms; lines: 80–150ms.
- Hướng stagger theo hướng đọc hoặc theo nguồn kích hoạt (từ điểm click tỏa ra).
- Đừng stagger khi người dùng đang chờ (loading) — hiện nhanh, stagger chỉ cho reveal.

## Cầu nối motion → thiết kế

- Lập "motion spec" 1 bảng: tên token, duration, easing, dùng cho đâu. Mọi animation tham chiếu token, không số ma thuật.
- Tính cách: Snappy (100–200ms, ease-out, không overshoot), Smooth (300–500ms, in-out), Bouncy (overshoot/spring), Precise (linear/ease-standard, ngắn). Chọn một.
