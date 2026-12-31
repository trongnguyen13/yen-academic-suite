"""Simulation only. A project describes one repeated weekly activity reported by teachers."""
from data import *
import re,unicodedata
from copy import deepcopy
def load_profiles(root=ROOT):
    return {'HTR': {'title': 'Quản lý hoạt động dạy học của hiệu trưởng', 'project': 'HTR', 'source': 'HTR01', 'key': 'HTR01-v1', 'rev': 1, 'population': 'giáo viên tiểu học trực tiếp giảng dạy trong thời gian khảo sát', 'scope': 'các trường tiểu học', 'topic': 'việc giáo viên nhận được phản hồi của hiệu trưởng về việc kiểm tra hồ sơ dạy học', 'term': 'kiểm tra hồ sơ dạy học', 'context': 'trong công tác quản lý hoạt động dạy học của hiệu trưởng', 'action': 'nhận được phản hồi của hiệu trưởng về việc kiểm tra hồ sơ dạy học', 'question': 'Phản hồi có làm thay đổi chất lượng dạy học hay không?', 'limit': 'Chưa đo số lần hiệu trưởng kiểm tra, chất lượng phản hồi hoặc thay đổi trong dạy học.', 'prompt': 'Trong 4 tuần làm việc gần nhất, có bao nhiêu tuần thầy/cô đã nhận được phản hồi của hiệu trưởng về việc kiểm tra hồ sơ dạy học?', 'aliases': ['nhận được ý kiến phản hồi của hiệu trưởng', 'nhận được phản hồi của hiệu trưởng', 'nhận được phản hồi', 'tiếp nhận ý kiến phản hồi của hiệu trưởng sau khi kiểm tra hồ sơ dạy học'], 'triggers': ['quản lý của hiệu trưởng', 'phản hồi của hiệu trưởng', 'kiểm tra hồ sơ dạy học'], 'roles': 'hiệu trưởng phản hồi, giáo viên tiếp nhận', 'excluded': 'số lần hiệu trưởng kiểm tra', 'pdf': None, 'short': ['nhận được ý kiến phản hồi']}, 'DNG': {'title': 'Phát triển đội ngũ giáo viên', 'project': 'DNG', 'source': 'DNG01', 'key': 'DNG01-v1', 'rev': 1, 'population': 'giáo viên tiểu học trực tiếp giảng dạy trong thời gian khảo sát', 'scope': 'các trường tiểu học', 'topic': 'việc giáo viên dự giờ đồng nghiệp để bồi dưỡng chuyên môn', 'term': 'dự giờ đồng nghiệp', 'context': 'trong hoạt động phát triển đội ngũ giáo viên', 'action': 'dự giờ đồng nghiệp để bồi dưỡng chuyên môn', 'question': 'Việc dự giờ có cải thiện năng lực chuyên môn hay không?', 'limit': 'Chưa đo số tiết dự giờ, chất lượng bồi dưỡng hoặc năng lực chuyên môn.', 'prompt': 'Trong 4 tuần làm việc gần nhất, có bao nhiêu tuần thầy/cô đã dự giờ đồng nghiệp để bồi dưỡng chuyên môn?', 'aliases': ['dự giờ đồng nghiệp'], 'triggers': ['phát triển đội ngũ', 'dự giờ đồng nghiệp'], 'roles': 'giáo viên dự giờ của đồng nghiệp', 'excluded': 'số tiết dự giờ', 'pdf': None, 'short': ['dự giờ']}, 'CDS': {'title': 'Chuyển đổi số trong giáo dục', 'project': 'CDS', 'source': 'CDS01', 'key': 'CDS01-v1', 'rev': 1, 'population': 'giáo viên tiểu học trực tiếp giảng dạy trong thời gian khảo sát', 'scope': 'các trường tiểu học', 'topic': 'việc giáo viên sử dụng học liệu số trong giờ dạy', 'term': 'sử dụng học liệu số', 'context': 'trong quá trình chuyển đổi số ở trường tiểu học', 'action': 'sử dụng học liệu số trong giờ dạy', 'question': 'Sử dụng học liệu số có cải thiện kết quả học tập hay không?', 'limit': 'Chưa đo số tiết sử dụng, chất lượng học liệu hoặc kết quả học tập.', 'prompt': 'Trong 4 tuần làm việc gần nhất, có bao nhiêu tuần thầy/cô đã sử dụng học liệu số trong giờ dạy?', 'aliases': ['sử dụng học liệu số'], 'triggers': ['chuyển đổi số', 'học liệu số'], 'roles': 'giáo viên sử dụng học liệu trong giờ dạy', 'excluded': 'số tiết sử dụng học liệu', 'pdf': None}}
def normalize(s):return ' '.join(unicodedata.normalize('NFC',s).casefold().split())
def prompt(action):return 'Trong 4 tuần làm việc gần nhất, có bao nhiêu tuần thầy/cô đã '+action+'?'
def seal(m):
    return digest({k:v for k,v in m.items() if k!='binding_id'})
