"""DN-GDCN 2.0. Local cross-checks, conditional counts and predeclared simulation scenarios."""
from datetime import date
from collections import Counter
from fractions import Fraction
from statistics import median
import re,csv,io
from survey_plan import need
from survey_io import read_file,sha

FREQ=[f"B{i:02}" for i in (*range(5,15),20)]
DN="DN-GDCN 2.0"
def demo(plan):
    return plan["mode"]=="simulation" and plan["project"]=="DN200" and plan["instrument"]==DN

def context(plan,roles,report):
    if plan["instrument"]!=DN:
        need(not roles,"Bảng vai trò chỉ dùng cho DN-GDCN 2.0.")
        return None
    default=dict(semester="1",year="2026-2027",start="2026-09-07",end="2026-12-15")
    c=plan.get("collection",default if demo(plan) else None)
    need(c and (not demo(plan) or c==default),"Khai báo collection theo dự án. DN200 dành cho kịch bản gốc.")
    report["collection"]=c
    report["role_check"]="synthetic_prefix" if demo(plan) else "roster"
    if not roles:
        need(demo(plan),"Cần --roles CSV gồm ID,Group từ bảng kê mã phiếu độc lập.")
        return None
    blob=read_file(roles)
    report["files"]["roles"]=sha(blob)
    report["role_check"]="roster"
    reader=csv.reader(io.StringIO(blob.decode("utf-8-sig")),strict=True)
    need(next(reader,None)==["ID","Group"],"Bảng kê cần đúng ID,Group.")
    roster={}
    for row in reader:
        need(len(row)==2 and row[1] in plan["groups"] and re.fullmatch(r"[a-zA-Z0-9_-]{1,60}",row[0])
             and row[0].casefold() not in roster,"Sai mã, nhóm hoặc trùng phiếu trong bảng kê.")
        roster[row[0].casefold()]=row[1]
    need(bool(roster),"Bảng kê trống.")
    return roster

def check(plan,r,g,c,roster,warn):
    if demo(plan) and not r["ID"].startswith("MP-"+g+"-"):
        warn("ID","role_mismatch")
    if roster is not None and roster.get(r["ID"].casefold())!=g:
        warn("ID","role_mismatch")
    for k,v in [("HocKy","semester"),("NamHoc","year"),("NgayDau","start")]:
        if r[k]!=c[v]:warn(k,"wrong_period")
    try:
        d=date.fromisoformat(r["NgayKS"])
        if d.isoformat()!=r["NgayKS"] or not c["start"]<=r["NgayKS"]<=c["end"] or r["NgayDau"]>r["NgayKS"]:
            warn("NgayKS","outside_window")
    except ValueError:warn("NgayKS","invalid_date")
    for k in ("A7_n","A7_x"):
        if re.fullmatch(r"[0-9]{1,9}",r[k]):r[k]=str(int(r[k]))

NOTES={
    "A6_missing":"Thiếu A6 dù có cặp A7. Giữ cặp đủ riêng, không suy ngược A6. Xác minh trước khi diễn giải.",
    "A6_B18":"A6 chưa đến hạn nhưng B18 có việc phối hợp đến hạn. Hỏi xem có cùng phạm vi hoạt động.",
    "A7_frequency":"A7 đã làm một lượt, có câu tần suất mức 5. Hỏi cách phân biệt lượt với dịp.",
    "B03_B22":"Kiểm tra căn cứ đối chiếu khi chưa xác nhận tiêu chí.",
    "A4_source":"Chưa xác định nguồn nhận xét của quản lý. Rà lại căn cứ từng câu.",
    "C5_C6":"Đã theo dõi nhưng chưa xác nhận góp ý. Hỏi rõ thời điểm."
}
def warnings(data):
    out=[]
    for g,rows in data.items():
        for i,r in rows:
            def note(reason):out.append(dict(group=g,row=i,reason=reason))
            if not r["A6"] and r["A7_n"].isdigit():note("A6_missing")
            if r["A6"]=="H" and r["B18"] in ("0","1","2"):note("A6_B18")
            if r["A7_x"]=="1" and any(r[k]=="5" for k in FREQ):note("A7_frequency")
            if r["B22"]=="Đ" and r["B03"]!="Đ":note("B03_B22")
            if g=="QL" and r["A5"]=="1" and not r["A4"]:note("A4_source")
            if r["C6"]=="Đ" and r["C5"]!="Đ":note("C5_C6")
    return out

