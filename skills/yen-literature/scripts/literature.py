"""Offline synthetic evidence catalog, Python 3.9+. No file writes or external queries."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys
import unicodedata

ACCESS = ("metadata","abstract","partial","full")
SAMPLE = Path(__file__).resolve().parents[1]/"examples"/"catalog.json"


def require(ok,msg):
    if not ok:
        raise ValueError(msg)


def keys(obj,names):
    require(isinstance(obj,dict) and set(obj)==set(names.split()),"Sai cấu trúc "+names)


def string(s):
    return isinstance(s,str) and s.strip()==s and 0<len(s)<=4000


def phrases(values):
    return isinstance(values,list) and bool(values) and all(map(string,values))


def identifier(value):
    require(string(value) and re.fullmatch(r"[A-Z][A-Z0-9_-]{0,39}",value),"Sai mã.")
    return value


def check_rows(items,columns,empty=False):
    require(isinstance(items,list) and (empty or items),"Thiếu danh sách.")
    seen=set()
    for row in items:
        keys(row,"id "+columns)
        code=identifier(row["id"])
        require(code not in seen,"Trùng mã "+code)
        seen.add(code)
    return seen


def validate(d):
    keys(d,"version mode project catalog scope queries records")
    require(d["mode"]=="simulation" and d["version"]=="0.5","Chỉ nhận mô phỏng 0.5.")
    for name in ("project","catalog"):
        identifier(d[name])
    s=d["scope"]
    keys(s,"id question population context years languages topics")
    identifier(s["id"])
    require(all(string(s[k]) for k in ("question","population","context")),"Thiếu câu hỏi hoặc bối cảnh.")
    y=s["years"]
    require(isinstance(y,list) and len(y)==2 and all(type(n) is int for n in y)
            and 1000<=y[0]<=y[1]<=9999 and phrases(s["languages"]),"Sai bộ lọc.")
    topics=check_rows(s["topics"],"label")
    require(all(string(t["label"]) for t in s["topics"]),"Thiếu tên chủ đề.")
    check_rows(d["queries"],"groups")
    for q in d["queries"]:
        require(isinstance(q["groups"],list) and q["groups"] and all(map(phrases,q["groups"])),"Từ khóa trống.")
    check_rows(d["records"],"study year language title access decision note passages",True)
    for r in d["records"]:
        identifier(r["study"])
        require(type(r["year"]) is int and 1000<=r["year"]<=9999 and
                all(string(r[k]) for k in ("language","title","note")),"Thiếu thông tin sàng lọc.")
        require(r["access"] in ACCESS and r["decision"] in ("include","pending","exclude","retracted"),
                "Sai mức đọc hoặc quyết định.")
        passages=r["passages"]
        require(isinstance(passages,list),"Cần danh sách bằng chứng.")
        if r["decision"]=="include":
            require(r["access"]!="metadata" and passages,"Không thể nhận kết quả chỉ từ thông tin thư mục.")
        else:
            require(not passages,"Không đưa kết quả từ nguồn bị loại hoặc chưa xét vào bảng.")
        for p in passages:
            keys(p,"topic observation locator text")
            require(all(string(v) for v in p.values()) and p["topic"] in topics,"Thiếu vị trí, nội dung hoặc sai chủ đề.")


def normalize(s):
    return " ".join(unicodedata.normalize("NFC",s).casefold().split())


def digest(d):
    return hashlib.sha256(json.dumps(d,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()


def search(d):
    validate(d)
    scope=d["scope"]
    low,high=scope["years"]
    rows={r["id"]:r for r in d["records"]}
    eligible={k:r for k,r in rows.items() if low<=r["year"]<=high and r["language"] in scope["languages"]}
    log=[]
    hits=set()
    for q in d["queries"]:
        ids=[k for k,r in eligible.items() if all(
            any(normalize(word) in normalize(r["title"]) for word in group) for group in q["groups"])]
        log.append(dict(**q,field="title",matches=ids,count=len(ids),new=sum(k not in hits for k in ids)))
        hits.update(ids)
    grouped={}
    for k in rows:
        if k in hits:
            grouped.setdefault(rows[k]["study"],[]).append(rows[k])
    selected={}
    blocked=set()
    for code,versions in grouped.items():
        if any(r["study"]==code and r["decision"]=="retracted" for r in rows.values()):
            blocked.add(code)
            continue
        keep=[v for v in versions if v["decision"]=="include"]
        if keep:
            # Prefer the most complete eligible record. Retain other versions in the inventory.
            selected[code]=max(keep,key=lambda r:(ACCESS.index(r["access"]),r["year"],r["id"]))["id"]
    inventory=[]
    evidence=[]
    traces=[]
    alerts=[]
    comparisons=[]
    for k,r in rows.items():
        code=r["study"]
        state=r["decision"]
        if k not in eligible:
            state="filtered"
        elif k not in hits:
            state="not_matched"
        elif code in blocked:
            state="retracted" if state=="retracted" else "hold"
        elif state=="include" and selected.get(code)!=k:
            state="duplicate"
        inventory.append(dict(record=k,study=code,title=r["title"],year=r["year"],language=r["language"],
                              access=r["access"],status=state,note=r["note"],representative=selected.get(code)))
        if state in ("include","duplicate"):
            for p in r["passages"]:
                trace=dict(record=k,study=code,access=r["access"],**p)
                traces.append(dict(**trace,status=state,representative=selected[code]))
                if state=="include":
                    evidence.append(trace)
            if state=="duplicate":
                rep=rows[selected[code]]
                for topic in sorted({p["topic"] for p in r["passages"]+rep["passages"]}):
                    def labels(row):
                        return sorted({p["observation"] for p in row["passages"] if p["topic"]==topic})
                    current,other=labels(rep),labels(r)
                    if current==other and sorted(p["text"] for p in rep["passages"] if p["topic"]==topic)!=sorted(
                            p["text"] for p in r["passages"] if p["topic"]==topic):
                        comparisons.append(dict(study=code,topic=topic,representative=rep["id"],record=k,
                                                action="Cùng nhãn nhưng khác lời. Đọc cả hai trước khi trích."))
                    def negated(row):
                        return {bool(re.search(r"\b(không|chưa|chẳng|not|never|no)\b",normalize(p["text"])))
                                for p in row["passages"] if p["topic"]==topic}
                    if current!=other or negated(rep)!=negated(r):
                        alerts.append(dict(study=code,topic=topic,representative=rep["id"],record=k,
                                           main=current,alternative=other,reason="labels" if current!=other else "negation",action="Đọc đối chiếu trước khi tổng hợp."))
    counts=dict(records=len(rows),appearances=sum(q["count"] for q in log),unique_hits=len(hits),
                included_studies=len(selected),states=dict(Counter(x["status"] for x in inventory)),
                access=dict(Counter(rows[k]["access"] for k in selected.values())))
    return dict(version="0.5",mode="simulation",project=d["project"],catalog=d["catalog"],
                fingerprint=digest(d),scope=scope,log=log,counts=counts,inventory=inventory,evidence=evidence,
                version_evidence=traces,version_alerts=alerts,version_comparisons=comparisons,
                limits=["Kho giả lập, chỉ tìm chuỗi trong nhan đề, có phân biệt dấu tiếng Việt.",
                        "Mức đọc, mã công trình và nội dung do người lập kho cung cấp. Cần đọc lại các bản khác biệt.",
                        "Không suy rộng ra ngoài kho hoặc dùng làm tài liệu tham khảo thật."],
                can_publish=False,reuse="historical_only")


def demo():
    return search(json.loads(SAMPLE.read_bytes()))


if __name__=="__main__":
    sys.stderr.reconfigure(encoding="utf8")
    sys.stdout.reconfigure(encoding="utf-8")
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=["demo","search","sources","sources-packet","check-sources"])
    args=parser.parse_args()
    try:
        if args.action in ("demo","search"):
            out=demo() if args.action=="demo" else search(json.loads(sys.stdin.buffer.read().decode("utf-8-sig")))
        else:
            import source_state
            data=json.loads(sys.stdin.buffer.read().decode("utf-8-sig")) if args.action=="check-sources" else source_state.sample()
            out=data if args.action=="sources-packet" else source_state.check(data)
        print(json.dumps(out,ensure_ascii=False,indent=2))
    except (OSError,ValueError,TypeError,KeyError) as exc:
        parser.error(str(exc))
