# Văn Bản Chuẩn: văn thư dùng thử lần 5

- Ngày: 07/12/2026. Commit `ffe4424` (`main`, sau 5 đợt sửa #57 → #61).
- Người dùng thử: tác nhân đóng vai văn thư, chạy độc lập (không được biết các thay đổi gần đây).
- **Phần A:** chạy lại 17 tệp của lần 4. **Phần B:** 15 tệp mới (TXT, DOCX, PDF có lớp chữ, ảnh, PDF quét).
- **Soạn mới:** 6 tình huống soạn mới và 7 lần chuyển văn bản nhập sang khung soạn. Hồ sơ cơ quan đặt KT. CHỦ TỊCH.
- Dữ liệu toàn bộ là giả lập.

## Bảng điểm (thang 10)

| Nhóm | Lần 3 | Lần 4 | Lần 5 | Lý do chính (lần 5) |
|---|---|---|---|---|
| Xuất Word | 8,5 | 8 | 8 | Thể thức đúng; còn ô gộp ngang bị nhân đôi, trích yếu mất "Về việc" |
| Nhập Word/TXT | 8 | 6,5 | **7** | Số tự động, khối ký canh Tab hoặc bảng, TL. đều đúng; còn mất dòng 2–3 của V/v, ô gộp ngang nhân đôi |
| Soạn mới | 8 | 7,5 | **8** | 6 loại đúng; còn tự điền người ký Hồ sơ khi bản nhập mất khối ký |
| Nhập PDF | 7,5 | 6,5 | **7** | Bảng 7 cột, 30 dòng sang trang đúng 100%; còn V/v 3 dòng, ngắt đoạn giữa câu |
| Giao diện | 7 | 7,5 | 7,5 | Không tràn ngang; bản xem trước khung soạn quá nhỏ ở 1000 px |
| Nhập ảnh / PDF quét | 5,5 | 6 | 6 | Bảng kẻ ô, Biên bản, Quyết định đọc khá, khung vàng bắt phần lớn số sai; còn số sai không cảnh báo, ảnh nghiêng 2,2° mất khối ký, ảnh nhỏ hỏng hẳn |

## Phần A: các tệp của lần 4

- **Nay đúng:** 01, 03 và 10 (khối ký Biên bản), 04, 05 (bảng 2 tầng), 06, 08 (bảng sang trang), 12, 14, 19, 20; tệp 15 số liệu đúng.
- **Vẫn lỗi:**
  - 02, 07: trích yếu mất "Về việc";
  - 03: tự thêm Nơi nhận từ Hồ sơ;
  - 09, 10: ngắt đoạn giữa câu;
  - 11: tên "Thôn Phong Lạc (cả xóm Bãi)" đọc thành "iu" mà không cảnh báo (các số sai thì đã được cảnh báo);
  - 13: ảnh mờ.

## Lỗi nghiêm trọng mới

- **N1.** Trích yếu V/v 3 dòng chỉ còn dòng 1. V/v 2 dòng cũng mất dòng 2 khi dòng 1 kết thúc bằng dấu phẩy. Áp dụng cho cả TXT và PDF (`import-parse.js` chỉ nối 1 dòng và loại dòng có dấu phẩy). **Đã kiểm lại: đúng.**
- **N2.** Ô gộp ngang ở hàng số liệu của bảng DOCX bị nhân đôi; dòng Tổng cộng ra "34 | 13 | 13". Lỗi do #60 rải chữ ra mọi cột gộp, kể cả ô số liệu; với hàng tiêu đề thì cách này đúng. **Đã kiểm lại: đúng.**
- **N3.** PDF quét nghiêng 2,2° mất khối ký KT. Màn Chuẩn hóa không báo mất khối ký. Khi chuyển sang khung soạn, ứng dụng điền người ký của Hồ sơ cho văn bản của cơ quan khác (có thông báo nhanh nhưng tự tắt).
- **N4.** Ảnh chữ nhỏ đọc sai số mà không cảnh báo: ngày "14/12/2026" thành "14/2/2026", "1.260" thành "1260". Đơn vị đọc sai ("km" thành "ha") cũng không được nêu.

## Lỗi trung bình

- **T1.** Trích yếu Quyết định, Tờ trình bỏ "Về việc", mở đầu bằng chữ thường.
- **T2.** PDF ngắt đoạn giữa câu.
- **T3.** Văn bản không có Nơi nhận (Biên bản, Phụ lục) bị thêm Nơi nhận của Hồ sơ.
- **T4.** Ảnh bảng 2 tầng: nhãn nhóm lệch cột, ký tự rác, chữ dính nhau.
- **T5.** Ảnh độ phân giải thấp (410×300) hỏng hẳn mà không khuyên quét lại.

## Lỗi nhẹ

- **L1.** Ngày sai (31/04) mà xuất Word vẫn báo thành công.
- **L2.** Cột số trong bảng soạn canh giữa, chưa canh phải; DOCX mất chữ đậm ở mục đánh số tự động.
- **L3.** Thông báo lỗi tệp .doc bị lặp; TXT rỗng không được báo; DOCX hỏng chỉ báo chung chung.
- **L4.** Bản xem trước khung soạn quá nhỏ ở khung 1000 px.

## Đề xuất ưu tiên (của người dùng thử)

1. Không làm rơi chữ phần đầu: nối đủ V/v nhiều dòng (N1).
2. Không nhân bản ô số liệu gộp ngang (N2).
3. Khối ký từ ảnh/PDF quét: báo mất khối ký ngay; không lấy người ký, Nơi nhận của Hồ sơ khi cơ quan bản gốc khác Hồ sơ; không thêm Nơi nhận vào Biên bản, Phụ lục (N3, T3).
4. Cảnh báo số từ ảnh: ngày không hợp lệ hoặc lệch, nêu cả đơn vị, ảnh quá nhỏ (N4, T5).
5. Giữ "Về việc" (T1); nối đoạn PDF bị ngắt giữa câu (T2).
