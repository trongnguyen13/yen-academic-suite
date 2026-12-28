# Quản lý phiên bản bài viết

## Khi nào tạo thư mục

Sau khi xác nhận yêu cầu viết có tệp đầu ra, chọn thư mục riêng cho đúng đề tài trong không gian làm việc của tác giả. Dùng lại thư mục đã khởi tạo nếu tiếp tục cùng đề tài. Tôn trọng cách tổ chức sẵn có và yêu cầu không lưu tệp. Không di chuyển thư mục cũ, không tự gom các tài liệu lân cận, không sửa bản gốc. Với bài trả trực tiếp trong chat, dùng mã bản trong phiên và nêu rõ nếu không có lịch sử lưu trên máy.

## Sáu nhóm tệp

| Mã | Nơi lưu | Nội dung |
|---|---|---|
| goc | 01-Ban-goc | Bản tác giả giao trước lần sửa đầu, bản mới do tác giả gửi bổ sung |
| nguon | 02-Tai-lieu-tham-khao | Danh mục nguồn, vị trí bằng chứng, tệp được phép lưu |
| nhap | 03-Ban-thao | Bản đầu, từng lần thay đổi nội dung, bản chờ bổ sung và bản khôi phục |
| kiem | 04-Bao-cao-kiem-chung | Bảng đối chiếu, ngoại lệ và giới hạn ứng với bản đang kiểm |
| doc | 05-Phan-bien | Từng phiếu đọc, lỗi, quyết định xử lý và mã bản tương ứng |
| giao | 06-Ban-hoan-thien | Bản đủ điều kiện giao sau kiểm chứng và bốn vai trò phản biện |

Lưu bản gốc trước khi sửa, lưu bản nháp trước khi chuyển cho người đọc, lưu bản mới sau sửa đổi có ý nghĩa. Nếu lời văn không đổi, dùng lại mã cũ cho các phiếu khác nhau. Dùng tệp làm việc riêng để sửa, tránh mở ghi trực tiếp vào tệp đã lưu. Tệp giao phải khớp bản vừa được duyệt. Nếu đổi định dạng, so lại nội dung, bảng và lời trích. Không đưa bản thiếu chứng cứ vào nhóm hoàn thiện. Chỉ dẫn đường dẫn đầu ra cần dùng, không tự đưa phiếu nội bộ vào bài.

## Thao tác của trợ lý

Dùng [công cụ quản lý phiên bản](../scripts/phien_ban.py) với Python 3.9 trở lên. Thay đường dẫn mẫu bằng đường dẫn thực. Mỗi lệnh tạo bản riêng, dùng mã nhận được từ công cụ để liên kết các lần sửa. Ví dụ dưới đây giả định đề tài mới, có tệp gốc và tệp đã biên tập.

```text
python "<skill>/scripts/phien_ban.py" "<đề tài>" init
python "<skill>/scripts/phien_ban.py" "<đề tài>" save goc "<bản gốc.docx>" --note "Bản tác giả cung cấp"
python "<skill>/scripts/phien_ban.py" "<đề tài>" save nhap "<bản sửa.docx>" --from goc/v0001 --note "Mục 2. Tách phương pháp đã làm và dự kiến theo xác nhận của tác giả"
python "<skill>/scripts/phien_ban.py" "<đề tài>" save doc "<phiếu đọc.md>" --from nhap/v0001 --note "Văn phong. Ghi rõ điểm cần sửa và cách xử lý trong phiếu"
python "<skill>/scripts/phien_ban.py" "<đề tài>" list
python "<skill>/scripts/phien_ban.py" "<đề tài>" restore nhap/v0001
```

Mỗi bản có tệp `thong-tin.json` ghi mã, bản liên quan, thời gian, tên tệp, nội dung thay đổi, lý do và mã kiểm tra SHA-256. Ghi rõ đoạn nào thay đổi, vì sao, lựa chọn đã duyệt nếu có. Có thể so hai bản lưu khi tác giả muốn xem chi tiết. Không ghi thông tin nhận diện của người tham gia vào nhật ký. Không nhân bản dữ liệu nhạy cảm khi chỉ cần dẫn vị trí tệp.

Từ 2.6.0, mở trực tiếp thư mục gốc. Lệnh `list` kiểm tra nội dung với mã đã lưu và lần theo chuỗi bản cha. Nếu thiếu bản cha, sai mã, tệp bị đổi hoặc liên kết tạo vòng, dừng khôi phục chuỗi đó, báo đúng mã và tìm bản sao còn toàn vẹn. Không tự sửa siêu dữ liệu. Khi báo bản chưa toàn vẹn, không dựa vào bản đó để khôi phục hoặc gửi. Lệnh `restore` chỉ dùng khi tác giả muốn khôi phục. Lệnh tạo bản **nháp mới**, giữ nguyên mọi bản cũ. Việc khôi phục không tự động phê duyệt nội dung. Đầu mối kiểm tra điều kiện học thuật và quyền trước khi gọi công cụ.

Nếu thiếu Python, dùng chức năng tệp sẵn có để lưu bản mới kèm mã và nhật ký tương đương, không ghi đè. Nếu không thể lưu, báo rõ phần chưa lưu, không tuyên bố đã sao lưu. Không đưa tệp đề tài hoặc hồ sơ tác giả vào gói cài đặt.

