"""Identify sentence pairs first, then compare clauses inside each pair."""
from editor import *
def units(s):
    return re.split(r'(?<!\d)[,;]\s+|(?<=\d)[,;]\s+',s) if s else []
def focus(d,base,text):
    orig,now=parts(base),parts(text)
    pairs=difflib.SequenceMatcher(None,list(map(norm,orig)),list(map(norm,now)),autojunk=False)
    changes=[]
    for tag,i,j,a,b in pairs.get_opcodes():
        if tag=='equal':continue
        for off in range(max(j-i,b-a)):
            u=orig[i+off] if i+off<j else ''
            v=now[a+off] if a+off<b else ''
            diff=compare(d,u,v)
            def describe(c):
                line=norm(c);labels=[]
                if re.search(r'\b(trong số|trong phạm vi|trong quá trình|khi xem xét)\b',line):labels.append('phạm vi')
                if re.search(r'\b(có \d+|cho biết|trả lời|báo cáo)\b',line):labels.append('nhóm hoặc kết quả tự báo cáo')
                if re.search(r'\b(song|chưa|còn cần|căn cứ|không thể)\b',line):labels.append('giới hạn suy luận')
                return dict(text=c,roles=labels,terms=[s for s in terms(d,0) if s in line])
            changes.append(dict(old=i+off+1 if u else None,new=a+off+1 if v else None,
                before=[describe(c) for c in units(u)],after=[describe(c) for c in units(v)],alerts=diff['changes']))
    return changes
