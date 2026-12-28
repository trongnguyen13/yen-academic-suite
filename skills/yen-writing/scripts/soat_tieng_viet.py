"""Rà tín hiệu tiếng Việt và đối chiếu bản sửa, chỉ đọc. Python 3.9+."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys
import unicodedata
from xml.etree import ElementTree as ET
from zipfile import BadZipFile, ZipFile

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
LIMIT = 32 * 1024 * 1024


def read_file(path):
    """Một dòng không trống là một đoạn. Bỏ phần phụ của tệp Word."""
    if path.suffix.lower() in (".txt", ".md", ".markdown"):
        return path.read_text(encoding="utf-8-sig")
    if path.suffix.lower() != ".docx":
        raise ValueError("Dùng TXT/MD UTF-8 hoặc DOCX. Với DOC cũ, xuất một bản sao trước.")
    with ZipFile(path) as z:
        info = z.getinfo("word/document.xml")
        if info.file_size > LIMIT:
            raise ValueError("Phần văn bản DOCX quá lớn. Hãy chia theo mục.")
        raw = z.read(info)
    if b"<!DOCTYPE" in raw.upper() or b"\x00" in raw:
        raise ValueError("Dạng XML không được hỗ trợ.")
    root = ET.fromstring(raw)
    body = root.find(W + "body")
    if body is None:
        raise ValueError("Không thấy thân bài DOCX.")
    rows = []
    for p in body.iter(W + "p"):
        parts = []
        for e in p.iter():
            if e.tag == W + "t":
                parts.append(e.text or "")
            elif e.tag in (W + "tab", W + "br", W + "cr"):
                parts.append(" ")
        rows.append("".join(parts))
    return "\n".join(rows)


# Các mẫu có phạm vi hẹp. Điều kiện giữ nguyên được xét khi đọc cả đoạn.
RULES = [
    ("SAO01", r"\btrong bối cảnh (?:đổi mới giáo dục |phát triển |xã hội )?hiện nay\b",
     "Kiểm tra xem phần mở đã nêu công việc hoặc hoàn cảnh cụ thể chưa."),
    ("SAO02", r"\b(?:vô cùng (?:quan trọng|cấp thiết)|mang ý nghĩa vô cùng to lớn|chìa khóa vàng|chìa khoá vàng|một cách toàn diện và sâu sắc)\b",
     "Xem căn cứ cho mức độ nhấn mạnh. Giữ sắc thái có chủ đích."),
    ("SAO03", r"\b(?:không thể phủ nhận rằng|như chúng ta đều biết|rõ ràng là ai cũng thấy)\b",
     "Xem có dùng sự đồng thuận giả định thay cho luận cứ không."),
    ("CHAT", r"\b(?:dưới đây là (?:phiên bản|đoạn văn đã|bản viết lại)|hy vọng (?:bài viết|câu trả lời) này|nếu bạn muốn, tôi có thể)\b",
     "Kiểm tra lời trao đổi của trợ lý còn lẫn trong bài."),
    ("NGUON", r"\b(?:nhiều nghiên cứu|các chuyên gia) (?:đều )?(?:chỉ ra|cho thấy|khẳng định|cho rằng)\b",
     "Đối chiếu nguồn và phạm vi. Có thể đã dẫn ở câu liền kề."),
    ("DICH01", r"\b(?:tiến hành việc thực hiện|thực hiện việc tiến hành|triển khai thực hiện công tác|thực hiện sự (?:đánh giá|quan sát|phân tích)|đưa ra sự hỗ trợ)\b",
     "Thử dùng động từ trực tiếp và giữ đúng người thực hiện."),
    ("DICH02", r"\bđược (?:thực hiện|tiến hành|cung cấp|triển khai|tổ chức|đánh giá) bởi\b",
     "Cân nhắc đặt chủ thể trước động từ nếu giữ được trọng tâm."),
    ("DICH03", r"\b(?:trên một cơ sở (?:hàng ngày|thường xuyên)|một số lượng lớn của|trong điều khoản của|đóng một vai trò trong việc)\b",
     "Đối chiếu nghĩa và trật tự tiếng Việt với nguyên bản nếu có."),
    ("CU01", r"(?:^|[.!?]\s+)(?:qua|thông qua|từ) (?:bảng|kết quả|việc|phân tích|khảo sát)\b[^.!?\n,]{0,85},?\s+(?:đã |có thể )?cho (?:ta |chúng ta )?thấy\b",
     "Xác định chủ ngữ cho ‘cho thấy’. Đọc tiếp nếu có chủ ngữ riêng."),
    ("CU02", r"\b(?:mặc dù|tuy rằng)\b[^.!?\n]{1,150}?,\s*(?:cho nên|do đó|vì vậy)\b|\b(?:vì|bởi vì)\b[^.!?\n]{1,150}?,\s*(?:nhưng|song)\b",
     "Xem hai vế đối lập hay giải thích nguyên nhân. Không tự chọn thay tác giả."),
    ("CU03", r"\b(?:cả hai (?:em|người)|giáo viên và (?:cha mẹ|phụ huynh))\b[^.!?\n]{0,80},\s*(?:họ|người này)\b",
     "Đọc ngữ cảnh trước khi xác định đại từ chỉ một bên hay cả hai."),
    ("GO", r"\b(?:mần non|tình uống gây stress|nghiêng cứu|kết qủa)\b",
     "Kiểm tra lỗi gõ trong ngữ cảnh, giữ nguyên từ dùng để phân tích."),
    ("DAU", r"[ \t]+[,;]|[,;]{2,}|,[^\W\d_](?=\w)",
     "Rà dấu và khoảng trắng. Loại trừ ký hiệu chuyên môn."),
    ("LAP01", r"\b(đã|của|những|trong|được|và|các|là|một|với|tại|có|khi|cho|để|về|sẽ|thì)\s+\1\b",
     "Xem có gõ hai lần hay hai từ đảm nhiệm hai chức năng khác nhau."),
    ("LAP02", r"\b([^\W\d_]+(?:[ \t]+[^\W\d_]+){1,4})[ \t]+\1\b",
     "Cụm lặp sát nhau. Giữ nếu lần sau đảm nhiệm chức năng khác."),
]
CHECKS = [(key, re.compile(rx, re.I), hint) for key, rx, hint in RULES]
QUOTE = re.compile(r"""“[^”]*”|«[^»]*»|"[^"]*"|‘[^’]*’|(?<!\w)'[^'\n]+'(?!\w)""")
EXTRA = re.compile(r"https?://\S+|www\.\S+|10\.\d{4,9}/\S+|\x60[^\x60\n]+\x60|\([^()\n]*\b(?:19|20)\d{2}[a-z]?\b[^()\n]*\)|\[(?:BS)?\d+(?:[-, ]+\d+)*\]", re.I)
BOUNDARY = re.compile(r'(?<=[.!?])\s+(?=\S)')
STOCK = re.compile(r"^(bên cạnh đó|hơn nữa|ngoài ra|mặt khác|như vậy|điều này cho thấy|có thể thấy rằng|từ những phân tích trên|tóm lại)\b", re.I)
END = re.compile(r"\b(?:đóng vai trò (?:rất |vô cùng )?quan trọng|là hết sức cần thiết|trong bối cảnh hiện nay|một cách hiệu quả)\s*[.!]?$", re.I)


