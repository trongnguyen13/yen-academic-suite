# Yen Academic Suite

12 skill tiếng Việt hỗ trợ nghiên cứu, viết và giảng dạy trong lĩnh vực quản lý giáo dục và tâm lý học đường. **Zotero là tùy chọn.** Bạn có thể dùng cả 12 skill khi chưa cài Zotero.

[**Tải bộ cài Windows x64**](https://github.com/trongnguyen13/yen-academic-suite/releases/latest/download/Yen-Academic-Suite-Windows.zip) · [Xem bản phát hành mới nhất](https://github.com/trongnguyen13/yen-academic-suite/releases/latest) · [Hướng dẫn cài đặt chi tiết](INSTALL.md)

Đây là kho riêng tư. Nếu thấy lỗi **404**, hãy đăng nhập đúng tài khoản GitHub và kiểm tra xem bạn đã chấp nhận lời mời vào kho chưa. Không gửi mật khẩu hoặc mã truy cập vào chat.

| Bạn muốn làm gì? | Mở hướng dẫn |
|---|---|
| Cài lần đầu trên máy tính | [Cài mới](#cài-mới) |
| Đã có bộ skill, muốn giữ thiết lập cũ | [Cập nhật trên cùng máy](#cập-nhật-trên-cùng-máy) |
| Chuyển sang máy mới hoặc bật hồ sơ cá nhân | [Nhập Personal Profile](PERSONAL-PROFILE.md#1-chuẩn-bị-trên-máy-nhận) |
| Tự tìm bài, lưu từ trình duyệt hoặc phân loại | [Dùng Zotero từng bước](SAP-XEP.md) |
| Cho bộ skill tra cứu PDF theo đề tài | [PDF trên máy](THU-VIEN.md) · [PDF từ Zotero](ZOTERO.md) |
| Bổ sung bài mẫu để đối chiếu văn phong | [Chọn và duyệt bài mẫu](BAI-MAU.md) |
| Chọn đúng skill cho công việc | [Danh sách 12 skill](#chọn-skill) |

## Cài mới

**Cách 1 — dùng Codex.** Mở Codex trên máy cần cài, trong phiên có quyền đọc kho GitHub và ghi tệp trên máy. Sao chép cả đoạn sau.

```text
Hãy cài đủ 12 skill từ https://github.com/trongnguyen13/yen-academic-suite
cho tài khoản của tôi trên máy này. Đọc INSTALL.md và dùng bản ổn định mới nhất.
Kiểm tra Python và jsonschema, giữ nguyên các tệp đã chỉnh sửa.
Chạy thử bằng dữ liệu giả lập và báo phiên bản, số skill cùng kết quả.
Chưa cài Zotero và chưa nhập hồ sơ cá nhân.
```

**Cách 2 — dùng bộ cài Windows x64.** [Tải Yen-Academic-Suite-Windows.zip](https://github.com/trongnguyen13/yen-academic-suite/releases/latest/download/Yen-Academic-Suite-Windows.zip), chọn **Extract All** để giải nén toàn bộ, mở `1-CAI-DAT.cmd` và chờ dòng `HOAN TAT 12/12`. Gói có sẵn Python và thư viện cần thiết. Trên macOS hoặc Linux, xem [hướng dẫn cài từ mã nguồn](INSTALL.md#macos-linux-hoặc-cài-trực-tiếp-từ-mã-nguồn).

Sau khi cài xong, mở **cuộc trò chuyện mới trong Codex**. Nếu chưa thấy skill, đóng và mở lại Codex. Gửi câu kiểm tra sau.

```text
$yen-assistant Kiểm tra phiên bản, chạy thử đủ 12 skill bằng dữ liệu giả lập
và báo những bước còn lỗi. Không mở hồ sơ hoặc thư viện thật.
```

## Cập nhật trên cùng máy

Nếu đang dùng 0.13.1, 0.14.0, 0.14.1 hoặc 0.14.2, bạn có thể cập nhật thẳng lên **0.14.3**. Không cần gỡ bản cũ, phỏng vấn hay nhập lại hồ sơ. Mở Codex và gửi

```text
$yen-assistant Tôi đồng ý cập nhật Yen Academic Suite lên 0.14.3.
Kiểm tra bản đang dùng và bản phát hành trên GitHub. Nếu bản mới nhất
khác 0.14.3, hãy báo tôi trước khi thay đổi. Sao lưu bản hiện tại,
giữ nguyên Personal Profile, quy ước văn phong, thư viện và tài liệu.
Kiểm thử bằng dữ liệu giả lập rồi báo phiên bản và vị trí bản sao lưu.
```

Lệnh cập nhật trực tuyến cần GitHub CLI đã đăng nhập và có quyền đọc kho. Nếu thiếu công cụ này, dùng [bộ cài Windows 0.14.3](https://github.com/trongnguyen13/yen-academic-suite/releases/download/v0.14.3/Yen-Academic-Suite-Windows.zip). Với bản cũ hơn, xem [quy trình nâng cấp](INSTALL.md#nâng-cấp). Mở phiên mới và chạy lại câu kiểm tra ở trên.

Nếu gặp lỗi, gửi `$yen-assistant Hãy kiểm tra bản sao lưu và cho tôi biết có thể quay lại phiên bản nào. Chờ tôi xác nhận trước khi khôi phục.` Bản sao lưu bộ skill chỉ giúp khôi phục các skill. Hãy sao lưu tài liệu và dữ liệu Zotero riêng.

## Hồ sơ cá nhân trên máy mới

Chuyển riêng tệp ZIP hồ sơ sang máy mới và giữ nguyên tệp ZIP. Gói hồ sơ chưa mã hóa. Không đưa vào GitHub hoặc đính kèm vào cuộc trò chuyện. Dùng [hướng dẫn nhập](PERSONAL-PROFILE.md#1-chuẩn-bị-trên-máy-nhận) để chọn tệp trên máy, kiểm tra bí danh và duyệt mục cần nhập. [Bật quyền dùng hồ sơ](PERSONAL-PROFILE.md#4-dùng-hồ-sơ-trong-những-cuộc-trò-chuyện-sau) là bước riêng, chỉ dành cho chính chủ trên máy cá nhân.

Nếu hồ sơ cũ vẫn nằm ở `.yen-writing`, xem [cách chuyển và khôi phục trên cùng máy](PERSONAL-PROFILE.md#chuyển-hồ-sơ-cũ-trên-cùng-máy).

## Bắt đầu với Zotero

Bản 0.14.3 cho xem căn cứ của từng nhóm, từ khóa và địa bàn nghiên cứu. [Xem cách duyệt từng bài, sửa gợi ý và xử lý khi thư viện thay đổi](SAP-XEP.md#duyệt-theo-nội-dung-nghiên-cứu).

- **Tự tìm và đọc bài.** Trên Windows, nhấn phím Windows, gõ Zotero, nhấn Enter. Chọn **My Library** rồi [tìm theo tiêu đề, tác giả hoặc nội dung PDF](SAP-XEP.md#tự-tìm-tài-liệu). Chưa cần kết nối với bộ skill.
- **Đưa tài liệu từ Zotero vào chỉ mục trên máy.** [Chọn bộ sưu tập và từng PDF](ZOTERO.md). Thao tác này chỉ đọc Zotero và lưu dữ liệu đã duyệt vào thư viện cục bộ của bộ skill.
- **Tổ chức tài liệu ngay trong Zotero.** [Xem mẫu 15 nhóm chính và 3 nhóm con](SAP-XEP.md#mẫu-bộ-sưu-tập). Khi tạo nhóm hoặc thêm từ khóa, duyệt danh sách trong Codex rồi cấp quyền trong Zotero. Công cụ không tự chạy ngầm.

```text
$yen-assistant Hãy mở Zotero, kiểm tra kết nối và cho tôi xem trước
cấu trúc thư viện quản lý giáo dục và tâm lý học đường.
Chỉ tạo các bộ sưu tập còn thiếu sau khi tôi duyệt.
```

## Chọn skill

Nếu chưa biết bắt đầu từ đâu, hãy gọi `$yen-assistant` và mô tả sản phẩm bạn cần.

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

### Thử một công việc

```text
$yen-writing Hãy phỏng vấn tôi trước khi viết phần Đặt vấn đề.
Chờ tôi xác nhận yêu cầu, giữ câu dài và phép lặp có chủ đích.
Đánh dấu những chỗ thiếu minh chứng, không tự tạo nguồn hoặc số liệu.
```

Để xem cách phối hợp giữa 12 skill, gửi `$yen-assistant Mở xưởng mô phỏng từ bảng khảo sát đến bài giảng. Không dùng hồ sơ thật.` Chọn HTR, cấp quyền xem thử, đọc nguồn, xác nhận bản nháp rồi chạy 12 skill. Kết quả mô phỏng chỉ để thực hành.

### Tài liệu chuyên sâu

[Ví dụ cá nhân hóa](PHASE-8.6.md) · [Hồ sơ đề tài](PHASE-9.0.md) · [Hai đề tài mô phỏng](PHASE-9.1.md) · [Rà soát học thuật](PHASE-9.1.1.md) · [Bảo trì và chuyển máy](skills/yen-assistant/references/bao-tri.md)

## Phạm vi

Bản 0.14.3 gồm 12 thư mục skill và các công cụ đi kèm. Bản thảo gốc, hồ sơ người dùng, dữ liệu nghiên cứu và thư viện SQLite cá nhân được giữ ngoài kho. Không đưa thông tin định danh học sinh vào ví dụ thử.

Quyền sử dụng skill tùy môi trường. Xem [hướng dẫn về skill trên máy](https://learn.chatgpt.com/docs/build-skills) và [cách thêm skill trong ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt).
