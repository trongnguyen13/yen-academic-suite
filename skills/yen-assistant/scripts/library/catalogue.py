"""One explicit project per call, no directory discovery, no cross-project queries."""
import hashlib,io,json,re,sqlite3,sys,subprocess,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from zotero import fold,require,pull,LocalHTTP
from ranking import scope,expand,stance,unit,numbers
from meaning import assess
HERE=Path(__file__).resolve().parent
def digest(raw): return hashlib.sha256(raw).hexdigest()
def pdf_worker():
    wheel=HERE/'pypdf-6.8.0-py3-none-any.whl'
    require(digest(wheel.read_bytes())=='2a025080a8dd73f48123c89c57174a5ff3806c71763ee4e49572dc90454943c7')
    sys.path.insert(0,str(wheel))
    from pypdf import PdfReader
    pdf=PdfReader(io.BytesIO(sys.stdin.buffer.read()),strict=True)
    require(not pdf.is_encrypted and 0<len(pdf.pages)<=300)
    pages=[]
    for i,page in enumerate(pdf.pages,1):
        text=' '.join((page.extract_text() or '').split())
        require(len(text)<=80000)
        if text:pages.append((i,text))
    require(sum(len(s) for i,s in pages)<=3000000)
    print(json.dumps(pages))
def local(path):
    p=Path(path)
    require(p.is_absolute() and not str(p).startswith(('\\\\','//')) and p.resolve()==p and not p.is_symlink() and p.is_file() and p.suffix.lower()=='.pdf','path')
    require(0<p.stat().st_size<=20_000_000,'size')
    b=p.read_bytes()
    require(b.startswith(b'%PDF-'),'not_pdf')
    return b
def intake(path):
    raw=local(path)
    p=subprocess.run([sys.executable,'-B','-X','utf8',str(Path(__file__).resolve())],input=raw,capture_output=True,timeout=35)
    require(p.returncode==0,'pdf_unreadable')
    rows=json.loads(p.stdout)
    require(rows,'manual_ocr')
    return digest(raw),rows
def query(q,base=None,transport=None):
    op=q['op'];pr=q['project']
    require(re.fullmatch('[A-Z][A-Z0-9]{2,15}',pr) and q.get('allow') is True,'consent')
    if op=='correlation':
        require(q['sign'] in [-1,1] and q['x'].strip() and q['y'].strip())
        return dict(flags=assess(q['text'],q['x'],q['y'],q['sign']),can_cite=False)
    if op=='zotero':
        def permit():require(q.get('allow_metadata') is True,'metadata_scope')
        v,rows,ignored=pull(transport or LocalHTTP().get,q['collection'],q['server'],permit)
        return dict(version=v,metadata=rows,ignored=ignored,can_cite=False)
    require(op in ['preview','add','search','revoke','check'],'operation')
    if op in ('preview','add'):
        h,pages=intake(q['path'])
        if op=='preview':return dict(sha256=h,pages_with_text=len(pages),sample_page=pages[0][0],sample=pages[0][1][:240],can_cite=False)
        require(q['sha256']==h and q['confirm_store'] is True,'changed')
    root=base or Path.home().resolve()/'.yen-academic'/'library'
    require(root.resolve()==root and not root.is_symlink(),'root')
    root.mkdir(parents=True,exist_ok=True)
    path=root/(pr+'.sqlite3')
    require(path.resolve()==path and not path.is_symlink(),'path')
    db=sqlite3.connect(path)
    try:
        with db:
            db.executescript("""PRAGMA secure_delete=ON;
            CREATE TABLE IF NOT EXISTS sources(id TEXT PRIMARY KEY, file TEXT UNIQUE, stamp TEXT UNIQUE,title TEXT);
            CREATE TABLE IF NOT EXISTS pages(src TEXT,page INTEGER,body TEXT,words TEXT,PRIMARY KEY(src,page));
            CREATE TABLE IF NOT EXISTS terms(word TEXT,src TEXT,page INTEGER,PRIMARY KEY(word,src,page));""")
            if op!='search':
                key=q['id'];require(re.fullmatch('[A-Z0-9_-]{1,36}',key),'id')
            if op=='add':
                title=q['title'].strip()
                require(0<len(title)<=500 and digest(local(q['path']))==h,'changed')
                db.execute('INSERT INTO sources VALUES (?,?,?,?)',(key,q['path'],h,title))
                for i,s in pages:
                    f=fold(s)
                    db.execute('INSERT INTO pages VALUES (?,?,?,?)',(key,i,s,f))
                    db.executemany('INSERT INTO terms VALUES (?,?,?)',((w,key,i) for w in set(re.findall(r'\w+',f))))
                return dict(saved=key,pages_with_text=len(pages),can_cite=False)
            if op=='revoke':
                for table,col in [('terms','src'),('pages','src'),('sources','id')]:
                    db.execute('DELETE FROM '+table+' WHERE '+col+'=?',(key,))
                if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='zmeta'").fetchone():
                    for scope_id,raw in db.execute('SELECT scope,payload FROM zmeta').fetchall():
                        obj=json.loads(raw)
                        if obj['pdf'].pop(key,None):
                            db.execute('UPDATE zmeta SET payload=? WHERE scope=?',(json.dumps(obj),scope_id))
                return dict(removed=key,original_untouched=True)
            def current(file,stamp):
                try:return digest(local(file))==stamp
                except (ValueError,OSError):return False
            if op=='check':
                a=db.execute('SELECT file,stamp,body FROM sources JOIN pages ON id=src WHERE id=? AND page=?',(key,q['page'])).fetchone()
                require(a and a[1]==q['sha256'] and current(*a[:2]),'stale_or_denied')
                t=' '.join(q['quote'].split())
                require(len(t)>=8,'quote_too_short')
                return dict(exact_text=t in a[2],id=key,page=q['page'],sha256=a[1],can_cite=False)
            s,amb=expand(q['query'])
            require(not amb,'ambiguous')
            target=fold(s);tokens=sorted(set(re.findall(r'\w+',target)))
            require(0<len(tokens)<=40,'terms')
            sql='''SELECT id,file,stamp,title,p.page,body,words,rank FROM
              (SELECT src,page,count(*) rank FROM terms WHERE word IN ('''+','.join('?' for _ in tokens)+''')
              GROUP BY src,page ORDER BY rank DESC,src,page LIMIT 200) t
              JOIN pages p ON t.src=p.src AND t.page=p.page JOIN sources ON p.src=id'''
            hits=[];fresh={};skipped=set()
            for k,file,sha,title,i,body,f,r in db.execute(sql,tokens):
                if k not in fresh:fresh[k]=current(file,sha)
                if not fresh[k]:skipped.add(k);continue
                if any(a!=None and b!=None and a!=b for a,b in zip(scope(target),scope(f))):continue
                pos=f.find(target)
                score=r+3*(pos>=0)+int(bool(numbers(body,unit(target))))
                start=max(0,(pos if pos>=0 else min(f.find(w) for w in tokens if w in f))-150)
                hits.append(dict(score=score,id=k,sha256=sha,page=i,title=title,excerpt=body[start:start+420],stance_hint=stance(f),can_cite=False))
            return dict(candidates=sorted(hits,key=lambda x:(-x['score'],x['id'],x['page']))[:10],stale=sorted(skipped),can_cite=False)
    finally:db.close()
if __name__=='__main__':pdf_worker()
