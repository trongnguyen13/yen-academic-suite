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
VERSION="1.0"
def catalog(project):
    passages=[("MOC","Điều kiện trả lời","B21 hỏi việc ghi kết quả. B22 hỏi đối chiếu với tiêu chí. Chỉ so trên cặp trả lời rõ."),
              ("TC","Điều kiện xem lại","B03 ghi nhận việc xác định tiêu chí. Tách nhóm đã ghi và chưa đối chiếu trước khi xem B03.")]
    return dict(mode="simulation",version="0.5",project=project,catalog="LAB90",
        scope=dict(id="S90",question="Phân biệt ghi nhận và đối chiếu kết quả như thế nào?",population="giáo viên tiểu học",
            context="trong tình huống mô phỏng về kế hoạch giáo dục cá nhân",years=[2025,2026],languages=["vi"],
            topics=[dict(id=k,label=obs) for k,obs,_ in passages]),
        queries=[dict(id="Q1",groups=[["phiếu minh họa"]])],
        records=[dict(id="M"+str(i),study="W"+str(i),title="Phiếu minh họa · "+obs,year=2026,language="vi",
            access="full",decision="include",note="Quy tắc giả lập, không phải tài liệu công bố.",
            passages=[dict(topic=k,observation=obs,text=text,locator="Mục 1")]) for i,(k,obs,text) in enumerate(passages,1)])

def reading(cat,project):
    need(cat["project"]==project and cat["mode"]=="simulation","Khác kho hoặc đề tài.")
    log=research.lib.search(cat)
    result=research.analyze(dict(mode="simulation",project=project,scope_id="S90",aim="describe",catalog=cat,report=log))
    need({m["topic"] for m in result["matrix"]}=={"MOC","TC"} and all(m["full"] and not m["version_alerts"] for m in result["matrix"]),
         "Thiếu tài liệu được đọc đầy đủ cho hai chủ đề hoặc có xung đột phiên bản.")
    return log,result

def read_json(path):
    return json.loads(io.read_file(path).decode("utf-8-sig"))

def load(path):
    p=Path(path).absolute()
    m=read_json(p)
    sig=m.pop("signature")
    need(sa.digest(m)==sig and m["version"]==VERSION and m["mode"]=="simulation","Hồ sơ sai phiên bản hoặc thay đổi.")
    need(set(m["products"])==set(core.RELEASE["skills"]),"Thiếu sản phẩm.")
    for f,expected in m["files"].items():
        need(re.fullmatch(r"[a-zA-Z0-9_-]+(?:/[a-zA-Z0-9_-]+)?\.[a-z]+",f)
             and io.sha(io.read_file(p.parent/f))==expected,"Tệp đã thay đổi · "+f)
    m["signature"]=sig
    return m

