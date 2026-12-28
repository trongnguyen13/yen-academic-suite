"""Read a small, task-specific view. No network, chat storage or automatic consent."""
import json
import re
import sys
from pathlib import Path

# The directory containing this script determines the direct caller. Only the
# coordinator may select a different destination. Values denote local sections.
ROUTES = {
    "assistant": ((), ("goal",)),
    "literature": (("research", "academic"), ("topic", "sources", "period")),
    "research": (("research", "academic"), ("topic", "question", "scope", "sources")),
    "methodology": (("research", "academic"), ("question", "population", "design", "permission")),
    "statistics": (("academic",), ("question", "data", "coding", "permission")),
    "writing": (("style", "academic", "research"),
                ("problem", "goal", "venue", "output", "scope", "theory", "progress", "sources", "limits", "format")),
    "verifier": ((), ("sources",)),
    "reviewer": ((), ()),
    "curriculum": (("teaching",), ("audience", "standards", "duration")),
    "teaching": (("teaching",), ("audience", "standards", "duration", "output")),
    "assessment": (("teaching",), ("audience", "standards", "evidence", "scoring")),
    "slides": (("teaching",), ("audience", "content", "duration", "format")),
}
FILES = dict(style="van-phong.md", academic="hoc-thuat.md", research="nghien-cuu.md",
             teaching="giang-day.md", planning="tom-tat.md")
PROMPTS = dict(
    goal="Kết quả nào cần đạt?", topic="Chủ đề nào cần ưu tiên?",
    problem="Vướng mắc nào từ thực tiễn cần làm rõ?", question="Câu hỏi nghiên cứu là gì?",
    venue="Nơi nhận và thể lệ nào áp dụng?", output="Cần sản phẩm hay phần bài nào?",
    scope="Đối tượng, địa bàn và thời gian cụ thể của đề tài là gì?",
    theory="Khái niệm hoặc khung lý thuyết nào cần dùng?",
    progress="Phần nào đã thực hiện và phần nào còn dự kiến?",
    sources="Đã có tư liệu gì và được phép tìm hoặc đọc đến đâu?",
    limits="Điều gì phải giữ nguyên hoặc cần giới hạn khi diễn giải?",
    format="Độ dài, ngôn ngữ, định dạng và kiểu trích dẫn nào được yêu cầu?",
    period="Khoảng thời gian tìm tài liệu là bao lâu?", population="Ai thuộc nhóm khảo sát?",
    design="Thiết kế và cách đo dự kiến là gì?", permission="Phạm vi sử dụng dữ liệu được phép là gì?",
    data="Dữ liệu nào có thể sử dụng?", coding="Quy tắc chấm, mã thiếu và mẫu số được định nghĩa thế nào?",
    audience="Người học của buổi này là ai?", standards="Chuẩn hoặc mục tiêu được chốt là gì?",
    duration="Thời lượng có thể sử dụng là bao nhiêu?", evidence="Cần quan sát sản phẩm nào?",
    scoring="Cách cho điểm hay phản hồi được yêu cầu là gì?", content="Nội dung nào đã được duyệt để trình chiếu?",
)
AUDIENCE = {
    "students": "Cho sinh viên nhận diện khái niệm, phân tích một tình huống và giải thích căn cứ.",
    "managers": "Giao tình huống ra quyết định, yêu cầu phương án, phân công và minh chứng kiểm tra.",
    "mixed": "Tách nhiệm vụ phân tích của sinh viên và nhiệm vụ ra quyết định của cán bộ quản lý.",
    "other": "Theo đối tượng đã xác nhận trong yêu cầu hiện tại.",
}
# A fixed vocabulary prevents manuscript snippets, personal names, instructions
# and decisions about scientific evidence from being learned as preferences.
RULES = {
    "report_base": ("academic", "Ghi số người trả lời hợp lệ bên cạnh từng tỷ lệ trong bảng."),
    "compare_roles": ("teaching", "Tách nhiệm vụ của sinh viên và cán bộ quản lý khi dạy lớp hỗn hợp."),
    "keep_terms": ("style", "Giữ thuật ngữ chuyên môn lặp có chủ đích khi biên tập."),
    "keep_sentence": ("style", "Giữ các vế cùng một lập luận trong một câu nếu quan hệ vẫn rõ."),
    "evidence_table": ("academic", "Kèm bảng đối chiếu nhận định, nguồn và vị trí bằng chứng."),
    "limits_first": ("research", "Nêu giới hạn dữ liệu trước khi đề xuất hướng nghiên cứu."),
    "compare_designs": ("research", "So sánh các phương án thiết kế theo cùng tiêu chí."),
    "case_first": ("teaching", "Mở đầu bằng tình huống thực tiễn phù hợp với người học."),
    "individual_exit": ("teaching", "Kết thúc hoạt động bằng một minh chứng cá nhân ngắn."),
}
MAX = 256 * 1024


