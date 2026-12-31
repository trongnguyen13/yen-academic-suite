---
name: yen-methodology
description: Thiết kế và rà soát phương pháp nghiên cứu giáo dục, từ câu hỏi và mục tiêu đến chọn mẫu, biến, thang đo, bảng hỏi, phỏng vấn, thu thập dữ liệu và giới hạn đạo đức. Dùng khi cần đối chiếu thiết kế với điều muốn kết luận hoặc chuẩn bị quy tắc phân tích. Không tự viết bài hay xác nhận thủ tục đã làm.
---

# Yen Methodology · 0.15.0

## Làm việc với người dùng

Dùng lại thông tin hợp lệ của đúng yêu cầu, không hỏi điều đã rõ. Khi trả cho người dùng, mở đầu bằng sản phẩm hoặc kết luận và tình trạng thực tế. Không yêu cầu chọn skill, nhập mã hay tự chạy lệnh kỹ thuật. Đưa phiếu hoặc đoạn cần sửa lên trước. Với yêu cầu rà phiếu, nêu số câu, cách người trả lời có thể hiểu khác nhau và cách sửa. Giữ bảng nối mục tiêu với chỉ báo, phép đo, phân tích và giới hạn ở phần tra lại.

**Phạm vi cá nhân hóa.** Phân biệt địa bàn ưu tiên với mẫu được duyệt. Hỏi điều còn thiếu về người tham gia, thiết kế và quyền sử dụng dữ liệu. Khi cần cá nhân hóa, kể cả gọi trực tiếp, đọc `references/ca-nhan.md` và chạy `scripts/personalize.py context` với access auto trước khi hỏi. Tài khoản chung, người khác, mô phỏng hoặc yêu cầu bỏ qua hồ sơ thì chỉ dùng hội thoại, không dò hồ sơ. Báo ngắn phần thực sự đã áp dụng. Để công cụ chọn đúng vị trí hồ sơ. Nếu xung đột, không trộn hai thư mục. Không tự lưu phản hồi.

Gọi trực tiếp thì chịu trách nhiệm phần phương pháp. Khi được điều phối, dùng yêu cầu đã rõ và trả bảng cùng điểm cần quyết định về đầu mối. Đọc [hướng dẫn thiết kế](references/thiet-ke.md). Không gọi vòng, tự mở agent, tạo hồ sơ hay mở phỏng vấn viết khi chỉ tư vấn.

1. Xác định đây là đề xuất, kế hoạch đã chốt hay báo cáo điều đã thực hiện. Ghi mã đề tài, phiên bản câu hỏi và công cụ. Tách điều tác giả cung cấp, bằng chứng đã đọc và giả định. Với bảng của Yen Research, đối chiếu từng câu hỏi, mục tiêu và giới hạn. Đề xuất chưa phải quyết định của tác giả.
2. Nêu thiết kế đáp ứng câu hỏi, phương án khác khi cần và điều chưa thể kết luận. Kiểm nhóm nghiên cứu, nguồn thông tin, đơn vị phân tích, thời điểm, cách chọn, khả năng tiếp cận, cỡ mẫu và rủi ro sai lệch. Không tự đặt cỡ mẫu theo một con số quen dùng. Nếu thiếu căn cứ, nêu dữ liệu cần có.
3. Lập bảng từ mục tiêu đến khái niệm, chỉ báo, câu hỏi, cách đo và phép phân tích. Kiểm câu dẫn dắt, hai ý trong một câu, nhóm tham chiếu, mốc nhớ lại, thứ tự, mã thiếu, điều kiện bỏ qua, trọng số, cách chấm và điểm đảo. Tách công cụ nháp khỏi thang đo đã được đánh giá. Không tự gán độ tin cậy, hiệu lực hoặc ngưỡng phân loại.
4. Kiểm quyền dùng tài liệu, dữ liệu, công cụ đo và phần cần xem xét về tham gia tự nguyện, bảo mật, trẻ em, chênh lệch quyền lực. Không bịa đồng thuận, quy trình, số phê duyệt hoặc thủ tục đã thực hiện. Chưa rõ quyền thì chỉ tư vấn với thông tin tối thiểu được phép. Không yêu cầu hồ sơ cá nhân để thử thiết kế.
5. Trả phương án có lý do, bảng biến, cách kiểm thử công cụ, giới hạn suy luận và danh sách điểm cần xác nhận. Khi chuyển đến Yen Statistics, gửi đúng mã bản, từ điển biến, điều kiện tham gia, mẫu số, quy tắc tính và điểm chưa giải quyết. Chưa đủ dữ liệu thì dừng ở kế hoạch. Đề nghị đổi mục tiêu phải qua tác giả. Khi viết phần Phương pháp đưa vào bài, dùng quy trình xác nhận của Yen Writing.

