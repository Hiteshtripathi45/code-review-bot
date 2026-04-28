from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum


class Severity(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


class IssueCategory(str, Enum):
    BUG = "bug"
    SECURITY = "security"
    PERFORMANCE = "performance"
    STYLE = "style"
    MAINTAINABILITY = "maintainability"
    BEST_PRACTICE = "best_practice"


class CodeIssue(BaseModel):
    line_number: Optional[int] = Field(None, description="Line number of the issue, if applicable")
    category: IssueCategory
    severity: Severity
    title: str = Field(description="Short title of the issue")
    description: str = Field(description="Detailed explanation of the issue")
    suggestion: str = Field(description="How to fix or improve it")
    code_snippet: Optional[str] = Field(None, description="Relevant code snippet")


class CodeReviewResult(BaseModel):
    overall_score: float = Field(ge=0, le=10, description="Overall code quality score out of 10")
    language: str = Field(description="Detected programming language")
    summary: str = Field(description="2-3 sentence overall assessment")
    issues: list[CodeIssue] = Field(default_factory=list)
    positive_aspects: list[str] = Field(default_factory=list, description="Things done well")
    refactored_snippet: Optional[str] = Field(None, description="Key improved code snippet")


class ReviewRequest(BaseModel):
    code: Optional[str] = Field(None, description="Raw code to review")
    github_url: Optional[str] = Field(None, description="GitHub file URL (raw or blob)")
    language: Optional[str] = Field(None, description="Language hint (optional)")
    focus: Optional[str] = Field(None, description="Focus area e.g. security, performance")


class ReviewResponse(BaseModel):
    review_id: str
    filename: Optional[str]
    lines_analyzed: int
    result: CodeReviewResult
