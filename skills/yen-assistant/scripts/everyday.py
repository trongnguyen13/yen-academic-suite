"""Conversation aids. Never authorize an operation, persist a brief or open a profile."""
import re
import unicodedata as ud
from pathlib import Path
import yencore as core

def words(value):
    core.require(isinstance(value,str) and len(value)<=6000,'Cần một yêu cầu ngắn.')
    folded=ud.normalize('NFD',value.casefold().replace('đ','d'))
    return ' '.join(re.findall(r'[a-z0-9]+',''.join(c for c in folded if not ud.combining(c))))

# Suggestions complement semantic routing by the assistant. A match grants no authority.
def infer(message):
    t=words(message)
    def has(pattern):return bool(re.search(r'\b(?:'+pattern+r')\b',t))
    if has('may toi dang dung ban nao|ban moi hon khong|nang cap bo skill|cap nhat (?:bo |12 )?skills?|cap nhat yen academic suite|phien ban (?:dang|hien|moi)|kiem tra cap nhat'):return 'maintenance'
    if (has('tiep tuc|lam tiep|hom truoc|dang do|dang vuong|tien do|mo lai (?:ho so|de tai|bai)') and not has('viet tiep|tiep tuc viet|tiep tuc soan')):return 'resume'
    if has('chi (?:sua loi go|sua chinh ta|dinh dang)|sua loi danh may'):return 'format'
    # A request limited to viewing a PDF never proposes indexing or changing the library.
    reading=has('chi (?:can |muon |duoc )?(?:xem|doc|tra cuu|tim|tom tat)')
    no_store=has('(?:chua|khong|dung|khoi|tranh) (?:duoc |tu |can |tu dong |muon )?(?:dua|luu|them|bo sung|ghi|dong bo|nhap|cap nhat|lap chi muc|chuyen|tai len)')
    if has('pdf|zotero|thu vien|tai lieu|tep dinh kem') and (reading or no_store):
        if has('goi y phan loai|goi y nhom|xep vao nhom|de xuat tu khoa') and not has('khong phan loai|chua phan loai'):return 'organize'
        if has('kiem chung|xac minh|doi chieu trich dan'):return 'verify'
        return 'literature'
    if has('dong bo lai|thay the danh sach') and has('zotero|pdf|thu vien'):return 'sync'
    if has('phan loai|xep nhom|sap xep thu vien|gan tu khoa|xep vao nhom|sap xep (?:cac )?tai lieu') and not has('khong phan loai|chua phan loai|chi doc'):return 'organize'
    if has('(?:bo sung|them|luu|cap nhat|dua)') and has('pdf|zotero') and not has('viet|kiem chung|kiem tra nguon|tom tat|tiep tuc doc') and not has('khong luu|chua luu|chi doc|chua dong bo|khong them|chua them|khong cap nhat|khong bo sung'):return 'add_pdf'
    if has('(?:them|bo sung|luu|dua|cap nhat|dong bo) (?:mot so |mot |cac |nhung |may |[0-9]+ )?(?:tep |bai )?(?:pdf|tai lieu|bai bao|thu vien)|lap chi muc') and not has('khong luu|chua luu|chi doc|chua dong bo'):
        return 'add_pdf' if not has('dong bo lai|thay the danh sach') else 'sync'
    if has('chi (?:nhan xet|gop y)|gop y|nhan xet doan|nhan xet bai|xem giup doan|lap luan nay|vuot qua (?:du lieu|so lieu)'):return 'comment'
    if has('phan bien|doc doc lap'):return 'review'
    verify=has('kiem chung|doi chieu|kiem tra|ra soat|kiem lai|ra lai|kiem nguon|xem lai|xac minh|ra giup|ra nguon|co that khong|co ton tai khong')
    writing=has('viet|bien tap|chinh sua|sua lai|soan thao|lap de cuong bai bao') and not has('chua viet|khong viet|dung viet|chi kiem|khong sua|chua sua|chi doc|kiem tra bai viet|bai viet nay|bai viet cua toi')
    data=has('excel|csv|xlsx|bang so lieu|thong ke mo ta|phan tich du lieu|phan tich so lieu|bang du lieu|tinh ty le|tinh ti le|tach theo nhom|mau so tung cau|thong ke')
    method=has('phieu khao sat|bang khao sat|bang hoi|phieu hoi|thang do|chi bao|phuong phap nghien cuu|thiet ke khao sat|chon mau')
    if writing and has('bai bao|bao cao khoa hoc|tham luan') and (data or method or has('du lieu|so lieu|khao sat')):return 'survey_article'
    if writing and has('tong quan'):return 'write_review'
    if writing and has('phan ket qua|ket qua khao sat'):return 'write_results'
    if data and method:return 'survey'
    if data:return 'statistics'
    if method and not writing:return 'methodology'
    if has('kiem tra lai bai|xem giup toi bai nay') and not has('nguon|trich dan|so lieu|gui tap chi|phan bien'):return 'clarify'
    if verify and (re.search(r"\bdoi\b",message,re.I) or has('nguon|trich dan|ty le|ti le|tai lieu tham khao|con so|so lieu|bao nhieu phan tram|bai nay|bai bao|bai viet')):return 'verify'
    if has('phieu thao luan|bai giang|soan tiet|giao an|chuyen de cho|buoi hoc|buoi boi duong|tiet day|day hoc phan|ke hoach day|buoi day|soan bai cho'):
        return 'classroom' if has('phieu thao luan|tieu chi cham|slide|trinh chieu|bai kiem tra|cau hoi danh gia|tron goi') else 'teaching'
    if has('slide|slides|powerpoint|trinh chieu|pptx|ban chieu'):return 'slides'
    if has('tieu chi cham|rubric|ma tran de|bai kiem tra|cau hoi thi|de kiem tra|de thi|dap an|danh gia hoc tap'):return 'assessment'
    if has('de cuong hoc phan|chuong trinh dao tao|chuan dau ra|de cuong mon'):return 'curriculum'
    if writing and has('viet lai|bien tap|chinh sua|sua lai'):return 'rewrite'
    if writing and has('viet giup|viet cho|dat van de|bai bao|luan van|tham luan|viet tiep|viet phan|bao cao khoa hoc|mo dau|viet doan|soan thao'):return 'write'
    literature=has('tim|doc|tra cuu|zotero|pdf|loc bai|tong hop tai lieu|tom tat')
    research=has('cau hoi nghien cuu|de tai|huong nghien cuu|nghien cuu ve|nen bat dau|khoang trong|muc tieu nghien cuu')
    if literature:return 'explore' if has('cau hoi nghien cuu|khoang trong|huong nghien cuu') else 'literature'
    if research:return 'research'
    if has('kiem tra lai bai|ra soat bai'):return 'comment'
    return 'clarify'

