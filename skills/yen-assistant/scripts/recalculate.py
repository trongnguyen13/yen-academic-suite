"""Re-run simple unweighted frequency ratios from local, coded CSV files."""
from pathlib import Path
import csv
import io
import yencore as core

need=core.require

def check(folder,s,packet,flags):
    need(isinstance(packet,dict) and set(packet)=={"table","series"},"Cần bảng và danh sách phép tính.")
    n=packet["table"]
    nodes=s["nodes"]
    t=nodes[n]
    need(t["kind"]=="table" and all(p not in flags for p in t["parents"]),
         "Rà lại dữ liệu và thang đo trước khi tính.")
    rows=packet["series"]
    need(isinstance(rows,list) and len(rows)==len(t["parents"]),"Tính đủ từng cột nguồn của bảng.")
    results={}
    for spec in rows:
        need(isinstance(spec,dict) and set(spec)=={"data","positive","eligible","excluded","count","total"},
             "Cần quy tắc mã, tử số và mẫu số đối chiếu.")
        key=spec["data"]
        need(key in t["parents"] and key not in results,"Cột ngoài bảng hoặc lặp.")
        d=nodes[key]
        need(Path(d["file"]).suffix.lower()==".csv","Chỉ tính trực tiếp trên CSV đã mã hóa.")
        raw=core.read_regular(folder/"assets"/d["file"],64*1024*1024)
        need(core.digest(raw)==d["sha256"],"Tệp đã đổi, cần đăng ký lại.")
        for field in ("positive","eligible","excluded"):
            codes=spec[field]
            need(isinstance(codes,list) and all(isinstance(x,str) and x==x.strip() for x in codes)
                 and len(codes)==len(set(codes)),"Danh sách mã trùng hoặc không hợp lệ.")
        positive,eligible,excluded=(set(spec[x]) for x in ("positive","eligible","excluded"))
        need(positive and positive<=eligible and "" not in eligible and not eligible&excluded,
             "Mã được tính phải thuộc mẫu số. Không tính ô trống hoặc mã loại.")
        try:
            reader=csv.DictReader(io.StringIO(raw.decode("utf-8-sig"),newline=""),strict=True)
            cols=reader.fieldnames
            need(cols and d["column"] in cols and len(set(cols))==len(cols),"Thiếu hoặc lặp tên cột.")
            num=den=skipped=0
            for row in reader:
                need(None not in row and None not in row.values(),"Dòng CSV thiếu hoặc thừa cột.")
                val=row[d["column"]].strip()
                need(val in eligible or val in excluded,"Còn mã chưa phân loại, dừng tính.")
                num+=val in positive
                den+=val in eligible
                skipped+=val in excluded
        except csv.Error as exc:
            raise ValueError("CSV không hợp lệ.") from exc
        need(den>0 and type(spec["count"]) is int and type(spec["total"]) is int and
             (num,den)==(spec["count"],spec["total"]),key+" không khớp tử số, mẫu số hoặc mẫu rỗng.")
        results[key]=dict(spec,skipped=skipped,column=d["column"],sha256=d["sha256"],
                          instrument=d["instrument"],revision=d["revision"])
    return dict(table=n,rule=t["basis"],series=results,revision=s["revision"])
