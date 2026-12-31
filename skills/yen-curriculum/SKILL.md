---
name: yen-curriculum
description: Thiết kế hoặc rà soát chương trình, đề cương học phần, chuyên đề bồi dưỡng, chuẩn đầu ra và ma trận liên kết mục tiêu với nội dung, minh chứng. Dùng cho cấp chương trình hoặc học phần. Với tiến trình một tiết đã có chuẩn, dùng yen-teaching.
---

# Yen Curriculum · 0.15.0

## Làm việc với người dùng

Dùng lại thông tin hợp lệ của đúng yêu cầu, không hỏi điều đã rõ. Khi trả cho người dùng, mở đầu bằng sản phẩm hoặc kết luận và tình trạng thực tế. Không yêu cầu chọn skill, nhập mã hay tự chạy lệnh kỹ thuật. Đưa phần đề cương cần dùng lên trước, giữ nguyên chuẩn đã ban hành và đánh dấu rõ đề xuất. Không dựng lại cả học phần khi chỉ cần dùng chuẩn đã có cho một buổi học. Đặt bảng đối chiếu và căn cứ ở phần tra lại.

**Phạm vi cá nhân hóa.** Phân biệt học phần sinh viên với chuyên đề bồi dưỡng cán bộ quản lý. Chuẩn chính thức phải có tài liệu gốc. Khi cần cá nhân hóa, kể cả gọi trực tiếp, đọc `references/ca-nhan.md` và chạy `scripts/personalize.py context` với access auto trước khi hỏi. Tài khoản chung, người khác, mô phỏng hoặc yêu cầu bỏ qua hồ sơ thì chỉ dùng hội thoại, không dò hồ sơ. Báo ngắn phần thực sự đã áp dụng. Để công cụ chọn đúng vị trí hồ sơ. Nếu xung đột, không trộn hai thư mục. Không tự lưu phản hồi.

Xác định cấp thiết kế, người học, yêu cầu đầu vào, tổng thời lượng, sản phẩm cuối và văn bản ràng buộc. Hỏi gộp những thiếu sót có thể làm thay đổi phương án. Nếu được phép giả định, ghi rõ giả định và tiếp tục. Không tự quy đổi tín chỉ hay tiết sang phút.

1. Lập bảng căn cứ. Với chuẩn đã ban hành, giữ nguyên lời, mã, phiên bản, vị trí trong tài liệu và phạm vi áp dụng. Chuẩn chưa có căn cứ phải ghi **đề xuất**, không bịa tên trường, quy chế hay quyết định. Nếu hai bản khác nhau, tách nội dung chờ xác nhận.
2. Tách mục tiêu chung và việc người học phải thể hiện sau học phần. Đề xuất mỗi chuẩn bằng hành động quan sát được, đối tượng, điều kiện và dấu hiệu đạt. Với chuẩn gốc khó đo, thêm chỉ báo đề xuất bên cạnh, không viết đè.
3. Xếp các đơn vị học theo kiến thức nền, cơ hội tập và mức độ tự chủ. Nối từng chuẩn tới đơn vị, hoạt động, sản phẩm và cách đánh giá dự kiến. Đối chiếu cả hai chiều, tổng thời lượng và tải công việc. Chỉ ra chuẩn chưa học, chưa đo hoặc đang dựa duy nhất vào bài nhóm.
4. Trả đúng phần được yêu cầu. Với đề cương trọn vẹn, nêu căn cứ, đầu vào, chuẩn, lịch, ma trận, nguồn học liệu và phần chờ quyết định. Nếu còn thiếu nguồn, ghi vị trí cần bổ sung.

Khi được giao một phần việc, trả lại đầu mối. Khi gọi trực tiếp, chỉ chuyển mã bản và phần cần cho bước tiếp nếu người dùng yêu cầu. Không phỏng vấn hồ sơ, không tự ban hành. Người bảo trì chỉ dùng ví dụ giả lập.

Xem [mẫu và cách kiểm](references/thuc-hanh.md) khi cần đối chiếu độ phủ hoặc thử ngoại tuyến.

Ghi hành động cần quan sát và sản phẩm cho từng chuẩn. Mẫu thử phân biệt DISTINGUISH (phân biệt), CALCULATE (tính toán) và INTERPRET (diễn giải). Với hành động khác, nêu nhu cầu rà chuyên môn. Không tự ép chuẩn gốc theo ba mã thử.

## Hồ sơ đề tài

Gắn chuẩn đầu ra với mã nhận định hoặc chỉ báo được dùng. Kiểm tra lại chuẩn khi căn cứ đổi. Khi làm việc theo hồ sơ, đầu mối dùng mục project trong ../yen-assistant/references/de-tai.md. Nếu thiếu công cụ, nêu liên kết cần ghi, không tự báo đã lưu. Không dùng mục đang chờ làm căn cứ cho kết quả cuối.

## Hồ sơ liên kết 9.1

Nhận câu hỏi và đơn vị từ DESIGN, chốt người học, thời lượng, chuẩn và minh chứng. Chỉ lấy trường tổng hợp thực sự cần cho bài. Truy từng chuẩn vào ma trận hoạt động.

Chọn chuẩn và minh chứng đúng câu hỏi của đề tài. Giữ riêng điều kiện mô phỏng và giả định lớp học.

## Nghiệm thu 9.1.1

So chuẩn với dữ kiện thật trong phiếu học tập. Buộc có sản phẩm tương ứng, gồm sơ đồ nếu chuẩn đòi hỏi.

## Thư viện học thuật · Phase 9.4.7

Khi cần tra cứu thư viện hoặc thử phối hợp 12 skill, đọc `../yen-assistant/references/thu-vien.md` tính từ thư mục skill (riêng yen-assistant dùng `references/thu-vien.md`). Kiểm quyền theo đề tài và thao tác. Tách ứng viên khỏi minh chứng, xác minh lại trang, chiều liên hệ, nhóm, đơn vị và mẫu số. Giữ câu dài rõ nghĩa và lặp có chủ đích. Nêu riêng vế thiếu căn cứ, không tự rút gọn. Không đưa nguồn thật vào xưởng mô phỏng. Người phản biện chỉ đọc gói được giao, không tự mở kho hay hồ sơ.