def check(valid):
    if not valid:
        raise ValueError("Yêu cầu không hợp lệ hoặc không đủ quyền. Không thay đổi hồ sơ.")


def read_file(path, limit=MAX):
    check(path.resolve() == path and not path.is_symlink())
    if not path.exists():
        return b""
    check(path.is_file() and path.stat().st_size <= limit and path.stat().st_nlink == 1)
    data = path.read_bytes()
    check(0 < len(data) <= limit and b"\0" not in data)
    return data


def owner(folder, req):
    alias = req.get("alias")
    if req.get("access") != "owner" or not isinstance(alias, str) or not re.fullmatch(r"[\w-]{1,64}", alias):
        return False
    check(folder.resolve() == folder and not folder.is_symlink())
    raw = read_file(folder / "profile.json", 4096)
    return bool(raw) and json.loads(raw) == {"alias": alias, "schema": 2}


def lines(text, title):
    result = []
    active = False
    for s in text.splitlines():
        if s.startswith("#"):
            active = s.strip() == "## " + title
        elif active and s.strip():
            result.append(s.strip())
    return result


def stored_rule(text, code):
    section, rule = RULES[code]
    for row in text.splitlines():
        cells = row.split(" | ")
        if len(cells) == 4 and cells[0] == "Y86-" + code and cells[2:] == [section, rule]:
            return "approved"
    if any(row.strip().removeprefix("- ").strip() == rule for row in text.splitlines()):
        return "existing"
    return None


def project(section, text, skill, known, writing=None):
    """Project the supported v2 Markdown sections. Never forward the entire file."""
    result = {}
    for code, (domain, rule) in RULES.items():
        if domain == section:
            state = stored_rule(text, code)
            if state:
                result.setdefault(state, []).append(rule)
    if section in ("academic", "style"):
        prefix = "HT" if section == "academic" else "VP"
        rules = []
        for line in text.splitlines():
            cells = [c.strip() for c in line.strip("| ").split("|")]
            if len(cells) != 5 or not re.fullmatch(prefix + r"\d+", cells[0]):
                continue
            if section=="style" and cells[2].startswith("Mẫu ") and writing is not None:
                genres={"article":"bài báo","report":"báo cáo","thesis":"luận văn","conference":"tham luận"}
                parts={"whole":"toàn bài","intro":"đặt vấn đề","theory":"cơ sở lý luận",
                       "results":"kết quả","discussion":"thảo luận","conclusion":"kết luận"}
                genre,part=writing
                if genre not in genres or part not in parts or not any(
                        cells[4].startswith(genres[genre]+" · "+parts[x]+".") for x in (part,"whole")):
                    continue
            if skill == "statistics" and cells[0] not in ("HT01", "HT03", "HT05"):
                continue
            if skill == "literature" and cells[0] not in ("HT01", "HT02", "HT05"):
                continue
            rules.append(" ".join(cells[3:]))
        if rules:
            result["preferences"] = rules
    if section == "research":
        if skill in ("literature", "research", "writing") and "topic" not in known:
            topics = [re.sub(r"^\d+\.\s*", "", line) for line in lines(text, "Các hướng quan tâm")
                      if re.match(r"^\d+\.\s+", line)]
            if topics:
                result["topics"] = topics
        if "scope" not in known:
            region = re.search(r"^Địa bàn nghiên cứu chủ yếu là ([^\r\n.]{1,96})\.", text, re.M)
            if region:
                result["suggested_area"] = region[1]
        if skill in ("methodology", "research") and "design" not in known:
            methods = lines(text, "Phương pháp và khách thể")
            if methods:
                result["method_options"] = methods[0].split(". ")[0]
    if section == "teaching":
        if "audience" not in known:
            groups = [k for k in ("sinh viên", "cán bộ quản lý") if k in text.casefold()]
            if groups:
                result["possible_audiences"] = groups
        if skill in ("curriculum", "teaching") and "topic" not in known:
            fields = re.search(r"Nội dung giảng dạy gồm ([^\r\n.]{1,250})\.", text)
            if fields:
                result["fields"] = fields[1]
    if section == "planning":
        rows = []
        for row in lines(text, "Chỉ tiêu công việc hằng năm"):
            cells = [c.strip() for c in row.strip("| ").split("|")]
            if len(cells) == 2 and cells[1].isdigit():
                rows.append(cells)
        if rows:
            result["reported_targets_only"] = rows
    return result


