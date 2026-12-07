## Bối cảnh

- Kho mã: `longupgc-ux/ChuaHoaVanBan`, nhánh gốc `main` (bản mới nhất `b66e915`).
- Ứng dụng "Văn Bản Chuẩn": trình bày lại văn bản hành chính theo Nghị định 30/2020/NĐ-CP.
- Ứng dụng chạy hoàn toàn trên trình duyệt. Không có máy chủ, không có cơ sở dữ liệu. Hồ sơ cơ quan lưu ở `localStorage` (khóa `coQuanVanBan`).
- Các tệp chính:
  - `import-parse.js`: tách phần đầu, trích yếu, nối dòng.
  - `pdf-import.mjs`: đọc PDF và nhận dạng chữ trong ảnh bằng Tesseract.
  - `table-layout.mjs`: dựng bảng.
  - `docx.js`: đọc tệp Word.
  - `app.js`: giao diện.
  - `export-word.js`: xuất Word.
  - `style.css`: giao diện.
- Kiểm thử:
  - Lệnh: `LANG=C.UTF-8 TEST_CHROMIUM_PATH=<đường dẫn Chromium> npm run test:e2e`.
  - Hai tệp: `tests/import-parse.test.cjs` (kiểm thử đơn vị) và `tests/regression.test.cjs` (Playwright).
  - Trên `main` hiện đạt 159/159.
  - GitHub tự chạy `.github/workflows/regression.yml` cho mọi PR.

## Mục tiêu

Hoàn thiện các lỗi còn lại sau hai đợt dùng thử lần 4 và lần 5. Mỗi nhóm dưới đây là **một PR nhỏ riêng**, làm theo thứ tự. Mỗi PR đều tạo nhánh từ `main` mới nhất.

### PR 1: `fix/hoan-thien-canh-bao-anh` (chỉnh lại đợt 8, PR #66)

1. **Danh sách "Số cần xem kỹ" đang hiện hai lần**: một lần trong `#review-note` (không giới hạn, `app.js` khoảng dòng 863) và một lần trong `#numeric-review` (tối đa 10 số, khoảng dòng 869).
   - Chỉ giữ một chỗ là `#numeric-review`, tối đa 10 số kèm "…".
   - Bỏ dòng `notes.push('Số cần xem kỹ…')`.
2. **Văn bản cũ luôn bị báo năm nằm ngoài khoảng.**
   - Chỉ báo "Năm … nằm ngoài khoảng" khi văn bản được nhận dạng từ ảnh hoặc PDF quét.
   - Đổi lời báo thành "Năm … khác năm hiện tại, hãy kiểm tra lại nếu đây là văn bản mới". Không coi đây là lỗi.
3. **L6 (lần 4): ngày 31/02 ở bản xem trước bị để trống mà không báo.**
   - Kiểm tra cả khung Soạn mới.
   - Nếu ô ngày nhập ngày không có thật, phải báo ngay dưới ô, không lặng lẽ để trống.

### PR 2: `fix/dot9-ve-viec-noi-doan` (đợt 9)

1. **T1 lần 5 / T6 lần 4: Quyết định, Tờ trình nhập vào bị mất chữ "Về việc" ở trích yếu, mở đầu bằng chữ thường.**
   - Nguyên nhân: `import-parse.js` dòng 221 luôn bỏ "Về việc" hoặc "V/v", còn `app.js` hàm `page()` chỉ thêm lại "V/v" cho Công văn.
   - Cách sửa:
     - Công văn giữ "V/v …" như hiện nay.
     - Các loại khác (Quyết định, Tờ trình, Kế hoạch, Báo cáo…) nếu bản gốc có "Về việc" thì giữ nguyên "Về việc …".
     - Chữ cái đầu trích yếu viết hoa đúng như bản gốc.
     - Phải khớp với cách khung Soạn mới hiển thị trích yếu của cùng loại văn bản.
2. **T2 lần 5 / T7 lần 4: PDF ngắt đoạn giữa câu.**
   - PR #74 mới sửa trường hợp tên riêng sau giới từ.
   - Viết kiểm thử cho các trường hợp còn lại, sửa những trường hợp thất bại:
     - Dòng kết thúc bằng dấu phẩy, dòng sau mở đầu bằng chữ hoa hoặc số. Phải nối, trừ khi dòng sau là mục đánh số như "1.", "a)", "-", "Điều 2.".
     - Dòng kết thúc bằng từ nối ("và", "của", "theo", "tại", "về", "cho", "với", "đến", "từ", "là", "được"). Phải nối.
     - Dòng kết thúc bằng dấu chấm, chấm phẩy hoặc hai chấm. Giữ ngắt đoạn như hiện nay.
     - Các điểm a), b) vẫn giữ riêng như PR #71.
3. **L3 lần 4: tên cơ quan bị ngắt dòng trong chính PDF gốc vẫn giữ nguyên chỗ ngắt.**
   - Ví dụ: "TRUNG TÂM QUẢN LÝ HẠ TẦNG," / "MÔI TRƯỜNG VÀ HỖ TRỢ" / "ĐẦU TƯ" là một tên bị ngắt thành ba dòng.
   - Cách sửa: tên cơ quan chủ quản và tên cơ quan ban hành mỗi cái nối thành một khối. Để bước trình bày tự ngắt lại theo độ rộng ô 3515.
   - Không gộp hai cấp (cơ quan chủ quản và cơ quan ban hành) thành một dòng.

### PR 3: `fix/bang-anh-va-in-dam`

