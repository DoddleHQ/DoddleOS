import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "validate_findings.py"


class ValidateFindingsTest(unittest.TestCase):
    def run_validator(self, payload):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "findings.json"
            path.write_text(json.dumps(payload), encoding="utf-8")
            return subprocess.run(
                [sys.executable, str(SCRIPT), str(path)],
                capture_output=True,
                text=True,
            )

    def valid_finding(self):
        return {
            "id": "UX-001",
            "severity": "High",
            "evidence_class": "observed",
            "observation": "The modal has no visible focus state.",
            "user_impact": "Keyboard users cannot tell which control is focused.",
            "principle": "Accessibility / focus visibility",
            "fix": "Add a 2px focus ring and move focus into the dialog.",
            "evidence": "Keyboard traversal at 375px",
            "verification": "Tab through the modal and confirm focus is visible and trapped.",
            "effort": "S",
        }

    def test_valid_list_passes(self):
        result = self.run_validator([self.valid_finding()])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("PASS", result.stdout)

    def test_wrapped_document_passes(self):
        result = self.run_validator({"findings": [self.valid_finding()]})
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_missing_field_fails(self):
        finding = self.valid_finding()
        del finding["fix"]
        result = self.run_validator([finding])
        self.assertEqual(result.returncode, 1)
        self.assertIn("missing or empty required field 'fix'", result.stderr)

    def test_invalid_severity_and_duplicate_id_fail(self):
        first = self.valid_finding()
        second = self.valid_finding()
        second["severity"] = "Urgent"
        result = self.run_validator([first, second])
        self.assertEqual(result.returncode, 1)
        self.assertIn("invalid severity", result.stderr)
        self.assertIn("duplicate finding id", result.stderr)

    def test_empty_findings_fail(self):
        result = self.run_validator([])
        self.assertEqual(result.returncode, 1)
        self.assertIn("empty", result.stderr)

    def test_invalid_json_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.json"
            path.write_text("{not json", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(SCRIPT), str(path)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("ERROR", result.stderr)


if __name__ == "__main__":
    unittest.main()
