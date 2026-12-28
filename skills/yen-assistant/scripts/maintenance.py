"""Manage only the twelve installed skill directories. Run with Python -B."""
import argparse
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

NOTICE = (
    "\n**Windows · Bộ cài ngoại tuyến.** Khi chạy công cụ Python của bộ skill này, "
    "kể cả lệnh trong tài liệu tham chiếu, dùng Python riêng. Trong PowerShell thay "
    "lệnh `python` bằng `& \"$env:USERPROFILE\\.yen-academic\\py31317-r1\\python.exe\" -X utf8`. "
    "Giữ nguyên đối số, dùng đường dẫn đầy đủ đến script và không tự cài gói toàn hệ thống.\n"
)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def private_guides(original, modern=False):
    notice = NOTICE.replace(".yen-academic", ".yen-academic\\runtime") if modern else NOTICE
    # The Windows runtime note changes only the guides. Keep resolver pins consistent.
    out = original.copy()
    for path in original:
        if path.endswith("/SKILL.md"):
            head, body = original[path].decode("utf8").replace("\r\n","\n").split("\n---\n", 1)
            out[path] = (head + "\n---\n" + notice + body).replace("\n","\r\n").encode()
    name = "yen-writing/modules.json"
    pins = json.loads(original[name])
    for skill, table in [("yen-writing", pins["required"])] + [
            (key, val["sibling"]) for key, val in pins["modules"].items()]:
        path = skill + "/SKILL.md"
        if sha(original[path]) != table["SKILL.md"]:
            raise ValueError("Sai phien ban " + skill)
        table["SKILL.md"] = sha(out[path])
    out[name] = (json.dumps(pins, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()
    return out


REPO = "trongnguyen13/yen-academic-suite"
NAMES = tuple("yen-" + n for n in (
    "assistant", "assessment", "curriculum", "literature", "methodology", "research",
    "reviewer", "slides", "statistics", "teaching", "verifier", "writing"))
INDEX = "yen-assistant/inventory.json"
LEGACY = "yen-assistant/legacy-072.json"
VERSION = "yen-assistant/release.json"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def version(v):
    require(re.fullmatch(r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)", v), "Cần bản ổn định x.y.z")
    return tuple(map(int, v.split(".")))


def fingerprints(data):
    return {k: sha(v) for k, v in data.items() if k != INDEX}


def inventory(data):
    return (json.dumps({"standard": fingerprints(data), "private": fingerprints(private_guides(data)),
                        "runtime": fingerprints(private_guides(data, modern=True))},
                       sort_keys=True, indent=2) + "\n").encode()


def safe(path):
    require(not path.is_symlink() and not getattr(path, "is_junction", lambda: False)()
            and path.resolve() == path.absolute(), "Đường dẫn chuyển hướng: " + str(path))
    return path


def find_root():
    home = Path.home().resolve()
    roots = [home / ".agents/skills", home / ".codex/skills"]
    if os.environ.get("CODEX_HOME"):
        roots.append(Path(os.environ["CODEX_HOME"]).resolve() / "skills")
    found = {r for r in roots if any(os.path.lexists(r / n) for n in NAMES)}
    require(len(found) <= 1, "Có nhiều nơi cài. Kiểm tra " + str(found))
    return safe(next(iter(found), roots[0]))


def read_tree(root):
    safe(root)
    out = {}
    for name in NAMES:
        base = safe(root / name)
        if not base.exists():
            continue
        require(base.is_dir(), str(base))
        pending = [base]
        while pending:
            for path in pending.pop().iterdir():
                # Parent was already checked. Reject reparse points without resolving
                # the entire ancestor chain again for each of the 147 files.
                info = path.lstat()
                require(not path.is_symlink() and not getattr(info, "st_file_attributes", 0) & 1024,
                        "Liên kết không hợp lệ " + str(path))
                if path.is_dir():
                    pending.append(path)
                elif path.parent.name == "__pycache__" and path.suffix == ".pyc":
                    continue
                else:
                    require(path.is_file() and path.stat().st_size < 4_000_000, "Kiểm tra " + str(path))
                    out[path.relative_to(root).as_posix()] = path.read_bytes()
    return out


def checked(data, legacy=None, partial=False):
    require(VERSION in data, "Thiếu " + VERSION)
    release = json.loads(data[VERSION])
    v = release["suite"]
    version(v)
    require(set(release["skills"]) == set(NAMES), "Sai danh sách skill")
    if v == "0.7.2":
        require(legacy and INDEX not in data, "Thiếu bảng đối chiếu bản 0.7.2")
        reference = json.loads(legacy)
    else:
        require(INDEX in data, "Thiếu bảng kiểm tệp")
        reference = json.loads(data[INDEX])
    actual = fingerprints(data)
    present = {p.split("/")[0] for p in data}
    errors = []
    for mode in ("standard", "private", "runtime"):
        if mode == "runtime" and mode not in reference:
            continue
        expected = reference[mode]
        required = present if partial else set(NAMES)
        require(all(n + "/SKILL.md" in expected for n in required), "Thiếu SKILL.md")
        keys = {p for p in expected if p.split("/")[0] in required} | actual.keys()
        diff = sorted(k for k in keys if expected.get(k) != actual.get(k))
        if not diff:
            return v, mode
        errors.append(diff)
    raise ValueError("Xung đột, giữ nguyên các tệp: " + ", ".join(min(errors, key=len)[:12]))


def unpack(blob, digest):
    require(sha(blob) == digest, "Sai SHA-256 của gói")
    with ZipFile(io.BytesIO(blob)) as z:
        items = z.infolist()
        require(0 < len(items) <= 1500 and sum(e.file_size for e in items) <= 32_000_000,
                "Kích thước gói không hợp lệ")
        result = {}
        seen = set()
        for e in items:
            path = e.filename
            parts = path.split("/")
            require(path.lower() not in seen and parts[0] in NAMES and len(parts) > 1
                    and all(re.fullmatch(r"[\w-][\w.-]*", p) and not p.endswith(".")
                            and not re.fullmatch(r"(?i)(con|prn|aux|nul|com[0-9]|lpt[0-9])(\..*)?", p) for p in parts)
                    and (e.external_attr >> 28) != 10, "Đường dẫn gói không hợp lệ")
            seen.add(path.lower())
            result[path] = z.read(e)
    return result


def smoke(root, exe):
    def run(path, arg):
        result = subprocess.run([str(exe), "-B", "-X", "utf8", str(root / path), arg],
                                cwd=root, capture_output=True, timeout=90)
        require(result.returncode == 0, "Kiểm thử lỗi: " + path + " " + arg)
        return json.loads(result.stdout)
    route = run("yen-writing/scripts/resolve.py", "write")
    require([(s["skill"], s["mode"]) for s in route["steps"]] ==
            [("yen-verifier", "sibling"), ("yen-reviewer", "sibling")], "Sai tuyến viết")
    demo = run("yen-assistant/scripts/yen.py", "demo")
    require(demo["valid_reviews"] == 4 and demo["can_publish"] is False, "Core không đạt")


def store_file(path, data):
    safe(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as f:
        f.write(data)


def state_dir(root):
    return safe(root.parent / ".yen-maintenance")


@contextmanager
def exclusive(state):
    state.mkdir(mode=0o700, parents=True, exist_ok=True)
    with safe(state / "lock").open("a+b") as f:
        f.seek(0)
        try:
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as e:
            raise ValueError("Đang bảo trì trong phiên khác") from e
        yield


def snapshot(state, data):
    buf = io.BytesIO()
    with ZipFile(buf, "w", compression=ZIP_DEFLATED) as z:
        for k, v in sorted(data.items()):
            z.writestr(k, v)
    blob = buf.getvalue()
    key = sha(blob)
    path = safe(state / (key + ".zip"))
    if not path.exists():
        store_file(path, blob)
    require(unpack(path.read_bytes(), key) == data, "Bản sao không khớp")
    return key


def replace_json(path, data):
    safe(path)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        f.write(json.dumps(data).encode())
        f.flush()
        os.fsync(f.fileno())
    Path(f.name).replace(path)


def backup_data(state, key):
    require(re.fullmatch("[a-f0-9]{64}", key), "Mã bản sao không hợp lệ")
    return unpack(safe(state / (key + ".zip")).read_bytes(), key)


def cleanup(state, work):
    if (work.parent == state and re.fullmatch("tx-[a-z0-9_]+", work.name)
            and work.resolve() == work and state.name == ".yen-maintenance"):
        shutil.rmtree(work, ignore_errors=True)


def recover(root, state):
    journal = safe(state / "pending.json")
    info = json.loads(journal.read_bytes())
    require(info["root"] == str(root), "Sai nơi khôi phục")
    work = safe(state / info["work"])
    require(work.parent == state and re.fullmatch("tx-[a-z0-9_]+",work.name), "Sai thư mục giao dịch")
    before = {} if info["before"] == "empty" else backup_data(state, info["before"])
    after = backup_data(state, info["after"])
    live = read_tree(root)
    for name in NAMES:
        old = safe(work / "old" / name)
        current = root / name
        old_set = {k:v for k,v in before.items() if k.startswith(name + "/")}
        if old_set and not old.exists():
            continue
        if current.exists():
            now = {k:v for k,v in live.items() if k.startswith(name + "/")}
            require(now == {k:v for k,v in after.items() if k.startswith(name + "/")},
                    "Có thay đổi đồng thời, giữ bản sao: " + name)
            current.rename(safe(work / "reverted" / name))
        if old.exists():
            old.rename(current)
    require(read_tree(root) == before, "Cần kiểm tra bản sao " + info["before"])
    replace_json(state / "previous.json", info["prior"])
    journal.unlink()
    cleanup(state, work)
    return {"restored": info["before"]}


def install_directory(source, target):
    # Windows can briefly hold a freshly scanned staging directory open.
    import time
    for attempt in range(4):
        try:
            return source.rename(target)
        except PermissionError as err:
            if (getattr(err, "winerror", None) != 5 or attempt == 3
                    or not safe(source).is_dir() or safe(target).exists()):
                raise
            time.sleep(0.1 * (attempt + 1))


def deploy(root, data, exe=sys.executable, private=False, rollback=False, expected=None):
    root = safe(root.absolute())
    state = state_dir(root)
    with exclusive(state):
        pending = state / "pending.json"
        require(not pending.exists(), "Có giao dịch bị gián đoạn. Chạy recover trước")
        old = read_tree(root)
        previous = safe(state / "previous.json")
        prior = json.loads(previous.read_bytes()) if previous.exists() else {}
        if rollback:
            require(prior.get("root") == str(root) and prior.get("backup"), "Chưa có bản để quay lại")
            data = backup_data(state, prior["backup"])
            require(backup_data(state, prior["installed"]) == old, "Bản đang dùng đã thay đổi")
        legacy = data.get(LEGACY) or old.get(LEGACY)
        target, mode = checked(data, legacy)
        if expected:
            require(target == expected, "Phiên bản gói khác thẻ phát hành")
        existing = {n for n in NAMES if (root/n).exists()}
        if existing:
            require(existing == {k.split("/")[0] for k in old}, "Có thư mục skill trống")
            if not rollback and len(existing) < len(NAMES):
                # Only fill missing directories from an identical release.
                options = [data, private_guides(data), private_guides(data, modern=True)]
                matches = [d for d in options if old == {k:v for k,v in d.items() if k.split("/")[0] in existing}]
                require(matches, "Bộ cài thiếu skill hoặc xung đột phiên bản")
                private = "runtime" if matches[0] == options[2] else private or matches[0] != data
            else:
                current, oldmode = checked(old, legacy)
                if not rollback:
                    require(version(target) >= version(current), "Dùng rollback để hạ phiên bản")
                    private = "runtime" if oldmode == "runtime" else private or oldmode == "private"
        if private and mode == "standard" and not rollback:
            data = private_guides(data, modern=private == "runtime")
            checked(data, legacy)
        if old == data:
            smoke(root, exe)
            return {"version": target, "added": 0, "changed": False}
        root.mkdir(parents=True, exist_ok=True)
        work = Path(tempfile.mkdtemp(prefix="tx-", dir=state))
        stage = work / "new"
        for k,v in data.items():
            path = stage / k
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as dst:
                dst.write(v)
        try:
            smoke(stage, exe)
        except BaseException:
            cleanup(state, work)
            raise
        require(read_tree(stage) == data and read_tree(root) == old, "Có thay đổi khi kiểm thử")
        before = snapshot(state, old) if old else None
        after = snapshot(state, data)
        (work / "old").mkdir()
        (work / "reverted").mkdir()
        if before is None:
            # A first install has an empty, reversible baseline.
            before = "empty"
        replace_json(pending, dict(work=work.name, root=str(root), before=before, after=after, prior=prior))
        try:
            for n in NAMES:
                if n in existing:
                    (root / n).rename(work / "old" / n)
                install_directory(stage / n, root / n)
            require(read_tree(work / "old") == old and read_tree(root) == data, "Tệp thay đổi trong lúc cài")
            smoke(root, exe)
            if len(existing) == len(NAMES):
                replace_json(previous, dict(root=str(root), backup=before, installed=after))
            pending.unlink()
        except BaseException:
            recover(root, state)
            raise
        cleanup(state, work)
        return {"version": target, "added": len(NAMES)-len(existing), "changed": True,
                "backup": before if existing else None, "rollback": rollback}


def github(*args):
    env = dict(os.environ, GH_PROMPT_DISABLED="1", GH_HOST="github.com")
    try:
        result = subprocess.run(["gh", "release", *args, "--repo", REPO], env=env,
                                capture_output=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as e:
        raise ValueError("Cần GitHub CLI đã đăng nhập và kết nối mạng hoặc dùng ZIP ngoại tuyến") from e
    require(result.returncode == 0, "Kiểm tra mạng, phiên gh và quyền đọc kho riêng tư")
    return result.stdout


def latest():
    meta = json.loads(github("view", "--json", "tagName,isDraft,isPrerelease,assets,body"))
    tag = meta["tagName"]
    require(tag.startswith("v") and not meta["isDraft"] and not meta["isPrerelease"], "Không phải bản ổn định")
    version(tag[1:])
    name = "Yen-Academic-Suite-Skills-" + tag + ".zip"
    asset = next((a for a in meta["assets"] if a["name"] == name), None)
    digest = (asset or {}).get("digest") or ""
    require(re.fullmatch(r"sha256:[0-9a-f]{64}", digest), "Thiếu gói skill có SHA-256")
    return dict(latest=tag[1:], name=name, digest=digest[7:], notes=meta["body"][:1800])


def update(root, current, target, digest):
    meta = latest()
    require(meta["latest"] == target and digest == meta["digest"], "Bản phát hành thay đổi. Kiểm tra lại")
    require(version(target) > version(current), "Không có bản mới hơn")
    with tempfile.TemporaryDirectory() as folder:
        github("download", "v"+target, "--pattern", meta["name"], "--dir", folder)
        data = unpack((Path(folder) / meta["name"]).read_bytes(), digest)
        return deploy(root, data, expected=target)


def manage(args):
    root = find_root()
    state = state_dir(root)
    if args.action == "recover":
        with exclusive(state):
            return recover(root, state)
    if args.action == "rollback":
        return deploy(root, None, rollback=True)
    if args.action == "install":
        return deploy(root, unpack(args.zip.read_bytes(), args.sha256))
    require(not (state / "pending.json").exists(), "Chạy recover để hoàn tác giao dịch bị ngắt")
    data = read_tree(root)
    legacy = Path(__file__).resolve().parents[1] / "legacy-072.json"
    current, mode = checked(data, data.get(LEGACY) or (legacy.read_bytes() if legacy.exists() else None))
    report = dict(installed=current, mode=mode, skills=12, root=str(root))
    if args.action == "status":
        smoke(root, sys.executable)
        return report
    if args.action == "check":
        meta = latest()
        return dict(report, **meta, available=version(meta["latest"]) > version(current))
    return update(root, current, args.version, args.sha256)


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="action", required=True)
    for name in ("status", "check", "recover", "rollback"):
        sub.add_parser(name)
    for name in ("install", "update"):
        cmd = sub.add_parser(name)
        if name == "install":
            cmd.add_argument("zip", type=Path)
        else:
            cmd.add_argument("version")
        cmd.add_argument("--sha256", required=True)
    try:
        print(json.dumps(manage(p.parse_args()), ensure_ascii=False, indent=2))
    except Exception as e:
        sys.exit("Dừng bảo trì. " + str(e))


if __name__ == "__main__":
    main()

