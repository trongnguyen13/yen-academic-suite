"""Vietnamese and English subject suggestions. No network, no profiles."""
import re,unicodedata
from zotero import fold,require

# Stable labels let an author approve one part of a multi-subject proposal.
RULES={
'01':('Quản lý nhà nước về giáo dục','quản lý nhà nước về giáo dục|quản lý nhà nước đối với giáo dục|quản lý nhà nước trong giáo dục|state management of education|public administration in education'),
'02':('Quản lý giáo dục vi mô','quản lý giáo dục vi mô|quản lý giáo dục cấp vi mô|micro educational management|micro-level educational management'),
'03':('Quản lý nhà trường','quản lý nhà trường|quản lý của hiệu trưởng|chức năng quản lý của hiệu trưởng|lãnh đạo nhà trường|school management|principal leadership|school leadership'),
'04':('Phát triển đội ngũ giáo viên','phát triển đội ngũ giáo viên|quản lý đội ngũ giáo viên|bồi dưỡng giáo viên|bồi dưỡng cán bộ quản lý giáo dục|phát triển đội ngũ cán bộ quản lý|phát triển chuyên môn của giáo viên|teacher professional development|professional development for teachers|teacher workforce'),
'05':('Quản lý hoạt động dạy học','quản lý hoạt động dạy học|quản lý dạy học|quản lý hoạt động giảng dạy|instructional management|management of teaching activities|instructional leadership'),
'06':('Quản trị trường học','quản trị trường học|quản trị nhà trường|school governance|school-based governance'),
'07':('Tâm lý học đường','tâm lý học đường|tham vấn học đường|tư vấn tâm lý học sinh|tư vấn học đường|school psychology|school counseling|school counselling'),
'08':('Sức khỏe tinh thần','sức khỏe tinh thần|sức khoẻ tâm thần|mental health|mental well-being|mental wellbeing'),
'09':('Giáo dục hòa nhập','giáo dục hòa nhập|học hòa nhập|inclusive education|inclusive classrooms|inclusive schools'),
'09a':('Kế hoạch giáo dục cá nhân','kế hoạch giáo dục cá nhân|kế hoạch giáo dục cá thể|individualized education program|individualized education plan|individualised education plan|individualised education programme'),
'09b':('Quản lý giáo dục hòa nhập','quản lý giáo dục hòa nhập|quản lý hoạt động giáo dục hòa nhập|quản lý việc thực hiện kế hoạch giáo dục cá nhân|management of inclusive education|managing inclusive education'),
'09c':('Giáo dục hòa nhập tiểu học','tiểu học|primary school|elementary school|primary schools|elementary schools'),
'10':('Áp lực nghề nghiệp và ứng phó','áp lực nghề nghiệp|căng thẳng nghề nghiệp|áp lực công việc|kiệt sức nghề nghiệp|occupational stress|work-related stress|job stress|teacher stress|teacher burnout|teacher coping'),
'11':('Chuyển đổi số và AI','chuyển đổi số|trí tuệ nhân tạo|digital transformation|artificial intelligence|generative ai|chatgpt|ai trong giáo dục|ai in education|ai trong dạy học'),
'12':('Chính sách giáo dục và Đồng Nai','chính sách giáo dục|education policy|educational policy|đồng nai'),
'13':('Phương pháp nghiên cứu khoa học','phương pháp nghiên cứu|thiết kế nghiên cứu|phân tích nhân tố|độ tin cậy của thang đo|nghiên cứu định tính|nghiên cứu định lượng|research methods|research methodology|factor analysis|mixed methods'),
'14':('Văn bản quy phạm pháp luật','luật giáo dục|nghị định|thông tư|văn bản quy phạm pháp luật|education law|legal regulation'),
'15':('Tài liệu chờ phân loại','')}
def norm(s):
    return ' '.join(re.findall(r'\w+',fold(s)))
def hit(t,phrase):return ' '+norm(phrase)+' ' in ' '+t+' '
def lineage(k):return '09' if k in ('09a','09b','09c') else None
def schema():
    return [dict(id=k,name=k+'. '+label if not lineage(k) else label,parent=lineage(k)) for k,(label,_) in RULES.items()]
