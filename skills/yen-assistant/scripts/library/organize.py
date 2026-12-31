"""Preview-first additive organization of a selected local Zotero library."""
import json,http.client,os,subprocess,re
from pathlib import Path
from zconnect import API,sha,Stop,require,KEY,distinct,MAX_PAGE,locations
from subjects import schema,suggest,norm,RULES,keytag,similar

def launch(confirm):
    require(confirm is True,'open_consent')
    if os.name!='nt':return dict(state='open_manually')
    for exe in locations():
        if exe.name.lower()!='zotero.exe' or not exe.is_absolute() or str(exe).startswith('\\\\') or not exe.is_file():continue
        ps=Path(os.environ['SystemRoot'])/'System32/WindowsPowerShell/v1.0/powershell.exe'
        code="""$s=Get-AuthenticodeSignature -LiteralPath $env:YAS_APP
if($s.Status -ne 'Valid' -or $s.SignerCertificate.GetNameInfo('SimpleName',$false) -ne 'Corporation for Digital Scholarship'){exit 2}
Start-Process -FilePath $env:YAS_APP -WorkingDirectory (Split-Path -Parent $env:YAS_APP) -ErrorAction Stop"""
        result=subprocess.run([str(ps),'-NoProfile','-NonInteractive','-Command',code],
                  env=dict(os.environ,YAS_APP=str(exe)),capture_output=True,timeout=40)
        if result.returncode==0:return dict(state='launch_requested',next='status')
    return dict(state='open_manually',next='status')

class Local(API):
    def post(self,path,s,body,version=None,token=None):
        require(path in ('/api/local/authorize','/api/users/0/collections','/api/users/0/items'),'path')
        headers={'Host':'localhost:'+str(self.port),'Zotero-API-Version':'3','Zotero-Server-ID':s,'Content-Type':'application/json'}
        if token:
            headers.update({'Zotero-API-Key':token,'If-Unmodified-Since-Version':str(version)})
        conn=http.client.HTTPConnection('127.0.0.1',self.port,timeout=100)
        try:
            conn.request('POST',path,json.dumps(body,ensure_ascii=False).encode(),headers)
            r=conn.getresponse()
            require(r.status not in (401,403),'denied')
            require(r.status not in (409,412,428),'changed')
            require(r.status==200 and r.getheader('Zotero-Server-ID')==s and r.getheader('Zotero-API-Version')=='3','verify_in_zotero')
            b=r.read(MAX_PAGE+1);require(len(b)<=MAX_PAGE,'oversize')
            return json.loads(b,object_pairs_hook=distinct),r.getheader('Last-Modified-Version')
        except (OSError,http.client.HTTPException,json.JSONDecodeError):raise Stop('verify_in_zotero') from None
        finally:conn.close()
    def write(self,what,s,rows,version):
        require(what in ('collections','items') and 1<=len(rows)<=50 and str(version).isdigit(),'batch')
        key,_=self.post('/api/local/authorize',s,{'appName':'Yen Academic Suite'})
        token=key.get('key')
        require(isinstance(token,str) and re.fullmatch('[a-zA-Z0-9]{32}',token),'denied')
        result,rev=self.post('/api/users/0/'+what,s,rows,version,token)
        require(not result.get('failed') and str(rev).isdigit(),'partial_check')
        done=result.get('successful') or result.get('success') or {}
        require(isinstance(done,dict) and set(done)==set(map(str,range(len(rows)))),'partial_check')
        return int(rev)
    def readset(self,path,s,version=None):
        h,_=self.get('/api/users/0/'+path+'?format=json&include=data&limit=50&start=0',s)
        stamp=h.get('Last-Modified-Version')
        require(str(stamp).isdigit() and (version is None or int(stamp)==version),'changed')
        return int(stamp),self.pages(path,s,int(stamp))

def resolve(cols):
    matched={};pending=[]
    for d in cols:
        if d.get('parentCollection'):continue
        prefix=re.match(r'^\s*0?([1-9]|1[0-5])(?:[.\-–:)]|\s|$)',d['name'])
        if prefix:
            code=prefix[1].zfill(2)
            require(norm(d['name'])==norm(code+'. '+RULES[code][0]),'collection_code_conflict')
    for x in schema():
        parent=matched.get(x['parent']) if x['parent'] else False
        if x['parent'] and not parent:pending.append(x);continue
        names=[norm(x['name']),norm(RULES[x['id']][0])]
        found=[d['key'] for d in cols if (d.get('parentCollection') or False)==parent and norm(d['name']) in names]
        require(len(found)<=1,'ambiguous_collection')
        if found:matched[x['id']]=found[0]
        else:pending.append(x)
    return matched,pending
