"""Run actual installed skill entry points, with one bound project and a minimal per-stage packet."""
from editor import *
from synthesis import materials
from quality import final_check
import sys,subprocess,tempfile
FILES={'assistant':'yen','statistics':'yenstats','writing':'soat_tieng_viet','verifier':'verify','reviewer':'review'}
SK=R.parents[2]
ROLES='assistant literature research methodology statistics verifier writing reviewer curriculum teaching assessment slides'.split()
def invoke(role,argv,payload=None):
    script=SK/('yen-'+role)/'scripts'/(FILES.get(role,role)+'.py')
    with tempfile.TemporaryDirectory() as tmp:
        proc=subprocess.run([sys.executable,'-B','-X','utf8',str(script),*argv],cwd=tmp,
          input=json.dumps(payload,ensure_ascii=False).encode(),capture_output=True,timeout=90)
    if proc.returncode:raise ValueError(role+' '+proc.stderr.decode('utf8','replace')[-280:])
    return proc.stdout.decode('utf8') if argv[0]=='html' else json.loads(proc.stdout)
def audit_claims(d,proof,ref,call):
    m=d['m'];loc=d['loc']
    claims=[dict(id='QUOTE45',location='Bảng 1',kind='quote',ref=m['source'],quoted=d['quote'],excerpt=ref,source=loc)]
    for j,(idx,q) in enumerate(metrics(proof['rows']),1):
        claims.append(dict(id='ROW'+str(j),location=f'Câu {idx} · '+str(q['levels']),kind='ratio',count=q['count'],total=q['total'],weighted=False,claimed=q['percent'],source=loc))
    audit=call('verifier',['audit'],dict(mode='simulation',project=m['project'],draft='TEXT45',references=[m['source']],claims=claims))
    need(not audit['exceptions'] and not proof['hold'] and len(audit['rows'])==len(claims),'audit')
    return audit['rows']
