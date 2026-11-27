from pathlib import Path

from scripts.docker_verify import command_for


def test_optional_docker_verifier_has_no_network_and_bounded_resources(tmp_path):
    command = command_for(tmp_path)
    assert command[:3] == ["docker", "run", "--rm"]
    assert command[command.index("--network") + 1] == "none"
    assert "--read-only" in command
    assert command[command.index("--pids-limit") + 1] == "128"
    assert command[command.index("--memory") + 1] == "2g"
    assert command[command.index("--cpus") + 1] == "2"
    assert "no-new-privileges" in command
    assert "target=/work,readonly" in command[command.index("--mount") + 1]