def validate_project(d):
    m=d['m'];k=m['project']
    if k in TOPICS:
        need(m==catalog()[m['key']] and m['project']==k and m['csv']==digest(d['rows']),'Bảng gốc đã thay đổi.')
    else:
        need(m.get('binding_id') and m['binding_id']==seal(m),'Thiếu khai báo hoặc thông tin đề tài đã đổi.')
        need(m['prompt']==prompt(m['action']) and m['topic']=='việc giáo viên '+m['action'],'Lệch hoạt động.')
        need(m['data_id']==digest(d['rows']),'Phiếu không cùng đề tài.')
        need(d['text']==sentence(m,d['a'],d['n'],0),'Sai lời bình gốc.')
    counts=[sum(r['W4']==v for r in d['rows']) for v in (0,1,2,3,4,None)]
    need(sum(counts)==len(d['rows']) and d['counts']==counts and d['n']==sum(counts[:5]) and d['a']==counts[4] and d['quote']=='W4 '+' '.join(map(str,counts)),'Sai dòng W4.')
def sentence(m,a,n,variant):
    need(m.get('binding_id')==seal(m),'Chưa xác nhận siêu dữ liệu.')
    act=m['action'];pc=pct(a,n)
    if variant==0:
        return (f"Trong số {n} giáo viên trả lời câu hỏi về số tuần giáo viên {act}, có {a} giáo viên ({pc}) cho biết đã {act} trong cả bốn tuần làm việc gần nhất. "+m['limit'])
    return (f"Trong phạm vi khảo sát này, có {a} trong số {n} giáo viên trả lời hợp lệ ({pc}) cho biết đã {act} trong cả bốn tuần làm việc gần nhất, "
            "và cũng trong phạm vi khảo sát này, chúng tôi chưa có căn cứ để suy rộng kết quả cho giáo viên ở các trường khác.")
def dataset(meta,rows,loc):
    m=deepcopy(meta);k=m['project'];c=[sum(r['W4']==v for r in rows) for v in (0,1,2,3,4,None)]
    need(sum(c)==len(rows)==len({r['id'] for r in rows}) and sum(c[:5])>0,'Số phiếu không hợp lệ.')
    n=sum(c[:5]);a=c[4]
    m.update(data_id=digest(rows),unit='giáo viên',period='4 tuần làm việc gần nhất',indicator='W4',location=loc)
    m['binding_id']=seal(m)
    d=dict(m=m,rows=rows,counts=c,n=n,a=a,quote='W4 '+' '.join(map(str,c)),text=sentence(m,a,n,0),loc=loc,pdf=None)
    validate_project(d)
    return d
def builtin(root,k,rev):
    prof=load_profiles(root)
    need(k in prof and rev==1,'unknown')
    m=prof[k]
    c={'HTR':[10,28,42,52,60,8],'DNG':[19,26,29,47,65,14],'CDS':[20,24,34,56,56,10]}[k]
    rows=[dict(id=f'GV{i+1:04}',W4=a) for i,a in enumerate(a for a,n in zip([0,1,2,3,4,None],c) for _ in range(n))]
    m['csv']=digest(rows)
    return dataset(m,rows,k+' · Bảng tần số · W4 · Mô phỏng')
def specification(spec):
    need(isinstance(spec,dict) and spec.get('simulation') is True,'simulation')
    def field(name,least=4):
        text=spec.get(name)
        need(type(text)==str and least<=len(text.strip())<=155 and not re.search(r'[\r\n<>{}|\x00-\x1f]',text),'field')
        return ' '.join(text.split())
    k=field('code',3).upper()
    need(re.fullmatch('[A-Z][A-Z0-9]{2,9}',k) and k not in TOPICS and k not in load_profiles(),'code')
    action=field('action');term=field('term')
    need(normalize(term) in normalize(action) and len(term.split())>=2 and not re.search(r'\d|[?!.;]',action),'term')
    context=field('scope');title=field('title');roles=field('roles')
    counts=spec.get('counts')
    need(type(counts)==list and len(counts)==6 and all(type(i)==int and i>=0 for i in counts) and 1<=sum(counts[:5])<=sum(counts)<=3000,'counts')
    m=dict(title=title,project=k,source=k+'01',key=k+'01-v1',rev=1,scope=context,population='giáo viên '+context,
           term=term,action=action,aliases=[],roles=roles,triggers=[title,term],context='trong phạm vi '+context,
           topic='việc giáo viên '+action,prompt=prompt(action),question='Có thể kết luận về hiệu quả của hoạt động này hay không?',
           limit='Chưa đo chất lượng thực hiện, số lần thực hiện hoặc hiệu quả của hoạt động này.',excluded='số lần thực hiện',pdf=None)
    rows=[dict(id=f'GV{j+1:04}',W4=v) for j,v in enumerate(v for v,n in zip((0,1,2,3,4,None),counts) for _ in range(n))]
    m['csv']=digest(rows)
    return dataset(m,rows,k+' · Bảng tần số khai báo · W4 · Phiếu dựng lại để thử')
def export_csv(d):
    stream=io.StringIO();w=csv.writer(stream);w.writerow(['project','id','W4'])
    for x in d['rows']:w.writerow([d['m']['project'],x['id'],x['W4']])
    return stream.getvalue().encode('utf-8-sig')