QUESTIONS={
 'topic':'Cô muốn tập trung vào nội dung nào?',
 'audience':'Buổi học dành cho ai?',
 'duration':'Cô có bao nhiêu phút thực học?',
 'population':'Nhóm nào sẽ trả lời phiếu?',
 'period':'Người trả lời cần nhớ lại giai đoạn nào?',
 'source':'Cô muốn dùng tài liệu hoặc tệp nào?',
 'scope':'Cô muốn tra cứu trong bộ sưu tập hoặc đề tài nào?',
 'coding':'Giá trị đang chưa rõ trong bảng có nghĩa gì?',
 'target':'Cô muốn nhận sản phẩm gì trước?'}
SLOTS={'teaching':'topic audience duration','classroom':'topic audience duration',
       'curriculum':'topic audience','slides':'audience duration source','assessment':'topic audience',
       'methodology':'population period','survey':'source population','statistics':'source',
       'verify':'source','comment':'source','review':'source','organize':'scope',
       'resume':'topic','add_pdf':'source scope','sync':'scope','research':'topic',
       'literature':'topic','explore':'topic','clarify':'target'}

def has_request_summary(t):
    return bool(re.search(r'\b(?:tom tat|doc va tom tat|chi doc)\b',t))

def assist(q):
    text=q.get('request','')
    kind=q.get('intent') or infer(text)
    local={'resume','add_pdf','sync','organize','maintenance','format','clarify'}
    core.require(kind in local or kind in core.INTENTS,'Cần làm rõ sản phẩm.')
    known=q.get('known',{})
    conflicts=q.get('unclear',[])
    core.require(isinstance(known,dict) and isinstance(conflicts,list) and
                 all(k in QUESTIONS for k in conflicts),'Kiểm tra lại thông tin đã có.')
    t=words(text)
    supplied={k for k,v in known.items() if k in QUESTIONS and isinstance(v,str) and v.strip()}
    if re.search(r'\b[1-9]\d* (?:phut|gio)\b',t):supplied.add('duration')
    if re.search(r'\b(?:cho|danh cho|lop|doi tuong la|doi tuong gom|nhom) (?:[0-9]+ )?(?:cac )?(?:hieu truong|can bo quan ly|sinh vien|giao vien|hoc vien)\b',t):
        supplied.add('population' if kind in ('survey','methodology') else 'audience')
    if re.search(r'\b(?:tu dau hoc ky|hoc ky nay|nam hoc nay|[1-9]\d* thang qua)\b',t):supplied.add('period')
    if re.search(r'\b(?:ve|chu de) \w+',t) and kind not in ('resume','clarify'):supplied.add('topic')
    if kind=='resume' and re.search(r'\b(?:de tai|bai) (?!viet\b|cu\b|hom\b|nay\b|do\b)\w+',t):supplied.add('topic')
    if kind=='literature' and 'source' in supplied and has_request_summary(t):supplied.add('topic')
    if kind in local:
        chain=['yen-assistant'];draft=False;slide=False
    else:
        p=core.plan(kind)
        chain=[step.split('@')[0] for step in p['steps']]
        draft=p.get('needs_confirmation',False)
        slide=p.get('requires_content_confirmation',False)
        if kind=='classroom':
            if not re.search(r'\b(?:slide|slides|powerpoint|trinh chieu|pptx|tron goi)\b',t):
                chain.remove('yen-slides');slide=False
            if not re.search(r'\b(?:chuan dau ra|de cuong hoc phan|chuong trinh|tron goi)\b',t):chain.remove('yen-curriculum')
            if not re.search(r'\b(?:danh gia|cham|de thi|bai kiem tra|tron goi)\b',t):chain.remove('yen-assessment')
    if kind=='resume' and re.search(r'\b(?:viet|bien tap)\b',t) and not re.search(r'\b(?:chua|khong) viet\b',t):draft=True
    if kind in ('add_pdf','sync') and re.search(r'\b(?:khong|chua|dung) (?:them|luu|ghi|dong bo)\b',t):kind='clarify'
    ask=list(dict.fromkeys(conflicts+[k for k in SLOTS.get(kind,'').split() if k not in supplied]))
    # Interview, consent, and all permissions stay with the existing workflow.
    return dict(intent=kind,steps=chain,known=sorted(supplied-set(conflicts)),
                ask=[QUESTIONS[k] for k in ask[:2]],pending=ask[2:],
                needs_writing_brief=draft,needs_slide_content=slide,
                preview_only=kind in ('add_pdf','sync','organize','maintenance'),
                stored=False,authorized=False)

