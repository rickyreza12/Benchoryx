"""Render a benchmark comparison from real persisted SQLite observations."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sqlite3


ROOT = Path(__file__).resolve().parents[1]


def display(value: float | None, digits: int = 3) -> str:
    return "—" if value is None else f"{value:.{digits}f}"


def compare(database: Path, benchmark_id: str) -> str:
    with sqlite3.connect(database) as connection:
        connection.row_factory = sqlite3.Row
        all_runs = connection.execute(
            "SELECT * FROM benchmark_runs WHERE benchmark_id = ? ORDER BY started_at_utc DESC, run_id DESC",
            (benchmark_id,),
        ).fetchall()
        selected = {}
        for run in all_runs:
            selected.setdefault(run["analyzer"], run)
        if not selected:
            raise ValueError(f"No measured observations for benchmark {benchmark_id}")
        lines = [
            f"# Benchoryx analyzer comparison: `{benchmark_id}`",
            "",
            "These values come from recorded analyzer executions. Unsupported, failed and timed-out cases are excluded from classification counts.",
            "",
            "| Analyzer | Observed version | TP | FP | TN | FN | Precision | Recall | F1 | FP rate | Coverage | Scan time (s) | Peak observed memory (MiB) |",
            "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
        all_details = []
        for name, run in sorted(selected.items()):
            summary = json.loads(run["summary_json"])
            counts = summary["counts"]
            cases = connection.execute(
                "SELECT * FROM fixture_results WHERE run_id = ? ORDER BY fixture_id",
                (run["run_id"],),
            ).fetchall()
            times = [case["elapsed_ms"] for case in cases if case["elapsed_ms"] is not None]
            memories = [case["peak_memory_mb"] for case in cases if case["peak_memory_mb"] is not None]
            scan_seconds = sum(times) / 1000 if times else None
            highest_memory = max(memories) if memories else None
            lines.append("| " + " | ".join([
                name, run["analyzer_version"] or "unavailable",
                *(str(counts[key]) for key in ("TP", "FP", "TN", "FN")),
                *(display(summary[key]) for key in
                  ("precision", "recall", "f1", "false_positive_rate", "supported_case_coverage")),
                display(scan_seconds, 2), display(highest_memory, 2),
            ]) + " |")
            all_details.append((name, run, summary, cases))
        lines.extend(["", "## False-positive, false-negative and execution analysis", ""])
        for name, run, summary, cases in all_details:
            states = summary["statuses"]
            lines.extend([
                f"### {name}", "",
                f"Run `{run['run_id']}`; successful scans {states['ok']}; unsupported {states['unsupported']}; failed {states['failed']}; timed out {states['timeout']}.",
                "",
            ])
            issues = [case for case in cases if case["outcome"] in ("FP", "FN") or case["status"] != "ok"]
            if not issues:
                lines.append("No errors, false positives or false negatives were observed for the evaluated cases.")
            else:
                for case in issues:
                    lines.append(f"- `{case['fixture_id']}` / `{case['property_id']}`: {case['outcome'] or case['status']}; {case['reason']}" +
                                 (f"; error: {case['error']}" if case["error"] else ""))
            lines.append("")
        lines.extend([
            "## Measurement caveats", "",
            "Classification is one property-specific binary decision per successfully scanned fixture. Runtime is the sum of measured analyzer invocation times; it is not the pipeline's total wall clock time. The memory column is the highest observed aggregate process-tree Resident Set Size, when sampling was installed; missing memory remains unmeasured. A narrowly authored local rule pack does not establish broad analyzer effectiveness.",
            "",
        ])
        return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--database", type=Path, default=ROOT / "results" / "benchoryx.sqlite")
    parser.add_argument("--benchmark-id", default="benchoryx-suite-2026-11-v1")
    parser.add_argument("--output", type=Path, default=ROOT / "reports" / "comparison.md")
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(compare(args.database, args.benchmark_id), encoding="utf-8")
    print(f"Wrote comparison: {args.output}")


if __name__ == "__main__":
    main()
