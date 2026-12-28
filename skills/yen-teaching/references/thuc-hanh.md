# Phiếu thực hành và điều chỉnh tại lớp

Ví dụ giả lập. Cho người học đọc bảng C1 nhiều lựa chọn. Yêu cầu ghi tử số, mẫu số, tên đơn vị và một câu giải thích. Khi đổi phiếu theo cặp, mỗi người đọc tên đơn vị trên phiếu bạn. Giữ lại bản cá nhân sau góp ý.

| Dấu hiệu quan sát | Câu gợi mở của giảng viên | Phần thu lại |
|---|---|---|
| Lấy toàn bộ phiếu làm mẫu số | Những ai đã trả lời đúng câu này? | Sơ đồ nhóm đủ điều kiện |
| Cộng phần trăm và đòi đúng 100% | Một người có thể xuất hiện ở mấy phương án? | Bảng theo người và theo lượt |
| Viết kết luận về tác động | Câu nào đo thay đổi trước và sau? | Câu đã chỉnh kèm giới hạn |

Nếu chỉ có 20 phút, giảm số vòng báo cáo, giữ bài cá nhân, ghi rõ chuẩn chưa đủ thời gian luyện. Không chép nguyên lịch 45 phút và chỉ sửa dòng tổng.

Chạy python -B scripts/teaching.py demo. Lệnh packet ghép đề cương với [kế hoạch mẫu](../examples/teaching.json). Lệnh check đọc JSON từ đầu vào chuẩn. upstream là đầu vào curriculum. spec.parent lấy fingerprint từ kết quả đối chiếu đề cương. Sửa đầu vào thì phải rà lại liên kết trước khi cập nhật mã. Một hoạt động mẫu dùng một chuẩn chính và một mã sản phẩm riêng. Kết quả có lịch, học liệu, minh chứng và unpractised. Đây là giới hạn của mô phỏng.

Dùng python -B scripts/teaching.py public với gói bài dạy qua đầu vào chuẩn để tách phần công khai tại máy. So lại từng chỉ dẫn, nội dung và nguồn trước khi chuyển. Giữ riêng ghi chú, đáp án và thông tin lớp. Trường parent trỏ tới bản bài dạy, public_hash ghi dấu kiểm của gói công khai đã rà. Không tự tạo lại dấu để bỏ qua sai khác.
