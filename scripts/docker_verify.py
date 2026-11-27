"""Run synthetic fixture tests in a bounded, offline Docker container."""

from __future__ import annotations

import argparse
from pathlib import Path
import shutil
import subprocess


ROOT = Path(__file__).resolve().parents[1]
IMAGE = "benchoryx-verify:1"


def command_for(root: Path, image: str = IMAGE) -> list[str]:
    return [
        "docker", "run", "--rm", "--network", "none", "--read-only",
        "--pids-limit", "128", "--memory", "2g", "--cpus", "2",
        "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
        "--tmpfs", "/tmp:rw,nosuid,nodev,size=512m",
        "--env", "HOME=/tmp", "--env", "XDG_CACHE_HOME=/tmp/cache",
        "--mount", f"type=bind,source={root.resolve()},target=/work,readonly",
        "--workdir", "/work", image, "-q", "tests",
    ]


def main() -> int:
    parser = argparse.ArgumentParser(description="Offline bounded fixture verification")
    parser.add_argument("--image", default=IMAGE)
    parser.add_argument("--print-command", action="store_true")
    options = parser.parse_args()
    command = command_for(ROOT, options.image)
    if options.print_command:
        print(" ".join(command))
        return 0
    if shutil.which("docker") is None:
        parser.error("Docker executable unavailable; build and run the optional verifier on an available host")
    return subprocess.run(command, check=False).returncode


if __name__ == "__main__":
    raise SystemExit(main())
