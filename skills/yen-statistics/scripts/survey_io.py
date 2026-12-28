"""Read local UTF-8 CSV and bounded XLSX tables. No links, macros or formula evaluation."""
from datetime import date,timedelta
import csv,io,zipfile,re,posixpath,hashlib,stat
from pathlib import Path
from xml.etree import ElementTree as ET
from survey_plan import need

MAX_BYTES=24000000
def read_file(path):
    f=Path(path).absolute()
    for v in (*reversed(f.parents),f):
        meta=v.lstat()
        need(not v.is_symlink() and not getattr(meta,"st_file_attributes",0)&1024,"Không đọc đường dẫn chuyển hướng.")
    need(stat.S_ISREG(meta.st_mode) and meta.st_nlink==1 and 0<meta.st_size<=MAX_BYTES,"Tệp trống, quá lớn hoặc có liên kết.")
    raw=f.read_bytes()
    need(len(raw)==meta.st_size,"Tệp đang thay đổi.")
    return raw

def sha(raw):return hashlib.sha256(raw).hexdigest()

def table(lines,plan,epoch=None):
    required={plan["id"],*plan["variables"]}
    allowed=required|set(plan["ignored"])
    if plan["instrument"]=="DN-GDCN 2.0":required|={"A7_n","A7_x","HocKy","NamHoc","NgayDau","NgayKS"}
    header=None
    result=[]
    for number,cells in lines:
        if not any(cells):continue
        if header is None:
            need(number<=20,"Cần hàng tiêu đề trong 20 dòng đầu.")
            if plan["id"] not in cells:continue
            header=cells
            names=[h for h in header if h]
            need(len(set(names))==len(names) and required<=set(names)<=allowed,
                 "Thiếu, trùng hoặc thừa tên cột. Đối chiếu với từ điển biến.")
            continue
        need(len(cells)==len(header) and not any(c and not h for h,c in zip(header,cells)),
             "Sai số cột hoặc có giá trị không tiêu đề tại dòng "+str(number))
        record=dict(zip(header,cells))
        active={k:record[k] for k in header if k in required}
        if epoch and plan["instrument"]=="DN-GDCN 2.0":
            for k in ("NgayDau","NgayKS"):
                v=active[k]
                if re.fullmatch("[0-9]{1,6}",v):
                    active[k]=(epoch+timedelta(days=int(v))).isoformat()
                elif re.fullmatch(r"[0-9-]{10}T00:00:00(?:\.0+)?Z?",v):
                    active[k]=v[:10]
        need(all(len(v)<=128 for v in active.values()),
             "Giá trị quá dài tại dòng "+str(number))
        result.append((number,active))
        need(len(result)<=10000,"Tối đa 10.000 phiếu mỗi nhóm.")
    need(result and header is not None,"Không tìm thấy dữ liệu dưới dòng tiêu đề.")
    return result

def csv_rows(raw,plan):
    def records():
        stream=io.StringIO(raw.decode("utf-8-sig"),newline="")
        r=csv.reader(stream,strict=True)
        for row in r:
            need(len(row)<=400,"Quá nhiều cột.")
            yield r.line_num,[s.strip() for s in row]
    try:return table(records(),plan)
    except (csv.Error,UnicodeError) as e:raise ValueError("Cần CSV UTF-8 phân cách bằng dấu phẩy.") from e

def workbook(raw,plan):
    try:
        book=zipfile.ZipFile(io.BytesIO(raw))
        with book:
            files=book.infolist()
            need(len(files)<1500 and len(set(book.namelist()))==len(files)
                 and sum(f.file_size for f in files)<=64000000 and
                 not any(n.lower().endswith("vbaproject.bin") for n in book.namelist()),"Tệp Excel vượt giới hạn hoặc có macro.")
            def xml(name):
                blob=book.read(name)
                need(b"\0" not in blob and b"<!DOCTYPE" not in blob.upper(),"XML không được hỗ trợ.")
                return ET.fromstring(blob)
            rels={e.get("Id"):e.get("Target") for e in xml("xl/_rels/workbook.xml.rels")
                  if e.get("TargetMode")!="External" and e.get("Type","").endswith("/worksheet")}
            props=xml("xl/workbook.xml").find("{*}workbookPr")
            epoch=date(1904,1,1) if props is not None and props.get("date1904") in ("1","true") else date(1899,12,30)
            names={}
            for e in xml("xl/workbook.xml").findall(".//{*}sheet"):
                key=next(v for k,v in e.attrib.items() if k.endswith("}id"))
                title=e.get("name")
                need(title not in names,"Trùng tên trang tính.")
                if key in rels:
                    target=posixpath.normpath(posixpath.join("xl",rels[key])).lstrip("/")
                    need(target.startswith("xl/worksheets/"),"Đường dẫn trang tính không hợp lệ.")
                    names[title]=target
            def text(e):return "".join(v.text or "" for v in e.findall(".//{*}t")).strip()
            shared=[text(e) for e in xml("xl/sharedStrings.xml")] if "xl/sharedStrings.xml" in book.namelist() else []
            def records(path):
                last=width=0
                for row in xml(path).findall(".//{*}sheetData/{*}row"):
                    n=int(row.get("r"))
                    need(last<n<=10030,"Dòng Excel lặp hoặc vượt giới hạn.")
                    last=n
                    values={}
                    for cell in row.findall("{*}c"):
                        ref=cell.get("r","")
                        coord=re.fullmatch("([A-Z]{1,3})([0-9]+)",ref)
                        need(coord and int(coord[2])==n,"Sai địa chỉ ô.")
                        idx=0
                        for c in coord[1]:idx=idx*26+ord(c)-64
                        need(idx<=400 and idx not in values,"Sai số cột hoặc lặp ô.")
                        t=cell.get("t","n")
                        v=cell.findtext("{*}v") or ""
                        if t=="s":
                            need(v.isdigit() and int(v)<len(shared),"Sai mã chuỗi dùng chung.")
                            v=shared[int(v)]
                        if t=="inlineStr":v=text(cell)
                        if t=="n" and re.fullmatch(r"-?\d+\.0+",v):v=v.split(".")[0]
                        if cell.find("{*}f") is not None or t=="e":
                            # A derived column may be deliberately ignored. Never trust its cached value.
                            v="=INVALID"
                        values[idx]=v.strip()
                    if not values:continue
                    if not width and plan["id"] in values.values():width=max(values)
                    if width:need(not any(k>width and v for k,v in values.items()),"Cột ngoài tiêu đề.")
                    yield n,[values.get(k,"") for k in range(1,(width or max(values))+1)]
            return {group:table(records(names[title]),plan,epoch) for group,title in plan["groups"].items()}
    except (KeyError,IndexError,TypeError,StopIteration,RuntimeError,zipfile.BadZipFile,ET.ParseError) as exc:
        raise ValueError("Không đọc được trang tính hoặc cấu trúc XLSX.") from exc


