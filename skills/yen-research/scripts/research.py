"""Replay a mock literature handoff and test descriptive questions, Python 3.9+."""
import argparse
import json
from pathlib import Path
import sys

BASE=Path(__file__).resolve().parents[1]
if not (BASE/"scripts/literature.py").is_file():
    sys.path.insert(0,str(BASE.parent/"yen-literature/scripts"))
import literature as lib


def analyze(packet):
    lib.keys(packet,"mode project scope_id aim catalog report")
    lib.require(packet["mode"]=="simulation","Chỉ nhận mô phỏng.")
    data=packet["catalog"]
    expected=lib.search(data)
    scope=expected["scope"]
    lib.require(packet["project"]==expected["project"] and packet["scope_id"]==scope["id"],
                "Sai đề tài hoặc phạm vi cần phân tích.")
    lib.require(lib.digest(expected)==lib.digest(packet["report"]),"Không tái lập được bảng đọc. Kiểm lại phiên bản kho.")
    aim=packet["aim"]
    lib.require(aim in ("describe","causal","effectiveness"),"Mục tiêu chưa được hỗ trợ.")
    matrix=[]
    for item in scope["topics"]:
        evidence=[p for p in expected["evidence"] if p["topic"]==item["id"]]
        full=sorted({p["study"] for p in evidence if p["access"]=="full"})
        observations=sorted({p["observation"] for p in evidence})
        alerts=[a for a in expected["version_alerts"] if a["topic"]==item["id"]]
        other=[p for p in expected["version_evidence"] if p["status"]=="duplicate" and p["topic"]==item["id"]]
        if alerts:
            status="version_check"
            limit="Có khác biệt về chủ đề hoặc ghi nhận giữa các bản. Đọc lại từng đoạn trước khi đề xuất."
        elif not evidence:
            status="no_evidence"
            limit="Chưa có đoạn đủ điều kiện trong lần tìm này. Rà lại thuật ngữ, phạm vi và tài liệu chờ đọc."
        elif not full:
            status="limited_access"
            limit="Chỉ có tóm tắt hoặc đoạn trích cho chủ đề này. Cần đọc toàn văn trước khi đánh giá phương pháp."
        else:
            status="review_scope"
            limit="Đối chiếu cách đo, nhóm trả lời và thời điểm trước khi so sánh. Không suy rộng ngoài tập đọc."
        if len(observations)>1:
            limit+=" Các nhãn ghi nhận khác nhau chưa chứng minh kết quả mâu thuẫn."
        direction=None
        if evidence and not alerts and aim=="describe":
            topic=item["label"]
            people=scope["population"]
            context=scope["context"]
            direction=dict(question=f"Nhóm {people} tự báo cáo như thế nào về {topic} {context}?",
                           objective=f"Mô tả {topic} theo lời tự báo cáo của {people} {context}.",
                           respondent=people,unit="Từng người trả lời, cần tác giả xác nhận.",
                           needed=f"Câu hỏi riêng về {topic}, mốc thời gian, phương án, số trả lời hợp lệ và quyền sử dụng.",
                           boundary="Chỉ phản ánh tự báo cáo. Chưa xác nhận hành vi quan sát, hiệu quả hoặc nguyên nhân.")
        matrix.append(dict(topic=item["id"],label=item["label"],status=status,studies=sorted({p["study"] for p in evidence}),
                           other_versions=other,version_alerts=alerts,full=full,observations=observations,evidence=evidence,limit=limit,proposal=direction))
    if aim!="describe":
        stage="design_needed"
        next_action="Chưa đủ căn cứ đánh giá tác động. Cần thiết kế so sánh và xem xét các cách giải thích khác."
    elif expected["version_alerts"]:
        stage="version_check"
        next_action="Kiểm tra các phiên bản khác nhau. Chưa chuyển chủ đề bị ảnh hưởng sang thiết kế."
    elif not expected["evidence"]:
        stage="search_needed"
        next_action="Kiểm tra phạm vi tìm và khả năng truy cập trước khi nêu vấn đề nghiên cứu."
    else:
        stage="options_only"
        next_action="Đề nghị tác giả chọn trọng tâm, xác nhận đối tượng, mốc thời gian, chỉ báo và quyền tiếp cận."
    return dict(version="0.5",mode="simulation",project=expected["project"],scope=scope,
                catalog=expected["catalog"],fingerprint=expected["fingerprint"],log=expected["log"],
                stage=stage,aim=aim,matrix=matrix,version_comparisons=expected["version_comparisons"],limits=expected["limits"],
                pending=[r["record"] for r in expected["inventory"] if r["status"] in ("pending","hold")
                         or r["record"] in {a["record"] for a in expected["version_alerts"]}],
                gap="Chưa xác lập khoảng trống của lĩnh vực. Kết quả chỉ phản ánh kho và truy vấn đã ghi.",
                contribution=("Nếu có dữ liệu phù hợp, có thể mô tả riêng từng nội dung tự báo cáo trong bối cảnh đã chọn."
                              if stage=="options_only" else None),
                next_action=next_action,author_confirmed=False,can_publish=False,reuse="historical_only")


def reuse(data):
    import source_state
    lib.keys(data,"analysis sources")
    decision=source_state.check(data["sources"])
    lib.require(decision["operation"]=="read" and decision["can_reuse_simulation"],
                "Nguồn chưa đủ điều kiện. Xem check-sources để biết từng lý do.")
    packet=data["analysis"]
    lib.require(lib.digest(packet["catalog"])==decision["fingerprint"],"Không cùng phiên bản kho.")
    result=analyze(packet)
    result.update(source_check=decision,reuse="checked_simulation")
    return result


def sample(aim="describe"):
    data=json.loads(lib.SAMPLE.read_bytes())
    return dict(mode="simulation",project=data["project"],scope_id=data["scope"]["id"],
                aim=aim,catalog=data,report=lib.search(data))


def demo():
    return analyze(sample())


if __name__=="__main__":
    sys.stderr.reconfigure(encoding="utf8")
    sys.stdout.reconfigure(encoding="utf8")
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=["demo","packet","prepare","analyze","reuse"])
    args=parser.parse_args()
    try:
        if args.action=="packet":
            out=sample()
        elif args.action=="demo":
            out=demo()
        else:
            payload=json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
            if args.action=="reuse":
                out=reuse(payload)
            elif args.action=="prepare":
                lib.keys(payload,"mode project scope_id aim catalog")
                payload["report"]=lib.search(payload["catalog"])
                analyze(payload)
                out=payload
            else:
                out=analyze(payload)
        print(json.dumps(out,ensure_ascii=False,indent=2))
    except (ValueError,KeyError,TypeError,OSError) as exc:
        parser.error(str(exc))
