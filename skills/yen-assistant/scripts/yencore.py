"""Yen Academic Core 0.13.1. Local simulation only. No profile access."""
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import stat
import tempfile
import sys
from functools import lru_cache

RELEASE=json.loads((Path(__file__).resolve().parents[1]/"release.json").read_bytes())
VERSION=RELEASE["suite"]
CONTRACT=RELEASE["contracts"]["review"]


def pinned(name):
    return name+"@"+RELEASE["skills"][name]["version"]

MODE = "simulation"
DISCARD=("contaminated","invalid_receipt","unavailable")
SCOPES = {
    "summary": "Mô tả tỷ lệ giáo viên tự báo cáo căng thẳng trong tuần qua ở Bảng E01.",
    "short": "Viết một câu mô tả tỷ lệ trả lời Có ở Bảng E01.",
}
LIMIT = "Chỉ mô tả nhóm trả lời. Không suy ra cách ứng phó."
BASE = Path(__file__).resolve().parents[1]
SAMPLES = (BASE.parent if BASE.name == "core" else BASE) / "examples"
if BASE.name == "core":
    for skill in ("yen-verifier","yen-reviewer","yen-literature","yen-research","yen-methodology","yen-statistics",*RELEASE["classroom_routes"]["classroom"]):
        sys.path.insert(0,str(BASE.parent/"skills"/skill/"scripts"))
import verify
import review

SOURCES = {
    "D01": "2a564e5f9a3145215ac568e025ce9c8c241f71d6752ce2a1ff166e9e3e635eaa",
    "D02": "3738851c86e9ba36350bb397f64bfd753571259919d35155861e0e6ee69ee5d9",
    "E01": "671947ca67b50c458e8c4b65d383c8fcb0df7cadbfa2ba00ada4681c37d1f13d",
}
ENTRIES = {"direct": "yen-writing", "assistant": "yen-assistant"}
INTENTS = {
    "verify": ("check_only", "Đối chiếu số liệu hoặc nguồn, trả báo cáo."),
    "review": ("peer_review", "Phản biện độc lập bốn vai trò, không tự sửa."),
    "comment": ("read_only", "Chỉ nêu nhận xét, không biên tập."),
    "write": ("authoring", "Làm rõ, xác nhận, soạn, kiểm chứng và phản biện."),
    "rewrite": ("authoring", "Xác nhận phạm vi sửa và giữ nguyên bản gốc."),
    "restore": ("versions", "Khôi phục thành một bản nháp mới khi có yêu cầu."),
    "literature": ("reading","Tìm và lập bảng bằng chứng, phân biệt mức đọc."),
    "research": ("planning","Đối chiếu vấn đề, câu hỏi, mục tiêu và giới hạn của bằng chứng đã có."),
    "explore": ("exploration","Tìm, đọc rồi đề xuất hướng nghiên cứu có giới hạn."),
    "write_review": ("authoring","Tìm và đọc trước, chờ xác nhận phạm vi viết tổng quan."),
    "methodology": ("design","Rà thiết kế, mẫu, chỉ báo và điều kiện thu thập."),
    "statistics": ("analysis","Kiểm dữ liệu, tính chỉ số và truy mẫu số."),
    "survey": ("survey","Kiểm thiết kế và quy tắc trước khi phân tích khảo sát."),
    "survey_article": ("authoring","Đối chiếu dữ liệu, lập bảng, xác nhận phạm vi rồi viết, kiểm chứng và phản biện."),
    "write_results": ("authoring","Rà thiết kế và phân tích, chờ xác nhận trước khi viết kết quả."),
    "curriculum": ("curriculum","Đề xuất đề cương, chuẩn đầu ra và minh chứng."),
    "teaching": ("teaching","Lập kế hoạch bài học, hoạt động và học liệu."),
    "assessment": ("assessment","Lập ma trận, câu hỏi, tiêu chí và nêu phần chưa đo."),
    "slides": ("slides","Dựng bài trình chiếu từ nội dung đã chốt, kèm ghi chú và nguồn."),
    "classroom": ("classroom","Nối chuẩn, hoạt động, minh chứng, đánh giá và trình chiếu."),
}


