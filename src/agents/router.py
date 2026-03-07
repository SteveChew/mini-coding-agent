from __future__ import annotations

import json
import os

from src.llm import LLMClient
from src.prompts import ROUTER_PROMPT
from src.state import AgentState, PlanStep
from src.utils.json_utils import extract_json

DEBUG = os.getenv("AGENT_DEBUG", "0") == "1"

def router_agent(state: AgentState, llm: LLMClient) -> AgentState:
    payload = {
        "task": state.task,
        "file_tree": state.file_tree,
    }

    if DEBUG:
        print("[ROUTER] start")
        print(f"[ROUTER] task={state.task}")
        print(f"[ROUTER] file_count={len(state.file_tree)}")

    prompt = f"{ROUTER_PROMPT}\n\nINPUT:\n{json.dumps(payload, indent=2)}"
    raw = llm.complete(prompt)
    data = extract_json(raw)

    if DEBUG:
        print("[ROUTER] parsed_json_success")
        print(f"[ROUTER] candidate_files={data.get('candidate_files', [])}")
        print(f"[ROUTER] plan={data.get('plan', [])}")
        print(f"[ROUTER] success_criteria={data.get('success_criteria', [])}")
        print(f"[ROUTER] test_command={data.get('test_command')}")


    state.candidate_files = data.get("candidate_files", [])
    state.plan = [PlanStep(step=s) for s in data.get("plan", [])]
    state.success_criteria = data.get("success_criteria", [])
    state.test_command = data.get("test_command")
    state.metadata["task_type"] = data.get("task_type", "unknown")
    state.status = "planned"
    return state