1. **T4 lần 5: ảnh bảng hai tầng bị nhãn nhóm lệch cột, có ký tự rác, chữ dính nhau.**
   - Trước khi sửa, kiểm tra xem PR #67, #69, #77 đã phủ trường hợp này chưa.
   - Nếu chưa: viết ca giả lập lưới có tiêu đề hai tầng và hàng nhóm "A. …", "B. …", rồi sửa.
   - Ký tự rác đơn lẻ trong ô (ví dụ "|", "_", "~", "—" đứng một mình) phải được lọc bỏ.
2. **L2 lần 5: tệp Word nhập vào mất chữ đậm ở mục đánh số tự động.**
   - Đọc thêm định dạng đậm từ `w:rPr` của ký hiệu đánh số và của mức trong `numbering.xml`, dùng trong hàm `wordNumbering` (`docx.js`).
   - Chỉ in đậm phần số thứ tự nếu bản gốc như vậy.
3. **L7 lần 4: dòng "Tổng cộng" của bảng không in đậm.**
   - Hàng có ô đầu là "Tổng cộng" hoặc "Cộng" in đậm, cả trong bản xem trước lẫn bản xuất Word.
4. **L7 lần 4: người dùng phải gõ cú pháp `| a | b |` để chèn bảng mà không có hướng dẫn.**
   - Thêm một dòng gợi ý ngắn dưới ô nội dung của khung Soạn mới, ví dụ: "Chèn bảng: mỗi hàng một dòng, các ô cách nhau bằng dấu |".
   - Không thêm trình soạn bảng mới.

### PR 4: `fix/thong-bao-va-giao-dien`

1. **L3 lần 5 / L5 lần 4: thông báo lỗi tệp.**
   - Tệp .doc báo lỗi bị lặp. Chỉ báo một lần: "Tệp .doc (Word 97–2003) chưa đọc được. Hãy mở bằng Word và Lưu thành .docx rồi tải lại."
   - Tệp TXT rỗng phải báo: "Tệp không có nội dung."
   - Tệp DOCX hỏng phải báo rõ: "Tệp Word bị hỏng hoặc không phải .docx thật, hãy mở bằng Word và lưu lại."
2. **L4 lần 5 / L4 lần 4: khung 1000 px.**
   - Bản xem trước của khung Soạn mới quá nhỏ, thanh trạng thái bị bóp.
   - Sửa `style.css` để ở chiều rộng 1000 px:
     - Bản xem trước rộng tối thiểu khoảng 480 px.
     - Thanh trạng thái không bị cắt chữ.
   - Kiểm thử Playwright đặt khung 1000×800 và kiểm tra kích thước.
3. **T8 lần 4: Phụ lục hoặc danh sách nhập từ ảnh bị ép thành Báo cáo, mang tên cơ quan và Nơi nhận của Hồ sơ.**
   - Kiểm tra lại sau PR #65 (văn bản của cơ quan khác không lấy Hồ sơ).
   - Nếu tài liệu không có phần đầu (không có Quốc hiệu, không có số và ký hiệu):
     - Không tự gán tên cơ quan và Nơi nhận của Hồ sơ.
     - Hiện lời báo "Không nhận ra phần đầu văn bản, hãy chọn loại văn bản".
4. **Đóng issue #48** sau khi PR cuối cùng được gộp.
   - Trong bình luận, liệt kê mục nào đã sửa ở PR nào (#67–#77 và các PR mới).
   - Mục nào chưa sửa thì nêu rõ.
   - Cuối bình luận ghi chú thích: `Generated by Codex`.

## Không được làm

- **Không đổi cách căn cột số trong bảng.** Hiện đang căn giữa như tệp Word. Muốn căn phải phải chờ chủ dự án quyết định.
- **Không sửa thể thức phần đầu văn bản.** Chủ dự án đã chốt các điểm sau:
  - Cỡ chữ: Quốc hiệu 13, Tiêu ngữ 14, tên cơ quan ban hành 13, địa danh 14.
  - Vị trí và độ dài đường kẻ.
  - Độ rộng ô 3515/5557.
  - Dòng "Kính gửi" căn giữa với Tờ trình và Công văn gửi một nơi.

## Ràng buộc bắt buộc

1. **Viết kiểm thử tái hiện lỗi trước, rồi mới sửa.** Kiểm thử phải thất bại trên `main` và đạt sau khi sửa.
2. **Chỉ dùng dữ liệu giả lập.** Ảnh, tên cơ quan, họ tên, chữ ký đều phải là giả. Không đưa văn bản thật hay thông tin cá nhân vào kho mã hoặc nhật ký. Không gọi dịch vụ bên ngoài.
3. **Không thay đổi hành vi đã có.** Chạy đủ cả hai bộ kiểm thử. Toàn bộ kiểm thử cũ (159) và kiểm thử mới phải đạt. Nếu buộc phải sửa một kiểm thử cũ, nêu lý do trong mô tả PR.
4. **Mỗi nhóm một PR.**
   - Tên PR và mô tả bằng tiếng Việt.
   - Mô tả gồm: mã lỗi đã sửa (ví dụ T1 lần 5), tệp đã sửa, kết quả kiểm thử thật đã chạy (số đạt/tổng), và những gì chưa kiểm tra được.
   - Nếu hai PR cùng thêm kiểm thử vào cuối `tests/regression.test.cjs`, khi gộp `main` vào nhánh sau phải giữ cả hai phía và đóng ngoặc `});` đầy đủ.
5. **Không tự gộp PR.** Mở PR, chờ GitHub chạy kiểm thử đạt, rồi dừng chờ chủ dự án duyệt. Chỉ mở PR tiếp theo sau khi PR trước đã được gộp.
6. Chú thích trong mã và mọi câu hiện cho người dùng viết bằng tiếng Việt có dấu.
7. Nếu một mục đã được PR trước đó sửa xong, không sửa lại. Ghi "đã có từ #…" trong mô tả PR.
