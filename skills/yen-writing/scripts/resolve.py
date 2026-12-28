"""Resolve pinned local guides without importing other skill code or reading project data."""
import argparse
import hashlib
import json
from pathlib import Path
import sys


def matches(root,files):
    if not files or root.is_symlink() or root.resolve()!=root:
        return False
    try:
        for name,expected in files.items():
            path=root/name
            if not path.is_relative_to(root) or ".." in path.parts or path.is_symlink() or path.resolve()!=path:
                return False
            if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest()!=expected:
                return False
    except OSError:
        return False
    return True


def resolve(root,intent):
    root=root.resolve()
    config=json.loads((root/"modules.json").read_bytes())
    registry=json.loads((root/"release.json").read_bytes())
    entries=registry["skills"]
    if (config["writing"]!=entries["yen-writing"]["version"] or config["core"]!=registry["suite"]
            or not matches(root,config["required"])):
        raise ValueError("Bộ quy tắc viết không khớp. Kiểm tra gói cài hoặc dùng trọn bản 2.5.")
    if (config["routes"]!=registry["writing_routes"] or config["contract"]!=registry["contracts"]["review"]
            or set(config["modules"])!=set(entries["yen-writing"]["depends"])
            or any(mod["version"]!=entries[k]["version"] for k,mod in config["modules"].items())):
        raise ValueError("Thiếu bước bắt buộc hoặc sai phiên bản mô-đun.")
    steps=[]
    for skill in config["routes"][intent]:
        if skill not in ("yen-verifier","yen-reviewer"):
            raise ValueError("Sai mô-đun.")
        item=config["modules"][skill]
        folder=root.parent/skill
        if "SKILL.md" in item["sibling"] and matches(folder,item["sibling"]):
            mode,guide="sibling",folder/"SKILL.md"
        elif "references/"+skill+".md" in item["embedded"] and matches(root,item["embedded"]):
            mode,guide="embedded",root/"references"/(skill+".md")
        else:
            raise ValueError("Thiếu bộ hướng dẫn đầy đủ của "+skill+". Dừng bước liên quan.")
        steps.append(dict(skill=skill,version=item["version"],mode=mode,guide=str(guide)))
    return dict(writing=config["writing"],core=config["core"],intent=intent,steps=steps,
                needs_confirmation=intent in ("write","rewrite"),can_publish=False)


if __name__=="__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("intent",choices=("write","rewrite","verify","review","comment","restore"))
    args=p.parse_args()
    try:
        print(json.dumps(resolve(Path(__file__).resolve().parents[1],args.intent),ensure_ascii=False,indent=2))
    except (ValueError,KeyError,OSError,TypeError) as exc:
        print(json.dumps(dict(error=str(exc),can_publish=False),ensure_ascii=False))
        sys.exit(2)
