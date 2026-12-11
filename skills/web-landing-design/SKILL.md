---
name: web-landing-design
description: "Thiết kế và code website, landing page, trang bán hàng khác biệt, không rập khuôn (HTML + Tailwind, React khi cần): mục tiêu chuyển đổi, hướng thẩm mỹ, cấu trúc section, copy, responsive mobile-first, hình ảnh, hiệu năng. Luôn dùng khi làm hoặc sửa website, landing page, trang giới thiệu nhà hàng/ công ty/ khoá học, trang bán một sản phẩm."
---

# web-landing-design

Mục tiêu: một trang web trông như do studio thiết kế làm, có quan điểm thẩm mỹ rõ, phục vụ một mục tiêu chuyển đổi duy nhất. Không làm trang "template SaaS tím gradient + 3 card icon".

Nền tảng typography, hệ màu, spacing, grid: xem skill **design-foundations** (không lặp lại ở đây). Nguyên lý/easing/timing chuyển động: xem skill **motion-design**; dựng web animation (ScrollTrigger, parallax, Framer Motion, Three.js): xem skill **motion-web-design**.

## Khi nào đọc file nào

| Tình huống | Đọc |
|---|---|
| Cần chọn / mô tả hướng thẩm mỹ, token cụ thể (font, màu, radius, layout) | `references/aesthetic-directions.md` |
| Viết nội dung từng section, headline, CTA, FAQ, pricing | `references/sections-copy.md` |
| Responsive, breakpoints, performance, accessibility, SEO, checklist chi tiết | `references/responsive-a11y.md` |
| Bắt đầu code | copy `assets/landing-template.html` làm khung |

## Quy trình (làm tuần tự)

### 1. Brief - hỏi trước khi vẽ
Nếu người dùng chưa nói, hỏi gọn (tối đa 5 câu, gộp 1 lượt; nếu họ muốn "cứ làm đi" thì tự giả định và ghi rõ giả định ở cuối):
1. **Mục tiêu chuyển đổi duy nhất** (primary CTA): đăng ký waitlist, đặt demo, mua, tải app, liên hệ, đặt lịch...
2. **Đối tượng**: ai, ở đâu, thiết bị chính (VN thường mobile > 70%), mức độ hiểu sản phẩm.
3. **Sản phẩm / giá trị cốt lõi** trong một câu; điểm khác biệt thật; bằng chứng có sẵn (số liệu, logo khách, review).
4. **Tone & tham chiếu**: 2-3 trang web họ thích / ghét; thương hiệu có sẵn font/màu/logo chưa.
5. **Ngôn ngữ & ràng buộc**: tiếng Việt / Anh / song ngữ; có ảnh thật không; có cần form thật/backend không.

### 2. Chọn hướng thẩm mỹ (bắt buộc commit một hướng)
Chọn MỘT trong: **editorial**, **brutalist**, **luxury**, **tech-minimal**, **playful**, hoặc pha tối đa 2 hướng có chủ đích (xem `aesthetic-directions.md`). Viết ra 5 dòng "design brief" trước khi code:
- Hướng + lý do hợp với đối tượng
- Cặp font (display + body, có hỗ trợ tiếng Việt)
- Bảng màu: nền, chữ, 1 accent chính, 1 accent phụ tùy chọn
- Một "signature move" khiến trang nhớ được (vd chữ khổng lồ cắt viền, bento lệch, khối màu đặc, cursor tùy biến, số liệu cực lớn)
- Cái gì bị CẤM trong trang này (vd không gradient tím, không emoji làm icon, không bóng đổ mềm)

### 3. Cấu trúc & copy
Dựng khung theo mục "Cấu trúc landing" dưới đây, viết copy thật (không lorem ipsum) theo `sections-copy.md`. Copy viết TRƯỚC layout; headline quyết định cỡ chữ, không phải ngược lại.

### 4. Code
- Mặc định: **1 file HTML** + Tailwind CDN + Google Fonts + JS vanilla tối thiểu. Bắt đầu từ `assets/landing-template.html`, đổi tokens trong `<style>` `:root` và `tailwind.config`.
- React chỉ khi được yêu cầu: component theo section, dữ liệu (features, pricing, faq) tách thành mảng const, giữ nguyên class Tailwind và tokens.
- Mobile-first: viết style cho 360px trước, thêm `md:` `lg:` sau.
- Ảnh: nếu không có ảnh thật, dùng khối màu / pattern CSS / SVG inline / gradient mesh có kiểm soát; KHÔNG hotlink ảnh stock ngẫu nhiên, không để ô vuông xám trống. Nếu cần placeholder, ghi rõ chú thích `<!-- thay ảnh: ... -->`.

