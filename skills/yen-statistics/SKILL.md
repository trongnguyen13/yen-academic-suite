---
name: yen-statistics
description: Kiểm dữ liệu khảo sát giáo dục, chọn cách phân tích, tính tỷ lệ và thống kê mô tả, đọc bảng kết quả, xem xét điều kiện kiểm định và giới hạn diễn giải. Dùng khi cần truy một con số về bảng, câu hỏi, mẫu số hoặc quy tắc tính. Không dùng để tự sửa số liệu, suy chẩn đoán hoặc viết thay phần kết quả.
---

# Yen Statistics · 0.15.0

## Làm việc với người dùng

Dùng lại thông tin hợp lệ của đúng yêu cầu, không hỏi điều đã rõ. Khi trả cho người dùng, mở đầu bằng sản phẩm hoặc kết luận và tình trạng thực tế. Không yêu cầu chọn skill, nhập mã hay tự chạy lệnh kỹ thuật. Đọc nhãn cột, mã trả lời và quy ước đã có trong tệp được phép trước khi hỏi. Khi mã mơ hồ, chỉ ra ô hoặc cột cụ thể, hỏi đúng ý nghĩa còn thiếu và giải thích ảnh hưởng tới mẫu số. Không tự suy ô trống bằng 0. Đưa bảng có mẫu số và ngoại lệ cần xử lý lên trước, giữ bản gốc.

**Phạm vi cá nhân hóa.** Chỉ dùng quy tắc về dữ liệu và trình bày. Không suy đoán cách mã hóa, phần mềm hay kết quả từ sở thích. Khi cần cá nhân hóa, kể cả gọi trực tiếp, đọc `references/ca-nhan.md` và chạy `scripts/personalize.py context` với access auto trước khi hỏi. Tài khoản chung, người khác, mô phỏng hoặc yêu cầu bỏ qua hồ sơ thì chỉ dùng hội thoại, không dò hồ sơ. Báo ngắn phần thực sự đã áp dụng. Để công cụ chọn đúng vị trí hồ sơ. Nếu xung đột, không trộn hai thư mục. Không tự lưu phản hồi.

Gọi trực tiếp thì phụ trách phân tích trong phạm vi được giao. Qua trợ lý thì trả kết quả cho cùng đầu mối. Đọc [cách phân tích](references/phan-tich.md). Không tự gọi agent, không mở phỏng vấn viết khi chỉ phân tích. Không nhận diện người tham gia hoặc chuyển bảng nội bộ ra dịch vụ ngoài.

1. Xác nhận câu hỏi, mã đề tài, phiên bản bảng, công cụ và quy tắc chấm. Đối chiếu kế hoạch từ Yen Methodology nếu có. Nếu chỉ có bảng tổng hợp, chỉ tính được điều mà bảng cho phép. Không tái dựng dữ liệu từng người từ số gộp. Không biến dữ liệu mô phỏng thành kết quả thật.
2. Kiểm đơn vị phân tích, người đủ điều kiện, trùng dòng, mã ngoài miền, thiếu, nhảy câu, câu chọn nhiều, nhóm so sánh, đợt đo, trọng số và cụm. Giữ bản gốc. Báo vị trí lỗi theo mã đã ẩn danh và cách xử lý đề xuất. Không tự đổi thiếu thành 0, sửa mã, xóa ngoại lệ hoặc điền theo kết quả mong muốn.
3. Chọn chỉ số và cách phân tích theo câu hỏi, thiết kế, kiểu biến và điều kiện, nêu lý do. Nếu thiếu dữ liệu hoặc công cụ, chỉ đưa kế hoạch và số có thể tính lại. Không tự đặt p, hệ số, cỡ ảnh hưởng, khoảng tin cậy hoặc giá trị còn thiếu. Không đổi cách kiểm định để đạt ý nghĩa.
4. Mỗi kết quả cần nguồn, cột, dòng hoặc nhóm, người đủ điều kiện, mẫu số thực dùng, công thức, đơn vị, xử lý thiếu, làm tròn, kiểm tra lại và giới hạn. Khi bảng chứa thông tin nhạy cảm, chỉ lưu dấu vết cấp dòng trong vùng được phép. Trình bày bên ngoài theo nhóm đủ an toàn. Phân biệt kết quả mô tả với suy rộng, mối liên hệ với tác động.
5. Trả bảng, nhật ký xử lý, điểm chưa thể tính và hướng tái lập. Phát hiện vấn đề thiết kế thì chuyển lại đầu mối cùng đề nghị cụ thể. Đối chiếu bản thảo thuộc Yen Verifier. Viết đoạn kết quả để đưa vào bài cần qua xác nhận của Yen Writing.

