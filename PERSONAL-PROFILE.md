# Nhập Personal Profile vào Yen Academic Suite

[Trang chính](README.md) · [Cài bộ skill](INSTALL.md) · [Bổ sung bài mẫu](BAI-MAU.md)

| Tình huống | Bắt đầu từ đâu |
|---|---|
| Máy mới đã có bộ skill và ZIP hồ sơ | [Chuẩn bị trên máy nhận](#1-chuẩn-bị-trên-máy-nhận) |
| Chỉ cập nhật phiên bản trên máy đang dùng | [Cập nhật bộ skill](README.md#cập-nhật-trên-cùng-máy), giữ hồ sơ tại chỗ |
| Đã nhập nhưng muốn dùng mặc định | [Kiểm tra và bật quyền](#4-dùng-hồ-sơ-trong-những-cuộc-trò-chuyện-sau) |

ZIP hồ sơ cá nhân, ZIP cài 12 skill và thư viện Zotero là ba phần riêng. Nhập hồ sơ không chuyển PDF, bộ sưu tập Zotero hoặc chỉ mục tra cứu sang máy mới.

Dùng hướng dẫn này khi chuyển sang máy mới hoặc khôi phục các thiết lập còn thiếu từ một bản xuất. Nếu chỉ nâng cấp bộ skill trên cùng máy và tài khoản, bạn không cần nhập lại.

## Chuyển hồ sơ cũ trên cùng máy

**Máy mới có tệp ZIP** — xem bước 1 bên dưới. Không cần tạo thư mục bằng tay.

**Máy đã có hồ sơ ở `%USERPROFILE%\.yen-writing`** — sau khi cập nhật lên 0.12.1, các skill vẫn có thể đọc hồ sơ cũ theo quyền đã cấp. Bạn có thể chuyển sang vị trí mới trước khi nhập thêm thiết lập hoặc bật quyền mới. Cài đặt và cập nhật không tự chuyển hồ sơ.

### Xem trước và chuyển

Trên tài khoản cá nhân, đóng các phiên khác đang sửa hồ sơ. Mở Codex trong cuộc trò chuyện mới, thay `demo01` bằng bí danh của bạn và dán yêu cầu sau.

```text
$yen-assistant Đây là máy riêng của tôi, bí danh demo01. Hãy kiểm tra vị trí Personal Profile, cho tôi xem trước việc chuyển hồ sơ cũ sang .yen-academic/profile, tên các tệp, quyền đang bật và bản sao sẽ giữ. Chờ tôi xác nhận.
```

Nếu danh sách đúng và bạn muốn giữ các nhóm quyền đã bật trên máy này, trả lời **“Tôi xác nhận chuyển hồ sơ và giữ các quyền vừa xem. Hãy kiểm tra lại 12 skill và cho tôi mã bản sao.”** Nếu không muốn giữ quyền, hãy yêu cầu tắt trước rồi xem trước lại. Quyền chưa bật vẫn tắt.

Lưu mã bản sao ở nơi riêng. Kiểm tra danh sách tệp và các nhóm đang bật sau khi chuyển. Không gửi hồ sơ, ảnh chụp thông tin riêng hoặc mã xác nhận lên GitHub.

| Vị trí trong `%USERPROFILE%\.yen-academic` | Chức năng |
|---|---|
| `profile\` | Hồ sơ và các thiết lập cá nhân được chọn. |
| `settings\` | Quyền tự động sử dụng hồ sơ trên máy này. Không xuất cùng ZIP. |
| `backups\` | Bản gốc khi chuyển và bản trước khôi phục nếu có. |
| `runtime\` | Python riêng khi máy mới cần cài. Máy đã có Python riêng tiếp tục dùng đường dẫn cũ. |

Thư mục nào chưa cần thì chưa được tạo. Thư viện, bài viết và dữ liệu đề tài không được chuyển. Bản sao bộ skill khi nâng cấp vẫn nằm trong `.yen-maintenance` cạnh thư mục cài skill.

### Khi cần quay lại

Nếu muốn hạ bộ skill về 0.12.0, khôi phục đường dẫn hồ sơ **trước** khi hạ phiên bản. Bỏ qua thao tác này nếu hồ sơ vẫn nằm ở vị trí cũ. Thay bí danh và mã bản sao trong mẫu sau.

```text
$yen-assistant Tôi là chủ hồ sơ demo01. Tôi muốn đưa Personal Profile về vị trí cũ bằng mã bản sao MA_BAN_SAO. Hãy cho tôi xem trước việc tắt quyền nếu còn bật, rồi xem trước khôi phục. Chờ tôi xác nhận riêng từng bước.
```

Sau khi khôi phục, quyền tự động tắt. Bản gốc `profile-…` được giữ lại. Nếu có hồ sơ tại vị trí mới, công cụ còn lưu bản ngay trước khi khôi phục với tên `before-restore-…`. **Các bản trong backups chưa mã hóa**, có thể chứa cả thiết lập và thông tin quyền cũ. Chỉ lưu trên tài khoản riêng và kiểm tra các bản này khi muốn quên dữ liệu. Muốn chuyển máy, dùng chức năng xuất ZIP.

- Nếu cả hai đường dẫn cùng tồn tại, dừng và kiểm tra với chính chủ. Không trộn hoặc chép đè.
- Nếu hồ sơ mới đã được sửa, xuất riêng phần thay đổi để giữ an toàn. Công cụ sẽ từ chối ghi đè. Xuất ZIP không tự giải quyết xung đột.
- Nếu bị ngắt trước khi vị trí mới sẵn sàng, hãy yêu cầu kiểm tra vị trí và dùng mã bản sao đã xem trước khi cần. Không tự đổi tên bản gốc.
- Nếu chưa có bí danh, chỉ xác nhận nhận quyền sở hữu (`claim`) sau khi kiểm tra tất cả các mục thuộc về bạn.

<details><summary>Lệnh PowerShell tùy chọn</summary>

Dùng biến `$python` và `$tool` ở phần PowerShell cuối trang. Chạy từng lệnh khi cần. Chỉ chạy dòng có `--confirm` sau khi xem và đồng ý với kết quả của dòng liền trước.

```powershell
& $python -B -X utf8 $tool --alias $aliasName migrate
& $python -B -X utf8 $tool --alias $aliasName migrate --confirm 'MA_XEM_TRUOC_CHUYEN'
```

Khi cần hoàn tác và đã tắt quyền sử dụng mặc định, dùng mã `backup` đã lưu.

```powershell
& $python -B -X utf8 $tool --alias $aliasName restore 'MA_BAN_SAO'
& $python -B -X utf8 $tool --alias $aliasName restore 'MA_BAN_SAO' --confirm 'MA_XEM_TRUOC_KHOI_PHUC'
```

</details>

## 1. Chuẩn bị trên máy nhận

- [Cài đủ 12 skill](INSTALL.md) rồi mở cuộc trò chuyện mới trong Codex trên **máy nhận**, bằng tài khoản cá nhân của bạn. Nếu dùng chung tài khoản với người khác, hãy chuyển sang tài khoản riêng trước.
- Chép tệp ZIP hồ sơ đã xuất vào thư mục riêng, ví dụ `D:\HoSo\Yen-Personal-Profile.zip`. **Không giải nén hồ sơ.** Tệp `Yen-Academic-Suite-Windows.zip` là bộ cài, còn tệp hồ sơ là bản xuất riêng từ máy cũ.
- Dùng đúng bí danh đã đặt lúc xuất, kể cả chữ hoa, chữ thường và dấu tiếng Việt. Nếu quên, bạn có thể mở ZIP của mình bằng trình xem tệp và xem trường `alias` trong `profile.json`. Không sửa hoặc đóng gói lại.
- Nếu có mã SHA-256 do máy gửi cung cấp, hãy đối chiếu trước khi nhập. Dừng nếu mã khác nhau hoặc chưa rõ gói do ai tạo.

**Hồ sơ ZIP không được mã hóa.** Chuyển qua kênh riêng và giữ bản gốc ở nơi an toàn. Không đưa ZIP lên GitHub hoặc đính kèm vào cuộc trò chuyện. Chỉ cần cung cấp đường dẫn cục bộ cho Codex có quyền đọc tệp trên máy nhận.

### Nếu chưa có tệp ZIP

Trên **máy cũ**, mở Codex và dán yêu cầu sau.

> $yen-assistant Hãy liệt kê tên các mục Personal Profile của tôi để tôi chọn phần cần chuyển. Sau khi tôi xác nhận bí danh, danh sách và nơi lưu riêng, hãy xuất thành Yen-Personal-Profile.zip và cho tôi mã SHA-256.

Gói có thể chứa các tùy chọn về văn phong, học thuật, nghiên cứu, giảng dạy và bản tóm tắt phỏng vấn nếu đã lưu và được chọn. Bản thảo, dữ liệu khảo sát, thư viện SQLite và lịch sử trò chuyện không đi cùng gói.

## 2. Xem trước trong Codex

Thay đường dẫn ví dụ và `demo01` bằng đường dẫn và bí danh của bạn. Sao chép yêu cầu sau.

```text
$yen-assistant Tôi muốn nhập Personal Profile của mình từ tệp "D:\HoSo\Yen-Personal-Profile.zip" vào tài khoản cá nhân trên máy này. Bí danh lúc xuất là "demo01". Hãy kiểm tra gói và chỉ cho tôi xem tên các mục mới, đã có và xung đột. Chờ tôi xác nhận trước khi nhập. Không ghi đè thiết lập hiện có.
```

| Kết quả xem trước | Bạn cần làm gì? |
|---|---|
| `new` — mục chưa có | Kiểm tra xem bạn có muốn thêm tất cả các mục này không. |
| `identical` — mục giống hệt | Giữ nguyên. Nếu chỉ có nhóm này, bạn đã có đủ các mục trong gói. |
| `conflicts` — mục xung đột | Dừng. Khi còn xung đột, công cụ chưa nhập bất kỳ mục nào, kể cả mục mới. |

Nếu chỉ muốn nhập một số mục, hãy xuất lại một gói chỉ gồm các mục đó trên máy cũ.

## 3. Xác nhận và kiểm tra

Khi có mục mới, danh sách đúng và không có xung đột, trả lời trong cùng cuộc trò chuyện như sau.

> Tôi xác nhận nhập các mục mới vừa xem. Sau khi nhập, hãy liệt kê tên các mục đã lưu và cho biết mục nào được giữ nguyên. Không hiển thị nội dung riêng tư.

Kết quả nhập thành công có `applied: true`. Kiểm tra danh sách `available` có đủ các mục đã chọn. Các thiết lập được lưu trong `%USERPROFILE%\.yen-academic\profile` trên Windows, tách khỏi thư mục cài skill. Giữ bản ZIP dự phòng.

## 4. Dùng hồ sơ trong những cuộc trò chuyện sau

Từ phiên bản 0.12.0, ngay sau khi nhập thành công, `$yen-assistant` kiểm tra các mục trong gói vừa nhập và khả năng đọc hồ sơ của 12 skill. Nếu hồ sơ còn ở vị trí cũ, hãy xem phần chuyển hồ sơ ở đầu trang trước khi bật quyền. Không cần nhập lại.

**Trên tài khoản máy tính chỉ mình bạn sử dụng**, thay `demo01` bằng bí danh thật, chọn các nhóm bạn muốn rồi dán mẫu sau vào Codex.

```text
$yen-assistant Đây là tài khoản cá nhân trên máy riêng của tôi. Bí danh của tôi là demo01. Hãy kiểm tra Personal Profile và cho tôi xem trước việc dùng mặc định các nhóm văn phong, học thuật, nghiên cứu và giảng dạy trên máy này. Chờ tôi xác nhận trước khi bật.
```

Đọc danh sách, kiểm tra cả những nhóm cũ bạn muốn giữ. Mỗi lần thay đổi, danh sách mới thay thế toàn bộ lựa chọn trước đó. Chỉ khi đúng ý, trả lời **“Tôi xác nhận bật các nhóm vừa xem trên máy này.”** Nếu chỉ cần dùng một lần, nói rõ “chỉ dùng cho yêu cầu này” và không bật mặc định.

| Nhóm có thể chọn | Khi nào được dùng? |
|---|---|
| Văn phong | Khi viết, sửa câu, giữ cách lập luận và phép lặp có dụng ý. |
| Học thuật | Khi viết, đọc nguồn, nghiên cứu, thiết kế và xử lý số liệu. Các yêu cầu về tính trung thực luôn áp dụng. |
| Nghiên cứu | Gợi ý hướng, địa bàn hoặc phương pháp còn để ngỏ. Tác giả vẫn quyết định mẫu và thiết kế. |
| Giảng dạy | Khi lập đề cương, chuẩn bị buổi học, bài đánh giá hoặc bản chiếu. |
| Chỉ tiêu | Chỉ khi nhờ trợ lý lập kế hoạch năm. Số liệu tự khai cần được đối chiếu trước khi dùng. |

### Đọc kết quả kiểm tra

- **Tương thích 12/12** cho biết các thành phần cá nhân hóa đã khớp. Hai skill kiểm chứng và phản biện phải ở trạng thái `isolated`. Việc dùng hồ sơ khi viết không thay đổi tính độc lập của hai bước này.
- **Có thể dùng** (`usable`) cho biết mục có cấu trúc mà skill đọc được. **Đã bật** (`automatic`) là phần được dùng mặc định nếu phù hợp với yêu cầu. `off` nghĩa là chưa cấp quyền trên máy này. Kết quả kiểm tra chỉ bao gồm các mục đã chọn.
- Nếu thiếu mục (`missing`), có thể nhập bổ sung. Nếu mục chưa nhận diện được (`unrecognized`) hoặc tệp lỗi (`invalid`), giữ bản gốc, yêu cầu kiểm tra đúng mục rồi xem lại trước khi sửa. Không ghi đè toàn bộ hồ sơ. Kiểm tra cấu trúc không đánh giá tính đúng đắn của từng sở thích.

### Thử trong cuộc trò chuyện mới

> $yen-teaching Gợi ý một hoạt động 15 phút cho cán bộ quản lý. Cho tôi biết đã áp dụng tùy chọn nào từ hồ sơ.

Khi có quyền còn hiệu lực, có thể gọi thẳng skill và không cần nhắc lại bí danh. Yêu cầu cụ thể của bạn được ưu tiên. Nếu công việc không cần thiết lập nào, trợ lý vẫn làm việc với thông tin hiện có. Phần giải thích cá nhân hóa chỉ xuất hiện trong trao đổi riêng.

- **Bỏ qua một lần** — “Với công việc này, chỉ dùng thông tin tôi gửi trong cuộc trò chuyện.”
- **Đổi phạm vi** — Dùng lại mẫu ở bước 4 với đầy đủ nhóm muốn giữ.
- **Tắt trên máy này** — “$yen-assistant Tôi là chủ hồ sơ demo01. Hãy cho tôi xem trước thao tác tắt sử dụng mặc định, giữ nguyên các thiết lập.” Sau khi xem, xác nhận tắt.
- **Ghi nhớ góp ý** — Khi một sở thích lặp lại trong hai lần sửa độc lập, trợ lý có thể đề nghị một quy ước cụ thể. Bạn duyệt riêng từng quy ước. Các cập nhật thuộc nhóm đang bật có thể dùng trong những lần tiếp theo. Không lưu ngầm lịch sử sửa bài.

**Quyền mặc định chỉ dành cho máy riêng.** Tệp ZIP không mang theo quyền này. Khi chuyển máy, cần bật lại. Chức năng này không nhận diện người đang ngồi trước máy. Nếu cho mượn tài khoản, tắt quyền trước và bắt đầu cuộc trò chuyện mới. Dùng tài khoản hệ điều hành riêng để bảo vệ tệp cá nhân.

## Nếu gặp lỗi

- **Sai chủ hồ sơ hoặc phiên bản.** Kiểm tra bí danh, tài khoản Windows và đúng ZIP hồ sơ. Công cụ nhận gói v1 hoặc v2 và lưu hồ sơ mới theo v2. Không sửa `profile.json` để bỏ qua lỗi.
- **Thiết lập cũ chưa có bí danh.** Yêu cầu `$yen-assistant` xem trước danh sách bằng `claim`. Chỉ xác nhận nếu tất cả đều thuộc về bạn. Sau đó xem trước gói nhập một lần nữa.
- **Cùng tên, khác nội dung.** Giữ cả hai bản. Bạn có thể sao lưu hồ sơ máy nhận rồi xuất lại từ máy gửi với các mục còn thiếu. Không xóa hoặc chép đè tệp để ép nhập.
- **Mã xác nhận hết hiệu lực hoặc tệp thay đổi.** Chạy lại bước xem trước và xác nhận danh sách mới. Không dùng mã của lần trước.
- **Codex không thấy tệp.** Kiểm tra đường dẫn trên máy nhận và quyền truy cập tệp cục bộ. Phiên chỉ có quyền duyệt web không thể nhập vào tài khoản Windows của bạn.

## Tùy chọn cho người dùng PowerShell

Có thể bỏ qua phần này nếu bạn đã nhập bằng Codex. Ví dụ dưới đây dùng vị trí mặc định của bộ cài Windows 0.12.1. Mở PowerShell ở ngoài thư mục skill. Sửa hai dòng đầu. Nếu đã cài ở nơi khác, đặt `$tool` và `$python` theo đường dẫn thực tế.

```powershell
$zip = 'D:\HoSo\Yen-Personal-Profile.zip'
$aliasName = 'demo01'
$tool = Join-Path $HOME '.agents\skills\yen-assistant\scripts\portable.py'
$python = Join-Path $HOME '.yen-academic\runtime\py31317-r1\python.exe'
if (-not (Test-Path -LiteralPath $python)) { $python = Join-Path $HOME '.yen-academic\py31317-r1\python.exe' }
if (-not (Test-Path -LiteralPath $python)) { $python = 'python' }

Get-FileHash -LiteralPath $zip -Algorithm SHA256
& $python -B -X utf8 $tool --alias $aliasName import $zip
```

Nếu bộ skill nằm trong `$HOME\.codex\skills`, sửa `$tool` cho đúng thư mục rồi chạy lại. Khi xem trước, `applied: false` là bình thường. Nếu `confirm` là `null`, xem lại bảng ở bước 2. Nếu có mã và bạn đồng ý với danh sách, thay `MA_XEM_TRUOC` bên dưới bằng giá trị `confirm` vừa nhận. Đây là mã xác nhận của lần xem trước, khác với SHA-256 của ZIP.

```powershell
& $python -B -X utf8 $tool --alias $aliasName import $zip --confirm 'MA_XEM_TRUOC'
& $python -B -X utf8 $tool --alias $aliasName list
```

Xem [bảng tên tệp và quy trình bảo trì](skills/yen-assistant/references/bao-tri.md) nếu cần đối chiếu từng mục.

## Bổ sung bài viết sau khi nhập

Xem [quy trình dùng bài mẫu](BAI-MAU.md). Thư viện mẫu và lịch sử quy ước không nằm trong ZIP. Khi thay hồ sơ hoặc chuyển máy, chỉ các quy ước đã lưu đi cùng mục văn phong được chọn.
