"""Regression tests for the offline workflow, synthetic examples and evidence fields."""

from __future__ import annotations

import itertools
import json
import re
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "plugins/axiomworks/skills"
PLAN = runpy.run_path(str(SKILLS / "axiomworks/scripts/plan.py"))
SDK = runpy.run_path(str(SKILLS / "sdk-documentation-expert/scripts/inspect_sdk.py"))
WORKLOG = runpy.run_path(str(SKILLS / "engineering-worklog-and-reporting/scripts/worklog.py"))
SAMPLES = ROOT / "examples"


def python(*args, cwd=ROOT):
    result = subprocess.run(
        [sys.executable, "-X", "utf8", "-B", *map(str, args)],
        cwd=cwd,
        encoding="utf-8",
        capture_output=True,
        check=True,
    )
    return result.stdout.strip()


class Pipeline(unittest.TestCase):
    def test_plan_combinations_preserve_controls(self):
        opts = PLAN["OPTIONS"]
        fields = ("scenario", "research", "scope", "mode")
        for vals in itertools.product(*(opts[k] for k in fields)):
            requested = dict(zip(fields, vals))
            p = PLAN["plan"]("SDK API", **requested)
            self.assertEqual({f: p["settings"][f] for f in fields}, requested)
            self.assertEqual(p["execution"], "proposal_only")
        p = PLAN["plan"]("create a new product SDK from scratch", scope="product", team="review")
        self.assertEqual(p["settings"]["scenario"], "S1")
        self.assertIn("A15", [r["id"] for r in p["roles"]])

    def test_versions_are_not_control_codes(self):
        plan = PLAN["plan"]("SDK v1.0.1 → v2.1.0")
        self.assertIsNone(plan["settings"]["visual"])
        p = PLAN["plan"]("Check this API", scope="point")
        self.assertEqual(p["settings"]["team"], "solo")
        p = PLAN["plan"]("W2 修改，绘制 V3 动图，C级调研")
        self.assertEqual(
            [p["settings"][k] for k in ("writing", "visual", "research")], ["W2", "V3", "C"]
        )

    def test_cpp_migration_public_surface(self):
        with tempfile.TemporaryDirectory() as tmp:
            h = Path(tmp) / "device.hpp"
            h.write_text(
                "namespace lab { class Client { public: void sample(int x); private: void secret(); }; }"
            )
            before = SDK["inventory"](h)
            h.write_text("namespace lab { struct Channel { void sample(int freq); }; }")
            delta = SDK["compare"](before, SDK["inventory"](h))
            self.assertEqual(delta["removed"], ["lab::Client::sample"])
            self.assertEqual(
                delta["possible_moves"],
                [{"old": "lab::Client::sample", "new": "lab::Channel::sample"}],
            )

    def test_mica_claim_and_copyable_block(self):
        path = SAMPLES / "mica"
        self.assertIn("23.5", python(path / "verify.py"))
        code = re.search(
            r"```python\n(.*?)\n```", (path / "guide.md").read_text(encoding="utf-8"), re.S
        )[1]
        self.assertEqual(python("-c", code), "23.5 23.5")
        self.assertEqual(python("-c", code.replace('unit="C"', 'unit="F"')), "23.5 74.3")
        data = json.loads(
            python(
                ROOT / "tools/aw.py",
                "sdk",
                path / "after",
                "--old",
                path / "before",
                "--docs",
                path / "guide.md",
            )
        )
        self.assertEqual(data["changes"]["changed"][0]["key"], "mica.Sensor.temperature")
        self.assertEqual(data["docs"]["snippets"][0]["check"], "syntax_ok")

    def test_orbit_failure_pending_and_idempotence(self):
        path = SAMPLES / "orbit"
        replay = runpy.run_path(str(path / "replay.py"))
        jobs = json.loads((path / "events.json").read_text())["jobs"]
        self.assertEqual(
            [replay["result"](j) for j in jobs],
            ["READY demo.csv", "ERROR COLUMN_UNAVAILABLE", "PENDING"],
        )
        self.assertEqual(list(replay["terminal_events"](jobs[0])), ["READY demo.csv"])
        for position in (3, 4):
            collision = {"sequence": position, "status": "COMPLETE", "artifact": "other.csv"}
            case = {**jobs[0], "timeline": [*jobs[0]["timeline"], collision]}
            with self.assertRaises(ValueError):
                replay["result"](case)

    def test_translation_checks_do_not_execute_documents(self):
        compare = runpy.run_path(str(SKILLS / "technical-localization/scripts/compare.py"))[
            "compare"
        ]
        with tempfile.TemporaryDirectory() as folder:
            zh, en = Path(folder) / "zh.md", Path(folder) / "en.md"
            zh.write_text("# 温度\n等待 200 ms，调用 `read()`。", encoding="utf-8")
            en.write_text("# Temperature\nWait 200 ms and call `read()`.", encoding="utf-8")
            self.assertFalse(compare(zh, en))
            en.write_text("# Temperature\nWait 200 s and call `read()`.", encoding="utf-8")
            self.assertIn("value:200s", compare(zh, en)["target_only"])

    def test_reed_single_key(self):
        lookup = runpy.run_path(str(SAMPLES / "reed/lookup.py"))["lookup"]
        self.assertEqual(lookup("rd-b"), "RD-B / J2 / Bridge-2 / Plus")
        self.assertEqual(lookup("RD-A"), "RD-A / H1 / Direct / Starter")
        for missing in ("", "3.0", "RD", "RD-C"):
            self.assertEqual(lookup(missing), "UNRESOLVED")

    def test_demo_and_audit_entrypoints(self):
        with tempfile.TemporaryDirectory() as tmp:
            entry = ROOT / "tools/aw.py"
            out = Path(tmp) / "new demo"
            python(entry, "demo", "--out", out, cwd=tmp)
            detail = json.loads((out / "scores.json").read_text(encoding="utf-8"))
            self.assertEqual(
                (detail["score"], detail["coverage"], detail["blockers"]), (76.74, 90, 1)
            )
            self.assertIn("KST-101", (out / "review.html").read_text(encoding="utf-8"))
            check = json.loads(
                python(entry, "audit", SAMPLES / "site", "--base", "/field/", cwd=tmp)
            )
            self.assertEqual(check["summary"]["issues"], 0)
            self.assertEqual(check["summary"]["pages"], 2)

    @unittest.skipUnless(shutil.which("git"), "Git unavailable")
    def test_worklog_scope(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)

            def git(*args):
                return subprocess.run(
                    [
                        "git",
                        "-c",
                        "user.name=Fixture",
                        "-c",
                        "user.email=local@example.invalid",
                        "-c",
                        "commit.gpgsign=false",
                        "-c",
                        "core.hooksPath=unused",
                        *args,
                    ],
                    cwd=repo,
                    text=True,
                    check=True,
                    capture_output=True,
                ).stdout.strip()

            git("init", "-q")
            for i in range(3):
                (repo / f"f{i // 2}.txt").write_text(str(i))
                git("add", ".")
                git("commit", "-qm", f"demo {i}")
            result = WORKLOG["collect"](repo, None, "HEAD", 50, True)
            self.assertEqual((len(result["commits"]), result["distinct_files"]), (3, 2))
            self.assertEqual(result["file_events"], {"A": 2, "M": 1})
            self.assertTrue(WORKLOG["collect"](repo, None, "HEAD", 2)["truncated"])
            self.assertEqual(len(WORKLOG["collect"](repo, "HEAD~1", "HEAD", 3)["commits"]), 1)
