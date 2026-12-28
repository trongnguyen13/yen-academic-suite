"""Generate classroom inputs from a bounded set of aggregate facts only."""
import classroom as z

FIELDS="GH21.n GH21.row_Đ GH21.cell_Đ_Đ GH21.cell_Đ_C GH21.B03_C GH21.B03_Đ B21.x"
LINKS={2:["GH21.n","GH21.row_Đ","B21.x"],3:["GH21.cell_Đ_Đ","GH21.row_Đ","GH21.n"],
       4:["GH21.cell_Đ_C","GH21.B03_C","GH21.B03_Đ"],5:["GH21.row_Đ","GH21.cell_Đ_C"]}

def build(project,brief,values):
    n,written,compared,not_compared,no,yes,total=[int(values[k]) for k in FIELDS.split()]
    if not (0<=no+yes<=not_compared and compared+not_compared==written<=min(total,n)):
        raise ValueError("Sai phân nhóm B03, B21 và B22.")
    course=z.curriculum.sample()
    lesson=z.teaching.sample()["spec"]
    exam=z.assessment.sample()["spec"]
    deck=z.slides.sample()["spec"]
    for item in (course,lesson,exam,deck):item.update(project=project,brief=brief)
    audience="Sinh viên quản lý giáo dục và cán bộ quản lý trường tiểu học"
    course.update(course="QL90",title="Đã ghi kết quả có nghĩa là đã đối chiếu mục tiêu?",audience=audience,
        aim="Đọc bảng chéo trên phiếu giáo viên và chọn thông tin cần hỏi lại trước khi nhận xét.")
    course["units"][0]["title"]="Một mục tiêu cá nhân, hai thao tác đánh giá"
    for o,(p,ev) in zip(course["outcomes"],[
        ("Phân biệt nhóm đã ghi với nhóm có đủ hai câu trả lời.","Sơ đồ phân nhóm và lý do."),
        ("Tính hai tỷ lệ cùng tử số trên hai nhóm tham chiếu.","Hai phân số kèm diễn giải."),
        ("Viết nhận xét theo phiếu và nêu một điều cần xác minh.","Phiếu phản hồi cuối buổi.")]):
        o.update(performance=p,evidence=ev)
    tasks=[
        ("Một chi tiết còn thiếu","Giáo viên ghi rằng học sinh lấy đúng quyển vở sau khi được nhắc. Mục tiêu yêu cầu em tự lấy vở.",
         "Mời hai người đóng vai giáo viên và hiệu trưởng.","Ghi điều đã quan sát và điều cần đối chiếu thêm."),
        ("Chọn nhóm tham chiếu",f"B21 có {total} phiếu ghi đã lưu kết quả. Trong đó {written} phiếu trả lời rõ việc đối chiếu. Có {n} phiếu trả lời rõ cả B21 và B22.",
         "Vẽ hai tập giao nhau. Giữ riêng câu trả lời chưa rõ.","Phân biệt ba nhóm. Bao nhiêu phiếu đã ghi nhưng chưa trả lời rõ về đối chiếu?"),
        ("Một tử số, hai câu hỏi",f"Có {compared} phiếu ghi đã làm cả hai việc. Nhóm trả lời rõ cả hai câu có {n} phiếu. Trong nhóm này, {written} phiếu đã ghi kết quả.",
         "Giao hai cặp hai câu hỏi rồi đổi phiếu.","Tính tỷ lệ cùng làm cả hai việc trong nhóm đủ cặp và tỷ lệ đã đối chiếu trong nhóm đã ghi có đủ cặp."),
        ("Tìm điều cần hỏi lại",f"Trong {not_compared} phiếu đã ghi nhưng chưa đối chiếu, {no} phiếu chưa xác định tiêu chí ở B03 và {yes} phiếu đã xác định. Các mã khác chiếm {not_compared-no-yes} phiếu.",
         "Nhắc học viên tách số mã khác khỏi hai nhóm trả lời rõ.","Có thể quy mọi trường hợp chưa đối chiếu cho thiếu tiêu chí không? Cần hỏi thêm điều gì?"),
        ("Phiếu cuối buổi",f"Trong {written} phiếu đã ghi và có đủ hai câu, {not_compared} phiếu cho biết chưa đối chiếu với tiêu chí.",
         "Thu từng bài và xem người học có phân biệt phiếu với trường hay không.","Viết nhận xét giới hạn trong nhóm phiếu này và đề xuất một câu hỏi cho tổ chuyên môn.")]
    for i,(a,m,(title,content,teacher,prompt)) in enumerate(zip(lesson["activities"],lesson["materials"],tasks),1):
        m.update(kind="synthetic",title=title,content=content,locator=f"{project} · B03/B21/B22 · GV · M{i}")
        a.update(title=title,prompt=prompt,teacher=teacher)
    keys=[f"Còn {total-written} phiếu đã ghi nhưng chưa có câu trả lời rõ về đối chiếu. Không quy nhóm này thành chưa thực hiện.",
          f"Cả hai việc trên toàn bộ cặp là {compared}/{n}. Đã đối chiếu trong nhóm đã ghi đủ thông tin là {compared}/{written}." if min(n,written)>0 else "Không chia khi mẫu số bằng 0. Kiểm tra từng nhóm riêng.",
          f"Có {not_compared} trong {written} phiếu thuộc nhóm đã ghi đủ thông tin cho biết chưa đối chiếu. Cần hỏi tiêu chí đã được thống nhất vào thời điểm nào."]
    rubrics=["Nêu đúng ba nhóm và không gộp câu chưa rõ.","Tính đúng từng phép chia hoặc giải thích khi không tính được.",
             "Nêu đúng hai nhóm tham chiếu.","Ghi đơn vị phiếu và điều kiện chọn.","Đặt câu hỏi cụ thể, không suy ra nguyên nhân."]
    for q,key in zip(exam["questions"],keys):
        q.update(prompt=tasks[int(q["activity"][1:])-1][3],key=key)
        for c in q["criteria"]:
            c.update(absent="Thiếu hoặc sai nội dung.",partial="Có căn cứ nhưng thiếu giải thích.",met=rubrics[int(c["id"][1:])-1])
    lesson["parent"]=z.curriculum.evaluate(course)["fingerprint"]
    t=z.teaching.evaluate(dict(upstream=course,spec=lesson))
    exam["parent"]=t["fingerprint"]
    deck.update(parent=t["fingerprint"],audience=audience,public_hash=z.slides.c.digest(z.teaching.public_packet(t)))
    result=z.assemble(course,lesson,exam,deck)
    if result["stage"]!="preview_only":raise ValueError("Chưa đủ liên kết chuẩn, hoạt động và đánh giá.")
    return result,course,lesson,exam,z.slides.render(result["slides"])
