"""Bounded academic checks for local simulations. Findings never certify prose."""
import re
from collections import Counter
from difflib import SequenceMatcher
from survey_analysis import percent,digest
from survey_io import sha
from yencore import require as need

def pin(cfg,cat,project,packet=None):
    expected=dict(cfg["catalog"],project=project)
    need(digest(cat)==digest(expected),"Danh mục đã thay đổi so với cấu hình. Dừng để rà nguồn và khóa lại thiết kế.")
    if packet and "design" in packet:
        origin=packet["design"]["origin"]
        need((origin["catalog"],origin["fingerprint"])==(cat["catalog"],digest(cat)),
             "Công cụ và nguồn không cùng phiên bản.")
    return [{"source":x["id"],"fingerprint":digest(x),"topic":p["topic"],"locator":p["locator"],
             "access":x["access"],"use":"simulation_only"} for x in cat["records"]
            if x["decision"]=="include" for p in x["passages"]]

def bounds(x,n,missing):
    d=n+missing
    return dict(valid=n,missing=missing,low=percent(x,d),high=percent(x+missing,d),denominator=d)

def sensitivity(r):
    out={}
    for g,t in r["results"].items():
        if "A7" in t:
            a=t["A7"]
            pair=t["pairs"]["GH21"]["matrix"]["Đ"]
            n=sum(pair.values())
            out[g]=dict(unknown_A7=a["known_missing"],B22=bounds(pair["Đ"],n,t["tables"]["B21"]["count"]-n))
        else:
            c=t["tables"]["PEER"]
            out[g]=dict(PEER=bounds(c["count"],c["denominator"],c["missing"]))
    return out

def lines_changed(old,new):
    if old is None:return []
    return [dict(old=[i+1,j] if j>i else [],new=[k+1,l] if l>k else [],kind=tag)
            for tag,i,j,k,l in SequenceMatcher(None,old,new,autojunk=False).get_opcodes() if tag!="equal"]

WORDS="không một hai ba bốn năm sáu bảy tám chín mười".split()
def numeral(n):
    if n<=10:return WORDS[n]
    if n<20:return "mười "+("lăm" if n==15 else WORDS[n-10])
    return str(n)
