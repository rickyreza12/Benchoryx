# Analyzer integrations

Call `benchoryx.adapters.run_analyzer(name, fixture_path, timeout, rule_config)`.
The timeout is in seconds. Results contain status, findings, version, elapsed_ms,
peak_memory_mb and error. Findings contain rule_id, category, path, line and message.
Only successful scans should contribute to classification metrics.

Semgrep uses local rules with metrics and version checks disabled. The three initial
rules are narrow syntactic checks for retrieval authorization, tool authorization
and native copy bounds. They do not establish general security guarantees.
Pass rules/semgrep.yml as rule_config.

TaintLoom uses its local scan command with JSON schema version 1. It supports Python
and C only; native category names are retained without inventing more specific
property identifiers. Incomplete reports fail. CodeQL detection is optional; analysis
is unsupported until a language database and query suite workflow is configured.

Wall-clock duration includes scan invocation and result parsing. Semgrep version comes from the scan's structured result.
Install the optional measurement dependency with `python -m pip install -e ".[measurement]"`.
The legacy field `peak_memory_mb` contains the largest observed sum of resident set
size (RSS, physical memory resident in each process) across the analyzer and its
descendants, in mebibytes (MiB, 1,048,576 bytes). Samples are approximately 20 ms
apart; short-lived processes and peaks between samples may be missed, and shared
pages may be counted more than once. Without psutil or any successful sample,
the value is null. TaintLoom version is null because
its current command does not expose a version option. Missing executables are unsupported.
