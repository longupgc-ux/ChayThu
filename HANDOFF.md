# HANDOFF: Dự án Văn Bản Chuẩn (ChuaHoaVanBan)

Cập nhật: 07/12/2026 (lần 23, gộp #83–#87, gửi gói dùng thử lần 7).
- Repo dự án: `longupgc-ux/ChuaHoaVanBan`, nhánh chính `main`.
- Main hiện tại: `e726e70` (đã gộp #49 → #56 ngày 07/12/2026). Đã gộp #57 (`cbb55f1`), #58 (`f926163`), #59 (`f79ecd3`), #60 (`e0c7bf0`), #61 (`ffe4424`, 138/138 kiểm thử đạt trên `main`). #62 (`80d9fc6`), #63 (`963c4f8`). #64 (`b60dd0a`), #65 (`2479c8a`, 144/144 kiểm thử đạt trên `main`). Codex làm đợt 8 (#66, N4, T5, L1, lệnh ở docs/lenh-codex-dot-8.md) và #67–#77 (nhánh fix/48-*: bảng ảnh/PDF, trích yếu, nối câu PDF, khối ký Biên bản), đều đã gộp; `main` `b66e915` đạt 159/159. Rà #66: đúng yêu cầu; còn 2 điểm nhỏ: danh sách "Số cần xem kỹ" hiện 2 lần (#review-note không giới hạn, #numeric-review giới hạn 10); đơn vị chỉ được nêu khi số hoặc đơn vị kém tin cậy. Codex làm tiếp theo docs/lenh-codex-hoan-thien.md: #78 (cảnh báo số, năm OCR, ngày Soạn mới), #79 (đợt 9: giữ "Về việc", nối câu, nối tên cơ quan), #80 (bảng ảnh, đậm số thứ tự Word, hàng tổng, gợi ý chèn bảng), #81 (thông báo tệp, khung 1000 px, ảnh thiếu phần đầu); đều đã gộp, issue #48 đã đóng. `main` `0e8c811` đạt 169/169 (chạy lại tại phiên Claude; #81 không có lượt CI trên GitHub). Rà: đúng yêu cầu, không đụng thể thức phần đầu và căn cột số. Điểm cần sửa: `headerlessOcr` (app.js) chỉ nhận "CỘNG HÒA", không nhận "CỘNG HOÀ" (cách bỏ dấu cũ, rất phổ biến) hoặc Quốc hiệu đọc sai dấu; nếu dòng "Số:" cũng đọc sai thì văn bản có phần đầu bị coi là thiếu phần đầu, mất tên cơ quan. `NATIONAL` trong import-parse.js cũng chưa nhận "HOÀ" (lỗi có từ trước). Đã sửa ở PR #82, đã gộp (`main` `dddb1f5`, 170/170 kiểm thử đạt). Đã gửi gói dùng thử lần 6 `VanBanChuan-0f2f3f7.zip` (dựng từ nhánh #82, hướng dẫn có danh sách 11 điểm cần thử). Dùng thử lần 6 trên `dddb1f5` (tác nhân đóng vai văn thư) xong, xem [docs/dung-thu-lan-6.md](docs/dung-thu-lan-6.md): Xuất Word 8; Nhập Word/TXT 8; Soạn mới 8,5; Nhập PDF 7,5; Giao diện 8; Nhập ảnh 6,5. Lỗi nghiêm trọng còn: N1 số thập phân ảnh mất dấu phẩy, N2 ngày lệch/số liền không báo, N3 khối ký ảnh rõ. Chủ dự án chọn sửa theo thứ tự đề xuất: #83 đợt 10 khối ký ảnh, #84 đợt 11 cảnh báo số và bớt báo nhầm, #85 đợt 12 Tổng cộng đậm, nối dòng PDF, ngày 2 dòng, #86 đợt 13 tên loại sai dấu, khóa Xuất Word khi chưa chọn loại; đều đã gộp (08/12/2026), `main` `74fac9e` đạt 177/177. Chủ dự án chọn ô số căn phải: PR #87 đã gộp, `main` `c8f9235` đạt 178/178. Đã gửi gói dùng thử lần 7 `VanBanChuan-c8f9235.zip` (hướng dẫn có 9 điểm cần thử). Chưa sửa: B11 (khối ký PDF quét nghiêng đọc thành rác), đơn vị đọc sai nhưng độ tin cậy cao, L3–L6 lần 6 (thông báo nhanh che nút Xuất Word, tên cơ quan PDF ngắt dòng sai chỗ trong Word, ô gộp bảng DOCX, tệp rỗng hiện 1 KB).
- Tệp này nằm trong repo `ChayThu`, nhánh `claude/chuahoavanban-handover-ntix1c`, dùng làm tài liệu bàn giao.

---

## 1. Tổng quan

Ứng dụng web soạn và chuẩn hóa văn bản hành chính theo **Nghị định 30/2020/NĐ-CP**. Đặc điểm:
- Giao diện tiếng Việt.
- Chạy hoàn toàn trên trình duyệt, không có máy chủ xử lý, không có cơ sở dữ liệu.
- Văn bản, ảnh chữ ký và Hồ sơ cơ quan không gửi đi đâu. Hồ sơ lưu ở `localStorage` của trình duyệt (khóa `coQuanVanBan`).
- Không cần biên dịch. Chỉ cần phục vụ thư mục qua HTTP: `python3 -m http.server 8000`, rồi mở http://localhost:8000.

## 2. Kiến trúc

```
index.html + style.css      Giao diện (4 màn: Chuẩn hóa, Soạn mới, Thư viện mẫu, Hồ sơ cơ quan)
        │
      app.js                Luồng chính: Hồ sơ, 7 mẫu văn bản, dựng bản xem trước (DOM),
        │                   nhập tệp → chuẩn hóa → thông báo/khung nhắc → chuyển sang soạn
        ├── docx.js         Đọc DOCX: chữ, bảng, ảnh, dựng lại bố cục bản gốc (readWord)
        ├── pdf-import.mjs  PDF có lớp chữ (PDF.js) và ảnh/trang quét (Tesseract OCR tiếng Việt):
        │     │             gom chữ thành dòng theo tọa độ, tách cột Nơi nhận / khối ký
        │     └── table-layout.mjs  Dựng lại bảng số liệu từ tọa độ chữ
        ├── import-parse.js Tách thể thức (Quốc hiệu, số ký hiệu, ngày, tên loại, trích yếu,
        │                   Nơi nhận, người ký) khỏi chữ nhập; hàm thuần, chạy được cả trong Node
        └── export-word.js  Dựng tệp DOCX (zip.js) từ chính bản xem trước, đúng Phụ lục I NĐ 30
vendor/                     zip.js, PDF.js, Tesseract + dữ liệu tiếng Việt (kèm sẵn, không tải mạng)
docs/doi-chieu-nd30.md      Bảng đối chiếu từng thành phần thể thức với Nghị định 30
```

**Luồng nhập tệp:** tệp → `readWord` / `extractText` (PDF, ảnh) / đọc TXT → `parseImported(text, {reflow})` (`reflow` = true với PDF/ảnh để nối dòng bị ngắt theo bề rộng trang) → `page()` dựng bản xem trước → `export-word.js` xuất Word.

**Dựng bảng (`table-layout.mjs`):**
- **Định dạng bảng trong chữ:** mỗi hàng một dòng dạng `| ô | ô |`.
- **Nhận diện bảng:** một vùng được dựng thành bảng khi có hàng tiêu đề tách riêng và các cột số thẳng hàng.
- **Ảnh mất tiêu đề:** lấy hàng số liệu đầu tiên làm mốc cột, luôn chèn một hàng tiêu đề (để trống nếu không đọc được).
- **Ô kém tin cậy:** ô có độ tin cậy OCR < 80 được ghi vào `numericReview` để hiện ở khung nhắc vàng `#numeric-review`.

**Kiểm thử:**
- **Hai tệp kiểm thử:**
  - `tests/import-parse.test.cjs`: kiểm thử đơn vị.
  - `tests/regression.test.cjs`: kiểm thử giao diện bằng Playwright.
- **Lệnh chạy:** `LANG=C.UTF-8 TEST_CHROMIUM_PATH=/opt/pw-browsers/chromium npm run test:e2e`. Phải có `LANG` UTF-8, nếu không tên tệp tiếng Việt khi tải về bị hỏng.
- **CI:** `.github/workflows/regression.yml` chạy cho mỗi PR, không chạy khi đẩy thẳng lên `main`.
- **Dữ liệu:** chỉ dùng dữ liệu và ảnh chữ ký giả lập. Kiểm thử chặn mọi truy cập mạng ngoài máy chủ thử.

## 3. Tính năng đã hoàn thành (trên `main` 4a98b90)

- **Soạn mới 7 loại văn bản:** Tờ trình, Quyết định, Báo cáo, Công văn, Kế hoạch, Thông báo, Biên bản.
  - Số ký hiệu tự đổi theo loại văn bản.
  - Công văn tự thêm "- Như trên;".
  - Biên bản có thư ký và chủ tọa.
  - Ô ngày tách ngày/tháng/năm, có cảnh báo khi ngày sai.
  - Rà soát từ lặp, dòng lặp và lỗi chính tả thường gặp.
  - Nhắc các thành phần còn thiếu trước khi xuất Word.
- **Hồ sơ cơ quan:**
  - Lưu cơ quan chủ quản, cơ quan ban hành, địa danh, ký hiệu, nơi nhận.
  - Danh sách người ký và hình thức ký (KT., TM., TL., …).
  - Ảnh chữ ký gắn với từng người ký. Đổi người ký thì gỡ ảnh, ảnh chỉ được chèn khi người soạn chọn.
- **Xuất Word đúng thể thức Nghị định 30:**
  - Khổ A4, lề, cỡ chữ từng thành phần.
  - Đường kẻ dưới tên cơ quan dài 2/3 dòng chữ cuối (chủ dự án đã quyết định).
  - Đánh số trang từ trang 2; khối ký không bị ngắt trang.
  - Bảng: chia độ rộng cột theo nội dung, căn giữa ô số, cột số đủ rộng để số không bị bẻ dòng, hàng tiêu đề lặp lại ở mỗi trang.
- **Nhập Word/TXT:** tách đủ thể thức; giữ bảng, ảnh và bố cục bản gốc DOCX để đối chiếu; chọn lại được loại văn bản.
- **Nhập PDF có lớp chữ:**
  - Nối dòng bị ngắt theo bề rộng trang.
  - Dựng bảng: chữ căn giữa, ô nhiều dòng, ô trống, tiêu đề 2–3 dòng.
  - Tách cột Nơi nhận và khối ký theo tọa độ.
- **Nhập ảnh / PDF quét (OCR Tesseract):**
  - Thu nhỏ ảnh có cạnh trên 3000 điểm ảnh trước khi nhận dạng.
  - Dựng bảng khi mất hàng tiêu đề.
  - Khung nhắc vàng nhắc đối chiếu mọi con số, chỉ rõ ô kém tin cậy ("STT n, cột X") và số ô tiêu đề bị trống.

Đánh giá của lượt dùng thử lần 3 (trên 4a98b90), thang điểm 10:

| Nhóm chức năng | Xuất Word | Nhập Word/TXT | Soạn mới | Nhập PDF | Giao diện | Nhập ảnh |
|---|---|---|---|---|---|---|
| Điểm | 8,5 | 8 | 8 | 7,5 | 7 | 5,5 |

## 4. Các tệp đã tạo/sửa trong đợt gần nhất

Đã gộp vào `main`: PR #41, #42, #43, #45, #46, #47.

| Tệp | Thay đổi chính |
|---|---|
| `table-layout.mjs` | **Tạo mới** (#46): dựng bảng từ tọa độ chữ, tiêu đề nhiều dòng, ô trống, độ tin cậy ô số |
| `pdf-import.mjs` | Gom dòng theo chữ cao nhất; nhận chức danh ký trực tiếp; ranh giới cột ký đặt ở khoảng trống dọc rộng nhất; thêm lại dấu "-" bị mất; thu nhỏ ảnh lớn; báo bảng cho khung nhắc |
| `import-parse.js` | Nối dòng PDF/ảnh (`reflow`); trích yếu V/v 2 dòng; ngày tháng chịu được lỗi đọc sai dấu; bỏ dòng gạch kẻ; Quốc hiệu bị ngắt 2 dòng |
| `app.js` | Khung nhắc số liệu `#numeric-review`; thông báo chưa đọc được địa danh/ngày/số ký hiệu và ảnh trong DOCX |
| `export-word.js` | Khối ký không ngắt trang, giữ mục La Mã liền đoạn sau; độ rộng cột theo nội dung |
| `docx.js` | `readWord` trả về `{text, images, layout}` |
| `index.html`, `style.css` | Khung nhắc vàng; bỏ phông Google tải từ mạng; thanh điều hướng xuống dòng ở 1050 px |

**Đã gộp ngày 07/12/2026:** #49 (`8d04f85`), #50 (`97a0ea4`), #51 (`3c7fdca`), #52 (`eb1c2a2`), #53 (`5336571`), #54 (`d1ac76f`), #55 (`f6013cc`), #56 (`e726e70`).

| PR | Nhánh / SHA | Tệp | Nội dung | Kiểm thử |
|---|---|---|---|---|
| [#49](https://github.com/longupgc-ux/ChuaHoaVanBan/pull/49) | `fix/nhom1-soan-nhap` / `b708230` | `app.js`, `import-parse.js`, `pdf-import.mjs` | Bỏ "V/v" lặp; trích yếu TXT không có dòng trống; tách Nơi nhận khi OCR mất hết dấu "-"; đổi Công văn sang loại khác giữ ký hiệu cơ quan đã gõ | 107/107 |
| [#50](https://github.com/longupgc-ux/ChuaHoaVanBan/pull/50) | `fix/nhom2-bang-pdf` / `1237a18` | `table-layout.mjs`, `pdf-import.mjs` | Tiêu đề 2 tầng (ô trùm nhiều cột); hàng nhóm A, B; bảng vắt qua hai trang (thêm `carry` và hàm `joinPages`, tách hàm `grow`) | 106/106 |
| [#51](https://github.com/longupgc-ux/ChuaHoaVanBan/pull/51) | `fix/nhom3-giao-dien` / `31d38a8` | `app.js`, `style.css`, kiểm thử | Khung ≤ 1050 px; căn giữa ô số ở bản xem trước; Hồ sơ mặc định để trống (chủ dự án đã quyết định) | 106/106 |
| [#52](https://github.com/longupgc-ux/ChuaHoaVanBan/pull/52) | `fix/nhom4-ocr-duong-ke` / `6b46578` (đã gộp `main`, hết xung đột) | `pdf-import.mjs`, kiểm thử | Mục 1 bước 1: xóa đường kẻ bảng khỏi ảnh trước OCR (`eraseRules`), bỏ "\|" do OCR đọc nét kẻ (`stripRules`) | 116/116 |
| [#53](https://github.com/longupgc-ux/ChuaHoaVanBan/pull/53) | `docs/readme-issue48` / `9b6b325` | `README.md` | Thêm `table-layout.mjs` vào bảng cấu trúc mã | (chỉ tài liệu) |
| [#54](https://github.com/longupgc-ux/ChuaHoaVanBan/pull/54) | `fix/nhom5-bang-ke-o` / `26c775d` | `pdf-import.mjs`, `table-layout.mjs`, kiểm thử | Mục 1 bước 2: `findGrids` + dựng bảng theo lưới đường kẻ, ô trùm cột/trùm hàng | 119/119 |
| [#55](https://github.com/longupgc-ux/ChuaHoaVanBan/pull/55) | `fix/nhom6-chinh-nghieng` / `0dcadc5` | `pdf-import.mjs`, kiểm thử | `estimateSkew` + xoay ảnh quét nghiêng (±3°) trước khi xóa đường kẻ và nhận dạng | 120/120 |
| [#56](https://github.com/longupgc-ux/ChuaHoaVanBan/pull/56) | `fix/nhom7-bien-ban-hai-nguoi-ky` / `2c07959` | `import-parse.js`, `pdf-import.mjs`, `app.js`, kiểm thử | Mục 3 (Biên bản hai người ký): tách khối THƯ KÝ / CHỦ TỌA, tên dính nhau tách theo họ (chỉ khi duy nhất), ảnh tách theo tọa độ; Word hết lặp "THƯ KÝ" | 124/124 |
| [#57](https://github.com/longupgc-ux/ChuaHoaVanBan/pull/57) | `fix/nhom8-hinh-thuc-ky` / `bbfb0e1` | `app.js`, kiểm thử | Đợt 1 (N1): chuyển sang khung soạn giữ khối ký bản gốc, không lấy "KT." từ Hồ sơ; không có khối ký thì lấy Hồ sơ và báo rõ | 125/125 |
| [#58](https://github.com/longupgc-ux/ChuaHoaVanBan/pull/58) | `fix/nhom9-phan-dau` / `6a5cc47` | `import-parse.js`, kiểm thử | Đợt 2: N3 số ký hiệu có dấu cách, T4 trích yếu ≤250 ký tự, N2 dòng 2 V/v trước Quốc hiệu (PDF), N6 Tiêu ngữ đọc sai dấu | 129/129 |
| [#59](https://github.com/longupgc-ux/ChuaHoaVanBan/pull/59) | `fix/nhom10-so-nghi-sai` / `3f625d8` | `table-layout.mjs`, `app.js`, kiểm thử | Đợt 3 (N5): `auditTable` báo số sai cách viết kiểu VN và cột lệch dòng Tổng cộng trong khung nhắc vàng | 133/133 |
| [#60](https://github.com/longupgc-ux/ChuaHoaVanBan/pull/60) | `fix/nhom11-bang` / `5ba3f6b` | `docx.js`, `table-layout.mjs`, kiểm thử, `tests/fixtures/bang-o-gop.docx` | Đợt 4: N4 ô gộp Word (gridSpan, vMerge, tiêu đề 2 tầng); T1 tiêu đề cột số canh phải, STT 2 chữ số trong PDF | 135/135 |
| [#61](https://github.com/longupgc-ux/ChuaHoaVanBan/pull/61) | `fix/nhom12-docx` / `f18b12f` | `docx.js`, `import-parse.js`, `app.js`, kiểm thử, `tests/fixtures/ke-hoach-so-tu-dong.docx` | Đợt 5: T2 số tự động Word (numbering.xml); T3, T5 `splitColumns` tách cột cuối văn bản theo Tab/khoảng trắng trước khi gộp khoảng trắng | 138/138 |
| [#62](https://github.com/longupgc-ux/ChuaHoaVanBan/pull/62) | `fix/nhom13-vv-o-gop` / `79ec85c` | `import-parse.js`, `docx.js`, kiểm thử, `tests/fixtures/bang-tong-cong-gop.docx` | Đợt 6 (lần 5): N1 V/v nhiều dòng (`subjectLines`); N2 ô gộp ngang ở hàng số liệu không nhân bản (sửa lỗi do #60) | 140/140 |
| [#63](https://github.com/longupgc-ux/ChuaHoaVanBan/pull/63) | `fix/the-thuc-phan-dau` / `cc6aa28` | `app.js`, `export-word.js`, `style.css`, `docx.js`, `docs/doi-chieu-nd30.md`, kiểm thử | Theo nhận xét chủ dự án: cơ quan ban hành 13, Quốc hiệu 13 (một dòng, ô 9,8 cm; ô cơ quan 6,2 cm), Tiêu ngữ 14, địa danh 14; đường kẻ sát chữ; khung bản gốc Word giữ thụt lề | 142/142 |
| [#64](https://github.com/longupgc-ux/ChuaHoaVanBan/pull/64) | `fix/kinh-gui-canh-giua` / `fbfb53b` | `app.js`, `docs/doi-chieu-nd30.md`, kiểm thử | Công văn gửi một nơi căn giữa "Kính gửi" (chủ dự án chọn) | 143/143, đã gộp `b60dd0a` |
| [#65](https://github.com/longupgc-ux/ChuaHoaVanBan/pull/65) | `fix/nhom14-khoi-ky` / `a6a8d91` | `app.js`, kiểm thử | Đợt 7 (N3, T3 lần 5): văn bản cơ quan khác không lấy người ký/Nơi nhận Hồ sơ; Biên bản không tự thêm Nơi nhận; báo "Chưa đọc được khối ký" | 144/144 sau khi gộp main, đã gộp `2479c8a` |

Ghi chú về các PR này:
- **Thứ tự gộp đề xuất:** #49 → #50 → #51.
  - #50 và #51 sẽ xung đột với #49, chỉ ở phần kiểm thử thêm vào cuối tệp.
  - Cách xử lý: gộp `main` vào nhánh, giữ cả hai phía, chờ CI đạt rồi mới gộp.
  - Sau khi gộp xong, chạy lại toàn bộ kiểm thử trên `main`.
- **Mục ký hiệu khi đổi loại (#49):** phần đơn vị soạn thảo ("-VP") vẫn bị bỏ khi chuyển từ Công văn sang loại khác. Đây là đúng thể thức: theo Phụ lục I Nghị định 30, phần này chỉ dùng cho Công văn.
- **Kiểm thử của #51:**
  - Kiểm thử cũ nay dùng một Hồ sơ giả lập, nạp bằng `addInitScript` trong `withPage`.
  - Kiểm thử Hồ sơ trống dùng `withPage(t, {profile:false})`.

## 5. Đầu việc còn tồn đọng

Chi tiết ở [issue #48](https://github.com/longupgc-ux/ChuaHoaVanBan/issues/48). Các mục #49–#51 đã sửa không liệt kê lại ở đây.

**Nhập ảnh / PDF quét (ưu tiên cao nhất, đang 5,5 điểm):**
1. Bảng kẻ ô trong ảnh.
   - **Bước 1 xong (#52):** nguyên nhân thật là chế độ phân vùng mặc định của Tesseract bỏ luôn chữ trong ô có đường kẻ. Nay xóa đường kẻ trước khi nhận dạng: đọc lại đủ chữ, số (trước đó mất cả bảng).
   - **Bước 2 xong (#54, chờ duyệt):** dựng bảng theo lưới đường kẻ, nhận ô trùm cột/trùm hàng. Đã kiểm với Tesseract thật trên ảnh giả lập: bảng hẹp, bảng lề rộng, tiêu đề 2 tầng đều dựng đủ.
   - **Còn lại:** (a) ảnh quét nghiêng: đã gộp #55 — trên `main`, nghiêng 2° gần như mất cả bảng; sau #55 dựng đủ bảng ở 0,5°, −1,2°, 2°. Góc trên 3° chưa xử lý; (b) chữ nhỏ trong ô đọc sai — thử phóng ảnh nhỏ ×2 thì đúng chữ hơn nhưng có lúc đọc sai số ("1.250" → "- 1:250"), chưa áp dụng; (c) PDF có lớp chữ chưa dùng đường kẻ vector.
2. Bảng trong ảnh dày đặc nhận dạng kém. PDF quét có bảng sang trang (`quet_sang_trang.pdf`) chưa được dựng, dù mã nối trang đã chạy cho cả luồng OCR.
3. ~~Biên bản hai người ký hai bên~~: đã gộp #56. Còn lại: họ hiếm ngoài danh sách ~55 họ thì không tách tên dính nhau (giữ dòng cho văn thư điền); Biên bản vừa có Nơi nhận vừa có khối ký hai bên chưa thử.
4. Chữ rác của OCR thành một mục Nơi nhận ("- HN"); chữ đọc sai trong Nơi nhận ("ĐBND huyện (đề bi)").
5. Khung nhắc số liệu:
   - Lẫn mẩu rác ("m9", "C5").
   - Nên bỏ qua số trong dòng ngày tháng và số ký hiệu.
   - Nên báo "có vùng giống bảng không đọc được, có thể thiếu hàng".
6. Trích yếu của văn bản ảnh có lúc rơi vào phần nội dung.

**Nhập PDF / nối dòng:**

7. Hai mục "a) …" và "b) …" bị nối thành một dòng.
8. Dòng thứ 2 của trích yếu bị mất ở một số PDF; câu bị ngắt thành đoạn mới giữa dòng.
9. Bảng không có cột số: giữ nguyên chữ (đúng thiết kế), nhưng ô nhiều dòng bị xé thành nhiều dòng rời.
10. Hàng tiêu đề lặp ở trang sau bị đọc sai quá 20% số từ thì không được bỏ: bảng tách làm hai, không mất dữ liệu.

**Giao diện:**

11. Ở khung hẹp, màn Chuẩn hóa xếp hai bản thành một cột, phải cuộn xuống để xem bản chuẩn hóa. Muốn giữ hai cột thì phải thu gọn thanh bên thành biểu tượng.

**Thủ tục:**

12. ~~Gộp #49 → #56~~ (xong).
13. ~~Cập nhật issue #48~~ (đã bình luận tiến độ ngày 07/12/2026); README đã gộp ở #53.
15. Thứ tự sửa đã thống nhất với chủ dự án: đợt 1 N1 (#57, đã gộp) → đợt 2 N3, N2, N6, T4 (#58, đã gộp) → đợt 3 N5 (#59, đã gộp) → đợt 4 N4, T1 (#60, đã gộp) → đợt 5 T2, T3, T5 (#61, đã gộp). Còn lại sau 5 đợt: các lỗi nhẹ L1–L7, T6–T9 (xem docs/dung-thu-lan-4.md); văn thư dùng thử lần 5 trên `main` `ffe4424` (xong, xem [docs/dung-thu-lan-5.md](docs/dung-thu-lan-5.md)). Điểm: Xuất Word 8; Nhập Word/TXT 7; Soạn mới 8; Nhập PDF 7; Giao diện 7,5; Nhập ảnh 6. Lỗi nghiêm trọng mới: N1 V/v nhiều dòng, N2 ô gộp ngang nhân đôi (do #60), N3 khối ký ảnh quét + người ký Hồ sơ, N4 số ảnh sai không cảnh báo. Thứ tự sửa đã thống nhất: đợt 6 N2, N1 (#62) → đợt 7 N3, T3 (#65) → đợt 8 N4, T5 (cảnh báo ngày tháng, ảnh quá nhỏ) → đợt 9 T1, T2 ("Về việc", nối đoạn PDF). Đã gửi chủ dự án gói zip chạy thử bản `ffe4424`, rồi bản `cc6aa28` (PR #63), kèm CHAY-THU-WINDOWS.bat. **Quyết định thể thức của chủ dự án (07/12/2026):** Quốc hiệu 13, Tiêu ngữ 14, tên cơ quan ban hành 13, địa danh 14 (ban đầu yêu cầu Quốc hiệu 14, đã chọn lại 13 cho đúng NĐ 30). Chủ dự án chọn canh giữa "Kính gửi" Công văn một nơi (#64).
14. ~~Văn thư dùng thử lần 4~~ (xong 07/12/2026): xem [docs/dung-thu-lan-4.md](docs/dung-thu-lan-4.md). Điểm: Xuất Word 8; Nhập Word/TXT 6,5; Soạn mới 7,5; Nhập PDF 6,5; Giao diện 7,5; Nhập ảnh 6. Ưu tiên tiếp: N1 (tự chèn "KT." từ Hồ sơ), N2/N3/N6/T4 (rơi chữ phần đầu), N4/T1 (bảng).

## 6. Quy tắc làm việc (chủ dự án đặt ra)

- **Ngôn ngữ:** luôn trả lời bằng tiếng Việt.
- **Phê duyệt bắt buộc:** phải có phê duyệt rõ ràng của chủ dự án trước mỗi lần gộp PR, mỗi lần phát sinh chi phí API bên ngoài, migration dữ liệu hoặc thao tác phá hủy.
- **Bảo mật:** không đưa secrets, khóa API, thông tin xác thực hay nội dung văn bản thật vào log. Chỉ dùng dữ liệu và ảnh chữ ký giả lập.
- **Cách làm:**
  - Mỗi nhóm việc một PR nhỏ.
  - Viết kiểm thử tái hiện trước khi sửa và chạy toàn bộ kiểm thử.
  - Mở PR, theo dõi CI.
- **Báo cáo:** bằng tiếng Việt, gồm link PR, SHA, kết quả kiểm thử và phần còn cần kiểm tra. Sau khi gộp, kiểm tra lại trên `main`.
- **Bình luận GitHub:** kết thúc bằng chân trang "Generated by Claude Code". Không viết chuỗi gọi Codex rà soát, vì chuỗi đó tự kích hoạt Codex.
