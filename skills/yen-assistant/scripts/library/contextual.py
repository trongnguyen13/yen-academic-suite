"""Explicitly bounded structures for reporting, framing and interpreting the W4 variable."""
from claims import *
def context(d,s):
    v=key(s);job=d['m']['project']=='JOB'
    if (job and 'ghi nhận' in v) or (not job and 'trao đổi' in v):return None
    activity=(r'trao đổi với đồng nghiệp(?: khi gặp áp lực nghề nghiệp)?' if job else r'ghi nhận(?: sự tiến bộ của học sinh(?: theo mục tiêu của kế hoạch giáo dục cá nhân)?)?')
    people=r'(?P<count>\d{1,6}) giáo viên (?:(?:trả lời|cho biết) )?(?:đã )?'
    verb='(?:'+activity+r'|thực hiện việc ghi nhận)'
    if job:verb=activity
    def verdict(ok,why,*qs):return result(s,'match' if ok else 'issue',why,*qs)
    if not job and re.fullmatch(r'khi (?:tìm hiểu|xem xét) việc thực hiện kế hoạch giáo dục cá nhân, chúng tôi quan tâm đến việc giáo viên có '+activity+r' hay không và,? (?:nếu có,? )?giáo viên đã '+activity+r' trong bao nhiêu tuần',v):
        return result(s,'context','Câu dẫn nêu câu hỏi về việc ghi nhận và số tuần. Không gán kết quả cho học sinh.')
    if job and re.fullmatch(r'(?:điều mà chúng tôi muốn lưu ý ở đây là )?việc giáo viên có '+activity+r' và việc giáo viên có giảm được áp lực nghề nghiệp sau khi trao đổi với đồng nghiệp là hai vấn đề khác nhau, (?:trong khi|song) câu hỏi được đặt ra mới chỉ đề cập đến vấn đề thứ nhất',v):
        return result(s,'context','Giới hạn của câu hỏi. Chỉ đo hành vi trao đổi.')
    if re.fullmatch(r'(?:chúng tôi )?(?:xem xét|đặt câu hỏi về|tìm hiểu) (?:số tuần|việc) giáo viên (?:đã )?'+activity,v):
        return result(s,'context','Câu dẫn về phạm vi W4. Không có số liệu cần tính.')
    if job and re.fullmatch(r'(?:khảo sát này |số liệu này |câu hỏi này )?(?:chưa|không) (?:cho phép (?:chúng tôi )?(?:kết luận|khẳng định)|đo được|phản ánh) (?:việc )?(?:trao đổi với đồng nghiệp (?:có |đã )?(?:làm |giúp )?giảm (?:được )?áp lực nghề nghiệp(?: hay không)?|mức (?:giảm )?áp lực nghề nghiệp)',v):
        return result(s,'context',d['m']['limit'])
    g=re.fullmatch(r'tỷ lệ giáo viên (?:'+activity+r'|trao đổi) (ít nhất|từ|đúng) ('+N+r') tuần( trở lên)?, nếu chỉ xét nhóm (?:có trao đổi|có ghi nhận), là (\d{1,3}(?:[.,]\d{1,4})?)%',v)
    if g:
        level=number(g[2])
        if not 1<=level<=4 or (g[1]=='từ' and not g[3]) or (g[1]=='đúng' and g[3]):return result(s,'read','Cần làm rõ ngưỡng và nhóm đủ điều kiện.')
        q=measure(d,[level] if g[1]=='đúng' else range(level,5),range(1,5))
        return verdict(g[4].replace('.',',')+'%'==q['percent'],'Trong nhóm có thực hiện ít nhất một tuần. '+desc(q),q)
    g=re.fullmatch(r'trong (\d{1,6}) phiếu(?: khảo sát)?, có (\d{1,6}) phiếu (?:để|bỏ) trống câu hỏi về số tuần giáo viên '+activity,v)
    if g:return verdict((int(g[1]),int(g[2]))==(len(d['rows']),d['counts'][5]),f"Trong {len(d['rows'])} phiếu có {d['counts'][5]} ô trống.")
    g=re.fullmatch(r'nếu như (\d{1,6}) phiếu bỏ trống không cho phép chúng tôi xác định giáo viên có thực hiện việc ghi nhận hay không thì (\d{1,6}) phiếu ghi 0 tuần lại cho phép chúng tôi xác định, theo ý kiến của giáo viên, trong (?:bốn|4) tuần được hỏi, giáo viên không thực hiện việc ghi nhận',v)
    if g and not job:
        z=measure(d,[0])
        return verdict((int(g[1]),int(g[2]))==(d['counts'][5],z['count']),f"Phân biệt {d['counts'][5]} ô trống với mức 0 hợp lệ. "+desc(z),z)
    g=re.fullmatch(r'(?:trong số (\d{1,6}) giáo viên (?:đã )?trả lời(?: câu hỏi này| hợp lệ)?, )?có (\d{1,6}) giáo viên cho biết (?:đã )?(?:tuần nào cũng '+activity+'|'+verb+r' trong (?:cả |đủ )?('+N+r') tuần)(?: và (\d{1,6}) giáo viên cho biết (?:đã )?'+activity+r' trong (?:cả |đủ )?('+N+r') tuần)?',v)
    if g:
        n,four,i,second,j=g.groups()
        if any(t and number(t)>4 for t in (i,j)):return result(s,'issue','Số tuần ngoài miền đo.')
        q=measure(d,[number(i) if i else 4]);qs=[q]
        ok=(not n or int(n)==d['n']) and int(four)==q['count']
        if second:
            other=measure(d,[number(j)]);qs.append(other)
            ok=ok and int(second)==other['count']
        return verdict(ok,' '.join(map(desc,qs)),*qs)
    g=re.fullmatch(r'số giáo viên '+activity+r' trong cả 4 tuần là (\d{1,6}) người, số giáo viên không '+activity+r' trong tuần nào là (\d{1,6}) người',v)
    if g:
        a=measure(d,[4]);z=measure(d,[0])
        return verdict((int(g[1]),int(g[2]))==(a['count'],z['count']),desc(a)+' '+desc(z),a,z)
    g=re.fullmatch(r'chênh lệch ('+N+r') người giữa hai nhóm giáo viên là chênh lệch về số người lựa chọn hai mức trả lời, chưa cho biết nhóm giáo viên nào chịu nhiều áp lực nghề nghiệp hơn',v)
    if g and job:return dict(result(s,'read','Cần xác định hai mức đang được so sánh.'),depends='gap',value=number(g[1]))
    g=re.fullmatch(r'(?:như vậy, )?nếu gộp hai mức trả lời này, số giáo viên cho biết đã '+activity+r' ít nhất ('+N+r') tuần là (\d{1,6}) người',v)
    if g and number(g[1])<=4:return dict(result(s,'read','Cần đối chiếu hai mức nêu trước.'),depends='sum',minimum=number(g[1]),value=int(g[2]))
def connect(rows,d):
    for i,r in enumerate(rows):
        if not r.get('depends') or not i:continue
        prev=rows[i-1];qs=prev['metrics']
        if prev['level']!='match' or len(qs)!=2 or any(len(q['levels'])!=1 for q in qs):continue
        if r['depends']=='gap':
            value=abs(qs[0]['count']-qs[1]['count']);why=f"Chênh lệch tuyệt đối {value} người. Chưa đo mức áp lực."
        else:
            levels=sorted(q['levels'][0] for q in qs)
            if levels!=list(range(r['minimum'],5)):continue
            q=measure(d,levels);qs=[q];value=q['count'];why=desc(q)
        r.update(level='match' if value==r['value'] else 'issue',metrics=qs,reason=f'Đối chiếu câu {i}. '+why)
    return rows
