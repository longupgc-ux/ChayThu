# Lệnh giao Codex: Đợt 8 (N4, T5 dùng thử lần 5, kèm L1)

Sao chép nguyên phần dưới đường kẻ để giao cho Codex.

---

## Bối cảnh

- Kho mã: `longupgc-ux/ChuaHoaVanBan`, nhánh gốc `main` (bản mới nhất `2479c8a`).
- Ứng dụng "Văn Bản Chuẩn": trình bày lại văn bản hành chính theo Nghị định 30/2020/NĐ-CP.
- Ứng dụng chạy hoàn toàn trên trình duyệt. Không có máy chủ, không có cơ sở dữ liệu. Hồ sơ cơ quan lưu ở `localStorage` (khóa `coQuanVanBan`).
- Nhận dạng chữ trong ảnh dùng Tesseract tiếng Việt, gọi trong `pdf-import.mjs`.
- Chạy thử trên máy: `python3 -m http.server`.
- Kiểm thử:
  - Lệnh: `LANG=C.UTF-8 TEST_CHROMIUM_PATH=<đường dẫn Chromium> npm run test:e2e`.
  - Hai tệp: `tests/import-parse.test.cjs` (kiểm thử đơn vị) và `tests/regression.test.cjs` (Playwright).
  - Trên `main` hiện đạt 144/144.
  - GitHub tự chạy `.github/workflows/regression.yml` cho mọi PR.

## Việc cần làm

Mục tiêu chung: khi đọc ảnh mà có chỗ đáng ngờ, người dùng phải được báo rõ ràng. **Không tự sửa số liệu hay ngày tháng.** Chỉ cảnh báo và chỉ ra chỗ cần đối chiếu.

### 1. N4: ngày tháng, số và đơn vị đọc từ ảnh

**Lỗi đã gặp:**
- Ảnh chữ nhỏ bị đọc "14/12/2026" thành "14/2/2026", "1.260" thành "1260".
- Đơn vị bị đọc sai ("km" thành "ha").
- Cả ba trường hợp đều không có cảnh báo.

**Cần làm:**
- Kiểm tra ngày tháng nhận được ở phần đầu, tức dòng "…, ngày … tháng … năm …":
  - Ngày phải có thật. Ví dụ 31/04 và 30/02 là ngày không tồn tại.
  - Năm phải hợp lý: trong khoảng năm hiện tại ± 1.
- Đối chiếu ngày ở phần đầu với các ngày dạng `dd/mm/yyyy` trong nội dung.
  - Nếu nội dung có ngày cùng ngày và cùng năm nhưng khác tháng, ghi vào cảnh báo "ngày có thể đọc sai".
- Hiện nay `doubtful` chỉ liệt kê số kém tin cậy (độ tin cậy < 80) nằm ngoài bảng. Mở rộng như sau:
  - Số có dạng hàng nghìn viết liền, không có dấu chấm (ví dụ `1260` đứng cạnh các số đã viết `1.260`), phải được nêu tên.
  - Khi một số đi kèm đơn vị (km, m, m², ha, tấn, kg, đồng, %…), câu cảnh báo phải nêu cả đơn vị. Ví dụ: `1260 ha (trang 1)`, để người dùng đối chiếu cả đơn vị.
- Đưa cảnh báo vào `#review-note`, đi cùng các cảnh báo số liệu đang có (xem `app.js` quanh dòng 832–881, hàm `reportTables`).

### 2. T5: ảnh độ phân giải thấp

**Lỗi đã gặp:** ảnh 410×300 điểm ảnh cho kết quả hỏng hẳn, nhưng không có lời khuyên quét lại.

**Cần làm:** trong `pdf-import.mjs`, nhánh `if (isImage)`, ngay sau khi có `bitmap.width` và `bitmap.height`:
- Nếu cạnh ngắn dưới khoảng 1000 điểm ảnh (khổ A4 quét 150 dpi có cạnh ngắn khoảng 1240), vẫn nhận dạng bình thường.
- Đồng thời báo trong `#review-note`: "Ảnh có độ phân giải thấp (W×H điểm ảnh), chữ dễ đọc sai. Nên quét lại ở 300 dpi hoặc chụp gần hơn."
- Nếu độ tin cậy trung bình của Tesseract (`data.confidence`) dưới khoảng 60, thêm câu "Kết quả nhận dạng kém, cần đối chiếu toàn bộ với bản gốc".
- Hai ngưỡng 1000 và 60 đặt thành hằng số, có chú thích tiếng Việt.

