"""One verification contract for project registers and writing. No access to the profile."""
import re
import review

FIELDS="mode project brief draft sha256 evidence basis claims output exceptions manual_review".split()
NEGATIVE=re.compile(r"\b(?:chua (?:du |co |duoc |the |lam |xac |kiem|doi chieu|ra soat|tinh|doc|tim|ro)|"
    r"khong (?:du |co |the |xac |khop|tim|phu hop)|thieu (?:nguon|can cu|du lieu|bang chung)|"
    r"mau thuan|sai (?:so lieu|mau so|tu so)|can (?:kiem|doi chieu|bo sung)|"
    r"pending|unverified|not verified|insufficient|unsupported|contradicted|not checked)")
def require(ok,msg):
    if not ok:raise ValueError(msg)

def valid_id(k):
    return isinstance(k,str) and re.fullmatch("[A-Z][A-Z0-9_-]{1,31}",k)

def validate(report,expected):
    require(isinstance(report,dict) and set(report)==set(FIELDS)|{"findings"},
            "Cần báo cáo theo từng mã nhận định, gồm basis, claims và output.")
    require(all(report[k]==v for k,v in expected.items()) and report["exceptions"]==[] and
            report["manual_review"]==[],"Báo cáo khác bản hoặc còn điểm chờ.")
    require(isinstance(report["basis"],str) and re.fullmatch("[a-f0-9]{64}",report["basis"]) and
            (report["output"] is None or valid_id(report["output"])),"Thiếu dấu căn cứ hay mã sản phẩm.")
    claims=report["claims"]
    rows=report["findings"]
    require(isinstance(claims,dict) and claims and isinstance(rows,list) and len(rows)==len(claims),
            "Phải có đúng một kết quả cho mỗi nhận định.")
    seen=set()
    for row in rows:
        require(isinstance(row,dict) and set(row)=={"claim","status","links","note"},
                "Cần ghi mã nhận định, trạng thái, vị trí đối chiếu và kết quả.")
        key=row["claim"]
        require(valid_id(key) and key in claims and key not in seen,"Mã nhận định thiếu, trùng hoặc ngoài phạm vi.")
        seen.add(key)
        links=claims[key]
        require(isinstance(links,dict) and links and row["links"]==links and
                all(valid_id(k) and isinstance(v,str) and v.strip() for k,v in links.items()),
                key+" thiếu hoặc sai vị trí bảng, nguồn.")
        note=row["note"]
        require(row["status"]=="verified" and isinstance(note,str) and 12<=len(note.strip())<=1200 and
                not NEGATIVE.search(review.normalize(note)),
                key+" chưa đủ căn cứ hoặc lời nhận xét cần người kiểm tra lại.")
    return {k:report[k] for k in FIELDS}