def canonical(row,editable):
    # Order of collections and tags can change. Preserve multiplicity, case and tag attributes.
    saved=dict(row)
    if editable:
        for k in ('version','dateModified'):saved.pop(k,None)
    for k in ('collections','tags'):
        if k in saved:saved[k]=sorted(sha(x) for x in saved[k])
    return sha(saved)

def footprint(items,writes):
    patches={x['key']:x for x in writes}
    return {d['key']:canonical({**d,**patches.get(d['key'],{})},d['key'] in patches) for d in items}

def response(q):
    # A portable decision only for this metadata. No disk writes, cross-document learning or API access.
    d=q['metadata']
    match=sha([d.get('title',''),d.get('abstractNote',''),d.get('tags',[])])
    before=suggest(d)
    picked=q.get('decision',{})
    groups=picked.get('groups');tags=picked.get('tags')
    require(isinstance(groups,list) and 1<=len(groups)<=len(RULES) and
            set(groups)<=RULES.keys() and len(set(groups))==len(groups) and
            ('15' not in groups or groups==['15']),'selection')
    require(isinstance(tags,list) and len(tags)<=32 and all(isinstance(t,str) and 0<len(t)<=100
            and norm(t) and not re.search(r'[\x00-\x1f]',t) for t in tags)
            and len({keytag(t) for t in tags})==len(tags),'tag')
    choice=dict(groups=sorted(groups),tags=tags)
    preview=sha(['feedback-v1',match,before,choice])
    approved=q.get('confirm_feedback') is True
    out=dict(preview=preview,proposed=before,decision=choice,stored=False,approved=approved)
    if approved:
        require(q.get('preview')==preview,'preview_required')
        out['record']=dict(match=match,decision=choice,preview=preview)
    return out

def plan(q,api):
    s=q['server'];require(re.fullmatch('[A-Za-z0-9_-]{4,128}',s) and q.get('allow') is True,'consent')
    api.probe(s)
    v,cols=api.readset('collections',s)
    existing,todo=resolve(cols)
    if q['task']=='setup':
        return dict(task='setup',version=v,server=s,existing=existing,create=todo)
    require(q['task']=='classify' and q.get('allow_metadata') is True,'metadata_scope')
    col=q['collection']
    require(re.fullmatch(KEY,col) and col in {d['key'] for d in cols},'collection')
    _,items=api.readset('collections/'+col+'/items/top',s,v)
    items=[d for d in items if d.get('itemType') not in ('note','attachment','annotation') and not d.get('parentItem')]
    require(all(col in d['collections'] and isinstance(d.get('tags'),list) for d in items),'wrong_scope')
    scope=items
    # Select a stable batch only from the explicitly named source collection.
    keys=q.get('items')
    if keys is not None:
        require(isinstance(keys,list) and set(keys)<={i['key'] for i in items},'item_scope')
        items=[d for d in items if d['key'] in keys]
    items.sort(key=lambda d:(d.get('dateAdded',''),d['key']),reverse=True)
    offset=q.get('offset',0)
    require(type(offset)==int and 0<=offset<=len(items),'offset')
    snapshot=sha([s,col,v,[(d['key'],d['version']) for d in items]])
    if offset or 'snapshot' in q:
        require(snapshot==q.get('snapshot'),'restart_paging')
    batch=items[offset:offset+50]
    choices=q.get('choices',{})
    require(isinstance(choices,dict) and set(choices)<={i['key'] for i in batch},'selection')
    review=[];writes=[]
    for d in batch:
        k=d['key'];proposal=suggest(d)
        proposed=[a for a in proposal['groups'] if existing.get(a) not in d['collections']]
        item=dict(key=k,title=d.get('title',''),suggestion=proposal,add=proposed)
        review.append(item)
        if k not in choices:continue
        picked=choices[k];groups=picked.get('groups',[]);tags=picked.get('tags',[])
        require(isinstance(groups,list) and set(groups)<=existing.keys() and isinstance(tags,list) and len(tags)<=32,'selection')
        memberships=list(dict.fromkeys(d['collections']+[existing[a] for a in groups]))
        merged=list(d['tags']);seen={keytag(t['tag']) for t in merged}
        item['check_variants']={}
        for tag in tags:
            require(isinstance(tag,str) and 0<len(tag)<=100 and norm(tag) and not re.search(r'[\x00-\x1f]',tag),'tag')
            if keytag(tag) not in seen:
                variants=similar(tag,[x['tag'] for x in merged])
                if variants:item['check_variants'][tag]=variants
                merged.append({'tag':tag});seen.add(keytag(tag))
        item['approved_groups']=[a for a in groups if existing[a] not in d['collections']]
        item['approved_tags']=[t['tag'] for t in merged[len(d['tags']):]]
        if merged!=d['tags'] or memberships!=d['collections']:
            writes.append(dict(key=k,version=d['version'],collections=memberships,tags=merged))
    return dict(task='classify',version=v,server=s,collection=col,existing=existing,missing=todo,review=review,
                snapshot=snapshot,_expected=footprint(scope,writes) if writes else {},
                offset=offset,total=len(items),next_offset=offset+50 if offset+50<len(items) else None,writes=writes)