def normalized(text):
    return unicodedata.normalize("NFC", text).replace("\r\n", "\n").replace("\r", "\n")


def mask(m):
    return re.sub(r"[^\n]+", "¤", m.group())


def prepare(text):
    # Bỏ mã, mục tài liệu tham khảo, trích dẫn khối và phần lời trích.
    text = normalized(text)
    kept = []
    fence = None
    refs = False
    for line in text.splitlines():
        s = line.strip()
        if s.startswith(("\x60\x60\x60", "~~~")):
            fence = None if fence == s[:3] else (fence or s[:3])
            continue
        if fence or not s or s.startswith((">", "|")):
            continue
        heading = re.sub(r"^(?:#+\s*|(?:\d+[.)]?\s+)+)", "", s).strip("* :")
        if re.fullmatch(r"(?:tài liệu tham khảo|danh mục tài liệu tham khảo|references)(?:\s*\[BS\d+\])?", heading, re.I):
            refs = True
        if re.match(r"^phụ lục\b", heading, re.I):
            refs = False
        if not refs:
            kept.append(s)
    clean = "\n".join(kept)
    if not clean:
        raise ValueError("Không có thân bài có thể đọc.")
    return clean


def protected(text):
    # Giữ số đoạn khi lời trích kéo dài qua nhiều dòng.
    return EXTRA.sub(mask, QUOTE.sub(mask, text))


