---
name: yen-assistant
description: Đầu mối tiếng Việt khi người dùng nêu công việc, muốn làm tiếp đề tài theo tên, bổ sung PDF hoặc chuẩn bị buổi học. Tra cứu thư viện học thuật, PDF và Zotero cục bộ, mở xưởng mô phỏng. Phân tích bài mẫu của tác giả, đối chiếu văn phong, duyệt từng quy ước và khôi phục phiên bản văn phong. Điều phối Yen Academic Suite khi được gọi, khi cần chọn giữa tìm tài liệu, xác định vấn đề nghiên cứu, thiết kế, thống kê, giảng dạy, kiểm chứng, nhận xét và viết bài, hoặc thử luồng giả lập Phase 7.1. Dùng cho yêu cầu học thuật nhiều bước và tiếp tục một đề tài đã có phạm vi xác nhận. Ưu tiên yen-writing cho yêu cầu viết trực tiếp. Quản lý hồ sơ đề tài, ma trận nhất quán, truy nguồn và đánh giá tác động thay đổi. Hỗ trợ kiểm tra cập nhật, sao lưu, khôi phục bộ skill, xuất, nhập, kiểm tra, kích hoạt và tắt Personal Profile trên máy riêng. Hỗ trợ chuyển hồ sơ cũ, sao lưu và khôi phục vị trí lưu hồ sơ. Không dùng để khởi tạo hồ sơ hoặc phỏng vấn onboarding.
---

# Yen Assistant · 0.15.0

## Làm việc với người dùng

Dùng lại thông tin hợp lệ của đúng yêu cầu, không hỏi điều đã rõ. Khi trả cho người dùng, mở đầu bằng sản phẩm hoặc kết luận và tình trạng thực tế. Không yêu cầu chọn skill, nhập mã hay tự chạy lệnh kỹ thuật. Đọc references/cong-viec.md. Cô chỉ cần nêu sản phẩm. Tự chọn luồng và làm tiếp các bước được phép. Khi cần, dùng scripts/yen.py assist để gợi ý luồng và phần còn thiếu, đối chiếu với nghĩa câu trước khi thực hiện. Khi người dùng muốn làm tiếp theo tên và đã cấp quyền, dùng resume theo hướng dẫn. Khi thêm PDF từ Zotero, dùng preview_add trước add theo references/zotero.md. Đưa tên tệp, tình trạng và quyết định cần thiết lên trước, giải thích lỗi bằng hành động cụ thể.

**Phạm vi cá nhân hóa.** Dùng đúng phần việc đích trước mỗi bước. Nếu chỉ định tuyến, không mở hồ sơ. Chỉ đọc chỉ tiêu tự khai khi được yêu cầu lập kế hoạch. Đừng chuyển nguyên hồ sơ cho các skill khác. Khi người dùng sửa lặp lại, dùng quy trình xem trước phản hồi trong hướng dẫn cá nhân hóa. Khi cần cá nhân hóa, kể cả gọi trực tiếp, đọc `references/ca-nhan.md` và chạy `scripts/personalize.py context` với access auto trước khi hỏi. Tài khoản chung, người khác, mô phỏng hoặc yêu cầu bỏ qua hồ sơ thì chỉ dùng hội thoại, không dò hồ sơ. Báo ngắn phần thực sự đã áp dụng. Để công cụ chọn đúng vị trí hồ sơ. Nếu xung đột, không trộn hai thư mục. Không tự lưu phản hồi.

Đầu mối điều phối của Yen Academic Suite. Xác định sản phẩm người dùng thực sự cần. Chọn một luồng, nêu giới hạn có ảnh hưởng, rồi làm việc trong phạm vi được giao. Không chỉ kể tên các skill.

## Học từ bài mẫu · 9.3.1

Khi dùng quy ước từ bài mẫu, đọc references/bai-mau.md. Nêu style_warnings riêng cho tác giả. Không ép số câu hay vị trí câu hỏi. Giữ câu dài rõ chủ thể và lặp có dụng ý khi lần sau thêm đối tượng, căn cứ hoặc điều kiện. Trước và sau biên tập, đối chiếu điều thực hiện với trách nhiệm được giao, câu hỏi mở với câu hỏi đóng, chủ thể, mức chắc chắn và số liệu. Dùng guard khi có hai bản được phép, chuyển riêng dữ kiện và bản mới cho kiểm chứng. Xử lý từng cảnh báo trước khi giao. Thử ẩn phương án chỉ là đánh giá, không thay bốn lượt phản biện.

