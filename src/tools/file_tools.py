from __future__ import annotations

import os


def read_file(repo_path: str, rel_path: str) -> str:
    full_path = os.path.join(repo_path, rel_path)
    with open(full_path, "r", encoding="utf-8") as f:
        return f.read()


def write_file(repo_path: str, rel_path: str, content: str) -> None:
    full_path = os.path.join(repo_path, rel_path)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, "w", encoding="utf-8") as f:
        f.write(content)