GRANT = ".local-consent.json"


def checked_directory(folder):
    check(folder.resolve() == folder and not folder.is_symlink()
          and not getattr(folder, "is_junction", lambda: False)()
          and (not folder.exists() or folder.is_dir()))
    return folder


def layout(home):
    """Inspect directory metadata only. Never combine two locations."""
    app = checked_directory(home / ".yen-academic")
    new = checked_directory(app / "profile")
    old = checked_directory(home / ".yen-writing")
    check(not (old.exists() and new.exists()))
    return old if old.exists() else new


def grant_path(folder):
    if folder.name == "profile" and folder.parent.name == ".yen-academic":
        return checked_directory(folder.parent / "settings") / GRANT
    return folder / GRANT


def discover(folder):
    """Metadata only. No file contents, account identifiers or preference names."""
    try:
        check(folder.resolve() == folder and not folder.is_symlink())
        def present(name):
            p = grant_path(folder) if name == GRANT else folder / name
            check(p.resolve() == p and not p.is_symlink())
            if not p.exists():
                return False
            check(p.is_file() and p.stat().st_nlink == 1)
            return True
        state = "registered" if present("profile.json") else (
            "legacy" if any(present(k) for k in FILES.values()) else "missing")
        return {"profile": state, "local_setting": present(GRANT)}
    except (ValueError, RuntimeError, OSError):
        return {"profile": "unavailable", "local_setting": False}


def digest(value):
    import hashlib
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def binding(folder):
    # A local consent marker, not authentication. Excluded from portable exports.
    import platform
    path = folder / "profile.json"
    data = json.loads(read_file(path, 4096))
    check(isinstance(data, dict) and set(data) == {"schema", "alias"} and data["schema"] == 2
          and isinstance(data["alias"], str) and re.fullmatch(r"[\w-]{1,64}", data["alias"]))
    stat = path.stat()
    return digest([str(folder), platform.node(), stat.st_dev, stat.st_ino, data])


def active_sections(folder):
    raw = read_file(grant_path(folder), 4096)
    if not raw:
        return []
    record = json.loads(raw)
    check(isinstance(record, dict) and set(record) == {"version", "binding", "sections"}
          and record["version"] == 1 and record["binding"] == binding(folder))
    sections = record["sections"]
    check(isinstance(sections, list) and sections and all(s in FILES for s in sections)
          and sections == sorted(set(sections)))
    return sections


