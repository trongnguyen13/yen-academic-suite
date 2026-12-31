"""Bind statements to the configured action before allowing W4 arithmetic."""
from claims import *
from projects import normalize,validate_project
def bound(d,s):
    m=d['m'];v=key(s);q=d['counts'];n=d['n'];a=d['a']
    acts=sorted({key(w) for w in [m['action'],*m['aliases']]},key=len,reverse=True)
    pattern='(?:'+'|'.join(map(re.escape,acts))+')'
    linked='(?:'+pattern+'|'+'|'.join(re.escape(w) for w in m['short'])+')' if m.get('short') else pattern
    def report(ok,why,*z):return result(s,'match' if ok else 'issue',why,*z)
    def wait(why):return result(s,'read',why)
    def issue(why):return result(s,'issue',why)
    def context(why):return result(s,'context',why)
    def show(z):
        rule=', '.join(map(str,z['levels']))
        return f"Mức {rule} tuần · {z['count']}/{z['total']} giáo viên ({z['percent']})."
    def check(t,levels,total=None,den=None,pc=None):
        z=measure(d,levels,den)
        ok=int(t)==z['count'] and (total is None or int(total)==z['total']) and (pc is None or pc.replace('.',',')+'%'==z['percent'])
        return report(ok,show(z),z)
    if len(v)>9000:return wait('Vế dài cần đọc theo từng mệnh đề ở bản làm việc.')
    if v==key(m['limit']):return context('Giới hạn của câu hỏi đã khai báo.')
    # Generated phrasing is derived from validated data; it is never supplied as an expected answer.
    if any(v==key(t) for t in candidates(d)):
        return check(a,[4],n)
    if v.startswith('trong số ') and 'giáo viên trả lời câu hỏi về số tuần giáo viên ' in v:
        g=re.fullmatch(r'trong số (\d+) giáo viên trả lời câu hỏi về số tuần giáo viên '+pattern+r', có (\d+) giáo viên \(([\d,.]+)%\) cho biết đã '+pattern+r' trong cả 4 tuần làm việc gần nhất',v)
        if g:return check(g[2],[4],g[1],pc=g[3])
    if 'ghi nhận sự tiến bộ' in v and 'ghi nhận sự tiến bộ' not in m['action'] or 'trao đổi với đồng nghiệp' in v and 'trao đổi với đồng nghiệp' not in m['action']:
        return issue('Sai hoạt động. W4 của đề tài này hỏi giáo viên có '+m['action']+' trong bao nhiêu tuần.')
    if re.search(r'ghi nhận (?:trong |đủ |cả )',v) and 'ghi nhận' not in m['action']:
        return wait('Chưa rõ giáo viên ghi nhận điều gì. Cần đối chiếu với hoạt động “'+m['action']+'”.')
    if re.search(r'\d+ (?:tiết|buổi|lần|ngày|giờ|tháng|học sinh|hiệu trưởng|trường)\b',v):
        return issue('Sai đơn vị hoặc chủ thể. Câu hỏi đếm giáo viên theo số tuần, không đo '+m['excluded']+'.')
    if 'phiếu bỏ trống' in v and 'đều phải được tính' in v:return issue(f"Loại {q[-1]} ô trống. Mẫu số là {n}.")
    if re.search('đã cải thiện|chứng minh|bảo đảm|tất yếu|đã làm thay đổi|đã làm tăng|đã làm giảm|đồng nghĩa',v) and not re.match('chưa (?:thể|có)',v):
        return issue('Chưa đo tác động hay quan hệ nhân quả.')
    if not re.search(r'\d',v):
        if re.fullmatch(r'(?:chưa thể (?:từ đó )?kết luận|chưa có căn cứ (?:để )?khẳng định) rằng [^.;!?]+',v) and not re.search('nhưng|tuy nhiên|do đó|cho nên',v):
            return context('Vế giới hạn kết luận, không xác nhận tác động.')
        if re.fullmatch(r'(?:chúng tôi )?(?:tìm hiểu|xem xét|đặt câu hỏi về) (?:số tuần|việc) giáo viên '+pattern,v):
            return context('Câu dẫn về phạm vi của W4.')
        if m['term'] in v:
            if re.fullmatch(r'số tuần giáo viên '+linked+r' và số (?:lần|tiết) [^.;!?]+ là hai đại lượng cần được phân biệt',v):
                return context('Tách đơn vị tuần khỏi đại lượng chưa đo.')
            if v.endswith('?') and re.search('liệu|hay không|như thế nào|hay chưa',v):return context('Câu hỏi để thảo luận, không phải kết quả đo.')
            if re.fullmatch(r'nếu lấy (?:việc|số tuần) [^.;!?]+ thì còn một vấn đề cần được xem xét, đó là [^.;!?]+ như thế nào',v):
                return context('Câu đặt vấn đề cần tìm hiểu thêm.')
            if re.fullmatch(r'sự bằng nhau về số giáo viên lựa chọn hai mức trả lời này chưa cho phép [^.;!?]+',v):
                return dict(wait('Đọc cùng hai mức ở câu trước.'),relation='equal')
    if re.fullmatch(r'câu hỏi khảo sát mới cho biết trong 4 tuần được hỏi, giáo viên có '+pattern+r' trong bao nhiêu tuần',v):
        return context('Nêu nội dung câu hỏi gốc.')
    g=re.fullmatch(r'(?:trong )?(\d+) phiếu(?: khảo sát)?[,]? có (\d+) phiếu (?:để|bỏ) trống câu hỏi về (?:việc |số tuần giáo viên )?'+pattern,v)
    if g:return report((int(g[1]),int(g[2]))==(len(d['rows']),q[-1]),f"Trong {len(d['rows'])} phiếu có {q[-1]} ô trống.")
    g=re.fullmatch(r'nếu như đối với (\d+) phiếu để trống, chúng tôi chưa có căn cứ xác định giáo viên có '+pattern+r' hay không thì đối với (\d+) phiếu ghi 0 tuần, chính giáo viên đã cho biết mình không '+pattern+r' trong thời gian được hỏi',v)
    if g:
        z=measure(d,[0]);return report(int(g[1])==q[5] and int(g[2])==q[0],f'{q[5]} phiếu trống. '+show(z),z)
    g=re.fullmatch(r'tỷ lệ giáo viên (?:cho biết đã )?'+pattern+r' trong cả 4 tuần là ([\d,.]+)%(?: nếu làm tròn nửa lên đến một chữ số thập phân)?',v)
    if g:return check(a,[4],pc=g[1])
    g=re.fullmatch(r'trong nhóm (?:có |đã )?'+pattern+r' ít nhất (?:một|1) tuần, có (\d+) trong (\d+) giáo viên '+linked+r' cả 4 tuần',v)
    if g:
        if n==q[0]:return wait('Không có người đủ điều kiện.')
        return check(g[1],[4],g[2],range(1,5))
    g=re.fullmatch(r'số giáo viên '+pattern+r' trong ('+N+r') tuần bằng số giáo viên '+pattern+r' trong cả 4 tuần',v)
    if g and number(g[1])<=4:
        x=measure(d,[number(g[1])]);y=measure(d,[4])
        return report(x['count']==a,show(x)+' '+show(y),x,y)
    # Identify an explicit introductory population or a question context, then parse every reporting clause.
    intro=re.fullmatch(r'(?:(?:khi (?:xem xét|tìm hiểu) việc '+re.escape(key(m['term']))+r'(?: của giáo viên)?, chúng tôi nhận thấy, )?trong số (\d+) giáo viên trả lời(?: hợp lệ| câu hỏi về (?:việc )?'+pattern+r')?, )(.+)',v)
    vbody=intro[2] if intro else v
    item=re.compile(r'(?:cùng )?(?:có )?(\d+) giáo viên (?:cho biết )?(?:đã )?(?:(?:tuần nào cũng )('+pattern+r')|('+pattern+r') trong (?:cả |đủ )?('+N+r') tuần)')
    chunks=re.split(r' và (?=(?:có )?\d+ giáo viên )',vbody)
    parsed=[item.fullmatch(z) for z in chunks]
    if all(parsed):
        marks=[];ok=not intro or int(intro[1])==n
        for g in parsed:
            i=4 if g[2] else number(g[4])
            if not 0<=i<=4:return issue('Mức trả lời ngoài kỳ bốn tuần.')
            x=measure(d,[i]);marks.append(x);ok=ok and int(g[1])==x['count']
        if vbody.startswith('cùng ') and len({z['count'] for z in marks})>1:ok=False
        return report(ok,' '.join(show(z) for z in marks),*marks)
    g=re.fullmatch(r'(?:như vậy, )?nếu (?:căn cứ vào số tuần giáo viên có '+pattern+r' thì |gộp hai mức trả lời này, )số giáo viên (?:đã thực hiện hoạt động này|(?:cho biết đã )?'+pattern+r') ít nhất ('+N+r') tuần là (\d+) người',v)
    if g and number(g[1])<=4:
        x=check(g[2],range(number(g[1]),5))
        if 'gộp hai mức' in v:x.update(relation='union')
        return x
    # The legacy numeric grammar accepts only neutral frequency words after stripping the *declared* action.
    neutral=re.sub(r'(?<!\w)'+pattern+r'(?!\w)','chọn',v)
    if re.search(r'\b(?:ghi nhận|trao đổi)\b',neutral):return wait('Chưa nhận diện được nội dung hoạt động.')
    neutral=re.sub(r'\bchọn trong (cả |đủ )',r'chọn \1',neutral)
    pieces=re.split(r';\s*|, còn | và (?=(?:có )?\d+ (?:người|giáo viên) )',neutral)
    hits=[calculated(d,z,z) for z in pieces]
    if all(hits):
        qs=[y for x in hits for y in x['metrics']]
        status='issue' if any(x['level']=='issue' for x in hits) else 'read' if any(x['level']=='read' for x in hits) else 'match'
        return result(s,status,' '.join(show(x) for x in qs) or hits[0]['reason'],*qs)
    return wait('Chưa tách được đủ điều kiện. Đối chiếu với câu hỏi “'+m['prompt']+'”')
def relations(rows,d):
    for i,x in enumerate(rows):
        if not x.get('relation'):continue
        q=rows[i-1]['metrics'] if i and rows[i-1]['level']=='match' else []
        if len(q)!=2 or any(len(z['levels'])!=1 for z in q):
            x.update(level='read',reason='Chưa rõ hai nhóm ở câu trước.');continue
        if x['relation']=='equal':
            ok=q[0]['count']==q[1]['count']
            x.update(level='context' if ok else 'issue',reason='Hai nhóm bằng nhau về số người, chưa đo số tiết.' if ok else 'Hai nhóm không bằng nhau.')
        elif x['metrics'] and sorted(z['levels'][0] for z in q)!=x['metrics'][0]['levels']:
            x.update(level='issue',reason='Hai mức ở câu trước không tạo thành nhóm đã nêu.')
    return rows
