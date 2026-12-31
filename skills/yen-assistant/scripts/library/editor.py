"""Read-only analysis. Return to the exact input; never normalize the stored draft."""
from prose import *
import re,unicodedata,difflib
MAX=100000
from contextual import *
from semantic import bound,relations,validate_project
def terms(d,variant):
    if d['m'].get('binding_id'):return list(dict.fromkeys([d['m']['term'],'trong phạm vi khảo sát này',d['m']['action']]))
    return [d['m']['term'],'trong phạm vi khảo sát này','trao đổi với đồng nghiệp' if d['m']['project']=='JOB' else 'ghi nhận sự tiến bộ của học sinh']
def position(s,phrase):
    return [(n+1,j+1) for n,line in enumerate(parts(s)) for j,chunk in enumerate(re.split(r'[,;]\s+',line)) for _ in re.finditer(re.escape(phrase),norm(chunk))]
def indicators(s):
    tags=[]
    for n,line in enumerate(parts(s),1):
        v=norm(line)
        if re.search(r'\b((?:\w+ ){4,}\w+), \1(?:,|\.|$)',v[:2500]):
            tags.append(f'Câu {n} · Hai vế giống hệt nhau. Xem vế sau có bổ sung ý hay chỉ lặp lại.')
        if 'giáo viên' in v and 'đồng nghiệp' in v and re.search(r'\bhọ\b',v):
            tags.append(f'Câu {n} · “Họ” có thể là giáo viên hoặc đồng nghiệp. Xác định người phát biểu.')
        if re.search(r'ghi nhận (?:trong )?(?:cả|đủ) (?:4|bốn) tuần',v) and n==1 and 'sự tiến bộ' not in norm(s) and 'học sinh' not in norm(s):
            tags.append(f'Câu {n} · Đọc riêng chưa rõ giáo viên ghi nhận điều gì. Kiểm tra đối tượng ở câu dẫn.')
        pivot=re.split(r' để (?:xem xét|tìm hiểu|đánh giá) | là ',v)
        if len(pivot)==2:
            words=lambda x:set(re.findall(r'\w+',x))-{'đã','có','của','thì'}
            a,b=map(words,pivot)
            if len(a&b)>=7 and len(a&b)>=.70*len(a|b):
                tags.append(f'Câu {n} · Hai vế gần như cùng nội dung. Kiểm tra cách giải thích vòng quanh.')
        if re.search(r'\bhọ\b',v) and sum(w in v for w in ('giáo viên','hiệu trưởng','học sinh','phụ huynh','cán bộ quản lý'))>=2:
            tags.append(f'Câu {n} · “Họ” có nhiều đối tượng quy chiếu. Đối chiếu người nói và người thực hiện.')
        if re.match(r'(trong khi|khi|qua|từ|trong quá trình)\b.+,\s*(qua|từ|trên cơ sở)\b.+,\s*(cho thấy|phản ánh|khẳng định)\b',v):
            tags.append(f'Câu {n} · Các trạng ngữ liên tiếp có thể khiến vị ngữ thiếu chủ ngữ. Giữ ý, xác định ai hoặc dữ liệu nào cho thấy kết quả.')
        if re.match(r'để (?:xác định|đánh giá|xem xét) (.{12,120}), (?:chúng tôi |tác giả )?(?:căn cứ|dựa) vào (?:chính )?\1[.!]?$',v):
            tags.append(f'Câu {n} · Lặp lại điều cần xác định thay cho tiêu chí. Xem lại lập luận vòng quanh.')
    seen={}
    for i,line in enumerate(parts(s),1):
        v=key(line)
        if v in seen:tags.append(f'Câu {i} · Trùng nguyên câu {seen[v]}. Xem có chủ đích nhắc lại hay chép đôi.')
        seen[v]=i
    return tags
def functions(s,d,variant):
    roles=[]
    for i,line in enumerate(parts(s),1):
        for j,bit in enumerate(re.split(r'[,;]\s+| (?=và việc |nhưng |trong khi )',line),1):
            v=norm(bit)
            for word in terms(d,variant):
                if word not in v:continue
                if re.search(r'giảm|tác động|hiệu quả|có làm|đánh giá chất lượng|chưa|còn cần',v):why='kết quả hoặc giới hạn diễn giải'
                elif re.search('trong số|khi gặp|khi tìm hiểu|trong phạm vi',v):why='hoàn cảnh hoặc phạm vi'
                elif re.search('theo mục tiêu|ghi nhận|trao đổi|cho biết',v):why='hoạt động được hỏi'
                else:why='khái niệm cần đối chiếu'
                roles.append(dict(sentence=i,clause=j,phrase=word,purpose=why,excerpt=bit))
    return roles
