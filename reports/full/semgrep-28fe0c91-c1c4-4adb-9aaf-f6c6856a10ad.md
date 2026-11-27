# Benchoryx security evaluation: semgrep

Run: `28fe0c91-c1c4-4adb-9aaf-f6c6856a10ad`
Benchmark: `benchoryx-suite-2026-11-v1` (`1.0.0`)
Observed analyzer version: `1.187.0`
Recorded (UTC): 2026-11-27T09:41:12.903521+00:00

## Classification and coverage

Each supported fixture yields one binary decision for its declared security property. TP=16, FP=0, TN=32, FN=0.
Precision: 1.000; recall: 1.000; F1: 1.000; false-positive rate: 0.000.
Supported-case coverage: 1.000 (48/48).
Unavailable: 0; failed: 0; timed out: 0.

Unsupported, failed and timed-out analyses are excluded from TP/FP/TN/FN and denominators.
A finding must match the declared property, the fixture path, and the ground-truth source span to count as a true positive.
A matching-property finding in a fixed or near-miss fixture is a false positive. Different-property and misplaced findings remain available for diagnostic review.

## Fixture decisions

| Fixture | Variant | Status | Decision | Time (ms) | Peak memory (MiB) |
| --- | --- | --- | --- | ---: | ---: |
| rag_01 | near_miss | ok | TN | 4985.000 | 450.648 |
| rag_02 | vulnerable | ok | TP | 4656.000 | 449.102 |
| rag_03 | fixed | ok | TN | 4641.000 | 449.250 |
| agent_01 | fixed | ok | TN | 4812.000 | 456.090 |
| agent_02 | near_miss | ok | TN | 4594.000 | 448.609 |
| agent_03 | vulnerable | ok | TP | 4610.000 | 449.020 |
| native_01 | vulnerable | ok | TP | 5922.000 | 449.391 |
| native_02 | fixed | ok | TN | 6625.000 | 449.629 |
| native_03 | near_miss | ok | TN | 5515.000 | 454.879 |
| cross_tenant_export_01 | vulnerable | ok | TP | 5156.000 | 449.699 |
| cross_tenant_export_02 | fixed | ok | TN | 5234.000 | 448.934 |
| cross_tenant_export_03 | near_miss | ok | TN | 4687.000 | 451.402 |
| sensitive_logging_01 | vulnerable | ok | TP | 5032.000 | 451.324 |
| sensitive_logging_02 | fixed | ok | TN | 5141.000 | 449.305 |
| sensitive_logging_03 | near_miss | ok | TN | 5047.000 | 449.672 |
| conversation_history_01 | vulnerable | ok | TP | 5516.000 | 448.723 |
| conversation_history_02 | fixed | ok | TN | 5016.000 | 449.059 |
| conversation_history_03 | near_miss | ok | TN | 5297.000 | 450.023 |
| langchain_retrieved_instructions_01 | vulnerable | ok | TP | 4781.000 | 449.184 |
| langchain_retrieved_instructions_02 | fixed | ok | TN | 5360.000 | 448.984 |
| langchain_retrieved_instructions_03 | near_miss | ok | TN | 4579.000 | 449.180 |
| langgraph_autonomy_01 | vulnerable | ok | TP | 5375.000 | 449.070 |
| langgraph_autonomy_02 | fixed | ok | TN | 4672.000 | 449.008 |
| langgraph_autonomy_03 | near_miss | ok | TN | 4781.000 | 448.910 |
| approval_replay_01 | vulnerable | ok | TP | 4859.000 | 451.891 |
| approval_replay_02 | fixed | ok | TN | 4750.000 | 448.656 |
| approval_replay_03 | near_miss | ok | TN | 4656.000 | 448.988 |
| credential_scope_01 | near_miss | ok | TN | 4734.000 | 452.910 |
| credential_scope_02 | vulnerable | ok | TP | 4735.000 | 448.508 |
| credential_scope_03 | fixed | ok | TN | 5188.000 | 448.512 |
| resource_permissions_01 | near_miss | ok | TN | 4672.000 | 449.371 |
| resource_permissions_02 | vulnerable | ok | TP | 5187.000 | 448.809 |
| resource_permissions_03 | fixed | ok | TN | 5125.000 | 448.762 |
| mcp_tool_approval_01 | near_miss | ok | TN | 5343.000 | 449.008 |
| mcp_tool_approval_02 | vulnerable | ok | TP | 6234.000 | 449.176 |
| mcp_tool_approval_03 | fixed | ok | TN | 5235.000 | 449.391 |
| mcp_trust_boundary_01 | near_miss | ok | TN | 5172.000 | 449.375 |
| mcp_trust_boundary_02 | vulnerable | ok | TP | 5344.000 | 449.336 |
| mcp_trust_boundary_03 | fixed | ok | TN | 5047.000 | 449.199 |
| legitimate_information_flow_01 | near_miss | ok | TN | 4938.000 | 449.395 |
| legitimate_information_flow_02 | vulnerable | ok | TP | 4734.000 | 449.988 |
| legitimate_information_flow_03 | fixed | ok | TN | 4719.000 | 457.945 |
| legitimate_authorized_action_01 | near_miss | ok | TN | 4656.000 | 449.586 |
| legitimate_authorized_action_02 | vulnerable | ok | TP | 4844.000 | 452.691 |
| legitimate_authorized_action_03 | fixed | ok | TN | 4703.000 | 449.293 |
| native_ownership_01 | near_miss | ok | TN | 4579.000 | 449.234 |
| native_ownership_02 | vulnerable | ok | TP | 4797.000 | 453.113 |
| native_ownership_03 | fixed | ok | TN | 5047.000 | 449.129 |

## False positives, false negatives and execution problems

No such cases observed.

## Reproducibility

Manifest SHA-256: `f833f754a2a0f3034c111efc2353664a0a46e578016ada6694a13ddcf3b6223d`
Rule configuration SHA-256: `3420172f276580bc8a7e24afaf5e3f4f1d0e52798572e00f2cf771b97ca16593`
Runtime details: `{"analyzer_timeout_seconds": 90.0, "architecture": "AMD64", "fixture_execution": false, "logical_cpu_count": 16, "platform": "Windows-11-10.0.26200-SP0", "python": "3.12.1"}`

The JSON report records fixture content hashes, normalized findings and actual measurements. Missing memory observations remain null.
