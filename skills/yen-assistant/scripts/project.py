"""Persistent research registers. Store approved metadata, never responses or profile contents."""
from pathlib import Path
from datetime import datetime, timezone
from copy import deepcopy
import json
import re
import sys

import yencore as core
import review
import evidence_gate
import recalculate

need = core.require
VERSION = "1.2"
# Tuple of sets: at least one direct parent from each set is required.
PARENTS = {
    "goal": (), "source": (), "question": ({"goal"},),
    "theory": ({"question"}, {"source"}),
    "indicator": ({"theory"},),
    "data": ({"indicator"},), "table": ({"data"},),
    "claim": ({"table", "source"},),
    "conclusion": ({"claim"},), "measure": ({"conclusion"},),
    "output": ({"measure", "conclusion", "claim", "table", "indicator"},),
}
# One or more inputs of each required type. Extra edges only between allowed types.
EXTRA = {"claim":{"table","source"}, "output":{"goal","question","theory","data","source"}}
OWNERS = dict(goal="research", question="research", source="literature", theory="research",
              indicator="methodology", data="statistics", table="statistics", claim="verifier",
              conclusion="writing", measure="writing", output="writing")
ROLES = review.ROLES
def severity(issue,declared=None):
    levels=["minor","major","critical"]
    need(declared is None or declared in levels,"Mức ảnh hưởng không hợp lệ.")
    reason=review.normalize(issue["reason"]+" "+issue["action"])
    if re.search(r"\b(mau so|tu so|sai so lieu|du lieu bia|bia (nguon|so lieu)|nguon gia|dao (nguoc )?ket luan|"
                 r"thay doi ket luan|khong co can cu|lo danh tinh|quyen rieng tu|dao van|dao duc|"
                 r"sai nguon|gan nham nguon|denominator|fabricated)\b",reason):
        return "critical"
    if re.search(r"\b(chinh ta|dau cau|loi go|khoang trang|dinh dang|dau phay)\b",reason):
        return declared or "minor"
    return declared or "major"
LEVELS = ("metadata","abstract","excerpt","full")
EXTRA_FIELDS = {"source":"level permitted", "indicator":"construct scale",
                "data":"column origin", "table":"basis", "output":"skill"}
PRODUCTS = set(core.RELEASE["skills"])
WRITES = ("init","recalculate","retitle","edit","recheck","resolve","receive","bind")
READS = ("list","handoff","basis","status","matrix","trace","impact","history","diff","report")

def fields(d, names):
    need(isinstance(d,dict) and set(d)==set(names.split()), "Cần đúng các trường "+names)

def string(x, limit=500):
    need(isinstance(x,str) and x.strip() and len(x)<=limit and "\0" not in x,"Thiếu nội dung hoặc vượt độ dài.")
    return x

def code(x):
    need(isinstance(x,str) and re.fullmatch("[A-Z][A-Z0-9_-]{1,31}",x), "Mã cần 2–32 ký tự in hoa, số, - hoặc _.")
    return x

def directory(root, project):
    return core.secure_path(Path(root)/("research-"+code(project)))

def fingerprint(folder,name):
    string(name,210)
    bits=name.split("/")
    need(all(re.fullmatch(r"[\w][\w. -]*",v) and v[-1] not in " ." and
             not re.fullmatch(r"(?i:con|aux|prn|nul|com\d|lpt\d)(?:\..*)?",v) for v in bits),
         "Tệp phải nằm trong thư mục assets, không dùng đường dẫn tuyệt đối hoặc chuyển hướng.")
    return core.digest(core.read_regular(folder/"assets"/name,64*1024*1024))

def digest(d):
    return core.digest(core.dump(d).encode())

def node_fields(k):
    need(k in PARENTS, "Loại mục không được hỗ trợ.")
    return "kind label parents locator file "+EXTRA_FIELDS.get(k,"")