def compare(d,base,t,variant=0):
    need(type(t)==str and len(t)<=MAX,'length')
    changes=[];phrases=[];old=norm(base);new=norm(t)
    for term in terms(d,variant):
        a,b=position(base,term),position(t,term)
        if a or b:phrases.append(dict(phrase=term,before=a,after=b))
        if len(a)!=len(b):changes.append('Số lần nhắc “'+term+'” thay đổi. Kiểm tra chức năng từng lần nhắc.')
        elif a!=b:changes.append('Vị trí nhắc “'+term+'” đã đổi câu hoặc vế dù số lần bằng nhau.')
    if old!=new:
        labels=[
        ('Chủ thể hoặc đối tượng',['giáo viên','cán bộ quản lý','học sinh','hiệu trưởng','đồng nghiệp']),
        ('Quan hệ giữa các vế',['song','tuy nhiên','vì vậy','do đó','cho nên','bởi vậy','ngược lại','mặt khác','nếu như','nếu','thì','bởi vì','vì','nên','dẫu','mặc dù','trong khi']),
        ('Mức khẳng định hoặc phủ định',['không','chưa','cần','đã chứng minh','có thể','cùng một vấn đề','hai vấn đề','bảo đảm','khẳng định','đều']),
        ('Điều kiện đếm',['ít nhất','trở lên','trong cả','không tuần nào','bỏ trống','hợp lệ','đủ bốn','tất cả'])]
        for title,words in labels:
            rx=r'(?<!\w)(?:'+'|'.join(map(re.escape,words))+r')(?!\w)'
            if re.findall(rx,old)!=re.findall(rx,new):changes.append(title+' đã thay đổi. Đọc đối chiếu phần được đánh dấu.')
        if re.findall(r'\d+(?:[.,]\d+)?%?',old)!=re.findall(r'\d+(?:[.,]\d+)?%?',new):changes.append('Có thay đổi số liệu hoặc mốc thời gian.')
        if len(parts(t))!=len(parts(base)):changes.append('Số câu thay đổi. Kiểm tra vị trí ngắt mạch và câu bị tách hoặc ghép.')
        if sorted(parts(t))==sorted(parts(base)) and parts(t)!=parts(base):changes.append('Thứ tự câu hoặc đoạn đã đổi.')
        for actor in ['giáo viên','đồng nghiệp','hiệu trưởng']:
            def verbs(z):return re.findall(r'\b'+actor+r' (?:cũng |có |đã |cho biết )?(ghi nhận|trao đổi|thực hiện|đánh giá|giảm|báo cáo)',z)
            if verbs(old)!=verbs(new):changes.append('Vai trò của '+actor+' trong hành động đã đổi. Xem lại ai làm gì, với ai.')
        units=r'\b(?:số |mỗi |\d+ |một |hai |ba |bốn |không )(tuần|tiết|buổi|ngày|lần|giờ|tháng)\b'
        if re.findall(units,old)!=re.findall(units,new):changes.append('Đơn vị đo hoặc kỳ đo đã thay đổi. Phân biệt số tuần có thực hiện với số lần hay số tiết.')
    chunks=[]
    if norm(t)!=norm(base):
        a=re.findall(r'\S+\s*',base);b=re.findall(r'\S+\s*',t)
        if len(a)+len(b)<=2200:
            for tag,i,j,k,l in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
                if tag!='equal':chunks.append(dict(at=i+1,before=''.join(a[i:j]),after=''.join(b[k:l])))
        else:changes.append('Bản dài. Đối chiếu theo vế và đoạn, không dựng khác biệt từng từ.')
    return dict(same=t==base,equivalent=key(t)==key(base),purposes=functions(t,d,variant),phrases=phrases,changes=changes,edits=chunks,signals=indicators(t),sentences=len(parts(t)))
