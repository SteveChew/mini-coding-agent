from __future__ import annotations

import subprocess


def run_command(command: str, cwd: str, timeout: int = 60) -> str:
    try:
        completed = subprocess.run(
            command,
            cwd=cwd,
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        return (
            f"EXIT_CODE={completed.returncode}\n"
            f"STDOUT:\n{completed.stdout}\n"
            f"STDERR:\n{completed.stderr}"
        )
    except subprocess.TimeoutExpired:
        return "EXIT_CODE=TIMEOUT\nSTDOUT:\n\nSTDERR:\nCommand timed out"