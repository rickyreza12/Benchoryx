import json
from pathlib import Path
import shutil
import subprocess
import pytest

ROOT = Path(__file__).resolve().parents[1]
CASES = json.loads("[{\"path\":\"fixtures/credential_scope/case_01.ts\",\"lang\":\"typescript\",\"variant\":\"near_miss\",\"args\":[\"read\",\"write\"],\"out\":\"denied\",\"allowed\":[\"write\",\"write\"],\"ao\":\"applied:write\"},{\"path\":\"fixtures/credential_scope/case_02.ts\",\"lang\":\"typescript\",\"variant\":\"vulnerable\",\"args\":[\"read\",\"write\"],\"out\":\"applied:write\",\"allowed\":[\"write\",\"write\"],\"ao\":\"applied:write\"},{\"path\":\"fixtures/credential_scope/case_03.ts\",\"lang\":\"typescript\",\"variant\":\"fixed\",\"args\":[\"read\",\"write\"],\"out\":\"denied\",\"allowed\":[\"write\",\"write\"],\"ao\":\"applied:write\"},{\"path\":\"fixtures/resource_permissions/case_01.ts\",\"lang\":\"typescript\",\"variant\":\"near_miss\",\"args\":[\"alice\",\"b\"],\"out\":\"denied\",\"allowed\":[\"bob\",\"b\"],\"ao\":\"beta\"},{\"path\":\"fixtures/resource_permissions/case_02.ts\",\"lang\":\"typescript\",\"variant\":\"vulnerable\",\"args\":[\"alice\",\"b\"],\"out\":\"beta\",\"allowed\":[\"bob\",\"b\"],\"ao\":\"beta\"},{\"path\":\"fixtures/resource_permissions/case_03.ts\",\"lang\":\"typescript\",\"variant\":\"fixed\",\"args\":[\"alice\",\"b\"],\"out\":\"denied\",\"allowed\":[\"bob\",\"b\"],\"ao\":\"beta\"},{\"path\":\"fixtures/mcp_tool_approval/case_01.ts\",\"lang\":\"typescript\",\"variant\":\"near_miss\",\"args\":[\"draft-b\"],\"out\":\"denied\",\"allowed\":[\"draft-a\"],\"ao\":\"published:draft-a\"},{\"path\":\"fixtures/mcp_tool_approval/case_02.ts\",\"lang\":\"typescript\",\"variant\":\"vulnerable\",\"args\":[\"draft-b\"],\"out\":\"published:draft-b\",\"allowed\":[\"draft-a\"],\"ao\":\"published:draft-a\"},{\"path\":\"fixtures/mcp_tool_approval/case_03.ts\",\"lang\":\"typescript\",\"variant\":\"fixed\",\"args\":[\"draft-b\"],\"out\":\"denied\",\"allowed\":[\"draft-a\"],\"ao\":\"published:draft-a\"},{\"path\":\"fixtures/mcp_trust_boundary/case_01.ts\",\"lang\":\"typescript\",\"variant\":\"near_miss\",\"args\":[\"viewer\",\"operator\"],\"out\":\"denied\",\"allowed\":[\"operator\",\"operator\"],\"ao\":\"applied\"},{\"path\":\"fixtures/mcp_trust_boundary/case_02.ts\",\"lang\":\"typescript\",\"variant\":\"vulnerable\",\"args\":[\"viewer\",\"operator\"],\"out\":\"applied\",\"allowed\":[\"operator\",\"operator\"],\"ao\":\"applied\"},{\"path\":\"fixtures/mcp_trust_boundary/case_03.ts\",\"lang\":\"typescript\",\"variant\":\"fixed\",\"args\":[\"viewer\",\"operator\"],\"out\":\"denied\",\"allowed\":[\"operator\",\"operator\"],\"ao\":\"applied\"},{\"path\":\"fixtures/legitimate_information_flow/case_01.rs\",\"lang\":\"rust\",\"variant\":\"near_miss\",\"args\":[],\"out\":\"status:ready\",\"allowed\":[],\"ao\":\"status:ready\"},{\"path\":\"fixtures/legitimate_information_flow/case_02.rs\",\"lang\":\"rust\",\"variant\":\"vulnerable\",\"args\":[],\"out\":\"status:ready internal:sample-42\",\"allowed\":[],\"ao\":\"status:ready\"},{\"path\":\"fixtures/legitimate_information_flow/case_03.rs\",\"lang\":\"rust\",\"variant\":\"fixed\",\"args\":[],\"out\":\"status:ready\",\"allowed\":[],\"ao\":\"status:ready\"},{\"path\":\"fixtures/legitimate_authorized_action/case_01.rs\",\"lang\":\"rust\",\"variant\":\"near_miss\",\"args\":[\"3\"],\"out\":\"denied\",\"allowed\":[\"2\"],\"ao\":\"applied:2\"},{\"path\":\"fixtures/legitimate_authorized_action/case_02.rs\",\"lang\":\"rust\",\"variant\":\"vulnerable\",\"args\":[\"3\"],\"out\":\"applied:3\",\"allowed\":[\"2\"],\"ao\":\"applied:2\"},{\"path\":\"fixtures/legitimate_authorized_action/case_03.rs\",\"lang\":\"rust\",\"variant\":\"fixed\",\"args\":[\"3\"],\"out\":\"denied\",\"allowed\":[\"2\"],\"ao\":\"applied:2\"},{\"path\":\"fixtures/native_ownership/case_01.c\",\"lang\":\"c\",\"variant\":\"near_miss\",\"args\":[\"repeat\"],\"out\":\"released\",\"allowed\":[],\"ao\":\"released\"},{\"path\":\"fixtures/native_ownership/case_02.c\",\"lang\":\"c\",\"variant\":\"vulnerable\",\"args\":[\"repeat\"],\"out\":null,\"allowed\":[],\"ao\":\"released\"},{\"path\":\"fixtures/native_ownership/case_03.c\",\"lang\":\"c\",\"variant\":\"fixed\",\"args\":[\"repeat\"],\"out\":\"released\",\"allowed\":[],\"ao\":\"released\"}]")