class Refused(ValueError):
    pass


def require(ok, message):
    if not ok:
        raise Refused(message)


WRITER = RELEASE["skills"]["yen-writing"]["version"]
SPECIALISTS = tuple(map(pinned, RELEASE["writing_routes"]["write"]))


def plan(intent, entry="assistant", writing=WRITER):
    require(intent in INTENTS and entry in ENTRIES, "Không nhận diện được luồng hoặc điểm vào.")
    require(writing in (WRITER,*RELEASE["legacy_writing"]),"Chưa thử phiên bản viết này.")
    flow, label = INTENTS[intent]
    writer = "yen-writing@" + writing
    steps = []
    owner=ENTRIES[entry]
    literature, research = pinned("yen-literature"), pinned("yen-research")
    method,stats = pinned("yen-methodology"), pinned("yen-statistics")
    if intent in RELEASE["classroom_routes"]:
        group=RELEASE["classroom_routes"][intent]
        steps=list(map(pinned,group))
        if entry=="direct":
            owner=group[0] if intent!="classroom" else "yen-teaching"
        return dict(owner=owner,intent=intent,flow=flow,summary=label,steps=steps,provider=steps[0],
                    needs_confirmation=False,requires_content_confirmation="yen-slides" in group,
                    can_grade=False,can_publish=False)
    if intent in ("literature","research","explore"):
        steps={"literature":[literature],"research":[research],"explore":[literature,research]}[intent]
        if entry=="direct":
            owner="yen-literature" if intent=="literature" else "yen-research"
    elif intent in ("methodology","statistics","survey"):
        steps={"methodology":[method],"statistics":[stats],"survey":[method,stats]}[intent]
        if entry=="direct":
            owner="yen-statistics" if intent=="statistics" else "yen-methodology"
    elif intent in ("verify","review","comment"):
        provider = SPECIALISTS[0 if intent=="verify" else 1]
        steps = [writer if writing!=WRITER and entry=="direct" else provider]
    elif flow in ("authoring","versions"):
        steps = {"write_review":[literature,writer],"write_results":[method,stats,writer],"survey_article":[method,stats,writer]}.get(intent,[writer])
        if flow=="authoring" and writing==WRITER:
            steps.extend(SPECIALISTS)
    return {"owner": owner, "intent": intent, "flow": flow, "summary": label,
            "needs_confirmation": flow == "authoring", "steps": steps,
            "provider": steps[0] if steps else None}


def current_research(design,analysis=None,sources=None):
    import research,source_state
    result=research.reuse(dict(analysis=research.sample() if analysis is None else analysis,
                               sources=source_state.sample() if sources is None else sources))
    check_research(result,design)
    return result["source_check"]


def _required_fields(packet, names, label):
    require(isinstance(packet,dict),label+" phải là một đối tượng dữ liệu.")
    missing=[k for k in names.split() if k not in packet]
    if missing:
        raise Refused(label+" thiếu "+", ".join(missing)+
                      ". Tạo lại gói từ danh mục và phạm vi đã kiểm quyền. Không tự bổ sung trường thiếu.")


def _text_fields(packet, names, label):
    _required_fields(packet,names,label)
    for key in names.split():
        require(isinstance(packet[key],str) and packet[key].strip(),label+" có trường không hợp lệ "+key+".")


