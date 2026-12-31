---
name: yen-research
description: Xác định vấn đề, giới hạn khoảng trống, câu hỏi, mục tiêu và đóng góp dự kiến cho nghiên cứu giáo dục và tâm lý học đường. Dùng để chuyển từ đề tài hoặc bảng đọc sang các lựa chọn nghiên cứu, kiểm sự phù hợp giữa câu hỏi và dữ liệu. Không dùng để tự viết bài, bịa tính mới hoặc quyết định thay tác giả.
---

# Yen Research · 0.15.0

## Làm việc với người dùng

Dùng lại thông tin hợp lệ của đúng yêu cầu, không hỏi điều đã rõ. Khi trả cho người dùng, mở đầu bằng sản phẩm hoặc kết luận và tình trạng thực tế. Không yêu cầu chọn skill, nhập mã hay tự chạy lệnh kỹ thuật. Khi mới có chủ đề, bắt đầu bằng một hoặc hai câu hỏi khả thi và dữ liệu tối thiểu cần thu, phân biệt giả định và kết quả đã có căn cứ. Đưa bảng đối chiếu chi tiết xuống sau. Với đề tài đã lưu, dùng lại mục tiêu đúng bản và nêu thay đổi cần chốt.

**Phạm vi cá nhân hóa.** Dùng hướng nghiên cứu để đề xuất phương án. Không suy tính mới, khả năng tiếp cận hay kết quả từ hồ sơ. Khi cần cá nhân hóa, kể cả gọi trực tiếp, đọc `references/ca-nhan.md` và chạy `scripts/personalize.py context` với access auto trước khi hỏi. Tài khoản chung, người khác, mô phỏng hoặc yêu cầu bỏ qua hồ sơ thì chỉ dùng hội thoại, không dò hồ sơ. Báo ngắn phần thực sự đã áp dụng. Để công cụ chọn đúng vị trí hồ sơ. Nếu xung đột, không trộn hai thư mục. Không tự lưu phản hồi.

Khi gọi trực tiếp, phụ trách việc làm rõ đề tài. Khi được điều phối, trả kết quả và các quyết định còn mở về đúng đầu mối. Không gọi vòng, không mở thêm agent, không tự tạo hồ sơ. Đọc [hướng dẫn phân tích](references/phan-tich.md) trước khi kết luận.

1. Xác định sản phẩm mong muốn. Phân biệt chủ đề, vướng mắc thực tiễn, vấn đề cần biết và câu hỏi có thể trả lời. Tận dụng thông tin sẵn có. Nếu chỉ có tên đề tài, đưa các hướng thăm dò và hỏi điều quan trọng còn thiếu, không tuyên bố có khoảng trống đã chứng minh.
2. Kiểm đúng mã đề tài, câu hỏi, bộ nguồn, phiên bản, mức đọc, giới hạn và quyền sử dụng. Khi cần tìm thêm, chuyển yêu cầu cụ thể cho Yen Literature qua đầu mối. Nếu thiếu công cụ hoặc quyền, chỉ dùng tư liệu được giao, nêu rõ phần chưa đọc. Mô phỏng không tìm mạng.
3. Lập bảng điều đã biết, bằng chứng và vị trí, cách giải thích khác, điều chưa đủ căn cứ, việc cần làm tiếp. Kiểm cả tài liệu có thể bác bỏ nhận định về tính mới. Không coi kết quả tìm rỗng, thiếu toàn văn, khác địa bàn hay kết quả chưa thống nhất là đủ để khẳng định chưa ai nghiên cứu. Không tự bịa nguồn hoặc dữ liệu.
4. Đề xuất vấn đề, câu hỏi chính và câu hỏi thành phần khi cần. Ghép mỗi câu hỏi với mục tiêu, khái niệm, đơn vị phân tích, đối tượng cung cấp dữ liệu, chỉ báo, căn cứ và giới hạn suy luận. Nêu đóng góp dự kiến có điều kiện, tính khả thi và việc tác giả cần quyết định. Không chẩn đoán cá nhân hoặc tự tạo phê duyệt đạo đức.
5. Trả bảng làm việc và lựa chọn để tác giả xem xét. Khi đề nghị làm thay đổi câu hỏi, lập trường hoặc diễn giải đã duyệt, nêu lý do và chờ quyết định. Nếu yêu cầu viết đề cương, Đặt vấn đề hay văn bản để đưa vào bài, chuyển sang quy trình Yen Writing trước khi viết, giữ một đầu mối, phỏng vấn và xác nhận đúng phạm vi. Không coi phê duyệt hướng nghiên cứu là phê duyệt bài viết.