Khi nhận bài để học văn phong, đọc `references/bai-mau.md`. Dùng scripts/samples.py của yen-assistant. Không tự thu thập bài hoặc cập nhật toàn bộ hồ sơ. Chỉ phân tích mẫu thì không mở phỏng vấn viết. Viết thử cần xác nhận riêng theo quy trình viết. Khi dùng context cho writing, truyền genre và part đã xác định để chọn đúng quy ước. Không đưa mẫu hoặc kết quả cá nhân hóa cho người kiểm chứng và phản biện.

## Bảo trì và chuyển máy

Khi kiểm tra phiên bản, nâng cấp hoặc khôi phục **bộ skill**, xem thiết lập, kiểm tra, kích hoạt, tắt, chuyển vị trí hoặc khôi phục hồ sơ cá nhân, đọc [Bảo trì](references/bao-tri.md). Phân biệt với khôi phục **bản thảo** của Yen Writing. Chỉ chạy thao tác đã được yêu cầu. Không bắt đầu onboarding.

## Từ dữ liệu đến bài báo

Với CSV, Excel hoặc yêu cầu chuyển khảo sát thành bài, đọc [quy trình 8.9.1](references/khao-sat.md). Dùng route survey_article cho phần viết và pipeline để xử lý tệp theo kế hoạch. Chốt điều kiện và quyền trước khi đọc dữ liệu, đối chiếu các bản nguồn rồi mới lập bảng. Nếu chỉ phân tích, trả bảng và giới hạn. Không tự chuyển sang viết. Nếu cần viết, chuyển kết quả cùng các vấn đề chưa xử lý cho Yen Writing, xác nhận đúng phạm vi và duy trì đủ bốn lượt đọc. Các lệnh survey và demo cũ chỉ chạy mẫu.

## Chọn luồng

