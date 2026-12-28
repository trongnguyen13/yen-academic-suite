"""Prepare and audit a local pilot checklist. No participant data or automatic signoff."""
import json,sys,argparse,re
from pathlib import Path

ITEMS={
"scope":"Lập ma trận câu hỏi nghiên cứu, khái niệm, hành vi, chỉ báo, đơn vị và mẫu số. Ghi chỗ chưa có minh chứng.",
"sample":"Xác định trường, cách chọn người và mục tiêu, phân tầng vai trò, trùng trường hợp, cụm trường, từ chối và căn cứ cỡ mẫu.",
"ethics":"Xác nhận thẩm quyền, tự nguyện, rút lui, bảo mật, quyền đọc, thời hạn xóa và xử lý ô nhỏ trước khi tiếp xúc.",
"content":"Ghi ý kiến độc lập về mức phù hợp và phần còn thiếu. Lưu bất đồng và quyết định theo phiên bản.",
"counts":"Yêu cầu diễn đạt lại lượt A7 và dịp B20. Một buổi có nhiều lần trợ giúp được đếm ra sao? Ghi cách hiểu trước khi giải thích.",
"branch":"Thử một dịp, hai dịp, ngoài nhánh và chưa rõ. Đi qua B22–25, hỏi căn cứ ghi kết quả, tiêu chí và thời hạn kiểm tra lại.",
"support":"Khi A6 chưa đến hạn nhưng B18 đã phối hợp, hai câu có cùng hoạt động? Phân biệt chưa thực hiện với thiếu nhân viên.",
"source":"Hỏi căn cứ nhận xét A4. Phân biệt giáo viên tự báo việc đã làm với quản lý xem hồ sơ, dự giờ hoặc trao đổi.",
"stability":"Chốt trước thời điểm đo lại và điều kiện ổn định. Đối chiếu từng mã danh mục, mức có thứ tự và sai khác số đếm riêng. Nêu cách xử lý thiếu, tiêu chí sửa và bất định.",
"revision":"Tổng hợp hiểu sai, từ chối, bỏ trống, thời lượng và nhánh lỗi theo vai trò. Ghi thay đổi câu, thử lại mục bị sửa, khóa mã và bảng chấm."}

def checklist(project,version):
    if not all(isinstance(x,str) and re.fullmatch(r"[A-Za-z0-9_.-]{2,48}",x) for x in (project,version)):
        raise ValueError("Cần mã đề tài và phiên bản công cụ.")
    return dict(project=project,instrument=version,items=[dict(code=g+"."+k,question=v,status="pending",evidence="")
        for k,v in ITEMS.items() for g in (("GV","QL") if k in ("counts","branch","support","source","stability") else ("ALL",))])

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
