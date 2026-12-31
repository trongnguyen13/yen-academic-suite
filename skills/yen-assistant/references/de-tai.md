# Theo dõi đề tài qua nhiều phiên

Khi người dùng chỉ hỏi, dùng lệnh đọc. Khi họ yêu cầu lập hoặc cập nhật hồ sơ, chỉ ghi phần được phép vào thư mục đề tài riêng, ngoài bộ skill, hồ sơ cá nhân, kho mã và vùng đồng bộ công khai. Không tự sao chép dữ liệu định danh. Chỉ lưu căn cứ được phép, ưu tiên trích đoạn đã ẩn danh và bảng tổng hợp. Bản HTML chứa nội dung cục bộ, không tự chia sẻ. Phân biệt quyền lưu hồ sơ, quyền thu thập, phê duyệt đạo đức, xác nhận phạm vi viết và quyền giao bản cuối.

Ví dụ yêu cầu tự nhiên

- “Mở lại đề tài DN200, cho tôi biết đang vướng ở đâu.”
- “Nếu đổi B20 thì bảng và biện pháp nào cần xem lại? Chỉ xem trước.”
- “Truy nhận định này về bảng, biến, nguồn và trang rồi báo chỗ chưa đủ căn cứ.”

Để tìm hồ sơ theo tên và xem ba dòng tiến độ, dùng [hướng dẫn tiếp tục đề tài](cong-viec.md) trước khi yêu cầu mã. Chỉ tìm trong phạm vi được phép.

## Cách dùng

Chạy từ thư mục yen-assistant. Dùng đường dẫn tuyệt đối. Với lệnh ghi, chuyển một đối tượng JSON UTF-8 vào stdin. Đọc lại status và chọn đúng mã, không tự chọn đề tài gần nhất khi có nhiều đề tài. Hỏi thông tin còn thiếu. Giữ quy trình phỏng vấn và xác nhận của Yen Writing khi viết.

~~~powershell
$k = "$HOME/.codex/skills/yen-assistant/scripts/yen.py"
$d = "$HOME/Documents/DeTai"
python -B $k --root $d project list
python -B $k --root $d --project DN200 project status
python -B $k --root $d --project DN200 project matrix
python -B $k --root $d --project DN200 project trace NX20
python -B $k --root $d --project DN200 project impact B20
python -B $k --root $d --project DN200 project history
python -B $k --root $d --project DN200 project diff 1
python -B $k --root $d --project DN200 project report
~~~

report tạo ảnh chụp HTML theo số phiên bản, không ghi đè. Mở lại status để kiểm tra tệp hiện tại. Mỗi lần ghi sau init đặt --rev N trước project, N là revision vừa đọc. Gặp xung đột thì đọc lại trước khi sửa. Mỗi phiên bản là một tệp JSON, có liên kết băm để phát hiện sai lệch. Sao lưu nguyên thư mục research-MÃ, gồm assets. Không sửa tay lịch sử. Không có chữ ký số, không tự bảo vệ trước người có quyền ghi toàn thư mục.

## Dữ liệu đầu vào

Ví dụ project init

~~~json
{"title":"Thử quy trình","mode":"simulation","nodes":{"MT":{"kind":"goal","label":"Mô tả tần suất ghi nhận","parents":[],"locator":"Mở đầu, mục 2","file":""}}}
~~~

Mã gồm 2–32 ký tự chữ hoa Latin, số, gạch nối hoặc gạch dưới, bắt đầu bằng chữ. Chọn simulation hoặc live từ đầu. Không đổi chế độ. Mở hồ sơ khác cho nghiên cứu thực địa. Dùng mã mới cho mỗi nội dung độc lập. Mỗi mục có năm trường như MT. locator phải đủ tìm lại trang, đoạn, hàng hoặc ô. file là tên tương đối dưới research-MÃ/assets, dùng dấu /, tối đa 64 MiB mỗi tệp. Bắt buộc với source, data và output. Không đặt tên tệp theo người tham gia. Đối chiếu ý nghĩa từng liên kết bằng đọc thực chất.

| kind | Đầu vào trực tiếp | Trường thêm |
|---|---|---|
| goal | Không | |
| question | goal | |
| source | Không | level gồm metadata, abstract, excerpt hoặc full và permitted kiểu boolean |
| theory | question và source | |
| indicator | theory | construct nêu chính xác điều đo, scale gồm thang, thời điểm và điều kiện |
| data | indicator | column, origin trùng mode |
| table | data | basis nêu cách tính và mẫu số |
| claim | table hoặc source | |
| conclusion | claim | |
| measure | conclusion | |
| output | ít nhất một indicator, table, claim, conclusion hoặc measure, có thể thêm các loại khác trừ output | skill ghi đúng tên yen-… |

