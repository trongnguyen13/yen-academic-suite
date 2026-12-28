"""Survey -> counted tables -> evidence for authoring. Never edits raw material."""
import json,re,sys
from pathlib import Path
from collections import Counter
from decimal import Decimal,ROUND_HALF_UP
from statistics import median,quantiles

if not Path(__file__).with_name("survey_plan.py").is_file():
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"yen-methodology/scripts"))
import survey_plan as design
from survey_plan import need
import survey_io as source
import survey_quality as quality

def digest(x):
    return source.sha(json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode())

def percent(a,n):
    if not n:return "không tính được"
    if n==1:return "—"
    return str((Decimal(a)*100/n).quantize(Decimal("0.1"),rounding=ROUND_HALF_UP)).replace(".",",")+"%"

def inspect(plan,groups,collection=None,roster=None):
    seen=set()
    errors=[]
    def warn(column,reason):
        errors.append(dict(group=group,row=idx,column=column,reason=reason))
        need(len(errors)<=5000,"Hơn 5.000 lỗi. Kiểm tra mẫu nhập trước.")
    for group,entries in groups.items():
        for idx,r in entries:
            invalid=[k for k,v in r.items() if v.startswith(("=","@"))]
            if invalid:
                for k in invalid:warn(k,"formula_or_cell_error")
                continue
            token=r[plan["id"]]
            if not re.fullmatch(r"[a-zA-Z0-9_-]{1,60}",token):warn(plan["id"],"missing_or_invalid_id")
            if token.casefold() in seen:warn(plan["id"],"duplicate_id")
            seen.add(token.casefold())
            if plan["mode"]=="live" and token.upper().startswith(("MP-","DEMO")):warn(plan["id"],"simulation_id")
            for k,v in plan["variables"].items():
                active=all(r[x] in allowed for x,allowed in v["when"].items())
                if not active:
                    if r[k]!=plan["skip"]:warn(k,"outside_branch")
                elif r[k] not in v["valid"]+v["exclude"] and (r[k] or v["kind"]=="filter" and not v["when"]):
                    warn(k,"invalid_code")
            if plan["instrument"]!="DN-GDCN 2.0":continue
            quality.check(plan,r,group,collection,roster,warn)
            if group=="GV" and r["A4"]=="8":warn("A4","invalid_role")
            if group=="QL" and r["A4"]=="8" and r["A5"]=="1":warn("A5","no_observation_source")
            n,x=r["A7_n"],r["A7_x"]
            if r["A5"]!="1":
                if (n,x)!=("X","X"):warn("A7","outside_branch")
            elif n or x:
                if not all(re.fullmatch(r"[0-9]{1,9}",s) for s in (n,x)) or int(x)>int(n):
                    warn("A7","invalid_count_pair")
                else:
                    n,x=int(n),int(x)
                    expected="H" if n==0 else "0" if x==0 else "2" if x==n else "1"
                    if r["A6"] and r["A6"]!=expected:warn("A7","conflicts_with_A6")
            if r["A6"] in ("0","H"):
                for k in [f"B{i:02}" for i in [*range(5,15),20]]:
                    if r[k] in (list("12345ĐC") if r["A6"]=="H" else list("2345Đ")):warn(k,"check_A6_frequency")
            d=[r[f"D1_{i:02}"] for i in range(1,12)]
            if any(d) and (not all(d) or not 1<=d.count("1")<=3 or "1" in d[-2:] and d.count("1")!=1):
                warn("D1","incompatible_choices")
    return errors