def execute(d,guard=lambda:None,variant=0,others=(),draft=None,base=None,keep=False):
    validate_project(d)
    m=d['m'];pid=m['project'];a=d['a'];n=d['n'];pp=pct(a,n);scope='SC45'
    baseline=candidates(d)[variant] if base is None else base;t=candidates(d)[variant] if draft is None else draft
    loc=d['loc'];log=[];result={}
    proof=inspect(d,t,variant,baseline)
    need(not proof['hold'],'Có câu thiếu căn cứ hoặc chưa đọc. Bản nháp vẫn được giữ.')
    need(not proof['style_review'] or keep is True,'style_review')
    syn,sources=materials(d,others)
    binding=digest([m,t,d['quote'],syn,variant,baseline,keep])
    def call(role,cmd,data=None):
        guard();out=invoke(role,cmd,data);guard()
        script=SK/('yen-'+role)/'scripts'/(FILES.get(role,role)+'.py')
        log.append(dict(role=role,op='soat_tieng_viet' if role=='writing' else cmd[0],
               tool=sha(script.read_bytes()),request=digest(data if role!='writing' else [t,m['term']]),
               output=digest(out),binding=binding))
        return out
    def record(role,title,body,detail):
        result[role]=dict(title=title,body=body,detail=detail,project=pid,source=m['source'],rev=m['rev'],binding=binding,
            location=loc,role=role,mode='simulation',can_cite=False,can_publish=False)
        result[role]['receipt']=digest(result[role])
    route=call('assistant',['route','survey'])
    need(route['owner']=='yen-assistant','owner')
    record('assistant','Phiếu điều phối',m['title']+'. '+route['summary'],route)
    cat=dict(version='0.5',mode='simulation',project=pid,catalog='LIB'+m['key'].upper(),scope=dict(id=scope,question=m['prompt'],
            population=m['population'],context=m['context'],years=[2025,2025],languages=['vi'],topics=[dict(id='TUAN',label=m['topic'])]),
            queries=[dict(id='SEARCH',groups=[[m['title'].split()[0]],[m['title'].split()[-1]]])],
            records=sources)
    lit=call('literature',['search'],cat)
    expected={q['id']:(q['study'],q['passages'][0]['text'],q['passages'][0]['locator']) for q in sources}
    got={q['record']:(q['study'],q['text'],q['locator']) for q in lit['evidence']}
    need(got==expected and len(lit['inventory'])==len(expected) and len(lit['evidence'])==len(expected) and
        not lit['version_alerts'] and not lit['version_comparisons'],'Danh mục, phiên bản hoặc đoạn trích thay đổi. Đọc lại các nguồn.')
    ref=got[m['source']][1]
    record('literature','Đoạn tài liệu được chọn',facts(d)+'\n'+syn['summary'],lit['evidence'])
    res=call('research',['analyze'],dict(mode='simulation',project=pid,scope_id=scope,aim='describe',catalog=cat,report=lit))
    pro=res['matrix'][0]['proposal']
    need(res['stage']=='options_only' and res['fingerprint']==lit['fingerprint'] and pro,'research')
    record('research','Câu hỏi và mục tiêu',pro['question']+'\n'+pro['objective']+'\n'+pro['boundary']+'\n'+syn['summary'],res['matrix'][0])
    design=dict(version='0.6.1',mode='simulation',project=pid,scope=scope,plan='PLAN45',instrument='FORM45',
        origin=dict(catalog=cat['catalog'],fingerprint=res['fingerprint']),aim='describe',design='cross_sectional',
        unit='respondent',selection='volunteer',population=pro['respondent'],context=m['context'],period=dict(length=4,unit='tuần'),
        window='4 tuần làm việc gần nhất',eligibility=m['population']+' trong 4 tuần làm việc gần nhất.',
        sampling='Giả định tham gia tự nguyện một lần, không chọn mẫu xác suất.',size_basis=f'{len(d["rows"])} dòng giả lập để thử phần mềm.',
        ethics='unassessed',weighted=False,missing='per_item',objectives=[dict(id='TUAN',question=pro['question'],objective=pro['objective'])],
        items=[dict(id='W4',objective='TUAN',text=m['prompt'],type='count',unit='tuần',bound='period',min=0,max=4,gate=None)])
    method=call('methodology',['check'],design)
    need(method['stage']=='simulation_ready','method')
    record('methodology','Thiết kế và chỉ báo',method['matrix'][0]['prompt']+'\n'+design['sampling']+' '+method['matrix'][0]['denominator'],method)
    table={f:method[f] for f in ['version','mode','project','scope','plan','instrument','fingerprint']}
    table.update(table='TABLE01',rows=d['rows'])
    analysis=call('statistics',['analyze'],dict(mode='simulation',project=pid,scope=scope,design=design,review=method,data=table))
    z=analysis['results']['W4'];freq=z['frequencies']
    counts=[freq.get(str(i),{}).get('count',0) for i in range(5)]+[z['counts']['missing']]
    need(counts==d['counts'] and z['denominator']==n,'stats')
    for i in range(5):freq.setdefault(str(i),dict(count=0,percent='0.0'))
    need(Decimal(freq['4']['percent'].replace(',','.'))==Decimal(pp[:-1].replace(',','.')),'pct')
    summary=f"Trong {len(d['rows'])} phiếu, có {n} câu trả lời hợp lệ và {len(d['rows'])-n} ô trống. Có {a}/{n} giáo viên ({pp}) chọn mức 4 tuần."
    record('statistics','Bảng tần số và mẫu số',summary+'\nTừ 0 đến 4 tuần lần lượt có '+', '.join(map(str,counts[:5]))+' người.',
           dict(counts=z['counts'],summary=z['summary'],frequency={k:{i:b[i] for i in ['count','percent']} for k,b in freq.items()}))
    audit=audit_claims(d,proof,ref,call)
    record('verifier','Đối chiếu từng câu với bảng',proof_lines(proof['rows'])+'\nCòn phải đọc ngữ cảnh.',audit)
    with tempfile.TemporaryDirectory() as tmp:
        before=Path(tmp)/'before.txt';after=Path(tmp)/'after.txt'
        before.write_bytes(baseline.encode());after.write_bytes(proof['text'].encode())
        phrase=m['term'] if variant==0 or 'trong phạm vi khảo sát này' not in norm(t) else 'trong phạm vi khảo sát này'
        writing=call('writing',[str(after),'--before',str(before),'--keep',phrase,'--json'])
        delivered=after.read_bytes().decode('utf8')
    trace=dict(exact=t==delivered,original=sha(t.encode()),delivered=sha(delivered.encode()))
    trace.update(base=sha(baseline.encode()),base_count=baseline.casefold().count(phrase),confirmed=bool(keep),phrase=phrase,before=t.casefold().count(phrase),after=delivered.casefold().count(phrase))
    need(trace['exact'] and trace['after']==trace['before'],'style')
    record('writing','Câu dài đã soát',delivered,dict(comparison=trace,analysis=writing,style=proof['style'],review=proof['rows'],baseline=baseline))
    packet=reviewer(pid,delivered,facts(d),'EV'+pid)
    screen=call('reviewer',['screen'],packet)
    need(screen['allow'] and not screen['counted'],'review')
    record('reviewer','Gói đọc độc lập',packet['materials']['TEXT45']+'\n\nGói đã sàng lọc. Cần đọc chứng cứ, chưa tính một lượt duyệt.',dict(screen=screen,evidence=facts(d)))
    teach(call,record,d,summary)
    need(list(result)==ROLES and all(x['binding']==binding for x in log),'roles')
    final=final_check(d,result,t,binding,syn)
    guard()
    return dict(quality=final,synthesis=syn,binding=binding,project=pid,version=m['rev'],products=result,calls=log,pdf=m['pdf'],csv=m['csv'],statement=trace,variant=variant)
