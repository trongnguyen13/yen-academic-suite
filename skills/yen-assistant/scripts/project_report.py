"""Read-only, portable report. No network, no references outside the snapshot."""
import json


def render(result):
    data=json.dumps(result,ensure_ascii=False).replace("<",r"\u003c").replace(">",r"\u003e").replace("&",r"\u0026")
    return PAGE.replace("@DATA@",data)


PAGE="""<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'">
<title>Hồ sơ đề tài · Yen Academic Suite</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f6f5f0;color:#162e33;font:16px/1.55 system-ui,sans-serif}
header{background:#103e40;color:white;border-bottom:5px solid #cf9a58}
main,header>div{max-width:1170px;margin:auto;padding:30px 4%}h1,h2{font:normal 32px/1.23 Georgia,serif;margin:12px 0}h2{font-size:26px}
small,label{font-size:13px;font-weight:600;letter-spacing:.03em}#meta{color:#ffd69e}#status{margin:12px 0 0}
section,article{background:white;border:1px solid #dae1de;border-radius:10px;padding:18px;margin-bottom:16px;overflow-wrap:anywhere}
#work{display:grid;grid-template-columns:34% 1fr;gap:20px}#detail{align-self:start}label{display:block}
#list{max-height:66vh;overflow:auto;margin-top:12px}input,button,select{font:inherit;border:1px solid #cedbd8;background:white;border-radius:6px;padding:8px;color:inherit}
input,select{width:100%;margin-top:6px}button{cursor:pointer;margin:3px 5px 3px 0;text-align:left;font-size:14px}
button:hover,button[aria-pressed=true]{background:#165755;color:white}#list button{display:block;width:100%;border:0;border-bottom:1px solid #e6e8e5;border-radius:0;padding:9px}
p{margin:5px 0 12px}.warn{color:#933a18;background:#fff1e3;padding:10px;border-left:4px solid #c06c39}
#count{color:#456467}h3{font-size:17px;margin:20px 0 8px}code{font-size:12px;color:#476260}summary{cursor:pointer;font-weight:bold}
@media(max-width:750px){#work{display:block}#list{max-height:25vh}h1{font-size:24px}main{padding:15px}}
@media print{#nav{display:none}#work{display:block}header,#meta{color:black}}
</style><header><div><small id="meta"></small><h1 id="title"></h1><p id="status"></p></div></header>
<main><section id="notice"></section><div id="work"><section id="nav">
<label for="query">Tìm mã, tên, vị trí hoặc skill</label><input id="query" placeholder="Nhập từ khóa…" type="search">
<select id="filter" aria-label="Lọc danh sách"><option value="">Tất cả các mục</option><option value="blocked">Chỉ mục cần rà lại</option></select>
<small id="count"></small><div id="list"></div></section><article id="detail" aria-live="polite"></article></div>
<small>Ảnh chụp cục bộ · Chỉ phản ánh liên kết đã khai tại lúc xuất. Mở lại hồ sơ để kiểm tra thay đổi. Giữ riêng tư.</small></main>
<script type="application/json" id="payload">@DATA@</script><script>
const el=id=>document.getElementById(id),d=JSON.parse(el('payload').textContent),a=d.items,ids=Object.keys(a),bad=d.blocked;
const names={goal:'Mục tiêu',question:'Câu hỏi',source:'Nguồn',theory:'Cơ sở lý luận',indicator:'Chỉ báo',data:'Dữ liệu',table:'Bảng',claim:'Nhận định',conclusion:'Kết luận',measure:'Biện pháp',output:'Sản phẩm'};
const stages={simulation:'MÔ PHỎNG',fieldwork:'NGHIÊN CỨU THỰC ĐỊA',needs_evidence:'CHỜ BỔ SUNG',ready_for_review:'CÓ THỂ TRÌNH DUYỆT'};
let cur=a[location.hash.slice(1)]&&ids.includes(location.hash.slice(1))?location.hash.slice(1):d.changed.id||ids[0];
function put(p,t,v,cl=''){let e=document.createElement(t);e.textContent=v;e.className=cl;p.append(e);return e}
el('meta').textContent='YEN ACADEMIC SUITE   /   '+d.project+'   ·   BẢN '+d.revision+'   /   '+stages[d.stage];
el('title').textContent=d.title;
el('status').textContent=ids.length+' mục   ·   '+Object.keys(bad).length+' cần rà lại   ·   '+d.passed.length+'/4 lượt được ghi cho bản đang gắn   ·   Chưa cấp quyền công bố';
const note=el('notice');
if(d.changed.reason)put(note,'p',d.changed.reason,'warn');
put(note,'p',d.blockers.join(' ')||'Chuyển cho người có thẩm quyền xem xét.');
if(d.draft&&Object.keys(bad).length>d.blocking_current.length)put(note,'p','Một số mục cần rà nằm ngoài bản đang gắn. Kết quả đọc chỉ áp dụng cho bản đã gắn.');
if(d.recalc_required.length)put(note,'p','Cần tính lại bảng '+d.recalc_required.join(', '),'warn');
for(let i of d.open_issues)put(note,'p',[i.node,i.severity,i.location,i.reason,i.action].join(' · '),'warn');
for(const [k,n] of Object.entries(names))put(el('filter'),'option',n).value=k;
function link(p,id,long){const b=put(p,'button',(bad[id]?'⚠ ':'')+id+(long?' · '+a[id].label:''));b.title=a[id].label;b.setAttribute('aria-pressed',String(cur===id));b.onclick=()=>{cur=id;location.hash=id;draw();if(innerWidth<751)el('detail').scrollIntoView()}}
function list(){let f=el('filter').value,q=el('query').value.toLowerCase(),box=el('list');box.replaceChildren();
for(let i of ids)if((!f||(f==='blocked'?bad[i]:a[i].kind===f))&&[i,...Object.values(a[i])].join(' ').toLowerCase().includes(q))link(box,i,true);
el('count').textContent=box.childElementCount+' / '+ids.length+' mục'}
function chain(p,rev){
let seen=new Set([cur]),front=[cur],rows=[];
while(front.length){front=ids.filter(k=>!seen.has(k)&&(rev?a[k].parents.some(x=>seen.has(x)):front.some(i=>a[i].parents.includes(k))));if(front.length){rows.push(front);front.forEach(i=>seen.add(i))}}
put(p,'h3',(rev?'Phần phụ thuộc cần xem khi sửa':'Truy ngược về căn cứ')+' · '+(seen.size-1));
rows.forEach((r,i)=>{let g=put(p,'div','');put(g,'small',i===0?'Trực tiếp ':'Bậc '+(i+1)+' ');r.forEach(k=>link(g,k,r.length<5))})}
function draw(){list();let v=a[cur],p=el('detail');p.replaceChildren();put(p,'small',names[v.kind]+'   /   '+cur+'   ·   '+v.owner);put(p,'h2',v.label);
if(bad[cur])put(p,'p',bad[cur].join(' '),'warn');
put(p,'p',v.locator);for(let k of ['construct','scale','column','basis'])if(v[k])put(p,'p',v[k]);
if(v.level)put(p,'p',({full:'Toàn văn',excerpt:'Trích đoạn',metadata:'Thông tin thư mục',abstract:'Tóm tắt'})[v.level]+(v.permitted?' · Được dùng theo hồ sơ':' · Đã rút quyền'));
if(v.file){put(p,'small',v.file);put(p,'br','');put(p,'code','SHA-256  '+v.sha256)}
if(d.calculations[cur]){put(p,'h3',d.recalc_required.includes(cur)?'Kết quả cũ, cần tính lại':'Đã đối chiếu từ CSV');
for(let [n,o] of Object.entries(d.calculations[cur].series))put(p,'p',n+' · '+o.count+'/'+o.total+' · Loại '+o.skipped+' dòng · Cột '+o.column)}
chain(p,true);chain(p,false)}
el('query').oninput=list;el('filter').onchange=list;window.onhashchange=()=>{if(ids.includes(location.hash.slice(1))){cur=location.hash.slice(1);draw()}};draw()
</script></html>"""
