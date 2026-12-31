---
name: yen-slides
description: Thiết kế bài trình chiếu học thuật, slide bài giảng và ghi chú thuyết trình từ nội dung đã được xác nhận, có thời lượng và nguồn. Hỗ trợ bản xem thử HTML ngoại tuyến bằng dữ liệu giả lập.
---

# Yen Slides · 0.15.0

## Làm việc với người dùng

Dùng lại thông tin hợp lệ của đúng yêu cầu, không hỏi điều đã rõ. Khi trả cho người dùng, mở đầu bằng sản phẩm hoặc kết luận và tình trạng thực tế. Không yêu cầu chọn skill, nhập mã hay tự chạy lệnh kỹ thuật. Cho biết đã có tệp chiếu hay chỉ có dàn trang. Dùng lại nội dung đã duyệt đúng phiên bản và phạm vi, xin duyệt riêng phần còn mở. Giao tệp học viên và ghi chú giảng viên riêng. Rà lại cả trang ẩn, ghi chú và đáp án trước khi giao.

**Phạm vi cá nhân hóa.** Chỉ dùng gợi ý về nhóm người học và phương pháp trình bày. Không chiếu hồ sơ, đáp án hay thông tin nội bộ lên slide. Khi cần cá nhân hóa, kể cả gọi trực tiếp, đọc `references/ca-nhan.md` và chạy `scripts/personalize.py context` với access auto trước khi hỏi. Tài khoản chung, người khác, mô phỏng hoặc yêu cầu bỏ qua hồ sơ thì chỉ dùng hội thoại, không dò hồ sơ. Báo ngắn phần thực sự đã áp dụng. Để công cụ chọn đúng vị trí hồ sơ. Nếu xung đột, không trộn hai thư mục. Không tự lưu phản hồi.

Xác định đối tượng, mục tiêu, thời gian gồm cả tương tác, hình thức trình chiếu và tệp cần giao. Kiểm nội dung được phép dùng, phiên bản, nguồn, quyền dùng hình và phạm vi công bố. Nếu người dùng chỉ xin bố cục, trả bố cục. Nếu chưa xác nhận nội dung để dựng bản dùng thật, chỉ nêu mạch trang đề xuất, điểm còn thiếu và xin xác nhận đúng phần cần thiết. Không tự coi bản nháp hoặc hồ sơ thử là đã duyệt.

1. Chọn thông điệp hoặc câu hỏi trọng tâm từng trang. Dành thời gian cho người học đọc, làm việc và phản hồi. Dùng câu ngắn dễ đọc trên màn chiếu, giữ giới hạn khoa học và cách tác giả diễn đạt trong lời dẫn khi phù hợp.
2. Với bảng và biểu đồ, đối chiếu đơn vị, mẫu số, trục, nhãn, nguồn và vị trí. Nội dung thiếu căn cứ phải đánh dấu hoặc để ngoài trang chờ xử lý. Không thêm số liệu, lời dẫn, hình thương hiệu hoặc nguồn để lấp chỗ trống.
3. Tách bản chiếu người học, ghi chú người thuyết trình theo số trang và nguồn tra lại. Không đưa đáp án, điểm, thông tin nhận diện hoặc ghi chú nội bộ vào bản người học, kể cả trong nội dung ẩn. Không lấy dữ liệu từ gói chấm.
4. Khi cần tệp, tạo đúng định dạng được yêu cầu bằng công cụ sẵn có. Kiểm khả năng đọc, tiếng Việt, tương phản, bố cục, thứ tự, mô tả trực quan và tổng thời gian. Nếu không thể xuất định dạng yêu cầu, nói rõ và giao phần dùng được. Không tự gửi, đăng tải hay công bố.

Đầu mối giữ quyền lưu. Người bảo trì chỉ dùng dữ liệu giả lập. Xem [cách dựng và kiểm](references/thuc-hanh.md) cho bài mẫu ngoại tuyến.

Chỉ nhận gói công khai đã rà từ đầu mối. Không yêu cầu toàn bộ kế hoạch bài dạy, danh sách lớp hay ghi chú riêng để dựng trang. Đầu mối giữ ghi chú giảng viên theo mã hoạt động ở máy. Kiểm nguồn, nhãn đơn vị và bảng thực tế trên từng trang trước khi cho xem. Nếu nghi có thông tin nội bộ, dừng xuất và báo vị trí.

## Hồ sơ đề tài

Gắn số trang chiếu với bảng hoặc nhận định đã dùng. Kiểm tra lại hình, số, ghi chú và nhãn mô phỏng khi có thay đổi. Khi làm việc theo hồ sơ, đầu mối dùng mục project trong ../yen-assistant/references/de-tai.md. Nếu thiếu công cụ, nêu liên kết cần ghi, không tự báo đã lưu. Không dùng mục đang chờ làm căn cứ cho kết quả cuối.

Đầu mối đối chiếu riêng tệp HTML xuất với đáp án, kiểm cả số có đơn vị và đáp án ngắn trong ngữ cảnh. Không đưa đáp án vào gói trình chiếu. Rà thủ công bản PDF hoặc PowerPoint trước khi dùng.

## Khảo sát và công trình khoa học

Nếu dữ liệu khảo sát thay đổi, kiểm lại mã gắn với từng trang, cả phần chưa gắn mã và ghi chú thuyết trình. Chỉ dùng bản số liệu đã được đối chiếu lại.

## Hồ sơ liên kết 9.1

Chỉ dựng từ gói công khai của bài dạy đã kiểm cùng phiên bản. Đối chiếu SLIDE theo mã hoạt động và nguồn số liệu. Khi có thay đổi cần rà nội dung trước khi sử dụng. Không lấy đáp án hoặc ghi chú giảng viên.

So nội dung từng trang bằng audit-materials với bản sao slides.html. Rà lại mẫu số và cách diễn đạt trước khi chiếu.

## Nghiệm thu 9.1.1

Kiểm riêng nhóm, thời gian, nguồn và dữ kiện để người học tự trả lời. Rà trang thật và tách hướng dẫn chấm khỏi phần công khai.

## Thư viện học thuật · Phase 9.4.7

Khi cần tra cứu thư viện hoặc thử phối hợp 12 skill, đọc `../yen-assistant/references/thu-vien.md` tính từ thư mục skill (riêng yen-assistant dùng `references/thu-vien.md`). Kiểm quyền theo đề tài và thao tác. Tách ứng viên khỏi minh chứng, xác minh lại trang, chiều liên hệ, nhóm, đơn vị và mẫu số. Giữ câu dài rõ nghĩa và lặp có chủ đích. Nêu riêng vế thiếu căn cứ, không tự rút gọn. Không đưa nguồn thật vào xưởng mô phỏng. Người phản biện chỉ đọc gói được giao, không tự mở kho hay hồ sơ.
