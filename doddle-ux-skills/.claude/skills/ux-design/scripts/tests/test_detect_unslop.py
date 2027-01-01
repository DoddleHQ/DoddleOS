import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "detect_unslop.py"
spec = importlib.util.spec_from_file_location("detect_unslop", SCRIPT)
module = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(module)


class DetectUnslopAdapterTest(unittest.TestCase):
    def raw_result(self):
        return {
            "version": "4.1.0",
            "filesScanned": 3,
            "unreadable": [],
            "skipped": [],
            "findings": [
                {
                    "rule": "clickable-div",
                    "family": "accessibility",
                    "severity": "critical",
                    "file": "src/Card.tsx",
                    "line": 12,
                    "snippet": "<div onClick={open}>",
                    "message": "A clickable div has no keyboard path.",
                    "fix": "Use a button or add keyboard semantics.",
                },
                {
                    "rule": "status-dot",
                    "family": "looks-generated",
                    "severity": "minor",
                    "file": "src/Row.tsx",
                    "line": 8,
                    "snippet": "<span className='dot' />",
                    "message": "Decorative status dot.",
                    "fix": "Remove it or add a text label.",
                },
            ],
        }

    def test_build_command_pins_version_and_platform(self):
        cmd = module.build_command(["src"], platform="web")
        self.assertEqual(cmd[:5], ["npx", "--yes", "unslop-anything@4.1.0", "detect", "--json"])
        self.assertIn("src", cmd)
        self.assertEqual(cmd[-2:], ["--platform", "web"])

    def test_extract_json_ignores_prefix_text(self):
        raw = module.extract_json('before json\n{"findings": []}\nafter')
        self.assertEqual(raw, {"findings": []})

    def test_normalize_maps_to_contract(self):
        result = module.normalize_result(self.raw_result(), ["npx"])
        self.assertEqual(result["schema"], "doddle.ux.findings/v1")
        self.assertEqual(result["source"]["detector_version"], "4.1.0")
        findings = result["findings"]
        self.assertEqual(len(findings), 2)

        critical = findings[0]
        self.assertEqual(critical["severity"], "Critical")
        self.assertEqual(critical["evidence_class"], "deterministic")
        self.assertIn("clickable-div", critical["observation"])
        self.assertIn("src/Card.tsx:12", critical["evidence"])
        self.assertTrue(critical["verification"])
        self.assertEqual(critical["source"]["rule"], "clickable-div")

        minor = findings[1]
        self.assertEqual(minor["severity"], "Low")
        self.assertIn("status-dot", minor["id"])

    def test_normalized_output_passes_findings_validator(self):
        result = module.normalize_result(self.raw_result(), ["npx"])
        validator = SCRIPT.parent / "validate_findings.py"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "findings.json"
            path.write_text(json.dumps(result), encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, str(validator), str(path)],
                capture_output=True,
                text=True,
            )
        self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_no_run_prints_command(self):
        proc = subprocess.run(
            [sys.executable, str(SCRIPT), "src", "--platform", "web", "--no-run"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("unslop-anything@4.1.0 detect --json src --platform web", proc.stdout)


if __name__ == "__main__":
    unittest.main()
