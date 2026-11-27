# Naming conventions

Use `Benchoryx` for the project and `benchoryx` for the Python package, command and machine-readable project prefix. Preserve published fixture and property identifiers so historical benchmark reports remain comparable.

| Item | Convention | Example |
| --- | --- | --- |
| Scenario directory and identifier | Descriptive lower snake_case | `native_ownership` |
| Fixture filename | Neutral `case_NN` with a language extension | `case_02.c` |
| New fixture identifier | Scenario identifier followed by a two-digit sequence | `native_ownership_02` |
| Security property and Semgrep category | Uppercase category, dot, uppercase snake_case property | `NATIVE.SINGLE_FREE` |
| Python modules, functions and variables | snake_case | `judge_case` |
| Rust modules, functions and variables | snake_case | `execute_action` |
| TypeScript functions and variables | camelCase | `executeAction` |
| Types and classes | PascalCase | `CallToolRequest` |
| C functions and variables | snake_case | `copy_text` |
| Constants | UPPER_SNAKE_CASE | `DEFAULT_RULES` |
| Python tests | `test_` plus descriptive snake_case behavior | `test_native_sanitizer` |
| Shell scripts | Descriptive snake_case with `.sh` | `verify_native.sh` |
| Documentation | Descriptive lowercase filenames; use kebab-case for new topic documents | `naming-conventions.md` |
| Reports | Analyzer name and unique run identifier | `semgrep-<run-id>.json` |
| Specification | Benchmark name and schema version | `benchmark-v1.json` |
| Git branch | `fix/`, `feat/`, or `docs/` plus kebab-case topic | `fix/native-sanitizer` |
| Git commit | Imperative description of the change | `Fix native sanitizer verification` |

## Benchmark-specific rules

- Keep `vulnerable`, `fixed`, and `near_miss` labels in the external specification and ground-truth evidence only. Do not use them in fixture filenames, source symbols, comments, or analyzer input paths.
- Case numbers must not encode a consistent vulnerability class. Vary the ordering when adding scenarios.
- Keep existing pilot identifiers such as `rag_01`, `agent_01`, and `native_01` as stable historical identifiers. New cases follow the full scenario prefix.
- Use `SID` for Sensitive Information Disclosure, `EA` for Excessive Agency, and `NATIVE` for native memory safety. Property names describe the invariant being evaluated, rather than an analyzer implementation.
- Match Semgrep rule metadata `category` exactly to the specification property identifier. New identifiers should remain unique and stable.
- Do not rename existing sources merely to apply cosmetic conventions. Any necessary change to a fixture path, source span or content must be accompanied by reviewed ground truth and new measured results; historical reports retain their original provenance.

Use meaningful names in production orchestration code. Research fixtures may deliberately use smaller examples or preserve source idioms required to evaluate an analyzer; document those exceptions externally.