Gắn từng sản phẩm giảng dạy trực tiếp với mọi căn cứ nó sử dụng. Không khẳng định mọi liên kết đã được phát hiện tự động. Không dùng thông tin thư mục làm bằng chứng nội dung. Khi quyền bị rút, đặt permitted thành false ngay và xử lý bản lưu theo cam kết với chủ sở hữu.

- edit nhận {id,node,reason} để thêm hoặc thay một mục. node chỉ gồm trường đầu vào, không kèm owner, revision, sha256 hay instrument. retitle nhận {title,reason}. Dùng tên tệp mới khi đổi phiên bản. Trước khi sửa xem cả trace lẫn impact, kiểm tra các nhánh khác, kể cả phụ lục. Đổi nội hàm phải cập nhật construct hoặc scale, xem lại lý luận, thử lại phiếu và lấy số liệu phù hợp.
- recheck nhận {items:{MÃ:"Cách đã rà và kết quả"}} theo thứ tự từ căn cứ đến sản phẩm. Chỉ làm sau đối chiếu thực sự. Không gỡ lỗi thiếu tệp, sai phép đo hay nguồn bị rút bằng lời giải thích. Khi sửa bản thảo, báo cáo kiểm chứng hay căn cứ của chính bản đó, phải kiểm chứng và đọc lại đủ bốn lượt. Sửa ngoài nhánh chỉ đánh dấu các mục liên quan. blocked gồm cả hồ sơ, blocking_current chỉ gồm những mục đang cản sản phẩm đã gắn. Không dùng kết quả của một sản phẩm cho sản phẩm khác.
- Với luận văn đủ chuỗi, chạy project basis MÃ_SẢN_PHẨM. Yen Verifier đối chiếu đúng tài liệu và tính lại số liệu. Lập báo cáo JSON giữ nguyên mọi trường basis trả về, thêm brief, draft, findings (một kết quả có cấu trúc cho mỗi mã trong claims theo hướng dẫn dưới đây), exceptions và manual_review (hai danh sách vướng mắc). Đăng ký tệp báo cáo dưới dạng source riêng, level full. Đừng gắn nó vào nhánh nội dung. Chưa xử lý hết thì dừng ở bản nháp.
- bind nhận {output,draft,brief,scope,restrictions,evidence,verification}. Dùng mã mới cho draft, mã báo cáo cho verification và đúng danh sách evidence đã sắp của basis. Dạng bài ngắn thiếu chuỗi dùng quy trình riêng của Yen Writing. Không tạo biện pháp giả để đủ điều kiện.
- Theo quy trình Yen Reviewer, kiểm tra gói tư liệu trước khi giao từng phiên độc lập. Không gửi lịch sử, ý kiến, gợi ý hay danh tính. receive nhận {request,receipt,sha256,locations}. Dùng hai schema review và result, băm tệp bản thảo, mảng mã tương ứng từng lỗi (rỗng khi đạt). Bốn phiên mới lần lượt đọc văn phong, phương pháp, bằng chứng, tổng thể. Phiếu thiếu phải đọc lại. Gợi ý focus phục vụ đầu mối sắp việc, không thay lượt đọc. Lỗi cùng mã, vị trí và lý do sau chuẩn hóa được gom lại, mọi hướng sửa được giữ lại, mức độ theo hậu quả cần người phụ trách xem xét. Sau sửa và rà mục, resolve nhận {issue,correction}. Gắn bản mới và đọc lại đủ lượt.
- simulation luôn chỉ là mô phỏng. fieldwork là hồ sơ thực địa chưa đăng ký dữ liệu. needs_evidence còn việc phải bổ sung. ready_for_review chỉ để trình người có thẩm quyền xem xét. Công cụ kiểm tra liên kết và phiếu đã khai, không chứng minh có người đọc độc lập, nguồn đúng hay dữ liệu có thật. Luôn áp dụng điều kiện giao bản của Yen Writing riêng.


## Bổ sung từ Phase 8.8.1

### Kiểm chứng và chuyển bản

Hồ sơ 1.0 vẫn đọc được. Chỉ ghi 1.2 khi thêm phiên bản mới. Giữ nguyên lịch sử và các tệp cũ. Cần gắn lại bản cũ bằng báo cáo theo mã và bốn phiếu hợp lệ trước khi trình duyệt.

