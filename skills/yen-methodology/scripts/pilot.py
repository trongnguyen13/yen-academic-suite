"""Prepare and audit a local pilot checklist. No participant data or automatic signoff."""
import json,sys,argparse,re
from pathlib import Path

def profile(version):
    name={"V2":"DN-GDCN 2.0","DN-GDCN-2.0":"DN-GDCN 2.0"}.get(version,version)
    registry=json.loads(Path(__file__).with_name("instruments.json").read_text("utf8"))
    if name not in registry:raise ValueError("Chưa có cấu hình thử phiếu cho công cụ này.")
    return registry[name]

def checklist(project,version):
    if not all(isinstance(x,str) and re.fullmatch(r"[A-Za-z0-9_.-]{2,48}",x) for x in (project,version)):
        raise ValueError("Cần mã đề tài và phiên bản công cụ.")
    return dict(project=project,instrument=version,items=[dict(code=k,question=v,status="pending",evidence="")
        for k,v in profile(version)["pilot"].items()])

def review(sheet,project,version):
    ref=checklist(project,version)
    if not isinstance(sheet,dict) or set(sheet)!=set(ref) or sheet["project"]!=project or sheet["instrument"]!=version or not isinstance(sheet["items"],list):
        raise ValueError("Khác dự án hoặc phiên bản phiếu.")
    expected={i["code"]:i["question"] for i in ref["items"]}
    pending=[]
    for i in sheet["items"]:
        if not isinstance(i,dict) or set(i)!={"code","question","status","evidence"} or i["code"] not in expected or expected.pop(i["code"])!=i["question"]:
            raise ValueError("Mục thử thiếu, trùng hoặc bị sửa.")
        if i["status"] not in ("pending","revise","documented") or not isinstance(i["evidence"],str):
            raise ValueError("Sai trạng thái hoặc mã minh chứng.")
        if i["status"]!="documented" or not re.fullmatch(r"[A-Z][A-Z0-9_-]{1,39}",i["evidence"]):pending.append(i["code"])
    if expected:raise ValueError("Thiếu mục thử.")
    return dict(project=project,instrument=version,pending=pending,stage="resolve" if pending else "manual_evidence_review",
                can_collect=False,validity_established=False,can_publish=False,
                limits="Chỉ kiểm tra hồ sơ. Cần người có thẩm quyền đọc minh chứng gốc, phê duyệt và đánh giá công cụ.")

def configure(p):
    p.add_argument("--study",required=True)
    p.add_argument("--instrument",required=True)
    p.add_argument("--check",type=Path)

def run(a):
    return review(json.loads(a.check.read_text("utf-8-sig")),a.study,a.instrument) if a.check else checklist(a.study,a.instrument)

if __name__=="__main__":
    sys.stdout.reconfigure(encoding="utf8")
    p=argparse.ArgumentParser()
    configure(p)
    try:print(json.dumps(run(p.parse_args()),indent=2,ensure_ascii=False))
    except (ValueError,TypeError,OSError) as err:p.error(str(err))
