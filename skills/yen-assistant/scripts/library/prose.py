"""Separate textual preservation from the judgment about the simulated evidence."""
from data import *
def facts(d):
    m=d['m']
    return (d['loc']+' · MÔ PHỎNG. '+m['population'].capitalize()+'. '+m['prompt']+
            ' Số trả lời lần lượt ở mức 0, 1, 2, 3, 4 tuần và ô trống là '+', '.join(map(str,d['counts']))+
            '. Chỉ dùng câu trả lời hợp lệ. Cắt ngang, tự báo cáo, không chọn mẫu xác suất. '+m['limit'])
def candidates(d):
    m=d['m'];a=d['a'];n=d['n']
    if m.get('binding_id'):
        from projects import sentence
        return [sentence(m,a,n,i) for i in (0,1)]
    need(m['project'] in TOPICS,'Chưa khai báo đề tài.')
    s=wording(m,a,n)
    intro=f"Trong phạm vi khảo sát này, khi xem xét {m['topic']} {m['context']}, "
    alt=intro+f"chúng tôi nhận thấy có {a} trong số {n} giáo viên trả lời hợp lệ ({pct(a,n)}) cho biết đã thực hiện việc này trong cả 4 tuần làm việc gần nhất, và cũng trong phạm vi khảo sát này, chúng tôi chưa có căn cứ để suy rộng kết quả cho giáo viên ở các trường khác."
    return [s,alt]
def reviewer(pid,draft,evidence,task):
    req=dict(version='0.1',mode='simulation',project=pid,brief='BR945',task=task,draft='TEXT45',role='evidence',scope='Đối chiếu từng phát biểu với đúng dòng nguồn, kiểm tra số liệu và giới hạn suy luận.',evidence=['BASIS45'],restrictions='Chỉ dùng hai tư liệu mô phỏng trong gói.',permissions='read_only',session='fresh')
    return dict(request=req,materials=dict(TEXT45=draft,BASIS45=evidence))
