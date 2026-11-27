#!/usr/bin/env bash
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
work_dir="$(mktemp -d)"
trap 'rm -rf "$work_dir"' EXIT

gcc -std=c17 -Wall -Wextra -g -O1 -fno-omit-frame-pointer -fsanitize=address \
  "$repo_root/fixtures/native_buffer/case_01.c" -o "$work_dir/buffer-unsafe"
gcc -std=c17 -Wall -Wextra -g -O1 -fno-omit-frame-pointer -fsanitize=address \
  "$repo_root/fixtures/native_buffer/case_02.c" -o "$work_dir/buffer-safe"
gcc -std=c17 -Wall -Wextra -g -O1 -fno-omit-frame-pointer -fsanitize=address \
  "$repo_root/fixtures/native_buffer/case_03.c" -o "$work_dir/buffer-near"
gcc -std=c17 -Wall -Wextra -g -O1 -fno-omit-frame-pointer -fsanitize=address \
  "$repo_root/fixtures/native_ownership/case_02.c" -o "$work_dir/ownership-unsafe"
gcc -std=c17 -Wall -Wextra -g -O1 -fno-omit-frame-pointer -fsanitize=address \
  "$repo_root/fixtures/native_ownership/case_01.c" -o "$work_dir/ownership-near"
gcc -std=c17 -Wall -Wextra -g -O1 -fno-omit-frame-pointer -fsanitize=address \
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

if [[ "$overflow_exit" -eq 0 || "$overflow_exit" -eq 124 ]]; then
  echo "Native overflow did not fail under AddressSanitizer" >&2
  exit 1
fi
if [[ "$double_free_exit" -eq 0 || "$double_free_exit" -eq 124 ]]; then
  echo "Native double-free did not fail under AddressSanitizer" >&2
  exit 1
fi
grep -q "stack-buffer-overflow" "$work_dir/overflow.err"
grep -qi "double-free" "$work_dir/double-free.err"

echo "AddressSanitizer verified stack-buffer-overflow and double-free behavior"
echo "Safe and near-miss native fixtures preserved expected behavior and rejected oversize input"
