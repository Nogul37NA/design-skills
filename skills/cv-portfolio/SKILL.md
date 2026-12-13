---
name: cv-portfolio
description: "CV/ sơ yếu lý lịch, thư xin việc và portfolio cá nhân: định vị theo vị trí, gạch ý có kết quả và số, bố cục qua ATS, CV tiếng Anh, đối chiếu tin tuyển dụng; chọn dự án và viết case study cho portfolio, web và PDF. Luôn dùng khi viết CV, thư xin việc, cover letter, làm portfolio, kể cả khi chỉ cần viết nhanh một lá thư ứng tuyển."
---

# CV và portfolio

CV có **vài giây** để trả lời một câu hỏi: người này có đáng gọi phỏng vấn cho **vị trí này** không. Portfolio trả lời câu tiếp theo: người này **nghĩ và làm** thế nào. Cả hai là tài liệu thuyết phục viết cho một người đọc bận rộn - không phải bản kê khai đời mình.

Liên quan: `business-documents` (hồ sơ năng lực công ty, thư), `web-landing-design` (trang portfolio), `editorial-layout` (portfolio PDF nhiều trang), `design-foundations`, `typography-lettering`, `ux-writing`, `photo-art-direction` (ảnh chân dung, ảnh dự án).

## Nguyên tắc không thoả hiệp

- **Không bịa**: không thêm chức danh, công ty, bằng cấp, con số, kỹ năng người dùng không có. Thiếu số thì hỏi, hoặc viết kết quả định tính; chỗ chưa có dữ liệu để trống cho người dùng điền.
- Không nhồi từ khoá, không chữ trắng ẩn để lừa máy lọc.
- Dữ liệu cá nhân của người dùng (số điện thoại, địa chỉ, ngày sinh) chỉ dùng cho tài liệu của họ.

## Quy trình

1. **Hỏi**: ứng tuyển vị trí gì, ở đâu (xin tin tuyển dụng nếu có); kinh nghiệm thật (vai trò, thời gian, việc đã làm, kết quả); CV cũ; thị trường (Việt Nam hay nước ngoài, tiếng gì); nộp qua cổng tuyển dụng hay gửi trực tiếp; có cần portfolio.
2. **Định vị**: một dòng chức danh + 2-3 câu tóm tắt nhắm vào vị trí - `references/cv-writing-design.md`.
3. **Viết gạch ý**: hành động + bối cảnh + kết quả; hỏi lại người dùng để lấy số thật.
4. Ghi vào `cv.json`, chạy `cvkit.py check`; có tin tuyển dụng thì `cvkit.py match`.
5. `cvkit.py build` ra PDF; xem trang, sửa cho gọn 1-2 trang; đọc `cv.txt` (thứ máy đọc).
6. **Portfolio**: chọn dự án, viết case study, `cvkit.py case` - `references/portfolio-case-study.md`.
7. Thư/ email ứng tuyển, LinkedIn, chuẩn bị phỏng vấn - `references/job-application.md`.

## Script

```bash
py scripts/cvkit.py check assets/cv.example.json
py scripts/cvkit.py build assets/cv.example.json --out out [--template classic|sidebar]
# -> cv.html, cv.pdf (A4), cv.png (trang 1), cv.txt (bản chữ thuần)
py scripts/cvkit.py match assets/cv.example.json --jd assets/jd.example.txt --keywords "user research"
py scripts/cvkit.py case assets/case.example.json
```
`build` cần Playwright + Microsoft Edge; các lệnh khác chỉ dùng thư viện chuẩn.

### `cv.json`
```json
{
  "lang": "vi | en", "name": "Họ tên", "title": "Chức danh/ định vị",
  "contact": {"email": "", "phone": "", "location": "Thành phố", "links": [{"label": "", "url": "https://…"}]},
  "photo": "anh.jpg",
  "summary": "2-3 câu",
  "experience": [{"role": "", "company": "", "location": "", "start": "2022-04", "end": "present", "bullets": ["…"]}],
  "projects": [{"name": "", "role": "", "url": "", "desc": "", "bullets": ["…"]}],
  "skills": [{"group": "Công cụ", "items": ["Figma", "…"]}],
  "education": [{"degree": "", "school": "", "start": "2014", "end": "2018", "notes": ""}],
  "certs": [{"name": "", "issuer": "", "year": ""}],
  "languages": [{"name": "Tiếng Anh", "level": "IELTS 7.0"}],
  "awards": [{"name": "", "year": ""}],
  "style": {"template": "classic", "accent": "#1F4E79", "font_size": 10}
}
```
- Ngày: `YYYY-MM`, `YYYY` hoặc `present`. Kinh nghiệm xếp mới nhất trước.
- `template`: **`classic`** một cột (an toàn với ATS, mặc định); **`sidebar`** hai cột có dải phụ bên phải (gửi trực tiếp cho người đọc).
- `photo` tuỳ chọn; đường dẫn tương đối so với tệp JSON.

