"""Bounded W4 grammar. All offsets, wording and evidence retain their own identity."""
from prose import *
import re,unicodedata
def norm(s):
    return ' '.join(unicodedata.normalize('NFC',s).casefold().split())
def parts(t):
    # Line wrapping alone is not a sentence boundary.
    return [p.strip() for p in re.split(r'(?<=[.?!])\s+|\r?\n[ \t]*\r?\n+',t) if p.strip()]
def key(s):
    v=norm(s).rstrip('.')
    v=re.sub(r'\s+([,;:])',r'\1',v)
    return re.sub(r'\bbốn(?= tuần\b)','4',v)
words='không một hai ba bốn năm sáu bảy tám chín mười'.split()
def number(w):
    if w.isdecimal():return int(w) if len(w)<8 else -1
    return words.index(w) if w in words else {'mười hai':12,'hai mươi':20}.get(w,-1)
N=r'(?:\d{1,7}|mười hai|hai mươi|'+'|'.join(words)+')'
period=r'(?P<op>mức |từ |ít nhất |tối thiểu |tối đa |không quá |nhiều nhất |đúng |đủ |cả |trong cả |trên |dưới )?(?P<week>'+N+r') tuần(?P<up> trở lên| trở xuống)?'
people=r'(?P<hits>'+N+r') (?:người|giáo viên|phiếu)'
total=r'(?P<n>'+N+r') (?:giáo viên trả lời|người trả lời|phiếu|câu trả lời)(?: hợp lệ| có thông tin)?'
action=r'(?:cho biết )?(?:đã )?(?:chọn |lựa chọn |ghi |báo cáo |ghi nhận (?:sự tiến bộ của học sinh )?|trao đổi (?:với đồng nghiệp )?)?'
ratio=r'(?:,? (?:chiếm |tương ứng |bằng )?(?P<percent>\d{1,3}(?:[.,]\d{1,4})?)%)?'
forms=[
    r'(?:trong|trong số|trên tổng số|tính trên) '+total+r',? (?:có )?'+people+' '+action+period,
    r'(?:có |trong số )?(?P<hits>'+N+r')(?: trong (?:số )?|/| trên )(?P<n>'+N+r') giáo viên(?: trả lời hợp lệ)? '+action+period+r'(?: làm việc gần nhất)?',
    r'(?:có )?'+people+' '+action+period+r'(?:,? (?:trong|trên|trong số) '+total+r')?',
    r'(?:ở )?'+period+r' (?:có|được) '+people+r'(?: lựa chọn| chọn)?',
    r'(?:số|tổng số) giáo viên '+action+period+r' (?:là|gồm) (?P<hits>'+N+r')(?: người)?(?:,? (?:tính )?trên '+total+r')?',
    r'(?:trong (?:số )?)?'+total+r', (?:số người (?:báo cáo )?|có )?'+action+period+r' (?:là |có )?(?P<hits>'+N+r')(?: người)?']
patterns=[re.compile(f+ratio) for f in forms]
def measure(d,levels,denom=None):
    den=list(range(5)) if denom is None else list(denom)
    vals=[r['W4'] for r in d['rows'] if r['W4'] in den]
    hits=sum(x in levels for x in vals)
    need(hits==sum(d['counts'][i] for i in levels) and len(vals)==sum(d['counts'][i] for i in den),'Bảng và phiếu lệch nhau.')
    return dict(levels=list(levels),eligible=den,count=hits,total=len(vals),percent=pct(hits,len(vals)),
                source=d['loc'],population=d['m']['population'],unit='giáo viên')
def desc(q):
    a=q['levels'];rule=' + '.join(str(i) for i in a)
    return f"Mức {rule} tuần · {q['count']}/{q['total']} giáo viên ({q['percent']})."
def result(s,kind,why,*basis):
    return dict(text=s,level=kind,reason=why,metrics=list(basis),can_cite=False)
def calculated(d,s,v):
    for pattern in patterns:
        hit=pattern.fullmatch(v)
        if not hit:continue
        g=hit.groupdict();i=number(g['week']);op=(g['op'] or '').strip();end=(g['up'] or '').strip()
        if not 0<=i<=4:return result(s,'issue','Chỉ có các mức từ 0 đến 4 tuần.')
        if end and op not in ('','mức','từ','ít nhất','tối thiểu','không quá','tối đa') or op=='từ' and not end or end=='trở lên' and op in ('không quá','tối đa') or end=='trở xuống' and op in ('ít nhất','tối thiểu'):
            return result(s,'read','Đọc lại hai dấu hiệu giới hạn trong cùng một điều kiện.')
        if end=='trở lên' or op in ('ít nhất','tối thiểu'):levels=range(i,5)
        elif end=='trở xuống' or op in ('tối đa','không quá','nhiều nhất'):levels=range(i+1)
        elif op=='trên':levels=range(i+1,5)
        elif op=='dưới':levels=range(i)
        else:levels=[i]
        if not levels:return result(s,'read','Không có mức nào thỏa điều kiện đếm.')
        q=measure(d,levels)
        ok=number(g['hits'])==q['count'] and (not g.get('n') or number(g['n'])==q['total'])
        if g.get('percent'):ok=ok and g['percent'].replace('.',',')+'%'==q['percent']
        return result(s,'match' if ok else 'issue',desc(q),q)
