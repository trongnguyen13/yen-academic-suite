"""Assemble blind reading packets locally. The key and outcomes stay with the coordinator."""
import json
import random
import re
import sys
from collections import Counter


def require(ok):
    if not ok:raise ValueError("Kiểm tra đề bài, phạm vi, phiên viết, mã và phiếu đánh giá.")


def prepare(request):
    require(set(request)=={"cases","runs","reserved","training"} and len(request["cases"])>0)
    require(request["reserved"] and request["training"] and not set(request["reserved"])&set(request["training"]))
    cases=request["cases"]
    def clean(x):return isinstance(x,str) and 0<len(x.strip())<=6000 and "\n" not in x and "|" not in x
    require(all(re.fullmatch("[A-Z][0-9]{1,4}",k) and set(v)=={"brief","genre","part"} and clean(v["brief"])
                for k,v in cases.items()))
    groups=Counter()
    sessions=set()
    rows=[]
    for item in request["runs"]:
        require(set(item)=={"group","session","texts"} and item["session"] not in sessions and
                re.fullmatch("[A-Z][A-Z0-9]{0,12}",item["group"]) and set(item["texts"])==set(cases))
        sessions.add(item["session"])
        groups[item["group"]]+=1
        for case,text in item["texts"].items():
            require(clean(text))
            rows.append((item["group"],groups[item["group"]],case,text))
    require(len(groups)>=2 and min(groups.values())>=3 and len(set(groups.values()))==1 and len(rows)<=999)
    random.SystemRandom().shuffle(rows)
    packet={}
    key={}
    for i,(group,run,case,text) in enumerate(rows,1):
        token=f"V{i:03d}"
        packet[token]=dict(brief=cases[case]["brief"],draft=text)
        key[token]=dict(group=group,run=run,case=case,part=cases[case]["part"],genre=cases[case]["genre"])
    return dict(materials=packet,private_key=key)


def score(key,readings):
    axes={"style":("natural","purposeful"),"evidence":("preserved",)}
    require(len(readings)==2 and {x["role"] for x in readings}==set(axes) and
            len({x["session"] for x in readings})==2 and key)
    summary={}
    for packet in readings:
        require(set(packet["reviews"])==set(key))
        for token,row in packet["reviews"].items():
            require(set(row)==set(axes[packet["role"]])|{"note"} and isinstance(row["note"],str) and row["note"].strip())
            meta=key[token]
            for scope in ("all",meta["genre"]+"/"+meta["part"]):
                counts=summary.setdefault(meta["group"],{}).setdefault(scope,{})
                for k in axes[packet["role"]]:
                    require(row[k] in ("yes","no","uncertain"))
                    counts.setdefault(k,Counter())[row[k]]+=1
    return dict(by_group=summary,requires_author=True,publication=False)


if __name__=="__main__":
    try:
        data=json.loads(sys.stdin.buffer.read(8388608).decode("utf-8-sig"))
        require(sys.argv[1] in ("prepare","score"))
        result=prepare(data) if sys.argv[1]=="prepare" else score(data["private_key"],data["readings"])
        print(json.dumps(result,ensure_ascii=False,indent=2))
    except (KeyError,TypeError,IndexError,ValueError):
        sys.exit("Không thể lập hoặc tổng hợp lượt thử.")
