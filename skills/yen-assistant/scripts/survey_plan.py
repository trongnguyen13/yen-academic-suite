"""Validate an explicit survey design. Planning does not authorize collection or writing."""
import argparse
import json
import re
import sys
from pathlib import Path

PRODUCTS={
    "article":["question","methods","results","discussion","limitations","conclusion","references"],
    "conference":["context","question","methods","results","implications","limitations","references"],
    "thesis":["question","theory","methods","results","discussion","measures","limitations","conclusion","appendices","references"]
}
def need(ok,msg):
    if not ok:raise ValueError(msg)

def code(v):
    return isinstance(v,str) and re.fullmatch("[A-Z][A-Z0-9_-]{0,31}",v)

def word(v):
    return isinstance(v,str) and bool(v.strip()) and len(v)<=500

def codes(v):
    return isinstance(v,list) and all(word(k) and k.strip()==k for k in v) and len(v)==len(set(v))

def validate(d):
    fields="project mode product instrument question design objective period unit groups id variables pairs skip ignored"
    need(isinstance(d,dict) and set(d)-{"collection"}==set(fields.split()),"Cần đúng các trường "+fields)
    need(d["product"] in PRODUCTS and code(d["project"]) and len(d["project"])>1 and
         d["mode"] in ("simulation","live"),"Sai loại công trình, mã đề tài hoặc chế độ.")
    need(all(word(d[k]) for k in ("question","period","unit","instrument","id","skip","design")),
         "Thiếu câu hỏi, thời gian, đơn vị, mã công cụ hoặc thiết kế.")
    need(d["objective"]=="describe" and d["design"] in ("cross_sectional","descriptive"),
         "Chỉ hỗ trợ mô tả không trọng số. Cần kế hoạch phân tích riêng cho kiểm định, quan hệ, tác động hoặc dữ liệu lặp.")
    need(isinstance(d["groups"],dict) and 1<=len(d["groups"])<=20 and
         all(code(k) and word(v) for k,v in d["groups"].items()),"Cần nhóm và tên trang tính.")
    need(len(set(d["groups"].values()))==len(d["groups"]),"Không dùng cùng trang cho hai nhóm.")
    if "collection" in d:
        from datetime import date
        c=d["collection"]
        need(d["instrument"]=="DN-GDCN 2.0" and isinstance(c,dict) and set(c)=={"semester","year","start","end"}
             and all(word(x) for x in c.values()) and re.fullmatch(r"[0-9]{4}-[0-9]{4}",c["year"])
             and c["semester"] in ("1","2"),"Cần kỳ, năm học, ngày đầu và ngày cuối dự kiến.")
        a,b=map(int,c["year"].split("-"))
        start,end=(date.fromisoformat(c[k]) for k in ("start","end"))
        need(b==a+1 and a<=start.year<=end.year<=b and start<=end and start.isoformat()==c["start"] and end.isoformat()==c["end"],"Sai khoảng ngày của kế hoạch.")
    variables=d["variables"]
    need(isinstance(variables,dict) and 1<=len(variables)<=250 and codes(d["ignored"]),"Cần từ điển biến.")
    names=[d["id"],*variables,*d["ignored"]]
    need(len(set(v.casefold() for v in names))==len(names),"Cột định danh, phân tích và bỏ qua phải riêng.")
    for k,v in variables.items():
        need(code(k) and isinstance(v,dict) and set(v)==set("label domain kind valid positive exclude when".split()),"Sai mô tả biến.")
        need(word(v["label"]) and word(v["domain"]) and v["kind"] in ("ordinal","binary","nominal","filter"),k+" thiếu nội hàm hoặc kiểu đo.")
        for f in ("valid","positive","exclude"):
            need(codes(v[f]),k+" có mã trống hoặc trùng.")
        allcodes=set(v["valid"]+v["exclude"])
        need(v["valid"] and v["positive"] and set(v["positive"])<=set(v["valid"]) and
             not set(v["valid"])&set(v["exclude"]) and d["skip"] not in allcodes,k+" sai tử số, mẫu số hoặc mã loại.")
        need(v["kind"]!="binary" or len(v["valid"])==2,k+" cần đúng hai mã.")
        need(isinstance(v["when"],dict),k+" sai điều kiện lọc.")
        for p,options in v["when"].items():
            need(p in variables and codes(options) and options and set(options)<=set(variables[p]["valid"]+variables[p]["exclude"]),
                 k+" sai biến điều kiện.")
    todo=set(variables)
    while todo:
        ready={k for k in todo if not todo.intersection(variables[k]["when"])}
        need(ready,"Điều kiện chuyển câu có vòng lặp.")
        todo-=ready
    need(isinstance(d["pairs"],dict) and len(d["pairs"])<=20,"Sai bảng chéo.")
    for k,pair in d["pairs"].items():
        need(code(k) and k not in variables and codes(pair) and len(pair)==2 and
             set(pair)<=variables.keys() and all(len(variables[x]["valid"])<=12 for x in pair),
             "Bảng chéo cần hai biến khác nhau trên cùng phiếu.")
    return d