def teach(call,record,d,summary):
    m=d['m'];pid=m['project'];loc=d['loc'];a=d['a'];n=d['n'];pp=pct(a,n)
    common=dict(project=pid,brief='EDU45',version='0.7.1',mode='simulation')
    outcomes=['Phân biệt ô trống và mức 0 tuần.','Tính tỷ lệ giáo viên chọn mức 4 tuần.','Diễn giải kết quả trong nhóm trả lời hợp lệ.']
    titles=['Ai được tính vào mẫu số?','Tỷ lệ nào phù hợp?','Giới hạn của số liệu']
    prompts=['Giải thích vì sao cần phân biệt người chọn 0 tuần với người bỏ trống.',
        'Tính tỷ lệ giáo viên chọn mức 4 tuần trên số người trả lời hợp lệ và ghi đơn vị.',
        'Viết một nhận xét về nhóm trả lời và giải thích điều chưa thể kết luận. '+m['question']]
    actions=['DISTINGUISH','CALCULATE','INTERPRET'];focus=['Nhóm đủ điều kiện','Mẫu số và đơn vị','Giới hạn suy luận']
    keys=[f"Có {d['counts'][0]} người chọn 0 tuần vẫn được tính, {len(d['rows'])-n} ô trống bị loại. Mẫu số là {n}.",
          f"Đáp án giảng viên · {a}/{n} = {pp} theo người.",summary+' '+m['limit']]
    material=[m['prompt']+f"\n{len(d['rows'])} phiếu, {len(d['rows'])-n} phiếu bỏ trống ô này. {d['counts'][0]} người chọn 0 tuần.",f"{a} người chọn 4 tuần. {len(d['rows'])-n} trong {len(d['rows'])} phiếu bỏ trống câu hỏi.",
              'Khảo sát cắt ngang. Mỗi giáo viên tự báo cáo một lần, tham gia tự nguyện.']
    spec=dict(**common,course='COURSE45',title=m['title'],status='proposed',audience='Học viên cao học Quản lý giáo dục',
      prerequisites='Đọc bảng tần số.',aim='Sử dụng đúng mẫu số và giới hạn suy luận khi đọc bảng khảo sát.',minutes=30,
      outcomes=[dict(id=f'CD{i}',performance=o,evidence=titles[i],action=actions[i]) for i,o in enumerate(outcomes)],
      units=[dict(id='BH01',title=m['title'],minutes=30,outcomes=['CD0','CD1','CD2'])])
    course=call('curriculum',['check'],spec);need(course['stage']=='proposed','course')
    record('curriculum','Đề cương chuyên đề 30 phút',course['title']+'\n'+'\n'.join(outcomes),course['matrix'])
    plan=dict(upstream=spec,spec=dict(**common,parent=course['fingerprint'],unit='BH01',assumptions='Thảo luận theo cặp.',
        alternative='Có thể dùng phiếu in.',materials=[dict(id=f'M{i}',title=['Câu hỏi khảo sát','Số người trả lời','Thiết kế'][i],
        kind='derived',locator=loc,content=v) for i,v in enumerate(material)],
        activities=[dict(id=f'A{i}',title=titles[i],minutes=[8,10,12][i],outcome=f'CD{i}',
        teacher=['Mời học viên phân loại hai trường hợp.','Yêu cầu nêu rõ đơn vị người.','Đối chiếu từng phát biểu với thiết kế.'][i],
        prompt=v,material=f'M{i}',product=f'P{i}') for i,v in enumerate(prompts)]))
    lesson=call('teaching',['check'],plan);need(lesson['stage']=='lesson_draft','teaching')
    record('teaching','Kế hoạch tổ chức lớp','\n'.join(f"{r['start']}–{r['end']} phút · {r['prompt']}" for r in lesson['timeline']),lesson['timeline'])
    assessment=dict(upstream=plan,spec=dict(**common,parent=lesson['fingerprint'],purpose='formative',policy='proposed',scale=6,
        questions=[dict(id=f'Q{i}',activity=f'A{i}',product=f'P{i}',outcome=f'CD{i}',action=actions[i],material=f'M{i}',prompt=v,key=keys[i],
        criteria=[dict(id=f'T{i}',focus=focus[i],absent='Thiếu hoặc sai căn cứ.',partial='Đúng một phần, chưa giải thích.',met=outcomes[i]+' Có giải thích.')]) for i,v in enumerate(prompts)]))
    assessed=call('assessment',['check'],assessment);need(assessed['stage']=='assessment_draft','assessment')
    record('assessment','Hướng dẫn chấm cho giảng viên','\n'.join(f"{r['question']} · {r['key']}" for r in assessed['instructor']),assessed)
    public=call('teaching',['public'],plan)
    slides=dict(upstream=public,spec=dict(**common,parent=public['lesson'],public_hash=digest(public),content_state='simulation_only',
         audience=public['audience'],minutes=public['minutes'],sequence=[r['activity'] for r in public['pages']]))
    deck=call('slides',['check'],slides);page=call('slides',['html'],slides)
    need(deck['stage']=='preview_only' and all(x not in page for x in keys+[r['teacher'] for r in lesson['timeline']]),'leak')
    record('slides','Ba trang chiếu cho học viên','\n'.join(r['title']+' · '+r['prompt'] for r in deck['pages']),dict(html=page,pages=deck['pages']))
if __name__=='__main__':
    for k in TOPICS:
        for rev in (1,2):
            from synthesis import extras
            x=execute(source(ROOT,k,rev),others=extras(ROOT,k))
            print(k,rev,len(x['calls']),x['statement']['after'],flush=True)
