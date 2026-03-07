from __future__ import annotations

import json
import os

from src.llm import LLMClient
from src.prompts import CHECKER_PROMPT
from src.state import AgentState, PatchProposal
from src.tools.file_tools import read_file
from src.utils.json_utils import extract_json

DEBUG = os.getenv("AGENT_DEBUG", "0") == "1"

def checker_agent(state: AgentState, llm: LLMClient) -> AgentState:
    selected_files = {}
    for path in state.candidate_files:
        try:
            selected_files[path] = read_file(state.repo_path, path)
        except FileNotFoundError:
            selected_files[path] = ""

    if DEBUG:
        print("[CHECKER] start")
        print(f"[CHECKER] candidate_file_count={len(state.candidate_files)}")
        print(f"[CHECKER] selected_files={list(selected_files.keys())}")
        print(f"[CHECKER] has_previous_review={state.review is not None}")

    payload = {
        "task": state.task,
        "plan": [p.step for p in state.plan],
        "selected_files": selected_files,
        "previous_review": None if not state.review else state.review.model_dump(),
    }

    prompt = f"{CHECKER_PROMPT}\n\nINPUT:\n{json.dumps(payload, indent=2)}"
    raw = llm.complete(prompt)
    data = extract_json(raw)

    if DEBUG:
        print("[CHECKER] parsed_json_success")
        print(f"[CHECKER] patch_count={len(data.get('patch_proposals', []))}")
        for item in data.get("patch_proposals", []):
            print(
                f"[CHECKER] patch file={item.get('file_path')} action={item.get('action')}"
            )
            
    state.patch_proposals = [
        PatchProposal(**item) for item in data.get("patch_proposals", [])
    ]
    state.status = "patched"
    return state