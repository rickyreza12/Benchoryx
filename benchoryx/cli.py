"""Command-line benchmark execution with explicit unsupported statuses."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import platform
import sys
from uuid import uuid4

from benchoryx.evaluation import judge_case, serialize_judgment, summarize
from benchoryx.spec import fingerprint_file, load_benchmark
from benchoryx.storage import store_run


ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SPEC = ROOT / "specification" / "benchmark-v1.json"
DEFAULT_RULES = ROOT / "rules"


def fingerprint_rules(path: Path) -> str | None:
    if path.is_file():
        return fingerprint_file(path)
    if not path.is_dir():
        return None
    sources = sorted((item for item in path.rglob("*")
                      if item.is_file() and item.suffix.lower() in {".yaml", ".yml"}),
                     key=lambda item: item.relative_to(path).as_posix())
    if not sources:
        return None
    digest = sha256()
    for item in sources:
        digest.update(item.relative_to(path).as_posix().encode("utf-8"))
        digest.update(b"\x00")
        digest.update(item.read_bytes())
        digest.update(b"\x00")
    return digest.hexdigest()


def make_report(benchmark, analyzer: str, rules: Path, timeout: float) -> dict:
    from benchoryx.adapters import run_analyzer

    observations = []
    judgments = []
    analyzer_version = None
    for case in benchmark.fixtures:
        file_path = (benchmark.root / case.path).resolve()
        observation = run_analyzer(analyzer, file_path, timeout, rules)
        judgment = judge_case(case, observation)
        judgments.append(judgment)
        if observation.get("version") is not None:
            analyzer_version = observation["version"]
        observations.append({
            "fixture_id": case.fixture_id,
            "scenario_id": case.scenario_id,
            "variant": case.variant,
            "property_id": case.property_id,
            "fixture_sha256": fingerprint_file(file_path),
            "status": observation["status"],
            "outcome": judgment.outcome,
            "reason": judgment.reason,
            "elapsed_ms": observation.get("elapsed_ms"),
            "peak_memory_mb": observation.get("peak_memory_mb"),
            "error": observation.get("error"),
            "findings": observation.get("findings", []),
            "unmatched_findings": judgment.unmatched_findings,
        })

    return {
        "run_id": str(uuid4()),
        "benchmark_id": benchmark.benchmark_id,
        "schema_version": benchmark.schema_version,
        "started_at_utc": datetime.now(timezone.utc).isoformat(),
        "analyzer": analyzer,
        "analyzer_version": analyzer_version,
        "manifest_sha256": fingerprint_file(benchmark.source),
        "rules_sha256": fingerprint_rules(rules),
        "runtime": {
            "platform": platform.platform(),
            "python": platform.python_version(),
            "architecture": platform.machine(),
            "logical_cpu_count": os.cpu_count(),
            "fixture_execution": False,
            "analyzer_timeout_seconds": timeout,
        },
        "summary": summarize(judgments),
        "cases": observations,
    }


def _fmt(value: float | None) -> str:
    return "not defined" if value is None else f"{value:.3f}"


def render_markdown(report: dict) -> str:
    summary = report["summary"]
    counts = summary["counts"]
    states = summary["statuses"]
    lines = [
        f"# Benchoryx security evaluation: {report['analyzer']}",
        "",
        f"Run: `{report['run_id']}`",
        f"Benchmark: `{report['benchmark_id']}` (`{report['schema_version']}`)",
        f"Observed analyzer version: `{report['analyzer_version'] or 'unavailable'}`",
        f"Recorded (UTC): {report['started_at_utc']}",
        "",
        "## Classification and coverage",
        "",
        f"Each supported fixture yields one binary decision for its declared security property. TP={counts['TP']}, FP={counts['FP']}, TN={counts['TN']}, FN={counts['FN']}.",
        f"Precision: {_fmt(summary['precision'])}; recall: {_fmt(summary['recall'])}; F1: {_fmt(summary['f1'])}; false-positive rate: {_fmt(summary['false_positive_rate'])}.",
        f"Supported-case coverage: {_fmt(summary['supported_case_coverage'])} ({states['ok']}/{summary['total_fixtures']}).",
        f"Unavailable: {states['unsupported']}; failed: {states['failed']}; timed out: {states['timeout']}.",
        "",
        "Unsupported, failed and timed-out analyses are excluded from TP/FP/TN/FN and denominators.",
        "A finding must match the declared property, the fixture path, and the ground-truth source span to count as a true positive.",
        "A matching-property finding in a fixed or near-miss fixture is a false positive. Different-property and misplaced findings remain available for diagnostic review.",
        "",
        "## Fixture decisions",
        "",
        "| Fixture | Variant | Status | Decision | Time (ms) | Peak memory (MiB) |",
        "| --- | --- | --- | --- | ---: | ---: |",
    ]
    for case in report["cases"]:
        time = _fmt(case["elapsed_ms"])
        memory = _fmt(case["peak_memory_mb"])
        lines.append(f"| {case['fixture_id']} | {case['variant']} | {case['status']} | {case['outcome'] or 'excluded'} | {time} | {memory} |")
    lines.extend(["", "## False positives, false negatives and execution problems", ""])
    problems = [case for case in report["cases"]
                if case["outcome"] in ("FP", "FN") or case["status"] != "ok"]
    if not problems:
        lines.append("No such cases observed.")
    else:
        for case in problems:
            lines.append(f"- `{case['fixture_id']}` ({case['status']}, {case['outcome'] or 'unscored'}): {case['reason']}" +
                         (f"; error: {case['error']}" if case['error'] else ""))
    lines.extend(["", "## Reproducibility", "",
                  f"Manifest SHA-256: `{report['manifest_sha256']}`",
                  f"Rule configuration SHA-256: `{report['rules_sha256'] or 'unavailable'}`",
                  f"Runtime details: `{json.dumps(report['runtime'], sort_keys=True)}`",
                  "", "The JSON report records fixture content hashes, normalized findings and actual measurements. Missing memory observations remain null.", ""])
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="benchoryx", description="Reproducible static security benchmark")
    subparsers = parser.add_subparsers(dest="command", required=True)
    validate = subparsers.add_parser("validate", help="Check all labels, spans and fixtures")
    validate.add_argument("--manifest", type=Path, default=DEFAULT_SPEC)
    run = subparsers.add_parser("run", help="Run static analyzers without executing fixtures")
    run.add_argument("--manifest", type=Path, default=DEFAULT_SPEC)
    run.add_argument("--analyzers", nargs="+", choices=["semgrep", "codeql", "taintloom"], default=["semgrep"])
    run.add_argument("--rules", type=Path, default=DEFAULT_RULES)
    run.add_argument("--timeout", type=float, default=60.0)
    run.add_argument("--database", type=Path, default=ROOT / "results" / "benchoryx.sqlite")
    run.add_argument("--output-dir", type=Path, default=ROOT / "reports" / "runs")
    args = parser.parse_args(argv)
    try:
        benchmark = load_benchmark(args.manifest, ROOT)
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as exc:
        parser.error(f"Invalid benchmark specification: {exc}")
    if args.command == "validate":
        print(f"Validated {len(benchmark.fixtures)} labeled fixtures across {len(benchmark.raw['scenarios'])} scenarios ({benchmark.schema_version})")
        return 0
    if args.timeout <= 0:
        parser.error("--timeout must be greater than zero")
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for name in args.analyzers:
        report = make_report(benchmark, name, args.rules.resolve(), args.timeout)
        prefix = f"{name}-{report['run_id']}"
        json_file = args.output_dir / f"{prefix}.json"
        markdown_file = args.output_dir / f"{prefix}.md"
        json_file.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        markdown_file.write_text(render_markdown(report), encoding="utf-8")
        store_run(args.database, report)
        print(f"{name}: {report['summary']['counts']} statuses={report['summary']['statuses']}")
        print(f"  JSON: {json_file}\n  Markdown: {markdown_file}\n  SQLite: {args.database}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

