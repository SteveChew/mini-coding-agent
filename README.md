This repository is an educational proof-of-concept demonstrating a minimal AI coding agent architecture (router → checker → judge).

It is intentionally simplified and not intended for production use.

# What this POC does

Goal: given a coding task and a repo path, it:

	1.	scans the repo
	2.	picks relevant files
	3.	proposes edits
	4.	optionally applies edits
	5.	runs tests
	6.	reviews the result
	7.	stops after 1 to 2 loops

Simulate the real pieces behind agentic coding:

	•	routing
	•	context selection
	•	tool use
	•	execution loop
	•	review loop

This pattern maps very naturally to graph/state frameworks like LangGraph design. 

# First demo and scope
- Check if anything can improve.
- Also add tests.

## Pre-requisite
- API keys from any of the LLM provider such as openai, anthopic, openrouter...
- You can create .env in root directory to support environment variable such as
```
AGENT_DEBUG=1
LLM_PROVIDER=openrouter
OPENROUTER_API_KEY=YOUR_API_KEY
OPENROUTER_MODEL=anthropic/claude-3-5-haiku
OPENROUTER_BASE_URL=https://openrouter.ai/api
```


## Example run
```python -m src.main \
  --repo ./target_repo \
  --task "Check if anything can improve and add unit test." \
  --apply
```

# What to improve in version 1.5

Once the skeleton works, add these in order:

## A. safer patch mode

Instead of full-file replacement:

	•	generate unified diff
	•	show diff first
	•	require explicit apply

## B. lint support

For Go:
```golangci-lint run```

## C. git diff review

Capture before/after:
```git diff```

Then pass that into the judge.

## D. retry feedback injection

When the judge fails, pass review.next_action back into the checker.

The loop is a simplified cousin of what agent frameworks formalize with stateful workflows and tool execution. LangGraph is built around this style of controlled state transitions and persisted execution.

https://docs.langchain.com/oss/python/langgraph/overview

# What will learn from this

This tiny POC teaches the right lessons:

### Router

How to reduce context window waste

### Checker

How to constrain edits to relevant files

### Judge

How to stop agents from congratulating themselves for nonsense

### Loop

How to separate execution from evaluation

That separation is one of the key differences between “useful agent” and “chatbot wearing a hard hat.”