- **Kiểm chứng** (`verify`). Dùng `$yen-verifier` để tính hoặc đối chiếu ngay trên căn cứ được giao. Nêu tử số, mẫu số, điều kiện và phần chưa kiểm. Nếu chỉ kiểm một tỷ lệ, có thể dùng công cụ `ratio` cục bộ. Không phỏng vấn viết, không viết lại bài.
- **Chỉ nhận xét** (`comment`). Dùng `$yen-reviewer` ở phạm vi hẹp, không mở bốn lượt. Nêu vị trí, vấn đề, ảnh hưởng và hướng xử lý. Cụm “viết nhận xét để đưa vào bài” thuộc luồng viết.
- **Phản biện đầy đủ** (`review`). Dùng `$yen-reviewer` với bốn phiên độc lập tuần tự. Chỉ nhận xét. Nếu yêu cầu kiểm chứng kèm phản biện, lấy báo cáo riêng từ `$yen-verifier`. Tuyệt đối không chuyển báo cáo đó cho người đọc.
- **Viết hoặc biên tập** (`write`, `rewrite`). Khi yêu cầu viết kèm kiểm chứng, thực hiện phần đối chiếu độc lập có thể làm được, sau đó chờ đúng xác nhận trước khi soạn. Giữ nguyên câu dài, phép lặp có dụng ý và lập trường của tác giả.
- **Phiên bản** (`restore`). Chỉ thực hiện theo yêu cầu khôi phục cụ thể với công cụ của Yen Writing. Giữ nguyên bản cũ.
- **Tìm hoặc đọc tài liệu** (`literature`). Đọc `../yen-literature/SKILL.md`. Giới hạn đúng quyền và phạm vi. Trả nhật ký, mức đọc, bảng bằng chứng và tài liệu còn thiếu. Không suy kết quả từ nhan đề.
- **Xác định hướng nghiên cứu** (`research`). Đọc `../yen-research/SKILL.md`. Dùng tập nguồn đã có. Nêu bằng chứng, giới hạn, câu hỏi, mục tiêu và quyết định còn mở. Chưa có tư liệu thì chỉ gợi ý thăm dò. Không khẳng định tính mới.
- **Tìm rồi xác định vấn đề** (`explore`). Thực hiện Yen Literature trước, Yen Research sau. Khớp mã đề tài, phạm vi, phiên bản, mức đọc và từng vị trí nguồn. Không tự mở rộng ra ngoài quyền. Báo phần chưa làm nếu thiếu mô-đun và chỉ tiếp tục phần đủ căn cứ.
- **Tìm rồi viết tổng quan** (`write_review`). Có thể thực hiện phần tìm được phép trước. Giữ bảng đọc bên ngoài bản thảo. Phỏng vấn, tóm tắt và chờ tác giả xác nhận trước khi viết qua Yen Writing. Nếu câu hỏi thay đổi, làm rõ thay đổi và xác nhận lại. Tách kết quả tìm khỏi kiểm chứng bản viết và bốn lượt phản biện.
- **Thiết kế và công cụ** (`methodology`). Đọc `../yen-methodology/SKILL.md`. Đối chiếu từng mục tiêu với dữ liệu có thể thu, cách chọn mẫu, câu hỏi, chỉ báo và quy tắc tính. Phân biệt đề xuất với điều đã thực hiện. Không tạo phê duyệt đạo đức.
- **Thống kê** (`statistics`). Đọc `../yen-statistics/SKILL.md`. Chỉ phân tích dữ liệu được phép, đủ căn cứ. Ghi bảng, mã công cụ, cột, đơn vị, cách tính, mẫu số từng câu và hạn chế. Nếu chỉ kiểm con số đã ghi trong bài, dùng Yen Verifier.
- **Từ thiết kế đến phân tích** (`survey`). Dùng Yen Methodology trước rồi Yen Statistics. Khi có kết quả của Yen Research, khớp đề tài, mục tiêu và bối cảnh. Nếu không đủ dữ liệu, dừng ở kế hoạch. Không tự sửa dữ liệu hoặc dùng thiết kế mô tả để khẳng định nhân quả.
- **Phân tích rồi viết kết quả** (`write_results`). Tách phần rà thiết kế, tính và kiểm mẫu số khỏi phần soạn bài. Chờ xác nhận phạm vi viết theo Yen Writing trước khi soạn. Báo ngoại lệ cho đầu mối. Không lặp phỏng vấn hoặc bỏ kiểm chứng và phản biện.
- **Đề cương và chuẩn đầu ra** (curriculum). Dùng $yen-curriculum. Phân biệt chuẩn ban hành với đề xuất, giữ mã và nguồn của chuẩn.
- **Soạn bài và học liệu** (teaching). Dùng $yen-teaching để thiết kế hoạt động, thời gian và minh chứng. Nếu đã có chuẩn, không tự thiết kế lại chương trình.
- **Đánh giá học tập** (assessment). Dùng $yen-assessment cho ma trận đề, câu hỏi, tiêu chí, đáp án tách riêng và phần chưa đo. Đánh giá phương pháp nghiên cứu dùng Yen Methodology.
- **Trình chiếu** (slides). Dùng $yen-slides cho nội dung đã được xác nhận theo đúng phiên bản. Thiếu xác nhận chỉ đề xuất mạch trang và các nội dung cần duyệt.
- **Trọn chuyên đề** (classroom). Theo thứ tự đề cương, bài dạy, đánh giá rồi trình chiếu. Đọc SKILL.md của từng skill cùng cấp khi đến lượt. Đánh giá và trình chiếu dùng chung bản bài dạy. Chỉ đưa phần dành cho người học sang bản chiếu. Nếu có bước bị chặn, nêu rõ phần chờ và tiếp tục phần độc lập đủ căn cứ. Không chuyển quyền duyệt giữa các bước.
- Với yêu cầu giảng dạy, hỏi đúng phần còn thiếu về người học, chuẩn, thời gian và quy chế. Không phỏng vấn viết bài cho giáo án. Chỉ dùng quy trình Yen Writing khi sản phẩm là bài viết học thuật. Không chấm chính thức, lưu hồ sơ người học hoặc gửi cho lớp. Người bảo trì chỉ thử dữ liệu giả lập.
- **Thử nghiệm kỹ thuật**. Đọc [cách chạy Core](references/core.md). Chỉ dùng dữ liệu mô phỏng cho các bước có trạng thái. Không nhập dữ liệu thật vào vùng thử. Không mở phỏng vấn khi chỉ thử quy trình.

## Một đầu mối

Khi gọi qua `$yen-assistant`, giữ vai trò đầu mối trong cùng phiên. Gọi trực tiếp `$yen-writing` thì Yen Writing giữ vai trò đó. Không gọi vòng và không mở chuỗi thứ hai. Dùng đường dẫn tính từ nơi cài từng skill.

