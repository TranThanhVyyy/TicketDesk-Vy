"""Summarise a ticket CSV without loading Django or a database.

Usage: python scripts/ticket_csv_report.py tickets.csv --output report.json
The required columns are id, status and priority. Output never contains descriptions.
"""

import argparse
import csv
import json
from collections import Counter
from pathlib import Path

STATUSES = {"NEW", "IN_PROGRESS", "RESOLVED", "CLOSED"}


def summarise(source):
    statuses = Counter()
    priorities = Counter()
    seen = set()
    reader = csv.DictReader(source)
    if not {"id", "status", "priority"}.issubset(reader.fieldnames or []):
        raise ValueError("CSV requires id, status and priority columns")
    for line, row in enumerate(reader, start=2):
        ticket_id = (row.get("id") or "").strip()
        status = (row.get("status") or "").strip()
        priority = (row.get("priority") or "").strip()
        if not ticket_id or ticket_id in seen:
            raise ValueError(f"Line {line}: missing or duplicate ticket id")
        if status not in STATUSES or priority not in {"1", "2", "3"}:
            raise ValueError(f"Line {line}: invalid status or priority")
        seen.add(ticket_id)
        statuses[status] += 1
        priorities[priority] += 1
    return {
        "total": len(seen),
        "by_status": dict(statuses),
        "by_priority": dict(priorities),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.input.resolve() == args.output.resolve():
        parser.error("Output must differ from input")
    try:
        with args.input.open(encoding="utf-8-sig", newline="") as source:
            result = summarise(source)
        args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    except (OSError, ValueError) as error:
        parser.exit(2, f"Report failed: {error}\n")


if __name__ == "__main__":
    main()
