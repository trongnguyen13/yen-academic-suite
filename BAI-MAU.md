# Bổ sung bài mẫu cho Yen Academic Suite

[Trang chính](README.md) · [Nhập và kích hoạt hồ sơ](PERSONAL-PROFILE.md)

Từ 0.13.0, bạn có thể cập nhật hồ sơ văn phong trên máy riêng mà không cài lại bộ skill. Bạn quyết định lưu từng quy ước. Hệ thống đối chiếu cách viết bằng các dấu hiệu mô tả và nhận xét của người đọc. Không huấn luyện lại mô hình.

## Đối chiếu bài gần trùng từ phiên bản 0.13.1

Nếu đã lưu mẫu bằng 0.13.0, các quy ước đã duyệt vẫn được giữ. Để đối chiếu gần trùng, khi chính chủ yêu cầu và có tệp phù hợp, hãy nhờ trợ lý làm từng bước.

> $yen-assistant Hãy cho tôi biết những mã mẫu nào cần phân tích lại. Tôi sẽ tự chọn đúng tệp gốc. Cho tôi xem trước từng thay đổi, không giữ bản chữ và không tự thay quy ước.

Mỗi công trình chỉ tính một lần. Chọn một bản đại diện, dành riêng trọn một bài khác để thử. Nếu trợ lý báo gần trùng, hãy xem lại hai tệp trên máy. Tín hiệu thống kê có thể nhầm văn bản giống nhau do cùng thể lệ, bỏ sót trích đoạn ngắn hoặc phần diễn đạt lại. Không đổi mã để bỏ qua cảnh báo. Nếu thiếu tệp cũ, đừng dùng mẫu đó để xác nhận độ độc lập. Hãy giữ hồ sơ và xem lại cùng chính chủ.

> $yen-writing Hãy cho tôi xem hai cách mở đầu, đánh dấu chỗ nào dùng câu dài, chỗ nào nhắc lại thuật ngữ để phát triển lập luận. Kiểm tra lại câu hỏi nghiên cứu, số liệu và nguồn sau khi sửa. Báo riêng những điều còn chưa rõ.

Khi viết thử, chỉ nhận chỉ dẫn áp dụng cho đúng phần và thể loại. Có thể yêu cầu so sánh ẩn phương án trên nhiều đề, mỗi phương án sinh ít nhất ba lần. Xem từng đoạn và nhận xét trước khi cho biết muốn giữ, sửa, bỏ hay chưa chắc. Lựa chọn cuối của từng phiên bản được hiển thị riêng với lịch sử. Khi mẫu mới làm yếu căn cứ, trợ lý báo để bạn quyết định. Công cụ tự động có thể bỏ sót sự thay đổi chủ thể hoặc phạm vi trong câu. Luôn đọc lại và kiểm chứng riêng. Ví dụ, có lịch họp chưa đủ để kết luận cuộc họp đã diễn ra. Có biên bản cũng chưa đủ để khẳng định biên bản ghi đầy đủ mọi hoạt động.

Nếu đã chuyển sang thư mục mới, hoàn nguyên rồi chuyển lại và gặp lỗi liên kết, hãy yêu cầu trợ lý **xem trước việc liên kết lại thư viện với bản sao trên cùng máy**. Chỉ duyệt sau khi xem mã bản sao và số mẫu. Nếu thao tác ghi văn phong bị ngắt, yêu cầu kiểm tra giao dịch dở dang. Không xóa tệp hoặc sửa mã chủ sở hữu bằng tay.

## 1. Chọn đúng văn bản

