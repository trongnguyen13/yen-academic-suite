"""Cross-check human-facing artifacts against the source, including the rendered HTML."""
from editor import *
from html import unescape
import re
from html.parser import HTMLParser
class Reader(HTMLParser):
    def __init__(self):
        super().__init__();self.sections=[];self.inside=False
    def handle_starttag(self,tag,attrs):
        if tag=='section':self.inside=True;self.sections.append([])
    def handle_data(self,s):
        if self.inside:self.sections[-1].append(s)
    def handle_endtag(self,tag):
        if tag=='section':self.inside=False
def normal(t):return ' '.join(t.split())
def final_check(d,products,text,binding,syn):
    validate_project(d)
    m=d['m'];n=d['n'];a=d['a'];counts=d['counts'];pp=pct(a,n)
    need(all(v['project']==m['project'] and v['binding']==binding and v['location']==d['loc'] and v['rev']==m['rev'] and v['source']==m['source'] and v['role']==role and not v['can_cite'] and not v['can_publish'] for role,v in products.items()),'Phạm vi sản phẩm khác nguồn.')
    def info(role):return products[role]['detail']
    def body(role):return products[role]['body']
    need(info('assistant')['owner']=='yen-assistant' and m['title'] in body('assistant'),'Sai luồng.')
    need({(j['record'],j['locator'],j['text']) for j in info('literature')}=={(u['id'],u['locator'],'W4 '+' '.join(map(str,u['counts']))) for u in syn['used']},'Đoạn tài liệu không trùng nguồn.')
    need(syn['summary'] in body('literature') and syn['summary'] in body('research'),'Thiếu đối chiếu nguồn.')
    need(info('methodology')['matrix'][0]['prompt']==m['prompt'],'Sai chỉ báo.')
    need([info('statistics')['frequency'][str(i)]['count'] for i in range(5)]==counts[:5] and info('statistics')['counts']['valid']==n and info('statistics')['frequency']['4']['count']==a and pp in body('statistics'),'Sai tần số.')
    w=info('writing');before=w['baseline']
    proof=inspect(d,text,base=before)
    need(not proof['hold'] and proof['rows']==w['review'] and (not proof['style_review'] or w['comparison']['confirmed']),'Chưa kiểm lại bản đang giao.')
    verify=info('verifier');items=metrics(proof['rows'])
    need(all(r['status']=='matched' and r['source']==d['loc'] for r in verify) and len(verify)==1+len(items) and verify[0]['quoted']==d['quote'],'Sai phiếu kiểm chứng.')
    for j,((idx,q),row) in enumerate(zip(items,verify[1:]),1):
        num=sum(y['W4'] in q['levels'] for y in d['rows']);den=sum(y['W4'] in q['eligible'] for y in d['rows'])
        formatted=pct(num,den).replace(',0%','%')
        need(row['id']=='ROW'+str(j) and row['location']==f"Câu {idx} · "+str(q['levels']) and row['finding']==f'{num}/{den} → {formatted}. Bản ghi {pct(num,den)}.','Sai căn cứ của câu '+str(idx))
    need(body('writing')==text and body('reviewer').startswith(text+'\n\n') and info('reviewer')['screen']['allow'],'Câu bị thay trong lúc chuyển.')
    need(len(info('curriculum'))==3 and len(info('teaching'))==3,'Thiếu hoạt động.')
    lesson=info('teaching');exam=info('assessment');deck=info('slides');pages=deck['pages']
    need(exam['points']==6 and len(exam['instructor'])==len(exam['learner'])==3,'Thiếu dữ liệu đánh giá.')
    need(len(pages)==3 and sum(p['minutes'] for p in pages)==30,'Sai số trang hoặc thời lượng.')
    expected=[m['prompt']+f"\n{len(d['rows'])} phiếu, {len(d['rows'])-n} phiếu bỏ trống ô này. {counts[0]} người chọn 0 tuần.",
              f"{a} người chọn 4 tuần. {len(d['rows'])-n} trong {len(d['rows'])} phiếu bỏ trống câu hỏi.",
              'Khảo sát cắt ngang. Mỗi giáo viên tự báo cáo một lần, tham gia tự nguyện.']
    reader=Reader();reader.feed(deck['html'])
    need(len(reader.sections)==3,'HTML thiếu trang.')
    for i,page in enumerate(pages):
        need(page['body']==expected[i] and page['source']==d['loc'],'Trang '+str(i+1)+' thiếu hoặc sai dữ kiện W4. Cần có '+expected[i])
        need(page['prompt']==lesson[i]['prompt']==exam['learner'][i]['prompt'] and page['activity']==lesson[i]['id']
           and page['outcome']==lesson[i]['outcome'] and lesson[i]['product']==exam['learner'][i]['product'],'Câu hỏi và hoạt động không khớp.')
        displayed=normal(' '.join(reader.sections[i]))
        exact=f"YẾN / LỚP HỌC MÔ PHỎNG · {page['minutes']} PHÚT HOẠT ĐỘNG {i+1:02} / {page['outcome']} {page['title']} {page['heading']} {page['body']} Việc cần làm {page['prompt']} {page['source']} ← {i+1:02} / 03 →"
        need(displayed==normal(exact),'Trang '+str(i+1)+' có phần thêm hoặc thiếu trong HTML.')
        need(all(normal(page[field]) in displayed for field in ('body','title','heading','prompt','source')),'Bản HTML khác nội dung đã kiểm.')
    # Rebuild both answers without access to the instructor's table.
    first,second,last=[normal(' '.join(x)) for x in reader.sections]
    raw=re.search(r'(\d+) phiếu, (\d+) phiếu bỏ trống ô này\. (\d+) người chọn 0 tuần',first)
    item=re.search(r'(\d+) người chọn 4 tuần\. (\d+) trong (\d+) phiếu bỏ trống câu hỏi',second)
    need(raw and item,'Học viên thiếu dữ kiện để tính tỷ lệ. Bổ sung tổng phiếu, số trống, mức 0 và mức 4.')
    total,blank,zero=map(int,raw.groups());four,missing,size=map(int,item.groups())
    valid=size-missing
    need((total,blank)==(size,missing) and valid>0 and 0<=four+zero<=valid,'Hai trang dùng mẫu số khác nhau.')
    computed=pct(four,valid)
    for i,(goal,act,page,student,answer) in enumerate(zip(info('curriculum'),lesson,pages,exam['learner'],exam['instructor'])):
        need(goal['id']==act['outcome']==f'CD{i}' and goal['evidence']==act['title']==page['title']
             and goal['performance'] in body('curriculum') and act['prompt'] in body('teaching')
             and page['minutes']==act['minutes']==act['end']-act['start'] and act['material']==page['material']
             and student['id']==answer['question']==f'Q{i}' and answer['key'] in body('assessment')
             and page['prompt'] in body('slides'),'Đối chiếu lại mục tiêu, câu hỏi, đáp án và thời lượng của hoạt động '+str(i+1)+'.')
    teacher=[q['key'] for q in exam['instructor']]
    need(teacher[0]==f'Có {zero} người chọn 0 tuần vẫn được tính, {blank} ô trống bị loại. Mẫu số là {valid}.' and teacher[1]==f'Đáp án giảng viên · {four}/{valid} = {computed} theo người.' and teacher[2]==body('statistics').splitlines()[0]+' '+m['limit'],'Đáp án lệch dữ liệu.')
    need(all(normal(x) not in normal(unescape(deck['html'])) for x in teacher+[q['teacher'] for q in lesson]+['Đáp án giảng viên']),'Lẫn đáp án giảng viên.')
    pro=info('research')['proposal']
    summary=f"Trong {len(d['rows'])} phiếu, có {n} câu trả lời hợp lệ và {len(d['rows'])-n} ô trống. Có {a}/{n} giáo viên ({pp}) chọn mức 4 tuần."
    canonical=dict(assistant=m['title']+'. '+info('assistant')['summary'],
        literature=facts(d)+'\n'+syn['summary'],
        research='\n'.join([pro['question'],pro['objective'],pro['boundary'],syn['summary']]),
        methodology=m['prompt']+'\nGiả định tham gia tự nguyện một lần, không chọn mẫu xác suất. '+info('methodology')['matrix'][0]['denominator'],
        statistics=summary+'\nTừ 0 đến 4 tuần lần lượt có '+', '.join(map(str,counts[:5]))+' người.',
        verifier=proof_lines(proof['rows'])+'\nCòn phải đọc ngữ cảnh.',
        writing=text,reviewer=text+'\n\nGói đã sàng lọc. Cần đọc chứng cứ, chưa tính một lượt duyệt.',
        curriculum=m['title']+'\n'+'\n'.join(x['performance'] for x in info('curriculum')),
        teaching='\n'.join(f"{r['start']}–{r['end']} phút · {r['prompt']}" for r in lesson),
        assessment='\n'.join(f"{r['question']} · {r['key']}" for r in exam['instructor']),
        slides='\n'.join(r['title']+' · '+r['prompt'] for r in pages))
    need(set(products)==set(canonical),'Thiếu vai trò.')
    for role,expected in canonical.items():
        need(expected==body(role),'Sai hoặc thừa nội dung ở yen-'+role)
    # Independent checks on the actual survey and delivered copy, beyond the text template.
    need(info('reviewer')['evidence']==facts(d) and proof['text']==body('writing'),'Gói đọc không cùng căn cứ.')
    need(syn['used'][0]['id']==m['source'] and syn['used'][0]['counts']==d['counts'] and all(u['question']==m['prompt'] and u['behavior']==m['action'] for u in syn['used']),'Lệch bảng hoặc hành vi.')
    need(m['topic'] in pro['question'] and m['topic'] in pro['objective'] and pro['respondent']==m['population'],'Sai đối tượng hoặc hoạt động nghiên cứu.')
    if m.get('binding_id'):
        need(m['prompt']==('Trong 4 tuần làm việc gần nhất, có bao nhiêu tuần thầy/cô đã '+m['action']+'?'),'Câu hỏi không khớp hoạt động.')
        need(all(x['activity']==m['action'] and x['source']==d['loc'] for x in proof['rows']),'Đổi hoạt động hoặc nguồn.')
        for row in proof['rows']:
            for q in row['metrics']:
                need(q['population']==m['population'] and q['source']==d['loc'] and q['unit']=='giáo viên','Sai đơn vị hoặc nhóm đếm.')
    for role,p in products.items():
        need(p.get('receipt')==digest({k:v for k,v in p.items() if k!='receipt'}),'Nội dung đã đổi ở yen-'+role)
    return dict(status='simulation_checked',roles=list(products),pages=len(pages),student=dict(valid=valid,four=four,zero=zero,pct=computed),can_publish=False,can_cite=False)
