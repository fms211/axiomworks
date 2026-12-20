"""Read Python signatures and C++ header candidates, compare two local snapshots."""

from __future__ import annotations

import argparse
import ast
import json
import os
import re
import sys
from pathlib import Path

SKIP = {".git", "node_modules", ".venv", "venv", "build", "out", "dist", "__pycache__", ".local"}
HEADERS = {".h", ".hh", ".hpp", ".hxx"}
LIMIT = 4 * 1024 * 1024


def files(root: Path, suffixes):
    if root.is_file():
        if root.suffix.lower() not in suffixes:
            raise ValueError(f"Unexpected file type: {root.name}")
        yield root
    elif root.is_dir():
        for base, dirs, names in os.walk(root, onerror=lambda err: fail(err)):
            dirs[:] = sorted(x for x in dirs if x not in SKIP and not (Path(base) / x).is_symlink())
            for name in sorted(names):
                path = Path(base) / name
                if path.suffix.lower() in suffixes and not path.is_symlink():
                    yield path
    else:
        raise ValueError(f"Source not found: {root}")


def fail(error):
    raise error


def label(root, path):
    return path.relative_to(root).as_posix() if root.is_dir() else path.name


def read(path):
    if path.stat().st_size > LIMIT:
        raise ValueError("file exceeds 4 MiB")
    return path.read_text(encoding="utf-8-sig")


def python_api(text, origin):
    """Read syntax without importing or executing the target package."""
    module = ast.parse(text, filename=origin)

    def visit(body, owner):
        for node in body:
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                continue
            if node.name.startswith("_") and node.name != "__init__":
                continue
            key = owner + "." + node.name
            if isinstance(node, ast.ClassDef):
                yield from visit(node.body, key)
                continue
            prefix = "async " if isinstance(node, ast.AsyncFunctionDef) else ""
            signature = prefix + node.name + "(" + ast.unparse(node.args) + ")"
            if node.returns is not None:
                signature += " -> " + ast.unparse(node.returns)
            yield dict(
                language="python",
                name=node.name,
                key=key,
                signature=signature,
                path=origin,
                line=node.lineno,
            )

    base = origin.rsplit(".", 1)[0].replace("/", ".").removesuffix(".__init__")
    yield from visit(module.body, base)