def node_check(obj,mode):
    fields(obj,node_fields(obj["kind"]))
    k=obj["kind"]
    for key in ("label","locator",*EXTRA_FIELDS.get(k,"").split()):
        if key!="permitted":
            string(obj[key])
    need(isinstance(obj["file"],str), "Tên tệp không hợp lệ.")
    if k in ("source","data","output"):
        string(obj["file"])
    if k=="source":
        need(obj["level"] in LEVELS and type(obj["permitted"]) is bool,"Thiếu mức đọc hoặc quyền dùng.")
    if k=="data":
        need(obj["origin"]==mode,"Không chuyển dữ liệu mô phỏng sang nghiên cứu thực địa.")
    if k=="output":
        need(obj["skill"] in PRODUCTS, "Sai skill chịu trách nhiệm.")
    parents=obj["parents"]
    need(isinstance(parents,list) and len(parents)==len(set(parents)), "Trùng hoặc thiếu danh sách đầu vào.")
    for p in parents:
        code(p)

def ordered(nodes):
    todo=set(nodes)
    order=[]
    while todo:
        group=sorted(n for n in todo if not todo.intersection(nodes[n]["parents"]))
        need(group, "Liên kết vòng giữa các mục.")
        for n in group:
            obj=nodes[n]
            need(set(obj["parents"])<=nodes.keys(), n+" thiếu đầu vào.")
            kinds={nodes[p]["kind"] for p in obj["parents"]}
            k=obj["kind"]
            rules=PARENTS[k]
            need(all(group & kinds for group in rules) and
                 kinds<=EXTRA.get(k,set()).union(*rules),n+" sai liên kết học thuật.")
        order.extend(group)
        todo.difference_update(group)
    return order

def reach(nodes,starts,reverse=False):
    seen=set(starts)
    need(seen<=nodes.keys(),"Không có mã cần tra.")
    levels=[sorted(seen)]
    while True:
        others=({n for n,v in nodes.items() if set(v["parents"]) & seen}
                if reverse else {x for n in seen for x in nodes[n]["parents"]})
        new=others-seen
        if not new:
            return levels
        seen.update(new)
        levels.append(sorted(new))

def flat(levels):
    return [n for group in levels for n in group]

def spec(nodes,n):
    return digest({p:[nodes[p][key] for key in ("construct","scale")]
                   for p in nodes[n]["parents"]})

def register_data(s,n):
    obj=s["nodes"][n]
    # A column in a particular archived file cannot acquire a different measurement.
    key=digest([obj["sha256"],obj["column"].strip().casefold()])
    value=spec(s["nodes"],n)
    need(s["bindings"].get(key,value)==value,
         "Cột cũ không đo khái niệm mới. Cần số liệu phù hợp và căn cứ thu thập mới.")
    s["bindings"][key]=value
    obj["instrument"]=value

def record(folder,s,n,obj):
    code(n)
    node_check(obj,s["mode"])
    old=s["nodes"].get(n)
    need(not old or obj["kind"]==old["kind"],"Không đổi loại của mã hiện có.")
    if old and old["file"] and old["file"]==obj["file"] and obj.get("permitted",True):
        need(old["sha256"]==fingerprint(folder,obj["file"]),
             "Tệp cũ đã đổi. Khôi phục bản gốc và đăng ký tệp phiên bản mới.")
    if obj["kind"]=="source" and not obj["permitted"]:
        # Withdrawal must be possible without reading the source.
        need(old and old["file"]==obj["file"],"Không nhập nguồn khi chưa có quyền.")
        sha=old["sha256"]
    else:
        sha=fingerprint(folder,obj["file"]) if obj["file"] else ""
    if old and obj["kind"]=="data" and sha==old["sha256"]:
        need(old["instrument"]==spec({**s["nodes"],n:obj},n),
             "Đổi tên cột không thay đổi điều đã đo. Cần tệp dữ liệu phù hợp.")
    s["nodes"][n]=dict(obj,sha256=sha,revision=s["revision"])

