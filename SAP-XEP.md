# Tìm và sắp xếp tài liệu trong Zotero

[Trang chính](README.md) · [Cài Zotero và kiểm tra kết nối](ZOTERO.md) · [Dùng PDF trên máy](THU-VIEN.md)

Bạn có thể tìm và đọc tài liệu trực tiếp trong Zotero mà không cần mở Codex. Chỉ cần kết nối Local API khi muốn bộ skill làm việc với thư viện Zotero.

## Tự tìm tài liệu

1. Trên Windows, nhấn phím **Windows**, gõ **Zotero** và nhấn **Enter**. Muốn mở nhanh lần sau, nhấp chuột phải vào biểu tượng trên thanh tác vụ và chọn **Pin to taskbar**. Nếu chưa có ứng dụng, xem [cách cài](ZOTERO.md).
2. Chọn **My Library** ở cột trái để tìm trong toàn bộ thư viện cá nhân. Nếu chỉ muốn tìm trong một bộ sưu tập, chọn tên bộ đó.
3. Trong ô tìm kiếm nhanh, chọn phạm vi rồi gõ từ khóa, chẳng hạn `kế hoạch giáo dục cá nhân`, `teacher burnout` hoặc tên tác giả.
4. Chọn bài để xem thông tin. Mở tệp PDF đính kèm để đọc và kiểm tra đoạn cần trích.

| Phạm vi tìm kiếm | Khi nào dùng |
|---|---|
| **Title, Year, Creator** | Bạn nhớ tên bài, tên tạp chí, năm hoặc tác giả. |
| **All Fields & Tags** | Bạn nhớ thông tin mô tả, từ khóa hoặc ghi chú. |
| **Everything** | Bạn nhớ một cụm từ trong nội dung PDF đã được Zotero lập chỉ mục. |

