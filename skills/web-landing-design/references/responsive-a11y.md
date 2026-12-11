# Responsive, performance, accessibility

## Mobile-first
Viết CSS cho 360px trước, mở rộng bằng tiền tố Tailwind (`sm: md: lg: xl: 2xl:`). Thiết kế bằng nội dung, không bằng thiết bị.

Breakpoints (Tailwind mặc định) và kiểm tra bắt buộc:
| Mốc | Rộng | Mục đích |
|---|---|---|
| base | 360-639 | điện thoại; 1 cột, nav thu gọn |
| `sm` | ≥ 640 | điện thoại lớn/ngang; 2 cột đơn giản |
| `md` | ≥ 768 | tablet; bento 2-4 cột, nav đầy đủ có thể |
| `lg` | ≥ 1024 | laptop nhỏ; bố cục chính 12 cột |
| `xl` | ≥ 1280 | desktop; giới hạn `max-w-7xl` |
| `2xl` | ≥ 1536 | màn lớn; không giãn nội dung vô hạn |

Quy tắc:
- Container: `mx-auto max-w-7xl px-5 sm:px-8 lg:px-12`.
- Cỡ chữ lưu động: `clamp()` cho display; body 16-18px (không dưới 16px trên mobile, tránh iOS zoom khi focus input).
- Spacing section: `py-16 md:py-24 lg:py-36`.
- Bento: mobile xếp 1 cột (hoặc 2 cột với ô nhỏ), `md:grid-cols-4`, ô to dùng `md:col-span-2 md:row-span-2`.
- Ảnh/khối visual: `aspect-*` để giữ tỉ lệ; ảnh crop khác nhau mobile/desktop bằng `object-position` hoặc `<picture>`.
- Bảng giá mobile: xếp dọc, gói đề xuất đưa lên đầu hoặc dùng cuộn ngang có snap (`snap-x`) và gợi ý còn thẻ tiếp theo.
- Nav mobile: nút menu ≥ 44px, CTA chính luôn truy cập được (nút cố định đáy chỉ khi thật sự giúp chuyển đổi, không che nội dung/cookie).
- Dùng `min-h-[100svh]` thay `100vh` cho hero (thanh địa chỉ mobile). Tránh hover là cách duy nhất để lộ thông tin.
- Tránh cuộn ngang: kiểm tra phần tử có `w-screen`, `-mx-*`, chữ khổng lồ không xuống dòng (`break-words`, giảm cỡ ở base).
- Hỗ trợ ngang/dọc, chữ phóng 200%, bật `prefers-color-scheme` nếu thiết kế có hai theme.

## Performance
Mục tiêu (mobile 4G): LCP < 2,5s, CLS < 0,1, INP < 200ms.
- Hero visual: ưu tiên CSS/SVG nhẹ; nếu dùng ảnh, định dạng AVIF/WebP, kích thước đúng, `fetchpriority="high"` cho ảnh LCP, KHÔNG `loading="lazy"` cho ảnh trên fold.
- Ảnh dưới fold: `loading="lazy" decoding="async"`; luôn có `width`/`height` hoặc `aspect-ratio` để tránh CLS.
- Font: `preconnect` tới `fonts.googleapis.com` và `fonts.gstatic.com`, `display=swap`, ≤ 2 họ, ≤ 4 weight; chỉ nạp subset cần (latin, vietnamese).
- JS: vanilla, `defer`, ít; dùng `IntersectionObserver` cho reveal thay vì scroll listener; không thư viện nặng chỉ để hiệu ứng nhỏ.
- Tailwind CDN: chỉ prototype (chạy JIT trong trình duyệt, tốn thời gian). Production: build bằng Tailwind CLI, purge, minify; báo người dùng điều này.
- Blur/backdrop-filter, filter lớn, noise full-screen: dùng ít; noise là một lớp `fixed` đơn, không animate.
- Video nền: `muted playsinline loop`, poster, tắt trên mobile nếu nặng, tôn trọng `prefers-reduced-data` nếu có thể.
- Không chặn render bằng script ở `<head>` (trừ cấu hình tailwind bắt buộc).

## Accessibility (mục tiêu WCAG 2.2 AA)
- Cấu trúc: `header`, `nav`, `main`, `section` có `aria-labelledby`, `footer`; đúng 1 `h1`; không nhảy cấp heading.
- Tương phản: chữ thường ≥ 4,5:1; chữ lớn (≥ 24px hoặc 19px đậm) và thành phần UI ≥ 3:1. Cẩn thận chữ xám trên nền tối, chữ trên ảnh (thêm lớp phủ), glassmorphism.
- Focus: `:focus-visible` rõ (vòng 2-3px, offset), không `outline: none` mà không thay thế; thứ tự tab theo thứ tự thị giác; thêm "Skip to content" link.
- Bàn phím: mọi tương tác dùng `button`/`a` thật; menu mobile mở/đóng bằng bàn phím, `aria-expanded`, Esc để đóng; FAQ dùng `details/summary`.
- Target: ≥ 44x44px (tối thiểu 24x24 theo WCAG 2.2) và có khoảng cách.
- Hình: `alt` mô tả mục đích (không "hình ảnh của..."); trang trí `alt=""` hoặc `aria-hidden="true"` cho SVG decor; icon-only button có `aria-label`.
- Form: `label` gắn `for`/bọc input, `type`/`autocomplete` đúng (`email`, `tel`, `name`), thông báo lỗi bằng chữ (không chỉ màu), `aria-live="polite"` cho thông báo kết quả, `required` + mô tả lỗi.
- Motion: bọc hiệu ứng trong `@media (prefers-reduced-motion: no-preference)` hoặc tắt khi `reduce`; không nhấp nháy > 3 lần/giây; carousel/marquee phải dừng được.
- Màu không phải kênh thông tin duy nhất (link có gạch chân hoặc dấu hiệu khác).
- Ngôn ngữ: `<html lang="vi">`; đoạn tiếng Anh xen kẽ có thể gắn `lang="en"`.
- Link: văn bản mô tả được ("Xem bảng giá"), tránh "Click here"; link mở tab mới có thông báo.

## SEO & chia sẻ cơ bản
- `<title>` ≤ 60 ký tự có từ khóa + thương hiệu; `meta description` 140-160 ký tự có CTA.
- Open Graph: `og:title`, `og:description`, `og:image` (1200x630), `og:type`, `og:locale="vi_VN"`; `twitter:card`.
- `canonical`, favicon (SVG + 180px apple-touch), `theme-color`.
- JSON-LD: `Organization` hoặc `Product`, `FAQPage` nếu có FAQ.
- URL ảnh/OG phải tuyệt đối khi lên production.

## Theo dõi chuyển đổi (nếu được yêu cầu)
Gắn `data-cta="hero|pricing|final"` cho các nút CTA để dễ đo; để chỗ gắn GA4/Pixel/Clarity trong một khối comment, không tự gắn ID giả. Tuân thủ banner cookie nếu cần theo đối tượng.

## Cách tự kiểm tra
- Browser pane / DevTools: thử 360, 768, 1280; thanh Lighthouse (Performance, Accessibility, SEO).
- Tab bằng bàn phím suốt trang; phóng 200%; bật `prefers-reduced-motion` trong DevTools.
- Không có công cụ: rà code theo từng mục trên, nêu rõ phần chưa kiểm chứng trong báo cáo.