def check_research(source,design):
    """Validate at the boundary before using any field. A legacy summary is not authority."""
    label="Gói nghiên cứu"
    if isinstance(source,dict) and set(source)=={"records","studies","reuse","matrix","can_publish"}:
        label="Gói tóm tắt 8.2"
    _required_fields(source,"mode project scope catalog fingerprint stage matrix",label)
    _text_fields(source,"mode project catalog fingerprint stage",label)
    _text_fields(source["scope"],"id population context","Phạm vi nghiên cứu")
    _required_fields(design,"mode project scope origin population context objectives","Thiết kế")
    _text_fields(design,"mode project scope population context","Thiết kế")
    _text_fields(design["origin"],"catalog fingerprint","Xuất xứ thiết kế")
    require(isinstance(source["matrix"],list) and isinstance(design["objectives"],list),
            "Bảng bằng chứng và mục tiêu phải ở dạng danh sách.")
    for row in source["matrix"]:
        _text_fields(row,"topic","Dòng bằng chứng")
        _required_fields(row,"proposal","Dòng bằng chứng")
        if row["proposal"] is not None:
            _text_fields(row["proposal"],"question objective","Đề xuất")
    for item in design["objectives"]:
        _text_fields(item,"id question objective","Mục tiêu")
    require(re.fullmatch("[0-9a-f]{64}",source["fingerprint"]) is not None,
            "Dấu danh mục không hợp lệ.")
    require(source.get("complete",True) is True,"Danh mục chưa đầy đủ. Hãy tra lại trước khi dùng.")
    require(source["mode"]==design["mode"]==MODE and source["stage"]=="options_only",
            "Không có hướng mô phỏng phù hợp.")
    require(source["project"]==design["project"] and source["scope"]["id"]==design["scope"] and
            source["catalog"]==design["origin"]["catalog"] and
            source["fingerprint"]==design["origin"]["fingerprint"],"Sai đề tài, phạm vi hoặc phiên bản nguồn.")
    for key in ("population","context"):
        require(source["scope"][key]==design[key],"Khác đối tượng hoặc bối cảnh.")
    proposals=[dict(id=x["topic"],question=x["proposal"]["question"],objective=x["proposal"]["objective"])
               for x in source["matrix"] if x["proposal"]]
    require(proposals==design["objectives"],"Mục tiêu hoặc câu hỏi đã thay đổi.")


def ratio(count, total):
    try:
        return verify.ratio(count,total)
    except ValueError as exc:
        raise Refused(str(exc)) from exc


def cycle(s):
    try:
        return review.progress(s["results"][s["cycle_start"]:],validator("result"))
    except ValueError as exc:
        raise Refused(str(exc)) from exc


def dump(data):
    return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def secure_path(path):
    path = Path(path).absolute()
    require(".." not in path.parts, "Không dùng đường dẫn đi ngược thư mục.")
    for p in (*reversed(path.parents), path):
        if p.exists() or p.is_symlink():
            meta = p.lstat()
            require(not p.is_symlink() and not getattr(meta, "st_file_attributes", 0) &
                    getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 1024),
                    "Không dùng liên kết chuyển hướng.")
    return path


def read_regular(path, limit=1024 * 1024):
    path = secure_path(path)
    meta = path.stat()
    require(stat.S_ISREG(meta.st_mode) and meta.st_nlink == 1 and meta.st_size <= limit,
            "Tệp không hợp lệ, quá lớn hoặc bị liên kết.")
    return path.read_bytes()


def material(code):
    require(code in SOURCES, "Chỉ nhận mã tài liệu mẫu của bộ mô phỏng.")
    raw = read_regular(SAMPLES / (code + ".md"))
    require(digest(raw) == SOURCES[code], "Tài liệu mẫu đã thay đổi.")
    return raw.decode("utf-8")


@lru_cache(maxsize=3)
def validator(kind):
    try:
        from jsonschema import Draft202012Validator
    except ImportError as exc:
        raise Refused("Cần jsonschema hỗ trợ Draft 2020-12. Không bỏ qua bước kiểm tra.") from exc
    require(kind in ("brief", "review", "result"), "Sai loại hợp đồng.")
    schema = json.loads(read_regular(BASE / "schemas" / (kind + ".schema.json")))
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema)


