# Văn Bản Chuẩn: văn thư dùng thử lần 6

- Ngày: 08/12/2026. Commit `dddb1f5` (`main`, sau #66–#82).
- Người dùng thử: tác nhân đóng vai văn thư, chạy độc lập.
- **Phần A:** chạy lại 36 tệp của lần 4 và lần 5. **Phần B:** 18 tệp mới (C01–C18) nhắm vào 12 tính năng vừa sửa.
- **Soạn mới:** 6 tình huống và 8 lần chuyển văn bản nhập sang khung soạn. Hồ sơ đặt KT.
- In 7 tệp Word ra ảnh bằng LibreOffice. Dữ liệu toàn bộ là giả lập. Tệp thử: `/tmp/claude-0/s/549820362075/scratchpad/vanthu6/`.

## Bảng điểm (thang 10)

| Nhóm | Lần 4 | Lần 5 | Lần 6 | Lý do chính (lần 6) |
|---|---|---|---|---|
| Xuất Word | 8 | 8 | 8 | Giữ "Về việc", hỏi lại khi ngày 31/04; còn Tổng cộng không đậm, ô gộp dọc mất gộp, Soạn mới không hỏi ngày sai |
| Nhập Word/TXT | 6,5 | 7 | **8** | V/v nhiều dòng, "Về việc", số tự động đậm, thông báo lỗi tệp đều đúng; còn tiêu đề gộp ngang lặp chữ |
| Soạn mới | 7,5 | 8 | **8,5** | Không còn lấy người ký Hồ sơ cho văn bản cơ quan khác; còn ngày sai bị bỏ trống không hỏi |
| Nhập PDF | 6,5 | 7 | **7,5** | Tên cơ quan nhiều dòng, nối sau dấu phẩy/"của"/"và" đúng; còn ngắt sau danh từ, ngày ban hành xuống 2 dòng bị mất |
| Giao diện | 7,5 | 7,5 | **8** | 1000 px không tràn, xem trước rộng 520 px; thông báo nhanh che nút Xuất Word ~8,6 giây |
| Nhập ảnh / PDF quét | 6 | 6 | **6,5** | Có cảnh báo ngày, số, đơn vị, ảnh nhỏ; nhận "CỘNG HOÀ"; còn mất khối ký ở ảnh rõ, "98,1" thành "981" không báo |

## Phần A: lỗi lần 5

| Lỗi | Kết quả |
|---|---|
| N1 V/v nhiều dòng | Hết |
| N2 ô gộp nhân đôi số | Hết |
| N3 mất khối ký ảnh quét | Phần lớn hết (đã báo, không lấy Hồ sơ); B11 vẫn mất |
| N4 số/ngày sai không cảnh báo | Còn một phần (B13: "14/12" → "14/2", "1.260" → "1260" không báo) |
| T1 mất "Về việc" | Hết |
| T2 ngắt đoạn PDF | Còn (sau danh từ) |
| T3 thêm Nơi nhận Hồ sơ | Hết; khung soạn vẫn nhắc "bổ sung nơi nhận" cho Biên bản |
| T4 ảnh bảng 2 tầng | Còn |
| T5 ảnh độ phân giải thấp | Hết (đã khuyên quét lại) |
| L1 ngày sai vẫn xuất | Hết ở Chuẩn hóa; còn ở Soạn mới |
| L2 đậm số tự động / căn số | Đậm hết; cột số vẫn căn giữa (chờ chủ dự án quyết) |
| L3 thông báo lỗi tệp | Hết |
| L4 xem trước nhỏ ở 1000 px | Hết |

## Phần B: 12 tính năng mới

| # | Tính năng | Kết quả |
|---|---|---|
| 1 | Cảnh báo ngày, số, đơn vị từ ảnh | Đạt một phần |
| 2 | Khuyên quét lại 300 dpi | Đạt |
| 3 | Hỏi lại khi xuất Word ngày không có thật | Đạt một phần (Soạn mới không hỏi) |
| 4 | Giữ "Về việc" / "V/v" | Đạt |
| 5 | Nối dòng PDF | Đạt một phần |
| 6 | Tên cơ quan nhiều dòng trong PDF | Đạt |
| 7 | Tổng cộng in đậm; bảng ảnh hàng nhóm | Lỗi |
| 8 | Số tự động in đậm (DOCX) | Đạt |
| 9 | Tệp .doc, TXT rỗng, DOCX hỏng | Đạt |
| 10 | Ảnh không có phần đầu | Đạt một phần (vẫn Xuất Word được) |
| 11 | "CỘNG HOÀ" kiểu cũ | Đạt |
| 12 | Khung 1000 px | Đạt |

## Lỗi nghiêm trọng

- **N1.** Ảnh bảng rõ (C11, 1640 px): "98,1" đọc thành "981" không cảnh báo; "B. CHĂN NUÔI" thành "BịbK.CHĂNNUÔI", lệch ô; ký tự rác trong tiêu đề.
- **N2.** N4 lần 5 còn ở B13: ngày lệch tháng và số hàng nghìn viết liền đứng một mình không được báo.
- **N3.** Ảnh rõ, không nghiêng vẫn mất khối ký khi "Nơi nhận" đọc sai ("Nối nhận") hoặc hai cột dính nhau (C01, C16, B11). Có cảnh báo, nhưng phải gõ lại.

## Lỗi trung bình

- **T1.** Dòng Tổng cộng không in đậm khi ô STT để trống (cách hay gặp nhất). Mã chỉ xét ô đầu (`app.js` khoảng dòng 121). Cả xem trước, Word, Soạn mới.
- **T2.** PDF ngắt đoạn sau danh từ khi dòng sau mở đầu bằng chữ hoa hoặc số ("và ngày / 10/10/2026", "xã Phú Lộc / Giả Lập", "triệu / USD").
- **T3.** Ảnh "THÔNG BẢO" (sai dấu) bị nhận thành Báo cáo, ra cả "BÁO CÁO" lẫn "THÔNG BẢO" (13, B13, C03).
- **T4.** PDF có dòng ngày ban hành xuống 2 dòng ("…năm / 2026", C18): mất ngày, địa danh lấy theo Hồ sơ dù là văn bản cơ quan khác.
- **T5.** Ảnh không có phần đầu: chưa chọn loại vẫn Xuất Word được, ra "CÔNG VĂN.docx" có Quốc hiệu, "Số: …", địa danh của Hồ sơ.

## Lỗi nhẹ

- **L1.** Soạn mới gõ 31/04 hoặc 29/02/2027: báo chung chung, xuất Word để trống ngày, không hỏi.
- **L2.** Cảnh báo nhầm: ngày dẫn chiếu văn bản khác bị báo "có thể đọc sai" (C02); số ký hiệu "37/TB-UBND" vào "Số cần xem kỹ" (C01); Biên bản vẫn nhắc bổ sung Nơi nhận; ảnh 820×600 rõ bị coi là độ phân giải thấp (chưa chắc).
- **L3.** Thông báo nhanh che và chặn nút Xuất Word ~8,6 giây ở 1000 px.
- **L4.** Tên cơ quan PDF dồn một dòng, Word ngắt "ỦY BAN NHÂN DÂN XÃ / THƯỢNG HIỀN GIẢ LẬP" (C07).
- **L5.** Bảng DOCX: tiêu đề gộp ngang lặp chữ, thừa cột trống (B03); ô gộp dọc mất gộp trong Word (B05).
- **L6.** Tệp rỗng hiện dung lượng "1 KB".
- **L7.** Cột số căn giữa (góp ý căn phải; chờ chủ dự án quyết).

## Đề xuất ưu tiên (của người dùng thử)

1. Khối ký từ ảnh: tách được khi "Nơi nhận" đọc sai và khi hai cột dính nhau (N3).
2. Cảnh báo số từ ảnh: số thập phân mất dấu phẩy, ngày lệch tháng, số hàng nghìn đứng một mình; bớt báo nhầm ngày dẫn chiếu (N1, N2, L2).
3. Tổng cộng in đậm theo bất kỳ ô nào có "Tổng cộng/Cộng" (T1).
4. Nối đoạn PDF theo độ dài dòng; đọc ngày ban hành xuống 2 dòng (T2, T4).
5. Chưa chọn loại thì khóa Xuất Word; nhận đúng tên loại sai dấu "THÔNG BẢO" (T3, T5).
