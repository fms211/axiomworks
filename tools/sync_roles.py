"""Compile host profiles from AxiomWorks' versioned role catalog."""

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REFS = ROOT / "plugins/axiomworks/skills/axiomworks/references"


def render():
    skills = json.loads((REFS / "registry.json").read_text(encoding="utf-8"))["skills"]
    mapping = {s["id"]: s["name"] for s in skills}
    roles = json.loads((REFS / "roles.json").read_text(encoding="utf-8"))["roles"]
    for role in roles:
        if role["id"] == "A00":
            continue
        filenames = "、".join(mapping[code] for code in role["skills"])
        text = "\n\n".join(
            [
                f"承担 AxiomWorks {role['id']} {role['title']}岗位。在分配范围内，{role['mission']}",
                role["challenge"],
                f"专业方法可参考 {filenames}。根据当前任务权限和已加载的专业规范行动，缺少资料时说明证据边界。遵循调用者要求的语言。",
                role["output"],
            ]
        )
        fields = {
            "name": role["name"],
            "description": role["title"] + "。" + role["mission"],
            "developer_instructions": text,
        }
        yield (
            ROOT / "agents/codex" / (role["name"] + ".toml"),
            "\n".join(f"{k} = {json.dumps(v, ensure_ascii=False)}" for k, v in fields.items())
            + "\n",
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    changed = 0
    for dest, content in render():
        if dest.exists() and dest.read_text(encoding="utf-8") == content:
            continue
        changed += 1
        print(dest.relative_to(ROOT).as_posix())
        if not args.check:
            dest.parent.mkdir(exist_ok=True, parents=True)
            dest.write_text(content, encoding="utf-8", newline="\n")
    if args.check and changed:
        raise SystemExit("Role profiles have diverged. Review changes before regeneration.")


if __name__ == "__main__":
    main()
