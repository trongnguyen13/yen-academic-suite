"""Yen Academic Suite / Hồ sơ đề tài và mô phỏng ngoại tuyến."""
import argparse
import json
from pathlib import Path
import sys
import tempfile

import yencore as core

SCOPES = core.SCOPES
SCOPE = SCOPES["summary"]
LIMIT = core.LIMIT


def demo():
    with tempfile.TemporaryDirectory(prefix="yas-demo-") as tmp:
        root = Path(tmp)
        project = "DEMO01"
        route = core.plan("verify")
        trace = [core.start(root, project)]
        def step(name, **opts):
            trace.append(core.act(root, project, trace[-1]["revision"], name, **opts))
        step("propose", scope=SCOPE, limitations=LIMIT)
        pending = trace[-1]
        step("confirm", actor="simulated_author", brief=pending["brief"]["brief"],
             challenge=pending["simulation_challenge"])
        direct = core.status(core.load(root, project)[0], "direct")
        via = core.status(core.load(root, project)[0], "assistant")
        step("draft", code="D01")
        step("verify")
        # Static fixtures test transitions only. No independent readers here.
        for i, note in enumerate(("Câu nhắc hai lần từ giáo viên để chỉ hai nhóm.", "Phạm vi tự báo cáo của nhóm 20 người.", "Đối chiếu tỷ lệ 8/20 với bảng E01.", "Mục tiêu mô tả đúng nhóm trả lời."),1):
            step("dispatch")
            p = core.handoff(core.load(root, project)[0])["request"]
            reply = json.loads(core.read_regular(core.SAMPLES / "result.json"))
            reply.update(task=p["task"], brief=p["brief"],role=p["role"],session_id=f"MOCK{i}",
                         checked=note,limits="Phiếu tĩnh chỉ để thử trình tự.")
            step("receive", result=reply)
        return {"mode":core.MODE, "core":core.VERSION, "check_route":route, "check_result":core.check_example(),
                "states":[s["stage"] for s in trace],
                "same_confirmation":direct["brief"] == via["brief"] and not direct["ask_again"] and not via["ask_again"],
                "review":"Bốn phiếu tĩnh mô phỏng. Không tạo người đọc độc lập.",
                "valid_reviews":trace[-1]["valid_reviews"], "can_publish":trace[-1]["can_publish"], "profile_written":False}