EDU='giáo viên|trường học|trường tiểu học|học sinh|sinh viên|giảng viên|hiệu trưởng|nhà trường|giáo dục|dạy học|teacher|teachers|student|students|school|schools|education|educational|teaching|pupils|principal|principals|classroom|classrooms|educators|educator|universities'
# The folder identifiers are stable. Topic, scope and place are evaluated separately.
EXTRA={
 '01':'quản lý công về giáo dục|quản lý hành chính nhà nước về giáo dục|điều hành hệ thống giáo dục|state administration of education|public management of education|state governance of education',
 '02':'quản lý giáo dục ở cấp vi mô|giáo dục ở cấp độ vi mô|quản lý giáo dục ở cấp độ vi mô|micro level management of education|education management at the micro level',
 '03':'quản lý trường học|điều hành nhà trường|điều hành trường học|lãnh đạo trường học|school administration|school leaders|management of schools',
 '04':'nâng cao năng lực chuyên môn|đào tạo và bồi dưỡng|phát triển đội ngũ nhà giáo|bồi dưỡng chuyên môn|phát triển nghề nghiệp của giáo viên|đào tạo lại giáo viên|teacher training|professional learning for teachers|teachers professional development|teacher development|professional development of teachers',
 '05':'điều hành hoạt động dạy học|chỉ đạo dạy học|quản lý việc dạy học|quản lý quá trình dạy học|quản lý giảng dạy|quản lý việc giảng dạy|management of instruction|supervision of teaching|instructional supervision',
 '06':'quản trị cơ sở giáo dục|quản trị trường phổ thông|quản trị trường tiểu học|governance of schools|governance in schools|school board governance',
 '07':'phòng tham vấn trường học|tư vấn tâm lý tại trường|tư vấn tâm lý học đường|tham vấn tại trường|tham vấn tâm lý học sinh|school based counselling|school based counseling|school psychological services',
 '08':'hỗ trợ tinh thần|sức khỏe tâm lý|an sinh tinh thần|psychological well being|psychological wellbeing|mental wellness',
 '09':'lớp hòa nhập|lớp học hòa nhập|giáo dục hoà nhập|inclusive classroom|inclusive school|inclusion in mainstream schools|school inclusion|inclusion of students with disabilities|inclusion of children with disabilities',
 '09a':'kế hoạch gd cá nhân|kế hoạch giáo dục riêng cho từng học sinh|kế hoạch giáo dục cá nhân hóa|individualized educational plan|individualised educational plan|individualized education programme|individualised education program',
 '09b':'quản lý công tác giáo dục hòa nhập|quản lý việc dạy học hòa nhập|inclusive education management|leadership for inclusion',
 '09c':'bậc tiểu học|primary education|elementary education|primary grades|elementary grades',
 '10':'stress công việc|stress nghề nghiệp|căng thẳng trong công việc|work stress|workplace stress|occupational burnout|sức ép từ công việc|áp lực trong công việc|sức ép nghề nghiệp|căng thẳng trong nghề|work pressure|workplace pressure|job related stress|occupational strain|teacher strain|burnout among teachers|stress among teachers|stress in teachers|occupational pressure|teachers stress',
 '11':'công nghệ số trong dạy học|ứng dụng trí tuệ nhân tạo|generative artificial intelligence|machine learning in education|ai assisted teaching',
 '12':'chính sách về giáo dục|chính sách đào tạo nghề|chính sách phát triển giáo dục|education policies|educational policies|school policy',
 '13':'chọn mẫu phân tầng|phương pháp chọn mẫu|xác định cỡ mẫu|kiểm định cấu trúc thang đo|kiểm định thang đo|xây dựng thang đo|nghiên cứu hỗn hợp|sampling methods|stratified sampling|scale validation|sample size determination|research design|psychometric evaluation|measurement invariance|reliability of the scale|psychometric properties|scale development',
 '14':'văn bản pháp quy|education act|education legislation|legal regulations'
}
def keytag(s):
    return ' '.join(unicodedata.normalize('NFC',s).casefold().split())

def similar(tag,existing):
    def variants(x):return re.sub(r'\blí\b','lý',keytag(x))
    return [x for x in existing if keytag(x)!=keytag(tag) and variants(x)==variants(tag)]