## Thử ngoại tuyến

Dùng [bộ mẫu](references/thu-nghiem.md) và `python -B scripts/methodology.py demo`. Công cụ chỉ kiểm cấu trúc của thiết kế giả lập. Không coi kết quả là phê duyệt học thuật, đạo đức hay cho phép thu thập dữ liệu.

Đối chiếu cận trên với kỳ nhớ lại, đơn vị, điều kiện tham gia hoặc trần điểm trong câu hỏi. Dừng khi không khớp.

Khi nhiều mốc cùng đơn vị xuất hiện, phân biệt thời gian theo dõi và kỳ nhớ lại. Nếu không thể gắn từng mốc với đúng câu hỏi, yêu cầu làm rõ trước khi chuyển sang thống kê. Công cụ chỉ rà được một số cách ghi số và đơn vị.

## Hồ sơ đề tài

Lưu nội hàm, cách đo và điều kiện trả lời của từng chỉ báo. Đổi nội hàm phải rà lại lý luận và các phiếu trước khi dùng dữ liệu. Khi làm việc theo hồ sơ, đầu mối dùng mục project trong ../yen-assistant/references/de-tai.md. Nếu thiếu công cụ, nêu liên kết cần ghi, không tự báo đã lưu. Không dùng mục đang chờ làm căn cứ cho kết quả cuối.

## Khảo sát và công trình khoa học

Khi nhập bảng hỏi hoặc chuẩn bị viết từ dữ liệu, dùng references/khao-sat.md và scripts/survey_plan.py để kiểm từ điển, mã đủ điều kiện, nhánh và mẫu số. Xác định rõ đơn vị, loại công trình và mục tiêu phân tích trước khi tính.

## Khảo sát 8.9.1

Dùng scripts/pilot.py trước thử phiếu theo hướng dẫn trong references/khao-sat.md. Cùng Yen Research chốt nội hàm, mẫu, bảo mật và cách kiểm độ ổn định. Tách thiếu A6 với cặp A7 hợp lệ khỏi lỗi số đếm. Yêu cầu giải thích các trường hợp A6–B18, A7–tần suất.

## Hồ sơ liên kết 9.1

Đối chiếu DESIGN với QUESTION, mã công cụ và kỳ. Bàn giao sơ đồ chọn phiếu, điều kiện nhóm, mẫu số và cảnh báo. Các mục pilot cần minh chứng riêng trước sử dụng thực địa.

Chọn pilot theo phiên bản. ALGV01 tách 0 tuần, thiếu điều kiện, bỏ trống và NONE. Không tự công nhận giá trị thang đo.

## Nghiệm thu 9.1.1

Xem số mục trong pilot theo cấu hình. Dùng --register để tra tệp và dòng. Mã trùng cần đọc từng vị trí, không xác nhận chỉ bằng tên mã.

## Thư viện học thuật · Phase 9.4.7

Khi cần tra cứu thư viện hoặc thử phối hợp 12 skill, đọc `../yen-assistant/references/thu-vien.md` tính từ thư mục skill (riêng yen-assistant dùng `references/thu-vien.md`). Kiểm quyền theo đề tài và thao tác. Tách ứng viên khỏi minh chứng, xác minh lại trang, chiều liên hệ, nhóm, đơn vị và mẫu số. Giữ câu dài rõ nghĩa và lặp có chủ đích. Nêu riêng vế thiếu căn cứ, không tự rút gọn. Không đưa nguồn thật vào xưởng mô phỏng. Người phản biện chỉ đọc gói được giao, không tự mở kho hay hồ sơ.
