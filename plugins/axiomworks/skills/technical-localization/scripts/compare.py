"""Compare technical anchors, literals and code in Markdown editions. Offline, lexical check."""

import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

FIELD = re.compile(r"`([^`\r\n]+)`")
TOKEN = re.compile(
    r"(?<![A-Za-z0-9_])(?:\{[A-Za-z_]\w*\}|[+-]?\d+(?:\.\d+)?\s*(?:Hz|kHz|ms|s|Mbps|kbps|m/s|rad/s|V|A|°C|mm|kg)|v?\d+\.\d+\.\d+|[A-Za-z_][A-Za-z_0-9:]*\(\))(?![A-Za-z0-9_])"
)
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})\s*([a-zA-Z0-9_+-]*)")


def scan(path):
    facts = Counter()
    headings = []
    ids = []
    fence = None
    language = ""
    start = 0
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    for number, line in enumerate(lines, 1):
        if fence:
            if re.fullmatch(
                r" {0,3}" + re.escape(fence[0]) + "{" + str(len(fence)) + r",}\s*", line
            ):
                if language not in ("", "text", "console", "plaintext", "md", "markdown"):
                    code = "\n".join(x.rstrip() for x in lines[start : number - 1])
                    facts[f"code:{language}:" + hashlib.sha256(code.encode()).hexdigest()[:16]] += 1
                fence = None
            continue
        marker = FENCE.match(line)
        if marker:
            fence, language = marker.groups()
            start = number
            continue
        title = re.match(r"^(#{1,6})\s+(.+)", line)
        if title:
            headings.append(len(title[1]))
            explicit = re.search(r"\{#([^}\s]+)\}", title[2])
            if explicit:
                ids.append(explicit[1])
        text = FIELD.sub("", line)
        for item in FIELD.findall(line):
            facts["literal:" + item] += 1
        for item in TOKEN.findall(text):
            facts["value:" + re.sub(r"\s+", "", item)] += 1
    return {
        "facts": facts,
        "structure": headings,
        "ids": ids,
        "open_fence": start if fence else None,
    }


def compare(source, translation):
    left, right = scan(source), scan(translation)
    changes = {}
    if left["facts"] != right["facts"]:
        changes["source_only"] = dict(left["facts"] - right["facts"])
        changes["target_only"] = dict(right["facts"] - left["facts"])
    for key in ("structure", "ids", "open_fence"):
        if left[key] != right[key] or (key == "open_fence" and left[key]):
            changes[key] = [left[key], right[key]]
    return changes


def entries(root):
    return {
        p.relative_to(root).as_posix(): p
        for p in root.rglob("*.md")
        if not p.is_symlink()
        and p.resolve().is_relative_to(root.resolve())
        and all(
            part not in {".git", ".venv", ".vitepress", "node_modules", "dist"}
            for part in p.relative_to(root).parts
        )
    }


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path)
    cli.add_argument("target", type=Path)
    args = cli.parse_args()
    try:
        if args.source.is_file() and args.target.is_file():
            before, after = {"document": args.source}, {"document": args.target}
        elif args.source.is_dir() and args.target.is_dir():
            before, after = entries(args.source), entries(args.target)
            if not before or not after:
                cli.error("Both directories need Markdown pages")
        else:
            cli.error("Supply two files or two directories")
        keys = sorted(set(before) | set(after))
        findings = {}
        for key in keys:
            if key not in before or key not in after:
                findings[key] = "missing_source" if key not in before else "missing_target"
            else:
                review = compare(before[key], after[key])
                if review:
                    findings[key] = review
    except (OSError, UnicodeError) as error:
        cli.error(str(error))
    print(
        json.dumps(
            {
                "pages": len(keys),
                "review": findings,
                "scope": "Lexical hints only. Review translated examples, changed anchors, explicit units and technical meanings manually.",
            },
            indent=2,
            ensure_ascii=False,
        )
    )
    return int(bool(findings))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
