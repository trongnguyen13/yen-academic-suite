"""Local evidence checks. No network or automatic edits. Python 3.9+."""
import argparse
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
import json
import re
import sys
import unicodedata
from pathlib import Path

OK = "matched"
MISSING = "insufficient"
DIFF = "mismatch"
NOT_FOUND = "not_found"
LABELS = {OK:"Đã đối chiếu", MISSING:"Chưa đủ bằng chứng", DIFF:"Không khớp",
          NOT_FOUND:"Không tìm thấy nguồn"}


def require(condition, error):
    if not condition:
        raise ValueError(error)


def ident(s):
    require(isinstance(s, str) and re.fullmatch("[A-Z][A-Z0-9_-]{1,39}", s), "Mã không hợp lệ.")
    return s


def text(s):
    return isinstance(s, str) and bool(s.strip())


def percent(number):
    s = format(number, "f")
    return (s.rstrip("0").rstrip(".") if "." in s else s).replace(".", ",") + "%"


def ratio(count, total, claimed=None):
    require(type(count) is int and type(total) is int and 0 <= count <= total and 0 < total < 10**15,
            "Cần số đếm nguyên hợp lệ và mẫu số dương.")
    raw = Decimal(count) * 100 / Decimal(total)
    precision = 2
    if claimed is not None:
        require(isinstance(claimed, str) and re.fullmatch(r"\d{1,3}(?:[.,]\d{1,6})?%", claimed),
                "Ghi tỷ lệ dạng 40% hoặc 40,0%.")
        given = Decimal(claimed[:-1].replace(",", "."))
        require(given <= 100, "Tỷ lệ ngoài 0–100%.")
        precision = -given.as_tuple().exponent
    expected = raw.quantize(Decimal(1).scaleb(-precision), rounding=ROUND_HALF_UP)
    result = dict(count=count, total=total, percent=percent(expected), places=precision,
                  limit="Tỷ lệ đơn, không trọng số, làm tròn nửa lên. Chưa xác minh dữ liệu đầu vào.")
    if claimed is not None:
        result.update(claimed=claimed, status=OK if expected == given else DIFF,
                      difference_pp=str(given - expected))
    return result


UNITS={"people":"theo người","selections":"theo lượt chọn"}


def metric(column,option,basis,places=1):
    """Resolve a rate against a statistics result instead of trusting a supplied denominator."""
    require(basis in UNITS and type(places) is int and 0<=places<=6,"Sai đơn vị hoặc quy tắc làm tròn.")
    require(column["type"]=="multiple" and option in column["frequencies"],"Cần cột nhiều lựa chọn và mã phương án.")
    source=column["source"]
    require(isinstance(source,dict) and all(text(source.get(k)) for k in ("project","table","column","plan","instrument","scope")),
            "Thiếu vị trí bảng hoặc mã công cụ.")
    cell=column["frequencies"][option]
    n=cell["count"]
    people=column["denominator"]
    picks=column["selections"]
    valid=column["rows"]["valid"]
    require(type(people) is int and type(picks) is int and people==len(set(valid))==len(valid) and
            all(type(x["count"]) is int and x["count"]==len(set(x["rows"]))==len(x["rows"])
                and set(x["rows"])<=set(valid) and x["denominator"]==people for x in column["frequencies"].values())
            and picks==sum(x["count"] for x in column["frequencies"].values()) and picks>=people,
            "Cột không khớp số người hoặc lượt chọn.")
    total=people if basis=="people" else picks
    require(type(total) is int and total>0,"Không có mẫu số hợp lệ.")
    value=(Decimal(n)*100/total).quantize(Decimal(1).scaleb(-places),rounding=ROUND_HALF_UP)
    pct=format(value,"f").replace(".",",")+"%"
    return dict(source=column["source"],option=option,basis=basis,count=n,total=total,percent=pct,
                places=places,statement=f"{n}/{total} = {pct} {UNITS[basis]}")


