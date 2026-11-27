import json
import sqlite3

from benchoryx.storage import store_run


def test_run_and_case_are_persisted_with_nullable_measurements(tmp_path):
    report = {
        "run_id": "example-001",
        "benchmark_id": "trial",
        "schema_version": "1.0.0",
        "analyzer": "semgrep",
        "analyzer_version": None,
        "started_at_utc": "2026-01-01T00:00:00+00:00",
        "runtime": {"python": "3.12"},
        "manifest_sha256": "a" * 64,
        "rules_sha256": "b" * 64,
        "summary": {"counts": {"TP": 0, "FP": 0, "TN": 0, "FN": 0}},
        "cases": [{
            "fixture_id": "one", "scenario_id": "sample", "variant": "near_miss",
            "property_id": "SID.RETRIEVAL_AUTH", "fixture_sha256": "c" * 64,
            "status": "unsupported", "outcome": None, "elapsed_ms": None,
            "peak_memory_mb": None, "error": "not installed", "reason": "unsupported",
            "findings": [],
        }],
    }
    database = tmp_path / "results.sqlite"
    store_run(database, report)
    with sqlite3.connect(database) as conn:
        assert conn.execute("SELECT COUNT(*) FROM benchmark_runs").fetchone() == (1,)
        assert conn.execute("SELECT status, outcome, peak_memory_mb FROM fixture_results").fetchone() == (
            "unsupported", None, None)
        assert json.loads(conn.execute("SELECT findings_json FROM fixture_results").fetchone()[0]) == []

