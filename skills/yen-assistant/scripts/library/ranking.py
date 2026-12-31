import re,unicodedata
from zotero import fold
def has(text,phrases):return any(' '+a+' ' in ' '+text+' ' for a in phrases)
ACTORS=[
 ('giang vien','gv dai hoc','lecturers','lecturer','university instructors','faculty'),
 ('giao vien','gv','teachers','teacher','instructors','educators'),
 ('hieu truong','ht','nguoi dung dau truong','principals','principal','headteachers','headteacher'),
 ('to truong','ttcm','department heads','subject team leaders','nguoi phu trach to'),
 ('hoc sinh','hs','pupils','students','learners','cac em','mot so em'),
 ('sinh vien','undergraduates','college students'),
 ('cha me','phu huynh','gia dinh','phhs','parents','families'),
 ('can bo xa','can bo cap xa','cb cap xa','commune officers','commune officials')]
LEVELS=[('tieu hoc','primary','elementary','cap mot'),('trung hoc co so','thcs','middle school','lower secondary','junior high'),('trung hoc pho thong','thpt','high school','upper secondary'),('dai hoc','university','universities','college'),('mam non','preschool','kindergarten')]
AREAS=[('nong thon','rural'),('do thi','thanh thi','urban','noi thanh'),('mien nui','mountainous','highland'),('ven bien','coastal'),('hai dao','island'),('ngoai thanh','suburban')]
PEOPLE=ACTORS+[('can bo quan ly','cbql','school managers','administrators'),('thu vien vien','nhan vien thu vien','librarians'),('nhan vien y te','school nurses'),('nhan vien','staff'),('tre em','tre','children')]
SHORT={'gv':'giáo viên','hs':'học sinh','sv':'sinh viên','gvcn':'giáo viên chủ nhiệm','cbql':'cán bộ quản lý','phhs':'cha mẹ học sinh','thcs':'trung học cơ sở','thpt':'trung học phổ thông','ttcm':'tổ trưởng chuyên môn','khgdcn':'kế hoạch giáo dục cá nhân','gvdh':'giảng viên','ph':'phụ huynh','bgh':'ban giám hiệu'}
def expand(q):
    ambiguous=[]
    def repl(m):
        s=m[0].lower()
        if s in ('th','ht'):
            if has(fold(q),('truong','giao vien','hoc sinh','gv','hs','giao duc','khgdcn','iep','du gio','cap','thcs','thpt')):
                return {'th':'tiểu học','ht':'hiệu trưởng'}[s]
            ambiguous.append(s);return m[0]
        if s=='ph' and not has(fold(q),('truong','hs','hoc sinh','tre','gv')):return m[0]
        return SHORT.get(s,m[0])
    q=re.sub(r'\bgv\s+(?:đh|dh|đại học|dai hoc)\b','giảng viên',q,flags=re.I)
    return re.sub(r'\b[a-zA-Z]+\b',repl,q),ambiguous
def first(t,groups):
    s=' '+t+' '
    return min(((s.index(' '+w+' '),-len(w),i) for i,g in enumerate(groups) for w in g if ' '+w+' ' in s),default=(0,0,None))[2]
def scope(t):
    return tuple(first(t,g) for g in (PEOPLE,LEVELS,AREAS))
def stance(t):
    if has(t,('du kien','se khao sat','chua co du lieu','chua thu thap','de nghi','kien nghi','chua khao sat','chua do','chua ghi nhan ket qua','proposal','planned','proposed','not measured','not collected','will assess','recommended','no data','no results','not evaluated','intends to')):return 'unclear'
    s=t.replace('khong chi ','').replace('not only ','').replace('khong gian ','').replace('khong khi ','')
    if has(s,('khong','chua the','chua thay','khong thay doi','that bai','giu nguyen','bat bien','it hon','no','not','never','without','failed','unchanged','unaffected','neither','little evidence','didn t','none','unchanged','unchanged outcomes')):return 'against'
    return 'for'
def direction(t):
    if t.endswith(' khong') or has(t,('hay khong','hay chua','hai chieu','trai chieu','lieu','whether','mixed evidence')) or t.split()[0] in ['does','did','is','are','can']:return 'both'
    return 'against' if stance(t)=='against' else 'for'
def unit(t):
    if has(t,('ty le','ti le','phan tram','proportion','percentage','percent','bao nhieu phan tram','share of')):return '%'
    if has(t,('bao nhieu','how many','how much','so luong','trung binh','average','mean')):
        for w in ['phut','gio','ngay','tuan','thang','lan','minutes','days','hours','weeks','times','months','diem','points','dong']:
            if has(t,(w,)):return w
        return 'count'
    return ''
def numbers(s,u):
    if not u:return []
    if u=='%':return re.findall(r'(?<!\d)\d{1,3}(?:[.,]\d+)?\s*(?:%|percent\b|phần trăm)',s,re.I)
    raw=unicodedata.normalize('NFD',s.lower().replace('đ','d'))
    raw=''.join(c for c in raw if unicodedata.category(c)!='Mn')
    if u!='count':return re.findall(r'\b\d+(?:[.,]\d+)?\s*'+u+r'\b',raw)
    return re.findall(r'\b(?!19\d\d|20\d\d)\d+\s+(?:hoc sinh|giao vien|nguoi|phu huynh|sinh vien|teachers|students|pupils|parents|participants)\b',raw)
def words(s):
    return re.findall(r'[^\W\d_]+',s.lower())