def sentences(s):
    result = []
    for part in BOUNDARY.split(s.strip()):
        if result and (part[:1].islower() or re.search(r"\b(?:TS|ThS|PGS|GS|TP|Th|Tr|Mr)\.$", result[-1])):
            result[-1] += " " + part
        elif part:
            result.append(part)
    return result


def scan(text):
    body = prepare(text)
    parts = protected(body).split("\n")
    hits, rhythm = [], []
    streak = {}
    for n, part in enumerate(parts, 1):
        s = part.strip()
        numbered = re.match(r"^\d+(?:\.\d+)*[.)]?\s+[^\W\d_]", s) and not re.search(r"[.!?]$", s)
        if not s.strip("¤ ") or s.startswith("#") or numbered:
            streak.clear()
            continue
        phrases = sentences(s)
        rhythm.append({"doan": n, "do_dai": [len(p.replace("¤", " ").split()) for p in phrases]})
        for key, rx, hint in CHECKS:
            for m in rx.finditer(s):
                hits.append({"ma": key, "doan": n, "cum": m.group().strip()[:95], "goi_y": hint})
        if s.count("(") != s.count(")"):
            hits.append({"ma": "NGOAC", "doan": n, "cum": "Ngoặc đơn chưa khớp",
                         "goi_y": "Xem nguyên văn, kể cả phần dẫn tác giả và đoạn liền kề."})
        for key, rx in (("NHIP_MO", STOCK), ("NHIP_KET", END)):
            m = rx.search(s)
            value = m.group().strip(" .!").casefold() if m else ""
            last, count = streak.get(key, ("", 0))
            count = count + 1 if value and value == last else 1
            streak[key] = value, count
            if count == 3:
                hits.append({"ma": key, "doan": n, "cum": value,
                             "goi_y": f"Đọc các đoạn {n-2}–{n} cùng nhau. Giữ nếu cùng cấu trúc để đối chiếu."})
        starts = [m[1].lower() if (m := STOCK.match(p)) else "" for p in phrases]
        if any(x and count >= 3 for x, count in Counter(starts).items()):
            hits.append({"ma": "NHIP_CAU", "doan": n, "cum": "Mở câu lặp theo khuôn",
                         "goi_y": "So vai trò của các câu. Không xoá điệp có dụng ý."})
    return {"so_doan": len(parts), "nhip": rhythm, "tin_hieu": hits}


NUMBER = re.compile(r"(?<!\w)[+−-]?\d+(?:[.,:/–-]\d+)*(?:[ \t]*%)?")
STANCE = re.compile(r"\b(?:chưa thể|không thể|chưa|không|chẳng|có thể|có khả năng|dự kiến|dường như|có liên quan|dẫn đến|ít nhất|tối đa|chúng tôi|chúng ta|tôi)\b", re.I)


def word_key(text):
    return " ".join(re.findall(r"\w+", text.casefold()))


def openings(text):
    """Ghi nhận cặp mở câu được nhắc lại. Không xếp thành lỗi."""
    seq = [word_key(p).split() for line in text.splitlines() for p in sentences(line)]
    pairs = Counter()
    for left, right in zip(seq, seq[1:]):
        if len(left) >= 2 and left[:2] == right[:2]:
            pairs[" ".join(left[:2])] += 1
        elif left and right and left[0] == right[0] and left[0] in {"trẻ", "cô", "em", "thầy", "lớp"}:
            pairs[left[0]] += 1
    return pairs


