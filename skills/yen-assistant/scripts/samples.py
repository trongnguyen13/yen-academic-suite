"""Local, owner-mediated writing sample library. All mutations use preview + confirmation."""
import json
import os
import re
import sys
from datetime import date
from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import BadZipFile
from xml.etree.ElementTree import ParseError

import personalize as pp
from style_guard import sketch, overlaps, check
from maintenance import exclusive, safe, sha
from portable import encode, exclusive_write
from style_signals import GENRES, PARTS, RULES, compare, extract, fingerprint, measure, need

READ = {"guard","list","inspect","compare","history","diff","validate"}
WRITE = {"rebind","recover","refresh","add","forget","apply","restore","rate"}
BLOCKED = {"coauthor","edited","ai","unknown"}
KEYS = {"rebind":set(),"recover":set(),"refresh":{"id","file"},"guard":{"source","draft","anchors","ratio"},"list":set(), "inspect":{"id"}, "compare":{"genre","part"}, "add":{"id","work","genre","part","source","file","retain","use"},
        "forget":{"id"}, "apply":{"genre","part","code","wording","replace"},
        "restore":{"version"}, "history":set(), "diff":{"version"},
        "validate":{"id","draft"}, "rate":{"id","draft","rating","reason"}}
SCOPE = "Chỉ khi phù hợp với yêu cầu và thể lệ."
MAX_CATALOG = 4*1024**2


def ident(value):
    need(isinstance(value,str) and re.fullmatch("[A-Z][A-Z0-9]{1,15}",value) and
         not re.fullmatch("CON|PRN|AUX|NUL|COM[0-9]|LPT[0-9]",value),"Dùng mã vô danh, ví dụ M01.")
    return value


def one_file(name,rejected=None):
    need(isinstance(name,str) and name)
    f=Path(name).absolute()
    need(not str(f).startswith(("//","\\\\")) and f.suffix.lower() in (".txt",".md",".docx"),
         "Cần tệp cục bộ TXT, MD hoặc DOCX sạch.")
    need(f.resolve()==f,"Cần đường dẫn đầy đủ, không dùng tên rút gọn 8.3 hoặc đường dẫn chuyển hướng.")
    need(safe(f).is_file() and f.stat().st_nlink==1 and 0<f.stat().st_size<=16*1024**2,
         "Cần tệp thông thường tối đa 16 MiB.")
    with f.open("rb") as stream:
        data=stream.read(16*1024**2+1)
    need(data and len(data)<=16*1024**2,"Không đọc được tệp.")
    return extract(data,f.suffix.lower(),rejected)


def replace_file(path,data,before,limit=pp.MAX):
    need(len(data)<=limit)
    pp.checked_directory(path.parent).mkdir(parents=True,exist_ok=True,mode=0o700)
    with NamedTemporaryFile(dir=path.parent,delete=False) as stream:
        tmp=Path(stream.name)
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
    try:
        need(pp.read_file(path,limit)==before,"Tệp đã thay đổi. Xem trước lại.")
        tmp.replace(path)
        need(pp.read_file(path,limit)==data,"Không xác minh được tệp.")
    finally:
        tmp.unlink(missing_ok=True)


def profile_rules(data):
    rows={}
    for line in data.decode("utf-8-sig").splitlines():
        fields=[x.strip() for x in line.strip("| ").split("|")]
        if len(fields)==5 and re.fullmatch(r"VP\d+",fields[0]):
            need(fields[0] not in rows,"Trùng mã VP trong hồ sơ. Cần chủ hồ sơ đối chiếu.")
            rows[fields[0]]=fields[3:]
    return rows


def differences(before,after):
    a,b=profile_rules(before),profile_rules(after)
    return {k:{"old":a.get(k),"new":b.get(k)} for k in sorted(a.keys()|b.keys()) if a.get(k)!=b.get(k)}


def public_stats(stats):
    return {k:v for k,v in stats.items() if k!="spans"}


def overview(stats):
    return {k:stats[k] for k in ("sentences","units","median","counts")}


