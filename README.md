# Benchoryx

Benchoryx is a reproducible benchmark for **static security analyzers evaluating artificial intelligence (AI) applications**. Its primary categories are **Sensitive Information Disclosure (SID)** and **Excessive Agency (EA)**, with native memory safety evaluated separately. The project uses a versioned manifest, manually reviewed security properties, controlled synthetic fixtures, and explicit analyzer failure states.

The suite contains **16 scenarios and 48 fixtures** across Python, TypeScript, Rust and C17. Each scenario has a vulnerable implementation, a functional security fix, and a legitimate near miss. The original pilot of three scenarios and nine fixtures is preserved separately as `specification/pilot-v1.json`, with its actual measured Semgrep results at `reports/pilot-semgrep.md`.

## Run locally

Python 3.10 or newer is required to orchestrate the benchmark. Node.js 22 or newer is used to execute TypeScript fixtures in behavioral tests, and a C17 compiler is used for native tests. The analyzer itself is optional: if absent, results record `unsupported` rather than a negative security finding.

```shell
python -m pip install -e ".[test]"
python -m benchoryx validate
python -m pytest -q

# Install Semgrep separately for real static-analysis results.
python -m pip install semgrep==1.187.0
python -m pip install -e ".[measurement]"  # optional observed process-memory sampling
python -m benchoryx run --analyzers semgrep
python scripts/compare_results.py

# Optional on Linux: behavioral verification of memory bugs with AddressSanitizer
bash scripts/verify_native.sh
```

The default benchmark file is `specification/benchmark-v1.json`. Regenerate it deterministically with `python scripts/assemble_manifest.py`. Local Semgrep rules live in the `rules/` directory. The run generates a human-readable Markdown report and a machine-readable JavaScript Object Notation (JSON) report under `reports/runs/`, plus a structured SQLite database in `results/`. Runs do **not** execute fixture code. Behavioral tests run fixtures only inside local, synthetic test processes. Use the Docker or Linux sandbox configuration in `docs/reproducibility.md` when exercising intentionally unsafe native cases.

If Semgrep, CodeQL, or TaintLoom is unavailable, the runner records that fact. A successful scan with zero relevant findings is a true negative only for a verified safe fixture; a missing analyzer is never treated as a true negative.

## How results are interpreted

Each fixture is evaluated once for its declared security property. A vulnerable fixture earns a true positive only when the analyzer reports the **matching category at the expected source span**. A missed category or source span is a false negative. A matching-category finding on a fixed or near-miss fixture is a false positive. Fixed and near-miss fixtures without that finding are true negatives. Failed, timed-out, and unsupported runs are excluded from classification metrics and remain visible in coverage. This fixture-level evaluation avoids mixing finding counts with case-level denominators.

Report fields distinguish measured elapsed time in milliseconds from peak memory in mebibytes (MiB), meaning units of 1,048,576 bytes. A `null` memory field means the system did not measure it. It does not mean zero usage.

## Repository map

| Path | Purpose |
| --- | --- |
| `specification/` | Versioned scenarios, ground-truth reasoning, locations and evidence commands, and reviewed assembly fragments |
| `fixtures/` | Isolated synthetic source inputs, without vulnerability-label filenames |
| `benchoryx/spec.py` | Specification validation and input integrity checks |
| `benchoryx/adapters/` | Semgrep, CodeQL and TaintLoom adapters, normalized common findings |
| `benchoryx/evaluation.py` | Category and source-location matching; metrics and coverage |
| `benchoryx/storage.py` | Structured, append-only SQLite experiment records |
| `tests/` | Deterministic behavior and scoring tests |
| `docs/` | Architecture, ground truth, reproducibility and analyzer limitations |

## Optional integrations

CodeQL is an optional source analysis tool; the adapter currently reports unsupported until a compatible database and query workflow is configured. TaintLoom is an optional standalone analyzer. SekatRAG is a retrieval security project and Scoperyn is a tool authorization project; neither is required to run Benchoryx. An integration must execute an actual configured analyzer before its observations can affect benchmark scores.

The project uses only invented documents, users, tenants, resources and local processes. It does not connect to production agents, secrets, external user data, or targets.

See [benchmark specification](docs/specification.md), [threat models](docs/threat_models.md), [ground-truth reasoning](docs/ground_truth.md), [reproducibility](docs/reproducibility.md), and [analyzer integration](docs/analyzers.md).
Follow the [repository naming conventions](docs/naming-conventions.md) when adding source files, fixtures, rules, tests or reports.
The [architecture document](docs/architecture.md) explains the pipeline and its data boundaries. Expanded fixture reasoning is in [extension A](docs/extension_a_ground_truth.md) and [extension B](docs/extension_b_ground_truth.md). Local rule limitations are in [extension A rule notes](docs/extension_a_rules.md) and [extension B rule notes](docs/extension_b_rules.md).

CodeQL can analyze prebuilt local databases using the [optional CodeQL configuration](docs/codeql.md); a missing tool or database is explicitly unsupported. The [SekatRAG and Scoperyn integration probes](docs/integrations.md) check documented anonymous access rejection on loopback-only synthetic requests. Their observations are independent of the analyzer confusion matrix.