def inspect_section(folder, section):
    try:
        raw = read_file(folder / FILES[section])
        if not raw:
            return "missing"
        data = raw.decode("utf-8-sig")
        tasks = ["assistant"] if section == "planning" else [
            t for t, (sections, _) in ROUTES.items() if section in sections]
        return "ready" if any(project(section, data, t, set()) for t in tasks) else "unrecognized"
    except (OSError, RuntimeError, ValueError):
        return "invalid"


def health(folder, req, root):
    check(set(req) == {"access", "alias", "sections"} and owner(folder, req))
    sections = req["sections"]
    check(isinstance(sections, list) and all(s in FILES for s in sections))
    report = {s: inspect_section(folder, s) for s in sections}
    try:
        active = active_sections(folder)
        mode = "active" if active else "off"
    except (OSError, RuntimeError, ValueError, TypeError):
        mode, active = "invalid", []
    rows = {}
    base = root / "yen-assistant"
    for task, (allowed, _) in ROUTES.items():
        path = root / ("yen-" + task)
        try:
            for name in ("release.json", "scripts/personalize.py", "references/ca-nhan.md"):
                ref = read_file(base / name)
                check(ref and read_file(path / name) == ref)
            release = json.loads(read_file(path / "release.json"))
            check(release["contracts"]["personalization"] == "1.2")
            header = read_file(path / "SKILL.md").decode("utf8")
            check("name: yen-" + task in header.split("---", 2)[1].splitlines()
                  and release["skills"]["yen-" + task]["version"] in header)
            if task in ("verifier", "reviewer"):
                check(context(task, {"access":"auto"}, folder)["state"] == "isolated")
                rows[task] = {"status": "isolated"}
                continue
            if task == "assistant":
                allowed = ("planning",)
            matching = [s for s in allowed if report.get(s) == "ready"
                        and project(s, read_file(folder / FILES[s]).decode("utf-8-sig"), task, set())]
            rows[task] = {"status": "compatible", "usable": matching,
                          "automatic": [s for s in matching if s in active]}
        except (OSError, ValueError, RuntimeError, KeyError, IndexError, TypeError):
            rows[task] = {"status": "incompatible"}
    return dict(sections=report, activation=mode, skills=rows,
                compatible=sum(v["status"] != "incompatible" for v in rows.values()))


def manage_consent(action, req, folder):
    import tempfile
    from maintenance import exclusive
    check(set(req) <= {"access", "alias", "private", "sections", "approve", "consent"}
          and owner(folder, req))
    path = grant_path(folder)
    check(action != "activate" or folder.name != ".yen-writing")
    def proposal():
        old = read_file(path, 4096)
        if action == "activate":
            sections = req.get("sections")
            check(req.get("private") is True and isinstance(sections, list) and sections
                  and all(s in FILES for s in sections) and len(set(sections)) == len(sections))
            sections = sorted(sections)
            check(all(inspect_section(folder, s) == "ready" for s in sections))
        else:
            check(action == "deactivate" and old and "sections" not in req)
            sections = []
        record = dict(version=1, binding=binding(folder), sections=sections)
        token = digest([action, record, old.hex(),
                        [digest(read_file(folder / FILES[s]).hex()) for s in sections]])
        return record, token
    record, token = proposal()
    if "approve" not in req and "consent" not in req:
        return dict(action=action, preview=token, replaces_all=True,
                    sections=record["sections"], saved=False)
    check(req.get("consent") is True and req.get("approve") == token)
    with exclusive(folder):
        check(owner(folder, req) and proposal() == (record, token))
        if action == "deactivate":
            path.unlink()
        else:
            path.parent.mkdir(mode=0o700, exist_ok=True)
            check(grant_path(folder) == path)
            with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
                tmp.write(json.dumps(record).encode())
            temp = Path(tmp.name)
            try:
                check(proposal() == (record, token))
                temp.replace(path)
            finally:
                temp.unlink(missing_ok=True)
    return dict(action=action, saved=True, sections=record["sections"])