### 3. L1: ngày không hợp lệ vẫn xuất Word

**Lỗi đã gặp:** ngày không có thật (ví dụ 31/04) vẫn xuất Word và báo thành công.

**Cần làm:**
- Ở cả hai nút xuất Word (`export` và `draft-export`, xem vòng `for` quanh `app.js:912`), nếu dòng ngày tháng là ngày không có thật, hỏi xác nhận trước khi xuất: "Ngày 31/04/2026 không có thật. Vẫn xuất Word?".
- Ngày còn để trống dạng "ngày … tháng … năm …" là hợp lệ. Không hỏi trong trường hợp này.

## Ràng buộc bắt buộc

1. **Viết kiểm thử tái hiện lỗi trước, rồi mới sửa.** Tối thiểu cần có:
   - Kiểm thử đơn vị cho hàm kiểm tra ngày: 31/04 sai, 29/02/2028 đúng, 29/02/2027 sai, ngày để trống hợp lệ.
   - Kiểm thử đơn vị cho việc nêu số kèm đơn vị và số hàng nghìn viết liền.
   - Kiểm thử Playwright với ảnh nhỏ (khoảng 400×300) phải hiện lời khuyên quét lại.
   - Kiểm thử Playwright xuất Word với ngày 31/04 phải hiện hộp xác nhận. Dùng **một** `page.on('dialog')`, không dùng `page.once` lặp lại.
2. **Chỉ dùng dữ liệu giả lập.** Ảnh, tên cơ quan, họ tên, chữ ký đều phải là giả. Không đưa văn bản thật hay thông tin cá nhân vào kho mã hoặc nhật ký.
3. **Không thay đổi hành vi đã có.** Chạy đủ cả hai bộ kiểm thử và giữ 144/144 kiểm thử cũ cùng các kiểm thử mới đều đạt. Nếu buộc phải sửa một kiểm thử cũ, nêu lý do trong mô tả PR.
4. **Một PR nhỏ:**
   - Nhánh `fix/dot8-canh-bao-anh`, tạo từ `main`.
   - Tên PR: "Đợt 8: cảnh báo ngày tháng, số, đơn vị và ảnh độ phân giải thấp".
   - Mô tả PR bằng tiếng Việt, gồm: lỗi đã sửa (N4, T5, L1), tệp đã sửa, kết quả kiểm thử thật đã chạy (số đạt/tổng), và những gì chưa kiểm tra được.
5. **Không tự gộp PR.** Mở PR, chờ GitHub chạy kiểm thử đạt, rồi dừng chờ chủ dự án duyệt.
6. Chú thích trong mã và mọi câu hiện cho người dùng viết bằng tiếng Việt có dấu.
7. Không sửa phần thể thức (cỡ chữ, căn lề, phần đầu văn bản). Phần này chủ dự án đã chốt.

## Tệp cần đọc trước

- `pdf-import.mjs`:
  - Hàm `recognize`: tạo `boxes` có `confidence`, tính `doubtful`, gọi `reportTables`.
  - Nhánh `isImage`: đọc kích thước ảnh, thu nhỏ về 3000 điểm ảnh.
- `import-parse.js`: biểu thức `DATE` (dòng 10) và chỗ tách ngày ở phần đầu (khoảng dòng 140–165).
- `app.js`:
  - Khoảng dòng 820–885: ghép câu cảnh báo vào `#review-note`.
  - Khoảng dòng 912: hai nút xuất Word.
- `table-layout.mjs`: hàm `auditTable` và hằng `VN_NUMBER`. Dùng lại cách nhận dạng định dạng số Việt Nam có sẵn, không viết lại.
- `docs/dung-thu-lan-5.md` trong kho `ChayThu`: mô tả lỗi N4, T5, L1.