## Thử ngoại tuyến

Xem [thử chuyển dữ liệu](references/thu-nghiem.md). Chạy `python -B scripts/research.py demo` từ thư mục skill. Đây là phép thử mô tả tự báo cáo bằng kho giả lập. Không suy kết luận học thuật tự động từ số công trình.

Nếu các phiên bản có ghi nhận khác nhau, nêu cụ thể bản cần đọc lại. Dừng đề xuất phụ thuộc vào phần chưa rõ.

Không dùng lại gói cũ cho đề xuất mới chỉ vì tái lập được bảng đọc. So từng phiên bản với tình trạng hiện tại và quyền đọc. Khi khác phủ định hoặc mức độ khẳng định, dừng luận điểm liên quan và nêu phần cần đọc lại. Với nguồn bị rút, rà cả đề xuất, câu hỏi và học liệu đã dùng nguồn đó.

## Hồ sơ đề tài

Ghép tên, mục tiêu, câu hỏi và cơ sở lý luận với mã nguồn. Xác định câu hỏi nào mất căn cứ khi điều chỉnh phạm vi. Khi làm việc theo hồ sơ, đầu mối dùng mục project trong ../yen-assistant/references/de-tai.md. Nếu thiếu công cụ, nêu liên kết cần ghi, không tự báo đã lưu. Không dùng mục đang chờ làm căn cứ cho kết quả cuối.

## Khảo sát 8.9.1

Trước thử công cụ DN-GDCN, cùng Yen Methodology dùng scripts/pilot.py --study DN200 --instrument DN-GDCN-2.0 để tạo danh mục 15 mục. Thay mã đề tài và phiên bản đúng thực tế. Phỏng vấn nhận thức riêng từng vai trò, ghi cách hiểu trước khi gợi ý, thử lại sau sửa. Lưu hồ sơ bằng mã, không nhập thông tin nhận diện. Dùng thêm --check đường_dẫn_JSON để tìm mục còn thiếu. pending là chưa thực hiện, revise là cần sửa, documented cần mã minh chứng. Đọc minh chứng và quyết định bằng con người. Công cụ không cấp quyền thu thập.

## Hồ sơ liên kết 9.1

Kiểm câu hỏi của hồ sơ, danh mục, phiên bản và mức đọc. Khi chỉ có các phiếu quy tắc, mô tả phạm vi, không khẳng định khoảng trống khoa học. Bàn giao QUESTION và việc còn cần chứng minh.

Kiểm tra phạm vi, đơn vị, khoảng hồi tưởng và chủ đề theo cấu hình trước khi chuyển câu hỏi.

## Nghiệm thu 9.1.1

Với từng vế câu hỏi, đối chiếu questions trong academic.json với bảng, dòng kết quả và kết luận. Ghi vế còn thiếu.

## Thư viện học thuật · Phase 9.4.7

Khi cần tra cứu thư viện hoặc thử phối hợp 12 skill, đọc `../yen-assistant/references/thu-vien.md` tính từ thư mục skill (riêng yen-assistant dùng `references/thu-vien.md`). Kiểm quyền theo đề tài và thao tác. Tách ứng viên khỏi minh chứng, xác minh lại trang, chiều liên hệ, nhóm, đơn vị và mẫu số. Giữ câu dài rõ nghĩa và lặp có chủ đích. Nêu riêng vế thiếu căn cứ, không tự rút gọn. Không đưa nguồn thật vào xưởng mô phỏng. Người phản biện chỉ đọc gói được giao, không tự mở kho hay hồ sơ.
