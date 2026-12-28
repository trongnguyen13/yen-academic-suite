# Phase 9.1 · Đối chiếu dữ liệu và học liệu trên hai đề tài

Dùng thử trên dữ liệu mô phỏng đã được phép lưu. Nếu mới cài hoặc vừa nâng cấp, mở phiên Codex mới rồi yêu cầu như sau.

> $yen-assistant Hãy tạo hồ sơ thử về áp lực nghề nghiệp của giáo viên bằng ALGV01. Kiểm tra dữ liệu giữa các định dạng tôi cung cấp. Chỉ rõ mẫu số theo người và theo lượt, các câu cần thử lại và các con số chưa được gắn mã. Dừng trước khi viết bài.

> $yen-assistant Hãy đối chiếu với hồ sơ lần trước. Cho tôi biết dòng bản thảo, hoạt động, trang chiếu và đáp án nào cần rà. Giữ nguyên tệp gốc.

## Sáu thay đổi của gói 0.11.0

1. Tách cấu hình DN-GDCN 2.0 và ALGV01 trong `skills/yen-assistant/scripts/instruments.json`. Chọn theo công cụ và đối chiếu phạm vi. Công cụ mới cần được bổ sung cấu hình và thử trước khi dùng.
2. Đọc Excel, CSV và JSON mô phỏng. So từng nhóm và mã phiếu trên các cột phân tích. Dừng bàn giao nếu lệch. Câu chọn nhiều không chấp nhận thiếu một phần, toàn số 0 hoặc NONE đi kèm phương án khác.
3. Lệnh `pilot` tạo 15 mục cho giáo dục hòa nhập hoặc 12 mục cho áp lực nghề nghiệp. Hồ sơ chờ người thẩm định đọc minh chứng.
4. Đối chiếu dòng có mã trong bản thảo. Dùng `audit-materials` so bản sao với bài, phiếu học tập, trang chiếu và hướng dẫn chấm đã lưu.
5. Phân biệt danh sách cần rà, nội dung thay đổi và tệp thay đổi. Tạo một thư mục mới cho từng lần tính. Có thể đọc hồ sơ 1.0 cũ bằng lệnh truy vết. Cần tạo mốc 1.1 để so các phiên bản mới.
6. Quy trình đóng gói tại máy phát triển kiểm tra cả hai đề tài, gồm tình huống giữ nguyên phân bố từng câu nhưng thay đổi bảng chéo. Dữ liệu và sản phẩm thử được lưu riêng tại máy phát triển.

Xem [hướng dẫn cấu trúc đầu vào và lệnh chạy](skills/yen-assistant/references/core.md). Khi cần cập nhật hoặc quay lại bản trước, xem [hướng dẫn bảo trì](skills/yen-assistant/references/bao-tri.md).

## Giới hạn

Các công cụ phát hiện sai khác so với dữ liệu và mẫu liên kết. Cần đọc riêng số ngoài mã, câu diễn giải, tài liệu khoa học và tác động của thay đổi ngữ nghĩa. Không dùng tài liệu giả lập làm trích dẫn. Hồ sơ mô phỏng không tự phê duyệt khảo sát, ghi nhận lượt phản biện, chấm điểm hay cho phép công bố.
