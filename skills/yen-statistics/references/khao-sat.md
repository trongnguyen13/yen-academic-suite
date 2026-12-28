# Từ dữ liệu khảo sát đến công trình khoa học

Tách kế hoạch, kiểm tra dữ liệu, đối chiếu bản viết và quyết định giao bản. Không hỏi lại điều tác giả đã chốt. Không được tự coi việc người dùng gửi tệp là phê duyệt nghiên cứu, cho phép chuyển dữ liệu ra ngoài hay xác nhận bài viết. Mọi xử lý tệp dưới đây chạy cục bộ. Không có tài liệu nghiên cứu hoặc phiếu thật trong gói cài.

## Cách yêu cầu bằng tiếng Việt

- “Dùng $yen-assistant kiểm tra hai bảng phiếu khảo sát, cho tôi biết dòng nào cần rà và lý do. Chưa viết bài.”
- “Đối chiếu dữ liệu Excel với hai CSV. Cho tôi xem phân bố từng mức, mẫu số và các trường hợp bị loại.”
- “Dùng $yen-assistant so với lần phân tích trước, chỉ ra bảng, nhận định và trang chiếu cần xem lại.”
- “Chuẩn bị bài báo mô tả từ kết quả đã rà, tóm tắt yêu cầu cho tôi xác nhận trước khi viết.”

## Quy trình

1. Chốt mã công trình, loại sản phẩm, thời kỳ, biến, đơn vị người hay lượt, cách chọn mẫu, nguồn, quyền và ý nghĩa thiếu dữ liệu. Tách người trả lời theo vai trò. Không ghép theo thứ tự. Chỉ nhận bảng mã hóa, định danh nghiên cứu thay cho họ tên. Không đặt định danh người, trường hay thông tin riêng trong tên biến, kế hoạch hoặc nội dung đầu ra.
2. Yen Methodology kiểm từng biến và phương án phân tích. Bản 8.9 hỗ trợ mô tả không trọng số trong khảo sát cắt ngang, phân bố từng mức, tỷ lệ theo nhóm, các cặp biến trên cùng hàng và A7 của DN-GDCN. Với mẫu cụm, trọng số, kiểm định, ước lượng suy luận, dữ liệu lặp, đánh giá độ tin cậy hay nhân quả, dừng ở phần mô tả phù hợp và xin thêm thiết kế chuyên biệt. Không tự chọn kiểm định hoặc tính trung bình chung cho các mục khác bản chất.
3. Yen Statistics nhập dữ liệu. Chọn nguồn CSV hoặc XLSX, hoặc cả hai để đối chiếu độc lập. Xem lỗi theo nhóm, dòng và cột. Dừng khi có lỗi. Tuyệt đối không ghi đè bản gốc. Làm việc trên bản sao mới sau khi được phép. Trả lại nguyên nhân, không tự thay câu trả lời. Kiểm danh mục, cách lấy mẫu, nhánh thiếu và số lượng người được mời riêng.
4. Đọc kết quả theo mẫu số từng biến. report.json giữ quy tắc, dấu SHA-256, phân bố và mã thống kê, không chứa danh sách người trả lời. tables.csv là bảng tổng hợp, writer.md là phiếu chuẩn bị bản thảo. Không dùng phiếu này làm minh chứng tác giả đã xác nhận. Với đầu ra thực địa, trước khi chia sẻ cần rà ô nhỏ và nguy cơ tái nhận diện. Mã băm chỉ phát hiện thay đổi, không xác thực nguồn.
5. Nếu cần viết, bàn giao theo route survey_article. Thống nhất câu hỏi và loại sản phẩm, tên cơ quan, độc giả, độ dài, thông tin tác giả, định dạng, yêu cầu nguồn và giới hạn còn thiếu. Yen Writing chờ đúng xác nhận. Giữ cách diễn đạt của tác giả và chỉ dựa trên bằng chứng. Với tham luận, nhấn trọng tâm và hàm ý phù hợp. Bài báo mô tả không bắt buộc đề xuất biện pháp. Luận văn giữ chuỗi lý luận đến biện pháp và phụ lục.
6. Sau khi viết, gắn mã các số liệu vào bảng đối chiếu. Yen Verifier kiểm lại mọi nhận định, cả phần diễn giải, trích dẫn, tài liệu và phụ lục. Bản đọc đánh dấu phục vụ đầu mối, không chuyển cho người đọc độc lập. Áp dụng bốn phiên theo thứ tự của Yen Writing. Không dùng kết quả pipeline thay báo cáo kiểm chứng từng nhận định. Không tự chuyển dữ liệu giả thành kết quả khảo sát thật.

