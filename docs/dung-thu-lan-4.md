# Văn Bản Chuẩn: văn thư dùng thử lần 4

- Ngày: 07/12/2026. Commit `e726e70` (`main`, sau khi gộp #49 → #56).
- Người dùng thử: tác nhân đóng vai văn thư, chạy độc lập (không được biết các thay đổi gần đây).
- Dữ liệu: toàn bộ giả lập. Đã thử 20 tệp nhập (TXT, DOCX, PDF có lớp chữ, ảnh, PDF quét, tệp lỗi), 4 văn bản soạn mới, 4 lần chuyển sang khung soạn, giao diện ở 1000 px và 1440 px.

## Bảng điểm (thang 10)

| Nhóm | Lần 3 | Lần 4 | Lý do chính |
|---|---|---|---|
| Xuất Word | 8,5 | 8 | Thể thức chuẩn, nhưng Word mang theo lỗi bảng từ bước nhập |
| Nhập Word/TXT | 8 | 6,5 | Mất số tự động của Word, mất ô gộp bảng DOCX, "Số:  45 /TTr-UBND" mất ký hiệu, trích yếu > 120 ký tự, khối ký canh Tab |
| Soạn mới | 8 | 7,5 | Mẫu đúng; lỗi nặng: chuyển sang khung soạn tự chèn "KT. CHỦ TỊCH" từ Hồ sơ |
| Nhập PDF | 7,5 | 6,5 | Mất dòng 2 V/v, bảng sang trang có hàng tiêu đề rỗng, STT ≥ 10 dồn cột, ngắt giữa câu |
| Giao diện | 7 | 7,5 | Rõ ràng, có hướng dẫn; thanh trạng thái bị bóp ở 1000 px, báo lỗi tệp hỏng chung chung |
| Nhập ảnh / PDF quét | 5,5 | 6 | Ảnh rõ, nghiêng nhẹ, bảng không kẻ gần đúng; bảng kẻ ô nghiêng 1° vẫn đọc sai số mà không báo; ảnh mờ không được cảnh báo |

Lần 4 thử với nhiều kiểu văn bản "như văn thư vẫn soạn" hơn lần 3 (DOCX số tự động, khối ký canh Tab, ô gộp, số ký hiệu có dấu cách). Vì vậy một số điểm giảm do bộ thử rộng hơn, không hẳn do mã kém đi.

## Lỗi nghiêm trọng

- **N1.** Chuyển sang khung soạn tự chèn hình thức ký và chức vụ sau "KT." lấy từ Hồ sơ vào văn bản ký trực tiếp, không cảnh báo (`app.js`, nút "Sửa đầy đủ thông tin văn bản"). **Đã kiểm lại: đúng.**
- **N2.** PDF Công văn mất dòng 2 của trích yếu V/v, khi cột Quốc hiệu đứng sau dòng V/v trong chữ của PDF.
- **N3.** "Số:  45 /TTr-UBND" chỉ còn "45"; "Số: 215 /UBND-VP" chỉ còn "215". **Đã kiểm lại: đúng.**
- **N4.** DOCX bảng tiêu đề 2 tầng (ô gộp `gridSpan`, `vMerge`): mất gộp, tiêu đề lệch cột ở cả bản gốc, bản chuẩn hóa và Word.
- **N5.** Ảnh bảng kẻ ô nghiêng 1°: đọc sai số ("8.315,5" thành "83155", "21" thành "2"), mất tên đơn vị, không đánh dấu kém tin cậy.
- **N6.** PDF quét: Tiêu ngữ đọc sai ("Đặc lập") làm mất dòng 2 của tên cơ quan.

## Lỗi trung bình

- **T1.** PDF bảng sang trang: hàng tiêu đề rỗng, chữ tiêu đề thành đoạn văn phía trên; STT 10–24 dồn sang cột tên.
- **T2.** DOCX mất số thứ tự tự động (`numbering.xml`).
- **T3.** DOCX khối ký canh bằng Tab bị trộn vào Nơi nhận.
- **T4.** Trích yếu một dòng trên 120 ký tự không được nhận.
- **T5.** Biên bản TXT: tên thư ký là "Trịnh Thị Mai" ("Mai" cũng là họ) nên không tách được tên, vì khoảng trắng bị gộp trước khi tách. Ứng dụng có báo "Chưa xác định được khối ký".
- **T6.** Quyết định, Tờ trình nhập vào bị bỏ chữ "Về việc" ở trích yếu (khác bản gốc và khác khung Soạn mới).
- **T7.** PDF ngắt đoạn giữa câu khi dòng kết thúc bằng dấu phẩy, hoặc dòng sau mở đầu bằng số hay chữ hoa.
- **T8.** Phụ lục hoặc danh sách nhập từ ảnh bị ép thành Báo cáo, mang tên cơ quan và Nơi nhận của Hồ sơ.
- **T9.** Ảnh mờ, nhỏ: không nhận ra phần đầu, đọc sai giờ, không khuyên quét lại.

## Lỗi nhẹ

- **L1.** Biên bản nhập tự thêm Nơi nhận "- Lưu: VT, VP." từ Hồ sơ.
- **L2.** "Kính gửi" một nơi trong Word không canh giữa.
- **L3.** Tên cơ quan bị ngắt dòng trong PDF gốc được giữ nguyên chỗ ngắt.
- **L4.** Thanh trạng thái bị bóp ở khung 1000 px.
- **L5.** Tệp DOCX hỏng báo lỗi chung chung; TXT rỗng không được nhắc.
- **L6.** Ngày 31/02: bản xem trước lặng lẽ để trống, lúc xuất Word không nhắc lại.
- **L7.** Muốn chèn bảng khi soạn phải gõ cú pháp "| a | b |" mà không có hướng dẫn; dòng Tổng cộng không in đậm.

## Đề xuất ưu tiên (của người dùng thử)

1. Sửa N1 (sai thẩm quyền ký, không cảnh báo).
2. Không làm rơi chữ ở phần đầu văn bản: N2, N3, N6, T4.
3. Bảng: N4 (ô gộp DOCX), T1 (PDF).
4. DOCX như văn thư vẫn soạn: T2, T3, T5.
5. Nhận dạng ảnh: N5, T8, T9.

Các tệp thử và kết quả nằm trong thư mục tạm của phiên, không lưu lâu dài; tái hiện lại bằng mô tả ở trên.