def run(q,api=None):
    op=q['op']
    if op=='open':return launch(q.get('confirm_open'))
    if op=='connector':return dict(url='https://www.zotero.org/download/connectors',steps=['Mở trang chính thức trong trình duyệt cần dùng.','Chọn tiện ích đúng trình duyệt, xem quyền rồi tự xác nhận.','Mở Zotero, chọn bộ sưu tập và lưu thử một bài được phép. Kiểm tra tiêu đề, DOI và PDF nếu có.'])
    if op=='template':return schema()
    if op=='suggest':return suggest(q['metadata'])
    if op=='feedback':return response(q)
    if op=='recall':
        r=q['record']
        reviewed=response(dict(metadata=q['metadata'],decision=r['decision'],confirm_feedback=True,preview=r['preview']))
        require(r==reviewed['record'],'preview_required')
        return dict(proposed=reviewed['proposed'],prior_decision=r['decision'],requires_review=True,stored=False)
    require(op in ('plan','apply'),'operation')
    api=api or Local()
    a=plan(q,api);stamp=sha([a,q.get('choices',{})])
    public={k:v for k,v in a.items() if k not in ('writes','_expected')}
    if op=='plan':return dict(public,preview=stamp,write_count=len(a.get('writes',a.get('create',[]))),stored=False)
    require(q.get('confirm_write') is True and q.get('preview')==stamp,'preview_required')
    v=a['version'];s=a['server']
    if a['task']=='setup':
        existing=a['existing'];created=[]
        for child in [False,True]:
            batch=[x for x in a['create'] if bool(x['parent'])==child]
            if not batch:continue
            rows=[dict(name=x['name'],parentCollection=existing[x['parent']] if child else False) for x in batch]
            try:
                v=api.write('collections',s,rows,v)
                _,cols=api.readset('collections',s,v)
                previous=existing
                existing,_=resolve(cols)
                require(all(existing.get(k)==key for k,key in previous.items()) and
                        all(x['id'] in existing for x in batch),'verify_in_zotero')
            except Stop as exc:
                if not created:raise
                return dict(created=created,verified=False,partial=True,error=str(exc),
                            unverified=[x['id'] for x in batch],next='plan_again')
            created.extend(x['id'] for x in batch)
        return dict(created=created,collections=existing,verified=True,scope='template_membership')
    writes=a['writes']
    if writes:
        v=api.write('items',s,writes,v)
        _,items=api.readset('collections/'+a['collection']+'/items/top',s,v)
        changed={w['key'] for w in writes}
        actual={d['key']:canonical(d,d['key'] in changed) for d in items
                if d.get('itemType') not in ('note','attachment','annotation') and not d.get('parentItem')}
        require(actual==a['_expected'],'verify_in_zotero')
    return dict(updated=[w['key'] for w in writes],verified=bool(writes),
                scope='collection_top_level_bibliographic_records',checked=len(a['_expected']),
                except_updated=['version','dateModified'])