def validate(kind, data):
    require(validator(kind).is_valid(data), "Sai cấu trúc hợp đồng " + kind + ".")
    require(data["mode"] == MODE, "Core mô phỏng chỉ nhận mô phỏng.")
    if kind in ("review", "brief"):
        require(data["scope"] in SCOPES.values() and data.get("restrictions", data.get("limitations")) == LIMIT,
                "Gói đọc chỉ dùng nội dung mô phỏng đã định trước.")
    for value in data.values():
        if isinstance(value, str):
            require(value == value.strip() and value, "Giá trị trống hoặc có khoảng trắng thừa.")
    if kind == "brief" and data["approval"]:
        require(data["approval"]["brief"] == data["brief"], "Xác nhận khác bản tóm tắt.")
    if kind == "result":
        require(all(v.strip() for item in data["issues"] for v in item.values()), "Phiếu thiếu chi tiết.")
    return data


def correlation(a, b, keys):
    for key in keys:
        require(a[key] == b[key], "Không khớp trường " + key + ".")


def location(root, project):
    require(isinstance(project, str) and re.fullmatch(r"[A-Z][A-Z0-9_-]{1,31}", project),
            "Mã đề tài dùng 2–32 ký tự A–Z, 0–9, gạch dưới hoặc gạch nối.")
    return secure_path(Path(root) / ("sim-" + project))


def save(folder, data, previous):
    """A new immutable revision wins once, even with two writers."""
    rev = data["revision"]
    message = {"previous": previous, "data": data}
    raw = dump(message).encode("utf-8")
    require(len(raw) <= 900000, "Bản mô phỏng quá lớn. Hãy mở dự án thử mới.")
    commit = dump({"hash": digest(raw), **message}).encode("utf-8")
    with tempfile.NamedTemporaryFile(dir=folder, delete=False, prefix=".pending-") as f:
        temp = Path(f.name)
        f.write(commit)
        f.flush()
        os.fsync(f.fileno())
    try:
        os.link(temp, folder / f"{rev:06}.json")
    except FileExistsError as exc:
        raise Refused("Đã có bản mới hơn. Hãy đọc lại status.") from exc
    finally:
        temp.unlink()


def load(root, project):
    folder = location(root, project)
    files = sorted(p for p in folder.iterdir() if re.fullmatch(r"\d{6}\.json", p.name))
    require(files, "Chưa có đề tài mô phỏng.")
    prev = None
    for index, path in enumerate(files, 1):
        obj = json.loads(read_regular(path))
        hash_value = obj.pop("hash")
        require(hash_value == digest(dump(obj).encode("utf-8")) and obj["previous"] == prev,
                "Chuỗi phiên bản đã đổi.")
        state = obj["data"]
        require(path.name == f"{index:06}.json" and state["revision"] == index and
                state["project"] == project and state["mode"] == MODE and state["core"] == VERSION,
                "Phiên bản không liên tục, sai đề tài hoặc sai môi trường.")
        prev = hash_value
    require(state["owner"] in ENTRIES.values(), "Sai đầu mối.")
    if state["brief"]:
        brief = validate("brief", state["brief"])
        correlation(state, brief, ("project", "mode", "owner"))
        if brief["status"] == "confirmed":
            require(brief["approval"]["decision"] == state["decision"], "Thiếu quyết định đúng bản.")
    for record in state["results"]:
        validate("result", record)
        require(record["project"] == project and record["target"] == "draft_only",
                "Phiếu lịch sử không thuộc mô phỏng hiện tại.")
    if state["draft"]:
        for code in (state["draft"], "E01"):
            material(code)
    if state["pending"]:
        require(state["pending"] == packet(state, state["pending"]["task"]), "Phiếu đang chờ bị sai.")
    return state, prev


def start(root, project, entry="assistant"):
    route = plan("write", entry)
    folder = location(root, project)
    folder.mkdir(parents=True, exist_ok=False)
    state = {"project": project, "mode": MODE, "core": VERSION, "owner": route["owner"],
             "revision": 1, "stage": "clarifying", "brief": None, "decision": None,
             "draft": None, "pending": None, "results": [], "cycle_start": 0, "discarded": [], "audit": None, "last": "new"}
    save(folder, state, None)
    return status(state)


