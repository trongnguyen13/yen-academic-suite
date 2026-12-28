# Core 0.13.1 · hướng dẫn chạy

Bản cài chứa `scripts/yen.py`, `scripts/yencore.py`, ba lược đồ và các mẫu giả lập. Trong cây nguồn của bộ phát triển, dùng `core/scripts/yen.py` từ gốc dự án. Thay `<cli>` bằng đường dẫn tuyệt đối tới tệp tương ứng. Dùng Python 3.9+ và jsonschema hỗ trợ Draft 2020-12 cho phần hợp đồng. Không cài gói tự động hoặc lược bỏ kiểm tra nếu thiếu. Không cần mạng. Không dùng tệp hay thông tin thật làm dữ liệu mô phỏng.

## Thử nhanh, không giữ trạng thái

```text
python -B "<cli>" demo
python -B "<cli>" route verify
python -B "<cli>" route write --entry direct
python -B "<cli>" ratio 8 20
```

Trợ lý nhận diện ý định của người dùng và dùng `route` để đối chiếu lựa chọn. Các mã gồm verify, review, comment, write, rewrite, restore, literature, research, explore, write_review, methodology, statistics, survey, write_results, curriculum, teaching, assessment, slides và classroom. Lệnh ratio chỉ làm số học với một tần số và mẫu số nguyên, làm tròn đến hai chữ số thập phân. Không dùng cho trọng số hay tổng nhiều lựa chọn. Lệnh demo tự chạy trong thư mục tạm, sử dụng bốn phiếu mẫu tĩnh và xoá vùng thử sau khi xong.

## Thử một dự án có thể tiếp tục

Dùng thư mục thử riêng trên ổ cục bộ hỗ trợ liên kết cứng. Không dùng thư mục hồ sơ hoặc đề tài thật. Mọi đầu ra ở dạng JSON. Nếu lệnh lỗi, dừng bước đó. Không đổi trường trạng thái bằng tay. Ví dụ dưới đây dùng dự án mới, các số phiên bản chỉ áp dụng khi không có bước xen giữa.

```text
python -B "<cli>" --root "<thư mục thử>" --project DEMO01 new
python -B "<cli>" --root "<thư mục thử>" --project DEMO01 --rev 1 propose summary
python -B "<cli>" --root "<thư mục thử>" --project DEMO01 status
python -B "<cli>" --root "<thư mục thử>" --project DEMO01 --rev 2 confirm simulated_author B0002 <simulation_challenge>
python -B "<cli>" --root "<thư mục thử>" --project DEMO01 status --entry direct
python -B "<cli>" --root "<thư mục thử>" --project DEMO01 --rev 3 draft D01
python -B "<cli>" --root "<thư mục thử>" --project DEMO01 --rev 4 verify
python -B "<cli>" --root "<thư mục thử>" --project DEMO01 --rev 5 dispatch
python -B "<cli>" --root "<thư mục thử>" --project DEMO01 packet
python -B "<cli>" --root "<thư mục thử>" --project DEMO01 --rev 6 receive
```