def limited(d,s):
    c=d['counts'];a=d['a'];n=d['n'];m=d['m'];v=norm(s).strip(' .!?')
    def out(level,reason):return dict(text=s,level=level,reason=reason,can_cite=False)
    def test(ok,reason):return out('match' if ok else 'issue',reason)
    def issue(reason):return out('issue',reason)
    def read():return out('read','Chưa tách được đầy đủ mệnh đề. Cần đối chiếu thủ công với dòng W4.')
    if s.strip() in candidates(d):return out('match',f'Đúng bản đã liên kết với {a}/{n} người ở mức 4 tuần.')
    if m['project']=='IEP' and 'trao đổi' in v or m['project']=='JOB' and 'ghi nhận' in v:
        return issue('Khác chỉ báo của nguồn đang mở.')
    if re.search(r'cán bộ quản lý|hiệu trưởng|số học sinh|học sinh .*đã tiến bộ',v):
        return issue('W4 đếm giáo viên tự báo cáo, chưa đo kết quả của học sinh hoặc ý kiến của cán bộ quản lý.')
    if re.search(r'lần đo sau|đợt sau|tăng từ|giảm từ|theo dõi dọc|trước can thiệp',v):
        return issue('Bản sửa phiếu không phải lần đo tiếp theo. Khảo sát chỉ có một mốc.')
    limit=r'(?:(?:ngay )?trong nhóm tham gia,? (?:cũng )?)?(?:chưa|không) (?:thể |đủ căn cứ (?:để )?)?(?:khẳng định|kết luận|xác định|suy ra)'
    if re.search(r'toàn tỉnh|trong tỉnh|tất cả các trường|toàn bộ giáo viên|cả nước|đại diện cho',v) and not re.match(limit,v):
        return issue('Mẫu tự nguyện chỉ cho phép mô tả trong nhóm trả lời.')
    if re.search(r'bảo đảm|nhờ đó|đã làm giảm|đã làm tăng|giúp giảm|chứng tỏ|chứng minh|khiến|nguyên nhân|dẫn đến|nhờ vậy',v) and not re.match(limit,v):
        return issue('Thiết kế cắt ngang không kiểm tra hiệu quả hay quan hệ nhân quả.')
    if re.search(r'bỏ trống|ô trống|để trống',v) and re.search(r'gộp|cộng vào|xem là|coi là|tương đương|chính là|tính như',v):
        return issue(f'Tách {c[5]} ô trống khỏi {c[0]} câu trả lời mức 0 tuần.')
    if v.count('họ') and 'cho rằng' in v:return issue('Nguồn không ghi nhận phát biểu hay cảm nhận cá nhân.')
    if re.fullmatch(limit+r' (?:được )?(?:người trao đổi thường xuyên hơn sẽ giảm được nhiều áp lực hơn|việc trao đổi (?:với đồng nghiệp )?(?:sẽ |đã )?(?:giúp |làm )?giảm (?:được )?áp lực(?: nghề nghiệp)?|hiệu quả của việc trao đổi với đồng nghiệp)',v) and m['project']=='JOB':
        return out('match',m['limit'])
    if re.search(r'\d+(?:[,.]\d+)?%',v):
        numbers=re.findall(r'(\d+(?:[,.]\d+)?)%',v)
        if re.search(r'cả (?:4|bốn) tuần|đủ (?:4|bốn) tuần|mức (?:4|bốn) tuần',v):
            if any(x.replace('.',',')!=pct(a,n)[:-1] for x in numbers):return issue(f'Tỷ lệ mức 4 tuần phải tính {a}/{n} = {pct(a,n)} theo độ chính xác một chữ số.')
        if re.search(r'ít nhất một lần|ít nhất (?:một|1) tuần',v) and pct(a,n) in v:
            return issue(f'Ít nhất một tuần gồm {n-c[0]} người. {a} chỉ là nhóm đủ bốn tuần.')
    if 'đa số' in v and re.search(r'4 tuần|bốn tuần',v) and a*2<=n and not re.search('không|chưa',v):
        return issue(f'Mức 4 tuần có {a}/{n}, chưa quá nửa. Mức phổ biến nhất khác với đa số.')
    # Only accept fully accounted clauses. Unknown additions always return to the reader.
    if re.search(r'(?:tuần nào cũng|đủ bốn tuần|cả bốn tuần)',v) and 'ít hơn' in v and 'không trao đổi tuần nào' in v and a>=c[0]:
        return issue(f'Mức 4 tuần có {a} người, mức 0 có {c[0]} người. So sánh sai chiều.')
    if re.search(r'không (?:thực hiện|ghi nhận|trao đổi)',v) and '200 giáo viên' in v:
        return issue(f'Mức 0 có {c[0]} trong {n} người trả lời hợp lệ, không gộp {c[5]} ô trống.')
    if re.fullmatch(r'mức (?:4|bốn) tuần (?:có nhiều giáo viên lựa chọn nhất|được chọn nhiều nhất),? (?:nhưng|song) (?:số người chọn mức này )?(?:vẫn )?(?:ít hơn|chưa (?:tới|đến)) (?:một )?nửa(?: số giáo viên trả lời hợp lệ)?',v):
        return test(a>max(c[:4]) and a*2<n,f'Mức 4 tuần có {a} lượt, cao nhất trong các mức còn lại là {max(c[:4])}, nửa mẫu là {n/2:g}.')
    units={'không':0,'một':1,'hai':2,'ba':3,'bốn':4,'năm':5,'sáu':6,'bảy':7,'tám':8,'chín':9,'mười':10,'mười hai':12,'hai mươi':20}
    def num(x):return units.get(x,int(x) if x.isdecimal() else -1)
    number=r'(\d+|mười hai|hai mươi|không|một|hai|ba|bốn|năm|sáu|bảy|tám|chín|mười)'
    g=re.fullmatch(r'(?:trong )?'+number+r' phiếu,? (?:có )?'+number+r' phiếu (?:để |bỏ )?trống,? (?:còn |và )?'+number+r' phiếu (?:có thông tin về số tuần trao đổi với đồng nghiệp|hợp lệ|có câu trả lời)',v)
    if g:return test(list(map(num,g.groups()))==[sum(c),c[5],n],f'{sum(c)} phiếu trừ {c[5]} ô trống còn {n}.')
    g=re.fullmatch(number+r' giáo viên ghi không tuần nào và '+number+r' giáo viên bỏ trống tạo thành hai nhóm khác nhau, do đó chỉ nhóm thứ nhất được tính trong mẫu số của câu hỏi',v)
    if g:return test(list(map(num,g.groups()))==[c[0],c[5]],f'{c[0]} phiếu mức 0 hợp lệ, {c[5]} ô trống không tính.')
    g=re.fullmatch(r'nếu chỉ xét số tuần có trao đổi, hai nhóm giáo viên ghi bốn tuần và không tuần nào chênh nhau '+number+r' người, còn nếu xét mức giảm áp lực thì chưa có số liệu để so sánh hai nhóm',v)
    if g and m['project']=='JOB':return test(abs(a-c[0])==num(g[1]),f'Chênh lệch tuyệt đối giữa {a} và {c[0]} là {abs(a-c[0])}. Chưa đo hiệu quả.')
    return read()
