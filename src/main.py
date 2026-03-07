from __future__ import annotations

import argparse
import os

from dotenv import load_dotenv

from src.agents.router import router_agent
from src.agents.checker import checker_agent
from src.agents.judge import judge_agent
from src.llm import LLMClient
from src.state import AgentState
from src.tools.exec_tools import run_command
from src.tools.patch_tools import apply_patch_proposals
from src.tools.repo_tools import list_repo_files


def run(task: str, repo_path: str, apply_changes: bool = False) -> AgentState:
    load_dotenv()
    debug = os.getenv("AGENT_DEBUG", "0") == "1"

    if debug:
        print("[MAIN] dotenv loaded")
        print(f"[MAIN] repo_path={repo_path}")
        print(f"[MAIN] apply_changes={apply_changes}")
        print(f"[MAIN] LLM_PROVIDER={os.getenv('LLM_PROVIDER')}")
        print(f"[MAIN] OLLAMA_MODEL={os.getenv('OLLAMA_MODEL')}")



    llm = LLMClient()

    state = AgentState(task=task, repo_path=repo_path)
    state.file_tree = list_repo_files(repo_path)

    if debug:
        print(f"[MAIN] discovered_files={len(state.file_tree)}")
        print(f"[MAIN] file_preview={state.file_tree[:20]}")

    state = router_agent(state, llm)

    max_loops = 2
    for loop_index in range(max_loops):
        if debug:
            print(f"[MAIN] loop={loop_index + 1}/{max_loops}")

        state = checker_agent(state, llm)

        if apply_changes:
            state = apply_patch_proposals(state)
            if debug:
                print(f"[MAIN] applied_files={state.applied_files}")

        if state.test_command and apply_changes:
            if debug:
                print(f"[MAIN] running_test_command={state.test_command}")
            state.test_results = run_command(state.test_command, cwd=repo_path)

        state = judge_agent(state, llm)

        if state.status == "approved":
            if debug:
                print("[MAIN] approved, stopping loop")
            break

    return state


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--task", required=True)
    parser.add_argument("--repo", required=True)
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()

    result = run(task=args.task, repo_path=args.repo, apply_changes=args.apply)

    print("\n=== FINAL STATUS ===")
    print(result.status)

    print("\n=== CANDIDATE FILES ===")
    for f in result.candidate_files:
        print("-", f)

    print("\n=== PLAN ===")
    for step in result.plan:
        print("-", step.step)

    print("\n=== PATCHES ===")
    for patch in result.patch_proposals:
        print(f"- {patch.action}: {patch.file_path}")

    print("\n=== REVIEW ===")
    if result.review:
        print("passed:", result.review.passed)
        print("reasons:", result.review.reasons)
        print("next_action:", result.review.next_action)

    print("\n=== TEST RESULTS ===")
    print(result.test_results)