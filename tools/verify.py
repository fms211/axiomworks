"""Run repository checks and offline behavioral tests using Python 3.11+."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tomllib
from collections import Counter
from pathlib import Path
from urllib.parse import unquote, urlsplit

import sync_roles

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "plugins/axiomworks"
SKILLS = PACKAGE / "skills"
REFERENCES = SKILLS / "axiomworks/references"
LANGUAGES = ("en", "zh-CN", "zh-TW", "ja", "ko", "de", "fr", "es", "pt-BR", "ru")
READMES = ["README.md" if lang == "en" else f"README.{lang}.md" for lang in LANGUAGES]


def require(test, message):
    if not test:
        raise ValueError(message)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def simple_yaml(text):
    """The distribution uses a small YAML subset with scalar keys and one nested group."""
    output = {}
    current = output
    for line in text.splitlines():
        if not line.strip():
            continue
        key, sep, value = line.partition(":")
        require(sep and re.fullmatch(r"(\w[\w-]*|  \w[\w-]*)", key), f"Invalid field {line[:64]}")
        if not key.startswith("  "):
            current = output
        key = key.strip()
        require(key not in current, f"Duplicate field {key}")
        value = value.strip()
        if not value:
            current[key] = {}
            current = current[key]
        elif value.startswith('"'):
            current[key] = json.loads(value)
        else:
            require(re.fullmatch(r"[a-z0-9-]+", value), f"Quote field {key}")
            current[key] = value
    return output


def verify_registry():
    package = read_json(PACKAGE / "plugin.json")
    compat = read_json(PACKAGE / ".codex-plugin/plugin.json")
    version = (ROOT / "VERSION").read_text().strip()
    require(
        package["$schema"] == "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
        "Manifest schema",
    )
    require(
        package["name"] == compat["name"] == "axiomworks"
        and package["version"] == compat["version"] == version,
        "Package identity",
    )
    ui = package["extensions"]["com.openai"]["interface"]
    require(ui == compat["interface"] and len(ui["shortDescription"]) <= 30, "Plugin presentation")
    for prop in ("logo", "composerIcon"):
        icon = PACKAGE / ui[prop]
        require(icon.is_file() and icon.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"), prop)
    market = read_json(ROOT / ".agents/plugins/marketplace.json")
    require(
        market["name"] == "axiomworks-local" and market["plugins"][0]["name"] == "axiomworks",
        "Marketplace name",
    )
    require(
        (ROOT / market["plugins"][0]["source"]["path"]).resolve() == PACKAGE, "Marketplace target"
    )
    registry = read_json(REFERENCES / "registry.json")["skills"]
    roles = read_json(REFERENCES / "roles.json")["roles"]
    names = {s["name"] for s in registry}
    keys = {s["id"] for s in registry}
    require(len(keys) == len(names) == len(registry) == 19, "Expected 19 unique skills")
    require(
        Counter(k[0] for k in keys if k != "CORE") == dict(A=3, B=3, C=4, D=2, E=3, F=3),
        "Cluster counts",
    )
    require(names == {f.name for f in SKILLS.iterdir() if f.is_dir()}, "Skills and registry differ")
    codes = {r["id"] for r in roles}
    require(codes == {f"A{n:02d}" for n in range(16)} and len(roles) == 16, "Role IDs")
    require({code for role in roles for code in role["skills"]} == keys, "Role skill mapping")
    for path, content in sync_roles.render():
        require(path.read_text(encoding="utf-8") == content, f"Regenerate {path.name}")
        profile = tomllib.loads(content)
        require(
            profile["name"] == path.stem
            and profile["description"]
            and profile["developer_instructions"],
            path.name,
        )
    require(len(list((ROOT / "agents/codex").glob("*.toml"))) == 15, "Profile count")
    descriptions = set()
    for skill in registry:
        name = skill["name"]
        path = SKILLS / name
        require(
            skill["role"] in codes
            and re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name)
            and len(name) < 64,
            name,
        )
        main = path / "SKILL.md"
        text = main.read_text(encoding="utf-8")
        require(
            text.startswith("---\n") and main.stat().st_size <= 1048576 and "[TODO" not in text,
            name,
        )
        meta, body = text[4:].split("\n---\n", 1)
        parsed = simple_yaml(meta)
        require(parsed["name"] == name and bool(parsed["description"]) and body.strip(), name)
        descriptions.add(parsed["description"])
        ui = simple_yaml((path / "agents/openai.yaml").read_text(encoding="utf-8"))["interface"]
        require(
            ui["display_name"] == skill["title"] and 25 <= len(ui["short_description"]) <= 64, name
        )
        require("$" + name in ui["default_prompt"], name)
    require(len(descriptions) == 19, "Duplicate skill descriptions")
    print(f"PASS  {version}  1 marketplace / 19 skills / 16 roles / 15 custom profiles")


def links(path):
    text = path.read_text(encoding="utf-8")
    visible = re.sub(r"(?ms)^```[^\n]*\n.*?^```\s*$", "", text)
    for link in re.findall(r"!?\[[^\]\n]*\]\(([^)\s]+)\)", visible):
        if link.startswith("#") or urlsplit(link).scheme:
            continue
        yield unquote(urlsplit(link).path)


def verify_docs():
    expected = set(READMES)
    require({p.name for p in ROOT.glob("README*.md")} == expected, "README locale set")
    for name in READMES:
        path = ROOT / name
        refs = [s for s in links(path) if s.startswith("README")]
        require(len(refs) == 9 and set(refs) == expected - {name}, f"Language switcher: {name}")
        source = path.read_text(encoding="utf-8")
        for token in (
            "assets/axiomworks.png",
            "$axiomworks",
            "$sdk-documentation-expert",
            "installer/install.py",
            "tools/aw.py demo",
            "tools/aw.py verify",
            "tools/aw.py plan",
            "--home",
            "--only agents",
            "rollback",
            "uninstall",
        ):
            require(token in source, f"Missing {token} in {name}")
    doc_roots = (
        "plugins",
        "agents",
        "docs",
        "examples",
        "evals",
        "studio",
        "ui-library",
        "integrations",
        "domains",
    )
    pages = [ROOT / name for name in READMES]
    pages.extend(p for d in doc_roots for p in (ROOT / d).rglob("*.md"))
    pages.extend(p for p in ROOT.glob("*.md") if p.name not in expected)
    total = 0
    for path in pages:
        for link in links(path):
            dest = (path.parent / link).resolve()
            limit = (
                SKILLS / path.relative_to(SKILLS).parts[0] if path.is_relative_to(SKILLS) else ROOT
            )
            require(
                dest.is_relative_to(limit) and dest.exists(), f"{path.relative_to(ROOT)} -> {link}"
            )
            actual = dest
            while actual != limit:
                require(
                    actual.name in {p.name for p in actual.parent.iterdir()},
                    f"Case mismatch: {link}",
                )
                actual = actual.parent
            total += 1
    print(f"PASS  10 READMEs / 90 language switches / {total} local Markdown destinations")
    for name in ("en", "zh-CN"):
        pdf = ROOT / f"docs/manuals/AxiomWorks-User-Guide-{name}.pdf"
        raw = pdf.read_bytes()
        require(raw.startswith(b"%PDF-") and b"%%EOF" in raw[-1024:], pdf.name)
    print("PASS  2 PDF file envelopes (visual review is separate)")


def main():
    verify_registry()
    verify_docs()
    result = subprocess.run(
        [
            sys.executable,
            "-B",
            "-X",
            "utf8",
            "-m",
            "unittest",
            "discover",
            "-s",
            "tests",
            "-p",
            "test_*.py",
        ],
        cwd=ROOT,
    )
    if result.returncode:
        return result.returncode
    return subprocess.run(
        [sys.executable, "-B", "-X", "utf8", str(ROOT / "evals/run.py")], cwd=ROOT
    ).returncode


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, KeyError, OSError) as error:
        print(f"FAIL  {error}", file=sys.stderr)
        raise SystemExit(1)
