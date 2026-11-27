# Reproducibility

Use Python 3.12, Node.js 22, a C17-capable compiler and Semgrep 1.187.0. Python executes the orchestration; external analyzers parse fixture source but the runner never executes untrusted fixture code. All manual labels live in `specification/benchmark-v1.json`, separate from the scanned source tree.

```shell
python -m pip install -e ".[test]"
python -m benchoryx validate
python -m pytest -q
python -m pip install semgrep==1.187.0
python -m benchoryx run --analyzers semgrep --timeout 60
```

On Linux, the native memory fixture can be tested with the compiler AddressSanitizer instrumentation (`-fsanitize=address`). The tests skip that specific assertion if compilation or runtime instrumentation is unavailable and report the skip. Sanitizer checks do not run as part of static analyzer scans. Windows support depends on the installed compiler runtime; GCC availability alone does not guarantee AddressSanitizer support.

The standalone `bash scripts/verify_native.sh` script compiles all six native fixtures under AddressSanitizer on Linux. It checks that safe and near-miss variants preserve expected output and reject oversized input, and that vulnerable variants trigger actual stack-buffer-overflow and double-free diagnostics. The script uses synthetic command-line input, temporary output files and a five-second timeout for unsafe executions. It was run successfully on Ubuntu 24.04 under Windows Subsystem for Linux 2 on November 27, 2026 with GNU Compiler Collection (GCC) 13.3.0. See `reports/native-sanitizer-linux.md` for recorded observations.

The run creates SQLite observations and JSON/Markdown reports. They capture the actual run's wall-time observations, execution status, analyzer version (when detected), operating-system details, fixture SHA-256 (Secure Hash Algorithm 256) content hashes and rule hash. Reports containing `unsupported` or `timeout` are still useful evidence of incomplete coverage. Never enter those cases into the confusion matrix.

For sandboxed execution, use an isolated unprivileged operating-system container or virtual machine with no network connectivity, a read-only fixture mount, an ephemeral writable temporary directory, a process count limit, memory limit and wall-clock timeout. A container engine is optional for normal static scans, but strongly preferred for arbitrary or intentionally unsafe compiled code. This repository never executes dynamic native input during the standard benchmark run.

For the optional offline test environment, first build `docker build -f Dockerfile.verify -t benchoryx-verify:1 .` while dependencies can be downloaded. Then run `python scripts/docker_verify.py` to execute tests in a read-only container with no network, a bounded process count, a 2-gigabyte memory limit, a two-processor limit and ephemeral temporary storage. `python scripts/docker_verify.py --print-command` displays the exact command without invoking Docker. The optional verifier requires a running Docker daemon and was not executed on a host without one.

Install `python -m pip install -e ".[measurement]"` to enable optional process-tree memory sampling. The legacy field `peak_memory_mb` reports the maximum observed sum of resident set size (RSS) in mebibytes (MiB, 1,048,576 bytes), sampled approximately every 20 ms. Shared pages can be counted more than once and brief peaks may be missed. Record whether measurement was installed when comparing runs. Without psutil or successful samples, the field is null. If the analyzer is not installed, its scan is `unsupported` and elapsed time is null. Wall time is measured only when an executable is actually invoked.

