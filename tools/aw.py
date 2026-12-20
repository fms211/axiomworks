"""AxiomWorks developer tools. Commands work from any directory with a source checkout."""

from __future__ import annotations

import argparse
import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "plugins/axiomworks/skills"
PARENT = SKILLS / "axiomworks"
COMMANDS = {
    "locales": (
        "technical-localization",
        "compare.py",
        "Compare Markdown editions for technical drift",
    ),
    "plan": ("axiomworks", "plan.py", "Suggest a scenario, specialists and a review plan"),
    "sdk": (
        "sdk-documentation-expert",
        "inspect_sdk.py",
        "Index Python/C++ SDK declarations and compare revisions",
    ),
    "audit": (
        "documentation-validation",
        "audit.py",
        "Check a static HTML site, its links and its assets",
    ),
    "score": (
        "documentation-evaluation",
        "score.py",
        "Compute quality, validation coverage and release blockers",
    ),
    "review": (
        "documentation-evaluation",
        "review.py",
        "Build a standalone review page from a report",
    ),
    "siyuan": (
        "siyuan-technical-knowledge",
        "siyuan.py",
        "Inspect or propose edits to a local SiYuan block",
    ),
    "worklog": (
        "engineering-worklog-and-reporting",
        "worklog.py",
        "Summarize Git history with traceable commit IDs",
    ),
    "handoff": (
        "documentation-evaluation",
        "handoff.py",
        "Convert exported decisions to a revision-checked action list",
    ),
}


def invoke(path, *args):
    if not path.is_file():
        raise FileNotFoundError(f"Missing tool in checkout: {path.name}")
    return subprocess.run(
        [sys.executable, "-B", "-X", "utf8", str(path), *map(str, args)], check=False
    ).returncode


def tool(command):
    skill, filename, _ = COMMANDS[command]
    return SKILLS / skill / "scripts" / filename


def doctor():
    available = {
        "version": (ROOT / "VERSION").read_text(encoding="utf-8").strip(),
        "python": sys.version.split()[0],
        "supported_python": sys.version_info >= (3, 11),
        "manifest": (SKILLS.parent / "plugin.json").is_file(),
        "skills": len(list(SKILLS.glob("*/SKILL.md"))),
        "agent_profiles": len(list((ROOT / "agents/codex").glob("aw-*.toml"))),
        "local_tools": {name: tool(name).is_file() for name in COMMANDS},
        "optional_executables": {
            name: bool(shutil.which(name))
            for name in ("git", "gh", "codex", "node", "g++", "cmake")
        },
        "authoring_libraries": {
            m: importlib.util.find_spec(m) is not None for m in ("yaml", "playwright", "reportlab")
        },
        "connections": "No requests sent. Check local SiYuan, REA and connected providers when a task needs them.",
    }
    print(json.dumps(available, indent=2))
    return (
        0
        if all(
            (
                available["supported_python"],
                available["manifest"],
                available["skills"] == 19,
                available["agent_profiles"] == 15,
                all(available["local_tools"].values()),
            )
        )
        else 1
    )


def main(argv):
    if sys.version_info < (3, 11):
        print("AxiomWorks requires Python 3.11+", file=sys.stderr)
        return 2
    if argv and argv[0] in COMMANDS:
        return invoke(tool(argv[0]), *argv[1:])
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(required=True, dest="name")
    commands.add_parser("doctor", help="Read local availability without contacting services")
    commands.add_parser(
        "verify", help="Run structural and behavioral checks in isolated workspaces"
    )
    demo = commands.add_parser(
        "demo", help="Render the offline sensor documentation review example"
    )
    demo.add_argument("--out", type=Path, default=Path("output/demo"))
    for name, (_, _, help_text) in COMMANDS.items():
        commands.add_parser(name, help=help_text)
    args = parser.parse_args(argv)
    if args.name == "doctor":
        return doctor()
    if args.name == "verify":
        return invoke(ROOT / "tools" / "verify.py")
    dest = args.out.expanduser().resolve()
    code = invoke(
        tool("review"),
        ROOT / "examples/review.json",
        "--output",
        dest / "review.html",
        "--scores",
        dest / "scores.json",
    )
    if not code:
        print("Offline review:", dest / "review.html")
    return code


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        raise SystemExit(main(sys.argv[1:]))
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        raise SystemExit(2)
