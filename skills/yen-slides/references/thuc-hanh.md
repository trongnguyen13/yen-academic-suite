# Kiểm bản chiếu và ghi chú

Khi trình bày bảng nhiều lựa chọn, có thể lần lượt nêu hai tỷ lệ, giao bảng để học viên xác định mẫu số, dành một trang cho câu cần phản biện rồi thu nhận xét. Giữ câu trả lời mẫu ngoài bản chiếu. Ghi rõ ví dụ hư cấu hoặc bảng dẫn lại trên từng trang.

Trong thư mục skill, chạy python -B scripts/slides.py demo để xem nội dung công khai theo hoạt động. Lệnh demo-html trả [bản chiếu HTML](../assets/classroom.html) đã điền dữ liệu qua đầu ra chuẩn UTF-8. Lưu bằng công cụ giữ UTF-8. Mở tệp ngoại tuyến, dùng phím mũi tên trái và phải hoặc nút chuyển trang. Có thể in toàn bộ.

Lệnh packet trả gói tối giản cùng [thông số bản chiếu](../examples/slides.json). Lệnh check hoặc html đọc gói qua đầu vào chuẩn. upstream chỉ có trường công khai do Yen Teaching tách tại chỗ. spec.public_hash phải khớp gói đã rà. spec.parent phải khớp fingerprint của bài dạy. Xem lại nội dung công khai trước khi chiếu. Trạng thái pending chặn dựng trang. simulation_only chỉ cho xem thử. Mẫu tạo một trang cho mỗi hoạt động và dùng nguyên chỉ dẫn, học liệu và vị trí nguồn. Mã không đọc được ý nghĩa văn bản tự do. Không dán thông tin riêng vào trường công khai. Ghi chú speaker_notes giữ riêng ở đầu mối, không có trong gói này.
