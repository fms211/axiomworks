"""Summarize a bounded, local Git revision range without sending or publishing anything."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from collections import Counter
from pathlib import Path


def git(repo, *args):
    result = subprocess.run(
        ["git", "--no-optional-locks", "-C", str(repo), *args],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env={**os.environ, "GIT_TERMINAL_PROMPT": "0"},
        check=False,
    )
    if result.returncode:
        raise ValueError(result.stderr.decode("utf-8", "replace").strip())
    return result.stdout.decode("utf-8", "replace")


def resolve(repo, ref):
    return git(repo, "rev-parse", "--verify", "--end-of-options", ref + "^{commit}").strip()


def collect(repo, start, end, limit, paths=False):
    stop = resolve(repo, end)
    begin = resolve(repo, start) if start else None
    selector = begin + ".." + stop if begin else stop
    log = git(
        repo,
        "log",
        "--no-merges",
        "-n",
        str(limit + 1),
        "-z",
        "--format=%H%x00%cs%x00%s",
        selector,
        "--",
    )
    fields = log.rstrip("\0").split("\0") if log else []
    commits = []
    files = set()
    events = Counter()
    for i in range(0, min(len(fields), limit * 3), 3):
        oid, date, summary = fields[i : i + 3]
        raw = git(
            repo,
            "diff-tree",
            "--no-commit-id",
            "--root",
            "--no-renames",
            "--name-status",
            "-r",
            "-z",
            oid,
            "--",
        )
        tokens = raw.rstrip("\0").split("\0") if raw else []
        changed = []
        for status, filename in zip(tokens[::2], tokens[1::2]):
            changed.append((status, filename))
            files.add(filename)
            events[status] += 1
        record = {"sha": oid, "date": date, "subject": summary, "file_count": len(changed)}
        if paths:
            record["changes"] = changed
        commits.append(record)
    return {
        "from_exclusive": begin,
        "to_inclusive": stop,
        "commits": commits,
        "truncated": len(fields) > limit * 3,
        "distinct_files": len(files),
        "file_events": dict(events),
        "scope": "Non-merge commits reachable in the selected range. Renames count as delete/add. No deployment, authorship or hours inferred.",
    }


def markdown(data):
    first = data["from_exclusive"] or "(history)"
    lines = [
        "# Engineering record",
        "",
        f"`{first}` → `{data['to_inclusive']}`",
        "",
        f"{len(data['commits'])} non-merge commits · {data['distinct_files']} distinct paths",
        "",
        data["scope"],
        "",
    ]
    if data["truncated"]:
        lines.extend(["**Partial history.** Raise --limit to include older entries.", ""])
    for c in data["commits"]:
        title = c["subject"].replace("<", "&lt;").replace(">", "&gt;").replace("[", r"\[")
        lines.append(f"- {c['date']} · `{c['sha'][:12]}` · {title} ({c['file_count']} paths)")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path)
    parser.add_argument("--since-ref", help="Exclude commits reachable from this revision")
    parser.add_argument("--to", default="HEAD")
    parser.add_argument("--limit", type=int, default=30)
    parser.add_argument("--paths", action="store_true", help="Include changed filenames in JSON")
    parser.add_argument("--markdown", action="store_true")
    args = parser.parse_args()
    if not 1 <= args.limit <= 500:
        parser.error("--limit must be 1 through 500")
    try:
        data = collect(args.repo, args.since_ref, args.to, args.limit, args.paths)
    except (ValueError, OSError) as error:
        parser.error(str(error))
    print(markdown(data) if args.markdown else json.dumps(data, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