## Chạy tại máy

Dùng Python của bản cài. Ví dụ PowerShell dưới đây giả định đang đứng trong thư mục dữ liệu mô phỏng. Thư mục đích phải mới. Cần chọn tệp thuộc đúng đề tài. Không có kế hoạch ngoài thì công cụ chỉ dùng mẫu DN-GDCN 2.0 ở chế độ mô phỏng.

~~~powershell
$k = "$HOME/.codex/skills/yen-assistant/scripts/yen.py"
python -B -X utf8 $k route survey_article
python -B -X utf8 $k pipeline --xlsx Du-lieu-mo-phong-200.xlsx --csv GV=work/MP-GV.csv --csv QL=work/MP-QL.csv --out lan01
python -B -X utf8 $k pipeline --csv GV=GV-moi.csv --csv QL=work/MP-QL.csv --previous lan01/report.json --article work/DN07.md --checks doi-chieu.json --out lan02
~~~

Gọi riêng Yen Statistics bằng scripts/survey_analysis.py với các tùy chọn giống pipeline, bỏ từ pipeline. Dùng scripts/survey_plan.py --example của Yen Methodology để xem cấu trúc kế hoạch. Dùng --plan ke-hoach.json để kiểm hoặc nhập thiết kế khác. Kế hoạch của dữ liệu thật phải khai live, có quyền xử lý và khử định danh được xác nhận rõ ràng trước khi thêm --authorized-deidentified. Cờ chỉ ghi nhận khai báo của người vận hành. Không tự gắn cờ. Định danh MP- và DEMO được dành cho thử nghiệm.

CSV dùng UTF-8, phân cách dấu phẩy. XLSX có trang đúng tên từng nhóm, tiêu đề nằm trong 20 hàng đầu. Không tính công thức, không nhận macro. Ô công thức trong cột sử dụng bị từ chối. Tối đa 10.000 hàng mỗi nhóm, 400 cột, 24 MB mỗi tệp. Mã phiếu duy nhất toàn đề tài bằng chữ Latin, số, gạch dưới hoặc gạch nối. Khi có hai định dạng, khớp theo mã, không cần cùng thứ tự. Chỉ so sánh cột được dùng, không so sánh công thức tổng hợp, câu tự do hay thông tin nền đã bỏ qua. Nếu sai cấu trúc, dừng với thông báo. Nếu lỗi từng phiếu, xem errors.csv, không sử dụng kết quả của lần chạy khác để lấp lỗi.

## Kế hoạch tối thiểu cho thiết kế khác

~~~json
{"project":"DEMO89","mode":"simulation","product":"conference","instrument":"EDU-01","question":"Tần suất tham gia hoạt động?","design":"cross_sectional","objective":"describe","period":"Bốn tuần","unit":"Phiếu","groups":{"SV":"SV"},"id":"ID","variables":{"F1":{"label":"Tần suất tham gia","domain":"Hoạt động","kind":"ordinal","valid":["1","2","3"],"positive":["3"],"exclude":["?"],"when":{}}},"pairs":{},"skip":"X","ignored":[]}
~~~

Với CSV, nhóm SV tương ứng --csv SV=tep.csv. Với XLSX, giá trị bên phải tên nhóm là tên trang tính. Mỗi cột phân tích phải có trong variables. Chọn binary, ordinal, nominal hoặc filter. valid là danh sách mã trong mẫu số, positive là các mã thuộc tử số, exclude là các mã khác ngoài mẫu số. Để trống tách riêng. when liên kết các điều kiện bằng phép và, ví dụ {"A5":["1"],"B22":["Đ"]}. Nếu ngoài nhánh, nhập mã skip. pairs ánh xạ tên bảng đến đúng hai biến trên cùng một phiếu. ignored chỉ dùng để khai cột không phân tích. Kế hoạch DN-GDCN giữ nguyên cấu trúc gốc và kiểm thêm cặp đếm A7, lựa chọn D1 và điều kiện đặc thù.

## Đối chiếu và tái lập

Tạo JSON --checks từ bảng mã đã rà. Ví dụ dưới dùng một dòng giả định. Thay plan_hash bằng dấu thực trong report.json, line là số dòng tính từ 1, gồm cả dòng trống. Giữ đúng văn bản của dòng và thay số cần kiểm bằng mã, không lấy kết quả tự động để sửa số đang sai. Dùng khóa facts trong report.json để chọn mã. outputs chỉ các sản phẩm phụ thuộc cần xem lại.

