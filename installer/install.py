"""Local Skills and custom agents installer. No network or credentials."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "plugins/axiomworks/skills"
AGENTS = ROOT / "agents/codex"
VERSION = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
PREFIXES = {"skills": Path(".agents/skills"), "agents": Path(".codex/agents")}


def digest(path: Path):
    """Include relative names and data so a rename also counts as a user edit."""
    if path.is_symlink():
        raise ValueError(f"Refusing symbolic link {path}")
    if not path.exists():
        return None
    sha = hashlib.sha256()
    entries = sorted(path.rglob("*")) if path.is_dir() else [path]
    for item in entries:
        if item.is_symlink():
            raise ValueError(f"Refusing symbolic link {item}")
        if item.is_dir():
            continue
        if not item.is_file():
            raise ValueError(f"Not a regular file: {item}")
        rel = item.relative_to(path).as_posix()
        if "__pycache__" in item.parts and item.suffix == ".pyc":
            continue
        sha.update(rel.encode("utf-8") + b"\0" + hashlib.sha256(item.read_bytes()).digest())
    return sha.hexdigest()


def sources(group):
    if group == "skills":
        paths = [p for p in SKILLS.iterdir() if (p / "SKILL.md").is_file()]
        if len(paths) != 19:
            raise ValueError("Expected 19 skills in the full distribution")
    else:
        paths = list(AGENTS.glob("aw-*.toml"))
        if len(paths) != 15:
            raise ValueError("Expected 15 role profiles in the full distribution")
    return {p.name: p for p in sorted(paths)}


def under(home, path):
    if not path.resolve().is_relative_to(home) or path.is_symlink():
        raise ValueError(f"Path escapes the installation root: {path}")
    return path


def read_json(path, fallback):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else fallback


def save_json(path, data):
    tmp = path.with_suffix(".new")
    with tmp.open("x", encoding="utf-8", newline="\n") as out:
        json.dump(data, out, indent=2, sort_keys=True)
        out.write("\n")
        out.flush()
        os.fsync(out.fileno())
    tmp.replace(path)


@contextmanager
def exclusive(state):
    """The OS releases the lock on termination, even after a hard crash."""
    state.mkdir(parents=True, exist_ok=True)
    with (state / "installer.lock").open("a+b") as lock:
        if os.name == "nt":
            import msvcrt

            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl

            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


def copy_item(src, target):
    if src.is_dir():
        shutil.copytree(src, target, ignore=shutil.ignore_patterns("__pycache__"))
    else:
        shutil.copy2(src, target)


def entry_paths(home, state, group, record):
    """Validate every manifest-derived path before using it."""
    if group not in PREFIXES:
        raise ValueError("Unknown target group")
    result = {}
    for name, checksum in record.get("entries", {}).items():
        if (
            not name
            or name.startswith(".")
            or Path(name).name != name
            or "/" in name
            or "\\" in name
        ):
            raise ValueError("Invalid entry in the AxiomWorks ledger")
        if group == "agents" and (not name.startswith("aw-") or not name.endswith(".toml")):
            raise ValueError("Invalid role file")
        if not isinstance(checksum, str) or len(checksum) != 64:
            raise ValueError("Invalid digest in the AxiomWorks ledger")
        result[name] = under(home, home / PREFIXES[group] / name)
    return result


def inspect(home, state, group, action):
    record = read_json(state / (group + ".json"), {})
    src = sources(group)
    active = entry_paths(home, state, group, record)
    approved = record.get("entries", {})
    changes = []
    for name in sorted(set(src) | set(active)):
        dest = under(home, home / PREFIXES[group] / name)
        actual = digest(dest)
        if name in approved:
            status = "managed" if actual == approved[name] else "modified" if actual else "missing"
        else:
            status = "occupied" if actual else "available"
        if status == "managed" and (name not in src or digest(src[name]) != actual):
            status = "update"
        changes.append({"name": name, "path": str(dest), "status": status})
    issues = [
        i["path"]
        for i in changes
        if i["status"] in ("modified", "missing")
        or (i["status"] == "occupied" and action in ("install", "upgrade", "plan", "status"))
    ]
    return {
        "group": group,
        "version": record.get("version"),
        "entries": changes,
        "conflicts": issues,
    }


def recover(home, state, journal):
    tx = under(state, state / journal["transaction"])
    if tx.parent != state or not tx.name.startswith("change-"):
        raise ValueError("Invalid journal path")
    for group in reversed(journal["groups"]):
        before = journal["before"][group]
        after = journal["after"][group]
        old = entry_paths(home, state, group, before)
        new = entry_paths(home, state, group, after)
        for name, dest in (old | new).items():
            saved = under(tx, tx / group / "old" / name)
            # A staged item that never left new/ was never installed. An existing
            # destination in this case belongs to somebody else, even if identical.
            staged = tx / group / "new" / name
            if name in old and not saved.exists():
                continue
            if name not in old and staged.exists():
                continue
            if dest.exists():
                if digest(dest) != after.get("entries", {}).get(name):
                    raise ValueError(f"Preserving an external edit during recovery: {dest}")
                trash = under(tx, tx / group / "returned" / name)
                trash.parent.mkdir(exist_ok=True)
                dest.rename(trash)
            if saved.exists():
                saved.rename(dest)
        ledger = state / (group + ".json")
        ledger.with_suffix(".new").unlink(missing_ok=True)
        save_json(ledger, before)
    (state / "pending.json").unlink()


def apply(home, state, selected, action):
    tx = Path(tempfile.mkdtemp(dir=state, prefix="change-"))
    journal = {"transaction": tx.name, "groups": selected, "before": {}, "after": {}}
    for group in selected:
        record = read_json(state / (group + ".json"), {})
        journal["before"][group] = record
        work = tx / group
        (work / "old").mkdir(parents=True)
        (work / "new").mkdir()
        if action == "rollback":
            previous = record.get("previous")
            if not previous:
                raise ValueError(f"{group}: no previous installation to restore")
            old_targets = entry_paths(home, state, group, previous)
            for name, dest in old_targets.items():
                if name not in record.get("entries", {}) and dest.exists():
                    raise ValueError(f"Rollback blocked by an existing file: {dest}")
            source_root = under(state, state / previous["snapshot"] / group / "old")
            src = {name: under(state, source_root / name) for name in previous["entries"]}
            version = previous["version"]
        elif action == "uninstall":
            src = {}
            version = None
        else:
            src = sources(group)
            version = VERSION
        new = {"version": version, "entries": {}}
        for name, path in src.items():
            expected = digest(path)
            if action == "rollback" and expected != previous["entries"][name]:
                raise ValueError(f"Backup modified: {path}")
            dest = work / "new" / name
            copy_item(path, dest)
            if digest(dest) != expected:
                raise ValueError(f"Staged content mismatch: {name}")
            new["entries"][name] = expected
        if record.get("entries"):
            new["previous"] = {
                "version": record["version"],
                "entries": record["entries"],
                "snapshot": tx.name,
            }
        elif record.get("previous") and action != "rollback":
            new["previous"] = record["previous"]
        journal["after"][group] = new
    save_json(state / "pending.json", journal)
    try:
        for group in selected:
            before = journal["before"][group]
            after = journal["after"][group]
            old = entry_paths(home, state, group, before)
            new = entry_paths(home, state, group, after)
            for name, dest in (old | new).items():
                dest.parent.mkdir(parents=True, exist_ok=True)
                if digest(dest) != before.get("entries", {}).get(name):
                    raise ValueError(f"Target changed while staging: {dest}")
                if name in old:
                    dest.rename(tx / group / "old" / name)
                if name in new:
                    (tx / group / "new" / name).rename(dest)
            for name, dest in new.items():
                if digest(dest) != after["entries"][name]:
                    raise ValueError(f"Verification failed: {dest}")
            save_json(state / (group + ".json"), after)
        (state / "pending.json").unlink()
    except BaseException:
        recover(home, state, journal)
        raise


def run(action, home, groups):
    state = under(home, home / ".codex" / "axiomworks")
    pending = state / "pending.json"
    if action in ("plan", "status"):
        if pending.exists():
            raise ValueError("An interrupted installation needs recovery. Run recover first.")
        return [inspect(home, state, g, action) for g in groups]
    with exclusive(state):
        if pending.exists():
            if action != "recover":
                raise ValueError("Interrupted transaction. Run recover first.")
            recover(home, state, read_json(pending, None))
        (state / "pending.new").unlink(missing_ok=True)
        reports = [inspect(home, state, g, action) for g in groups]
        if action == "recover":
            return reports
        for report in reports:
            if report["conflicts"]:
                raise ValueError("Preserving external changes: " + ", ".join(report["conflicts"]))
            if (
                action == "install"
                and report["version"]
                and any(x["status"] != "managed" for x in report["entries"])
            ):
                raise ValueError("Installed contents differ. Review plan and use upgrade.")
            if action == "upgrade" and not report["version"]:
                raise ValueError(f"{report['group']}: install this group first")
        selected = [
            r["group"]
            for r in reports
            if action == "rollback"
            or (action == "uninstall" and r["version"])
            or (
                action in ("install", "upgrade")
                and (r["version"] != VERSION or any(e["status"] != "managed" for e in r["entries"]))
            )
        ]
        if selected:
            apply(home, state, selected, action)
        return [inspect(home, state, g, "status") for g in groups]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "action",
        choices=["plan", "install", "status", "upgrade", "rollback", "uninstall", "recover"],
    )
    parser.add_argument("--only", choices=["all", *PREFIXES], default="all")
    parser.add_argument(
        "--home", type=Path, default=Path.home(), help="target home, e.g. .local/sandbox"
    )
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    home = args.home.expanduser().resolve()
    if home == Path(home.anchor):
        parser.error("Choose a dedicated home directory")
    groups = list(PREFIXES) if args.only == "all" else [args.only]
    try:
        results = run(args.action, home, groups)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps(results, ensure_ascii=True, indent=2))
    else:
        print("AxiomWorks", VERSION, "/", args.action, "/", home)
        for item in results:
            managed = sum(e["status"] in ("managed", "update") for e in item["entries"])
            print(
                item["group"],
                "version",
                item["version"] or "none",
                "managed",
                managed,
                "conflicts",
                len(item["conflicts"]),
            )
            for e in item["entries"]:
                if args.action == "plan" or e["status"] in (
                    "modified",
                    "missing",
                    "occupied",
                    "update",
                ):
                    print(f"  {e['status']:10} {e['path']}")
    if any(report["conflicts"] for report in results):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
