import json
import os
from pathlib import Path
import shutil
import subprocess

import pytest


ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "rules" / "extension_b.yml"


def semgrep():
    local = ROOT / ".venv" / ("Scripts/semgrep.exe" if os.name == "nt" else "bin/semgrep")
    executable = str(local) if local.is_file() else shutil.which("semgrep")
    if not executable:
        pytest.skip("Semgrep executable unavailable")
    return executable


def test_extension_b_rule_alignment():
    spec = json.loads((ROOT / "specification/extension_b.json").read_text(encoding="utf-8"))
    expected = {}
    targets = []
    for scenario in spec["scenarios"]:
        for fixture in scenario["fixtures"]:
            path = fixture["path"]
            targets.append(path)
            if fixture["expected"]["vulnerable"]:
                location = fixture["expected"]["location"]
                expected[path] = (scenario["property_id"], location["start_line"], location["end_line"])
    result = subprocess.run(
        [semgrep(), "scan", "--json", "--strict", "--metrics=off",
         "--disable-version-check", "--no-git-ignore", "--config", str(CONFIG), *targets],
        cwd=ROOT, capture_output=True, encoding="utf-8", errors="replace", timeout=120,
    )
    assert result.returncode == 0, result.stderr
    report = json.loads(result.stdout)
    assert not report["errors"]
    scanned = {Path(p).as_posix().replace("\\", "/") for p in report["paths"]["scanned"]}
    assert set(targets) <= scanned, set(targets) - scanned
    findings = {}
    for item in report["results"]:
        path = item["path"].replace("\\", "/")
        category = item["extra"]["metadata"]["category"]
        assert path in expected, item
        assert path not in findings, item
        prop, start, end = expected[path]
        assert category == prop
        assert start <= item["start"]["line"] <= end
        assert item["check_id"].endswith(prop)
        findings[path] = category
    assert set(findings) == set(expected)
