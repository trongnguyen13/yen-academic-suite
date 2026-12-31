"""Check a selected skills directory without installing or editing files."""
import argparse
import json
import subprocess
import sys
from pathlib import Path


def run(script, *args):
    process = subprocess.run(
        [sys.executable, "-B", "-X", "utf8", str(script), *args],
        cwd=script.parent, stdout=subprocess.PIPE, check=True, timeout=90,
    )
    return json.loads(process.stdout)


def check(root):
    from jsonschema import Draft202012Validator

    Draft202012Validator.check_schema({"type": "object"})
    source = Path(__file__).resolve().parent / "skills"
    release = json.loads((source / "yen-assistant/release.json").read_bytes())
    names = sorted(release["skills"])
    if len(names) != 12:
        raise ValueError("Expected 12 skills")
    count = 0
    for name in names:
        for file in (source / name).rglob("*"):
            if not file.is_file() or "__pycache__" in file.parts:
                continue
            target = root / file.relative_to(source)
            if target.is_symlink() or target.read_bytes() != file.read_bytes():
                raise ValueError(f"Different file: {target}")
            count += 1
        header = (root / name / "SKILL.md").read_text("utf8").split("---", 2)
        if len(header) != 3 or f"name: {name}" not in header[1].splitlines():
            raise ValueError(f"Invalid SKILL.md for {name}")
    print(f"12/12 skills v{release['suite']} ({count} files)")
    route = run(root / "yen-writing/scripts/resolve.py", "write")
    actual = [(s["skill"], s["mode"]) for s in route["steps"]]
    if actual != [("yen-verifier", "sibling"), ("yen-reviewer", "sibling")]:
        raise ValueError(f"Unexpected modules: {actual}")
    print("yen-writing -> yen-verifier + yen-reviewer OK")
    for action in ("demo", "explore", "survey", "sources", "classroom"):
        data = run(root / "yen-assistant/scripts/yen.py", action)
        if not data or (action == "demo" and (
            data["valid_reviews"] != 4 or data["can_publish"] is not False
        )):
            raise ValueError(f"Unexpected simulation result: {action}")
        print(f"{action} OK")
    result = run(root / "yen-assistant/scripts/library.py", "selftest")
    if result != {"roles": 12, "exact": True, "can_publish": False, "simulation": True}:
        raise ValueError("Library simulation failed")
    print("Library handoff 12/12 OK")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="Parent directory of the 12 yen-* skills")
    check(parser.parse_args().directory.resolve())