def share(v):
    if v is None:return "không tính được"
    x=Fraction(str(v)) if isinstance(v,float) else v
    m=int(x*1000+Fraction(1,2))
    return f"{m//10},{m%10}%"

def enrich(plan,g,rows,result,facts):
    a=result["A7"]
    need(sum(a[k] for k in ("responses","missing","zero","skipped"))==len(rows),"Tổng phân loại A7 không khớp.")
    def put(k,v):facts[g+"."+k]=str(v)
    missing=Counter(r["A6"] or "blank" for r in rows if not r["A7_n"])
    a["missing_by_A6"]={k:missing[k] for k in ("0","1","2","H","K","8","blank")}
    a["known_missing"]=sum(missing[k] for k in "012")
    known=[r for r in rows if r["A6"] in ("0","1","2")]
    complete=[Fraction(int(r["A7_x"]),int(r["A7_n"])) for r in known if r["A7_n"].isdigit() and int(r["A7_n"])>0]
    a["known_complete"]=len(complete)
    need(len(known)==len(complete)+a["known_missing"],"Rà lại A6 và A7.")
    if demo(plan) and known:
        a["simulation_medians"]=[share(median(complete+[Fraction(0)]*missing["0"]+[Fraction(1)]*missing["2"]+[p]*missing["1"])) for p in (Fraction(1,16),Fraction(15,16))]
    # Use exact ranks for displayed percentages, including half-way rounding.
    values=sorted(Fraction(int(r["A7_x"]),int(r["A7_n"])) for r in rows if r["A7_n"].isdigit() and int(r["A7_n"])>0)
    for j,label in enumerate(("q1","median","q3"),1):
        v=None
        if len(values)>1 or (values and j==2):
            i,u=divmod((len(values)-1)*j,4)
            v=values[i] if not u else (values[i]*(4-u)+values[i+1]*u)/4
        put("A7."+label+"_pct",share(v))
    for k,v in a["missing_by_A6"].items():put("A7.missing_"+k,v)
    put("A7.pooled",str(a["done"])+"/"+str(a["opportunities"]) if a["opportunities"] else "không tính được")
    put("A7.known_missing",a["known_missing"])
    put("A7.known_complete",len(complete))
    def count(test):return sum(test(r) for r in rows)
    both=[r for r in rows if r["B05"] in list("12345") and r["B10"] in list("12345")]
    high=("4","5")
    mat=Counter((r["B05"] in high,r["B10"] in high) for r in both)
    put("GH05.n",len(both))
    for k,p in zip(("both","only05","only10","neither"),[(True,True),(True,False),(False,True),(False,False)]):
        put("GH05."+k,mat[p])
    for code in ("Đ","C","?","H","K",""):
        put("GH21.B03_"+(code or "blank"),count(lambda r:r["B21"]=="Đ" and r["B22"]=="C" and r["B03"]==code))
    put("GH21.unknown",count(lambda r:r["B21"]=="Đ" and r["B22"]=="?"))
    put("GH21.any_unknown",count(lambda r:"?" in (r["B21"],r["B22"])))
    put("GH21.both_H",count(lambda r:r["B21"]==r["B22"]=="H"))
    put("A5.unknown_or_no",count(lambda r:r["A5"] in ("0","8")))
    put("GH03.both",count(lambda r:r["B03"]==r["B04"]=="Đ"))
    put("B18.A6_H",count(lambda r:r["A6"]=="H" and r["B18"] in ("0","1","2")))
    n=count(lambda r:r["B18"] in ("1","0"))
    x=count(lambda r:r["B18"]=="1")
    put("B18.staff",f"{x}/{n}" if n else "không tính được")
    put("B18.staff_pct",share(Fraction(x,n)) if n>1 else "—" if n else "không tính được")
    for code in "1238":
        n=count(lambda r:r["A4"]==code and r["A6"] in ("0","1","2"))
        x=count(lambda r:r["A4"]==code and r["A6"]=="2")
        put("A6.role_"+code,f"{x}/{n}" if n else "không tính được")

def unlinked(lines,checks):
    byline={v["line"]:v["pattern"] for v in checks["lines"].values()}
    # Store locations only. A number is a candidate, not proof of a quantitative claim.
    return [i for i,line in enumerate(lines,1) if re.search(r"(?<![\w])\d",re.sub(r"\{\{[^{}]+\}\}","",byline.get(i,line)))]