def check_metrics(column,option,statement,places=1):
    measures=[metric(column,option,b,places) for b in UNITS]
    expected=". ".join(m["statement"] for m in measures)+"."
    require(isinstance(statement,str) and " ".join(unicodedata.normalize("NFC",statement).split())==expected,
            "Cần đối chiếu lại số liệu, đơn vị và lời diễn giải.")
    return measures


def compare_quote(quoted,excerpt,source):
    if not text(source) or not text(excerpt):
        return MISSING,"unavailable","Thiếu trích đoạn hoặc vị trí."
    q=unicodedata.normalize("NFC",quoted)
    full=unicodedata.normalize("NFC",excerpt)
    if q not in full:
        return DIFF,"different","Khác nguyên văn sau khi chuẩn hóa dạng dấu Unicode NFC."
    match="exact" if quoted in excerpt else "nfc_equivalent"
    positions=[m for m in re.finditer(re.escape(q),full)]
    risks=[]
    for m in positions:
        left,right=full[:m.start()],full[m.end():]
        if ((left and left[-1].isalnum() and q[0].isalnum()) or
                (right and right[0].isalnum() and q[-1].isalnum())):
            risks.append("Cụm trích cắt giữa từ hoặc số.")
        before=re.split(r"[.!?;\n]",left.casefold())[-1]
        if re.search(r"\b(không|chưa|chẳng|khó|chỉ|trừ|ngoại trừ|một số|mọi|tất cả|một phần|hầu hết|trong tuần|trong tháng|năm \d{4}|trước khi|sau khi|ít|không phải|có thể|dự kiến|not|never|only|some|no)\b",before):
            risks.append("Có phủ định, định lượng hoặc giới hạn trước phần được trích.")
        if re.match(r"\s*(?:nhưng|trong (?:tuần|tháng|năm|\d+)|từ năm|đến năm|trước khi|sau khi|trừ|ngoại trừ|chỉ khi|nếu|trong trường hợp|but|except)\b",right.casefold().lstrip(" ,")):
            risks.append("Sau phần trích có điều kiện hoặc ngoại lệ.")
    if len(positions)>1:
        risks.append("Cụm xuất hiện nhiều lần, cần xác định đúng vị trí.")
    if risks:
        return MISSING,match," ".join(dict.fromkeys(risks))
    return OK,match,"Chỉ khớp chữ sau chuẩn hóa NFC. Chưa xác nhận nghĩa."


