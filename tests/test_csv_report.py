import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "ticket_csv_report.py"


class CsvReportTests(unittest.TestCase):
    def run_report(self, content):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        source = root / "tickets.csv"
        output = root / "report.json"
        source.write_text(content, encoding="utf-8")
        # Fixed interpreter/script and temporary paths; no shell or external command input.
        result = subprocess.run(  # noqa: S603
            [sys.executable, str(SCRIPT), str(source), "--output", str(output)],
            capture_output=True,
            text=True,
            check=False,
        )
        return result, output

    def test_counts_real_input_and_omits_sensitive_text(self):
        result, output = self.run_report(
            "id,status,priority,description\n"
            "1,NEW,3,Thông tin nội bộ\n2,CLOSED,1,Private text\n3,NEW,3,VPN\n"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(output.read_text())
        self.assertEqual(data["total"], 3)
        self.assertEqual(data["by_status"], {"NEW": 2, "CLOSED": 1})
        self.assertEqual(data["by_priority"], {"3": 2, "1": 1})
        self.assertNotIn("Private text", output.read_text())

    def test_invalid_input_does_not_create_a_report(self):
        for content in (
            "title\nVPN\n",
            "id,status,priority\n1,BAD,3\n",
            "id,status,priority\n1,NEW,3\n1,CLOSED,1\n",
        ):
            with self.subTest(content=content):
                result, output = self.run_report(content)
                self.assertEqual(result.returncode, 2)
                self.assertFalse(output.exists())

    def test_empty_input_with_headers_is_valid(self):
        result, output = self.run_report("id,status,priority\n")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(output.read_text())["total"], 0)
