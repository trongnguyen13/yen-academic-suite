"""Offline simulation of source eligibility. A replay never grants access or publication."""
from datetime import date
import literature as lib


def check(packet):
    lib.keys(packet,"mode version snapshot current as_of online operation rights")
    require=lib.require
    require(packet["version"]=="0.1" and packet["mode"]=="simulation" and type(packet["online"]) is bool,
            "Chỉ thử nguồn 0.1 với trạng thái kết nối giả lập.")
    op=packet["operation"]
    require(op in ("read","write","share"),"Chưa nêu quyền cần kiểm tra.")
    def day(s):
        d=date.fromisoformat(s)
        require(s==d.isoformat(),"Ngày phải có dạng YYYY-MM-DD.")
        return d
    now=day(packet["as_of"])
    old=lib.search(packet["snapshot"])
    current=packet["current"]
    live=lib.search(current) if current is not None else None
    rights=packet["rights"]
    require(isinstance(rights,list),"Cần bảng quyền.")
    permits={}
    for r in rights:
        lib.keys(r,"project record version_hash checked valid_until status permissions")
        name=lib.identifier(r["record"])
        require(name not in permits and r["project"]==old["project"],"Trùng mã hoặc quyền thuộc dự án khác.")
        require(r["status"] in ("active","revoked","withdrawn","unknown") and isinstance(r["permissions"],list)
                and all(k in ("read","write","share") for k in r["permissions"]),"Sai trạng thái hoặc quyền.")
        require(day(r["checked"])<=now and day(r["valid_until"])>=day(r["checked"]),"Sai khoảng hiệu lực.")
        permits[name]=r
    originals={r["id"]:r for r in packet["snapshot"]["records"]}
    records={r["id"]:r for r in current["records"]} if live else {}
    flags={r["record"]:r["status"] for r in live["inventory"]} if live else {}
    blocked=[]
    if not packet["online"] or not live:
        blocked.append("offline_or_unchecked")
    if live:
        require(live["project"]==old["project"] and live["scope"]["id"]==old["scope"]["id"],
                "Kho cập nhật khác đề tài hoặc phạm vi.")
        if live["fingerprint"]!=old["fingerprint"]:
            blocked.append("catalog_changed")
    if old["version_alerts"]:
        blocked.append("version_check")
    entries=[]
    for name in sorted({p["record"] for p in old["version_evidence"]}):
        r=permits.get(name)
        reasons=[]
        if live:
            if name not in records:
                reasons.append("missing")
            elif flags[name] in ("hold","retracted"):
                reasons.append("withdrawn")
            elif records[name]!=originals[name]:
                reasons.append("revision_changed")
        if not r:
            reasons.append("no_rights_record")
        else:
            if r["status"]!="active":
                reasons.append(r["status"])
            if op not in r["permissions"] or "read" not in r["permissions"]:
                reasons.append("permission_denied")
            if day(r["valid_until"])<now:
                reasons.append("expired")
            if r["version_hash"]!=lib.digest(originals[name]):
                reasons.append("wrong_version")
        entries.append(dict(record=name,study=originals[name]["study"],checked=r["checked"] if r else None,
                            reasons=reasons))
    if not entries:
        blocked.append("empty")
    ok=not blocked and not any(e["reasons"] for e in entries)
    return dict(mode="simulation",project=old["project"],fingerprint=old["fingerprint"],
                current_hash=live["fingerprint"] if live else None,as_of=packet["as_of"],operation=op,
                status="eligible_simulation" if ok else "hold",blocked=blocked,entries=entries,
                can_reuse_simulation=ok,can_publish=False,can_share=False,can_write=False,
                limit="Chỉ xét ảnh chụp và bảng quyền giả lập được giao. Không xác minh quyền thật hoặc gọi dịch vụ.")


def sample():
    import json
    data=json.loads(lib.SAMPLE.read_bytes())
    return dict(mode="simulation",version="0.1",online=True,operation="read",as_of="2025-04-02",
                snapshot=data,current=json.loads(lib.SAMPLE.read_bytes()),
                rights=[dict(record=r["id"],project=data["project"],version_hash=lib.digest(r),checked="2025-04-01",
                             valid_until="2025-04-30",status="active",permissions=["read"])
                        for r in data["records"] if r["decision"]=="include"])