def current(folder,s):
    nodes=s["nodes"]
    flags={}
    checked={}
    for n in ordered(nodes):
        obj=nodes[n]
        reasons=[]
        if n in s["pending"]:
            reasons.append("Phụ thuộc thay đổi, cần rà lại.")
        if n in s["recalc_required"]:
            reasons.append("Cần chạy lại phép tính và đối chiếu từng mẫu số.")
        if obj["kind"]=="source":
            if not obj["permitted"]:
                reasons.append("Nguồn đã rút quyền.")
            elif obj["level"]=="metadata":
                reasons.append("Mới có thông tin thư mục.")
            elif obj["level"]=="abstract" and s["mode"]=="live":
                reasons.append("Cần đối chiếu nội dung gốc trước khi gửi duyệt.")
        if obj["file"] and obj.get("permitted",True):
            name=obj["file"]
            if name not in checked:
                try:
                    checked[name]=fingerprint(folder,name)
                except (OSError,ValueError):
                    checked[name]=None
            if checked[name]!=obj["sha256"]:
                reasons.append("Thiếu tệp hoặc tệp khác bản đã ghi.")
        if obj["kind"]=="data" and obj["instrument"]!=spec(nodes,n):
            reasons.append("Khác khái niệm hoặc thang đo, không dùng lại cột cũ.")
        parents=[p for p in obj["parents"] if p in flags]
        if parents:
            reasons.append("Đợi "+", ".join(parents)+".")
        if reasons:
            flags[n]=reasons
    return flags

def read(root,project):
    folder=directory(root,project)
    history=[]
    last=None
    for i,p in enumerate(sorted(folder.glob("[0-9]"*6+".json")),1):
        obj=json.loads(core.read_regular(p))
        h=obj.pop("hash")
        s=obj["data"]
        need(h==digest(obj) and obj["previous"]==last and s["revision"]==i and
             s["project"]==project and s["version"] in ("1.0","1.1",VERSION) and p.name==f"{i:06}.json",
             "Chuỗi phiên bản hồ sơ không toàn vẹn.")
        history.append(s)
        last=h
    need(history,"Chưa khởi tạo hồ sơ.")
    return history,last

def upgrade(s):
    # Old snapshots are immutable. Only migrate in memory until the next write.
    if s["version"]=="1.0":
        s.update(version=VERSION,calculations={},recalc_required=[],output_checks={},passed=[],draft=None)
        for n,v in s["nodes"].items():
            if v["kind"]=="table" and (n in s["pending"] or
                    any(s["nodes"][p]["revision"]>1 for p in v["parents"])):
                s["recalc_required"].append(n)
                invalidate(s,[n])

    s.setdefault("product","thesis")
    s["version"]=VERSION

def scope(s):
    d=s["draft"]
    if not d:return set(s["nodes"])
    return set(flat(reach(s["nodes"],[d["output"]])))|{d["verification"]}

def invalidate(s,changed):
    affected=flat(reach(s["nodes"],changed,True))
    s["pending"]=sorted(set(s["pending"])|set(affected))
    if s["draft"] and scope(s).intersection(affected):
        s["draft"]=None
        s["passed"]=[]
    s["focus"]=sorted({r for n in s["pending"] for r in
        {"source":["evidence"],"indicator":["method","evidence"],"data":["method","evidence"],
         "table":["method","evidence"],"output":["style","overall"]}.get(s["nodes"][n]["kind"],["overall"])})
    return affected