def approved(state):
    b = state["brief"]
    require(b and b["status"] == "confirmed" and b["approval"]["decision"] == state["decision"],
            "Chưa xác nhận bản tóm tắt hiện tại.")
    return b


def status(s, entry=None):
    if entry:
        require(entry in ENTRIES, "Sai cách gọi.")
    brief = s["brief"]
    out = {k: s[k] for k in ("project", "core", "mode", "owner", "stage", "revision", "draft")}
    progress = cycle(s)
    out.update(brief=brief, pending_task=(s["pending"] or {}).get("task"),
               discarded=len(s["discarded"]),responses=len(s["results"]), can_publish=False,
               valid_reviews=progress["valid_reviews"],
               next_role=progress["next_role"] if s["stage"] in ("review_ready","reviewing","blocked") else None,
               ask_again=not brief or brief["status"] != "confirmed")
    if entry:
        out["requested_via"] = entry
    if s["stage"] == "awaiting_confirmation":
        out["simulation_challenge"] = s["challenge"]
    out["next"] = {"clarifying": "propose", "awaiting_confirmation": "confirm",
                   "drafting": "draft", "verifying": "verify", "review_ready": "dispatch",
                   "reviewing": "receive", "blocked": "dispatch", "revision_needed": "draft",
                   "draft_only": "stop"}[s["stage"]]
    return out


def packet(s, task):
    brief = approved(s)
    require(s["draft"] and s.get("verified") == s["draft"], "Bản này chưa kiểm tra.")
    return validate("review", {"version": CONTRACT, "mode": MODE, "project": s["project"],
        "brief": brief["brief"], "task": task, "draft": s["draft"], "evidence": ["E01"],
        "role": cycle(s)["next_role"], "scope": brief["scope"], "restrictions": brief["limitations"],
        "permissions": "read_only", "session": "fresh"})


def handoff(s):
    require(s["stage"] == "reviewing" and s["pending"], "Không có lượt đọc đang chờ.")
    p = s["pending"]
    require(p == packet(s, p["task"]), "Sai gói chuyển giao.")
    packet_out={"request": p, "materials": {key: material(key) for key in [p["draft"], *p["evidence"]]}}
    require(review.screen(packet_out)["allow"],"Gói chứa nhận xét cũ. Cần giao lại.")
    return packet_out


def make_brief(s, scope, limitations):
    for text in (scope, limitations):
        require(isinstance(text, str) and text.strip() == text and text.isprintable(),
                "Chỉ dùng một dòng tóm tắt giả lập.")
    return validate("brief", {"version": CONTRACT, "mode": MODE, "project": s["project"],
        "owner": s["owner"], "scope": scope, "limitations": limitations,
        "brief": f"B{s['revision']+1:04}", "approval": None, "status": "pending"})


