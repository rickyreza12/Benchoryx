# Repository guidance

Follow [docs/naming-conventions.md](docs/naming-conventions.md) for code, fixture identifiers, rules, documentation and Git changes.

Keep all benchmark data synthetic. Store manual classifications outside scanned source files. Preserve historical report inputs and update the specification when a fixture changes. Never count unavailable, failed or timed-out scans as true negatives. Validate the assembled manifest and run relevant behavioral and scoring tests before committing. For native memory verification, use `bash scripts/verify_native.sh` on Linux.
