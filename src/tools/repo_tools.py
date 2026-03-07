from __future__ import annotations

import os
from typing import List


IGNORED_DIRS = {
    ".git", "node_modules", ".idea", ".vscode", "__pycache__", "dist", "build"
}


def list_repo_files(repo_path: str, max_files: int = 500) -> List[str]:
    results: List[str] = []

    for root, dirs, files in os.walk(repo_path):
        dirs[:] = [d for d in dirs if d not in IGNORED_DIRS]

        for file_name in files:
            rel_path = os.path.relpath(os.path.join(root, file_name), repo_path)
            results.append(rel_path)
            if len(results) >= max_files:
                return sorted(results)

    return sorted(results)