def aliases(k):
    base=RULES[k][1].split('|')
    if k=='11':base=[x for x in base if not x.startswith('ai ')]
    if k=='12':base.remove('đồng nai')
    return [(w,norm(w).replace(' li ',' ly ')) for w in base+EXTRA[k].split('|')]

INDEX={k:aliases(k) for k in EXTRA}
EDUCATION=EDU+'|học đường|tiểu học|trung học|giảng dạy|lớp học|giảng đường|cơ sở đào tạo|nhà giáo|sư phạm|đào tạo nghề|pedagogy|university|learner|learners|schooling|kindergarten|pupil|headteachers|headteacher|preschool|primary grades|elementary grades'
def has(t,words):
    return any(' '+w+' ' in ' '+t+' ' for w in words.split('|'))
EDU_TERMS='|'.join(norm(w) for w in EDUCATION.split('|'))
SKIP=[
 ('affiliation',r'\b(?:affiliations?|corresponding author|authors? (?:work|are based|address|is based)|authors? institution|dia chi (?:lien he|tac gia)|(?:co quan|don vi) (?:cong tac|cua tac gia)|tac gia (?:la|thuoc|cong tac|lam viec|den tu)|noi cong tac|thong tin tac gia|duoc (?:mot )?giang vien (?:doc|trinh bay))\b'),
 ('example',r'\b(?:vi du|minh hoa|chi (?:de|la) minh hoa|for example|for illustration|as an example|chi duoc nhac|chi xuat hien|trich dan tu|tai lieu tham khao|references only)\b'),
 ('excluded',r'\b(?:khong (?:do luong|do|de cap|nghien cuu|xem xet|khao sat|tinh|danh gia|lien quan|dua|bao gom|bao ham|co|phan tich|phai|nam trong|thuoc|chon|ban den|de cap den|ke den|tap trung|thu thap|di sau|quan tam|xet|ap dung|mo ta|tim hieu|gom)|chua (?:nghien cuu|khao sat|xem xet|danh gia|phan tich|do luong)|loai (?:tru|khoi|toan bo|ra|cac truong|nhung truong)|chua bao gom|chua dua vao|(?:bi|duoc) loai\b|ngoai (?:pham vi|mau|doi tuong)|ngoai tru|mien tru|except|excludes?|excluded|excluding|exclusion|rather than|thay vi|outside (?:our |the )?scope|beyond (?:our |the )?scope|not (?!only\b)|without|neither|doesn t|didn t)\b')
]
# Keep the source text intact for inspection, even when the lookup uses folded forms.
SPLIT=re.compile(r'(?<!\bTP)[.!?;。]+|\b(?:nhưng|trái lại|thay vào đó|thay vì vậy|whereas|however|but)\b',re.I)
LEAD=re.compile(r'^(?:khong|chua|loai|ngoai tru|vi du|minh hoa|chi (?:la|de|nhac|duoc)|tac gia|dia chi|don vi cong tac|co quan tac gia|nhung|con|trong khi|except|not|excluding|but|whereas|for example|affiliation)\b')
def fragments(value):
    for part in SPLIT.split(unicodedata.normalize('NFC',value)):
        start=0
        for comma in re.finditer(',',part):
            tail=norm(part[comma.end():comma.end()+60])
            if LEAD.search(tail) or (re.match(r'^(?:khong|ngoai tru|loai tru|excluding|except)\b',norm(part[start:comma.start()])) and re.match(r'^(?:chung toi|bai viet|nghien cuu|we|this study)\b',tail)):
                yield part[start:comma.start()]
                start=comma.end()
        yield from re.split(r'\s+mà\s+(?=tập trung|nghiên cứu|xem xét|khảo sát)',part[start:],flags=re.I)

