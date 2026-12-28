"""Evaluate a proposed short course. Only synthetic packets, no approval or learner records."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import unicodedata

BASE=Path(__file__).resolve().parents[1]
REGISTRY=BASE/"release.json" if (BASE/"release.json").is_file() else BASE.parents[1]/"core/release.json"
VERSION=json.loads(REGISTRY.read_bytes())["contracts"]["classroom"]


def require(ok,message):
    if not ok:
        raise ValueError(message)


def fields(obj,names):
    require(isinstance(obj,dict) and set(obj)==set(names.split()),"Cần đúng các trường "+names)


def text(value):
    require(isinstance(value,str) and value.strip()==value and 0<len(value)<=2000,"Thiếu nội dung hoặc quá dài.")
    return value


def public(value):
    raw=unicodedata.normalize("NFKD",text(value).casefold().replace("đ","d"))
    require(not any(unicodedata.category(ch)=="Cf" for ch in raw),"Có ký tự ẩn, cần rà lại.")
    simplified="".join(ch for ch in raw if not unicodedata.combining(ch))
    words=re.sub("[^a-z0-9]+"," ",simplified)
    require(not re.search(r"\b(noi bo|chi danh cho (nguoi cham|giang vien)|dap an|huong dan cham|"
                          r"ghi chu (rieng|giang vien)|mat khau|ma sinh vien|ma hoc sinh|so dien thoai|"
                          r"confidential|private|answer key|speaker notes)\b",words)
            and not re.search(r"\S+@\S+\.\S+|(?<!\d)0\d{9}(?!\d)",value),
            "Có dấu hiệu dữ liệu riêng. Dừng xuất và rà lại trường công khai.")
    return value


def code(value):
    require(isinstance(value,str) and re.fullmatch(r"[A-Z][A-Z0-9_-]{1,39}",value),"Mã không hợp lệ.")
    return value


def number(value):
    require(type(value) is int and 0<value<=10000,"Cần số nguyên dương trong phạm vi thử.")
    return value


def index(rows,keys,empty=False):
    require(isinstance(rows,list) and (empty or rows) and len(rows)<=100,"Cần danh sách tối đa 100 mục.")
    out={}
    for row in rows:
        fields(row,"id "+keys)
        k=code(row["id"])
        require(k not in out,"Trùng mã "+k)
        out[k]=row
    return out


def digest(obj):
    return hashlib.sha256(json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()


def header(obj,extra):
    fields(obj,"version mode project brief "+extra)
    require(obj["version"]==VERSION and obj["mode"]=="simulation","Sai phiên bản hoặc không phải mô phỏng.")
    return dict(mode="simulation",version=VERSION,project=code(obj["project"]),brief=code(obj["brief"]),
                fingerprint=digest(obj),can_publish=False,can_grade=False,author_confirmed=False)


def linked(packet,previous):
    fields(packet,"upstream spec")
    upstream=previous(packet["upstream"])
    spec=packet["spec"]
    require(isinstance(spec,dict) and all(spec.get(k)==upstream[k] for k in ("mode","version","project","brief"))
            and spec.get("parent")==upstream["fingerprint"],"Sai dự án, phạm vi hoặc nội dung bản trước.")
    return upstream,spec


def evaluate(spec):
    info=header(spec,"course title audience prerequisites aim status minutes outcomes units")
    require(spec["status"]=="proposed","Mẫu chỉ dùng chuẩn đề xuất.")
    code(spec["course"])
    for k in ("title","audience","prerequisites","aim"):
        text(spec[k])
    outcomes=index(spec["outcomes"],"performance evidence action")
    for o in outcomes.values():
        code(o["action"])
        text(o["performance"])
        text(o["evidence"])
    units=index(spec["units"],"title minutes outcomes")
    coverage={key:[] for key in outcomes}
    for key,u in units.items():
        text(u["title"])
        number(u["minutes"])
        ids=u["outcomes"]
        require(isinstance(ids,list) and ids and all(code(k) in outcomes for k in ids)
                and len(set(ids))==len(ids),"Sai chuẩn trong "+key)
        for k in ids:
            coverage[k].append(key)
    require(sum(u["minutes"] for u in units.values())==number(spec["minutes"]),"Tổng phút chuyên đề chưa khớp.")
    missing=[k for k,items in coverage.items() if not items]
    return dict(**info,stage="unmapped" if missing else "proposed",course=spec["course"],title=spec["title"],
                audience=spec["audience"],aim=spec["aim"],prerequisites=spec["prerequisites"],minutes=spec["minutes"],
                units=units,matrix=[dict(**o,units=coverage[k]) for k,o in outcomes.items()],unmapped=missing,
                limit="Chỉ kiểm liên kết đề xuất. Chưa đối chiếu chuẩn ban hành hoặc phê duyệt chương trình.")


def sample():
    return json.loads((BASE/"examples/curriculum.json").read_bytes())


def example(script,previous):
    path=Path(script).resolve()
    spec=json.loads((path.parents[1]/"examples"/(path.stem+".json")).read_bytes())
    return dict(upstream=previous(),spec=spec)


def cli(sample_fn,evaluate_fn,render=None,export=None):
    sys.stdout.reconfigure(encoding="utf8")
    sys.stderr.reconfigure(encoding="utf8")
    parser=argparse.ArgumentParser(description="Chỉ nhận gói thử, không nhập dữ liệu thật.")
    parser.add_argument("action",choices=["demo","packet","check"]+(["html","demo-html"] if render else [])+(["public"] if export else []))
    action=parser.parse_args().action
    try:
        packet=sample_fn() if action in ("packet","demo","demo-html") else json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
        result=packet if action=="packet" else evaluate_fn(packet)
        if action=="public":
            result=export(result)
        print(render(result) if action.endswith("html") else json.dumps(result,ensure_ascii=False,indent=2))
    except (ValueError,KeyError,TypeError,OSError) as exc:
        parser.error(str(exc))


if __name__=="__main__":
    cli(sample,evaluate)
