"""Descriptive analysis for synthetic survey packets only. Python 3.9+."""
import argparse
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
import json
from pathlib import Path
import sys

BASE=Path(__file__).resolve().parents[1]
if not (BASE/"scripts/methodology.py").is_file():
    sys.path.insert(0,str(BASE.parent/"yen-methodology/scripts"))
import methodology as m

TABLE=BASE/"examples/responses.json"
require=m.require


def rounded(value,places=2):
    return str(Decimal(value).quantize(Decimal(1).scaleb(-places),rounding=ROUND_HALF_UP))


def frequency(label,members,n):
    a=len(members)
    return dict(label=label,rows=members,count=a,denominator=n,
                percent=rounded(Decimal(a)*100/n,1) if n else None)


def describe(values):
    nums=sorted(values)
    n=len(nums)
    total=sum(nums)
    square=sum(x*x for x in nums)
    stats=dict(n=n,total=total,sum_squares=square,mean=None,median=None,minimum=None,maximum=None,sample_sd=None)
    if n:
        mid=(Decimal(nums[n//2])+nums[(n-1)//2])/2
        stats.update(mean=rounded(Decimal(total)/n),median=rounded(mid),minimum=nums[0],maximum=nums[-1])
    if n>1:
        variance=Decimal(n*square-total*total)/(n*(n-1))
        stats["sample_sd"]=rounded(variance.sqrt())
    return stats


def valid_value(spec,value):
    if spec["type"] in ("count","score"):
        return type(value) is int and spec["min"]<=value<=spec["max"]
    if spec["type"]=="ordinal":
        return type(value) is int and str(value) in spec["levels"]
    return (isinstance(value,list) and bool(value) and
            all(isinstance(x,str) and x in spec["levels"] for x in value) and
            len(value)==len(set(value)) and (spec["exclusive"] not in value or len(value)==1))


def summarize(spec,rows,source):
    name=spec["id"]
    gate=spec["gate"]
    groups={tag:[] for tag in ("valid","missing","skipped","unknown")}
    members=defaultdict(list)
    values=[]
    for row in rows:
        key=row["id"]
        value=row[name]
        parent=row[gate["item"]] if gate else None
        if gate and (parent is None or parent<=gate["above"]):
            require(value is None,f"{key}/{name} có trả lời khi không đủ hoặc chưa rõ điều kiện.")
            groups["unknown" if parent is None else "skipped"].append(key)
            continue
        if value is None:
            groups["missing"].append(key)
            continue
        require(valid_value(spec,value),f"{key}/{name} sai mã, miền giá trị, trùng lựa chọn hoặc vi phạm loại trừ.")
        groups["valid"].append(key)
        values.append(value)
        for option in value if spec["type"]=="multiple" else [value]:
            members[str(option)].append(key)
    n=len(values)
    out=dict(source=dict(**source,column=name),objective=spec["objective"],prompt=spec["text"],
             type=spec["type"],gate=gate,rows=groups,counts={k:len(v) for k,v in groups.items()},
             eligible=n+len(groups["missing"]),denominator=n,
             percent_basis="Số người chọn từng phương án / số người trả lời hợp lệ cho câu này × 100.",
             warnings=[])
    if not n:
        out["warnings"].append("Không có câu trả lời hợp lệ. Không tính tỷ lệ.")
    if spec["type"]=="count":
        out.update(unit=spec["unit"],summary=describe(values))
        levels={str(v):str(v) for v in sorted(set(values))}
        if n<2:
            out["warnings"].append("Dưới hai quan sát. Không tính độ lệch chuẩn mẫu.")
    elif spec["type"]=="score":
        out.update(unit=spec["unit"],ceiling=spec["ceiling"])
        levels={str(v):str(v) for v in sorted(set(values))}
    elif spec["type"]=="ordinal":
        levels={str(i):spec["levels"][str(i)] for i in range(1,len(spec["levels"])+1)}
    else:
        levels=spec["levels"]
        out["selections"]=sum(len(v) for v in values)
        out["warnings"].append("Câu nhiều lựa chọn. Tổng tỷ lệ theo người có thể vượt 100%.")
    out["frequencies"]={k:frequency(label,members[k],n) for k,label in levels.items()}
    return out


def analyze(packet):
    m.keys(packet,"mode project scope design review data")
    d,review,t=packet["design"],packet["review"],packet["data"]
    require(packet["mode"]=="simulation","Chỉ dùng mô phỏng.")
    expected=m.evaluate(d)
    require(m.digest(expected)==m.digest(review),"Phiếu thiết kế không khớp. Cần rà lại trước khi tính.")
    require(expected["stage"]=="simulation_ready","Thiết kế chưa phù hợp phép tính mô tả của bộ thử.")
    require(packet["project"]==expected["project"] and packet["scope"]==expected["scope"],"Sai yêu cầu.")
    m.keys(t,"version mode project scope plan instrument fingerprint table rows")
    for key in ("version","mode","project","scope","plan","instrument","fingerprint"):
        require(t[key]==expected[key],"Bảng sai trường "+key+".")
    m.code(t["table"])
    rows=t["rows"]
    require(isinstance(rows,list) and len(rows)<=10000,"Cần danh sách tối đa 10000 phiếu mẫu.")
    names={item["id"] for item in d["items"]}
    seen=set()
    for row in rows:
        require(isinstance(row,dict) and set(row)==names|{"id"},"Thừa hoặc thiếu cột. Chỉ nhận cột theo công cụ.")
        code=m.code(row["id"])
        require(code not in seen,"Trùng mã người trả lời "+code)
        seen.add(code)
    # Validate the complete batch before producing even one estimate.
    specs={s["id"]:s for s in d["items"]}
    errors=[]
    for row in rows:
        for key,spec in specs.items():
            value=row[key]
            if value is None:
                continue
            loc=row["id"]+"/"+key
            if not valid_value(spec,value):
                errors.append(loc+" sai mã, miền giá trị hoặc lựa chọn.")
            gate=spec["gate"]
            if gate:
                parent=gate["item"]
                if not valid_value(specs[parent],row[parent]) or row[parent]<=gate["above"]:
                    errors.append(loc+" chưa đủ điều kiện theo "+parent+".")
    if errors:
        raise ValueError(f"{len(errors)} lỗi. "+" ".join(errors[:100])+(" Chỉ hiện 100 lỗi đầu." if len(errors)>100 else ""))
    source={k:t[k] for k in ("project","scope","plan","instrument","table")}
    results={spec["id"]:summarize(spec,rows,source) for spec in d["items"]}
    return dict(**source,mode="simulation",version=m.CONTRACT,stage="descriptive_only",row_count=len(rows),
                checked_scope="design_and_table_only",data_hash=m.digest(t),design_hash=expected["fingerprint"],results=results,
                formulas=dict(percent="100 × n/N hợp lệ theo từng câu, một chữ số thập phân.",
                              mean="Tổng / n",median="Giá trị giữa sau sắp xếp, hoặc trung bình hai số giữa.",
                              sample_sd="Căn bậc hai của (n × tổng bình phương − bình phương tổng) / (n × (n − 1)).",
                              rounding="Làm tròn nửa lên ở đầu ra. Thống kê số đếm giữ hai chữ số thập phân."),
                limits=expected["limits"],can_collect=False,can_publish=False)


def sample():
    d=json.loads(m.DESIGN.read_bytes())
    return dict(mode="simulation",project=d["project"],scope=d["scope"],design=d,
                review=m.evaluate(d),data=json.loads(TABLE.read_bytes()))


def demo():
    return analyze(sample())


if __name__=="__main__":
    sys.stdout.reconfigure(encoding="utf8")
    sys.stderr.reconfigure(encoding="utf8")
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=["demo","packet","analyze"])
    args=parser.parse_args()
    try:
        if args.action=="packet":
            out=sample()
        elif args.action=="demo":
            out=demo()
        else:
            out=analyze(json.loads(sys.stdin.buffer.read().decode("utf-8-sig")))
        print(json.dumps(out,ensure_ascii=False,indent=2))
    except (ValueError,KeyError,TypeError,OSError) as exc:
        parser.error(str(exc))