def audit(data):
    require(isinstance(data, dict) and set(data) == {"mode","project","draft","references","claims"},
            "Thiếu hoặc thừa trường của hồ sơ kiểm chứng.")
    require(data["mode"] in ("simulation","local"), "Sai chế độ.")
    project, draft = ident(data["project"]), ident(data["draft"])
    refs, claims = data["references"], data["claims"]
    require(isinstance(refs,list) and isinstance(claims,list) and claims, "Cần danh mục và ít nhất một mục.")
    inventory = Counter(ident(key) for key in refs)
    used, seen, rows = set(), set(), []
    def add(key, loc, kind, status, finding, action, source=None):
        rows.append(dict(id=key, location=loc, kind=kind, status=status, label=LABELS[status],
                         finding=finding, action=action, source=source))
    for obj in claims:
        require(isinstance(obj,dict), "Mục phải là đối tượng.")
        c = dict(obj)
        key, loc, kind = ident(c.pop("id")), c.pop("location"), c.pop("kind")
        require(text(loc) and key not in seen, "Trùng mã hoặc thiếu vị trí.")
        seen.add(key)
        if kind=="metric":
            column,option,basis=(c.pop(k) for k in ("column","option","basis"))
            statement=c.pop("statement")
            places=c.pop("places",1)
            try:
                expected=metric(column,option,basis,places)
            except (ValueError,KeyError,TypeError):
                require(not c,"Thừa trường trong mục đối chiếu.")
                add(key,loc,kind,MISSING,"Thiếu dữ liệu hợp lệ cho tỷ lệ theo đơn vị.",
                    "Kiểm bảng, nhóm hợp lệ, số lượt và quy tắc làm tròn.")
                continue
            ok=text(statement) and " ".join(unicodedata.normalize("NFC",statement).split())==expected["statement"]
            add(key,loc,kind,OK if ok else DIFF,expected["statement"],
                "Kiểm tra nguồn gốc bảng và ngữ cảnh. Đối chiếu tự động chỉ áp dụng mẫu câu quy định.",expected["source"])
            rows[-1]["metric"]=expected
        elif kind == "ratio":
            total, count, value = c.pop("total"), c.pop("count"), c.pop("claimed")
            weighted, source = c.pop("weighted"), c.pop("source")
            require(type(weighted) is bool and text(value), "Thiếu quy tắc tính hoặc tỷ lệ.")
            if weighted or count is None or total is None or not text(source) or (type(total) is int and total==0):
                add(key,loc,kind,MISSING,"Thiếu căn cứ cho phép tính đơn.",
                    "Bổ sung bảng, mẫu số, số đếm và quy tắc trọng số.",source)
            else:
                if type(count) is int and type(total) is int and not 0 <= count <= total:
                    add(key,loc,kind,DIFF,f"Số đếm {count} không phù hợp mẫu số {total}.",
                        "Kiểm tra nhóm đủ điều kiện và số người trả lời.",source)
                    require(not c, "Thừa trường trong mục đối chiếu.")
                    continue
                try:
                    calc = ratio(count, total, value)
                except ValueError as exc:
                    require(not c,"Thừa trường trong mục đối chiếu.")
                    add(key,loc,kind,DIFF,f"{count}/{total}, bản ghi {value}. {exc}",
                        "Kiểm tra đầu vào và tính lại riêng mục này.",source)
                    continue
                status = calc["status"]
                add(key,loc,kind,status,f"{count}/{total} → {calc['percent']}. Bản ghi {value}.",
                    "Đọc lại bảng và cách làm tròn." if status == DIFF else calc["limit"],source)
        elif kind in ("quote","citation","paraphrase"):
            ref = ident(c.pop("ref"))
            used.add(ref)
            source = c.pop("source",None)
            if kind == "citation":
                status = OK if inventory[ref] == 1 else DIFF
                add(key,loc,kind,status,f"{ref} có {inventory[ref]} mục trong danh mục.",
                    "Chỉ kiểm mã. Xác minh ấn bản và nội dung riêng.",ref)
            elif kind == "paraphrase":
                add(key,loc,kind,MISSING,"Không tự kết luận về diễn giải.",
                    "Đọc đoạn liên quan, so đối tượng, thời điểm và mức khẳng định.",source)
            else:
                quoted, excerpt = c.pop("quoted"), c.pop("excerpt")
                require(text(quoted), "Thiếu lời trích.")
                status,match,reason=compare_quote(quoted,excerpt,source)
                add(key,loc,kind,status,reason,"Đọc ngữ cảnh, kiểm phủ định, thời điểm, phạm vi và đối tượng.",source)
                rows[-1].update(ref=ref,wording=match,meaning="manual_review",quoted=quoted)
                if status==OK:
                    rows[-1]["label"]="Khớp chữ, chờ kiểm nghĩa"
            if kind != "citation" and inventory[ref] != 1:
                add(key,loc,"citation",DIFF,f"{ref} có {inventory[ref]} mục trong danh mục.",
                    "Đối chiếu danh mục gốc.",ref)
        elif kind == "search":
            query, where, outcome = c.pop("query",None), c.pop("where",None), c.pop("outcome")
            require(outcome in ("unavailable","no_match"),"Sai trạng thái nhật ký.")
            status = NOT_FOUND if outcome=="no_match" and text(query) and text(where) else MISSING
            if status==NOT_FOUND:
                finding="Theo nhật ký được cung cấp, chưa thấy kết quả khớp."
                action="Đối chiếu nhật ký và phạm vi đã tìm. Không suy ra nguồn không tồn tại."
            elif outcome=="unavailable":
                finding="Chưa thể tra cứu. Chưa có căn cứ kết luận về nguồn."
                action="Xin tư liệu hoặc chờ đủ quyền và điều kiện tra cứu."
            else:
                finding="Nhật ký thiếu nơi tìm hoặc từ khóa."
                action="Bổ sung thông tin tìm kiếm để đối chiếu."
            add(key,loc,kind,status,finding,action,{"query":query,"where":where})
        else:
            raise ValueError("Loại mục chưa hỗ trợ.")
        require(not c, "Thừa trường trong mục đối chiếu.")
    for ref,n in inventory.items():
        if n>1:
            add(ref,"Danh mục","duplicate",DIFF,f"Có {n} mục cùng mã.","Kiểm tra trùng hoặc nhầm ấn bản.",ref)
        if ref not in used:
            add(ref,"Danh mục","unused",DIFF,"Chưa có điểm dẫn tương ứng trong dữ liệu nhập.",
                "Kiểm lại phạm vi thân bài đã nhập.",ref)
    registry=Path(__file__).resolve().parents[1]/"release.json"
    if not registry.is_file():
        registry=Path(__file__).resolve().parents[3]/"core/release.json"
    version=json.loads(registry.read_bytes())["skills"]["yen-verifier"]["version"]
    for row in rows:
        if row["kind"] in ("citation","ratio") and row["status"]==OK:
            row.update(scope="identifier_only" if row["kind"]=="citation" else "arithmetic_only",meaning="manual_review")
            row["label"]="Khớp mã, chưa xác thực nguồn" if row["kind"]=="citation" else "Đúng phép tính, chưa xác nhận đơn vị"
    return {"version":version,"complete":not any(r["status"]!=OK or r.get("meaning") for r in rows),"manual_review":[r["id"] for r in rows if r.get("meaning")=="manual_review"],
            "can_publish":False,"mode":data["mode"],"project":project,"draft":draft,
            "rows":rows,"counts":dict(Counter(r["status"] for r in rows)),
            "exceptions":[r["id"] for r in rows if r["status"] != OK],
            "limit":"Chỉ đối chiếu dữ liệu đã nhập. Không tìm mạng hoặc tự phê duyệt bản thảo."}