def summary(s,flags):
    issues=[dict(v,id=k) for k,v in s["issues"].items() if not v.get("resolution")]
    draft=s["draft"]
    passed=[r["role"] for r in s["passed"]]
    relevant=scope(s)
    all_flags=flags
    flags={k:v for k,v in flags.items() if k in relevant}
    other_issues=[i for i in issues if i["node"] not in relevant]
    issues=[i for i in issues if i["node"] in relevant]
    blockers=[]
    if flags: blockers.append("Còn mục thiếu căn cứ hoặc phải tính lại.")
    if issues: blockers.append("Còn góp ý chưa xử lý.")
    if not draft: blockers.append("Chưa gắn bản thảo và hồ sơ kiểm chứng hiện hành.")
    if len(passed)!=4 or flags: blockers.append("Chưa đủ bốn vai trò hợp lệ trên cùng bản.")
    if s["mode"]=="simulation":
        stage="simulation"
        blockers.append("Dữ liệu giả lập chỉ dùng cho bản thảo mô phỏng.")
    elif not any(o["kind"]=="data" for o in s["nodes"].values()):
        stage="fieldwork"
    else:
        stage="needs_evidence" if blockers else "ready_for_review"
    return dict(project=s["project"],title=s["title"],revision=s["revision"],mode=s["mode"],stage=stage,product=s["product"],
                changed=s["event"],draft=draft,blocked=all_flags,blocking_current=sorted(flags),open_issues=issues,other_issues=other_issues,
                recalc_required=s["recalc_required"],output_checks=s["output_checks"],focus=s["focus"],
                passed=passed if not flags else [],next_role=(ROLES[len(passed)] if draft and not flags and not issues and len(passed)<4 else None),
                blockers=blockers,can_submit_for_review=stage=="ready_for_review",
                can_save_final=False,can_publish=False,can_collect=False)

def basis(s,key):
    nodes=s["nodes"]
    need(nodes[code(key)]["kind"]=="output","Chọn một sản phẩm.")
    lineage=sorted(flat(reach(nodes,[key])))
    claims={n:{p:nodes[p]["locator"] for p in nodes[n]["parents"]}
            for n in lineage if nodes[n]["kind"]=="claim"}
    return dict(project=s["project"],mode=s["mode"],sha256=nodes[key]["sha256"],output=key,claims=claims,
                evidence=[n for n in lineage if nodes[n]["kind"] in ("source","data")],
                basis=digest([s["title"] if s["product"]=="thesis" else [s["title"],s["product"]],{n:nodes[n] for n in lineage},
                              {n:s["calculations"][n] for n in lineage if n in s["calculations"]}]))

def bind(folder,s,packet):
    fields(packet,"output draft brief scope restrictions evidence verification")
    for k in ("draft","brief","output","verification"):
        code(packet[k])
    string(packet["scope"]);string(packet["restrictions"])
    nodes=s["nodes"]
    obj=nodes[packet["output"]]
    need(obj["kind"]=="output","Cần sản phẩm đầu ra.")
    lineage=set(flat(reach(nodes,[packet["output"]])))
    need(not (lineage|{packet["verification"]}).intersection(current(folder,s)),
         "Bản thảo hoặc căn cứ chưa sẵn sàng.")
    required=set(PARENTS)
    if s["product"] in ("article","conference"):required.remove("measure")
    need(required<={nodes[n]["kind"] for n in lineage},"Thiếu mắt xích học thuật cho "+s["product"]+".")
    evidence=packet["evidence"]
    need(isinstance(evidence,list) and len(evidence)==len(set(evidence)) and set(evidence)<=nodes.keys()
         and {k for k in lineage if nodes[k]["kind"] in ("source","data")}<=set(evidence),
         "Thiếu nguồn hoặc dữ liệu của bản thảo.")
    v=nodes[packet["verification"]]
    need(v["kind"]=="source" and v["level"]=="full" and v["permitted"]
         and packet["verification"] not in lineage,"Cần nguồn báo cáo kiểm chứng riêng.")
    # Store only the fingerprint of the report. Do not give the report to reviewers.
    raw=core.read_regular(folder/"assets"/v["file"])
    need(core.digest(raw)==v["sha256"],"Báo cáo đã thay đổi.")
    report=json.loads(raw)
    expected=basis(s,packet["output"])
    need(packet["verification"] not in evidence and expected["evidence"]==evidence,"Sai danh sách căn cứ.")
    evidence_gate.validate(report,dict(expected,brief=packet["brief"],draft=packet["draft"]))
    for v in (packet["scope"],packet["restrictions"]):
        need(not review.LEAK.search(review.normalize(v)),"Loại gợi ý trong phạm vi hoặc giới hạn.")
    need(packet["draft"] not in s["drafts"] and packet["draft"] not in evidence,"Cần mã bản thảo mới.")
    s["drafts"].append(packet["draft"])
    s["draft"]=dict(packet,sha256=obj["sha256"],basis=expected["basis"])
    s["passed"]=[]