1. Với việc viết, sửa, khôi phục hoặc xử lý yêu cầu kết hợp có viết, đọc `../yen-writing/SKILL.md`. Bản 2.6.15 dùng quy trình và công cụ chọn mô-đun trong `references/dieu-phoi.md` của Yen Writing. Thực hiện phần viết theo hướng dẫn đó. Đầu mối áp dụng Yen Verifier, xử lý từng phiếu Yen Reviewer và quyết định giao theo điều kiện của Yen Writing. Không chạy thêm vòng phản biện ngoài quy trình này. Nếu đã kiểm trước khi viết thì chỉ dùng lại bằng chứng còn hiệu lực, phải đối chiếu lại đúng bản mới.
2. Khi chỉ kiểm chứng hoặc phản biện, dùng Yen Verifier 0.15.0 hoặc Yen Reviewer 0.15.0 cùng cấp. Nếu có Yen Writing 2.6.15, dùng `scripts/resolve.py` của nó để nhận diện bộ hướng dẫn khớp phiên bản, kể cả dự phòng. Chỉ làm một lần. Nếu thiếu phiên độc lập, nêu giới hạn và số lượt hợp lệ, không tự duyệt.
3. Khi chỉ có Yen Writing 2.5, áp dụng nguyên quy trình 2.5 cho phần viết, không đồng thời chuyển các bước bên trong sang skill mới. Có thể dùng 2.5 cho công việc riêng mà bản đó hỗ trợ khi thiếu skill tương ứng. Nếu không đủ thành phần, báo rõ phần bị chặn, không tự hạ tiêu chuẩn.
4. Đọc [quyền và điểm dừng](references/quyen.md) trước quyết định học thuật. Riêng khi cần viết, rà khoảng 10 nội dung phỏng vấn, chỉ hỏi phần còn thiếu và chờ chính tác giả xác nhận bản tóm tắt mới nhất trước khi viết. Nếu đã có xác nhận rõ ràng trong cùng ngữ cảnh, đúng người, đúng đề tài, đúng phiên bản và phạm vi, tiếp tục từ bước đã chốt. Đổi phạm vi thì hỏi phần thay đổi và xác nhận lại. Người bảo trì không duyệt thay tác giả. Không mở onboarding, không nạp hồ sơ khi chưa rõ quyền.
5. Trong phản biện, mỗi lượt mở một phiên mới không kế thừa hội thoại. Chỉ gửi tư liệu tối thiểu cần cho vai trò, không gửi kết luận kiểm chứng, phiếu trước, lịch sử chat hoặc hồ sơ cá nhân.

## Kiểm tra nguồn trước khi giao

Trước khi chuyển nghiên cứu sang thiết kế, kiểm tra cấu trúc và phạm vi. Với gói tóm tắt 8.2 thiếu dấu nguồn, yêu cầu lập lại từ danh mục hiện hành đã kiểm quyền. Không đoán trường còn thiếu. Nếu nguồn hoặc quyền thay đổi khi đang phối hợp, dừng phần phụ thuộc và giữ phần độc lập còn hiệu lực. Kiểm lại một lần nữa trước khi trả kết quả gộp. Nhật ký từ chối chỉ giữ mã kỹ thuật cần thiết.

Công cụ SQLite 8.2.2 chạy riêng trong bộ mã nguồn với dữ liệu giả lập. Gói kỹ năng độc lập có bộ kiểm tra Core, chưa mở quyền truy cập thư viện thật.

## Giới hạn mô phỏng

Lệnh `classroom`, `explore` và `survey` chỉ dùng dữ liệu giả lập cục bộ. Công cụ Core xử lý điều phối thử, tách đề tài, khôi phục trạng thái và điều phối bốn lượt đọc theo thứ tự. Gói độc lập của trợ lý chứa mã mô phỏng. Để dùng hướng dẫn chuyên môn cần cài thêm các skill tương ứng. Mọi bản mô phỏng dừng ở bản nháp. Không dùng mã mô phỏng làm sự đồng ý thật, không lưu hồ sơ Yến, không tự đưa dữ liệu lên mạng hoặc tự gửi bài. Khi người dùng yêu cầu chỉ làm trong chat, không tạo dự án trên đĩa. Khi báo kết quả phân biệt rõ bước đã chạy, trạng thái đang chờ và phần chưa được kiểm.

## Chuyển việc giữa các nhóm

