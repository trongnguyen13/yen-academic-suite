"""Join a teaching sequence. The projection consumes the lesson only, never the answer key."""
import yencore as core
import curriculum
import teaching
import assessment
import slides
import research
import yenstats


def assemble(course,lesson,questions,projection):
    c=curriculum.evaluate(course)
    p=dict(upstream=course,spec=lesson)
    t=teaching.evaluate(p)
    a=assessment.evaluate(dict(upstream=p,spec=questions))
    public=teaching.public_packet(t)
    for q in a["instructor"]:
        if len(q["key"])>12:
            core.require(all(q["key"] not in row["prompt"] for row in a["learner"]),
                         "Phát hiện lời giải trong câu hỏi công khai.")
    s=slides.evaluate(dict(upstream=public,spec=projection))
    core.require(all(item["key"] not in " ".join(str(v) for v in page.values()) for page in s["pages"]
                     for item in a["instructor"] if len(item["key"])>12),
                 "Có lời giải trong bản chiếu. Cần kiểm thủ công.")
    core.require(t["fingerprint"]==a["lesson"]==s["lesson"],"Không cùng bản bài dạy.")
    matrix=[]
    for row in t["matrix"]:
        key=row["id"]
        checks=next(r for r in a["matrix"] if r["outcome"]==key)
        matrix.append(dict(**row,activities=[t["products"][k]["activity"] for k in row["products"]],
                           assessed_by=checks["assessed_by"],points=checks["points"],
                           pages=[i for i,r in enumerate(s["pages"],1) if r["outcome"]==key]))
    pending=bool(t["unpractised"] or a["unmeasured"] or a["unallocated"] or not s["pages"])
    return dict(mode="simulation",stage="needs_review" if pending else "preview_only",
                project=c["project"],brief=c["brief"],curriculum=c,teaching=t,assessment=a,slides=s,
                matrix=matrix,speaker_notes=teaching.notes(t),can_grade=False,can_publish=False,author_confirmed=False)


def check_fixture(report):
    """Check this one demonstration against B06. The CLI does not verify arbitrary prose."""
    packet=yenstats.sample()
    sources=core.current_research(packet["design"])
    data=yenstats.analyze(packet)
    column=data["results"]["C1"]
    counts=column["counts"]
    freq=column["frequencies"]
    people=column["denominator"]
    selections=column["selections"]
    n=freq["PEER"]["count"]
    per_person=core.verify.ratio(n,people,"71,4%")
    per_selection=core.verify.ratio(n,selections,"45,5%")
    materials=report["teaching"]["materials"]
    expected={
        "M2":f'{data["row_count"]} phiếu khảo sát. Có {column["eligible"]} người đủ điều kiện trả lời C1, trong đó {counts["missing"]} người bỏ trống.\n'
             f'{counts["skipped"]} người không thuộc diện trả lời, {counts["unknown"]} người chưa rõ điều kiện.',
        "M3":"\n".join(f'{freq[key]["label"]} · {freq[key]["count"]}' for key in ("PEER","ADJUST","OTHER","NONE"))
              +f'\nCó {people} người trả lời hợp lệ.',
        "M5":f"Trong {people} người trả lời hợp lệ, {n} người chọn nhờ đồng nghiệp. Tổng số lượt chọn các phương án là {selections}."}
    for key,content in expected.items():
        item=materials[key]
        core.require(item["content"]==content and item["kind"]=="derived" and
                     item["locator"].startswith(f'{data["project"]} · {data["table"]} · C1 · '),
                     "Học liệu không khớp bảng giả lập ở "+key)
    answers=report["assessment"]["instructor"]
    matching=[r for r in answers if r["question"]=="Q2"]
    core.require(len(matching)==1,"Thiếu hoặc trùng Q2. Cần bổ sung trước khi đối chiếu.")
    suffix=" Mỗi người có thể chọn nhiều phương án."
    key=matching[0]["key"]
    core.require(key.endswith(suffix),"Cần kiểm lại lời giải thích của Q2.")
    try:
        measures=core.verify.check_metrics(column,"PEER",key[:-len(suffix)])
    except ValueError as exc:
        raise core.Refused("Q2. "+str(exc)) from exc
    actual=teaching.public_packet(report["teaching"])
    pages=report["slides"]["pages"]
    core.require(pages and pages==actual["pages"],"Bản chiếu thiếu hoặc khác nội dung bài dạy.")
    links=[]
    for row in report["assessment"]["matrix"]:
        for link in row["assessed_by"]:
            matches=[(i,p) for i,p in enumerate(pages,1) if p["activity"]==link["activity"]]
            core.require(len(matches)==1,"Thiếu trang của "+link["question"])
            i,page=matches[0]
            product=report["teaching"]["products"][link["product"]]
            core.require(page["material"]==link["material"]==product["material"]
                         and product["activity"]==link["activity"] and product["outcome"]==page["outcome"]==row["outcome"],
                         "Đứt liên kết học liệu "+link["question"])
            links.append(dict(**link,outcome=row["outcome"],page=i))
    core.require(any(r["question"]=="Q2" and r["material"]=="M3" and r["outcome"]=="CD2"
                     and r["activity"]=="A3" and r["product"]=="P3" for r in links),
                 "Q2 thiếu bảng M3 cho hoạt động tính tỷ lệ.")
    core.require(set(expected)<={p["material"] for p in pages},"Thiếu bảng đã dẫn trên trang chiếu.")
    return dict(literature=sources,project=data["project"],table=data["table"],column="C1",source_hash=data["data_hash"],
                measures=measures,links=links,checked=["M2","M3","M5","Q2"],count=n,people=people,selections=selections,
                by_person=per_person,by_selection=per_selection,limit="Chỉ đối chiếu dữ liệu mẫu và hai phép tính, cần đọc lại lời diễn giải.")


def demo():
    result=assemble(curriculum.sample(),teaching.sample()["spec"],assessment.sample()["spec"],slides.sample()["spec"])
    result["source_check"]=check_fixture(result)
    return result
