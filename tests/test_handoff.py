import copy
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "plugins/axiomworks/skills/documentation-evaluation/scripts"))
from handoff import handoff
from score import issue_fingerprint, read_report


class DecisionTests(unittest.TestCase):
    def setUp(self):
        self.report = read_report(ROOT / "examples/review.json")
        self.rows = []
        for issue in self.report["issues"]:
            self.rows.append(
                {
                    "id": issue["id"],
                    "decision": "采纳",
                    "note": "",
                    "fingerprint": issue_fingerprint(issue),
                }
            )
        self.export = {
            "schema_version": 1,
            "report_id": "kestrel-lab",
            "revision": "0.9.2",
            "decisions": self.rows,
        }

    def test_scope(self):
        self.rows[0].update(decision="部分采纳", note="更改标题")
        self.rows[1]["decision"] = "部分采纳"
        self.rows[2]["decision"] = "已解决"
        self.rows[3]["decision"] = "保留"
        out = handoff(self.report, self.export)
        self.assertEqual(out["items"][0]["requested_change"], "更改标题")
        self.assertEqual(
            [i["next"] for i in out["items"]],
            ["limited_change", "clarify_scope", "retest", "preserve", "apply_proposal"],
        )
        self.assertTrue(all("requested_change" not in i for i in out["items"][1:4]))

    def test_conflicts(self):
        self.rows[0]["fingerprint"] = "stale"
        self.assertEqual(handoff(self.report, self.export)["items"][0]["next"], "retest")
        self.export["revision"] = "0.9.1"
        self.assertTrue(
            all(i["next"] == "retest" for i in handoff(self.report, self.export)["items"])
        )
        self.rows.append(copy.copy(self.rows[0]))
        with self.assertRaises(ValueError):
            handoff(self.report, self.export)
        self.export["report_id"] = "other"
        with self.assertRaises(ValueError):
            handoff(self.report, self.export)