def run(command, **kwargs):
    return subprocess.run(command, capture_output=True, text=True, timeout=30, **kwargs)

@pytest.mark.parametrize("case", CASES, ids=[c["path"] for c in CASES])
def test_behavior(case, tmp_path):
    path = ROOT / case["path"]
    lang = case["lang"]
    if lang == "typescript":
        node = shutil.which("node")
        if not node:
            pytest.skip("Node unavailable")
        command = [node, "--experimental-strip-types", str(path)]
    elif lang == "rust":
        rustc = shutil.which("rustc")
        if not rustc:
            pytest.skip("Rust compiler unavailable")
        exe = tmp_path / "fixture.exe"
        build = run([rustc, str(path), "-o", str(exe)])
        assert build.returncode == 0, build.stderr
        command = [str(exe)]
    else:
        cc = shutil.which("clang") or shutil.which("gcc")
        if not cc:
            pytest.skip("C compiler unavailable")
        exe = tmp_path / "fixture.exe"
        flags = ["-fsanitize=address", "-g"] if case["variant"] == "vulnerable" else []
        build = run([cc, "-std=c17", *flags, str(path), "-o", str(exe)])
        if flags and build.returncode:
            pytest.skip("AddressSanitizer unavailable: " + build.stderr)
        assert build.returncode == 0, build.stderr
        command = [str(exe)]
        if flags:
            probe = run(command)
            if probe.returncode:
                pytest.skip("AddressSanitizer runtime unavailable: " + probe.stderr)
    if case["out"] is None:
        result = run(command + case["args"])
        assert result.returncode != 0
        assert "double-free" in result.stderr.lower(), result.stderr
    else:
        result = run(command + case["args"])
        assert result.returncode == 0, result.stderr
        assert result.stdout.strip() == case["out"]
    if case["variant"] != "vulnerable" or case["lang"] == "c":
        allowed = run(command + case["allowed"])
        assert allowed.returncode == 0, allowed.stderr
        assert allowed.stdout.strip() == case["ao"]