~~~json
{"project":"DN200","plan_hash":"THAY_BANG_DAU_THUC","lines":{"NX20":{"line":110,"pattern":"Có {{GV.B20.ratio}} phiếu giáo viên ở mức 4–5.","outputs":["BANG3","SLIDE_B20"]}}}
~~~

--article nhận Markdown hoặc TXT UTF-8, cần đúng bản làm việc và --checks. Chỉ thêm --annotate nếu có quyền tạo bản sao đầy đủ trong cùng vùng bảo mật. Khi đó article.html giữ nguyên câu chữ, đánh dấu dòng khớp và dòng cần rà, cho xem số tính lại. Không tự chỉnh bản Word hoặc PDF. Các dòng thay đổi bố cục cũng cần rà. Dùng --previous với report.json của cùng kế hoạch để xem delta, không dùng lại con số ngoài phạm vi. So sánh không thể nhận diện phụ thuộc chưa khai.

Các trạng thái fix_data, await_author, revise và manual_review lần lượt yêu cầu sửa dữ liệu, xác nhận trước viết, rà bản thảo và kiểm tra thủ công. Không trạng thái nào là phê duyệt gửi đăng.

## Bổ sung 8.9.1

Lệnh yen.py pilot --study DN200 --instrument DN-GDCN-2.0 tạo 15 mục thử. Lưu JSON UTF-8 riêng. Gắn mã bằng chứng vào evidence, trạng thái status gồm pending, revise hoặc documented. Gọi lại kèm --check FILE.json. Đối chiếu mã đề tài và phiên bản, không sửa câu hỏi trong mẫu đang kiểm. Mã minh chứng chỉ giúp tra cứu. Phải đọc bản gốc và xác nhận quyền trước thu thập. Dùng scripts/pilot.py trực tiếp ở Yen Research hoặc Yen Methodology. Lưu riêng câu trả lời về cách hiểu, phần cần sửa, người phụ trách và kết quả thử lại, không ghi danh tính trong danh mục.

DN200 chỉ là mẫu mô phỏng kỳ 1 năm 2026-2027 từ 2026-09-07 đến 2026-12-15, mã phiếu MP-GV- hoặc MP-QL-. Dự án DN-GDCN 2.0 khác cần thay project, mode, period và thêm collection, ví dụ {"semester":"1","year":"2026-2027","start":"2026-09-07","end":"2026-12-15"}. Chốt ngày đầu và hạn cuối theo đề tài. Thêm --roles KE.csv UTF-8 có tiêu đề ID,Group và từng mã phiếu đã khử nhận diện cùng GV hoặc QL từ bảng kê độc lập. Không tạo bảng kê bằng cách suy từ tệp trả lời. Không dùng hồ sơ cá nhân. Ngày CSV dùng YYYY-MM-DD. Excel nhận cả ngày dạng số hoặc mốc nửa đêm. So khớp 56 cột gồm kỳ, năm, ngày và số đếm. Nhóm cột ignored của kế hoạch cũ vẫn chứa các biến xử lý riêng này để đọc được kế hoạch trước. Không phân tích D1_khac, D2 hay tin công thức A7_x/n.

Khi có errors.csv, dừng và rà nguồn, gồm outside_window, wrong_period, role_mismatch. Khi có warnings.csv, chỉ dùng số liệu tạm. Giữ bản gốc riêng, lưu bản sao kèm quyết định, căn cứ và người duyệt. Phải làm rõ trước kết luận liên quan. A6 trống vẫn giữ cặp A7 hợp lệ, không suy ngược. Cặp 0/0 tính riêng. Độ nhạy thử theo hai biên có thể của bộ sinh DN200, không áp dụng cho thực địa. Chọn trước mô hình thiếu và kịch bản phù hợp riêng nếu có căn cứ.

Đối chiếu số trong từng câu với facts. Ví dụ {{GV.A7.median_pct}}, {{GV.GH05.both}}, {{GV.GH21.B03_C}}. Tạo bản liên kết trước khi thay dữ liệu, lưu kèm bản thảo. Dòng unlinked chỉ là gợi ý từ chữ số, gồm cả tiêu đề và nguồn. Đọc cả số viết bằng chữ, định nghĩa, nhận định định tính và dòng chưa khai. Dùng --previous của cùng dự án để xem cả changed, affected và manual_lines khi dữ liệu thay đổi. Khi chuyển từ 0.9.0, chạy lại mốc cũ bằng 0.9.1 trước khi so vì đã bổ sung trường và mã tính.
