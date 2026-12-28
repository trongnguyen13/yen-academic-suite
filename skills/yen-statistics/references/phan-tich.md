# Đọc dữ liệu và lựa chọn phân tích

## Trước khi tính

Đọc nguyên câu hỏi và phương án trả lời. Lập một bản kê mỗi dòng đại diện cho ai hoặc cho lượt nào. Đối chiếu tổng số mời, tham gia, đủ điều kiện, trả lời và được đưa vào từng phép tính. Ghi rõ mốc thời gian, phạm vi và nguyên nhân loại. Không tính tỷ lệ phản hồi khi không biết số mời đủ điều kiện.

Kiểm định dạng số, dấu thập phân, đơn vị, mã thiếu, khoảng hợp lệ, câu lọc, lặp dòng và quan hệ giữa cột. Không coi hai dòng giống nhau là trùng người khi chưa có mã ghép. Không tự suy cặp từ thứ tự dòng. Nếu phát hiện sai, nêu mã dòng, cột, quy tắc và yêu cầu đối chiếu. Bảo toàn tệp đầu vào và các bước xử lý để có thể làm lại.

## Theo câu hỏi và thiết kế

| Bài toán | Bước đầu | Trước khi đi xa hơn |
|---|---|---|
| Tỷ lệ một phương án | n/N hợp lệ của chính câu, ghi số thiếu | Kiểm một hay nhiều lựa chọn, nhánh, trọng số, cách làm tròn |
| Nhiều lựa chọn | Số người chọn mỗi phương án chia cho số người trả lời hợp lệ | Phân biệt tỷ lệ theo người với tỷ trọng trên tổng số lượt chọn. Tổng theo người có thể vượt 100% |
| Từng mục thứ bậc | Phân bố có thứ tự, số người và tỷ lệ từng mức | Không tự giả định khoảng cách giữa các mức bằng nhau hoặc đặt ngưỡng phân loại |
| Số đếm, thời gian, điểm số | Phân bố, trung vị, khoảng biến thiên, trung bình và độ phân tán phù hợp | Kiểm điểm bất thường và lệch phân bố. Ghi quy tắc phân vị, đơn vị, phân biệt độ lệch chuẩn và sai số chuẩn |
| Hai nhóm độc lập | Nêu đại lượng cần so, tóm tắt từng nhóm và chênh lệch theo chiều đã chọn | Với trung bình có thể cân nhắc Welch khi phù hợp. Với tỷ lệ xem bảng đếm, số kỳ vọng và khả năng dùng kiểm định chính xác |
| Trước và sau trên cùng người | Ghép đúng mã, kiểm số cặp đủ và phân bố chênh lệch | Cân nhắc phân tích cặp. So sánh hai trung bình gộp không đủ để tính độ phân tán của chênh lệch |
| Liên hệ hoặc dự báo | Đối chiếu các biến trên cùng đơn vị, xem hình dạng liên hệ và ngoại lệ | Cân nhắc Pearson cho liên hệ tuyến tính, Spearman cho liên hệ thứ hạng đơn điệu, mô hình phù hợp kiểu kết cục nếu cần điều chỉnh |
| Nhiều trường, lớp, đợt hoặc trọng số | Xác định cụm, tầng, đơn vị chọn mẫu, trọng số và cách ghép | Cần phương án tính độ bất định phù hợp cấu trúc. Không mặc định từng quan sát độc lập |

Đây là hướng lựa chọn. Xem xét giả định cụ thể, mục tiêu ước lượng và giới hạn trước khi chạy. Với phân tích suy luận, ghi giả thuyết, so sánh chính, kiểm tra điều kiện, cách xử lý nhiều phép thử, cỡ ảnh hưởng, độ bất định, tham số, công cụ và phiên bản thực dùng. Chỉ báo kết quả đã tính từ dữ liệu đủ căn cứ. Không suy “hai nhóm giống nhau” chỉ vì chưa có bằng chứng về khác biệt. Không suy tác động từ tương quan.

## Thang đo và dữ liệu thiếu

Đối chiếu từng mục với phiên bản công cụ được phép. Kiểm hướng, mã đảo điểm, cấu phần, quy tắc thiếu và cách tổng hợp. Giữ riêng dữ liệu gốc và điểm tính lại. Nếu chưa có tài liệu chấm điểm, chỉ trình bày từng mục. Không tự báo hệ số tin cậy từ tỷ lệ tổng hợp hoặc coi một hệ số là bằng chứng đầy đủ về giá trị đo.

Phân biệt chưa đủ điều kiện, chưa rõ điều kiện, người đủ điều kiện bỏ trống, từ chối, không biết và số 0 thật. Ghi mẫu số theo biến, theo cặp hoặc theo mô hình. Không mặc nhiên áp dụng một cách loại thiếu cho mọi phép tính. Cân nhắc mức độ và khả năng sai lệch, nêu tác động khi thay quy tắc xử lý.

## Mẫu trả kết quả

| Mã bảng và công cụ | Câu, nhóm, thời điểm | n/N, thiếu và loại | Công thức và đơn vị | Kết quả | Diễn giải được phép, phần cần kiểm |
|---|---|---|---|---|---|
| … | … | … | … | … | … |

Cộng lại tổng nhóm, đối chiếu số hợp lệ, mẫu số và mã phương án. Tính từ số gốc, chỉ làm tròn ở đầu ra. Chênh lệch giữa hai tỷ lệ phần trăm được diễn đạt bằng điểm phần trăm khi lấy hiệu trực tiếp. Nếu kết quả từ phần mềm ngoài, kiểm nhãn bảng, biến, nhóm tham chiếu, cỡ mẫu, cơ chế loại thiếu, tùy chọn và cảnh báo. Nêu rõ chỉ đọc bảng hay đã chạy lại từ dữ liệu.