def dn():
    variables={}
    def add(k,label,domain,kind,valid,positive,exclude,when=None):
        variables[k]=dict(label=label,domain=domain,kind=kind,valid=list(valid),positive=list(positive),
                          exclude=list(exclude),when=when or {})
    for k,label in [("A0","Tham gia"),("A1","Đúng đối tượng")]:
        add(k,label,"Điều kiện","filter","1","1","")
    add("A2","Đã có kế hoạch","Phạm vi","nominal","108","1","")
    add("A3","Tiếp cận toàn bộ kế hoạch","Phạm vi","nominal","1238","1","",{"A2":["1"]})
    add("A4","Vai trò hoặc nguồn nhận xét","Phạm vi","filter","1238","1","",{"A2":["1"]})
    add("A5","Xác định được mục tiêu","Phạm vi","nominal","108","1","",{"A2":["1"]})
    add("A6","Đã hoàn thành tất cả hoạt động đến hạn","Phạm vi","nominal","012","2","HK8",{"A5":["1"]})
    labels=["Mức ban đầu","Nhu cầu trợ giúp","Tiêu chí đạt","Mốc rà soát","Giao nhiệm vụ","Hướng dẫn từng bước",
            "Tham gia hoạt động chung","Điều chỉnh yêu cầu","Luyện tập","Dùng học liệu","Gợi ý bắt đầu",
            "Chờ học sinh trả lời","Hỗ trợ trực quan","Phản hồi sau từng bước","Ý kiến gia đình","Hỗ trợ tại nhà",
            "Phối hợp đồng nghiệp","Phối hợp nhân viên hỗ trợ","Thông tin kết quả","Ghi mức trợ giúp",
            "Ghi kết quả","Đối chiếu tiêu chí","Cần thay đổi","Áp dụng thay đổi","Kiểm tra lại"]
    domains=["Mục tiêu","Tổ chức hoạt động","Biện pháp hỗ trợ","Phối hợp","Theo dõi và điều chỉnh"]
    for i,label in enumerate(labels,1):
        k=f"B{i:02}"
        group=domains[sum(i>=j for j in (5,10,15,20))]
        when={"A5":["1"]}
        if i>=23:when[f"B{i-1}"]=["Đ" if i==23 else "1"]
        if 5<=i<=14 or i==20:rule=("ordinal","12345","45","ĐCHK?")
        elif i==18:rule=("nominal","102","1","HK8")
        elif i>=23:rule=("binary","10","1","8" if i==23 else "8H")
        else:rule=("binary","ĐC","Đ","HK?")
        add(k,label,group,*rule,when)
    for i,label in enumerate(["Thông báo phần việc","Hướng dẫn thực hiện","Thời gian trao đổi","Giao nhận học liệu","Góp ý kết quả","Theo dõi sau góp ý"],1):
        add("C"+str(i),label,"Điều kiện nhà trường","binary","ĐC","Đ","HK?")
    for i in range(1,12):
        add(f"D1_{i:02}",f"Lựa chọn {i}","Khó khăn theo vai trò","binary","10","1","")
    return validate(dict(project="DN200",mode="simulation",product="article",instrument="DN-GDCN 2.0",
        question="Việc thực hiện kế hoạch giáo dục cá nhân được ghi nhận thế nào trên phiếu từng nhóm?",
        design="cross_sectional",objective="describe",period="Từ đầu học kỳ đến ngày khảo sát",
        unit="Phiếu, tách riêng từng vai trò",groups={"GV":"GV","QL":"QL"},id="ID",
        variables=variables,pairs={"GH21":["B21","B22"]},skip="X",
        ignored=["HocKy","NamHoc","NgayDau","NgayKS","A7_n","A7_x","D1_khac","D2","A7_x/n"]))

def load(path):
    if not path:return dn()
    need(Path(path).stat().st_size<1000000,"Kế hoạch quá lớn.")
    def strict(items):
        need(len(dict(items))==len(items),"Kế hoạch lặp tên trường.")
        return dict(items)
    d=validate(json.loads(Path(path).read_text("utf-8-sig"),object_pairs_hook=strict))
    if d["instrument"]=="DN-GDCN 2.0":
        ref=dn()
        need(all(d[k]==ref[k] for k in ("groups","variables","pairs","skip","ignored","id")),
             "Đã thay nội hàm, cột hoặc thang đo. Cần mã phiên bản công cụ khác.")
    return d

def recommendation(plan):
    validate(plan)
    return dict(method="Tần số, tỷ lệ theo từng nhóm và bảng chéo trên cùng phiếu.",
                ordinal="Báo phân bố từng mức theo thứ tự. Chỉ gom mức theo quy tắc đã chốt.",
                missing="Tách bỏ qua theo nhánh, bỏ trống và các mã ngoài mẫu số.",
                limits="Không ghép hai nhóm, không suy rộng, kiểm định hay kết luận nhân quả.",
                sections=PRODUCTS[plan["product"]],needs_confirmation=True,can_publish=False)

if __name__=="__main__":
    sys.stdout.reconfigure(encoding="utf8")
    parser=argparse.ArgumentParser()
    parser.add_argument("--plan")
    parser.add_argument("--example",action="store_true")
    a=parser.parse_args()
    try:print(json.dumps(dn() if a.example else recommendation(load(a.plan)),ensure_ascii=False,indent=2))
    except (ValueError,OSError,TypeError,KeyError) as exc:parser.error(str(exc))
