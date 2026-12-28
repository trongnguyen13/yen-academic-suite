# Phase 9.0 · Một đề tài, ba nhóm công việc

Thay `<cli>` bằng `python -B -X utf8 skills/yen-assistant/scripts/yen.py` khi đứng tại thư mục kho. Đọc [quy tắc khảo sát](skills/yen-assistant/references/khao-sat.md) để chuẩn bị dữ liệu giả lập và tệp liên kết. Bản phát hành không kèm bài báo hay dữ liệu cá nhân.


Dành riêng cho bài báo mô phỏng DN-GDCN 2.0. Sử dụng một thư mục riêng, có quyền lưu và ngoài thư mục cài. Truy vấn chính là phân biệt ghi nhận và đối chiếu trên nhóm phiếu giáo viên. Đầu vào CSV, Excel, --plan, --roles, --article và --checks theo references/khao-sat.md. Nếu muốn tạo bản sao đầy đủ của bản thảo, phải có quyền và thêm --annotate. Khi không có quyền lưu các đầu ra thì chỉ hướng dẫn quy trình.

~~~text
<cli> dossier --csv GV=gv.csv --csv QL=ql.csv --article draft.md --checks checks.json --out v1
<cli> dossier --csv GV=gv2.csv --csv QL=ql.csv --article draft.md --checks checks.json --previous v1/dossier.json --out v2
<cli> dependencies v2/dossier.json SLIDE4
<cli> dependencies v2/dossier.json GV.GH21.B03_C --impact
~~~

Hồ sơ dùng phiên bản tách riêng và ghép theo dấu bản trước. Không sửa trực tiếp tệp đã chốt. Lệnh dependencies kiểm lại danh sách tệp của chính bản được đọc. Dấu băm phát hiện thay đổi, không xác thực tác giả. Sơ đồ dùng quan hệ phụ thuộc đã khai, không kết luận mọi thay đổi ngữ nghĩa. Tệp --previous ở đây là dossier.json, khác report.json của pipeline. Không chuyển đổi hay ghi đè hồ sơ project 1.2. Có thể dùng project riêng để xử lý biên bản và bốn lượt đọc. Hồ sơ mới không tự tính các lượt ấy.

CATALOG mặc định gồm hai phiếu quy tắc giả lập, không phải tài liệu khoa học. --catalog nhận danh mục mô phỏng 0.5 cùng đề tài, S90 với chủ đề MOC và TC. Chốt quyền dùng và phiên bản trước khi nhập. Bản đầu kiểm đường đi. Khi lập bản mới, giữ cùng kế hoạch. Nếu nguồn bị thu hồi, dừng sử dụng cả các sản phẩm trước phụ thuộc nguồn, không lấy tệp cũ thay thế.

Mở index.html nội bộ, kiểm từng dòng và cảnh báo. Tài liệu người học chỉ gồm student.md và slides.html sau khi kiểm tra. Không chuyển dossier.json, index.html, phiếu chấm, ghi chú hay bài có chú thích cho học viên hoặc người đọc độc lập. Các lệnh chỉ tạo bản thử theo quy tắc. Không tự xác nhận quyền, phê duyệt nội dung, chấm điểm hoặc gửi đăng.
