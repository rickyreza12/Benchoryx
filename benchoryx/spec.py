"""Versioned benchmark specification validation and loading."""

from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
from typing import Any


VALID_VARIANTS = {"vulnerable", "fixed", "near_miss"}
VALID_LANGUAGES = {"python", "typescript", "rust", "c"}


@dataclass(frozen=True)
class Fixture:
    fixture_id: str
    scenario_id: str
    category: str
    property_id: str
    language: str
    variant: str
    path: str
    positive: bool
    start_line: int | None
    end_line: int | None
    reasoning: str
    evidence_test: str


@dataclass(frozen=True)
class Benchmark:
    schema_version: str
    benchmark_id: str
    root: Path
    source: Path
    fixtures: tuple[Fixture, ...]
    raw: dict[str, Any]


def _safe_source_path(root: Path, relative: str) -> Path:
    path = Path(relative)
    if path.is_absolute() or ".." in path.parts:
        raise ValueError(f"Fixture path must be relative within the repository: {relative}")
    resolved = (root / path).resolve()
    if not resolved.is_relative_to(root.resolve()):
        raise ValueError(f"Fixture path escapes repository: {relative}")
    if not resolved.is_file():
        raise ValueError(f"Missing fixture: {relative}")
    return resolved


def load_benchmark(manifest: Path, root: Path) -> Benchmark:
    source = manifest.resolve()
    document = json.loads(source.read_text(encoding="utf-8"))
    if document.get("schema_version") != "1.0.0":
        raise ValueError("Unsupported benchmark schema_version (expected 1.0.0)")
    properties = document.get("security_properties", [])
    property_ids = {prop["id"]: prop for prop in properties}
    if len(property_ids) != len(properties):
        raise ValueError("Duplicate security property identifiers")

    fixtures: list[Fixture] = []
    all_ids: set[str] = set()
    scenarios = document.get("scenarios", [])
    if not scenarios:
        raise ValueError("Manifest must contain scenarios")
    for scenario in scenarios:
        scenario_id = scenario["id"]
        property_id = scenario["property_id"]
        if property_id not in property_ids:
            raise ValueError(f"Unknown security property {property_id}")
        language = scenario["language"]
        if language not in VALID_LANGUAGES:
            raise ValueError(f"Unsupported fixture language: {language}")
        category = property_ids[property_id]["category"]
        case_variants: set[str] = set()
        for case in scenario["fixtures"]:
            fixture_id = case["id"]
            variant = case["variant"]
            if fixture_id in all_ids:
                raise ValueError(f"Duplicate fixture identifier: {fixture_id}")
            if variant not in VALID_VARIANTS or variant in case_variants:
                raise ValueError(f"Invalid or duplicate variant for {scenario_id}: {variant}")
            expected = case["expected"]
            positive = expected["vulnerable"]
            if not isinstance(positive, bool) or positive != (variant == "vulnerable"):
                raise ValueError(f"Invalid ground truth polarity: {fixture_id}")
            location = expected.get("location")
            if positive:
                if not isinstance(location, dict):
                    raise ValueError(f"Vulnerable fixture requires source span: {fixture_id}")
                start = location.get("start_line")
                end = location.get("end_line")
                if not isinstance(start, int) or not isinstance(end, int) or not 1 <= start <= end:
                    raise ValueError(f"Invalid source span: {fixture_id}")
            else:
                if location is not None:
                    raise ValueError(f"Non-vulnerable fixture must not specify expected span: {fixture_id}")
                start = end = None
            path = case["path"]
            source_path = _safe_source_path(root, path)
            if positive and end > len(source_path.read_text(encoding="utf-8").splitlines()):
                raise ValueError(f"Expected span exceeds source: {fixture_id}")
            reasoning = case.get("reasoning", "").strip()
            evidence = case.get("evidence_test", "").strip()
            if not reasoning or not evidence:
                raise ValueError(f"Ground truth reasoning and behavioral evidence required: {fixture_id}")
            fixtures.append(Fixture(fixture_id, scenario_id, category, property_id,
                                    language, variant, path, positive, start, end,
                                    reasoning, evidence))
            all_ids.add(fixture_id)
            case_variants.add(variant)
        if case_variants != VALID_VARIANTS:
            raise ValueError(f"Scenario {scenario_id} requires exactly three variants")
    if len({item.path.casefold() for item in fixtures}) != len(fixtures):
        raise ValueError("Each fixture must be an independently analyzable file")
    return Benchmark(document["schema_version"], document["benchmark_id"],
                     root.resolve(), source, tuple(fixtures), document)


def fingerprint_file(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()