def handoff(folder,s):
    state=summary(s,current(folder,s))
    draft=s["draft"]
    need(draft and len(state["passed"])==len(ROLES) and not state["open_issues"],
         "Bản chưa đủ bốn lượt đọc hiện hành hoặc còn lỗi.")
    expected=basis(s,draft["output"])
    need(expected["basis"]==draft["basis"],"Tập căn cứ đã thay đổi.")
    v=s["nodes"][draft["verification"]]
    raw=core.read_regular(folder/"assets"/v["file"])
    need(core.digest(raw)==v["sha256"],"Tệp báo cáo đã thay đổi.")
    report=json.loads(raw)
    verification=evidence_gate.validate(report,dict(expected,brief=draft["brief"],draft=draft["draft"]))
    return dict(verification=verification,report=report,reviews=[r["packet"] for r in s["passed"]])

def receive(folder,s,packet):
    fields(packet,"request receipt sha256 locations"+(" impacts" if "impacts" in packet else ""))
    req,r=packet["request"],packet["receipt"]
    draft=s["draft"]
    expected=summary(s,current(folder,s))["next_role"]
    need(expected and req["role"]==expected,"Chưa sẵn sàng hoặc sai vai trò.")
    need(core.validator("review").is_valid(req) and core.validator("result").is_valid(r)
         and review.screen_request(req)["allow"],"Gói hoặc phiếu đọc không hợp lệ.")
    need(packet["sha256"]==draft["sha256"] and
         all(req[k]==s[k] for k in ("mode","project")) and
         all(req[k]==draft[k] for k in ("draft","brief","scope","restrictions","evidence")) and
         all(req[k]==r[k] for k in (*review.KEYS,"task","role")) and
         r["target"]==("draft_only" if s["mode"]=="simulation" else "final"),"Sai liên kết bản đọc.")
    need(r["task"] not in s["tasks"] and r["session_id"] not in s["sessions"],"Trùng phiên hoặc nhiệm vụ.")
    need(r["checked"].strip() and r["limits"].strip() and all(
        string(x) for issue in r["issues"] for x in issue.values()),"Thiếu chi tiết phiếu.")
    review.check_detail(r,s["passed"])
    locs=packet["locations"]
    need(isinstance(locs,list) and len(locs)==len(r["issues"]),"Gắn từng lỗi với một mục trong ma trận.")
    need(all(n in scope(s) for n in locs),"Lỗi ngoài phạm vi bản đọc.")
    impacts=packet.get("impacts",[None]*len(locs))
    need(isinstance(impacts,list) and len(impacts)==len(locs),"Thiếu mức ảnh hưởng tương ứng.")
    s["tasks"].append(r["task"]);s["sessions"].append(r["session_id"])
    s["event"].update(receipt=digest(r),task=r["task"],role=r["role"],verdict=r["verdict"])
    if r["verdict"]=="pass":
        entry={k:r[k] for k in ("role","task","session_id","checked","verdict")}
        entry["packet"]={k:packet[k] for k in ("request","receipt","sha256")}
        s["passed"].append(entry)
        return
    if r["verdict"]=="incomplete":
        s["event"]["retry"]=expected
        return
    for detail,n,impact in zip(r["issues"],locs,impacts):
        need(n in s["nodes"],"Không có vị trí cần sửa.")
        key=digest([n,review.normalize(detail["location"]),review.normalize(detail["reason"])])[:16]
        previous=s["issues"].get(key,{})
        level=max([previous.get("severity","minor"),severity(detail,impact)],key=["minor","major","critical"].index)
        s["issues"][key]=dict(detail,node=n,severity=level,tasks=list(dict.fromkeys(previous.get("tasks",[])+[r["task"]])),
                              role=expected,revision=s["revision"],suggestions=previous.get("suggestions",[])+[
                              dict(detail,role=expected,task=r["task"],impact=impact)])
    s["event"]["affected"]=invalidate(s,locs)

def result_signature(r):
    if not r:return None
    return digest([r["rule"],{k:{field:val for field,val in v.items() if field not in ("sha256","revision")}
                               for k,v in r["series"].items()}])

