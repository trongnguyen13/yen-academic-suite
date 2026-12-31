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
def suggest(d):
    title=d.get('title') or ''
    tags=[x['tag'] for x in d.get('tags',[])]
    fields={'title':norm(title),'abstract':norm((d.get('abstractNote') or '')[:10000])}
    body=' '.join(fields.values())
    edu=any(hit(body,w) for w in (EDU+'|học đường|tiểu học|trung học|giảng dạy|lớp học|giảng đường|cơ sở đào tạo|nhà giáo|giáo dục viên|pedagogy|university').split('|'))
    evidence={}
    for k,(label,words) in RULES.items():
        if k=='15':continue
        if k in ('04','08','10','11','12') and not edu:continue
        if k=='09':words+='|lớp hòa nhập|lớp học hòa nhập|inclusive classroom|inclusive school'
        if k=='10':
            words+='|stress công việc|stress nghề nghiệp|căng thẳng trong công việc|work stress|workplace stress|occupational burnout'
            if any(hit(body,w) for w in ('workload','job demands','teaching load','work demands')):
                words+='|emotional exhaustion'
        if k=='04' and any(hit(body,w) for w in ('quản lý doanh nghiệp','quản lý công ty')) and not hit(body,'đội ngũ giáo viên'):continue
        for field,t in fields.items():
            found=next((w for w in words.split('|') if hit(t,w)),None)
            if found:
                evidence[k]=[field,found]
                break
    if '09c' in evidence and not any(k in evidence for k in ('09','09a','09b')):del evidence['09c']
    if any(k in evidence for k in ('09a','09b')):evidence.setdefault('09',['parent','09a/09b'])
    if '09' in evidence and '09b' not in evidence and any(hit(body,w) for w in ('quản lý của hiệu trưởng','quản lý nhà trường','school management','principal leadership')):
        evidence['09b']=['context','09 + 03']
    if not title.strip() or not evidence:
        return dict(groups=['15'],tags=[],evidence={},review='missing_title' if not title.strip() else 'insufficient')
    labels=[RULES[k][0] for k in sorted(evidence)]
    for cue,tag in [('đồng nai','Đồng Nai'),('giáo viên','Giáo viên'),('teachers','Giáo viên'),('tiểu học','Tiểu học'),('primary school','Tiểu học'),('chiến lược ứng phó','Chiến lược ứng phó'),('coping strategies','Chiến lược ứng phó')]:
        if hit(body,cue) and tag not in labels:labels.append(tag)
    labels=[s for s in labels if norm(s) not in {norm(x) for x in tags}]
    return dict(groups=sorted(evidence),tags=labels,evidence=evidence,
        review='abstract_only' if all(v[0]!='title' for v in evidence.values()) else 'multiple' if len(evidence)>1 else 'confirm')
