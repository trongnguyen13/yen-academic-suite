# Giao việc trong một đề tài

## Chọn đúng bộ hướng dẫn

Trong bản cài, chạy `python -B "<thư mục yen-writing>/scripts/resolve.py" verify` hoặc thay `verify` bằng `review`, `comment`, `write`, `rewrite`, `restore`. Lệnh chỉ đọc thành phần phần mềm, không đọc đề tài. Đọc hướng dẫn tại từng đường dẫn `guide` mà bước đó trả về khi đến lượt. Đường dẫn trong hướng dẫn tính từ nơi đặt tệp. Không tự chạy demo hay nhập nội dung thật vào Core mô phỏng.

- `sibling` dùng skill cùng cấp đúng phiên bản. `embedded` dùng bản dự phòng cùng quy tắc đóng trong gói viết. Chỉ chọn một bản cho mỗi nhiệm vụ, thông báo nếu phải dùng dự phòng do thiếu hoặc lệch mô-đun. Ở cây phát triển chưa đóng gói, dùng liên kết nguồn trong SKILL.md.
- Khi không có Python, đọc bảng `modules.json` trong gói và dùng hướng dẫn dự phòng tại chỗ nếu có đủ tài liệu cần thiết. Nếu không đủ điều kiện, dừng bước đó, báo phần còn thiếu. Khi cần quay lui, dùng trọn bộ 2.5 đã kiểm trong phiên riêng, giữ đúng yêu cầu hiện hành. Không dùng một phần kết quả cũ để tự cho qua.
- Chỉ nhận xét thì giữ nguyên bản, không tự tạo vòng viết. Yêu cầu “viết nhận xét để đưa vào bài” là viết. Chỉ xem hồ sơ hoặc khôi phục thì không mở phỏng vấn. Khi chỉ khôi phục, dùng lệnh cũ để tạo một nháp mới, chưa được phê duyệt.

## Mỗi lượt chỉ có một người đọc

Trước khi gửi, chạy `python -B scripts/review.py screen` với JSON gồm request và materials khi có thể. Đọc thủ công mọi trường kể cả khi máy không báo lỗi. Nếu người đọc đã thấy nhận xét trước, buộc loại phiên đó, chỉ nhận incomplete, làm sạch gói và giao lại bằng mã công việc mới và mã phiên mới. Không tính lượt bị ảnh hưởng. Kiểm tra nhận xét cụ thể từng vai trò, không duyệt theo số phiếu.

1. Đầu mối thực hiện quy trình của Yen Reviewer. Dùng `collaboration.spawn_agent` với `fork_turns: "none"` và tên riêng cho mỗi lượt. Giao lần lượt **văn phong → phương pháp → kiểm chứng độc lập → tổng thể**. Không chạy song song, không dùng lại phiên và không yêu cầu người đọc tự mở thêm phiên.
2. Giao một vai trò, đường dẫn tuyệt đối đến phiếu đọc của reviewer, yêu cầu và quy ước đã xác nhận cần cho nhiệm vụ, bản hiện tại và bằng chứng cần thiết đã loại thông tin nhận diện. Cho phép đọc phần phù hợp trong [mẫu giọng](van-phong.md), [tiếng Việt học thuật](tieng-viet-hoc-thuat.md), [mạch nghiên cứu](mach-nghien-cuu.md) và [kiểm chứng](kiem-chung.md). Không chuyển lịch sử, hồ sơ, kết quả quét, bản khác, phán quyết hoặc định hướng kết quả. Đọc cả phần tự do để loại thông tin ngoài phạm vi.
3. Lưu riêng mã đề tài, bản yêu cầu, mã bản và bằng chứng, vai trò, phiên, phần đã đọc, kết luận, lỗi và quyết định xử lý theo quyền đã có. Chỉ tính phiếu hợp lệ đã đọc đủ. Khi chưa đủ, bổ sung và mở phiên mới cho cùng vai trò. Sai phiên, sai bản, thiếu công cụ hoặc tự đọc đều không tính. Không tạo bằng chứng giả để điền trường dữ liệu. Nếu bài không có bảng hoặc trích dẫn, mô tả đúng phạm vi thực đọc.
4. Đầu mối đối chiếu từng lỗi với văn bản. Nếu đúng, sửa tối thiểu trong phạm vi được phép, chờ quyết định của tác giả khi cần, kiểm lại phần sửa và câu phụ thuộc. Ghi lý do nếu giữ nguyên một điểm. Khi phương pháp, bằng chứng hoặc diễn giải thay đổi, cho các vai trò bị ảnh hưởng đọc lại. Nếu phiếu đạt thì giữ nguyên câu chữ. Tổng thể phải đọc đúng bản giao cuối. Không sao chép phán quyết giữa các bản.
5. Đọc xong vẫn phải áp dụng điều kiện giao trong SKILL.md. Không chứng nhận xác suất AI, tính nguyên bản hay khả năng đăng. Chỉ lưu theo quyền đã có. Không có quyền lưu thì quản lý mã bản trong cuộc trò chuyện.
