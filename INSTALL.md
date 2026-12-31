# Cài Yen Academic Suite 0.14.2

**Nếu bạn đang dùng Windows x64**, [tải bộ cài 0.14.2](https://github.com/trongnguyen13/yen-academic-suite/releases/download/v0.14.2/Yen-Academic-Suite-Windows.zip), giải nén toàn bộ rồi mở `1-CAI-DAT.cmd`. Sau khi thấy `HOAN TAT 12/12`, mở phiên Codex mới. [Chọn câu lệnh cài mới](README.md#cài-mới) hoặc [cập nhật bản đang dùng](README.md#cập-nhật-trên-cùng-máy) nếu bạn muốn Codex thực hiện.

Phần dưới dành cho Codex hoặc người hỗ trợ cài đặt. Chọn **một** cách cài. Đọc mã trước khi chạy. Giữ nguyên tài liệu và cấu hình của người dùng.

**Dữ liệu cá nhân** — Bộ cài giữ nguyên hồ sơ. Không tự dò, chuyển dữ liệu hay bật quyền khi cài. Khi chính chủ muốn đổi vị trí, mở cuộc trò chuyện mới và làm theo [hướng dẫn chuyển và khôi phục](PERSONAL-PROFILE.md#chuyển-hồ-sơ-cũ-trên-cùng-máy).

## Kiểm tra trước khi cài

1. Xác định phiên làm việc có thể ghi tệp trên đúng máy người dùng. Nếu chỉ có trình duyệt hoặc môi trường đám mây, gửi đường dẫn bộ cài bên dưới và nêu rõ phần còn thiếu. Không báo đã cài trên máy từ một lần chạy trong môi trường tạm.
2. Đây là kho riêng tư. Dùng phiên GitHub đã được cấp quyền đọc. Nếu gặp 404 hoặc yêu cầu xác thực, kiểm tra tài khoản, lời mời và quyền truy cập kho. Không yêu cầu người dùng gửi mật khẩu hay token vào chat.
3. Kiểm tra 12 tên trong [danh sách phát hành](skills/yen-assistant/release.json) tại `~/.agents/skills`, `~/.codex/skills` và `$CODEX_HOME/skills` nếu có. Khi đã có bản trùng tại nhiều nơi, dừng và báo đường dẫn. Giữ nguyên tệp tùy chỉnh. Không xóa hay ghi đè để giải quyết xung đột.

## Nâng cấp

Nếu đang dùng từ 0.8.5 với GitHub CLI và quyền đọc kho, có thể yêu cầu $yen-assistant cập nhật bộ skill lên 0.14.2 sau khi kiểm tra phiên bản. Cũng có thể dùng bộ cài Windows hoặc gói ngoại tuyến bên dưới. Giữ nguyên hồ sơ đã có. Không cần tạo, xuất hay nhập lại hồ sơ trên cùng máy.

Khi máy đã có 0.7.2, dùng bộ cài Windows bên dưới hoặc tải mã nguồn v0.14.2 và [gói 12 skill](https://github.com/trongnguyen13/yen-academic-suite/releases/download/v0.14.2/Yen-Academic-Suite-Skills-v0.14.2.zip) từ cùng bản phát hành. Không chép đè bằng tay. Chạy lệnh sau ở thư mục mã nguồn bản mới với Python có jsonschema, thay đường dẫn ZIP bằng vị trí đã tải.

```bash
python -B -X utf8 skills/yen-assistant/scripts/maintenance.py install Yen-Academic-Suite-Skills-v0.14.2.zip --sha256 41b1b71c55b0abe3f86a8081075cd647ddf7a9c29302c8be17f5916a7830d0e8
python -B -X utf8 skills/yen-assistant/scripts/maintenance.py status
```

Từ 0.8.5, xem [hướng dẫn cập nhật, khôi phục và chuyển hồ sơ](skills/yen-assistant/references/bao-tri.md). Mỗi lần nâng cấp lưu bản bộ skill cũ ngay cạnh thư mục skills. Tệp đã chỉnh hoặc chưa xác định nguồn làm dừng nâng cấp. Nếu nhận cảnh báo giao dịch bị ngắt, chạy lệnh recover của bản quản lý đã kiểm tra trước khi thử lại. Khi làm việc trên Windows với Python riêng, dùng trình thông dịch đã ghi trong SKILL.md.

## Windows x64

Ưu tiên [bộ cài ngoại tuyến](https://github.com/trongnguyen13/yen-academic-suite/releases/download/v0.14.2/Yen-Academic-Suite-Windows.zip). Nếu máy có GitHub CLI đang đăng nhập, có thể lấy gói trong một thư mục tạm mới bằng PowerShell.

```powershell
gh release download v0.14.2 --repo trongnguyen13/yen-academic-suite --pattern Yen-Academic-Suite-Windows.zip
Get-FileHash -Algorithm SHA256 -LiteralPath .\Yen-Academic-Suite-Windows.zip
```

Chỉ tiếp tục khi SHA-256 khớp `608a9f08e8f0202657e00df8cb6a17a2aeb8232b86aa3072614391a3176543a4`. Nếu không có CLI, người dùng đã đăng nhập GitHub có thể tải từ [trang phát hành](https://github.com/trongnguyen13/yen-academic-suite/releases/tag/v0.14.2).

Giải nén toàn bộ. Khi cài thủ công, nhấp đúp `1-CAI-DAT.cmd`. Khi trợ lý chạy lệnh, dùng PowerShell trong thư mục vừa tải về.

```powershell
Expand-Archive -LiteralPath .\Yen-Academic-Suite-Windows.zip -DestinationPath .\setup -ErrorAction Stop
$env:YEN_TEST_AUTOMATION = '1'
try {
    & .\setup\1-CAI-DAT.cmd
    if ($LASTEXITCODE -ne 0) { throw 'Cài đặt chưa thành công' }
} finally {
    Remove-Item Env:YEN_TEST_AUTOMATION -ErrorAction SilentlyContinue
}
```

Biến trên bỏ qua bước nhấn phím đóng cửa sổ. Bộ cài kiểm Python, jsonschema và khả năng xác thực Draft 2020-12. Nếu cần, bộ cài đặt Python riêng ở `%USERPROFILE%\.yen-academic\runtime\py31317-r1` và thêm hướng dẫn dùng Python vào các skill. Máy đã dùng bản Python riêng trước 0.12.1 vẫn dùng được vị trí cũ. Không đổi PATH. Máy mới dùng `%USERPROFILE%\.agents\skills`. Bộ cài nhận diện bản cũ, kiểm tra tệp, thử liên kết giữa các skill và chạy mô phỏng trước và sau khi cài.

Kiểm tra mã thoát 0 và dòng `HOAN TAT 12/12`. Với Python riêng, dùng kết quả kiểm tra của bộ cài vì nội dung hướng dẫn đã được điều chỉnh. Không dùng phép so từng byte của `check.py` cho biến thể này.

## macOS, Linux hoặc cài trực tiếp từ mã nguồn

Dùng Python 3.9 trở lên có `jsonschema` hỗ trợ Draft 2020-12. Nếu thiếu thư viện, dùng môi trường ảo riêng của người dùng và cài `jsonschema>=4.18,<5` vào đó. Dùng cùng trình thông dịch cho các lệnh bên dưới và thông báo đường dẫn để người dùng biết khi chạy công cụ. Nếu thiếu Python, báo rõ yêu cầu cài Python phù hợp với máy. Không thay đổi Python hệ thống.

Lấy bản `v0.14.2` vào một thư mục tạm mới bằng Git có quyền đọc kho hoặc tải [mã nguồn](https://github.com/trongnguyen13/yen-academic-suite/archive/refs/tags/v0.14.2.zip) rồi giải nén. Trong thư mục gốc vừa tải, chạy `python -B check.py skills`. Giữ nguyên cách xuống dòng vì bộ chọn mô-đun kiểm tra dấu SHA-256.

Với máy mới, dùng `$skill-installer` của Codex. Thay đường dẫn trình cài bằng vị trí thực tế nếu cần. Ví dụ trong Bash khi Git đã đăng nhập.

```bash
python "${CODEX_HOME:-$HOME/.codex}/skills/.system/skill-installer/scripts/install-skill-from-github.py" \
  --repo trongnguyen13/yen-academic-suite --ref v0.14.2 --method git \
  --dest "$HOME/.agents/skills" --path \
  skills/yen-assistant skills/yen-literature skills/yen-research \
  skills/yen-methodology skills/yen-statistics skills/yen-verifier \
  skills/yen-writing skills/yen-reviewer skills/yen-curriculum \
  skills/yen-teaching skills/yen-assessment skills/yen-slides
python -B check.py "$HOME/.agents/skills"
```

Nếu không có công cụ trên, sao chép nguyên 12 thư mục con của `skills/` từ bản vừa kiểm tra vào thư mục skill cá nhân. Không lồng thêm thư mục trung gian. Nếu đã có một số skill, đối chiếu với bản vừa tải trước, chỉ bổ sung thư mục còn thiếu tại cùng vị trí khi những bản đã có trùng khớp. Nếu khác, dừng và báo tên tệp cho người dùng. Chạy `check.py` với thư mục đích thực tế.

## Bàn giao

Nếu chuyển sang máy mới và đã có tệp ZIP hồ sơ, sau khi cài xong hãy mở cuộc trò chuyện mới và làm theo [hướng dẫn nhập Personal Profile](PERSONAL-PROFILE.md). Chỉ nhập sau khi chính chủ đã xem và xác nhận danh sách. Bộ cài không tự nhập hồ sơ.

Mở lượt mới khi cài xong. Muốn dùng bối cảnh cá nhân, đọc [hướng dẫn kiểm tra và kích hoạt trên máy riêng](PERSONAL-PROFILE.md#4-dùng-hồ-sơ-trong-những-cuộc-trò-chuyện-sau). Không khởi tạo hồ sơ thật trong bước cài đặt.

Báo số skill đã có, số cài mới, đường dẫn, kết quả kiểm tra và lỗi còn lại. Các tình huống chạy thử dùng dữ liệu giả lập. Khi thành công, mời người dùng thử `$yen-assistant` trong lượt mới. Nếu chưa thấy skill, mở lại Codex. Không bắt đầu phỏng vấn hay tạo hồ sơ khi cài đặt.

Sau khi cài, dùng [hướng dẫn thêm bài mẫu](BAI-MAU.md) khi chính chủ yêu cầu. Không lập thư viện mẫu khi cài đặt.

## Zotero tùy chọn

Khi đã cài xong bộ skill, bạn có thể [tự tìm và lưu bài báo](SAP-XEP.md) hoặc [thiết lập kết nối với Zotero](ZOTERO.md).

Không tự cài, chạy Zotero hoặc truy cập thư viện trong quá trình cài bộ skill. Sau khi cài, chỉ thiết lập theo [hướng dẫn](ZOTERO.md) nếu người dùng yêu cầu.
