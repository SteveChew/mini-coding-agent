from __future__ import annotations

import json
import os
import re
from typing import Any


DEBUG = os.getenv("AGENT_DEBUG", "0") == "1"


def extract_json(text: str) -> Any:
    """
    Try to extract the first JSON object from a model response.
    """
    text = text.strip()

    if DEBUG:
        print(f"[JSON] raw_chars={len(text)}")
        print("[JSON] raw_preview_start")
        print(text[:2000])
        print("[JSON] raw_preview_end")

    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        if DEBUG:
            print(f"[JSON] direct_parse_failed: {exc}")

    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        raise ValueError("No JSON object found in response")

    candidate = match.group(0)

    if DEBUG:
        print(f"[JSON] extracted_candidate_chars={len(candidate)}")
        print("[JSON] extracted_candidate_start")
        print(candidate[:2000])
        print("[JSON] extracted_candidate_end")

    try:
        return json.loads(candidate)
    except json.JSONDecodeError as exc:
        if DEBUG:
            print(f"[JSON] extracted_parse_failed: {exc}")
            error_start = max(exc.pos - 120, 0)
            error_end = min(exc.pos + 120, len(candidate))
            print("[JSON] error_context_start")
            print(candidate[error_start:error_end])
            print("[JSON] error_context_end")
        raise