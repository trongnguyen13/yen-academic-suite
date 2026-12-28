"""Local cues only. No drafts or extracts leave the caller. Never approve a manuscript."""

from hashlib import sha256
import re
import unicodedata


def sketch(text):
    """Bounded bottom-k sketch of seven-token spans. No source strings or locations on disk."""
    units=re.findall(r"\w+",text.casefold())
    spans={sha256(" ".join(units[i:i+7]).encode()).hexdigest()[:24] for i in range(len(units)-6)}
    return sorted(spans)[:1024]


def overlaps(left,right):
    if not left or not right:
        return False
    union=sorted(set(left)|set(right))[:1024]
    common=set(left)&set(right)&set(union)
    return len(common)>=8 and len(common)*100>=42*len(union)


def wording(text):
    return " ".join(unicodedata.normalize("NFC",text).casefold().split())


def intent(text):
    cues=[]
    if re.search(r"thuộc (?:trách nhiệm|công việc|nhiệm vụ)|có (?:nghĩa vụ|trách nhiệm)|theo quy định|phải làm",text):
        cues.append("duty")
    if re.search(r"(?:có |đã |thực tế ).{1,90}(?:hay không|chưa)|thực sự|thực hiện ra sao",text):
        cues.append("practice")
    if re.search(r"căn cứ (?:nào|vào đâu)|dựa vào đâu|những gì|thông tin (?:nào|gì)|bằng cách nào|như thế nào|ra sao",text):
        cues.append("open")
    return cues


def numbers(text):
    return set(re.findall(r"\d+(?:[.,]\d+)?(?:\s*%)?",text.replace(" %","%").replace(",", ".")))


def check(source,draft,anchors=(),ratio=None):
    """Compare a confirmed brief/source with a revision. Return findings for a separate verifier."""
    a,b=map(wording,(source,draft))
    findings=[]
    def flag(code):findings.append(code)
    if numbers(a)!=numbers(b):flag("numbers_changed")
    questions=re.findall(r"[^.!?]*\?",b)
    # Treat inferred participants, new evidence bases and split questions as review cues, not errors.
    for code,pattern in (
        ("participants_added",r"\b(?:hai bên|cả hai phía|tất cả các bên|cả hai nhóm|mọi giáo viên)\b"),
        ("new_evidence_basis",r"\b(?:chỉ căn cứ vào|dựa trên|qua (?:các|hai|những) (?:tài liệu|hồ sơ|minh chứng)|căn cứ vào (?:các|những))\b"),
        ("process_added",r"\b(?:theo dõi|giám sát|đánh giá hiệu quả|kiểm soát) (?:quá trình|việc|giáo viên|học sinh|sinh viên)\b")):
        if re.search(pattern,b) and not re.search(pattern,a):flag(code)
    if "open" in intent(a) and any(len(re.findall(r"(?:những |các )?(?:thông tin|nội dung|hoạt động|căn cứ) (?:gì|nào)",q))>1 for q in questions):
        flag("split_question")
    if "duty" not in intent(a) and "duty" in intent(b):flag("new_duty")
    if "practice" in intent(a) and "practice" not in intent(b):flag("practice_missing")
    if "open" in intent(a) and ("open" not in intent(b) or any(
            re.search(r"\b(?:không|chưa)\?",q) and "open" not in intent(q) for q in questions)):
        flag("check_open_question")
    if re.search(r"chưa (rõ|biết|thể)|không đủ",a) and not re.search(
            r"chưa (rõ|biết|thể|cho biết|xác định)|không đủ|cần (tìm hiểu|xác định)|\?",b):
        flag("uncertainty_missing")
    if any(wording(x) not in b for x in anchors):flag("anchor_missing")
    calculation=None
    if ratio is not None:
        # Explicit tuple from a single source. No guessing which group a percentage belongs to.
        n,d=ratio
        if type(n)!=int or type(d)!=int or not (0<=n<=d and d>0):
            raise ValueError("Cần tử số và mẫu số hợp lệ.")
        percents=re.findall(r"(?<![\d.,])(\d+(?:[.,]\d+)?)\s*%",b)
        if len(percents)!=1:flag("ratio_needs_scope")
        else:
            from verify import ratio as verify_ratio
            try:
                calculation=verify_ratio(n,d,percents[0]+"%")
                if calculation["status"]!="matched":flag("ratio_mismatch")
            except ValueError:flag("ratio_needs_scope")
    return dict(calculation=calculation,flags=findings,requires_verifier=True,requires_reading=True,
                source_intent=intent(a),draft_intent=intent(b),hold_for_revision=bool(findings))
