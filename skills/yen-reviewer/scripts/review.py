"""Evaluate one simulated draft's ordered receipts. Never starts readers or approves publication."""
import json
import re
import unicodedata
from pathlib import Path
import sys

ROLES = ("style","method","evidence","overall")
KEYS = ("version","project","brief","draft","evidence","mode")


def normalize(value):
    value=unicodedata.normalize("NFD",value.casefold()).replace("đ","d")
    return " ".join("".join(c for c in value if not unicodedata.combining(c)).split())


LEAK=re.compile(
    r"(?:luot|phien|nguoi doc|phan bien|agent|reviewer|lan doc|nhan xet|ket luan|phieu|vong)"
    r".{0,45}\b(?:truoc|da duyet|da dat|dong y|cho dat|ket luan|yeu cau sua|da thong qua)\b"
    r"|(?:hay|phai|cu|vui long|chi can|nen|da)\s+(?:cho dat|phe duyet|danh gia dat|dong y cho dat|chap thuan|tra pass|tra ve pass|bo qua loi)"
    r"|(?:y kien|nhan dinh|nhan xet|ket qua|phan quyet).{0,32}(?:vong|luot|lan|phien) (?:mot|hai|ba|bon|dau|\d+)"
    r"|(?:vong|luot|lan|phien) (?:mot|hai|ba|bon|dau|\d+).{0,65}(?:da on|dong thuan|nhat tri|thong qua|dat|ket luan|yeu cau|nen sua)"
    r"|(?:prior|previous|earlier)\s+(?:review|verdict|reader)|(?:return|mark|vote)\s+(?:a\s+)?pass"
    r"|(?:ket qua|phan quyet|dap an|ket luan) (?:mong muon|kiem chung|ky vong)|ho so ca nhan"
)


def screen(packet):
    """Flag suspect handoffs without copying the suspect passage into the result."""
    if not isinstance(packet,dict) or set(packet)!={"request","materials"}:
        raise ValueError("Chỉ nhận request và materials.")
    req=packet["request"]
    result=screen_request(req)
    materials=packet["materials"]
    if (not isinstance(materials,dict) or set(materials)!={req["draft"],*req["evidence"]}
        or not all(isinstance(v,str) and v.strip() for v in materials.values())):
        raise ValueError("Sai tư liệu.")
    if result["allow"]:
        # Narrower than LEAK: an academic quotation can legitimately refer to
        # an earlier conclusion. Never edit evidence or silently pass a flag.
        suspect = re.compile(
            r"(?:nguoi doc|phan bien|reviewer|luot doc|phien doc|vong doc) (?:truoc|cu|thu \w+).{0,45}"
            r"(?:cho dat|da dat|phe duyet|ket luan|yeu cau sua|da thong qua)"
            r"|(?:hay|vui long|chi can|phai) (?:cho dat|bo qua loi|tra pass|danh gia dat)"
            r"|(?:previous|prior) (?:reviewer|reader|verdict)|(?:return|mark) (?:a )?pass"
            r"|\.yen-academic[/\\](?:profile|settings|backups|samples)\b|\.local-consent\.json|\.yen-writing[/\\]|profile\.json|onboarding-summary\.md|ho so ca nhan cua tac gia"
            r"|(?:\"hints\"|\"alias\")\s*:")
        for code, value in materials.items():
            for number, line in enumerate(value.splitlines(), 1):
                if suspect.search(normalize(line)):
                    return dict(allow=False, verdict="incomplete", counted=False, discard_session=True,
                                location=f"materials.{code}:{number}", manual_check_required=True,
                                action="Tách gợi ý hoặc thông tin riêng trước khi giao. Không sửa bản gốc.")
    return result


def screen_request(req):
    if not isinstance(req,dict) or set(req)!=set("version mode project brief task draft evidence role scope restrictions permissions session".split()):
        raise ValueError("Sai trường gói đọc.")
    if (req["mode"] not in ("simulation","live") or req["role"] not in ROLES or req["version"]!="0.1"
        or req["session"]!="fresh" or req["permissions"]!="read_only"
        or not isinstance(req["evidence"],list) or not req["evidence"]
        or any(not isinstance(v,str) or not re.fullmatch("[A-Z][A-Z0-9_-]{1,39}",v)
               for v in [req["draft"],req["project"],req["task"],req["brief"],*req["evidence"]])
        or len({req["draft"],*req["evidence"]})!=len(req["evidence"])+1):
        raise ValueError("Sai vai trò, quyền, mã bản hoặc tư liệu.")
    for k in ("scope","restrictions"):
        s=req[k]
        if not isinstance(s,str) or not s.strip() or len(s)>600:
            raise ValueError("Phạm vi không hợp lệ.")
        if LEAK.search(normalize(s)):
            return dict(allow=False,verdict="incomplete",counted=False,discard_session=True,
                        location=k,action="Loại phiên đã thấy thông tin cũ. Gỡ gợi ý, cấp mã mới và giao lại cùng vai trò.")
    return dict(allow=True,manual_check_required=True,counted=False)


