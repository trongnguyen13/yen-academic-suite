# Đối chiếu cục bộ

Chạy từ thư mục skill bằng Python 3.9 trở lên. Lệnh không mở mạng, sửa bài hoặc lưu dữ liệu. `demo` dùng nguồn và nhật ký hư cấu.

```text
python -B scripts/verify.py demo
python -B scripts/verify.py ratio 8 20 45%
python -B scripts/verify.py audit
```

Với `audit`, truyền một đối tượng JSON UTF-8 qua đầu vào chuẩn. Ví dụ giả lập dưới đây có tỷ lệ lệch 5 điểm phần trăm. Không dùng tỷ lệ đơn cho mẫu có trọng số. Kiểm lại cả quy ước làm tròn và số phiếu hợp lệ.

```json
{
  "mode": "simulation", "project": "EXAMPLE", "draft": "D01",
  "references": ["TL01"],
  "claims": [
    {"id":"SO01","location":"Bảng A","kind":"ratio","count":8,"total":20,"claimed":"45%","weighted":false,"source":"E01, dòng Có"},
    {"id":"TR01","location":"Đoạn 1","kind":"quote","ref":"TL01","quoted":"đã trao đổi","excerpt":"Giáo viên đã trao đổi với gia đình.","source":"TL01, đoạn 2"},
    {"id":"NG01","location":"Đoạn 2","kind":"search","where":"Kho mẫu","query":"Tư liệu B","outcome":"unavailable"}
  ]
}
```

- Dùng mã 2–40 ký tự bắt đầu bằng chữ hoa, tiếp theo là chữ hoa, số, gạch ngang hoặc gạch dưới. `local` dành cho đầu vào cục bộ được phép, tách khỏi Core mô phỏng. Dùng null cho số đếm, mẫu số, trích đoạn hoặc vị trí nguồn bị thiếu.
- `citation` cần `ref`, chỉ so mã. `paraphrase` cần `ref` và có thể thêm `source`, luôn chờ người đọc kiểm nghĩa. So nguyên văn chỉ kiểm chuỗi trong đoạn được cung cấp. Báo thiếu mục, trùng mã và mục không dùng trong phạm vi nhập.
- Với `search`, chỉ ghi `no_match` nếu có nhật ký tìm thật với từ khóa và nơi tìm. `unavailable` dành cho thiếu quyền, thiếu truy cập. Trong trường hợp này có thể bỏ cả `query` và `where` khi chưa tìm. Máy không xác nhận tính trung thực của nhật ký.
- Đọc từng dòng `rows`, đối chiếu với nguồn. `counts` đếm dòng kiểm tra, `exceptions` giữ mã từng ngoại lệ, một mục có thể phát sinh nhiều dòng. Không suy rộng kết quả cho phần chưa nhập.

Từ Phase 6.1, trường wording cho biết khớp nguyên chuỗi, tương đương NFC, khác chữ hoặc thiếu bản đối chiếu. Trường meaning vẫn yêu cầu đọc ngữ cảnh, kể cả khi khớp chữ. Khi có dấu hiệu cắt mất phủ định hoặc giới hạn, mục vào cả exceptions và manual_review. Tỷ lệ ngoài miền trong audit tạo ngoại lệ tại dòng đó. Lệnh ratio riêng vẫn từ chối giá trị sai.

## Tỷ lệ nhiều lựa chọn

Trong audit, dùng kind là metric, id và location như các mục khác. column là toàn bộ cột kết quả mô phỏng do Yen Statistics trả, option là mã phương án, basis là people hoặc selections, places là số chữ số thập phân (mặc định 1). statement là câu chuẩn, chẳng hạn “5/7 = 71,4% theo người” hoặc “5/11 = 45,5% theo lượt chọn”. Công cụ tính lại từ cột và so cả đơn vị. Trường metric ghi lại vị trí, tử, mẫu và cách làm tròn. Nếu cách diễn đạt khác, đọc lại thủ công, không tự sửa câu của tác giả. Cột được giao vẫn phải đối chiếu bảng gốc.

Mục ratio đơn và citation chỉ khớp số học hoặc mã sẽ có scope tương ứng và chờ manual_review. Kể cả khi complete là true, không suy ra nguồn đã được xác thực hoặc bài được phê duyệt.
