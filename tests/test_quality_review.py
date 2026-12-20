"""Check scoring semantics and the offline bundle through their public entry points."""

import hashlib
import json
import re
import subprocess
import sys
import tempfile
import unittest
from base64 import b64encode
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "plugins/axiomworks/skills"
SCORE = SKILLS / "documentation-evaluation/scripts/score.py"
REVIEW = SKILLS / "documentation-evaluation/scripts/review.py"
AUDIT = SKILLS / "documentation-validation/scripts/audit.py"


class BundleReader(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.scripts = []
        self.in_script = False
        self.csp = ""

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            if attrs["id"] in self.ids:
                raise AssertionError("页面内存在重复 ID")
            self.ids.add(attrs["id"])
        if tag == "meta" and attrs.get("http-equiv") == "Content-Security-Policy":
            self.csp = attrs["content"]
        if tag == "script":
            if "src" in attrs:
                raise AssertionError("评审页依赖外部脚本")
            self.scripts.append("")
            self.in_script = True
        if tag in ("link", "img", "iframe") or any(key.startswith("on") for key in attrs):
            raise AssertionError("页面出现未预期的外部资源或事件属性")

    def handle_endtag(self, tag):
        if tag == "script":
            self.in_script = False

    def handle_data(self, data):
        if self.in_script:
            self.scripts[-1] += data


class ReviewTests(unittest.TestCase):
    def setUp(self):
        scratch = ROOT / ".local" / "quality"
        scratch.mkdir(parents=True, exist_ok=True)
        temporary = tempfile.TemporaryDirectory(dir=scratch)
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name)
        self.source = self.folder / "report.json"
        self.output = self.folder / "review.html"
        self.scores = self.folder / "scores.json"
        self.data = {
            "schema_version": 1,
            "report_id": "sample",
            "revision": "r2",
            "title": "评审样例",
            "issues": [],
            "dimensions": [],
        }

    def write_report(self):
        self.source.write_text(json.dumps(self.data, ensure_ascii=False), encoding="utf-8-sig")

    def cli(self, script, *args, expected=0):
        result = subprocess.run(
            [sys.executable, "-B", script, *args], capture_output=True, check=False
        )
        self.assertEqual(result.returncode, expected, result.stderr.decode("utf-8", "replace"))
        if expected == 2:
            self.assertIn("error", json.loads(result.stderr))
        return result.stdout

    def score(self):
        self.write_report()
        return json.loads(self.cli(SCORE, self.source))

    def unpack(self):
        reader = BundleReader()
        reader.feed(self.output.read_text(encoding="utf-8"))
        reader.close()
        self.assertEqual(len(reader.scripts), 2)
        payload, script = reader.scripts
        self.assertNotIn("<", payload)
        digest = b64encode(hashlib.sha256(script.encode("utf-8")).digest()).decode()
        self.assertIn("script-src 'sha256-" + digest + "'", reader.csp)
        self.assertIn("connect-src 'none'", reader.csp)
        self.assertIn("default-src 'none'", reader.csp)
        self.assertTrue(set(re.findall(r'byId\("([\w-]+)"\)', script)).issubset(reader.ids))
        return json.loads(payload)

    def test_weighted_scores_and_separate_blockers(self):
        self.data["dimensions"] = [
            {"id": "Q01", "status": "verified", "score": 90, "evidence": "接口对照"},
            {"id": "Q05", "status": "verified", "score": 50, "evidence": "运行记录"},
            {"id": "Q11", "status": "na", "evidence": "单语言交付"},
        ]
        self.data["issues"] = [
            {"id": level, "severity": level, "dimension": "Q01", "title": "问题"}
            for level in ("P0", "P1", "P2", "P3")
        ]
        scores = self.score()
        self.assertEqual(scores["score"], 74)
        self.assertEqual(scores["coverage"], 31.58)
        self.assertEqual(scores["verified_weight"], 30)
        self.assertEqual(scores["applicable_weight"], 95)
        self.assertEqual(scores["blockers"], 2)
        self.assertEqual(scores["severity_counts"], {"P0": 1, "P1": 1, "P2": 1, "P3": 1})
        self.assertEqual(
            [d["weight"] for d in scores["dimensions"]], [18, 10, 8, 10, 12, 7, 7, 7, 6, 6, 5, 4]
        )
        self.assertEqual(scores["dimensions"][1]["status"], "unverified")

    def test_no_evidence_no_score_and_all_na_has_no_denominator(self):
        result = self.score()
        self.assertIsNone(result["score"])
        self.assertEqual(result["coverage"], 0)
        self.data["dimensions"] = [
            {"id": f"Q{index:02}", "status": "na", "evidence": "范围外"} for index in range(1, 13)
        ]
        result = self.score()
        self.assertIsNone(result["score"])
        self.assertIsNone(result["coverage"])
        self.assertEqual(result["applicable_weight"], 0)

    def test_zero_score_is_valid(self):
        self.data["dimensions"] = [
            {"id": "Q04", "status": "verified", "score": 0, "evidence": "未完成"}
        ]
        result = self.score()
        self.assertEqual(result["score"], 0)
        self.assertEqual(result["coverage"], 10)

    def test_inconsistent_inputs_are_rejected_before_replacing_output(self):
        dimension = {"id": "Q01", "status": "verified", "score": 90, "evidence": "核实"}
        issue = {"id": "a", "severity": "P1", "dimension": "Q01", "title": "提示"}
        self.output.write_text("保留既有内容", encoding="utf-8")
        for changes in (
            {"schema_version": 2},
            {"dimensions": [dimension, dimension]},
            {"dimensions": [{**dimension, "evidence": ""}]},
            {"dimensions": [{**dimension, "score": True}]},
            {"dimensions": [{**dimension, "score": float("nan")}]},
            {"dimensions": [{**dimension, "status": "unverified"}]},
            {"dimensions": [{"id": "Q11", "status": "na"}]},
            {"issues": [issue, issue]},
            {"issues": [{**issue, "line": 0}]},
            {"issues": [{**issue, "severity": "urgent"}]},
            {"issues": [{**issue, "feedback": [{"role": "开发"}]}]},
            {
                "issues": [issue],
                "dimensions": [{"id": "Q01", "status": "na", "evidence": "范围外"}],
            },
        ):
            with self.subTest(changes=changes):
                self.source.write_text(json.dumps({**self.data, **changes}), encoding="utf-8")
                self.cli(REVIEW, self.source, "--output", self.output, expected=2)
                self.assertEqual(self.output.read_text(encoding="utf-8"), "保留既有内容")

    def test_inline_json_round_trip_and_csp(self):
        payload = (
            '</script><script>globalThis.bad=1</script><img onerror="bad()"> & \u2028 \u2029 中文'
        )
        self.data["title"] = payload
        self.data["issues"] = [
            {
                "id": "__proto__",
                "title": payload,
                "severity": "P3",
                "dimension": "Q04",
                "original": payload,
                "feedback": [{"role": "读者", "text": payload}],
            }
        ]
        standalone = self.score()
        self.cli(REVIEW, self.source, "--output", self.output, "--scores", self.scores)
        report = self.unpack()
        self.assertEqual(report["title"], payload)
        self.assertEqual(report["issues"][0]["original"], payload)
        self.assertEqual(report["issues"][0]["feedback"][0]["text"], payload)
        self.assertEqual(json.loads(self.scores.read_text(encoding="utf-8")), standalone)
        self.assertEqual(report["scores"]["coverage"], 0)

    def test_reread_file_and_prevent_overwrite_of_input(self):
        self.write_report()
        self.cli(REVIEW, self.source, "--output", self.output)
        self.assertEqual(self.unpack()["title"], "评审样例")
        self.data["title"] = "新一轮"
        self.write_report()
        original = self.source.read_bytes()
        self.cli(SCORE, self.source, "--output", self.source, expected=2)
        self.cli(REVIEW, self.source, "--output", self.source, expected=2)
        self.cli(REVIEW, self.source, "--output", self.output, "--scores", self.output, expected=2)
        self.assertEqual(self.source.read_bytes(), original)
        self.cli(REVIEW, self.source, "--output", self.output)
        self.assertEqual(self.unpack()["title"], "新一轮")

    def test_audit_can_feed_review_without_inventing_a_score(self):
        site = self.folder / "site"
        site.mkdir()
        (site / "index.html").write_text('<h1>首页</h1><a href="absent">缺失</a>', encoding="utf-8")
        self.cli(AUDIT, site, "--output", self.source, expected=1)
        self.cli(REVIEW, self.source, "--output", self.output)
        report = self.unpack()
        self.assertIsNone(report["scores"]["score"])
        self.assertEqual(report["scores"]["blockers"], 1)
        self.assertEqual(report["issues"][0]["path"], "index.html")
        self.assertEqual(report["summary"]["issues"], 1)


if __name__ == "__main__":
    unittest.main()