- Chỉ dùng `simulated_author` trong thử nghiệm đã được phép. Lấy mã lượt, mã bản và revision từ phản hồi mới nhất. Mã này không chứng minh danh tính thật. Chọn `propose short` để thay đổi phạm vi thử, huỷ hiệu lực xác nhận cũ. Trạng thái sau xác nhận có `ask_again=false` cho cả hai điểm vào. Không mở đề tài mới để tiếp tục. `--entry direct` mô phỏng điểm vào trực tiếp, giữ nguyên đầu mối trực tiếp.
- `draft D01` hoặc `draft D02` chọn đoạn mẫu soạn sẵn. `verify` so mã tệp, phép tính và tham chiếu bảng mẫu. Không sử dụng kết quả này để chứng nhận một bài thật.
- `dispatch` cấp mã công việc, `packet` xuất yêu cầu và hai tư liệu trong danh sách cho phép. Trước khi chuyển, tự đọc trường tự do, không đưa phán quyết, lịch sử, phiếu trước, tệp trạng thái hoặc hồ sơ vào gói. Khi cần thử phiên thật và được phép, mở một subagent mới với ngữ cảnh trống, chỉ cấp gói, hướng dẫn đúng vai trò của yen-reviewer và lược đồ result. Nếu không tạo được phiên, nói rõ. Không tự nhận đã đọc độc lập.
- Lệnh `receive` nhận một đối tượng JSON UTF-8 qua đầu vào chuẩn, không phải tên tệp. Dùng đúng trường của lược đồ result, sao đúng mã từ request, gán session_id mới, target luôn draft_only. Ví dụ trong Python có thể dùng `subprocess.run(..., input=phieu_json.encode("utf-8"))`. Với PowerShell hãy bảo đảm dữ liệu gửi qua ống là UTF-8. Không có lệnh phê duyệt bản hoàn thiện.
- Kết quả `incomplete` cần kiểm tra lý do trước khi thử phiên mới. `revise` cần bản khác và kiểm lại. `pass` chuyển đến vai trò tiếp theo. Lặp `dispatch → packet → receive` theo revision mới nhất cho đến khi đã đọc văn phong, phương pháp, bằng chứng và tổng thể. Chỉ sau vai trò cuối mới đến `draft_only`. Lệnh `status` cho biết bước tiếp theo. Khi không lưu được, không thông báo đã lưu.

Trong bộ mẫu, D01 và D02 là hai bản trọn vẹn. Chuyển bản sẽ bắt đầu lại cả bốn vai trò vì không có bản kê phần sửa. Lịch sử phiếu cũ vẫn còn để chống trùng. Dùng vùng thử mới cho 0.6.0, giữ riêng trạng thái mô phỏng 0.2.0, 0.3.0, 0.4.0 và 0.5.0 với công cụ tương ứng.

Lệnh `route` mô tả kế hoạch chuẩn 2.6.15. Dùng `route write --writing 2.5` để thử đường quay lui. Kế hoạch không chứng minh đã cài skill hay đã có phê duyệt. Kiểm tra các tệp của bản cài trước khi thực hiện.

## Tài liệu và nghiên cứu

```text
python -B "<cli>" route literature
python -B "<cli>" route research --entry direct
python -B "<cli>" route explore
python -B "<cli>" route write_review
python -B "<cli>" explore
```

`route` chỉ cho biết thứ tự dự kiến. Lệnh `explore` chạy lại tìm kiếm trong kho giả lập và kiểm báo cáo trước khi đề xuất câu hỏi mô tả. Chỉ trả JSON, không tạo hồ sơ hay bản thảo. Với việc thật, dùng hướng dẫn chuyên môn tại hai skill cùng cấp, không chuyển tài liệu thật vào lệnh thử.

## Thiết kế và phân tích khảo sát

```text
python -B "<cli>" route methodology
python -B "<cli>" route statistics --entry direct
python -B "<cli>" route survey
python -B "<cli>" route write_results
python -B "<cli>" survey
```

Lệnh `survey` so hai mục tiêu và mã kho mẫu với kết quả của Yen Research, rà thiết kế P06, kiểm phiếu và tính mô tả B06. Cả hai bước đều dùng dữ liệu giả lập. Chưa có phê duyệt thu thập hay viết. Không nhập dữ liệu thật vào lệnh. Khi cần viết, dùng xác nhận của đúng tác giả trong quy trình Yen Writing.

Chạy riêng thống kê chỉ kiểm thiết kế và bảng. Lệnh tổng hợp trả thêm checked_scope=research_design_and_table sau khi so đề tài, câu hỏi và mục tiêu. Không tiếp tục với chủ đề còn version_check. Khi lưu giao qua Yen Writing, kiểm quyền lưu tách khỏi xác nhận phạm vi. Gói giả lập chỉ dùng check-release. Mọi gói đọc cần được sàng lọc trước khi gửi. Nếu người đọc đã thấy kết quả cũ, hủy lượt và thay phiên.

