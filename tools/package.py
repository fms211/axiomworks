"""Build an allowlisted local distribution and verify all stored bytes. Never publishes."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import stat
import subprocess
import sys
import tempfile
from pathlib import Path, PurePosixPath
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "distribution/files.txt"
VERSION = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
PLUGIN = "plugins/axiomworks/"
EXCLUDE = {
    ".local",
    ".git",
    ".env",
    "node_modules",
    "__pycache__",
    "output",
    "dist",
    ".venv",
    ".pytest_cache",
    ".ruff_cache",
}


def checksum(data):
    return hashlib.sha256(data).hexdigest()


def source_files():
    manifest = CATALOG.read_text(encoding="utf-8").splitlines()
    folded = set()
    for name in manifest:
        rel = PurePosixPath(name)
        if (
            not name
            or rel.is_absolute()
            or name != rel.as_posix()
            or ":" in name
            or "\\" in name
            or ".." in rel.parts
        ):
            raise ValueError(f"Invalid path {name!r}")
        if EXCLUDE.intersection(rel.parts) or name.casefold() in folded:
            raise ValueError(f"Excluded or duplicate path: {name}")
        path = ROOT.joinpath(*rel.parts)
        if not path.is_file() or not path.resolve().is_relative_to(ROOT):
            raise ValueError(f"Source missing or outside checkout: {name}")
        for part in (path, *path.parents):
            if part == ROOT:
                break
            if (
                part.is_symlink()
                or getattr(part.lstat(), "st_file_attributes", 0)
                & stat.FILE_ATTRIBUTE_REPARSE_POINT
            ):
                raise ValueError(f"Refusing linked content: {name}")
        folded.add(name.casefold())
        data = path.read_bytes()
        if path.suffix.lower() not in (".png", ".pdf", ".webp"):
            text = data.decode("utf-8")
            if re.search(
                r"(?i)[a-z]:[\\/]users[\\/]|/users/[^ \n/]+/desktop/|BEGIN (?:RSA |EC )?PRIVATE KEY",
                text,
            ):
                raise ValueError(f"Check source for local credentials or paths: {name}")
        yield name, data


def check_archive(path, expected):
    with ZipFile(path) as bundle:
        names = bundle.namelist()
        if len(names) != len(set(names)) or set(names) != set(expected):
            raise ValueError(f"Archive file list mismatch: {path}")
        for name in names:
            if bundle.read(name) != expected[name]:
                raise ValueError(f"Failed to recover {name}")
        if path.name.startswith("AxiomWorks-Plugin-"):
            if json.loads(bundle.read("plugin.json"))["version"] != VERSION:
                raise ValueError("Plugin version mismatch")
            if sum(n.endswith("/SKILL.md") for n in names) != 19:
                raise ValueError("Plugin must include 19 skill entries")


def zip_files(path, entries):
    if not entries:
        raise ValueError(f"Empty archive: {path}")
    with ZipFile(path, "x") as bundle:
        for key in sorted(entries):
            info = ZipInfo(key, (2026, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = (stat.S_IFREG | 0o644) << 16
            bundle.writestr(info, entries[key], compress_type=ZIP_DEFLATED, compresslevel=9)
    check_archive(path, entries)


def write_to(out):
    data = dict(source_files())
    if data.get("VERSION", b"").decode().strip() != VERSION:
        raise ValueError("Missing version marker")
    plugin = {p.removeprefix(PLUGIN): v for p, v in data.items() if p.startswith(PLUGIN)}
    # Render from staged input, not a previously cached user report.
    with tempfile.TemporaryDirectory(dir=out) as work:
        rendered = Path(work) / "review.html"
        subprocess.run(
            [
                sys.executable,
                "-X",
                "utf8",
                "-B",
                str(ROOT / "tools/aw.py"),
                "review",
                str(ROOT / "examples/review.json"),
                "--output",
                str(rendered),
                "--scores",
                str(Path(work) / "scores.json"),
            ],
            cwd=ROOT,
            check=True,
        )
        page = rendered.read_bytes()
        scores = (Path(work) / "scores.json").read_bytes()
    if dict(source_files()) != data:
        raise ValueError("Working files changed while packaging. Review the new snapshot.")
    full = {f"axiomworks/{p}": content for p, content in data.items()}
    full["axiomworks/output/demo/review.html"] = page
    full["axiomworks/output/demo/scores.json"] = scores
    zip_files(out / f"AxiomWorks-v{VERSION}.zip", full)
    zip_files(out / f"AxiomWorks-Plugin-v{VERSION}.zip", plugin)
    zip_files(
        out / f"AxiomWorks-Skills-v{VERSION}.zip",
        {k: v for k, v in plugin.items() if k.startswith("skills/")},
    )
    agents = {
        ".codex/agents/" + k.rsplit("/", 1)[-1]: v
        for k, v in data.items()
        if k.startswith("agents/codex/") and k.endswith(".toml")
    }
    if len(agents) != 15:
        raise ValueError("Incomplete agent bundle")
    zip_files(out / f"AxiomWorks-Agents-v{VERSION}.zip", agents)
    samples = {k: v for k, v in data.items() if k.startswith("examples/")}
    samples["review.html"] = page
    samples["scores.json"] = scores
    for name, value in plugin.items():
        if name == "skills/technical-visualization/assets/rate-lab.html":
            samples["rate-lab.html"] = value
        if name.startswith("skills/documentation-frontend/assets/components/"):
            samples["components/" + name.split("/")[-1]] = value
    zip_files(out / f"AxiomWorks-Examples-v{VERSION}.zip", samples)
    for name, content in data.items():
        if (
            name.startswith("docs/manuals/")
            and name.endswith(".pdf")
            or name in {"VALIDATION-REPORT.md", "RELEASE-NOTES.md"}
        ):
            if name.endswith(".md"):
                # Standalone release notes describe locations inside the source ZIP.
                content = re.sub(rb"\[([^]\n]+)\]\(([^)\s]+)\)", rb"\1 (`\2`)", content)
            (out / Path(name).name).write_bytes(content)
    manifest = {
        "project": "AxiomWorks",
        "version": VERSION,
        "stage": "local",
        "source_files": {p: checksum(v) for p, v in data.items()},
        "generated": {
            "output/demo/review.html": checksum(page),
            "output/demo/scores.json": checksum(scores),
        },
    }
    (out / "MANIFEST.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf8",
        newline="\n",
    )
    listing = "".join(
        f"{checksum(f.read_bytes())}  {f.name}\n" for f in sorted(out.iterdir()) if f.is_file()
    )
    (out / "SHA256SUMS").write_text(listing, encoding="utf8", newline="\n")


def verify_output(dest):
    lines = (dest / "SHA256SUMS").read_text(encoding="utf8").splitlines()
    checked = set()
    for line in lines:
        digest, filename = line.split("  ", 1)
        if (
            filename != Path(filename).name
            or filename in checked
            or not re.fullmatch("[a-f0-9]{64}", digest)
        ):
            raise ValueError("Invalid checksum entry")
        file = dest / filename
        if (
            file.is_symlink()
            or not file.resolve().is_relative_to(dest.resolve())
            or checksum(file.read_bytes()) != digest
        ):
            raise ValueError(f"Checksum mismatch: {filename}")
        checked.add(filename)
    expected = {f.name for f in dest.iterdir() if f.name != "SHA256SUMS"}
    if not checked or checked != expected:
        raise ValueError("Unexpected or missing files in distribution")
    return len(checked)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "dist" / ("v" + VERSION))
    parser.add_argument(
        "--check",
        action="store_true",
        help="Re-read the checksums of a previously prepared release",
    )
    args = parser.parse_args()
    out = args.out.resolve()
    if not re.fullmatch(r"\d+\.\d+\.\d+(?:-[a-z0-9.-]+)?", VERSION):
        parser.error("Invalid local version")
    if not args.check:
        if out.exists():
            parser.error("Choose a new --out directory to preserve existing releases")
        out.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="aw-stage-", dir=out.parent) as stage:
            candidate = Path(stage) / "bundle"
            candidate.mkdir()
            write_to(candidate)
            verify_output(candidate)
            candidate.rename(out)
    print(f"Verified {verify_output(out)} items in {out}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        sys.exit(str(exc))
