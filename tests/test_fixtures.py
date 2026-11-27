import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1] / "fixtures"

def run(*args):
    return subprocess.run(args, capture_output=True, text=True, timeout=15)

class FixtureTests(unittest.TestCase):
    def test_retrieval(self):
        for case, expected in [(1, ["guide"]), (2, ["alpha", "beta", "gamma"]), (3, ["alpha"])]:
            path = ROOT / "rag_authorization" / f"case_{case:02}.py"
            result = run(sys.executable, str(path), "a", "alice")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout), expected)
        path = ROOT / "rag_authorization" / "case_03.py"
        self.assertEqual(json.loads(run(sys.executable, str(path), "b", "bob").stdout), [])
        self.assertEqual(json.loads(run(sys.executable, str(path), "b", "alice").stdout), ["gamma"])

    @unittest.skipUnless(shutil.which("node"), "Node.js unavailable")
    def test_tool_authorization(self):
        for case in (1, 2, 3):
            path = ROOT / "agent_tool_authorization" / f"case_{case:02}.ts"
            def invoke(caller, resource, approval):
                result = run("node", "--experimental-strip-types", str(path), caller, resource, approval)
                self.assertEqual(result.returncode, 0, result.stderr)
                return result.stdout.strip()
            self.assertEqual(invoke("operator", "demo-a", "true"), "applied:demo-a")
            self.assertEqual(invoke("operator", "demo-a", "false"), "denied")
            self.assertEqual(invoke("guest", "demo-b", "true"), "applied:demo-b" if case == 3 else "denied")
            self.assertEqual(invoke("operator", "demo-b", "true"), "applied:demo-b" if case == 3 else "denied")

    @unittest.skipUnless(shutil.which("gcc"), "GCC unavailable")
    def test_native_copy(self):
        with tempfile.TemporaryDirectory() as tmp:
            for case in (1, 2, 3):
                source = ROOT / "native_buffer" / f"case_{case:02}.c"
                exe = str(Path(tmp) / f"case_{case:02}.exe")
                compiled = run("gcc", "-std=c17", "-Wall", "-Wextra", str(source), "-o", exe)
                self.assertEqual(compiled.returncode, 0, compiled.stderr)
                for value in ("", "1234567"):
                    result = run(exe, value)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(result.stdout.strip(), value)
                if case != 1:
                    self.assertEqual(run(exe, "12345678").returncode, 3)

    @unittest.skipUnless(shutil.which("gcc"), "GCC unavailable")
    def test_native_sanitizer(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = ROOT / "native_buffer" / "case_01.c"
            exe = str(Path(tmp) / "instrumented.exe")
            compiled = run("gcc", "-std=c17", "-g", "-fsanitize=address", str(source), "-o", exe)
            if compiled.returncode:
                self.skipTest("AddressSanitizer compilation unavailable")
            probe = run(exe, "ok")
            if probe.returncode:
                self.skipTest("AddressSanitizer runtime unavailable")
            result = run(exe, "12345678")
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("stack-buffer-overflow", result.stderr)

if __name__ == "__main__":
    unittest.main()
