"""Render a public projection only. Instructor records stay with the lesson producer."""
from html import escape
from pathlib import Path
import json
import sys

if not Path(__file__).with_name("curriculum.py").is_file():
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"yen-curriculum/scripts"))
import curriculum as c


def evaluate(packet):
    c.fields(packet,"upstream spec")
    lesson,spec=packet["upstream"],packet["spec"]
    info=c.header(spec,"parent public_hash content_state audience minutes sequence")
    c.header(lesson,"lesson title audience minutes covered pages")
    c.require(spec["project"]==lesson["project"] and spec["brief"]==lesson["brief"]
              and spec["parent"]==lesson["lesson"] and spec["public_hash"]==c.digest(lesson),
              "Sai dự án hoặc bản trình chiếu chưa được rà lại.")
    c.require(spec["audience"]==lesson["audience"] and c.number(spec["minutes"])==c.number(lesson["minutes"]),
              "Sai đối tượng hoặc thời lượng.")
    c.require(spec["content_state"] in ("pending","simulation_only") and type(lesson["covered"]) is bool,
              "Không chấp nhận phê duyệt thật.")
    c.public(lesson["title"])
    c.public(lesson["audience"])
    pages=lesson["pages"]
    c.require(isinstance(pages,list) and 0<len(pages)<=100,"Thiếu trang hoặc quá nhiều trang.")
    for row in pages:
        c.fields(row,"title activity minutes outcome material heading body prompt source")
        for name in ("activity","outcome","material"):
            c.code(row[name])
        for name in ("title","heading","body","prompt","source"):
            c.public(row[name])
    order=[p["activity"] for p in pages]
    c.require(order==spec["sequence"] and len(set(order))==len(order)
              and sum(c.number(p["minutes"]) for p in pages)==lesson["minutes"],"Sai lịch hoặc thiếu hoạt động.")
    ready=spec["content_state"]=="simulation_only" and lesson["covered"]
    return dict(**info,stage="preview_only" if ready else "content_pending",lesson=lesson["lesson"],
                title=lesson["title"],audience=lesson["audience"],minutes=lesson["minutes"],
                pages=pages if ready else [],limit="Bản xem thử từ nội dung công khai. Cần rà lại trước khi sử dụng.")


def sample():
    return json.loads((Path(__file__).resolve().parents[1]/"examples/slides.json").read_bytes())


def render(result):
    c.require(result["stage"]=="preview_only" and result["pages"],"Thiếu nội dung được phép trình chiếu thử.")
    template=Path(__file__).resolve().parents[1]/"assets/classroom.html"
    slides=[]
    count=len(result["pages"])
    for i,p in enumerate(result["pages"],1):
        t={k:escape(str(v)) for k,v in p.items()}
        parts=p["body"].splitlines()
        lines="".join("<p>"+escape(line)+"</p>" for line in parts)
        slides.append(f'''<section id="s{i}" aria-label="Trang {i} trên {count}">
<header><b>YẾN &nbsp; / &nbsp; LỚP HỌC</b><span>MÔ PHỎNG &nbsp; · &nbsp; {t["minutes"]} PHÚT</span></header>
<main><div class="step">HOẠT ĐỘNG {i:02d} &nbsp; / &nbsp; {t["outcome"]}</div><h1>{t["title"]}</h1>
<div class="columns"><article><h2>{t["heading"]}</h2>{lines}</article>
<aside><h2>Việc cần làm</h2>{t["prompt"]}</aside></div></main>
<footer><small>{t["source"]}</small><nav aria-label="Chuyển trang"><a href="#s{max(1,i-1)}" aria-label="Trước">←</a>
<b>{i:02d} / {count:02d}</b><a href="#s{min(count,i+1)}" aria-label="Sau">→</a></nav></footer></section>''')
    return template.read_text("utf8").replace("{{title}}",escape(result["title"])).replace("{{pages}}","\n".join(slides)).rstrip()


if __name__=="__main__":
    c.cli(sample,evaluate,render)