### Script kiểm gì
- **check**: thiếu tên/ email/ điện thoại, email sai dạng; thông tin nhạy cảm (ngày sinh, giới tính, hôn nhân, số giấy tờ…); ngày sai dạng, đảo, ở tương lai (LỖI), chưa xếp mới nhất trước, khoảng trống > 6 tháng; chỗ chưa điền (LỖI); tóm tắt quá dài; từ sáo rỗng; gạch ý thiếu/ quá dài/ quá ngắn/ mở đầu yếu ("Chịu trách nhiệm…")/ ngôi thứ nhất/ lặp; dưới 30% gạch ý có con số; thanh chấm điểm kỹ năng; quá 25 kỹ năng; liên kết không https; nghề sáng tạo thiếu liên kết portfolio.
- **build**: số trang thật của PDF, trang cuối gần trống, chữ tràn khung, phông không nạp.
- **match**: rút từ khoá từ tin tuyển dụng (thuật ngữ viết hoa/ viết tắt, cụm hai từ lặp, từ bạn đưa bằng `--keywords`) và báo cái nào chưa có trong CV.
- **case**: thiếu vai trò, tóm tắt, phần vấn đề/ quá trình/ kết quả/ bài học; kết quả không có số; quá trình không nêu lý do quyết định; quá dài/ quá ngắn; ảnh thiếu alt/ chú thích; dự án bảo mật chưa xin phép.

## Giới hạn - nói rõ

- Script soát **hình thức và dấu hiệu**, không biết nội dung có thật hay có liên quan vị trí không. Ngưỡng (32 từ/ gạch ý, 30% có số, 25 kỹ năng, 1-2 trang) là quy tắc kinh nghiệm.
- `match` rút từ khoá bằng quy tắc đơn giản; tỉ lệ in ra **không phải điểm ATS** - mỗi hệ thống chấm một kiểu và không ai công bố công thức. Đọc tin tuyển dụng bằng mắt vẫn là bước chính.
- Quy ước CV khác nhau theo nước, ngành, công ty (ảnh, ngày sinh, độ dài). Tài liệu nêu thông lệ phổ biến; nơi tuyển yêu cầu khác thì theo nơi tuyển. Phần liên quan luật lao động, phân biệt đối xử, bản quyền tác phẩm làm thuê là thông tin chung, không phải tư vấn pháp lý.
- Hai mẫu dựng sẵn là mẫu sạch, trung tính. CV cho nghề thiết kế cần dấu ấn riêng thì dùng làm khung nội dung rồi thiết kế tiếp.
- Không bảo đảm được việc qua vòng hồ sơ - chỉ giảm lý do bị loại vì trình bày.

## Kiểm trước khi gửi

- [ ] Đọc 6 giây đầu: thấy tên, chức danh, công việc gần nhất, 1-2 kết quả nổi bật
- [ ] Mọi thông tin đúng sự thật, kiểm chứng được; số liệu có nguồn bạn giải thích được khi phỏng vấn
- [ ] Chỉnh theo vị trí này: tóm tắt, thứ tự gạch ý, từ ngữ khớp tin tuyển dụng
- [ ] 1 trang (dưới ~5-7 năm kinh nghiệm) hoặc 2 trang; không trang cuối lơ lửng vài dòng
- [ ] Gạch ý mở bằng động từ, phần lớn ý quan trọng có kết quả đo được
- [ ] Không lỗi chính tả, dấu tiếng Việt đúng; ngày tháng một kiểu; không chỗ trống chưa điền
- [ ] Email nghiêm túc, số điện thoại đúng, liên kết bấm được và mở đúng
- [ ] PDF có chữ chọn được (không phải ảnh), tên tệp `HoTen_ViTri_CV.pdf`, dưới ~2 MB
- [ ] `cv.txt` đọc vẫn đúng thứ tự và đủ ý
- [ ] Portfolio: 3-6 dự án mạnh nhất, mỗi bài nói rõ vai trò của bạn và kết quả; dự án bảo mật đã được phép hoặc đã che
- [ ] Nhờ một người khác đọc lại

## Tài liệu tham khảo

- `references/cv-writing-design.md` - định vị, cấu trúc, viết gạch ý, từng trường hợp (mới ra trường, chuyển ngành, khoảng trống), thiết kế trang, ATS, CV tiếng Anh
- `references/portfolio-case-study.md` - chọn dự án, cấu trúc case study, trang chủ, hình ảnh, NDA, PDF và web, theo nghề
- `references/job-application.md` - đọc tin tuyển dụng, thư/ email ứng tuyển, LinkedIn, trình bày portfolio khi phỏng vấn, theo dõi, lỗi thường gặp