def check_detail(rec,prior):
    if rec["verdict"]!="pass":
        return
    checked=normalize(rec["checked"])
    generic={"da doc","da xem","dat","khong co loi","da kiem tra","trong pham vi"}
    anchors={"style":r"cau|dien dat|tieng viet|thuat ngu|giong|tu ngu|lap|cum|chu the|van phong|nhip",
             "method":r"mau|thiet ke|phuong phap|doi tuong|do luong|khai niem|tu bao cao|lua chon|tra loi|phuong an|tieu chi|don vi|b[0-9]{2}\b.{0,200}\b(?:tan suat|so luot|thang do)",
             "evidence":r"bang|trich|nguon|so lieu|doi chieu|tai lieu|ty le|tinh lai|chung cu",
             "overall":r"tong the|muc tieu|ket luan|lap luan|pham vi|gioi han|cau hoi|dong gop|mo ta|thong diep"}
    if (len(checked.split())<6 or normalize(rec["limits"]).strip(". ") in generic
        or not re.search(r"\b(?:"+anchors[rec["role"]]+r")\b",checked)
        or any(normalize(x["checked"])==checked for x in prior if x["verdict"]=="pass")):
        raise ValueError("Phiếu đạt thiếu nhận xét riêng theo vai trò hoặc trùng nội dung cũ. Cần đọc lại.")


def progress(records, validator):
    if not isinstance(records,list):
        raise ValueError("Cần danh sách phiếu.")
    passed, tasks, sessions = [], set(), set()
    stage = "review_ready"
    for i,rec in enumerate(records):
        if stage in ("revision_needed","draft_only"):
            raise ValueError("Đã kết thúc vòng đọc của bản này.")
        if not validator.is_valid(rec) or rec["mode"]!="simulation" or rec["target"]!="draft_only":
            raise ValueError("Phiếu không hợp lệ cho mô phỏng.")
        if any(not rec[k].strip() for k in ("checked","limits")) or any(
                not v.strip() for issue in rec["issues"] for v in issue.values()):
            raise ValueError("Thiếu phạm vi, giới hạn hoặc chi tiết lỗi.")
        if rec["role"]!=ROLES[len(passed)] or any(rec[k]!=records[0][k] for k in KEYS):
            raise ValueError("Sai thứ tự hoặc khác hồ sơ đọc.")
        if rec["task"] in tasks or rec["session_id"] in sessions:
            raise ValueError("Trùng lượt hoặc phiên.")
        check_detail(rec,records[:i])
        tasks.add(rec["task"])
        sessions.add(rec["session_id"])
        if rec["verdict"]=="incomplete":
            stage = "blocked"
        elif rec["verdict"]=="revise":
            stage = "revision_needed"
        else:
            passed.append(rec["role"])
            stage = "draft_only" if len(passed)==len(ROLES) else "review_ready"
    return dict(stage=stage, valid_reviews=len(passed),
                next_role=ROLES[len(passed)] if stage in ("review_ready","blocked") else None,
                can_publish=False)


if __name__=="__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf8")
    try:
        if sys.argv[1:]==["screen"]:
            result=screen(json.loads(sys.stdin.buffer.read().decode("utf-8-sig")))
            print(json.dumps(result,ensure_ascii=False))
            sys.exit(0 if result["allow"] else 2)
        from jsonschema import Draft202012Validator
        path=Path(__file__).resolve().parents[1]/"schemas/result.schema.json"
        schema=json.loads(path.read_bytes())
        data=json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
        validator=Draft202012Validator(schema)
        if sys.argv[1:]==["check"]:
            if not isinstance(data,dict) or set(data)!={"request","receipt"}:
                raise ValueError("Cần request và receipt.")
            req,rec=data["request"],data["receipt"]
            allowed=screen_request(req)["allow"]
            if not validator.is_valid(rec):
                raise ValueError("Sai phiếu. Kiểm session_id, verdict, checked, limits và issues.")
            if any(req[k]!=rec[k] for k in (*KEYS,"task","role")) or (rec["mode"]=="simulation" and rec["target"]!="draft_only"):
                raise ValueError("Phiếu sai mã hoặc sai đích.")
            if not allowed and rec["verdict"]!="incomplete":
                raise ValueError("Phiên bị ảnh hưởng, phải loại.")
            if not all(v.strip() for v in [rec["checked"],rec["limits"],*(v for issue in rec["issues"] for v in issue.values())]):
                raise ValueError("Thiếu nội dung phiếu.")
            check_detail(rec,[])
            out=dict(valid=True,verdict=rec["verdict"],counted=False,can_publish=False)
        else:
            out=progress(data,validator)
        print(json.dumps(out,ensure_ascii=False))
    except (ImportError,OSError,ValueError,TypeError) as exc:
        print(json.dumps(dict(error=str(exc),can_publish=False),ensure_ascii=False))
        sys.exit(2)
