"""Resolve versions before searching. Distinguish incompatible samples, estimates and documents."""
from data import *
from copy import deepcopy
def descriptor(m):
    return dict(population=m['population'],question=m['prompt'],school=m['scope'] if m.get('binding_id') else 'tiểu học',**({'roles':m['roles']} if m.get('binding_id') else {}),
                period_note='4 tuần làm việc gần nhất',unit='giáo viên',behavior=m['action'])
def extras(root,project):
    if project not in TOPICS:return []

    rows=[]
    for pid in TOPICS:
        meta=descriptor(source(ROOT,pid,1,False))
        for i,counts in enumerate([[6,12,22,26,34,4],[3,8,9,15,65,7],[10,10,10,10,60,0]],1):
            rows.append(dict(**meta,project=pid,id=pid+'S'+str(i),study=pid+'X'+str(i),status='current',group='GV' if i<3 else 'QL',
                      period=4,metric='W4',counts=counts,locator=f'Phiếu mô phỏng {pid}S{i} · mục W4'))
    return [r for r in rows if r['project']==project]
def primary(d):
    m=d['m']
    return dict(**descriptor(m),project=m['project'],id=m['source'],study=m['project'],status='current',group='GV',metric='W4',period=4,counts=d['counts'],locator=d['loc'])
def resolve(d,others):
    main=primary(d);records=[main]+deepcopy(list(others));by={};seen=set();excluded=[];used=[]
    for r in records:
        need(r['project']==main['project'] and r['id'] not in seen,'Phạm vi hoặc mã nguồn không hợp lệ.')
        need(r['status'] in ('current','retracted','pending') and r['locator'] and r['study'],'Trạng thái nguồn không hợp lệ.')
        seen.add(r['id']);by.setdefault(r['study'],[]).append(r)
    for code,items in sorted(by.items()):
        if any(r['status']=='retracted' for r in items):
            need(code!=main['study'],'Công trình chính có thông báo rút. Dừng trước khi viết.')
            excluded.append(code+' · Có thông báo rút.');continue
        versions=set()
        for r in items:
            if r['status']=='pending':
                excluded.append(r['id']+' · Chưa đọc đủ.');continue
            need(len(r['counts'])==6 and all(type(v)==int and v>=0 for v in r['counts']) and sum(r['counts'][:5])>0,'Bảng W4 không hợp lệ.')
            versions.add((r['group'],r['metric'],r['period'],tuple(r['counts']),tuple(r.get(f) for f in descriptor(d['m']))))
        need(len(versions)<=1,'Hai phiên bản cùng công trình khác số liệu hoặc phạm vi. Cần đối chiếu nguồn trước khi viết.')
        if not versions:continue
        current=sorted((i for i in items if i['status']=='current'),key=lambda i:(i['locator'],i['id']))
        r=main if code==main['study'] else current[0]
        names=dict(roles="vai trò",population='đối tượng',question='câu hỏi',school='cấp học',period_note='kỳ đo',unit='đơn vị',behavior='hành vi')
        diff=[names[f] for f,x in descriptor(d['m']).items() if r.get(f)!=x]
        if diff:
            excluded.append(r['id']+' · Thiếu hoặc khác '+', '.join(diff)+'.');continue
        if (r['group'],r['period'],r['metric'])!=('GV',4,'W4'):
            excluded.append(r['id']+' · Khác nhóm, thời hạn hoặc chỉ báo.');continue
        a=r['counts'][4];n=sum(r['counts'][:5])
        used.append(dict(**r,n=n,a=a,pct=pct(a,n),majority=a*2>n,locations=[dict(id=i['id'],locator=i['locator']) for i in current],aliases=sorted(j['id'] for j in items if j['status']=='current')))
    used.sort(key=lambda x:x['study']!=main['study'])
    need(used and used[0]['id']==main['id'],'Thiếu nguồn chính.')
    conflict=len({u['majority'] for u in used})>1
    label='Khác nhau về việc có quá nửa số người trả lời chọn mức 4 tuần.' if conflict else 'Các nguồn cùng phía so với ngưỡng quá nửa.' if len(used)>1 else 'Chỉ có một nguồn so sánh được.'
    desc=' '.join(f"{u['id']} ghi {u['a']}/{u['n']} ({u['pct']})." for u in used)
    return dict(used=used,excluded=excluded,contrast=conflict,summary=desc+' '+label+' Giữ riêng từng mẫu, không cộng gộp hoặc kết luận về hiệu quả.')
def materials(d,others):
    synthesis=resolve(d,others);m=d['m'];sources=[]
    for s in synthesis['used']:
        quote='W4 '+' '.join(map(str,s['counts']))
        sources.append(dict(id=s['id'],study=s['study'],language='vi',year=2025,title=m['title']+' · '+s['id'],access='partial',decision='include',
          note='Chỉ xét tổng hợp W4 giả lập',passages=[dict(topic='TUAN',observation='Quá nửa' if s['majority'] else 'Không quá nửa',locator=s['locator'],text=quote)]))
    return synthesis,sources
if __name__=='__main__':generate()