def compare(before, after, keep=()):
    old, new = prepare(before), prepare(after)
    notices = []
    for key, rx in (("TRICH", QUOTE), ("DAN_NGUON", EXTRA), ("SO", NUMBER), ("SAC_THAI", STANCE)):
        def values(s):
            return [m.group() if key == "TRICH" else m.group().casefold() for m in rx.finditer(s)]
        a, b = values(old), values(new)
        if a != b:
            pos = next((i for i, pair in enumerate(zip(a, b)) if pair[0] != pair[1]), min(len(a), len(b)))
            notices.append({"ma": key, "truoc": len(a), "sau": len(b),
                            "vi_tri_khac_dau": pos + 1,
                            "goi_y": "Đối chiếu nội dung và thứ tự ở hai bản. Thay đổi có thể có chủ đích."})
    left, right = protected(old), protected(new)
    for phrase, count in (openings(left) - openings(right)).items():
        notices.append({"ma": "DIEP", "cum": phrase,
                        "goi_y": f"Giảm {count} cặp mở câu cùng cụm. Xem có mất nhịp nhấn không."})
    for phrase in keep:
        term = normalized(phrase).strip()
        if not term:
            raise ValueError("Cụm cần giữ không được trống.")
        rx = re.compile(r"(?<!\w)" + re.escape(term) + r"(?!\w)", re.I)
        a, b = len(rx.findall(old)), len(rx.findall(new))
        if a != b:
            notices.append({"ma": "TU_GIU", "cum": term, "truoc": a, "sau": b,
                            "goi_y": "Đối chiếu số lần nhắc theo quy ước của tác giả."})
    # So khi từ ngữ không đổi và dấu câu ngắt mạch mới xuất hiện.
    new_sentences = [word_key(s) for p in right.splitlines() for s in sentences(p)]
    new_keys = set(new_sentences)
    joined = {" ".join(new_sentences[i:i+size])
              for size in (2, 3, 4) for i in range(len(new_sentences) - size + 1)}
    for n, line in enumerate(left.splitlines(), 1):
        for s in sentences(line):
            k = word_key(s)
            if k and k in joined and k not in new_keys:
                notices.append({"ma": "TACH_CAU", "doan_goc": n,
                                "goi_y": "Một câu gốc thành nhiều câu. Xem việc tách có thật sự cần thiết."})
    return notices


def report(text, before=None, keep=()):
    result = scan(text)
    result["gioi_han"] = ("Chỉ gợi ý để đọc lại. Không tự sửa, không suy đoán tác giả. "
                          "Độ dài là số đơn vị cách nhau bằng khoảng trắng sau khi che lời trích.")
    if before is not None:
        result["bao_toan"] = compare(before, text, keep)
        def counts(t):
            return dict(Counter(x["ma"] for x in t["tin_hieu"]))
        result["doi_chieu"] = {"truoc": counts(scan(before)), "sau": counts(result)}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path, help="Bản đang đọc")
    parser.add_argument("--before", type=Path, help="Bản trước khi sửa")
    parser.add_argument("--keep", action="append", default=[], help="Cụm cần so số lần nhắc, có thể lặp")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    if args.keep and not args.before:
        parser.error("--keep cần --before.")
    try:
        result = report(read_file(args.file), read_file(args.before) if args.before else None, args.keep)
    except (OSError, ValueError, BadZipFile, KeyError, ET.ParseError, RuntimeError) as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    print(result["gioi_han"])
    print(f"{result['so_doan']} đoạn đầu vào. {len(result['tin_hieu'])} tín hiệu cần đọc lại.")
    for item in result["tin_hieu"]:
        print(f"Đoạn {item['doan']} · {item['ma']} · {item['cum']} — {item['goi_y']}")
    if args.before:
        print("Số tín hiệu trước và sau", result["doi_chieu"])
        print("Điểm đối chiếu bảo toàn", len(result["bao_toan"]))
        for item in result["bao_toan"]:
            print(item["ma"], item.get("cum", ""), item.get("doan_goc", ""),
                  ("Mục khác đầu tiên " + str(item["vi_tri_khac_dau"]) + ".") if "vi_tri_khac_dau" in item else "",
                  item["goi_y"])


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
