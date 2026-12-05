# ChayThu

Web app thống kê hai số cuối của kết quả xổ số miền Bắc. Trình duyệt tự yêu cầu dữ liệu khi mở trang và khi kết nối mạng trở lại. Máy chủ đồng bộ từ [Hệ Thống Xổ Số](https://hethongxoso.com/so-ket-qua-xsmb-200-ngay.html), giữ 100 kết quả đầy đủ để tra cứu và 154 kỳ đuôi số cho dự báo. Bản đồng bộ thành công được giữ trong bộ nhớ 5 phút trước khi yêu cầu lại nguồn.

## Chạy

Cần Python 3.10 trở lên và kết nối HTTPS từ máy chủ tới nguồn dữ liệu.

```sh
python server.py
```

Mở `http://localhost:3000` từ máy chạy. Trên điện thoại cùng mạng Wi-Fi, dùng địa chỉ IP của máy chạy và cổng 3000. Muốn dùng ngoài mạng đó, đặt ứng dụng trên máy chủ có HTTPS. Trang và API chạy chung cổng.

## Cách tính

Xếp hạng theo số kỳ xuất hiện ít nhất một lần. Ước lượng cho mỗi cặp dùng công thức `(số kỳ xuất hiện + 25 × xác suất lý thuyết) / (số kỳ + 25)`. Mốc lý thuyết giả định các đuôi đều và độc lập. Chọn một trong 50 kỳ đã quay để xem tần suất và xác suất của từng cặp, sau đó đối chiếu với kết quả thực tế. Với mục tiêu ở vị trí T, cửa sổ gồm 100 kỳ từ T−104 đến T−5, tính theo kỳ mở thưởng. Bốn kỳ T−4 đến T−1 nằm ngoài cửa sổ. Quy tắc này cũng áp dụng cho kỳ tiếp theo. Bảng hiển thị điểm Brier theo kỳ và trung bình 50 kỳ.
