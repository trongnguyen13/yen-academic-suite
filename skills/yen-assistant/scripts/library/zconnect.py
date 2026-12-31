"""Optional Windows setup and read-only Zotero local v3 API. No profile discovery."""
from zotero import project,require,Stop,KEY,fold,distinct,pull,MAX_PAGE
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import url2pathname
import http.client,json,os,re,subprocess,sys,sqlite3,hashlib
from catalogue import local,intake,digest
def sha(o):return digest(json.dumps(o,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode())
def locations():
    paths=[]
    for folder in ('ProgramFiles','ProgramFiles(x86)','LOCALAPPDATA'):
        if os.getenv(folder):
            paths.extend(Path(os.environ[folder])/name/'zotero.exe' for name in ('Zotero','Programs/Zotero'))
    if os.name=='nt':
        import winreg
        for hive in (winreg.HKEY_CURRENT_USER,winreg.HKEY_LOCAL_MACHINE):
            for view in (winreg.KEY_WOW64_32KEY,winreg.KEY_WOW64_64KEY):
                try:
                    with winreg.OpenKey(hive,r'SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\zotero.exe',0,winreg.KEY_READ|view) as key:
                        paths.append(Path(winreg.QueryValueEx(key,None)[0].strip('"')))
                except OSError:pass
                try:
                    with winreg.OpenKey(hive,r'SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall',0,winreg.KEY_READ|view) as key:
                        for idx in range(winreg.QueryInfoKey(key)[0]):
                            sub=winreg.EnumKey(key,idx)
                            if 'zotero' not in sub.lower():continue
                            with winreg.OpenKey(key,sub) as entry:
                                try:paths.append(Path(winreg.QueryValueEx(entry,'InstallLocation')[0])/'zotero.exe')
                                except OSError:pass
                except OSError:pass
    return paths
def installed():return any(p.is_absolute() and p.is_file() for p in locations())
def manager():
    if os.name=='nt' and os.getenv('LOCALAPPDATA'):
        f=Path(os.environ['LOCALAPPDATA'])/'Microsoft/WindowsApps/winget.exe'
        if f.exists():return str(f)
def install(ok,detect=installed,which=manager,runner=subprocess.run):
    require(ok is True,'consent')
    if detect():return dict(state='already_installed')
    cmd=which()
    if not cmd:return dict(state='winget_missing',manual='https://www.zotero.org/download/')
    p=runner([cmd,'install','--id','DigitalScholar.Zotero','--exact','--source','winget','--silent','--no-upgrade','--disable-interactivity'],capture_output=True,timeout=1200)
    return dict(state='installed' if p.returncode==0 and detect() else 'check_install',code=p.returncode)
class API:
    def __init__(self,port=23119):self.port=port
    def get(self,path,server=''):
        require(path.startswith('/api/') and '..' not in path and (not server or re.fullmatch('[A-Za-z0-9_-]{4,128}',server)),'invalid_request')
        h={'Host':'localhost:'+str(self.port),'Zotero-API-Version':'3'}
        if server:h['Zotero-Server-ID']=server
        con=http.client.HTTPConnection('127.0.0.1',self.port,timeout=6)
        try:
            con.request('GET',path,headers=h)
            r=con.getresponse()
            require(r.status!=403,'api_disabled')
            require(r.status==200,'wrong_server' if r.status in (409,412) else 'http_failure')
            out={k:r.getheader(k) for k in ('Total-Results','Last-Modified-Version','Zotero-API-Version','Zotero-Server-ID')}
            require(out['Zotero-API-Version']=='3','wrong_api')
            key=out['Zotero-Server-ID']
            require(key and re.fullmatch('[A-Za-z0-9_-]{4,128}',key),'server_id_required')
            require(not server or key==server,'wrong_server')
            if path=='/api/':return out,None
            b=r.read(MAX_PAGE+1)
            require(len(b)<=MAX_PAGE,'oversize')
            raw=path.endswith('/file/view/url')
            require(r.getheader('Content-Type','').split(';')[0]==('text/plain' if raw else 'application/json'),'invalid_type')
            return out,b.decode() if raw else json.loads(b,object_pairs_hook=distinct)
        except Stop:raise
        except (ValueError,RecursionError,http.client.HTTPException):raise Stop('wrong_api') from None
        except OSError:raise Stop('offline') from None
        finally:con.close()
    def probe(self,server=''):return self.get('/api/',server)[0]['Zotero-Server-ID']
    def pages(self,path,server,version=None):
        data=[];seen=set();target=None
        while True:
            h,items=self.get('/api/users/0/'+path+'?format=json&include=data&limit=50&start='+str(len(data)),server)
            total=h['Total-Results'];rev=h['Last-Modified-Version']
            require(str(total).isdigit() and int(total)<=5000 and str(rev).isdigit(),'missing_version')
            if version is None:version=int(rev)
            if target is None:target=int(total)
            require(target==int(total) and version==int(rev) and type(items)==list and len(items)==min(50,target-len(data)),'changed_mid_pull')
            for i in items:
                d=i['data'];k=d['key']
                require(re.fullmatch(KEY,k) and k==i['key'] and k not in seen and not d.get('deleted') and i['version']==d['version'],'invalid_item')
                seen.add(k);data.append(d)
            if len(data)==target:return data
    def file(self,k,s,root):
        require(re.fullmatch(KEY,k),'invalid_item')
        _,url=self.get('/api/users/0/items/'+k+'/file/view/url',s)
        u=urlsplit(url)
        require(u.scheme=='file' and not u.netloc and not u.query and not u.fragment,'nonlocal')
        name=url2pathname(u.path)
        require(not name.startswith(('//','\\\\')),'nonlocal')
        p=Path(name)
        require(p.is_absolute() and p.suffix.lower()=='.pdf' and p.is_relative_to(root) and '..' not in p.parts and p.resolve()==p,'outside_root')
        return str(p)
def directory(base,pr):
    require(re.fullmatch('[A-Z][A-Z0-9]{2,15}',pr),'project')
    root=base or Path.home().resolve()/'.yen-academic'/'library'
    p=root/(pr+'.sqlite3')
    require(p.resolve()==p and not p.is_symlink(),'path')
    return p
def snapshot(p):
    if not p.exists():return {},{},[]
    db=sqlite3.connect(p.as_uri()+'?mode=ro',uri=True)
    try:
        names={r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        z=dict(db.execute('SELECT scope,payload FROM zmeta')) if 'zmeta' in names else {}
        files={k:(path,h) for k,path,h in db.execute('SELECT id,file,stamp FROM sources')} if 'sources' in names else {}
        return z,files,db.execute('PRAGMA quick_check').fetchone()[0]
    finally:db.close()
def health(q,api,base):
    state=dict(optional=True,detected=installed(),winget=bool(manager()),can_cite=False)
    try:state.update(server=api.probe(q.get('server','')),api='ready')
    except Stop as e:state['api']=str(e)
    state['next']={'ready':'Chọn bộ sưu tập được phép.','api_disabled':'Bật Allow other applications on this computer to communicate with Zotero trong Settings > Advanced.','server_id_required':'Cần Zotero 10 trở lên để nhận diện máy chủ.','wrong_server':'Đối chiếu lại đúng hồ sơ Zotero trước khi đồng bộ.','offline':'Mở Zotero rồi thử lại.' if state['detected'] else 'Nếu chưa cài, chọn cài Zotero hoặc tiếp tục dùng PDF riêng.'}.get(state['api'],'Kiểm tra dịch vụ Zotero tại cổng 23119.')
    if q.get('project'):
        require(q.get('allow') is True,'consent')
        z,files,check=snapshot(directory(base,q['project']))
        state.update(database=check or 'empty',collections=len(z),indexed=len(files),missing_or_changed=[])
        for key,(path,h) in files.items():
            try:good=digest(local(path))==h
            except (ValueError,OSError):good=False
            if not good:state['missing_or_changed'].append(key)
        state['issues']=[i for v in z.values() for i in json.loads(v)['issues']]
    return state
def sync(q,api,base):
    server=q['server'];col=q['collection'];scope=server+'/'+col
    require(re.fullmatch(KEY,col) and server and q.get('allow_metadata') is True,'metadata_scope')
    api.probe(server)
    p=directory(base,q['project'])
    z,files,check=snapshot(p)
    require(not check or check=='ok','sqlite')
    prior=json.loads(z.get(scope,'{}'))
    version,rows,ignored=pull(api.get,col,server,lambda:None)
    # Only approved parent items are queried for children. No notes are stored.
    selected=q.get('parents',[])
    require(isinstance(selected,list) and len(selected)<=50 and set(selected)<={r['item_key'] for r in rows},'parent_scope')
    choices=q.get('pdf',[])
    require(isinstance(choices,list) and len(choices)<=30 and len(set(choices))==len(choices),'selection')
    if choices:
        require(q.get('allow_pdf') is True and not q['root'].startswith(('//','\\\\')),'pdf_scope')
        root=Path(q['root'])
        require(root.is_absolute() and root.resolve()==root and root.is_dir() and root.parent!=root,'root')
    old={r['item_key']:r for r in prior.get('rows',[])}
    found={};pdf={};issues=[];changed=[];seen={};size=0
    for r in rows:
        key=r['item_key']
        missing=[f for f in ('title','authors','year') if not r.get(f)]
        if missing:issues.append([key,'missing',missing])
        if key in old and r!=old[key]:changed.append(key)
        for value in [('doi',r['doi']),('title_year',fold(r['title'] or '')+str(r['year']))]:
            if not value[1] or value[0]=='title_year' and not r['title']:continue
            if value in seen:issues.append([key,'possible_duplicate',seen[value],value[0]])
            seen[value]=key
        if key not in selected:continue
        for d in api.pages('items/'+key+'/children',server,version):
            require(d.get('parentItem')==key,'wrong_parent')
            if d.get('itemType')!='attachment' or d.get('contentType')!='application/pdf':continue
            child=d['key'];require(child not in found,'duplicate')
            found[child]=key
            if child not in choices:continue
            path=api.file(child,server,root)
            raw=local(path);size+=len(raw);require(size<=100_000_000,'oversize');stamp=digest(raw)
            ref='ZT_'+sha([scope,child])[:24].upper()
            pdf[ref]=dict(file=path,stamp=stamp,title=r['title'] or key,key=child,parent=key)
    require(set(choices)<=found.keys(),'unknown_pdf')
    require(not set(pdf).intersection(set(files)-set(prior.get('pdf',{}))),'id_conflict')
    other={h:k for k,(f,h) in files.items() if k not in prior.get('pdf',{})}
    for k,v in pdf.items():
        if v['stamp'] in other:issues.append([v['key'],'duplicate_pdf',other[v['stamp']]])
        other[v['stamp']]=k
    before=prior.get('pdf',{})
    append=q['op'] in ('preview_add','add')
    retained={}
    if append:
        # Retain only existing index entries, never dereference an unselected file.
        for ref,item in before.items():
            if ref not in pdf:
                require(files.get(ref)==(item['file'],item['stamp']),'index_changed')
                retained[ref]=item
        stamps={v['stamp']:v['key'] for v in retained.values()}
        for v in pdf.values():
            if v['stamp'] in stamps:issues.append([v['key'],'duplicate_pdf',stamps[v['stamp']]])
        # Preserve previously registered metadata if an item is missing from the collection.
        # Block a write until its membership can be checked by a separately approved refresh.
    payload=dict(rows=rows,version=version,pdf=pdf,issues=issues)
    payload['pdf']={**retained,**pdf}
    ticket=sha(['append' if append else 'replace',q['project'],scope,payload,prior,files])
    out=dict(preview=ticket,metadata=rows,issues=issues,attachments=found,selected=choices,changed=changed,
             added=[r['item_key'] for r in rows if r['item_key'] not in old],
             removed=sorted(set(old)-{r['item_key'] for r in rows}),
             remove_from_index=[v['key'] for k,v in before.items() if k not in payload['pdf']],
             changed_pdf=[v['key'] for k,v in pdf.items() if before.get(k)!=v],
             stored=False,can_cite=False)
    out['added_pdf']=[v['key'] for k,v in pdf.items() if k not in before]
    out['updated_pdf']=[v['key'] for k,v in pdf.items() if k in before and v!=before[k]]
    out['kept_pdf']=[v['key'] for k,v in before.items() if payload['pdf'].get(k)==v]
    out['untouched_pdf']=[v['key'] for v in retained.values()]
    out['removed_titles']=[old[k].get('title') or k for k in out['removed']]
    out['removed_pdf_titles']=[v['title'] for k,v in before.items() if k not in payload['pdf']]
    out['append']=append
    out['blocked']=bool(append and (out['removed'] or out['updated_pdf'])) or any(i[1]=='duplicate_pdf' for i in issues)
    out['impact']=dict(added=len(out['added_pdf']),kept=len(out['kept_pdf']),
                       updated=len(out['updated_pdf']),removed=len(out['remove_from_index']),
                       removed_metadata=len(out['removed']),unchecked=len(retained))
    out['summary']='PDF dự kiến thêm {added}, giữ {kept}, cập nhật {updated}, gỡ khỏi danh sách tra cứu {removed}.'.format(**out['impact'])
    if retained:out['summary']+=' Giữ nguyên mục cũ, chưa kiểm tra lại '+str(len(retained))+' tệp gốc.'
    if out['removed']:out['summary']+=' Có '+str(len(out['removed']))+' bản ghi không còn trong bộ sưu tập.'
    if out['blocked']:out['summary']+=' Chưa thể lưu. Cần đối chiếu thay đổi hoặc bản trùng.'
    if q['op'] in ('preview','preview_add'):return out
    if append:
        require(not out['removed'] and not out['updated_pdf'],'review_changes')
        require(bool(out['added_pdf']),'no_new_pdf')
    require(q.get('confirm_store') is True and q.get('preview')==ticket,'preview_required')
    require(not any(i[1]=='duplicate_pdf' for i in issues),'duplicate_pdf')
    require(not out['remove_from_index'] and not out['removed'] or q.get('confirm_remove') is True,'confirm_remove')
    extracted={};chars=0
    for k,d in pdf.items():
        h,pages=intake(d['file']);require(h==d['stamp'],'changed')
        chars+=sum(len(text) for _,text in pages);require(chars<=12_000_000,'oversize')
        extracted[k]=pages
    require(pull(api.get,col,server,lambda:None)[:2]==(version,rows),'changed_mid_pull')
    p.parent.mkdir(exist_ok=True,parents=True)
    db=sqlite3.connect(p,timeout=5)
    try:
        with db:
            db.executescript("""PRAGMA secure_delete=ON;
            CREATE TABLE IF NOT EXISTS zmeta(scope TEXT PRIMARY KEY,payload TEXT);
            CREATE TABLE IF NOT EXISTS sources(id TEXT PRIMARY KEY,file TEXT UNIQUE,stamp TEXT UNIQUE,title TEXT);
            CREATE TABLE IF NOT EXISTS pages(src TEXT,page INTEGER,body TEXT,words TEXT,PRIMARY KEY(src,page));
            CREATE TABLE IF NOT EXISTS terms(word TEXT,src TEXT,page INTEGER,PRIMARY KEY(word,src,page));
            BEGIN IMMEDIATE;""")
            require(snapshot(p)[:2]==(z,files),'concurrent')
            for k in before:
                if k in retained:continue
                for table,c in [('terms','src'),('pages','src'),('sources','id')]:
                    db.execute('DELETE FROM '+table+' WHERE '+c+'=?',(k,))
            for k,d in pdf.items():
                require(digest(local(d['file']))==d['stamp'],'changed')
                db.execute('INSERT INTO sources VALUES (?,?,?,?)',(k,d['file'],d['stamp'],d['title']))
                for i,s in extracted[k]:
                    f=fold(s)
                    db.execute('INSERT INTO pages VALUES (?,?,?,?)',(k,i,s,f))
                    db.executemany('INSERT INTO terms VALUES (?,?,?)',((w,k,i) for w in set(re.findall(r'\w+',f))))
            db.execute('INSERT OR REPLACE INTO zmeta VALUES (?,?)',(scope,json.dumps(payload,ensure_ascii=False)))
        return dict(stored=True,items=len(rows),indexed=len(payload['pdf']),impact=out['impact'],can_cite=False)
    finally:db.close()
def handle(q,api=None,base=None):
    api=api or API()
    op=q['op']
    if op=='status':return health(q,api,base)
    if op=='install':
        require(q.get('confirm_install') is True,'consent')
        try:api.probe()
        except Stop as e:
            if str(e)=='offline':return install(True)
            return dict(state='check_existing',reason=str(e))
        return dict(state='already_running')
    require(q.get('allow') is True,'consent')
    if op=='collections':
        server=q['server'];require(server and api.probe(server)==server,'wrong_server')
        return [dict(key=d['key'],name=d['name']) for d in api.pages('collections',server)]
    if op=='find':
        z,files,check=snapshot(directory(base,q['project']))
        t=fold(q['query']);require(len(t)>=2,'query')
        return [dict(scope=s,metadata=r,can_cite=False) for s,v in z.items() for r in json.loads(v)['rows'] if t in fold(' '.join(str(r.get(k) or '') for k in ('title','year','authors','doi','publication','item_key')))][:50]
    require(op in ('preview','sync','preview_add','add'),'operation')
    return sync(q,api,base)
