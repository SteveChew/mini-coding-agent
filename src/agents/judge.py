from __future__ import annotations

import json
import os

from src.llm import LLMClient
from src.prompts import JUDGE_PROMPT
from src.state import AgentState, JudgeResult
from src.utils.json_utils import extract_json

DEBUG = os.getenv("AGENT_DEBUG", "0") == "1"

def judge_agent(state: AgentState, llm: LLMClient) -> AgentState:
    payload = {
        "task": state.task,
        "plan": [p.step for p in state.plan],
        "success_criteria": state.success_criteria,
        "patch_proposals": [p.model_dump() for p in state.patch_proposals],
        "test_results": state.test_results,
        "lint_results": state.lint_results,
    }

    if DEBUG:
        print("[JUDGE] start")
        print(f"[JUDGE] patch_count={len(state.patch_proposals)}")
        print(f"[JUDGE] test_results_chars={len(state.test_results)}")
        print(f"[JUDGE] lint_results_chars={len(state.lint_results)}")

    prompt = f"{JUDGE_PROMPT}\n\nINPUT:\n{json.dumps(payload, indent=2)}"
    raw = llm.complete(prompt)
    data = extract_json(raw)

    if DEBUG:
        print("[JUDGE] parsed_json_success")
        print(f"[JUDGE] passed={data.get('passed')}")
        print(f"[JUDGE] reasons={data.get('reasons', [])}")
        print(f"[JUDGE] next_action={data.get('next_action')}")

    state.review = JudgeResult(**data)
    state.status = "approved" if state.review.passed else "needs_retry"
    return state