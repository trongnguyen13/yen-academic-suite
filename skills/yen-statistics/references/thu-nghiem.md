# Tính lại từ bảng B06

Chạy ở thư mục skill, dùng Python 3.9 trở lên. [Công cụ](../scripts/yenstats.py) chỉ đọc [12 phiếu giả lập](../examples/responses.json) và thiết kế mẫu kèm gói. Không đưa tệp tác giả hoặc thông tin cá nhân vào các lệnh thử.

```text
python -B scripts/yenstats.py demo
python -B scripts/yenstats.py packet
python -B scripts/yenstats.py analyze
```

`packet` xuất JSON mẫu. `analyze` nhận JSON UTF-8 qua đầu vào chuẩn. Cần `mode=simulation`, mã đề tài `project`, phạm vi `scope`, thiết kế `design`, phiếu `review` từ Yen Methodology và bảng `data`. Mỗi lần tính đều đối chiếu phiếu với thiết kế và mã thiết kế với bảng. Khi phát hiện lỗi, đối chiếu dữ liệu trước khi tính lại, không thay mã để bỏ qua cảnh báo.

Một dòng tương ứng một người giả lập. Mã dòng dạng R01, R02… dùng để lần lại con số trong phép thử. `null` là ô trống. Mọi cột phải hiện diện. Với câu nhiều lựa chọn, dùng danh sách mã không lặp. Không dùng danh sách rỗng để ngầm thay cho không có lựa chọn nào. Không đặt NONE cùng phương án khác.

| Trường đầu ra | Cách kiểm |
|---|---|
| source | Đúng đề tài, phạm vi, kế hoạch, công cụ, bảng và cột |
| rows.valid, rows.missing | Những người đủ điều kiện đã trả lời hợp lệ và những người đủ điều kiện nhưng bỏ trống |
| rows.skipped, rows.unknown | Không thuộc nhánh và chưa biết có thuộc nhánh do thiếu câu lọc |
| eligible, denominator | Số đủ điều kiện và số thực được dùng làm mẫu số |
| frequencies | Mã phương án, nhãn, danh sách dòng, số người chọn, mẫu số và phần trăm |
| summary | Chỉ dùng cho số đếm, kèm tổng và tổng bình phương để tính lại |
| formulas, limits | Phép tính, cách làm tròn và điều không được suy ra |

Đọc trường phần trăm theo đơn vị %, số thập phân dùng dấu chấm trong JSON. Mẫu số bằng 0 cho kết quả null, không phải tỷ lệ 0%. Không tính độ lệch chuẩn mẫu khi dưới hai quan sát. Không dùng số lượt chọn làm mẫu số của tỷ lệ theo người. Không cộng điểm L1 và C1.

Bộ thử giới hạn ở dữ liệu cắt ngang giả lập, một dòng cho mỗi người, không trọng số, số đếm nguyên, điểm nguyên có trần, thứ bậc và nhiều lựa chọn. Các kiểm định, phân tích thang đo, số liệu lặp, phân cụm hoặc có trọng số cần thiết kế và công cụ phù hợp riêng. Mã kiểm tra chỉ giúp đối chiếu phiên bản, không chứng minh nguồn gốc hay quyền truy cập.

## Kiểm trước khi tính

Sau khi kiểm cấu trúc, rà toàn bảng trước khi tính. Trả tổng số vi phạm và tối đa 100 vị trí đầu theo mã dòng/câu. Dừng nếu sai nhánh, thiếu điều kiện mà vẫn có trả lời, sai mã hoặc vượt miền. Điểm nguyên score chỉ được lập phân bố theo điểm quan sát. Không suy ra thang khoảng.

checked_scope=design_and_table_only chỉ xác nhận phạm vi đối chiếu nội bộ. Để thử cả liên kết với giai đoạn xác định câu hỏi, chạy survey của Yen Assistant và xem checked_scope ở cấp ngoài. Khi làm việc thật, kiểm cả yêu cầu đầu kỳ, đối tượng, câu chữ, thời hạn và cách chọn mẫu.