def dependencies(r,reading_hash):
    nodes={}
    def add(k,owner,parents,val):
        need(k not in nodes and all(p in nodes for p in parents),"Liên kết thiếu hoặc trùng.")
        nodes[k]=dict(skill="yen-"+owner,parents=sorted(set(parents)),value=val)
    add("SCOPE","assistant",[],r["plan_hash"])
    add("CATALOG","literature",["SCOPE"],reading_hash)
    add("QUESTION","research",["CATALOG"],r["plan"]["question"])
    add("DESIGN","methodology",["QUESTION"],r["collection"])
    add("INPUT","statistics",["DESIGN"],r["data_hash"])
    add("WARN","methodology",["INPUT"],sa.digest(r["warnings"]))
    fields=set("GV."+k for k in school.FIELDS.split())
    for spec in r["article"]["entries"].values():fields.update(spec["facts"])
    for f in sorted(fields):
        group,key,metric=(f.split(".")+[""])[:3]
        cols={"GH21":["B21","B22"]+(["B03"] if metric.startswith("B03_") else []),"GH03":["B03","B04"],"GH05":["B05","B10"],
              "A7":["A7_n","A7_x","A6"],"A6":["A6","A4"] if metric.startswith("role_") else ["A6"],
              "B18":["B18","A6"] if metric=="A6_H" else ["B18"],"N":["ID"]}.get(key,[key])
        parents=[]
        for col in cols:
            src="COL."+group+"."+col
            if src not in nodes:add(src,"statistics",["DESIGN"],group+" · "+col)
            parents.append(src)
        add(f,"statistics",parents,r["facts"][f])
    claims=[]
    for name,spec in r["article"]["entries"].items():
        key="LINE_"+name
        add(key,"verifier",spec["facts"],dict(line=spec["line"],matched=spec["matched"]))
        claims.append(key)
    add("DRAFT","writing",claims+["WARN","INPUT"],r["article"]["sha256"])
    add("READ","reviewer",["DRAFT"],"pending")
    add("COURSE","curriculum",["DESIGN"],"45 min")
    for n in range(1,6):
        keys=["GV."+k for k in school.LINKS.get(n,[])]
        add("A"+str(n),"teaching",["COURSE",*keys],n)
        add("SLIDE"+str(n),"slides",["A"+str(n)],n)
        if n in (2,3,5):add("Q"+str({2:1,3:2,5:3}[n]),"assessment",["A"+str(n)],n)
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
    need(plan["mode"]=="simulation" and plan["instrument"]==quality.DN and plan["product"]=="article",
         "Hồ sơ thử chỉ nhận bài báo mô phỏng DN-GDCN 2.0.")
    prev=load(a.previous) if a.previous else None
    if prev:need((prev["project"],prev["plan_hash"])==(project,sa.digest(plan)),"Sai đề tài hoặc thiết kế.")
    cat=read_json(a.catalog) if a.catalog else catalog(project)
    log,res=reading(cat,project)
    files={}
    for pair in a.csv:
        g,sep,path=pair.partition("=")
        need(sep and g not in files,"CSV cần GROUP=PATH, không trùng nhóm.")
        files[g]=Path(path)
    checks=read_json(a.checks)
    r=sa.analyze(plan,a.xlsx,files,a.article,a.checks,Path(a.previous).parent/"survey/report.json" if prev else None,roles=a.roles)
    need(not r["errors"],"Dừng trước bàn giao. Rà phiếu bằng pipeline · "+", ".join(sorted(set(i["reason"] for i in r["errors"]))))
    need(sa.digest(checks)==r["article"]["checks_hash"],"Bảng liên kết đã đổi.")
    nodes=dependencies(r,sa.digest(cat))
    diff=delta(nodes,prev)
    vals={k:r["facts"]["GV."+k] for k in school.FIELDS.split()}
    lesson,course,teaching,exam,slides=school.build(project,"BR90",vals)
    oldrev=prev["revision"] if prev else 0
    rev=oldrev+1
    header=f"{project} · bản {rev} · MÔ PHỎNG"
    root=core.secure_path(Path(a.out).absolute())
    need(not root.exists(),"Cần thư mục phiên bản mới.")
    root.mkdir(parents=True,exist_ok=False)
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
    product("assistant","Nhật ký điều phối",[plan["question"],"Phạm vi · "+header,
        f"{len(r['warnings'])} cảnh báo cần giải thích. {len(mismatches)} dòng chưa khớp. Không phát hành học liệu hoặc bài báo tự động.",
        "Mục phải rà khi thay đổi · "+(", ".join(diff["impact"]) or "Chưa phát hiện thay đổi so với mốc đã chọn hoặc đây là bản đầu.")])
    save("reading.json",log)
    product("literature","Bảng đọc có vị trí",["Toàn bộ tư liệu dưới đây là phiếu quy tắc giả lập, không dùng làm trích dẫn khoa học."]+
        [x["title"]+" · "+p["locator"]+" · "+p["text"] for x in cat["records"] if x["decision"]=="include" and x["id"] in {i for q in log["log"] for i in q["matches"]} for p in x["passages"]])
    save("research.json",res)
    product("research","Câu hỏi và giới hạn",["Trong số phiếu giáo viên xác nhận đã ghi kết quả, có bao nhiêu phiếu cho biết đã đối chiếu với tiêu chí?",
        "Căn cứ minh họa chỉ định hướng cách đọc phiếu. Chưa chứng minh khoảng trống nghiên cứu."]+[m["label"]+" · "+m["limit"] for m in res["matrix"]])
    save("pilot.json",pilot.checklist(project,"DN-GDCN-2.0"))
    product("methodology","Phạm vi và kiểm tra công cụ",[plan["period"],"Đơn vị là phiếu, hai vai trò không ghép cặp.",
        "B21 và B22 cùng rõ mới vào bảng chéo. Đọc B03 trong nhóm B21 đã ghi, B22 chưa đối chiếu.",
        "Còn 15 mục thử công cụ cần minh chứng. Không coi dữ liệu giả lập là đánh giá độ tin cậy."]+
        [str(n)+" cảnh báo · "+quality.NOTES[k] for k,n in Counter(w["reason"] for w in r["warnings"]).items()])
    product("statistics","Bảng phân tích theo nhóm",[
        f"{g} · {v['size']} phiếu, A7 có {v['A7']['responses']} cặp đủ, trung vị {r['facts'][g+'.A7.median_pct']}, tỷ lệ theo lượt {r['facts'][g+'.A7.pooled']}."
        for g,v in r["results"].items()]+[f"GV · Cả hai việc {vals['GH21.cell_Đ_Đ']}/{vals['GH21.n']}. Đã đối chiếu trong nhóm đã ghi có đủ cặp {vals['GH21.cell_Đ_Đ']}/{vals['GH21.row_Đ']}."],"survey/index.html")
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
    write("index.html",page(data,a.annotate))
    data["files"]={f.relative_to(root).as_posix():io.sha(f.read_bytes()) for f in root.rglob("*") if f.is_file()}
    data["signature"]=sa.digest(data)
    save("dossier.json",data)
    return dict(project=project,mode="simulation",revision=rev,skills=len(products),impact=diff["impact"],
        mismatch=mismatches,can_publish=False,report=str(root/"index.html"))

