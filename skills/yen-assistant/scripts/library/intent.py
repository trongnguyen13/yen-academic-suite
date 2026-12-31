"""Vietnamese routing for registered weekly surveys. This module makes no writes."""
import re,unicodedata
from projects import load_profiles
from data import TOPICS
def route(text,profiles=None):
    def ask(msg):return dict(ready=False,message=msg)
    if type(text)!=str or not 0<len(text.strip())<=1200:return ask('Nhập yêu cầu từ 1 đến 1.200 ký tự.')
    t=' '+' '.join(''.join(c for c in unicodedata.normalize('NFD',text.lower().replace('đ','d')) if not unicodedata.combining(c)).split())+' '
    def has(*patterns):return any(re.search(r'\b'+re.escape(x)+r'\b',t) for x in patterns)
    if re.search(r'\b(?:chi (?:duoc )?(?:dung|su dung|lay|chon|doc)|loai bo|khong dung|loai tru|tru) (?:cac |mot )?(?:nguon|tai lieu|bang)\b|\bnguon (?:thu |so )?(?:mot|hai|ba|\d+)\b|\bmoc \d+',t):
        return ask('Yêu cầu giới hạn nguồn hoặc chọn mốc riêng. Hãy xem danh sách nguồn và chọn mốc bằng tay. Không tự thay phạm vi.')
    if re.search(r'\b(?:khong(?: can)?|dung|bo qua)\s+(?:(?:lam|soan|tao|viet|chuan bi)\s+)?(?:slide[s]?|trang chieu|bai giang|giao an|bai tap|loi binh|bang thong ke)\b',t):
        if not has('kiem chung','doi chieu so lieu','xac minh'):
            return ask('Có yêu cầu loại trừ một sản phẩm. Hãy xác định rõ bước cần thực hiện.')
        t=re.sub(r'\b(?:khong(?: can)?|dung|bo qua)\s+(?:(?:lam|soan|tao|viet|chuan bi)\s+)?(?:slide[s]?|trang chieu|bai giang|giao an|bai tap|loi binh|bang thong ke)\b',' ',t)
    if has('dang bai','cong bo','gui','xoa','thu hoi','cap quyen','du lieu that','dong bo','upload','tai len','xuat ban','tren mang','dung lam','khong lam','khong can','dung gui','trich dan','ho so ca nhan','internet','bai bao','luan van','xuat file','powerpoint','word','khong viet','dung viet'):
        return ask('Chỉ xem thử nội bộ với dữ liệu giả lập. Hãy xác định một sản phẩm để xem.')
    if has('ap luc nuoc','duong ong','ap luc khi','ap luc tai chinh','ap luc hoc tap','ap luc thi cu'):
        return ask('Chủ đề này nằm ngoài hai bảng khảo sát đang có.')
    jobs=has('ap luc nghe nghiep','ap luc cong viec','job','ung pho voi ap luc','trao doi voi dong nghiep','ve ap luc','cua giao vien khi gap ap luc')
    if has('ap luc') and not has('nuoc','khi','ong','hoc tap'):jobs=True
    iep=has('hoa nhap','ke hoach giao duc ca nhan','iep','ke hoach ca nhan','khuyet tat')
    profiles=profiles if profiles is not None else {**TOPICS,**load_profiles()}
    def fold(s):return ' '.join(''.join(c for c in unicodedata.normalize('NFD',s.casefold().replace('đ','d')) if not unicodedata.combining(c)).split())
    explicit=[k for k in profiles if has(fold(k))]
    direct=[k for k,m in profiles.items() if has(fold(m['title']),fold(m['term']),*[fold(x) for x in m.get('triggers',[])])]
    focused=[k for k,m in profiles.items() if any(has(fold(t)) for t in m.get('triggers',[]) if t!=m['title'])]
    if len(focused)==1 and len(direct)>1 and (' dang gap ' in t or ' co hoc sinh ' in t or ' trong lop ' in t):direct=focused
    active=set(direct+explicit)
    if not active:active=set((['JOB'] if jobs else [])+(['IEP'] if iep else []))
    if len(active)!=1 or (jobs and iep and not explicit):return ask('Chưa xác định duy nhất một hoạt động. Hãy dùng mã đề tài hoặc khai báo bảng mới.')
    selected=next(iter(active))
    if (selected=='JOB' and iep or selected=='IEP' and jobs):return ask('Cần chọn một hoạt động để đối chiếu.')
    t=t.replace('du gio','du_gio').replace('trong gio day','trong_gio_day')
    t=t.replace('ba muoi phut','30 phut')
    if len(re.findall(r'\bphut\b',t))!=len(re.findall(r'\b30\s*phut\b',t)) or any(x!='30' for x in re.findall(r'(\d+)\s*phut\b',t)) or has('tiet','gio','mot tieng'):
        return ask('Học liệu hiện chỉ có chuyên đề 30 phút. Xin xác định lại thời lượng.')
    roles={'slides':['trang chieu','slide','slides','trinh chieu'],
        'assessment':['bai tap','de kiem tra','rubric','de thi','cham diem'],
        'teaching':['ke hoach day hoc','giao an','bai giang','ke hoach bai day','to chuc lop'],
        'curriculum':['de cuong chuyen de','chuong trinh','chuan dau ra'],
        'reviewer':['phan bien','soat van phong','ra soat van phong'],
        'verifier':['doi chieu loi binh','kiem chung','doi chieu so lieu','xac minh'],
        'writing':['viet','bien tap','loi binh','cau dai','viet lai'],
        'statistics':['thong ke','tan so','tinh ty le','mau so','bao nhieu giao vien','bao nhieu nguoi','may giao vien'],
        'methodology':['chi bao','phuong phap','phieu khao sat','thiet ke khao sat'],
        'research':['cau hoi nghien cuu','muc tieu nghien cuu'],
        'literature':['tai lieu','nguon','tong quan','tim kiem','so sanh'],
        'assistant':['dieu phoi','toan bo','12 skill']}
    found=[k for k,words in roles.items() if has(*words)]
    if has('chi kiem chung','kiem chung so lieu','xac minh so lieu') and 'verifier' in found:found=['verifier']
    if not found:return ask('Chưa rõ sản phẩm cần xem. Có thể chọn lời bình, bảng tần số hoặc bài giảng.')
    if has('ban 1','ban 2','phien ban','bang cu','bang moi'):return ask('Hãy chọn bản số liệu bằng nút trên màn hình rồi giao việc lại.')
    return dict(ready=True,project=selected,roles=found,role=found[0],
           variant=1 if has('cach hai','cach 2','lap gioi han') else 0 if has('cach mot','cach 1','lap thuat ngu') else None,
           only=found==['verifier'],message=profiles[selected]['title']+' · '+('Chỉ kiểm chứng trên bảng đang chọn. Không soạn học liệu.' if found==['verifier'] else 'Đọc bảng chính và xác nhận trước khi chạy.'))
