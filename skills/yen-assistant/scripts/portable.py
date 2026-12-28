"""Offline-only profile portability. Markdown is untrusted text, never executable."""
import argparse
import io
import json
import os
from pathlib import Path
import re
import sys
from zipfile import ZipFile, ZIP_DEFLATED

from maintenance import exclusive, safe, sha, require

FIELDS = {
    "writing-style.md": "van-phong.md",
    "academic-preferences.md": "hoc-thuat.md",
    "research-preferences.md": "nghien-cuu.md",
    "teaching-preferences.md": "giang-day.md",
    "onboarding-summary.md": "tom-tat.md",
}
MAX = 256 * 1024
OWNER = "profile.json"


def encode(obj):
    return (json.dumps(obj, sort_keys=True, ensure_ascii=False, indent=2) + "\n").encode()


def validate_alias(alias):
    require(isinstance(alias, str) and re.fullmatch(r"[\w-]{1,64}", alias),
            "Dùng bí danh 1–64 chữ, số, dấu gạch ngang hoặc gạch dưới")
    return alias


def content(data):
    require(0 < len(data) <= MAX and b"\0" not in data and data.decode("utf8").strip(),
            "Hồ sơ phải là văn bản UTF-8, mỗi mục tối đa 256 KiB")
    return data


def local(folder, alias, selected=None, names_only=False):
    safe(folder)
    validate_alias(alias)
    owner = safe(folder / OWNER)
    if owner.exists():
        require(owner.is_file() and owner.stat().st_nlink == 1 and owner.stat().st_size < 4096 and
                json.loads(owner.read_bytes()) == {"schema": 2, "alias": alias},
                "Hồ sơ trên máy thuộc người khác hoặc sai định dạng")
    result = {}
    for key, filename in FIELDS.items():
        if selected is not None and key not in selected:
            continue
        file = safe(folder / filename)
        if file.exists():
            if names_only:
                result[key] = None
                continue
            require(file.is_file() and file.stat().st_nlink == 1 and file.stat().st_size <= MAX, "Cần kiểm tra " + filename)
            result[key] = content(file.read_bytes())
    return result


def exclusive_write(path, data):
    safe(path)
    with os.fdopen(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY |
                           getattr(os, "O_BINARY", 0), 0o600), "wb") as f:
        try:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        except BaseException:
            f.close()
            path.unlink()
            raise


def manifest(alias, entries):
    return {"schema": 2, "alias": alias, "files": {k:sha(v) for k,v in entries.items()}}


def export(folder, alias, dest, selected):
    require(dest.suffix.lower() == ".zip" and selected, "Chọn mục xuất và tên .zip")
    data = local(folder, alias, selected)
    require(set(selected) <= data.keys(), "Có mục chưa lưu")
    entries = {key:data[key] for key in selected}
    blob = io.BytesIO()
    with ZipFile(blob, "w", ZIP_DEFLATED) as z:
        z.writestr(OWNER, encode(manifest(alias, entries)))
        for key, value in entries.items():
            z.writestr(key, value)
    archive = blob.getvalue()
    exclusive_write(dest, archive)
    return dict(files=sorted(entries), sha256=sha(archive), encrypted=False)


def decode(blob, alias):
    with ZipFile(io.BytesIO(blob)) as z:
        names = z.namelist()
        require(OWNER in names and 2 <= len(names) <= 6 and len(set(names)) == len(names)
                and all(i.file_size <= MAX and (i.external_attr >> 28) != 10 for i in z.infolist()),
                "Gói hồ sơ không hợp lệ")
        raw = json.loads(z.read(OWNER))
        schema = raw["schema"]
        require(type(schema) is int and schema in (1, 2) and raw["alias"] == validate_alias(alias),
                "Sai chủ hồ sơ hoặc phiên bản")
        # Legacy v1 uses the Vietnamese disk names and the same per-file checksum contract.
        mapping = {v:k for k,v in FIELDS.items()} if schema == 1 else {k:k for k in FIELDS}
        keys = set(names) - {OWNER}
        require(keys <= mapping.keys(), "Tệp ngoài danh sách cho phép")
        data = {k:content(z.read(k)) for k in keys}
        require(raw == dict(manifest(alias, data), schema=schema), "Nội dung hồ sơ đã thay đổi")
        return schema, {mapping[k]:v for k,v in data.items()}


