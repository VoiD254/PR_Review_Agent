from pydantic import BaseModel, Field
from typing import List, Optional, Literal

class FileDiff(BaseModel):
    file_path: str
    start_line: int
    end_line: int
    hunk_text: str

    additions: List[str] = Field(default_factory=list)
    deletions: List[str] = Field(default_factory=list)

class Issue(BaseModel):
    file_path: str
    start_line: int
    end_line: int
    
    severity: Literal["critical", "high", "medium", "low", "info"]
    category: str # "security", "logic", "performance", "readability", etc

    message: str
    explanation: Optional[str] = ""
    suggestions: List[str] = Field(default_factory=list)
    example_fix: Optional[str] = ""

    confidence: float = Field(ge=0.0, le=1.0)

class ReviewComment(BaseModel):
    file_path: str
    line: int
    comment: str
    category: str
    severity: Literal["critical", "high", "medium", "low", "info"]

class ReviewResponse(BaseModel):
    summary: str
    issues: List[Issue]
    comments: List[ReviewComment]
    
    mode: Literal["fast", "deep"]
    model_used: str
    source: Literal["github", "manual"]

    llm_calls: int = 1 # Fast mode = 1, Deep mode = N
    meta: dict = Field(default_factory=dict)

class ReviewRequest(BaseModel):
    repo: Optional[str] = None
    pr_number: Optional[int] = None
    raw_diff: Optional[str] = None

    github_token: Optional[str] = None

    mode: Literal["fast", "deep"] = "fast"

    # provider = gemini / openai / groq / ollama
    model_provider: str = "gemini"

    # optional explicit model name
    model: Optional[str] = None

class GithubPRDiff(BaseModel):
    diff: str
    source: str # github or manual