"""Trace proposed formative questions to observable products. No automatic marking."""
from pathlib import Path
import sys
import re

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
