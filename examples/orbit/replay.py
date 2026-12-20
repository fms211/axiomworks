"""Deduplicate fixture events by job and monotonic sequence. Never fetch an artifact."""

import json
from pathlib import Path


def terminal_events(job):
    """Yield a result once. Detect conflicting payloads and ignore identical repeats."""
    seen = {}
    terminal = None
    for event in job["timeline"]:
        identity = job["key"], event["sequence"]
        if identity in seen:
            if seen[identity] != event:
                raise ValueError(f"Conflicting event {identity}")
            continue
        seen[identity] = event
        if event["status"] == "FAILED":
            outcome = "ERROR " + event["reason"]
        elif event["status"] == "COMPLETE" and event.get("artifact"):
            outcome = "READY " + event["artifact"]
        else:
            continue
        if terminal is None:
            terminal = outcome
            yield outcome
        elif outcome != terminal:
            raise ValueError(f"Conflicting outcomes for {job['key']}")


def result(job):
    if job["accepted"] != 202:
        return "SUBMISSION_ERROR"
    results = list(terminal_events(job))
    return results[0] if results else "PENDING"


if __name__ == "__main__":
    data = json.loads(Path(__file__).with_name("events.json").read_text(encoding="utf-8"))
    for job in data["jobs"]:
        print(job["key"], result(job))
