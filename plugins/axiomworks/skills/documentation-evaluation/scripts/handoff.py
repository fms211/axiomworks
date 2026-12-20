"""Join a locally exported decision file to its exact report. Produce a plan only."""

import argparse
import json
import sys
from pathlib import Path

from score import issue_fingerprint, json_text, read_report, report_error

ROUTES = {
    "采纳": "apply_proposal",
    "部分采纳": "limited_change",
    "自定义": "limited_change",
    "讨论": "discuss",
    "暂缓": "defer",
    "转研发": "engineering_review",
    "保留": "preserve",
    "需验证": "retest",
    "已解决": "retest",
    "": "pending",
}


def handoff(report, exported):
    if (
        not isinstance(exported, dict)
        or exported.get("schema_version") != 1
        or exported.get("report_id") != report["report_id"]
    ):
        raise ValueError("选择本报告的决策文件")
    records = exported.get("decisions")
    if not isinstance(records, list):
        raise ValueError("决策列表缺失")
    rows = {}
    for row in records:
        if not isinstance(row, dict) or not isinstance(row.get("id"), str) or row["id"] in rows:
            raise ValueError("存在重复或无效的决定编号")
        if (
            not isinstance(row.get("decision"), str)
            or row["decision"] not in ROUTES
            or not isinstance(row.get("note", ""), str)
        ):
            raise ValueError(f"{row['id']} 的意见无效")
        rows[row["id"]] = row
    items = []
    for issue in report["issues"]:
        decision = rows.pop(issue["id"], {})
        label = decision.get("decision", "")
        note = decision.get("note", "").strip()
        route = ROUTES[label]
        if decision and (
            exported.get("revision") != report["revision"]
            or decision.get("needs_retest")
            or decision.get("fingerprint") != issue_fingerprint(issue)
        ):
            route = "retest"
        elif route == "limited_change" and not note:
            route = "clarify_scope"
        item = {
            "id": issue["id"],
            "severity": issue["severity"],
            "title": issue["title"],
            "source": issue["path"],
            "line": issue["line"],
            "decision": label,
            "note": note,
            "next": route,
            "retest": issue["retest"],
        }
        if route == "apply_proposal":
            item["requested_change"] = issue["suggestion"]
        elif route == "limited_change":
            item["requested_change"] = note
        items.append(item)
    return {
        "schema_version": 1,
        "report_id": report["report_id"],
        "revision": report["revision"],
        "execution": "proposal_only",
        "items": items,
        "unmatched_ids": sorted(rows),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("decisions", type=Path)
    args = parser.parse_args()
    try:
        data = handoff(
            read_report(args.report), json.loads(args.decisions.read_text(encoding="utf-8-sig"))
        )
        print(json_text(data))
    except (ValueError, OSError, RecursionError) as exc:
        return report_error(exc)
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
