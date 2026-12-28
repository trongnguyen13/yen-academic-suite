# Đối chiếu đầu vào bằng kho giả lập

Dùng Python 3.9 trở lên. Từ thư mục skill đã cài, chạy một trong các lệnh sau. Công cụ không lưu tệp, đọc hồ sơ hay tìm mạng.

```text
python -B scripts/research.py demo
python -B scripts/research.py packet
python -B scripts/research.py analyze
```

- `demo` chạy từ kho giả lập kèm gói. `packet` xuất ví dụ đầu vào. `analyze` đọc JSON UTF-8 qua đầu vào chuẩn. Mã thử nằm trong [research.py](../scripts/research.py).
- Gói gồm `mode` bằng simulation, `project`, `scope_id`, `aim`, `catalog` chứa kho đầu vào và `report` chứa toàn bộ kết quả Yen Literature. Đối chiếu mã với đề tài được giao. Không tự đổi mã báo cáo cũ để khớp yêu cầu mới. Chỉ dùng kho thử đã được phép.
- Công cụ chạy lại tìm kiếm và đối chiếu toàn bộ báo cáo. Cách làm này phát hiện kết quả bị thay đổi riêng lẻ. Không chứng minh danh tính, tính đúng đắn của nhãn do người nhập gán hoặc chất lượng thực tế của công trình.
- Mẫu `describe` chỉ gợi ý câu hỏi mô tả tự báo cáo của từng người. `population` là tên nhóm, `context` là cụm chỉ hoàn cảnh, `label` là tên nội dung. Điều chỉnh thủ công theo thiết kế thực tế. Không dùng mẫu này để phân tích nghiên cứu lý luận, trường học là đơn vị phân tích hoặc suy quan hệ nhân quả.
- `no_evidence` nghĩa là không có đoạn đủ điều kiện cho chủ đề trong lần tìm này. `limited_access` nghĩa là chỉ có tóm tắt hoặc đoạn trích. `review_scope` yêu cầu kiểm tiếp phạm vi so sánh. Khi không có bằng chứng cho một chủ đề, để trống đề xuất tương ứng. Với mục tiêu `causal` hoặc `effectiveness`, dừng ở nhu cầu thiết kế. Mọi đề xuất đều chờ tác giả xem xét.
- Khi chuyển giữa các skill trong công việc thật, dùng bảng đã loại thông tin nhận diện và phần bằng chứng được phép. Không truyền tệp nội bộ theo cấu trúc mô phỏng này. Nếu chỉ có ghi chép hoặc câu hỏi thăm dò, có thể phân tích thủ công và nêu giới hạn.

## Kho tự chọn và phiên bản

Lệnh python -B scripts/research.py prepare đọc JSON qua đầu vào chuẩn gồm mode=simulation, project, scope_id, aim và catalog. Dùng đầu ra làm đầu vào cho analyze. Không cần chép tay bảng đọc. Khi đổi kho, lập gói mới.

Xem other_versions và version_alerts theo chủ đề. Khi trạng thái là version_check, xem các mã chờ trong pending, đối chiếu từng bản và chưa chuyển đề xuất liên quan sang thiết kế. Bản phụ không làm tăng số công trình. Với version_comparisons, đọc cả hai lời văn trước khi trích dù nhãn giống nhau.

Lệnh analyze trả historical_only. Để kiểm sử dụng lại, chạy python -B scripts/research.py reuse với JSON gồm analysis (gói cho analyze) và sources (gói kiểm nguồn của Yen Literature, operation là read). Hai kho phải khớp. Khi có nguồn bị rút, sai phiên bản, mất quyền hoặc ngoại tuyến thì dừng. Không suy ra quyền lưu hoặc chia sẻ. Kể cả khi mã khớp, đọc lại ý nghĩa của các đoạn khác lời.
