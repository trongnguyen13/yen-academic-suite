"""Kiểm thử độc lập, không cần mạng, không ghi vào bản thảo."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import unicodedata
from zipfile import ZipFile

sys.dont_write_bytecode = True
import soat_tieng_viet as v

# Mẫu giả định. Cặp trước/sau để kiểm tra khả năng gợi đúng chỗ, không ép một cách viết.
PAIRS = [
    ("SAO01", "Trong bối cảnh đổi mới giáo dục hiện nay, giáo viên cần trao đổi về giờ ăn.",
     "Giáo viên cần trao đổi về giờ ăn."),
    ("SAO02", "Việc phối hợp là vô cùng quan trọng khi đón trẻ.",
     "Khi đón trẻ, giáo viên cần phối hợp với nhau."),
    ("SAO03", "Như chúng ta đều biết, giờ ăn đòi hỏi giáo viên bao quát lớp.",
     "Trong giờ ăn, giáo viên cần bao quát lớp."),
    ("CHAT", "Dưới đây là phiên bản đã sửa. Phiếu hỏi có 12 câu.",
     "Phiếu hỏi có 12 câu."),
    ("DICH01", "Giáo viên thực hiện sự quan sát từng trẻ khi các em chơi.",
     "Giáo viên quan sát từng trẻ khi các em chơi."),
    ("DICH02", "Buổi trao đổi được tổ chức bởi tổ chuyên môn.",
     "Tổ chuyên môn tổ chức buổi trao đổi."),
    ("DICH03", "Cô quan sát trẻ trên một cơ sở hàng ngày.",
     "Hằng ngày, cô quan sát trẻ."),
    ("CU01", "Qua kết quả khảo sát cho thấy có 12 giáo viên cần hỗ trợ.",
     "Kết quả khảo sát cho thấy có 12 giáo viên cần hỗ trợ."),
    ("CU02", "Mặc dù số phiếu ít, vì vậy nhóm vẫn phân tích.",
     "Mặc dù số phiếu ít, nhóm vẫn phân tích."),
    ("CU03", "Khi giáo viên và phụ huynh gặp nhau, họ chưa đồng ý.",
     "Khi gặp nhau, giáo viên và phụ huynh chưa thống nhất ý kiến."),
    ("GO", "Giáo viên mần non đón trẻ.", "Giáo viên mầm non đón trẻ."),
    ("DAU", "Trẻ ăn , giáo viên theo dõi.", "Trẻ ăn, giáo viên theo dõi."),
    ("LAP01", "Đó là những những khó khăn cần tìm hiểu.", "Đó là những khó khăn cần tìm hiểu."),
    ("LAP02", "Cách thứ nhất là sử dụng là sử dụng phiếu hỏi.",
     "Cách thứ nhất là sử dụng phiếu hỏi."),
    ("NHIP_MO", "Bên cạnh đó, cô đón trẻ.\nBên cạnh đó, cô trao đổi với cha mẹ trẻ.\nBên cạnh đó, cô chuẩn bị đồ dùng.",
     "Cô đón trẻ.\nCô trao đổi với cha mẹ trẻ.\nCô chuẩn bị đồ dùng."),
    ("NHIP_KET", "Khâu chuẩn bị là hết sức cần thiết.\nViệc trao đổi là hết sức cần thiết.\nTheo dõi cũng là hết sức cần thiết.",
     "Cần chuẩn bị trước.\nViệc trao đổi cũng cần thiết.\nCần tiếp tục theo dõi."),
    ("NHIP_CAU", "Hơn nữa, cô đến sớm. Hơn nữa, cô gặp trẻ. Hơn nữa, cô theo dõi lớp.",
     "Cô đến sớm. Cô gặp trẻ. Cô theo dõi lớp."),
]
LONG = ("Đối với giáo viên mầm non, khi tổ chức cho trẻ ăn, trong khi có trẻ đã có thể tự xúc ăn, "
        "có trẻ còn cần đến sự giúp đỡ của cô giáo, người giáo viên vừa phải quan tâm đến từng trẻ, "
        "vừa phải theo dõi những trẻ khác trong lớp để kịp thời giúp đỡ khi trẻ cần đến cô.")
ECHO = "Áp lực của giáo viên mầm non có thể rất lớn. Áp lực ấy có thể đến từ công việc hằng ngày."
PRESERVE = [
    LONG, ECHO, "Áp lực của giáo viên mầm non là rất lớn. Áp lực cả về yêu cầu ngành nghề, yêu cầu của xã hội, yêu cầu của công việc hàng ngày.",
    "Trẻ ăn, giáo viên chăm lo bữa ăn cho trẻ. Trẻ ngủ, giáo viên vẫn phải theo dõi giấc ngủ của trẻ.",
    "Giáo viên tổ chức bữa ăn.\nGiáo viên còn phải quan sát từng trẻ trong khi trẻ ăn.",
    "Cùng một việc, có trẻ tự làm được, có trẻ cần cô giúp, có trẻ lại cần thêm thời gian.",
    "Chúng tôi chưa đủ căn cứ để kết luận. Chúng ta cần xem xét từng trường hợp.",
    "Trong nghiên cứu này, chúng tôi phân biệt cách thức ứng phó với chiến lược ứng phó.",
    "Khi nghiên cứu stress, cần phân biệt biểu hiện stress với cách ứng phó với stress.",
    "Cô có thể gặp khó khăn. Cũng có thể khó khăn chỉ xuất hiện trong giờ đón trẻ.",
    "Không phải trẻ không muốn học mà có thể trẻ chưa hiểu yêu cầu.",
    "Gần 16,4% số phiếu có ghi chú, 4,2% để trống.",
    "Việc chăm sóc, nuôi dưỡng và giáo dục trẻ là công việc của giáo viên mầm non.",
    "Phiếu được phát trong giờ nghỉ.", "Trẻ nhỏ thường thích chơi với búp bê nho nhỏ.",
    "Qua quan sát, chúng tôi nhận thấy một số trẻ cần được hỗ trợ.",
    "Theo tác giả (1984, tr. 141), cần xem xét cả hoàn cảnh.",
    "Giáo viên kể “Trong bối cảnh hiện nay, những những hoạt động này rất khó”, rồi dừng lại.",
    'Một giáo viên nói "Tôi đã đã chờ".', "Cô nói ‘Của của em.’", "Cô nói «Mần non».",
    "Lời kể “Tôi đã đã\nthử rồi”, cần được đối chiếu.",
    "Đọc tại https://example.org/a,b và mã 10.1000/test,c.",
    "Chú thích " + chr(96) + "của của" + chr(96) + " là ví dụ.",
    "Phần nội dung.\nTài liệu tham khảo\nNhững những cách tiếp cận.",
    "Chỉ đọc thân bài.\n> Trong bối cảnh hiện nay, chúng ta…",
    "Bên cạnh đó, cô đến lớp.\nBên cạnh đó, cô gặp cha mẹ trẻ.\n## Mục mới\nBên cạnh đó, cô trao đổi với trẻ.",
    "Cô chưa biết trẻ có cần giúp đỡ hay không.",
    "Có thể học sinh chưa sẵn sàng trao đổi với giáo viên.",
    "Chúng ta cần làm rõ điều giáo viên đã làm. Chúng tôi dự kiến phỏng vấn thêm.",
]
PROTECTION = [
    ("DIEP", ECHO, ECHO.replace("Áp lực ấy", "Điều đó")),
    ("DIEP", "Trẻ ăn, cô theo dõi. Trẻ ngủ, cô vẫn theo dõi.", "Trẻ ăn, cô theo dõi. Khi trẻ ngủ, cô vẫn theo dõi."),
    ("TACH_CAU", "Cô đón trẻ, cô trao đổi, cô lắng nghe.", "Cô đón trẻ. Cô trao đổi. Cô lắng nghe."),
    ("TACH_CAU", LONG, LONG.replace("từng trẻ, vừa", "từng trẻ. Vừa")),
    ("TRICH", 'Cô nói “Tôi đã chờ.”', 'Cô nói “Tôi đã chờ”'),
    ("SO", "Có 12 trong 30 giáo viên.", "Có 13 trong 30 giáo viên."),
    ("SO", "Tỷ lệ là 12,5%.", "Tỷ lệ là 12,5."),
    ("SAC_THAI", "Chúng tôi chưa tìm thấy.", "Chúng tôi tìm thấy."),
    ("SAC_THAI", "Chúng tôi sẽ trao đổi.", "Chúng ta sẽ trao đổi."),
    ("SAC_THAI", "Điều này có thể liên quan.", "Điều này liên quan."),
    ("DAN_NGUON", "Nguồn (Minh, 2020).", "Nguồn (Hoa, 2020)."),
    ("TU_GIU", "Giáo viên mầm non chuẩn bị đồ chơi.", "Họ chuẩn bị đồ chơi."),
]


def signals(s):
    return {f["ma"] for f in v.scan(s)["tin_hieu"]}


class Regression(unittest.TestCase):
    def test_parentheses(self):
        self.assertIn("NGOAC", signals("Theo tác giả (2022, có 42 người."))
        self.assertNotIn("NGOAC", signals("Theo tác giả (2022), có 42 người."))

    def test_long_form(self):
        text = "\n".join([LONG, ECHO] * 50 + ["Bên cạnh đó, cô dạy trẻ."] * 3)
        result = v.scan(text)
        self.assertEqual(len(result["nhip"]), 103)
        self.assertEqual([(x["ma"], x["doan"]) for x in result["tin_hieu"]], [("NHIP_MO", 103)])

    def test_regression_intent(self):
        old = LONG + " " + ECHO + " Cô dùng những những câu hỏi ngắn."
        new = old.replace("những những", "những")
        result = v.report(new, old, ["Áp lực", "giáo viên mầm non"])
        self.assertEqual(result["doi_chieu"], {"truoc": {"LAP01": 1}, "sau": {}})
        self.assertEqual(result["bao_toan"], [])

    def test_source(self):
        self.assertIn("NGUON", signals("Nhiều nghiên cứu cho thấy cần trao đổi."))
        self.assertNotIn("NGUON", signals("Cần đối chiếu tài liệu trước khi dẫn."))

    def test_unicode(self):
        self.assertEqual(v.scan(ECHO), v.scan(unicodedata.normalize("NFD", ECHO)))
        self.assertIn("GO", signals(unicodedata.normalize("NFD", "Mần non.")))

    def test_cli_docx(self):
        with tempfile.TemporaryDirectory() as temp:
            p = Path(temp) / "Bản thử.docx"
            t = Path(temp) / "Trước.md"
            t.write_text("Trẻ ăn 2 bữa.", encoding="utf-8-sig")
            with ZipFile(p, "w") as z:
                z.writestr("word/document.xml", '<w:document xmlns:w="' + v.W[1:-1] +
                    '"><w:body><w:p><w:r><w:t>Giáo viên mầ</w:t></w:r><w:r><w:t>n non.</w:t></w:r></w:p>'
                    '<w:tbl><w:tr><w:tc><w:p><w:r><w:t>3</w:t></w:r></w:p></w:tc></w:tr></w:tbl></w:body></w:document>')
            old = p.read_bytes(), t.read_bytes()
            run = subprocess.run([sys.executable, v.__file__, str(p), "--before", str(t), "--json"],
                                 capture_output=True, encoding="utf-8", check=True)
            data = json.loads(run.stdout)
            self.assertEqual(data["tin_hieu"][0]["ma"], "GO")
            self.assertIn("SO", [x["ma"] for x in data["bao_toan"]])
            self.assertEqual(old, (p.read_bytes(), t.read_bytes()))

    def test_invalid(self):
        with self.assertRaises(ValueError):
            v.read_file(Path("example.doc"))
        with self.assertRaises(ValueError):
            v.scan("   ")


def pair_test(key, old, new):
    def check(self):
        self.assertIn(key, signals(old))
        self.assertFalse(signals(new))
        # Bỏ cụm mở lặp hoặc bỏ “chúng ta” vẫn phải hiện trong đối chiếu.
        expected = {"SAO03": {"SAC_THAI"}, "NHIP_MO": {"DIEP"}, "NHIP_CAU": {"DIEP"}}
        self.assertEqual({item["ma"] for item in v.compare(old, new)}, expected.get(key, set()))
    return check


def keep_test(sample):
    def check(self):
        self.assertFalse(signals(sample))
        self.assertFalse(v.compare(sample, sample))
    return check


def protection_test(key, old, new):
    def check(self):
        self.assertIn(key, {x["ma"] for x in v.compare(old, new, ["giáo viên mầm non"])})
    return check


for k, a, b in PAIRS:
    setattr(Regression, "test_pair_" + k, pair_test(k, a, b))
for i, s in enumerate(PRESERVE):
    setattr(Regression, "test_keep_" + str(i), keep_test(s))
for i, (k, a, b) in enumerate(PROTECTION):
    setattr(Regression, "test_guard_" + k + str(i), protection_test(k, a, b))

if __name__ == "__main__":
    unittest.main()
