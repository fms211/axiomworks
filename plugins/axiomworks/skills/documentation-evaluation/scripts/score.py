"""Validate an AxiomWorks review report and score only the verified evidence."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys
import tempfile
from pathlib import Path
from typing import Any

WEIGHTS = {
    "Q01": ("技术准确", 18),
    "Q02": ("完整性", 10),
    "Q03": ("技术深度", 8),
    "Q04": ("首次开发", 10),
    "Q05": ("代码复现", 12),
    "Q06": ("架构导航", 7),
    "Q07": ("表达", 7),
    "Q08": ("可视化", 7),
    "Q09": ("界面体验", 6),
    "Q10": ("排障", 6),
    "Q11": ("多语言版本", 5),
    "Q12": ("交付", 4),
}
SEVERITIES = ("P0", "P1", "P2", "P3")


def string_field(item: dict, key: str, location: str, required: bool = True) -> str:
    value = item.get(key, "")
    if not isinstance(value, str) or (required and not value.strip()):
        raise ValueError(f"{location}.{key} 应为{'非空' if required else ''}字符串")
    return value.strip()


def records(item: dict, key: str, location: str) -> list[dict]:
    values = item.get(key, [])
    if not isinstance(values, list) or not all(isinstance(x, dict) for x in values):
        raise ValueError(f"{location}.{key} 应为对象数组")
    return values


def normalize_dimensions(data: dict) -> list[dict]:
    dimensions = {}
    for index, entry in enumerate(records(data, "dimensions", "report")):
        location = f"dimensions[{index}]"
        code = string_field(entry, "id", location)
        if code not in WEIGHTS or code in dimensions:
            raise ValueError(f"{location}.id 未知或重复，应为唯一的 Q01 至 Q12")
        status = string_field(entry, "status", location)
        if status not in ("verified", "unverified", "na"):
            raise ValueError(f"{location}.status 应为 verified、unverified 或 na")
        evidence = string_field(entry, "evidence", location, required=status != "unverified")
        score = entry.get("score")
        if status == "verified":
            if type(score) not in (int, float) or not 0 <= score <= 100 or not math.isfinite(score):
                raise ValueError(f"{location}.score 应为 0 至 100 的数值")
        elif score is not None:
            raise ValueError(f"{location} 未验证或不适用，请移除 score")
        dimensions[code] = {"status": status, "score": score, "evidence": evidence}

    result = []
    for code, (name, weight) in WEIGHTS.items():
        default = {"status": "unverified", "score": None, "evidence": ""}
        result.append({"id": code, "name": name, "weight": weight, **dimensions.get(code, default)})
    return result


def normalize_issues(data: dict, dimensions: list[dict]) -> list[dict]:
    applicable = {item["id"] for item in dimensions if item["status"] != "na"}
    ids = set()
    result = []
    for index, entry in enumerate(records(data, "issues", "report")):
        location = f"issues[{index}]"
        issue = {
            key: string_field(entry, key, location)
            for key in ("id", "severity", "dimension", "title")
        }
        if issue["id"] in ids:
            raise ValueError(f"{location}.id 与已有问题重复")
        ids.add(issue["id"])
        if issue["severity"] not in SEVERITIES:
            raise ValueError(f"{location}.severity 应为 P0 至 P3")
        if issue["dimension"] not in applicable:
            raise ValueError(f"{location}.dimension 未知或被标记为不适用")
        for key in ("path", "original", "problem", "evidence", "suggestion", "retest", "rule"):
            issue[key] = string_field(entry, key, location, required=False)
        line = entry.get("line")
        if line is not None and (type(line) is not int or line < 1):
            raise ValueError(f"{location}.line 应为正整数")
        issue["line"] = line
        issue["feedback"] = [
            {
                key: string_field(feedback, key, f"{location}.feedback[{j}]")
                for key in ("role", "text")
            }
            for j, feedback in enumerate(records(entry, "feedback", location))
        ]
        result.append(issue)
    return result


def normalize_report(data: Any) -> dict:
    if not isinstance(data, dict):
        raise ValueError("报告根节点应为 JSON 对象")
    version = data.get("schema_version", 1)
    if type(version) is not int or version != 1:
        raise ValueError("仅支持 schema_version 为 1 的评审报告")
    report = {"schema_version": 1}
    for key in ("report_id", "title", "revision"):
        report[key] = string_field(data, key, "report")
    for key in ("scope", "generated_at"):
        report[key] = string_field(data, key, "report", required=False)
    report["dimensions"] = normalize_dimensions(data)
    report["issues"] = normalize_issues(data, report["dimensions"])
    summary = data.get("summary", {})
    if not isinstance(summary, dict):
        raise ValueError("summary 应为对象")
    report["summary"] = {}
    for key in ("pages", "links", "images", "assets", "external"):
        if key in summary:
            count = summary[key]
            if type(count) is not int or count < 0:
                raise ValueError(f"summary.{key} 应为非负整数")
            report["summary"][key] = count
    report["summary"]["issues"] = len(report["issues"])
    return report


def issue_fingerprint(issue: dict) -> str:
    return hashlib.sha256(json_text(issue).encode("utf-8")).hexdigest()[:24]


def calculate_scores(report: dict) -> dict:
    """Accept a normalized report. Never infer release readiness from a score."""
    dimensions = report["dimensions"]
    verified = [d for d in dimensions if d["status"] == "verified"]
    verified_weight = sum(d["weight"] for d in verified)
    applicable_weight = sum(d["weight"] for d in dimensions if d["status"] != "na")
    total = sum(d["score"] * d["weight"] for d in verified)
    counts = {level: 0 for level in SEVERITIES}
    for issue in report["issues"]:
        counts[issue["severity"]] += 1
    return {
        "schema_version": 1,
        "report_id": report["report_id"],
        "revision": report["revision"],
        "score": round(total / verified_weight, 2) if verified_weight else None,
        "coverage": round(100 * verified_weight / applicable_weight, 2)
        if applicable_weight
        else None,
        "verified_weight": verified_weight,
        "applicable_weight": applicable_weight,
        "blockers": counts["P0"] + counts["P1"],
        "severity_counts": counts,
        "dimensions": dimensions,
    }


def read_report(path: Path) -> dict:
    return normalize_report(json.loads(path.read_text(encoding="utf-8-sig")))


def write_text(path: Path, content: str) -> None:
    """Write beside the destination so an interrupted export preserves the previous file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    handle = tempfile.NamedTemporaryFile(
        dir=path.parent, encoding="utf-8", mode="w", delete=False, newline="\n"
    )
    try:
        with handle:
            handle.write(content)
        os.replace(handle.name, path)
    finally:
        Path(handle.name).unlink(missing_ok=True)


def json_text(data: dict) -> str:
    return json.dumps(data, allow_nan=False, ensure_ascii=False, indent=2) + "\n"


def ensure_distinct(*paths: Path | None) -> None:
    resolved = [path.resolve() for path in paths if path is not None]
    if len(set(resolved)) != len(resolved):
        raise ValueError("报告输入与各输出文件必须使用独立路径")


def report_error(exc: Exception) -> int:
    # Avoid copying local filesystem paths into machine-readable reports.
    message = exc.strerror if isinstance(exc, OSError) else str(exc)
    sys.stderr.buffer.write(json_text({"error": message}).encode("utf-8"))
    return 2


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        ensure_distinct(args.report, args.output)
        scores = calculate_scores(read_report(args.report))
        content = json_text(scores)
        if args.output:
            write_text(args.output, content)
        else:
            sys.stdout.buffer.write(content.encode("utf-8"))
        return 0
    except (ValueError, OSError, RecursionError) as exc:
        return report_error(exc)


if __name__ == "__main__":
    raise SystemExit(main())
