"""Narrow, abstaining rules for a single correlation in one cross-sectional sample."""
import re,unicodedata
def clean(s):
    return " ".join(unicodedata.normalize("NFC",s).casefold().split()).strip(". ")
def split(text):
    return [clean(t) for t in re.split(r"(?<=[.!?])\s+|[;\n]+",text) if clean(t)]
LIMITS=[
 r"(?:phát biểu|nhận xét|kết quả|kết luận|số liệu)(?: này| trên)? chỉ (?:mô tả|áp dụng (?:với|cho)|phản ánh|giới hạn (?:ở|trong)) (?:nhóm|mẫu|những người)(?: đã)?(?: tham gia| được khảo sát| khảo sát| nghiên cứu)?",
 r"(?:(?:thiết kế cắt ngang|dữ liệu|khảo sát|kết quả|số liệu|điều này)(?: này| trên)? )?(?:không|chưa|không thể|chưa thể|không cho phép|chưa cho phép|chưa đủ (?:để|căn cứ để)|không thể từ đó) (?:suy ra|xác định|kết luận|khẳng định|chứng minh|quy kết|suy diễn)(?: được| về)? (?:mối |chiều |quan hệ |mối quan hệ |liên hệ |tác động )?nhân quả",
 r"(?:these observations|these data|the results|the findings|this study|the association|this association|this correlation|this design|the data|we) (?:do not|does not|cannot|can not|did not) (?:establish|prove|infer|demonstrate|imply|show) (?:a causal (?:mechanism|effect|link|relationship)|causality|cause and effect|causation)",
 r"(?:không|chưa) (?:thể )?(?:suy rộng|khái quát)(?: kết quả)? (?:ra ngoài mẫu|cho quần thể|cho các trường khác)",
 r"(?:các )?(?:biến|số liệu|dữ liệu) (?:được )?(?:đo|thu thập|ghi nhận) (?:tại |ở )?(?:cùng )?một thời điểm"
]
def limitation(s):
    return any(re.fullmatch(p,clean(s)) for p in LIMITS)
RISKS={
 "causal":r"nhân quả|nhờ |thúc đẩy|cải thiện|làm (?:tăng|giảm)|dẫn tới|gây |khiến|quyết định|hệ quả|tác động|nguyên nhân|do đó|caus|improv|drives|brings about|results? in",
 "attribution":r"tác giả|khuyến (?:cáo|nghị)|đề xuất|kiến nghị|chính sách|recommen|propos|authors?",
 "design":r"theo dõi|trước và sau|thực nghiệm|ngẫu nhiên|dọc|nhiều năm|nhiều đợt|nhiều lần|tái đo|longitudinal|follow.up|randomi[sz]|trial|years",
 "scope":r"chưa (?:được )?khảo sát|địa phương|địa bàn|toàn |tất cả|mọi |bất kể|đại diện|quốc gia|quần thể|cả nước|nationwide|univers|other schools|every |all ",
 "magnitude":r"gấp|phần trăm|lần|vượt trội|mạnh hơn|rất mạnh|lớn hơn|kém hơn|double|twice|fold|triple|stronger|\d|[%≤≥]",
 "direction":r"không có|đảo chiều|trái dấu|ngược lại|no association|no relationship"
}
def risk(s):
    return next((k for k,p in RISKS.items() if re.search(p,clean(s))),"unmapped")
def statement(x,y,sign):
    return f"Trong mẫu khảo sát, {x} có tương quan {'thuận' if sign>0 else 'nghịch'} với {y}."
def assess(text,x,y,sign):
    """No automatic approval of unmatched clauses, implicit claims or null effects."""
    phrases=split(text)
    if not phrases or not sign or clean(x)==clean(y):return ['unmapped']
    errors=[];matched=0
    for part in phrases:
        if limitation(part):continue
        part=re.sub(r"^(?:trong (?:mẫu|nhóm)(?: khảo sát| nghiên cứu| được khảo sát)?|ở nhóm tham gia|in this sample|among respondents),? ","",part)
        part=re.sub(r" (?:trong mẫu(?: khảo sát| nghiên cứu)?|ở nhóm được hỏi|in this sample)$","",part)
        found=False
        for left,right in ((x,y),(y,x)):
            a,b=re.escape(clean(left)),re.escape(clean(right))
            for direction,words in [(1,"thuận|dương|cùng chiều|positive"),(-1,"nghịch|âm|ngược chiều|negative|inverse")]:
                patterns=[a+r" (?:có |có mối )?(?:tương quan|liên hệ|liên quan|liên kết) (?:"+words+r") với "+b,
                          a+r" và "+b+r" (?:có |có mối )?(?:liên hệ|liên quan|tương quan|biến thiên) (?:"+words+r")",
                          a+r" (?:was |is )?"+("positively" if direction==1 else "negatively")+" correlated with "+b,
                          a+r" and "+b+r" (?:showed|had) (?:a|an) (?:"+words+r") (?:association|correlation)"]
                if any(re.fullmatch(p,part) for p in patterns):
                    matched+=1;found=True
                    if (direction>0)!=(sign>0):errors.append('direction')
        if not found:errors.append(risk(part))
    if not matched and not errors:errors.append('missing_claim')
    return sorted(set(errors))