1. Rà lại danh sách nhận định kể cả ở tóm tắt, phụ lục và bảng. Mỗi nhận định cần có mã claim trong nhánh sản phẩm, mỗi căn cứ trực tiếp cần mã nguồn hoặc bảng và locator đủ chính xác. Công cụ không tự phát hiện nhận định chưa khai.
2. Giữ nguyên kết quả project basis MÃ, gồm cả output, basis và claims. Ví dụ với claims là {"NX":{"BT":"tr. 2"}}, một dòng findings hợp lệ có dạng {"claim":"NX","status":"verified","links":{"BT":"tr. 2"},"note":"Đã đối chiếu tử số 2 và mẫu số 3 ở cột B20."}. Luôn ghi kết quả thực tế. Nếu còn vướng, dùng pending, insufficient hoặc contradicted và ghi vào exceptions hoặc manual_review. Không đổi nhãn hoặc sửa lời nhận xét chỉ để qua kiểm tra. Khi nghi mâu thuẫn, kiểm lại bằng chứng. Lưu báo cáo JSON UTF-8, không kèm BOM.
3. Khi receive, có thể thêm impacts theo đúng thứ tự lỗi, gồm minor, major hay critical. Lỗi làm đổi kết luận, sai mẫu số, vi phạm đạo đức phải ghi critical dù ai phát hiện. Trường hợp khó phân loại cần người phụ trách xem xét. Mọi lỗi cần sửa đều chặn giao.
4. Đủ bốn lượt, dùng project handoff tại máy. Chỉ đầu mối được nhận gói này. Chuyển nguyên report vào bản kiem của Yen Writing, giữ verification và reviews, bổ sung mã verification.report do Yen Writing cấp. Không gửi gói này cho người đọc. Dùng --research-root với đường dẫn tuyệt đối tới cùng thư mục --root khi check-release hoặc save giao. Từng lần đều kiểm lại hồ sơ hiện hành. Chưa có xác nhận hoặc quyền riêng cho bản cuối thì dừng.

### Tính lại bảng tần suất

Ghi kết quả gốc bằng project recalculate trước khi bắt đầu sửa. Sau khi đổi dữ liệu hoặc quy tắc, rà chỉ báo và dữ liệu trước. Với mỗi bảng đang chờ, chạy lại recalculate rồi mới dùng recheck. Ví dụ đầu vào cho một bảng có một cột DL, minh họa 2 trên 3 phiếu.

~~~json
{"table":"BT","series":[{"data":"DL","positive":["4","5"],"eligible":["1","2","3","4","5"],"excluded":["K",""],"count":2,"total":3}]}
~~~

Mỗi mã dữ liệu cha cần một dòng series. Dùng tệp CSV UTF-8 riêng đã mã hóa, có tên cột duy nhất. positive là tập mã tính tử số, eligible xác định mẫu số, excluded phải khai đủ mã còn lại gồm cả trống nếu có. Nhập số liệu đã tính độc lập vào count và total. Lệnh đọc lại đúng tệp đã đăng ký và lưu quy tắc, số bị loại, kết quả, dấu tệp và phiên bản. Mở matrix hoặc history để xem. Có thể đọc lại kết quả trong report mới.

Chỉ hỗ trợ tỷ lệ đếm không trọng số theo một cột trong mỗi nhóm. Không dùng cho phân tích ghép cặp, điểm thang đo, dữ liệu cá nhân chưa khử định danh hoặc phép tính phức tạp. Với trường hợp ngoài phạm vi, giữ cảnh báo và báo rõ giới hạn. Nếu chưa có lần chạy gốc hoặc kết quả khác, cần cập nhật tệp sản phẩm. Nếu kết quả và quy tắc không đổi, có thể giữ tệp sau khi đối chiếu lại nội dung. Mọi thay đổi liên quan vẫn cần gắn bản mới, kiểm chứng và bốn lượt đọc. Không suy từ tệp đã đổi rằng tác giả đã sửa đúng nội dung.


## Loại công trình từ 8.9

Có thể thêm trường product ở cấp ngoài của init. Giá trị article cho bài báo và conference cho tham luận cần đủ mục tiêu, câu hỏi, nguồn, lý luận, chỉ báo, dữ liệu, bảng, nhận định và kết luận trong nhánh dẫn tới sản phẩm. Biện pháp chỉ thêm khi phù hợp. Giá trị thesis vẫn cần có biện pháp. Hồ sơ 1.0, 1.1 và init không khai product tiếp tục theo luồng luận văn để giữ điều kiện cũ. Không ghi đè hoặc hạ điều kiện của hồ sơ đã lập. Với sản phẩm khác, lập hồ sơ mới và xác nhận phạm vi riêng.

Đọc khao-sat.md để kiểm tra tệp nhập. Đối chiếu biến, dấu tệp, mục tiêu và sản phẩm rồi đăng ký đúng các tệp được phép. pipeline không tự ghi vào hồ sơ đề tài. Không dùng kết quả khớp dòng thay cho kiểm chứng hoặc phản biện.
