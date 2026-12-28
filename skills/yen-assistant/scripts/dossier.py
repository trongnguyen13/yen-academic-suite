"""One scoped simulation, cross-skill dependency graph, immutable output directories."""
from pathlib import Path
from html import escape
from collections import Counter
import json,re
import yencore as core
import project as registry
import survey_analysis as sa
import survey_report as report
import survey_io as io
import survey_quality as quality
import research,pilot,dossier_class as school

need=core.require
import academic_guard as guard
VERSION="1.2"
def catalog(project,cfg=None):
    cat=(cfg or pilot.profile(quality.DN))["catalog"]
    return dict(cat,project=project)

def reading(cat,project,cfg=None):
    default=catalog(project,cfg)
    need(cat["project"]==project and cat["mode"]=="simulation" and cat["scope"]==default["scope"],"Khác kho, phạm vi hoặc đề tài.")
    log=research.lib.search(cat)
    result=research.analyze(dict(mode="simulation",project=project,scope_id=cat["scope"]["id"],aim="describe",catalog=cat,report=log))
    need({m["topic"] for m in result["matrix"]}=={t["id"] for t in cat["scope"]["topics"]} and all(m["full"] and not m["version_alerts"] for m in result["matrix"]),
         "Thiếu tài liệu được đọc đầy đủ cho hai chủ đề hoặc có xung đột phiên bản.")
    return log,result

def read_json(path):
    return json.loads(io.read_file(path).decode("utf-8-sig"))

def load(path):
    p=Path(path).absolute()
    m=read_json(p)
    sig=m.pop("signature")
    need(sa.digest(m)==sig and m["version"] in ("1.0","1.1",VERSION) and m["mode"]=="simulation","Hồ sơ sai phiên bản hoặc thay đổi.")
    need(set(m["products"])==set(core.RELEASE["skills"]),"Thiếu sản phẩm.")
    for f,expected in m["files"].items():
        need(re.fullmatch(r"[a-zA-Z0-9_-]+(?:/[a-zA-Z0-9_-]+)?\.[a-z]+",f)
             and io.sha(io.read_file(p.parent/f))==expected,"Tệp đã thay đổi · "+f)
    m["signature"]=sig
    return m

def dependencies(r,reading_hash,cfg,facts,bindings,exam):
    nodes={}
    def add(k,owner,parents,val):
        need(k not in nodes and all(p in nodes for p in parents),"Liên kết thiếu hoặc trùng.")
        nodes[k]=dict(skill="yen-"+owner,parents=sorted(set(parents)),value=val)
    add("SCOPE","assistant",[],r["plan_hash"])
    add("CATALOG","literature",["SCOPE"],reading_hash)
    add("QUESTION","research",["CATALOG"],r["plan"]["question"])
    add("DESIGN","methodology",["QUESTION"],r.get("collection",r["plan"]["period"]))
    add("INPUT","statistics",["DESIGN"],r["data_hash"])
    add("WARN","methodology",["INPUT"],sa.digest(r["warnings"]))
    fields={k for items in bindings.values() for k in items}
    for text in cfg["summary"]:fields.update(school.TOKEN.findall(text))
    for spec in r["article"]["entries"].values():fields.update(spec["facts"])
    for keys in cfg["questions"].values():fields.update(keys)
    for f in list(fields):
        if f.startswith("ALL."):fields.update(g+f[3:] for g in r["results"])
    for f in sorted(fields,key=lambda k:(k.startswith("ALL."),k)):
        if f.startswith("ALL."):
            add(f,"statistics",[g+f[3:] for g in r["results"]],facts[f])
            continue
        group,key,metric=(f.split(".")+[""])[:3]
        cols=list(r["plan"]["pairs"].get(key,[]))
        for prefix,columns in cfg["columns"].items():
            if (key+"."+metric).startswith(prefix if "." in prefix else prefix+"."):cols.extend(columns)
        if key in cfg["multiple"]:cols.extend(cfg["multiple"][key]["columns"])
        if not cols:cols.append(r["plan"]["id"] if key=="N" else key)
        for k in list(cols):
            cols.extend(r["plan"]["variables"].get(k,{}).get("when",{}))
        parents=[]
        for col in cols:
            src="COL."+group+"."+col
            if src not in nodes:add(src,"statistics",["DESIGN"],group+" · "+col)
            parents.append(src)
        add(f,"statistics",parents,facts[f])
    claims=[]
    for name,spec in r["article"]["entries"].items():
        key="LINE_"+name
        add(key,"verifier",spec["facts"],dict(line=spec["line"],matched=spec["matched"]))
        claims.append(key)
    add("DRAFT","writing",claims+["WARN","INPUT"],r["article"]["sha256"])
    add("READ","reviewer",["DRAFT"],"pending")
    add("COURSE","curriculum",["DESIGN"],"45 min")
    for a in cfg["classroom"]["teaching"]["activities"]:
        key=a["id"]
        add(key,"teaching",["COURSE",*bindings[key]],key)
        add("SLIDE"+key[1:],"slides",[key],key)
    for q in exam["questions"]:
        add(q["id"],"assessment",[q["activity"],*bindings[q["id"]]],q["id"])
    return nodes

