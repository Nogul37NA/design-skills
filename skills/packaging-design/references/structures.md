# Kết cấu, vật liệu, gia công bao bì

## Chọn kiểu theo sản phẩm
| Sản phẩm | Kiểu gợi ý | Lưu ý |
|---|---|---|
| Hộp nhẹ (trà, mỹ phẩm nhỏ, phụ kiện) | **Hộp gài thẳng** (straight tuck end), hộp gài ngược | Rẻ, phổ biến; `gen_dieline.py tuck` |
| Hộp bánh/thực phẩm khô | **Hộp âm dương** (lid & base), hộp có cửa sổ | Cửa sổ PET dán trong; chừa mép dán >= 5 mm |
| Quà cao cấp | Hộp cứng nam châm, hộp rút (drawer), hộp bồi | Bìa carton 1.5-3 mm bọc giấy mỹ thuật; hỏi nhà in khuôn |
| Hàng gửi online | Hộp carton sóng (mailer, E-flute/B-flute) | In flexo/offset bồi; thiết kế nhận diện mặt trong |
| Bọc ngoài (không nắp) | **Bao lồng** (sleeve), đai (belly band) | `gen_dieline.py sleeve`; nhẹ, đổi mẫu mùa |
| Chai, lọ, lon | **Nhãn quấn** (wrap label), nhãn thân + nhãn cổ | `gen_dieline.py label`; decal giấy/PP/trong |
| Túi giấy | Túi quai xách giấy kraft/couche | Đáy gấp 80-120 mm; quai xoắn giấy/dây dù |
| Gói (snack, cà phê, gia vị) | Túi zip đứng (doypack), túi 3 biên, túi hút chân không | Film nhiều lớp; in bóng/ mờ, cửa sổ trong; chọn nhà in bao bì mềm |
| Ống/ly/cốc | Ly giấy 1-2 lớp, ống kem, tuýp | In offset/flexo trên chất liệu, khuôn riêng |
| Thẻ treo, tag | Giấy 300-350 gsm, đục lỗ | 50 x 90 mm điển hình |

## Tính kích thước hộp giấy
- **Hộp trong** = sản phẩm + khoảng hở. Hộp mỏng (giấy 250-350 gsm): +2 đến 3 mm mỗi chiều. Hộp cứng bồi: +1.5 đến 2 mm; nam châm: +2 đến 3 mm.
- Hộp 3 chiều ghi **W (rộng mặt trước) x D (sâu/hông) x H (cao)** theo kích thước **trong**; nhà in có thể quy ước khác: xác nhận bằng bản vẽ.
- Tai dán 10-15 mm; lưỡi gài 12-18 mm (gài ngược: dài hơn); tai chắn bụi ~90% độ sâu.
- Giấy dày làm các nắp lệch: cộng 0.3-0.5 mm cho mỗi lớp chồng; yêu cầu **mẫu trắng**.
- **Nhãn quanh chai**: chu vi = pi x đường kính; cộng 5-8 mm chồng; nhãn cách mép cổ/đáy >= 1-2 mm; chữ cách mép chồng >= 3 mm. Chai thon, vát: đo phần rộng nhất của vùng dán.
- Túi giấy: rộng x cao x hông đáy (ví dụ 220 x 280 x 100); quai cách miệng 25-40 mm.

## Giấy và vật liệu
| Vật liệu | Dùng cho | Ảnh hưởng thiết kế |
|---|---|---|
| Duplex (xám/trắng) 250-400 gsm | Hộp thực phẩm khô, mỹ phẩm | In offset tốt; mặt sau xám nếu không phủ trắng |
| Ivory/Bristol 250-350 gsm | Hộp nhỏ, thẻ | Cứng, trắng/kem |
| Couche 150-300 gsm | Túi giấy, brochure, nhãn dán | Màu rực nhất, hợp cán màng |
| Kraft nâu / trắng | Túi, hộp ecofriendly | Màu in tối và đục; dùng 1-2 màu, ép kim/ dập hợp |
| Giấy mỹ thuật (texture) | Hộp quà, danh thiếp | Hút mực; chữ nhỏ dễ nhoè: tăng cỡ |
| Carton sóng E/B/BC | Hộp ship, hộp lớn | Bề mặt gợn: ảnh/chữ nhỏ bị răng cưa; flexo hạn chế chi tiết nhỏ |
| PET/PVC/PP trong | Cửa sổ, hộp trong, túi | Chi tiết trắng cần lớp mực trắng; tách lớp trắng |
| Màng ghép (BOPP/PET/PE/AL) | Túi snack, cà phê | In ống đồng; thiết kế cần dải trống cho đường hàn |

## Gia công thường gặp
Xem `print-production/references/finishing.md`. Bổ sung cho bao bì:
- **Cán màng + UV chọn vùng + ép kim**: tổ hợp phổ biến cho hộp cao cấp; chỉ chọn 1-2 hiệu ứng.
- **Dập nổi** hợp logo và chữ lớn (nét >= 0.5 mm); không dập nổi chữ nhỏ.
- **Cửa sổ**: vẽ đường CUT riêng, chừa 3-5 mm viền quanh; dán film mặt trong.
- **Bế hình**, **cấn bẻ**, **dán hộp tự động** (máy dán yêu cầu tai dán đúng quy cách).
- Hộp thực phẩm: cần giấy/mực/keo **an toàn thực phẩm**; hỏi nhà in có chứng nhận.

## Khuôn bế và quy ước màu
- Đường CUT nét liền hồng #E6007E; FOLD nét đứt xanh #00A0E3; vùng không in/keo: tô sọc xám và ghi chú.
- Khuôn nằm trang riêng hoặc lớp riêng trong PDF; đặt tên lớp: `CUT`, `FOLD`, `GLUE`, `FOIL_*`, `SPOT_UV`.
- Luôn gửi **khuôn của nhà in** nếu họ có sẵn (khuôn tiêu chuẩn tiết kiệm tiền khuôn bế); `gen_dieline.py` chỉ là điểm xuất phát để trao đổi và đặt thiết kế.

## Lưu ý vận chuyển, lưu kho
- Chiều thớ giấy chạy theo chiều cao hộp (gấp nếp dọc thớ): hỏi nhà in.
- Số hộp/thùng, xếp pallet, độ chịu nén (carton): ảnh hưởng độ dày vật liệu.
- Chống ẩm cho hộp thực phẩm/giấy kraft: phủ UV/PE hoặc cán màng.
