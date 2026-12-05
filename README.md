# ChayThu

Web app thống kê hai số cuối của kết quả xổ số miền Bắc. Trình duyệt tự yêu cầu dữ liệu khi mở trang và khi kết nối mạng trở lại. Máy chủ lấy 100 kỳ hoàn chỉnh từ [Hệ Thống Xổ Số](https://hethongxoso.com/so-ket-qua-xsmb-100-ngay.html), giữ bản gần nhất trong bộ nhớ và dùng lại trong tối đa 5 phút giữa các lần tải thành công.

## Chạy

Cần Python 3.10 trở lên và kết nối HTTPS từ máy chủ tới nguồn dữ liệu.

```sh
python server.py
```

Mở `http://localhost:3000` từ máy chạy. Trên điện thoại cùng mạng Wi-Fi, dùng địa chỉ IP của máy chạy và cổng 3000. Muốn dùng ngoài mạng đó, đặt ứng dụng trên máy chủ có HTTPS. Trang và API chạy chung cổng.

## Cách tính

Xếp hạng theo số kỳ xuất hiện ít nhất một lần. Ước lượng cho mỗi cặp dùng công thức `(số kỳ xuất hiện + 25 × xác suất lý thuyết) / (số kỳ + 25)`. Mốc lý thuyết giả định các đuôi đều và độc lập. Kiểm thử cuốn chiếu tính sai số Brier trên 60 kỳ cuối. Ở mỗi bước, mô hình chỉ học từ các kỳ trước kỳ được kiểm tra.
