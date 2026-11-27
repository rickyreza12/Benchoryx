"""Assemble the 16-scenario specification from immutable reviewed fragments."""

from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SPEC_DIR = ROOT / "specification"
PARTS = ("pilot-v1.json", "extension_a.json", "extension_b.json")


def assemble() -> dict:
    sources = [json.loads((SPEC_DIR / part).read_text(encoding="utf-8")) for part in PARTS]
    versions = {source.get("schema_version", "1.0.0") for source in sources}
    if versions != {"1.0.0"}:
        raise ValueError(f"Incompatible specification versions: {versions}")
    properties = [prop for source in sources for prop in source["security_properties"]]
    scenarios = [scenario for source in sources for scenario in source["scenarios"]]
    for name, items in (("property", properties), ("scenario", scenarios)):
        keys = [item["id"] for item in items]
        if len(keys) != len(set(keys)):
            raise ValueError(f"Duplicate {name} in specification fragments")
    if len(scenarios) != 16 or sum(len(s["fixtures"]) for s in scenarios) != 48:
        raise ValueError("Expected exactly 16 scenarios and 48 fixtures")
    return {
        "schema_version": "1.0.0",
        "benchmark_id": "benchoryx-suite-2026-11-v1",
        "security_properties": properties,
        "scenarios": scenarios,
    }


if __name__ == "__main__":
    destination = SPEC_DIR / "benchmark-v1.json"
    destination.write_text(json.dumps(assemble(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Assembled specification: {destination} (16 scenarios, 48 fixtures)")
