"""An optional local reading copy, with exact matches and draft alternatives clearly separated."""
from html import escape as e
import re
from survey_io import sha
from survey_plan import need
from survey_report import CSS,label

def annotate(report,raw,checks):
    ref=report["article"]
    need(sha(raw)==ref["sha256"],"Bản thảo đã đổi trước khi xuất.")
    lines=raw.decode("utf-8-sig").splitlines()
    markers={v["line"]:(k,v) for k,v in ref["entries"].items()}
    def render(i):
        if i not in markers:return '<span class="bad">Số chưa gắn mã</span> ' if i in ref["unlinked"] else ""
        k,item=markers[i]
        tag=("Khớp phần gắn mã · còn số cần rà" if i in ref["unlinked"] else "Khớp") if item["matched"] else "Cần rà"
        return f'<a class="tag" href="#check-{i}">{tag} · {i}</a>'
    out=['<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">',
         '<meta http-equiv="Content-Security-Policy" content="default-src \'none\';style-src \'unsafe-inline\'">',
         '<title>Bản đọc đối chiếu số liệu</title><style>'+CSS+"""
main{max-width:990px}article{font:18px/1.75 Georgia,serif;padding:28px}article p{margin-bottom:18px}
h1,h2,h3,h4{line-height:1.3}table,details,aside,nav{font:15px/1.45 system-ui,sans-serif}
th{white-space:normal}td:first-child{white-space:normal;min-width:105px}table{min-width:570px}
.tag{white-space:nowrap;font:bold 12px system-ui;padding:4px;background:#e6f3ee;text-decoration:none}
.bad,.bad .tag{background:#fff0db;color:#953919}
:target{outline:2px solid #bf8033;outline-offset:-2px}details{padding:10px;border-bottom:1px solid #e5e3d9}
summary{cursor:pointer}nav a{display:inline-block;margin:4px 8px 4px 0}article p a{margin-right:6px}
@media(max-width:640px){article{padding:12px;font-size:17px}h1{font-size:24px}}
</style>""",f'<header><div>{label(report)} · BẢN ĐỌC ĐỐI CHIẾU</div></header><main><section id="top"><a href="index.html">← Bảng phân tích</a>',
         f'<p>Kiểm {len(markers)} dòng đã khai. Có {len(ref["mismatch"])} dòng cần rà. Chọn nhãn cạnh dòng để xem số tính lại.</p>',
         '<aside>Bản thảo được giữ nguyên. Nhãn chỉ áp dụng cho các giá trị đã gắn mã, không xác nhận toàn bộ đoạn, nguồn hay kết luận.</aside><nav>']
    for i,text in enumerate(lines,1):
        if text.startswith("### ") or text.startswith("**Bảng "):
            out.append(f'<a href="#line-{i}">'+e(text.strip("# *").split(". ")[0] if text.startswith("*") else text[4:])+'</a>')
    for k in ref["mismatch"]:out.append(f'<a class="bad" href="#check-{ref["entries"][k]["line"]}">Cần rà {e(k)}</a>')
    out.append('</nav></section><article>')
    table=False
    for i,text in enumerate(lines,1):
        text=text.strip()
        row=text.startswith("|") and text.endswith("|")
        if table and not row:
            table=False
            out.append('</tbody></table></div>')
        cls=' class="bad"' if i in markers and not markers[i][1]["matched"] else ""
        attr=f'id="line-{i}"'+cls
        if row:
            cells=[e(t.strip()) for t in text.split("|")[1:-1]]
            if not table:
                table=True
                out.append('<div class="scroll"><table><thead><tr>'+''.join('<th>'+c+'</th>' for c in cells)+'<th>Kiểm</th></tr></thead><tbody>')
            elif not all(re.fullmatch("[-: ]+",c) for c in cells):
                out.append(f'<tr {attr}>'+''.join('<td>'+c+'</td>' for c in cells)+f'<td>{render(i)}</td></tr>')
        elif text:
            head=re.match(r"^(#{1,4}) (.*)",text)
            tag="h"+str(len(head[1])) if head else "p"
            value=e(head[2] if head else text)
            if value.startswith("**") and value.endswith("**"):value="<b>"+value[2:-2]+"</b>"
            out.append(f'<{tag} {attr}>{render(i)} {value}</{tag}>')
    if table:out.append('</tbody></table></div>')
    out.append('</article><section><h2>Số liệu tính lại theo dòng</h2>')
    for i,(k,item) in sorted(markers.items()):
        expected=re.sub(r"\{\{([^{}]+)\}\}",lambda m:report["facts"][m[1]],checks["lines"][k]["pattern"])
        attr="" if item["matched"] else ' class="bad" open'
        out.append(f'<details id="check-{i}"{attr}><summary>Dòng {i} · {e(k)} · '+("Khớp" if item["matched"] else "Cần rà")+'</summary>')
        out.append('<p>'+e(expected)+'</p><p>'+e(" · ".join(item["facts"]))+'</p>')
        out.append(f'<a href="#line-{i}">Về vị trí trong bài</a> · <a href="#top">Đầu bài</a></details>')
    return "".join(out)+'</section></main></html>'
