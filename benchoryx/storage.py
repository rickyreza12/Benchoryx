"""SQLite persistence for reproducible analyzer observations."""

from __future__ import annotations

import json
from pathlib import Path
import sqlite3
from typing import Any


DDL = """
CREATE TABLE IF NOT EXISTS benchmark_runs (
    run_id TEXT PRIMARY KEY,
    benchmark_id TEXT NOT NULL,
    schema_version TEXT NOT NULL,
    analyzer TEXT NOT NULL,
    analyzer_version TEXT,
    started_at_utc TEXT NOT NULL,
    runtime TEXT NOT NULL,
    manifest_sha256 TEXT NOT NULL,
    rules_sha256 TEXT,
    summary_json TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS fixture_results (
    run_id TEXT NOT NULL REFERENCES benchmark_runs(run_id),
    fixture_id TEXT NOT NULL,
    scenario_id TEXT NOT NULL,
    variant TEXT NOT NULL,
    property_id TEXT NOT NULL,
    fixture_sha256 TEXT NOT NULL,
    status TEXT NOT NULL,
    outcome TEXT,
    elapsed_ms REAL,
    peak_memory_mb REAL,
    error TEXT,
    reason TEXT NOT NULL,
    findings_json TEXT NOT NULL,
    PRIMARY KEY(run_id, fixture_id)
);
CREATE INDEX IF NOT EXISTS fixture_results_outcome_idx ON fixture_results(outcome);
"""


def store_run(database: Path, report: dict[str, Any]) -> None:
    database.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(database) as conn:
        conn.executescript(DDL)
        conn.execute(
            "INSERT INTO benchmark_runs VALUES (?,?,?,?,?,?,?,?,?,?)",
            (report["run_id"], report["benchmark_id"], report["schema_version"],
             report["analyzer"], report.get("analyzer_version"), report["started_at_utc"],
             json.dumps(report["runtime"], sort_keys=True), report["manifest_sha256"],
             report.get("rules_sha256"), json.dumps(report["summary"], sort_keys=True)),
        )
        conn.executemany(
            "INSERT INTO fixture_results VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
            ((report["run_id"], result["fixture_id"], result["scenario_id"],
              result["variant"], result["property_id"], result["fixture_sha256"],
              result["status"], result["outcome"], result.get("elapsed_ms"),
              result.get("peak_memory_mb"), result.get("error"), result["reason"],
              json.dumps(result["findings"], sort_keys=True))
             for result in report["cases"]),
        )

