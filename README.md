# Yen Academic Suite

12 skill tiếng Việt hỗ trợ nghiên cứu, viết và giảng dạy trong lĩnh vực quản lý giáo dục và tâm lý học đường.

## Cài bằng một tin nhắn

Đăng nhập GitHub bằng tài khoản đã được cấp quyền đọc kho này. Mở **Codex trên máy cần cài**, hoặc dùng Codex trong ứng dụng ChatGPT có quyền truy cập tệp trên máy. Dán nguyên câu sau.

```text
Hãy cài đủ 12 skill từ https://github.com/trongnguyen13/yen-academic-suite cho tài khoản của tôi trên máy này. Đọc INSTALL.md, kiểm tra Python và jsonschema, giữ nguyên các bản đã chỉnh sửa rồi chạy thử bằng dữ liệu giả lập. Báo số skill đã cài và kết quả kiểm tra.
```

Nếu phiên chat chỉ truy cập được web, hãy mở Codex trên máy hoặc dùng [bộ cài Windows x64](https://github.com/trongnguyen13/yen-academic-suite/releases/download/v0.7.2/Yen-Academic-Suite-Windows.zip). Giải nén toàn bộ, mở `1-CAI-DAT.cmd`. Gói này có sẵn Python và thư viện cần thiết. [Xem hướng dẫn cài đặt](INSTALL.md).

## Dùng thử

Trong lượt trò chuyện mới, gõ một yêu cầu như sau.

> $yen-assistant Tôi muốn tìm hiểu áp lực công việc của giáo viên mầm non. Dùng dữ liệu giả lập để minh hoạ cách đi từ câu hỏi nghiên cứu đến bảng khảo sát. Ghi rõ đâu là ví dụ.

> $yen-writing Hãy phỏng vấn tôi trước khi viết phần Đặt vấn đề. Chờ tôi xác nhận yêu cầu, giữ câu dài và phép lặp có chủ đích. Đánh dấu chỗ còn thiếu nguồn.

| Việc cần làm | Skill |
| --- | --- |
| Chọn quy trình, phối hợp nhiều bước | [`$yen-assistant`](skills/yen-assistant/SKILL.md) |
| Đọc và tổng hợp tài liệu | [`$yen-literature`](skills/yen-literature/SKILL.md) |
| Xác định vấn đề, câu hỏi và mục tiêu | [`$yen-research`](skills/yen-research/SKILL.md) |
| Thiết kế nghiên cứu và công cụ khảo sát | [`$yen-methodology`](skills/yen-methodology/SKILL.md) |
| Phân tích và diễn giải số liệu | [`$yen-statistics`](skills/yen-statistics/SKILL.md) |
| Kiểm tra nguồn, trích dẫn và số liệu | [`$yen-verifier`](skills/yen-verifier/SKILL.md) |
| Viết và biên tập bài khoa học | [`$yen-writing`](skills/yen-writing/SKILL.md) |
| Nhận xét và phản biện bản thảo | [`$yen-reviewer`](skills/yen-reviewer/SKILL.md) |
| Xây dựng chương trình và chuẩn đầu ra | [`$yen-curriculum`](skills/yen-curriculum/SKILL.md) |
| Soạn kế hoạch dạy học | [`$yen-teaching`](skills/yen-teaching/SKILL.md) |
| Thiết kế bài đánh giá và tiêu chí chấm | [`$yen-assessment`](skills/yen-assessment/SKILL.md) |
| Chuẩn bị nội dung trình chiếu | [`$yen-slides`](skills/yen-slides/SKILL.md) |

## Phạm vi

Bản 0.7.2 gồm 12 thư mục skill và các công cụ đi kèm. Phần hướng dẫn văn phong ghi tên tác giả và mô tả bài mẫu. Bản thảo gốc, hồ sơ người dùng, dữ liệu nghiên cứu và thư viện SQLite cá nhân được giữ ngoài kho. Không đưa thông tin định danh học sinh vào ví dụ thử.

Quyền sử dụng skill tùy môi trường. Xem [hướng dẫn về skill trên máy](https://learn.chatgpt.com/docs/build-skills) và [cách thêm skill trong ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt).
