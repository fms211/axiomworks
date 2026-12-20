"""Check offline routing only. Human judgments are kept in a separate review record."""

import json
import runpy
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
planner = runpy.run_path(str(BASE.parent / "plugins/axiomworks/skills/axiomworks/scripts/plan.py"))[
    "plan"
]


def load(key):
    return json.loads((BASE / (key + ".json")).read_text(encoding="utf-8"))


def check():
    tasks = load("tasks")
    rubrics = load("rubrics")
    skills = load("skill-cases")
    if [r["id"] for r in tasks] != [f"R{i:02d}" for i in range(1, 25)] or [
        e["id"] for e in rubrics
    ] != [r["id"] for r in tasks]:
        raise ValueError("Missing or duplicate task / rubric")
    expected = {"A": 3, "B": 3, "C": 4, "D": 2, "E": 3, "F": 3}
    expected_keys = {f"{prefix}{i:02d}" for prefix, n in expected.items() for i in range(1, n + 1)}
    if {x["id"] for x in skills} != expected_keys or len(skills) != 18:
        raise ValueError("Check specialist coverage")
    failures = []
    for task, rule in zip(tasks, rubrics, strict=True):
        result = planner(task["request"])
        settings = result["settings"]
        selected = [m["id"] for m in result["skills"]]
        if (
            rule["skill"] not in selected
            or settings["scope"] != rule["scope"]
            or (rule["control"] and rule["control"] not in settings.values())
        ):
            failures.append((task["id"], settings, selected))
    for item in skills:
        result = planner(item["request"])
        selected = [m["id"] for m in result["skills"]]
        if item["id"] not in selected:
            failures.append((item["id"], selected))
    for item in failures:
        print("ROUTING MISMATCH", item)
    print(f"Routing checks: {42 - len(failures)}/42 · 24 requests and 18 specialist entry points.")
    return int(bool(failures))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(check())