def transfer(folder, alias, source, confirm=None):
    require(safe(source).is_file() and source.stat().st_size <= MAX * 7, "Kiểm tra tệp ZIP")
    blob = source.read_bytes()
    schema, items = decode(blob, alias)
    current = local(folder, alias, items)
    conflicts = sorted(k for k,v in items.items() if k in current and current[k] != v)
    new = sorted(items.keys() - current.keys())
    marker = folder / OWNER
    if not marker.exists() and new and any((folder / k).exists() for k in FIELDS.values()):
        conflicts.append("Hồ sơ cũ chưa xác nhận chủ sở hữu")
    token = sha(encode([str(folder), sha(blob), manifest(alias, current), marker.exists()]))
    report = dict(schema=schema, target_schema=2, new=new, conflicts=conflicts,
                  identical=sorted(items.keys() & current.keys() - set(conflicts)), applied=False)
    if not confirm:
        return dict(report, confirm=token if not conflicts and new else None)
    require(not conflicts and new and confirm == token, "Có xung đột hoặc cần xem lại trước khi nhập")
    folder.mkdir(mode=0o700, exist_ok=True, parents=True)
    with exclusive(folder):
        require(local(folder, alias, items) == current and
                token == sha(encode([str(folder), sha(blob), manifest(alias, current), marker.exists()])),
                "Hồ sơ đích đã thay đổi")
        created = {}
        try:
            pending = {folder / FIELDS[k]:items[k] for k in new}
            if not marker.exists():
                pending[marker] = encode(dict(schema=2, alias=alias))
            for path, data in pending.items():
                exclusive_write(path, data)
                created[path] = data
            require(local(folder, alias, items) == {**current, **items}, "Không xác minh được hồ sơ mới")
        except BaseException:
            for path, data in created.items():
                if safe(path).is_file() and path.read_bytes() == data:
                    path.unlink()
            raise
    return dict(report, applied=True)


def claim(folder, alias, confirm):
    # Bind only existing files after the owner approves this specific inventory.
    current = local(folder, alias)
    require(current and not (folder / OWNER).exists(), "Cần hồ sơ cũ chưa có bí danh")
    token = sha(encode([str(folder), "claim", manifest(alias, current)]))
    if not confirm:
        return dict(existing=sorted(current), alias=alias, confirm=token)
    with exclusive(folder):
        require(confirm == token and local(folder, alias) == current, "Cần xác nhận lại hồ sơ")
        exclusive_write(folder / OWNER, encode(dict(schema=2, alias=alias)))
    return dict(alias=alias, registered=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--alias", required=True)
    sub = p.add_subparsers(required=True, dest="action")
    sub.add_parser("list")
    sub.add_parser("claim").add_argument("--confirm")
    save = sub.add_parser("export")
    save.add_argument("zip", type=Path)
    save.add_argument("--include", nargs="+", choices=sorted(FIELDS), required=True)
    load = sub.add_parser("import")
    load.add_argument("zip", type=Path)
    load.add_argument("--confirm")
    sub.add_parser("migrate").add_argument("--confirm")
    restore = sub.add_parser("restore")
    restore.add_argument("backup")
    restore.add_argument("--confirm")
    args = p.parse_args()
    import personalize
    home = Path.home().resolve()
    if args.action in ("migrate", "restore"):
        from profile_migration import change
        result = change(home, args.alias, args.action, args.confirm, getattr(args, "backup", None))
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    try:
        folder = personalize.layout(home)
    except (ValueError, RuntimeError, OSError):
        raise ValueError("Có hai vị trí hồ sơ hoặc đường dẫn không an toàn. Không trộn hai hồ sơ.") from None
    if args.action == "import" and folder.name == ".yen-writing":
        raise ValueError("Phát hiện hồ sơ cũ. Xem trước migrate trước khi nhập bổ sung.")
    if args.action == "list":
        result = {"available": sorted(local(folder, args.alias, names_only=True))}
    elif args.action == "claim":
        result = claim(folder, args.alias, args.confirm)
    elif args.action == "export":
        result = export(folder, args.alias, args.zip.absolute(), args.include)
    else:
        result = transfer(folder, args.alias, args.zip.absolute(), args.confirm)
        if result["applied"]:
            try:
                sections = [s for s, name in personalize.FILES.items()
                            if name in [FIELDS[k] for k in result["new"] + result["identical"]]]
                result["health"] = personalize.health(folder, dict(access="owner", alias=args.alias,
                    sections=sections), Path(__file__).resolve().parents[2])
            except (ValueError, OSError, RuntimeError, ImportError, KeyError, TypeError):
                result["health"] = {"status": "unavailable"}
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        sys.exit("Dừng xử lý hồ sơ. " + str(e))
