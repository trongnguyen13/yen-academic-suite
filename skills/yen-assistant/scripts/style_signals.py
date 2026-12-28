"""Descriptive cues for close reading. No estimate of authorship or quality."""
import io
import re
import statistics
import unicodedata
from xml.etree import ElementTree as ET
from zipfile import ZipFile

LIMIT = 512 * 1024
GENRES = {"article":"bài báo", "report":"báo cáo", "thesis":"luận văn", "conference":"tham luận"}
PARTS = {"whole":"toàn bài", "intro":"đặt vấn đề", "theory":"cơ sở lý luận",
         "results":"kết quả", "discussion":"thảo luận", "conclusion":"kết luận"}
RULES = {
    "rhythm": ("all","Câu từ 30 đơn vị cách trắng, có vế nối",
               "Giữ các vế liên quan trong một câu dài khi chủ thể và quan hệ giữa các ý còn rõ."),
    "terms": ("all","Cụm ba tiếng lặp trong hai câu liền nhau",
              "Giữ phép lặp thuật ngữ có chủ đích khi cần duy trì cùng một đối tượng phân tích."),
    "argument": ("intro","Chuyển từ bối cảnh sang vấn đề",
                 "Nêu bối cảnh cụ thể rồi giới hạn vấn đề cần giải quyết ở cuối phần mở đầu."),
    "concepts": ("theory","Đặt các cách hiểu cạnh nhau",
                 "Đối chiếu các cách hiểu theo cùng tiêu chí trước khi chọn cách hiểu dùng trong bài."),
    "numbers": ("results","Nhận xét có dẫn bảng và số",
                "Khi diễn giải số liệu, dẫn tới bảng có liên quan và chỉ rõ nhóm được mô tả."),
    "practice": ("discussion","Liên hệ với hoạt động ở trường",
                 "Khi có căn cứ, liên hệ phát hiện với công việc cụ thể của giáo viên hoặc cán bộ quản lý."),
    "references": ("all","Dẫn nguồn qua tác giả và năm",
                   "Khi thể lệ cho phép, đưa tên tác giả vào mạch lập luận rồi ghi năm công bố."),
    "closing": ("conclusion","Giới hạn hoặc hướng đề xuất ở đoạn kết",
                "Tách điều có thể kết luận với đề xuất cần được kiểm tra thêm."),
    "caution": ("all","Diễn đạt có giới hạn",
                "Nêu giới hạn của nhận định ngay tại câu diễn giải khi bằng chứng còn hạn chế."),
    "link": ("all","Cụm nối đặt ở đầu câu",
             "Dùng cụm nối ở đầu câu để làm rõ quan hệ với ý trước khi cần thiết."),
}
PATTERNS = {
    "argument":r"\b(?:vấn đề đặt ra|từ (?:thực tế|thực tiễn|đó)|trong phạm vi bài|bài viết này|nghiên cứu này tập trung)\b",
    "concepts":r"\b(?:trong khi|điểm (?:chung|khác)|cùng cách|khác với|so với|các quan niệm|các cách hiểu)\b",
    "numbers":r"\bbảng\s+\d+.*?(?:%|phần trăm|\d+\s*/\s*\d+|điểm trung bình)",
    "practice":r"\b(?:ở trường|tại trường|trong nhà trường|trong thực tiễn|trong quá trình dạy học|đối với (?:giáo viên|hiệu trưởng))\b",
    "references":r"\b[^\W\d_]+\s*\((?:19|20)\d\d[a-z]?\)",
    "closing":r"\b(?:kiến nghị|đề xuất|cần tiếp tục|giới hạn|trong phạm vi|chưa thể)\b",
    "caution":r"\b(?:có thể|chưa đủ|chưa thể|trong phạm vi|ở mức độ|phần nào|cần thận trọng)\b",
    "link":r"^(?:từ đó|tuy nhiên|mặt khác|như vậy|vì vậy|do đó|trên cơ sở đó|bên cạnh đó)\b"
}


def need(ok, message="Dữ liệu mẫu không phù hợp."):
    if not ok:
        raise ValueError(message)