def evaluate(d,s,fallback):
    v=key(s);job=d['m']['project']=='JOB';a=d['a'];n=d['n'];c=d['counts']
    if v.endswith(('?','!')):return result(s,'read','Cần phân biệt câu hỏi và phát biểu khẳng định.')
    m4=measure(d,[4])
    if any(v==key(t) for t in candidates(d)):
        return result(s,'match',desc(m4)+' Giữ nguyên vế giới hạn diễn giải.',m4)
    if (not job and 'trao đổi' in v) or (job and 'ghi nhận' in v):
        return result(s,'issue','Khác chỉ báo của nguồn đang mở.')
    def test(ok,msg,*basis):return result(s,'match' if ok else 'issue',msg,*basis)
    def percent(val,q):return val.replace('.',',')+'%'==q['percent']
    if re.search(r'(?:hệ quả tất yếu|tất yếu dẫn đến|xác nhận cả \d+ học sinh|chắc chắn làm giảm)',v):
        return result(s,'issue','W4 không đo tác động, thay đổi áp lực hay kết quả thực tế của học sinh.')
    if '0 tuần' in v and 'mẫu số' in v and re.search('không tính|loại bỏ',v):
        return result(s,'issue',f'Phải giữ {c[0]} câu trả lời 0 tuần trong {n} câu hợp lệ nếu tính tỷ lệ chung.')
    g=re.fullmatch(r'trong (?:số )?những (?:giáo viên|người) (?:cho biết có |đã )?(?:ghi nhận sự tiến bộ của học sinh|trao đổi với đồng nghiệp) ít nhất (?:một|1) tuần, (?:có (\d+) trong (\d+) người đã (?:ghi nhận|trao đổi) cả 4 tuần|tỷ lệ (?:trao đổi|ghi nhận) đủ 4 tuần là ([\d,.]+)%)',v)
    if g:
        q=measure(d,[4],range(1,5));ok=percent(g[3],q) if g[3] else (int(g[1]),int(g[2]))==(a,q['total'])
        return test(ok,'Chỉ xét nhóm từ 1 tuần trở lên. '+desc(q),q)
    g=re.fullmatch(r'cứ khoảng ('+N+r') giáo viên trả lời hợp lệ thì có ('+N+r') người cho biết tuần nào cũng (?:ghi nhận sự tiến bộ của học sinh theo mục tiêu kế hoạch|trao đổi với đồng nghiệp) trong 4 tuần được hỏi',v)
    if g:
        size,num=map(number,g.groups())
        if size<2 or num in (0,size) and a not in (0,n):return result(s,'read','Làm tròn làm mất nhóm có trả lời. '+desc(m4),m4)
        return test(0<=num<=size and abs(a*size/n-num)<0.5,desc(m4),m4)
    if re.fullmatch(r'ở nhóm trả lời hợp lệ, cứ mười người lại có hơn năm người tuần nào cũng trao đổi với đồng nghiệp',v):
        return test(a*2>n,'So với ngưỡng quá nửa. '+desc(m4),m4)
    g=re.fullmatch(r'mức ('+N+r') tuần được lựa chọn (nhiều|ít) hơn mức ('+N+r') tuần ('+N+r') người',v)
    if g and max(number(g[1]),number(g[3]))<=4:
        x=measure(d,[number(g[1])]);y=measure(d,[number(g[3])])
        return test((x['count']-y['count'])*(1 if g[2]=='nhiều' else -1)==number(g[4]),desc(x)+' '+desc(y),x,y)
    g=re.fullmatch(r'số người chọn 0 tuần (ít|nhiều) hơn số người bỏ trống ('+N+r') người',v)
    if g:return test((c[0]-c[5])*(1 if g[1]=='nhiều' else -1)==number(g[2]),f'{c[0]} câu mức 0 và {c[5]} ô trống.',measure(d,[0]))
    g=re.fullmatch(r'số người (?:ghi nhận|trao đổi) ít nhất một tuần nhiều hơn số người (?:ghi nhận|trao đổi) đủ 4 tuần là (\d+) người',v)
    if g:
        q=measure(d,range(1,5))
        return test(q['count']-a==int(g[1]),desc(q)+' '+desc(m4),q,m4)
    g=re.fullmatch(r'tỷ lệ ([\d,.]+)% là tỷ lệ giáo viên cho biết đã ghi nhận đủ 4 tuần, chứ chưa phải là tỷ lệ học sinh có tiến bộ',v)
    if g:return test(percent(g[1],m4),'Đơn vị là giáo viên. '+desc(m4),m4)
    g=re.fullmatch(r'dẫu mức không tuần nào chỉ có (\d+) người lựa chọn, chúng tôi vẫn đưa (\d+) người này vào số người trả lời hợp lệ, bởi họ đã trả lời câu hỏi về số tuần có trao đổi',v)
    if g:return test(int(g[1])==int(g[2])==c[0],'Giữ người chọn mức 0 trong mẫu số.',measure(d,[0]))
    if job and re.fullmatch(r'không có cơ sở để cho rằng cứ thêm một tuần trao đổi với đồng nghiệp, áp lực nghề nghiệp của giáo viên sẽ giảm thêm một mức',v):
        return result(s,'match',d['m']['limit'])
    one=calculated(d,s,v)
    if one:return one
    # Bounded coordination. Never accept only the first recognized clause.
    chunks=re.split(r';\s*|, còn | và (?=(?:có )?\d+ (?:người|giáo viên) )',v)
    if 1<len(chunks)<=12:
        points=[calculated(d,p,p) for p in chunks]
        if all(points):
            return result(s,'issue' if any(r['level']=='issue' for r in points) else 'read' if any(r['level']=='read' for r in points) else 'match',
               ' '.join(f"Vế {i+1} · {p['reason']}" for i,p in enumerate(points)),*[m for p in points for m in p['metrics']])
    old=fallback(d,s)
    return dict(old,metrics=[])
def proof_lines(rows):
    return '\n'.join(f"Câu {i} · {x['reason']}" for i,x in enumerate(rows,1))
def metrics(rows):
    return [(i,q) for i,r in enumerate(rows,1) for q in r['metrics']]
