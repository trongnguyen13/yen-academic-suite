"""Owner-confirmed local moves. Only the six portable files enter a restored profile."""
import json
import re
from pathlib import Path
from tempfile import TemporaryDirectory

import personalize as p
from maintenance import exclusive, require, safe, sha
from portable import encode, exclusive_write, local, OWNER

LEGACY = ".yen-writing"
NAMES = {OWNER, *p.FILES.values()}


def snapshot(folder, alias, legacy):
    p.checked_directory(folder)
    require(folder.is_dir() and p.owner(folder, dict(access="owner", alias=alias)),
            "Kiểm tra bí danh. Nếu chưa có chủ, hãy xem trước claim.")
    allowed = NAMES | {"lock"} | ({p.GRANT} if legacy else set())
    for item in folder.iterdir():
        require(item.name in allowed and safe(item).is_file() and item.stat().st_nlink == 1,
                "Có mục ngoài phạm vi hoặc tệp liên kết. Giữ nguyên thư mục.")
    require(local(folder, alias), "Hồ sơ trống.")
    return {name: p.read_file(folder / name) for name in NAMES if (folder / name).exists()}


def key(folder, files, grant):
    stat = folder.stat()
    return p.digest([stat.st_dev, stat.st_ino, {k: sha(v) for k, v in files.items()}, sha(grant)])


def no_target(path):
    require(not safe(path).exists(), "Đích đã tồn tại. Không trộn hoặc ghi đè hồ sơ.")


def change(home, alias, action, confirm=None, backup=None):
    """Archive by same-volume rename before publishing the verified staged copy."""
    app = p.checked_directory(home / ".yen-academic")
    backups = p.checked_directory(app / "backups")
    old = p.checked_directory(home / LEGACY)
    current = p.checked_directory(app / "profile")
    device = safe(p.grant_path(current))
    require(action in ("migrate", "restore"), "Sai thao tác.")
    moving = action == "migrate"
    source, target = (old, current) if moving else (current, old)
    no_target(target)
    require(not device.exists(), "Đã có quyền trên máy. Tắt quyền trước khi khôi phục hoặc kiểm tra xung đột.")
    if moving:
        files = snapshot(old, alias, True)
        raw = p.read_file(old / p.GRANT, 4096)
        sections = p.active_sections(old)
        backup = key(old, files, raw)
    else:
        require(isinstance(backup, str) and re.fullmatch("[a-f0-9]{64}", backup), "Sai mã bản sao.")
        raw, sections = b"", []
    saved = p.checked_directory(backups / ("profile-" + backup))
    if moving:
        no_target(saved)
    else:
        files = snapshot(saved, alias, True)
        require(key(saved, files, p.read_file(saved / p.GRANT, 4096)) == backup,
                "Bản sao đã thay đổi. Dừng khôi phục.")
        if current.exists():
            require(snapshot(current, alias, False) == files,
                    "Hồ sơ đã thay đổi. Giữ cả hai bản và xuất riêng phần mới trước khi xử lý.")
    present = source.exists()
    stamp = key(source, files, raw) if present else None
    token = p.digest([str(home), action, backup, stamp, sections])
    archive = saved if moving else backups / ("before-restore-" + token)
    retained = [saved.name] + ([archive.name] if not moving and present else [])
    report = dict(action=action, backup=backup, files=sorted(files), activation=sections,
                  retained_copies=retained, encrypted=False,
                  source_present=present, applied=False)
    if confirm is None:
        return dict(report, confirm=token)
    require(confirm == token, "Cần xem lại danh sách, nguồn hoặc đích đã thay đổi.")
    app.mkdir(mode=0o700, exist_ok=True)
    with exclusive(app):
        require(change(home, alias, action, backup=backup)["confirm"] == token,
                "Hồ sơ vừa thay đổi. Hãy xem trước lại.")
        backups.mkdir(mode=0o700, exist_ok=True)
        no_target(archive)
        with TemporaryDirectory(dir=app, prefix="stage-") as temp:
            stage = Path(temp) / "profile"
            stage.mkdir(mode=0o700)
            for name, data in files.items():
                exclusive_write(stage / name, data)
            require(snapshot(stage, alias, False) == files, "Bản dựng chưa khớp.")
            archived = installed = granted = False
            try:
                if present:
                    no_target(archive)
                    source.rename(archive)
                    archived = True
                    require(snapshot(archive, alias, moving) == files and
                            key(archive, files, p.read_file(archive / p.GRANT, 4096)) == stamp,
                            "Nguồn đã thay đổi khi chuyển.")
                no_target(target)
                no_target(source)
                no_target(device)
                stage.rename(target)
                installed = True
                require(snapshot(target, alias, False) == files, "Không đối chiếu được đích.")
                if sections:
                    device.parent.mkdir(mode=0o700, exist_ok=True)
                    require(p.grant_path(current) == device, "Đường dẫn thiết lập thay đổi.")
                    record = encode(dict(version=1, binding=p.binding(current), sections=sections))
                    exclusive_write(device, record)
                    granted = True
                    require(p.active_sections(current) == sections, "Quyền chưa khớp.")
            except BaseException:
                if granted and p.read_file(device) == record:
                    device.unlink()
                if installed:
                    # Keep any concurrent edits for inspection instead of discarding them.
                    destination = backups / ("interrupted-" + token)
                    no_target(destination)
                    target.rename(destination)
                if archived:
                    no_target(source)
                    archive.rename(source)
                raise
    return dict(report, applied=True)
