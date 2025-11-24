from fastapi import APIRouter, HTTPException
from typing import Optional
from app.core.schemas import ReviewRequest, ReviewResponse
from app.core.github_client import GithubClient
from app.core.diff_parser import parse_diff_to_filediffs
from app.agents.unified_reviewer import UnifiedReviewer

router = APIRouter()


@router.post("/review-pr", response_model=ReviewResponse)
async def review_pr(payload: ReviewRequest):
    """
    Accepts either:
      1. GitHub PR mode → repo + pr_number + github_token
      2. Manual diff mode → raw_diff
    """

    # -------------------------------
    # 1️⃣ GitHub PR mode (highest priority)
    # -------------------------------
    if payload.repo and payload.pr_number:
        if not payload.github_token:
            raise HTTPException(
                400, "GitHub token is required when repo/pr_number are provided."
            )

        client = GithubClient(token=payload.github_token)

        try:
            pr_data = await client.fetch_pr_diff(
                payload.repo,
                payload.pr_number
            )
        except Exception as e:
            raise HTTPException(400, f"GitHub fetch error: {str(e)}")

        diff_text = pr_data.diff
        source = "github"

    # -------------------------------
    # 2️⃣ Manual diff mode
    # -------------------------------
    elif payload.raw_diff:
        diff_text = payload.raw_diff
        source = "manual"

    # -------------------------------
    # 3️⃣ Neither GitHub nor manual valid
    # -------------------------------
    else:
        raise HTTPException(
            400,
            "Provide PR info (repo + pr_number + github_token) OR raw_diff."
        )

    file_diffs = parse_diff_to_filediffs(diff_text)

    reviewer = UnifiedReviewer(
        provider=payload.model_provider,
        model=payload.model,
        mode=payload.mode
    )

    review_result = await reviewer.review(
        file_diffs=file_diffs,
        source=source
    )

    return review_result
