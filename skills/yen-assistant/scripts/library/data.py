"""Paired miniature synthetic libraries. Only pinned materials are read."""
from pathlib import Path
from decimal import Decimal,ROUND_HALF_UP
import csv,hashlib,json,io,random
R=Path(__file__).resolve().parent
ROOT=R/'library'
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(o):return sha(json.dumps(o,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode())
def read(f):return json.loads(f.read_bytes())
def save(f,o):f.write_text(json.dumps(o,ensure_ascii=False,indent=2,allow_nan=False),'utf8')
def need(test,msg):
    if not test:raise ValueError(msg)
def pct(a,n):return str((Decimal(a)*100/n).quantize(Decimal('0.1'),rounding=ROUND_HALF_UP)).replace('.',',')+'%'
TOPICS={
'IEP':dict(title='Theo dõi kế hoạch giáo dục cá nhân',population='giáo viên tiểu học trực tiếp dạy học sinh khuyết tật học hòa nhập',topic='việc ghi nhận sự tiến bộ của học sinh',context='khi thực hiện kế hoạch giáo dục cá nhân',action='ghi nhận sự tiến bộ của học sinh theo mục tiêu của kế hoạch giáo dục cá nhân',term='kế hoạch giáo dục cá nhân',scope='các trường tiểu học',question='Việc ghi nhận có phản ánh chất lượng thực hiện kế hoạch giáo dục cá nhân hay không?',limit='Chưa đo chất lượng thực hiện kế hoạch hoặc mức tiến bộ thực tế của học sinh.'),
'JOB':dict(title='Áp lực nghề nghiệp và trao đổi với đồng nghiệp',population='giáo viên tiểu học từng gặp áp lực nghề nghiệp trong kỳ khảo sát',topic='việc trao đổi với đồng nghiệp',context='khi gặp áp lực nghề nghiệp',action='trao đổi với đồng nghiệp khi gặp áp lực nghề nghiệp',term='áp lực nghề nghiệp',scope='các trường tiểu học',question='Việc trao đổi có làm giảm áp lực nghề nghiệp hay không?',limit='Chưa đo mức áp lực trước và sau khi trao đổi hoặc hiệu quả của cách ứng phó.')}
def wording(m,a,n):
    if m.get('binding_id'):
        from projects import sentence
        return sentence(m,a,n,0)
    need(m['project'] in TOPICS,'Chưa khai báo đề tài.')

    if m['project']=='IEP':
        return (f"Trong số {n} giáo viên trả lời câu hỏi về việc ghi nhận sự tiến bộ của học sinh theo mục tiêu của kế hoạch giáo dục cá nhân, có {a} giáo viên ({pct(a,n)}) cho biết đã thực hiện công việc này trong cả 4 tuần làm việc gần nhất, song từ việc giáo viên có ghi nhận sự tiến bộ của học sinh đến việc đánh giá chất lượng thực hiện kế hoạch giáo dục cá nhân của giáo viên còn cần có thêm những minh chứng về nội dung ghi nhận và việc sử dụng những ghi nhận đó.")
    return (f"Trong số {n} giáo viên trả lời câu hỏi về việc trao đổi với đồng nghiệp khi gặp áp lực nghề nghiệp, có {a} giáo viên ({pct(a,n)}) cho biết đã trao đổi với đồng nghiệp trong cả 4 tuần làm việc gần nhất, tuy nhiên, việc giáo viên trao đổi với đồng nghiệp khi gặp áp lực nghề nghiệp và việc trao đổi ấy có làm giảm áp lực nghề nghiệp của giáo viên hay không là hai vấn đề cần được xem xét riêng.")
def evidence(m):
    return f"{m['project']} · {m['source']} · bản {m['rev']} · bảng tần số mô phỏng · W4"

def catalog():
    meta={}
    for k in TOPICS:
        for v in (1,2):
            m=dict(TOPICS[k],project=k,source=k+'01',rev=v,key=f'{k}01-v{v}',pdf=None)
            m['prompt']='Trong 4 tuần làm việc gần nhất, có bao nhiêu tuần thầy/cô đã '+m['action']+'?'
            m['csv']=digest(rows(k,v))
            meta[m['key']]=m
    return meta
def rows(k,v):
    c=[12,18,37,48,77,8] if k=='IEP' else [34,39,46,36,35,10]
    if v==2:c[0]-=3;c[4]+=3
    return [dict(id=f'GV{i+1:04}',W4=a) for i,a in enumerate(a for a,n in zip([0,1,2,3,4,None],c) for _ in range(n))]
def source(root,pid,rev,with_pdf=True):
    if pid not in TOPICS:
        from projects import builtin
        d=builtin(root,pid,rev)
        return d if with_pdf else d['m']
    m=catalog()[f'{pid}01-v{rev}']
    if not with_pdf:return m
    records=rows(pid,rev)
    counts=[sum(r['W4']==i for r in records) for i in (0,1,2,3,4,None)]
    n=sum(counts[:5]);a=counts[4]
    return dict(m=m,rows=records,counts=counts,n=n,a=a,quote='W4 '+' '.join(map(str,counts)),text=wording(m,a,n),loc=evidence(m),pdf=None)
