"""Check evaluation JSON, RTM paths, screenshot hashes and commit references."""

import csv
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    evaluation = json.loads((ROOT / "docs/evaluation/evaluation.json").read_text(encoding="utf-8"))
    assert evaluation["review"]["independent_review"] == "BLOCKED"
    manifest = json.loads((ROOT / "docs/evidence/screenshots/MANIFEST.json").read_text(encoding="utf-8"))
    for item in manifest["files"]:
        path = ROOT / "docs/evidence/screenshots" / item["path"]
        assert path.exists(), path
        digest = hashlib.sha256(path.read_bytes()).hexdigest().upper()
        assert digest == item["sha256"], path
    statuses = {"PASS", "PARTIAL", "FAIL", "BLOCKED", "NOT_VERIFIED"}
    with (ROOT / "docs/REQUIREMENTS_TRACEABILITY.csv").open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert rows and all(row["Status"] in statuses for row in rows)
    assert all((ROOT / row["Evidence"]).exists() for row in rows if row["Evidence"])
    sha = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    print(json.dumps({"requirements": len(rows), "screenshots": len(manifest["files"]), "head": sha}, ensure_ascii=False))


if __name__ == "__main__":
    main()
