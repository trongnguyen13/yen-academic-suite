# Kiểm thiết kế mẫu

Chạy trong thư mục skill, dùng Python 3.9 trở lên. [Công cụ](../scripts/methodology.py) chỉ xử lý dữ liệu giả lập ngoại tuyến. Lệnh `demo` đọc [thiết kế P06](../examples/design.json). Lệnh `check` nhận JSON UTF-8 cùng cấu trúc qua đầu vào chuẩn.

```text
python -B scripts/methodology.py demo
python -B scripts/methodology.py check
```

Thiết kế dùng hai câu hỏi và mục tiêu gợi ý của DEMO05, phạm vi S01. Mã bộ nguồn liên kết với kho giả lập Phase 5. Không coi đây là sự đồng ý của tác giả. Mốc 5 ngày, cách chọn người tự nguyện và câu hỏi của FORM01 đều là giả định kỹ thuật, chưa được kiểm định.

| Câu | Điều kiện | Quy ước |
|---|---|---|
| P1 | Mọi dòng mẫu | Số ngày tự báo cáo áp lực, số nguyên từ 0 đến 5. Số 0 hợp lệ |
| L1 | P1 lớn hơn 0 | Mức áp lực thường cảm thấy, thứ bậc 1 đến 4 |
| C1 | P1 lớn hơn 0 | Nhiều lựa chọn. NONE là không dùng cách nào và phải đứng một mình |

Mỗi người một dòng, một thời điểm, không trọng số. Dùng null khi thiếu hoặc không được hỏi. Dựa vào P1 để tách lý do. P1 thiếu thì chưa biết có đủ điều kiện cho hai câu sau. Không suy ngược P1 từ L1 hay C1. Mục tiêu COPE chỉ được phản ánh ở nhóm tự báo cáo có áp lực. Muốn hỏi toàn bộ nhóm thì phải sửa thiết kế và xác nhận lại phạm vi.

Mã mục và công cụ bắt đầu bằng chữ cái in hoa, tiếp theo là chữ in hoa, số, gạch nối hoặc gạch dưới. Đổi mã bản khi thay quy tắc hoặc câu chữ. Gói kết quả liên kết thiết kế bằng dấu kiểm SHA-256 của JSON chuẩn hóa. Mã này giúp phát hiện sai khác, không chứng minh nội dung đúng.

`simulation_ready` chỉ cho phép chuyển sang thử số học. `design_needed` yêu cầu rà lại phương án. Giữ `ethics=unassessed`, `can_collect=false` và `can_publish=false`. Không thay trạng thái bằng tay để đi tiếp.

## Đối chiếu giới hạn của câu hỏi

Bộ thử 0.6.1 yêu cầu period gồm length nguyên dương và unit. Với số ngày trên toàn kỳ, đặt bound=period. Cận trên phải bằng độ dài kỳ và cùng đơn vị. Viết rõ cụm số và đơn vị trong window, eligibility và lời câu hỏi, chẳng hạn “5 ngày”. Nếu thay kỳ, rà lại cả ba, lập phiếu mới rồi kiểm dữ liệu. Không chỉnh câu trả lời để ép vào miền cho phép.

Biến score trong thử nghiệm là điểm nguyên, unit là “điểm”, min không âm, max bằng ceiling. Nêu trần trong câu hỏi như “10 điểm”. Nếu thang khác quy ước hoặc lời câu hỏi có nhiều mốc, cần đọc thủ công. Đối chiếu số và đơn vị không đánh giá được độ giá trị của công cụ.