## Xử lý phiên hỏng và kiểm nguồn trong 7.1

Lệnh sources chạy lần kiểm đọc giả lập. Lệnh explore chỉ tái hiện lịch sử. survey và classroom đi qua kiểm phiên bản và quyền mô phỏng trước khi dùng nguồn. Không lệnh nào xác nhận quyền thật.

Khi không thể lấy lại phiếu hợp lệ, chạy lệnh sau với revision hiện tại, mã nhiệm vụ đang chờ và mã phiên thực tế đã cấp. Dùng lý do contaminated, invalid_receipt hoặc unavailable. Không nhập mã giả thay phiên thật.

    python -B "<cli>" --root "<thư mục thử>" --project DEMO01 --rev 7 discard R07 SESSION07 invalid_receipt

Đọc lại status, dùng dispatch với revision mới. Chỉ giao lại cùng vai trò cho phiên mới. Không phát lại mã đã loại. Từ chối phiếu đến muộn. Không tự đếm thêm lượt. Nếu đã có phiếu incomplete hợp lệ, nhận bằng receive theo quy trình cũ.

## Hồ sơ đề tài liên kết 9.1

Dùng cho bài báo mô phỏng DN-GDCN 2.0 và ALGV01. Sử dụng một thư mục riêng, có quyền lưu và ngoài thư mục cài. Chọn đúng cấu hình theo instrument trong kế hoạch. Với ALGV01, phân biệt lượt chọn với người trả lời. Đầu vào CSV, Excel, --plan, --roles, --article và --checks theo references/khao-sat.md. Nếu muốn tạo bản sao đầy đủ của bản thảo, phải có quyền và thêm --annotate. Khi không có quyền lưu các đầu ra thì chỉ hướng dẫn quy trình.

~~~text
<cli> dossier --csv GV=gv.csv --csv QL=ql.csv --article draft.md --checks checks.json --out v1
<cli> dossier --csv GV=gv2.csv --csv QL=ql.csv --article draft.md --checks checks.json --previous v1/dossier.json --out v2
<cli> dependencies v2/dossier.json SLIDE4
<cli> dependencies v2/dossier.json GV.GH21.B03_C --impact
~~~

Hồ sơ dùng phiên bản tách riêng và ghép theo dấu bản trước. Không sửa trực tiếp tệp đã chốt. Lệnh dependencies kiểm lại danh sách tệp của chính bản được đọc. Dấu băm phát hiện thay đổi, không xác thực tác giả. Sơ đồ dùng quan hệ phụ thuộc đã khai, không kết luận mọi thay đổi ngữ nghĩa. Tệp --previous ở đây là dossier.json, khác report.json của pipeline. Không chuyển đổi hay ghi đè hồ sơ project 1.2. Có thể dùng project riêng để xử lý biên bản và bốn lượt đọc. Hồ sơ mới không tự tính các lượt ấy.

CATALOG mặc định có hai phiếu quy tắc được đọc đầy đủ, đều giả lập, không phải tài liệu khoa học. --catalog nhận danh mục mô phỏng 0.5 cùng đề tài, cùng scope với cấu hình S90 (MOC, TC) hoặc AL90 (PRESS, COPE). Chốt quyền dùng và phiên bản trước khi nhập. Bản đầu kiểm đường đi. Khi lập bản mới, giữ cùng kế hoạch. Nếu nguồn bị thu hồi, dừng sử dụng cả các sản phẩm trước phụ thuộc nguồn, không lấy tệp cũ thay thế.

Mở index.html nội bộ, kiểm từng dòng và cảnh báo. Tài liệu người học chỉ gồm student.md và slides.html sau khi kiểm tra. Không chuyển dossier.json, index.html, phiếu chấm, ghi chú hay bài có chú thích cho học viên hoặc người đọc độc lập. Các lệnh chỉ tạo bản thử theo quy tắc. Không tự xác nhận quyền, phê duyệt nội dung, chấm điểm hoặc gửi đăng.

