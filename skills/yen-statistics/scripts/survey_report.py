"""Write a new aggregate-only snapshot. No individual identifiers or open-ended answers."""
from html import escape
import survey_quality as quality
import csv,json
from pathlib import Path
from survey_plan import need

TITLES={"article":"Bài báo khoa học","conference":"Tham luận hội thảo","thesis":"Luận văn"}
SECTIONS={"question":"Câu hỏi","methods":"Phương pháp","results":"Kết quả","discussion":"Bàn luận",
          "conclusion":"Kết luận","limitations":"Giới hạn","context":"Bối cảnh","theory":"Cơ sở lý luận",
          "measures":"Biện pháp","references":"Tài liệu tham khảo","implications":"Hàm ý","appendices":"Phụ lục"}
STAGES={"fix_data":"Dừng để đối chiếu phiếu","await_author":"Chờ tác giả xác nhận trước khi viết",
        "manual_review":"Cần đọc lại bản thảo và kiểm nguồn","revise":"Bản thảo có dòng chưa khớp"}
def label(r):return "MÔ PHỎNG" if r["mode"]=="simulation" else "DỮ LIỆU ĐƯỢC KHAI BÁO THỰC ĐỊA"

def e(v):return escape(str(v),quote=True)

def line(t):
    return f'{t["count"]}/{t["denominator"]}' if t['denominator'] else "không tính được"

def clean(v):
    text=str(v)
    return "'"+text if text.lstrip().startswith(("=","-","+","@")) else text

def csv_file(folder,name,header,rows):
    with (folder/name).open("x",encoding="utf-8-sig",newline="") as f:
        w=csv.writer(f)
        w.writerow(header)
        for row in rows:w.writerow([clean(v) for v in row])

def tables(r):
    for g,group in r["results"].items():
        for k,t in group["tables"].items():
            v=r["plan"]["variables"][k]
            if v["kind"]=="filter":continue
            yield g,k,v,t