def apply(folder,s,action,d):
    nodes=s["nodes"]
    if action=="retitle":
        fields(d,"title reason")
        need(s["title"]!=string(d["title"]),"Tên chưa thay đổi.")
        s["event"].update(old_title=s["title"],reason=string(d["reason"]),
                          affected=invalidate(s,[n for n,v in nodes.items() if v["kind"]=="goal"]))
        s["title"]=d["title"]
    elif action=="edit":
        fields(d,"id node reason")
        n=code(d["id"])
        old=nodes.get(n)
        need(not old or any(old.get(k)!=v for k,v in d["node"].items()),"Không có thay đổi.")
        record(folder,s,n,d["node"])
        ordered(nodes)
        if nodes[n]["kind"]=="data":
            register_data(s,n)
        affected=invalidate(s,[n])
        s["event"].update(id=n,reason=string(d["reason"]),affected=affected)
        if nodes[n]["kind"] in ("data","indicator","table"):
            tables={x for x in affected if nodes[x]["kind"]=="table"}
            s["recalc_required"]=sorted(tables|set(s["recalc_required"]))
            for t in tables:
                for x in flat(reach(nodes,[t],True)):
                    if nodes[x]["kind"]=="output":
                        s["output_checks"].setdefault(x,{}).setdefault(t,dict(
                            sha256=nodes[x]["sha256"],baseline=result_signature(s["calculations"].get(t))))
    elif action=="recalculate":
        result=recalculate.check(folder,s,d,current(folder,s))
        t=result["table"]
        before=s["calculations"].get(t)
        if t not in s["recalc_required"]:
            need(before is None,"Phép tính đã ghi. Đăng ký thay đổi dữ liệu hoặc quy tắc trước.")
            s["event"]["affected"]=invalidate(s,[t])
        for x in list(s["output_checks"]):
            if s["output_checks"][x].get(t,{}).get("baseline")==result_signature(result):
                s["output_checks"][x].pop(t,None)
                if not s["output_checks"][x]:del s["output_checks"][x]
        s["calculations"][t]=result
        s["recalc_required"]=[k for k in s["recalc_required"] if k!=t]
        s["event"].update(calculation=result,fingerprint=digest(result))
    elif action=="recheck":
        fields(d,"items")
        need(isinstance(d["items"],dict) and d["items"],"Chưa nêu việc đã kiểm.")
        need(d["items"].keys()<=set(s["pending"]),"Chỉ rà lại mục đang chờ.")
        s["pending"]=[n for n in s["pending"] if n not in d["items"]]
        flags=current(folder,s)
        for n,note in d["items"].items():
            string(note)
            need(n not in flags,n+" chưa thể dùng. "+" ".join(flags.get(n,[])))
            need(all(issue.get("resolution") or issue["node"]!=n or
                     nodes[n]["revision"]>issue["revision"] for issue in s["issues"].values()),
                 "Cần ghi sửa đổi trước khi rà lỗi.")
            if n in s["output_checks"]:
                need(all(nodes[n]["sha256"]!=v["sha256"] for v in s["output_checks"][n].values()),
                     "Cần cập nhật tệp sản phẩm khi số liệu đổi hoặc chưa có phép tính gốc.")
                del s["output_checks"][n]
            nodes[n]["revision"]=s["revision"]
        s["event"]["checks"]=d["items"]
    elif action=="resolve":
        fields(d,"issue correction")
        item=s["issues"][d["issue"]]
        need(not item.get("resolution") and item["node"] not in current(folder,s) and
             nodes[item["node"]]["revision"]>item["revision"],"Phải sửa và rà lại mục liên quan.")
        item["resolution"]=string(d["correction"])
        s["event"]["issue"]=d["issue"]
    elif action=="bind":
        bind(folder,s,d)
    elif action=="receive":
        receive(folder,s,d)
    else:
        raise ValueError("Sai thao tác.")

