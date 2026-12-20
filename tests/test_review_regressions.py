"""Counterexamples reported by an independent reviewer during local acceptance."""

import json
import os
import runpy
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLANNER = runpy.run_path(str(ROOT / "plugins/axiomworks/skills/axiomworks/scripts/plan.py"))["plan"]
ENTRY = ROOT / "tools/aw.py"


def cli(*args):
    return subprocess.run(
        [sys.executable, "-B", "-X", "utf8", str(ENTRY), *map(str, args)],
        capture_output=True,
        encoding="utf8",
    )


class RegressionTests(unittest.TestCase):
    def test_explicit_assignment(self):
        for request, role in [("SDK reader test", "A14"), ("只对这一节做独立终审", "A15")]:
            proposed = PLANNER(request, scope="section")
            self.assertIn(role, [item["id"] for item in proposed["roles"]])
            single = PLANNER(request, scope="section", team="solo")
            self.assertEqual(["A00"], [r["id"] for r in single["roles"]])
        self.assertEqual(PLANNER("S1 SDK")["settings"], PLANNER("SDK", scenario="S1")["settings"])
        self.assertEqual(PLANNER("S1新建，W2润色", scenario="S1")["settings"]["writing"], "W2")
        self.assertEqual(
            PLANNER("S1新建，W2润色", scenario="S1", writing="W3")["settings"]["writing"], "W3"
        )

    def test_named_roles_and_sdk_versions(self):
        for message, required in [
            ("请 A14 从读者角度检查这一节", {"A14"}),
            ("让 A15 独立验收这段 SDK 文档", {"A15"}),
            ("请 A14 和 A15 审查 SDK 文档", {"A14", "A15"}),
            ("aw-quality-engineer 检查这段", {"A10"}),
        ]:
            self.assertTrue(required.issubset({item["id"] for item in PLANNER(message)["roles"]}))
            self.assertEqual(len(PLANNER(message, team="solo")["roles"]), 1)
        for msg in ("SDK v1 → v2", "SDK V1 到 V2", "review v3.0.1"):
            self.assertIsNone(PLANNER(msg)["settings"]["visual"])
        self.assertEqual(PLANNER("V4 交互演示")["settings"]["visual"], "V4")

    def test_skips_are_not_deletions(self):
        with tempfile.TemporaryDirectory() as tmp:
            base, candidate = Path(tmp) / "v1", Path(tmp) / "v2"
            for d in (base, candidate):
                d.mkdir()
            (base / "api.py").write_text("def temperature(): return 42")
            (candidate / "api.py").write_text("def temperature(")
            p = cli("sdk", candidate, "--old", base)
            self.assertEqual(p.returncode, 2)
            self.assertTrue(json.loads(p.stdout)["incomplete"])
            self.assertNotIn("changes", json.loads(p.stdout))
            for d in (base, candidate):
                (d / "core.py").write_text("def keep(): pass")
            p = cli("sdk", candidate, "--old", base)
            self.assertEqual(p.returncode, 0)
            report = json.loads(p.stdout)
            self.assertEqual(report["changes"]["removed"], [])
            self.assertTrue(report["changes"]["incomplete"])
            self.assertEqual(report["changes"]["excluded_files"], ["api.py"])

    def test_preprocessor_literal_and_chinese_context(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "api.hpp").write_text(
                '#pragma once\n#include "data.hpp"\n\nint temperature();\nvoid parse(const char* s="(");\nvoid close();\n'
            )
            md = root / "doc.md"
            md.write_text(
                "调用temperature()返回温度\n~~~ python\ndef change(\n~~~\n", encoding="utf8"
            )
            p = cli("sdk", root, "--docs", md)
            report = json.loads(p.stdout)
            self.assertEqual(
                [x["name"] for x in report["current"]["declarations"]],
                ["temperature", "parse", "close"],
            )
            self.assertEqual(report["current"]["declarations"][0]["line"], 4)
            self.assertNotIn("temperature", report["docs"]["unmentioned"])
            self.assertEqual(report["docs"]["snippets"][0]["check"], "review_context")

    def test_audit_keeps_original_inputs_and_drops_queries(self):
        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp) / "build"
            site.mkdir()
            (site / "index.html").write_text(
                '<h1>Demo</h1><a href="missing.html?ticket=sample_secret">Missing</a><script src="app.js"></script>'
            )
            for file in ("app.js", "data.json"):
                target = site / file
                target.write_text("preserve")
                self.assertEqual(cli("audit", site, "--output", target).returncode, 2)
                self.assertEqual(target.read_text(), "preserve")
            out = cli("audit", site)
            self.assertEqual(out.returncode, 1)
            self.assertIn("missing.html", out.stdout)
            self.assertNotIn("sample_secret", out.stdout)

    def test_non_latin_install_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "한글 实验"
            out = subprocess.run(
                [
                    sys.executable,
                    "-B",
                    str(ROOT / "installer/install.py"),
                    "install",
                    "--home",
                    str(path),
                    "--only",
                    "agents",
                ],
                env={**os.environ, "PYTHONIOENCODING": "gbk"},
                capture_output=True,
                encoding="utf-8",
            )
            self.assertEqual(out.returncode, 0, out.stderr)
            self.assertIn("한글", out.stdout)
            self.assertEqual(len(list((path / ".codex/agents").glob("aw-*.toml"))), 15)
