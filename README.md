# Lab 01 – Kiểm tra biểu mẫu và độ trễ mạng

| Thông tin | Nội dung |
|---|---|
| Trường | Học viện Công nghệ Bưu chính Viễn thông – Phân hiệu Thành phố Hồ Chí Minh |
| Khoa | Công nghệ Thông tin 2 |
| Học phần | INT1405 – Các hệ thống Phân tán |
| Lớp học phần | Nhóm 2 · Học kỳ 1 · Năm học 2026–2027 |
| Sinh viên | Nguyễn Minh Tâm |
| Mã sinh viên | N23DCCN053 |
| Email trường | [n23dccn053@student.ptithcm.edu.vn](mailto:n23dccn053@student.ptithcm.edu.vn) |

## Mở nhanh

**Nhấp đúp `CHAY.bat` trong thư mục này.** Trình duyệt tự mở biểu mẫu đăng ký. Giữ cửa sổ lệnh mở khi sử dụng. Nếu trình duyệt chưa mở, sao chép địa chỉ `http://127.0.0.1:...` hiển thị trong cửa sổ lệnh. Nhấn Enter tại cửa sổ đó để dừng máy chủ.

## Đề bài chương 01 · Chuyên cần

**Client-Server Form-Validation Split Layout**

Xây dựng biểu mẫu đăng ký theo kiến trúc client–server. Đầu tiên gửi dữ liệu lên máy chủ để kiểm tra và đo thời gian chờ khi dữ liệu sai. Sau đó chuyển phần kiểm tra định dạng sang JavaScript để báo lỗi sớm, giữ bước xác thực độc lập ở máy chủ. Vẽ sơ đồ phân chia xử lý, đo chênh lệch giữa hai chế độ và giải thích giả định sai về độ trễ mạng mà cách làm này khắc phục.

## Cài đặt và thực thi

Tải mã nguồn về máy và giải nén toàn bộ nếu dùng ZIP. Nếu tải riêng bài này, cài [Python 3.10 trở lên](https://www.python.org/downloads/) và bật tùy chọn thêm Python vào PATH. Chương trình dùng thư viện chuẩn. Nếu có bộ `runtime` đi kèm nhóm bài trên Windows x64, có thể mở ngay mà không cần cài Python.

Trên Windows, nhấp đúp `CHAY.bat`. Cũng có thể mở terminal ở thư mục chứa README và chạy `python server.py --port 0 --browser`. Cần trình duyệt có JavaScript. Node.js chỉ cần khi chạy riêng bộ kiểm thử tự động hoặc công cụ đo dòng lệnh.

## Thử hai nút với cùng dữ liệu

| Tình huống | Yêu cầu HTTP | Kết quả |
|---|---:|---|
| Dữ liệu sai, chỉ kiểm tra tại server | 1 | HTTP 400 |
| Dữ liệu sai, kiểm tra tại client trước | 0 | Báo lỗi ngay tại trình duyệt |
| Dữ liệu đúng, ở cả hai chế độ | 1 mỗi lần | HTTP 201 |

Nhập thử tên `Alice`, email `alice@example.com` và mật khẩu giả `demo1234`, rồi nhấn lần lượt hai nút. Thời gian có thể khác giữa các máy. Với RTT giả lập 400 ms, chỉ lần nhập sai được kiểm tra tại client mới tránh được một lượt gửi.

## Ảnh chụp chương trình

**Hình 1.** Dữ liệu sai được chặn ngay trên trình duyệt, trong khi chế độ kiểm tra ở máy chủ gửi một yêu cầu.

![Dữ liệu sai được chặn ngay trên trình duyệt, trong khi chế độ kiểm tra ở máy chủ gửi một yêu cầu.](minh-chung/lab-01-1.png)

**Hình 2.** Với dữ liệu hợp lệ, cả hai chế độ đều gửi một yêu cầu và nhận kết quả thành công.

![Với dữ liệu hợp lệ, cả hai chế độ đều gửi một yêu cầu và nhận kết quả thành công.](minh-chung/lab-01-2.png)

[Nhật ký đo riêng bằng dòng lệnh](demo_output.txt)

## Sơ đồ kiến trúc và giao diện

```mermaid
flowchart LR
  subgraph Browser[Trình duyệt]
    A[Form] --> B{Chọn chế độ}
    B -->|Client trước| C{JS hợp lệ?}
    C -->|Sai, 0 request| D[Hiện lỗi ngay]
    C -->|Đúng| E[POST /api/register]
    B -->|Chỉ server| E
    H[Hiện kết quả và thời gian]
  end
  subgraph Server[Python HTTP]
    F[Đọc JSON] --> G{Kiểm tra lại}
    G -->|Sai| I[400 và lỗi]
    G -->|Đúng| J[201]
  end
  E -->|WAN| F
  I --> H
  J --> H
```

Form gửi JSON có ba chuỗi. Tên đăng nhập dài 3–20 ký tự ASCII gồm chữ, số hoặc dấu gạch dưới. Email có một @, phần tên miền có dấu chấm và không có khoảng trắng. Mật khẩu dài ít nhất 8 điểm mã Unicode. Đây là kiểm tra định dạng đơn giản. Server giới hạn thân yêu cầu ở 16 KiB, từ chối JSON hỏng và kiểu dữ liệu sai. Phản hồi gồm `ok` và `errors` theo trường, không trả lại mật khẩu.

## Kết quả đo và giả định về độ trễ

Giả định sai của Peter Deutsch được minh họa ở đây là **độ trễ mạng bằng 0**. Trong phiên chụp màn hình với dữ liệu sai, kiểm tra trên trình duyệt mất 0,50 ms và không phát sinh HTTP. Gửi thẳng đến máy chủ mất 407,00 ms. Chênh lệch của lần đo này là **406,50 ms**, gần với một vòng mạng giả lập 400 ms.

Khi dữ liệu đúng, cả hai chế độ đều phải gửi một yêu cầu. Thời gian tương ứng là 412,00 ms và 406,80 ms. Kết quả chỉ ra lợi ích ở bước phản hồi lỗi nhập liệu. Thời gian thực tế thay đổi theo máy và từng lần chạy.

## Vì sao cần kiểm tra ở cả hai phía?

Kiểm tra tại trình duyệt giúp người dùng thấy lỗi sớm, nhất là khi độ trễ mạng cao. Server vẫn kiểm tra mọi yêu cầu vì client có thể bỏ qua JavaScript. Bài mô phỏng xác thực biểu mẫu và không lưu mật khẩu.

## Chi tiết triển khai

- **Kiến trúc và độ trễ.** Chạy demo với RTT giả lập 400 ms. Cùng một lần nhập sai, kiểm tra cục bộ bỏ được một lượt HTTP. Chênh lệch thời gian còn bao gồm chi phí thiết lập kết nối và xử lý.
- **Phân chia trách nhiệm.** `app.js` hiển thị kết quả. `validation.js` quyết định khi nào gửi. `benchmark.js` dùng cùng hàm register để đếm yêu cầu và kiểm tra phản hồi. Dữ liệu đúng luôn đi qua server ở cả hai chế độ.
- **Trường hợp biên.** `test_lab.py` gọi thẳng HTTP bỏ qua JS, kiểm tra sai kiểu, kích thước, JSON lỗi và đối chiếu hai bộ quy tắc với Unicode.

Tham khảo Lecture 01, trang 6, 9–10 và 21.
