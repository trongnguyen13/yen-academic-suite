# Đọc ma trận đề cương

Ví dụ giả lập cho học viên quản lý giáo dục. Mục tiêu chung là đọc khảo sát đúng phạm vi. Với yêu cầu “hiểu tỷ lệ”, có thể đề xuất chỉ báo “với một bảng cho phép nhiều lựa chọn, học viên tính hai tỷ lệ và ghi đúng đơn vị của từng mẫu số”. Đặt chỉ báo bên cạnh lời chuẩn gốc nếu có.

| Chuẩn đề xuất | Đơn vị học | Học viên tập làm | Minh chứng | Phần cần xem lại |
|---|---|---|---|---|
| CD2 phân biệt tỷ lệ theo người và theo lượt | BH01 | So sánh hai mẫu số | Bảng hai dòng cá nhân | Nếu chỉ nộp bài nhóm thì chưa có căn cứ cho từng người |

Học phần nhiều buổi cần nêu lần giới thiệu, lần tập có phản hồi và lần thể hiện độc lập nếu có. Đừng gán đủ ba mức khi người học chưa có cơ hội thực hiện.

Từ thư mục skill, chạy python -B scripts/curriculum.py demo. Lệnh packet trả [đề cương thử](../examples/curriculum.json). Lệnh check đọc gói qua đầu vào chuẩn. Chỉ dùng simulation, mã dự án và mã yêu cầu giả lập. Tổng số phút của units phải khớp minutes. Mỗi mã chuẩn chỉ xuất hiện một lần trong một đơn vị. unmapped liệt kê chuẩn chưa phân bổ. Chỉ liên kết theo mã chưa đủ để xác nhận đáp ứng chuẩn.