def extract(data, ext):
    if ext in (".txt",".md"):
        text=data.decode("utf-8-sig")
    else:
        need(ext==".docx","Hãy xuất DOC hoặc PDF thành DOCX hoặc TXT rồi kiểm tra phần do tác giả viết.")
        with ZipFile(io.BytesIO(data)) as z:
            need(len(z.infolist())<=3000 and z.namelist().count("word/document.xml")==1)
            name="word/document.xml"
            need(z.getinfo(name).file_size<=8*1024**2)
            xml=z.read(name)
        need(b"<!" not in xml and b"\x00" not in xml)
        w="{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
        root=ET.fromstring(xml)
        need(not any(root.find(".//"+w+k) is not None for k in
                     ("ins","del","moveFrom","moveTo","commentRangeStart","instrText","fldSimple")),
             "Hãy dùng bản sạch đã kiểm tra tác giả, chú thích và trường tự động.")
        body=root.find(w+"body")
        need(body is not None)
        text="\n".join("".join(t.text or "" for t in para.iter(w+"t"))
                       for para in body.findall(w+"p") if para.find(".//"+w+"drawing") is None)
    need("\0" not in text and len(text.encode())<=LIMIT)
    lines=[]
    for row in unicodedata.normalize("NFC",text).splitlines():
        row=" ".join(row.split())
        if re.fullmatch(r"(tài liệu tham khảo|references|bibliography|phụ lục)\s*:?",row.lstrip("# "),re.I):
            break
        if not row or row.startswith(("#",">","|")) or any(c in row for c in '“”"«»'):
            continue
        need(len(row)<=12000,"Đoạn quá dài. Chia lại thành các đoạn văn rõ ràng.")
        lines.append(row)
    need(lines and len(lines)<=3000,"Không còn đoạn văn có thể phân tích.")
    return "\n".join(lines)


def sentences(text):
    return [(i,s.strip()) for i,row in enumerate(text.splitlines(),1)
            for s in re.split(r'(?<=[.!?…])\s+(?=[A-ZÀ-Ỹ0-9])',row) if s.strip()]


def fingerprint(text):
    from hashlib import sha256
    return sha256(" ".join(re.findall(r"\w+",text.casefold())).encode()).hexdigest()


def grams(s):
    a=re.findall(r"[^\W\d_]+",s.casefold())
    return set(zip(a,a[1:],a[2:]))


def measure(text,part):
    need(part in PARTS)
    rows=sentences(text)
    lengths=[len(s.split()) for _,s in rows]
    need(len(rows)>=2 and sum(lengths)>=30,"Cần ít nhất hai câu và 30 đơn vị cách trắng sau khi lọc.")
    eligible={k:[] for k,(domain,*_) in RULES.items() if domain in ("all",part) or part=="whole"}
    prev=set()
    for pos,(idx,s) in enumerate(rows,1):
        loc=[idx,pos]
        if lengths[pos-1]>=30 and re.search(r"[,;]|\b(?:khi|nhưng|trong khi|để|vì)\b",s,re.I):
            eligible["rhythm"].append(loc)
        current=grams(s)
        if current & prev:
            eligible["terms"].append(loc)
        prev=current
        for key,pattern in PATTERNS.items():
            if key not in eligible:
                continue
            if part=="whole" and ((key=="argument" and pos>max(2,len(rows)//4)) or
                                  (key=="closing" and pos<=len(rows)-max(2,len(rows)//4))):
                continue
            if re.search(pattern,s,re.I):
                eligible[key].append(loc)
    return dict(paragraphs=len(text.splitlines()),sentences=len(rows),units=sum(lengths),
                median=statistics.median(lengths),counts={k:len(v) for k,v in eligible.items()},
                positions={k:v[:5] for k,v in eligible.items() if v})


def compare(records):
    out={}
    for code,(part,label,rule) in RULES.items():
        hits,absent={},[]
        for k,v in records.items():
            if code not in v["counts"]:
                continue
            if v["counts"][code]:
                hits[k]=v["positions"][code]
            else:
                absent.append(k)
        n=len(hits)+len(absent)
        status=("insufficient" if n<3 else "recurring" if len(hits)>=3 and 3*len(hits)>=2*n
                else "mixed" if hits else "not_seen")
        out[code]=dict(label=label,part=part,observed=len(hits),eligible=n,examples=hits,
                       no_match=absent,status=status,proposal=rule if status=="recurring" else None)
    return out
