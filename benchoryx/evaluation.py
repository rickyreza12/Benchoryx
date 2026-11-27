"""Fixture-level, category-and-location-aware matching and metrics."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from benchoryx.spec import Fixture


@dataclass
class Judgment:
    fixture_id: str
    variant: str
    property_id: str
    status: str
    outcome: str | None
    matching_findings: list[dict[str, Any]]
    unmatched_findings: list[dict[str, Any]]
    reason: str


def _normalize_path(value: str) -> str:
    return value.replace("\\", "/").casefold().lstrip("./")


def _same_fixture(found_path: str, expected_path: str) -> bool:
    actual = _normalize_path(found_path)
    expected = _normalize_path(expected_path)
    return actual == expected or actual.endswith("/" + expected)


def judge_case(case: Fixture, run: dict[str, Any]) -> Judgment:
    status = run["status"]
    if status != "ok":
        return Judgment(case.fixture_id, case.variant, case.property_id, status,
                        None, [], [], f"No classification: analyzer {status}")
    findings = run.get("findings", [])
    relevant = [finding for finding in findings
                if finding.get("category") == case.property_id
                and _same_fixture(str(finding.get("path", "")), case.path)]
    if case.positive:
        matching = [finding for finding in relevant
                    if isinstance(finding.get("line"), int)
                    and case.start_line <= finding["line"] <= case.end_line]
        unmatched = [finding for finding in findings if finding not in matching]
        if matching:
            return Judgment(case.fixture_id, case.variant, case.property_id, status,
                            "TP", matching, unmatched, "Expected category at manually labeled source span")
        reason = ("Category reported outside expected source span" if relevant
                  else "No expected-category finding at expected source span")
        return Judgment(case.fixture_id, case.variant, case.property_id, status,
                        "FN", [], list(findings), reason)
    if relevant:
        return Judgment(case.fixture_id, case.variant, case.property_id, status,
                        "FP", relevant, [f for f in findings if f not in relevant],
                        "Finding on manually verified authorized or safe behavior")
    return Judgment(case.fixture_id, case.variant, case.property_id, status,
                    "TN", [], list(findings), "No expected-category finding on safe fixture")


def summarize(judgments: list[Judgment]) -> dict[str, Any]:
    counts = {name: sum(j.outcome == name for j in judgments)
              for name in ("TP", "FP", "TN", "FN")}
    states = {name: sum(j.status == name for j in judgments)
              for name in ("ok", "unsupported", "failed", "timeout")}

    def divide(a: int, b: int) -> float | None:
        return a / b if b else None

    precision = divide(counts["TP"], counts["TP"] + counts["FP"])
    recall = divide(counts["TP"], counts["TP"] + counts["FN"])
    f1 = (2 * precision * recall / (precision + recall)
          if precision is not None and recall is not None and precision + recall else None)
    return {
        "counts": counts, "statuses": states, "total_fixtures": len(judgments),
        "supported_case_coverage": divide(states["ok"], len(judgments)),
        "precision": precision, "recall": recall, "f1": f1,
        "false_positive_rate": divide(counts["FP"], counts["FP"] + counts["TN"]),
        "unit": "one binary decision per fixture for its specified property",
    }


def serialize_judgment(judgment: Judgment) -> dict[str, Any]:
    return asdict(judgment)

