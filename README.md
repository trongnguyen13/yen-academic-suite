# Yen Academic Suite

12 skill tiếng Việt hỗ trợ nghiên cứu, viết và giảng dạy trong lĩnh vực quản lý giáo dục và tâm lý học đường.

## Cài bằng một tin nhắn

Đăng nhập GitHub bằng tài khoản đã được cấp quyền đọc kho này. Mở **Codex trên máy cần cài**, hoặc dùng Codex trong ứng dụng ChatGPT có quyền truy cập tệp trên máy. Dán nguyên câu sau.

```text
Hãy cài đủ 12 skill từ https://github.com/trongnguyen13/yen-academic-suite cho tài khoản của tôi trên máy này. Đọc INSTALL.md, kiểm tra Python và jsonschema, giữ nguyên các bản đã chỉnh sửa rồi chạy thử bằng dữ liệu giả lập. Báo số skill đã cài và kết quả kiểm tra.
```

Nếu phiên chat chỉ truy cập được web, hãy mở Codex trên máy hoặc dùng [bộ cài Windows x64](https://github.com/trongnguyen13/yen-academic-suite/releases/download/v0.14.2/Yen-Academic-Suite-Windows.zip). Giải nén toàn bộ, mở `1-CAI-DAT.cmd`. Gói này có sẵn Python và thư viện cần thiết. [Xem hướng dẫn cài đặt](INSTALL.md).

## Sắp xếp thư viện · Phase 9.4.9

> $yen-assistant Mở Zotero và cho tôi xem trước bộ sưu tập chuyên ngành quản lý giáo dục và tâm lý học đường. Chỉ tạo các mục còn thiếu sau khi tôi xác nhận.

> $yen-assistant Phân loại tài liệu mới trong bộ sưu tập tôi chọn. Cho tôi xem tên từng bài, nhóm đề xuất, căn cứ và từ khóa. Chờ tôi duyệt trước khi ghi.

[Hướng dẫn mở ứng dụng, cài Connector và duyệt phân loại](SAP-XEP.md). Có thể xem mẫu mà không cần Zotero. Tạo bộ sưu tập hoặc thay đổi tài liệu cần Zotero 10 trở lên và quyền ghi cục bộ.

## Zotero tùy chọn · Phase 9.4.8

> $yen-assistant Kiểm tra tình trạng Zotero, hướng dẫn tôi thiết lập trên máy này và chờ tôi chọn bộ sưu tập trước khi đồng bộ.

[Hướng dẫn cài, kết nối và khắc phục lỗi](ZOTERO.md). Có thể dùng cả 12 skill khi chưa cài Zotero. Đồng bộ từ Zotero 10 trở lên theo từng đề tài sau khi duyệt. Chọn từng PDF cần lập chỉ mục. Không ghi ngược vào Zotero.

## Thư viện học thuật · Phase 9.4.7

Sau khi cài, mở phiên mới và gửi

> $yen-assistant Kiểm tra 12 skill bằng dữ liệu giả lập rồi mở xưởng từ bảng khảo sát đến bài giảng. Giữ nguyên câu dài và lặp có chủ đích. Không dùng hồ sơ thật.

[Hướng dẫn PDF, Zotero và xưởng mô phỏng](THU-VIEN.md). Công cụ chạy cục bộ. Dữ liệu minh họa được tạo khi chạy. Để làm quen, chọn HTR, cấp quyền xem thử, đọc nguồn, xác nhận bản nháp rồi chọn chạy 12 skill. Bản thử không đủ điều kiện để trích dẫn hay công bố.

## Học từ bài viết của tác giả · Phase 9.3.1

Mở Codex trên tài khoản riêng có Personal Profile. Bạn có thể dùng yêu cầu sau.

```text
$yen-assistant Tôi có thêm một số bài do tôi viết. Hãy giúp tôi chọn đúng bản gốc, tách phần của đồng tác giả hoặc biên tập viên, so sánh văn phong và cho tôi duyệt từng đề xuất trước khi lưu. Không giữ bản chữ.
```

[Xem hướng dẫn từng bước và mẫu tin nhắn](BAI-MAU.md). Có thể dùng riêng một bài để đối chiếu sau khi viết thử. Chỉ quy ước đã duyệt đi theo nhóm văn phong khi xuất hồ sơ. Bài gốc và lịch sử lưu riêng trên máy.

## Chuyển hồ sơ cũ trên cùng máy · Phase 9.2.1

Hồ sơ mới được lưu ở `~/.yen-academic/profile`, quyền tự động ở `~/.yen-academic/settings`. Cập nhật bộ skill giữ nguyên hồ sơ cũ. Trên máy riêng, chính chủ có thể thay `demo01` trong mẫu sau để xem trước.

```text
$yen-assistant Đây là máy cá nhân của tôi, bí danh demo01. Hãy kiểm tra vị trí Personal Profile và cho tôi xem trước việc chuyển từ .yen-writing sang .yen-academic/profile, các quyền sẽ giữ cùng bản sao lưu. Chờ tôi xác nhận.
```

[Xem hướng dẫn chuyển và khôi phục](PERSONAL-PROFILE.md#chuyển-hồ-sơ-cũ-trên-cùng-máy). Nếu muốn hạ phiên bản sau khi chuyển, hãy khôi phục vị trí hồ sơ trước. Không dùng tài khoản chung để bật quyền tự động.

## Nhập Personal Profile trên máy mới

Sau khi cài đủ 12 skill, chép tệp ZIP hồ sơ vào thư mục riêng trên máy mới. Giữ nguyên tệp ZIP. Mở cuộc trò chuyện mới trong Codex, thay đường dẫn và `demo01` bằng thông tin của bạn rồi dán yêu cầu sau.

```text
$yen-assistant Tôi muốn nhập Personal Profile của mình từ tệp "D:\HoSo\Yen-Personal-Profile.zip" vào tài khoản cá nhân trên máy này. Bí danh lúc xuất là "demo01". Hãy kiểm tra gói và chỉ cho tôi xem tên các mục mới, đã có và xung đột. Chờ tôi xác nhận trước khi nhập. Không ghi đè thiết lập hiện có.
```

Nếu danh sách đúng và không có xung đột, trả lời **“Tôi xác nhận nhập các mục mới vừa xem. Sau khi nhập, hãy liệt kê tên các mục đã lưu.”**

[Xem hướng dẫn nhập từng bước, cách tìm bí danh và xử lý xung đột](PERSONAL-PROFILE.md). Nếu chỉ cập nhật bộ skill trên cùng tài khoản và máy, bạn không cần nhập lại hồ sơ.

## Kích hoạt Personal Profile trên máy riêng · Phase 9.2

Đã có hồ sơ trên máy? Thay `demo01` bằng bí danh của bạn và chọn những nhóm muốn dùng. Bạn có thể bỏ qua bước này nếu chỉ cần sử dụng hồ sơ theo từng yêu cầu.

```text
$yen-assistant Đây là tài khoản cá nhân trên máy riêng của tôi. Bí danh của tôi là demo01. Hãy kiểm tra Personal Profile và cho tôi xem trước việc dùng mặc định các nhóm văn phong, học thuật, nghiên cứu và giảng dạy trên máy này. Chờ tôi xác nhận trước khi bật.
```

Sau khi xác nhận, có thể gọi thẳng từng skill trong cuộc trò chuyện mới. Kiểm chứng và phản biện vẫn độc lập. Tắt quyền trước khi cho người khác dùng tài khoản. Xem [cách kiểm tra, đổi nhóm hoặc tắt quyền](PERSONAL-PROFILE.md#4-dùng-hồ-sơ-trong-những-cuộc-trò-chuyện-sau) và [các ví dụ sử dụng theo nhiệm vụ](PHASE-8.6.md).

## Kiểm tra học thuật · Phase 9.1.1

Rà nguồn, câu hỏi, mẫu số, ví dụ và giới hạn diễn giải. Mở academic.md trong hồ sơ mới để xem kết quả. Xem [cách dùng và giới hạn](PHASE-9.1.1.md).

## Hai đề tài mô phỏng · Phase 9.1

Đối chiếu Excel, CSV và JSON, thử phiếu theo đề tài, kiểm tra bản thảo và học liệu khi số liệu thay đổi. Xem [cách dùng và giới hạn](PHASE-9.1.md).

## Hồ sơ đề tài liên kết · Phase 9.0

Một hồ sơ mô phỏng dùng chung cho 12 skill, nối bảng đọc, câu hỏi, thiết kế, thống kê, bản đối chiếu bài báo và bài thực hành. Dùng lệnh dossier để tạo phiên bản mới, dependencies để truy căn cứ hoặc xem tác động. Xem [hướng dẫn và giới hạn](PHASE-9.0.md).

## Đang dùng bản cũ

Từ 0.8.5, có thể yêu cầu $yen-assistant cập nhật lên 0.14.2. Hồ sơ cá nhân v2 tiếp tục dùng được.

Từ 0.7.2, chạy [bộ cài Windows 0.14.2](https://github.com/trongnguyen13/yen-academic-suite/releases/tag/v0.14.2) một lần hoặc nhờ Codex thực hiện [quy trình nâng cấp](INSTALL.md#nâng-cấp). Sau đó có thể dùng các yêu cầu sau.

> $yen-assistant Kiểm tra cập nhật và cho tôi biết bản mới có gì thay đổi.

> $yen-assistant Cập nhật bộ skill. Giữ các thiết lập của tôi và báo lại kết quả.

> $yen-assistant Quay lại phiên bản bộ skill trước khi cập nhật.

> $yen-assistant Chuyển riêng văn phong và nguyên tắc học thuật sang máy khác. Cho tôi xem danh sách trước khi xuất.

Kiểm tra cập nhật trực tuyến cần GitHub CLI có quyền đọc kho. Bộ cài ngoại tuyến vẫn hoạt động sau khi tải về. Hồ sơ chỉ xuất khi chính chủ chọn mục. ZIP hồ sơ **không mã hóa**. Dùng nơi lưu riêng và kênh chuyển an toàn, không đưa ZIP vào Git. Khi nhập, xác nhận bí danh và xem trước, các tệp xung đột được giữ nguyên. Xem [quy trình bảo trì và phạm vi hồ sơ](skills/yen-assistant/references/bao-tri.md).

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

Bản 0.14.2 gồm 12 thư mục skill và các công cụ đi kèm. Bản thảo gốc, hồ sơ người dùng, dữ liệu nghiên cứu và thư viện SQLite cá nhân được giữ ngoài kho. Không đưa thông tin định danh học sinh vào ví dụ thử.

Quyền sử dụng skill tùy môi trường. Xem [hướng dẫn về skill trên máy](https://learn.chatgpt.com/docs/build-skills) và [cách thêm skill trong ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt).