### 5. Kiểm tra & giao
Chạy checklist cuối file này. Mở thử ở 360 / 768 / 1280 nếu có công cụ (browser pane); nếu không, rà code theo checklist. Giao: đường dẫn file, hướng thẩm mỹ đã chọn, giả định, các chỗ cần người dùng thay (logo, ảnh, số liệu, link CTA).

## Cấu trúc landing

Thứ tự mặc định (bỏ section không có nội dung thật, đừng độn):

1. **Nav** - logo, 3-5 link, 1 CTA. Sticky có chừng mực; mobile: menu gọn, CTA luôn thấy.
2. **Hero** - headline (lợi ích, không phải tên tính năng) + subhead 1-2 câu + CTA chính + CTA phụ + một visual mạnh (product shot, số liệu khổng lồ, ảnh, khối màu). Trong 5 giây người lạ phải biết: đây là gì, dành cho ai, làm gì tiếp.
3. **Social proof** ngay dưới hero - logo khách, số người dùng, rating, "được nhắc trên...". Chỉ dùng bằng chứng thật; chưa có thì bỏ hoặc thay bằng số liệu vấn đề.
4. **Problem / Why** (tùy chọn) - 1 câu đau của khách, đặt tên đúng nỗi đau.
5. **Features / Benefits** - bento grid hoặc danh sách lệch nhịp; mỗi ô: benefit trước, tính năng sau. Tối đa 4-6 ô.
6. **How it works** - 3 bước đánh số, mỗi bước 1 động từ + kết quả.
7. **Showcase / Case study** (tùy chọn) - 1 kết quả cụ thể có số.
8. **Pricing** - 2-3 gói, nhấn 1 gói đề xuất, nêu rõ ai hợp gói nào, FAQ giá liền kề.
9. **Testimonials** - có tên, vai trò, kết quả cụ thể; 1 quote lớn tốt hơn 6 quote nhỏ.
10. **FAQ** - 5-7 câu, trả lời phản đối thật (giá, rủi ro, thời gian, hoàn tiền, bảo mật).
11. **Final CTA** - lặp lại lời hứa + đúng CTA chính, giảm ma sát (không cần thẻ, hủy bất kỳ lúc nào).
12. **Footer** - link, liên hệ, pháp lý, MST/địa chỉ nếu bán hàng ở VN, mạng xã hội.

Quy tắc nhịp: xen kẽ section dày (bento, pricing) với section thoáng (quote lớn, số liệu); đổi nền (sáng/tối/accent) mỗi 2-3 section để tạo nhịp cuộn. CTA chính xuất hiện ≥ 3 lần (nav, hero, cuối) với CÙNG một nhãn/hành động.

## Kỹ thuật thị giác cao cấp (dùng có chọn lọc, mỗi trang 2-3 kỹ thuật)

- **Typography cỡ lớn**: headline `clamp(2.75rem, 9vw, 9rem)`, line-height 1.1-1.2 (không dưới 1.1 khi headline nhiều dòng có dấu), letter-spacing không âm hơn -0.02em; tương phản cỡ chữ ≥ 4:1 giữa headline và body. Kiểm tra dấu tiếng Việt không bị cắt (`overflow` thận trọng).
- **Bento grid**: `grid` 12 cột (hoặc 4) với ô to nhỏ khác nhau, `gap` nhất quán, radius thống nhất; mỗi ô một ý, 1 ô "anh hùng" chiếm 2x2. Không để ô giống hệt nhau cả lưới.
- **Khối màu & ảnh**: nền đặc táo bạo cho 1-2 section, ảnh cắt sát (full-bleed), duotone/`mix-blend-mode` cho ảnh stock cho đồng bộ, ảnh crop bất đối xứng.
- **Noise/grain**: lớp SVG `feTurbulence` opacity 0.04-0.08 phủ toàn trang (`pointer-events:none`), có sẵn trong template; giúp bề mặt bớt "số".
- **Glassmorphism có chừng mực**: chỉ cho nav/card nổi trên nền có hình/màu phía sau; `backdrop-blur-md`, nền `white/10`, viền 1px `white/20`; không lồng nhiều lớp; luôn kiểm tra tương phản chữ.
- **Chi tiết tạo cảm giác "đắt"**: viền 1px thay vì bóng đổ, lưới/đường kẻ mảnh, số thứ tự mono, nhãn nhỏ viết hoa tracking rộng, góc bo nhất quán, khoảng trắng hào phóng (section `py-24 lg:py-40`).
- **Motion**: chỉ dùng reveal-on-scroll nhẹ + hover/focus rõ ràng, tôn trọng `prefers-reduced-motion` (template đã có). Hiệu ứng nâng cao: nguyên lý/easing/timing xem skill **motion-design**; dựng web animation (ScrollTrigger, parallax, Framer Motion, Three.js) xem skill **motion-web-design**.

