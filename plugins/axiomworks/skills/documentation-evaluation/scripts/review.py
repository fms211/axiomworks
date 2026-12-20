"""Build a self-contained offline review page from an AxiomWorks JSON report."""

import argparse
import hashlib
from base64 import b64encode
from pathlib import Path

from score import (
    calculate_scores,
    ensure_distinct,
    issue_fingerprint,
    json_text,
    read_report,
    report_error,
    write_text,
)

ASSETS = Path(__file__).resolve().parents[1] / "assets" / "review"


def inline_json(data: dict) -> str:
    """Prevent JSON strings from closing the script element or starting HTML comments."""
    return json_text(data).translate(
        str.maketrans(
            {
                "<": r"\u003c",
                ">": r"\u003e",
                "&": r"\u0026",
                "\u2028": r"\u2028",
                "\u2029": r"\u2029",
            }
        )
    )


def render(report: dict, scores: dict) -> str:
    script = (ASSETS / "review.js").read_text(encoding="utf-8")
    stylesheet = (ASSETS / "review.css").read_text(encoding="utf-8")
    template = (ASSETS / "index.html").read_text(encoding="utf-8")
    digest = b64encode(hashlib.sha256(script.encode("utf-8")).digest()).decode("ascii")
    # Match each decision to the evidence as well as the issue ID and report revision.
    issues = [{**issue, "fingerprint": issue_fingerprint(issue)} for issue in report["issues"]]
    payload = {**report, "issues": issues, "scores": scores, "dimensions": scores["dimensions"]}
    payload["scores"] = {key: value for key, value in scores.items() if key != "dimensions"}
    return (
        template.replace("{{SCRIPT_HASH}}", digest, 1)
        .replace("{{STYLE}}", stylesheet, 1)
        .replace("{{SCRIPT}}", script, 1)
        .replace("{{REPORT}}", inline_json(payload), 1)
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--scores", type=Path, help="同时输出评分 JSON")
    args = parser.parse_args()
    try:
        ensure_distinct(args.report, args.output, args.scores)
        report = read_report(args.report)
        scores = calculate_scores(report)
        html = render(report, scores)
        if args.scores:
            write_text(args.scores, json_text(scores))
        write_text(args.output, html)
        return 0
    except (ValueError, OSError, RecursionError) as exc:
        return report_error(exc)


if __name__ == "__main__":
    raise SystemExit(main())