def suggest(d):
    title=d.get('title') or ''
    abstract=d.get('abstractNote') or ''
    tags=[x['tag'] for x in d.get('tags',[])]
    warnings=[];skipped=[];active=[];places=[];reasons={};tagged={}
    if len(abstract)>10000:warnings.append('abstract_truncated')
    fields=[('title',title),('abstract',abstract[:10000])]
    seen=set()
    for field,value in fields:
        for raw in fragments(value):
            text=raw.strip(' ,–')
            if not text or (field,text) in seen:continue
            seen.add((field,text))
            t=re.sub(r'\bli\b','ly',norm(text))
            t=re.sub(r'\b(program|programme|plan)s\b',r'\1',t)
            if not t:continue
            source=dict(field=field,quote=text[:480],clipped=len(text)>480)
            role=next((role for role,rx in SKIP if re.search(rx,t)),None)
            if not role and (t.startswith('khong ') and not has(t,'khong chi|khong nhung')):role='uncertain'
            if not role and re.search(r'\b(?:khong|chua|not|without)\Z',t):role='uncertain'
            if role:
                if len(skipped)<10:skipped.append(dict(source,role=role))
                if has(t,'dong nai'):places.append(dict(source,role=role))
                continue
            active.append((t,text,source))
    edu=any(has(t,EDU_TERMS) for t,_,_ in active)
    def add(k,why,source):
        reasons.setdefault(k,dict(source,cue=why))
    def tag(word,source):
        tagged.setdefault(word,source)
    def find(words):
        return next((src for t,_,src in active if has(t,words)),None)
    for t,text,src in active:
        for k,words in INDEX.items():
            if k in ('04','08','10','11','12') and not edu:continue
            if k=='04' and not has(t,'giao vien|nha giao|can bo quan ly|teachers|teacher|educators|school leaders|hieu truong|giang vien'):continue
            if k=='04' and has(t,'quan ly doanh nghiep|quan ly cong ty'):continue
            found=next((w for w,token in words if ' '+token+' ' in ' '+t+' '),None)
            if found:add(k,found,src)
        principal=has(t,'hieu truong|ban giam hieu|principal|principals|headteacher|school leaders')
        action=has(t,'chi dao|kiem tra|giam sat|dieu phoi|dieu hanh|quan ly|phan cong|phe duyet|to chuc thuc hien|oversight|monitoring|supervise|supervising|managing|supervision|coordinate|oversee|overseeing|monitor|oversees|monitors|directing')
        if has(t,'hoi dong truong') and has(t,'tu chu|trach nhiem giai trinh|quyen quyet dinh'):add('06','Tự chủ và trách nhiệm của hội đồng trường',src)
        if principal and (action or has(t,'lap ke hoach')) and has(t,'nam hoc|toan truong|nha truong|ke hoach truong|school operations|school planning|school improvement'):add('03','Chức năng quản lý cấp trường',src)
        if action and has(t,'day hoc|giang day|hoat dong day|instruction|teaching') and (principal or has(t,'to chuyen mon|ban giam hieu')):add('05','Quản lý hoạt động giảng dạy',src)
        if has(t,'boi duong|nang cao nang luc|phat trien nang luc') and has(t,'giao vien|nha giao|can bo quan ly giao duc|giang vien'):add('04','Bồi dưỡng đội ngũ giáo dục',src)
        if has(t,'ung pho|coping') and has(t,'ganh nang cong viec|khoi luong cong viec|qua tai cong viec|job demands|workload') and edu:add('10','Ứng phó với yêu cầu công việc',src)
        if has(t,'tu van tam ly|tham van tam ly') and has(t,'hoc sinh|hoc duong|tai truong'):add('07','Tham vấn trong trường',src)
        if has(t,'khuyet tat|disabilities') and has(t,'hoc chung|lop pho thong|mainstream classrooms|mainstream classes'):add('09','Học chung trong lớp phổ thông',src)
        if has(t,'iep|ieps|k h g d c n|khgdcn') and (edu or has(t,'disabilities|disability|khuyet tat|special needs')):
            add('09a','IEP / KHGDCN',src)
        if edu and has(t,'emotional exhaustion') and has(t,'workload|job demands|teaching load|work demands'):add('10','Kiệt sức và yêu cầu công việc',src)
        if edu and has(t,'ai') and not has(t,'ai cung|ai trong giao duc cung|ai la nguoi|ai co the|ai se|ai chiu trach nhiem') and (re.search(r'\bAI\b',text) or has(t,'ung dung ai|cong cu ai|su dung ai|ai assisted|ai powered|ai in education|generative ai')):
            add('11','AI',src);tag('Trí tuệ nhân tạo',src)
        if edu and has(t,'tri tue nhan tao|artificial intelligence|generative ai'):tag('Trí tuệ nhân tạo',src)
        if has(t,'dong nai'):
            area=edu and (has(t,'tai dong nai|o dong nai|tren dia ban dong nai|thuoc dia ban dong nai|in dong nai|from dong nai|across dong nai|tai tinh dong nai|tinh dong nai|tp dong nai|thanh pho dong nai|dong nai province|dong nai city|dong nai schools|tai dia ban dong nai|thuoc dong nai|o cac truong tai dong nai') or (has(t,'dong nai') and has(t,'truong hoc|truong tieu hoc|truong pho thong|hoc sinh|giao vien|schools|giao duc') and not has(t,'dai hoc dong nai|dong nai university')))
            if has(t,'dai hoc dong nai|dong nai university') and not has(t,'khao sat tai|nghien cuu tai|participants from'):area=False
            places.append(dict(src,role='study_area' if area else 'uncertain'))
            if area:add('12','Địa bàn nghiên cứu',src);tag('Đồng Nai',src)
            else:warnings.append('check_place')
        if '09' in reasons or '09a' in reasons:
            if action and not has(t,'trong lop hoc hoa nhap|trong lop hoa nhap|in inclusive classrooms') and has(t,'hoa nhap|ke hoach giao duc ca nhan|ke hoach gd ca nhan|iep|ieps|khgdcn|inclusive education|individualized education|individualised education'):
                add('09b','Quản lý việc thực hiện giáo dục hòa nhập',src)
    if '09a' in reasons or '09b' in reasons:
        add('09','Nhóm cha của nội dung hòa nhập',reasons.get('09a',reasons.get('09b')))
    if '09' not in reasons:reasons.pop('09c',None)
    if not title.strip():reasons.clear()
    policy='12' in reasons and reasons['12']['cue']!='Địa bàn nghiên cứu'
    if '12' in reasons and not policy:
        for t,_,src in active:
            cue=next((w for w,n in INDEX['12'] if has(t,n)),None)
            if cue:policy=True;reasons['12']=dict(src,cue=cue);break
    if '12' in reasons and policy:tag('Chính sách giáo dục',reasons['12'])
    if not reasons:tagged.clear()
    else:
        for k,r in sorted(reasons.items()):
            if k!='12':tag(RULES[k][0],r)
        for cues,word in [('giao vien|nha giao|teachers|teacher','Giáo viên'),('hieu truong|principal|principals|headteacher','Hiệu trưởng'),('tieu hoc|primary school|elementary school|primary schools|elementary schools|primary education|elementary education|primary grades|elementary grades','Tiểu học'),('chien luoc ung pho|coping strategies|coping strategy','Chiến lược ứng phó')]:
            source=find(cues)
            if source:tag(word,source)
    if skipped:warnings.append('check_scope')
    if any(x['clipped'] for x in reasons.values()):warnings.append('check_full_clause')
    existing={keytag(x) for x in tags}
    candidates={k:v for k,v in tagged.items() if keytag(k) not in existing}
    variants={k:similar(k,tags) for k in candidates if similar(k,tags)}
    review=('missing_title' if not title.strip() else 'insufficient' if not reasons else
            'abstract_only' if all(v['field']!='title' for v in reasons.values()) else
            'multiple' if len(reasons)>1 else 'confirm')
    return dict(groups=sorted(reasons) or ['15'],tags=list(candidates),
        evidence={k:[v['field'],v['cue']] for k,v in reasons.items()},review=review,
        reason={'missing_title':'Thiếu tiêu đề', 'insufficient':'Chưa có căn cứ trong phạm vi nghiên cứu',
        'abstract_only':'Căn cứ chỉ có trong tóm tắt','multiple':'Duyệt từng nhóm liên quan','confirm':'Cần xác nhận'}[review],
        reasons=reasons,tag_reasons=candidates,variants=variants,ignored=skipped,locations=places[:10],
        education_policy=policy,warnings=sorted(set(warnings)),requires_review=True)

