# ChayThu

Web app thống kê hai số cuối của xổ số miền Bắc. Máy chủ tải lịch sử từ [Hệ Thống Xổ Số](https://hethongxoso.com/so-ket-qua-xsmb-300-ngay.html). Các kỳ cũ hơn lấy từ [kho CSV XSMB](https://github.com/khiemdoan/vietnam-lottery-xsmb-analysis), sau khi đối chiếu ngày và kết quả trong phần giao nhau. App dùng 1.104 kỳ đuôi số để kiểm thử và giữ đủ giải của 100 kỳ gần nhất cho phần tra cứu.

## Chạy ứng dụng

Cần Python 3.10 trở lên và kết nối HTTPS từ máy chủ tới nguồn dữ liệu.

```sh
python server.py
```

Nếu trang kết quả lỗi hoặc đổi giao diện, máy chủ lấy toàn bộ dữ liệu từ kho CSV. Nếu kho CSV lỗi, máy chủ dùng phần lịch sử của lần đồng bộ thành công gần nhất. Bản này lưu trong `data/last-results.json`, nên sau khi khởi động lại vẫn có dữ liệu để hiển thị dù cả hai nguồn đều lỗi. Trang web ghi rõ khi đang dùng nguồn dự phòng hoặc bản đã lưu.

Mở `http://localhost:3000`. Trên điện thoại cùng mạng Wi-Fi, dùng địa chỉ của máy chạy và cổng 3000. Để truy cập ngoài mạng đó, đặt ứng dụng trên máy chủ có HTTPS.

## Dự báo và kiểm thử

Tần suất tính theo số kỳ có cặp xuất hiện ít nhất một lần. Một dự báo cho kỳ T dùng 100 kỳ từ T−104 đến T−5, tính theo thứ tự mở thưởng. Kỳ tiếp theo dùng cùng mốc. Với mỗi phạm vi giải, app so hai cách tính:

- **Lý thuyết** giả định đuôi số đồng đều và độc lập.
- **Tần suất làm trơn** dùng `(số kỳ xuất hiện + 25 × xác suất lý thuyết) / (số kỳ + 25)`.

App tự chọn cách có Brier thấp hơn trên 30 kỳ cuối **bên trong** cửa sổ 100 kỳ, dùng cửa sổ mở rộng từ 66 đến 95 kỳ kết thúc tại T−5 cho từng dự báo nội bộ. Nếu bằng điểm, app dùng mốc lý thuyết. App kiểm thử cách tự chọn cùng hai phương án gốc trên 1.000 kỳ mục tiêu gần nhất. Kết quả thực tế của kỳ mục tiêu chỉ dùng để chấm điểm. Điểm Brier thấp hơn là tốt hơn.

## Kiểm tra trước khi mở PR

Cần thêm Node.js 20 trở lên. Chạy bộ kiểm tra hoặc bật hook cho clone hiện tại:

```sh
sh scripts/check.sh
git config core.hooksPath .githooks
```

Hook pre-commit kiểm tra nội dung đã đưa vào staging. Workflow GitHub Actions chạy cùng bộ kiểm tra. Để GitHub bắt buộc qua cổng trước khi merge, cấu hình ruleset của nhánh `main` yêu cầu pull request và status check của workflow.