def style_warnings(folder,req,raw):
    # Only after style access was granted. Do not project sample metadata into prompts.
    if folder.name!="profile" or "Mẫu " not in raw or not req.get("genre") or not req.get("part"):
        return []
    try:
        catalog=read_file(checked_directory(folder.parent/"samples")/"catalog.json",4*1024**2)
        if not catalog:return []
        data=json.loads(catalog)
        if data["owner"]!=binding(folder):return ["Cần chính chủ kiểm tra liên kết thư viện."]
        alerts=[]
        for row in raw.splitlines():
            fields=[x.strip() for x in row.strip("| ").split("|")]
            if len(fields)!=5 or not fields[2].startswith("Mẫu "):continue
            for part in set((req["part"],"whole")):
                if not project("style",row,"writing",set(),(req["genre"],part)):continue
                if part!="whole" and project("style",row,"writing",set(),(req["genre"],"whole")):continue
                group=[v for v in data["items"].values() if v["genre"]==req["genre"] and
                       v["part"]==part and v["use"]=="learn"]
                if any("positive" not in v for v in group):
                    alerts.append(fields[0]+" · Cần cập nhật phân tích cũ để kiểm lại căn cứ.")
                    continue
                hits=sum(fields[2][4:] in v["positive"] for v in group)
                if hits<3 or 3*hits<2*len(group):
                    alerts.append(f"{fields[0]} · {hits}/{len(group)}. Đề nghị chính chủ xem lại, giữ nguyên quy ước đã duyệt.")
        return alerts
    except (OSError,RuntimeError,TypeError,KeyError,ValueError,AttributeError):
        return ["Chưa kiểm tra được căn cứ của quy ước."]


def context(entry, req, folder=None):
    check(set(req) <= {"task", "access", "alias", "known", "audience", "purpose", "skip", "genre", "part"})
    task = req.get("task", entry)
    check(task in ROUTES and (entry == "assistant" or task == entry))
    check(task=="writing" or not ({"genre","part"} & set(req)))
    sections, fields = ROUTES[task]
    if req.get("purpose") == "plan":
        check(task == "assistant")
        sections = ("planning",)
    else:
        check(req.get("purpose") in (None, "work"))
    known = req.get("known", [])
    skip = req.get("skip", [])
    check(isinstance(known, list) and all(x in PROMPTS for x in known))
    check(isinstance(skip, list) and all(x in FILES for x in skip))
    known = set(known)
    audience = req.get("audience")
    if audience:
        check(audience in AUDIENCE and "teaching" in sections)
        known.add("audience")
    result = dict(task=task, state="session_only", hints={},
                  missing=[{"key": x, "ask": PROMPTS[x]} for x in fields if x not in known],
                  needs_confirmation=task in ("writing", "slides"))
    if audience:
        result["activity"] = AUDIENCE[audience]
    if task in ("reviewer", "verifier"):
        result["state"] = "isolated"
        return result
    selected = [s for s in sections if s not in skip]
    if not selected or req.get("access") not in ("auto", "owner"):
        return result
    try:
        if folder is None:
            folder = layout(Path.home().resolve())
        if req.get("access") == "auto":
            check("alias" not in req)
            allowed = active_sections(folder)
            selected = [s for s in selected if s in allowed]
            if not selected:
                return result
        elif not owner(folder, req):
            return result
        for section in selected:
            raw = read_file(folder / FILES[section])
            if raw:
                hints = project(section, raw.decode("utf-8-sig"), task, known, (req.get("genre"),req.get("part")))
                if hints:
                    result["hints"][section] = hints
                    if section=="style" and task=="writing":
                        warnings=style_warnings(folder,req,raw.decode("utf-8-sig"))
                        if warnings:result["style_warnings"]=warnings
        result["state"] = "local" if result["hints"] else "no_matching_hints"
    except (OSError, ValueError, RuntimeError, TypeError):
        result.update(state="unavailable", hints={})
    if result["hints"]:
        result["personalization"] = {
            "source": "device" if req["access"] == "auto" else "session",
            "provided": {section: sorted(hints) for section, hints in result["hints"].items()}}
    return result


