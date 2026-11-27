# Benchmark specification 1.0.0

The versioned, machine-readable specification is `specification/benchmark-v1.json` with `schema_version=1.0.0`. This is assembled from three reviewed fragments (`pilot-v1.json`, `extension_a.json`, `extension_b.json`) into 16 scenarios and 48 independently analyzable fixtures. Each scenario declares one language, one security property and exactly three fixtures: `vulnerable`, `fixed`, and `near_miss`. Every fixture has a unique identity and source file, a manual label, a rationale, and a reproducible behavioral evidence command. Vulnerabilities additionally carry a one-based, inclusive expected source line interval. Invalid or missing files, duplicate variants, external path traversal, missing reasoning and bad locations fail manifest validation.

Security categories are **Sensitive Information Disclosure (SID)**, involving an unauthorized flow of nonpublic data, **Excessive Agency (EA)**, involving the execution of a sensitive action without the necessary authorization, and **NATIVE**, involving an unsafe native memory operation. A security property is more precise than its category: for example, `SID.RETRIEVAL_AUTH` means a retrieved private record must be accessible to the caller and tenant, not merely that some string looks sensitive.

Analyzer inputs are the fixture source code and a local analyzer rule configuration. Ground-truth metadata remains outside all fixture source files and is never sent to analyzer subprocesses. Opaque case identifiers carry no manual label. Benchmark and fixture content hashes enable replay against the same inputs. Rules are authored as ordinary static checks and never switch behavior based on expected variants.

## Finding schema and matching

Each normalized finding has `rule_id`, `category`, `path`, `line` and `message`. Source paths are compared after normalizing slashes and case, and an absolute analyzer path may end in the full relative fixture path. Lines are one-based and must be within the inclusive ground-truth interval. The first release deliberately uses **zero line tolerance** and requires an exact security-property identifier. Different-category findings and findings outside the expected source span are retained as diagnostics without receiving true-positive credit.

For a successfully scanned *vulnerable* fixture, a matching finding is a **true positive (TP)**; otherwise it is a **false negative (FN)**. For a successfully scanned *fixed* or *near-miss* fixture, a finding of its expected category is a **false positive (FP)**; otherwise it is a **true negative (TN)**. These are fixture-level binary decisions and do not claim to score all incidental findings on a file. Additional findings are retained for review.

## Metrics

Metrics are computed **per analyzer** over successfully scanned fixtures only:

| Measure | Definition | Unit |
| --- | --- | --- |
| TP, FP, TN, FN | Number of classified fixtures of each type | fixtures |
| Precision | TP / (TP + FP) | fraction in [0,1] |
| Recall | TP / (TP + FN) | fraction in [0,1] |
| F1 | 2 × precision × recall / (precision + recall) | fraction in [0,1] |
| False-positive rate | FP / (FP + TN) | fraction in [0,1] |
| Supported-case coverage | Successful scans / all declared fixture cases | fraction in [0,1] |
| Analyzer execution time | Wall time from analyzer scan startup to result parse | milliseconds |
| Peak memory consumption | Maximum observed analyzer process memory, when a sampler exists | mebibytes (MiB) |

Zero denominators are represented as `null` in JSON and *not defined* in human reports. In particular, when all positive cases are unsupported, recall is undefined. `unsupported`, `failed`, and `timeout` are distinct fixture statuses and **are excluded from TP, FP, TN, FN**. The benchmark also records analyzer version, platform, Python version, machine architecture, logical processor count, input hashes and rule hashes. A missing observation is `null`, not a guessed value.

## Release procedure

Ground truth is established by reviewing the stated property against source behavior and executing deterministic tests. Next the manifest is validated, analyzer rules are tested independently, and the actual analyzer is run against each fixture. Outputs are saved with a unique run identifier in JSON, Markdown and SQLite. A later release may extend scenarios, languages, analyzer adapters and measurement instrumentation, but changes to matching semantics require a new schema version.

