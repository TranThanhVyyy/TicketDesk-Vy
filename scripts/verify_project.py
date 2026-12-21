"""Validate local RTM paths, statuses and commit references; never award requirement PASS."""

import csv
import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATUSES = {"PASS", "PARTIAL", "FAIL", "BLOCKED", "NOT_VERIFIED"}
CONTRIBUTIONS = {"INHERITED", "MODIFIED", "NEW"}


def verify():
    git = shutil.which("git")
    if not git:
        raise RuntimeError("Git executable not found")
    errors = []
    with (ROOT / "docs/REQUIREMENTS_TRACEABILITY.csv").open(encoding="utf-8-sig") as handle:
        rows = list(csv.DictReader(handle))
    seen = set()
    for row in rows:
        identifier = row["Requirement ID"]
        if identifier in seen or None in row:
            errors.append(f"{identifier}: duplicate identifier or malformed CSV")
        seen.add(identifier)
        if row["Status"] not in STATUSES or row["Contribution type"] not in CONTRIBUTIONS:
            errors.append(f"{identifier}: invalid status/contribution type")
        for column in ("Source file", "Test file", "Evidence"):
            path = row[column]
            if path:
                target = (ROOT / path).resolve()
                if not target.is_relative_to(ROOT) or not target.is_file():
                    errors.append(f"{identifier}: missing or unsafe {column}: {path}")
        commit = row["Commit SHA"]
        if commit:
            if not re.fullmatch(r"[a-f0-9]{7,40}", commit):
                errors.append(f"{identifier}: invalid commit format")
            else:
                result = subprocess.run(  # noqa: S603
                    [git, "cat-file", "-e", f"{commit}^{{commit}}"],
                    cwd=ROOT,
                    capture_output=True,
                    check=False,
                )
                if result.returncode:
                    errors.append(f"{identifier}: unknown commit {commit}")
        if row["Status"] == "PASS" and not all(
            row[column] for column in ("Test file", "Evidence", "Commit SHA")
        ):
            errors.append(f"{identifier}: PASS lacks test/evidence/commit")
    for error in errors:
        print(error)
    print(f"RTM integrity: {len(rows)} rows checked; {len(errors)} errors. No statuses changed.")
    return bool(errors)


if __name__ == "__main__":
    raise SystemExit(verify())