def author(r):
    d=r["plan"]
    title=TITLES[d['product']]
    rows=[f"# {title} · {label(r)} · Phiếu chuẩn bị bản thảo","",
          f"**{STAGES[r['stage']]}**","",d["question"],"",
          "Công cụ "+d["instrument"]+". "+d["period"]+". Đơn vị phân tích là "+d["unit"]+".",
          " · ".join(f'{g} gồm {v["size"]} phiếu' for g,v in r["results"].items()),"",
          "## Phạm vi tác giả cần xác nhận","",
          " → ".join(SECTIONS[x] for x in r["recommendation"]["sections"]), "",
          "Xác nhận mục tiêu, độc giả, phạm vi dữ liệu, cách chọn mẫu và nơi dự kiến gửi. Ghi rõ căn cứ còn thiếu. Không gán tác giả, phê duyệt hoặc nguồn chưa được kiểm.","",
          "## Cách đọc bảng","",*list(r["recommendation"].values())[:4],"",
          "## Phần kết quả định lượng để rà soát","",
          "|Nhóm|Mã|Nội dung|Mã tử số|Mã mẫu số|Kết quả|Tỷ lệ|Bỏ qua|Trống|Ngoài mẫu số khác|",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for g,k,v,t in tables(r):
        row=[g,k,v["label"],", ".join(v["positive"]),", ".join(v["valid"]),line(t),t["percent"],t["skipped"],t["missing"],t["excluded"]]
        rows.append("|"+"|".join(str(x).replace("|",r"\|").replace("\n"," ") for x in row)+"|")
    rows+=["","Với mẫu số 1, chỉ nêu phân số. Với mẫu số 0, không tính tỷ lệ. Không cộng ngang các phương án nhiều lựa chọn.","",
           "## Đối chiếu trước khi viết hoặc chỉnh sửa",""]
    rows+=["## Phạm vi và các điểm cần xác minh",""]+["- "+x for x in quality.brief(r)]
    if "article" in r:
        rows+=["Dòng cần kiểm tra lại theo mã "+(", ".join(r["article"]["mismatch"]) or "không phát hiện sai khác trong phạm vi đã khai")+".",
               "Mở report.json để tra số dòng và các mã kết quả. Không coi các phần còn lại là đã xác minh."]
    if r["mode"]=="simulation":rows+=["Dữ liệu giả lập, không mô tả thực trạng một địa phương hay cơ sở giáo dục."]
    rows+=["Không tự giao bản cuối. Giữ nguyên nội hàm và phạm vi khi chuyển sang Yen Writing, Yen Verifier và bốn lượt đọc độc lập.","",
           "Dấu kết quả "+r["result_hash"]]
    return "\n".join(rows)

CSS="""*{box-sizing:border-box}body{margin:0;color:#153d3b;background:#f4f4ed;font:16px/1.55 system-ui,sans-serif}header{background:#103f3c;color:white;border-bottom:5px solid #d7a55a}main,header>div{max-width:1190px;margin:auto;padding:26px 4%}
small{font-weight:600}header small{color:#ffdea4}h1,h2{font:normal 32px/1.22 Georgia,serif;margin:12px 0}h2{font-size:24px}p{margin:8px 0}
article,section{background:white;border:1px solid #dae2da;border-radius:10px;margin:14px 0;padding:18px;overflow-wrap:anywhere}
a{color:#075954;font-weight:600}table{border-collapse:collapse;width:100%}td,th{padding:9px 8px;text-align:left;border-bottom:1px solid #dde6e1;font-variant-numeric:tabular-nums}
th{background:#edf4ef;white-space:nowrap}td:first-child{white-space:nowrap}
.bar{background:#ecf1ed;width:105px;height:8px;border-radius:5px;margin-top:4px}.bar div{height:8px;background:#157467;border-radius:5px}
.warn{border-left:4px solid #b75428;background:#fff2df;padding:10px}summary{cursor:pointer;font-weight:600}details{margin:6px 0}
.scroll{overflow:auto}input,select{font:inherit;padding:8px;border:1px solid #88a79d;border-radius:6px;max-width:100%;margin:4px 3px}
@media(max-width:670px){h1{font-size:24px}section{padding:12px}table{font-size:14px}}@media print{input,select{display:none}tr{break-inside:avoid}.scroll{overflow:visible}table{font-size:11px}}"""

def page(r):
    d=r["plan"]
    parts=['<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">',
           '<meta http-equiv="Content-Security-Policy" content="default-src \'none\';style-src \'unsafe-inline\';script-src \'unsafe-inline\'">',
           '<title>Khảo sát · Yen Academic Suite</title><style>'+CSS+'</style><header><div>',
           f'<small>YEN ACADEMIC SUITE &nbsp; / &nbsp; {e(d["project"])} &nbsp; / &nbsp; {label(r)}</small>',
           f'<h1>{e(d["question"])}</h1><p>{TITLES[d["product"]]} · {e(d["instrument"])} · {e(d["period"])}</p></div></header><main>']
    add=parts.append
    add('<section><h2>'+STAGES[r["stage"]]+'</h2>')
    if r["errors"]:
        add(f'<p class="warn">{len(r["errors"])} lỗi. Chưa tính kết quả. Đối chiếu lại nguồn rồi chạy vào thư mục mới.</p>')
        add('<a href="errors.csv">Nhật ký lỗi theo dòng và cột</a>')
        for x in r["errors"][:50]:
            add(f'<p>{e(x["source"])} · {e(x["group"])} · dòng {x["row"]} · {e(x["column"])} · {e(x["reason"])}</p>')
        return "".join(parts)+'</section></main></html>'
    add('<p>'+" · ".join(f'{e(g)} gồm {v["size"]} phiếu' for g,v in r["results"].items())+'</p>')
    if r.get("warnings"):
        add('<p class="warn">Cần xác minh trước khi diễn giải. <a href="warnings.csv">Xem từng dòng cần hỏi lại</a>. Các phiếu được giữ nguyên.</p>')
    if quality.brief(r):
        add('<details><summary>Phạm vi, phân bố, dữ liệu thiếu và các dòng cần đọc lại</summary>'+''.join('<p>'+e(x)+'</p>' for x in quality.brief(r))+'</details>')
    if r["sources_matched"]:add('<p>Excel và CSV khớp trên các cột được phân tích và kiểm tra.</p>')
    if r["mode"]=="simulation":add('<p class="warn">Dữ liệu giả lập. Không dùng để suy rộng cho trường học hay địa phương.</p>')
    add('<p><a href="tables.csv">Bảng tổng hợp</a> · <a href="writer.md">Phiếu chuẩn bị bản thảo</a> · <a href="report.json">Quy tắc và kết quả chi tiết</a></p></section>')
    if "article" in r:
        if r.get("annotated"):add('<p><a href="article.html">Đọc bài và xem kết quả theo từng dòng →</a></p>')
        info=r["article"]
        add(f'<section><h2>Đối chiếu {len(info["entries"])} dòng đã khai trong bản thảo</h2>')
        add(f'<p>Có {len(info["mismatch"])} dòng cần rà lại. Chỉ kiểm các vị trí được gắn mã. Chưa xác minh nguồn trích dẫn hoặc diễn giải.</p>')
        for n,v in info["entries"].items():
            if not v["matched"]:add(f'<p class="warn">{e(n)} · dòng {v["line"]} · rà {e(", ".join(v["outputs"]))}</p>')
        add('</section>')
    if "delta" in r:
        add('<section><h2>So với lần trước</h2><p>Các mã thay đổi · '+e(", ".join(r["delta"]["changed"]) or "Không có")+'</p><p>Phần liên quan đã khai · '+e(", ".join(r["delta"]["affected"]) or "Không có")+'</p></section>')
    add('<section><h2>Đọc theo từng chỉ báo</h2><p>Chọn tên chỉ báo để xem mã tính và phân bố. Mẫu số 1 chỉ nêu phân số. Không so sánh các dòng dùng cách đo khác nhau.</p>')
    add('<input id="search" type="search" placeholder="Tìm mã hoặc nội dung" aria-label="Tìm chỉ báo"><select id="group" aria-label="Lọc nhóm"><option value="">Tất cả nhóm</option>')
    for g in d["groups"]:add(f'<option>{e(g)}</option>')
    add('</select><div class="scroll"><table><thead><tr><th>Nhóm · mã</th><th>Chỉ báo</th><th>Số phiếu</th><th>Tỷ lệ</th><th>Bỏ qua</th><th>Trống</th><th>Loại khác</th></tr></thead><tbody>')
    for g,k,v,t in tables(r):
        bar=""
        if t["denominator"]>1:bar=f'<div class="bar"><div style="width:{100*t["count"]/t["denominator"]:.3f}%"></div></div>'
        counts=" · ".join(f'{e(x)} = {y}' for x,y in t["counts"].items())
        add(f'<tr data-g="{e(g)}"><td>{e(g)} · {e(k)}</td><td><details><summary>{e(v["label"])}</summary><p>{e(v["domain"])}</p><p>Tử số {e(", ".join(v["positive"]))} trên các mã {e(", ".join(v["valid"]))}.</p><p>{counts}</p></details></td><td>{line(t)}</td><td>{t["percent"]}{bar}</td><td>{t["skipped"]}</td><td>{t["missing"]}</td><td>{t["excluded"]}</td></tr>')
    add('</tbody></table></div></section>')
    for g,group in r["results"].items():
        for pair in group["pairs"].values():
            add(f'<section><h2>{e(g)} · {e(pair["x"])} và {e(pair["y"])} trên cùng phiếu</h2><p>{pair["n"]} phiếu có cả hai mã hợp lệ. Hàng là {e(pair["x"])}, cột là {e(pair["y"])}.</p>')
            add('<div class="scroll"><table><tr><th>Mã</th>'+''.join('<th>'+e(k)+'</th>' for k in d["variables"][pair["y"]]["valid"])+'<th>Tổng</th></tr>')
            for key,vals in pair["matrix"].items():add('<tr><td>'+e(key)+'</td>'+''.join(f'<td>{n}</td>' for n in vals.values())+f'<td>{sum(vals.values())}</td></tr>')
            add('</table></div></section>')
        if "A7" in group:
            a=group["A7"]
            med="không tính được" if a["median"] is None else f'{100*a["median"]:.1f}%'.replace(".",",")
            add(f'<section><h2>{e(g)} · A7</h2><p>Trung vị tỷ lệ trên {a["responses"]} phiếu đủ cặp là {med}. Theo lượt, có {a["done"]}/{a["opportunities"]} lượt đã làm ({a["per_opportunity"]}). Cách tính theo lượt cho phiếu có nhiều lượt trọng số lớn hơn.</p></section>')
    add("""<script>
const q=document.getElementById('search'),g=document.getElementById('group');
function filter(){for(const row of document.querySelectorAll('[data-g]'))row.hidden=!!((g.value&&row.dataset.g!==g.value)||!row.textContent.toLowerCase().includes(q.value.toLowerCase().trim()))}
q.oninput=g.onchange=filter
</script></main></html>""")
    return "".join(parts)

def export(r,path,article=None,checks=None):
    copy=None
    if article and not r["errors"]:
        from survey_article import annotate
        from survey_analysis import digest
        from survey_io import read_file
        plan=json.loads(read_file(checks))
        need(digest(plan)==r["article"]["checks_hash"],"Bảng đối chiếu đã thay đổi.")
        copy=annotate(r,read_file(article),plan)
        r=dict(r,annotated=True)
    path=Path(path).absolute()
    need(".." not in path.parts and not any(p.is_symlink() or getattr(p,"is_junction",lambda:False)() for p in (path,*path.parents)),
         "Chọn thư mục mới, không dùng đường dẫn chuyển hướng.")
    path.mkdir(parents=True,exist_ok=False)
    if copy:(path/"article.html").write_text(copy,encoding="utf8")
    (path/"report.json").write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding="utf8")
    if r["errors"]:
        csv_file(path,"errors.csv",["Nguồn","Nhóm","Dòng","Dòng CSV","Cột","Lỗi"],
                 ([x["source"],x["group"],x["row"],x.get("csv_row",""),x["column"],x["reason"]] for x in r["errors"]))
    else:
        if r.get("warnings"):
            csv_file(path,"warnings.csv",["Nguồn","Nhóm","Dòng","Mã","Cần xác minh","Quyết định","Căn cứ","Người duyệt"],
                     ([r["warning_source"],x["group"],x["row"],x["reason"],quality.NOTES[x["reason"]],"","",""] for x in r["warnings"]))
        csv_file(path,"tables.csv",["Chế độ","Nhóm","Mã","Nội dung","Tử số","Mẫu số","Tỷ lệ","Bỏ qua","Trống","Loại khác","Mã tính","Mã đủ điều kiện"],
                 ([label(r),g,k,v["label"],t["count"],t["denominator"],t["percent"],t["skipped"],t["missing"],t["excluded"],
                   " ".join(v["positive"])," ".join(v["valid"])] for g,k,v,t in tables(r)))
        (path/"writer.md").write_text(author(r),encoding="utf8")
    (path/"index.html").write_text(page(r),encoding="utf8")
