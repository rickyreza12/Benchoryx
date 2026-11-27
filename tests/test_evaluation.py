from dataclasses import replace

from benchoryx.evaluation import judge_case, summarize
from benchoryx.spec import Fixture, load_benchmark
from benchoryx.cli import fingerprint_rules


def sample_fixture(positive=True):
    return Fixture("f", "example", "SID", "SID.RETRIEVAL_AUTH", "python",
                   "vulnerable" if positive else "near_miss", "fixtures/example/case_02.py",
                   positive, 9 if positive else None, 11 if positive else None,
                   "manually verified", "deterministic test")


def observation(findings, status="ok"):
    return {"status": status, "findings": findings}


def finding(category="SID.RETRIEVAL_AUTH", line=10, path="fixtures/example/case_02.py"):
    return {"category": category, "line": line, "path": path, "rule_id": "check", "message": "sample"}


def test_matching_requires_same_category_path_and_source_location():
    case = sample_fixture()
    assert judge_case(case, observation([finding()])).outcome == "TP"
    assert judge_case(case, observation([finding(line=12)])).outcome == "FN"
    assert judge_case(case, observation([finding(category="EA.TOOL_AUTH")])).outcome == "FN"
    assert judge_case(case, observation([finding(path="different/case_02.py")])).outcome == "FN"


def test_true_negative_false_positive_and_unsupported_are_distinct():
    case = sample_fixture(False)
    assert judge_case(case, observation([])).outcome == "TN"
    assert judge_case(case, observation([finding()])).outcome == "FP"
    blocked = judge_case(case, observation([finding()], "unsupported"))
    assert blocked.outcome is None
    assert blocked.status == "unsupported"


def test_metrics_exclude_failed_and_unsupported_runs():
    safe = sample_fixture(False)
    risk = sample_fixture(True)
    results = [
        judge_case(risk, observation([finding()])),
        judge_case(risk, observation([])),
        judge_case(safe, observation([finding()])),
        judge_case(safe, observation([])),
        judge_case(safe, observation([finding()], "unsupported")),
        judge_case(risk, observation([], "failed")),
    ]
    metrics = summarize(results)
    assert metrics["counts"] == {"TP": 1, "FP": 1, "TN": 1, "FN": 1}
    assert metrics["supported_case_coverage"] == 4 / 6
    assert metrics["precision"] == 0.5
    assert metrics["recall"] == 0.5
    assert metrics["f1"] == 0.5
    assert metrics["false_positive_rate"] == 0.5


def test_committed_manifest_is_well_formed():
    from benchoryx.cli import ROOT, DEFAULT_SPEC

    benchmark = load_benchmark(DEFAULT_SPEC, ROOT)
    assert len(benchmark.fixtures) == 48
    assert len(benchmark.raw["scenarios"]) == 16
    assert len(set(case.path for case in benchmark.fixtures)) == 48
    assert sum(case.positive for case in benchmark.fixtures) == 16


def test_rule_directory_fingerprint_is_stable_and_sensitive_to_content(tmp_path):
    folder = tmp_path / "rules"
    folder.mkdir()
    assert fingerprint_rules(folder) is None
    (folder / "a.yml").write_text("rules: []\n", encoding="utf-8")
    first = fingerprint_rules(folder)
    assert len(first) == 64
    (folder / "note.txt").write_text("ignored", encoding="utf-8")
    assert fingerprint_rules(folder) == first
    (folder / "a.yml").write_text("rules:\n  - id: changed\n", encoding="utf-8")
    assert fingerprint_rules(folder) != first

