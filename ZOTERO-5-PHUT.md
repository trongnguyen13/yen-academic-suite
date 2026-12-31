# Bắt đầu sử dụng Zotero trong 5 phút

[Trang chính](README.md) · [Cài đặt và kết nối](ZOTERO.md) · [Sắp xếp thư viện](SAP-XEP.md)

Thử với **một bài báo công khai** có tệp PDF cho phép tìm kiếm văn bản. Sau năm bước, cô có thể tìm lại bài theo chủ đề và mở đúng trang để kiểm tra trước khi trích dẫn. Nếu máy đã kết nối, bắt đầu từ bước 2. Cài đặt lần đầu có thể cần thêm thời gian.

Sao chép các câu lệnh vào Codex. Thay “giáo dục hòa nhập” bằng tên đề tài của cô.

## 1. Mở và kết nối Zotero

```text
$yen-assistant Mở Zotero và kiểm tra kết nối để sắp xếp thư viện.
Chỉ báo tình trạng kết nối, chưa đọc danh sách tài liệu.
```

Khi trợ lý báo **đã kết nối**, giữ Zotero mở. Nếu ứng dụng chưa mở, nhấn phím Windows, gõ **Zotero** rồi nhấn Enter.

Nếu kết nối đang tắt, vào **Settings → Advanced**, bật **Allow other applications on this computer to communicate with Zotero** rồi gửi lại câu trên. [Quyền này](https://www.zotero.org/support/dev/web_api/v3/local_api) cũng cho phép ứng dụng khác trên máy đọc thư viện. Cô có thể tắt sau khi dùng.

## 2. Tạo nhóm theo chuyên môn

```text
$yen-assistant So sánh mẫu phân loại quản lý giáo dục và tâm lý học đường
với các bộ sưu tập trong thư viện cá nhân của tôi. Cho tôi xem nhóm đã có,
nhóm cần tạo và tên trùng. Chờ tôi duyệt trước khi tạo.
```

[Mẫu thư viện](SAP-XEP.md#mẫu-bộ-sưu-tập) có **15 nhóm chính và 3 nhóm con** về giáo dục hòa nhập. Nếu đồng ý tạo đủ nhóm còn thiếu, xác nhận trong Codex rồi chọn **Allow** trong Zotero cho đúng yêu cầu vừa duyệt. Có thể cần duyệt hai lượt.

Ở cột trái, tìm **15. Tài liệu chờ phân loại**. Nếu nhóm đã có, cô có thể dùng ngay.

## 3. Thêm một bài vào nhóm 15

Chọn **một** trong [hai cách thêm tài liệu](https://www.zotero.org/support/adding_items_to_zotero).

- **Có sẵn PDF trên máy.** Chọn nhóm 15. Kéo tệp từ File Explorer và thả vào khoảng trống trong danh sách ở giữa. Đợi Zotero nhận diện bài. Nếu bài đã có trong thư viện, kéo PDF lên đúng tên bài để đính kèm.
- **Đang đọc bài trên trình duyệt.** Cài [Zotero Connector](https://www.zotero.org/download/connectors) nếu cần. Mở trang bài báo của nhà xuất bản, nhấn biểu tượng Zotero trên thanh công cụ và chọn nhóm 15.

**Kiểm tra trước khi phân loại.** Cô cần thấy tên bài, tác giả và năm. Mở rộng dòng tên bài để thấy PDF bên dưới. Nếu chỉ có biểu tượng PDF đứng riêng, nhấp phải vào tệp, chọn **Create Parent Item** rồi nhập DOI hoặc chọn **Manual Entry** để điền thông tin từ bài gốc. Trợ lý phân loại theo bản ghi bài báo nên có thể bỏ qua PDF đứng riêng.

Nếu chưa chắc bài đã sẵn sàng, gửi

```text
$yen-assistant Xem trước danh sách bài trong nhóm 15 của Zotero.
Để tôi chọn bài, rồi kiểm tra bài đó có PDF đính kèm chưa.
Chỉ xem thông tin bài và tệp đính kèm, chưa đọc nội dung PDF.
```

> Khi [tự nhận diện PDF](https://www.zotero.org/support/retrieve_pdf_metadata), Zotero có thể gửi phần chữ ở vài trang đầu đến dịch vụ tra cứu. Tránh dùng hồ sơ học sinh hoặc tài liệu mật để thử.

## 4. Xem gợi ý nhóm và từ khóa

```text
$yen-assistant Gợi ý phân loại bài vừa thêm trong nhóm 15 của Zotero.
Cho tôi xem tiêu đề, nhóm, từ khóa và cụm từ làm căn cứ.
Đánh dấu chỗ chưa chắc. Chờ tôi duyệt trước khi ghi.
```

Ví dụ, nếu bài nghiên cứu tại Huế và tác giả làm việc ở Đồng Nai, cô nên bỏ từ khóa địa bàn “Đồng Nai”. Trợ lý dựa vào tiêu đề và tóm tắt, nên cần đọc lại khi chưa rõ.

Chọn bài, nhóm và từ khóa muốn giữ. Kiểm tra danh sách cuối, xác nhận trong Codex rồi chọn **Allow** trong Zotero. Bài có thể nằm ở nhiều nhóm và vẫn còn trong nhóm 15.

## 5. Tìm, đọc và dùng bài cho nghiên cứu

**Tìm nhanh trong Zotero.** Chọn **My Library** rồi gõ tên tác giả hoặc vài từ trong tiêu đề. Chọn [Everything](https://www.zotero.org/support/searching) nếu muốn tìm cả phần chữ Zotero đã lập chỉ mục. Nhấp đúp vào PDF để đọc.

**Tìm theo đề tài trong Codex.** Nếu muốn tra cứu lại toàn văn, trước tiên gửi

```text
$yen-assistant Thêm PDF tôi chọn từ Zotero vào danh sách tra cứu
của đề tài giáo dục hòa nhập. Giữ các bài cũ. Cho tôi xem thay đổi
và chờ tôi duyệt trước khi lưu.
```

Chọn đúng bộ sưu tập và PDF. [Danh sách tra cứu trên máy](ZOTERO.md) lưu cả đường dẫn và văn bản từng trang, chưa mã hóa. Sau khi duyệt và lưu xong, gửi

```text
$yen-assistant Tìm trong các PDF của đề tài giáo dục hòa nhập trên máy
những đoạn nói về vai trò của hiệu trưởng. Nêu tên bài, trang,
trích đoạn ngắn và điều tôi có thể dùng cho phần tổng quan.
Nếu chưa tìm thấy căn cứ, hãy nói rõ.
```

**Trước khi trích dẫn**, mở trang gốc, kiểm tra số trang in trên bài, đối tượng nghiên cứu và ý nghĩa của đoạn trích. Nếu chỉ cần đọc một lần, cô có thể [chọn PDF trực tiếp](THU-VIEN.md) và yêu cầu đọc trong phiên này, không lưu để tra cứu sau.
