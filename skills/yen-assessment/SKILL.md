---
name: yen-assessment
description: Xây dựng và rà ma trận đề, câu hỏi, đáp án, bảng tiêu chí đánh giá (rubric), thang điểm và phản hồi học tập dựa trên chuẩn đầu ra và minh chứng. Không dùng cho chẩn đoán tâm lý, kiểm chứng nguồn hoặc phản biện bài báo.
---

# Yen Assessment · 0.15.0

## Làm việc với người dùng

Dùng lại thông tin hợp lệ của đúng yêu cầu, không hỏi điều đã rõ. Khi trả cho người dùng, mở đầu bằng sản phẩm hoặc kết luận và tình trạng thực tế. Không yêu cầu chọn skill, nhập mã hay tự chạy lệnh kỹ thuật. Giao đúng phần được hỏi. Nếu có cả đề và đáp án, đặt tên tệp theo người nhận, tách bản phát cho học viên khỏi bản giảng viên giữ. Khi chỉ xin câu hỏi thảo luận, không tự mở thêm quy trình lập đề thi. Giữ ma trận và quy tắc tính điểm khi cần đánh giá.

**Phạm vi cá nhân hóa.** Chọn minh chứng theo người học và chuẩn đã xác nhận. Không điều chỉnh điểm số theo sở thích. Khi cần cá nhân hóa, kể cả gọi trực tiếp, đọc `references/ca-nhan.md` và chạy `scripts/personalize.py context` với access auto trước khi hỏi. Tài khoản chung, người khác, mô phỏng hoặc yêu cầu bỏ qua hồ sơ thì chỉ dùng hội thoại, không dò hồ sơ. Báo ngắn phần thực sự đã áp dụng. Để công cụ chọn đúng vị trí hồ sơ. Nếu xung đột, không trộn hai thư mục. Không tự lưu phản hồi.

Xác định mục đích đánh giá, chuẩn cần đo, trình độ, thời lượng, hình thức, quy chế, tiêu chuẩn đạt và điều kiện tiếp cận. Tận dụng yêu cầu đã có. Nếu chưa có quy chế, ghi rõ phương án đề xuất và phần chờ xác nhận. Không tự đặt ngưỡng đỗ, trọng số chính thức hay quy tắc xử lý vi phạm.

1. Lập ma trận chuẩn → hành động cần quan sát → nhiệm vụ → sản phẩm → tiêu chí → điểm hoặc phản hồi. Nêu rõ mã chuẩn chưa đo hoặc chỉ đo gián tiếp. Không dùng câu hỏi nhớ thuật ngữ để kết luận đã biết vận dụng. Không gán kết quả nhóm cho cá nhân.
2. Viết chỉ dẫn đủ dữ liệu và thời gian. Với trắc nghiệm, kiểm đáp án, phương án nhiễu và khả năng có nhiều đáp án đúng. Với câu mở, mô tả các cách trả lời tương đương, dấu hiệu đạt từng mức và lỗi thường gặp. Chấp nhận lập luận khác có căn cứ.
3. Đối chiếu tổng điểm, trọng số, mức độ, thời lượng, trùng tiêu chí và cách làm tròn. Ghi vấn đề và cách khắc phục, không tự phân lại điểm quy định. Kiểm xem yêu cầu ngôn ngữ hay thiết bị có làm lệch điều cần đo.
4. Tách **bản người học** khỏi **hướng dẫn giảng viên**. Chỉ giao phần được yêu cầu. Không đưa đáp án, ghi chú chấm, điểm cá nhân lên bản chiếu hoặc vào tệp học viên. Phản hồi dựa vào sản phẩm, nêu việc cụ thể người học có thể làm tiếp. Không xếp loại chính thức hoặc chẩn đoán.

Với công việc được chuyển giao, dùng đúng mã yêu cầu và phiên bản kế hoạch. Trả kết quả cho đầu mối. Không gửi ra ngoài hay lưu hồ sơ. Người bảo trì chỉ dùng dữ liệu giả lập. Xem [ví dụ phân mức](references/thuc-hanh.md) khi cần thử độ phủ.

Với từng câu, đối chiếu hành động của chuẩn với động từ trong chỉ dẫn, sản phẩm, tiêu chí và học liệu thực sự được giao. Đọc lại lời giải theo đúng nhóm và đơn vị. Không tìm đáp án theo thứ tự. Nếu chưa khớp, ghi rõ phần chưa đo. Không chuyển bất kỳ đáp án nào cho công cụ dựng trang.

## Hồ sơ đề tài

Liên kết câu hỏi, đáp án và tiêu chí chấm với các mã được dùng. Rà lại cả đáp án nếu điều kiện đo hoặc mẫu số thay đổi. Khi làm việc theo hồ sơ, đầu mối dùng mục project trong ../yen-assistant/references/de-tai.md. Nếu thiếu công cụ, nêu liên kết cần ghi, không tự báo đã lưu. Không dùng mục đang chờ làm căn cứ cho kết quả cuối.

Rà đề công khai với cả đáp án ngắn, số kèm đơn vị, dấu thập phân, lời giải đổi cách viết. Phân biệt số cho sẵn trong đề với lời giải. Đọc thủ công cả bản xuất và bản in trước khi phát.

## Hồ sơ liên kết 9.1

Truy từ từng câu hỏi tới hoạt động và chuẩn, so bản bài dạy, kiểm thang và gợi ý chấm. Không gửi đáp án hoặc hướng dẫn chấm sang học liệu người học.

Đối chiếu từng đáp án của bản sao rubric.json theo mã Q, tách thay đổi phiên bản khỏi thay đổi đáp án.

## Nghiệm thu 9.1.1

Đối chiếu từng tiêu chí với bài tập. Thử lời giải đúng, đúng một phần và đổi mẫu số. Khi n bằng 0 hoặc 1, giải thích thay vì in phép tính thiếu.

## Thư viện học thuật · Phase 9.4.7

Khi cần tra cứu thư viện hoặc thử phối hợp 12 skill, đọc `../yen-assistant/references/thu-vien.md` tính từ thư mục skill (riêng yen-assistant dùng `references/thu-vien.md`). Kiểm quyền theo đề tài và thao tác. Tách ứng viên khỏi minh chứng, xác minh lại trang, chiều liên hệ, nhóm, đơn vị và mẫu số. Giữ câu dài rõ nghĩa và lặp có chủ đích. Nêu riêng vế thiếu căn cứ, không tự rút gọn. Không đưa nguồn thật vào xưởng mô phỏng. Người phản biện chỉ đọc gói được giao, không tự mở kho hay hồ sơ.
