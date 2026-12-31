"""Yen Academic Suite · local library entry point."""
import sys,json,tempfile,runpy
from pathlib import Path
HOME=Path(__file__).resolve().parent/'library'
sys.path.insert(0,str(HOME))
def main(action):
    if action=='studio':
        runpy.run_path(str(HOME/'service.py'),run_name='__main__')
        return
    if action=='organize':
        from organize import run
        data=run(json.loads(sys.stdin.buffer.read(1200000)))
    elif action=='zotero':
        from zconnect import handle
        data=handle(json.loads(sys.stdin.buffer.read(1200000)))
    elif action=='catalog':
        from catalogue import query
        data=query(json.loads(sys.stdin.buffer.read(1200000)))
    elif action=='selftest':
        from registry import Registry,ROLES
        with tempfile.TemporaryDirectory() as tmp:
            r=Registry(Path(tmp)/'sim.db')
            try:
                r.change('HTR',0,'grant')
                d=r.draft('HTR',1,0)
                run=r.run('HTR',1,0,d['seq'],True)
                products={k:r.product('HTR',1,run,k) for k in ROLES}
                if len(products)!=12 or products['writing']['body']!=d['text'] or not products['reviewer']['body'].startswith(d['text']+'\n'):raise ValueError('handoff')
                r.change('HTR',1,'revoke')
                data=dict(roles=len(products),exact=True,can_publish=False,simulation=True)
            finally:r.close()
    else:raise ValueError('command')
    print(json.dumps(data,ensure_ascii=False))
if __name__=='__main__':
    try:main(sys.argv[1])
    except Exception as e:
        from zotero import Stop
        print(json.dumps(dict(error=str(e) if isinstance(e,Stop) else type(e).__name__,can_cite=False)))
        sys.exit(1)