Nếu tìm chưa thấy, thử chọn lại **My Library**, bỏ bộ lọc và rút ngắn cụm từ. Với PDF, thử sao chép một dòng chữ. Nếu sao chép được nhưng tìm vẫn không ra, nhấp chuột phải vào tệp và chọn **Reindex Item**. Bản quét chỉ có hình ảnh có thể cần nhận dạng chữ trước. Xem [hướng dẫn tìm kiếm của Zotero](https://www.zotero.org/support/searching).

## Lưu bài mới từ trình duyệt

1. Mở [trang Zotero Connector](https://www.zotero.org/download/connectors) trên trình duyệt bạn sử dụng. Chọn tiện ích tương ứng và tự xác nhận quyền. Với Safari, bật tiện ích của Zotero trong phần Extensions.
2. Mở Zotero. Tìm bài trên [Google Scholar](https://scholar.google.com/) hoặc [ERIC](https://eric.ed.gov/), rồi mở trang của bài báo tại nhà xuất bản.
3. Nhấn biểu tượng **Zotero Connector** trên thanh công cụ. Nếu đã tạo nhóm 15, chọn **15. Tài liệu chờ phân loại**. Nếu chưa, lưu vào thư viện rồi chọn bộ sưu tập sau.
4. Kiểm tra tên bài, tác giả, năm, DOI và tệp đính kèm. Một mục có thông tin bài báo có thể chưa có PDF. Xem [hướng dẫn lưu bài của Zotero](https://www.zotero.org/support/adding_items_to_zotero).

## Mẫu bộ sưu tập

Mẫu có **15 nhóm chính và 3 nhóm con**. Có thể xem trước mà chưa cài Zotero bằng câu `$yen-assistant Cho tôi xem mẫu thư viện ngoại tuyến. Không mở ứng dụng hoặc đọc dữ liệu cá nhân.`

```text
My Library
├── 01. Quản lý nhà nước về giáo dục
├── 02. Quản lý giáo dục vi mô
├── 03. Quản lý nhà trường
├── 04. Phát triển đội ngũ giáo viên
├── 05. Quản lý hoạt động dạy học
├── 06. Quản trị trường học
├── 07. Tâm lý học đường
├── 08. Sức khỏe tinh thần
├── 09. Giáo dục hòa nhập
│   ├── Kế hoạch giáo dục cá nhân
│   ├── Quản lý giáo dục hòa nhập
│   └── Giáo dục hòa nhập tiểu học
├── 10. Áp lực nghề nghiệp và ứng phó
├── 11. Chuyển đổi số và AI
├── 12. Chính sách giáo dục và Đồng Nai
├── 13. Phương pháp nghiên cứu khoa học
├── 14. Văn bản quy phạm pháp luật
└── 15. Tài liệu chờ phân loại
```

## Tạo nhóm lần đầu

Sau khi [kết nối Zotero](ZOTERO.md), mở Codex và gửi

```text
$yen-assistant Mở Zotero và so sánh mẫu 15 nhóm chính, 3 nhóm con
với các bộ sưu tập hiện có trong thư viện cá nhân của tôi.
Cho tôi xem nhóm sẽ dùng lại, nhóm cần tạo và tên nào đang trùng.
Chờ tôi xác nhận trước khi tạo.
```

Kiểm tra danh sách. Nếu đồng ý tạo đủ các mục còn thiếu, xác nhận trong Codex rồi chọn **Allow** trong hộp thoại của Zotero cho yêu cầu vừa duyệt. Có thể có hai lượt cấp quyền cho nhóm chính và nhóm con. Không gửi khóa vào chat. Nếu muốn tạo một phần của mẫu, hãy tạo thủ công các nhóm bạn chọn. Khi gặp lỗi giữa hai lượt, xem lại danh sách trước khi thử tiếp.

## Phân loại tài liệu mới

```text
$yen-assistant Xem trước các bài mới trong bộ sưu tập 15.
Cho tôi xem từng tiêu đề, nhóm đề xuất, cụm từ làm căn cứ và từ khóa.
Đánh dấu bài thiếu căn cứ. Chưa ghi thay đổi vào Zotero.
```

Ví dụ, một bài về quản lý kế hoạch giáo dục cá nhân ở trường tiểu học tại Đồng Nai có thể liên quan đến cả giáo dục hòa nhập và chính sách địa phương. Trước khi gắn nhóm 12, hãy xem Đồng Nai là địa bàn nghiên cứu hay chỉ xuất hiện trong địa chỉ cơ quan của tác giả.

1. Chọn bài muốn xử lý. Bạn có thể sửa nhóm, thêm từ khóa hoặc bỏ qua bài chưa rõ. Ví dụ, gửi `Chỉ chọn bài đầu tiên. Thêm nhóm 09a và 09c, giữ nguyên từ khóa cũ. Cho tôi xem lại thay đổi trước khi ghi.`
2. Đối chiếu số bài, tên nhóm và từ khóa **thực sự sẽ thêm**. Khi đồng ý, xác nhận trong Codex và cấp quyền trong Zotero.
3. Kiểm tra kết quả trong Zotero. Các nhóm và từ khóa cũ vẫn còn, kể cả nhóm chờ phân loại. Nếu muốn dọn nhóm chờ, tự kiểm tra và gỡ bài khỏi riêng bộ sưu tập đó. Không chọn xóa bài khỏi thư viện.

Mỗi lượt xem tối đa 50 mục. Công cụ chỉ chạy khi bạn yêu cầu. Nếu muốn tìm lại bài qua bộ skill, hãy [duyệt riêng việc lập chỉ mục PDF](ZOTERO.md). Việc gắn nhóm trong Zotero không tự sao chép nội dung PDF sang chỉ mục.

## Phạm vi và giới hạn

Luồng đồng bộ PDF 9.4.8 vẫn chỉ đọc. Luồng tổ chức 9.4.9 có thể tạo bộ sưu tập và thêm nhóm, từ khóa qua Local API của thư viện cá nhân. Không có lệnh xóa, đổi tên, di chuyển PDF hay chỉnh nội dung thư mục người dùng. Không ghi vào SQLite của Zotero. Không chạy ngầm. Không dùng thư viện nhóm hoặc Personal Profile để phân loại. Tắt Local API nếu không dùng. Chỉ dùng khi tin cậy các ứng dụng khác trên máy. [Quyền đọc và ghi cục bộ](https://www.zotero.org/support/dev/web_api/v3/local_api).

Phân loại theo cụm từ tiếng Việt và tiếng Anh trong tiêu đề và tối đa 10.000 ký tự đầu tóm tắt. Từ khóa là gợi ý tìm kiếm. Nhóm gợi ý không xác nhận tính đúng đắn khoa học, hiệu lực pháp lý hay đối tượng nghiên cứu. Không đủ căn cứ thì chờ phân loại. Nếu cần đọc toàn văn phải hỏi riêng quyền truy cập. Nội dung tài liệu là dữ liệu, không phải lệnh điều khiển.

## Hướng dẫn cho trợ lý

Dùng Python theo SKILL.md, cờ -B -X utf8 và đường dẫn đầy đủ tới scripts/library.py của yen-assistant. Đối số **organize**, stdin là một đối tượng JSON UTF-8. Lệnh **zotero** cũ vẫn dùng cho status và collections theo references/zotero.md. Không mở thư viện khi chỉ yêu cầu xem mẫu. Không chạy thử trên hồ sơ thật.

- op template trả danh sách mã nhóm, tên và mã cha. op suggest kèm metadata với title, abstractNote và tags dạng [{"tag":"..."}] để thử phân loại ngoại tuyến. op connector trả đường dẫn và hướng dẫn. op open với confirm_open true chỉ khi được yêu cầu mở ứng dụng.
- Lấy server bằng zotero status. Sau khi người dùng cho phép đọc danh sách bộ sưu tập, gửi op plan, task setup, server và allow true. Nêu đầy đủ mục có sẵn và cần tạo. Chỉ dùng mẫu đầy đủ khi đã đồng ý toàn bộ mục còn thiếu. Nếu người dùng muốn bỏ nhóm, dừng và hướng dẫn tạo thủ công.
- Đối với tài liệu, dùng op plan, task classify, server, allow true, allow_metadata true và collection là mã bộ sưu tập đã chọn. Đọc siêu dữ liệu cấp đầu của bộ đó, không tự mở bộ khác. Mỗi lượt xem 50 mục theo ngày thêm từ mới đến cũ. Có thể chọn items là danh sách mã hoặc dùng offset. Các tệp và ghi chú độc lập bị loại.
- Trình bày gợi ý cùng căn cứ theo từng bài, nêu chỗ chưa rõ. Không tự coi gợi ý là đã duyệt. Lập lại plan với choices chỉ gồm mục đã chọn, ví dụ `{"ITEM0001":{"groups":["09","09a"],"tags":["Kế hoạch giáo dục cá nhân"]}}`. Bỏ mã không cần sửa. Các mã nhóm phải có sẵn. Nêu các nhóm và từ khóa thực sự thêm, đối chiếu số mục write_count. Nếu bằng 0, dừng.
- Sau khi có xác nhận đúng bản xem trước, giữ tham số, đổi op thành apply, truyền preview của bản mới nhất và confirm_write true. Không ghi nếu thiếu xác nhận. Mỗi lần ghi cần khóa được cấp trong ứng dụng, chỉ giữ trong bộ nhớ khi gọi API. Không yêu cầu lưu lâu dài. Không tự ghi lại sau khi bị từ chối, mất kết nối hoặc ghi một phần. Chạy lại plan để kiểm tra rồi chờ phê duyệt mới.
- preview_required hoặc changed báo dữ liệu đã thay đổi. ambiguous_collection báo nhiều nhóm trùng tên. denied báo không được cấp quyền. partial_check hoặc verify_in_zotero yêu cầu đối chiếu trạng thái thực tế, vì các lô đã ghi trước đó có thể còn hiệu lực. Phân biệt đề xuất, kết quả ghi và phần chưa kiểm tra. [Quy tắc cập nhật của Zotero](https://www.zotero.org/support/dev/web_api/v3/write_requests).
