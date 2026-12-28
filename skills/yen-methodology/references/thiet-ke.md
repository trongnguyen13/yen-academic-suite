# Thiết kế theo điều cần biết

## Từ câu hỏi đến bằng chứng

Lập một hàng cho từng mục tiêu. Nêu điều cần biết, người cung cấp thông tin, đơn vị được phân tích, nguồn, cách chọn, thời điểm, công cụ, chỉ báo, quy tắc tính và giới hạn. Thử trả lời bằng dạng dữ liệu dự kiến. Nếu không trả lời được, cho tác giả lựa chọn giữa điều chỉnh thiết kế và thu hẹp câu hỏi.

| Mục đích | Phương án cần cân nhắc | Giới hạn cần kiểm |
|---|---|---|
| Mô tả một nhóm | Khảo sát có thời điểm, quan sát hoặc hồ sơ được phép | Tự báo cáo khác quan sát. Mô tả người trả lời chưa đại diện mọi trường |
| Tìm hiểu trải nghiệm | Phỏng vấn, nhật ký, quan sát với lý do chọn trường hợp | Ai được mời, ai vắng mặt, vị thế của người hỏi, tình huống ngược với nhận định |
| Xem xét liên hệ | Đo từng biến trên đơn vị phù hợp, cân nhắc yếu tố gây nhiễu | Chiều thời gian, lặp đo, học sinh cùng lớp, lớp cùng trường |
| Đánh giá biện pháp | Xác định mức thay đổi muốn ước lượng, mốc đo, cách so sánh và khả năng giải thích khác | Khác biệt ban đầu, triển khai không đồng đều, hao hụt và thay đổi đồng thời |
| Nghiên cứu lý luận | Nêu tiêu chí chọn tài liệu, đơn vị so sánh và căn cứ tổng hợp | Không ép lập bảng hỏi khi không có mục tiêu khảo sát |
| Phối hợp định tính và định lượng | Chỉ rõ mỗi phần trả lời câu hỏi nào, thứ tự và cách kết hợp | Cách xử lý khi các nguồn không thống nhất |

Với dữ liệu định tính, mô tả cách ghi, ẩn danh, mã hóa, đối chiếu cách hiểu và kiểm tra trường hợp ngoại lệ khi có căn cứ. Không tự tuyên bố đã bão hòa dữ liệu, đã ghi âm hoặc đã có người mã hóa độc lập. Khi dự kiến phỏng vấn, hỏi mở về một tình huống cụ thể trước khi đưa lựa chọn gợi ý.

## Người tham gia và cỡ mẫu

- Ghi tổng thể muốn nói đến, nhóm tiếp cận được, tiêu chí chọn và loại, khung mẫu, cách mời, số phản hồi, số hợp lệ và số thực sự phân tích. Phân biệt người, lượt, lớp và trường. Với nhiều đợt đo cần mã ghép đã ẩn danh.
- Muốn ước lượng tỷ lệ, hỏi về độ chính xác, mức tin cậy, tỷ lệ dự kiến có căn cứ và thiết kế mẫu. Muốn so sánh, làm rõ khác biệt có ý nghĩa thực tiễn, độ biến thiên, tỷ lệ phân nhóm, mức sai lầm và lực kiểm định mong muốn. Xem xét cụm, hao hụt và tính khả thi. Không dùng số người trong ví dụ làm khuyến nghị cỡ mẫu.
- Với mẫu tự nguyện, nêu nguy cơ tự chọn. Không dùng quy mô lớn để bảo đảm tính đại diện. Với nghiên cứu định tính, giải thích lý do chọn bối cảnh, độ đa dạng cần có và điều kiện xem xét dừng thu thập.

## Xây dựng và thử công cụ

Mỗi câu chỉ đo một nội dung. Thay “Thầy cô có thường xuyên bị áp lực và nhờ hỗ trợ không?” bằng hai câu tách riêng tần suất áp lực và hành động khi có áp lực. Người không gặp tình huống được bỏ qua câu hỏi có điều kiện. Người bỏ trống câu sàng lọc chưa xác định được điều kiện, không gán là không gặp tình huống.

| Trường trong bảng biến | Nội dung cần có |
|---|---|
| Mã và nguồn | Mã công cụ, phiên bản, mục, câu chữ, nguồn và quyền sử dụng |
| Kiểu và đơn vị | Định danh, thứ bậc, số đếm, liên tục hoặc nhiều lựa chọn. Ghi đơn vị và hướng điểm |
| Miền hợp lệ | Mã và nhãn từng phương án, giới hạn, lựa chọn loại trừ, điểm đảo nếu có |
| Điều kiện | Ai được trả lời, quy tắc nhảy câu, phân biệt thiếu, không áp dụng, không biết và từ chối |
| Tính điểm | Mục thuộc từng thành phần, quy tắc cộng hoặc trung bình, số mục tối thiểu, cách xử lý thiếu và ngưỡng có nguồn |
| Phân tích | Câu hỏi cần trả lời, phép tính, mẫu số, yếu tố phân tầng, mã ghép, trọng số nếu có |

Nếu dùng thang có sẵn, kiểm phiên bản, ngôn ngữ, đối tượng, hướng dẫn chấm và quyền điều chỉnh. Đảo điểm chỉ khi tài liệu quy định, theo hai đầu mút hợp lệ, không đảo mã thiếu. Không tự gộp các câu đơn lẻ hoặc suy giá trị thang từ một hệ số nhất quán nội tại. Đề xuất đọc thử để người tham gia giải thích họ hiểu câu hỏi ra sao, thử các nhánh trả lời, rà thời gian, từ ngữ nhạy cảm và giữ lịch sử thay đổi.

## Quyền và điều còn chờ

Ghi riêng bằng chứng thực có, việc dự kiến và nội dung chưa xác định. Xem xét người mời có quyền đánh giá người tham gia hay không, cách từ chối, bảo vệ học sinh, dữ liệu định danh, cách lưu và người được xem. Không tự đặt yêu cầu pháp lý thay nơi nghiên cứu. Khi chưa rõ thủ tục, đề nghị xác minh với đơn vị có thẩm quyền. Không ghi “đã được phê duyệt” từ một ô được đánh dấu hoặc từ yêu cầu viết cho đủ bài.