class Library:
    def __init__(self,home,req):
        self.profile=pp.layout(home)
        need(self.profile.name=="profile","Cần chuyển vị trí hồ sơ trước khi dùng thư viện bài mẫu.")
        need(req.get("access")=="owner" and req.get("private") is True and pp.owner(self.profile,req),
             "Chỉ chính chủ trên tài khoản riêng được quản lý mẫu.")
        self.binding=pp.binding(self.profile)
        self.app=self.profile.parent
        self.root=pp.checked_directory(self.app/"samples")
        self.index=self.root/"catalog.json"
        self.style=self.profile/pp.FILES["style"]
        self.history=pp.checked_directory(pp.checked_directory(self.app/"backups")/"profile-history")
        self.raw=pp.read_file(self.index,MAX_CATALOG)
        self.db=json.loads(self.raw) if self.raw else dict(schema=1,owner=self.binding,items={},ratings=[])
        self.rebinding=req["action"]=="rebind"
        need(self.db["schema"]==1 and (self.db["owner"]==self.binding or self.rebinding),
             "Thư viện gắn với hồ sơ khác. Không tự nhận thư viện.")
        self.items=self.db["items"]
        for k,v in self.items.items():
            ident(k)
            ident(v["work"])
            need(v["genre"] in GENRES and v["part"] in PARTS and v["source"] in BLOCKED|{"author","excerpt"}
                 and v["use"] in ("learn","holdout","excluded"))
        self.token=[self.binding,sha(self.raw)]
        self.pending=self.history/"pending.record"
        if self.pending.exists() and req["action"] not in ("recover","rebind"):
            raise ValueError("Cần kiểm tra giao dịch dở dang bằng recover.")
        self.lineage=self.db.get("lineage",self.db["owner"])

    def rebind(self,r):
        # Proof must come from the same archived file on this machine, not an alias alone.
        import platform
        from profile_migration import snapshot
        need(self.db["owner"]!=self.binding and self.raw,"Thư viện đã liên kết hoặc chưa có dữ liệu.")
        files=snapshot(self.profile,r["alias"],False)
        for old in self.history.parent.glob("before-restore-*"):
            if not re.fullmatch("before-restore-[a-f0-9]{64}",old.name):continue
            pp.checked_directory(old)
            marker=old/"profile.json"
            if not safe(marker).is_file():continue
            raw=pp.read_file(marker,4096)
            stat=marker.stat()
            proof=pp.digest([str(self.profile),platform.node(),stat.st_dev,stat.st_ino,json.loads(raw)])
            if proof==self.db["owner"]:
                need(snapshot(old,r["alias"],False)==files,"Bản sao không khớp hồ sơ.")
                self.token.append([proof,old.name,{k:sha(v) for k,v in files.items()}])
                for k,v in self.items.items():
                    if v["use"]!="excluded":self.read_stats(k)
                self.db.update(owner=self.binding,lineage=self.lineage)
                return dict(relink=True,items=len(self.items),archive=old.name,profile_unchanged=True),self.save
        raise ValueError("Không tìm được bằng chứng liên kết của chính chủ. Giữ nguyên thư viện.")

    def recover(self,r):
        data=pp.read_file(self.pending,MAX_CATALOG)
        need(data,"Không có giao dịch chờ.")
        record=json.loads(data)
        need(record["owner"]==self.lineage)
        current=sha(pp.read_file(self.style))
        done=current==record["after_hash"]
        need(done or current==sha(record["before"].encode()),"Tệp đã đổi. Cần kiểm tra thủ công.")
        version=sha(data)
        dest=self.version_path(version)
        need(not dest.exists())
        def write():
            need(pp.read_file(self.pending,MAX_CATALOG)==data and sha(pp.read_file(self.style))==current)
            if done:self.pending.rename(dest)
            else:self.pending.unlink()
        return dict(version=version,operation="finish" if done else "cancel",profile_unchanged=True),write

    def near(self,signature,skip=None):
        matches=[]
        missing=[]
        for k,v in self.items.items():
            if k==skip or v["use"]=="excluded":continue
            item=self.read_stats(k)
            if "spans" not in item:missing.append(k)
            elif overlaps(signature,item["spans"]):matches.append(k)
        return matches,missing

    def refresh(self,r):
        k=ident(r["id"])
        v=self.items[k]
        old=self.read_stats(k)
        text=one_file(r["file"])
        need("spans" not in old and sha(text.encode())==v["text"],"Cần bản cũ trùng nội dung đã lưu.")
        stats=measure(text,v["part"])
        stats["spans"]=sketch(text)
        payload=encode(stats)
        matches,_=self.near(stats["spans"],k)
        need(not matches,"Trùng gần với "+", ".join(matches)+". Hãy đối chiếu trước khi giữ một bản.")
        path=self.file(k)
        previous=pp.read_file(path)
        dest=self.file(k).with_name(k+"-931.json")
        need(not safe(dest).exists())
        v.update(analysis=sha(payload),revision=931,positive=[c for c,n in stats["counts"].items() if n])
        self.token.append(v)
        def write():
            exclusive_write(dest,payload)
            try:self.save()
            except BaseException:
                if pp.read_file(self.index,MAX_CATALOG)==self.raw:dest.unlink()
                raise
            if pp.read_file(path)==previous:path.unlink()
        return dict(id=k,updated=True,stats=public_stats(stats)),write


    def file(self,k,original=False,removed=None):
        extra="-931" if (removed or self.items.get(k,{})).get("revision")==931 else ""
        return pp.checked_directory(self.root/("originals" if original else "analysis"))/(ident(k)+(".txt" if original else extra+".json"))

    def read_stats(self,k):
        v=self.items[k]
        need(v["source"] not in BLOCKED and v["use"]!="excluded")
        raw=pp.read_file(self.file(k))
        need(raw and sha(raw)==v["analysis"],"Phân tích đã thay đổi. Dừng đối chiếu.")
        self.token.append(sha(raw))
        return json.loads(raw)

    def save(self):
        replace_file(self.index,encode(self.db),self.raw,MAX_CATALOG)

    def add(self,r):
        k,work=ident(r["id"]),ident(r["work"])
        need(k not in self.items and k not in self.db.get("retired",[]) and len(self.items)<500,"Mã đã có hoặc thư viện đã đầy.")
        source=r["source"]
        need(source in BLOCKED|{"author","excerpt"} and r["genre"] in GENRES and r["part"] in PARTS)
        v={x:r[x] for x in ("work","source","genre","part")}
        if source in BLOCKED:
            need("file" not in r and not r.get("retain"),"Chỉ ghi mã loại trừ. Không gửi văn bản chưa rõ tác giả.")
            v.update(use="excluded",retain=False)
            self.items[k]=v
            return dict(id=k,**v),self.save
        need(r["use"] in ("learn","holdout") and type(r["retain"]) is bool)
        rejected=[]
        text=one_file(r["file"],rejected)
        fp=fingerprint(text)
        for item in self.items.values():
            if item["use"]!="excluded":
                need(item["work"]!=work and item["fingerprint"]!=fp,"Trùng công trình hoặc văn bản. Mỗi công trình chỉ có một mẫu.")
        stats=measure(text,v["part"])
        stats["spans"]=sketch(text)
        matches,missing=self.near(stats["spans"])
        need(not matches,"Trùng gần với "+", ".join(matches)+". Đối chiếu bản gốc, chỉ giữ một bản của công trình.")
        need(not missing,"Cần chạy refresh cho mẫu cũ "+", ".join(missing)+" trước khi so trùng.")
        payload=encode(stats)
        v["positive"]=[c for c,n in stats["counts"].items() if n]
        v.update(use=r["use"],retain=r["retain"],fingerprint=fp,analysis=sha(payload),text=sha(text.encode()))
        self.items[k]=v
        self.token.append(v)
        files={self.file(k):payload}
        if v["retain"]:
            files[self.file(k,True)]=text.encode()
        for path in files:
            need(not safe(path).exists(),"Còn tệp cùng mã. Dừng ghi.")
        def write():
            created=[]
            try:
                for path,content in files.items():
                    path.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
                    exclusive_write(path,content)
                    created.append(path)
                self.save()
            except BaseException:
                if pp.read_file(self.index,MAX_CATALOG)==self.raw:
                    for path in created:
                        if pp.read_file(path,MAX_CATALOG)==files[path]:
                            path.unlink()
                raise
        return dict(id=k,work=work,use=v["use"],source=source,genre=v["genre"],part=v["part"],
                    normalized_copy=v["retain"],stats=public_stats(stats),filtered=rejected),write

    def forget(self,r):
        k=ident(r["id"])
        v=self.items.pop(k)
        self.db.setdefault("retired",[]).append(k)
        files=[]
        if v["use"]!="excluded":
            self.read_removed(k,v,files)
        self.db["ratings"]=[x for x in self.db["ratings"] if x["id"]!=k]
        def write():
            for path,checksum in files:
                need(sha(pp.read_file(path,MAX_CATALOG))==checksum)
                path.unlink()
            self.save()
        return dict(id=k,files=len(files),profile_unchanged=True),write

    def read_removed(self,k,v,files):
        for original,key in [(False,"analysis"),(True,"text")]:
            if original and not v["retain"]:
                continue
            path=self.file(k,original,v)
            blob=pp.read_file(path,MAX_CATALOG)
            if blob:
                need(sha(blob)==v[key],"Tệp đã đổi. Không xóa.")
                files.append((path,v[key]))
                self.token.append(v[key])

    def inspect(self,r):
        k=ident(r["id"])
        return dict(id=k,stats=public_stats(self.read_stats(k))),None

    def cohort(self,r):
        genre,part=r["genre"],r["part"]
        need(genre in GENRES and part in PARTS)
        records={k:self.read_stats(k) for k,v in sorted(self.items.items())
                 if v["use"]=="learn" and v["genre"]==genre and v["part"]==part}
        return dict(genre=genre,part=part,works=len(records),excluded_from_group=len(self.items)-len(records),
                    structure={k:x.get("structure") for k,x in records.items()},
                    refresh_required=[k for k,x in records.items() if "spans" not in x],
                    signals=compare(records))

    def version_path(self,version):
        need(isinstance(version,str) and re.fullmatch("[a-f0-9]{64}",version))
        return self.history/(version+".json")

    def version(self,version):
        raw=pp.read_file(self.version_path(version),MAX_CATALOG)
        need(raw and sha(raw)==version,"Không xác minh được phiên bản.")
        obj=json.loads(raw)
        need(obj["owner"]==self.lineage)
        return obj

    def evolve(self,r,old):
        cohort=self.cohort(r)
        need(not cohort["refresh_required"],"Cần cập nhật phân tích cũ bằng refresh.")
        code=r["code"]
        signal=cohort["signals"][code]
        need(signal["proposal"],"Chưa có đủ căn cứ lặp lại để đề nghị lưu.")
        rule=r.get("wording",signal["proposal"])
        need(isinstance(rule,str) and 12<=len(rule)<=230 and rule.strip()==rule
             and re.fullmatch(r"[\w ,.–…()‘’\-]+",rule) and len(rule.split())>=4,
             "Chỉ nhập quy ước văn phong ngắn đã rà, không nhập trích đoạn.")
        scope=GENRES[r["genre"]]+" · "+PARTS[r["part"]]+". "+SCOPE
        index=list(GENRES).index(r["genre"])*1000+list(PARTS).index(r["part"])*100+list(RULES).index(code)
        key="VP"+str(93000+index)
        active=profile_rules(old)
        replacing=key in active
        need(not replacing or r.get("replace")==key,"Đã có quy ước. Xem đối chiếu và xác nhận đúng mã cần thay.")
        need(replacing or "replace" not in r)
        need(not any(rule.casefold()==v[0].casefold() and scope==v[1] for v in active.values()),"Quy ước đã có.")
        row=" | ".join([key,date.today().isoformat(),"Mẫu "+code,rule,scope])
        if replacing:
            lines=old.decode("utf8").splitlines(keepends=True)
            matches=[n for n,line in enumerate(lines) if line.startswith(key+" | ") and line.split(" | ")[2]=="Mẫu "+code]
            need(len(matches)==1,"Mã của quy ước khác. Không thay thế.")
            lines[matches[0]]=row+"\n"
            new="".join(lines).encode()
        else:
            new=old+(b"\n" if old and not old.endswith(b"\n") else b"")+row.encode()+b"\n"
        return new,dict(code=code,scope=scope,observed=signal["observed"],eligible=signal["eligible"],
                        examples=signal["examples"],no_match=signal["no_match"])

    def change_style(self,r):
        old=pp.read_file(self.style)
        action=r["action"]
        if action=="apply":
            new,evidence=self.evolve(r,old)
        else:
            record=self.version(r["version"])
            new=record["before"].encode()
            need(sha(old)==record["after_hash"],"Có thay đổi mới hơn. Đối chiếu phiên bản trước khi khôi phục.")
            evidence={"restore":r["version"]}
        need(new!=old and len(new)<=pp.MAX)
        sequence=sum(1 for _ in self.history.glob("*.json"))+1
        obj=dict(owner=self.lineage,action=action,sequence=sequence,date=date.today().isoformat(),before=old.decode("utf8"),
                 after_hash=sha(new),changes=differences(old,new),evidence=evidence)
        snapshot=encode(obj)
        version=sha(snapshot)
        dest=self.version_path(version)
        self.token.append(version)
        def write():
            self.history.mkdir(mode=0o700,parents=True,exist_ok=True)
            need(not dest.exists() and not self.pending.exists())
            exclusive_write(self.pending,snapshot)
            try:
                need(pp.read_file(self.pending,MAX_CATALOG)==snapshot)
                if new:
                    replace_file(self.style,new,old)
                else:
                    need(pp.read_file(self.style)==old)
                    self.style.unlink()
                need(pp.read_file(self.style)==new)
                self.pending.rename(dest)
            except BaseException:
                if pp.read_file(self.style)==old and pp.read_file(self.pending,MAX_CATALOG)==snapshot:
                    self.pending.unlink()
                raise
        return dict(version=version,changes=obj["changes"],evidence=evidence,style_only=True),write

    def validate(self,r):
        k=ident(r["id"])
        v=self.items[k]
        need(v["use"]=="holdout","Cần một mẫu độc lập dành riêng để đối chiếu.")
        text=one_file(r["draft"])
        fp=fingerprint(text)
        need(all(x.get("fingerprint")!=fp for x in self.items.values()),"Bản thử trùng mẫu.")
        matches,missing=self.near(sketch(text))
        original=self.read_stats(k)
        draft=measure(text,v["part"])
        result=dict(near_duplicates=matches,refresh_required=missing,blocked=bool(matches or missing),
                    comparison=dict(reference=original.get("structure"),draft=draft["structure"]),id=k,part=v["part"],genre=v["genre"],reference=overview(original),draft=overview(draft),
                    median_delta=draft["median"]-original["median"],
                    rates_per_10={code:[round(10*x["counts"][code]/x["sentences"],2) for x in (original,draft)]
                                  for code in original["counts"]},requires_author=True)
        if r["action"]=="validate":
            return result,None
        need(not result["blocked"],"Bản thử gần trùng hoặc chưa đủ dữ liệu đối chiếu.")
        need(r["rating"] in ("matches","revise","uncertain","drop"))
        reason=r.get("reason","unspecified")
        need(reason in ("unspecified","meaning","rhythm","repetition","argument","scope","naturalness","evidence"))
        vote=dict(id=k,draft=fp,style=sha(pp.read_file(self.style)),rating=r["rating"],reason=reason)
        previous=next((v for v in reversed(self.db["ratings"]) if all(v[x]==vote[x] for x in ("id","draft","style"))),None)
        need(not previous or (previous["rating"],previous.get("reason","unspecified"))!=(vote["rating"],reason))
        vote["date"]=date.today().isoformat()
        self.db["ratings"].append(vote)
        self.token.append(vote)
        return dict(result,rating=r["rating"],reason=reason,prior=previous,profile_unchanged=True),self.save

    def plan(self,r):
        a=r["action"]
        if a=="guard":
            anchors=r.get("anchors",[])
            need(isinstance(anchors,list) and all(isinstance(x,str) and x.strip() for x in anchors))
            dropped=[]
            report=check(one_file(r["source"],dropped),one_file(r["draft"],dropped),anchors,r.get("ratio"))
            if dropped:
                report["flags"].append("filtered_content")
                report["hold_for_revision"]=True
            return report,None
        if a=="list":
            votes=self.db["ratings"]
            last={(x["id"],x["draft"],x["style"]):i for i,x in enumerate(votes)}
            timeline=[dict(x,sequence=i+1,current=last[x["id"],x["draft"],x["style"]]==i) for i,x in enumerate(votes)]
            return dict(items={k:{n:v[n] for n in ("work","genre","part","use","source","retain")}
                               for k,v in self.items.items()},feedback=[dict(id=v["id"],rating=v["rating"])
                               for v in timeline if v["current"]],feedback_history=timeline),None
        if a in ("add","forget","inspect","rebind","recover","refresh"):
            return getattr(self,a)(r)
        if a=="compare":
            return dict(self.cohort(r),existing=profile_rules(pp.read_file(self.style))),None
        if a in ("apply","restore"):
            return self.change_style(r)
        if a=="history":
            results=[]
            for path in sorted(self.history.glob("*.json"),key=lambda x:x.stat().st_mtime_ns,reverse=True):
                v=self.version(path.stem)
                results.append(dict(version=path.stem,action=v["action"],sequence=v["sequence"],date=v["date"],keys=list(v["changes"]),
                                    restorable=sha(pp.read_file(self.style))==v["after_hash"]))
            return dict(versions=sorted(results,key=lambda x:x["sequence"],reverse=True)),None
        if a=="diff":
            v=self.version(r["version"])
            return dict(changes=v["changes"],evidence=v["evidence"],
                        versus_current=differences(v["before"].encode(),pp.read_file(self.style))),None
        return self.validate(r)


