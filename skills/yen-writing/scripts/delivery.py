"""Check the approval record for one frozen draft. Never send or publish."""
import json
from pathlib import Path
import re
import sys

BASE=Path(__file__).resolve().parents[1]
if BASE.name=="core":
    sys.path.insert(0,str(BASE.parent/"skills/yen-reviewer/scripts"))
import review
import evidence_gate


def require(ok,message):
    if not ok:
        raise ValueError(message)


def fields(obj,names):
    require(isinstance(obj,dict) and set(obj)==set(names.split()),"Sai hồ sơ, cần "+names)


def current_handoff(root,project):
    # The root is supplied by the operator, never taken from the document being checked.
    import subprocess
    require(root and Path(root).is_absolute(),"Cần --research-root để đối chiếu hồ sơ hiện hành.")
    cli=BASE/"scripts/yen.py" if BASE.name=="core" else BASE.parent/"yen-assistant/scripts/yen.py"
    require(cli.is_file(),"Cần Yen Assistant cùng bộ để kiểm tra hồ sơ đề tài.")
    result=subprocess.run([sys.executable,"-B","-X","utf8",str(cli),"--root",str(root),
                           "--project",project,"project","handoff"],capture_output=True)
    require(result.returncode==0,"Hồ sơ đã đổi hoặc chưa đủ điều kiện bàn giao.")
    return json.loads(result.stdout)

def assess(packet,folder,parent,fingerprint,report_record=None,research_root=None):
    from jsonschema import Draft202012Validator
    def valid(name,obj):
        schema=json.loads((BASE/"schemas"/(name+".schema.json")).read_bytes())
        require(Draft202012Validator(schema).is_valid(obj),"Sai cấu trúc "+name)
    fields(packet,"version folder parent sha256 brief verification reviews permission")
    contract=json.loads((BASE/"release.json").read_bytes())["contracts"]["delivery"]
    require(packet["version"]==contract and packet["folder"]==folder and packet["parent"]==parent
            and packet["sha256"]==fingerprint,"Sai phiên bản, thư mục hoặc nội dung bản nháp.")
    brief=packet["brief"]
    valid("brief",brief)
    require(brief["status"]=="confirmed" and brief["approval"]["brief"]==brief["brief"]
            and brief["scope"].strip() and brief["limitations"].strip(),"Chưa xác nhận đúng yêu cầu.")
    mode=brief["mode"]
    verification=packet["verification"]
    structured="basis" in verification
    fields(verification," ".join(evidence_gate.FIELDS)+" report" if structured else
           "mode project brief draft sha256 report evidence exceptions manual_review")
    require(structured or brief["mode"]=="simulation","Cần kiểm chứng từng nhận định cho bản thực địa.")
    require(verification["sha256"]==fingerprint and verification["exceptions"]==[]
            and verification["manual_review"]==[] and isinstance(verification["report"],str)
            and verification["report"].strip(),"Chưa xử lý hết ngoại lệ hoặc thiếu báo cáo kiểm chứng.")
    binding={k:brief[k] for k in ("mode","project","brief")}
    binding.update(draft=verification["draft"],sha256=fingerprint)
    require(all(verification[k]==v for k,v in binding.items()),"Sai bản kiểm chứng.")
    # Legacy synthetic receipts remain inspectable, never eligible for saving.
    legacy=not structured and mode=="simulation" and verification["report"]=="SIM-E01" and report_record is None
    if not legacy:
        require(re.fullmatch("kiem/v[0-9]{4,}",verification["report"]) and report_record is not None,
                "Thiếu báo cáo kiểm chứng có mã phiên bản.")
        meta,report=report_record
        require(meta["id"]==verification["report"] and meta["from"]==parent,
                "Báo cáo không gắn với bản nháp này.")
        expected={k:v for k,v in verification.items() if k!="report"}
        if structured:
            evidence_gate.validate(report,expected)
            if report["output"] is not None:
                now=current_handoff(research_root,brief["project"])
                require(now==dict(report=report,verification=expected,reviews=packet["reviews"]),
                        "Báo cáo hoặc phiếu đọc khác hồ sơ hiện hành.")
        else:
            fields(report,"mode project brief draft sha256 evidence exceptions manual_review findings")
            require(all(report[k]==v for k,v in expected.items()) and isinstance(report["findings"],list)
                    and report["findings"] and all(isinstance(v,str) and v.strip() for v in report["findings"]),
                    "Báo cáo mô phỏng cũ khác hồ sơ.")
    permission=packet["permission"]
    fields(permission,"mode project brief draft sha256 by decision action")
    require(all(permission[k]==v for k,v in binding.items()) and permission["by"]=="academic_user"
            and permission["action"]==("check_only" if mode=="simulation" else "save_final")
            and isinstance(permission["decision"],str) and re.fullmatch("[A-Z][A-Z0-9_-]{1,39}",permission["decision"])
            and permission["decision"]!=brief["approval"]["decision"],"Thiếu quyền riêng cho bản này.")
    reviews=packet["reviews"]
    require(isinstance(reviews,list) and len(reviews)==len(review.ROLES),"Cần đủ bốn phiếu hiệu lực.")
    passed=[]
    for role,item in zip(review.ROLES,reviews):
        fields(item,"request receipt sha256")
        req,rec=item["request"],item["receipt"]
        valid("review",req)
        valid("result",rec)
        require(review.screen_request(req)["allow"] and req["scope"]==brief["scope"]
                and req["restrictions"]==brief["limitations"],"Phạm vi đọc khác bản xác nhận hoặc lộ ý kiến trước.")
        require(item["sha256"]==fingerprint and req["role"]==role and req["evidence"]==verification["evidence"]
                and all(req[k]==binding[k] for k in ("mode","project","brief","draft"))
                and all(req[k]==rec[k] for k in (*review.KEYS,"task","role")),"Sai liên kết phiếu với bản nháp.")
        require(rec["verdict"]=="pass" and rec["issues"]==[] and rec["limits"].strip()
                and rec["target"]==("draft_only" if mode=="simulation" else "final")
                and all(rec["session_id"]!=old["session_id"] and rec["task"]!=old["task"] for old in passed),
                "Phiếu chưa đạt, khác đích hoặc trùng phiên.")
        review.check_detail(rec,passed)
        passed.append(rec)
    return dict(**binding,parent=parent,**({"basis":verification["basis"]} if structured else {}),valid_reviews=len(passed),report_bound=not legacy,can_save_final=mode=="live" and not legacy,
                can_publish=False)
