import json
from pathlib import Path
import subprocess
import sys
import os
import unittest
from unittest.mock import patch

from benchoryx.adapters import run_analyzer, _run_command, psutil


@patch("benchoryx.adapters.psutil", None)
class AdapterTests(unittest.TestCase):
    def run_scan(self, name="semgrep", suffix=".py"):
        return run_analyzer(name, Path("case" + suffix), 10, Path("rules/semgrep.yml"))

    @patch("benchoryx.adapters.shutil.which", return_value=None)
    def test_missing(self, _):
        self.assertEqual(self.run_scan()["status"], "unsupported")

    @patch("benchoryx.adapters.shutil.which", return_value="semgrep")
    @patch("benchoryx.adapters.subprocess.run")
    def test_semgrep(self, run, _):
        payload = {"version": "1.187.0", "results": [{"check_id": "rule", "path": "case.py",
            "start": {"line": 12}, "extra": {"message": "finding",
            "metadata": {"category": "SID.RETRIEVAL_AUTH"}}}], "errors": []}
        run.return_value = subprocess.CompletedProcess([], 0, json.dumps(payload), "")
        result = self.run_scan()
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["findings"][0]["line"], 12)
        self.assertEqual(result["findings"][0]["category"], "SID.RETRIEVAL_AUTH")
        self.assertEqual(result["version"], "1.187.0")
        self.assertIsNone(result["peak_memory_mb"])

    @patch("benchoryx.adapters.shutil.which", return_value="taintloom")
    @patch("benchoryx.adapters.subprocess.run")
    def test_incomplete(self, run, _):
        run.return_value = subprocess.CompletedProcess([], 0,
            '{"schema_version":1,"incomplete":true,"findings":[]}', "")
        self.assertEqual(self.run_scan("taintloom")["status"], "failed")

    @patch("benchoryx.adapters.shutil.which", return_value="taintloom")
    @patch("benchoryx.adapters.subprocess.run")
    def test_timeout(self, run, _):
        run.side_effect = subprocess.TimeoutExpired("scan", 10)
        self.assertEqual(self.run_scan("taintloom")["status"], "timeout")

    @patch("benchoryx.adapters.shutil.which", return_value="taintloom")
    def test_unsupported_language(self, _):
        self.assertEqual(self.run_scan("taintloom", ".ts")["status"], "unsupported")


@unittest.skipIf(psutil is None, "Optional psutil unavailable")
class MeasurementTests(unittest.TestCase):
    def test_process_tree_and_output(self):
        result = {"peak_memory_mb": None}
        child = "import time; data = bytearray(32*1024*1024); time.sleep(0.4)"
        script = (
            "import subprocess,sys; "
            f"p=subprocess.Popen([sys.executable,'-c',{child!r}]); "
            "sys.stdout.buffer.write(b'x'*200000); "
            "sys.stderr.buffer.write(bytes([195,169])); p.wait()"
        )
        proc = _run_command([sys.executable, "-c", script], 10, os.environ, result)
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(len(proc.stdout), 200000)
        self.assertEqual(proc.stderr, "é")
        self.assertGreater(result["peak_memory_mb"], 32)

    def test_measured_timeout(self):
        result = {"peak_memory_mb": None}
        with self.assertRaises(subprocess.TimeoutExpired):
            _run_command([sys.executable, "-c", "import time; time.sleep(10)"],
                         0.3, os.environ, result)