## Kiểm hồ sơ từ 2.6.1

Không thay đổi cách đọc sáu nhóm cũ. Lệnh lưu giao cần --from nhap/vNNNN và --approval trỏ tới hồ sơ JSON cục bộ. Chạy check-release trước, rồi đối chiếu quyền với tác giả. Nếu chưa đủ điều kiện hoặc thiếu jsonschema hỗ trợ Draft 2020-12 thì giữ nháp. Không chép tay sang nhóm hoàn thiện để bỏ qua bước này.

    python -B scripts/phien_ban.py "<đề tài>" check-release nhap/v0001 --approval "<hồ sơ.json>"
    python -B scripts/phien_ban.py "<đề tài>" save giao "<tệp đã duyệt>" --from nhap/v0001 --approval "<hồ sơ.json>" --note "<lý do>"

Hồ sơ phiên bản 0.1 dùng các trường sau. Có thể xem tệp mẫu examples/phase61-check.json trong bộ nguồn.

- version, folder, parent và sha256 ghi phiên bản, tên thư mục đề tài, mã bản nháp và SHA-256 của tệp. brief là yêu cầu đã xác nhận, khớp mã quyết định. Không dùng quyết định này làm quyền lưu.
- verification ghi mode, project, brief, draft, sha256, report là mã báo cáo, evidence là danh sách mã bằng chứng. exceptions và manual_review phải là danh sách trống sau khi thực sự xử lý. Lưu báo cáo và minh chứng riêng theo quyền. Không xóa điểm chờ để qua kiểm.
- reviews gồm bốn bộ request, receipt, sha256 theo thứ tự văn phong, phương pháp, bằng chứng, tổng thể. Chọn các phiếu đạt có hiệu lực. Hồ sơ tự động chỉ hỗ trợ bốn phiếu gắn với cùng tệp, cùng bằng chứng, đúng scope và limitations của brief. Giữ lịch sử sửa riêng, không gán lại mã cho phiếu cũ. Nếu một phiếu thuộc bản khác, chưa dùng đường lưu tự động này.
- permission ghi mode, project, brief, draft, sha256, by, decision và action. Trong mô phỏng chỉ dùng check_only, các phiếu mang đích draft_only. Khi có quyết định thật cho đúng tệp mới dùng live, by là academic_user, action là save_final, các phiếu có đích final. Không chuyển hồ sơ thử thành hồ sơ thật.
- Chỉ lưu bảng quyết định đã loại thông tin nhận diện. Khi lưu giao, hồ sơ được lưu cùng siêu dữ liệu. Công cụ đối chiếu nội dung và mã tham chiếu, không xác thực danh tính, không tự đọc báo cáo ngoài, không gửi hay công bố tệp. Đầu mối phải kiểm tra các bằng chứng đó riêng.

## Ràng buộc báo cáo từ 2.6.3

Khi lưu giao, verification.report phải trỏ tới bản kiem/vNNNN đã được lưu dưới cùng bản cha nhap/vNNNN. Tệp JSON báo cáo gồm mode, project, brief, draft, sha256, evidence, exceptions, manual_review khớp phiếu và các trường kiểm chứng theo nhận định bên dưới. Công cụ đọc lại bản cha, nội dung và dấu kiểm đã lưu. Thiếu tệp, tệp đã đổi, sai bản cha hoặc khác phạm vi thì dừng. Không khai mã thay cho báo cáo. Đây là kiểm tra liên kết, đầu mối vẫn phải đọc báo cáo và xác minh thẩm quyền.

Duy nhất mẫu SIM-E01 cũ ở chế độ simulation có thể xem lại mà không cần tệp báo cáo. Kết quả báo report_bound=false và không cho lưu giao.


## Giao bản từ hồ sơ 1.1

Khi bản viết đã gắn hồ sơ đề tài, lấy kết quả project handoff ở Yen Assistant ngay trước lúc kiểm. Lưu nguyên report dưới bản nháp đang xét, dùng verification kèm mã report là kiem/vNNNN và bốn reviews đúng như được chuyển. Giữ nguyên mọi trường, đặc biệt basis, output và claims. Cung cấp riêng brief đã xác nhận và permission phù hợp. Thêm --research-root THƯ_MỤC_TUYỆT_ĐỐI vào check-release và save giao. Không đổi sang luồng độc lập nếu thiếu căn cứ hay hồ sơ đã đổi. Tệp report, bản cha, nội dung, dữ liệu, phiên đọc hay quyền khác phải dừng.

Bài độc lập không gắn hồ sơ cần cùng cấu trúc kiểm chứng. Chỉ khi đó dùng output là null, basis là SHA-256 của bảng căn cứ đã chốt. Trong verification và report ghi cùng claims ánh xạ từng mã nhận định đến từng mã nguồn hoặc bảng và vị trí. Report có thêm findings, mỗi phần tử gồm claim, status, links và note. Chỉ nhận verified với links đúng mọi vị trí của claim và note mô tả kết quả đã đối chiếu. Kiểm bằng tay độ phủ và dấu căn cứ cho bài độc lập. Báo cáo cũ dạng văn bản tự do chỉ dùng lại trong mô phỏng tương thích, không dùng để lưu bản thực địa.
