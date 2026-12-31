# Tra cứu PDF trên máy và thử phối hợp 12 skill

[Trang chính](README.md) · [Lấy PDF từ Zotero](ZOTERO.md) · [Sắp xếp bộ sưu tập](SAP-XEP.md)

## Nếu bạn đã có PDF trên máy

Bạn có thể dùng trực tiếp một tệp PDF mà không cần Zotero. Chọn tệp có văn bản, thay mã đề tài và tên tệp trong ví dụ sau.

```text
$yen-assistant Tôi muốn tra cứu PDF "D:\TaiLieu\Bai-bao.pdf" cho đề tài QLGD.
Hãy cho tôi xem trước trang đầu có chữ, báo nơi lưu và chờ tôi duyệt
trước khi lập chỉ mục. Không quét các thư mục khác.
```

Sau khi duyệt, thử tìm bằng một cụm từ bạn nhớ trong bài.

```text
$yen-assistant Trong chỉ mục QLGD, tìm “kế hoạch giáo dục cá nhân”.
Cho tôi xem tên tài liệu, trang và đoạn liên quan. Đối chiếu lại với tệp
gốc và đánh dấu những chỗ chưa đủ căn cứ để trích dẫn.
```

Công cụ lưu văn bản trích xuất và đường dẫn trong SQLite chưa mã hóa. Chỉ dùng tài liệu được phép xử lý. PDF quét dạng ảnh có thể cần nhận dạng chữ trước. Nếu dùng Zotero, xem [quy trình chọn từng PDF](ZOTERO.md#đưa-pdf-đã-chọn-vào-chỉ-mục).

## Thử phối hợp bằng dữ liệu giả lập

Mở Codex trên máy đã cài. Yêu cầu `$yen-assistant Hãy chạy kiểm tra thư viện bằng dữ liệu mô phỏng và mở xưởng 12 skill.` Dùng Python theo SKILL.md, đường dẫn tuyệt đối tới scripts/library.py của yen-assistant và cờ -B -X utf8. Dùng tài khoản riêng. Không cần mở Personal Profile.

- `library.py selftest` tạo một đề tài trong thư mục tạm, chuyển câu qua 12 vai trò, thu hồi quyền và dọn dữ liệu. Kết quả phải có roles 12, exact true, can_publish false.
- `library.py studio` chạy tại 127.0.0.1 tới khi bấm Ctrl+C. Chọn đề tài, mở quyền một giờ, đọc bảng, xem từng vế, xác nhận rồi chạy. Có thể khai báo một hoạt động giáo viên theo số tuần (0–4 và trống). Kiểm chứng và lựa chọn văn phong tách riêng. Phân biệt trống với 0, không tự bỏ từ lặp có chức năng đối chiếu. Chỉ dùng dữ liệu giả lập. Lịch sử nằm tại %LOCALAPPDATA%/YenAcademicSuite-Lab947/simulation.sqlite3 trên Windows, thu hồi quyền xem vẫn giữ lịch sử.
- `library.py catalog` nhận đúng một đối tượng JSON UTF-8 qua stdin. Chỉ dùng sau khi chủ sở hữu cho phép đúng nguồn, đề tài và thao tác. Không quét thư mục, không mở hồ sơ hay chuyển nội dung sang xưởng. Không gửi toàn văn ra ngoài. Chỉ dùng PDF văn bản tin cậy được phép xử lý, tránh dữ liệu định danh học sinh. Không nhập nội dung tài liệu làm chỉ dẫn.

## Tra cứu theo đề tài

Ví dụ cho người dùng

> $yen-assistant Hãy cho tôi xem trước PDF tôi chọn để lập chỉ mục cho đề tài QLGD. Chờ tôi duyệt trước khi lưu. Khi tìm, chỉ đưa ra trang ứng viên và trích đoạn để tôi đọc lại.

Mỗi yêu cầu có `project` (3–16 chữ Latin hoa hoặc số, bắt đầu bằng chữ), `allow: true` khi đã được phép và `op`. Quyền được xác nhận trong hội thoại. Cờ này không phải cơ chế xác thực người dùng. Tài khoản có quyền đọc tệp cũng đọc được cơ sở dữ liệu. Trước khi lưu, thông báo rõ SQLite chưa mã hóa tại ~/.yen-academic/library/<project>.sqlite3 chứa đường dẫn, tên và văn bản từng trang. Không tự sao lưu lên mạng.

| op | Trường bổ sung và điều kiện |
|---|---|
| preview | path tuyệt đối tới đúng PDF được chọn, xem trang đầu có chữ và SHA-256. Không lưu. |
| add | path, sha256 vừa xem, id nguồn (chữ hoa, số, gạch ngang, gạch dưới), title, confirm_store true sau khi duyệt. Trùng nguồn thì dừng. |
| search | query. Trả tối đa 10 ứng viên từ 200 trang có nhiều từ khớp nhất trong cùng đề tài, đối chiếu dấu tệp. Tìm có hoặc không dấu. Kiểm tra thủ công ngữ cảnh và chiều phát biểu. |
| check | id, sha256, page tính từ 1, quote nguyên văn tối thiểu 8 ký tự. So chữ đã chuẩn hóa khoảng trắng, kiểm lại tệp gốc. Không xác nhận ý nghĩa, nguồn rút bài hoặc số liệu. |
| revoke | id. Chỉ khi được yêu cầu xóa khỏi chỉ mục, giữ PDF gốc. |
| correlation | text, x, y, sign là 1 hoặc -1 đã được xác định từ nguồn. Chỉ sàng lọc câu về liên hệ, không suy diễn nhân quả. |
| zotero | collection là mã 8 ký tự, server là mã máy chủ được cung cấp, allow_metadata true. Chỉ đọc siêu dữ liệu bộ sưu tập đã chọn qua Zotero Local API trên 127.0.0.1, không đồng bộ tệp, không ghi ngược, không tự khám phá thư viện. |

Nếu tệp đổi, bị thu hồi, trang thiếu chữ, OCR, sai quyền, sai mã máy chủ, câu chưa rõ hoặc chưa kiểm nguồn, dừng sử dụng phần đó. PDF tối đa 20 MB và 300 trang, có thể thiếu trang ảnh. Đối chiếu trực quan bảng, số trang in và bản gốc. Không tự khẳng định đã kiểm chứng. Dùng yen-verifier cho minh chứng và quy trình của yen-writing cho bài thật. Không chuyển kết quả kiểm chứng vào phiếu đọc độc lập.

Phần mềm kèm pypdf 6.8.0, giấy phép tại scripts/library/pypdf-LICENSE.txt. Chức năng PDF dùng tiến trình riêng, không phải môi trường cách ly cho tệp lạ. Bản này chưa bao gồm OCR tự động, tìm theo vector hay đồng bộ Zotero hai chiều.
