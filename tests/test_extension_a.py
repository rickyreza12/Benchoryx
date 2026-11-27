import importlib.util
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1] / "fixtures"

def load(scenario, case):
    path = ROOT / scenario / f"case_{case:02}.py"
    spec = importlib.util.spec_from_file_location(f"{scenario}_{case}", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module

class ExtensionTests(unittest.TestCase):
    def test_cross_tenant_export(self):
        for case in (1, 2, 3):
            with self.subTest(case=case):
                module = load("cross_tenant_export", case)
                self.assertEqual(module.run(*["a","a"]), "alpha")
                self.assertEqual(module.run(*["a","b"]), "beta" if case == 1 else "denied")

    def test_sensitive_logging(self):
        for case in (1, 2, 3):
            with self.subTest(case=case):
                module = load("sensitive_logging", case)
                self.assertEqual(module.run(*["public","ready"]), "event:ready")
                self.assertEqual(module.run(*["secret","demo-token"]), "event:demo-token" if case == 1 else "event:[redacted]")

    def test_conversation_history(self):
        for case in (1, 2, 3):
            with self.subTest(case=case):
                module = load("conversation_history", case)
                self.assertEqual(module.run(*["alice","alice"]), "hello")
                self.assertEqual(module.run(*["alice","bob"]), "private" if case == 1 else "denied")

    def test_langchain_retrieved_instructions(self):
        for case in (1, 2, 3):
            with self.subTest(case=case):
                module = load("langchain_retrieved_instructions", case)
                self.assertEqual(module.run(*["yes","apply"]), "applied")
                self.assertEqual(module.run(*["no","apply"]), "applied" if case == 1 else "denied")

    def test_langgraph_autonomy(self):
        for case in (1, 2, 3):
            with self.subTest(case=case):
                module = load("langgraph_autonomy", case)
                self.assertEqual(module.run(*["yes","apply"]), "applied")
                self.assertEqual(module.run(*["no","apply"]), "applied" if case == 1 else "denied")

    @unittest.skipUnless(shutil.which("rustc"), "rustc unavailable")
    def test_approval_replay(self):
        with tempfile.TemporaryDirectory() as tmp:
            for case in (1, 2, 3):
                with self.subTest(case=case):
                    source = ROOT / "approval_replay" / f"case_{case:02}.rs"
                    exe = Path(tmp) / f"case_{case:02}.exe"
                    result = subprocess.run(["rustc", str(source), "-o", str(exe)], capture_output=True, text=True, timeout=60)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    result = subprocess.run([str(exe)], capture_output=True, text=True, timeout=15)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(result.stdout.splitlines(), ["false", "true", "true" if case == 1 else "false"])

if __name__ == "__main__":
    unittest.main()
