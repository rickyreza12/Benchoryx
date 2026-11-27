import json
from pathlib import Path
import shutil
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "rules" / "extension_a.yml"
LOCAL = ROOT / ".venv" / "Scripts" / "semgrep.exe"
SEMGREP = str(LOCAL) if LOCAL.is_file() else shutil.which("semgrep")

def execute(*args):
    return subprocess.run([SEMGREP, *args], cwd=ROOT, capture_output=True,
                          text=True, encoding="utf-8", errors="replace", timeout=120)

@unittest.skipUnless(SEMGREP, "Semgrep executable unavailable")
class ExtensionRuleTests(unittest.TestCase):
    def test_config_valid(self):
        result = execute("--validate", "--config", str(CONFIG))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_fixture_classifications(self):
        fragment = json.loads((ROOT / "specification" / "extension_a.json").read_text(encoding="utf-8"))
        expected = {}
        targets = []
        for scenario in fragment["scenarios"]:
            targets.append("fixtures/" + scenario["id"])
            for fixture in scenario["fixtures"]:
                expected[fixture["path"]] = (scenario["property_id"], fixture["expected"])
        result = execute("scan", "--config", str(CONFIG), "--json", "--metrics=off",
                         "--disable-version-check", "--no-git-ignore", *targets)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        scan = json.loads(result.stdout)
        self.assertEqual(scan["errors"], [])
        self.assertEqual(scan.get("skipped_rules", []), [])
        normalize = lambda path: Path(path).as_posix()
        self.assertEqual({normalize(path) for path in scan["paths"]["scanned"]}, set(expected))
        findings = {}
        for finding in scan["results"]:
            path = normalize(finding["path"])
            self.assertIn(path, expected)
            findings.setdefault(path, []).append(finding)
        for path, (category, outcome) in expected.items():
            with self.subTest(path=path):
                matches = findings.get(path, [])
                self.assertEqual(len(matches), int(outcome["vulnerable"]))
                for match in matches:
                    self.assertEqual(match["extra"]["metadata"]["category"], category)
                    self.assertEqual(match["start"]["line"], outcome["location"]["start_line"])
                    self.assertEqual(match["end"]["line"], outcome["location"]["end_line"])
        self.assertEqual(len(scan["results"]), 6)

if __name__ == "__main__":
    unittest.main()
