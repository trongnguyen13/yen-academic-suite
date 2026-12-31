"""Loopback demonstration. Machine-local session, no remote calls or user-supplied documents."""
from registry import *
from http.server import HTTPServer,BaseHTTPRequestHandler
import os,webbrowser
from intent import route
from alignment import focus
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*a):pass
    def reply(self,status,b=b'',mime='text/plain'):
        self.send_response(status)
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Type',mime)
        self.send_header('Content-Length',str(len(b)))
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Content-Security-Policy',"default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'")
        self.end_headers();self.wfile.write(b)
    def same(self):
        return self.headers.get('Host')==self.server.address and self.headers.get('Sec-Fetch-Site') in (None,'same-origin','none')
    def do_GET(self):
        if not self.same():return self.reply(403)
        if self.path=='/':return self.reply(200,(R/'studio.html').read_bytes(),'text/html; charset=utf-8')
        return self.reply(404)
    def do_POST(self):
        if self.path!='/lab' or not self.same() or self.headers.get('Origin')!='http://'+self.server.address or self.headers.get('Content-Type')!='application/json':
            return self.reply(403)
        try:
            length=int(self.headers.get('Content-Length','0'))
            need(0<length<=1200000,'length')
            req=json.loads(self.rfile.read(length))
            k=req['project'];op=req['op'];e=req.get('epoch')
            db=self.server.registry
            if op=='projects':out=[dict(code=k,title=m['title'],two=k in TOPICS) for k,m in db.projects().items()]
            elif op=='create':out=db.create(req['spec'],req.get('stamp'))
            elif op=='route':out=route(req['text'],db.projects())
            elif op in ('load','save','restore'):
                out=db.draft(k,e,req['variant'],op,req.get('seq'),req.get('text'),req.get('target'))
            elif op=='state':out=db.available(k)
            elif op in ('revoke','grant','upgrade','reset'):
                db.change(k,e,op,req.get('scope','staff'));out=db.available(k)
            elif op=='run':
                db.run(k,e,req['variant'],req['seq'],req['approved'],req.get('target',0),req.get('keep',False));out=db.available(k)
            elif op=='product':
                out=db.product(k,e,req['run'],req['role'],req.get('audience','staff'))
                if req['role']=='slides':out['detail']={'pages':out['detail']['pages']}
            elif op in ('inspect','pdf','csv'):
                g=db.check(k,e);d=db.dataset(k,g['rev']);db.check(k,e)
                if op=='csv':return self.reply(200,export_csv(d),'text/csv; charset=utf-8')
                if op=='pdf' and d['pdf'] is None:return self.reply(404)
                if op=='pdf':return self.reply(200,d['pdf'],'application/pdf')
                base=db.reference(k,e,req['variant'],req.get('target',0))
                out=inspect(d,req['text'],req['variant'],base)
                if req.get('only') is True and not out['hold']:
                    out['audit']=audit_claims(d,out,d['quote'],invoke)
                out['focus']=focus(d,base,req['text']);db.check(k,e)
            else:return self.reply(404)
            self.reply(200,json.dumps(out,ensure_ascii=False).encode(),'application/json')
        except (KeyError,TypeError,AttributeError,ValueError,RuntimeError,IndexError,OSError,sqlite3.Error,subprocess.SubprocessError) as err:
            msg={'field':'Điền đủ các trường, từ 4 đến 155 ký tự. Mã 3–10 ký tự.', 'simulation':'Chỉ nhận dữ liệu giả lập.', 'code':'Mã trùng hoặc sai. Dùng 3–10 chữ cái Latin và số, bắt đầu bằng chữ.',
                'counts':'Nhập 6 số nguyên không âm, 1–3.000 phiếu, có ít nhất một câu trả lời.', 'term':'Cụm cần giữ phải có ít nhất hai từ nằm trong hoạt động. Hoạt động viết liền, không có số và không chấm cuối.',
                'style_review':'Hãy xác nhận lựa chọn về văn phong trước khi chạy.', 'conflict':'Đã có bản lưu mới ở cửa sổ khác. Sao chép phần đang sửa trước khi tải lại.',
                'approval':'Cần xác nhận bản nháp và căn cứ.', 'length':'Vượt giới hạn. Hãy giữ bản sao trước khi rút bớt.',
                'sentences':'Đã lưu. Mỗi lần chỉ đối chiếu tối đa 1.500 câu.', 'rerun':'Bản kết quả đã cũ. Hãy chạy lại.',
                'scope':'Chưa có quyền xem theo vai trò này.', 'stale':'Quyền hoặc phiên bản đã thay đổi. Kiểm tra lại.',
                'Có câu thiếu căn cứ hoặc chưa đọc. Bản nháp vẫn được giữ.':'Hãy đối chiếu các câu còn chờ đọc. Bản nháp vẫn được giữ.'}
            self.reply(409,msg.get(str(err),'Dừng xử lý. Kiểm tra quyền, nguồn và các skill trên máy.').encode(),'text/plain; charset=utf-8')
def start(dbfile):
    s=HTTPServer(('127.0.0.1',0),Handler)
    s.address='127.0.0.1:'+str(s.server_port)
    s.registry=Registry(dbfile)
    return s
if __name__=='__main__':
    folder=Path(os.environ.get('LOCALAPPDATA',Path.home()))/'YenAcademicSuite-Lab947'
    folder.mkdir(exist_ok=True)
    with start(folder/'simulation.sqlite3') as s:
        addr='http://'+s.address+'/'
        print('SIMULATION 9.4.7 | Ctrl+C de dong |',addr,flush=True)
        webbrowser.open(addr)
        try:s.serve_forever()
        except KeyboardInterrupt:pass
        finally:s.registry.close()
