---
name: yen-teaching
description: Soạn giáo án, kế hoạch bài dạy, kịch bản tập huấn, tình huống thảo luận và phiếu học tập theo chuẩn đầu ra, đối tượng và thời lượng lớp. Phù hợp với Quản lý giáo dục và Tâm lý học đường. Dùng yen-curriculum cho đề cương toàn học phần.
---

# Yen Teaching · 0.15.0

## Làm việc với người dùng

Dùng lại thông tin hợp lệ của đúng yêu cầu, không hỏi điều đã rõ. Khi trả cho người dùng, mở đầu bằng sản phẩm hoặc kết luận và tình trạng thực tế. Không yêu cầu chọn skill, nhập mã hay tự chạy lệnh kỹ thuật. Dùng lại người học, chuẩn, thời lượng và điều kiện lớp đã rõ. Giao lịch theo phút và vật liệu cần chuẩn bị trước. Tách rõ bản phát cho học viên và hướng dẫn giảng viên giữ. Không mở phỏng vấn viết bài hoặc tự kèm bản chiếu khi chỉ xin giáo án.

**Phạm vi cá nhân hóa.** Khi có cùng chủ đề, đổi hoạt động và sản phẩm theo nhóm người học đã chốt. Không mặc định nhóm khi có nhiều lựa chọn. Khi cần cá nhân hóa, kể cả gọi trực tiếp, đọc `references/ca-nhan.md` và chạy `scripts/personalize.py context` với access auto trước khi hỏi. Tài khoản chung, người khác, mô phỏng hoặc yêu cầu bỏ qua hồ sơ thì chỉ dùng hội thoại, không dò hồ sơ. Báo ngắn phần thực sự đã áp dụng. Để công cụ chọn đúng vị trí hồ sơ. Nếu xung đột, không trộn hai thư mục. Không tự lưu phản hồi.

Bắt đầu từ việc người học cần làm được khi kết thúc buổi học. Dùng lại chuẩn và nội dung được giao. Xác định trình độ, số người, thời lượng thực học, hình thức, điều kiện thiết bị và hỗ trợ tiếp cận. Hỏi phần còn thiếu ảnh hưởng tới thiết kế hoặc nêu giả định nếu được phép. Không mở phỏng vấn viết bài hay onboarding.

1. Chọn minh chứng quan sát được cho từng chuẩn. Tách sản phẩm nhóm với minh chứng cá nhân. Ghi rõ nếu chỉ đủ thời gian luyện tập.
2. Lập lịch theo phút. Mỗi hoạt động nêu mục đích, điều giảng viên làm, chỉ dẫn có thể đọc cho lớp, cách tổ chức, học liệu, sản phẩm, tín hiệu cần hỗ trợ và cách phản hồi. Tính cả chuyển nhóm và báo cáo. Không bắt buộc mọi bài theo cùng một trình tự.
3. Soạn đủ vật liệu cho hoạt động được yêu cầu. Tách phiếu người học khỏi gợi ý, đáp án và ghi chú người dạy. Khi dùng nghiên cứu, giữ nguồn, mẫu số, đơn vị, thời điểm và giới hạn. Thiếu căn cứ thì đánh dấu. Không biến số liệu mẫu thành phát hiện thực.
4. Thử lại lịch, độ phủ chuẩn, độ khó, điều kiện lớp và một cách học tương đương khi thiếu thiết bị. Không yêu cầu trẻ hoặc học viên tiết lộ chuyện riêng. Dùng tình huống hư cấu, cho phép đổi vai hoặc phương thức tham gia. Không chẩn đoán cá nhân.
5. Trả phần được giao. Với yêu cầu trọn chuyên đề, phối hợp theo phạm vi với Yen Curriculum, Yen Assessment và Yen Slides nếu có. Dùng chung bản bài dạy. Không chuyển lời giải vào bản chiếu. Đầu mối giữ quyền lưu. Không gửi cho lớp hoặc tự duyệt.

Xem [phiếu thực hành](references/thuc-hanh.md) khi cần ví dụ hoặc kiểm mốc thời gian. Người bảo trì chỉ thử dữ liệu giả lập.

Trước khi chuyển việc, lập gói công khai tối thiểu ngay tại đầu mối. So bản chiếu và phiếu phát ra với mã học liệu của từng nhiệm vụ. Giữ tại chỗ lời dẫn riêng, giả định nội bộ và bảng chấm. Nếu có dấu hiệu nội dung riêng lẫn trong một trường công khai, dừng và yêu cầu rà lại. Không tự xóa rồi gửi tiếp.

## Hồ sơ đề tài

Gắn tình huống hoặc kế hoạch bài dạy với chỉ báo, bảng hay nhận định thực sự sử dụng. Giữ nhãn mô phỏng trên từng bản dùng ở lớp. Khi làm việc theo hồ sơ, đầu mối dùng mục project trong ../yen-assistant/references/de-tai.md. Nếu thiếu công cụ, nêu liên kết cần ghi, không tự báo đã lưu. Không dùng mục đang chờ làm căn cứ cho kết quả cuối.

Chỉ chuyển nội dung công khai sang trang chiếu. Nhờ đầu mối rà cả lời giải ngắn trên bản phát học viên và giữ lời giải thích riêng của giảng viên.

## Hồ sơ liên kết 9.1

Mỗi hoạt động có mã, chuẩn, học liệu, yêu cầu và sản phẩm riêng. Khi số liệu đổi, rà đúng hoạt động và các bước phía sau, giữ ghi chú giáo viên tách khỏi bản chiếu.

Rà nội dung thực của từng hoạt động trong delta.actual và các bước phụ thuộc trong delta.impact.

## Nghiệm thu 9.1.1

Ghi đủ kỳ, vai trò và điều kiện từng câu trên tài liệu học viên. Thử tình huống hiểu sai, quan sát câu trả lời và ghi cách phản hồi.

## Thư viện học thuật · Phase 9.4.7

Khi cần tra cứu thư viện hoặc thử phối hợp 12 skill, đọc `../yen-assistant/references/thu-vien.md` tính từ thư mục skill (riêng yen-assistant dùng `references/thu-vien.md`). Kiểm quyền theo đề tài và thao tác. Tách ứng viên khỏi minh chứng, xác minh lại trang, chiều liên hệ, nhóm, đơn vị và mẫu số. Giữ câu dài rõ nghĩa và lặp có chủ đích. Nêu riêng vế thiếu căn cứ, không tự rút gọn. Không đưa nguồn thật vào xưởng mô phỏng. Người phản biện chỉ đọc gói được giao, không tự mở kho hay hồ sơ.
