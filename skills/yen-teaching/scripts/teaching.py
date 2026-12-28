"""Check a lesson against the matching proposed course. No student data."""
from pathlib import Path
import sys

if not Path(__file__).with_name("curriculum.py").is_file():
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"yen-curriculum/scripts"))
import curriculum as c


def evaluate(packet):
    course,spec=c.linked(packet,c.evaluate)
    info=c.header(spec,"parent unit assumptions alternative materials activities")
    c.require(not course["unmapped"],"Còn chuẩn chưa gắn với đơn vị học.")
    unit=course["units"].get(c.code(spec["unit"]))
    c.require(unit,"Không có bài này trong đề cương.")
    c.text(spec["assumptions"])
    c.text(spec["alternative"])
    materials=c.index(spec["materials"],"title content kind locator")
    for m in materials.values():
        c.require(m["kind"] in ("synthetic","derived"),"Không nhận tư liệu thật trong bộ thử.")
        for k in ("title","content","locator"):
            c.text(m[k])
    activities=c.index(spec["activities"],"title minutes outcome teacher prompt material product")
    products={}
    trace={k:[] for k in unit["outcomes"]}
    elapsed=0
    timeline=[]
    for key,a in activities.items():
        for k in ("title","teacher","prompt"):
            c.text(a[k])
        target=c.code(a["outcome"])
        c.require(target in trace,"Chuẩn nằm ngoài bài ở "+key)
        c.require(c.code(a["material"]) in materials,"Thiếu học liệu "+key)
        product=c.code(a["product"])
        c.require(product not in products,"Trùng minh chứng "+product)
        products[product]=dict(activity=key,outcome=target,material=a["material"])
        end=elapsed+c.number(a["minutes"])
        timeline.append(dict(**a,start=elapsed,end=end))
        elapsed=end
        trace[target].append(product)
    c.require(elapsed==unit["minutes"],"Thời lượng hoạt động khác thời lượng bài.")
    gaps=[k for k,v in trace.items() if not v]
    matrix=[dict(**o,products=trace[o["id"]]) for o in course["matrix"] if o["id"] in trace]
    return dict(**info,stage="activity_gap" if gaps else "lesson_draft",course=course["course"],unit=spec["unit"],
                title=unit["title"],audience=course["audience"],minutes=elapsed,assumptions=spec["assumptions"],
                alternative=spec["alternative"],matrix=matrix,unpractised=gaps,materials=materials,
                timeline=timeline,products=products,lesson_hash=c.digest(packet),
                limit="Cần giảng viên xem lại khả năng thực hiện và sự phù hợp của minh chứng.")


def public_packet(lesson):
    """Only the local producer sees the complete lesson and presenter notes."""
    pages=[]
    for a in lesson["timeline"]:
        m=lesson["materials"][a["material"]]
        pages.append(dict(title=c.public(a["title"]),activity=a["id"],minutes=a["minutes"],outcome=a["outcome"],
                          material=a["material"],heading=c.public(m["title"]),body=c.public(m["content"]),
                          prompt=c.public(a["prompt"]),source=c.public(m["locator"])))
    for a in lesson["timeline"]:
        note=" ".join(a["teacher"].casefold().split())
        if len(note)>=12:
            c.require(all(note not in " ".join(str(v).casefold().split()) for page in pages for v in page.values()),
                      "Có ghi chú giảng viên trong phần công khai.")
    return dict(mode=lesson["mode"],version=lesson["version"],project=lesson["project"],brief=lesson["brief"],
                lesson=lesson["fingerprint"],title=c.public(lesson["title"]),audience=c.public(lesson["audience"]),
                minutes=lesson["minutes"],covered=not lesson["unpractised"],pages=pages)


def notes(lesson):
    return [dict(activity=a["id"],start=a["start"],end=a["end"],speaker=a["teacher"],product=a["product"])
            for a in lesson["timeline"]]


def sample():
    return c.example(__file__,c.sample)


if __name__=="__main__":
    c.cli(sample,evaluate,export=public_packet)