def feedback(req, folder):
    import hashlib
    import os
    import tempfile
    from datetime import date
    from maintenance import exclusive
    check(set(req) <= {"access", "alias", "edits", "approve", "consent"})
    check(owner(folder, req))
    edits = req.get("edits")
    check(isinstance(edits, list) and 1 <= len(edits) <= 50)
    seen = {}
    for edit in edits:
        check(isinstance(edit, dict) and set(edit) == {"case", "rule"})
        code = edit["rule"]
        check(code in RULES and isinstance(edit["case"], str) and re.fullmatch(r"E[1-9][0-9]{0,4}", edit["case"]))
        seen.setdefault(code, set()).add(edit["case"])
    pending = []
    for code, cases in sorted(seen.items()):
        if len(cases) < 2:
            continue
        section, rule = RULES[code]
        path = folder / FILES[section]
        raw = read_file(path)
        # Existing Markdown can contain equivalent preferences from onboarding.
        if stored_rule(raw.decode("utf-8-sig"), code):
            continue
        token = hashlib.sha256(json.dumps([str(folder), req["alias"], code, rule, sorted(cases)],
                                          ensure_ascii=False).encode() + raw).hexdigest()
        pending.append(dict(code=code, rule=rule, section=section, file=path.name,
                            count=len(cases), preview=token))
    if "approve" not in req and "consent" not in req:
        return {"suggestions": pending, "saved": False}
    check(req.get("consent") is True)
    chosen = [x for x in pending if x["preview"] == req.get("approve")]
    check(len(chosen) == 1)
    row = chosen[0]
    path = folder / row["file"]
    with exclusive(folder):
        again = feedback({k:req[k] for k in ("access", "alias", "edits")}, folder)
        check(row in again["suggestions"])
        old = read_file(path)
        more = f'\nY86-{row["code"]} | {date.today().isoformat()} | {row["section"]} | {row["rule"]}\n'
        updated = old + more.encode("utf8")
        check(len(updated) <= MAX)
        with tempfile.NamedTemporaryFile(dir=folder, delete=False) as f:
            tmp = Path(f.name)
            try:
                f.write(updated)
                f.flush()
                os.fsync(f.fileno())
            except BaseException:
                f.close()
                tmp.unlink()
                raise
        try:
            check(read_file(path) == old and owner(folder, req))
            tmp.replace(path)
            check(read_file(path) == updated)
        finally:
            if tmp.exists():
                tmp.unlink()
    check(stored_rule(read_file(path).decode("utf-8-sig"), row["code"]) == "approved")
    return {"saved": True, "code": row["code"], "file": path.name, "section": row["section"],
            "verified": True}


def main():
    entry = Path(__file__).resolve().parents[1].name
    check(entry.startswith("yen-") and entry[4:] in ROUTES)
    request = json.loads(sys.stdin.buffer.read(32769).decode("utf-8-sig"))
    check(isinstance(request, dict))
    home = Path.home().resolve()
    check(len(sys.argv) == 2)
    action = sys.argv[1]
    if action == "discover":
        check(entry not in ("yen-reviewer", "yen-verifier") and not request)
        try:
            folder = layout(home)
            report = dict(discover(folder), layout="old" if folder.name == ".yen-writing" else "current")
        except (OSError, ValueError, RuntimeError):
            report = dict(profile="unavailable", layout="conflict_or_unsafe", local_setting=False)
    elif action in ("activate", "deactivate", "health"):
        check(entry == "yen-assistant")
        folder = layout(home)
        if action == "health":
            report = health(folder, request, Path(__file__).resolve().parents[2])
        else:
            report = manage_consent(action, request, folder)
    elif action == "feedback":
        check(entry == "yen-assistant")
        report = feedback(request, layout(home))
    else:
        check(sys.argv[1:] == ["context"])
        report = context(entry[4:], request)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError, ValueError, TypeError, KeyError, ImportError):
        sys.exit("Không thể xử lý yêu cầu cá nhân hóa. Kiểm tra quyền, định dạng và mã xem trước.")
