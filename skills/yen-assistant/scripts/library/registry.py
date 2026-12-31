"""Persistent local simulation grants. SQLite stores simulated drafts only."""
import sqlite3,time,secrets
from chain import *
from projects import load_profiles,specification,export_csv
from synthesis import extras,resolve
class Registry:
    def __init__(self,db,root=ROOT,clock=time.time):
        self.root=root;self.clock=clock;self.cache={}
        self.db=sqlite3.connect(db,timeout=15)
        self.db.row_factory=sqlite3.Row
        with self.db:
            self.db.executescript("""
            CREATE TABLE IF NOT EXISTS drafts(
              project TEXT, rev INTEGER, version TEXT, variant INTEGER, seq INTEGER,
              moment INTEGER, reason TEXT, body TEXT, PRIMARY KEY(project,rev,version,variant,seq));
            CREATE TABLE IF NOT EXISTS custom(project TEXT PRIMARY KEY,spec TEXT);
            CREATE TABLE IF NOT EXISTS grants(
              project TEXT PRIMARY KEY, rev INTEGER NOT NULL, epoch INTEGER NOT NULL,
              active INTEGER NOT NULL, expires REAL NOT NULL, scope TEXT NOT NULL, version TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS events(
              seq INTEGER PRIMARY KEY, moment INTEGER, project TEXT, rev INTEGER, epoch INTEGER,
              action TEXT, run TEXT);
            """)
            for k in self.projects():
                self.db.execute("INSERT OR IGNORE INTO grants VALUES (?,1,0,0,0,'','')",(k,))
    def projects(self):
        profiles=dict(TOPICS,**load_profiles(self.root))
        for row in self.db.execute('SELECT spec FROM custom'):
            spec=json.loads(row[0]);k=spec['code'].strip().upper()
            profiles[k]=dict(title=spec['title'],term=spec['term'],triggers=[spec['title'],spec['term']])
        return profiles
    def create(self,spec,confirmed):
        d=specification(spec);m=d['m'];k=m['project']
        if confirmed==m['binding_id']:
            with self.db:
                self.db.execute('BEGIN IMMEDIATE')
                need(k not in self.projects(),'code')
                self.db.execute('INSERT INTO custom VALUES (?,?)',(k,json.dumps(spec,ensure_ascii=False)))
                self.db.execute("INSERT INTO grants VALUES (?,1,0,0,0,'','')",(k,))
            return dict(project=k,created=True)
        need(k not in self.projects(),'code')
        return dict(project=k,created=False,summary=facts(d),roles=m['roles'],stamp=m['binding_id'])
    def dataset(self,k,rev,full=True):
        row=self.db.execute('SELECT spec FROM custom WHERE project=?',(k,)).fetchone()
        if not row:return source(self.root,k,rev,full)
        need(rev==1,'revision')
        d=specification(json.loads(row[0]));need(d['m']['project']==k,'scope')
        return d if full else d['m']
    def close(self):self.cache.clear();self.db.close()
    def state(self,k):
        need(k in self.projects(),'project')
        return dict(self.db.execute('SELECT * FROM grants WHERE project=?',(k,)).fetchone())
    def audit(self,k):
        return [dict(r) for r in self.db.execute('SELECT * FROM events WHERE project=? ORDER BY seq DESC LIMIT 12',(k,))]
    def change(self,k,epoch,op,scope='staff',seconds=3600):
        need(op in ('grant','revoke','upgrade','reset','invalid','expired'),'operation')
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            g=self.state(k);need(g['epoch']==epoch,'stale')
            rev=g['rev'];active=op=='grant';expires=0;version=''
            if op=='upgrade':need(k in TOPICS and rev==1,'revision');rev=2
            if op=='reset':rev=1
            if active:
                need(scope in ('staff','classroom') and 0<seconds<=86400,'scope')
                version=self.fingerprint(k,rev)
                expires=self.clock()+seconds
            else:scope=''
            self.db.execute('UPDATE grants SET rev=?,epoch=epoch+1,active=?,expires=?,scope=?,version=? WHERE project=?',
                            (rev,active,expires,scope,version,k))
            self.db.execute('INSERT INTO events(moment,project,rev,epoch,action,run) VALUES(?,?,?,?,?,?)',
               (int(self.clock()),k,rev,epoch+1,op,''))
        self.cache.pop(k,None)
        return self.state(k)
    def check(self,k,epoch,scope='staff'):
        g=self.state(k)
        need(g['active'] and g['epoch']==epoch,'stale')
        need(g['scope']==scope or g['scope']=='classroom' and scope in ('staff','learner'),'scope')
        if g['expires']<=self.clock():
            self.change(k,epoch,'expired');raise PermissionError('expired')
        try:need(self.fingerprint(k,g['rev'])==g['version'],'file')
        except (ValueError,OSError,KeyError):
            self.change(k,epoch,'invalid');raise PermissionError('invalid')
        return g
    def available(self,k):
        g=self.state(k)
        if g['active']:
            try:self.check(k,g['epoch'],g['scope'])
            except (ValueError,OSError):g=self.state(k)
        out={i:g[i] for i in ('project','rev','epoch','active','expires','scope')}
        saved=self.cache.get(k,{})
        out['run']=saved.get('id','') if saved.get('epoch')==g['epoch'] and g['active'] else ''
        out['history']=self.audit(k)
        return out
    def fingerprint(self,k,rev):
        return digest([self.dataset(k,rev,False),extras(self.root,k)])
    def draft(self,k,e,v,action='load',seq=None,text=None,target=None):
        g=self.check(k,e)
        need(type(v)==int and v in (0,1),'variant')
        data=self.dataset(k,g['rev'])
        base=candidates(data)[v]
        key=(k,g['rev'],g['version'],v)
        query=' FROM drafts WHERE project=? AND rev=? AND version=? AND variant=?'
        with self.db:
            self.db.execute('BEGIN IMMEDIATE')
            now=self.state(k)
            need(now==g and now['expires']>self.clock(),'stale')
            last=self.db.execute('SELECT seq,body'+query+' ORDER BY seq DESC LIMIT 1',key).fetchone()
            current,body=tuple(last) if last else (0,base)
            if action!='load':
                need(action in ('save','restore') and type(seq)==int and current==seq,'conflict')
                why='Lưu'
                if action=='restore':
                    need(type(target)==int and 0<=target<=current,'target')
                    text=base if not target else self.db.execute('SELECT body'+query+' AND seq=?',key+(target,)).fetchone()[0]
                    why='Khôi phục '+str(target)
                need(type(text)==str and len(text)<=MAX,'length')
                if text!=body or action=='restore':
                    body=text;current+=1
                    self.db.execute('INSERT INTO drafts VALUES (?,?,?,?,?,?,?,?)',(*key,current,int(self.clock()),why,text))
                    self.cache.pop(k,None)
            history=[dict(row) for row in self.db.execute('SELECT seq,moment,reason,length(body) AS size'+query+' ORDER BY seq DESC',key)]
        self.check(k,e)
        return dict(text=body,base=base,seq=current,history=history,source=data['m']['source'],location=data['loc'],roles=data['m'].get('roles','Giáo viên tự báo cáo'),has_pdf=data['pdf'] is not None,facts=facts(data),synthesis=resolve(data,extras(self.root,k)))
    def reference(self,k,e,v,target):
        g=self.check(k,e)
        need(type(v)==int and v in (0,1) and type(target)==int and target>=0,'target')
        if not target:return candidates(self.dataset(k,g['rev']))[v]
        row=self.db.execute('SELECT body FROM drafts WHERE project=? AND rev=? AND version=? AND variant=? AND seq=?',
            (k,g['rev'],g['version'],v,target)).fetchone()
        need(row,'target');self.check(k,e)
        return row[0]
    def run(self,k,epoch,variant=0,seq=0,approved=False,target=0,keep=False):
        g=self.check(k,epoch)
        need(type(variant)==int and variant in (0,1),'variant')
        self.cache.pop(k,None)
        d=self.dataset(k,g['rev'])
        doc=self.draft(k,epoch,variant)
        need(seq==doc['seq'],'conflict')
        need(approved is True,'approval')
        bundle=execute(d,lambda:self.check(k,epoch),variant,extras(self.root,k),doc['text'],self.reference(k,epoch,variant,target),keep)
        need(self.draft(k,epoch,variant)['seq']==seq,'conflict')
        self.check(k,epoch)
        run=digest([k,epoch,bundle['binding'],secrets.token_hex(12)])
        with self.db:
            c=self.db.execute("""INSERT INTO events(moment,project,rev,epoch,action,run)
                SELECT ?,project,rev,epoch,'complete',? FROM grants WHERE project=? AND epoch=? AND active AND expires>?""",
                (int(self.clock()),run,k,epoch,self.clock()))
            need(c.rowcount==1,'stale')
        self.cache[k]=dict(id=run,epoch=epoch,value=bundle,stamp=digest(bundle),variant=variant,seq=seq)
        return run
    def product(self,k,epoch,run,role,audience='staff'):
        need(role in ROLES and audience in ('staff','learner'),'role')
        need(audience=='staff' or role=='slides','audience')
        self.check(k,epoch,audience)
        item=self.cache.get(k)
        need(item and item['epoch']==epoch and item['id']==run,'rerun')
        latest=self.db.execute("SELECT run FROM events WHERE project=? AND action='complete' ORDER BY seq DESC LIMIT 1",(k,)).fetchone()
        need(latest and latest[0]==run,'stale')
        need(self.draft(k,epoch,item['variant'])['seq']==item['seq'],'conflict')
        bundle=item['value'];need(digest(bundle)==item['stamp'],'mix');q=bundle['products'][role]
        need(q['project']==k and q['binding']==bundle['binding'] and q['role']==role,'mix')
        return dict(q,run=run,epoch=epoch,recipient=audience)
    def verify(self,q,audience):
        try:return digest(q)==digest(self.product(q['project'],q['epoch'],q['run'],q['role'],audience))
        except (KeyError,TypeError,OSError,ValueError):return False
