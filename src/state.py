from __future__ import annotations

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class PlanStep(BaseModel):
    step: str


class PatchProposal(BaseModel):
    file_path: str
    action: str  # "modify" | "create" | "delete"
    content: str
    rationale: str


class JudgeResult(BaseModel):
    passed: bool
    reasons: List[str] = Field(default_factory=list)
    next_action: Optional[str] = None


class AgentState(BaseModel):
    task: str
    repo_path: str
    file_tree: List[str] = Field(default_factory=list)
    candidate_files: List[str] = Field(default_factory=list)
    plan: List[PlanStep] = Field(default_factory=list)
    success_criteria: List[str] = Field(default_factory=list)

    patch_proposals: List[PatchProposal] = Field(default_factory=list)
    applied_files: List[str] = Field(default_factory=list)

    test_command: Optional[str] = None
    test_results: str = ""
    lint_command: Optional[str] = None
    lint_results: str = ""

    review: Optional[JudgeResult] = None
    status: str = "new"
    metadata: Dict[str, Any] = Field(default_factory=dict)