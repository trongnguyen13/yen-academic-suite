"""Lưu các bản riêng và khôi phục thành bản nháp mới. Python 3.9+."""

import argparse
import hashlib
import json
import re
import shutil
import stat
import sys
from datetime import datetime, timezone
from pathlib import Path


FOLDERS = {
    "goc": "01-Ban-goc",
    "nguon": "02-Tai-lieu-tham-khao",
    "nhap": "03-Ban-thao",
    "kiem": "04-Bao-cao-kiem-chung",
    "doc": "05-Phan-bien",
    "giao": "06-Ban-hoan-thien",
}
MARK = ".yen-writing-project"
FORMAT = "yen-writing-project/1"
VERSION = re.compile(r"v[0-9]{4,}")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def child(parent, name):
    require(name not in ("", ".", "..") and Path(name).name == name
            and ":" not in name and "\\" not in name, "Tên tệp không hợp lệ.")
    p = parent / name
    require(not p.is_symlink() and p.resolve() == p,
            f"Không dùng đường dẫn chuyển hướng ở {p}")
    return p


def init(root):
    root.mkdir(parents=True, exist_ok=True)
    marker = child(root, MARK)
    if not marker.exists():
        require(not any(root.iterdir()), "Hãy dùng thư mục mới hoặc trống cho đề tài.")
        with marker.open("x", encoding="utf-8") as f:
            f.write(FORMAT)
    check(root)
    for name in FOLDERS.values():
        child(root, name).mkdir(exist_ok=True)


def check(root):
    marker = child(root, MARK)
    require(marker.is_file() and marker.read_text(encoding="utf-8") == FORMAT,
            "Chưa khởi tạo đề tài hoặc mở nhầm thư mục.")


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def read_one(root, key, verify=False):
    kind, sep, number = key.partition("/")
    require(kind in FOLDERS and sep and VERSION.fullmatch(number), "Mã bản không hợp lệ.")
    folder = child(child(root, FOLDERS[kind]), number)
    data = json.loads(child(folder, "thong-tin.json").read_text(encoding="utf-8"))
    require(data["id"] == key, "Mã không khớp với hồ sơ phiên bản.")
    src = child(folder, data["file"])
    require(src.is_file(), "Thiếu tệp của " + key)
    if verify:
        require(digest(src) == data["sha256"], "Nội dung đã đổi sau khi lưu " + key)
    return data, src


def read_record(root, key, verify=False):
    record, src = read_one(root, key, verify)
    if verify:
        seen = {key}
        parent = record["from"]
        while parent is not None:
            require(isinstance(parent, str) and parent not in seen, "Mã bản cha không hợp lệ hoặc bị lặp.")
            seen.add(parent)
            data, _ = read_one(root, parent, True)
            parent = data["from"]
    return record, src


def check_release(root, parent, approval, research_root=None):
    check(root)
    require(approval and parent and parent.startswith("nhap/"),
            "Cần bản cha nhap/v… và hồ sơ --approval. Chưa được lưu giao.")
    draft, _ = read_record(root, parent, verify=True)
    try:
        from delivery import assess
        packet = json.loads(Path(approval).read_bytes())
        report_id = packet["verification"]["report"]
        report_record = None
        if isinstance(report_id,str) and re.fullmatch("kiem/v[0-9]{4,}",report_id):
            metadata, path = read_record(root, report_id, verify=True)
            require(metadata["from"]==parent and path.suffix.lower()==".json","Sai bản cha hoặc định dạng báo cáo.")
            report_record = (metadata,json.loads(path.read_bytes()))
        result = assess(packet, root.name, parent, draft["sha256"], report_record, research_root)
    except ImportError as exc:
        raise ValueError("Thiếu công cụ kiểm hồ sơ. Dừng lưu giao.") from exc
    return result, packet


def save(root, kind, src, note, parent=None, expected=None, approval=None, research_root=None):
    require(note.strip(), "Cần mô tả thay đổi và lý do.")
    require(src.is_file() and src.name.lower() != "thong-tin.json", "Tệp đầu vào không phù hợp.")
    if kind == "giao":
        release, packet = check_release(root, parent, approval, research_root)
        require(release["can_save_final"], "Không thể lưu giao từ mô phỏng.")
        expected = release["sha256"]
        require(digest(src) == expected, "Tệp giao khác bản được duyệt.")
    elif parent:
        read_record(root, parent, verify=True)
    base = child(root, FOLDERS[kind])
    n = max((int(p.name[1:]) for p in base.iterdir() if VERSION.fullmatch(p.name)), default=0)
    while True:
        n += 1
        folder = child(base, f"v{n:04d}")
        try:
            folder.mkdir()
            break
        except FileExistsError:
            continue
    dest = child(folder, src.name)
    with src.open("rb") as a, dest.open("xb") as b:
        shutil.copyfileobj(a, b)
    fingerprint = digest(dest)
    require(fingerprint == digest(src) and (not expected or fingerprint == expected),
            "Tệp thay đổi trong lúc sao chép. Bản này chưa được xác nhận.")
    record = {"id": kind + "/" + folder.name, "from": parent, "file": src.name,
              "time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
              "note": note.strip(), "sha256": fingerprint}
    if kind == "giao":
        record["approval"] = packet
    with child(folder, "thong-tin.json").open("x", encoding="utf-8") as f:
        json.dump(record, f, ensure_ascii=False, indent=2)
    print(record["id"], dest)


def history(root):
    for kind, name in FOLDERS.items():
        for p in sorted(child(root, name).iterdir()):
            if not VERSION.fullmatch(p.name):
                continue
            key = kind + "/" + p.name
            try:
                data, _ = read_record(root, key, verify=True)
                print(key, data["time"], data["file"], "<-", data["from"] or "-", data["note"])
            except (OSError, ValueError, KeyError, TypeError) as exc:
                print(key, "CHƯA TOÀN VẸN", exc)


def main():
    sys.stderr.reconfigure(encoding="utf8")
    sys.stdout.reconfigure(encoding="utf8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("init")
    commands.add_parser("list")
    add = commands.add_parser("save")
    add.add_argument("kind", choices=FOLDERS)
    add.add_argument("file", type=Path)
    add.add_argument("--note", required=True)
    add.add_argument("--from", dest="parent")
    add.add_argument("--approval", type=Path)
    dry = commands.add_parser("check-release")
    dry.add_argument("key")
    dry.add_argument("--approval", type=Path, required=True)
    for cmd in (add,dry):
        cmd.add_argument("--research-root",type=Path)
    restore = commands.add_parser("restore")
    restore.add_argument("key")
    args = parser.parse_args()
    try:
        requested = args.project.expanduser().absolute()
        for component in (*reversed(requested.parents), requested):
            if component.exists() or component.is_symlink():
                require(not component.is_symlink() and not getattr(component.lstat(), "st_file_attributes", 0)
                        & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 1024),
                        "Hãy mở trực tiếp thư mục đề tài.")
        root = requested.resolve()
        if args.command == "init":
            init(root)
            return
        check(root)
        if args.command == "save":
            save(root, args.kind, args.file.expanduser(), args.note, args.parent, approval=args.approval, research_root=args.research_root)
        elif args.command == "check-release":
            summary, _ = check_release(root, args.key, args.approval, args.research_root)
            print(json.dumps(summary, ensure_ascii=False))
        elif args.command == "list":
            history(root)
        else:
            data, src = read_record(root, args.key, verify=True)
            save(root, "nhap", src, "Khôi phục từ " + args.key, args.key, data["sha256"])
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
