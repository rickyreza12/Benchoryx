"""Optional static analyzer integrations."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

try:
    import psutil
except ImportError:
    psutil = None


def _run_command(command, timeout, env, result):
    if psutil is None:
        return subprocess.run(command, capture_output=True, text=True,
                              encoding="utf-8", errors="replace",
                              timeout=timeout, env=env)
    deadline = time.monotonic() + timeout
    peak = None
    known = {}
    with tempfile.TemporaryFile() as stdout, tempfile.TemporaryFile() as stderr:
        with subprocess.Popen(command, stdout=stdout, stderr=stderr, env=env) as proc:
            try:
                root = psutil.Process(proc.pid)
                known[root.pid] = root
            except psutil.Error:
                root = None
            try:
                while True:
                    remaining = deadline - time.monotonic()
                    if remaining <= 0:
                        raise subprocess.TimeoutExpired(command, timeout)
                    if root is not None:
                        try:
                            for child in root.children(recursive=True):
                                known[child.pid] = child
                        except psutil.Error:
                            pass
                    total = 0
                    observed = False
                    for pid, process in list(known.items()):
                        try:
                            total += process.memory_info().rss
                            observed = True
                        except psutil.NoSuchProcess:
                            known.pop(pid, None)
                        except psutil.Error:
                            pass
                    if observed:
                        peak = total if peak is None else max(peak, total)
                    if proc.poll() is not None:
                        break
                    time.sleep(min(0.02, max(0, deadline - time.monotonic())))
            except BaseException:
                for process in reversed(list(known.values())):
                    try:
                        process.kill()
                    except psutil.Error:
                        pass
                proc.kill()
                raise
            finally:
                if peak is not None:
                    result["peak_memory_mb"] = peak / (1024 ** 2)
        stdout.seek(0)
        stderr.seek(0)
        return subprocess.CompletedProcess(
            command, proc.returncode, stdout.read().decode("utf-8", errors="replace"),
            stderr.read().decode("utf-8", errors="replace"))


def run_analyzer(analyzer: str, fixture_path: Path, timeout: float, rule_config: Path) -> dict:
    if analyzer.lower() == "codeql":
        from benchoryx.adapters.codeql import run_codeql
        return run_codeql(fixture_path, timeout, rule_config)

    result = dict(status="unsupported", findings=[], version=None,
                  elapsed_ms=None, peak_memory_mb=None, error=None)
    name = analyzer.lower()
    executable = shutil.which(name)
    if name == "semgrep" and not executable:
        executable = shutil.which("semgrep", path=str(Path(sys.executable).parent))
    if not executable:
        result["error"] = f"{name} executable unavailable"
        return result
    if name not in ("semgrep", "taintloom"):
        result["error"] = "Unknown analyzer"
        return result
    path = Path(fixture_path).resolve()
    if name == "taintloom" and path.suffix not in (".py", ".c", ".h"):
        result["error"] = "TaintLoom does not support this language"
        return result
    env = dict(os.environ, SEMGREP_SEND_METRICS="off", SEMGREP_ENABLE_VERSION_CHECK="0")
    started = time.monotonic()
    try:
        if name == "semgrep":
            command = [executable, "scan", "--json", "--metrics=off", "--disable-version-check",
                       "--strict", "--config", str(Path(rule_config).resolve()), str(path)]
        else:
            command = [executable, "scan", str(path), "--format", "json"]
        remaining = timeout - (time.monotonic() - started)
        if remaining <= 0:
            raise subprocess.TimeoutExpired(command, timeout)
        proc = _run_command(command, remaining, env, result)
        if proc.returncode not in ((0,) if name == "semgrep" else (0, 1)):
            raise ValueError(proc.stderr.strip() or f"Analyzer exited {proc.returncode}")
        payload = json.loads(proc.stdout)
        if name == "semgrep":
            if payload.get("errors"):
                raise ValueError(f"Semgrep reported scan errors: {payload['errors']}")
            if "results" not in payload:
                raise ValueError("Missing results")
            result["version"] = payload.get("version") or result["version"]
            findings = []
            for item in payload["results"]:
                extra = item["extra"]
                findings.append(dict(rule_id=item["check_id"],
                    category=extra.get("metadata", {}).get("category", "unknown"),
                    path=item["path"], line=int(item["start"]["line"]), message=extra["message"]))
        else:
            if payload.get("schema_version") != 1 or payload.get("incomplete") is not False:
                raise ValueError("Unsupported or incomplete TaintLoom report")
            findings = [dict(rule_id=item["category"], category=item["category"],
                             path=item["path"], line=int(item["line"]), message=item["message"])
                        for item in payload["findings"]]
        result.update(status="ok", findings=findings)
    except subprocess.TimeoutExpired:
        result.update(status="timeout", error="Analyzer exceeded time limit")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        result.update(status="failed", error=str(exc))
    finally:
        result["elapsed_ms"] = (time.monotonic() - started) * 1000
    return result