def run(home,r):
    a=r["action"]
    need(a in READ|WRITE and set(r)<=KEYS[a]|{"action","access","alias","private","approve","consent"})
    def preview():
        lib=Library(home,r)
        result,write=lib.plan(r)
        basis={k:v for k,v in r.items() if k not in ("approve","consent")}
        return result,write,pp.digest([basis,lib.token,result])
    result,write,token=preview()
    if "approve" not in r and "consent" not in r:
        return dict(result,saved=False,**({"preview":token} if write else {}))
    need(write and r.get("consent") is True and r.get("approve")==token,"Cần duyệt đúng bản xem trước.")
    lib=Library(home,r)
    with exclusive(lib.app),exclusive(lib.profile):
        result,write,again=preview()
        need(again==token,"Dữ liệu vừa thay đổi. Xem trước lại.")
        write()
    return dict(result,saved=True)


if __name__=="__main__":
    try:
        raw=sys.stdin.buffer.read(16385)
        need(len(raw)<=16384)
        query=json.loads(raw.decode("utf-8-sig"))
        need(isinstance(query,dict))
        print(json.dumps(run(Path.home().resolve(),query),ensure_ascii=False,indent=2))
    except (OSError,RuntimeError,ValueError,KeyError,TypeError,IndexError,BadZipFile,ParseError) as err:
        sys.exit(str(err) if type(err)==ValueError and str(err).startswith(("Cần ","Trùng ","Đã ","Chỉ ","Tệp ","Hãy ","Chưa ","Bản ","Có ","Thư ","Quy ","Không ")) else "Không xử lý được mẫu. Kiểm tra quyền, định dạng và phiên bản.")