def delta(nodes,prev):
    if not prev:return dict(changes={},impact=[],removed=[])
    old=prev["nodes"]
    changed={k:dict(before=old.get(k,{}).get("value"),after=v["value"])
             for k,v in nodes.items() if v!=old.get(k)}
    removed=sorted(set(old)-nodes.keys())
    impact=set(registry.flat(registry.reach(nodes,changed,True)))
    if removed:impact.update(registry.flat(registry.reach(old,removed,True)))
    return dict(changes=changed,impact=sorted(impact),removed=removed)

def make(a):
    plan=sa.design.load(a.plan)
    project=plan["project"]
    cfg=sa.profile(plan)
    need(plan["mode"]=="simulation" and cfg and plan["product"]=="article" and
         all(plan[k]==v for k,v in cfg["structure"].items()),"Cần cấu hình bài báo mô phỏng đúng công cụ và phạm vi.")
    prev=load(a.previous) if a.previous else None
    if prev:need((prev["project"],prev["plan_hash"])==(project,sa.digest(plan)),"Sai đề tài hoặc thiết kế.")
    cat=read_json(a.catalog) if a.catalog else catalog(project,cfg)
    log,res=reading(cat,project,cfg)
    pins=guard.pin(cfg,cat,project,read_json(a.data_json) if a.data_json else None)
    files={}
    for pair in a.csv:
        g,sep,path=pair.partition("=")
        need(sep and g not in files,"CSV cần GROUP=PATH, không trùng nhóm.")
        files[g]=Path(path)
    checks=read_json(a.checks)
    r=sa.analyze(plan,a.xlsx,files,a.article,a.checks,Path(a.previous).parent/"survey/report.json" if prev else None,roles=a.roles,data_json=a.data_json,internal=True)
    need(not r["errors"],"Dừng trước bàn giao. Rà phiếu bằng pipeline · "+", ".join(sorted(set(i["reason"] for i in r["errors"]))))
    need(sa.digest(checks)==r["article"]["checks_hash"],"Bảng liên kết đã đổi.")
    raw=io.read_file(a.article)
    need(io.sha(raw)==r["article"]["sha256"],"Bản thảo thay đổi.")
    if a.data_json:need(io.sha(io.read_file(a.data_json))==r["files"]["json"],"Dữ liệu JSON thay đổi.")
    academic=guard.scan(r,cfg,raw,checks,prev)
    r.pop("_examples",None)
    academic["sources"]=pins
    facts=school.prepare(cfg,r)
    lesson,course,teaching,exam,slides,bindings=school.build(project,"BR91",cfg,facts)
    nodes=dependencies(r,sa.digest(cat),cfg,facts,bindings,exam)
    diff=delta(nodes,prev)
    pilot_sheet=pilot.checklist(project,plan["instrument"].replace(" ","-"))
    if prev:need(prev.get("profile_hash")==sa.digest(cfg),"Cấu hình đã đổi. Lập mốc mới.")
    oldrev=prev["revision"] if prev else 0
    rev=oldrev+1
    header=f"{project} · bản {rev} · MÔ PHỎNG"
    root=core.secure_path(Path(a.out).absolute())
    need(not root.exists(),"Cần thư mục phiên bản mới.")
    root.mkdir(parents=True,exist_ok=False)
    if academic["stage"]=="revise":r["stage"]="revise"
    report.export(r,root/"survey",a.article if a.annotate else None,a.checks)
    def write(file,text):
        with (root/file).open("x",encoding="utf8") as h:h.write(text)
    def save(file,obj):write(file,json.dumps(obj,indent=2,ensure_ascii=False))
    products={}
    def product(owner,title,lines,target=None):
        skill="yen-"+owner
        path=target or owner+".md"
        products[skill]=dict(title=title,lines=lines,file=path)
        if not target:write(path,"# "+title+"\n\n"+header+"\n\n"+"\n\n".join(lines))
    mismatches=r["article"]["mismatch"]
    save("academic.json",academic)
    write("academic.md","\n\n".join(guard.brief(academic)))
    with (root/"survey/writer.md").open("a",encoding="utf8") as stream:
        stream.write("\n\n## Kiểm tra học thuật trước khi viết\n\n"+"\n\n".join(guard.brief(academic)))
    product("assistant","Nhật ký điều phối",[plan["question"],f"{len(academic['issues'])} điểm cần đọc trong academic.md. Chưa duyệt học thuật.","Phạm vi · "+header,
        f"{len(r['warnings'])} cảnh báo cần giải thích. {len(mismatches)} dòng chưa khớp. Không phát hành học liệu hoặc bài báo tự động.",
        "Mục phải rà khi thay đổi · "+(", ".join(diff["impact"]) or "Chưa phát hiện thay đổi so với mốc đã chọn hoặc đây là bản đầu.")])
    save("reading.json",log)
    product("literature","Bảng đọc có vị trí",["Toàn bộ tư liệu dưới đây là phiếu quy tắc giả lập, không dùng làm trích dẫn khoa học."]+
        [x["title"]+" · "+p["locator"]+" · "+p["text"] for x in cat["records"] if x["decision"]=="include" and x["id"] in {i for q in log["log"] for i in q["matches"]} for p in x["passages"]])
    save("research.json",res)
    product("research","Câu hỏi và giới hạn",[cfg["focus"],
        "Căn cứ minh họa chỉ định hướng cách đọc phiếu. Chưa chứng minh khoảng trống nghiên cứu."]+[m["label"]+" · "+m["limit"] for m in res["matrix"]])
    save("pilot.json",pilot_sheet)
    product("methodology","Phạm vi và kiểm tra công cụ",[plan["period"],*cfg["method"],
        f"Còn {len(pilot_sheet['items'])} mục thử công cụ cần minh chứng. Không coi dữ liệu giả lập là đánh giá độ tin cậy."]+
        [str(n)+" cảnh báo · "+quality.NOTES[k] for k,n in Counter(w["reason"] for w in r["warnings"]).items()])
    product("statistics","Bảng phân tích theo nhóm",["Đã đọc · "+", ".join(r["formats"])]+[
        f"{g} · {v['size']} phiếu"+(f", A7 có {v['A7']['responses']} cặp đủ, trung vị {facts[g+'.A7.median_pct']}, tỷ lệ theo lượt {facts[g+'.A7.pooled']}." if "A7" in v else ".")
        for g,v in r["results"].items()]+[school.render(t,facts) for t in cfg["summary"]],"survey/index.html")
    product("writing","Phiếu giao viết và bản đối chiếu",["Giữ đúng đơn vị, thời điểm, giới hạn mô phỏng và cảnh báo. Chờ xác nhận trước khi sửa văn bản.",
        "Các dòng lệch · "+(", ".join(mismatches) or "Không có trong phạm vi đã khai.")],"survey/writer.md")
    product("verifier","Đối chiếu từng nhận định",[f"{len(checks['lines'])} dòng có mã. Phần còn lại cần người kiểm chứng.",
        "Các dòng còn chữ số ngoài mã · "+", ".join(map(str,r["article"]["unlinked"]))]+[
        name+" · Cần đọc lại dòng "+str(r["article"]["entries"][name]["line"])+" · "+", ".join(r["article"]["entries"][name]["facts"]) for name in mismatches])
    product("reviewer","Kế hoạch đọc độc lập",["Chưa thực hiện phản biện. Chỉ chuyển bản sạch sau khi đủ điều kiện, từng vai trò mở phiên riêng. Không chuyển báo cáo nội bộ."]+
        [f"Lượt {i} · {role} · chờ" for i,role in enumerate(registry.ROLES,1)])
    save("alignment.json",lesson["matrix"])
    product("curriculum","Đề cương 45 phút",[course["title"],course["audience"]]+[
        o["id"]+" · "+o["performance"]+" "+o["evidence"] for o in course["outcomes"]])
    product("teaching","Kế hoạch tổ chức hoạt động",[
        f"{x['id']} · {x['title']} · {x['minutes']} phút. {m['content']} {x['teacher']} {x['prompt']}" for x,m in zip(teaching["activities"],teaching["materials"])])
    write("student.md","# Bài tập · "+header+"\n\n"+"\n\n".join(m["content"]+"\n\n"+x["prompt"] for x,m in zip(teaching["activities"],teaching["materials"])))
    product("assessment","Hướng dẫn chấm riêng cho giảng viên",[q["id"]+" · "+q["prompt"]+" "+q["key"]+" "+" ".join(
        c["id"]+" · "+c["met"] for c in q["criteria"]) for q in exam["questions"]])
    save("rubric.json",exam)
    write("slides.html",slides)
    product("slides","Bản chiếu cho người học",[str(i)+" · "+p["title"] for i,p in enumerate(lesson["slides"]["pages"],1)],"slides.html")
    need(set(products)==set(core.RELEASE["skills"]),"Thiếu sản phẩm.")
    data=dict(version=VERSION,mode="simulation",project=project,revision=rev,previous=prev["signature"] if prev else None,
              plan_hash=r["plan_hash"],nodes=nodes,products=products,delta=diff,unlinked=r["article"]["unlinked"],
              mismatch=mismatches,warnings=len(r["warnings"]),can_grade=False,can_publish=False,can_collect=False,can_save_final=False,valid_reviews=0)
    data.update(title=cfg["title"],profile_hash=sa.digest(cfg),bindings=bindings,focus=bindings["A4"][1])
    source_article=io.read_file(a.article)
    need(io.sha(source_article)==r["article"]["sha256"],"Bản thảo thay đổi khi tạo hồ sơ.")
    data["line_hashes"]=[io.sha(x.encode()) for x in source_article.decode("utf-8-sig").splitlines()]
    content={**school.sections(slides),**{q["id"]:q for q in exam["questions"]},
        **{a["id"]:[a,m] for a,m in zip(teaching["activities"],teaching["materials"])},
        **{k:v["lines"] for k,v in products.items()},
        **{"LINE_"+k:dict(text=data["line_hashes"][v["line"]-1] if v["line"]<=len(data["line_hashes"]) else None,expected=[facts[x] for x in v["facts"]],matched=v["matched"],line=v["line"]) for k,v in r["article"]["entries"].items()}}
    save("content.json",content)
    diff["actual"]=school.compare(read_json(Path(a.previous).parent/"content.json"),content) if prev else []
    data.update(gate=academic["stage"],text_changes=academic["text_changes"],issues=len(academic["issues"]))
    write("index.html",page(data,a.annotate))
    data["files"]={f.relative_to(root).as_posix():io.sha(f.read_bytes()) for f in root.rglob("*") if f.is_file()}
    data["changed_files"]=school.compare(prev["files"],data["files"]) if prev else []
    data["signature"]=sa.digest(data)
    save("dossier.json",data)
    return dict(project=project,mode="simulation",academic_stage=academic["stage"],revision=rev,skills=len(products),impact=diff["impact"],
        mismatch=mismatches,can_publish=False,report=str(root/"index.html"))

