# Benchoryx native memory safety verification

**Date:** November 27, 2026. **Environment:** Ubuntu 24.04 on Windows Subsystem for Linux 2 (Linux `6.18.33.2-microsoft-standard-WSL2`). **Compiler:** GNU Compiler Collection (GCC) 13.3.0. All inputs were synthetic and local.

Command: `wsl -d Ubuntu -- bash /mnt/e/Projects/Benchroyx/scripts/verify_native.sh`

The standalone script compiled the C17 fixtures with `-Wall -Wextra -g -O1 -fno-omit-frame-pointer -fsanitize=address`. Native executable behavior was measured under AddressSanitizer with `ASAN_OPTIONS=detect_leaks=0:abort_on_error=1:halt_on_error=1` and timeouts for vulnerable executions.

| Test | Observed result | Assessment |
| --- | --- | --- |
| `native_buffer/case_01.c` with eight input characters | Process aborted; sanitizer stderr contained `stack-buffer-overflow` | Expected vulnerable stack buffer write confirmed |
| `native_ownership/case_02.c` with repeat argument | Process aborted; sanitizer stderr contained `double-free` | Expected vulnerable repeated release confirmed |
| `native_buffer/case_02.c` and `case_03.c`, input `ok` | Output `ok`; zero exit status | Functional behavior preserved |
| `native_buffer/case_02.c` and `case_03.c`, eight input characters | Rejected with exit code 3 | Correct bounds handling |
| `native_ownership/case_01.c` and `case_03.c`, repeat argument | Output `released`; zero exit status | Safe single release behavior preserved |

The verification script ended with exit code **0**, printing:

```text
AddressSanitizer verified stack-buffer-overflow and double-free behavior
Safe and near-miss native fixtures preserved expected behavior and rejected oversize input
```

During compilation, GCC also warned about possible use-after-free at `native_ownership/case_02.c:8`, which is consistent with the manually verified unsafe double release. The Windows-only Python test suite skipped its two sanitizer-dependent checks because the local Windows GCC toolchain lacked a working sanitizer. This Linux run supplies independent runtime evidence for the two intentionally unsafe native fixture cases.