def entry(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, help="Thư mục hồ sơ cục bộ. Lệnh ngoài project chỉ dùng dữ liệu giả.")
    parser.add_argument("--project", help="Mã đề tài, ví dụ DEMO01.")
    parser.add_argument("--rev", type=int, help="Số revision hiện hành khi thay đổi trạng thái.")
    cmds = parser.add_subparsers(dest="action", required=True)
    cmds.add_parser("demo", help="Chạy ví dụ rồi tự dọn vùng tạm.")
    cmds.add_parser("explore",help="Thử chuyển bảng đọc giả lập cho Yen Research.")
    cmds.add_parser("survey",help="Thử thiết kế và phân tích khảo sát giả lập.")
    cmds.add_parser("sources",help="Kiểm nguồn và quyền trên ảnh chụp giả lập.")
    cmds.add_parser("classroom",help="Thử một chuyên đề từ chuẩn đến học liệu, chỉ dùng dữ liệu mẫu.")
    route = cmds.add_parser("route", help="Chọn luồng, không lưu.")
    route.add_argument("--writing",choices=(core.WRITER,*core.RELEASE["legacy_writing"]),default=core.WRITER)
    route.add_argument("intent", choices=core.INTENTS)
    ratio = cmds.add_parser("ratio", help="Tính tỷ lệ mô tả, không lưu.")
    ratio.add_argument("count",type=int)
    ratio.add_argument("total",type=int)
    cancel=cmds.add_parser("discard",help="Loại lượt đọc hỏng, giữ nguyên các lượt đã đạt.")
    cancel.add_argument("task")
    cancel.add_argument("session_id")
    cancel.add_argument("reason",choices=core.DISCARD)
    new = cmds.add_parser("new")
    status = cmds.add_parser("status")
    for c in (route,new,status):
        c.add_argument("--entry",default="assistant",choices=core.ENTRIES)
    cmds.add_parser("propose").add_argument("scope",choices=SCOPES)
    confirm = cmds.add_parser("confirm")
    confirm.add_argument("actor",choices=["simulated_author","maintainer","unknown"])
    confirm.add_argument("brief")
    confirm.add_argument("challenge")
    cmds.add_parser("draft").add_argument("code",choices=["D01","D02"])
    for name in ("verify","dispatch","packet","receive"):
        cmds.add_parser(name)
    import survey_analysis,pilot,dossier
    dossier.audit_options(cmds.add_parser("audit-materials"))
    dossier.configure(cmds.add_parser("dossier",help="Hồ sơ mô phỏng liên kết 12 skill."))
    links=cmds.add_parser("dependencies",help="Xem căn cứ hoặc tác động trên hồ sơ đã lưu.")
    links.add_argument("file",type=Path)
    links.add_argument("key")
    links.add_argument("--impact",action="store_true")
    pilot.configure(cmds.add_parser("pilot",help="Lập và rà hồ sơ thử phiếu theo vai trò."))
    survey_analysis.configure(cmds.add_parser("pipeline",help="Từ CSV, XLSX tới bảng và đối chiếu bản thảo."))
    register=cmds.add_parser("project",help="Quản lý đề tài, truy nguồn và xem ảnh hưởng.")
    import project as registry
    register.add_argument("operation",choices=registry.READS+registry.WRITES)
    register.add_argument("item",nargs="?")
    cmds.add_parser("assist",help="Gợi ý bước tiếp theo từ yêu cầu tiếng Việt.")
    cmds.add_parser("resume",help="Tìm hồ sơ đã cho phép theo tên và xem tiến độ.")
    a=parser.parse_args(argv)
    if a.action in ('assist','resume'):
        import everyday
        raw=sys.stdin.buffer.read(65537)
        core.require(len(raw)<=65536,'Hãy rút gọn yêu cầu.')
        q=json.loads(raw.decode('utf-8-sig'))
        core.require(isinstance(q,dict),'Cần một yêu cầu.')
        return everyday.assist(q) if a.action=='assist' else everyday.resume(a.root,q)
    if a.action=="audit-materials":return dossier.audit(a)
    if a.action=="dossier":return dossier.make(a)
    if a.action=="dependencies":return dossier.trace(a.file,a.key,a.impact)
    if a.action=="pilot":return pilot.run(a)
    if a.action=="pipeline":
        return survey_analysis.execute(a)
    if a.action=="project":
        return registry.cli(a)
    if a.action=="demo":
        return demo()
    if a.action=="sources":
        import research,source_state
        return research.reuse(dict(analysis=research.sample(),sources=source_state.sample()))
    if a.action=="classroom":
        import classroom
        return dict(route=core.plan("classroom"),**classroom.demo())
    if a.action=="survey":
        import research
        import yenstats
        packet=yenstats.sample()
        decision=core.current_research(packet["design"])
        return dict(route=core.plan("survey"),mode="simulation",source_check=decision,checked_scope="research_design_and_table",methodology=packet["review"],
                    statistics=yenstats.analyze(packet),can_publish=False,can_collect=False)
    if a.action=="explore":
        import research
        packet=research.sample()
        return dict(route=core.plan("explore"),literature=packet["report"],research=research.analyze(packet),
                    can_publish=False)
    if a.action=="route":
        return core.plan(a.intent, a.entry, a.writing)
    if a.action=="ratio":
        return core.ratio(a.count,a.total)
    core.require(a.root is not None and a.project, "Cần --root và --project trước tên lệnh.")
    if a.action=="new":
        return core.start(a.root,a.project,a.entry)
    if a.action in ("packet","status"):
        s,_=core.load(a.root,a.project)
        return core.handoff(s) if a.action=="packet" else core.status(s,a.entry)
    core.require(a.rev is not None,"Cần --rev hiện hành trước tên lệnh.")
    opts={}
    if a.action=="propose":
        opts.update(scope=SCOPES[a.scope],limitations=LIMIT)
    elif a.action=="confirm":
        opts.update(actor=a.actor,brief=a.brief,challenge=a.challenge)
    elif a.action=="draft":
        opts.update(code=a.code)
    elif a.action=="discard":
        opts.update(task=a.task,session_id=a.session_id,reason=a.reason)
    elif a.action=="receive":
        raw=sys.stdin.buffer.read(65537)
        core.require(len(raw)<=65536,"Phiếu mẫu quá lớn.")
        opts.update(result=json.loads(raw.decode("utf-8-sig")))
    response=core.act(a.root,a.project,a.rev,a.action,**opts)
    if a.action=="verify":
        response["calculation"]=core.check_example(response["draft"],a.project)
    return response


if __name__=="__main__":
    if hasattr(sys.stdout,"reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        print(json.dumps(entry(),ensure_ascii=False,indent=2))
    except (OSError,ValueError,TypeError,KeyError,AttributeError) as exc:
        print(json.dumps({"error":str(exc),"can_publish":False},ensure_ascii=False))
        sys.exit(2)