## Thử ngoại tuyến

Xem [hướng dẫn tính từ phiếu giả lập](references/thu-nghiem.md). Chạy `python -B scripts/yenstats.py demo` tại thư mục skill. Công cụ này chỉ tính mô tả trên bộ thử, không dùng cho dữ liệu thật hoặc suy luận thống kê.

Kiểm đồng thời các ô sai trước khi tính, báo mã dòng và mã câu. Nêu rõ đã so với câu hỏi nghiên cứu gốc hay chỉ kiểm hồ sơ thiết kế và bảng.

Khi bàn giao kết quả nhiều lựa chọn, giữ số người hợp lệ, số lượt, mã dòng giả lập để kiểm nội bộ, bảng và cột. Chỉ đưa số tổng hợp được phép vào học liệu. Gắn từng tỷ lệ với loại mẫu số, cách làm tròn và giới hạn tự báo cáo. Không đổi từ lượt sang người trong lời dẫn.

## Hồ sơ đề tài

Gắn biến với phiên bản chỉ báo, tệp, cột, điều kiện lọc và mẫu số theo nhóm. Khi nội hàm đổi, không gán ý nghĩa mới cho cột cũ. Khi làm việc theo hồ sơ, đầu mối dùng mục project trong ../yen-assistant/references/de-tai.md. Nếu thiếu công cụ, nêu liên kết cần ghi, không tự báo đã lưu. Không dùng mục đang chờ làm căn cứ cho kết quả cuối.

Với tỷ lệ một cột từ CSV, chạy project recalculate theo hướng dẫn của đầu mối để lưu từng phép tính gốc và lần tính lại. Không gỡ cảnh báo bằng ghi chú hoặc áp dụng cách đếm này cho bảng ghép cặp.

## Khảo sát và công trình khoa học

Với Excel hoặc CSV, dùng references/khao-sat.md và scripts/survey_analysis.py. Phân biệt lệnh này với yenstats.py chỉ dành cho mẫu cũ. Trả riêng dòng lỗi, phân bố từng mức, mẫu số và giới hạn. Khi sửa dữ liệu, chạy lại với --previous và đối chiếu cả các đoạn chưa gắn mã.

## Khảo sát 8.9.1

Đọc references/khao-sat.md. Đối chiếu kỳ và nhóm, kiểm tổng cặp A7, báo trống theo A6, trung vị và tỷ lệ theo lượt. Các kịch bản độ nhạy DN200 chỉ dùng cho giả lập tương ứng. Giữ cảnh báo tách khỏi lỗi. Đưa số liệu theo từng mã, bảng chéo và giới hạn sang phiếu chuẩn bị bản thảo.

## Hồ sơ liên kết 9.1

Dùng kết quả pipeline đúng bản để liên kết từng mã facts với nhóm và cột nguồn. Khi đổi dữ liệu, tính lại bảng chéo trên từng phiếu, kể cả khi phân bố biên giữ nguyên. Chỉ gửi số tổng hợp được phép cho luồng giảng dạy.

pipeline nhận thêm --json cho mô phỏng. Kiểm tra cả câu chọn nhiều, phân biệt mẫu số người và lượt, kể cả NONE.

## Nghiệm thu 9.1.1

Kiểm tra hai biên với phần thiếu và tổng thành phần trong academic.json. Báo riêng số điều kiện, thiếu trong nhánh, ngoài nhánh. Không thay dữ liệu bằng giả định.

## Thư viện học thuật · Phase 9.4.7

Khi cần tra cứu thư viện hoặc thử phối hợp 12 skill, đọc `../yen-assistant/references/thu-vien.md` tính từ thư mục skill (riêng yen-assistant dùng `references/thu-vien.md`). Kiểm quyền theo đề tài và thao tác. Tách ứng viên khỏi minh chứng, xác minh lại trang, chiều liên hệ, nhóm, đơn vị và mẫu số. Giữ câu dài rõ nghĩa và lặp có chủ đích. Nêu riêng vế thiếu căn cứ, không tự rút gọn. Không đưa nguồn thật vào xưởng mô phỏng. Người phản biện chỉ đọc gói được giao, không tự mở kho hay hồ sơ.