def scan(r,cfg,raw,checks,prev=None):
    lines=raw.decode("utf-8-sig").splitlines()
    hashes=[sha(s.encode()) for s in lines]
    byline={x["line"]:x for x in checks["lines"].values()}
    facts=r["facts"]
    used={k for i in r["article"]["entries"].values() for k in i["facts"]}
    groups={name:dict(required=ks,missing=[k for k in ks if k not in used]) for name,ks in cfg["questions"].items()}
    notes=[]
    def note(i,reason,action,level="review"):
        notes.append(dict(line=i,reason=reason,action=action,level=level))
    total=sum(x["size"] for x in r["results"].values())
    for i,line in enumerate(lines,1):
        text=line.casefold()
        for match in re.finditer(r"\b(\d+)\s+(?:dòng mô phỏng|phiếu(?: giả lập| mô phỏng)?)\s*,?\s*(?:gồm|trong đó có)\s*(\d+)\s+phiếu giáo viên và\s*(\d+)\s+phiếu",text):
            n,g,m=map(int,match.groups())
            if n!=g+m or n!=total or g!=int(facts.get("GV.N",-1)) or m!=int(facts.get("QL.N",-1)):
                note(i,"total","Tổng phải bằng tổng hai nhóm và bằng số phiếu trong dữ liệu.","block")
        for match in re.finditer(r"\b(\d+)\s+(?:phiếu|giáo viên|người)\b",text):
            if int(match[1])>total:
                external=re.search(r"\((?:19|20)\d\d(?:[,)]|\s)",text[:match.start()])
                if not external:note(i,"oversize","Số người hoặc phiếu vượt tổng mẫu.","block")
        for match in re.finditer(r"(?<![\w/])([0-9]+)\s*/\s*([0-9]+)\s*(?:\(|=)\s*(\d+(?:[.,]\d+)?)%",text):
            x,n=map(int,match.groups()[:2])
            if x>n or percent(x,n)!=match[3].replace(".",",")+"%":
                note(i,"arithmetic","Tính lại phân số và tỷ lệ theo quy tắc làm tròn.","block")
        if re.search(r"\b(chắc chắn|chứng minh|gây ra|nguyên nhân|hiệu quả|làm giảm|dẫn đến|đại diện|thực địa|toàn bộ giáo viên|mọi giáo viên)\b",text):
            note(i,"interpretation","Đọc cả phủ định và bối cảnh. Đối chiếu thiết kế trước khi diễn giải hoặc khái quát.")
        if re.search(r"trong bối cảnh hiện nay|đóng vai trò vô cùng quan trọng|không thể phủ nhận rằng|một cách toàn diện và sâu sắc",text):
            note(i,"style","Kiểm tra lời dẫn có nêu công việc cụ thể hay chỉ là câu chung. Không rút câu theo độ dài.")
        if re.search(r"\b(?:một|hai|ba|bốn|năm|sáu|bảy|tám|chín|mười)\b.{0,18}\b(?:lượt|phiếu|trong|tuần)\b",text):
            note(i,"words","Đối chiếu số viết bằng chữ với số đếm và đơn vị.")
        if re.search(r"\bdoi\.org/|\b(?:19|20)\d\d\b",text):
            note(i,"source","Kiểm mục dẫn, vị trí và mức đã đọc. Phiếu mô phỏng không thay tài liệu công bố.")
        if i in r["article"]["unlinked"]:
            rest=re.sub(r"\{\{[^{}]+\}\}","",byline.get(i,{}).get("pattern",line))
            if re.search(r"\d+\s*(?:/|%|phiếu|lượt|người|trong|giáo viên)",rest,re.I):
                note(i,"literal","Số liệu viết cố định. Kiểm riêng trước khi chuyển.")
        for ref in cfg.get("examples",[]) if r["project"]=="DN200" else []:
            if ref["id"].lower() not in text and ref["phrase"] not in text:continue
            value=r.get("_examples",{}).get(ref["id"])
            if not value or value!=[str(x) for x in ref["pair"]]:
                note(i,"example_changed","Phiếu minh họa đã thay đổi hoặc thiếu. Kiểm lại số và phần viết bằng chữ.","block")
                continue
            x,n=ref["pair"]
            if ref["id"].lower() in text and not re.search(rf"\b{x}\s*(?:/|trong)\s*{n}\b",text):
                note(i,"example_pair","Không tìm thấy cặp số theo phiếu minh họa ở dòng này.","block")
            if ref["phrase"] in text and f"{numeral(x)} trong {numeral(n)} lượt" not in text:
                note(i,"example_words","Kiểm số viết bằng chữ trong ví dụ.","block")
    for item in cfg.get("examples",[]) if r["project"]=="DN200" else []:
        for i,line in enumerate(lines,1):
            if all(x["id"] in line for x in cfg["examples"]):
                pairs=re.findall(r"\b(\d+)\s*(?:/|trong)\s*(\d+)\s+lượt",line)
                if pairs and tuple(map(str,item["pair"])) not in pairs:
                    note(i,"row_mismatch","Cặp số không trùng với ví dụ đã khai.","block")
    changes=lines_changed(prev.get("line_hashes") if prev else None,hashes)
    return dict(version="1.0",project=r["project"],issues=notes,questions=groups,sensitivity=sensitivity(r),
        text_changes=changes,hashes=hashes,stage="revise" if r["article"]["mismatch"] or any(x["level"]=="block" for x in notes) else "manual_review",
        can_publish=False,can_collect=False,can_grade=False,valid_reviews=0)

def brief(g):
    out=["Đối chiếu học thuật · "+g["stage"]+" · các phát hiện cần người đọc kiểm tra."]
    for k,v in g["questions"].items():
        out.append(k+" · "+("Còn thiếu liên kết "+", ".join(v["missing"]) if v["missing"] else "Có đủ mã. Cần đọc cách diễn giải."))
    for group,tests in g["sensitivity"].items():
        for k,v in tests.items():
            if isinstance(v,dict):
                out.append(f"{group} · {k} · {v['valid']} rõ, {v['missing']} chưa rõ. Hai biên trên {v['denominator']} phiếu là {v['low']} và {v['high']}. Không phải khoảng tin cậy.")
            else:out.append(f"{group} · A7 thiếu {v} cặp trong nhóm A6 xác định.")
    out.extend(f"Dòng {v['line']} · {v['reason']} · {v['action']}" for v in g["issues"])
    return out
