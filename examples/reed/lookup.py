"""Offline lookup by board label in the supplied synthetic parts list."""

import csv
import sys
from pathlib import Path


def lookup(label):
    with Path(__file__).with_name("parts.csv").open(encoding="utf-8", newline="") as stream:
        rows = [r for r in csv.DictReader(stream) if r["board"] == label.strip().upper()]
    if len(rows) != 1:
        return "UNRESOLVED"
    row = rows[0]
    return " / ".join(row[k] for k in ("board", "port", "adapter", "kit"))


if __name__ == "__main__":
    print(lookup(sys.argv[1] if len(sys.argv) == 2 else ""))
