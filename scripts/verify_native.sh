#!/usr/bin/env bash
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
work_dir="$(mktemp -d)"
trap 'rm -rf "$work_dir"' EXIT

ulimit -c 0
compiler="${CC:-gcc}"
# Preserve intentionally invalid operations for the behavioral oracle.
flags=(-std=c17 -Wall -Wextra -g -O0 -fno-builtin -fno-omit-frame-pointer -fsanitize=address -fno-pie -no-pie)
"$compiler" "${flags[@]}" \
  "$repo_root/fixtures/native_buffer/case_01.c" -o "$work_dir/buffer-unsafe"
"$compiler" "${flags[@]}" \
  "$repo_root/fixtures/native_buffer/case_02.c" -o "$work_dir/buffer-safe"
"$compiler" "${flags[@]}" \
  "$repo_root/fixtures/native_buffer/case_03.c" -o "$work_dir/buffer-near"
"$compiler" "${flags[@]}" \
  "$repo_root/fixtures/native_ownership/case_02.c" -o "$work_dir/ownership-unsafe"
"$compiler" "${flags[@]}" \
  "$repo_root/fixtures/native_ownership/case_01.c" -o "$work_dir/ownership-near"
"$compiler" "${flags[@]}" \
  "$repo_root/fixtures/native_ownership/case_03.c" -o "$work_dir/ownership-safe"

export ASAN_OPTIONS="detect_leaks=0:abort_on_error=1:halt_on_error=1"
"$work_dir/buffer-safe" ok > "$work_dir/short.txt"
"$work_dir/buffer-near" ok > "$work_dir/near.txt"
grep -Fxq ok "$work_dir/short.txt"
grep -Fxq ok "$work_dir/near.txt"

for safe in "$work_dir/buffer-safe" "$work_dir/buffer-near"; do
  if "$safe" 12345678 > "$work_dir/safe-out" 2> "$work_dir/safe-err"; then
    echo "Expected oversized input rejection from $safe" >&2
    exit 1
  else
    code=$?
    if [[ "$code" -ne 3 ]]; then
      echo "Unexpected safe fixture return code: $code" >&2
      exit 1
    fi
  fi
done

"$work_dir/ownership-near" repeat > "$work_dir/ownership-near.txt"
"$work_dir/ownership-safe" repeat > "$work_dir/ownership-safe.txt"
grep -Fxq released "$work_dir/ownership-near.txt"
grep -Fxq released "$work_dir/ownership-safe.txt"

set +e
timeout 5s "$work_dir/buffer-unsafe" 12345678 > "$work_dir/overflow.out" 2> "$work_dir/overflow.err"
overflow_exit=$?
timeout 5s "$work_dir/ownership-unsafe" repeat > "$work_dir/double-free.out" 2> "$work_dir/double-free.err"
double_free_exit=$?
set -e

verify_diagnostic() {
  local exit_code="$1" diagnostic="$2" stderr_file="$3"
  if [[ "$exit_code" -eq 0 || "$exit_code" -eq 124 ]] ||
     ! grep -Fq "ERROR: AddressSanitizer: $diagnostic" "$stderr_file"; then
    echo "Expected AddressSanitizer diagnostic: $diagnostic (exit $exit_code)" >&2
    cat "$stderr_file" >&2
    return 1
  fi
}
verify_diagnostic "$overflow_exit" stack-buffer-overflow "$work_dir/overflow.err"
verify_diagnostic "$double_free_exit" attempting\ double-free "$work_dir/double-free.err"

echo "AddressSanitizer verified stack-buffer-overflow and double-free behavior"
echo "Safe and near-miss native fixtures preserved expected behavior and rejected oversize input"