def brief(r):
    lines=[]
    for g,data in r.get("results",{}).items():
        for k,m in data.get("multiple",{}).items():
            lines.append(f"{g} · {k} có {m['people']} phiếu hợp lệ, {m['selections']} lượt đánh dấu kể cả {m['exclusive']}. Thiếu điều kiện {m['gate_missing']}, đủ điều kiện nhưng bỏ trống {m['eligible_missing']}. Không đồng nhất người với lượt.")
    if "collection" in r:
        c=r["collection"]
        lines+=[f"Kỳ {c['semester']} năm học {c['year']}, khung dự kiến từ {c['start']} đến {c['end']}. Đã kiểm tra 56 cột, bỏ qua văn bản tự do và công thức.",
            "Chọn học sinh trước khi xem kế hoạch. Xét mục tiêu đầu tiên phù hợp. GV tự báo, QL nhận xét giáo viên chủ nhiệm. Không ghép nhóm hay suy ra kết quả học tập.",
            "A7 tính riêng theo phiếu có n dương và theo tổng lượt. Tứ phân vị nội suy kể cả hai đầu. Khi n bằng 0, giữ số cặp riêng. Không tự điền dữ liệu thiếu."]
        for g,v in r["results"].items():
            a=v["A7"]
            def f(k):return r["facts"][g+"."+k]
            def dist(k):return " · ".join(f"{i}={x}" for i,x in v["tables"][k]["counts"].items())
            lines.extend([f"{g} · A4 theo thứ tự "+("chủ nhiệm, bộ môn, khác (8 cấm)" if g=="GV" else "quan sát, hồ sơ, trao đổi, chưa có thông tin")+" · "+dist("A4"),
                f"{g} · A6 · "+dist("A6"),
                f"{g} · A7 có {a['responses']} cặp n dương, {a['zero']} cặp 0/0, {a['skipped']} X, {a['missing']} trống. Trống theo A6 · "+" · ".join(f"{k}={x}" for k,x in a["missing_by_A6"].items()),
                f"{g} · Trống trong nhóm A6 xác định {a['known_missing']}/{f('A6.n')}. Q1 {f('A7.q1_pct')}, trung vị {f('A7.median_pct')}, Q3 {f('A7.q3_pct')}. Tổng lượt {a['done']}/{a['opportunities']} ({a['per_opportunity']})."])
            if "simulation_medians" in a:
                lines.append(g+" · Thử độ nhạy trong kịch bản DN200, chỉ xét A6 xác định. Cặp thiếu ứng với chưa làm nhận 0, làm tất cả nhận 1, làm một phần lần lượt nhận 1/16 và 15/16. Trung vị tương ứng "+" và ".join(a["simulation_medians"])+". Không dùng làm khoảng tin cậy hoặc thay thế dữ liệu.")
            lines.append(f"{g} · B05 × B10 trên {f('GH05.n')} phiếu có cả hai mức 1–5. Cùng ở mức 4–5 có {f('GH05.both')}, chỉ B05 có {f('GH05.only05')}, chỉ B10 có {f('GH05.only10')}, cả hai dưới 4 có {f('GH05.neither')}.")
            lines.append(f"{g} · B21 Đ và B22 C có {f('GH21.cell_Đ_C')} phiếu. B03 chưa xác định tiêu chí có {f('GH21.B03_C')}, đã xác định có {f('GH21.B03_Đ')}. Rà cả mã khác nếu tổng chưa đủ.")
            for k in FREQ:lines.append(f"{g} · {k} · "+dist(k))
            small=[k for k,t in v["tables"].items() if t["denominator"]<=1]
            if small:lines.append(g+" · Mẫu số 0 hoặc 1, không báo phần trăm · "+", ".join(small))
        lines+=["Rà ô nhỏ trước chia sẻ, kể cả ô trong bảng chéo. Mức 4 và 5 mô tả tần suất, không xác lập chuẩn đạt. D1 chia số người trả lời từng nhóm.",
                "Ghi lại cách xử lý cảnh báo, căn cứ và người xác nhận trước khi diễn giải. Giữ nguyên bản gốc."]
        for (g,reason),n in Counter((w["group"],w["reason"]) for w in r["warnings"]).items():
            lines.append(f"{g} · {n} phiếu · "+NOTES[reason])
    if "article" in r:
        ids=r["article"]["unlinked"]
        lines.append("Cần kiểm tra thủ công các dòng còn chữ số ngoài mã, kể cả tiêu đề và tài liệu tham khảo · "+(", ".join(map(str,ids)) or "không phát hiện")+". Rà riêng số viết bằng chữ, hàm ý và nguồn.")
    return lines