- Nếu chỉ muốn tham khảo trong cuộc trò chuyện, hãy nói **“Chỉ dùng các đoạn này cho công việc hôm nay, không lưu mẫu hoặc cập nhật hồ sơ.”**
- Nếu muốn lưu, hãy dùng tài khoản riêng đã có [Personal Profile ở vị trí mới](PERSONAL-PROFILE.md). Chỉ định rõ tệp được phép đọc. Không tải tài liệu cá nhân lên GitHub.
- Chọn bản do chính bạn viết trước khi tòa soạn sửa. Với bài chung, tách riêng phần bạn viết và xác nhận nguồn gốc. Bỏ đoạn có thông tin nhận diện, lời trích, nội dung của đồng tác giả, phần AI soạn và phần đã qua biên tập. Không đưa các phiên bản khác nhau của cùng công trình vào nhóm so sánh.
- Ưu tiên ba bài độc lập trở lên, cùng thể loại và cùng phần bài. Nếu có thể, giữ riêng một bài nữa để đối chiếu sau. Có ít hơn ba bài vẫn có thể phân tích từng mẫu.
- Dùng đường dẫn đầy đủ tới DOCX sạch, TXT hoặc MD mã hóa UTF-8. Với DOC cũ hoặc PDF, hãy tạo bản trích sạch trước. Trình đọc DOCX lấy đoạn văn ở thân bài, bỏ bảng và không nhận bản còn dấu sửa hay trường tự động. Các đoạn có dấu ngoặc kép có thể bị bỏ toàn bộ. Nên kiểm tra lại số đoạn và số câu sau khi lọc.

## 2. Đưa yêu cầu cho Codex

Thay bí danh, đường dẫn và phạm vi bằng thông tin thực tế. Ví dụ dưới đây dành cho một tài khoản cá nhân, chưa có bản nào trong thư viện.

```text
$yen-assistant Tôi là chủ hồ sơ demo01 trên máy riêng. Tôi cho phép đọc bốn tệp D:\BaiMau\Bai1.docx, D:\BaiMau\Bai2.docx, D:\BaiMau\Bai3.docx và D:\BaiMau\Bai4.docx. Mỗi tệp chỉ chứa phần Đặt vấn đề do tôi viết của một bài báo khác nhau, đã loại thông tin riêng. Dùng ba bài đầu để so sánh, giữ riêng bài thứ tư để đối chiếu. Chỉ lưu số đo và vị trí minh họa, không giữ bản chữ. Cho tôi xem trước từng mẫu và chờ tôi xác nhận.
```

Nếu có bản biên tập cùng bài, nêu rõ để trợ lý loại khỏi nhóm học. Việc thêm mẫu cần xem trước. Sau khi đồng ý lưu một mẫu, hãy tiếp tục với mẫu kế tiếp. Mỗi công trình có một mã riêng, chẳng hạn W01. Khi bổ sung đợt sau, dùng lại mã công trình nếu đó là phiên bản khác để tránh đếm hai lần.

## 3. Đọc kết quả và chọn từng quy ước

> $yen-assistant Hãy so sánh các mẫu Đặt vấn đề của bài báo với quy ước hiện có. Chỉ rõ số bài, đoạn và câu minh họa, trường hợp ngoại lệ và điểm chưa đủ căn cứ. Chú ý câu dài và phép lặp có chủ đích. Chưa lưu quy ước.

Ví dụ, nếu có 4/5 mẫu lặp một cụm ba tiếng giữa hai câu, hãy xem cụm từ đó có giúp người đọc theo dõi cùng một khái niệm hay chỉ là cụm thông dụng. Dấu hiệu xuất hiện ở ít nhất ba công trình và ít nhất hai phần ba nhóm cùng loại được đưa vào danh sách xem xét. Đây là ngưỡng gợi ý do bộ công cụ đặt, không chứng minh thói quen tác giả. Mốc 30 đơn vị cách trắng dùng để tìm câu dài cần đọc, không giới hạn độ dài câu.

> Tôi muốn sửa đề xuất về câu dài thành “Giữ các vế trong cùng câu khi cùng làm rõ một quan hệ quản lý.” Chỉ áp dụng cho phần Đặt vấn đề của bài báo. Hãy cho tôi xem thay đổi trước khi lưu.