def configure(p):
    p.add_argument("--json",dest="data_json",type=Path)
    p.add_argument("--plan",type=Path)
    p.add_argument("--xlsx",type=Path)
    p.add_argument("--csv",action="append",default=[])
    for name in ("article","checks","out","previous","roles","catalog"):
        p.add_argument("--"+name,type=Path,required=name in ("article","checks","out"))
    p.add_argument("--annotate",action="store_true")

def trace(path,key,impact):
    data=load(path)
    nodes=data["nodes"]
    levels=registry.reach(nodes,[key],impact)
    return dict(project=data["project"],revision=data["revision"],steps=levels,
        details={k:nodes[k] for k in registry.flat(levels)},can_publish=False)

def page(data,annotated):
    def e(x):return escape(str(x))
    p=data["products"]
    change=data["delta"]
    changed=change["impact"]
    header=e(data["project"])+" · Bản "+str(data["revision"])
    top="""<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Hồ sơ đề tài · Yen Academic Suite</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f4f4ef;color:#193e43;font:16px/1.6 'Segoe UI',sans-serif}main,header>div{max-width:1080px;padding:22px;margin:auto}header{background:#113f42;border-bottom:5px solid #dbad69;color:white}header small{color:#ffdb99}h1,h2{font:600 31px/1.3 Georgia,serif;margin:10px 0}h2{font-size:25px}section,details{background:white;border:1px solid #dbe2dc;margin:14px 0;padding:18px;border-radius:12px;overflow-wrap:anywhere}summary{cursor:pointer;font-weight:600}p{margin:9px 0}b,a{color:#01665c}a{font-weight:600;text-underline-offset:3px}summary b{display:inline-block;min-width:165px}small{letter-spacing:.07em;font-weight:600}.warn{background:#fff3dc;border-left:4px solid #ba7723;padding:14px}select{max-width:100%;font:inherit;padding:6px}li{margin-bottom:6px}
@media(max-width:600px){main{padding:10px}summary b{display:block}section,details{padding:12px}h1{font-size:26px}}
</style><header><div><small>YEN ACADEMIC SUITE · MÔ PHỎNG · NỘI BỘ</small>"""
    out=[top,"<h1>"+e(data["title"])+"</h1><p>"+header+" · 12 skill · 3 nhóm công việc</p></div></header><main>",
        '<section><h2>Những điểm cần xử lý</h2><p class="warn">'+str(data["warnings"])+' cảnh báo. '+str(len(data["mismatch"]))+' dòng chưa khớp trong các số đã liên kết. Chưa phản biện độc lập. Bản mô phỏng chưa được duyệt để sử dụng thực địa.</p>',
        '<p><a href="survey/index.html">Bảng phân tích</a> · <a href="alignment.json">Ma trận hoạt động</a> · <a href="pilot.json">Hồ sơ thử phiếu</a> · <a href="dossier.json">Dữ liệu truy vết</a></p>']
    out.append('<p><b>Rà học thuật · '+e(data['gate'])+' · '+str(data["issues"])+' điểm cần đọc.</b> <a href="academic.md">Nhận định và mẫu số</a> · <a href="academic.json">Dòng thay đổi và nguồn</a></p>')
    if annotated:out.append('<a href="survey/article.html">Bản thảo và đối chiếu từng dòng</a>')
    out.append('</section><section><h2>So với bản trước</h2>')
    if not data["previous"]:out.append("<p>Bản đầu tiên của hồ sơ.</p>")
    else:
        out.append("<p><b>Nội dung thay đổi</b> · "+e(" · ".join(change["actual"]) or "Không có")+"</p>")
        out.append("<p>Cần rà · "+e(" · ".join(changed) or "Không có thay đổi")+"</p><ul>")
        for k,v in change["changes"].items():
            if "." in k:out.append("<li><b>"+e(k)+"</b> · "+e(v["before"])+" → "+e(v["after"])+"</li>")
        out.append("</ul><p>Bản mới được tính lại riêng. Các dòng có số chưa gắn mã cần đọc lại dù bảng tổng giữ nguyên.</p>")
    out.append('</section><section><h2>Truy ngược và xem ảnh hưởng</h2><select id="which" aria-label="Chọn mục truy vết">')
    keys=sorted(data["nodes"],key=lambda k:(k!=data["focus"],k))
    for k in keys:out.append('<option>'+e(k)+'</option>')
    out.append('</select><div id="links"></div></section><h2>12 sản phẩm theo vai trò</h2>')
    for i,(name,item) in enumerate(p.items()):
        if i in (0,1,5,8):out.append("<small>"+{0:"ĐIỀU PHỐI",1:"NGHIÊN CỨU",5:"BẢN THẢO VÀ KIỂM TRA",8:"GIẢNG DẠY"}[i]+"</small>")
        out.append('<details id="'+name+'"><summary><b>$'+name+'</b> '+e(item["title"])+'</summary>')
        out.extend("<p>"+e(x)+"</p>" for x in item["lines"])
        out.append('<a href="'+e(item["file"])+'">Mở sản phẩm</a></details>')
    out.append('<section><h2>Học liệu tách riêng</h2><a href="student.md">Phiếu học tập</a> · <a href="slides.html">Chiếu trên lớp</a><p>Chỉ dùng thử. Giữ hướng dẫn chấm và hồ sơ nội bộ riêng cho giảng viên.</p></section></main>')
    out.append('<script>const graph='+json.dumps(data["nodes"],ensure_ascii=False).replace("<","\\u003c")+""";
const sel=document.getElementById("which"),box=document.getElementById("links");
function walk(key,down){const seen=new Set([key]);let todo=[key],lines=[];while(todo.length){
let next=down?Object.keys(graph).filter(n=>graph[n].parents.some(x=>todo.includes(x))):todo.flatMap(n=>graph[n].parents);
todo=[...new Set(next)].filter(x=>!seen.has(x));todo.forEach(x=>seen.add(x));if(todo.length)lines.push(todo.join(", "))}return lines.join(" → ")||"Không có"}
sel.onchange=()=>{let k=sel.value;box.replaceChildren();for(let text of [graph[k].skill+" · "+JSON.stringify(graph[k].value),"Căn cứ · "+walk(k,false),"Cần rà nếu thay đổi · "+walk(k,true)]){
let p=document.createElement("p");p.textContent=text;box.appendChild(p)}};sel.onchange()
</script></html>""")
    return "".join(out)

