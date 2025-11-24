from typing import List
import json

from app.llm.factory import LLMFactory
from app.core.schemas import (
    FileDiff,
    Issue,
    ReviewResponse
)
from app.prompts.unified_prompt import (
    FAST_MODE_SYSTEM_PROMPT,
    build_fast_mode_prompt,
)


class UnifiedReviewer:

    def __init__(self, provider: str = "gemini", model: str = None, mode: str = "fast"):
        self.provider = provider
        self.model = model
        self.mode = mode

        # For now, deep mode not implemented
        if mode == "deep":
            raise NotImplementedError("Deep mode not implemented yet.")

        # Simple LLM wrapper for fast mode
        self.llm = LLMFactory.get_llm(provider=self.provider, model=self.model)

    # -------------------------------------------------------
    # FAST MODE — single-shot unified prompt
    # -------------------------------------------------------
    async def review(
        self,
        file_diffs: List[FileDiff],
        source: str = "manual",
    ) -> ReviewResponse:

        # Build message list for our LLM
        user_prompt = build_fast_mode_prompt(file_diffs)
        messages = [
            {"role": "system", "content": FAST_MODE_SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt}
        ]

        # Run the LLM
        raw_output = await self.llm.acompletion(messages)

        # Some models return JSON in triple-backticks → clean
        cleaned = raw_output.strip().replace("```json", "").replace("```", "")

        try:
            issues_json = json.loads(cleaned)
        except Exception as e:
            raise RuntimeError(f"Failed to parse model JSON output: {cleaned}")

        issues = [Issue(**item) for item in issues_json]

        # Build ReviewResponse
        summary = f"Found {len(issues)} issues across diff."
        response = ReviewResponse(
            summary=summary,
            issues=issues,
            comments=[],                # For now fast mode does not format GitHub review comments
            mode=self.mode,
            model_used=self.model or self.provider,
            source=source,
            llm_calls=1,
            meta={}
        )

        return response