Chỉ duyệt sau khi đọc câu chữ, ngoại lệ và phạm vi. Bạn có thể từ chối hoặc sửa từng mục. Việc lưu một mẫu không tự cấp quyền ghi hồ sơ hoặc bật cá nhân hóa. Khi cần sử dụng, hãy cho phép nhóm văn phong theo [hướng dẫn kích hoạt](PERSONAL-PROFILE.md#4-dùng-hồ-sơ-trong-những-cuộc-trò-chuyện-sau).

## 4. Viết thử và kiểm tra

> $yen-writing Hãy dùng các quy ước tôi đã duyệt để viết thử một đoạn Đặt vấn đề cho bài báo về quản lý sinh hoạt chuyên môn. Hỏi những điểm còn thiếu và chờ tôi xác nhận trước khi viết. Giữ bài thứ tư ngoài bước soạn. Sau khi viết xong, hãy đối chiếu với bài đó và hỏi ý kiến tôi.

Đối chiếu nhịp câu, thuật ngữ, cách chuyển ý và lập luận. Nếu độ dài hai câu tương tự mà cách giải thích khác nhau, hãy nói rõ điểm cần điều chỉnh. Bạn có thể ghi nhận “đúng giọng”, “cần sửa” hoặc “chưa chắc”. Việc ghi nhận là tùy chọn, không tự đổi hồ sơ. Bộ công cụ không chấm tỷ lệ giống tác giả và không xác định văn bản do AI viết.

## 5. Xem lại hoặc hoàn tác

- “$yen-assistant Hãy liệt kê các mã bài mẫu, mục đích sử dụng và loại nguồn. Không mở lại nội dung.”
- “$yen-assistant Cho tôi xem lịch sử thay đổi văn phong và so sánh lần duyệt gần nhất với hiện tại.”
- “$yen-assistant Tôi muốn hoàn tác quy ước vừa duyệt. Hãy xem trước, chờ tôi xác nhận và giữ các thay đổi khác.”
- “$yen-assistant Tôi muốn gỡ mẫu M01. Hãy cho biết dữ liệu nào sẽ được gỡ, phần nào còn trong hồ sơ và lịch sử.”

Hoàn tác chỉ dành cho thay đổi văn phong của quy trình bài mẫu. Khi có chỉnh sửa mới hơn, công cụ dừng để tránh ghi đè. Không tự động khôi phục nội dung đã yêu cầu quên.

## Lưu trữ và chuyển máy

| Vị trí dưới `~/.yen-academic` | Dữ liệu |
|---|---|
| `samples/catalog.json` | Mã mẫu, công trình, loại nguồn, phạm vi, mục đích, dấu đối chiếu và phản hồi đã duyệt |
| `samples/analysis` | Số đo, vị trí câu sau lọc và dấu băm cục bộ của cụm chữ dùng để so trùng |
| `samples/originals` | Chỉ có khi bạn yêu cầu giữ bản chữ đã lọc. Tệp Word gốc vẫn ở chỗ cũ |
| `profile/van-phong.md` | Quy ước đã duyệt dùng cho công việc tiếp theo |
| `backups/profile-history` | Bản trước thay đổi, phạm vi, mã minh chứng và chênh lệch |

Các tệp cục bộ chưa mã hóa. Gỡ một mẫu không xóa bản gốc do bạn cung cấp, quy ước đã duyệt hay lịch sử. Khi cần quên hoàn toàn, rà soát cả các bản sao và tệp ZIP trước đây. Để chuyển máy, xuất nhóm văn phong trong Portable Personal Profile. ZIP mang theo quy ước đã chọn, không mang theo thư viện, lịch sử hoặc quyền kích hoạt. Nếu máy nhận đã có tệp văn phong khác nội dung, công cụ dừng và yêu cầu đối chiếu.

[Xem quy trình kỹ thuật](skills/yen-assistant/references/bai-mau.md)
