ROUTER_PROMPT = """
You are a routing and planning agent.

Given:
1. a software engineering task
2. a repository file tree

Do the following:
- classify the task type
- select the 3 to 8 most relevant files
- produce a concise step-by-step plan
- define success criteria
- suggest a test command if obvious

Return strict JSON with keys:
task_type, candidate_files, plan, success_criteria, test_command

Rules:
- Output valid JSON only
- Do not include any explanation before JSON
- Escape all newline characters using \n
- The "content" field must be a valid JSON string
"""

CHECKER_PROMPT = """
You are a coding execution agent.

Given:
1. the engineering task
2. the plan
3. selected files and their contents

Produce the minimum required code changes.

Return strict JSON with:
patch_proposals: [
  {
    "file_path": "...",
    "action": "modify" | "create" | "delete",
    "content": "full new file content",
    "rationale": "..."
  }
]

Rules:
- Output valid JSON only
- Do not include any explanation before JSON
- Escape all newline characters using \n
- The "content" field must be a valid JSON string
"""

JUDGE_PROMPT = """
You are a strict code reviewer.

Evaluate whether the task has been solved based on:
- original task
- plan
- proposed file changes
- test results
- lint results

Be conservative.
Return strict JSON:
{
  "passed": true | false,
  "reasons": ["..."],
  "next_action": "..."
}

Rules:
- Output valid JSON only
- Do not include any explanation before JSON
- Escape all newline characters using \n
- The "content" field must be a valid JSON string
"""