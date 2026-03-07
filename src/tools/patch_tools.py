from __future__ import annotations

from src.state import AgentState
from src.tools.file_tools import write_file


def apply_patch_proposals(state: AgentState) -> AgentState:
    applied = []

    for patch in state.patch_proposals:
        if patch.action in {"modify", "create"}:
            write_file(state.repo_path, patch.file_path, patch.content)
            applied.append(patch.file_path)
        elif patch.action == "delete":
            # optional for v1, skip for safety
            continue

    state.applied_files = applied
    return state