def audit_options(p):
    p.add_argument("file",type=Path)
    for k in ("rubric","slides","student","article"):p.add_argument("--"+k,type=Path)

def audit(a):
    m=load(a.file)
    root=a.file.parent
    ref={}
    candidate={}
    for name,file in (("rubric","rubric.json"),("slides","slides.html"),("student","student.md")):
        path=getattr(a,name)
        if not path:continue
        def read(f):
            return read_json(f) if name=="rubric" else io.read_file(f).decode("utf-8-sig").replace("\r\n","\n")
        ref[name]=read(root/file)
        candidate[name]=read(path)
    need(candidate or a.article,"Chọn tệp ngoài hồ sơ để đối chiếu.")
    errors=school.inspect(ref,candidate)
    if a.article:
        raw=io.read_file(a.article)
        if io.sha(raw)!=m["nodes"]["DRAFT"]["value"]:
            before=m.get("line_hashes",[])
            after=[io.sha(x.encode()) for x in raw.decode("utf-8-sig").splitlines()]
            errors.extend(["L"+str(i+1) for i in range(max(len(before),len(after))) if before[i:i+1]!=after[i:i+1]] or ["DRAFT"])
    return dict(project=m["project"],academic=m.get("gate","unchecked"),checked=list(candidate)+(["article"] if a.article else []),
        changed=errors,mismatch=m["mismatch"],manual=m["unlinked"],can_publish=False,
        stage="revise" if errors or m["mismatch"] or m.get("gate")=="revise" else "manual_review")
