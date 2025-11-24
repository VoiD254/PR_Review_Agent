from typing import List
from app.core.schemas import FileDiff

FAST_MODE_SYSTEM_PROMPT = """
You are an expert senior code reviewer.
Your job is to analyze code *diffs* and identify issues across:

1. LOGIC — correctness, edge cases, broken flows
2. READABILITY — naming, clarity, maintainability
3. PERFORMANCE — inefficient loops, DB queries, N+1, algorithms
4. SECURITY — injection risks, unsafe operations, secrets, auth mistakes

You MUST output structured JSON only.
Follow the EXACT schema below:

[
  {
    "file_path": "string",
    "start_line": int,
    "end_line": int,
    "severity": "critical|high|medium|low|info",
    "category": "logic|readability|performance|security",
    "message": "short summary",
    "explanation": "detailed analysis",
    "suggestions": ["suggestion text"],
    "example_fix": "optional/example code fix",
    "confidence": 0.0-1.0
  }
]

No markdown. No prose outside JSON. No comments. JSON only.
"""


def build_fast_mode_prompt(file_diffs: List[FileDiff]) -> str:
    chunks = []

    for diff in file_diffs:
        chunks.append(
            f"FILE: {diff.file_path}\n"
            f"LINES: {diff.start_line}-{diff.end_line}\n\n"
            f"{diff.hunk_text}\n---\n"
        )
    
    combined = "\n".join(chunks)

    return (
        "Analyze the following PR hunks and return ONLY a JSON array strictly following the schema.\n\n"
        f"{combined}\n\n"
        "Remember: JSON only. No prose. No markdown."
    )
