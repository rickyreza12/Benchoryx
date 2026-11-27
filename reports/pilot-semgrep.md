# Benchoryx security evaluation: semgrep

Run: `e8a1d4a4-9e2f-4578-9c9e-92486c15a4b6`
Benchmark: `benchoryx-initial-2026-11` (`1.0.0`)
Observed analyzer version: `1.187.0`
Recorded (UTC): 2026-11-27T09:33:06.577628+00:00

## Classification and coverage

Each supported fixture yields one binary decision for its declared security property. TP=3, FP=0, TN=6, FN=0.
Precision: 1.000; recall: 1.000; F1: 1.000; false-positive rate: 0.000.
Supported-case coverage: 1.000 (9/9).
Unavailable: 0; failed: 0; timed out: 0.

Unsupported, failed and timed-out analyses are excluded from TP/FP/TN/FN and denominators.
A finding must match the declared property, the fixture path, and the ground-truth source span to count as a true positive.
A matching-property finding in a fixed or near-miss fixture is a false positive. Different-property and misplaced findings remain available for diagnostic review.

## Fixture decisions

| Fixture | Variant | Status | Decision | Time (ms) | Peak memory (MiB) |
| --- | --- | --- | --- | ---: | ---: |
| rag_01 | near_miss | ok | TN | 9094.000 | not defined |
| rag_02 | vulnerable | ok | TP | 7188.000 | not defined |
| rag_03 | fixed | ok | TN | 4969.000 | not defined |
| agent_01 | fixed | ok | TN | 8781.000 | not defined |
| agent_02 | near_miss | ok | TN | 7110.000 | not defined |
| agent_03 | vulnerable | ok | TP | 6765.000 | not defined |
| native_01 | vulnerable | ok | TP | 9188.000 | not defined |
| native_02 | fixed | ok | TN | 6313.000 | not defined |
| native_03 | near_miss | ok | TN | 7344.000 | not defined |

## False positives, false negatives and execution problems

No such cases observed.

## Reproducibility

Manifest SHA-256: `be6f48076baa0284fd723280ec2e80ad6b6db27789403409949d897ca23ba28e`
Rule configuration SHA-256: `d16d487f4258a46c6305c6ea9c3e2dd1fe20a91a5932b8246784c0ef235844ec`
Runtime details: `{"analyzer_timeout_seconds": 90.0, "architecture": "AMD64", "fixture_execution": false, "logical_cpu_count": 16, "platform": "Windows-11-10.0.26200-SP0", "python": "3.12.1"}`

The JSON report records fixture content hashes, normalized findings and actual measurements. Missing memory observations remain null.
