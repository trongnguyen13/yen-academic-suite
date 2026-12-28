# Thử lại với kho giả lập

Chạy tại thư mục skill bằng Python 3.9 trở lên. [Kho thử](../examples/catalog.json) là các phiếu hư cấu cực ngắn. Mức đọc là nhãn mô phỏng của người lập kho. Không có tên tác giả, DOI hay công trình ngoài đời. Không dùng bất kỳ con số nào để viết kết quả nghiên cứu thật.

```text
python -B scripts/literature.py demo
python -B scripts/literature.py search
```

`demo` đọc kho kèm gói. `search` nhận qua đầu vào chuẩn một JSON UTF-8 cùng cấu trúc. Không có kết nối mạng. Công cụ [literature.py](../scripts/literature.py) so chuỗi có dấu trong nhan đề, chuẩn hóa Unicode, khoảng trắng và chữ hoa. Chỉ cần một cụm trong mỗi nhóm, phải khớp đủ các nhóm. Năm đầu và cuối đều được tính. Mã ngôn ngữ phải khớp.

- Sao chép mẫu vào vùng thử riêng nếu cần thay đổi. Chỉ dùng dữ liệu giả. Mã `project`, `catalog`, `scope.id`, chủ đề, truy vấn, công trình và bản ghi dùng chữ hoa, số, gạch ngang hoặc gạch dưới, bắt đầu bằng chữ cái. Đổi mã phạm vi khi thay câu hỏi hoặc tiêu chí. Ghi phiên bản kho mới khi thay tập nguồn.
- `decision` gồm include, pending, exclude, retracted. Người lập kho gán các nhãn này sau khi sàng lọc. `access` gồm metadata, abstract, partial, full. Bản chỉ nhận diện không có bằng chứng kết quả. Từng mục `passages` cần chủ đề, nhận xét đã mã hóa, vị trí và đoạn đối chiếu.
- Nhật ký giữ mọi lần tìm kể cả không khớp. `appearances` đếm số lần xuất hiện. `unique_hits` loại bản ghi lặp qua các lần tìm. Trong số bản đủ điều kiện cùng mã công trình, ưu tiên toàn văn, phần trích, tóm tắt rồi năm mới hơn và mã lớn hơn nếu vẫn hòa. Nếu một bản cùng mã bị rút, toàn nhóm chờ kiểm lại. Đây là quy ước thận trọng của mô phỏng. Đọc đối chiếu các bản trước khi áp dụng cho công việc thật.
- Bảng `inventory` giữ mã, mức đọc, lý do, trạng thái và bản đại diện. Chỉ bản đại diện cung cấp `evidence`. Đối chiếu nguyên văn trong kho khi cần. `fingerprint` là mã SHA-256 của dữ liệu JSON chuẩn hóa, chỉ dùng để phát hiện thay đổi. Khi chuyển bước, giữ riêng kho đã giao và kết quả tìm tương ứng để tái lập.
- Trong mẫu, hai bản A1, A2 thuộc W1. Ghi nhận nhóm B không nêu áp lực trong câu trả lời mở khác với kết luận họ không chịu áp lực. Việc đề nghị đồng nghiệp giúp đỡ chỉ xuất hiện trong tóm tắt C1. Cần đọc toàn văn trước khi diễn giải thêm.

## Đối chiếu phiên bản

Gộp ở cấp công trình để đếm. Đọc thêm version_evidence để truy từng đoạn được chọn, gồm cả phiên bản phụ, mã bản, mức tiếp cận và vị trí. version_alerts nêu các chủ đề hoặc nhãn quan sát khác nhau. version_comparisons nhắc so nội dung khác lời dù nhãn trùng. Không lấy phát hiện riêng của tóm tắt làm kết quả đã đọc trong toàn văn. Các bản bị rút, bị loại hoặc chưa đọc không được nâng thành bằng chứng.

## Hiệu lực nguồn 0.1

Chạy python -B scripts/literature.py sources-packet để lấy gói thử. Lệnh check-sources đọc gói qua đầu vào chuẩn. Lệnh sources chạy mẫu. snapshot là kho cũ, current là kho cập nhật hoặc null, as_of là ngày giả lập, online là trạng thái giả lập, không thực hiện truy cập mạng. Mỗi quyền ghi mã bản, dấu kiểm phiên bản, ngày đã kiểm và ngày hết hiệu lực, trạng thái và permissions riêng. Muốn ghi hoặc chia sẻ cần cả quyền đọc và quyền tương ứng trong bộ thử. Không suy ra quyền thực tế.

Xem blocked ở cấp kho và reasons theo bản. Trạng thái hold yêu cầu dừng sử dụng lại. Mất mạng, không có trạng thái mới, bản thay đổi, bị rút, hết hạn hoặc mất quyền đều không đủ điều kiện. Giữ dấu vết lịch sử theo quyền hiện có. Không tự ghi đè bản, khôi phục quyền hoặc đồng bộ.
