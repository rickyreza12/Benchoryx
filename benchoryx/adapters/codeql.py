"""Optional analysis of a locally prepared synthetic CodeQL database."""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import time
from urllib.parse import unquote, urlsplit
from urllib.request import url2pathname

LANGUAGES = {".py": "python", ".ts": "javascript-typescript", ".js": "javascript-typescript",
             ".c": "cpp", ".h": "cpp", ".cpp": "cpp", ".java": "java-kotlin",
             ".cs": "csharp", ".go": "go", ".rb": "ruby", ".rs": "rust",
             ".swift": "swift"}


def _source_path(artifact, run, root):
    uri = artifact.get("uri")
    if uri is None and "index" in artifact:
        artifact = run["artifacts"][artifact["index"]]["location"]
        uri = artifact["uri"]
    if not isinstance(uri, str):
        raise ValueError("SARIF artifact has no URI")
    parsed = urlsplit(uri)
    if parsed.scheme == "file":
        if parsed.netloc not in ("", "localhost"):
            raise ValueError("Nonlocal file URI")
        return Path(url2pathname(parsed.path)).resolve()
    if parsed.scheme or parsed.netloc:
        raise ValueError("Unsupported SARIF source URI")
    base_id = artifact.get("uriBaseId")
    if base_id and base_id in run.get("originalUriBaseIds", {}):
        base = run["originalUriBaseIds"][base_id]
        base_uri = urlsplit(base["uri"])
        if base_uri.scheme == "file" and base_uri.netloc in ("", "localhost"):
            root = Path(url2pathname(base_uri.path))
        else:
            raise ValueError("Unsupported SARIF base URI")
    return (root / unquote(parsed.path)).resolve()


def _parse_sarif(payload, fixture, root):
    if payload["version"] != "2.1.0" or not isinstance(payload["runs"], list) or not payload["runs"]:
        raise ValueError("Expected nonempty SARIF 2.1.0 runs")
    findings = []
    version = None
    for run in payload["runs"]:
        driver = run["tool"]["driver"]
        version = version or driver.get("semanticVersion") or driver.get("version")
        rules = driver.get("rules", [])
        by_id = {rule["id"]: rule for rule in rules}
        for invocation in run.get("invocations", []):
            if invocation.get("executionSuccessful") is False:
                raise ValueError("SARIF reports failed execution")
        for item in run["results"]:
            rule_id = item.get("ruleId")
            if rule_id is None:
                rule_id = rules[item["ruleIndex"]]["id"]
            rule = by_id.get(rule_id, {})
            properties = rule.get("properties", {})
            category = properties.get("category")
            if not isinstance(category, str) or not category:
                category = "unknown"
            for location in item.get("locations", []):
                physical = location.get("physicalLocation")
                if not physical:
                    continue
                path = _source_path(physical["artifactLocation"], run, root)
                if path != fixture:
                    continue
                line = physical["region"]["startLine"]
                if not isinstance(line, int) or isinstance(line, bool) or line < 1:
                    raise ValueError("Invalid SARIF startLine")
                message = item["message"].get("text") or item["message"].get("markdown")
                if not isinstance(message, str):
                    raise ValueError("Missing SARIF message")
                finding = dict(rule_id=rule_id, category=category, path=str(path),
                               line=line, message=message)
                if finding not in findings:
                    findings.append(finding)
    return findings, version


def run_codeql(fixture_path: Path, timeout: float, rule_config: Path) -> dict:
    result = dict(status="unsupported", findings=[], version=None,
                  elapsed_ms=None, peak_memory_mb=None, error=None)
    executable = shutil.which("codeql")
    if not executable:
        result["error"] = "CodeQL executable unavailable"
        return result
    fixture = Path(fixture_path).resolve()
    language = LANGUAGES.get(fixture.suffix.lower())
    if not language:
        result["error"] = "CodeQL language unsupported"
        return result
    config = Path(rule_config).resolve()
    if not config.is_file() or config.suffix.lower() != ".json":
        result["error"] = "CodeQL requires a JSON database/query configuration"
        return result
    try:
        settings = json.loads(config.read_text(encoding="utf-8"))
        entry = settings.get("languages", {}).get(language)
        if not entry:
            result["error"] = "No configured CodeQL database for fixture language"
            return result
        root = (config.parent / entry["source_root"]).resolve()
        database = (config.parent / entry["database"]).resolve()
        suite = (config.parent / entry["query_suite"]).resolve()
        if not root.is_dir() or not database.is_dir() or not suite.is_file():
            result["error"] = "Configured source root, database or query suite unavailable"
            return result
        if not fixture.is_file() or not fixture.is_relative_to(root):
            result["error"] = "Fixture is outside configured synthetic source root"
            return result
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        result["error"] = f"Invalid CodeQL configuration: {exc}"
        return result
    started = time.monotonic()
    try:
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "analysis.sarif"
            command = [executable, "database", "analyze", str(database), str(suite),
                       "--format=sarifv2.1.0", "--output=" + str(output)]
            proc = subprocess.run(command, capture_output=True, text=True,
                                  encoding="utf-8", errors="replace", timeout=timeout)
            if proc.returncode != 0:
                raise ValueError(proc.stderr.strip() or f"CodeQL exited {proc.returncode}")
            findings, version = _parse_sarif(json.loads(output.read_text(encoding="utf-8")),
                                             fixture, root)
            result.update(status="ok", findings=findings, version=version)
    except subprocess.TimeoutExpired:
        result.update(status="timeout", error="CodeQL exceeded time limit")
    except (OSError, ValueError, KeyError, TypeError, IndexError, AttributeError) as exc:
        result.update(status="failed", error=str(exc))
    finally:
        result["elapsed_ms"] = (time.monotonic() - started) * 1000
    return result