def configure(p):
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
    out=[top,"<h1>Ghi nhận và đối chiếu kết quả thực hiện mục tiêu cá nhân</h1><p>"+header+" · 12 skill · 3 nhóm công việc</p></div></header><main>",
        '<section><h2>Những điểm cần xử lý</h2><p class="warn">'+str(data["warnings"])+' cảnh báo. '+str(len(data["mismatch"]))+' dòng chưa khớp trong các số đã liên kết. Chưa phản biện độc lập. Bản mô phỏng chưa được duyệt để sử dụng thực địa.</p>',
        '<p><a href="survey/index.html">Bảng phân tích</a> · <a href="alignment.json">Ma trận hoạt động</a> · <a href="pilot.json">Hồ sơ thử phiếu</a> · <a href="dossier.json">Dữ liệu truy vết</a></p>']
    if annotated:out.append('<a href="survey/article.html">Bản thảo và đối chiếu từng dòng</a>')
    out.append('</section><section><h2>So với bản trước</h2>')
    if not data["previous"]:out.append("<p>Bản đầu tiên của hồ sơ.</p>")
    else:
        out.append("<p>Cần rà · "+e(" · ".join(changed) or "Không có thay đổi")+"</p><ul>")
        for k,v in change["changes"].items():
            if "." in k:out.append("<li><b>"+e(k)+"</b> · "+e(v["before"])+" → "+e(v["after"])+"</li>")
        out.append("</ul><p>Bản mới được tính lại riêng. Các dòng có số chưa gắn mã cần đọc lại dù bảng tổng giữ nguyên.</p>")
    out.append('</section><section><h2>Truy ngược và xem ảnh hưởng</h2><select id="which" aria-label="Chọn mục truy vết">')
    keys=sorted(data["nodes"],key=lambda k:(k!="GV.GH21.B03_C",k))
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