def demo():
    return audit({"mode":"simulation","project":"EXAMPLE","draft":"D03","references":["TL01","TL02"],
        "claims":[{"id":"SO01","location":"Bảng A","kind":"ratio","count":8,"total":20,
                  "weighted":False,"claimed":"45%","source":"Bảng A giả lập, dòng Có"},
                  {"id":"TR01","location":"Đoạn 1","kind":"quote","ref":"TL01",
                   "quoted":"đã trao đổi","excerpt":"Giáo viên đã trao đổi với gia đình.","source":"Mẫu TL01, dòng 1"},
                  {"id":"TR02","location":"Đoạn 2","kind":"paraphrase","ref":"TL01"},
                  {"id":"NS01","location":"Đoạn 3","kind":"search","where":"Danh sách giả lập A",
                   "query":"Tài liệu thử số 3","outcome":"no_match"}]})


if __name__=="__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    parser=argparse.ArgumentParser(description=__doc__)
    cmds=parser.add_subparsers(dest="op", required=True)
    cmds.add_parser("audit")
    cmds.add_parser("demo")
    p=cmds.add_parser("ratio")
    p.add_argument("count",type=int)
    p.add_argument("total",type=int)
    p.add_argument("claimed",nargs="?")
    args=parser.parse_args()
    try:
        if args.op=="ratio":
            result=ratio(args.count,args.total,args.claimed)
        elif args.op=="demo":
            result=demo()
        else:
            result=audit(json.loads(sys.stdin.buffer.read().decode("utf-8-sig")))
        print(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False))
    except (ValueError,TypeError,KeyError) as exc:
        parser.error(str(exc))
