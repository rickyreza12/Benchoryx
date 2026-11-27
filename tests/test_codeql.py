import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from benchoryx.adapters.codeql import run_codeql


class CodeQLTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.fixture = self.root / "case.py"
        self.fixture.write_text("pass", encoding="utf-8")
        (self.root / "db").mkdir()
        (self.root / "local.qls").touch()
        self.config = self.root / "config.json"
        self.config.write_text(json.dumps({"languages": {"python": {
            "source_root": ".", "database": "db", "query_suite": "local.qls"}}}), encoding="utf-8")

    def scan(self):
        return run_codeql(self.fixture, 5, self.config)

    def payload(self):
        def finding(uri, rule, line):
            return {"ruleId": rule, "message": {"text": "Synthetic finding"},
                    "locations": [{"physicalLocation": {"artifactLocation": {"uri": uri},
                                                        "region": {"startLine": line}}}]}
        return {"version": "2.1.0", "runs": [{"tool": {"driver": {
            "name": "CodeQL", "semanticVersion": "2.20.0",
            "rules": [{"id": "local/query", "properties": {"category": "SID.EXPORT_SCOPE"}},
                      {"id": "local/unmapped"}]}},
            "results": [finding(self.fixture.as_uri(), "local/query", 3),
                        finding("case.py", "local/unmapped", 4),
                        finding("other.py", "local/query", 9)]}]}

    def write_report(self, payload):
        def invoke(command, **kwargs):
            output = next(arg.split("=", 1)[1] for arg in command if arg.startswith("--output="))
            Path(output).write_text(json.dumps(payload), encoding="utf-8")
            self.assertEqual(command[1:3], ["database", "analyze"])
            self.assertEqual(kwargs["timeout"], 5)
            return subprocess.CompletedProcess(command, 0, "", "")
        return invoke

    @patch("benchoryx.adapters.codeql.shutil.which", return_value=None)
    def test_missing_binary(self, _):
        self.assertEqual(self.scan()["status"], "unsupported")

    @patch("benchoryx.adapters.codeql.shutil.which", return_value="codeql")
    def test_missing_config_and_language(self, _):
        self.config.unlink()
        self.assertEqual(self.scan()["status"], "unsupported")
        self.fixture = self.root / "case.txt"
        self.assertEqual(self.scan()["status"], "unsupported")

    @patch("benchoryx.adapters.codeql.shutil.which", return_value="codeql")
    @patch("benchoryx.adapters.codeql.subprocess.run")
    def test_normalization(self, run, _):
        run.side_effect = self.write_report(self.payload())
        result = self.scan()
        self.assertEqual(result["status"], "ok", result["error"])
        self.assertEqual(result["version"], "2.20.0")
        self.assertIsNone(result["peak_memory_mb"])
        self.assertEqual([(f["category"], f["line"]) for f in result["findings"]],
                         [("SID.EXPORT_SCOPE", 3), ("unknown", 4)])
        self.assertTrue(all(Path(f["path"]) == self.fixture.resolve() for f in result["findings"]))

    @patch("benchoryx.adapters.codeql.shutil.which", return_value="codeql")
    @patch("benchoryx.adapters.codeql.subprocess.run")
    def test_failed_and_timeout(self, run, _):
        run.return_value = subprocess.CompletedProcess([], 2, "", "query failed")
        self.assertEqual(self.scan()["status"], "failed")
        run.side_effect = subprocess.TimeoutExpired("codeql", 5)
        self.assertEqual(self.scan()["status"], "timeout")

    @patch("benchoryx.adapters.codeql.shutil.which", return_value="codeql")
    @patch("benchoryx.adapters.codeql.subprocess.run")
    def test_invalid_report(self, run, _):
        run.side_effect = self.write_report({"version": "2.1.0", "runs": []})
        self.assertEqual(self.scan()["status"], "failed")

    @patch("benchoryx.adapters.codeql.shutil.which", return_value="codeql")
    @patch("benchoryx.adapters.codeql.subprocess.run")
    def test_indexed_artifact_and_rule(self, run, _):
        payload = self.payload()
        entry = payload["runs"][0]
        entry["artifacts"] = [{"location": {"uri": "case.py", "uriBaseId": "%SRCROOT%"}}]
        entry["originalUriBaseIds"] = {"%SRCROOT%": {"uri": self.root.as_uri() + "/"}}
        entry["results"] = [{"ruleIndex": 0, "message": {"text": "indexed"},
            "locations": [{"physicalLocation": {"artifactLocation": {"index": 0},
                                               "region": {"startLine": 7}}}]}]
        run.side_effect = self.write_report(payload)
        self.assertEqual(self.scan()["findings"][0]["line"], 7)

if __name__ == "__main__":
    unittest.main()