def resume(root,q):
    import project as reg
    need=core.require
    need(root and Path(root).is_absolute() and q.get('allow_titles') is True,'Cần chọn nơi lưu và cho phép tìm theo tên.')
    mode=q.get('mode')
    need(mode in ('live','simulation'),'Chưa xác định phạm vi hồ sơ.')
    root=core.secure_path(root)
    need(root.is_dir() and root.parent!=root,'Cần đúng thư mục đề tài.')
    query=words(q.get('name',''))
    need(len(query)>=2,'Cần tên hoặc chủ đề muốn tìm.')
    ids=q.get('projects')
    if ids is None:
        need(q.get('allow_directory') is True,'Chỉ định danh sách hồ sơ được phép tìm.')
        ids=reg.run(root,None,'list')
    need(isinstance(ids,list) and len(ids)<=500,'Thu hẹp phạm vi tìm kiếm.')
    matches=[];unavailable=0
    for key in dict.fromkeys(ids):
        reg.code(key)
        try:
            records,digest=reg.read(root,key)
            state=records[-1]
            if state['mode']!=mode:continue
            if ' '+query+' ' not in ' '+words(state['title'])+' ':continue
            matches.append(dict(title=state['title'],project=key,revision=state['revision'],
                                updated=state['event'].get('at',''),snapshot=digest))
        except (OSError,ValueError,KeyError,TypeError):
            unavailable+=1
    result=dict(mode=mode,matches=matches,unavailable=unavailable,stored=False,can_publish=False)
    if not matches:return dict(result,state='not_found',next='Kiểm tra tên hoặc chọn nơi đã lưu. Chưa có hồ sơ nào được mở để tiếp tục.')
    selected=q.get('pick')
    if selected is None and len(matches)>1:
        return dict(result,state='choose',next='Cô muốn làm tiếp bản nào?')
    if not selected and unavailable:
        return dict(result,state='incomplete',next='Còn hồ sơ chưa đọc được. Hãy xác định đúng bản cần dùng.')
    target=next((m for m in matches if m['project']==selected),None) if selected else matches[0]
    need(target and (not selected or target['snapshot']==q.get('snapshot')),'Danh sách đã thay đổi. Hãy tìm lại theo tên.')
    if q.get('allow_status') is not True:return dict(result,state='identified',choice=target)
    key=target['project']
    r=reg.run(root,key,'status')
    states,stamp=reg.read(root,key)
    need(stamp==target['snapshot'] and r['revision']==target['revision'],'Hồ sơ đã thay đổi. Hãy mở lại.')
    nodes=states[-1]['nodes']
    blocked=r['blocking_current']
    open_count=len(r['open_issues'])
    facts=['Đã ghi nhận '+str(sum(n['kind']=='goal' for n in nodes.values()))+' mục tiêu']
    for k,label in [('question','câu hỏi'),('source','nguồn'),('indicator','chỉ báo'),('table','bảng'),('output','sản phẩm')]:
        count=sum(n['kind']==k for n in nodes.values())
        if count:facts.append(str(count)+' '+label)
    if r['draft']:facts.append('đã gắn bản thảo')
    if r['passed']:facts.append(str(len(r['passed']))+'/4 lượt đọc còn hiệu lực')
    if blocked:
        decision='Cần rà lại '+str(len(blocked))+' mục, bắt đầu với '+nodes[blocked[0]]['label']+'.'
        action=r['blocked'][blocked[0]][0]
    elif open_count:
        decision='Còn '+str(open_count)+' góp ý chưa xử lý.'
        action='Xem góp ý và quyết định phần cần sửa.'
    elif r['recalc_required']:
        decision='Có bảng cần tính lại.'
        action='Đối chiếu dữ liệu và mẫu số trước khi dùng lại.'
    elif not r['draft']:
        decision='Chưa gắn bản thảo đã kiểm chứng.'
        kinds={n['kind'] for n in nodes.values()}
        action=next((step for k,step in [('question','Làm rõ câu hỏi nghiên cứu theo mục tiêu đã lưu.'),
            ('source','Đối chiếu tài liệu cho từng câu hỏi.'),('indicator','Rà căn cứ và cách đo nếu định khảo sát.'),
            ('data','Xem lại phương án thu thập và quyền sử dụng dữ liệu.'),
            ('table','Kiểm tra bảng dữ liệu và cách tính từng mẫu số.'),
            ('claim','Đối chiếu nhận định với các bảng đã có.')] if k not in kinds),
            'Xem lại căn cứ và chọn phần cần viết tiếp.')
    else:
        decision='Chưa đủ lượt đọc.' if len(r['passed'])<4 else 'Cần tác giả quyết định bước tiếp theo.'
        action='Đối chiếu điều kiện phản biện.' if len(r['passed'])<4 else 'Xem lại bản hiện hành và phần chưa đủ căn cứ.'
    return dict(result,state='summary',choice=target,recorded=', '.join(facts)+'.',attention=decision,
                next=action,other_flags=len(r['blocked'])-len(blocked),other_issues=len(r['other_issues']),
                simulation=mode=='simulation',requires_fresh_scope_check=True)
