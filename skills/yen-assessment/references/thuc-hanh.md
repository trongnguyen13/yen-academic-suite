# Kiểm khả năng đo của câu hỏi

Với chuẩn “giải thích vì sao hai mẫu số khác nhau”, câu chỉ hỏi tính 5/7 còn thiếu phần giải thích. Có thể bổ sung yêu cầu so sánh với tỷ lệ theo lượt chọn. Nếu không được sửa đề, đánh dấu chưa đo phần giải thích.

Ví dụ một tiêu chí đề xuất về đơn vị trong bài nhiều lựa chọn.

| Mức | Dấu hiệu trên sản phẩm | Gợi ý phản hồi |
|---|---|---|
| 0 | Đảo đơn vị hoặc bỏ cả hai | Ghi tên nhóm đang đếm sau từng mẫu số |
| 1 | Nêu đúng đơn vị cho một phép chia | Đối chiếu người trả lời với số lượt được chọn |
| 2 | Phân biệt hai mẫu số và nêu lý do | Thử kiểm tra một phương án thứ hai |

Từ thư mục skill, chạy python -B scripts/assessment.py demo. Lệnh packet trả gói đầu vào. Lệnh check đọc JSON qua đầu vào chuẩn gồm upstream là gói bài dạy và spec là [đề đánh giá thử](../examples/assessment.json). parent khớp fingerprint của bài dạy. Bộ thử chấp nhận đánh giá quá trình với ba mức 0, 1, 2 trên mỗi tiêu chí. Quy ước này chỉ áp dụng ví dụ phần mềm. Xem unmeasured và unallocated trước khi xem tổng điểm. learner và instructor phải tách khi bàn giao. Không gửi nguyên JSON cho người học.

Từ 7.1, mỗi câu có action trùng chuẩn và material trùng học liệu ở hoạt động. Xem review_questions để biết câu cần đọc lại. Mã hành động thử gồm DISTINGUISH, CALCULATE và INTERPRET. Dấu hiệu từ ngữ chỉ giúp sàng lọc. Không tự chấm hoặc xác nhận mức đạt dựa vào từ khóa.