# Intentional candidate scanner. Scope resolution for macros, templates and generated APIs
# belongs to the target compiler. Remove comments while retaining original line numbers.
COMMENTS = re.compile(r'//[^\n]*|/\*[\s\S]*?\*/|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'')
SCOPE = re.compile(
    r"\b(namespace|class|struct)\s+(?:(?:[A-Z][A-Z_0-9]*API|final)\s+)?([a-zA-Z_]\w*(?:::\w+)*)"
)
METHOD = re.compile(r"(?:^|\s|[&*])(~?[A-Za-z_]\w*)\s*\(")


def header_api(text, origin):
    def strip(match):
        token = match.group()
        return ("\n" * token.count("\n") + " ") if token.startswith("/") else token

    body = COMMENTS.sub(strip, text)
    body = re.sub(r"(?m)^[ \t]*#[^\n]*", "", body)
    # Keep actual literals in the signature, masking them only for delimiter scanning.
    delimiters = COMMENTS.sub(lambda m: " " * len(m.group()), body)
    scopes = []
    start = 0
    depth = 0
    for pos, char in enumerate(delimiters):
        if char == "(":
            depth += 1
        elif char == ")":
            depth = max(0, depth - 1)
        if depth or char not in "{};:":
            continue
        if char == ":":
            if body[max(0, pos - 1)] == ":" or body[pos + 1 : pos + 2] == ":" or not scopes:
                continue
            access = body[start:pos].strip()
            if access in {"public", "private", "protected"}:
                scopes[-1][1] = access == "public"
                start = pos + 1
            continue
        raw = body[start:pos]
        first = start + len(raw) - len(raw.lstrip())
        phrase = " ".join(raw.split())
        start = pos + 1
        if char == "}":
            if scopes:
                scopes.pop()
            continue
        kind = SCOPE.search(phrase) if char == "{" else None
        if kind and "(" not in phrase[: kind.start()]:
            scopes.append([kind[2], kind[1] != "class"])
            continue
        found = METHOD.search(phrase)
        if (
            found
            and all(v for _, v in scopes)
            and not phrase.startswith(("using ", "typedef ", "static_assert", "enum ", "friend "))
        ):
            fn = found[1]
            if fn not in (
                "if",
                "for",
                "return",
                "switch",
                "decltype",
                "alignas",
                "sizeof",
                "noexcept",
            ):
                fullname = "::".join([n for n, _ in scopes if n] + [fn])
                line = body.count("\n", 0, first) + 1
                yield dict(
                    language="c++ candidate",
                    name=fn,
                    key=fullname,
                    signature=phrase,
                    path=origin,
                    line=line,
                )
        if char == "{":
            scopes.append(["", False])


def inventory(root):
    records = []
    skipped = []
    count = 0
    for source in files(root, HEADERS | {".py", ".pyi"}):
        count += 1
        path = label(root, source)
        parser = header_api if source.suffix.lower() in HEADERS else python_api
        try:
            records.extend(parser(read(source), path))
        except (OSError, ValueError, SyntaxError) as error:
            skipped.append({"path": path, "reason": str(error)})
    return {
        "file_count": count,
        "declarations": records,
        "skipped": skipped,
        "scanned": count - len(skipped),
        "incomplete": bool(skipped),
    }


def compare(before, after):
    omitted = {s["path"] for snapshot in (before, after) for s in snapshot["skipped"]}

    def signatures(snapshot):
        result = {}
        for record in snapshot["declarations"]:
            if record["path"] not in omitted:
                result.setdefault(record["key"], set()).add(record["signature"])
        return result

    left, right = signatures(before), signatures(after)
    added = sorted(right.keys() - left.keys())
    removed = sorted(left.keys() - right.keys())
    changed = [
        {"key": key, "old": sorted(left[key]), "new": sorted(right[key])}
        for key in sorted(left.keys() & right.keys())
        if left[key] != right[key]
    ]

    # A same-named method on another object only suggests a move.
    def leaf(key):
        return key.split("::")[-1].split(".")[-1]

    moves = [{"old": old, "new": new} for old in removed for new in added if leaf(old) == leaf(new)]
    return {
        "added": added,
        "removed": removed,
        "changed": changed,
        "possible_moves": moves,
        "incomplete": bool(omitted),
        "excluded_files": sorted(omitted),
    }


def doc_references(root, indices):
    """Collect literal mentions, with fenced snippet syntax reported separately."""
    hits = {item["name"]: [] for item in indices}
    pattern = re.compile(r"(?<![A-Za-z0-9_~])~?[A-Za-z_][A-Za-z0-9_]*(?![A-Za-z0-9_])")
    blocks = []
    skipped = []
    for path in files(root, {".md", ".mdx", ".rst"}):
        loc = label(root, path)
        try:
            lines = read(path).splitlines()
        except (OSError, ValueError) as exc:
            skipped.append({"path": loc, "reason": str(exc)})
            continue
        fence = None
        for number, line in enumerate(lines, 1):
            if not fence:
                marker = re.match(r"^ {0,3}(`{3,}|~{3,})[ \t]*([^ \t]*)", line)
                if marker:
                    fence, language = marker.groups()
                    language = language.lower()
                    start = number
                    continue
            elif re.fullmatch(
                r" {0,3}" + re.escape(fence[0]) + "{" + str(len(fence)) + r",}\s*", line
            ):
                block = {"path": loc, "line": start, "language": language, "check": "unverified"}
                if language.lower() in ("py", "python", "python3"):
                    try:
                        ast.parse("\n".join(lines[start : number - 1]))
                        block["check"] = "syntax_ok"
                    except SyntaxError as exc:
                        block.update(check="review_context", detail=exc.msg, offset=exc.lineno)
                blocks.append(block)
                fence = None
                continue
            for token in set(pattern.findall(line)) & hits.keys():
                hits[token].append(
                    {"path": loc, "line": number, "context": language if fence else "text"}
                )
        if fence:
            blocks.append(
                {"path": loc, "line": start, "language": language, "check": "unclosed_fence"}
            )
    return {
        "mentions": hits,
        "unmentioned": sorted(k for k, v in hits.items() if not v),
        "snippets": blocks,
        "skipped": skipped,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--old", type=Path)
    parser.add_argument("--docs", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = {
        "schema_version": 1,
        "scope": "Static signatures only. C++ entries are lexical candidates. Mentions include history and fragments. Verify with the compiler and a qualified target before accepting results.",
    }
    try:
        current = inventory(args.root)
        if not current["file_count"]:
            raise ValueError("No Python or C++ header inputs")
        result.update(current=current)
        failed = current["scanned"] == 0
        records = list(current["declarations"])
        if args.old:
            baseline = inventory(args.old)
            if not baseline["file_count"]:
                raise ValueError("No baseline inputs")
            failed = failed or baseline["scanned"] == 0
            result.update(baseline=baseline)
            if not failed:
                result["changes"] = compare(baseline, current)
            records += baseline["declarations"]
        if args.docs:
            result["docs"] = doc_references(args.docs, records)
        result["incomplete"] = any(
            data.get("skipped")
            for data in (current, result.get("baseline", {}), result.get("docs", {}))
        )
        if failed:
            result["error"] = (
                "At least one snapshot has no readable inputs. A comparison needs evidence on both sides."
            )
        out = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
        if args.output:
            with args.output.open("x", encoding="utf-8") as stream:
                stream.write(out)
        else:
            print(out, end="")
        return 2 if failed else 0
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
