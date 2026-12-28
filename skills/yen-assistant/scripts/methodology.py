"""Validate a synthetic study plan. Local, read-only, Python 3.9+."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

BASE=Path(__file__).resolve().parents[1]
DESIGN=BASE/"examples/design.json"
REGISTRY=BASE/"release.json" if (BASE/"release.json").exists() else BASE.parents[1]/"core/release.json"
CONTRACT=json.loads(REGISTRY.read_bytes())["contracts"]["survey"]


def require(ok,msg):
    if not ok:
        raise ValueError(msg)


def keys(obj,names):
    require(isinstance(obj,dict) and set(obj)==set(names.split()),"Sai trường, cần "+names)


def text(value):
    return isinstance(value,str) and 0<len(value)<=2000 and value.strip()==value


def code(value):
    require(text(value) and re.fullmatch("[A-Z][A-Z0-9_-]{0,39}",value),"Sai mã.")
    return value


def digest(obj):
    raw=json.dumps(obj,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False)
    return hashlib.sha256(raw.encode("utf8")).hexdigest()


def indexed(rows):
    require(isinstance(rows,list) and 0<len(rows)<=100,"Cần từ 1 đến 100 mục thử.")
    result={}
    for row in rows:
        require(isinstance(row,dict) and "id" in row,"Thiếu mã.")
        key=code(row["id"])
        require(key not in result,"Trùng mã "+key)
        result[key]=row
    return result


def evaluate(d):
    keys(d,"version mode project scope plan instrument origin aim design unit selection population context period window eligibility sampling size_basis ethics weighted missing objectives items")
    require(d["version"]==CONTRACT and d["mode"]=="simulation","Chỉ nhận bộ thử "+CONTRACT)
    ids={name:code(d[name]) for name in ("project","scope","plan","instrument")}
    keys(d["origin"],"catalog fingerprint")
    code(d["origin"]["catalog"])
    fp=d["origin"]["fingerprint"]
    require(text(fp) and re.fullmatch("[0-9a-f]{64}",fp),"Thiếu mã bộ nguồn.")
    require(d["ethics"]=="unassessed","Không nhận phê duyệt thật hoặc giả lập.")
    require(all(text(d[k]) for k in ("population","context","window","eligibility","sampling","size_basis")),
            "Thiếu thông tin nhóm, phạm vi hoặc chọn mẫu.")
    require(d["aim"] in ("describe","association","causal","effectiveness"),"Sai mục tiêu.")
    require(d["design"]=="cross_sectional" and d["unit"]=="respondent" and d["selection"]=="volunteer"
            and d["weighted"] is False and d["missing"]=="per_item",
            "Chỉ hỗ trợ mô phỏng cắt ngang, tự nguyện, một dòng mỗi người, không trọng số, thiếu theo câu.")
    period=d["period"]
    keys(period,"length unit")
    require(type(period["length"]) is int and 0<period["length"]<=10**6 and text(period["unit"]),
            "Sai độ dài hoặc đơn vị thời gian.")
    marker=re.compile(r"(?<![\w.,])"+str(period["length"])+r"\s+"+re.escape(period["unit"])+r"(?!\w)",re.I)
    require(marker.search(d["window"]) and marker.search(d["eligibility"]),
            "Thời hạn khảo sát không khớp điều kiện tham gia.")
    def consistent_time(prompt):
        values=re.findall(r"(?<![\w.,])(\d+)\s+"+re.escape(period["unit"])+r"(?!\w)",prompt,re.I)
        return all(int(v)==period["length"] for v in values)
    require(all(consistent_time(d[k]) for k in ("window","eligibility")),"Có nhiều mốc thời gian. Cần rà lại.")
    objectives=indexed(d["objectives"])
    for row in objectives.values():
        keys(row,"id question objective")
        require(text(row["question"]) and text(row["objective"]),"Thiếu câu hỏi hoặc mục tiêu.")
    items=indexed(d["items"])
    counts={}
    matrix=[]
    for name,r in items.items():
        kind=r.get("type")
        common="id objective text type gate "
        require(kind in ("count","score","ordinal","multiple"),"Kiểu biến chưa hỗ trợ.")
        keys(r,common+{"count":"unit min max bound","score":"unit min max ceiling","ordinal":"levels","multiple":"levels exclusive"}[kind])
        require(code(r["objective"]) in objectives and text(r["text"]),"Sai liên kết mục tiêu hoặc thiếu câu chữ.")
        gate=r["gate"]
        if gate is not None:
            keys(gate,"item above")
            parent=counts.get(code(gate["item"]))
            require(parent and type(gate["above"]) is int and parent["min"]<=gate["above"]<parent["max"],
                    "Điều kiện cần trỏ đến số đếm không phân nhánh ở câu trước và có ngưỡng hợp lệ.")
        if kind=="count":
            require(type(r["min"]) is int and type(r["max"]) is int and 0<=r["min"]<r["max"]<=10**6
                    and text(r["unit"]),"Sai đơn vị hoặc miền số đếm.")
            require(r["bound"]=="period" and r["unit"]==period["unit"] and r["max"]==period["length"]
                    and marker.search(r["text"]) and consistent_time(r["text"]),name+" không khớp thời hạn, đơn vị hoặc miền số đếm.")
            if gate is None:
                counts[name]=r
        elif kind=="score":
            require(type(r["ceiling"]) is int and type(r["max"]) is int and type(r["min"]) is int
                    and 0<=r["min"]<r["max"]==r["ceiling"]<=10**6 and r["unit"]=="điểm"
                    and re.search(r"(?<![\w.,])"+str(r["ceiling"])+r"\s+điểm\b",r["text"],re.I),
                    name+" không khớp điểm tối đa trong câu hỏi.")
        else:
            levels=r["levels"]
            require(isinstance(levels,dict) and 2<=len(levels)<=100 and all(text(t) for t in levels.values())
                    and len(set(levels.values()))==len(levels),"Thiếu nhãn hoặc nhãn bị trùng.")
            if kind=="ordinal":
                require(set(levels)=={str(i+1) for i in range(len(levels))},"Cần thứ bậc 1 đến k.")
            else:
                for value in levels:
                    code(value)
                require(code(r["exclusive"]) in levels,"Thiếu phương án loại trừ.")
        matrix.append(dict(item=name,objective=r["objective"],question=objectives[r["objective"]]["question"],
                           prompt=r["text"],type=kind,gate=gate,
                           denominator="Người đủ điều kiện và có câu trả lời hợp lệ cho mục này.",
                           summary={"score":"Phân bố điểm theo mức, không giả định khoảng cách bằng nhau.","count":"Phân bố, trung bình, trung vị và độ lệch chuẩn mẫu.",
                                    "ordinal":"Tần số và tỷ lệ từng mức theo đúng thứ tự.",
                                    "multiple":"Số người chọn từng phương án trên số người trả lời hợp lệ."}[kind]))
    require({x["objective"] for x in matrix}==set(objectives),"Mục tiêu thiếu chỉ báo.")
    ready=d["aim"]=="describe"
    return dict(**ids,version=CONTRACT,mode="simulation",fingerprint=digest(d),origin=d["origin"],
                stage="simulation_ready" if ready else "design_needed",matrix=matrix,
                sample={k:d[k] for k in ("selection","population","context","period","window","eligibility","sampling","size_basis")},
                limits=["Chỉ mô tả tự báo cáo trong nhóm trả lời. Không khẳng định đại diện, hiệu quả hoặc quan hệ nhân quả.",
                        "Câu có điều kiện chỉ mô tả nhóm đủ điều kiện, không thay cho toàn bộ mẫu.",
                        "Bộ thử không xác nhận giá trị đo, cỡ mẫu hoặc quyền thu thập."],
                next_action=("Chỉ dùng dữ liệu giả lập để thử nhánh và phép tính." if ready else
                             "Rà lại câu hỏi, thiết kế và dữ liệu cần thiết. Không tự chuyển thành mục tiêu mô tả."),
                ethics="unassessed",author_confirmed=False,can_collect=False,can_publish=False)


def demo():
    return evaluate(json.loads(DESIGN.read_bytes()))


if __name__=="__main__":
    sys.stdout.reconfigure(encoding="utf8")
    sys.stderr.reconfigure(encoding="utf8")
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=["demo","check"])
    args=parser.parse_args()
    try:
        result=demo() if args.action=="demo" else evaluate(json.loads(sys.stdin.buffer.read().decode("utf-8-sig")))
        print(json.dumps(result,ensure_ascii=False,indent=2))
    except (ValueError,TypeError,KeyError,OSError) as exc:
        parser.error(str(exc))
