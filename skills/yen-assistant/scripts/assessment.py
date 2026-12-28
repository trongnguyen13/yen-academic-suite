"""Trace proposed formative questions to observable products. No automatic marking."""
from pathlib import Path
import sys
import re
import unicodedata
from html import unescape

if not Path(__file__).with_name("teaching.py").is_file():
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"yen-teaching/scripts"))
import teaching
from teaching import c


def alignment(action,prompt,criteria):
    # Advisory cues for the three tasks in the simulation, never a verdict on learning.
    cues={"DISTINGUISH":(r"vì sao|phân biệt|giải thích",r"nhóm|điều kiện|mẫu số"),
          "CALCULATE":(r"tính|tỷ lệ",r"đơn vị|mẫu số"),
          "INTERPRET":(r"nhận xét|kết luận|diễn giải",r"giới hạn|chưa đo|suy luận")}
    if action not in cues:
        return False
    words,focus=cues[action]
    return bool(re.search(words,prompt.casefold()) and
                re.search(focus," ".join(z["focus"] for z in criteria).casefold()))


def normal(text):
    text=unicodedata.normalize("NFKD",unescape(text).casefold()).replace("đ","d")
    text="".join(ch for ch in text if not unicodedata.combining(ch) and unicodedata.category(ch)!="Cf")
    text=re.sub(r"(?<=\d)\s*[,.]\s*(?=\d)",".",text)
    text=re.sub(r"(?<=\d)\s*(?:phan tram|%)","%",text)
    text=re.sub(r"(?<=\d)\s*/\s*(?=\d)","/",text)
    digits="khong mot hai ba bon nam sau bay tam chin".split()
    text=re.sub(r"\b(?:"+"|".join(digits)+r")(?=\s+(?:nguoi|phieu|hoc sinh|giao vien)\b)",
                lambda m:str(digits.index(m[0])),text)
    return " ".join(text.split())

def exposed(key,text):
    answer=normal(key).strip(" .:;!?")
    public=normal(text)
    if not answer:return False
    # Check token boundaries, so 7 is not matched inside 17, 7.5 or 7/12.
    pattern=re.escape(answer)
    if answer[0].isdigit():
        pattern=re.sub(r"(?<=\d)\\ ","\\\\s*",pattern,count=1)
    for hit in re.finditer(r"(?<!\w)"+pattern+r"(?!\w)",public):
        left,right=public[:hit.start()],public[hit.end():]
        if answer[0].isdigit() and re.search(r"\d[./]$",left):continue
        if answer[-1].isdigit() and re.match(r"(?:[./]\d|%)",right):continue
        if len(answer)>12:return True
        cue=re.search(r"(?:dap an|loi giai|ket qua(?: la)?|chon|tra loi|bang|phuong an dung|dung la|=>|=)\s*[:.\-]?\s*$",left)
        after_question=re.search(r"[?]\s*[:.\-–(]*\s*$",left)
        standalone=not left.strip() and not right.strip(" .:;!)")
        if cue or after_question or standalone:return True
        if re.search(r"\d",answer) and not right.strip(" .:;!)") and not public.endswith("?"):
            # Give an explicit premise (e.g. "Cho biết có 7 người") room to be reused.
            if not re.search(r"\b(?:co|voi|gom|cho|tu|trong|khao sat|da hoi|du kien|tong so)\s*$",left):return True
        # An answer-sized fragment after a sentence is not a normal numerical premise.
        if re.search(r"[.!;]\s*$",left) and not right.strip(" .:;!)"):return True
        if not re.search(r"\d",answer) and len(answer.split())>1:return True
    return False

def guard(keys,texts):
    texts=list(texts)
    for key in keys:
        for where,value in texts:
            c.require(not exposed(key,value),"Nghi lộ lời giải tại "+where+". Rà lại trước khi phát.")

def guard_slides(keys,slides,html):
    # Only the instructor-side process receives keys. Never put them into the slide payload.
    texts=[("tên bài",slides["title"]),("đối tượng",slides["audience"])]
    for i,row in enumerate(slides["pages"],1):
        texts.extend((f"trang {i} / {k}",row[k]) for k in ("title","heading","body","prompt","source"))
    texts.extend(("HTML xuất",chunk) for chunk in re.split(r"</?(?:p|section|h1|div|footer|header)\b[^>]*>",html)
                 if chunk.strip())
    guard(keys,texts)

def evaluate(packet):
    lesson,spec=c.linked(packet,teaching.evaluate)
    info=c.header(spec,"parent purpose policy scale questions")
    c.require(spec["purpose"]=="formative" and spec["policy"]=="proposed",
              "Chỉ nhận đánh giá quá trình đề xuất, không tự tạo quy chế.")
    questions=c.index(spec["questions"],"outcome activity product prompt key criteria material action",empty=True)
    by_outcome={o["id"]:[] for o in lesson["matrix"]}
    actions={r["id"]:r["action"] for r in lesson["matrix"]}
    pending=[]
    seen=set()
    total=0
    for qid,q in questions.items():
        product=lesson["products"].get(c.code(q["product"]))
        c.require(product and all(q[k]==product[k] for k in ("outcome","activity")),
                  "Lệch chuẩn, hoạt động hoặc sản phẩm ở "+qid)
        c.require(q["material"]==product["material"] and q["action"]==actions[q["outcome"]],
                  "Sai học liệu hoặc hành động cần đo ở "+qid)
        c.public(q["prompt"])
        c.text(q["key"])
        criteria=c.index(q["criteria"],"focus absent partial met")
        for cid,criterion in criteria.items():
            c.require(cid not in seen,"Trùng tiêu chí "+cid)
            seen.add(cid)
            c.text(criterion["focus"])
            levels={c.text(criterion[k]).casefold() for k in ("absent","partial","met")}
            c.require(len(levels)==3,"Cần phân biệt ba mức của "+cid)
        if not alignment(q["action"],q["prompt"],q["criteria"]):
            pending.append(qid)
            continue
        points=2*len(criteria)
        total+=points
        by_outcome[q["outcome"]].append(dict(question=qid,product=q["product"],activity=q["activity"],
                                             material=q["material"],action=q["action"],criteria=list(criteria),points=points))
    guard([q["key"] for q in questions.values()],[(qid,q["prompt"]) for qid,q in questions.items()])
    scale=c.number(spec["scale"])
    c.require(2*len(seen)<=scale,"Tổng điểm đề xuất vượt thang.")
    gaps=[k for k,v in by_outcome.items() if not v]
    matrix=[dict(outcome=k,assessed_by=v,points=sum(x["points"] for x in v)) for k,v in by_outcome.items()]
    return dict(**info,stage="assessment_gap" if pending or gaps or total!=scale else "assessment_draft",
                lesson=lesson["fingerprint"],unit=lesson["unit"],matrix=matrix,unmeasured=gaps,review_questions=pending,
                points=total,unallocated=scale-total,scale=scale,
                learner=[{k:q[k] for k in ("id","prompt","product")} for q in questions.values()],
                instructor=[dict(question=q["id"],key=q["key"],criteria=q["criteria"]) for q in questions.values()],
                limit="Chỉ kiểm mã, dấu hiệu từ ngữ và điểm 0–1–2. Giảng viên cần đối chiếu nội dung và mức độ yêu cầu.")


def sample():
    return c.example(__file__,teaching.sample)


if __name__=="__main__":
    c.cli(sample,evaluate)
