"""Render study-specific numeric bindings and compare the actual teaching files."""
import classroom as z
import re,json,copy
from html import escape
from yencore import require as need

TOKEN=re.compile(r"\{\{([^{}]+)\}\}")

def render(template,facts):
    text=TOKEN.sub(lambda m:facts[m[1]],template)
    need("{{" not in text and "}}" not in text,"Còn mã học liệu chưa thay.")
    return text

def prepare(cfg,r):
    facts=dict(r["facts"])
    for name,terms in cfg.get("balance",{}).items():
        for g in r["results"]:
            nums=[int(facts[g+"."+t]) for t in terms]
            n=nums[0]-sum(nums[1:])
            need(n>=0,"Sai cân đối nhóm phiếu.")
            facts[g+"."+name]=str(n)
    if "GV.GH21.n" in facts:
        from survey_analysis import percent
        for key,den in (("all_pct","n"),("given_pct","row_Đ")):
            facts["GV.GH21."+key]=percent(int(facts["GV.GH21.cell_Đ_Đ"]),int(facts["GV.GH21."+den]))
    return facts

def build(project,brief,cfg,facts):
    spec=copy.deepcopy(cfg["classroom"])
    course,lesson,exam=[spec[k] for k in ("course","teaching","exam")]
    deck=z.slides.sample()["spec"]
    for item in (course,lesson,exam,deck):item.update(project=project,brief=brief)
    bindings={}
    for a,m in zip(lesson["activities"],lesson["materials"]):
        bindings[a["id"]]=TOKEN.findall(m["content"])
        m["content"]=render(m["content"],facts)
        m["locator"]=project+" · "+m["locator"]
    for q in exam["questions"]:
        keys=TOKEN.findall(q["key"])
        need(keys and not re.search(r"\d+\s*/\s*\d+|\d+(?:,\d+)?%",TOKEN.sub("",q["key"])),"Đáp án có số liệu chưa liên kết.")
        bindings[q["id"]]=keys
        q["key"]=render(q["key"],facts)
        if any(int(facts[k])==0 for k in q.pop("denominators",[])):
            q["key"]="Không chia khi mẫu số bằng 0. Kiểm tra từng nhóm riêng."
        q["key"]=q["key"].replace(" = —"," (mẫu số chỉ có một, không báo %)").replace("(—)","(chỉ nêu phân số)")
        if q["id"]=="Q3" and any(facts[k]=="0" for k in keys if k.endswith((".row_Đ",".n"))):
            q["key"]="Chưa có phiếu đủ thông tin để diễn giải. Cần xem lại điều kiện và số câu bỏ trống."
    lesson["parent"]=z.curriculum.evaluate(course)["fingerprint"]
    t=z.teaching.evaluate(dict(upstream=course,spec=lesson))
    exam["parent"]=t["fingerprint"]
    deck.update(parent=t["fingerprint"],audience=course["audience"],public_hash=z.slides.c.digest(z.teaching.public_packet(t)))
    result=z.assemble(course,lesson,exam,deck)
    need(result["stage"]=="preview_only","Chưa đủ liên kết chuẩn, hoạt động và đánh giá.")
    slides=z.slides.render(result["slides"])
    pages=sections(slides)
    for i,m in enumerate(lesson["materials"],1):
        need(escape(m["content"]) in pages["SLIDE"+str(i)],"Sai nội dung trang chiếu.")
    for q in exam["questions"]:
        need(q["key"] not in slides,"Lộ đáp án trên trang chiếu.")
        a=next(x for x in lesson["activities"] if x["id"]==q["activity"])
        need(q["prompt"]==a["prompt"] and q["material"]==a["material"],"Lệch yêu cầu giữa bài tập và câu chấm.")
    return result,course,lesson,exam,slides,bindings

def sections(html):
    return {
        "SLIDE"+str(n):s for n,s in enumerate(re.findall(r'<section id="s\d+"[^>]*>.*?</section>',html,re.S),1)}

def compare(old,new):
    return sorted(k for k in set(old)|set(new) if old.get(k)!=new.get(k))

def inspect(master,submitted):
    """Compare with the pinned local files, including unbound edits and omissions."""
    errors=[]
    for name,x in submitted.items():
        y=master[name]
        if x==y:continue
        if name=="rubric":
            def items(v):
                qs=v["questions"]
                need(len(qs)==len({q["id"] for q in qs}),"Trùng mã câu hỏi.")
                return {q["id"]:q for q in qs}
            errors.extend(compare(items(y),items(x)))
            if {k:v for k,v in y.items() if k!="questions"}!={k:v for k,v in x.items() if k!="questions"}:errors.append("EXAM_VERSION")
            if [q["id"] for q in y["questions"]]!=[q["id"] for q in x["questions"]]:errors.append("ORDER")
        elif name=="slides":
            errors.extend(compare(sections(y),sections(x)) or ["SLIDE_LAYOUT"])
        else:errors.append(name.upper())
    return errors