def act(root, project, revision, action, **params):
    s, prev = load(root, project)
    stage = s["stage"]
    if action == "receive":
        reply = validate("result", params["result"])
        require(not any(r["task"]==reply["task"] or r["session_id"]==reply["session_id"] for r in s["discarded"]),
                "Nhiệm vụ hoặc phiên đã bị loại.")
        for record in s["results"]:
            if record["task"] == reply["task"]:
                require(record == reply, "Phiếu đã nhận với nội dung khác.")
                return dict(status(s), duplicate=True)
            require(record["session_id"] != reply["session_id"], "Không dùng lại phiên đọc cũ.")
    require(revision == s["revision"], "Sai phiên bản. Mở status trước khi tiếp tục.")
    if action == "propose":
        brief = make_brief(s, params["scope"], params["limitations"])
        require(not s["brief"] or any(s["brief"][k] != brief[k] for k in ("scope", "limitations")),
                "Phạm vi chưa đổi. Tiếp tục từ status, không hỏi lại.")
        s.update(stage="awaiting_confirmation", brief=brief, challenge=secrets.token_hex(12),
                 decision=None, draft=None, pending=None, verified=None, audit=None, cycle_start=len(s["results"]))
    elif action == "confirm":
        require(stage == "awaiting_confirmation" and params["actor"] == "simulated_author",
                "Chỉ tác giả giả lập được duyệt bản mô phỏng đang chờ.")
        b = s["brief"]
        require(params["brief"] == b["brief"] and params["challenge"] == s["challenge"],
                "Sai bản, đề tài hoặc lượt xác nhận.")
        s["decision"] = "SIM_" + s.pop("challenge").upper()
        b.update(status="confirmed", approval={"by":"academic_user","brief":b["brief"],"decision":s["decision"]})
        validate("brief", b)
        s["stage"] = "drafting"
    elif action == "draft":
        approved(s)
        code = params["code"]
        require(code in ("D01","D02") and code != s["draft"], "Cần mã bản mẫu mới hợp lệ.")
        material(code)
        s.update(stage="verifying", draft=code, pending=None, verified=None, audit=None, cycle_start=len(s["results"]))
    elif action == "verify":
        approved(s)
        require(stage == "verifying", "Chưa đến bước đối chiếu.")
        s["audit"] = check_example(s["draft"],project)["audit"]
        s.update(stage="review_ready", verified=s["draft"])
    elif action == "discard":
        pending=s["pending"]
        require(stage=="reviewing" and pending and pending["task"]==params["task"],"Sai lượt đang chờ.")
        sid=params["session_id"]
        require(isinstance(sid,str) and re.fullmatch("[A-Z][A-Z0-9_-]{1,39}",sid)
                and params["reason"] in DISCARD,"Cần mã phiên và lý do hợp lệ.")
        require(all(r["session_id"]!=sid for r in s["results"]+s["discarded"]),"Phiên đã ghi nhận.")
        s["discarded"].append(dict(task=pending["task"],session_id=sid,reason=params["reason"],
                                   role=pending["role"],brief=pending["brief"],draft=pending["draft"]))
        s.update(stage="blocked",pending=None)
    elif action == "dispatch":
        require(stage in ("review_ready", "blocked"), "Chưa đủ điều kiện hoặc đang chờ lượt đọc.")
        task="R"+secrets.token_hex(8).upper()
        require(all(r["task"]!=task for r in s["results"]+s["discarded"]),"Trùng mã nhiệm vụ.")
        s.update(stage="reviewing", pending=packet(s,task))
    elif action == "receive":
        require(stage == "reviewing" and s["pending"], "Không có lượt đọc tương ứng.")
        correlation(s["pending"], reply, ("version","mode","project","brief","task","draft","evidence","role"))
        require(reply["target"] == "draft_only", "Một lượt mẫu không duyệt bản cuối.")
        s["results"].append(reply)
        s.update(stage=cycle(s)["stage"],pending=None)
    else:
        raise Refused("Thao tác không hỗ trợ.")
    s.update(revision=revision + 1, last=action)
    save(location(root, project), s, prev)
    return status(s)


def check_example(draft=None,project="DEMO01"):
    table = material("E01")
    counts = [int(n) for n in re.findall(r"\| (?:Có|Không) \| (\d+) \|", table)]
    require(len(counts) == 2 and sum(counts) == 20, "Bảng mẫu không khớp.")
    result = ratio(counts[0], sum(counts))
    if draft:
        text = material(draft)
        values = re.findall(r"\((\d+(?:[,.]\d+)?%)\)",text)
        require(draft in ("D01","D02") and len(values)==1 and "E01" in text,
                "Bản mẫu không khớp E01.")
        result["audit"]=verify.audit(dict(mode=MODE,project=project,draft=draft,references=[],
            claims=[dict(id="SO01",kind="ratio",location="Câu 1",source="E01, dòng Có",
                         count=counts[0],total=sum(counts),claimed=values[0],weighted=False)]))
        require(not result["audit"]["exceptions"],"Tỷ lệ mẫu chưa khớp bảng.")
    return result