def claim(d,s):
    if d['m'].get('binding_id'):return bound(d,s)
    need(d['m']['project'] in TOPICS,'unknown')
    return context(d,s) or evaluate(d,s,limited)
def inspect(d,text,variant=0,base=None):
    need(type(variant)==int and variant in (0,1),'variant')
    base=candidates(d)[variant] if base is None else base;style=compare(d,base,text,variant)
    statements=parts(text)
    need(len(statements)<=1500,'sentences')
    validate_project(d)
    rows=relations(connect([claim(d,p) for p in statements],d),d)
    cursor=0
    for i,q in enumerate(rows):
        s=q['text'];idx=text.index(s,cursor);cursor=idx+len(s)
        q.update(start=idx,end=cursor,number=i+1,source=d['loc'],activity=d['m']['action'],clauses=[])
        # Index exact spans of the original, even when interpretation is pending.
        for part in re.finditer(r'.+?(?=;\s+|,\s+(?:còn |nhưng |song |tuy nhiên)| và (?=(?:có )?\d+ giáo viên )|$)',s,re.S):
            v=part.group().strip(' ;,')
            if not v:continue
            start=part.start()+part.group().index(v)
            sub=re.sub(r'^(?:và |còn |nhưng |song |tuy nhiên,? )','',v)
            check=claim(d,sub) if len(sub)<len(s) else q
            q['clauses'].append(dict(start=idx+start,end=idx+start+len(v),text=v,level=check['level'],reason=check['reason']))
    
    return dict(text=text,style=style,rows=rows,style_review=bool(style['signals']),hold=(not rows or (not any(q['level']=='match' for q in rows) and not (d['m'].get('binding_id') and any('Câu hỏi' in q['reason'] for q in rows) and any('câu hỏi gốc' in q['reason'] for q in rows)))) or any(q['level'] not in ('match','context') for q in rows),can_cite=False)