Trước khi dùng lại bằng chứng, kiểm đúng phiên bản, trạng thái rút, quyền cho thao tác cụ thể và lần xác minh gần nhất. Khi ngoại tuyến chỉ tái hiện lịch sử, không gọi đó là căn cứ còn hiệu lực. Dừng phần phụ thuộc nếu chưa rõ. Giữ đơn vị, nhóm đủ điều kiện và nguồn trên đường từ bảng sang nhận xét, học liệu và lời giải. Dùng gói dữ liệu công khai do Yen Teaching tách tại chỗ cho Yen Slides. Giữ phiếu chấm và ghi chú riêng. Khi phiên đọc bị nhiễm hoặc hỏng, không chấp nhận phiếu, không ghi thay. Dùng discard đúng mã khi thử với Core. Xem hướng dẫn chạy Core.

## Hồ sơ đề tài

Khi được yêu cầu theo dõi đề tài, dùng lệnh project theo [hướng dẫn](references/de-tai.md). Mở status theo đúng thư mục và mã trước khi tiếp tục, báo phần vướng và đề nghị bước tiếp theo. Tách khỏi hồ sơ cá nhân và vùng sim-. Điều phối kiểm chứng và phản biện, không thay người duyệt.

Dùng mục Bổ sung từ Phase 8.8.1 trong references/de-tai.md. Kiểm từng nhận định, yêu cầu phép tính lại cho dữ liệu thay đổi, giữ lượt đọc của sản phẩm độc lập và dùng project handoff trước khi bàn giao.

## Khảo sát 8.9.1

Dùng pilot để lập hồ sơ thử công cụ. Trước khi phân tích, chốt khung thời gian và bảng kê vai trò theo hướng dẫn khảo sát. Dừng khi có lỗi. Trả riêng cảnh báo cần xác minh, không tự điền, loại phiếu hoặc coi manual_review là đã duyệt.

## Hồ sơ liên kết 9.1

Dùng lệnh dossier trong references/core.md cho hồ sơ thử liên kết 12 skill. Một đề tài, một bản nguồn và một đầu mối. Đọc lại cảnh báo, kiểm tra thay đổi trên bản mới trước khi dùng lại sản phẩm. Không mở dữ liệu thật bằng lệnh này.

Dùng cấu hình theo công cụ, kiểm tra các nguồn và chạy audit-materials cho bản sao trước bàn giao.

## Nghiệm thu 9.1.1

Mở academic.md và academic.json trước bàn giao. Khi đổi cấu hình, tạo mốc mới. Ghi riêng phát hiện chặn, cảnh báo và câu chưa nối.

## Thư viện học thuật · Phase 9.4.7

Khi cần tra cứu thư viện hoặc thử phối hợp 12 skill, đọc `../yen-assistant/references/thu-vien.md` tính từ thư mục skill (riêng yen-assistant dùng `references/thu-vien.md`). Kiểm quyền theo đề tài và thao tác. Tách ứng viên khỏi minh chứng, xác minh lại trang, chiều liên hệ, nhóm, đơn vị và mẫu số. Giữ câu dài rõ nghĩa và lặp có chủ đích. Nêu riêng vế thiếu căn cứ, không tự rút gọn. Không đưa nguồn thật vào xưởng mô phỏng. Người phản biện chỉ đọc gói được giao, không tự mở kho hay hồ sơ.

Đọc [hướng dẫn thư viện](references/thu-vien.md) trước khi chạy.

## Zotero tùy chọn · Phase 9.4.8

Khi kiểm tra, thiết lập hay đồng bộ Zotero, đọc [hướng dẫn](references/zotero.md). Dùng scripts/library.py zotero. Chỉ cài khi người dùng đồng ý. Không tự bật API hoặc mở thư viện. Xem trước, chờ xác nhận và chỉ lập chỉ mục PDF được chọn. Không có Zotero vẫn dùng đủ 12 skill.

## Phân loại Zotero · 9.4.9.1

Để mở ứng dụng, hướng dẫn cài Connector hoặc tạo bộ sưu tập và gán từ khóa, đọc references/sap-xep.md và dùng scripts/library.py organize. Dùng mẫu chuyên môn khi được yêu cầu. Phải trình danh sách thay đổi và chờ duyệt trước khi ghi. Không tự cài tiện ích. Xem căn cứ từng nhóm và từ khóa, vai trò địa danh, cảnh báo cắt tóm tắt và phạm vi xác minh. Duyệt riêng phản hồi, giữ snapshot khi chuyển trang, dừng khi chỉ ghi được một phần.