def run(root,project,action,arg=None,rev=None,payload=None):
    need(root is not None,"Thiếu thư mục --root.")
    root=core.secure_path(root)
    if action=="list":
        return [p.name[9:] for p in sorted(root.glob("research-*")) if
                re.fullmatch("research-[A-Z][A-Z0-9_-]{1,31}",p.name)
                and core.secure_path(p).is_dir() and (p/"000001.json").is_file()]
    folder=directory(root,project)
    if action=="init":
        fields(payload,"title mode nodes"+(" product" if "product" in payload else ""))
        product=payload.get("product","thesis")
        need(product in ("article","conference","thesis"),"Chọn article, conference hoặc thesis.")
        need(payload["mode"] in ("simulation","live"),"Sai chế độ.")
        need(not (folder/"000001.json").exists(),"Hồ sơ đã có, hãy tiếp tục bằng status.")
        need(isinstance(payload["nodes"],dict) and payload["nodes"],"Cần ít nhất một mục tiêu.")
        s=dict(version=VERSION,project=project,product=product,title=string(payload["title"]),mode=payload["mode"],
               revision=1,nodes={},bindings={},pending=[],draft=None,drafts=[],tasks=[],sessions=[],
               passed=[],focus=[],issues={},event={},calculations={},recalc_required=[],output_checks={})
        for n,obj in payload["nodes"].items():
            record(folder,s,n,obj)
        need(any(v["kind"]=="goal" for v in s["nodes"].values()),"Thiếu mục tiêu.")
        for n in ordered(s["nodes"]):
            if s["nodes"][n]["kind"]=="data":register_data(s,n)
        folder.mkdir(parents=True,exist_ok=True)
        prev=None
    else:
        history,prev=read(root,project)
        s=deepcopy(history[-1])
        upgrade(s)
        if action in WRITES:
            need(type(rev)==int and rev==s["revision"],"Phiên bản đã thay đổi. Mở status để đọc lại.")
            s["revision"]+=1
            s["event"]={}
            apply(folder,s,action,payload)
        elif action=="handoff":
            return handoff(folder,s)
        elif action=="basis":
            return basis(s,arg)
        elif action=="history":
            return [dict(revision=v["revision"],**v["event"]) for v in history]
        elif action=="diff":
            need(str(arg).isdigit() and 1<=int(arg)<=len(history),"Sai số phiên bản.")
            old=history[int(arg)-1]
            return dict(before=int(arg),after=s["revision"],
                        title_changed=old["title"]!=s["title"],changed=[n for n,v in s["nodes"].items() if v!=old["nodes"].get(n)],
                        affected=sorted({n for a in history[int(arg):] for n in a["event"].get("affected",[])}),
                        pending=s["pending"])
        elif action not in READS:
            raise ValueError("Không nhận diện thao tác.")
    if action in WRITES:
        s["event"].update(action=action,at=datetime.now(timezone.utc).isoformat(timespec="seconds"))
        core.save(folder,s,prev)
    flags=current(folder,s)
    res=summary(s,flags)
    if action in ("matrix","trace","impact","report"):
        nodes=s["nodes"]
        levels=([ordered(nodes)] if action in ("matrix","report")
                else reach(nodes,[code(arg)],action=="impact"))
        res.update(calculations={n:s["calculations"][n] for n in flat(levels) if n in s["calculations"]},levels=levels,items={k:dict(nodes[k],owner=nodes[k].get("skill","yen-"+OWNERS[nodes[k]["kind"]]))
                                      for k in flat(levels)})
        if action=="report":
            from project_report import render
            dest=folder/("report-%06d.html"%s["revision"])
            with dest.open("x",encoding="utf8") as f:
                f.write(render(res))
            return {"report":str(dest),"revision":s["revision"],"can_publish":False}
    return res

def cli(a):
    payload=None
    if a.operation in WRITES:
        raw=sys.stdin.buffer.read(900001)
        need(len(raw)<=900000,"Hồ sơ quá lớn. Chỉ truyền siêu dữ liệu.")
        payload=json.loads(raw.decode("utf-8-sig"))
    return run(a.root,a.project,a.operation,a.item,a.rev,payload)
