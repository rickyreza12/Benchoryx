# Benchoryx architecture

Benchoryx separates source fixtures, manual security properties and analyzer subprocesses. The orchestrator uses Python for repeatable data handling, while each analyzer receives only a source file and its local rules. The evaluation engine never executes the untrusted source. Python, TypeScript, Rust and C fixtures are executed independently by deterministic tests for ground-truth verification.

```mermaid
flowchart TD
    A[Versioned fixture specification] --> B[Manifest validation]
    C[Neutral source fixtures] --> B
    B --> D[Analyzer adapter]
    C --> D
    E[Local Semgrep rule pack] --> D
    D --> F[Normalized findings and execution status]
    A --> G[Exact property and line matching]
    F --> G
    G --> H[Confusion matrix and coverage]
    H --> I[SQLite run records]
    F --> I
    I --> J[JSON and Markdown comparison reports]
    C --> K[Behavioral tests]
    K --> L[Manual ground-truth review]
    L --> A
```

The manifest carries scenario identifiers, the property definition, neutral source paths, manual reasoning, and the expected vulnerability span where applicable. The repository builds the full suite deterministically from the independently reviewed `pilot-v1.json`, `extension_a.json` and `extension_b.json` inputs by running `python scripts/assemble_manifest.py`. The assembly command refuses duplicate property identifiers or an incorrect fixture count. Manual labels are never placed in the static analyzer source tree.

The adapter contract is `run_analyzer(name, path, timeout, rule_config)`. The normalized result contains status (`ok`, `unsupported`, `failed`, or `timeout`), the analyzer version when available, elapsed milliseconds, sampled peak memory when available, and a list of standardized findings. The runner computes one outcome per fixture using category plus exact source-line matching. Both findings and decisions remain persisted in SQLite for later review.

The initial pilot has three scenarios and nine fixtures; the full suite has sixteen scenarios and forty-eight fixtures. Semgrep is run with checked-in rules and local metrics disabled. CodeQL and TaintLoom remain optional; a missing or unconfigured analyzer produces `unsupported` observations without contaminating scoring denominators. SekatRAG and Scoperyn may be integrated as optional external test targets through separate adapters, but they are not required dependencies.

`scripts/compare_results.py` uses only measured SQLite records. All available observations include actual input hashes and the executed rule configuration hash. None of the fixture source files contains a network call or uses real accounts, credentials or patient data.