## Output & kỹ thuật mặc định

- Một file `index.html`, `lang="vi"` (hoặc `en`), meta viewport, title, description, Open Graph cơ bản.
- Font: Google Fonts có subset `vietnamese` (xem gợi ý cặp font trong `aesthetic-directions.md`); `display=swap`; tối đa 2 họ, 3-4 weight.
- Tailwind CDN chỉ dành cho prototype/giao nhanh; nói rõ với người dùng rằng production nên build Tailwind (CLI) để giảm dung lượng.
- Icon: SVG inline đơn giản (stroke 1.5), không emoji làm icon chính.
- Form: nếu chưa có backend, dùng `action` placeholder + ghi chú nơi gắn (Formspree, Google Apps Script, API riêng); validate cơ bản bằng HTML5.
- Token hóa: màu/font/radius qua CSS variables ở `:root` để đổi hướng thẩm mỹ nhanh.

## Chống "generic" - tự hỏi trước khi giao

- Có thể đổi logo và tên sang công ty khác mà trang vẫn đúng? Nếu có -> copy quá chung, viết lại.
- Có đang dùng: gradient tím-xanh, card bo lớn bóng mềm đồng đều, Inter mặc định, 3 cột icon+tiêu đề+2 dòng, hero căn giữa với ảnh mockup trôi nổi? Nếu có cả 3 -> đổi hướng.
- Có một thứ mà người xem sẽ kể lại không? (signature move)
- Headline có nói được kết quả cho khách, hay chỉ mô tả sản phẩm?

## Checklist trước khi giao

Copy & chuyển đổi
- [ ] Một mục tiêu duy nhất; CTA chính cùng nhãn ở nav, hero, cuối trang
- [ ] Headline hero nêu lợi ích + đối tượng; không lorem ipsum, không số liệu/logo bịa (nếu là placeholder phải đánh dấu rõ)
- [ ] FAQ trả lời phản đối thật; pricing rõ ràng, có gói đề xuất

Thiết kế
- [ ] Đã commit 1 hướng thẩm mỹ; cặp font hiển thị đúng dấu tiếng Việt (thử "Ắ Ề Ổ Ữ Ự ặ ệ ộ")
- [ ] Tối đa 1 accent chính; tương phản chữ đạt WCAG AA (4.5:1 body, 3:1 chữ lớn)
- [ ] Spacing theo thang nhất quán; không section nào trống/lệch nhịp; không ô ảnh xám trống

Responsive & chất lượng
- [ ] Đẹp ở 360, 390, 768, 1024, 1280, 1536; không cuộn ngang; tap target ≥ 44px
- [ ] Heading có cấu trúc h1 > h2 > h3, 1 h1 duy nhất; landmark `header/main/footer`, `nav`
- [ ] Mọi `img` có `alt` (hoặc `alt=""` nếu trang trí) + `width/height`; ảnh dưới fold `loading="lazy"`
- [ ] Focus ring thấy được; điều hướng bằng bàn phím được; `prefers-reduced-motion` tôn trọng
- [ ] Không chặn render bằng script nặng; tổng trang nhẹ (mục tiêu < 1 MB không kể font)
- [ ] Meta title/description/OG; favicon; `lang` đúng
- [ ] Báo lại người dùng: giả định đã đặt, chỗ cần thay (logo, ảnh, số liệu, link CTA, form endpoint)