def describe(plan,rows):
    results={}
    facts={}
    for g,records in rows.items():
        group=sorted([r for _,r in records],key=lambda r:r[plan["id"]])
        facts[g+".N"]=str(len(group))
        tables={}
        for k,v in plan["variables"].items():
            dist=Counter(r[k] for r in group)
            eligible=sum(dist[x] for x in v["valid"])
            count=sum(dist[x] for x in v["positive"])
            skipped=dist[plan["skip"]]
            excluded=sum(dist[x] for x in v["exclude"])
            need(eligible+excluded+skipped+dist[""]==len(group),"Không khép kín mẫu số.")
            key=g+"."+k+"."
            fact=dict(n=str(eligible),x=str(count),ratio=f"{count}/{eligible}" if eligible else "không tính được",
                      pct=percent(count,eligible),missing=str(dist[""]),skip=str(skipped),excluded=str(excluded))
            for x in v["valid"]+v["exclude"]:
                fact["code_"+x]=str(dist[x])
                if x in v["valid"]:
                    fact["pct_"+x]=percent(dist[x],eligible)
                    fact["number_"+x]=fact["pct_"+x].rstrip("%")
                    fact["ratio_"+x]=f"{dist[x]}/{eligible}" if eligible else "không tính được"
            fact["number"]=fact["pct"].rstrip("%")
            facts.update({key+name:value for name,value in fact.items()})
            tables[k]=dict(denominator=eligible,count=count,percent=fact["pct"],missing=dist[""],skipped=skipped,
                           excluded=excluded,counts={x:dist[x] for x in v["valid"]+v["exclude"]})
        pairs={}
        for name,(left,right) in plan["pairs"].items():
            a,b=plan["variables"][left]["valid"],plan["variables"][right]["valid"]
            cells=Counter((r[left],r[right]) for r in group if r[left] in a and r[right] in b)
            pairs[name]=dict(x=left,y=right,n=sum(cells.values()),
                matrix={i:{j:cells[i,j] for j in b} for i in a})
            facts[f"{g}.{name}.n"]=str(sum(cells.values()))
            for i in a:
                facts[f"{g}.{name}.row_{i}"]=str(sum(cells[i,j] for j in b))
                for j in b:facts[f"{g}.{name}.cell_{i}_{j}"]=str(cells[i,j])
        result=dict(size=len(group),tables=tables,pairs=pairs)
        if plan["instrument"]=="DN-GDCN 2.0":
            pairs7=[(int(r["A7_x"]),int(r["A7_n"])) for r in group if r["A7_n"].isdigit() and int(r["A7_n"])>0]
            shares=[x/n for x,n in pairs7]
            total=sum(n for x,n in pairs7)
            done=sum(x for x,n in pairs7)
            summary=dict(responses=len(shares),done=done,opportunities=total,
                         per_opportunity=percent(done,total),median=median(shares) if shares else None,
                         quartiles=quantiles(shares,n=4,method="inclusive") if len(shares)>1 else None)
            summary["skipped"]=sum(r["A7_n"]=="X" for r in group)
            summary["missing"]=sum(r["A7_n"]=="" for r in group)
            summary["zero"]=sum(r["A7_n"]=="0" for r in group)
            result["A7"]=summary
            for k,v in summary.items():
                if k!="quartiles" and v is not None:facts[f"{g}.A7.{k}"]=str(v)
            quality.enrich(plan,g,group,result,facts)
        results[g]=result
    if plan["instrument"]==quality.DN:
        facts["ALL.B18.A6_H"]=str(sum(int(facts[g+".B18.A6_H"]) for g in rows))
    return results,facts

def verify_article(plan,facts,document,checks):
    """Match declared lines, with explicit placeholders. Do not certify any unlisted prose."""
    need(set(checks)=={"project","plan_hash","lines"} and checks["project"]==plan["project"] and
         checks["plan_hash"]==digest(plan) and isinstance(checks["lines"],dict) and checks["lines"],
         "Bảng đối chiếu không khớp đề tài hoặc kế hoạch.")
    lines=document.decode("utf-8-sig").splitlines()
    output={}
    used=set()
    for n,spec in checks["lines"].items():
        need(design.code(n) and set(spec)=={"line","pattern","outputs"} and type(spec["line"]) is int and
             spec["line"]>=1 and spec["line"] not in used and design.codes(spec["outputs"]) and
             all(design.code(k) for k in spec["outputs"]),"Sai mã, số dòng hoặc sản phẩm.")
        used.add(spec["line"])
        keys=[]
        def replace(m):
            k=m[1]
            need(k in facts,"Mã kết quả không có trong lần phân tích.")
            keys.append(k)
            return facts[k]
        text=re.sub(r"\{\{([^{}]+)\}\}",replace,spec["pattern"])
        need(keys and "{{" not in text and "}}" not in text,"Mỗi dòng cần ít nhất một mã kết quả.")
        i=spec["line"]-1
        output[n]=dict(line=i+1,matched=i<len(lines) and text.strip()==lines[i].strip(),
                       facts=keys,outputs=spec["outputs"])
    return dict(sha256=source.sha(document),unlinked=quality.unlinked(lines,checks),entries=output,checks_hash=digest(checks),
                mismatch=[k for k,v in output.items() if not v["matched"]])