## Đối chiếu chéo và đọc lại học liệu

~~~text
<cli> dossier --plan plan.json --csv GV=gv.csv --xlsx gv.xlsx --json survey.json --article draft.md --checks checks.json --out v1
<cli> audit-materials v1/dossier.json --rubric copy.json --slides copy.html --student copy.md --article draft.md
<cli> pilot --study DEMO91 --instrument ALGV01
~~~

Dùng scripts/instruments.json để xem cấu trúc, chủ đề, quy tắc chọn nhiều, câu thử, hoạt động và mã gắn số. Với ALGV01 lấy structure, bổ sung project, mode simulation, product article và instrument ALGV01 để lập plan. Phiếu JSON phẳng chứa project, mode, instrument và groups, mỗi nhóm là danh sách dòng theo tên cột như CSV. Có thể dùng JSON khảo sát 0.6.1 của mẫu ALGV90 đúng thiết kế đã khóa. Không nhập JSON dữ liệu thật. Các nguồn phải khớp từng mã phiếu trên cột phân tích. Giữ X ngoài nhánh, trống khi thiếu, NONE đứng riêng. Không mã hóa trống bằng toàn số 0. GV.PEER.ratio là phân số theo người. GV.C1.PEER_ratio và GV.C1.PEER_pct tính trên tổng lượt kể cả NONE.

Hồ sơ 1.0 còn đọc được để truy vết. Khi đổi cấu hình, tạo mốc mới. Với 1.1, delta.impact là phạm vi phải rà, delta.actual là thay đổi ở nội dung đã đối chiếu, changed_files là thay đổi byte kể cả dấu phiên bản. LINE gồm dấu dòng và các trị số cần có. Kiểm tra tệp ngoài hồ sơ bằng audit-materials. Mọi khác biệt, kể cả biên tập chữ, đều phải đọc lại. Cần chạy lại dossier với bảng liên kết nếu thay bản thảo. Không khẳng định nội dung chưa gắn mã, ý nghĩa, giá trị thang đo, tính xác thực nguồn hoặc tính hiệu quả của biện pháp.

## Kiểm soát học thuật 9.1.1

Hồ sơ 1.2 vẫn đọc được mốc 1.0 và 1.1. Đổi cấu hình thì bắt đầu mốc mới. Danh mục dùng trong dossier phải đúng phiên bản mẫu được khóa. Khi có nguồn mới, dừng để kiểm tra quyền, nội dung và thiết kế tương ứng trước khi cập nhật cấu hình. Công cụ không tự nhận tài liệu khoa học thay cho tư liệu mô phỏng.

Mở academic.md và academic.json. Đọc questions.missing theo từng câu hỏi, sensitivity theo mẫu số và text_changes theo dòng cũ, mới. Ví dụ chi tiết chỉ liên kết với hai phiếu minh họa DN200 trong cấu hình. Kiểm tự động có giới hạn về cách viết, tổng, cách biểu diễn số, tham chiếu và từ ngữ nhân quả. Báo cả nhận định phủ định để người đọc xem ngữ cảnh. Không dùng manual_review để xác nhận đúng nghĩa.

Dùng pilot --study ALGV90 --instrument ALGV01 --check sheet.json --register index.json. Tệp chỉ mục có project, instrument và records. Ví dụ một bản ghi trong records là {"EV1":{"file":"thu.md","sha256":"...","lines":{"GV.C1":3}}}. Chỉ dùng văn bản khử định danh cùng thư mục. located xác nhận dòng tồn tại đúng bản, unverified báo phần chưa tra được, duplicate_codes báo dùng chung mã. Luôn đọc minh chứng thực tế. Không cấp quyền khảo sát tự động.