def analyze(plan,workbook=None,files=None,article=None,checks=None,previous=None,authorized=False,roles=None):
    design.validate(plan)
    if plan["instrument"]=="DN-GDCN 2.0":
        base=design.dn()
        need(all(plan[k]==base[k] for k in ("groups","variables","pairs","skip","ignored","id")),
             "Không được gán thang đo mới cho bộ mã cũ.")
    need(plan["mode"]=="simulation" or authorized,"Cần xác nhận quyền phân tích và dữ liệu đã khử định danh.")
    need(workbook or files,"Thiếu tệp dữ liệu.")
    need((article is None)==(checks is None),"Cần cả bản thảo và bảng đối chiếu.")
    report=dict(version="0.9.1",project=plan["project"],mode=plan["mode"],product=plan["product"],
                plan_hash=digest(plan),plan=plan,recommendation=design.recommendation(plan),
                files={},errors=[],can_submit_for_review=False,can_save_final=False,can_publish=False)
    def raw(key,path,suffix):
        need(Path(path).suffix.lower()==suffix,"Sai phần mở rộng tệp.")
        blob=source.read_file(path)
        report["files"][key]=source.sha(blob)
        return blob
    roster=quality.context(plan,roles,report)
    a=b=None
    if workbook:
        a=source.workbook(raw("xlsx",workbook,".xlsx"),plan)
    if files:
        need(set(files)==set(plan["groups"]),"Cần đủ và đúng các nhóm CSV.")
        b={k:source.csv_rows(raw("csv_"+k,files[k],".csv"),plan) for k in plan["groups"]}
    for fmt,data in (("xlsx",a),("csv",b)):
        if data:
            report["errors"].extend(dict(error,source=fmt) for error in inspect(plan,data,report.get("collection"),roster))
    if a and b and not report["errors"]:
        for g in a:
            def byid(group):return {r[plan["id"]]:(i,r) for i,r in group}
            left,right=byid(a[g]),byid(b[g])
            for token in sorted(set(left)|set(right)):
                i,r=left.get(token,(0,{}))
                j,q=right.get(token,(0,{}))
                if r!=q:
                    report["errors"].append(dict(source="xlsx/csv",group=g,row=i,csv_row=j,
                        column=next((k for k in r if r[k]!=q.get(k)),plan["id"]) if q and r else plan["id"],
                        reason="source_disagreement"))
    if report["errors"]:
        report["stage"]="fix_data"
        return report
    data=a or b
    if plan["instrument"]==quality.DN:
        report["warnings"]=quality.warnings(data)
        report["warning_source"]="xlsx" if a else "csv"
    report["data_hash"]=digest({k:sorted([r for _,r in records],key=lambda r:r[plan["id"]]) for k,records in data.items()})
    results,facts=describe(plan,data)
    if a and b:need((results,facts)==describe(plan,b),"Kết quả hai định dạng không khớp.")
    report.update(results=results,facts=facts,stage="await_author",sources_matched=bool(a and b))
    report["result_hash"]=digest([report["plan_hash"],report["data_hash"],results,facts])
    if article:
        need(Path(article).suffix.lower() in (".md",".txt"),"Cần bản thảo dạng MD hoặc TXT.")
        link=verify_article(plan,facts,source.read_file(article),json.loads(source.read_file(checks)))
        report["article"]=link
        report["stage"]="revise" if link["mismatch"] else "manual_review"
    if previous:
        prev=json.loads(source.read_file(previous))
        need(prev["plan_hash"]==report["plan_hash"] and prev["result_hash"]==digest(
            [prev["plan_hash"],prev["data_hash"],prev["results"],prev["facts"]]),"Phiên bản trước không toàn vẹn hoặc khác kế hoạch.")
        changed=sorted(k for k in facts.keys()|prev["facts"].keys() if prev["facts"].get(k)!=facts.get(k))
        impact=set()
        for version in (prev,report):
            for key,item in version.get("article",{}).get("entries",{}).items():
                if set(item["facts"]).intersection(changed):
                    impact.update([key,*item["outputs"]])
        report["delta"]=dict(data_changed=report["data_hash"]!=prev["data_hash"],changed=changed,affected=sorted(impact))
        if report["delta"]["data_changed"] and "article" in report:
            report["delta"]["manual_lines"]=report["article"]["unlinked"]
    report["review_needed"]=bool(report.get("warnings") or report.get("article",{}).get("unlinked"))
    return report

def configure(parser):
    parser.add_argument("--roles",type=Path)
    parser.add_argument("--plan",type=Path)
    parser.add_argument("--xlsx",type=Path)
    parser.add_argument("--csv",action="append",default=[],metavar="GROUP=PATH")
    parser.add_argument("--article",type=Path)
    parser.add_argument("--checks",type=Path)
    parser.add_argument("--previous",type=Path)
    parser.add_argument("--annotate",action="store_true",help="Tạo bản đọc đầy đủ khi được phép.")
    parser.add_argument("--authorized-deidentified",action="store_true")
    parser.add_argument("--out",type=Path,required=True)
    return parser

def execute(a):
    from survey_report import export
    plan=design.load(a.plan)
    files={}
    for value in a.csv:
        k,sep,v=value.partition("=")
        need(sep and k not in files and v,"Cần GROUP=PATH, không lặp nhóm.")
        files[k]=Path(v)
    report=analyze(plan,a.xlsx,files,a.article,a.checks,a.previous,a.authorized_deidentified,a.roles)
    need(not a.annotate or a.article,"Cần bản thảo để tạo bản đọc.")
    export(report,a.out,a.article if a.annotate else None,a.checks)
    return dict(stage=report["stage"],warnings=len(report.get("warnings",[])),errors=len(report["errors"]),folder=str(a.out.absolute()),
                needs_confirmation=True,can_publish=False)

if __name__=="__main__":
    import argparse
    sys.stdout.reconfigure(encoding="utf8")
    parser=configure(argparse.ArgumentParser())
    try:print(json.dumps(execute(parser.parse_args()),ensure_ascii=False))
    except (ValueError,OSError,TypeError,KeyError,AttributeError) as exc:parser.error(str(exc))
